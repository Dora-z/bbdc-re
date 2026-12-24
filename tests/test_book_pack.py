import json
from pathlib import Path

from bbdc.store import WordPack


def test_hzbcet4_full_pack_and_official_chapters():
    pack = WordPack.load()
    assert len(pack.words) == 6135
    assert len(pack.chapters) == 41
    assert pack.book["code"] == "HZBCET4" and pack.book["count"] == 6135
    assert all("difficulty" in w for w in pack.words)
    assert len({w["id"] for w in pack.words}) == 6135
    assert pack.words[0]["word"] == "space" and pack.words[0]["seq_book"] == 1
    abandon = next(w for w in pack.words if w["word"] == "abandon")
    assert abandon["difficulty"] == 90.71 and abandon["division"] == "a·ban·don"
    assert abandon["phrases"] and abandon["synonyms"] and abandon["word_root"]
    # 41 official chapters contain 6,141 references to 6,135 unique words;
    # six words intentionally repeat across the book's practice lists.
    refs = [wid for c in pack.chapters for wid in c["word_ids"]]
    assert len(refs) == 6141 and len(set(refs)) == 6135
    ids = set(pack.chapter_ids(20250))
    assert len(ids) == 99 and pack.get(next(iter(ids)))["chapter_id"] == 20250
    # The dictionary and all chapter rows are present for every unique word.
    assert all(w.get("short_meaning") for w in pack.words)
    assert all(w.get("chapter_id") for w in pack.words)


def test_wordbook_selector_rejects_unknown_code(web):
    c, store = web
    r = c.post("/api/book/select", json={"code": "NO_SUCH_BOOK"})
    assert r.status_code == 404

def test_chapter_filtered_learning_session(web):
    c, store = web
    from bbdc.store import WordPack
    pack = WordPack.load()
    chapter = pack.chapters[0]["chapter_id"]
    r = c.post("/api/learning/start", json={"mode": "learn", "count": 2, "chapter_id": chapter})
    assert r.status_code == 200
    js = r.get_json()
    assert js["chapter_id"] == chapter and js["chapter_name"] == pack.chapters[0]["name"]
    assert js["total"] == 2 and js["current"]["chapter_id"] == chapter
    assert js["current"]["id"] in set(pack.chapter_ids(chapter))


def test_global_dictionary_difficulty_and_case_variants():
    from bbdc.store import DATA_DIR
    import json
    path = DATA_DIR / "global" / "difficulties.json"
    diff = json.loads(path.read_text(encoding="utf-8"))
    assert len(diff) == 111569
    # Official LearnUtils results differ for case-distinct headwords.
    assert diff["March"] == 89.99 and diff["march"] == 66.63
    assert diff["May"] == 95.77 and diff["may"] == 95.99
    assert (DATA_DIR / "global" / "simple.db").exists()
