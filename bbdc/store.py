from __future__ import annotations

import json
import math
import random
import re
import sqlite3
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

# Probed from the official 5.11.8 LearnUtils / LearnStrategy via JNI:
#   getAllLearnStrategy(false) -> 10, 15, 20, 40, 100  (new-word group sizes)
#   getAllLearnStrategy(true)  -> 5, 10, 15, 20        (review group sizes)
#   createLearnConfigByType(t) -> level1=3, level2=3, level3=4, maxLevel=3
#   getSettingLearnStrategy(false, false) = 1 -> 20 words
#   getSettingLearnStrategy(true, false)  = 3 -> 10 words
#   getReviewDateStrategy() = 0 (all words reviewed next day)
LEARN_GROUP_SIZES = (10, 15, 20, 40, 100)
REVIEW_GROUP_SIZES = (5, 10, 15, 20)
OFFICIAL_LEVEL_SIZES = (3, 3, 4)        # level1_size, level2_size, level3_size
OFFICIAL_LEVEL_GAPS = OFFICIAL_LEVEL_SIZES  # backwards-compatible name
OFFICIAL_MAX_LEVEL = 3                  # maxLevel; correct at the last level finishes the word
DEFAULT_LEARN_GROUP_SIZE = 20
DEFAULT_REVIEW_GROUP_SIZE = 10
DEFAULT_REVIEW_DATE_STRATEGY = 0        # 0=all next day, 1=only missed words next day

# BBCoreEngine.RESULT_ANSWER_* (three self-assessment grades used by review)
RESULT_ANSWER_UNKNOWN = 2
RESULT_ANSWER_KNOW = 1
RESULT_ANSWER_DIM = 3
RATING_BY_CODE = {1: "know", 2: "unknown", 3: "dim"}
RATING_CODES = {"know": RESULT_ANSWER_KNOW, "unknown": RESULT_ANSWER_UNKNOWN, "dim": RESULT_ANSWER_DIM}

# BBWordProcess.PROCESS_STATE_*
PROCESS_STATE_RE_LEARN = 0
PROCESS_STATE_TO_LEARN = 1
PROCESS_STATE_LEARNING = 2
PROCESS_STATE_TO_REVIEW = 3
PROCESS_STATE_REVIEWING = 4
PROCESS_STATE_SPELLING = 8
PROCESS_STATE_FINISH = 9

# Official SuperMemory review schedule recovered by JNI probing of 5.11.8.
# Quality 1 (A) is best, 5 (E) worst.
# First-review A/B depend on LearnUtils.getWordDifficulty(word):
#   d<65 -> A=5, 65..75 -> A=6, 75..85 -> A=7, 85..95 -> A=8, >=95 -> A=9 (days)
#   B = A-1; C=3; D=2 when new EF >= 1.7 else 1; E=1.
# Later reviews: A uses EF interval, B increases the old interval by 1.2x, C
# is 3 * prior review count (min 3), D/E use the EF threshold / 1.
# `speedUpReviewDuration` (probed for every integer 0..300) is only used by
# the old process==0 review branch; normal learned/reviewed words have
# process>0 and use the EF formula. See docs/OFFICIAL_LEARNING_ENGINE.md.
OFFICIAL_FIRST_REVIEW_FALLBACK = {1: 6, 2: 5, 3: 3, 4: 2, 5: 1}
OFFICIAL_REVIEW_EF_DELTA = {1: 0.15, 2: 0.0, 3: -0.25, 4: -0.5, 5: -0.75}
OFFICIAL_REVIEW_EF_MIN = 1.3
OFFICIAL_REVIEW_EF_START = 2.5
OFFICIAL_REVIEW_MAX_DURATION = 90
OFFICIAL_REVIEW_HLR_DURATION = 55
OFFICIAL_REVIEW_FAIL_INSERT_POS = 10
OFFICIAL_REVIEW_PASS_INSERT_POS = 15

# Probed output of SuperMemoryInMemoryImp.speedUpReviewDuration(double).
# Each pair is (maximum difficulty inclusive, interval days); the official
# implementation returns 7 for difficulty < 64 or > 450, and 54 for 99..450.
OFFICIAL_SPEEDUP_RANGES = (
    (63.0, 7), (66.0, 8), (68.0, 9), (69.0, 10), (71.0, 11), (72.0, 12),
    (74.0, 13), (75.0, 14), (76.0, 15), (77.0, 16), (78.0, 17),
    (79.0, 18), (80.0, 19), (81.0, 20), (82.0, 21), (83.0, 22),
    (84.0, 23), (85.0, 25), (86.0, 26), (87.0, 27), (88.0, 29),
    (89.0, 31), (90.0, 32), (91.0, 34), (92.0, 36), (93.0, 38),
    (94.0, 41), (95.0, 43), (96.0, 45), (97.0, 48), (98.0, 51),
    (450.0, 54),
)

# Review test modes in SuperMemoryInMemoryImp.
TEST_MODE_EN_TO_CH = 0
TEST_MODE_MULTIPLE_CHOICE = 1
TEST_MODE_CH_TO_EN = 2
TEST_MODE_FINISH = 3


def official_review_initial_state() -> Dict[str, int]:
    """Per-word review state that survives across a review group.

    Field names mirror BBWordProcess (testMode/r1/r2/cFail/reFail/reSuccess).
    The state machine below was validated against 59,970 transitions probed
    from the official APK (20,015 unfinished transitions and 39,955 finishes).
    """
    return {"test_mode": 0, "r1": 0, "r2": 0, "c_fail": 0, "re_fail": 0, "re_success": 0}


def _official_review_quality(tm: int, r1: int, r2: int, c_fail: int, re_fail: int, raw: int) -> int:
    if tm == 0:
        return 1
    if tm == 1:
        return min(5, 2 + re_fail + (1 if r1 == 1 else 0))
    if re_fail >= 2:
        return 5
    if re_fail == 0:
        return 3 if raw == 2 else 2
    base = 3 + (1 if r1 == 1 else 0)
    if raw == 2 or (r2 == 1 and c_fail > 0):
        return min(5, base + 1)
    return min(5, base)


def official_review_step(state: Optional[Dict[str, Any]], raw: int) -> Dict[str, Any]:
    """Feed one official review answer into SuperMemory's state machine.

    raw: 1 = iDontKnow / unknown, 2 = iMayKnow / dim, 3 = iReallyKnow / know.
    Returns {"finished": bool, "quality": 1..5|None, "state": next state}.
    The finish quality reproduces all probed official finish outcomes; the
    within-session requeue positions are the official constants 10 and 15.
    """
    if raw not in (1, 2, 3):
        raise ValueError("official review raw answer must be 1, 2 or 3")
    st = dict(official_review_initial_state())
    if state:
        st.update({k: int(state.get(k, st[k])) for k in st})
    tm, r1, r2 = int(st["test_mode"]), int(st["r1"]), int(st["r2"])
    c_fail, re_fail, re_success = int(st["c_fail"]), int(st["re_fail"]), int(st["re_success"])

    finish = False
    if raw == 2:
        finish = tm >= 2
    elif raw == 3:
        finish = tm >= 2 or c_fail == 0
    if finish:
        q = _official_review_quality(tm, r1, r2, c_fail, re_fail, raw)
        return {
            "finished": True,
            "quality": q,
            "state": None,
            "requeue_position": None,
            "test_mode": TEST_MODE_FINISH,
            "requeue": False,
        }

    if raw == 1:
        nr1 = 1 if r1 == 0 else r1
        ntm, nr2 = tm, 1
        nc_fail, nre_fail, nre_success = c_fail + 1, re_fail + 1, re_success
        if ntm < 2 and nc_fail >= 3:
            nc_fail = 0
            ntm += 1
            nre_success += 1
    else:
        # raw 2 (dim) or a raw 3 that has been downgraded by previous failures
        ntm = tm + 1
        nr1 = 2 if r1 == 0 else r1
        nr2 = 2
        nc_fail = 0
        nre_fail = re_fail
        nre_success = re_success + 1

    return {
        "finished": False,
        "quality": None,
        "state": {
            "test_mode": ntm, "r1": nr1, "r2": nr2,
            "c_fail": nc_fail, "re_fail": nre_fail, "re_success": nre_success,
        },
        "requeue_position": (
            OFFICIAL_REVIEW_FAIL_INSERT_POS if raw == 1 else OFFICIAL_REVIEW_PASS_INSERT_POS
        ),
        "test_mode": ntm,
        "requeue": True,
    }


def official_first_a_days(difficulty: Optional[float]) -> int:
    """First-review A interval from official LearnUtils.getWordDifficulty.

    Probe boundaries (days): <65=5, 65-75=6, 75-85=7, 85-95=8, >=95=9.
    When the synthetic BBWordProcess had no word, reviewTheWord fell back to
    the 6-day value. Our 200-word pack ships measured official difficulties.
    """
    if difficulty is None:
        return OFFICIAL_FIRST_REVIEW_FALLBACK[1]
    d = float(difficulty)
    if d < 65:
        return 5
    if d < 75:
        return 6
    if d < 85:
        return 7
    if d < 95:
        return 8
    return 9


def _official_d_interval(new_ef: float) -> int:
    # Probed threshold: newEF >= 1.7 -> 2 days, otherwise 1 day.
    return 2 if new_ef >= 1.7 else 1


def official_learn_step(old_level: int, rating: str) -> Dict[str, Any]:
    """Official new-word transition for one answer.

    The official card starts at level 1.  ``iReallyKnow`` promotes 1->2->3 and
    a correct answer at level 3 finishes the word.  ``iDontKnow`` returns the
    word to *level 1* (not level 0) on every layer.  The level queues, not a
    fixed gap, decide when it appears again (see official_learn_next).
    """
    if rating not in ("know", "dim", "unknown"):
        raise ValueError("official learn rating must be know/dim/unknown")
    level = max(1, int(old_level or 1))
    if rating == "know":
        if level >= OFFICIAL_MAX_LEVEL:
            return {"finished": True, "new_level": OFFICIAL_MAX_LEVEL}
        return {"finished": False, "new_level": level + 1}
    # iDontKnow (and the API-only dim fallback) returns to the first layer.
    return {"finished": False, "new_level": 1}


def official_learn_next(buckets: List[List[str]], levels: Dict[str, int]) -> Optional[str]:
    """Pick the next truly-new-word card using the probed official queues.

    ``buckets`` are listLevel0..listLevel3.  level1_size/level2_size/level3_size
    are queue thresholds (3/3/4), not fixed reinsertion gaps:
      - an overflowing level3 (>4) or level2 (>3) is drained first;
      - level1 is the active first-exposure pool;
      - level0 is promoted into level1 so that [current level-1 card] +
        listLevel1 is kept at level1_size (3) while level0 has words.
    On return the chosen word is no longer in a bucket and its level is set.
    """
    if len(buckets) != 4:
        raise ValueError("learn buckets must be level0..level3")
    l0, l1, l2, l3 = buckets
    if len(l3) > OFFICIAL_LEVEL_SIZES[2]:
        wid, source = l3.pop(0), 3
    elif len(l2) > OFFICIAL_LEVEL_SIZES[1]:
        wid, source = l2.pop(0), 2
    elif l1:
        wid, source = l1.pop(0), 1
    elif l0:
        while len(l1) < OFFICIAL_LEVEL_SIZES[0] and l0:
            promoted = l0.pop(0)
            l1.append(promoted)
            levels[str(promoted)] = 1
        wid, source = l1.pop(0), 1
    elif l2:
        wid, source = l2.pop(0), 2
    elif l3:
        wid, source = l3.pop(0), 3
    else:
        return None
    levels[str(wid)] = source
    active_first = len(l1) + (1 if source == 1 else 0)
    while active_first < OFFICIAL_LEVEL_SIZES[0] and l0:
        promoted = l0.pop(0)
        l1.append(promoted)
        levels[str(promoted)] = 1
        active_first += 1
    return str(wid)


def official_learn_apply(buckets: List[List[str]], levels: Dict[str, int], wid: str, rating: str) -> Dict[str, Any]:
    """Apply one official new-word answer and requeue into the correct bucket."""
    wid = str(wid)
    step = official_learn_step(int(levels.get(wid) or 1), rating)
    if step["finished"]:
        levels.pop(wid, None)
    else:
        new_level = int(step["new_level"])
        levels[wid] = new_level
        buckets[new_level].append(wid)
    return step


def official_speedup_duration(difficulty: Optional[float]) -> int:
    """Official process==0 review A speed-up table (days)."""
    if difficulty is None:
        return 7
    d = float(difficulty)
    if d < 64.0 or d > 450.0:
        return 7
    for ceiling, days in OFFICIAL_SPEEDUP_RANGES:
        if d <= ceiling:
            return days
    return 7


def official_review_schedule(
    old_efactor: float, old_duration_days: int, quality: int,
    difficulty: Optional[float] = None, prior_reviews: int = 0,
    process: Optional[int] = None,
) -> Dict[str, Any]:
    """Official SuperMemory interval update, with real word difficulty.

    Validated against the official VMP implementation with real BBWordProcess
    fields (word, duration, durationHistory, answerHistory, resultHistory,
    process, eFactor). See docs/OFFICIAL_LEARNING_ENGINE.md.
    """
    if quality not in OFFICIAL_FIRST_REVIEW_FALLBACK:
        raise ValueError("quality must be 1..5")
    old_ef = float(old_efactor or 0.0)
    if old_ef <= 0:
        old_ef = OFFICIAL_REVIEW_EF_START
    delta = OFFICIAL_REVIEW_EF_DELTA[quality]
    new_ef = max(OFFICIAL_REVIEW_EF_MIN, old_ef + delta)
    old_days = int(old_duration_days or 0)
    prior = max(0, int(prior_reviews or 0))

    if prior == 0:
        # First complete review of a learned word.
        a_days = official_first_a_days(difficulty)
        if quality == 1:
            days = a_days
        elif quality == 2:
            days = max(1, a_days - 1)
        elif quality == 3:
            days = 3
        elif quality == 4:
            days = _official_d_interval(new_ef)
        else:
            days = 1
    else:
        if quality == 1:
            if old_days <= 0:
                days = official_first_a_days(difficulty)
            else:
                candidate = int(math.floor(old_days * new_ef + 0.5))
                if (candidate > OFFICIAL_REVIEW_MAX_DURATION
                        and old_days < OFFICIAL_REVIEW_HLR_DURATION):
                    candidate = old_days + (OFFICIAL_REVIEW_MAX_DURATION - old_days) // 2
                if process is not None and int(process) == 0:
                    candidate = max(candidate, official_speedup_duration(difficulty))
                days = candidate
        elif quality == 2:
            if old_days <= 0:
                days = max(1, official_first_a_days(difficulty) - 1)
            else:
                candidate = int(math.floor(old_days * 1.2 + 0.5))
                if candidate > OFFICIAL_REVIEW_MAX_DURATION:
                    candidate = (old_days + OFFICIAL_REVIEW_MAX_DURATION) // 2
                days = candidate
        elif quality == 3:
            days = 3 * max(1, prior)
        elif quality == 4:
            days = _official_d_interval(new_ef)
        else:
            days = 1
    return {"efactor": new_ef, "interval_days": max(1, int(days)),
            "quality": quality, "grade": "ABCDE"[quality - 1],
            "requeue_position": None, "first_review": prior == 0}


def _day_start(now: float) -> datetime:
    return datetime.combine(datetime.fromtimestamp(now).date(), datetime.min.time())


def _date_start(now: float, days: int) -> float:
    return (_day_start(now) + timedelta(days=days)).timestamp()


def _date_code(ts: float) -> str:
    return datetime.fromtimestamp(ts).strftime("%Y%m%d")


def _date_time_code(ts: float) -> str:
    return datetime.fromtimestamp(ts).strftime("%Y%m%d%H%M%S")


def _ut_code(ts: float) -> str:
    """Official sync record's ``ut`` timestamp format."""
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")


class LocalStore:
    """SQLite store with the official BBDC process fields.

    The official Room/SQLCipher schema stores (among others): state, level,
    process, reviewdate, success, fail, efactor, r1, r2, reFail, reSuccess,
    cFail, learnFrom, learned_time and total_process. This store keeps the same
    field names in snake_case and implements the learning/review state machine
    observed in the official coreengine classes.
    """

    NEW_COLUMNS = {
        "state": "INTEGER NOT NULL DEFAULT 1",
        "level": "INTEGER NOT NULL DEFAULT 0",
        "review_level": "INTEGER NOT NULL DEFAULT 0",
        "process": "INTEGER NOT NULL DEFAULT 0",
        "review_date": "TEXT NOT NULL DEFAULT '20990101'",
        "efactor": "REAL NOT NULL DEFAULT 2.5",
        "r1": "INTEGER NOT NULL DEFAULT 0",
        "r2": "INTEGER NOT NULL DEFAULT 0",
        "re_success": "INTEGER NOT NULL DEFAULT 0",
        "re_fail": "INTEGER NOT NULL DEFAULT 0",
        "c_fail": "INTEGER NOT NULL DEFAULT 0",
        "learned_time": "TEXT NOT NULL DEFAULT '19990101010101'",
        "last_rating": "TEXT NOT NULL DEFAULT ''",
        "duration": "INTEGER NOT NULL DEFAULT 0",
        # Fields needed to round-trip the official bb/user-stat/process wire
        # record. The official client calls these tp/ut/rh/dh/ah/bt/bi/ft.
        "updated_at": "REAL NOT NULL DEFAULT 0",
        "dirty": "INTEGER NOT NULL DEFAULT 0",
        "total_process": "INTEGER NOT NULL DEFAULT 10000",
        "learn_book_id": "INTEGER NOT NULL DEFAULT 843",
        "book_type": "INTEGER NOT NULL DEFAULT 0",
        "learn_feat": "INTEGER NOT NULL DEFAULT 1",
        "zpk": "TEXT NOT NULL DEFAULT ''",
        "freq": "INTEGER NOT NULL DEFAULT 0",
        "result_history": "TEXT NOT NULL DEFAULT ''",
        "duration_history": "TEXT NOT NULL DEFAULT ''",
        "answer_history": "TEXT NOT NULL DEFAULT ''",
        "updatetime": "TEXT NOT NULL DEFAULT ''",
    }

    def __init__(self, db_path: Optional[Path] = None):
        self.path = db_path or (DATA_DIR / "progress.sqlite3")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(self.path), check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self._init()

    def _init(self) -> None:
        self.db.executescript(
            """
            CREATE TABLE IF NOT EXISTS progress(
                word_id TEXT PRIMARY KEY,
                box INTEGER NOT NULL DEFAULT 0,
                due_at REAL NOT NULL DEFAULT 0,
                seen_at REAL NOT NULL DEFAULT 0,
                last_result TEXT NOT NULL DEFAULT '',
                success INTEGER NOT NULL DEFAULT 0,
                fail INTEGER NOT NULL DEFAULT 0,
                favorite INTEGER NOT NULL DEFAULT 0,
                familiar INTEGER NOT NULL DEFAULT 0,
                state INTEGER NOT NULL DEFAULT 1,
                level INTEGER NOT NULL DEFAULT 0,
                review_level INTEGER NOT NULL DEFAULT 0,
                process INTEGER NOT NULL DEFAULT 0,
                review_date TEXT NOT NULL DEFAULT '20990101',
                efactor REAL NOT NULL DEFAULT 2.5,
                r1 INTEGER NOT NULL DEFAULT 0,
                r2 INTEGER NOT NULL DEFAULT 0,
                re_success INTEGER NOT NULL DEFAULT 0,
                re_fail INTEGER NOT NULL DEFAULT 0,
                c_fail INTEGER NOT NULL DEFAULT 0,
                learned_time TEXT NOT NULL DEFAULT '19990101010101',
                last_rating TEXT NOT NULL DEFAULT '',
                duration INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS settings(
                key TEXT PRIMARY KEY, value TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS activity(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts REAL NOT NULL, word_id TEXT, correct INTEGER, mode TEXT
            );
            """
        )
        # Migrate the pre-official local database (it only had the simplified
        # box/due_at columns). Existing seen words become finished-learning
        # words so they stay in the review pool.
        cols = {r["name"] for r in self.db.execute("PRAGMA table_info(progress)").fetchall()}
        added_state = "state" not in cols
        for name, ddl in self.NEW_COLUMNS.items():
            if name not in cols:
                self.db.execute(f"ALTER TABLE progress ADD COLUMN {name} {ddl}")
        if added_state:
            self.db.execute(
                "UPDATE progress SET state=?, level=box, box=CASE WHEN box>0 THEN box ELSE 1 END, "
                "learned_time=CASE WHEN seen_at>0 THEN strftime('%Y%m%d%H%M%S', seen_at, 'unixepoch', 'localtime') ELSE learned_time END "
                "WHERE seen_at>0", (PROCESS_STATE_TO_REVIEW,)
            )
            self.db.execute(
                "UPDATE progress SET review_date=strftime('%Y%m%d', due_at, 'unixepoch', 'localtime') "
                "WHERE seen_at>0 AND due_at>0"
            )
        # Rows written before progress-sync support have no timestamp yet:
        # treat them as local changes so the first sync uploads them.
        self.db.execute(
            "UPDATE progress SET dirty=1 WHERE seen_at>0 AND updated_at=0"
        )
        self.db.execute(
            "UPDATE progress SET updated_at=seen_at, "
            "updatetime=strftime('%Y-%m-%d %H:%M:%S', seen_at, 'unixepoch', 'localtime') "
            "WHERE updated_at=0 AND seen_at>0"
        )
        self.db.commit()

    # -------------------------------------------------------------- settings
    def get_setting(self, key: str, default: Any = None) -> Any:
        row = self.db.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        if not row:
            return default
        try:
            return json.loads(row["value"])
        except Exception:
            return row["value"]

    def set_setting(self, key: str, value: Any) -> None:
        self.db.execute(
            "INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, json.dumps(value, ensure_ascii=False)),
        )
        self.db.commit()

    def delete_setting(self, key: str) -> None:
        self.db.execute("DELETE FROM settings WHERE key=?", (key,))
        self.db.commit()

    # -------------------------------------------------------------- progress
    def get_progress(self, word_id: str) -> Optional[Dict[str, Any]]:
        row = self.db.execute("SELECT * FROM progress WHERE word_id=?", (word_id,)).fetchone()
        return dict(row) if row else None

    def _touch_row(self, word_id: str, now: float) -> Dict[str, Any]:
        p = self.get_progress(word_id)
        if p is None:
            self.db.execute(
                "INSERT INTO progress(word_id, box, seen_at, state, learned_time, "
                "updated_at, dirty, updatetime) VALUES(?,?,?,?,?,?,?,?)",
                (word_id, 0, now, PROCESS_STATE_TO_LEARN, "19990101010101",
                 now, 1, _ut_code(now)),
            )
            self.db.commit()
            return self.get_progress(word_id)  # type: ignore[return-value]
        if not p.get("seen_at"):
            self.db.execute(
                "UPDATE progress SET seen_at=?, updated_at=?, dirty=1, updatetime=? WHERE word_id=?",
                (now, now, _ut_code(now), word_id),
            )
            self.db.commit()
        return self.get_progress(word_id)  # type: ignore[return-value]

    def _log_activity(self, word_id: str, correct: bool, mode: str, now: float) -> None:
        self.db.execute(
            "INSERT INTO activity(ts,word_id,correct,mode) VALUES(?,?,?,?)",
            (now, word_id, 1 if correct else 0, mode),
        )

    @staticmethod
    def _question_steps(gaps: Iterable[int]) -> List[int]:
        return list(gaps)

    def record_learning_attempt(
        self, word_id: str, rating: str, correct: bool, now: float, *,
        new_level: int, finished: bool = False, had_error: bool = False,
        review_date_strategy: int = DEFAULT_REVIEW_DATE_STRATEGY,
    ) -> Dict[str, Any]:
        """Persist one answer from the Leitner new-word queue.

        ``rating`` is know/unknown/dim (the engine's RESULT_ANSWER_*). While a
        word is still in the group it stays PROCESS_STATE_LEARNING; only the
        answer that reaches maxLevel marks it TO_REVIEW and schedulues the
        official next-day review (or, under strategy 1, only missed words
        get the next-day slot).
        """
        p = self._touch_row(word_id, now)
        process = int(p.get("process", 0)) + 1
        success = int(p.get("success", 0)) + (1 if correct else 0)
        fail = int(p.get("fail", 0)) + (0 if correct else 1)
        c_fail = int(p.get("c_fail", 0)) + (1 if rating == "unknown" else 0)
        self.db.execute(
            "UPDATE progress SET seen_at=?, state=?, level=?, box=?, process=?, success=?, fail=?, c_fail=?, "
            "last_result=?, last_rating=?, updated_at=?, dirty=1, updatetime=? WHERE word_id=?",
            (now, PROCESS_STATE_LEARNING, new_level, new_level, process, success, fail, c_fail,
             rating, rating, now, _ut_code(now), word_id),
        )
        self._log_activity(word_id, correct, "learn", now)
        if finished:
            # level3_size=4 is the gap before the final recall; reaching
            # maxLevel=3 and answering it correctly finishes the word.
            days = 1 if (review_date_strategy == 0 or had_error) else 2
            due = _date_start(now, days)
            self.db.execute(
                "UPDATE progress SET state=?, level=?, box=?, learned_time=?, review_level=0, "
                "review_date=?, due_at=?, r1=0, r2=0, re_success=0, re_fail=0, last_result=? WHERE word_id=?",
                (PROCESS_STATE_TO_REVIEW, new_level, max(1, new_level), _date_time_code(now),
                 _date_code(due), due, "learned", word_id),
            )
        self.db.commit()
        return self.get_progress(word_id)  # type: ignore[return-value]

    def complete_review(self, word_id: str, quality: int, now: float,
                        difficulty: Optional[float] = None) -> Dict[str, Any]:
        """Persist a finished official SuperMemory review.

        ``difficulty`` is the official LearnUtils.getWordDifficulty value for
        the word (needed for first-review A/B and EF threshold checks).
        ``review_level`` is the count of prior completed reviews, matching the
        official resultHistory length (excluding the leading X). Counters used
        by the within-group test modes reset only when the word finishes.
        """
        p = self._touch_row(word_id, now)
        old_ef = float(p.get("efactor") or OFFICIAL_REVIEW_EF_START)
        old_days = int(p.get("duration") or 0)
        old_review_level = int(p.get("review_level", 0))
        old_process = int(p.get("process", 0))
        sched = official_review_schedule(
            old_ef, old_days, int(quality), difficulty=difficulty,
            prior_reviews=old_review_level, process=old_process,
        )
        days = int(sched["interval_days"])
        due = _date_start(now, days)
        old_success = int(p.get("success", 0))
        old_fail = int(p.get("fail", 0))
        old_box = int(p.get("box", 0))
        grade = sched["grade"]
        success = old_success + (1 if quality <= 3 else 0)
        fail = old_fail + (1 if quality >= 4 else 0)
        self.db.execute(
            "UPDATE progress SET seen_at=?, state=?, process=?, box=?, success=?, fail=?, "
            "c_fail=0, re_success=0, re_fail=0, review_level=?, review_date=?, due_at=?, "
            "efactor=?, duration=?, r1=0, r2=0, last_result=?, last_rating=?, "
            "updated_at=?, dirty=1, updatetime=? WHERE word_id=?",
            (now, PROCESS_STATE_TO_REVIEW, old_process + 1, max(1, min(7, old_box + 1)),
             success, fail, old_review_level + 1, _date_code(due), due,
             sched["efactor"], days, "review_finished", grade, now, _ut_code(now), word_id),
        )
        self._log_activity(word_id, quality <= 3, "review", now)
        self.db.commit()
        return {
            **sched,
            "userRating": int(quality),
            "duration": days,
            "interval_days": days,
            "due_at": due,
            "review_date": _date_code(due),
            "efactor": sched["efactor"],
            "previous_interval_days": old_days,
            "state": PROCESS_STATE_TO_REVIEW,
        }

    def toggle_favorite(self, word_id: str) -> bool:
        p = self.get_progress(word_id)
        if p is None:
            fav = 1
            self.db.execute(
                "INSERT INTO progress(word_id, favorite) VALUES(?,?)", (word_id, fav)
            )
        else:
            fav = 0 if p.get("favorite") else 1
            self.db.execute("UPDATE progress SET favorite=? WHERE word_id=?", (fav, word_id))
        self.db.commit()
        return bool(fav)

    def mark_familiar(self, word_id: str, now: Optional[float] = None) -> None:
        """Official SuperMemory ``tooEasy`` shortcut.

        Probed through SuperMemoryInMemoryImp.tooEasy(): the current word is
        moved from listReview to listTooEasy/listAlreadyReviewd and its state
        becomes 9 (PROCESS_STATE_FINISH). It is not given an invented long
        interval or a new day schedule; it simply leaves the review queue.
        The learned row keeps it in history (and familiar flag for this web
        client's counters).
        """
        now = now if now is not None else time.time()
        p = self.get_progress(word_id)
        if p is None:
            self.db.execute(
                "INSERT INTO progress(word_id, box, due_at, seen_at, state, level, review_level, "
                "familiar, last_result, learned_time, review_date, updated_at, dirty, updatetime) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (word_id, 0, 0, now, 9, 0, 0, 1, "familiar",
                 _date_time_code(now), _date_code(now), now, 1, _ut_code(now)),
            )
        else:
            self.db.execute(
                "UPDATE progress SET state=9, familiar=1, seen_at=?, last_result='familiar', "
                "learned_time=CASE WHEN seen_at>0 AND learned_time!='' AND learned_time!='19990101010101' "
                "THEN learned_time ELSE ? END, updated_at=?, dirty=1, updatetime=? WHERE word_id=?",
                (now, _date_time_code(now), now, _ut_code(now), word_id),
            )
        self._log_activity(word_id, True, "familiar", now)
        self.db.commit()

    def migrate_progress_between_packs(self, old_pack: Any, new_pack: Any) -> None:
        """Re-key local progress by the global word_id when switching books.

        Official progress is keyed by word_id, while local pack IDs include
        the book code. Shared words carry their progress across books; words
        absent from the new book stay untouched for switching back.
        """
        old_by_wid = {
            int(w["word_id"]): w for w in old_pack.words
            if w.get("word_id") is not None
        }
        new_by_wid = {
            int(w["word_id"]): w for w in new_pack.words
            if w.get("word_id") is not None
        }
        for wid, old_w in old_by_wid.items():
            new_w = new_by_wid.get(wid)
            if not new_w:
                continue
            old_id = old_w.get("id")
            new_id = new_w.get("id")
            if not old_id or not new_id or old_id == new_id:
                continue
            old_row = self.get_progress(old_id)
            if not old_row:
                continue
            target = self.get_progress(new_id)
            if target is None:
                self.db.execute("UPDATE progress SET word_id=? WHERE word_id=?", (new_id, old_id))
            elif int(old_row.get("seen_at") or 0) > int(target.get("seen_at") or 0):
                self.db.execute("DELETE FROM progress WHERE word_id=?", (new_id,))
                self.db.execute("UPDATE progress SET word_id=? WHERE word_id=?", (new_id, old_id))
            else:
                self.db.execute("DELETE FROM progress WHERE word_id=?", (old_id,))
            self.db.execute("UPDATE activity SET word_id=? WHERE word_id=?", (new_id, old_id))
        self.db.commit()

    def progress_rows(self, dirty_only: bool = False) -> List[Dict[str, Any]]:
        """Rows for the official word-process sync endpoint."""
        sql = "SELECT * FROM progress"
        if dirty_only:
            sql += " WHERE dirty=1"
        sql += " ORDER BY word_id"
        return [dict(r) for r in self.db.execute(sql).fetchall()]

    def mark_progress_clean(self, word_ids: Iterable[str]) -> None:
        ids = [str(x) for x in word_ids]
        if not ids:
            return
        marks = ",".join("?" for _ in ids)
        self.db.execute(
            f"UPDATE progress SET dirty=0 WHERE word_id IN ({marks})", ids
        )
        self.db.commit()

    def reset_progress(self) -> None:
        self.db.executescript("DELETE FROM progress; DELETE FROM activity;")
        self.db.commit()

    def pack_stats(self, pack: Any, now: Optional[float] = None) -> Dict[str, int]:
        """Stats restricted to words present in the currently selected pack."""
        now = now if now is not None else time.time()
        allowed = {w["id"] for w in pack.words}
        rows = self.db.execute("SELECT * FROM progress").fetchall()
        learned = due = favorites = familiar = in_progress = 0
        for r in rows:
            if r["word_id"] not in allowed:
                continue
            if int(r["favorite"] or 0):
                favorites += 1
            if int(r["familiar"] or 0):
                familiar += 1
            if int(r["seen_at"] or 0) > 0:
                state = int(r["state"] or 0)
                if state >= 3:
                    learned += 1
                if state in (3, 4) and float(r["due_at"] or 0) <= now:
                    due += 1
                if state in (1, 2):
                    in_progress += 1
        return {"total": len(pack.words), "learned": learned, "due": due,
                "favorites": favorites, "familiar": familiar, "in_progress": in_progress}

    def stats(self, total_words: int, now: Optional[float] = None) -> Dict[str, int]:
        now = now if now is not None else time.time()
        learned = self.db.execute(
            "SELECT COUNT(*) c FROM progress WHERE seen_at>0 AND (state>=3 OR familiar=1)"
        ).fetchone()["c"]
        due = self.db.execute(
            "SELECT COUNT(*) c FROM progress WHERE seen_at>0 AND state IN (3,4) AND due_at<=?", (now,)
        ).fetchone()["c"]
        favorites = self.db.execute("SELECT COUNT(*) c FROM progress WHERE favorite=1").fetchone()["c"]
        familiar = self.db.execute("SELECT COUNT(*) c FROM progress WHERE familiar=1").fetchone()["c"]
        in_progress = self.db.execute(
            "SELECT COUNT(*) c FROM progress WHERE seen_at>0 AND state IN (1,2)"
        ).fetchone()["c"]
        return {"total": total_words, "learned": learned, "due": due,
                "favorites": favorites, "familiar": familiar, "in_progress": in_progress}

    def learned_ids(self) -> List[str]:
        return [r["word_id"] for r in self.db.execute(
            "SELECT word_id FROM progress WHERE seen_at>0 AND (state>=3 OR familiar=1) ORDER BY seen_at"
        )]

    def new_word_ids(self, all_ids: Iterable[str]) -> List[str]:
        rows = {r["word_id"]: int(r["state"]) for r in self.db.execute(
            "SELECT word_id, state FROM progress"
        )}
        return [str(w) for w in all_ids if rows.get(str(w), PROCESS_STATE_TO_LEARN) < 3]

    def favorite_ids(self) -> List[str]:
        return [r["word_id"] for r in self.db.execute(
            "SELECT word_id FROM progress WHERE favorite=1 ORDER BY seen_at DESC"
        )]

    def review_ids(self, include_early: bool = False, now: Optional[float] = None) -> List[str]:
        now = now if now is not None else time.time()
        if include_early:
            return [r["word_id"] for r in self.db.execute(
                "SELECT word_id FROM progress WHERE seen_at>0 AND state IN (3,4) ORDER BY due_at ASC"
            )]
        return [r["word_id"] for r in self.db.execute(
            "SELECT word_id FROM progress WHERE seen_at>0 AND state IN (3,4) AND due_at<=? "
            "ORDER BY due_at ASC", (now,)
        )]

    # -------------------------------------------------------------- activity
    WEEKDAYS = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]

    def weekly_activity(self, days: int = 7, now: Optional[float] = None) -> List[Dict[str, Any]]:
        """Return one bucket per local calendar day, oldest first, including empty days."""
        now = now if now is not None else time.time()
        today = datetime.fromtimestamp(now).date()
        start = today - timedelta(days=days - 1)
        start_ts = datetime.combine(start, datetime.min.time()).timestamp()
        buckets = {
            (start + timedelta(days=i)).isoformat(): {"date": (start + timedelta(days=i)).isoformat(),
                "weekday": self.WEEKDAYS[(start + timedelta(days=i)).weekday()], "count": 0, "correct": 0}
            for i in range(days)
        }
        rows = self.db.execute(
            "SELECT ts, correct FROM activity WHERE ts >= ? AND ts <= ?", (start_ts, now + 1)
        ).fetchall()
        for r in rows:
            key = datetime.fromtimestamp(r["ts"]).date().isoformat()
            if key in buckets:
                buckets[key]["count"] += 1
                buckets[key]["correct"] += 1 if r["correct"] else 0
        return list(buckets.values())

    def today_learned(self, now: Optional[float] = None) -> int:
        """Distinct finished words whose progress was touched today."""
        now = now if now is not None else time.time()
        start = datetime.combine(datetime.fromtimestamp(now).date(), datetime.min.time()).timestamp()
        row = self.db.execute(
            "SELECT COUNT(DISTINCT word_id) c FROM progress WHERE seen_at >= ? AND seen_at <= ? "
            "AND (state>=3 OR familiar=1)", (start, now + 1)
        ).fetchone()
        return int(row["c"]) if row else 0

    def streak(self, now: Optional[float] = None) -> int:
        """Consecutive study days, anchored at today (or yesterday when today is still empty)."""
        now = now if now is not None else time.time()
        today = datetime.fromtimestamp(now).date()
        rows = self.db.execute("SELECT DISTINCT ts FROM activity").fetchall()
        active = {datetime.fromtimestamp(r["ts"]).date() for r in rows}
        if not active:
            return 0
        cursor = today if today in active else (today - timedelta(days=1) if (today - timedelta(days=1)) in active else None)
        if cursor is None:
            return 0
        count = 0
        while cursor in active:
            count += 1
            cursor -= timedelta(days=1)
        return count



class WordPack:
    def __init__(self, data: Dict[str, Any]):
        self.data = data
        self.name = data.get("pack_name", "CET4")
        self.source = data.get("source", "")
        self.words: List[Dict[str, Any]] = data.get("words", [])
        self.by_id = {w["id"]: w for w in self.words}
        self.chapters: List[Dict[str, Any]] = data.get("chapters", [])
        self.book: Dict[str, Any] = data.get("book", {})
        self.word_prefix = str(self.book.get("code") or "hzbcet4").lower() + "-"

    def chapter_ids(self, chapter_id: Any) -> List[str]:
        """Return unique word ids for a chapter, preserving official order."""
        try:
            cid = int(chapter_id)
        except (TypeError, ValueError):
            return []
        out: List[str] = []
        seen = set()
        for c in self.chapters:
            if int(c.get("chapter_id", -1)) == cid or int(c.get("id", -1)) == cid:
                for wid in c.get("word_ids", []):
                    key = f"{self.word_prefix}{wid}"
                    if key in self.by_id and key not in seen:
                        seen.add(key)
                        out.append(key)
        return out

    def chapters_view(self) -> List[Dict[str, Any]]:
        return [
            {
                "id": c.get("id"),
                "chapter_id": c.get("chapter_id"),
                "name": c.get("name", ""),
                "word_count": len(c.get("word_ids", [])),
                "unique_word_count": len({f"{self.word_prefix}{x}" for x in c.get("word_ids", [])}),
            }
            for c in self.chapters
        ]

    @classmethod
    def load(cls, path: Optional[Path] = None) -> "WordPack":
        return cls(json.loads((path or (DATA_DIR / "words.json")).read_text(encoding="utf-8")))

    def get(self, word_id: str) -> Optional[Dict[str, Any]]:
        return self.by_id.get(word_id)

    @staticmethod
    def _split_pos(meaning: str) -> tuple[str, str]:
        m = re.match(r"^([a-z]+\.)\s*(.*)$", meaning or "", re.I)
        return (m.group(1), m.group(2)) if m else ("", meaning or "")

    def options_for(self, word: Dict[str, Any], rng: random.Random | None = None) -> List[Dict[str, str]]:
        rng = rng or random.Random(word["id"])
        others = [w for w in self.words if w["id"] != word["id"] and w.get("short_meaning")]
        rng.shuffle(others)
        pos, meaning = self._split_pos(word["short_meaning"])
        opts = [{"id": word["id"], "pos": pos, "meaning": meaning}]
        for o in others:
            if len(opts) >= 4:
                break
            if o["short_meaning"] == word["short_meaning"]:
                continue
            p, m = self._split_pos(o["short_meaning"])
            opts.append({"id": o["id"], "pos": p, "meaning": m})
        rng.shuffle(opts)
        return opts

    def word_options_for(self, word: Dict[str, Any]) -> List[Dict[str, str]]:
        """English-word choices for the official CH->EN review test mode."""
        rng = random.Random(word["id"] + ":word")
        others = [w for w in self.words if w["id"] != word["id"] and w.get("word")]
        rng.shuffle(others)
        opts = [{"id": word["id"], "word": word["word"], "phonetic": word.get("phonetic", "")}]
        for o in others:
            if len(opts) >= 4:
                break
            if o["word"].lower() == word["word"].lower():
                continue
            opts.append({"id": o["id"], "word": o["word"], "phonetic": o.get("phonetic", "")})
        rng.shuffle(opts)
        return opts

    def search(self, query: str, limit: int = 30) -> List[Dict[str, Any]]:
        q = (query or "").strip().lower()
        if not q:
            return self.words[:limit]
        out = []
        for w in self.words:
            hay = (w["word"] + " " + " ".join(w.get("translation_lines", []))).lower()
            if q in hay or hay.startswith(q):
                out.append(w)
        out.sort(key=lambda w: (0 if w["word"].lower().startswith(q) else 1, w["word"]))
        return out[:limit]
