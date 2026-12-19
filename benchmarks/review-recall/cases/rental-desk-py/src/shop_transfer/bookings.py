"""Bookings carried over from the paper diary or the old booking spreadsheet.

Columns: ``email, serial, start, end`` and optionally ``note``. Times are shop
time unless they carry an offset. The customers were checked when they booked, so
imported bookings arrive confirmed; their identity is checked again at pickup.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime

from shop_domain import Desk, pricing
from shop_domain.booking import hold_until
from shop_store import audit, customers, items, reservations
from shop_transfer.csvutil import ImportResult, MissingColumns, parse_local_time, rows

REQUIRED = ("email", "serial", "start", "end")


@dataclass(frozen=True)
class BookingRow:
    line: int
    customer_id: int
    tier: str
    item_id: int
    serial: str
    start: datetime
    end: datetime
    note: str


def parse_row(desk: Desk, conn: sqlite3.Connection, line: int, raw: dict[str, str]) -> BookingRow:
    customer = customers.find_by_email(conn, raw["email"])
    if customer is None or customer.erased:
        raise ValueError(f"no customer with e-mail {raw['email']!r}")
    item = items.find_by_serial(conn, raw["serial"])
    if item is None:
        raise ValueError(f"no item with serial {raw['serial']!r}")
    if item.status == "retired":
        raise ValueError(f"item {item.serial} is retired")
    start = parse_local_time(raw["start"], desk.settings.zone)
    end = parse_local_time(raw["end"], desk.settings.zone)
    if end <= start:
        raise ValueError("the booking ends before it starts")
    if start < desk.clock.now():
        raise ValueError("the booking is in the past")
    return BookingRow(
        line=line,
        customer_id=customer.id,
        tier=customer.tier,
        item_id=item.id,
        serial=item.serial,
        start=start,
        end=end,
        note=raw.get("note", ""),
    )


def _book(desk: Desk, conn: sqlite3.Connection, row: BookingRow) -> int:
    rate = desk.prices.rate_for(conn, row.item_id)
    quote = pricing.quote(desk.settings, rate, row.start, row.end, row.tier)
    created = reservations.create(
        conn,
        customer_id=row.customer_id,
        item_id=row.item_id,
        start_at=row.start,
        end_at=row.end,
        hold_until=hold_until(desk, row.start),
        quote_cents=quote.total_cents,
        now=desk.clock.now(),
        status="confirmed",
        source="import",
        note=row.note,
    )
    return created.id


def import_text(desk: Desk, text: str, *, actor: str) -> ImportResult:
    result = ImportResult()
    with desk.db.transaction() as conn:
        try:
            parsed = list(rows(text, REQUIRED))
        except MissingColumns as exc:
            result.fail(1, str(exc))
            return result
        for line, raw in parsed:
            try:
                row = parse_row(desk, conn, line, raw)
                _book(desk, conn, row)
            except ValueError as exc:
                result.fail(line, str(exc))
                continue
            result.created += 1
        audit.write(
            conn,
            actor=actor,
            action="import.bookings",
            entity="reservations",
            entity_id=None,
            now=desk.clock.now(),
            created=result.created,
            errors=len(result.errors),
        )
    return result
