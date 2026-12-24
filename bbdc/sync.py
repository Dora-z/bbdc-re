"""Official word-process progress synchronization.

The official client's ``bb/user-stat/process`` payload is a JSON array of
compact ``BBWordProcess`` records.  Field names were verified against a live
guest response from 5.11.8 (for example ``wd/wi/st/pr/ef/du/rd/zu/tp/lt/ut``).
This module builds those records from the local progress table, uploads dirty
rows, merges the server's ``diff`` by timestamp, and finally uploads the
aggregate ``LibBookProcess`` percentage through ``bb/wordbook/learning``.
"""
from __future__ import annotations

import time
from datetime import datetime
from typing import Any, Dict, Iterable, List, Mapping, Optional, Tuple

from .client import BBDCClient, BBDCError
from .store import LocalStore, WordPack

INITIAL_SYNC_TIME = "1999-01-01 01:01:01"
# 30134 was observed on the real guest account after a preceding sync call;
# the others are the official "sync in progress" codes documented in
# docs/PROTOCOL.md.
BUSY_CODES = {30134, 30145, 30178, 30181}


def _ut_timestamp(value: Any) -> float:
    text = str(value or "").strip()
    if not text:
        return 0.0
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y%m%d%H%M%S"):
        try:
            return datetime.strptime(text, fmt).timestamp()
        except ValueError:
            continue
    return 0.0


def _date_timestamp(value: Any) -> float:
    text = str(value or "").strip()
    if not text or text in ("0", "20990101", "19990101"):
        return 0.0
    try:
        return datetime.strptime(text[:8], "%Y%m%d").timestamp()
    except ValueError:
        return 0.0


def _find_word(pack: WordPack, record: Mapping[str, Any]) -> Optional[Dict[str, Any]]:
    wi = record.get("wi", record.get("word_id"))
    if wi is not None:
        try:
            target = int(wi)
            for w in pack.words:
                if int(w.get("word_id", -1)) == target:
                    return w
        except (TypeError, ValueError):
            pass
    wd = str(record.get("wd") or record.get("word") or "").strip().lower()
    if wd:
        for w in pack.words:
            if str(w.get("word", "")).lower() == wd:
                return w
    return None


def record_from_progress(word: Mapping[str, Any], p: Mapping[str, Any]) -> Dict[str, Any]:
    """Build one official compact ``BBWordProcess`` sync record."""
    state = int(p.get("state") or 0)
    process = int(p.get("process") or 0)
    tp = int(p.get("total_process") or 10000)
    if tp <= 10000 and state >= 3:
        tp = 10001
    return {
        "wd": str(word.get("word") or ""),
        "wi": str(word.get("word_id") or p.get("word_id") or ""),
        "cf": int(p.get("c_fail") or 0),
        "st": state,
        "pr": process,
        "ef": round(float(p.get("efactor") or 2.5), 4),
        "du": int(p.get("duration") or 0),
        "rd": str(p.get("review_date") or "20990101"),
        "zu": str(word.get("zpk") or p.get("zpk") or ""),
        "tp": tp,
        "lt": str(p.get("learned_time") or "19990101010101"),
        "ut": str(p.get("updatetime") or ""),
        "rh": str(p.get("result_history") or ""),
        "dh": str(p.get("duration_history") or ""),
        "ah": str(p.get("answer_history") or ""),
        "bt": int(p.get("book_type") or 0),
        "bi": int(p.get("learn_book_id") or word.get("book_id") or 843),
        "ft": int(p.get("learn_feat") or 1),
    }


def merge_remote(store: LocalStore, pack: WordPack, diff: Iterable[Mapping[str, Any]]) -> int:
    """Merge server progress rows into the local DB.

    Server ``ut`` is the conflict key.  A remote record is applied only when it
    is strictly newer than the local row; local unsynced edits are therefore
    not overwritten by an older server copy.  Returns the number of applied
    records.
    """
    applied = 0
    for rec in diff or []:
        if not isinstance(rec, Mapping):
            continue
        word = _find_word(pack, rec)
        if not word:
            continue
        wid = str(word["id"])
        local = store.get_progress(wid) or {}
        remote_ts = _ut_timestamp(rec.get("ut"))
        if not remote_ts:
            remote_ts = _ut_timestamp(rec.get("lt"))
        local_ts = float(local.get("updated_at") or local.get("seen_at") or 0)
        if remote_ts and remote_ts <= local_ts:
            continue
        state = int(rec.get("st", local.get("state", 1)) or 0)
        process = int(rec.get("pr", local.get("process", 0)) or 0)
        ef = float(rec.get("ef", local.get("efactor", 2.5)) or 2.5)
        duration = int(rec.get("du", local.get("duration", 0)) or 0)
        rd = str(rec.get("rd") or local.get("review_date") or "20990101")
        due = _date_timestamp(rd) if state in (3, 4) else 0.0
        learned_time = str(rec.get("lt") or local.get("learned_time") or "19990101010101")
        ut = str(rec.get("ut") or "")
        if not ut and remote_ts:
            ut = datetime.fromtimestamp(remote_ts).strftime("%Y-%m-%d %H:%M:%S")
        seen_at = remote_ts or float(local.get("seen_at") or 0)
        values = {
            "seen_at": seen_at,
            "state": state,
            "process": process,
            "efactor": ef,
            "duration": duration,
            "review_date": rd,
            "due_at": due,
            "c_fail": int(rec.get("cf", local.get("c_fail", 0)) or 0),
            "learned_time": learned_time,
            "zpk": str(rec.get("zu") or local.get("zpk") or ""),
            "total_process": int(rec.get("tp", local.get("total_process", 10000)) or 10000),
            "result_history": str(rec.get("rh") or local.get("result_history") or ""),
            "duration_history": str(rec.get("dh") or local.get("duration_history") or ""),
            "answer_history": str(rec.get("ah") or local.get("answer_history") or ""),
            "book_type": int(rec.get("bt", local.get("book_type", 0)) or 0),
            "learn_book_id": int(rec.get("bi", local.get("learn_book_id", 843)) or 843),
            "learn_feat": int(rec.get("ft", local.get("learn_feat", 1)) or 1),
            "updatetime": ut,
            "updated_at": remote_ts,
            "dirty": 0,
        }
        # A remote state 9 is the official "too easy / finished" marker.
        if state == 9:
            values["familiar"] = 1
        existing = local
        if not existing:
            values["word_id"] = wid
            values.setdefault("box", 0)
            values.setdefault("success", 0)
            values.setdefault("fail", 0)
            values.setdefault("review_level", 0)
            cols = ",".join(values)
            marks = ",".join("?" for _ in values)
            store.db.execute(f"INSERT INTO progress({cols}) VALUES({marks})", list(values.values()))
        else:
            assigns = ", ".join(f"{k}=?" for k in values)
            store.db.execute(f"UPDATE progress SET {assigns} WHERE word_id=?", list(values.values()) + [wid])
        applied += 1
    store.db.commit()
    return applied


def _sync_with_retry(client: BBDCClient, stat: List[Dict[str, Any]], last: str) -> Any:
    last_exc: Optional[Exception] = None
    for attempt in range(3):
        try:
            return client.sync_word_process(stat, last)
        except BBDCError as e:
            last_exc = e
            try:
                code = int(e.code) if e.code is not None else None
            except (TypeError, ValueError):
                code = None
            if code in BUSY_CODES and attempt < 2:
                time.sleep(0.8 * (attempt + 1))
                continue
            raise
    assert last_exc is not None
    raise last_exc


def sync_progress(client: BBDCClient, store: LocalStore, pack: WordPack,
                  book: Mapping[str, Any], now: Optional[float] = None) -> Dict[str, Any]:
    """Two-way sync the current book's word progress with the official server."""
    now = float(now if now is not None else time.time())
    meta = store.get_setting("sync_state") or {}
    if not isinstance(meta, dict):
        meta = {}
    last = str(meta.get("last_sync_time") or INITIAL_SYNC_TIME)
    dirty = [p for p in store.progress_rows(dirty_only=True) if str(p.get("word_id")) in pack.by_id]
    stat: List[Dict[str, Any]] = []
    sent_ids: List[str] = []
    for p in dirty:
        word = pack.get(str(p["word_id"]))
        if not word:
            continue
        stat.append(record_from_progress(word, p))
        sent_ids.append(str(p["word_id"]))

    resp = _sync_with_retry(client, stat, last)
    diff = resp.get("diff") if isinstance(resp, Mapping) else []
    if not isinstance(diff, list):
        diff = []
    merged = merge_remote(store, pack, diff)
    if sent_ids:
        store.mark_progress_clean(sent_ids)

    sync_time = str(resp.get("sync_time") or last) if isinstance(resp, Mapping) else last
    st = store.pack_stats(pack, now)
    total = max(1, len(pack.words))
    proc = {
        "code": str(book.get("code") or "HZBCET4"),
        "pct_real": int(round(st["learned"] / total * 10000)),
        "pct_threshold": 10000,
        "src": 0,
        "ts": int(now * 1000),
    }
    agg: Any = None
    agg_error = ""
    try:
        agg = client.upload_book_progress([proc])
    except Exception as e:  # word progress is already committed; report partial
        agg_error = str(e)

    new_meta = {
        "last_sync_time": sync_time,
        "last_sync_at": now,
        "last_uploaded": len(stat),
        "last_downloaded": len(diff),
        "last_merged": merged,
        "last_book": proc["code"],
        "last_aggregate": proc,
        "aggregate_ok": not agg_error,
        "last_error": agg_error,
    }
    store.set_setting("sync_state", new_meta)
    message = f"学习进度已同步：上传 {len(stat)} 条，合并远端 {merged} 条"
    if agg_error:
        message += f"；词书百分比上报失败：{agg_error}"
    return {
        "ok": not bool(agg_error),
        "message": message,
        "uploaded": len(stat),
        "downloaded": len(diff),
        "merged": merged,
        "sync_time": sync_time,
        "process": proc,
        "aggregate": agg,
        "aggregate_ok": not agg_error,
        "aggregate_error": agg_error,
        "state": None,
    }
