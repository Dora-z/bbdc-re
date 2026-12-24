import hashlib
import json
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from bbdc.zpk import ZPK_IV, decode_zpk_bytes, apply_zpk, parse_example, parse_examples


def _varint(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def _make_zpk(word, doc):
    payload = json.dumps(doc, ensure_ascii=False).encode("utf-8")
    inner = b"\x0a" + _varint(len(payload)) + payload
    kn = (-len(inner)) % 16 or 16
    inner += bytes([kn]) * kn
    key = hashlib.md5(word.encode()).hexdigest().encode("ascii")
    enc = Cipher(algorithms.AES(key), modes.CBC(ZPK_IV)).encryptor()
    ct = enc.update(inner) + enc.finalize()
    return b"\x0a" + _varint(len(ct)) + ct


def test_host_zpk_decoder_and_mapping():
    doc = {
        "word": "probe", "us_pron": "p", "uk_pron": "p", "spell": ["probes"],
        "confuse_v2": [{"w": "probe2", "i": "x", "p": 1}],
        "phrase": [{"t": 2, "p": [{"en": "probe it", "cn": "测试", "exams": []}]}],
        "example": json.dumps({"data": [{"g": [{"s": [{
            "e": "This is a <b>probe</b>.", "c": "这是测试。",
            "u": "/sentence/audio/1.mp3", "b": "book", "fid": "1"},
            {"e": "A second <b>probe</b>.", "c": "第二个测试。",
             "u": "/sentence/custom/2.m4a", "b": "film", "fid": "2"}]}]}]}),
    }
    raw = _make_zpk("probe", doc)
    z = decode_zpk_bytes(raw, "probe")
    assert z["word"] == "probe" and z["spell"] == ["probes"]
    entry = {"word": "probe"}
    apply_zpk(entry, z)
    assert entry["example"] == "This is a probe."
    assert entry["example_audio"] == "/sentence/audio/1.mp3"
    assert entry["phrases"][0]["kind"] == "collocation"
    assert entry["confusable_v2"][0]["sp"] == 0
    assert parse_example(z["example"])[0] == "This is a probe."
    assert len(parse_examples(z["example"])) == 2
    assert len(entry["examples"]) == 2
    assert entry["examples"][1]["source"] == "film"
    assert entry["examples"][1]["audio"].endswith("2.m4a")
