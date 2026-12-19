"""Closing the day's figures."""

from __future__ import annotations

from datetime import date, timedelta

from shop_domain.reports import business_day, compute_day
from shop_jobs.base import JobContext
from shop_store import totals

CATCH_UP_DAYS = 31


def close_days(ctx: JobContext, through: date | None = None) -> int:
    """Store the totals of every finished day not stored yet, up to ``through``.

    The current business day is never stored: its figures still change.
    """
    zone = ctx.settings.zone
    yesterday = business_day(ctx.desk.clock.now(), zone) - timedelta(days=1)
    last = min(through or yesterday, yesterday)
    with ctx.desk.db.transaction() as conn:
        stored = totals.last_computed_day(conn)
        first = last - timedelta(days=CATCH_UP_DAYS - 1)
        if stored is not None:
            first = max(first, stored + timedelta(days=1))
        closed = 0
        current = first
        while current <= last:
            totals.save(conn, compute_day(conn, current, zone), ctx.desk.clock.now())
            closed += 1
            current += timedelta(days=1)
    return closed
