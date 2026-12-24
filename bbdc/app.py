from __future__ import annotations

import json
import random
import re
import threading
import time
from pathlib import Path
from typing import Any, Dict, List

from flask import Flask, jsonify, request, send_file, send_from_directory

from .client import BBDCClient, BBDCError
from .session import Session
from .store import (
    DATA_DIR, DEFAULT_LEARN_GROUP_SIZE, DEFAULT_REVIEW_DATE_STRATEGY,
    DEFAULT_REVIEW_GROUP_SIZE, LEARN_GROUP_SIZES, OFFICIAL_LEVEL_GAPS,
    OFFICIAL_MAX_LEVEL, REVIEW_GROUP_SIZES, RATING_CODES, LocalStore, WordPack,
    OFFICIAL_REVIEW_FAIL_INSERT_POS, OFFICIAL_REVIEW_PASS_INSERT_POS,
    TEST_MODE_EN_TO_CH, TEST_MODE_MULTIPLE_CHOICE, TEST_MODE_CH_TO_EN, TEST_MODE_FINISH,
    OFFICIAL_LEVEL_SIZES, official_learn_apply, official_learn_next,
    official_review_initial_state, official_review_step,
)
from .sync import sync_progress
from .bookpack import BookImportError, build_and_cache_book, load_cached_book
from .audio import AudioError, get_sentence_audio, get_word_audio, normalize_accent, sentence_audio_mimetype

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "web"


def load_catalog() -> Dict[str, Any]:
    return json.loads((DATA_DIR / "catalog.json").read_text(encoding="utf-8"))


def create_app() -> Flask:
    app = Flask(__name__, static_folder=None)
    lock = threading.RLock()
    session = Session.load_or_guest()
    client = BBDCClient(session)
    store = LocalStore()
    pack = WordPack.load()
    catalog = load_catalog()

    def default_book() -> Dict[str, Any]:
        books = catalog.get("books", [])
        for code in ("HZBCET4", "CET4", "CET4GP"):
            for b in books:
                if b.get("code") == code:
                    return b
        return books[0] if books else {"code": "HZBCET4", "name": "英语四级 你还在背单词吗（新版）", "version": 3, "count": len(pack.words)}

    if not store.get_setting("selected_book"):
        store.set_setting("selected_book", default_book())
    else:
        current = store.get_setting("selected_book") or {}
        if isinstance(current, dict) and current.get("code") not in (None, "", "HZBCET4"):
            entry = next((b for b in catalog.get("books", []) if b.get("code") == current.get("code")), None)
            restored = load_cached_book(entry) if entry else None
            if restored is not None:
                pack = restored
            else:
                store.set_setting("selected_book", default_book())

    def selected_book() -> Dict[str, Any]:
        b = store.get_setting("selected_book") or default_book()
        if isinstance(b, dict):
            b = dict(b)
            b["pack_words"] = len(pack.words)
            b["chapters_count"] = len(pack.chapters)
            b["local_content"] = bool(pack.words)
            return b
        return default_book()

    def _pick_group(value: Any, allowed: Any, default: int) -> int:
        try:
            v = int(value)
        except (TypeError, ValueError):
            return default
        return v if v in allowed else default

    def preferences() -> Dict[str, Any]:
        plan = store.get_setting("daily_plan") or {}
        raw = store.get_setting("preferences") or {}
        try:
            daily_goal = int(raw.get("daily_goal", plan.get("daily_learn", 20)))
        except (TypeError, ValueError):
            daily_goal = 20
        learn_group = _pick_group(raw.get("learn_group_size"), LEARN_GROUP_SIZES, DEFAULT_LEARN_GROUP_SIZE)
        review_group = _pick_group(raw.get("review_group_size"), REVIEW_GROUP_SIZES, DEFAULT_REVIEW_GROUP_SIZE)
        try:
            review_strategy = int(raw.get("review_date_strategy", DEFAULT_REVIEW_DATE_STRATEGY))
        except (TypeError, ValueError):
            review_strategy = DEFAULT_REVIEW_DATE_STRATEGY
        if review_strategy not in (0, 1):
            review_strategy = DEFAULT_REVIEW_DATE_STRATEGY
        return {
            "daily_goal": max(5, min(200, daily_goal)),
            "learn_group_size": learn_group,
            "review_group_size": review_group,
            "review_date_strategy": review_strategy,
            "auto_speak": bool(raw.get("auto_speak", False)),
            "accent": normalize_accent(raw.get("accent", "US")),
        }

    def state() -> Dict[str, Any]:
        book = selected_book()
        st = store.pack_stats(pack)
        plan = store.get_setting("daily_plan") or {"daily_learn": 20}
        weekly = store.weekly_activity(7)
        learned = set(store.learned_ids())
        chapters = []
        for c in pack.chapters_view():
            ids = pack.chapter_ids(c["chapter_id"])
            c = dict(c)
            c["learned"] = sum(1 for wid in ids if wid in learned)
            chapters.append(c)
        return {
            "session": session.public(),
            "selected_book": book,
            "pack": {
                "name": pack.name, "source": pack.source, "total": len(pack.words),
                "book_code": pack.book.get("code", "HZBCET4"),
                "chapters": len(pack.chapters),
            },
            "chapters": chapters,
            "stats": st,
            "plan": plan,
            "preferences": preferences(),
            "weekly": weekly,
            "streak": store.streak(),
            "today": weekly[-1] if weekly else {"count": 0, "correct": 0},
            "today_learned": store.today_learned(),
            "catalog_online": store.get_setting("catalog_online", False),
            "sync": store.get_setting("sync_state") or {},
        }

    def word_payload(word: Dict[str, Any], *, options: bool = True) -> Dict[str, Any]:
        d = dict(word)
        prog = store.get_progress(word["id"]) or {}
        d["favorite"] = bool(prog.get("favorite"))
        d["familiar"] = bool(prog.get("familiar"))
        d["progress"] = prog
        if options:
            d["options"] = pack.options_for(word)
            # Do not expose correct option separately; the answer endpoint verifies.
        return d

    @app.get("/")
    def index():
        return send_from_directory(WEB_DIR, "index.html")

    @app.get("/<path:path>")
    def static_files(path: str):
        if path.startswith("api/"):
            return jsonify({"error": "not found"}), 404
        return send_from_directory(WEB_DIR, path)

    @app.get("/api/state")
    def api_state():
        return jsonify(state())

    @app.get("/api/settings")
    def api_settings():
        return jsonify({"preferences": preferences(), "theme": "system"})

    @app.post("/api/settings")
    def api_settings_update():
        data = request.get_json(silent=True) or {}
        current = preferences()
        if "daily_goal" in data:
            try:
                current["daily_goal"] = max(5, min(200, int(data["daily_goal"])))
            except (TypeError, ValueError):
                return jsonify({"error": "每日目标需要是数字"}), 400
        if "group_size" in data and "learn_group_size" not in data:
            data["learn_group_size"] = data["group_size"]
        if "learn_group_size" in data:
            try:
                v = int(data["learn_group_size"])
            except (TypeError, ValueError):
                return jsonify({"error": "学习每组词数需要是数字"}), 400
            if v not in LEARN_GROUP_SIZES:
                return jsonify({"error": "学习每组词数需为 10/15/20/40/100（官方 LearnUtils 策略）"}), 400
            current["learn_group_size"] = v
        if "review_group_size" in data:
            try:
                v = int(data["review_group_size"])
            except (TypeError, ValueError):
                return jsonify({"error": "复习每组词数需要是数字"}), 400
            if v not in REVIEW_GROUP_SIZES:
                return jsonify({"error": "复习每组词数需为 5/10/15/20（官方 LearnUtils 策略）"}), 400
            current["review_group_size"] = v
        if "review_date_strategy" in data:
            try:
                v = int(data["review_date_strategy"])
            except (TypeError, ValueError):
                return jsonify({"error": "复习日期策略需要是 0 或 1"}), 400
            if v not in (0, 1):
                return jsonify({"error": "复习日期策略需要是 0 或 1"}), 400
            current["review_date_strategy"] = v
        if "auto_speak" in data:
            current["auto_speak"] = bool(data["auto_speak"])
        if "accent" in data:
            current["accent"] = normalize_accent(data["accent"])
        with lock:
            store.set_setting("preferences", current)
        return jsonify({"ok": True, "preferences": current, "state": state()})

    @app.get("/api/catalog")
    def api_catalog():
        return jsonify(catalog)

    @app.post("/api/catalog/refresh")
    def api_catalog_refresh():
        try:
            live = client.get_guest_wordbooks()
            if isinstance(live, dict) and live.get("books"):
                nonlocal catalog
                catalog = live
                store.set_setting("catalog_online", True)
                (DATA_DIR / "catalog.live.json").write_text(json.dumps(live, ensure_ascii=False), encoding="utf-8")
                return jsonify({"ok": True, "books": len(live.get("books", [])), "catalog": live})
        except Exception as e:
            return jsonify({"ok": False, "error": str(e)}), 200
        return jsonify({"ok": False, "error": "catalog response did not contain books"}), 200

    @app.post("/api/book/select")
    def api_book_select():
        nonlocal pack
        data = request.get_json(silent=True) or {}
        code = data.get("code")
        book = next((b for b in catalog.get("books", []) if b.get("code") == code), None)
        if not book:
            return jsonify({"error": "词书不存在"}), 404
        with lock:
            old_pack = pack
            try:
                if code == "HZBCET4":
                    new_pack = WordPack.load()
                else:
                    new_pack = load_cached_book(book)
                    if new_pack is None:
                        new_pack = build_and_cache_book(book)
            except BookImportError as e:
                return jsonify({"ok": False, "error": str(e), "state": state()}), 200
            except Exception as e:
                return jsonify({"ok": False, "error": f"词书准备失败：{e}", "state": state()}), 200
            if str(old_pack.book.get("code") or "") != str(code):
                try:
                    store.migrate_progress_between_packs(old_pack, new_pack)
                except Exception:
                    pass
                for mode in ("learn", "review"):
                    store.delete_setting(f"official_session_{mode}")
            online = False
            sync_msg = ""
            try:
                client.select_wordbook(book)
                online = True
                try:
                    sp = client.get_studyplan(book.get("id"), book.get("type", 0))
                    plan = sp.get("studyplan") if isinstance(sp, dict) else None
                    if isinstance(plan, dict):
                        store.set_setting("daily_plan", {"daily_learn": plan.get("mainbook_daily_learn", 20)})
                except Exception:
                    pass
            except BBDCError as e:
                sync_msg = e.message
            except Exception as e:
                sync_msg = str(e)
            pack = new_pack
            store.set_setting("selected_book", book)
        return jsonify({"ok": True, "online_synced": online, "message": sync_msg, "state": state()})

    # ------------------------------------------------------ official engine
    def _session_key(mode: str) -> str:
        return f"official_session_{mode}"

    def _load_engine(mode: str) -> Any:
        s = store.get_setting(_session_key(mode))
        if not isinstance(s, dict) or s.get("mode") != mode or not isinstance(s.get("queue"), list):
            return None
        if mode == "learn":
            buckets = s.get("buckets")
            if not isinstance(buckets, list) or len(buckets) != 4:
                return None
        return s

    def _save_engine(s: Dict[str, Any]) -> None:
        store.set_setting(_session_key(s["mode"]), s)

    def _clear_engine(mode: str) -> None:
        store.delete_setting(_session_key(mode))

    def _engine_current(s: Dict[str, Any]) -> Any:
        q = s.get("queue") or []
        return pack.get(str(q[0])) if q else None

    def _engine_view(s: Dict[str, Any]) -> Dict[str, Any]:
        mode = s.get("mode", "learn")
        w = _engine_current(s)
        test_mode = TEST_MODE_EN_TO_CH
        if w and mode == "review":
            test_mode = int(((s.get("review_states") or {}).get(w["id"]) or {}).get("test_mode", TEST_MODE_EN_TO_CH))
        current = None
        if w:
            # Test mode 1 (multiple choice) uses meaning choices; test mode 2
            # (CH->EN) uses English word choices. Mode 0 keeps the reveal +
            # official three-grade self assessment.
            current = word_payload(
                w, options=(mode == "learn" or (mode == "review" and test_mode == TEST_MODE_MULTIPLE_CHOICE))
            )
            if mode == "review":
                current["test_mode"] = test_mode
                if test_mode == TEST_MODE_CH_TO_EN:
                    current["options"] = pack.word_options_for(w)
                    current["options_kind"] = "word"
                elif test_mode == TEST_MODE_MULTIPLE_CHOICE:
                    current["options_kind"] = "meaning"
        return {
            "mode": mode,
            "early": bool(s.get("early", False)),
            "finished": not bool(s.get("queue")),
            "total": int(s.get("total") or 0),
            "done_count": len(s.get("done") or []),
            "chapter_id": s.get("chapter_id"),
            "chapter_name": s.get("chapter_name", ""),
            "current": current,
            "test_mode": test_mode,
            "current_level": int((s.get("levels") or {}).get(w["id"], 0)) if w else 0,
            "max_level": OFFICIAL_MAX_LEVEL,
            "level_sizes": list(OFFICIAL_LEVEL_SIZES),
            "level_gaps": list(OFFICIAL_LEVEL_SIZES),
            "state": state(),
        }

    def _new_learn_session(limit: Any = None, chapter_id: Any = None) -> Any:
        p = preferences()
        try:
            count = int(limit) if limit not in (None, "") else p["learn_group_size"]
        except (TypeError, ValueError):
            count = p["learn_group_size"]
        count = max(1, min(100, count))
        all_ids = [w["id"] for w in pack.words]
        chapter_name = ""
        cid = None
        if chapter_id not in (None, ""):
            chapter_ids = pack.chapter_ids(chapter_id)
            if not chapter_ids:
                return None
            all_ids = chapter_ids
            cid = int(chapter_id)
            for c in pack.chapters:
                if int(c.get("chapter_id", -1)) == cid or int(c.get("id", -1)) == cid:
                    chapter_name = str(c.get("name") or "")
                    break
        new_ids = store.new_word_ids(all_ids)[:count]
        if not new_ids:
            return None
        # Official Leitner queues: level0 = unlearned; level1 = active first
        # exposure pool; level2/3 = later layers.  The first card is selected
        # immediately by official_learn_next().
        buckets = [[str(i) for i in new_ids], [], [], []]
        levels = {str(i): 0 for i in new_ids}
        first = official_learn_next(buckets, levels)
        if not first:
            return None
        return {
            "mode": "learn", "queue": [first], "buckets": buckets,
            "levels": levels,
            "done": [], "had_error": [], "attempts": {},
            "total": len(new_ids), "started_at": time.time(),
            "chapter_id": cid, "chapter_name": chapter_name,
        }

    def _new_review_session(limit: Any = None, allow_early: bool = True) -> Any:
        allowed = set(pack.by_id)
        ids = [i for i in store.review_ids(include_early=False) if i in allowed]
        early = False
        if not ids and allow_early:
            ids = [i for i in store.review_ids(include_early=True) if i in allowed]
            early = bool(ids)
        if not ids:
            return None
        p = preferences()
        try:
            count = int(limit) if limit not in (None, "") else p["review_group_size"]
        except (TypeError, ValueError):
            count = p["review_group_size"]
        count = max(1, min(100, count))
        ids = ids[:count]
        return {
            "mode": "review", "queue": ids, "done": [], "attempts": {},
            "review_states": {}, "total": len(ids), "early": early,
            "started_at": time.time(),
        }

    def _normalize_rating(raw: Any) -> Any:
        if isinstance(raw, bool):
            return None
        if isinstance(raw, (int, float)) and int(raw) in RATING_BY_CODE:
            return RATING_BY_CODE[int(raw)]
        text = str(raw or "").strip().lower()
        aliases = {
            "know": "know", "reallyknow": "know", "really_know": "know", "i_really_know": "know", "认识": "know",
            "dim": "dim", "mayknow": "dim", "may_know": "dim", "i_may_know": "dim", "模糊": "dim",
            "unknown": "unknown", "dontknow": "unknown", "dont_know": "unknown", "i_dont_know": "unknown", "不认识": "unknown",
        }
        if text in ("1", "2", "3"):
            return RATING_BY_CODE.get(int(text))
        return aliases.get(text)

    @app.post("/api/learning/start")
    def api_learning_start():
        data = request.get_json(silent=True) or {}
        mode = data.get("mode", "learn")
        mode = "review" if mode == "review" else "learn"
        with lock:
            if data.get("restart"):
                _clear_engine(mode)
            s = _load_engine(mode)
            if not s or not s.get("queue"):
                if mode == "review":
                    s = _new_review_session(data.get("count"), allow_early=not data.get("no_early"))
                else:
                    s = _new_learn_session(data.get("count"), data.get("chapter_id"))
                if not s:
                    return jsonify({
                        "mode": mode, "finished": True, "total": 0, "done_count": 0,
                        "current": None, "early": False,
                        "reason": "no_due_review" if mode == "review" else "no_new_words",
                        "state": state(),
                    })
                _save_engine(s)
            return jsonify(_engine_view(s))

    @app.post("/api/answer")
    def api_answer():
        data = request.get_json(silent=True) or {}
        mode = data.get("mode", "learn")
        mode = "review" if mode == "review" else "learn"
        wid = str(data.get("word_id", ""))
        word = pack.get(wid)
        if not word:
            return jsonify({"error": "单词不存在"}), 404
        now = time.time()
        with lock:
            s = _load_engine(mode)
            if not s or not s.get("queue"):
                return jsonify({"error": "当前没有进行中的学习，请重新进入"}), 409
            if str(s["queue"][0]) != wid:
                return jsonify({"error": "学习队列已变化，请重新进入"}), 409
            p = preferences()
            if mode == "learn":
                rating = _normalize_rating(data.get("rating"))
                revealed = bool(data.get("revealed", False))
                selected = data.get("selected_id")
                if rating is None:
                    correct = (str(selected) == wid) and not revealed
                    rating = "know" if correct else "unknown"
                else:
                    correct = rating == "know"
                old_level = int((s.get("levels") or {}).get(wid, 1))
                buckets = [list(x) for x in (s.get("buckets") or [[], [], [], []])]
                levels = dict(s.get("levels") or {})
                done = list(s.get("done") or [])
                had_error = list(s.get("had_error") or [])
                # Official iReallyKnow: 1->2->3->finish; iDontKnow returns to
                # level1 from every layer.  The bucket scheduler then decides
                # when the word is shown again (levels 2/3 are far apart).
                step = official_learn_apply(buckets, levels, wid, rating)
                finished_word = bool(step["finished"])
                new_level = int(step["new_level"])
                had_err = wid in had_error or rating != "know"
                if had_err and wid not in had_error:
                    had_error.append(wid)
                if finished_word and wid not in done:
                    done.append(wid)
                store.record_learning_attempt(
                    wid, rating, correct, now, new_level=new_level,
                    finished=finished_word, had_error=had_err,
                    review_date_strategy=p["review_date_strategy"],
                )
                next_id = official_learn_next(buckets, levels)
                queue = [next_id] if next_id else []
                s.update({"queue": queue, "buckets": buckets, "levels": levels,
                          "done": done, "had_error": had_error,
                          "total": int(s.get("total") or 0)})
                finished = not queue
                next_word = pack.get(str(queue[0])) if queue else None
                response = {
                    "correct": correct,
                    "correct_id": wid,
                    "correct_meaning": word.get("short_meaning", ""),
                    "word": word,
                    "rating": rating,
                    "old_level": old_level,
                    "level": new_level,
                    "gap": None,
                    "finished_word": finished_word,
                    "next": word_payload(next_word, options=True) if next_word else None,
                    "finished": finished,
                    "done_count": len(done),
                    "total": int(s.get("total") or 0),
                    "session": _engine_view(s),
                    "state": state(),
                }
            else:
                rating = _normalize_rating(data.get("rating"))
                states = dict(s.get("review_states") or {})
                cur_state = dict(states.get(wid) or official_review_initial_state())
                test_mode = int(cur_state.get("test_mode", TEST_MODE_EN_TO_CH))
                selected = data.get("selected_id")
                selected_correct = None
                raw = None
                if rating is None and selected not in (None, "") and test_mode in (TEST_MODE_MULTIPLE_CHOICE, TEST_MODE_CH_TO_EN):
                    selected_correct = str(selected) == wid
                    # Probed NewReviewActivity.doKnownProcess(): in test mode 1
                    # (MULTIPLE_CHOICE) the official UI calls iMayKnow() for a
                    # correct choice, not iReallyKnow(). Mode 2 (CH->EN) calls
                    # iReallyKnow(). A wrong choice calls iDontKnow().
                    if selected_correct:
                        raw = 2 if test_mode == TEST_MODE_MULTIPLE_CHOICE else 3
                    else:
                        raw = 1
                    rating = {1: "unknown", 2: "dim", 3: "know"}[raw]
                if not rating:
                    return jsonify({"error": "复习评级需要是 认识 / 模糊 / 不认识，或提交测试选项"}), 400
                # Official public methods map to raw 3/2/1 respectively. Do not
                # confuse this with BBCoreEngine.RESULT_ANSWER_* used by learn.
                if raw is None:
                    raw = {"unknown": 1, "dim": 2, "know": 3}[rating]
                step = official_review_step(cur_state, raw)
                attempts = dict(s.get("attempts") or {})
                attempts[wid] = int(attempts.get(wid, 0)) + 1
                queue = list(s["queue"][1:])
                done = list(s.get("done") or [])
                finished_word = bool(step["finished"])
                requeued = bool(step.get("requeue"))
                schedule = None
                if finished_word:
                    schedule = store.complete_review(wid, int(step["quality"]), now, difficulty=word.get("difficulty"))
                    states.pop(wid, None)
                    if wid not in done:
                        done.append(wid)
                else:
                    states[wid] = step["state"]
                    pos = int(step.get("requeue_position") or OFFICIAL_REVIEW_PASS_INSERT_POS)
                    queue.insert(min(pos, len(queue)), wid)
                s.update({
                    "queue": queue, "done": done, "attempts": attempts,
                    "review_states": states, "total": int(s.get("total") or 0),
                })
                finished = not queue
                next_word = pack.get(str(queue[0])) if queue else None
                engine_view = _engine_view(s)
                response = {
                    "correct": rating == "know" if selected_correct is None else selected_correct,
                    "correct_id": wid,
                    "correct_meaning": word.get("short_meaning", ""),
                    "word": word,
                    "rating": rating,
                    "raw_answer": raw,
                    "rating_code": RATING_CODES[rating],
                    "test_mode": int(step.get("test_mode", TEST_MODE_FINISH)),
                    "test_mode_before": test_mode,
                    "attempts": attempts[wid],
                    "requeued": requeued,
                    "finished_word": finished_word,
                    "user_rating": step.get("quality"),
                    "schedule": schedule,
                    "next": engine_view["current"] if next_word else None,
                    "finished": finished,
                    "done_count": len(done),
                    "total": int(s.get("total") or 0),
                    "session": engine_view,
                    "state": state(),
                }
            if finished:
                _clear_engine(mode)
            else:
                _save_engine(s)
            return jsonify(response)

    @app.post("/api/favorite")
    def api_favorite():
        data = request.get_json(silent=True) or {}
        wid = str(data.get("word_id", ""))
        if not pack.get(wid):
            return jsonify({"error": "单词不存在"}), 404
        with lock:
            fav = store.toggle_favorite(wid)
        return jsonify({"favorite": fav, "state": state()})

    @app.post("/api/familiar")
    def api_familiar():
        data = request.get_json(silent=True) or {}
        wid = str(data.get("word_id", ""))
        if not pack.get(wid):
            return jsonify({"error": "单词不存在"}), 404
        with lock:
            store.mark_familiar(wid)
            affected = None
            pref_mode = str(data.get("mode") or "")
            order = ([pref_mode] if pref_mode in ("learn", "review") else []) + [m for m in ("learn", "review") if m != pref_mode]
            for m in order:
                s = _load_engine(m)
                if not s or wid not in (s.get("queue") or []):
                    continue
                queue = [x for x in s["queue"] if x != wid]
                done = list(s.get("done") or [])
                if wid not in done:
                    done.append(wid)
                if m == "learn":
                    levels = dict(s.get("levels") or {})
                    levels.pop(wid, None)
                    buckets = [list(x) for x in (s.get("buckets") or [[], [], [], []])]
                    buckets = [[x for x in b if str(x) != wid] for b in buckets]
                    next_id = official_learn_next(buckets, levels)
                    queue = [next_id] if next_id else []
                    s.update({"buckets": buckets, "levels": levels, "queue": queue})
                s.update({"queue": queue, "done": done})
                affected = _engine_view(s)
                if queue:
                    _save_engine(s)
                else:
                    _clear_engine(m)
                break
            resp = {"ok": True, "familiar": True, "state": state()}
            if affected:
                resp.update({
                    "next": affected["current"], "finished": affected["finished"],
                    "done_count": affected["done_count"], "total": affected["total"],
                })
            return jsonify(resp)

    @app.get("/api/audio/word/<word_id>")
    def api_audio_word(word_id):
        word = pack.get(word_id)
        if not word:
            return jsonify({"error": "词条未找到"}), 404
        accent = normalize_accent(request.args.get("accent"))
        try:
            path, _url = get_word_audio(word, accent)
        except AudioError as exc:
            return jsonify({"error": str(exc), "fallback": "speechSynthesis"}), 502
        resp = send_file(path, mimetype="audio/mpeg", conditional=True, max_age=86400)
        resp.headers["Cache-Control"] = "public, max-age=86400"
        resp.headers["X-Audio-Accent"] = accent
        resp.headers["X-Audio-Source"] = "official-cdn"
        return resp

    @app.get("/api/audio/sentence/<word_id>")
    def api_audio_sentence(word_id):
        word = pack.get(word_id)
        if not word:
            return jsonify({"error": "词条未找到"}), 404
        try:
            index = int(request.args.get("index", "0"))
        except (TypeError, ValueError):
            return jsonify({"error": "例句序号无效"}), 400
        try:
            path, url = get_sentence_audio(word, index=index)
        except AudioError as exc:
            message = str(exc)
            status = 404 if "没有" in message else 502
            return jsonify({"error": message, "fallback": "speechSynthesis"}), status
        resp = send_file(path, mimetype=sentence_audio_mimetype(url), conditional=True, max_age=86400)
        resp.headers["Cache-Control"] = "public, max-age=86400"
        resp.headers["X-Audio-Source"] = "official-cdn"
        resp.headers["X-Audio-Example-Index"] = str(index)
        return resp

    @app.get("/api/word/<word_id>")
    def api_word(word_id: str):
        w = pack.get(word_id)
        if not w:
            return jsonify({"error": "单词不存在"}), 404
        return jsonify(word_payload(w, options=False))

    @app.get("/api/search")
    def api_search():
        q = request.args.get("q", "")
        return jsonify({"query": q, "results": [word_payload(w, options=False) for w in pack.search(q)]})

    @app.get("/api/assist/word")
    def api_assist_word():
        """One word for the auxiliary learning modes (spell/listen/split/...).

        Returns the same word payload as dictionary lookup plus 4-way meaning
        and English-word distractors generated deterministically from the pack.
        No progress is changed by auxiliary practice.
        """
        total = len(pack.words)
        if not total:
            return jsonify({"error": "词包为空"}), 404
        try:
            index = int(request.args.get("index", "0")) % total
        except (TypeError, ValueError):
            index = 0
        w = pack.words[index]
        payload = word_payload(w, options=True)
        payload["word_options"] = pack.word_options_for(w)
        payload["index"] = index
        payload["total"] = total
        return jsonify(payload)

    @app.get("/api/favorites")
    def api_favorites():
        ws = [pack.get(i) for i in store.favorite_ids() if pack.get(i)]
        return jsonify({"results": [word_payload(w, options=False) for w in ws]})

    @app.post("/api/sync")
    def api_sync():
        with lock:
            book = selected_book()
            try:
                result = sync_progress(client, store, pack, book)
                result["state"] = state()
                return jsonify(result)
            except BBDCError as e:
                old = store.get_setting("sync_state") or {}
                if not isinstance(old, dict):
                    old = {}
                old.update({"last_error": e.message, "last_error_at": time.time()})
                store.set_setting("sync_state", old)
                return jsonify({"ok": False, "error": e.message, "code": e.code,
                                "state": state()}), 200
            except Exception as e:
                old = store.get_setting("sync_state") or {}
                if not isinstance(old, dict):
                    old = {}
                old.update({"last_error": str(e), "last_error_at": time.time()})
                store.set_setting("sync_state", old)
                return jsonify({"ok": False, "error": str(e), "state": state()}), 200

    # ------------------------------------------------------- SMS code login
    def normalize_phone(raw: Any) -> str:
        phone = re.sub(r"[\s-]+", "", str(raw or "").strip())
        if phone.startswith("+86"):
            phone = phone[3:]
        elif len(phone) == 13 and phone.startswith("86"):
            phone = phone[2:]
        return phone

    def mask_phone(phone: str) -> str:
        return f"{phone[:3]}****{phone[-4:]}" if len(phone) >= 7 else phone

    @app.post("/api/auth/sms/send")
    def api_auth_sms_send():
        data = request.get_json(silent=True) or {}
        phone = normalize_phone(data.get("phone_number") or data.get("phone"))
        if not re.fullmatch(r"1\d{10}", phone):
            return jsonify({"ok": False, "error": "请输入 11 位手机号"}), 400
        with lock:
            try:
                # Official: POST 2/sms/send/by-login, body phone_number only,
                # user_id omitted, signed with the current guest token/secret.
                client.send_login_sms(phone)
            except BBDCError as e:
                return jsonify({"ok": False, "error": e.message, "code": e.code}), 200
            except Exception as e:
                return jsonify({"ok": False, "error": f"发送验证码失败：{e}"}), 200
        return jsonify({"ok": True, "phone": mask_phone(phone),
                        "message": "官方验证码接口已受理，请查收短信", "state": state()})

    @app.post("/api/auth/sms/login")
    def api_auth_sms_login():
        data = request.get_json(silent=True) or {}
        phone = normalize_phone(data.get("phone_number") or data.get("phone"))
        code = str(data.get("sms_code") or data.get("code") or "").strip()
        if not re.fullmatch(r"1\d{10}", phone):
            return jsonify({"ok": False, "error": "请输入 11 位手机号"}), 400
        if not re.fullmatch(r"\d{6}", code):
            return jsonify({"ok": False, "error": "请输入 6 位验证码"}), 400
        with lock:
            try:
                # Official: POST 2/login/by-sms with phone_number, sms_code,
                # user_id=0 and the guest token. Success must yield a new
                # user session (token/secret and/or user_id) in the body or
                # via v3_security_overwrite=1.
                client.login_by_sms(phone, code)
            except BBDCError as e:
                return jsonify({"ok": False, "error": e.message, "code": e.code}), 200
            except Exception as e:
                return jsonify({"ok": False, "error": f"登录失败：{e}"}), 200
            return jsonify({"ok": True, "message": "手机号登录成功", "state": state()})

    @app.post("/api/session/reset")
    def api_session_reset():
        nonlocal session, client
        with lock:
            session = Session.default_guest()
            session.save()
            client = BBDCClient(session)
            store.reset_progress()
        return jsonify({"ok": True, "state": state()})

    @app.post("/api/session/import")
    def api_session_import():
        nonlocal session, client
        data = request.get_json(silent=True) or {}
        allowed = ["token", "secret", "user_id", "udid", "umid", "device", "channel", "version", "account_name", "label", "phone"]
        new = session.to_dict()
        for k in allowed:
            if k in data and data[k] not in (None, ""):
                new[k] = str(data[k])
        if not new.get("token") or not new.get("secret"):
            return jsonify({"error": "至少需要导入 token 与 secret"}), 400
        with lock:
            session = Session.from_dict(new)
            session.save()
            client = BBDCClient(session)
        return jsonify({"ok": True, "state": state()})

    @app.post("/api/progress/reset")
    def api_progress_reset():
        with lock:
            store.reset_progress()
        return jsonify({"ok": True, "state": state()})

    @app.get("/api/activity")
    def api_activity():
        rows = store.db.execute("SELECT ts,word_id,correct,mode FROM activity ORDER BY id DESC LIMIT 50").fetchall()
        return jsonify({"items": [dict(r) for r in rows]})

    return app


app = create_app()


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", "8765"))
    app.run(host="127.0.0.1", port=port, debug=False, threaded=True)
