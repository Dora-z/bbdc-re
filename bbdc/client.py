from __future__ import annotations

import gzip
import json
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, Iterable, List, Mapping, MutableMapping, Optional

from .protocol import (
    BASE_URL,
    REFERER,
    USER_AGENT,
    decrypt_data_body,
    generate_sign,
    parse_unencrypted,
)
from .session import Session


class BBDCError(Exception):
    def __init__(self, message: str, code: Any = None, error_body: Any = None, raw: Any = None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.error_body = error_body
        self.raw = raw


class BBDCClient:
    """A synchronous client for the reverse-engineered BBDC V3 API.

    The official client has a small amount of platform state (guest token/secret,
    device fingerprint, umid/udid). That state lives in a :class:`Session`.
    """

    def __init__(self, session: Optional[Session] = None, timeout: float = 25.0):
        self.session = session or Session.load_or_guest()
        self.timeout = timeout
        self.last_envelope: Optional[Dict[str, Any]] = None

    # ------------------------------------------------------------------ wire
    def _base_params(self, service: str, extra: Optional[Mapping[str, Any]] = None,
                     include_token: bool = True,
                     omit_fields: Iterable[str] = ()) -> Dict[str, str]:
        s = self.session
        params: Dict[str, str] = {
            "type": service,
            "app_id": str(s.app_id),
            "udid": str(s.udid),
            "umid": str(s.umid),
            "version": str(s.version),
            "user_id": str(s.user_id),
            "channel": str(s.channel),
            "device": str(s.device),
            "timestamp": str(int(time.time() * 1000)),
            "timezone": str(s.timezone),
            "pad": str(s.pad),
        }
        if include_token:
            params["token"] = str(s.token)
        if extra:
            for k, v in extra.items():
                if v is not None:
                    params[str(k)] = str(v)
        for k in omit_fields:
            params.pop(str(k), None)
        return params

    def _request(self, service: str, extra: Optional[Mapping[str, Any]] = None,
                 method: str = "GET", include_token: bool = True,
                 omit_fields: Iterable[str] = ()) -> Any:
        """Perform a V3 call and return the decoded `data_body` value."""
        s = self.session
        method = method.upper()
        params = self._base_params(service, extra, include_token, omit_fields)
        # sign is computed over all params except sign itself; use the session secret.
        params["sign"] = generate_sign(params, s.secret)
        encoded = urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
        ts = str(int(time.time() * 1000))
        url = f"{BASE_URL}/v3/{service}/{ts}"
        data: Optional[bytes] = None
        headers = {
            "Referer": REFERER,
            "User-Agent": USER_AGENT,
            "Accept-Encoding": "gzip",
        }
        if method == "GET":
            url = url + "?" + encoded
        else:
            data = encoded.encode("utf-8")
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout, context=ssl.create_default_context()) as resp:
                raw_bytes = resp.read()
                if resp.headers.get("Content-Encoding") == "gzip" or raw_bytes[:2] == b"\x1f\x8b":
                    raw_bytes = gzip.decompress(raw_bytes)
                raw_text = raw_bytes.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            raw_bytes = e.read()
            try:
                raw_text = gzip.decompress(raw_bytes).decode("utf-8", "replace") if raw_bytes[:2] == b"\x1f\x8b" else raw_bytes.decode("utf-8", "replace")
            except Exception:
                raw_text = str(e)
            raise BBDCError(f"HTTP {e.code}: {raw_text[:200]}", code=e.code, raw=raw_text) from e
        except Exception as e:
            raise BBDCError(f"网络请求失败: {e}", code="network") from e
        try:
            envelope = json.loads(raw_text)
        except Exception as e:
            raise BBDCError(f"响应不是合法 JSON: {raw_text[:200]}", raw=raw_text) from e

        code = envelope.get("result_code")
        if code != 200:
            eb = envelope.get("error_body") or {}
            msg = eb.get("user_msg") or eb.get("info") or eb.get("dev_info") or f"接口错误 {code}"
            raise BBDCError(str(msg), code=code, error_body=eb, raw=envelope)

        # Handle server-issued token/secret rotation exactly as CoolHttpResponse does.
        v3sec = envelope.get("v3_security") if isinstance(envelope.get("v3_security"), dict) else None
        if envelope.get("v3_security_overwrite") == 1 and v3sec:
            if v3sec.get("token"):
                s.token = str(v3sec["token"])
            if v3sec.get("secret"):
                s.secret = str(v3sec["secret"])
            s.save()
        else:
            # For the common case the same fixed credentials are returned, but
            # keep the session in sync if the server returns a different secret.
            if v3sec and v3sec.get("token") and v3sec.get("token") != "null":
                if s.token in ("", "0"):
                    s.token = str(v3sec["token"])
            if v3sec and v3sec.get("secret"):
                # only use it for decryption, do not clobber a user secret unless overwrite was requested
                pass

        self.last_envelope = envelope
        enc = envelope.get("data_encrypted", 0)
        body = envelope.get("data_body")
        if enc == 0:
            return parse_unencrypted(body)
        secret = (v3sec or {}).get("secret") or s.secret
        if secret == "null":
            secret = s.secret
        try:
            return decrypt_data_body(body, str(secret))
        except Exception as e:
            raise BBDCError(f"响应解密失败: {e}", code="decrypt", raw=envelope) from e

    # --------------------------------------------------------------- helpers
    def request(self, service: str, extra: Optional[Mapping[str, Any]] = None,
                method: str = "GET") -> Any:
        """Generic V3 request: service is e.g. ``bb/wordbook`` (without a leading /v3/)."""
        return self._request(service, extra=extra, method=method)

    # ------------------------------------------------------------ SMS login
    # Captured from the official 5.11.8 client:
    #   POST 2/sms/send/by-login  phone_number            (no user_id)
    #   POST 2/login/by-sms       phone_number, sms_code  (user_id=0, guest token)
    @staticmethod
    def _login_candidates(body: Any, envelope: Mapping[str, Any]) -> List[Dict[str, Any]]:
        out: List[Dict[str, Any]] = []
        # Do not include v3_security here: on error/guest responses it often
        # repeats the unchanged guest token. Only a real body or a rotated
        # session (applied by _request) may authenticate the login.
        queue: List[Any] = [body]
        seen: set = set()
        depth = 0
        while queue and depth < 4:
            nxt: List[Any] = []
            for item in queue:
                if isinstance(item, list) and len(item) == 1:
                    item = item[0]
                if not isinstance(item, Mapping) or id(item) in seen:
                    continue
                seen.add(id(item))
                out.append(dict(item))  # type: ignore[arg-type]
                for key in ("user", "user_info", "userinfo", "account", "login",
                            "session", "data", "auth", "result"):
                    if key in item:
                        nxt.append(item[key])  # type: ignore[index]
            queue = nxt
            depth += 1
        return out

    @staticmethod
    def _pick(candidates: Iterable[Mapping[str, Any]], keys: Iterable[str]) -> Any:
        for c in candidates:
            for key in keys:
                v = c.get(key)
                if v not in (None, "", 0, "0"):
                    return v
        return None

    def _apply_login_session(self, body: Any, before: tuple, envelope: Mapping[str, Any]) -> Dict[str, Any]:
        s = self.session
        candidates = self._login_candidates(body, envelope)
        token = self._pick(candidates, ("user_token", "userToken", "access_token", "login_token", "session_token", "token"))
        secret = self._pick(candidates, ("user_secret", "userSecret", "access_secret", "login_secret", "session_secret", "secret"))
        rotated = (s.token, s.secret) != before
        if not token and rotated:
            token = s.token
        if not secret and rotated:
            secret = s.secret
        if not token or not secret:
            raise BBDCError(
                "登录请求已返回成功，但响应中未找到 token/secret；该账号响应结构尚未验证。",
                code="login_parse", raw=body,
            )
        user_id = self._pick(candidates, ("user_id", "userId", "uid", "uid_str", "id"))
        name = self._pick(candidates, ("name", "nickname", "account_name", "user_name", "username"))
        phone = self._pick(candidates, ("phone", "phone_number", "mobile"))
        credentials_changed = (str(token), str(secret)) != (str(before[0]), str(before[1]))
        identity_changed = user_id is not None and str(user_id) not in ("0", "9999")
        if not credentials_changed and not identity_changed:
            raise BBDCError(
                "登录响应成功，但会话凭据没有变化；未找到账号 token/secret。",
                code="login_parse", raw=body,
            )
        s.token = str(token)
        s.secret = str(secret)
        if user_id is not None:
            s.user_id = str(user_id)
        elif s.user_id in ("", "0", "9999"):
            s.user_id = "0"
        s.label = "手机号验证码登录"
        if name:
            s.account_name = str(name)
        if phone:
            s.phone = str(phone)
        s.save()
        return {"user_id": s.user_id, "has_token": bool(s.token), "has_secret": bool(s.secret)}

    def send_login_sms(self, phone_number: str) -> Any:
        """Request an official login SMS. This sends a real message via BBDC."""
        return self._request(
            "2/sms/send/by-login", {"phone_number": str(phone_number)},
            method="POST", omit_fields=("user_id",),
        )

    def login_by_sms(self, phone_number: str, sms_code: str) -> Dict[str, Any]:
        """Exchange a phone + SMS code for the official account session."""
        before = (self.session.token, self.session.secret)
        body = self._request(
            "2/login/by-sms",
            {"phone_number": str(phone_number), "sms_code": str(sms_code), "user_id": "0"},
            method="POST",
        )
        info = self._apply_login_session(body, before, self.last_envelope or {})
        if not self.session.phone:
            self.session.phone = str(phone_number)
            self.session.save()
        return {"ok": True, "session": info}

    # ----------------------------------------------------------- core flows
    def get_guest_wordbooks(self) -> Dict[str, Any]:
        """Return the full official wordbook catalogue (the ``for-guest`` view)."""
        return self._request("3/bb/wordbooks/for-guest")

    def get_wordbook(self, book_code: str) -> Any:
        return self._request("bb/wordbook", {"book_code": book_code})

    def select_wordbook(self, book: Mapping[str, Any], newword: int = 0) -> Any:
        code = str(book.get("code") or "HZBCET4")
        version = book.get("version")
        extra = {"book_code": code, "book_version": str(version if version is not None else 3), "newword": str(newword)}
        return self._request("bb/user/wordbooks", extra=extra, method="POST")

    def get_studyplan(self, mainbook_id: Optional[Any] = None, mainbook_type: Any = 0) -> Any:
        extra = {}
        if mainbook_id is not None:
            extra = {"mainbook_id": str(mainbook_id), "mainbook_type": str(mainbook_type)}
        return self._request("bb/studyplan", extra)

    def get_dashboard(self) -> Any:
        return self._request("bb/dashboard")

    def get_app_configs(self) -> Any:
        return self._request("2/app-configs")

    def get_review_task(self) -> Any:
        return self._request("bb/user-stat/review-task")

    def get_new_words(self) -> Any:
        return self._request("bb/user-stat/new-words")

    def upload_book_progress(self, processes: Iterable[Mapping[str, Any]]) -> Any:
        """Upload ``LibBookProcess`` style bom entries:
        ``{"code": <book>, "pct_real": int, "pct_threshold": int, "src": int, "ts": int}``.
        """
        stat = json.dumps(list(processes), ensure_ascii=False, separators=(",", ":"))
        return self._request("bb/wordbook/learning", {"stat": stat}, method="POST")

    def get_user_stat_process(self, word_ids: Iterable[int]) -> Any:
        ids = ",".join(str(x) for x in word_ids)
        return self._request("bb/user-stat/process/lt/by-word-ids", {"word_ids": ids})

    # --------------------------------------------------------- sync family
    @staticmethod
    def _stat_json(stat: Any) -> str:
        if isinstance(stat, str):
            return stat
        return json.dumps([] if stat is None else stat, ensure_ascii=False, separators=(",", ":"))

    def sync_review_tasks(self, stat: Any = None) -> Any:
        """POST bb/user-stat/review-task; stat is a JSON list (ReviewTaskInfo)."""
        return self._request("bb/user-stat/review-task", {"stat": self._stat_json(stat)}, method="POST")

    def sync_new_words(self, stat: Any = None, last_sync_time: str = "1999-01-01 01:01:01") -> Any:
        """POST bb/user-stat/new-words; returns {diff, sync_time, updated_zpks}."""
        return self._request("bb/user-stat/new-words", {"stat": self._stat_json(stat), "last_sync_time": last_sync_time}, method="POST")

    def sync_word_process(self, stat: Any = None, last_sync_time: str = "1999-01-01 01:01:01") -> Any:
        """POST bb/user-stat/process; returns {diff, sync_time}."""
        return self._request("bb/user-stat/process", {"stat": self._stat_json(stat), "last_sync_time": last_sync_time}, method="POST")

    def sync_wordlist(self, stat: Any = None, last_sync_time: str = "1999-01-01 01:01:01") -> Any:
        return self._request("bb/user-stat/wordlist", {"stat": self._stat_json(stat), "last_sync_time": last_sync_time}, method="POST")

    def sync_notes(self, stat: Any = None, last_sync_time: str = "1999-01-01 01:01:01") -> Any:
        return self._request("bb/user-stat/note/report", {"stat": self._stat_json(stat), "last_sync_time": last_sync_time}, method="POST")

    def sync_learn_duration(self, stat: Any = None) -> Any:
        return self._request("bb/user-stat/learn-duration", {"stat": self._stat_json(stat)}, method="POST")

    def sync_process_history2(self, stat: Any = None) -> Any:
        return self._request("bb/user-stat/process-history2", {"stat": self._stat_json(stat)}, method="POST")

    def report_study(self, stat: Any = None) -> Any:
        return self._request("2/bb/user-stat/study", {"stat": self._stat_json(stat)}, method="POST")

    def upload_search_logs(self, logs: Optional[Iterable[Mapping[str, Any]]] = None) -> Any:
        return self._request("bb/wordbook/search-logs", {"logs": self._stat_json(list(logs or []))}, method="POST")

    def get_wordbook_upgrades(self, books: Iterable[Any]) -> Any:
        """GET bb/wordbook/upgrades; books is a list of (code, version) or dicts.

        Official wire format: ``code,version;code,version`` (semicolon separated).
        """
        parts = []
        for b in books:
            if isinstance(b, Mapping):
                code, version = b.get("code"), b.get("version")
            else:
                code, version = b
            parts.append(f"{code},{version}")
        return self._request("bb/wordbook/upgrades", {"books": ";".join(parts)})

    def sync_sushua_process(self, stat: Any = None, last_sync_time: str = "1999-01-01 01:01:01") -> Any:
        return self._request("bb/user-stat/sushua-process", {"stat": self._stat_json(stat), "last_sync_time": last_sync_time}, method="POST")

    def report_playback_duration(self, datas: Any = None) -> Any:
        return self._request("bb/user-stat/playback-duration", {"datas": self._stat_json(datas)}, method="POST")
