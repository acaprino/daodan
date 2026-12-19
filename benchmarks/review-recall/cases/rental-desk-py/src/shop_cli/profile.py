"""Where the CLI keeps the server address and the session token."""

from __future__ import annotations

import contextlib
import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path

DEFAULT_SERVER = "http://127.0.0.1:8040"


def profile_path() -> Path:
    explicit = os.environ.get("RENTDESK_PROFILE")
    if explicit:
        return Path(explicit)
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "rentdesk" / "profile.json"


@dataclass
class Profile:
    server: str = DEFAULT_SERVER
    token: str | None = None
    username: str | None = None
    zone: str = "Europe/Rome"
    currency: str = "EUR"

    @classmethod
    def load(cls, path: Path | None = None) -> Profile:
        target = path or profile_path()
        profile = cls()
        if target.is_file():
            try:
                data = json.loads(target.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                data = {}
            for key in ("server", "token", "username", "zone", "currency"):
                if isinstance(data.get(key), str):
                    setattr(profile, key, data[key])
        profile.server = os.environ.get("RENTDESK_SERVER", profile.server)
        profile.token = os.environ.get("RENTDESK_TOKEN", profile.token)
        return profile

    def save(self, path: Path | None = None) -> Path:
        target = path or profile_path()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")
        with contextlib.suppress(OSError):
            target.chmod(0o600)
        return target
