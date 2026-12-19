"""Money that moved at the desk.

Every row is signed from the shop's point of view: money received is positive, money
handed back is negative. Deposits are recorded when taken and again when they are
refunded or applied to charges, so the sum over a rental is what the shop kept.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime

from shop_store.db import fetch_all, fetch_one, insert, ts
from shop_store.errors import NotFound
from shop_store.records import Payment

KINDS = (
    "rental",
    "deposit",
    "deposit_refund",
    "deposit_applied",
    "late_fee",
    "damage",
    "adjustment",
)
METHODS = ("cash", "card", "transfer", "deposit")


def get(conn: sqlite3.Connection, payment_id: int) -> Payment:
    row = fetch_one(conn, "SELECT * FROM payments WHERE id = ?", (payment_id,))
    if row is None:
        raise NotFound("payment", payment_id)
    return Payment.from_row(row)


def record(
    conn: sqlite3.Connection,
    *,
    customer_id: int,
    kind: str,
    amount_cents: int,
    method: str,
    now: datetime,
    rental_id: int | None = None,
    reference: str = "",
    staff_id: int | None = None,
) -> Payment:
    if kind not in KINDS:
        raise ValueError(f"unknown payment kind {kind!r}")
    if method not in METHODS:
        raise ValueError(f"unknown payment method {method!r}")
    new_id = insert(
        conn,
        "payments",
        {
            "rental_id": rental_id,
            "customer_id": customer_id,
            "kind": kind,
            "amount_cents": amount_cents,
            "method": method,
            "reference": reference,
            "staff_id": staff_id,
            "created_at": ts(now),
        },
    )
    return get(conn, new_id)


def for_rental(conn: sqlite3.Connection, rental_id: int) -> list[Payment]:
    rows = fetch_all(conn, "SELECT * FROM payments WHERE rental_id = ? ORDER BY id", (rental_id,))
    return [Payment.from_row(r) for r in rows]


def for_customer(conn: sqlite3.Connection, customer_id: int) -> list[Payment]:
    rows = fetch_all(
        conn, "SELECT * FROM payments WHERE customer_id = ? ORDER BY id", (customer_id,)
    )
    return [Payment.from_row(r) for r in rows]


def sum_by_kind(conn: sqlite3.Connection, rental_id: int) -> dict[str, int]:
    totals = dict.fromkeys(KINDS, 0)
    for row in fetch_all(
        conn,
        "SELECT kind, SUM(amount_cents) AS total FROM payments WHERE rental_id = ? GROUP BY kind",
        (rental_id,),
    ):
        totals[row["kind"]] = int(row["total"])
    return totals


def between(conn: sqlite3.Connection, start: str, end: str) -> list[Payment]:
    rows = fetch_all(
        conn,
        "SELECT * FROM payments WHERE created_at >= ? AND created_at < ? ORDER BY id",
        (start, end),
    )
    return [Payment.from_row(r) for r in rows]
