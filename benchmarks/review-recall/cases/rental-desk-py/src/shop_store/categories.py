"""Equipment categories: deposit, late-fee and service defaults shared by their items."""

from __future__ import annotations

import sqlite3
from datetime import datetime
from typing import Any

from shop_store.db import fetch_all, fetch_one, insert, ts, update
from shop_store.errors import Conflict, NotFound
from shop_store.records import Category

EDITABLE = (
    "name",
    "deposit_cents",
    "hourly_late_cents",
    "daily_late_cap_cents",
    "service_every",
    "rate_multiplier_pct",
)


def get(conn: sqlite3.Connection, category_id: int) -> Category:
    row = fetch_one(conn, "SELECT * FROM categories WHERE id = ?", (category_id,))
    if row is None:
        raise NotFound("category", category_id)
    return Category.from_row(row)


def get_by_code(conn: sqlite3.Connection, code: str) -> Category | None:
    row = fetch_one(conn, "SELECT * FROM categories WHERE code = ?", (code.lower(),))
    return None if row is None else Category.from_row(row)


def list_all(conn: sqlite3.Connection) -> list[Category]:
    return [Category.from_row(r) for r in fetch_all(conn, "SELECT * FROM categories ORDER BY code")]


def create(
    conn: sqlite3.Connection,
    *,
    code: str,
    name: str,
    now: datetime,
    deposit_cents: int = 0,
    hourly_late_cents: int = 0,
    daily_late_cap_cents: int = 0,
    service_every: int = 0,
    rate_multiplier_pct: int = 100,
) -> Category:
    try:
        new_id = insert(
            conn,
            "categories",
            {
                "code": code.lower(),
                "name": name,
                "deposit_cents": deposit_cents,
                "hourly_late_cents": hourly_late_cents,
                "daily_late_cap_cents": daily_late_cap_cents,
                "service_every": service_every,
                "rate_multiplier_pct": rate_multiplier_pct,
                "created_at": ts(now),
                "updated_at": ts(now),
            },
        )
    except sqlite3.IntegrityError as exc:
        raise Conflict(f"category code {code!r} already exists") from exc
    return get(conn, new_id)


def change(conn: sqlite3.Connection, category_id: int, now: datetime, **fields: Any) -> Category:
    unknown = set(fields) - set(EDITABLE)
    if unknown:
        raise ValueError(f"cannot change {sorted(unknown)}")
    values = dict(fields)
    values["updated_at"] = ts(now)
    if update(conn, "categories", "id", category_id, values) == 0:
        raise NotFound("category", category_id)
    return get(conn, category_id)


def delete(conn: sqlite3.Connection, category_id: int) -> None:
    used = conn.execute(
        "SELECT COUNT(*) FROM items WHERE category_id = ?", (category_id,)
    ).fetchone()
    if used[0]:
        raise Conflict("category still has items")
    if conn.execute("DELETE FROM categories WHERE id = ?", (category_id,)).rowcount == 0:
        raise NotFound("category", category_id)
