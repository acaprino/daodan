"""Adding, changing and retiring equipment."""

from __future__ import annotations

import re
import sqlite3
from typing import Any

from shop_domain.context import Desk
from shop_domain.errors import InvalidRequest
from shop_store import audit, categories, items, rentals, reservations
from shop_store.records import Item, Staff

SERIAL = re.compile(r"^[A-Z0-9][A-Z0-9-]{2,31}$")


def normalise_serial(serial: str) -> str:
    value = serial.strip().upper().replace(" ", "-")
    if not SERIAL.match(value):
        raise InvalidRequest(
            f"serials are 3-32 letters, digits or dashes, got {serial!r}", serial=serial
        )
    return value


def add_item(
    desk: Desk,
    conn: sqlite3.Connection,
    *,
    serial: str,
    name: str,
    category_code: str,
    daily_rate_cents: int,
    staff: Staff,
    deposit_cents: int | None = None,
    condition: str = "good",
    notes: str = "",
) -> Item:
    category = categories.get_by_code(conn, category_code)
    if category is None:
        raise InvalidRequest(f"unknown category {category_code!r}")
    if daily_rate_cents <= 0:
        raise InvalidRequest("the daily rate must be above zero")
    if not name.strip():
        raise InvalidRequest("an item needs a name")
    now = desk.clock.now()
    item = items.create(
        conn,
        serial=normalise_serial(serial),
        name=name,
        category_id=category.id,
        daily_rate_cents=daily_rate_cents,
        deposit_cents=deposit_cents,
        condition=condition,
        notes=notes,
        now=now,
    )
    audit.write(
        conn,
        actor=staff.username,
        action="item.create",
        entity="item",
        entity_id=item.id,
        now=now,
        serial=item.serial,
    )
    return item


def change_item(
    desk: Desk, conn: sqlite3.Connection, item_id: int, staff: Staff, **fields: Any
) -> Item:
    if "daily_rate_cents" in fields and fields["daily_rate_cents"] <= 0:
        raise InvalidRequest("the daily rate must be above zero")
    now = desk.clock.now()
    item = items.change(conn, item_id, now, **fields)
    if {"daily_rate_cents", "category_id"} & set(fields):
        desk.prices.invalidate(item_id)
    audit.write(
        conn,
        actor=staff.username,
        action="item.change",
        entity="item",
        entity_id=item_id,
        now=now,
        **fields,
    )
    return item


def retire_item(
    desk: Desk, conn: sqlite3.Connection, item_id: int, staff: Staff, reason: str
) -> list[int]:
    """Take an item out of the catalogue for good; return the reservations cancelled."""
    now = desk.clock.now()
    item = items.get(conn, item_id)
    if item.status == "retired":
        return []
    if rentals.open_for_item(conn, item_id) is not None:
        raise InvalidRequest(f"item {item.serial} is out; retire it after it comes back")
    cancelled: list[int] = []
    for booking in reservations.future_for_item(conn, item_id, now):
        reservations.set_status(conn, booking.id, "cancelled", now)
        cancelled.append(booking.id)
    items.set_status(conn, item_id, "retired", now)
    desk.prices.invalidate(item_id)
    audit.write(
        conn,
        actor=staff.username,
        action="item.retire",
        entity="item",
        entity_id=item_id,
        now=now,
        reason=reason,
        cancelled=cancelled,
    )
    return cancelled
