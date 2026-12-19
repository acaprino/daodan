"""Words of the messages the shop sends to customers."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

from shop_config import Settings
from shop_domain.money import format_cents


@dataclass(frozen=True)
class Message:
    subject: str
    body: str


def _when(moment: datetime, zone: ZoneInfo) -> str:
    return moment.astimezone(zone).strftime("%A %d %B at %H:%M")


def due_soon(settings: Settings, name: str, item: str, due_at: datetime) -> Message:
    return Message(
        subject=f"{settings.shop_name}: {item} is due back soon",
        body=(
            f"Hello {name},\n\n"
            f"a reminder that {item} is due back on {_when(due_at, settings.zone)}.\n"
            "If you need it longer, call us before then and we will extend the rental "
            "when the item is free.\n\n"
            f"{settings.shop_name}\n"
        ),
    )


def overdue(
    settings: Settings, name: str, item: str, due_at: datetime, hourly_cents: int
) -> Message:
    fee = format_cents(hourly_cents, settings.currency)
    return Message(
        subject=f"{settings.shop_name}: {item} was due back",
        body=(
            f"Hello {name},\n\n"
            f"{item} was due back on {_when(due_at, settings.zone)}.\n"
            f"Late returns cost {fee} per started hour. Please bring it back as soon as you "
            "can, or call us if something went wrong.\n\n"
            f"{settings.shop_name}\n"
        ),
    )


def hold_ended(settings: Settings, name: str, item: str, start_at: datetime) -> Message:
    return Message(
        subject=f"{settings.shop_name}: your reservation of {item} has lapsed",
        body=(
            f"Hello {name},\n\n"
            f"we kept {item} for you from {_when(start_at, settings.zone)}, but it was not "
            "collected, so the reservation has been released.\n"
            "You are welcome to book again.\n\n"
            f"{settings.shop_name}\n"
        ),
    )


def pickup_tomorrow(settings: Settings, name: str, item: str, start_at: datetime) -> Message:
    return Message(
        subject=f"{settings.shop_name}: {item} is ready for you",
        body=(
            f"Hello {name},\n\n"
            f"{item} will be ready for you on {_when(start_at, settings.zone)}.\n"
            "Bring an identity document; the deposit is taken at the counter.\n\n"
            f"{settings.shop_name}\n"
        ),
    )
