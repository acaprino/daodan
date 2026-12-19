"""Typed rows returned by the store modules."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import date, datetime

from shop_store.db import parse_day, parse_ts, parse_ts_or_none


@dataclass(frozen=True)
class Category:
    id: int
    code: str
    name: str
    deposit_cents: int
    hourly_late_cents: int
    daily_late_cap_cents: int
    service_every: int
    rate_multiplier_pct: int

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> Category:
        return cls(
            id=row["id"],
            code=row["code"],
            name=row["name"],
            deposit_cents=row["deposit_cents"],
            hourly_late_cents=row["hourly_late_cents"],
            daily_late_cap_cents=row["daily_late_cap_cents"],
            service_every=row["service_every"],
            rate_multiplier_pct=row["rate_multiplier_pct"],
        )


@dataclass(frozen=True)
class Item:
    id: int
    serial: str
    name: str
    category_id: int
    daily_rate_cents: int
    deposit_cents: int | None
    status: str
    condition: str
    rentals_since_service: int
    notes: str
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> Item:
        return cls(
            id=row["id"],
            serial=row["serial"],
            name=row["name"],
            category_id=row["category_id"],
            daily_rate_cents=row["daily_rate_cents"],
            deposit_cents=row["deposit_cents"],
            status=row["status"],
            condition=row["condition"],
            rentals_since_service=row["rentals_since_service"],
            notes=row["notes"],
            created_at=parse_ts(row["created_at"]),
            updated_at=parse_ts(row["updated_at"]),
        )


@dataclass(frozen=True)
class Customer:
    id: int
    email: str | None
    full_name: str
    phone: str | None
    birth_date: date | None
    id_document: str | None
    id_verified: bool
    tier: str
    blocked: bool
    blocked_reason: str
    marketing_ok: bool
    erased_at: datetime | None
    created_at: datetime

    @property
    def erased(self) -> bool:
        return self.erased_at is not None

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> Customer:
        return cls(
            id=row["id"],
            email=row["email"],
            full_name=row["full_name"],
            phone=row["phone"],
            birth_date=parse_day(row["birth_date"]),
            id_document=row["id_document"],
            id_verified=bool(row["id_verified"]),
            tier=row["tier"],
            blocked=bool(row["blocked"]),
            blocked_reason=row["blocked_reason"],
            marketing_ok=bool(row["marketing_ok"]),
            erased_at=parse_ts_or_none(row["erased_at"]),
            created_at=parse_ts(row["created_at"]),
        )


@dataclass(frozen=True)
class Staff:
    id: int
    username: str
    display_name: str
    role: str
    active: bool

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> Staff:
        return cls(
            id=row["id"],
            username=row["username"],
            display_name=row["display_name"],
            role=row["role"],
            active=bool(row["active"]),
        )


@dataclass(frozen=True)
class Reservation:
    id: int
    customer_id: int
    item_id: int
    start_at: datetime
    end_at: datetime
    status: str
    hold_until: datetime
    quote_cents: int
    source: str
    note: str
    created_by: int | None
    created_at: datetime

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> Reservation:
        return cls(
            id=row["id"],
            customer_id=row["customer_id"],
            item_id=row["item_id"],
            start_at=parse_ts(row["start_at"]),
            end_at=parse_ts(row["end_at"]),
            status=row["status"],
            hold_until=parse_ts(row["hold_until"]),
            quote_cents=row["quote_cents"],
            source=row["source"],
            note=row["note"],
            created_by=row["created_by"],
            created_at=parse_ts(row["created_at"]),
        )


@dataclass(frozen=True)
class Rental:
    id: int
    customer_id: int
    item_id: int
    reservation_id: int | None
    start_at: datetime
    due_at: datetime
    returned_at: datetime | None
    status: str
    rate_cents: int
    quote_cents: int
    deposit_cents: int
    late_fee_cents: int
    damage_cents: int
    condition_out: str
    condition_in: str | None
    void_reason: str
    created_by: int | None
    closed_by: int | None

    @property
    def is_open(self) -> bool:
        return self.status == "open"

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> Rental:
        return cls(
            id=row["id"],
            customer_id=row["customer_id"],
            item_id=row["item_id"],
            reservation_id=row["reservation_id"],
            start_at=parse_ts(row["start_at"]),
            due_at=parse_ts(row["due_at"]),
            returned_at=parse_ts_or_none(row["returned_at"]),
            status=row["status"],
            rate_cents=row["rate_cents"],
            quote_cents=row["quote_cents"],
            deposit_cents=row["deposit_cents"],
            late_fee_cents=row["late_fee_cents"],
            damage_cents=row["damage_cents"],
            condition_out=row["condition_out"],
            condition_in=row["condition_in"],
            void_reason=row["void_reason"],
            created_by=row["created_by"],
            closed_by=row["closed_by"],
        )


@dataclass(frozen=True)
class Payment:
    id: int
    rental_id: int | None
    customer_id: int
    kind: str
    amount_cents: int
    method: str
    reference: str
    staff_id: int | None
    created_at: datetime

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> Payment:
        return cls(
            id=row["id"],
            rental_id=row["rental_id"],
            customer_id=row["customer_id"],
            kind=row["kind"],
            amount_cents=row["amount_cents"],
            method=row["method"],
            reference=row["reference"],
            staff_id=row["staff_id"],
            created_at=parse_ts(row["created_at"]),
        )


@dataclass(frozen=True)
class Notification:
    id: int
    customer_id: int | None
    kind: str
    dedupe_key: str
    recipient: str
    subject: str
    body: str
    created_at: datetime
    send_after: datetime
    sent_at: datetime | None
    attempts: int
    last_error: str

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> Notification:
        return cls(
            id=row["id"],
            customer_id=row["customer_id"],
            kind=row["kind"],
            dedupe_key=row["dedupe_key"],
            recipient=row["recipient"],
            subject=row["subject"],
            body=row["body"],
            created_at=parse_ts(row["created_at"]),
            send_after=parse_ts(row["send_after"]),
            sent_at=parse_ts_or_none(row["sent_at"]),
            attempts=row["attempts"],
            last_error=row["last_error"],
        )


@dataclass(frozen=True)
class MaintenanceRecord:
    id: int
    item_id: int
    reason: str
    opened_at: datetime
    closed_at: datetime | None
    opened_by: int | None
    closed_by: int | None
    notes: str
    cost_cents: int

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> MaintenanceRecord:
        return cls(
            id=row["id"],
            item_id=row["item_id"],
            reason=row["reason"],
            opened_at=parse_ts(row["opened_at"]),
            closed_at=parse_ts_or_none(row["closed_at"]),
            opened_by=row["opened_by"],
            closed_by=row["closed_by"],
            notes=row["notes"],
            cost_cents=row["cost_cents"],
        )
