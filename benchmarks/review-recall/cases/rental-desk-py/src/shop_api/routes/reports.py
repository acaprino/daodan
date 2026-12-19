"""Turnover reports for the manager."""

from __future__ import annotations

import csv
import io
import sqlite3
from datetime import date, timedelta

from fastapi import APIRouter, Depends, Query
from fastapi.responses import PlainTextResponse

from shop_api.deps import get_desk, require, transaction
from shop_api.schemas import DayOut, RentalOut
from shop_domain import Desk, InvalidRequest, reports
from shop_domain import rentals as desk_rentals
from shop_store import items, totals
from shop_store.records import Staff
from shop_store.totals import DayTotals

router = APIRouter(prefix="/reports", tags=["reports"])
MAX_SPAN_DAYS = 366


def _day_out(t: DayTotals, live: bool) -> DayOut:
    return DayOut(
        day=t.day,
        rentals_cents=t.rentals_cents,
        late_fees_cents=t.late_fees_cents,
        damage_cents=t.damage_cents,
        refunds_cents=t.refunds_cents,
        net_cents=t.net_cents,
        checkouts=t.checkouts,
        returns=t.returns,
        live=live,
    )


def _days(desk: Desk, conn: sqlite3.Connection, first: date, last: date) -> list[DayOut]:
    """Stored totals for closed days; today and any missing day are computed now."""
    if last < first:
        raise InvalidRequest("the period ends before it starts")
    if (last - first).days >= MAX_SPAN_DAYS:
        raise InvalidRequest(f"ask for at most {MAX_SPAN_DAYS} days at a time")
    today = reports.business_day(desk.clock.now(), desk.settings.zone)
    stored = {t.day: t for t in totals.between(conn, first, last)}
    out: list[DayOut] = []
    current = first
    while current <= last:
        if current in stored and current < today:
            out.append(_day_out(stored[current], live=False))
        elif current <= today:
            out.append(_day_out(reports.compute_day(conn, current, desk.settings.zone), live=True))
        current += timedelta(days=1)
    return out


@router.get("/daily", response_model=list[DayOut])
def daily(
    first: date | None = None,
    last: date | None = None,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("reports.read")),
) -> list[DayOut]:
    today = reports.business_day(desk.clock.now(), desk.settings.zone)
    last = last or today
    first = first or last - timedelta(days=6)
    return _days(desk, conn, first, last)


@router.get("/daily.csv", response_class=PlainTextResponse)
def daily_csv(
    first: date,
    last: date,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("reports.read")),
) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(
        ["day", "rentals", "late_fees", "damage", "refunds", "net", "checkouts", "returns"]
    )
    for d in _days(desk, conn, first, last):
        writer.writerow(
            [
                d.day.isoformat(),
                f"{d.rentals_cents / 100:.2f}",
                f"{d.late_fees_cents / 100:.2f}",
                f"{d.damage_cents / 100:.2f}",
                f"{d.refunds_cents / 100:.2f}",
                f"{d.net_cents / 100:.2f}",
                d.checkouts,
                d.returns,
            ]
        )
    return buffer.getvalue()


@router.get("/overdue", response_model=list[RentalOut])
def overdue(
    limit: int = Query(default=100, ge=1, le=500),
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("rentals.read")),
) -> list[RentalOut]:
    return [RentalOut.of(r) for r in desk_rentals.overdue(desk, conn, limit)]


@router.get("/fleet")
def fleet(
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("reports.read")),
) -> dict[str, object]:
    counts = items.count_by_status(conn)
    in_use = counts["out"]
    usable = counts["available"] + counts["out"]
    return {
        "by_status": counts,
        "utilisation_pct": round(100 * in_use / usable, 1) if usable else 0.0,
        "due_for_service": len(items.due_for_service(conn)),
    }
