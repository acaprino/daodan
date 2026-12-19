"""Reservations: an item promised to a customer for a period."""

from __future__ import annotations

import sqlite3
from datetime import datetime
from typing import Any

from shop_store.db import Page, fetch_all, fetch_one, insert, paged, ts, update
from shop_store.errors import NotFound
from shop_store.records import Reservation

ACTIVE = ("held", "confirmed")
STATUSES = ("held", "confirmed", "picked_up", "cancelled", "expired")


def get(conn: sqlite3.Connection, reservation_id: int) -> Reservation:
    row = fetch_one(conn, "SELECT * FROM reservations WHERE id = ?", (reservation_id,))
    if row is None:
        raise NotFound("reservation", reservation_id)
    return Reservation.from_row(row)


def create(
    conn: sqlite3.Connection,
    *,
    customer_id: int,
    item_id: int,
    start_at: datetime,
    end_at: datetime,
    hold_until: datetime,
    quote_cents: int,
    now: datetime,
    status: str = "held",
    source: str = "desk",
    note: str = "",
    created_by: int | None = None,
) -> Reservation:
    if status not in STATUSES:
        raise ValueError(f"unknown status {status!r}")
    new_id = insert(
        conn,
        "reservations",
        {
            "customer_id": customer_id,
            "item_id": item_id,
            "start_at": ts(start_at),
            "end_at": ts(end_at),
            "status": status,
            "hold_until": ts(hold_until),
            "quote_cents": quote_cents,
            "source": source,
            "note": note,
            "created_by": created_by,
            "created_at": ts(now),
            "updated_at": ts(now),
        },
    )
    return get(conn, new_id)


def set_status(conn: sqlite3.Connection, reservation_id: int, status: str, now: datetime) -> None:
    if status not in STATUSES:
        raise ValueError(f"unknown status {status!r}")
    values = {"status": status, "updated_at": ts(now)}
    if update(conn, "reservations", "id", reservation_id, values) == 0:
        raise NotFound("reservation", reservation_id)


def reschedule(
    conn: sqlite3.Connection,
    reservation_id: int,
    *,
    start_at: datetime,
    end_at: datetime,
    hold_until: datetime,
    quote_cents: int,
    now: datetime,
) -> None:
    values = {
        "start_at": ts(start_at),
        "end_at": ts(end_at),
        "hold_until": ts(hold_until),
        "quote_cents": quote_cents,
        "updated_at": ts(now),
    }
    if update(conn, "reservations", "id", reservation_id, values) == 0:
        raise NotFound("reservation", reservation_id)


def active_for_item(
    conn: sqlite3.Connection, item_id: int, start_at: datetime, end_at: datetime
) -> list[Reservation]:
    """Active reservations of the item that could touch ``[start_at, end_at)``.

    The bounds are widened by the SQL only enough to use the index; callers decide
    what counts as an overlap.
    """
    rows = fetch_all(
        conn,
        "SELECT * FROM reservations WHERE item_id = ? AND status IN ('held', 'confirmed') "
        "AND start_at <= ? AND end_at >= ? ORDER BY start_at",
        (item_id, ts(end_at), ts(start_at)),
    )
    return [Reservation.from_row(r) for r in rows]


def held_starting_before(conn: sqlite3.Connection, cutoff: str) -> list[Reservation]:
    """Held reservations that started before ``cutoff`` (a stored timestamp)."""
    rows = fetch_all(
        conn,
        "SELECT * FROM reservations WHERE status = 'held' AND start_at < ? ORDER BY id",
        (cutoff,),
    )
    return [Reservation.from_row(r) for r in rows]


def starting_between(conn: sqlite3.Connection, start: str, end: str) -> list[Reservation]:
    rows = fetch_all(
        conn,
        "SELECT * FROM reservations WHERE status IN ('held', 'confirmed') "
        "AND start_at >= ? AND start_at < ? ORDER BY start_at",
        (start, end),
    )
    return [Reservation.from_row(r) for r in rows]


def search(
    conn: sqlite3.Connection,
    *,
    customer_id: int | None = None,
    item_id: int | None = None,
    status: str | None = None,
    from_at: datetime | None = None,
    to_at: datetime | None = None,
    limit: int = 50,
    offset: int = 0,
) -> Page:
    clauses: list[str] = []
    params: list[Any] = []
    if customer_id is not None:
        clauses.append("customer_id = ?")
        params.append(customer_id)
    if item_id is not None:
        clauses.append("item_id = ?")
        params.append(item_id)
    if status is not None:
        clauses.append("status = ?")
        params.append(status)
    if from_at is not None:
        clauses.append("end_at > ?")
        params.append(ts(from_at))
    if to_at is not None:
        clauses.append("start_at < ?")
        params.append(ts(to_at))
    where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
    return paged(conn, f"SELECT * FROM reservations{where}", params, "start_at, id", limit, offset)


def future_for_item(conn: sqlite3.Connection, item_id: int, now: datetime) -> list[Reservation]:
    rows = fetch_all(
        conn,
        "SELECT * FROM reservations WHERE item_id = ? AND status IN ('held', 'confirmed') "
        "AND end_at > ? ORDER BY start_at",
        (item_id, ts(now)),
    )
    return [Reservation.from_row(r) for r in rows]
