"""Customer lists from the old till and from paper sign-up sheets.

Columns: ``full_name`` and at least one of ``email``/``phone``; optionally
``birth_date`` (``YYYY-MM-DD`` or ``DD/MM/YYYY``), ``tier`` and ``marketing``
(``yes``/``no``). The import only adds customers; people already known are
reported back so the desk can merge them by hand.
"""

from __future__ import annotations

import re
import sqlite3
from datetime import date, datetime

from shop_domain import Desk, DomainError
from shop_domain.customers import validate_contact
from shop_store import audit, customers
from shop_store.errors import Conflict
from shop_store.records import Customer
from shop_transfer.csvutil import ImportResult, MissingColumns, rows, write_csv

REQUIRED = ("full_name",)
YES = {"y", "yes", "si", "sì", "1", "true", "x"}
DEFAULT_COUNTRY = "+39"


def normalise_phone(raw: str | None) -> str | None:
    """Phone numbers in international form; national numbers get the shop's country code."""
    if raw is None:
        return None
    phone = raw.strip()
    digits = re.sub(r"\D", "", phone)
    if phone[0] == "+":
        return "+" + digits
    if digits.startswith("00"):
        return "+" + digits[2:]
    return DEFAULT_COUNTRY + digits


def parse_birth_date(raw: str) -> date | None:
    value = raw.strip()
    if not value:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d.%m.%Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"not a date: {raw!r}")


def _create(desk: Desk, conn: sqlite3.Connection, raw: dict[str, str]) -> Customer:
    email = raw.get("email") or None
    phone = normalise_phone(raw.get("phone"))
    validate_contact(email, phone)
    tier = (raw.get("tier") or "standard").lower()
    if tier not in customers.TIERS:
        raise ValueError(f"unknown tier {tier!r}")
    return customers.create(
        conn,
        full_name=raw["full_name"],
        email=email,
        phone=phone,
        birth_date=parse_birth_date(raw.get("birth_date", "")),
        tier=tier,
        marketing_ok=raw.get("marketing", "").lower() in YES,
        now=desk.clock.now(),
    )


def import_text(desk: Desk, text: str, *, actor: str) -> ImportResult:
    result = ImportResult()
    with desk.db.transaction() as conn:
        try:
            parsed = list(rows(text, REQUIRED))
        except MissingColumns as exc:
            result.fail(1, str(exc))
            return result
        for line, raw in parsed:
            if len(raw["full_name"]) < 2:
                result.fail(line, "the name is empty")
                continue
            try:
                _create(desk, conn, raw)
            except Conflict as exc:
                result.skipped += 1
                result.fail(line, str(exc))
                continue
            except (ValueError, DomainError) as exc:
                result.fail(line, str(exc))
                continue
            result.created += 1
        audit.write(
            conn,
            actor=actor,
            action="import.customers",
            entity="customers",
            entity_id=None,
            now=desk.clock.now(),
            created=result.created,
            errors=len(result.errors),
        )
    return result


def export_text(conn: sqlite3.Connection, marketing_only: bool = False) -> str:
    chosen = (
        customers.with_marketing_consent(conn)
        if marketing_only
        else [c for c in customers.all_customers(conn) if not c.erased]
    )
    records: list[list[object]] = [
        [
            c.id,
            c.full_name,
            c.email or "",
            c.phone or "",
            "" if c.birth_date is None else c.birth_date.isoformat(),
            c.tier,
            "yes" if c.marketing_ok else "no",
        ]
        for c in chosen
    ]
    return write_csv(
        ["id", "full_name", "email", "phone", "birth_date", "tier", "marketing"], records
    )
