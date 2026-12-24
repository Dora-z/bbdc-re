from __future__ import annotations

"""Offline decoder for the official ``.zpk`` payloads.

A ZPK file is a protobuf message whose field 1 holds an AES-256-CBC
encrypted blob.  The blob decrypts to another protobuf message:

    field 1: JSON document (word metadata, examples, phrases, ...)
    field 2: embedded MP3 (ignored here)

The official 5.11.8 code derives the AES-256 key as the lowercase MD5 hex
of the headword (the 32 ASCII bytes are passed directly as the key) and uses
``Secrets.getAESInitVector()`` = ``IscoolInitVector``.  Both were confirmed
by hooking BoringSSL ``EVP_CipherInit_ex`` during
``ZpkUtils.convert2WordBaseInfo``.  Decoding on the host lets the web client
enrich words that are not present in the bundled HZBCET4 ZPK export.
"""

import hashlib
import html
import json
import re
import threading
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from .store import DATA_DIR

ZPK_IV = b"IscoolInitVector"
ZPK_STATIC_BASE = "https://static.beingfine.cn"
ZPK_CACHE_DIR = DATA_DIR / "zpk_cache"
ZPK_LOCK = threading.RLock()


class ZpkError(RuntimeError):
    pass


def _read_varint(data: bytes, offset: int) -> Tuple[int, int]:
    value = 0
    shift = 0
    while True:
        if offset >= len(data) or shift > 63:
            raise ZpkError("protobuf varint 越界")
        b = data[offset]
        offset += 1
        value |= (b & 0x7F) << shift
        if not (b & 0x80):
            return value, offset
        shift += 7


def _iter_fields(data: bytes) -> Iterable[Tuple[int, int, bytes]]:
    i = 0
    while i < len(data):
        tag, i = _read_varint(data, i)
        field = tag >> 3
        wire = tag & 7
        if wire == 0:
            value, i = _read_varint(data, i)
            yield field, wire, str(value).encode()
        elif wire == 1:
            yield field, wire, data[i:i + 8]
            i += 8
        elif wire == 2:
            length, i = _read_varint(data, i)
            yield field, wire, data[i:i + length]
            i += length
        elif wire == 5:
            yield field, wire, data[i:i + 4]
            i += 4
        else:
            raise ZpkError(f"不支持的 protobuf wire type {wire}")


def _key_for(word: str) -> bytes:
    if not word:
        raise ZpkError("缺少 ZPK 所属单词")
    return hashlib.md5(word.encode("utf-8")).hexdigest().encode("ascii")


def decrypt_payload(data: bytes, word: str) -> bytes:
    """Decrypt the outer ZPK field-1 ciphertext into inner protobuf bytes."""
    if len(data) < 8 or data[0] != 0x0A:
        raise ZpkError("不是有效的 ZPK 外层 protobuf")
    length, offset = _read_varint(data, 1)
    ct = data[offset:offset + length]
    if len(ct) != length or length % 16:
        raise ZpkError("ZPK 密文长度异常")
    dec = Cipher(algorithms.AES(_key_for(word)), modes.CBC(ZPK_IV)).decryptor()
    pt = dec.update(ct) + dec.finalize()
    if not pt:
        raise ZpkError("ZPK 解密结果为空")
    pad = pt[-1]
    if pad < 1 or pad > 16 or pt[-pad:] != bytes([pad]) * pad:
        raise ZpkError("ZPK PKCS7 填充无效")
    return pt[:-pad]


def decode_zpk_bytes(data: bytes, word: str) -> Dict[str, Any]:
    """Decode a raw .zpk file to the official JSON document (dict)."""
    inner = decrypt_payload(data, word)
    payload = None
    audio = b""
    for field, wire, value in _iter_fields(inner):
        if field == 1 and wire == 2 and payload is None:
            payload = value
        elif field == 2 and wire == 2:
            audio = value
    if payload is None:
        raise ZpkError("ZPK 内层缺少 JSON 字段")
    try:
        obj = json.loads(payload.decode("utf-8"))
    except Exception as exc:
        raise ZpkError(f"ZPK JSON 解析失败：{exc}") from exc
    if not isinstance(obj, dict):
        raise ZpkError("ZPK JSON 不是对象")
    if audio:
        obj["_audio_bytes_len"] = len(audio)
    return obj


def decode_zpk_file(path: Path, word: str) -> Dict[str, Any]:
    return decode_zpk_bytes(path.read_bytes(), word)


def _zpk_download(zpk_name: str) -> bytes:
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", zpk_name or ""):
        raise ZpkError("ZPK 名称非法")
    url = f"{ZPK_STATIC_BASE}/r/{zpk_name}.zpk"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (bbdc-re zpk)"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read(5 * 1024 * 1024 + 1)
    except Exception as exc:
        raise ZpkError(f"ZPK 下载失败：{exc}") from exc
    if len(data) > 5 * 1024 * 1024 or len(data) < 32:
        raise ZpkError("ZPK 文件大小异常")
    return data


def _cache_path(zpk_name: str) -> Path:
    return ZPK_CACHE_DIR / f"{zpk_name}.json"


def get_zpk_json(zpk_name: str, word: str) -> Optional[Dict[str, Any]]:
    """Return cached/downloaded decoded ZPK JSON for a word, or None on failure."""
    if not zpk_name:
        return None
    cache = _cache_path(zpk_name)
    if cache.exists():
        try:
            return json.loads(cache.read_text(encoding="utf-8"))
        except Exception:
            pass
    try:
        data = _zpk_download(zpk_name)
        obj = decode_zpk_bytes(data, word)
    except Exception:
        return None
    with ZPK_LOCK:
        ZPK_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        tmp = cache.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        tmp.replace(cache)
    return obj


def _clean_html(text: str) -> str:
    return re.sub(r"<[^>]+>", "", html.unescape(text or "")).strip()


def parse_examples(raw: Any) -> List[Dict[str, str]]:
    """Return every official example, preserving ZPK sense/group/sentence order.

    Each item has ``text``, ``zh``, ``audio``, ``source``, ``fid`` and ``image``.
    The official learning card can cycle through these examples (film/TV
    dialogue, exam sentences, custom examples, ...); duplicate sentences from
    repeated senses are removed by fid/text.
    """
    if not raw:
        return []
    try:
        obj = json.loads(raw) if isinstance(raw, str) else raw
    except Exception:
        return []
    out: List[Dict[str, str]] = []
    seen = set()
    for sense in obj.get("data") or []:
        for group in sense.get("g") or []:
            for sentence in group.get("s") or []:
                e = sentence.get("e") or ""
                if not e:
                    continue
                text = _clean_html(e)
                if not text:
                    continue
                fid = str(sentence.get("fid") or "")
                audio = str(sentence.get("u") or "")
                key = (fid, text)
                if key in seen:
                    continue
                seen.add(key)
                out.append({
                    "text": text,
                    "zh": _clean_html(sentence.get("c") or ""),
                    "audio": audio,
                    "source": str(sentence.get("b") or ""),
                    "fid": fid,
                    "image": str(sentence.get("i") or ""),
                })
    return out


def parse_example(raw: Any) -> Tuple[str, str, str, str, str]:
    """Backward-compatible tuple for the first official example."""
    examples = parse_examples(raw)
    if not examples:
        return "", "", "", "", ""
    first = examples[0]
    return first["text"], first["zh"], first["audio"], first["source"], first["fid"]


def apply_zpk(entry: Dict[str, Any], z: Dict[str, Any]) -> None:
    """Map the decoded official JSON onto a WordPack entry, matching HZBCET4 fields."""
    if not z:
        return
    # Pronunciation: the ZPK document is authoritative when present.
    if z.get("us_pron") is not None and z.get("us_pron") != "":
        entry["us_pron"] = str(z.get("us_pron"))
    if z.get("uk_pron") is not None and z.get("uk_pron") != "":
        entry["uk_pron"] = str(z.get("uk_pron"))
    if z.get("spell"):
        entry["spell_variants"] = z["spell"]
    c2 = []
    for item in z.get("confuse_v2") or []:
        if not isinstance(item, dict) or not item.get("w"):
            continue
        co = {k: item.get(k) for k in ("w", "i", "p", "sp") if k in item}
        if "sp" not in co:
            co["sp"] = 0
        c2.append(co)
    if c2:
        entry["confusable_v2"] = c2[:8]
    phrases = []
    for group in z.get("phrase") or []:
        if not isinstance(group, dict):
            continue
        try:
            gtype = int(group.get("t") or 0)
        except (TypeError, ValueError):
            gtype = 0
        kind = "collocation" if gtype == 2 else "phrase"
        for item in group.get("p") or []:
            if not isinstance(item, dict):
                continue
            en = (item.get("en") or "").strip()
            cn = (item.get("cn") or "").strip()
            if not en:
                continue
            phrases.append({
                "en": en, "cn": cn, "kind": kind,
                "exams": item.get("exams") or [],
                "oid": item.get("oid"), "pid": item.get("pid"),
            })
    if phrases:
        entry["phrases"] = phrases
    examples = parse_examples(z.get("example"))
    if examples:
        entry["examples"] = examples
        first = examples[0]
        entry["example"] = first["text"]
        entry["example_zh"] = first["zh"]
        if first["audio"].startswith("/sentence/"):
            entry["example_audio"] = first["audio"]
        if first["source"]:
            entry["example_source"] = first["source"]
        if first["fid"]:
            entry["example_fid"] = first["fid"]


def enrich_entries(entries: List[Tuple[Dict[str, Any], str]], workers: int = 12) -> Dict[str, int]:
    """Fetch/decode ZPK for (entry, zpk_name) pairs and apply them.

    Network failures are per-word and leave the dictionary-only entry usable.
    """
    by_name: Dict[str, List[Dict[str, Any]]] = {}
    words_by_name: Dict[str, str] = {}
    for entry, name in entries:
        if name:
            by_name.setdefault(name, []).append(entry)
            words_by_name.setdefault(name, str(entry.get("word") or ""))
    if not by_name:
        return {"words": 0, "zpk_ok": 0, "zpk_failed": 0}
    ok = failed = 0
    names = list(by_name)

    def one(name: str):
        return name, get_zpk_json(name, words_by_name.get(name, ""))

    with ThreadPoolExecutor(max_workers=max(1, min(workers, 12))) as pool:
        futs = [pool.submit(one, n) for n in names]
        for fut in as_completed(futs):
            try:
                name, z = fut.result()
            except Exception:
                failed += 1
                continue
            if not z:
                failed += 1
                continue
            for entry in by_name[name]:
                apply_zpk(entry, z)
            ok += 1
    return {"words": sum(len(v) for v in by_name.values()), "zpk_ok": ok, "zpk_failed": failed}
