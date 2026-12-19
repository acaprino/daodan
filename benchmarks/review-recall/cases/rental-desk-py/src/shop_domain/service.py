"""Sending items to service and bringing them back."""

from __future__ import annotations

import sqlite3

from shop_domain.context import Desk
from shop_domain.errors import InvalidRequest
from shop_store import audit, items, maintenance
from shop_store.records import MaintenanceRecord, Staff


def send_to_service(
    desk: Desk, conn: sqlite3.Connection, item_id: int, reason: str, staff: Staff | None
) -> MaintenanceRecord:
    now = desk.clock.now()
    item = items.get(conn, item_id)
    if item.status == "out":
        raise InvalidRequest(f"item {item.serial} is out with a customer")
    if item.status == "retired":
        raise InvalidRequest(f"item {item.serial} is retired")
    record = maintenance.open_record(
        conn, item_id=item_id, reason=reason, now=now, opened_by=None if staff is None else staff.id
    )
    items.set_status(conn, item_id, "maintenance", now)
    audit.write(
        conn,
        actor="jobs" if staff is None else staff.username,
        action="maintenance.open",
        entity="item",
        entity_id=item_id,
        now=now,
        reason=reason,
    )
    return record


def finish_service(
    desk: Desk,
    conn: sqlite3.Connection,
    record_id: int,
    staff: Staff,
    *,
    notes: str = "",
    cost_cents: int = 0,
    condition: str = "good",
) -> MaintenanceRecord:
    now = desk.clock.now()
    if cost_cents < 0:
        raise InvalidRequest("a service cost cannot be negative")
    record = maintenance.close_record(
        conn, record_id, now=now, notes=notes, cost_cents=cost_cents, closed_by=staff.id
    )
    items.change(conn, record.item_id, now, condition=condition)
    items.reset_usage(conn, record.item_id, now)
    items.set_status(conn, record.item_id, "available", now)
    audit.write(
        conn,
        actor=staff.username,
        action="maintenance.close",
        entity="item",
        entity_id=record.item_id,
        now=now,
        cost=cost_cents,
    )
    return record
