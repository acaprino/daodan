"""The vault: the values and the files the person gave to commands, in one file encrypted with a password they chose.

The file (`FILE`, in the per-user shared folder, never in a project nor in its `.daodan`) can be copied to another
computer, where the same password opens it. Without the password nobody reads it, Daodan included: a forgotten one
means writing the values again (`restart`, which sets the old file aside).

How a password seals it is `sealing`'s. The key stays in the memory of this process (`unlock`), and the app gives it to
the analyses it starts as it gives them the engine's key, in the environment of the child, which takes it out before it
starts anything (`handed`, `take`).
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
from datetime import datetime, timezone
from pathlib import Path

from daodan.core import egress, sealing
from daodan.core.sealing import LEAST_PASSWORD, WrongPassword  # noqa: F401 - of the vault's password too, for its callers

FILE, SCHEMA = "secrets.daodan-vault", "daodan.vault/1"
KEY_ENV = "DAODAN_VAULT_KEY"

_held: dict = {}  # `key` with the `salt` it was made with, or `memory`: this process's own content


class Locked(ValueError):
    """The vault is closed, or there is none yet."""


def path() -> Path:
    return egress.shared_cache_dir() / FILE


def _sealed() -> sealing.Sealed | None:
    """The file as it is written; None where there is none. One that is not a vault is a ValueError, never an empty one."""
    try:
        text = path().read_text(encoding="utf-8")
    except FileNotFoundError:
        return None
    try:
        return sealing.read(text, SCHEMA)
    except ValueError:
        raise ValueError(f"{path()} is not a vault this version of Daodan reads") from None


def state() -> str:
    """`none` (no password chosen yet), `locked`, `open`, or `memory` (`only_here`)."""
    if "memory" in _held:
        return "memory"
    sealed = _sealed()
    return "none" if sealed is None else "open" if sealed.salt == _held.get("salt") else "locked"


def _write(salt: bytes, cost: dict, key: bytes, content: dict) -> None:
    target = path()
    target.parent.mkdir(parents=True, exist_ok=True)
    text = sealing.seal(json.dumps(content).encode("utf-8"), sealing.Key(salt, cost, key), SCHEMA)
    descriptor, staging = tempfile.mkstemp(prefix=f".{FILE}-", dir=target.parent)  # 0600
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        sealing.put(staging, target)
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(staging)


def unlock(password: str) -> None:
    """Open the vault with `password` for this process, or make it with that password where there is none."""
    with egress.locked():
        sealed = _sealed()
        key = sealing.key_of(password, sealed)
        if sealed is None:
            _write(key.salt, key.cost, key.secret, {})
        _held.clear()
        _held.update(key=key.secret, salt=key.salt)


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
    if sealed is None or sealed.salt != _held.get("salt"):
        return {}
    return json.loads(sealing.opened(sealed, sealing.Key(sealed.salt, sealed.cost, _held["key"])))


@contextlib.contextmanager
def changed():
    """The content, written again when the block ends well. `Locked` where the vault is not open. The file is read once,
    and one that cannot be read now is its error: what is written back is never an empty content in its place."""
    with egress.locked():
        if "memory" in _held:
            yield _held["memory"]
            return
        sealed = _sealed()
        if sealed is None or sealed.salt != _held.get("salt"):
            raise Locked("the vault has no password yet" if sealed is None else "the vault is locked")
        key = sealing.Key(sealed.salt, sealed.cost, _held["key"])
        content = json.loads(sealing.opened(sealed, key))
        yield content
        _write(key.salt, key.cost, key.secret, content)


def restart() -> Path | None:
    """Set the vault aside, for a person who forgot its password: a new one can be made. Where the old file went."""
    with egress.locked():
        _held.clear()
        if not path().exists():
            return None
        aside = path().with_name(f"{FILE}.{datetime.now(timezone.utc):%Y%m%dT%H%M%S%f}.old")
        egress.replace(path(), aside)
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
