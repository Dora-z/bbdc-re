import time

from bbdc.store import WordPack


def test_select_other_official_book_and_restore(web):
    c, store = web
    r = c.post("/api/book/select", json={"code": "CET4GP"})
    js = r.get_json()
    assert js["ok"] is True
    st = js["state"]
    assert st["selected_book"]["code"] == "CET4GP"
    assert st["pack"]["book_code"] == "CET4GP" and st["pack"]["total"] == 1455
    assert st["chapters"] == []
    r = c.post("/api/book/select", json={"code": "GKSG2027"})
    st = r.get_json()["state"]
    assert st["selected_book"]["code"] == "GKSG2027"
    assert st["pack"]["total"] == 4206 and len(st["chapters"]) == 51
    r = c.post("/api/book/select", json={"code": "HZBCET4"})
    st = r.get_json()["state"]
    assert st["selected_book"]["code"] == "HZBCET4"
    assert st["pack"]["total"] == 6135 and len(st["chapters"]) == 41


def test_progress_migrates_by_global_word_id_across_books(web):
    c, store = web
    # diversity (34675) belongs to both HZBCET4 and CET4GP.
    hz = WordPack.load()
    w = next(w for w in hz.words if w["word_id"] == 34675)
    assert w["word"] == "diversity"
    now = time.time()
    store.record_learning_attempt(w["id"], "know", True, now, new_level=3, finished=True)
    assert store.get_progress(w["id"]) is not None
    r = c.post("/api/book/select", json={"code": "CET4GP"})
    assert r.get_json()["ok"] is True
    new = store.get_progress("cet4gp-34675")
    assert new is not None and new["state"] == 3
    assert store.get_progress(w["id"]) is None
    # Switching back carries it home by word_id again.
    r = c.post("/api/book/select", json={"code": "HZBCET4"})
    assert r.get_json()["ok"] is True
    back = store.get_progress("hzbcet4-34675")
    assert back is not None and back["state"] == 3
