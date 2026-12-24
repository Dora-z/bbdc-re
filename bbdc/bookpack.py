from __future__ import annotations

"""On-demand official wordbook import.

The official App downloads a per-book SQLCipher database from
``static.beingfine.cn/dicts/v3/<code>/<version>/<basename>.zip``.  The
database was found to use SQLCipher compatibility 2 and the same key as the
main Lexis database.  We download it, decrypt it to a temporary plaintext
SQLite file with the sqlcipher CLI, and build a normal WordPack JSON from the
global dictionary/auxiliary tables shipped in ``data/global``.

HZBCET4 remains bundled in ``data/words.json`` (it also contains ZPK examples
and phrases).  Other books reuse matching HZBCET4 word enrichments by word_id
and fall back to the full global simple/bbdb/wordroot tables for new words.
"""

import csv
import io
import json
import os
import shutil
import sqlite3
import subprocess
import tempfile
import threading
import time
import urllib.request
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from .store import DATA_DIR, WordPack
from .zpk import enrich_entries

GLOBAL_DIR = DATA_DIR / "global"
AUX_DIR = GLOBAL_DIR / "aux"
BOOKS_CACHE_DIR = DATA_DIR / "books_cache"
SOURCES_DIR = DATA_DIR / "book_sources"
BOOK_KEY = "arsenal iscool"
STATIC_BASE = "https://static.beingfine.cn"
SQLCIPHER_BIN = shutil.which("sqlcipher") or "/opt/homebrew/bin/sqlcipher"
_LOCK = threading.RLock()
_global_cache: Dict[str, Any] = {}


class BookImportError(RuntimeError):
    pass


def _load_tsv(path: Path) -> List[Dict[str, str]]:
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))


def _dotted_division(word: str, raw: str) -> str:
    raw = (raw or "").strip()
    if not raw:
        return word
    try:
        idx = sorted({int(x) for x in raw.split(",") if x.strip()})
    except ValueError:
        return word
    out = []
    for i, ch in enumerate(word):
        out.append(ch)
        if i in idx and i < len(word) - 1:
            out.append("·")
    return "".join(out)


def _unit_of(name: str) -> str:
    if " Lesson " in name:
        return name.split(" Lesson ", 1)[0]
    return name


def _load_global() -> Dict[str, Any]:
    """Load the full official dictionary + auxiliary tables once."""
    if _global_cache:
        return _global_cache
    with _LOCK:
        if _global_cache:
            return _global_cache
        simple_path = GLOBAL_DIR / "simple.db"
        if not simple_path.exists():
            raise BookImportError("全局官方词典 data/global/simple.db 不存在")
        if not (GLOBAL_DIR / "difficulties.json").exists():
            raise BookImportError("全局官方 difficulty 数据不存在")
        diff = json.loads((GLOBAL_DIR / "difficulties.json").read_text(encoding="utf-8"))
        conn = sqlite3.connect(str(simple_path))
        simple = {}
        for wid, word, interp, us, uk, division in conn.execute(
            "SELECT id, word, interpret, us_pron, uk_pron, division FROM t_dict_simple"
        ):
            simple[int(wid)] = {
                "id": int(wid), "word": word or "", "interpret": interp or "",
                "us_pron": us or "", "uk_pron": uk or "", "division": division or "",
            }
        conn.close()
        aux: Dict[str, Any] = {}
        aux["prefix"] = {r["id"]: r["display"] for r in _load_tsv(AUX_DIR / "aux_prefix.tsv")}
        aux["roots"] = {r["id"]: r["display"] for r in _load_tsv(AUX_DIR / "aux_root.tsv")}
        aux["suffix"] = {r["id"]: r["display"] for r in _load_tsv(AUX_DIR / "aux_suffix.tsv")}
        aux["card"] = {r["word"].lower(): r for r in _load_tsv(AUX_DIR / "aux_card_info_full.tsv") if r.get("word")}
        wf_rows = _load_tsv(AUX_DIR / "aux_word_family_full.tsv")
        aux["wf_full"] = {r["id"]: r for r in wf_rows}
        aux["wf_by_word"] = {r["word"].lower(): r for r in wf_rows if r.get("word")}
        aux["wf_mini"] = {
            r["id"]: [i for i in (r.get("word_ids") or "").split(",") if i and i != "*"]
            for r in _load_tsv(AUX_DIR / "aux_word_family_mini_group.tsv")
        }
        syn_words = {r["id"]: r["word"] for r in _load_tsv(AUX_DIR / "aux_synonym_words.tsv")}
        syn_by_word: Dict[str, set] = {}
        for r in _load_tsv(AUX_DIR / "aux_synonym_words.tsv"):
            syn_by_word.setdefault((r["word"] or "").lower(), set()).add(r["id"])
        syn_data: Dict[str, List[Dict[str, Any]]] = {}
        for r in _load_tsv(AUX_DIR / "aux_synonym_datas.tsv"):
            words = []
            for col in ("zk", "gk", "cet4", "cet6", "ky", "ielts", "zsb", "other", "toefl"):
                raw = r.get(col) or ""
                if not raw:
                    continue
                try:
                    obj = json.loads(raw)
                except Exception:
                    continue
                for key in ("syn", "free"):
                    for wid in str(obj.get(key) or "").split(","):
                        if wid and wid in syn_words and syn_words[wid] not in words:
                            words.append(syn_words[wid])
            if words:
                syn_data.setdefault(r["word_id"], []).append(
                    {"pos": r.get("pos") or "", "meaning": r.get("interpret") or "", "words": words}
                )
        aux["syn_ids_by_word"] = syn_by_word
        aux["syn_by_word_id"] = syn_data
        aux["morph"] = {}
        for r in _load_tsv(AUX_DIR / "aux_dcbx.tsv"):
            word = (r.get("word") or "").lower()
            if word:
                aux["morph"].setdefault(word, []).append(
                    {k: r[k] for k in ("morph", "pattern", "pron_us", "pron_uk", "audio_us", "audio_uk", "parse", "diff") if r.get(k)}
                )
        aux["confuse"] = {}
        for r in _load_tsv(AUX_DIR / "aux_confuse.tsv"):
            a = (r.get("word") or "").lower()
            b = (r.get("word2") or "").lower()
            for x, y in ((a, b), (b, a)):
                if x:
                    aux["confuse"].setdefault(x, [])
                    if not any(z["word"].lower() == y for z in aux["confuse"][x]):
                        aux["confuse"][x].append({"word": r.get("word2") if x == a else r.get("word"), "parse": r.get("parse") or ""})
        hz = WordPack.load()
        hz_by_id = {int(w["word_id"]): w for w in hz.words if w.get("word_id") is not None}
        _global_cache.update({"simple": simple, "diff": diff, "aux": aux, "hz_by_id": hz_by_id})
        return _global_cache


def _base_entry(row: Dict[str, Any], g: Dict[str, Any], code: str, book_id: int) -> Dict[str, Any]:
    wid = int(row["id"])
    word = row["word"] or ""
    low = word.lower()
    base = g["hz_by_id"].get(wid)
    if base:
        entry = dict(base)
        entry["id"] = f"{code.lower()}-{wid}"
        entry["word_id"] = wid
        entry["lexis_dict_id"] = wid
        entry["book_code"] = code
        entry["book_id"] = book_id
        entry["word"] = word
        entry["zpk"] = row.get("zpk") or entry.get("zpk") or ""
        entry["seq_book"] = int(row.get("seq_book") or 0)
        entry["seq_az"] = int(row.get("seq_az") or 0)
        entry["seq_freq"] = int(row.get("seq_freq") or 0)
        entry["seq_rand"] = int(row.get("seq_rand") or 0)
        # Chapters are book-specific and replaced by the caller.
        for key in ("chapter_id", "chapter_name", "unit", "chapters"):
            entry.pop(key, None)
        return entry

    d = g["simple"].get(wid) or {}
    try:
        interp = json.loads(d.get("interpret") or "[]")
    except Exception:
        interp = []
    trans = []
    for it in interp:
        p = (it.get("p") or "").strip()
        i = (it.get("i") or "").strip()
        if p or i:
            trans.append((p + " " + i).strip())
    us = d.get("us_pron") or ""
    uk = d.get("uk_pron") or ""
    entry: Dict[str, Any] = {
        "word": word, "id": f"{code.lower()}-{wid}", "word_id": wid,
        "phonetic": f"/ {us or uk} /" if (us or uk) else "",
        "short_meaning": trans[0] if trans else "", "translation_lines": trans,
        "definition_lines": [], "frq": 0, "tags": [],
        "us_pron": us, "uk_pron": uk,
        "division_raw": d.get("division") or "", "division": _dotted_division(word, d.get("division") or ""),
        "lexis_dict_id": wid, "official_interpret": interp,
        "book_code": code, "book_id": book_id,
        "seq_book": int(row.get("seq_book") or 0), "seq_az": int(row.get("seq_az") or 0),
        "seq_freq": int(row.get("seq_freq") or 0), "seq_rand": int(row.get("seq_rand") or 0),
        "zpk": row.get("zpk") or "",
    }
    diff = g["diff"].get(word, g["diff"].get(low))
    if diff is not None:
        entry["difficulty"] = float(diff)
    aux = g["aux"]
    syn = []
    for sid in sorted(aux["syn_ids_by_word"].get(low, set())):
        for item in aux["syn_by_word_id"].get(sid, []):
            other = [x for x in item["words"] if x.lower() != low]
            if other:
                syn.append({"pos": item["pos"], "meaning": item["meaning"], "words": other})
    if syn:
        entry["synonyms"] = syn
    if aux["confuse"].get(low):
        entry["confused"] = aux["confuse"][low][:8]
    if aux["morph"].get(low):
        entry["morph_forms"] = aux["morph"][low][:12]
    ci = aux["card"].get(low)
    wf = aux["wf_by_word"].get(low)
    root: Dict[str, Any] = {}
    if ci:
        root.update({
            "highlight": ci.get("hightlight") or "", "prefix": aux["prefix"].get(ci.get("prefix"), ""),
            "root": aux["roots"].get(ci.get("root"), ""), "suffix": aux["suffix"].get(ci.get("suffix"), ""),
            "memory": ci.get("memory") or "", "example": ci.get("example") or "",
        })
    family = []
    if wf:
        try:
            groups = json.loads(wf.get("json") or "{}")
        except Exception:
            groups = {}
        seen = set()
        for mgid in groups.values():
            for fid in aux["wf_mini"].get(str(mgid), []):
                frow = aux["wf_full"].get(fid)
                if not frow:
                    continue
                fw = (frow.get("word") or "").strip()
                if fw.lower() == low or fw.lower() in seen:
                    continue
                seen.add(fw.lower())
                family.append({"word": fw, "interpret": frow.get("interpret") or ""})
        root.update({
            "family_word": wf.get("word") or word,
            "highlight": wf.get("hightlight") or root.get("highlight") or "",
            "prefix": aux["prefix"].get(wf.get("prefix"), "") or root.get("prefix", ""),
            "suffix": aux["suffix"].get(wf.get("suffix"), "") or root.get("suffix", ""),
            "interpret": wf.get("interpret") or "",
        })
    if family:
        root["family"] = family
    if root:
        entry["word_root"] = root
    return entry


def book_download_url(book: Dict[str, Any]) -> str:
    url = str(book.get("url") or "").strip()
    if not url:
        raise BookImportError("目录项缺少词书下载 url")
    base = os.path.basename(url.rstrip("/"))
    if not base:
        raise BookImportError("目录项词书 url 无效")
    if not base.endswith(".zip"):
        base += ".zip"
    code = str(book.get("code") or "")
    version = book.get("version", 0)
    if not code:
        raise BookImportError("目录项缺少词书代码")
    return f"{STATIC_BASE}/dicts/v3/{code}/{version}/{base}"


def _download(url: str, dest: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (bbdc-re book import)"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read(200 * 1024 * 1024 + 1)
    except Exception as exc:
        raise BookImportError(f"词书下载失败：{exc}") from exc
    if len(data) > 200 * 1024 * 1024:
        raise BookImportError("词书压缩包过大")
    if len(data) < 1024:
        raise BookImportError("词书压缩包内容异常")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)


def _decrypt(src: Path, dest: Path) -> None:
    exe = SQLCIPHER_BIN
    if not exe or not Path(exe).exists():
        raise BookImportError("系统缺少 sqlcipher 命令，无法解密官方词书")
    try:
        dest.unlink()
    except FileNotFoundError:
        pass
    key = BOOK_KEY.replace("'", "''")
    plain = str(dest).replace("'", "''")
    sql = (
        f"PRAGMA key='{key}';\n"
        "PRAGMA cipher_compatibility = 2;\n"
        f"ATTACH DATABASE '{plain}' AS plaintext KEY '';\n"
        "SELECT sqlcipher_export('plaintext');\n"
        "DETACH DATABASE plaintext;\n"
        ".quit\n"
    )
    try:
        proc = subprocess.run(
            [exe, str(src)], input=sql, text=True, capture_output=True, timeout=90
        )
    except Exception as exc:
        raise BookImportError(f"词书解密失败：{exc}") from exc
    if proc.returncode != 0 or not dest.exists() or dest.stat().st_size < 4096:
        raise BookImportError(f"词书解密失败：{proc.stderr.strip()[:200] or 'sqlcipher 没有生成明文库'}")


def _parse_book_db(plain: Path) -> Dict[str, Any]:
    conn = sqlite3.connect(str(plain))
    try:
        tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        word_table = None
        for t in tables:
            if t.lower() == "chapter" or t.startswith("sqlite_"):
                continue
            cols = [c[1] for c in conn.execute(f'PRAGMA table_info("{t}")')]
            if {"id", "word", "seq_book"}.issubset(set(cols)):
                word_table = t
                break
        if not word_table:
            raise BookImportError("词书数据库中没有找到词表")
        who = f'"{word_table}"'
        rows = []
        for r in conn.execute(
            f"SELECT id, word, main_word, seq_book, seq_az, seq_freq, seq_rand, zpk FROM {who} ORDER BY seq_book, id"
        ):
            rows.append({
                "id": r[0], "word": r[1] or "", "main_word": r[2] or "",
                "seq_book": r[3] or 0, "seq_az": r[4] or 0, "seq_freq": r[5] or 0,
                "seq_rand": r[6] or 0, "zpk": r[7] or "",
            })
        chapters = []
        if "chapter" in tables:
            for r in conn.execute('SELECT id, chapter_id, name, words FROM "chapter" ORDER BY id'):
                ids = []
                for token in str(r[3] or "").split(","):
                    token = token.strip()
                    if token.isdigit():
                        ids.append(int(token))
                chapters.append({"id": r[0], "chapter_id": r[1], "name": r[2] or "", "word_ids": ids})
        return {"rows": rows, "chapters": chapters}
    finally:
        conn.close()


def build_book_pack(book: Dict[str, Any], source_dir: Optional[Path] = None) -> WordPack:
    code = str(book.get("code") or "")
    if not code:
        raise BookImportError("缺少词书代码")
    if code == "HZBCET4":
        return WordPack.load()
    g = _load_global()
    src_dir = source_dir or SOURCES_DIR
    src_dir.mkdir(parents=True, exist_ok=True)
    zip_path = src_dir / f"{code}.zip"
    enc_path = src_dir / f"{code}.enc.db"
    plain_path = src_dir / f"{code}.plain.db"
    try:
        url = book_download_url(book)
        _download(url, zip_path)
        with zipfile.ZipFile(zip_path) as zf:
            names = [n for n in zf.namelist() if not n.endswith("/")]
            if not names:
                raise BookImportError("词书压缩包为空")
            db_names = [n for n in names if n.lower().endswith((".db", ".sqlite", ".sqlite3"))]
            target = db_names[0] if db_names else max(names, key=lambda n: zf.getinfo(n).file_size)
            enc_path.write_bytes(zf.read(target))
        _decrypt(enc_path, plain_path)
        parsed = _parse_book_db(plain_path)
    finally:
        for path in (zip_path, enc_path, plain_path):
            try:
                path.unlink()
            except FileNotFoundError:
                pass
    rows = parsed["rows"]
    if not rows:
        raise BookImportError("词书中没有词条")
    chapters = parsed["chapters"]
    word_chapters: Dict[int, List[Dict[str, Any]]] = {}
    for c in chapters:
        for wid in c["word_ids"]:
            word_chapters.setdefault(int(wid), []).append(c)
    book_id = int(book.get("id") or 0)
    words = []
    zpk_targets = []
    for row in rows:
        entry = _base_entry(row, g, code, book_id)
        c = word_chapters.get(int(row["id"]))
        if c:
            entry["chapter_id"] = c[0]["chapter_id"]
            entry["chapter_name"] = c[0]["name"]
            entry["unit"] = _unit_of(c[0]["name"])
            entry["chapters"] = [{"chapter_id": x["chapter_id"], "name": x["name"]} for x in c]
        words.append(entry)
        if row.get("zpk") and not entry.get("example"):
            zpk_targets.append((entry, str(row.get("zpk"))))
    zpk_stats = enrich_entries(zpk_targets)
    # remove chapter keys from base entries that repeated? they are already per-entry
    data = {
        "schema_version": 3,
        "pack_name": f"{book.get('name') or code} · {code} 官方词书",
        "source": "官方词书 ZIP 下载 + SQLCipher 解密 + 全局 simple/bbdb/wordroot 数据 + 全量官方 difficulty + 官方 ZPK 主机端解码（MD5 词头密钥/AES-CBC）；HZBCET4 重叠词复用官方 ZPK 例句/搭配",
        "book": {
            "code": code, "id": book_id, "name": book.get("name") or code,
            "version": book.get("version"), "count": len(words),
            "sortBy": book.get("sortBy") or "seq_book", "desc": book.get("desc") or "",
        },
        "chapters": chapters,
        "words": words,
        "aux_source": {
            "source": "official catalog book zip + global tables + host-side ZPK decoder",
            "count": len(words), "chapters": len(chapters),
            "zpk_enriched": sum(1 for w in words if w.get("example")),
            "zpk_fetched": zpk_stats.get("zpk_ok", 0),
            "zpk_failed": zpk_stats.get("zpk_failed", 0),
        },
    }
    return WordPack(data)


def build_and_cache_book(book: Dict[str, Any]) -> WordPack:
    code = str(book.get("code") or "")
    if not code:
        raise BookImportError("缺少词书代码")
    if code == "HZBCET4":
        return WordPack.load()
    with _LOCK:
        pack = build_book_pack(book)
        cache = BOOKS_CACHE_DIR / f"{code}.json"
        cache.parent.mkdir(parents=True, exist_ok=True)
        tmp = cache.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(pack.data, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tmp, cache)
        return pack


def load_cached_book(book: Dict[str, Any]) -> Optional[WordPack]:
    code = str(book.get("code") or "")
    if code == "HZBCET4":
        return WordPack.load()
    cache = BOOKS_CACHE_DIR / f"{code}.json"
    if not cache.exists():
        return None
    try:
        data = json.loads(cache.read_text(encoding="utf-8"))
        if int(data.get("schema_version") or 1) < 3:
            return None
        return WordPack(data)
    except Exception:
        return None
