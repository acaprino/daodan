"""The vault: the values and the files the person gave to commands, in one file encrypted with a password they chose.

The file (`FILE`, in the per-user shared folder, never in a project nor in its `.daodan`) can be copied to another
computer, where the same password opens it. Without the password nobody reads it, Daodan included: a forgotten one
means writing the values again (`restart`, which sets the old file aside).

The encryption is `cryptography`'s, none of it ours: scrypt (RFC 7914) with the cost OWASP asks makes the key from the
password, Fernet (AES-128-CBC and HMAC-SHA256, its recipe for data at rest) seals the content. The password is not kept.
The key stays in the memory of this process (`unlock`), and the app gives it to the analyses it starts as it gives them
the engine's key, in the environment of the child, which takes it out before it starts anything (`handed`, `take`).
The operating system's own vault was not chosen: its content does not open on another computer (the owner, 24 December
2026).

A process without the password reads nothing and refuses to write (`Locked`). `only_here` makes one keep what it is
given in memory alone, until it ends: the analysis whose person did not want a vault.

Memory and CPU: `unlock` takes 128 MB for some tenths of a second, once. `state` and `read` read the whole file each time:
under a tenth of a millisecond for values, 15 and 43 ms with three files of 1 MB in it (measured, 24 December 2026).
"""
from __future__ import annotations

import base64
import contextlib
import json
import os
import tempfile
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

from daodan.core import egress

FILE, SCHEMA = "secrets.daodan-vault", "daodan.vault/1"
COST = {"n": 2**17, "r": 8, "p": 1}  # OWASP's Password Storage Cheat Sheet, scrypt
MOST = {"n": 2**20, "r": 16, "p": 4}  # a file from elsewhere cannot ask for more
LEAST_PASSWORD = 8  # characters
KEY_ENV = "DAODAN_VAULT_KEY"
SALT = 16  # bytes

_held: dict = {}  # `key` with the `salt` it was made with, or `memory`: this process's own content


class Locked(ValueError):
    """The vault is closed, or there is none yet."""


class WrongPassword(ValueError):
    """The password does not open the vault."""


def path() -> Path:
    return egress.shared_cache_dir() / FILE


def _sealed() -> dict | None:
    """The file as it is written; None where there is none. One that is not a vault is a ValueError, never an empty one."""
    try:
        text = path().read_text(encoding="utf-8")
    except FileNotFoundError:
        return None
    try:
        found = json.loads(text)
        cost = {name: found["scrypt"][name] for name in COST}
        if found["schema"] != SCHEMA or not isinstance(found["content"], str) or any(
                type(value) is not int or not 0 < value <= MOST[name] for name, value in cost.items()):
            raise ValueError
        return {"salt": base64.b64decode(found["scrypt"]["salt"], validate=True), "cost": cost,
                "content": found["content"]}
    except (ValueError, KeyError, TypeError):
        raise ValueError(f"{path()} is not a vault this version of Daodan reads") from None


def state() -> str:
    """`none` (no password chosen yet), `locked`, `open`, or `memory` (`only_here`)."""
    if "memory" in _held:
        return "memory"
    sealed = _sealed()
    return "none" if sealed is None else "open" if sealed["salt"] == _held.get("salt") else "locked"


def _write(salt: bytes, cost: dict, key: bytes, content: dict) -> None:
    target = path()
    target.parent.mkdir(parents=True, exist_ok=True)
    token = Fernet(key).encrypt(json.dumps(content).encode("utf-8")).decode("ascii")
    text = json.dumps({"schema": SCHEMA, "scrypt": {**cost, "salt": base64.b64encode(salt).decode("ascii")},
                       "content": token})
    descriptor, staging = tempfile.mkstemp(prefix=f".{FILE}-", dir=target.parent)  # 0600
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        os.replace(staging, target)
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(staging)


def unlock(password: str) -> None:
    """Open the vault with `password` for this process, or make it with that password where there is none."""
    if not isinstance(password, str) or not password:
        raise ValueError("a password is required")
    password = unicodedata.normalize("NFC", password)  # an accent has more than one form, and each keyboard its own (RFC 8265)
    with egress.locked():
        sealed = _sealed()
        if sealed is None and len(password) < LEAST_PASSWORD:
            raise ValueError(f"the password has at least {LEAST_PASSWORD} characters")
        salt, cost = (sealed["salt"], sealed["cost"]) if sealed else (os.urandom(SALT), COST)
        key = base64.urlsafe_b64encode(Scrypt(salt=salt, length=32, **cost).derive(password.encode("utf-8")))
        if sealed is None:
            _write(salt, cost, key, {})
        else:
            try:
                Fernet(key).decrypt(sealed["content"])
            except InvalidToken:
                raise WrongPassword("the password does not open the vault") from None
        _held.clear()
        _held.update(key=key, salt=salt)


def only_here() -> None:
    """Keep what this process is given in its memory alone."""
    _held.clear()
    _held["memory"] = {}


def close() -> None:
    _held.clear()


def read() -> dict:
    """The content; empty where the vault is closed, not there or not one that can be read (`state` says which)."""
    if "memory" in _held:
        return _held["memory"]
    try:
        sealed = _sealed()
    except (OSError, ValueError):
        return {}
    if sealed is None or sealed["salt"] != _held.get("salt"):
        return {}
    return json.loads(Fernet(_held["key"]).decrypt(sealed["content"]))


@contextlib.contextmanager
def changed():
    """The content, written again when the block ends well. `Locked` where the vault is not open."""
    with egress.locked():
        if (now := state()) not in ("open", "memory"):
            raise Locked("the vault is locked" if now == "locked" else "the vault has no password yet")
        content = read()
        yield content
        if now == "open":
            _write(_held["salt"], _sealed()["cost"], _held["key"], content)


def restart() -> Path | None:
    """Set the vault aside, for a person who forgot its password: a new one can be made. Where the old file went."""
    with egress.locked():
        _held.clear()
        if not path().exists():
            return None
        aside = path().with_name(f"{FILE}.{datetime.now(timezone.utc):%Y%m%dT%H%M%S%f}.old")
        os.replace(path(), aside)
        return aside


def handed() -> dict[str, str]:
    """What an analysis this process starts gets in its environment, to open the vault as it is open here."""
    if "key" not in _held:
        return {}
    return {KEY_ENV: f"{_held['key'].decode('ascii')}.{base64.urlsafe_b64encode(_held['salt']).decode('ascii')}"}


def take() -> None:
    """Take the key out of this process's environment, before it starts any other."""
    given = os.environ.pop(KEY_ENV, "")
    key, _, salt = given.partition(".")
    if key and salt:
        _held.clear()
        _held.update(key=key.encode("ascii"), salt=base64.urlsafe_b64decode(salt))
