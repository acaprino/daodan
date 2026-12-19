"""Rentals: an item that left the shop with a customer."""

from __future__ import annotations

import sqlite3
from datetime import datetime
from typing import Any

from shop_store.db import Page, fetch_all, fetch_one, insert, paged, ts, update
from shop_store.errors import Conflict, NotFound
from shop_store.records import Rental


def get(conn: sqlite3.Connection, rental_id: int) -> Rental:
    row = fetch_one(conn, "SELECT * FROM rentals WHERE id = ?", (rental_id,))
    if row is None:
        raise NotFound("rental", rental_id)
    return Rental.from_row(row)


def create(
    conn: sqlite3.Connection,
    *,
    customer_id: int,
    item_id: int,
    start_at: datetime,
    due_at: datetime,
    rate_cents: int,
    quote_cents: int,
    deposit_cents: int,
    condition_out: str,
    now: datetime,
    reservation_id: int | None = None,
    created_by: int | None = None,
) -> Rental:
    new_id = insert(
        conn,
        "rentals",
        {
            "customer_id": customer_id,
            "item_id": item_id,
            "reservation_id": reservation_id,
            "start_at": ts(start_at),
            "due_at": ts(due_at),
            "status": "open",
            "rate_cents": rate_cents,
            "quote_cents": quote_cents,
            "deposit_cents": deposit_cents,
            "condition_out": condition_out,
            "created_by": created_by,
            "created_at": ts(now),
            "updated_at": ts(now),
        },
    )
    return get(conn, new_id)


def open_for_item(conn: sqlite3.Connection, item_id: int) -> Rental | None:
    row = fetch_one(conn, "SELECT * FROM rentals WHERE item_id = ? AND status = 'open'", (item_id,))
    return None if row is None else Rental.from_row(row)


def open_for_customer(conn: sqlite3.Connection, customer_id: int) -> list[Rental]:
    rows = fetch_all(
        conn,
        "SELECT * FROM rentals WHERE customer_id = ? AND status = 'open' ORDER BY due_at",
        (customer_id,),
    )
    return [Rental.from_row(r) for r in rows]


def close(
    conn: sqlite3.Connection,
    rental_id: int,
    *,
    returned_at: datetime,
    condition_in: str,
    late_fee_cents: int,
    damage_cents: int,
    closed_by: int | None,
    now: datetime,
) -> Rental:
    values = {
        "status": "returned",
        "returned_at": ts(returned_at),
        "condition_in": condition_in,
        "late_fee_cents": late_fee_cents,
        "damage_cents": damage_cents,
        "closed_by": closed_by,
        "updated_at": ts(now),
    }
    cursor = conn.execute(
        "UPDATE rentals SET "
        + ", ".join(f"{k} = ?" for k in values)
        + " WHERE id = ? AND status = 'open'",
        [*values.values(), rental_id],
    )
    if cursor.rowcount == 0:
        get(conn, rental_id)
        raise Conflict(f"rental {rental_id} is not open")
    return get(conn, rental_id)


def void(
    conn: sqlite3.Connection, rental_id: int, reason: str, closed_by: int | None, now: datetime
) -> Rental:
    cursor = conn.execute(
        "UPDATE rentals SET status = 'void', void_reason = ?, closed_by = ?, updated_at = ? "
        "WHERE id = ? AND status = 'open'",
        (reason, closed_by, ts(now), rental_id),
    )
    if cursor.rowcount == 0:
        get(conn, rental_id)
        raise Conflict(f"rental {rental_id} is not open")
    return get(conn, rental_id)


def extend(
    conn: sqlite3.Connection, rental_id: int, due_at: datetime, quote_cents: int, now: datetime
) -> Rental:
    values = {"due_at": ts(due_at), "quote_cents": quote_cents, "updated_at": ts(now)}
    if update(conn, "rentals", "id", rental_id, values) == 0:
        raise NotFound("rental", rental_id)
    return get(conn, rental_id)


def due_before(conn: sqlite3.Connection, cutoff: str) -> list[Rental]:
    """Open rentals due before ``cutoff``, a timestamp in the stored format."""
    rows = fetch_all(
        conn,
        "SELECT * FROM rentals WHERE status = 'open' AND due_at < ? ORDER BY due_at",
        (cutoff,),
    )
    return [Rental.from_row(r) for r in rows]


def due_between(conn: sqlite3.Connection, start: str, end: str) -> list[Rental]:
    rows = fetch_all(
        conn,
        "SELECT * FROM rentals WHERE status = 'open' AND due_at >= ? AND due_at < ? "
        "ORDER BY due_at",
        (start, end),
    )
    return [Rental.from_row(r) for r in rows]


def search(
    conn: sqlite3.Connection,
    *,
    customer_id: int | None = None,
    item_id: int | None = None,
    status: str | None = None,
    overdue_at: datetime | None = None,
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
    if overdue_at is not None:
        clauses.append("status = 'open' AND due_at < ?")
        params.append(ts(overdue_at))
    where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
    return paged(
        conn, f"SELECT * FROM rentals{where}", params, "start_at DESC, id DESC", limit, offset
    )


def returned_between(conn: sqlite3.Connection, start: str, end: str) -> list[Rental]:
    rows = fetch_all(
        conn,
        "SELECT * FROM rentals WHERE status = 'returned' AND returned_at >= ? "
        "AND returned_at < ? ORDER BY returned_at",
        (start, end),
    )
    return [Rental.from_row(r) for r in rows]


def started_between(conn: sqlite3.Connection, start: str, end: str) -> list[Rental]:
    rows = fetch_all(
        conn,
        "SELECT * FROM rentals WHERE status != 'void' AND start_at >= ? AND start_at < ? "
        "ORDER BY start_at",
        (start, end),
    )
    return [Rental.from_row(r) for r in rows]
