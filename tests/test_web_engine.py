import pytest
import werkzeug

if not hasattr(werkzeug, "__version__"):
    werkzeug.__version__ = "3.0.0"

import bbdc.app as app_module
from bbdc.client import BBDCError
from bbdc.session import Session
from bbdc.store import LocalStore


@pytest.fixture
def web(tmp_path, monkeypatch):
    store = LocalStore(tmp_path / "p.sqlite3")
    monkeypatch.setattr(app_module, "LocalStore", lambda: store)
    monkeypatch.setattr(Session, "load_or_guest", classmethod(lambda cls, path=None: cls.default_guest()))
    monkeypatch.setattr(Session, "save", lambda self, path=None: None)
    flask_app = app_module.create_app()
    flask_app.config.update(TESTING=True)
    return flask_app.test_client(), store


def _start(c, mode="learn", **extra):
    r = c.post("/api/learning/start", json={"mode": mode, **extra})
    assert r.status_code == 200
    return r.get_json()


def _answer(c, mode, word_id, **extra):
    r = c.post("/api/answer", json={"mode": mode, "word_id": word_id, **extra})
    return r.status_code, r.get_json()


def test_learning_session_is_server_driven_and_resumable(web):
    c, store = web
    start = _start(c, "learn", count=2)
    assert start["mode"] == "learn" and start["total"] == 2 and start["done_count"] == 0
    first = start["current"]
    assert first["id"] and len(first["options"]) == 4
    assert all("pos" in o for o in first["options"])

    # Official new words start in level1; two words produce the probed
    # first-layer sequence A1,A2 and then the level2/level3 rounds.
    assert start["current_level"] == 1
    code, out = _answer(c, "learn", first["id"], selected_id=first["id"])
    assert code == 200 and out["correct"] is True
    assert out["level"] == 2 and out["gap"] is None and out["finished"] is False
    assert out["next"]["id"] != first["id"]
    assert out["state"]["stats"]["learned"] == 0  # still learning

    # Calling start again resumes the existing group rather than creating a new one.
    resumed = _start(c, "learn", count=2)
    assert resumed["current"]["id"] == out["next"]["id"]
    assert resumed["total"] == 2 and resumed["done_count"] == 0

    # Official bucket flow for 2 words: each word is seen at level1, level2
    # and level3 once (three correct exposures, not four).
    current = resumed["current"]
    results = []
    for _ in range(10):
        code, ans = _answer(c, "learn", current["id"], selected_id=current["id"])
        assert code == 200 and ans["correct"] is True
        results.append(ans)
        if ans["finished"]:
            break
        current = ans["next"]
    assert results[-1]["finished"] is True
    assert len(results) == 5  # first answer above + five resumed answers
    assert results[-1]["done_count"] == 2 and results[-1]["next"] is None
    assert results[-1]["state"]["stats"]["learned"] == 2
    assert results[-1]["state"]["stats"]["due"] == 0  # scheduled for next day, not today
    assert store.stats(200)["learned"] == 2

    # No active session any more.
    code, err = _answer(c, "learn", first["id"], selected_id=first["id"])
    assert code == 409 and "没有进行中" in err["error"]


def test_learning_wrong_answer_stays_in_first_layer(web):
    c, store = web
    start = _start(c, "learn", count=1)
    wid = start["current"]["id"]
    # Official iDontKnow returns to listLevel1 (not level0): the word is
    # appended to the first-layer queue and tried again later.
    code, ans = _answer(c, "learn", wid, selected_id="not-this-word")
    assert code == 200 and ans["correct"] is False
    assert ans["level"] == 1 and ans["rating"] == "unknown" and ans["next"]["id"] == wid
    p = store.get_progress(wid)
    assert p["state"] == 2 and p["c_fail"] == 1 and p["level"] == 1
    # reveal also counts as not knowing and does not finish the group
    code, ans = _answer(c, "learn", wid, selected_id=None, revealed=True)
    assert code == 200 and ans["correct"] is False and ans["finished"] is False
    # Three correct exposures (level1 -> level2 -> level3 -> finish).
    for i in range(3):
        code, ans = _answer(c, "learn", wid, selected_id=wid)
        assert ans["correct"] is True
        assert ans["finished"] is (i == 2)
    assert ans["done_count"] == 1


def test_review_uses_official_supermemory_grades_and_schedule(web):
    c, store = web
    start = _start(c, "learn", count=2)
    current = start["current"]
    finished = False
    for _ in range(20):
        code, ans = _answer(c, "learn", current["id"], selected_id=current["id"])
        assert code == 200
        if ans["finished"]:
            finished = True
            break
        current = ans["next"]
    assert finished

    # Official default next-day review: nothing is due today.
    no_due = _start(c, "review", no_early=True)
    assert no_due["finished"] is True and no_due["reason"] == "no_due_review"

    # Early review is enabled for the demo. w1 knows immediately -> A, 6 days.
    review = _start(c, "review")
    assert review["early"] is True and review["total"] == 2
    w1 = review["current"]
    code, ans = _answer(c, "review", w1["id"], rating="know")
    assert code == 200 and ans["rating"] == "know" and ans["rating_code"] == 1
    assert ans["finished_word"] is True and ans["requeued"] is False
    assert ans["user_rating"] == 1 and ans["schedule"]["grade"] == "A"
    # w1 is the first word of the official HZBCET4 order (space, difficulty
    # 88.38 -> first A interval 8 days).
    assert ans["schedule"]["duration"] == 8
    assert abs(ans["schedule"]["efactor"] - 2.65) < 1e-9
    assert ans["done_count"] == 1
    w2 = ans["next"]
    assert w2 and w2["id"] != w1["id"]

    # A dim does NOT finish or schedule the word. Official test mode advances
    # 0 -> 1 -> 2 and the same word is requeued in the group.
    wid2 = w2["id"]
    code, ans = _answer(c, "review", wid2, rating="dim")
    assert code == 200 and ans["finished_word"] is False and ans["requeued"] is True
    assert ans["schedule"] is None and ans["done_count"] == 1
    assert ans["test_mode"] == 1 and ans["next"]["id"] == wid2
    assert ans["next"]["test_mode"] == 1 and len(ans["next"]["options"]) == 4
    # test mode 1 is EN->CH: options are meanings
    assert ans["next"]["options_kind"] == "meaning"

    # Test mode 1 is official MULTIPLE_CHOICE: a correct choice calls
    # iMayKnow() (raw 2 / dim), so it advances to mode 2 without finishing.
    code, ans = _answer(c, "review", wid2, selected_id=wid2)
    assert code == 200 and ans["correct"] is True
    assert ans["rating"] == "dim" and ans["raw_answer"] == 2
    assert ans["finished_word"] is False and ans["done_count"] == 1
    assert ans["test_mode"] == 2 and ans["next"]["id"] == wid2
    assert ans["next"]["test_mode"] == 2 and ans["next"]["options_kind"] == "word"
    assert ans["next"]["options"][0]["word"]
    # test mode 2 is CH->EN: the English answer word is not shown in the
    # heading data until answered; current payload still contains it for grading.
    # A correct English choice calls iReallyKnow() (raw 3).
    code, ans = _answer(c, "review", wid2, selected_id=wid2)
    assert code == 200 and ans["correct"] is True
    assert ans["rating"] == "know" and ans["raw_answer"] == 3
    assert ans["finished_word"] is True and ans["user_rating"] == 2
    # w2 is spacious (difficulty 67.43 -> first A=6, B=5 days).
    assert ans["schedule"]["grade"] == "B" and ans["schedule"]["duration"] == 5
    assert ans["done_count"] == 2 and ans["finished"] is True

    p1 = store.get_progress(w1["id"]); p2 = store.get_progress(wid2)
    assert p1["state"] == 3 and p1["review_level"] == 1 and p1["duration"] == 8
    assert p1["r1"] == 0 and p1["r2"] == 0 and p1["re_success"] == 0
    assert p2["state"] == 3 and p2["duration"] == 5
    assert p2["re_success"] == 0 and p2["re_fail"] == 0 and p2["c_fail"] == 0
    assert ans["state"]["stats"]["due"] == 0

    empty = _start(c, "review", no_early=True)
    assert empty["finished"] is True


def test_sms_login_endpoints_call_official_named_operations(web, monkeypatch):
    c, store = web
    calls = []

    def fake_send(self, phone):
        calls.append(("send", phone))
        return None

    def fake_login(self, phone, code):
        calls.append(("login", phone, code))
        if code == "000000":
            raise BBDCError("验证码错误或已失效#30164", code=30164)
        self.session.user_id = "4242"
        self.session.token = "new-user-token"
        self.session.secret = "new-user-secret"
        self.session.account_name = "手机号用户"
        self.session.phone = phone
        self.session.label = "手机号验证码登录"
        self.session.save()
        return {"ok": True}

    monkeypatch.setattr(app_module.BBDCClient, "send_login_sms", fake_send)
    monkeypatch.setattr(app_module.BBDCClient, "login_by_sms", fake_login)

    bad = c.post("/api/auth/sms/send", json={"phone_number": "123"})
    assert bad.status_code == 400 and not calls
    sent = c.post("/api/auth/sms/send", json={"phone_number": "+86 138-0013-8000"})
    js = sent.get_json()
    assert sent.status_code == 200 and js["ok"] is True
    assert calls[-1] == ("send", "13800138000")
    assert js["phone"] == "138****8000"

    bad_code = c.post("/api/auth/sms/login", json={"phone_number": "13800138000", "sms_code": "000000"})
    js = bad_code.get_json()
    assert js["ok"] is False and js["code"] == 30164 and "30164" in js["error"]
    assert calls[-1] == ("login", "13800138000", "000000")
    assert c.get("/api/state").get_json()["session"]["user_id"] == "9999"

    ok = c.post("/api/auth/sms/login", json={"phone_number": "13800138000", "sms_code": "123456"})
    js = ok.get_json()
    assert js["ok"] is True and js["state"]["session"]["user_id"] == "4242"
    assert js["state"]["session"]["account_name"] == "手机号用户"
    assert js["state"]["session"]["phone"] == "13800138000"
    assert calls[-1] == ("login", "13800138000", "123456")

    invalid = c.post("/api/auth/sms/login", json={"phone_number": "13800138000", "sms_code": "12"})
    assert invalid.status_code == 400


def test_familiar_removes_current_learning_word_and_advances(web):
    c, store = web
    start = _start(c, "learn", count=2)
    wid = start["current"]["id"]
    r = c.post("/api/familiar", json={"word_id": wid, "mode": "learn"})
    js = r.get_json()
    assert js["ok"] is True and js["familiar"] is True
    assert js["done_count"] == 1 and js["total"] == 2
    assert js["next"] and js["next"]["id"] != wid
    p = store.get_progress(wid)
    assert p["familiar"] == 1 and p["state"] == 9
    assert store.stats(200)["familiar"] == 1 and store.stats(200)["due"] == 0


def test_official_auxiliary_learning_payload(web):
    c, _store = web
    from bbdc.store import WordPack
    words = WordPack.load().words
    ai = next(i for i, w in enumerate(words) if w["word"] == "abandon")
    r = c.get(f"/api/assist/word?index={ai}")
    assert r.status_code == 200
    js = r.get_json()
    assert js["word"] == "abandon" and js["division"] == "a·ban·don"
    assert js["index"] == ai and js["total"] == 6135
    # Official ZPK phrase groups: collocations + fixed phrases.
    assert any(p["en"] == "abandon a match" and p["cn"] == "中止比赛" for p in js["phrases"])
    assert any(p["en"] == "abandon yourself to sth" for p in js["phrases"])
    # Official bbdb synonym data (target excluded from synonym chips).
    assert js["synonyms"] and "desert" in js["synonyms"][0]["words"]
    # Official word_family data.
    assert any(f["word"] == "abandonment" for f in js["word_root"]["family"])
    # Official wordroot/card_info row (ability has a root-affix breakdown).
    abi = next(i for i, w in enumerate(words) if w["word"] == "ability")
    ability = c.get(f"/api/assist/word?index={abi}").get_json()
    assert ability["word"] == "ability"
    assert ability["word_root"]["root"] == "abi = able 能够"
    assert ability["word_root"]["suffix"].startswith("-ity")
    assert len(js["options"]) == 4 and len(js["word_options"]) == 4
    assert any(o["word"] == "abandon" for o in js["word_options"])
    assert js["confusable_v2"]

    # Official spelling variants from ZPK (behavior == behaviour).
    sr = c.get("/api/search?q=behavior").get_json()
    assert any(w["word"] == "behavior" and "behaviour" in w["spell_variants"] for w in sr["results"])


def test_learning_wrong_at_higher_level_returns_to_level1(web):
    c, store = web
    start = _start(c, "learn", count=1)
    wid = start["current"]["id"]
    # Two correct recalls: level 1 -> 2 -> 3.
    for expected in (2, 3):
        code, ans = _answer(c, "learn", wid, selected_id=wid)
        assert code == 200 and ans["level"] == expected and ans["next"]["id"] == wid
    # Official iDontKnow at level3 demotes the word to listLevel1.
    code, ans = _answer(c, "learn", wid, selected_id="wrong-choice")
    assert code == 200 and ans["level"] == 1 and ans["finished"] is False
    assert ans["next"]["id"] == wid
    # Three correct exposures finish it again.
    for i in range(3):
        code, ans = _answer(c, "learn", wid, selected_id=wid)
        assert code == 200 and ans["finished"] is (i == 2)
    assert ans["done_count"] == 1
