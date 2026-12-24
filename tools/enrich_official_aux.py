#!/usr/bin/env python3
"""Merge official 5.11.8 auxiliary-learning rows into the local word pack.

Inputs are TSV exports captured from the official SQLCipher databases via the
JNI oracle (work/evidence/aux). The enricher only adds fields; the base
translation/example data is left untouched.
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUX = ROOT.parent / "work" / "evidence" / "aux"
WORDS = ROOT / "data" / "words.json"
DIFFICULTIES = ROOT / "data" / "official_difficulties.json"


def load(name: str):
    with (AUX / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def dotted_division(word: str, raw: str) -> str:
    """Reproduce official BBWordProcess.getDivision() from t_dict_simple.division.

    The raw value is a comma-separated list of zero-based letter indexes after
    which the official app inserts a middle dot. Probed examples:
      abandon  0,3 -> a·ban·don
      ability  0,2 -> a·bi·lity
      academic 2,4 -> aca·de·mic
    """
    raw = (raw or "").strip()
    if not raw:
        return word
    try:
        idx = sorted({int(x) for x in raw.split(",") if x.strip() != ""})
    except ValueError:
        return word
    out = []
    for i, ch in enumerate(word):
        out.append(ch)
        if i in idx and i < len(word) - 1:
            out.append("·")
    return "".join(out)


def clean_number(x):
    return int(x) if x not in (None, "", "0") else 0


def main() -> None:
    data = json.loads(WORDS.read_text(encoding="utf-8"))
    words = data["words"]
    target = {w["word"].lower(): w for w in words}

    def rows(name, word_field="word"):
        return {r[word_field].lower(): r for r in load(name) if r.get(word_field)}

    dict_rows = rows("aux_dict_target.tsv")
    prefix = {r["id"]: r["display"] for r in load("aux_prefix.tsv")}
    roots = {r["id"]: r["display"] for r in load("aux_root.tsv")}
    suffix = {r["id"]: r["display"] for r in load("aux_suffix.tsv")}
    card = {r["word"].lower(): r for r in load("aux_card_info_target.tsv")}
    wf_full = {r["id"]: r for r in load("aux_word_family_full.tsv")}
    wf_target = {r["word"].lower(): r for r in load("aux_word_family_target.tsv")}
    mini = {r["id"]: [i for i in (r["word_ids"] or "").split(",") if i and i != "*"]
            for r in load("aux_word_family_mini_group.tsv")}

    syn_words = {r["id"]: r["word"] for r in load("aux_synonym_words.tsv")}
    syn_ids_by_word = {}
    for r in load("aux_synonym_words.tsv"):
        syn_ids_by_word.setdefault(r["word"].lower(), set()).add(r["id"])
    syn_by_word_id = {}
    for r in load("aux_synonym_datas.tsv"):
        words_out = []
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
                    if wid and wid in syn_words and syn_words[wid] not in words_out:
                        words_out.append(syn_words[wid])
        if words_out:
            syn_by_word_id.setdefault(r["word_id"], []).append({
                "pos": r.get("pos") or "",
                "meaning": r.get("interpret") or "",
                "words": words_out,
            })

    morph = {}
    for r in load("aux_dcbx.tsv"):
        k = r["word"].lower()
        morph.setdefault(k, []).append({
            k2: r[k2] for k2 in ("morph", "pattern", "pron_us", "pron_uk",
                                  "audio_us", "audio_uk", "parse", "diff") if r.get(k2)
        })
    confuse = {}
    for r in load("aux_confuse.tsv"):
        for a, b in ((r["word"].lower(), r["word2"].lower()), (r["word2"].lower(), r["word"].lower())):
            if a in target:
                lst = confuse.setdefault(a, [])
                if not any(x["word"].lower() == b for x in lst):
                    lst.append({"word": r["word2"] if a == r["word"].lower() else r["word"],
                                "parse": r.get("parse") or ""})

    zpk_rows = {}
    zpk_path = AUX / "zpk_export.jsonl"
    if zpk_path.exists():
        for line in zpk_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                z = json.loads(line)
                zpk_rows[z["word"].lower()] = z

    added = {k: 0 for k in ("dict", "synonyms", "confused", "morph", "card", "family", "phrases", "spell_variants", "difficulty")}
    for w in words:
        k = w["word"].lower()
        d = dict_rows.get(k)
        if d:
            added["dict"] += 1
            w["us_pron"] = d.get("us_pron") or w.get("phonetic", "").strip("/ ")
            w["uk_pron"] = d.get("uk_pron") or ""
            w["division_raw"] = d.get("division") or ""
            w["division"] = dotted_division(w["word"], w.get("division_raw", ""))
            w["lexis_dict_id"] = int(d["id"]) if d.get("id") else None
            try:
                interp = json.loads(d.get("interpret") or "[]")
                w["official_interpret"] = interp
            except Exception:
                w["official_interpret"] = []

        syn = []
        for sid in sorted(syn_ids_by_word.get(k, set())):
            for entry in syn_by_word_id.get(sid, []):
                other = [x for x in entry["words"] if x.lower() != k]
                if other:
                    syn.append({"pos": entry["pos"], "meaning": entry["meaning"], "words": other})
        if syn:
            added["synonyms"] += 1
            w["synonyms"] = syn

        if confuse.get(k):
            added["confused"] += 1
            w["confused"] = confuse[k][:8]

        if morph.get(k):
            added["morph"] += 1
            w["morph_forms"] = morph[k][:12]

        ci = card.get(k)
        wf = wf_target.get(k)
        root = {}
        if ci:
            added["card"] += 1
            root.update({
                "highlight": ci.get("hightlight") or "",
                "prefix": prefix.get(ci.get("prefix"), ""),
                "root": roots.get(ci.get("root"), ""),
                "suffix": suffix.get(ci.get("suffix"), ""),
                "memory": ci.get("memory") or "",
                "example": ci.get("example") or "",
            })
        family = []
        if wf:
            added["family"] += 1
            try:
                groups = json.loads(wf.get("json") or "{}")
            except Exception:
                groups = {}
            seen = set()
            for mgid in groups.values():
                for fid in mini.get(str(mgid), []):
                    row = wf_full.get(fid)
                    if not row:
                        continue
                    fw = row["word"].strip()
                    if fw.lower() == k or fw.lower() in seen:
                        continue
                    seen.add(fw.lower())
                    family.append({"word": fw, "interpret": row.get("interpret") or ""})
            root.update({
                "family_word": wf.get("word") or w["word"],
                "highlight": wf.get("hightlight") or root.get("highlight") or "",
                "prefix": prefix.get(wf.get("prefix"), "") or root.get("prefix", ""),
                "suffix": suffix.get(wf.get("suffix"), "") or root.get("suffix", ""),
                "interpret": wf.get("interpret") or "",
            })
        if family:
            root["family"] = family
        if root:
            w["word_root"] = root

        z = zpk_rows.get(k)
        if z:
            phrases = []
            for group in z.get("phrase_groups") or []:
                gtype = int(group.get("type") or 0)
                kind = "collocation" if gtype == 2 else "phrase"
                for item in group.get("items") or []:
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
                added["phrases"] += 1
                w["phrases"] = phrases
            if z.get("spell"):
                added["spell_variants"] += 1
                w["spell_variants"] = z["spell"]
            c2 = [c for c in (z.get("confuse_v2") or []) if c.get("w")]
            if c2:
                w["confusable_v2"] = c2[:8]

    # Official LearnUtils.getWordDifficulty(word), captured by the JNI oracle.
    # Used by SuperMemory first-review A/B intervals (days) and the D rule.
    if DIFFICULTIES.exists():
        difficulties = json.loads(DIFFICULTIES.read_text(encoding="utf-8"))
        for w in words:
            if w["word"] in difficulties:
                w["difficulty"] = float(difficulties[w["word"]])
                added["difficulty"] += 1

    # Also include mini files count assertions to catch accidental partial files.
    assert added["dict"] == len(words), (added["dict"], len(words))
    data["aux_source"] = {
        "source": "official com.langeasy.LangEasyLexis 5.11.8 SQLCipher tables",
        "difficulty_source": "LearnUtils.getWordDifficulty via JNI oracle",
        "tables": ["t_dict_simple", "t_synonym_words", "t_synonym_datas",
                   "t_dcbx_4client", "t_confuse_parse_4client", "card_info",
                   "word_family", "word_family_mini_group", "prefix", "root", "suffix",
                   "official ZPK BBWordBaseInfo via ZpkUtils.convert2WordBaseInfo"],
        "coverage": added,
    }
    WORDS.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(added, ensure_ascii=False))
    for w in words[:5]:
        print(w["word"], w.get("division"), "syn", len(w.get("synonyms", [])), "root", bool(w.get("word_root")),
              "family", len((w.get("word_root") or {}).get("family", [])), "morph", len(w.get("morph_forms", [])))


if __name__ == "__main__":
    main()
