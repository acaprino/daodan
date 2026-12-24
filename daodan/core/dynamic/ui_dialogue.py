"""The conversation of a UI exploration with the person: what it does, what it sees, and what it needs to go on.

An exploration says what it does (`say`), shows the screen it is on (`show`, a PNG) and asks the person for the datum
it cannot go on without (`ask`: a text, one of a few choices, or a secret such as a password or a one-time code). The
app shows the conversation as a chat and answers (`reply`); the person can also write to the exploration (`tell`), which
reads it when it chooses its next move (`told`). The model never answers a request and never reads an answer here: the
session that asked does, and decides what the model is told (`available`, `declined`).

The exploration and the app are different processes, as a held connection and the app are (`egress`): the conversation
of a project is its row of one file of the per-user shared folder (`FILE`), written whole under `egress.locked`, and its
pictures are files beside it. `begin` starts a conversation with a new `token`, which every request carries in its id:
an answer to a request of an earlier exploration is refused. `end` closes the requests still open; the conversation
stays to be read until the next `begin`.

An answer is in the file until the exploration reads it, then it is removed: the conversation keeps only that it was
given, and of a secret never the value. While it is there only the process that asked can read it (`_sealed`): the
request carries a public key made for it alone, whose private half never leaves that process. Nothing here is sent to a
model, and no text of the conversation is an instruction to Daodan.

Where nobody answers (`egress.answerable`: MCP, the command line) `ask` returns `unanswerable` at once and waits for
nothing.
"""
from __future__ import annotations

import base64
import contextlib
import hashlib
import secrets
import shutil
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from daodan.core import egress
from daodan.core.embedding_worker import shared_cache_dir

FILE, PICTURES = "ui-dialogue.json", "ui-dialogue"
POLL = egress.POLL
WAIT = 600  # seconds a request waits for the person before it expires: the app the exploration drives stays up meanwhile
MESSAGES = 400  # the most a conversation keeps: the oldest go first, never a request still open
TEXT, OPTIONS = 2000, 12  # characters of one text, choices of one request
PASSWORDS = ("open", "new", "again")  # the vault's (`daodan.core.vault`): the one that opens it, a new one, the new one repeated
PICTURE = 1024 * 1024  # bytes of one picture
PNG = b"\x89PNG\r\n\x1a\n"
NEEDS = ("input", "choice", "secret")
SECRET = "••••"  # what the conversation keeps of a secret answer


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _text(value, most: int = TEXT) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("a text is required")
    return value.strip()[:most]


def _row(shared: dict, project: str) -> dict:
    row = shared.get(project)
    if not isinstance(row, dict) or not isinstance(row.get("messages"), list):
        return {"token": "", "next": 1, "messages": [], "answers": {}}
    return row


def _folder(project: str) -> Path:
    return shared_cache_dir() / PICTURES / hashlib.sha256(project.encode("utf-8")).hexdigest()[:16]


def _add(project: str, message: dict) -> dict:
    """`message` at the end of the project's conversation, with its number and instant, and a request with its id."""
    with egress.locked():
        shared = egress._read(FILE)
        row = _row(shared, project)
        message = {"n": row["next"], "at": _now(), **message}
        if message["kind"] == "ask":
            message["id"] = f"{row['token']}-{message['n']}"  # in this write: the page reads without the lock, and answers by the id
        row["next"] += 1
        row["messages"].append(message)
        extra = len(row["messages"]) - MESSAGES
        if extra > 0:
            kept, dropped = [], 0
            for item in row["messages"]:
                if dropped < extra and item.get("state") != "waiting":
                    dropped += 1
                    if item.get("picture"):
                        (_folder(project) / item["picture"]).unlink(missing_ok=True)
                else:
                    kept.append(item)
            row["messages"] = kept
        shared[project] = row
        egress._write(FILE, shared)
    return message


def begin(project: str) -> str:
    """An exploration starts: the conversation of the one before is gone. Returns the new conversation's token."""
    token = secrets.token_hex(4)
    with egress.locked():
        shared = egress._read(FILE)
        shared[project] = {"token": token, "next": 1, "messages": [], "answers": {}}
        egress._write(FILE, shared)
    shutil.rmtree(_folder(project), ignore_errors=True)
    return token


def end(project: str) -> None:
    """An exploration ends: its requests still open expire, and no answer is left in the file."""
    with egress.locked():
        shared = egress._read(FILE)
        row = _row(shared, project)
        for message in row["messages"]:
            if message.get("state") == "waiting":
                message["state"] = "expired"
        row["answers"] = {}
        if row["token"]:
            shared[project] = row
            egress._write(FILE, shared)


def say(project: str, text: str) -> dict:
    """The exploration says what it does or found."""
    return _add(project, {"from": "explorer", "kind": "update", "text": _text(text)})


def show(project: str, png: bytes, caption: str) -> dict:
    """The exploration shows the screen it is on: a PNG of at most `PICTURE` bytes, with what it shows in words."""
    if not isinstance(png, bytes) or not png.startswith(PNG) or len(png) > PICTURE:
        raise ValueError("a PNG picture of at most 1 MiB is required")
    text = _text(caption)
    name = f"{secrets.token_hex(8)}.png"
    folder = _folder(project)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_bytes(png)
    return _add(project, {"from": "explorer", "kind": "screenshot", "text": text, "picture": name})


def tell(project: str, text: str) -> dict:
    """The person writes to the exploration."""
    return _add(project, {"from": "person", "kind": "said", "text": _text(text)})


def told(project: str, after: int = 0) -> list[dict]:
    """What the person wrote after message `after`, oldest first: `{"n", "text"}`. A hint for the session, which
    stays the one that validates every move."""
    return [{"n": item["n"], "text": item["text"]} for item in _row(egress._read(FILE), project)["messages"]
            if item.get("kind") == "said" and item["n"] > after]


def _need(need: dict) -> dict:
    if not isinstance(need, dict) or need.get("kind") not in NEEDS:
        raise ValueError(f"a request is one of {', '.join(NEEDS)}")
    asked = {"kind": need["kind"], "question": _text(need.get("question"))}
    if need["kind"] == "secret" and need.get("password") in PASSWORDS:
        asked["password"] = need["password"]
    if isinstance(need.get("context"), str) and need["context"].strip():
        asked["context"] = need["context"].strip()[:TEXT]
    if need["kind"] == "choice":
        options = need.get("options")
        if (not isinstance(options, list) or not 2 <= len(options) <= OPTIONS or len(set(options)) != len(options)
                or not all(isinstance(option, str) and option.strip() for option in options)):
            raise ValueError("a choice has 2 to 12 distinct options")
        asked["options"] = [option.strip()[:160] for option in options]
    return asked


def _agreed(own: X25519PrivateKey, other: str) -> Fernet:
    """The cipher two processes share, each with its private key and the other's public one: X25519 and HKDF."""
    shared = own.exchange(X25519PublicKey.from_public_bytes(bytes.fromhex(other)))
    return Fernet(base64.urlsafe_b64encode(HKDF(hashes.SHA256(), 32, None, b"daodan.dialogue/1").derive(shared)))


def _sealed(value: str, asker: str) -> dict:
    """`value` as only the process that holds the private half of `asker` reads it."""
    own = X25519PrivateKey.generate()
    return {"key": own.public_key().public_bytes_raw().hex(),
            "sealed": _agreed(own, asker).encrypt(value.encode("utf-8")).decode("ascii")}


def ask(project: str, need: dict, *, stop: threading.Event | None = None, seconds: float = WAIT) -> dict:
    """Ask the person for what the exploration needs, and wait for the answer.

    `need` is `{"kind": "input" | "choice" | "secret", "question", "context"?, "options"?}`, with `password` (`PASSWORDS`)
    for a secret that is the vault's password. Returns `{"state": "answered", "value": str}`, or a state without a value:
    `declined` (the person said no), `expired` (nobody answered within `seconds`, or the exploration ended), `stopped`
    (`stop` was set) or `unanswerable` (no person answers this process). The value is read once and is no longer in the
    file."""
    asked = _need(need)
    if not egress.answerable(project):
        return {"state": "unanswerable"}
    stop, own = stop or threading.Event(), X25519PrivateKey.generate()
    with egress.locked():
        if not _row(egress._read(FILE), project)["token"]:
            begin(project)
        ask_id = _add(project, {"from": "explorer", "kind": "ask", "text": asked["question"], "ask": asked,
                                "state": "waiting", "key": own.public_key().public_bytes_raw().hex()})["id"]
    deadline = time.monotonic() + seconds
    while True:
        with egress.locked():
            shared = egress._read(FILE)
            row = _row(shared, project)
            current = next((item for item in row["messages"] if item.get("id") == ask_id), None)
            state = current.get("state") if current else "expired"
            if state != "waiting":
                answer = row["answers"].pop(ask_id, None)
                if answer is not None:
                    shared[project] = row
                    egress._write(FILE, shared)
                if state == "answered" and answer:
                    value = _agreed(own, answer["key"]).decrypt(answer["sealed"]).decode("utf-8")
                    return {"state": "answered", "value": value}
                return {"state": state if state in ("declined", "expired") else "expired"}
            if stop.is_set() or time.monotonic() >= deadline:
                if current is not None:
                    current["state"] = "expired"
                row["answers"].pop(ask_id, None)
                shared[project] = row
                egress._write(FILE, shared)
                return {"state": "stopped" if stop.is_set() else "expired"}
        stop.wait(POLL)


def reply(project: str, ask_id: str, value: str | None) -> None:
    """The person's answer to the request `ask_id`: a text, one of its options, or None to decline. A request that is
    not waiting (answered, expired, of another exploration) refuses the answer."""
    with egress.locked():
        shared = egress._read(FILE)
        row = _row(shared, project)
        message = next((item for item in row["messages"] if item.get("id") == ask_id and item.get("state") == "waiting"), None)
        if message is None:
            raise ValueError("this request no longer waits for an answer")
        if value is None:
            message["state"] = "declined"
        else:
            if not isinstance(value, str) or not value or len(value) > TEXT:
                raise ValueError("an answer is a text of at most 2000 characters")
            asked = message["ask"]
            if asked["kind"] == "choice" and value not in asked["options"]:
                raise ValueError("the answer is not one of the options")
            message["state"] = "answered"
            message["answer"] = SECRET if asked["kind"] == "secret" else value
            row["answers"][ask_id] = _sealed(value, message["key"])
        shared[project] = row
        egress._write(FILE, shared)


def password_of(project: str, ask_id: str) -> str | None:
    """Which password of the vault the request asked (`PASSWORDS`); None where it asked something else."""
    return next((item["ask"].get("password") for item in _row(egress._read(FILE), project)["messages"]
                 if item.get("id") == ask_id), None)


def asks_secret(project: str) -> bool:
    """Whether a request for a secret waits. What the person writes meanwhile (`tell`) would be kept as written."""
    return any(item.get("state") == "waiting" and item["ask"]["kind"] == "secret"
               for item in _row(egress._read(FILE), project)["messages"])


class Conversation:
    """The conversation of one project, for the session that explores it: `say`, `show`, `ask` and `told` without
    the project's name."""

    def __init__(self, project: str):
        self.project = project

    def say(self, text: str) -> dict:
        return say(self.project, text)

    def show(self, png: bytes, caption: str) -> dict:
        return show(self.project, png, caption)

    def ask(self, need: dict, **options) -> dict:
        return ask(self.project, need, **options)

    def told(self, after: int = 0) -> list[dict]:
        return told(self.project, after)


@contextlib.contextmanager
def conversation(project: str):
    """A new conversation for the length of one exploration: its open requests expire when it ends."""
    begin(project)
    try:
        yield Conversation(project)
    finally:
        end(project)


def summary(project: str) -> dict:
    """What the app's state says of the conversation, so that a page knows when to read it again."""
    row = _row(egress._read(FILE), project)
    return {"token": row["token"], "next": row["next"],
            "waiting": [item["id"] for item in row["messages"] if item.get("state") == "waiting" and "id" in item]}


def messages(project: str, after: int = 0) -> dict:
    """The conversation after message `after`, for the page: each `{"n", "at", "from", "kind", "text"}`, a request
    with its `id`, `ask`, `state` and `answer`, a screenshot with its `image` (the PNG in base64). The requests that
    changed state since are in `asks`, whatever their number."""
    row = _row(egress._read(FILE), project)
    found = []
    for item in row["messages"]:
        if item["n"] <= after:
            continue
        shown = {key: value for key, value in item.items() if key not in ("picture", "key")}
        if item.get("picture"):
            try:
                shown["image"] = base64.b64encode((_folder(project) / item["picture"]).read_bytes()).decode("ascii")
            except OSError:
                pass  # a picture that is gone leaves its caption
        found.append(shown)
    asks = [{"id": item["id"], "state": item["state"], **({"answer": item["answer"]} if "answer" in item else {})}
            for item in row["messages"] if item.get("kind") == "ask" and "id" in item]
    return {"token": row["token"], "messages": found, "asks": asks, "next": row["next"]}
