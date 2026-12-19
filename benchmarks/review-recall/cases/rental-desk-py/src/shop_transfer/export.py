"""Exports for the accountant and for the shop's own spreadsheets."""

from __future__ import annotations

import sqlite3
from datetime import date
from zoneinfo import ZoneInfo

from shop_domain.reports import day_bounds
from shop_store import customers, items, payments, rentals, ts
from shop_transfer.csvutil import money, write_csv


def payments_text(conn: sqlite3.Connection, first: date, last: date, zone: ZoneInfo) -> str:
    """Every payment of the days ``first`` to ``last`` included, in shop time."""
    start, _ = day_bounds(first, zone)
    _, end = day_bounds(last, zone)
    records: list[list[object]] = []
    for entry in payments.between(conn, ts(start), ts(end)):
        records.append(
            [
                entry.id,
                entry.created_at.astimezone(zone).strftime("%Y-%m-%d %H:%M"),
                entry.rental_id or "",
                entry.customer_id,
                entry.kind,
                entry.method,
                money(entry.amount_cents),
                entry.reference,
            ]
        )
    return write_csv(
        ["id", "time", "rental", "customer", "kind", "method", "amount", "reference"],
        records,
        delimiter=";",
    )


def rentals_text(conn: sqlite3.Connection, first: date, last: date, zone: ZoneInfo) -> str:
    """Rentals started in the period, with what each one earned."""
    start, _ = day_bounds(first, zone)
    _, end = day_bounds(last, zone)
    names = {c.id: c.full_name for c in customers.all_customers(conn)}
    records: list[list[object]] = []
    for rental in rentals.started_between(conn, ts(start), ts(end)):
        item = items.get(conn, rental.item_id)
        records.append(
            [
                rental.id,
                item.serial,
                item.name,
                names.get(rental.customer_id, ""),
                rental.start_at.astimezone(zone).strftime("%Y-%m-%d %H:%M"),
                rental.due_at.astimezone(zone).strftime("%Y-%m-%d %H:%M"),
                ""
                if rental.returned_at is None
                else rental.returned_at.astimezone(zone).strftime("%Y-%m-%d %H:%M"),
                rental.status,
                money(rental.quote_cents),
                money(rental.late_fee_cents),
                money(rental.damage_cents),
            ]
        )
    return write_csv(
        [
            "rental",
            "serial",
            "item",
            "customer",
            "out",
            "due",
            "returned",
            "status",
            "price",
            "late_fee",
            "damage",
        ],
        records,
        delimiter=";",
    )
