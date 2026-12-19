"""The equipment catalogue."""

from __future__ import annotations

import sqlite3
from datetime import datetime
from typing import Any

from shop_store.db import Page, fetch_all, fetch_one, insert, paged, ts, update
from shop_store.errors import Conflict, NotFound
from shop_store.records import Item

STATUSES = ("available", "out", "maintenance", "retired")
CONDITIONS = ("new", "good", "worn", "damaged")
EDITABLE = ("name", "category_id", "daily_rate_cents", "deposit_cents", "condition", "notes")
SORTS = {
    "serial": "serial",
    "name": "name COLLATE NOCASE, serial",
    "rate": "daily_rate_cents, serial",
}


def get(conn: sqlite3.Connection, item_id: int) -> Item:
    row = fetch_one(conn, "SELECT * FROM items WHERE id = ?", (item_id,))
    if row is None:
        raise NotFound("item", item_id)
    return Item.from_row(row)


def find_by_serial(conn: sqlite3.Connection, serial: str) -> Item | None:
    row = fetch_one(conn, "SELECT * FROM items WHERE serial = ?", (serial.strip().upper(),))
    return None if row is None else Item.from_row(row)


def create(
    conn: sqlite3.Connection,
    *,
    serial: str,
    name: str,
    category_id: int,
    daily_rate_cents: int,
    now: datetime,
    deposit_cents: int | None = None,
    condition: str = "good",
    notes: str = "",
) -> Item:
    if condition not in CONDITIONS:
        raise ValueError(f"unknown condition {condition!r}")
    values = {
        "serial": serial.strip().upper(),
        "name": name.strip(),
        "category_id": category_id,
        "daily_rate_cents": daily_rate_cents,
        "deposit_cents": deposit_cents,
        "condition": condition,
        "notes": notes,
        "created_at": ts(now),
        "updated_at": ts(now),
    }
    try:
        new_id = insert(conn, "items", values)
    except sqlite3.IntegrityError as exc:
        if "UNIQUE" in str(exc):
            raise Conflict(f"serial {values['serial']} already exists") from exc
        raise
    return get(conn, new_id)


def change(conn: sqlite3.Connection, item_id: int, now: datetime, **fields: Any) -> Item:
    unknown = set(fields) - set(EDITABLE)
    if unknown:
        raise ValueError(f"cannot change {sorted(unknown)}")
    if "condition" in fields and fields["condition"] not in CONDITIONS:
        raise ValueError(f"unknown condition {fields['condition']!r}")
    values = dict(fields)
    values["updated_at"] = ts(now)
    if update(conn, "items", "id", item_id, values) == 0:
        raise NotFound("item", item_id)
    return get(conn, item_id)


def set_status(conn: sqlite3.Connection, item_id: int, status: str, now: datetime) -> None:
    if status not in STATUSES:
        raise ValueError(f"unknown status {status!r}")
    if update(conn, "items", "id", item_id, {"status": status, "updated_at": ts(now)}) == 0:
        raise NotFound("item", item_id)


def search(
    conn: sqlite3.Connection,
    *,
    text: str = "",
    category_id: int | None = None,
    status: str | None = None,
    include_retired: bool = False,
    sort: str = "serial",
    limit: int = 50,
    offset: int = 0,
) -> Page:
    clauses: list[str] = []
    params: list[Any] = []
    if text:
        clauses.append("(serial LIKE ? OR name LIKE ? OR notes LIKE ?)")
        pattern = f"%{text.strip()}%"
        params += [pattern, pattern, pattern]
    if category_id is not None:
        clauses.append("category_id = ?")
        params.append(category_id)
    if status is not None:
        clauses.append("status = ?")
        params.append(status)
    elif include_retired:
        clauses.append("status != 'retired'")
    where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
    order = SORTS.get(sort, SORTS["serial"])
    return paged(conn, f"SELECT * FROM items{where}", params, order, limit, offset)


def bump_usage(conn: sqlite3.Connection, item_id: int, now: datetime) -> int:
    conn.execute(
        "UPDATE items SET rentals_since_service = rentals_since_service + 1, updated_at = ? "
        "WHERE id = ?",
        (ts(now), item_id),
    )
    row = conn.execute(
        "SELECT rentals_since_service FROM items WHERE id = ?", (item_id,)
    ).fetchone()
    if row is None:
        raise NotFound("item", item_id)
    return int(row[0])


def reset_usage(conn: sqlite3.Connection, item_id: int, now: datetime) -> None:
    update(conn, "items", "id", item_id, {"rentals_since_service": 0, "updated_at": ts(now)})


def due_for_service(conn: sqlite3.Connection) -> list[Item]:
    rows = fetch_all(
        conn,
        "SELECT items.* FROM items JOIN categories ON categories.id = items.category_id "
        "WHERE categories.service_every > 0 AND items.status = 'available' "
        "AND items.rentals_since_service >= categories.service_every ORDER BY items.serial",
    )
    return [Item.from_row(r) for r in rows]


def count_by_status(conn: sqlite3.Connection) -> dict[str, int]:
    counts = dict.fromkeys(STATUSES, 0)
    for row in fetch_all(conn, "SELECT status, COUNT(*) AS n FROM items GROUP BY status"):
        counts[row["status"]] = row["n"]
    return counts
