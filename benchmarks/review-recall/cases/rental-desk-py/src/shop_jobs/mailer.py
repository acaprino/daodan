"""Delivery of outbox messages.

The shop's mail client picks up ``.eml`` files from a folder, so the default
mailer only writes files there; nothing here talks to a mail server.
"""

from __future__ import annotations

from email.message import EmailMessage
from email.utils import format_datetime, make_msgid
from pathlib import Path
from typing import Protocol

from shop_store.records import Notification


class DeliveryError(Exception):
    pass


class Mailer(Protocol):
    def send(self, sender: str, message: Notification) -> str: ...


def build_email(sender: str, message: Notification) -> EmailMessage:
    email = EmailMessage()
    email["From"] = sender
    email["To"] = message.recipient
    email["Subject"] = message.subject
    email["Date"] = format_datetime(message.send_after)
    email["Message-ID"] = make_msgid(idstring=f"n{message.id}")
    email.set_content(message.body)
    return email


class FolderMailer:
    def __init__(self, folder: Path) -> None:
        self.folder = folder

    def send(self, sender: str, message: Notification) -> str:
        if "@" not in message.recipient:
            raise DeliveryError(f"not an address: {message.recipient!r}")
        self.folder.mkdir(parents=True, exist_ok=True)
        target = self.folder / f"{message.id:08d}-{message.kind}.eml"
        temporary = target.with_suffix(".tmp")
        try:
            temporary.write_bytes(bytes(build_email(sender, message)))
            temporary.replace(target)
        except OSError as exc:
            raise DeliveryError(str(exc)) from exc
        return target.name


class MemoryMailer:
    """Keeps messages in a list; used by the desk's own checks and by demos."""

    def __init__(self) -> None:
        self.sent: list[tuple[str, Notification]] = []

    def send(self, sender: str, message: Notification) -> str:
        self.sent.append((sender, message))
        return f"memory-{len(self.sent)}"
