"""Damage found on returned equipment."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime

from shop_store.db import fetch_all, insert, parse_ts, ts


@dataclass(frozen=True)
class DamageReport:
    id: int
    rental_id: int
    item_id: int
    description: str
    cost_cents: int
    created_by: int | None
    created_at: datetime


def _from_row(row: sqlite3.Row) -> DamageReport:
    return DamageReport(
        id=row["id"],
        rental_id=row["rental_id"],
        item_id=row["item_id"],
        description=row["description"],
        cost_cents=row["cost_cents"],
        created_by=row["created_by"],
        created_at=parse_ts(row["created_at"]),
    )


def add(
    conn: sqlite3.Connection,
    *,
    rental_id: int,
    item_id: int,
    description: str,
    cost_cents: int,
    now: datetime,
    created_by: int | None = None,
) -> int:
    return insert(
        conn,
        "damage_reports",
        {
            "rental_id": rental_id,
            "item_id": item_id,
            "description": description,
            "cost_cents": cost_cents,
            "created_by": created_by,
            "created_at": ts(now),
        },
    )


def for_rental(conn: sqlite3.Connection, rental_id: int) -> list[DamageReport]:
    rows = fetch_all(
        conn, "SELECT * FROM damage_reports WHERE rental_id = ? ORDER BY id", (rental_id,)
    )
    return [_from_row(r) for r in rows]
