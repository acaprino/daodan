"""Reservations from the counter or the phone."""

from __future__ import annotations

from datetime import datetime

import typer

from shop_cli.output import Format, emit, money, ok, table, when
from shop_cli.session import Session, api
from shop_cli.timeparse import parse_when

app = typer.Typer(help="Reservations: book, list, confirm, move, cancel, collect.")


def _times(start: str, end: str) -> tuple[datetime, datetime]:
    Session.profile()
    begin = parse_when(start, Format.zone)
    return begin, parse_when(end, Format.zone, now=begin)


@app.command("new")
def new(
    customer_id: int,
    item: int,
    start: str = typer.Option(..., "--from"),
    end: str = typer.Option(..., "--to"),
    note: str = typer.Option(""),
) -> None:
    begin, finish = _times(start, end)
    with api() as client:
        body = client.reserve(customer_id, item, begin, finish, note)
    if emit(body):
        return
    ok(
        f"reservation #{body['id']} held until {when(body['hold_until'])}: "
        f"{money(body['quote_cents'])}"
    )


@app.command("list")
def list_reservations(
    customer: int | None = typer.Option(None),
    item: int | None = typer.Option(None),
    status: str | None = typer.Option(None),
    days: int = typer.Option(7, help="How many days ahead to show."),
) -> None:
    Session.profile()
    start = parse_when("today 00:00", Format.zone)
    finish = parse_when(f"+{days}d", Format.zone, now=start)
    with api() as client:
        page = client.reservations(
            customer_id=customer, item_id=item, status=status, from_at=start, to_at=finish
        )
    if emit(page):
        return
    table(
        f"Reservations ({page['total']})",
        ["#", "customer", "item", "from", "to", "status", "price"],
        [
            (
                r["id"],
                r["customer_id"],
                r["item_id"],
                when(r["start_at"]),
                when(r["end_at"]),
                r["status"],
                money(r["quote_cents"]),
            )
            for r in page["reservations"]
        ],
    )


@app.command("confirm")
def confirm(reservation_id: int) -> None:
    with api() as client:
        body = client.confirm(reservation_id)
    if not emit(body):
        ok(f"reservation #{reservation_id} confirmed")


@app.command("move")
def move(
    reservation_id: int,
    start: str = typer.Option(..., "--from"),
    end: str = typer.Option(..., "--to"),
) -> None:
    begin, finish = _times(start, end)
    with api() as client:
        body = client.reschedule(reservation_id, begin, finish)
    if not emit(body):
        ok(f"reservation #{reservation_id} moved to {when(body['start_at'])}")


@app.command("cancel")
def cancel(reservation_id: int, reason: str = typer.Option("")) -> None:
    with api() as client:
        body = client.cancel(reservation_id, reason)
    if not emit(body):
        ok(f"reservation #{reservation_id} cancelled")


@app.command("collect")
def collect(reservation_id: int, method: str = typer.Option("card")) -> None:
    """Hand over a reserved item: the reservation becomes a rental."""
    with api() as client:
        body = client.pickup(reservation_id, method)
    if emit(body):
        return
    rental = body["rental"]
    ok(
        f"rental #{rental['id']} out until {when(rental['due_at'])}: "
        f"{money(body['quote']['total_cents'])} + deposit {money(body['deposit_cents'])}"
    )
