from __future__ import annotations

"""Official audio proxy with a small local cache.

The Android app plays word audio from
``<audio-cdn>/speeches/{US,UK}/{US,UK}-speech/<word>.mp3`` and example audio
from the ``u`` field (``/sentence/audio/<fid>.mp3``) of a ZPK example.
Both hosts are reachable without a session token.  The web client asks this
module for bytes, so the browser never needs to know the CDN path and can
fall back to SpeechSynthesis when the network or CDN is unavailable.
"""

import hashlib
import os
import re
import tempfile
import threading
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from .store import DATA_DIR

AUDIO_BASE = "https://audio.beingfine.cn"
CACHE_DIR = DATA_DIR / "audio_cache"
MAX_AUDIO_BYTES = 8 * 1024 * 1024
SENTENCE_PATH_RE = re.compile(r"^/sentence/(?:audio|custom)/[A-Za-z0-9_-]+\.(?:mp3|m4a)$", re.IGNORECASE)

_download_lock = threading.Lock()


class AudioError(RuntimeError):
    pass


def normalize_accent(accent: Any) -> str:
    return "UK" if str(accent or "").upper() == "UK" else "US"


def word_audio_url(word: str, accent: str = "US") -> str:
    """Build the same URL as LexisFileSystem.wordUs/UkSpeechMp3Url.

    The official filenames preserve case and spelling (for example both
    ``OK.mp3`` and ``ok.mp3`` exist); spaces are percent-encoded as %20.
    """
    if not word or not str(word).strip():
        raise AudioError("缺少单词拼写")
    accent = normalize_accent(accent)
    filename = urllib.parse.quote(str(word), safe="")
    return f"{AUDIO_BASE}/speeches/{accent}/{accent}-speech/{filename}.mp3"


def sentence_audio_url(path: str) -> str:
    """Validate and resolve an official ZPK sentence audio path."""
    path = str(path or "")
    if not SENTENCE_PATH_RE.match(path):
        raise AudioError("官方例句音频路径无效")
    return AUDIO_BASE + path


def _cache_path(url: str) -> Path:
    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()
    sub = "sentence" if "/sentence/" in url else "word"
    suffix = ".m4a" if urllib.parse.urlsplit(url).path.lower().endswith(".m4a") else ".mp3"
    return CACHE_DIR / sub / (digest + suffix)


def sentence_audio_mimetype(url: str) -> str:
    return "audio/mp4" if urllib.parse.urlsplit(str(url or "")).path.lower().endswith(".m4a") else "audio/mpeg"


def _looks_like_audio(data: bytes) -> bool:
    if len(data) < 128:
        return False
    if data.startswith(b"ID3") or data.startswith(b"RIFF") or data.startswith(b"OggS"):
        return True
    if len(data) >= 12 and data[4:8] == b"ftyp":
        return True
    # MPEG audio frame sync (MP3 without an ID3 tag)
    return data[0] == 0xFF and (data[1] & 0xE0) == 0xE0


def _download(url: str, timeout: float = 15.0) -> bytes:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (bbdc-re official audio cache)",
            "Accept": "audio/mpeg,audio/*;q=0.9,*/*;q=0.1",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if getattr(resp, "status", 200) != 200:
                raise AudioError(f"官方音频返回 HTTP {resp.status}")
            data = resp.read(MAX_AUDIO_BYTES + 1)
    except urllib.error.HTTPError as exc:
        raise AudioError(f"官方音频暂不可用（HTTP {exc.code}）") from exc
    except Exception as exc:
        raise AudioError(f"官方音频下载失败：{exc}") from exc
    if len(data) > MAX_AUDIO_BYTES:
        raise AudioError("官方音频文件过大")
    if not _looks_like_audio(data):
        raise AudioError("官方音频响应格式异常")
    return data


def cached_audio(url: str, timeout: float = 15.0) -> Path:
    """Return a cached audio path, downloading atomically on first use."""
    path = _cache_path(url)
    if path.exists() and path.stat().st_size > 128:
        return path
    with _download_lock:
        if path.exists() and path.stat().st_size > 128:
            return path
        data = _download(url, timeout=timeout)
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix=".audio-", suffix=".mp3", dir=str(path.parent))
        try:
            with os.fdopen(fd, "wb") as fh:
                fh.write(data)
            os.replace(tmp_name, path)
        except Exception:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise
    return path


def get_word_audio(word: Dict[str, Any], accent: str = "US", timeout: float = 15.0) -> Tuple[Path, str]:
    url = word_audio_url(str(word.get("word") or ""), accent)
    return cached_audio(url, timeout=timeout), url


def get_sentence_audio(word: Dict[str, Any], index: int = 0, timeout: float = 15.0) -> Tuple[Path, str]:
    examples = word.get("examples") or []
    if examples:
        try:
            idx = int(index)
        except (TypeError, ValueError):
            raise AudioError("例句序号无效")
        if idx < 0 or idx >= len(examples):
            raise AudioError("该词条没有这个例句")
        path = examples[idx].get("audio") or ""
    else:
        path = word.get("example_audio") or ""
    if not path:
        raise AudioError("该词条没有官方例句音频")
    url = sentence_audio_url(path)
    return cached_audio(url, timeout=timeout), url


def audio_urls_for_word(word: Dict[str, Any]) -> Dict[str, Optional[str]]:
    """Expose capability metadata without leaking the CDN host to the client."""
    return {
        "word_us": f"/api/audio/word/{word.get('id')}?accent=US" if word.get("word") else None,
        "word_uk": f"/api/audio/word/{word.get('id')}?accent=UK" if word.get("word") else None,
        "example": f"/api/audio/sentence/{word.get('id')}" if word.get("example_audio") else None,
    }
