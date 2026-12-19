"""Check-out, return, extension and voiding at the counter."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import typer

from shop_cli.output import Format, detail, emit, money, ok, table, warn, when
from shop_cli.session import Session, api
from shop_cli.timeparse import parse_when
from shop_domain.money import parse_amount

app = typer.Typer(help="Rentals: out, back, extend, void, receipts.")


@app.command("out")
def check_out(
    customer_id: int,
    item: str = typer.Argument(..., help="Item number or serial."),
    due: str = typer.Option(..., "--due", "-d", help="e.g. 'tomorrow 18:00' or '+3d'"),
    method: str = typer.Option("card"),
) -> None:
    due_at = parse_when(due, Format.zone)
    with api() as client:
        item_id = int(item) if item.isdigit() else client.item_by_serial(item)["id"]
        body = client.checkout(customer_id, item_id, due_at, method)
    if emit(body):
        return
    rental = body["rental"]
    ok(f"rental #{rental['id']} out until {when(rental['due_at'])}")
    detail(
        "Taken",
        [
            ("price", f"{money(body['quote']['total_cents'])} for {body['quote']['days']} day(s)"),
            ("deposit", money(body["deposit_cents"])),
        ],
    )


@app.command("back")
def check_in(
    rental_id: int,
    condition: str = typer.Option("good", help="new, good, worn or damaged"),
    damage: str | None = typer.Option(None, help="Amount charged for damage."),
    note: str = typer.Option("", help="What is damaged."),
    refund: str = typer.Option("cash", help="How the deposit is handed back."),
) -> None:
    damage_cents = 0 if damage is None else parse_amount(damage)
    with api() as client:
        body = client.return_rental(rental_id, condition, damage_cents, note, refund)
    if emit(body):
        return
    ok(f"rental #{rental_id} closed")
    rows = [
        ("late", f"{body['late_hours']} h, {money(body['late_fee_cents'])}"),
        ("damage", money(body["damage_cents"])),
        ("deposit kept", money(body["deposit_kept_cents"])),
        ("deposit to hand back", money(body["deposit_refund_cents"])),
    ]
    if body["outstanding_cents"] > 0:
        rows.append(("still to pay", money(body["outstanding_cents"])))
    detail("Settlement", rows)
    if body["sent_to_service"]:
        warn("the item went to service")


@app.command("extend")
def extend(
    rental_id: int,
    due: str = typer.Option(..., "--due", "-d"),
    method: str = typer.Option("card"),
) -> None:
    Session.profile()
    with api() as client:
        current = client.rental(rental_id)
        base = datetime.fromisoformat(current["due_at"])
        new_due = parse_when(due, Format.zone, now=base)
        body = client.extend(rental_id, new_due, method)
    if not emit(body):
        ok(f"rental #{rental_id} now due {when(body['due_at'])}")


@app.command("void")
def void(rental_id: int, reason: str = typer.Option(..., "--reason", "-r")) -> None:
    """Cancel a rental entered by mistake; everything taken is given back."""
    with api() as client:
        body = client.void(rental_id, reason)
    if not emit(body):
        ok(f"rental #{rental_id} voided")


@app.command("bulk")
def bulk(
    path: Path = typer.Argument(
        ..., exists=True, dir_okay=False, help="JSON list of {rental_id, action, due_at?, reason?}"
    ),
    stop_on_error: bool = typer.Option(False, "--stop-on-error"),
) -> None:
    """Apply several extensions or voids prepared in a file."""
    operations = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(operations, list):
        raise typer.BadParameter("the file holds a JSON list")
    with api() as client:
        body = client.bulk(operations, stop_on_error)
    if emit(body):
        return
    table(
        f"{body['succeeded']} done, {body['failed']} refused",
        ["rental", "action", "result"],
        [
            (r["rental_id"], r["action"], r["message"] if r["ok"] else f"refused: {r['message']}")
            for r in body["results"]
        ],
    )
    if body["failed"]:
        raise typer.Exit(code=1)


@app.command("list")
def list_rentals(
    customer: int | None = typer.Option(None),
    item: int | None = typer.Option(None),
    status: str | None = typer.Option("open"),
    overdue: bool = typer.Option(False, "--overdue"),
) -> None:
    with api() as client:
        page = client.rentals(
            customer_id=customer, item_id=item, status=status, overdue=overdue or None
        )
    if emit(page):
        return
    table(
        f"Rentals ({len(page['rentals'])} of {page['total']})",
        ["#", "customer", "item", "out", "due", "status", "price"],
        [
            (
                r["id"],
                r["customer_id"],
                r["item_id"],
                when(r["start_at"]),
                when(r["due_at"]),
                r["status"],
                money(r["quote_cents"]),
            )
            for r in page["rentals"]
        ],
    )


@app.command("receipt")
def receipt(rental_id: int, out: Path | None = typer.Option(None, "--out", "-o")) -> None:
    with api() as client:
        text = client.receipt(rental_id)
    if out:
        out.write_text(text, encoding="utf-8")
        ok(f"receipt written to {out}")
    else:
        typer.echo(text)


@app.command("account")
def account(rental_id: int) -> None:
    with api() as client:
        body = client.account(rental_id)
    if emit(body):
        return
    detail(
        f"Rental #{rental_id}",
        [
            ("charged", money(body["charged_cents"])),
            ("paid", money(body["paid_cents"])),
            ("deposit held", money(body["deposit_held_cents"])),
            ("balance", money(body["balance_cents"])),
        ],
    )
    table(
        "Payments",
        ["#", "when", "kind", "method", "amount"],
        [
            (p["id"], when(p["created_at"]), p["kind"], p["method"], money(p["amount_cents"]))
            for p in body["payments"]
        ],
    )


@app.command("pay")
def pay(
    rental_id: int,
    amount: str,
    kind: str = typer.Option("late_fee", help="late_fee, damage or rental"),
    method: str = typer.Option("card"),
    reference: str = typer.Option(""),
) -> None:
    with api() as client:
        body = client.pay(rental_id, kind, parse_amount(amount), method, reference)
    if not emit(body):
        ok(f"{money(body['amount_cents'])} taken for rental #{rental_id}")


@app.command("adjust")
def adjust(
    rental_id: int,
    amount: str = typer.Argument(..., help="Positive to charge, negative to give back."),
    reason: str = typer.Option(..., "--reason", "-r"),
) -> None:
    with api() as client:
        body = client.adjust(rental_id, parse_amount(amount), reason)
    if not emit(body):
        ok(f"adjustment of {money(body['amount_cents'])} recorded")
