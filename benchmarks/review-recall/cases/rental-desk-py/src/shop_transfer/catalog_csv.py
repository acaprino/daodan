"""The catalogue spreadsheet: one row per item.

Columns: ``serial, name, category, daily_rate`` and optionally ``deposit,
condition, notes``. Rates are written in currency units (``12.50``). A row whose
serial is already in the catalogue updates that item; any other row adds one.
An empty ``deposit`` cell means the category's deposit.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from shop_domain import Desk, DomainError
from shop_domain.catalog import normalise_serial
from shop_domain.money import parse_amount
from shop_store import audit, categories, items
from shop_store.errors import Conflict
from shop_store.records import Item
from shop_transfer.csvutil import ImportResult, MissingColumns, money, rows, write_csv

REQUIRED = ("serial", "name", "category", "daily_rate")
CONDITIONS = ("new", "good", "worn", "damaged")


class _Rollback(Exception):
    """Raised to undo a dry run after it has been fully checked."""


@dataclass(frozen=True)
class CatalogRow:
    line: int
    serial: str
    name: str
    category_id: int
    daily_rate_cents: int
    deposit_cents: int | None
    condition: str
    notes: str


def parse_row(conn: sqlite3.Connection, line: int, raw: dict[str, str]) -> CatalogRow:
    serial = normalise_serial(raw["serial"])
    if not raw["name"]:
        raise ValueError("the name is empty")
    category = categories.get_by_code(conn, raw["category"])
    if category is None:
        raise ValueError(f"unknown category {raw['category']!r}")
    rate = parse_amount(raw["daily_rate"])
    if rate <= 0:
        raise ValueError("the daily rate must be above zero")
    deposit_text = raw.get("deposit", "")
    deposit = parse_amount(deposit_text) if deposit_text else None
    condition = (raw.get("condition") or "good").lower()
    if condition not in CONDITIONS:
        raise ValueError(f"unknown condition {condition!r}")
    return CatalogRow(
        line=line,
        serial=serial,
        name=raw["name"],
        category_id=category.id,
        daily_rate_cents=rate,
        deposit_cents=deposit,
        condition=condition,
        notes=raw.get("notes", ""),
    )


def _update_existing(desk: Desk, conn: sqlite3.Connection, current: Item, row: CatalogRow) -> bool:
    changes: dict[str, object] = {}
    if row.name != current.name:
        changes["name"] = row.name
    if row.category_id != current.category_id:
        changes["category_id"] = row.category_id
    if row.daily_rate_cents != current.daily_rate_cents:
        changes["daily_rate_cents"] = row.daily_rate_cents
    if row.deposit_cents != current.deposit_cents:
        changes["deposit_cents"] = row.deposit_cents
    if row.notes and row.notes != current.notes:
        changes["notes"] = row.notes
    if not changes:
        return False
    items.change(conn, current.id, desk.clock.now(), **changes)
    return True


def _insert_new(desk: Desk, conn: sqlite3.Connection, row: CatalogRow) -> None:
    items.create(
        conn,
        serial=row.serial,
        name=row.name,
        category_id=row.category_id,
        daily_rate_cents=row.daily_rate_cents,
        deposit_cents=row.deposit_cents,
        condition=row.condition,
        notes=row.notes,
        now=desk.clock.now(),
    )


def import_text(desk: Desk, text: str, *, actor: str, dry_run: bool = False) -> ImportResult:
    """Apply a catalogue spreadsheet; with ``dry_run`` only report what would happen."""
    result = ImportResult()
    try:
        with desk.db.transaction() as conn:
            try:
                parsed = list(rows(text, REQUIRED))
            except MissingColumns as exc:
                result.fail(1, str(exc))
                return result
            for line, raw in parsed:
                try:
                    row = parse_row(conn, line, raw)
                except (ValueError, DomainError) as exc:
                    result.fail(line, str(exc))
                    continue
                current = items.find_by_serial(conn, row.serial)
                if current is not None:
                    if current.status == "retired":
                        result.skipped += 1
                    elif _update_existing(desk, conn, current, row):
                        result.updated += 1
                    else:
                        result.skipped += 1
                    continue
                try:
                    _insert_new(desk, conn, row)
                except Conflict as exc:
                    result.fail(line, str(exc))
                    continue
                result.created += 1
            audit.write(
                conn,
                actor=actor,
                action="import.catalog",
                entity="items",
                entity_id=None,
                now=desk.clock.now(),
                created=result.created,
                updated=result.updated,
                errors=len(result.errors),
                dry_run=dry_run,
            )
            if dry_run:
                raise _Rollback
    except _Rollback:
        desk.prices.clear()
    return result


def export_text(conn: sqlite3.Connection, include_retired: bool = False) -> str:
    codes = {c.id: c.code for c in categories.list_all(conn)}
    records: list[list[object]] = []
    offset = 0
    while True:
        page = items.search(conn, include_retired=include_retired, limit=500, offset=offset)
        for raw in page.rows:
            item = Item.from_row(raw)
            records.append(
                [
                    item.serial,
                    item.name,
                    codes.get(item.category_id, ""),
                    money(item.daily_rate_cents),
                    "" if item.deposit_cents is None else money(item.deposit_cents),
                    item.condition,
                    item.notes,
                    item.status,
                ]
            )
        offset += len(page.rows)
        if not page.rows or offset >= page.total:
            break
    header = ["serial", "name", "category", "daily_rate", "deposit", "condition", "notes", "status"]
    return write_csv(header, records)
