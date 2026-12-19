"""Turnover of a business day, counted in the shop's own time zone."""

from __future__ import annotations

import sqlite3
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from shop_store import payments, rentals, ts
from shop_store.totals import DayTotals


def day_bounds(on: date, zone: ZoneInfo) -> tuple[datetime, datetime]:
    """The first instant of ``on`` and of the next day, in the shop's zone."""
    start = datetime.combine(on, time.min, tzinfo=zone)
    end = datetime.combine(on + timedelta(days=1), time.min, tzinfo=zone)
    return start, end


def compute_day(conn: sqlite3.Connection, on: date, zone: ZoneInfo) -> DayTotals:
    start, end = day_bounds(on, zone)
    lo, hi = ts(start), ts(end)
    rental_cents = late = damage = refunds = 0
    for entry in payments.between(conn, lo, hi):
        if entry.kind in ("rental", "adjustment"):
            rental_cents += entry.amount_cents
        elif entry.kind == "late_fee":
            late += entry.amount_cents
        elif entry.kind == "damage":
            damage += entry.amount_cents
        elif entry.kind == "deposit_refund":
            refunds += -entry.amount_cents
    return DayTotals(
        day=on,
        rentals_cents=rental_cents,
        late_fees_cents=late,
        damage_cents=damage,
        refunds_cents=refunds,
        checkouts=len(rentals.started_between(conn, lo, hi)),
        returns=len(rentals.returned_between(conn, lo, hi)),
    )


def business_day(moment: datetime, zone: ZoneInfo) -> date:
    return moment.astimezone(zone).date()
