"""Customer records, their blocking and their erasure on request."""

from __future__ import annotations

import sqlite3
from datetime import date, datetime
from typing import Any

from shop_store.db import Page, day, fetch_all, fetch_one, insert, paged, ts, update
from shop_store.errors import Conflict, NotFound
from shop_store.records import Customer

TIERS = ("standard", "silver", "gold")
EDITABLE = ("full_name", "phone", "birth_date", "id_document", "tier", "marketing_ok", "email")


def get(conn: sqlite3.Connection, customer_id: int) -> Customer:
    row = fetch_one(conn, "SELECT * FROM customers WHERE id = ?", (customer_id,))
    if row is None:
        raise NotFound("customer", customer_id)
    return Customer.from_row(row)


def find_by_email(conn: sqlite3.Connection, email: str) -> Customer | None:
    row = fetch_one(conn, "SELECT * FROM customers WHERE email = ?", (email.strip().lower(),))
    return None if row is None else Customer.from_row(row)


def _normalise(fields: dict[str, Any]) -> dict[str, Any]:
    values = dict(fields)
    if values.get("email") is not None:
        values["email"] = str(values["email"]).strip().lower()
    if isinstance(values.get("birth_date"), date):
        values["birth_date"] = day(values["birth_date"])
    if "tier" in values and values["tier"] not in TIERS:
        raise ValueError(f"unknown tier {values['tier']!r}")
    for flag in ("marketing_ok", "id_verified", "blocked"):
        if flag in values:
            values[flag] = int(bool(values[flag]))
    return values


def create(
    conn: sqlite3.Connection,
    *,
    full_name: str,
    now: datetime,
    email: str | None = None,
    phone: str | None = None,
    birth_date: date | None = None,
    id_document: str | None = None,
    tier: str = "standard",
    marketing_ok: bool = False,
) -> Customer:
    values = _normalise(
        {
            "full_name": full_name.strip(),
            "email": email,
            "phone": phone,
            "birth_date": birth_date,
            "id_document": id_document,
            "tier": tier,
            "marketing_ok": marketing_ok,
        }
    )
    values["created_at"] = values["updated_at"] = ts(now)
    try:
        new_id = insert(conn, "customers", values)
    except sqlite3.IntegrityError as exc:
        raise Conflict(f"a customer with e-mail {values['email']} already exists") from exc
    return get(conn, new_id)


def change(conn: sqlite3.Connection, customer_id: int, now: datetime, **fields: Any) -> Customer:
    unknown = set(fields) - set(EDITABLE)
    if unknown:
        raise ValueError(f"cannot change {sorted(unknown)}")
    values = _normalise(fields)
    values["updated_at"] = ts(now)
    try:
        changed = update(conn, "customers", "id", customer_id, values)
    except sqlite3.IntegrityError as exc:
        raise Conflict("e-mail already used by another customer") from exc
    if changed == 0:
        raise NotFound("customer", customer_id)
    return get(conn, customer_id)


def set_verified(conn: sqlite3.Connection, customer_id: int, verified: bool, now: datetime) -> None:
    values = {"id_verified": int(verified), "updated_at": ts(now)}
    if update(conn, "customers", "id", customer_id, values) == 0:
        raise NotFound("customer", customer_id)


def set_blocked(
    conn: sqlite3.Connection, customer_id: int, blocked: bool, reason: str, now: datetime
) -> None:
    values = {
        "blocked": int(blocked),
        "blocked_reason": reason if blocked else "",
        "updated_at": ts(now),
    }
    if update(conn, "customers", "id", customer_id, values) == 0:
        raise NotFound("customer", customer_id)


def search(
    conn: sqlite3.Connection,
    *,
    text: str = "",
    blocked: bool | None = None,
    include_erased: bool = False,
    limit: int = 50,
    offset: int = 0,
) -> Page:
    clauses: list[str] = []
    params: list[Any] = []
    if text:
        pattern = f"%{text.strip().lower()}%"
        clauses.append("(lower(full_name) LIKE ? OR email LIKE ? OR phone LIKE ?)")
        params += [pattern, pattern, pattern]
    if blocked is not None:
        clauses.append("blocked = ?")
        params.append(int(blocked))
    if not include_erased:
        clauses.append("erased_at IS NULL")
    where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
    return paged(
        conn,
        f"SELECT * FROM customers{where}",
        params,
        "full_name COLLATE NOCASE, id",
        limit,
        offset,
    )


def erase(conn: sqlite3.Connection, customer_id: int, now: datetime) -> None:
    """Remove the personal data of a customer and keep the row for the accounts.

    Rentals and payments keep pointing at the row, so turnover reports stay right;
    the name becomes a placeholder and every contact field is cleared.
    """
    values = {
        "full_name": f"erased customer {customer_id}",
        "email": None,
        "phone": None,
        "birth_date": None,
        "id_document": None,
        "marketing_ok": 0,
        "erased_at": ts(now),
        "updated_at": ts(now),
    }
    if update(conn, "customers", "id", customer_id, values) == 0:
        raise NotFound("customer", customer_id)


def with_marketing_consent(conn: sqlite3.Connection) -> list[Customer]:
    rows = fetch_all(
        conn,
        "SELECT * FROM customers WHERE marketing_ok = 1 AND erased_at IS NULL "
        "AND email IS NOT NULL ORDER BY id",
    )
    return [Customer.from_row(r) for r in rows]


def all_customers(conn: sqlite3.Connection) -> list[Customer]:
    return [Customer.from_row(r) for r in fetch_all(conn, "SELECT * FROM customers ORDER BY id")]
