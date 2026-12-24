import time
from pathlib import Path

from bbdc.store import LocalStore, WordPack
from bbdc.sync import (
    INITIAL_SYNC_TIME, merge_remote, record_from_progress, sync_progress,
)


class FakeClient:
    def __init__(self, diff=None, sync_time="2026-12-24 18:00:00"):
        self.diff = diff or []
        self.sync_time = sync_time
        self.calls = []

    def sync_word_process(self, stat, last_sync_time):
        self.calls.append(("process", stat, last_sync_time))
        return {"diff": self.diff, "sync_time": self.sync_time}

    def upload_book_progress(self, procs):
        self.calls.append(("aggregate", procs))
        return {"result_code": 200}


def test_sync_uploads_official_compact_record_and_aggregate(tmp_path):
    store = LocalStore(tmp_path / "p.sqlite3")
    pack = WordPack.load()
    w = pack.words[0]
    now = 1798100000.0
    store.record_learning_attempt(w["id"], "know", True, now, new_level=3, finished=True)
    client = FakeClient()
    result = sync_progress(client, store, pack, pack.book, now=now)
    assert result["ok"] is True and result["uploaded"] == 1 and result["merged"] == 0
    kind, stat, last = client.calls[0]
    assert kind == "process" and last == INITIAL_SYNC_TIME
    rec = stat[0]
    assert rec["wd"] == w["word"] and rec["wi"] == str(w["word_id"])
    assert rec["st"] == 3 and rec["du"] == 0 and rec["rd"]
    assert rec["zu"] == w["zpk"] and rec["bi"] == 843
    assert rec["tp"] == 10001 and rec["ut"]
    agg = client.calls[1][1][0]
    assert agg["code"] == "HZBCET4" and agg["pct_real"] == round(1 / 6135 * 10000)
    assert agg["pct_threshold"] == 10000 and len(str(agg["ts"])) == 13
    assert store.get_progress(w["id"])["dirty"] == 0
    meta = store.get_setting("sync_state")
    assert meta["last_sync_time"] == client.sync_time
    assert meta["last_uploaded"] == 1 and meta["aggregate_ok"] is True
    # A second sync has no local dirty rows but still pulls the remote diff.
    client2 = FakeClient()
    sync_progress(client2, store, pack, pack.book, now=now + 1)
    assert client2.calls[0][1] == [] and client2.calls[0][2] == client.sync_time


def test_sync_merges_newer_remote_and_keeps_newer_local(tmp_path):
    store = LocalStore(tmp_path / "p.sqlite3")
    pack = WordPack.load()
    w0, w1 = pack.words[0], pack.words[1]
    now = 1798100000.0
    # w0 has a newer local edit; w1 is a remote-only progress row.
    store.record_learning_attempt(w0["id"], "know", True, now, new_level=3, finished=True)
    local_ut = store.get_progress(w0["id"])["updatetime"]
    diff = [
        {"wd": w0["word"], "wi": str(w0["word_id"]), "st": 9, "pr": 0, "ef": 0.0,
         "du": 0, "rd": "20990101", "ut": "2020-01-01 00:00:00"},
        {"wd": w1["word"], "wi": str(w1["word_id"]), "st": 3, "pr": 1, "ef": 2.65,
         "du": 8, "rd": "20261231", "zu": w1["zpk"], "tp": 10001,
         "lt": "20261224180000", "ut": "2026-12-24 18:00:00", "cf": 0,
         "rh": "", "dh": "", "ah": "", "bt": 0, "bi": 843, "ft": 1},
    ]
    applied = merge_remote(store, pack, diff)
    assert applied == 1
    assert store.get_progress(w0["id"])["state"] == 3  # older remote ignored
    p1 = store.get_progress(w1["id"])
    assert p1["state"] == 3 and p1["duration"] == 8 and p1["efactor"] == 2.65
    assert p1["dirty"] == 0 and p1["review_date"] == "20261231" and p1["due_at"] > 0
    assert p1["learn_book_id"] == 843
    # w1 should now be selectable as a review word.
    assert w1["id"] in store.review_ids(now=p1["due_at"] + 60)
    # A newer remote record wins over the local row and clears dirty.
    diff2 = [{"wd": w0["word"], "wi": str(w0["word_id"]), "st": 9, "pr": 2,
              "ef": 2.5, "du": 0, "rd": "20990101", "ut": "2030-01-01 00:00:00"}]
    assert merge_remote(store, pack, diff2) == 1
    p0 = store.get_progress(w0["id"])
    assert p0["state"] == 9 and p0["familiar"] == 1 and p0["dirty"] == 0
