"""The catalogue from the counter."""

from __future__ import annotations

import csv
import sys
from pathlib import Path
from typing import Any

import typer

from shop_cli.output import Format, detail, emit, money, ok, table, when
from shop_cli.session import Session, api
from shop_cli.timeparse import parse_when
from shop_domain.money import parse_amount

app = typer.Typer(help="Equipment: search, add, change, retire.")


def _row(item: dict[str, object]) -> list[object]:
    return [
        item["id"],
        item["serial"],
        item["name"],
        item["status"],
        item["condition"],
        money(item["daily_rate_cents"]),  # type: ignore[arg-type]
        "category" if item["deposit_cents"] is None else money(item["deposit_cents"]),  # type: ignore[arg-type]
    ]


COLUMNS = ["#", "serial", "name", "status", "condition", "price", "deposit"]


@app.command("list")
def list_items(
    q: str = typer.Argument("", help="Text to look for in serial, name or notes."),
    category: str | None = typer.Option(None, "--category", "-c"),
    status: str | None = typer.Option(None, "--status", "-s"),
    include_retired: bool = typer.Option(False, "--include-retired"),
    sort: str = typer.Option("serial", help="serial, name or rate"),
    show_all: bool = typer.Option(False, "--all", "-a", help="Every page, not just the first."),
) -> None:
    filters: dict[str, Any] = {
        "q": q,
        "category": category,
        "status": status,
        "include_retired": include_retired,
        "sort": sort,
    }
    with api() as client:
        if show_all:
            found = list(client.iter_items(**filters))
            total = len(found)
        else:
            page = client.items_page(**filters)
            found, total = page["items"], page["total"]
    if emit(found):
        return
    table(f"Items ({len(found)} of {total})", COLUMNS, (_row(i) for i in found))


@app.command("export")
def export_items(
    out: Path | None = typer.Option(None, "--out", "-o", help="File to write; default stdout."),
    include_retired: bool = typer.Option(False, "--include-retired"),
) -> None:
    """Write the whole catalogue as CSV, as the server sees it now."""
    with api() as client:
        categories = {c["id"]: c["code"] for c in client.categories()}
        found = list(client.iter_items(include_retired=include_retired))
    handle = out.open("w", newline="", encoding="utf-8") if out else sys.stdout
    try:
        writer = csv.writer(handle)
        writer.writerow(
            ["serial", "name", "category", "daily_rate", "deposit", "condition", "notes", "status"]
        )
        for item in found:
            writer.writerow(
                [
                    item["serial"],
                    item["name"],
                    categories.get(item["category_id"], ""),
                    f"{item['daily_rate_cents'] / 100:.2f}",
                    "" if item["deposit_cents"] is None else f"{item['deposit_cents'] / 100:.2f}",
                    item["condition"],
                    item["notes"],
                    item["status"],
                ]
            )
    finally:
        if out:
            handle.close()
    if out:
        ok(f"{len(found)} items written to {out}")


@app.command("show")
def show_item(ref: str = typer.Argument(..., help="Item number or serial.")) -> None:
    with api() as client:
        item = client.item(int(ref)) if ref.isdigit() else client.item_by_serial(ref)
        busy = client.calendar(item["id"])
    if emit({"item": item, "calendar": busy}):
        return
    detail(
        f"{item['name']} ({item['serial']})",
        [
            ("status", item["status"]),
            ("condition", item["condition"]),
            ("price per day", money(item["daily_rate_cents"])),
            (
                "deposit",
                "category default"
                if item["deposit_cents"] is None
                else money(item["deposit_cents"]),
            ),
            ("rentals since service", item["rentals_since_service"]),
            ("notes", item["notes"] or "-"),
        ],
    )
    table(
        "Booked",
        ["from", "to", "what"],
        [(when(s["start_at"]), when(s["end_at"]), f"{s['kind']} #{s['ref']}") for s in busy],
    )


@app.command("add")
def add_item(
    serial: str,
    name: str,
    category: str = typer.Option(..., "--category", "-c"),
    price: str = typer.Option(..., "--price", "-p", help="Price per day, e.g. 12.50"),
    deposit: str | None = typer.Option(None, help="Leave out to use the category's deposit."),
    condition: str = typer.Option("good"),
    notes: str = typer.Option(""),
) -> None:
    with api() as client:
        item = client.add_item(
            serial=serial,
            name=name,
            category=category,
            daily_rate_cents=parse_amount(price),
            deposit_cents=None if deposit is None else parse_amount(deposit),
            condition=condition,
            notes=notes,
        )
    if not emit(item):
        ok(f"added {item['serial']} as item #{item['id']}")


@app.command("price")
def change_price(ref: int, price: str) -> None:
    with api() as client:
        item = client.change_item(ref, daily_rate_cents=parse_amount(price))
    if not emit(item):
        ok(f"{item['serial']} now costs {money(item['daily_rate_cents'])} per day")


@app.command("edit")
def edit_item(
    ref: int,
    name: str | None = typer.Option(None),
    category: str | None = typer.Option(None),
    condition: str | None = typer.Option(None),
    notes: str | None = typer.Option(None),
    deposit: str | None = typer.Option(None, help="An amount, or 'default'."),
) -> None:
    fields: dict[str, object] = {}
    if name is not None:
        fields["name"] = name
    if category is not None:
        fields["category"] = category
    if condition is not None:
        fields["condition"] = condition
    if notes is not None:
        fields["notes"] = notes
    if deposit is not None:
        fields["deposit_cents"] = None if deposit == "default" else parse_amount(deposit)
    with api() as client:
        item = client.change_item(ref, **fields)
    if not emit(item):
        ok(f"{item['serial']} updated")


@app.command("retire")
def retire_item(
    ref: int,
    reason: str = typer.Option(..., "--reason", "-r"),
    yes: bool = typer.Option(False, "--yes", "-y"),
) -> None:
    if not yes:
        typer.confirm(f"Retire item #{ref} for good?", abort=True)
    with api() as client:
        body = client.retire_item(ref, reason)
    if emit(body):
        return
    ok(f"{body['item']['serial']} retired")
    if body["cancelled_reservations"]:
        ids = ", ".join(f"#{i}" for i in body["cancelled_reservations"])
        typer.echo(f"cancelled reservations: {ids} - call the customers")


@app.command("quote")
def quote(
    ref: int,
    start: str = typer.Option("now", "--from"),
    end: str = typer.Option(..., "--to"),
    customer: int | None = typer.Option(None, "--customer"),
) -> None:
    Session.profile()
    zone = Format.zone
    begin = parse_when(start, zone)
    finish = parse_when(end, zone, now=begin)
    with api() as client:
        body = client.quote(ref, begin, finish, customer)
    if emit(body):
        return
    detail(
        "Quote",
        [
            ("days", body["days"]),
            ("price per day", money(body["daily_rate_cents"])),
            ("subtotal", money(body["base_cents"])),
            ("discount", f"{body['discount_pct']}% ({money(body['discount_cents'])})"),
            ("total", money(body["total_cents"])),
        ],
    )


@app.command("import")
def import_catalog(
    path: Path = typer.Argument(..., exists=True, dir_okay=False),
    dry_run: bool = typer.Option(False, "--dry-run"),
) -> None:
    """Upload a catalogue spreadsheet to the server."""
    with api() as client:
        body = client.import_catalog(path.read_text(encoding="utf-8"), dry_run=dry_run)
    if emit(body):
        return
    verb = "would change" if dry_run else "changed"
    ok(f"{verb}: {body['created']} added, {body['updated']} updated, {body['skipped']} skipped")
    for error in body["errors"]:
        typer.echo(f"  line {error['line']}: {error['message']}", err=True)
    if body["errors"]:
        raise typer.Exit(code=1)
