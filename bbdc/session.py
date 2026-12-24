from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict

from .protocol import APP_ID, APP_VERSION, CHANNEL


ROOT = Path(__file__).resolve().parent.parent


@dataclass
class Session:
    token: str = ""
    secret: str = ""
    user_id: str = "9999"
    udid: str = ""
    umid: str = ""
    device: str = ""
    channel: str = CHANNEL
    version: str = APP_VERSION
    app_id: str = APP_ID
    timezone: str = "480"
    pad: str = "0"
    label: str = "官方访客会话（固定 guest 凭据）"
    account_name: str = "游客"
    phone: str = ""

    def public(self) -> Dict[str, Any]:
        return {
            "user_id": self.user_id,
            "label": self.label,
            "account_name": self.account_name,
            "phone": self.phone,
            "udid": self.udid,
            "channel": self.channel,
            "version": self.version,
            "has_token": bool(self.token),
            "has_secret": bool(self.secret),
        }

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Session":
        known = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in data.items() if k in known})

    @classmethod
    def default_guest(cls) -> "Session":
        config_path = ROOT / "config" / "guest.official.json"
        if not config_path.exists():
            # Public checkouts carry an example only. The web UI can still
            # start, and the user can add their own guest credentials or a
            # logged-in session without any official secret in this repo.
            return cls(label="未配置官方访客凭据（复制 config/guest.official.json.example）")
        raw = json.loads(config_path.read_text(encoding="utf-8"))
        return cls(
            token=raw.get("token", ""),
            secret=raw.get("secret", ""),
            user_id="9999",
            udid=raw.get("udid", ""),
            umid=raw.get("umid", ""),
            device=raw.get("device", ""),
            channel=raw.get("channel", CHANNEL),
            label="官方访客会话（固定 guest 凭据）",
            account_name="游客",
        )

    def save(self, path: Path | None = None) -> None:
        path = path or (ROOT / "data" / "session.json")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    @classmethod
    def load_or_guest(cls, path: Path | None = None) -> "Session":
        path = path or (ROOT / "data" / "session.json")
        if path.exists():
            try:
                existing = cls.from_dict(json.loads(path.read_text(encoding="utf-8")))
                if existing.token and existing.secret:
                    return existing
            except Exception:
                pass
        s = cls.default_guest()
        s.save(path)
        return s
