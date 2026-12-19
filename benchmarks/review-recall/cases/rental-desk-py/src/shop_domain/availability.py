"""Whether an item is free for a period."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime

from shop_domain.errors import Unavailable
from shop_store import rentals, reservations
from shop_store.records import Item

BOOKABLE = ("available", "out", "maintenance")


def overlaps(a_start: datetime, a_end: datetime, b_start: datetime, b_end: datetime) -> bool:
    """Whether two booking periods overlap."""
    return a_start <= b_end and b_start <= a_end


@dataclass(frozen=True)
class Clash:
    kind: str  # "reservation" or "rental"
    id: int
    start_at: datetime
    end_at: datetime

    def describe(self) -> str:
        return (
            f"{self.kind} #{self.id} from {self.start_at:%Y-%m-%d %H:%M} "
            f"to {self.end_at:%Y-%m-%d %H:%M} UTC"
        )


def find_conflict(
    conn: sqlite3.Connection,
    item_id: int,
    start: datetime,
    end: datetime,
    *,
    now: datetime | None = None,
    ignore_reservation_id: int | None = None,
    ignore_rental_id: int | None = None,
) -> Clash | None:
    """First reservation or open rental of the item that overlaps ``[start, end)``.

    An open rental past its due time still holds the item until it comes back, so
    with ``now`` given it is treated as ending no earlier than ``now``.
    """
    for booking in reservations.active_for_item(conn, item_id, start, end):
        if booking.id == ignore_reservation_id:
            continue
        if overlaps(start, end, booking.start_at, booking.end_at):
            return Clash("reservation", booking.id, booking.start_at, booking.end_at)
    open_rental = rentals.open_for_item(conn, item_id)
    if open_rental is not None and open_rental.id != ignore_rental_id:
        held_until = open_rental.due_at
        if now is not None and now > held_until:
            held_until = now
        if overlaps(start, end, open_rental.start_at, held_until):
            return Clash("rental", open_rental.id, open_rental.start_at, held_until)
    return None


def check_bookable(item: Item) -> None:
    if item.status not in BOOKABLE:
        raise Unavailable(f"item {item.serial} is {item.status}", item_id=item.id)


@dataclass(frozen=True)
class Slot:
    start_at: datetime
    end_at: datetime
    kind: str
    ref: int


def calendar(conn: sqlite3.Connection, item_id: int, now: datetime) -> list[Slot]:
    """Busy periods of the item from now on, in time order."""
    slots = [
        Slot(r.start_at, r.end_at, "reservation", r.id)
        for r in reservations.future_for_item(conn, item_id, now)
    ]
    open_rental = rentals.open_for_item(conn, item_id)
    if open_rental is not None:
        slots.append(
            Slot(open_rental.start_at, max(open_rental.due_at, now), "rental", open_rental.id)
        )
    return sorted(slots, key=lambda s: s.start_at)


def free_windows(
    conn: sqlite3.Connection, item_id: int, start: datetime, end: datetime, now: datetime
) -> list[tuple[datetime, datetime]]:
    """Gaps inside ``[start, end)`` when the item is not busy."""
    windows: list[tuple[datetime, datetime]] = []
    cursor = start
    for slot in calendar(conn, item_id, now):
        if slot.end_at <= cursor:
            continue
        if slot.start_at >= end:
            break
        if slot.start_at > cursor:
            windows.append((cursor, slot.start_at))
        cursor = max(cursor, slot.end_at)
    if cursor < end:
        windows.append((cursor, end))
    return windows
