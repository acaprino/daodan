"""What a password seals in a file: the one recipe of the vault (`vault`) and of a protected copy of a project file
(`project_file.copy`).

The encryption is `cryptography`'s, none of it ours: scrypt (RFC 7914) with the cost OWASP asks makes the key from the
password, Fernet (AES-128-CBC and HMAC-SHA256, its recipe for data at rest) seals the content and refuses one that was
changed. The file is JSON: its `schema`, the cost and the salt of `scrypt`, the sealed `content`. The password is not
kept, and nobody can recover it.

Memory and CPU: a key takes 128 MB for some tenths of a second. Sealing or opening 5 MB takes about 15 ms, 64 MB less than
half a second (measured, 24 December 2026).
"""
from __future__ import annotations

import base64
import json
import os
import unicodedata
from dataclasses import dataclass, field

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

COST = {"n": 2**17, "r": 8, "p": 1}  # OWASP's Password Storage Cheat Sheet, scrypt
MOST = {"n": 2**20, "r": 16, "p": 4}  # a file from elsewhere cannot ask for more
LEAST_PASSWORD = 8  # characters
SALT = 16  # bytes


class WrongPassword(ValueError):
    """The password does not open the file."""


@dataclass(frozen=True)
class Sealed:
    """A sealed file as it is written."""
    salt: bytes
    cost: dict
    content: str


@dataclass(frozen=True)
class Key:
    """What a password makes with the salt and the cost of one file: it opens that file, and every copy of it."""
    salt: bytes
    cost: dict
    secret: bytes = field(repr=False)


def start(schema: str) -> bytes:
    """The first bytes of a sealed file of `schema`, as `seal` writes them: they tell it from any other file."""
    return json.dumps({"schema": schema})[:-1].encode("ascii")


def read(text: str | bytes, schema: str) -> Sealed:
    """The sealed file of `schema` that `text` is. Any other, or one that asks for more work than `MOST`, is a ValueError."""
    try:
        found = json.loads(text)
        cost = {name: found["scrypt"][name] for name in COST}
        if found["schema"] != schema or not isinstance(found["content"], str) or any(
                type(value) is not int or not 0 < value <= MOST[name] for name, value in cost.items()):
            raise ValueError
        return Sealed(base64.b64decode(found["scrypt"]["salt"], validate=True), cost, found["content"])
    except (ValueError, KeyError, TypeError):
        raise ValueError(f"not a file of {schema}") from None


def key_of(password: str, sealed: Sealed | None = None) -> Key:
    """The key `password` makes: the one that opens `sealed` (`WrongPassword` where it does not), or one for a new file."""
    if not isinstance(password, str) or not password:
        raise ValueError("a password is required")
    password = unicodedata.normalize("NFC", password)  # an accent has more than one form, and each keyboard its own (RFC 8265)
    if sealed is None and len(password) < LEAST_PASSWORD:
        raise ValueError(f"the password has at least {LEAST_PASSWORD} characters")
    salt, cost = (sealed.salt, sealed.cost) if sealed else (os.urandom(SALT), COST)
    key = Key(salt, cost, base64.urlsafe_b64encode(Scrypt(salt=salt, length=32, **cost).derive(password.encode("utf-8"))))
    if sealed is not None:
        opened(sealed, key)
    return key


def opened(sealed: Sealed, key: Key) -> bytes:
    """The content of `sealed`; `WrongPassword` where `key` is of another password, or the content was changed."""
    try:
        return Fernet(key.secret).decrypt(sealed.content)
    except InvalidToken:
        raise WrongPassword("the password does not open the file") from None


def put(staging, target) -> None:
    """The file written whole at `staging` takes the place of `target`, once it is on the disk: a power cut leaves the
    old file or the new one, never an empty one. A `target` that another process holds open is waited for
    (`egress.replace`)."""
    from daodan.core import egress  # here: a project file is read without all that `egress` imports
    with open(staging, "rb+") as written:
        os.fsync(written.fileno())
    egress.replace(staging, target)


def seal(content: bytes, key: Key, schema: str) -> str:
    """The text of the file of `schema` that holds `content` for whoever has the password of `key`."""
    return json.dumps({"schema": schema, "scrypt": {**key.cost, "salt": base64.b64encode(key.salt).decode("ascii")},
                       "content": Fernet(key.secret).encrypt(content).decode("ascii")})
