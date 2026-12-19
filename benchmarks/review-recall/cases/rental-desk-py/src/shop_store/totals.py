"""Per-day turnover figures computed by the nightly job and read by the reports."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import date, datetime

from shop_store.db import day, fetch_all, fetch_one, ts


@dataclass(frozen=True)
class DayTotals:
    day: date
    rentals_cents: int
    late_fees_cents: int
    damage_cents: int
    refunds_cents: int
    checkouts: int
    returns: int

    @property
    def net_cents(self) -> int:
        """Turnover of the day; deposits handed back were never part of it."""
        return self.rentals_cents + self.late_fees_cents + self.damage_cents


def _from_row(row: sqlite3.Row) -> DayTotals:
    return DayTotals(
        day=date.fromisoformat(row["day"]),
        rentals_cents=row["rentals_cents"],
        late_fees_cents=row["late_fees_cents"],
        damage_cents=row["damage_cents"],
        refunds_cents=row["refunds_cents"],
        checkouts=row["checkouts"],
        returns=row["returns"],
    )


def save(conn: sqlite3.Connection, totals: DayTotals, now: datetime) -> None:
    conn.execute(
        "INSERT INTO daily_totals (day, rentals_cents, late_fees_cents, damage_cents, "
        "refunds_cents, checkouts, returns, computed_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?) "
        "ON CONFLICT(day) DO UPDATE SET rentals_cents = excluded.rentals_cents, "
        "late_fees_cents = excluded.late_fees_cents, damage_cents = excluded.damage_cents, "
        "refunds_cents = excluded.refunds_cents, checkouts = excluded.checkouts, "
        "returns = excluded.returns, computed_at = excluded.computed_at",
        (
            day(totals.day),
            totals.rentals_cents,
            totals.late_fees_cents,
            totals.damage_cents,
            totals.refunds_cents,
            totals.checkouts,
            totals.returns,
            ts(now),
        ),
    )


def get(conn: sqlite3.Connection, on: date) -> DayTotals | None:
    row = fetch_one(conn, "SELECT * FROM daily_totals WHERE day = ?", (day(on),))
    return None if row is None else _from_row(row)


def between(conn: sqlite3.Connection, first: date, last: date) -> list[DayTotals]:
    rows = fetch_all(
        conn,
        "SELECT * FROM daily_totals WHERE day >= ? AND day <= ? ORDER BY day",
        (day(first), day(last)),
    )
    return [_from_row(r) for r in rows]


def last_computed_day(conn: sqlite3.Connection) -> date | None:
    row = conn.execute("SELECT MAX(day) FROM daily_totals").fetchone()
    return None if row[0] is None else date.fromisoformat(row[0])
