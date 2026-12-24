from datetime import datetime, timedelta

from bbdc.store import (
    official_learn_next, official_learn_apply,
    LocalStore, OFFICIAL_LEVEL_GAPS, PROCESS_STATE_LEARNING,
    PROCESS_STATE_REVIEWING, PROCESS_STATE_TO_REVIEW, WordPack,
    official_review_initial_state, official_review_step, official_review_schedule,
    official_first_a_days, official_speedup_duration, official_learn_step,
)


def _finish_learning(store, word_id, now, had_error=False, strategy=0):
    store.record_learning_attempt(
        word_id, "unknown" if had_error else "know", not had_error, now,
        new_level=0, finished=False,
    )
    return store.record_learning_attempt(
        word_id, "know", True, now, new_level=3, finished=True,
        had_error=had_error, review_date_strategy=strategy,
    )


def test_official_engine_learning_to_next_day_review(tmp_path):
    store = LocalStore(tmp_path / "p.sqlite3")
    pack = WordPack.load()
    w = pack.words[0]
    assert OFFICIAL_LEVEL_GAPS == (3, 3, 4)
    assert store.stats(len(pack.words))["learned"] == 0

    p = store.record_learning_attempt(w["id"], "unknown", False, 1000, new_level=0)
    assert p["state"] == PROCESS_STATE_LEARNING
    assert p["c_fail"] == 1 and p["fail"] == 1
    assert store.stats(len(pack.words), now=1000)["learned"] == 0
    assert store.stats(len(pack.words), now=1000)["in_progress"] == 1

    p = store.record_learning_attempt(
        w["id"], "know", True, 1000, new_level=3, finished=True,
        had_error=False, review_date_strategy=0,
    )
    assert p["state"] == PROCESS_STATE_TO_REVIEW
    assert p["review_level"] == 0
    assert p["review_date"] == (datetime.fromtimestamp(1000).date() + timedelta(days=1)).strftime("%Y%m%d")
    # Default strategy 0 is the official "all new words reviewed next day".
    st = store.stats(len(pack.words), now=1000)
    assert st["learned"] == 1 and st["due"] == 0
    assert w["id"] not in store.review_ids(now=1000)
    tomorrow = (datetime.fromtimestamp(1000) + timedelta(days=1)).timestamp() + 60
    assert w["id"] in store.review_ids(now=tomorrow)
    later = tomorrow + 60
    assert store.stats(len(pack.words), now=later)["due"] == 1

    # Only-missed-next-day strategy: a clean word is not scheduled tomorrow.
    w2 = pack.words[1]
    p2 = _finish_learning(store, w2["id"], 1000, had_error=False, strategy=1)
    assert p2["review_date"] == (datetime.fromtimestamp(1000).date() + timedelta(days=2)).strftime("%Y%m%d")
    w3 = pack.words[2]
    p3 = _finish_learning(store, w3["id"], 1000, had_error=True, strategy=1)
    assert p3["review_date"] == (datetime.fromtimestamp(1000).date() + timedelta(days=1)).strftime("%Y%m%d")


def test_official_review_grading_state_machine():
    init = official_review_initial_state()

    def feed(raws):
        state = init
        res = None
        for raw in raws:
            res = official_review_step(state, raw)
            if res["finished"]:
                return res
            state = res["state"]
        return res

    # 1. know on a clean word finishes at quality 1 (A), 6 days.
    st = feed([3])
    assert st["finished"] is True and st["quality"] == 1
    assert official_review_schedule(2.5, 0, 1)["interval_days"] == 6

    # 2. dim -> know finishes quality 2 (B), first interval 5 days.
    st = official_review_step(init, 2)
    assert st["finished"] is False and st["test_mode"] == 1
    assert st["requeue_position"] == 15
    st2 = official_review_step(st["state"], 3)
    assert st2["finished"] is True and st2["quality"] == 2
    assert official_review_schedule(2.5, 0, 2)["interval_days"] == 5

    # 3. three dims finish quality 3 (C), 3 days.
    st = feed([2, 2, 2])
    assert st["finished"] is True and st["quality"] == 3
    assert official_review_schedule(2.5, 0, 3)["interval_days"] == 3
    # 4. unknown, dim, know -> quality 4 (D), 2 days.
    st = feed([1, 2, 3])
    assert st["finished"] is True and st["quality"] == 4
    assert official_review_schedule(2.5, 0, 4)["interval_days"] == 2
    # 5. three unknowns then know -> quality 5 (E), 1 day.
    st = feed([1, 1, 1, 3])
    assert st["finished"] is True and st["quality"] == 5
    assert official_review_schedule(2.5, 0, 5)["interval_days"] == 1

    # Unknown alone is requeued at official FAIL_INSERT_POS=10.
    st = official_review_step(init, 1)
    assert st["finished"] is False and st["requeue_position"] == 10 and st["state"]["test_mode"] == 0


def test_official_review_interval_ladder_from_apk():
    # Probed repeated A reviews: 6, 17, 50, 70, 227, 772 days.
    ef, days = 2.5, 0
    ladder = []
    for i in range(6):
        sched = official_review_schedule(ef, days, 1, difficulty=None, prior_reviews=i)
        ef, days = sched["efactor"], sched["interval_days"]
        ladder.append(days)
    assert ladder == [6, 17, 50, 70, 227, 772]
    # The probing branch: 50 days + EF 3.1 would be 155, but 50<55 and the
    # official result >90, so it becomes 50 + (90-50)//2 = 70.
    assert official_review_schedule(2.95, 50, 1, prior_reviews=1)["interval_days"] == 70
    assert official_review_schedule(2.95, 54, 1, prior_reviews=1)["interval_days"] == 72
    # EF is floored at 1.3 and quality E is -0.75.
    sched = official_review_schedule(1.3, 10, 5, prior_reviews=1)
    assert sched["efactor"] == 1.3


def test_official_review_persist_only_when_word_finishes(tmp_path):
    store = LocalStore(tmp_path / "p.sqlite3")
    pack = WordPack.load()
    w = pack.words[0]
    now = 1_800_000_000.0
    _finish_learning(store, w["id"], now)
    review_ts = now + 86400 + 60

    info = store.complete_review(w["id"], 1, review_ts, difficulty=w["difficulty"])
    assert info["userRating"] == 1 and info["grade"] == "A"
    # abandon has official difficulty 90.71 -> first A interval = 8 days.
    assert info["duration"] == 8 and info["interval_days"] == 8
    assert abs(info["efactor"] - 2.65) < 1e-9
    p = store.get_progress(w["id"])
    assert p["state"] == PROCESS_STATE_TO_REVIEW
    assert p["duration"] == 8 and p["r1"] == 0 and p["r2"] == 0
    assert p["c_fail"] == 0 and p["re_fail"] == 0 and p["re_success"] == 0
    assert p["review_date"] == info["review_date"]
    assert w["id"] not in store.review_ids(now=review_ts)
    due_ts = info["due_at"] + 120
    assert w["id"] in store.review_ids(now=due_ts)

    # familiar and favorite helpers preserve the row
    store.mark_familiar(w["id"], now=due_ts)
    p = store.get_progress(w["id"])
    assert p["familiar"] == 1 and p["state"] == 9
    assert w["id"] not in store.review_ids(now=due_ts)
    assert store.stats(len(pack.words), now=due_ts)["due"] == 0
    assert store.toggle_favorite(w["id"]) is True
    assert store.toggle_favorite(w["id"]) is False


def test_official_review_real_word_difficulty_rules():
    # Official first-review A depends on LearnUtils.getWordDifficulty.
    assert official_first_a_days(60) == 5
    assert official_first_a_days(64.99) == 5
    assert official_first_a_days(65) == 6
    assert official_first_a_days(74.99) == 6
    assert official_first_a_days(75) == 7
    assert official_first_a_days(85) == 8
    assert official_first_a_days(94.99) == 8
    assert official_first_a_days(95) == 9
    assert official_first_a_days(90.71) == 8
    assert official_first_a_days(67.43) == 6
    assert official_first_a_days(99.41) == 9

    # abandon (90.71): first A=8, B=7, C=3, D=2, E=1.
    assert official_review_schedule(2.5, 0, 1, difficulty=90.71, prior_reviews=0)["interval_days"] == 8
    assert official_review_schedule(2.5, 0, 2, difficulty=90.71, prior_reviews=0)["interval_days"] == 7
    assert official_review_schedule(2.5, 0, 3, difficulty=90.71, prior_reviews=0)["interval_days"] == 3
    assert official_review_schedule(2.5, 0, 4, difficulty=90.71, prior_reviews=0)["interval_days"] == 2
    assert official_review_schedule(2.5, 0, 5, difficulty=90.71, prior_reviews=0)["interval_days"] == 1

    # First review uses newEF >= 1.7 for D: old 2.0 -> new 1.5 => 1 day.
    assert official_review_schedule(2.0, 0, 4, difficulty=90.71, prior_reviews=0)["interval_days"] == 1

    # Subsequent A: official 8 -> 22 -> 65 with EF +.15 per A.
    first = official_review_schedule(2.5, 0, 1, difficulty=90.71, prior_reviews=0)
    second = official_review_schedule(first["efactor"], first["interval_days"], 1,
                                      difficulty=90.71, prior_reviews=1)
    third = official_review_schedule(second["efactor"], second["interval_days"], 1,
                                     difficulty=90.71, prior_reviews=2)
    assert [first["interval_days"], second["interval_days"], third["interval_days"]] == [8, 22, 65]

    # Subsequent B: round(old*1.2), and >90 -> floor((old+90)/2).
    assert official_review_schedule(2.65, 8, 2, difficulty=90.71, prior_reviews=1)["interval_days"] == 10
    assert official_review_schedule(2.8, 22, 2, difficulty=90.71, prior_reviews=2)["interval_days"] == 26
    assert official_review_schedule(2.8, 65, 2, difficulty=90.71, prior_reviews=2)["interval_days"] == 78
    assert official_review_schedule(2.8, 74, 2, difficulty=90.71, prior_reviews=2)["interval_days"] == 89
    assert official_review_schedule(2.8, 75, 2, difficulty=90.71, prior_reviews=2)["interval_days"] == 90
    assert official_review_schedule(2.8, 76, 2, difficulty=90.71, prior_reviews=2)["interval_days"] == 83
    assert official_review_schedule(2.8, 80, 2, difficulty=90.71, prior_reviews=2)["interval_days"] == 85
    assert official_review_schedule(2.8, 100, 2, difficulty=90.71, prior_reviews=2)["interval_days"] == 95
    assert official_review_schedule(2.8, 201, 2, difficulty=90.71, prior_reviews=2)["interval_days"] == 145

    # Subsequent C is 3 * prior review count (minimum 3); D/E depend only on EF.
    assert official_review_schedule(2.8, 22, 3, difficulty=90.71, prior_reviews=1)["interval_days"] == 3
    assert official_review_schedule(2.8, 22, 3, difficulty=90.71, prior_reviews=2)["interval_days"] == 6
    assert official_review_schedule(2.8, 22, 3, difficulty=90.71, prior_reviews=5)["interval_days"] == 15
    assert official_review_schedule(2.8, 22, 3, difficulty=90.71, prior_reviews=20)["interval_days"] == 60
    assert official_review_schedule(2.0, 22, 4, difficulty=90.71, prior_reviews=2)["interval_days"] == 1
    assert official_review_schedule(2.4, 22, 4, difficulty=90.71, prior_reviews=2)["interval_days"] == 2
    assert official_review_schedule(2.8, 22, 5, difficulty=90.71, prior_reviews=2)["interval_days"] == 1


def test_complete_review_uses_prior_review_count_and_difficulty(tmp_path):
    store = LocalStore(tmp_path / "p.sqlite3")
    pack = WordPack.load()
    w = pack.search("abandon")[0]
    now = 1_800_000_000.0
    _finish_learning(store, w["id"], now)
    # first A: difficulty 90.71 -> 8 days; review_level counts finished reviews.
    r1 = store.complete_review(w["id"], 1, now + 86400, difficulty=w["difficulty"])
    assert r1["interval_days"] == 8 and r1["first_review"] is True
    p1 = store.get_progress(w["id"])
    assert p1["review_level"] == 1 and p1["duration"] == 8 and abs(p1["efactor"] - 2.65) < 1e-9
    # second A: round(8*2.8) = 22; not the fallback 6/17 ladder.
    r2 = store.complete_review(w["id"], 1, now + 86400 * 9, difficulty=w["difficulty"])
    assert r2["interval_days"] == 22 and r2["first_review"] is False
    p2 = store.get_progress(w["id"])
    assert p2["review_level"] == 2 and p2["duration"] == 22 and abs(p2["efactor"] - 2.8) < 1e-9
    # third A: round(22*2.95) = 65.
    r3 = store.complete_review(w["id"], 1, now + 86400 * 32, difficulty=w["difficulty"])
    assert r3["interval_days"] == 65 and r3["first_review"] is False
    p3 = store.get_progress(w["id"])
    assert p3["review_level"] == 3 and p3["duration"] == 65
    # second-review B (dim then know) would use round(old*1.2), not EF.
    r4 = store.complete_review(w["id"], 2, now + 86400 * 100, difficulty=w["difficulty"])
    assert r4["interval_days"] == 78  # round(65*1.2) = 78


def test_word_pack_has_official_difficulties():
    pack = WordPack.load()
    by_word = {w["word"]: w for w in pack.words}
    assert by_word["abandon"]["difficulty"] == 90.71
    assert by_word["ability"]["difficulty"] == 93.27
    assert len([w for w in pack.words if "difficulty" in w]) == len(pack.words)


def test_word_pack_options_and_search():
    pack = WordPack.load()
    w = pack.search("abandon")[0]
    opts = pack.options_for(w)
    assert len(opts) == 4 and any(o["id"] == w["id"] for o in opts)
    assert len({o["meaning"] for o in opts}) == 4
    assert all(o["pos"] for o in opts)  # official four-choice shows part of speech
    assert all(not o["meaning"].startswith("{{") for o in opts)
    assert pack.search("放弃")  # Chinese gloss search works


def test_weekly_activity_and_streak(tmp_path):
    store = LocalStore(tmp_path / "p.sqlite3")
    pack = WordPack.load()
    now = 1_800_000_000.0
    for i, day_offset in enumerate((2, 1, 0)):
        for j in range(i + 1):
            _finish_learning(store, pack.words[j]["id"], now - day_offset * 86400)
    weekly = store.weekly_activity(7, now=now)
    assert len(weekly) == 7
    assert weekly[-1]["count"] >= 3
    assert weekly[-2]["count"] >= 2
    assert weekly[-3]["count"] >= 1
    assert store.streak(now=now) == 3
    assert store.today_learned(now=now) >= 3
    store.reset_progress()
    assert store.streak(now=now) == 0


def test_process_zero_speedup_branch():
    # Official SuperMemoryInMemoryImp.speedUpReviewDuration probe values.
    assert official_speedup_duration(0) == 7
    assert official_speedup_duration(63) == 7
    assert official_speedup_duration(64) == 8
    assert official_speedup_duration(70) == 11
    assert official_speedup_duration(90.71) == 34
    assert official_speedup_duration(99) == 54
    assert official_speedup_duration(450) == 54
    assert official_speedup_duration(451) == 7
    # process==0 old branch: A = max(EF formula, speedUp(difficulty)).
    s0 = official_review_schedule(2.5, 6, 1, difficulty=90.71, prior_reviews=1, process=0)
    s1 = official_review_schedule(2.5, 6, 1, difficulty=90.71, prior_reviews=1, process=1)
    assert s0["interval_days"] == 34
    assert s1["interval_days"] == 16


def test_official_review_state_machine_matches_all_bfs_edges():
    """Differentially verify official_review_step against the 59,970 probed edges."""
    import re
    from pathlib import Path
    import pytest
    ev = Path(__file__).resolve().parents[2] / "work" / "evidence" / "engine_bfs1.txt"
    if not ev.exists():
        pytest.skip("official BFS evidence file is not in this source archive")
    text = ev.read_text(encoding="utf-8")
    pat = re.compile(
        r"SMEDGE (\d+,\d+,\d+,\d+,\d+,\d+)\|(\d) -> "
        r"(NEXT (\d+,\d+,\d+,\d+,\d+,\d+)|FIN q=(\d+) dur=(\d+) e=([\d.]+).*)"
    )
    n = 0
    mismatches = []
    for m in pat.finditer(text):
        n += 1
        key, raw, nxt = m.group(1), int(m.group(2)), m.group(3)
        vals = [int(x) for x in key.split(",")]
        state = {
            "test_mode": vals[0], "r1": vals[1], "r2": vals[2],
            "c_fail": vals[3], "re_fail": vals[4], "re_success": vals[5],
        }
        res = official_review_step(state, raw)
        if nxt.startswith("FIN"):
            q = int(m.group(5))
            expected = (True, q)
            got = (res["finished"], res["quality"])
            # The BFS synthetic word has no difficulty; first-review fallback
            # schedule must match the official dur/e on every FIN edge.
            sched = official_review_schedule(2.5, 0, q, difficulty=None, prior_reviews=0)
            assert sched["interval_days"] == int(m.group(6))
            assert abs(sched["efactor"] - float(m.group(7))) < 1e-9
        else:
            expected = (False, tuple(int(x) for x in m.group(4).split(",")))
            got = (res["finished"], tuple(
                res["state"][k] for k in ("test_mode", "r1", "r2", "c_fail", "re_fail", "re_success")
            ))
        if expected != got:
            mismatches.append((key, raw, expected, got))
    assert n == 59970
    assert mismatches == []


def test_official_learn_bucket_engine_matches_probed_sequences():
    # Transition semantics: initial level is 1; three correct exposures finish.
    assert official_learn_step(1, "know") == {"finished": False, "new_level": 2}
    assert official_learn_step(2, "know") == {"finished": False, "new_level": 3}
    assert official_learn_step(3, "know") == {"finished": True, "new_level": 3}
    # Every iDontKnow goes back to the first layer (not level 0).
    assert official_learn_step(1, "unknown") == {"finished": False, "new_level": 1}
    assert official_learn_step(2, "unknown") == {"finished": False, "new_level": 1}
    assert official_learn_step(3, "unknown") == {"finished": False, "new_level": 1}

    # Official 20-word all-know sequence from the runtime probe
    # (work/evidence/leitner_probe_twenty.txt): 35 cards, including the
    # 1->2->3 layer interleaving, matched exactly.
    expected = [
        "A1", "A2", "A3", "A4", "A1", "A5", "A2", "A6", "A3", "A7",
        "A4", "A8", "A5", "A1", "A9", "A6", "A2", "A10", "A7", "A3",
        "A11", "A8", "A4", "A12", "A9", "A5", "A13", "A10", "A6",
        "A14", "A11", "A7", "A15", "A12", "A8",
    ]
    buckets = [[f"A{i}" for i in range(1, 21)], [], [], []]
    levels = {f"A{i}": 0 for i in range(1, 21)}
    seq = []
    for _ in range(35):
        wid = official_learn_next(buckets, levels)
        seq.append(wid)
        official_learn_apply(buckets, levels, wid, "know")
    assert seq == expected

    # 6-word all-wrong sequence: the first-layer batch loops A1,A2,A3 and
    # does not promote new level0 words while the active batch is full.
    buckets = [[f"A{i}" for i in range(1, 7)], [], [], []]
    levels = {f"A{i}": 0 for i in range(1, 7)}
    seq = []
    for _ in range(8):
        wid = official_learn_next(buckets, levels)
        seq.append(wid)
        official_learn_apply(buckets, levels, wid, "unknown")
    assert seq == ["A1", "A2", "A3", "A1", "A2", "A3", "A1", "A2"]
    assert buckets[0] == ["A4", "A5", "A6"]

    # Wrong at level2/level3 demotes to listLevel1.
    buckets = [["A1"], [], [], []]
    levels = {"A1": 2}
    official_learn_apply(buckets, levels, "A1", "unknown")
    assert levels["A1"] == 1 and buckets[1] == ["A1"]
    buckets = [["A1"], [], [], []]
    levels = {"A1": 3}
    official_learn_apply(buckets, levels, "A1", "unknown")
    assert levels["A1"] == 1 and buckets[1] == ["A1"]
