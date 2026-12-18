"""Optional per-customer access to a single loopback publisher behind TLS."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import stat
import threading
import time

from daodan.core import confinement


def _read(path: Path, limit: int) -> str:
    info = confinement.reject_link(path)
    if not info or not stat.S_ISREG(info.st_mode) or info.st_size > limit:
        raise ValueError("unavailable or oversized access file")
    return path.read_text(encoding="utf-8")


def bearer(path):
    if path is None:
        return None
    return _read(path, 512).strip()


class Access:
    """Reload grants per request so atomic replacements revoke immediately. Only token hashes are persisted."""

    def __init__(self, path):
        self.path = path
        self.lock = threading.Lock()
        self.hour = None
        self.usage = Counter()
        self.responses = Counter()

    def authorize(self, header):
        if self.path is None:
            return 200
        scheme, _, token = header.partition(" ")
        if scheme.lower() != "bearer" or not token or len(token) > 256 or not token.isascii():
            return 401
        try:
            grants = json.loads(_read(self.path, 1 << 20))
            grant = grants.get(hashlib.sha256(token.encode()).hexdigest())
            if not grant:
                return 403
            account, expires, limit = grant["account"], grant["expires"], grant["hourly_requests"]
            if not isinstance(account, str) or not account or type(expires) is not int or type(limit) is not int or limit < 1:
                return 503
        except (OSError, ValueError, KeyError, AttributeError, TypeError, RecursionError):
            return 503
        with self.lock:
            now = int(time.time())
            if now >= expires:
                return 403
            if now // 3600 != self.hour:
                self.hour = now // 3600
                self.usage.clear()
            if self.usage[account] >= limit:
                return 429
            self.usage[account] += 1
        return 200

    def record(self, status):
        with self.lock:
            self.responses[status] += 1

    def metrics(self):
        with self.lock:
            return {"responses": dict(self.responses), "active_accounts": len(self.usage)
                    if self.hour == int(time.time()) // 3600 else 0}
