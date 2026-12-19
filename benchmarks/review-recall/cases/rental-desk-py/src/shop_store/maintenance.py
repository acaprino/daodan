"""Service and repair periods of items."""

from __future__ import annotations

import sqlite3
from datetime import datetime

from shop_store.db import fetch_all, fetch_one, insert, ts
from shop_store.errors import Conflict, NotFound
from shop_store.records import MaintenanceRecord


def get(conn: sqlite3.Connection, record_id: int) -> MaintenanceRecord:
    row = fetch_one(conn, "SELECT * FROM maintenance WHERE id = ?", (record_id,))
    if row is None:
        raise NotFound("maintenance", record_id)
    return MaintenanceRecord.from_row(row)


def open_for_item(conn: sqlite3.Connection, item_id: int) -> MaintenanceRecord | None:
    row = fetch_one(
        conn, "SELECT * FROM maintenance WHERE item_id = ? AND closed_at IS NULL", (item_id,)
    )
    return None if row is None else MaintenanceRecord.from_row(row)


def open_record(
    conn: sqlite3.Connection,
    *,
    item_id: int,
    reason: str,
    now: datetime,
    opened_by: int | None = None,
) -> MaintenanceRecord:
    if open_for_item(conn, item_id) is not None:
        raise Conflict(f"item {item_id} is already in maintenance")
    new_id = insert(
        conn,
        "maintenance",
        {"item_id": item_id, "reason": reason, "opened_at": ts(now), "opened_by": opened_by},
    )
    return get(conn, new_id)


def close_record(
    conn: sqlite3.Connection,
    record_id: int,
    *,
    now: datetime,
    notes: str = "",
    cost_cents: int = 0,
    closed_by: int | None = None,
) -> MaintenanceRecord:
    cursor = conn.execute(
        "UPDATE maintenance SET closed_at = ?, notes = ?, cost_cents = ?, closed_by = ? "
        "WHERE id = ? AND closed_at IS NULL",
        (ts(now), notes, cost_cents, closed_by, record_id),
    )
    if cursor.rowcount == 0:
        get(conn, record_id)
        raise Conflict(f"maintenance {record_id} is already closed")
    return get(conn, record_id)


def list_open(conn: sqlite3.Connection) -> list[MaintenanceRecord]:
    rows = fetch_all(conn, "SELECT * FROM maintenance WHERE closed_at IS NULL ORDER BY opened_at")
    return [MaintenanceRecord.from_row(r) for r in rows]


def history(conn: sqlite3.Connection, item_id: int) -> list[MaintenanceRecord]:
    rows = fetch_all(
        conn, "SELECT * FROM maintenance WHERE item_id = ? ORDER BY opened_at DESC", (item_id,)
    )
    return [MaintenanceRecord.from_row(r) for r in rows]
