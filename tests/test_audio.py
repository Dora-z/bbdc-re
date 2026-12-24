import pytest

import bbdc.app as app_module
from bbdc.audio import AudioError, cached_audio, get_sentence_audio, normalize_accent, sentence_audio_mimetype, sentence_audio_url, word_audio_url


def test_official_audio_urls_preserve_case_and_encode_spaces():
    assert word_audio_url("abandon") == "https://audio.beingfine.cn/speeches/US/US-speech/abandon.mp3"
    assert word_audio_url("Sunday", "UK") == "https://audio.beingfine.cn/speeches/UK/UK-speech/Sunday.mp3"
    assert word_audio_url("ice cream") == "https://audio.beingfine.cn/speeches/US/US-speech/ice%20cream.mp3"
    assert normalize_accent("uk") == "UK" and normalize_accent("") == "US"
    assert sentence_audio_url("/sentence/audio/6395260592326689.mp3") == "https://audio.beingfine.cn/sentence/audio/6395260592326689.mp3"
    with pytest.raises(AudioError):
        sentence_audio_url("/sentence/audio/../../x.mp3")


def test_audio_cache_is_reused(tmp_path, monkeypatch):
    import bbdc.audio as audio
    monkeypatch.setattr(audio, "CACHE_DIR", tmp_path)
    calls = []
    def fake_download(url, timeout=15.0):
        calls.append(url)
        return b"ID3" + b"\x00" * 300
    monkeypatch.setattr(audio, "_download", fake_download)
    url = word_audio_url("testword")
    p1 = cached_audio(url)
    p2 = cached_audio(url)
    assert p1 == p2 and p1.exists() and p1.read_bytes().startswith(b"ID3")
    assert len(calls) == 1
    assert p1.parent.name == "word"


def test_audio_routes_serve_cached_mpeg(web, tmp_path, monkeypatch):
    c, store = web
    audio_file = tmp_path / "test.mp3"
    audio_file.write_bytes(b"ID3" + b"\x00" * 512)

    def fake_word(word, accent="US", timeout=15.0):
        return audio_file, "https://audio.beingfine.cn/x.mp3"

    def fake_sentence(word, index=0, timeout=15.0):
        return audio_file, "https://audio.beingfine.cn/sentence/audio/x.mp3"

    monkeypatch.setattr(app_module, "get_word_audio", fake_word)
    monkeypatch.setattr(app_module, "get_sentence_audio", fake_sentence)
    r = c.get("/api/audio/word/hzbcet4-12060?accent=UK")
    assert r.status_code == 200 and r.mimetype == "audio/mpeg"
    assert r.headers["X-Audio-Accent"] == "UK"
    assert r.data.startswith(b"ID3")
    r = c.get("/api/audio/sentence/hzbcet4-12060")
    assert r.status_code == 200 and r.mimetype == "audio/mpeg"
    r = c.get("/api/audio/sentence/hzbcet4-12060?index=1")
    assert r.status_code == 200 and r.headers["X-Audio-Example-Index"] == "1"
    assert c.get("/api/audio/word/not-a-word").status_code == 404


def test_audio_route_reports_fallback_on_cdn_error(web, monkeypatch):
    c, store = web
    def broken(word, accent="US", timeout=15.0):
        raise AudioError("官方音频暂不可用（HTTP 404）")
    monkeypatch.setattr(app_module, "get_word_audio", broken)
    r = c.get("/api/audio/word/hzbcet4-12060")
    assert r.status_code == 502
    js = r.get_json()
    assert js["fallback"] == "speechSynthesis" and "不可用" in js["error"]


def test_sentence_audio_selects_requested_example_and_mime(monkeypatch, tmp_path):
    import bbdc.audio as audio
    seen = []
    def fake_cached(url, timeout=15.0):
        seen.append(url)
        return tmp_path / "a.bin", url
    monkeypatch.setattr(audio, "cached_audio", fake_cached)
    word = {"examples": [
        {"audio": "/sentence/audio/one.mp3"},
        {"audio": "/sentence/custom/two.m4a"},
    ]}
    path, url = get_sentence_audio(word, index=1)
    assert url.endswith("/sentence/custom/two.m4a")
    assert sentence_audio_mimetype(url) == "audio/mp4"
    assert seen == [url]
    with pytest.raises(AudioError):
        get_sentence_audio(word, index=2)
