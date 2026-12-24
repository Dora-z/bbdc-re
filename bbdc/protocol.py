"""Wire protocol primitives for the BBDC V3 API.

Reverse-engineered from the official client and verified against live requests:

* Sign:  MD5( Base64( AES-256-CBC-PKCS7( sorted "k=v&..." content, key=secret, iv=IscoolInitVector ) ) )
* Body:  Base64( AES-256-CBC-PKCS7( JSON, key=secret, iv=IscoolInitVector ) )
"""
from __future__ import annotations

import base64
import hashlib
import json
from typing import Any, Mapping, MutableMapping

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.padding import PKCS7

IV = b"IscoolInitVector"
BASE_URL = "https://api.beingfine.cn"
APP_ID = "600000001"
APP_VERSION = "5.11.8"
CHANNEL = "Baidu"
USER_AGENT = "okhttp/4.12.0 bbdc/5.11.8"
REFERER = "https://app.bbdc.cn"


def _aes_encrypt(data: bytes, secret: str) -> bytes:
    key = secret.encode("utf-8")
    if len(key) != 32:
        raise ValueError(f"secret must be 32 UTF-8 bytes, got {len(key)}")
    padder = PKCS7(128).padder()
    padded = padder.update(data) + padder.finalize()
    enc = Cipher(algorithms.AES(key), modes.CBC(IV)).encryptor()
    return enc.update(padded) + enc.finalize()


def _aes_decrypt(data: bytes, secret: str) -> bytes:
    key = secret.encode("utf-8")
    if len(key) != 32:
        raise ValueError(f"secret must be 32 UTF-8 bytes, got {len(key)}")
    if not data or len(data) % 16:
        raise ValueError("ciphertext must be a non-empty multiple of 16 bytes")
    dec = Cipher(algorithms.AES(key), modes.CBC(IV)).decryptor()
    padded = dec.update(data) + dec.finalize()
    unpadder = PKCS7(128).unpadder()
    return unpadder.update(padded) + unpadder.finalize()


def sign_content(params: Mapping[str, Any]) -> str:
    """Content string hashed by the official client: sorted raw key=value pairs."""
    items = sorted((str(k), "" if v is None else str(v)) for k, v in params.items() if str(k) != "sign")
    return "&".join(f"{k}={v}" for k, v in items)


def generate_sign(params: Mapping[str, Any], secret: str) -> str:
    content = sign_content(params).encode("utf-8")
    ciphertext = _aes_encrypt(content, secret)
    return hashlib.md5(base64.b64encode(ciphertext)).hexdigest()


def encrypt_data_body(obj: Any, secret: str) -> str:
    text = obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return base64.b64encode(_aes_encrypt(text.encode("utf-8"), secret)).decode("ascii")


def decrypt_data_body(data_body: str, secret: str) -> Any:
    """Decrypt a V3 `data_body` (or parse an unencrypted JSON/object body)."""
    if data_body is None or data_body == "":
        return None
    if not isinstance(data_body, str):
        return data_body
    ct = base64.b64decode(data_body + "=" * ((4 - len(data_body) % 4) % 4))
    plain = _aes_decrypt(ct, secret).decode("utf-8")
    return json.loads(plain)


def parse_unencrypted(data_body: Any) -> Any:
    if data_body is None or data_body == "":
        return None
    if isinstance(data_body, str):
        return json.loads(data_body)
    return data_body
