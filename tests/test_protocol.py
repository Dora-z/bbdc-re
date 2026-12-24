import base64
import json
from pathlib import Path

from bbdc.protocol import IV, decrypt_data_body, encrypt_data_body, generate_sign, sign_content

FIX = Path(__file__).resolve().parent / "fixtures"


def test_sign_vector_matches_native_oracle():
    v = json.loads((FIX / "sign_vector.json").read_text(encoding="utf-8"))
    assert sign_content(v["params"]) == v["content"]
    assert generate_sign(v["params"], v["secret"]) == v["sign"]


def test_sign_ignores_existing_sign_field():
    v = json.loads((FIX / "sign_vector.json").read_text(encoding="utf-8"))
    p = dict(v["params"]); p["sign"] = "ignored"
    assert generate_sign(p, v["secret"]) == v["sign"]


def test_body_round_trip_and_iv():
    v = json.loads((FIX / "sign_vector.json").read_text(encoding="utf-8"))
    body = encrypt_data_body({"ok": True, "n": 2}, v["secret"])
    assert decrypt_data_body(body, v["secret"]) == {"ok": True, "n": 2}
    # AES-CBC with the fixed IV is deterministic
    assert body == encrypt_data_body({"ok": True, "n": 2}, v["secret"])
    assert IV == b"IscoolInitVector"


def test_captured_v3_response_decrypts():
    v = json.loads((FIX / "v3_encrypted.json").read_text(encoding="utf-8"))
    obj = decrypt_data_body(v["body"], v["secret"])
    assert isinstance(obj, dict)
    assert "update_time" in obj or "list" in obj
