"""Customers from the counter."""

from __future__ import annotations

from datetime import date

import typer

from shop_cli.output import detail, emit, money, ok, table, when
from shop_cli.session import api

app = typer.Typer(help="Customers: find, register, verify, block, erase.")


@app.command("find")
def find(
    q: str = typer.Argument("", help="Part of a name, e-mail or phone number."),
    blocked: bool | None = typer.Option(None, "--blocked/--not-blocked"),
    limit: int | None = typer.Option(None),
) -> None:
    with api() as client:
        page = client.customers(q=q, blocked=blocked, limit=limit)
    if emit(page):
        return
    table(
        f"Customers ({len(page['customers'])} of {page['total']})",
        ["#", "name", "e-mail", "phone", "tier", "verified", "blocked"],
        [
            (
                c["id"],
                c["full_name"],
                c["email"] or "-",
                c["phone"] or "-",
                c["tier"],
                "yes" if c["id_verified"] else "no",
                "yes" if c["blocked"] else "",
            )
            for c in page["customers"]
        ],
    )


def _balance(cents: int) -> tuple[str, str]:
    if cents < 0:
        return "owes", money(-cents)
    if cents > 0:
        return "in credit", money(cents)
    return "balance", money(0)


@app.command("show")
def show(customer_id: int) -> None:
    with api() as client:
        customer = client.customer(customer_id)
        check = client.eligibility(customer_id)
        history = client.customer_rentals(customer_id)
    if emit({"customer": customer, "eligibility": check, "rentals": history}):
        return
    detail(
        customer["full_name"],
        [
            ("e-mail", customer["email"] or "-"),
            ("phone", customer["phone"] or "-"),
            ("born", customer["birth_date"] or "-"),
            ("document", customer["id_document"] or "-"),
            ("verified", "yes" if customer["id_verified"] else "no"),
            ("tier", customer["tier"]),
            ("can rent", "yes" if check["can_rent"] else "no: " + "; ".join(check["problems"])),
            _balance(check["balance_cents"]),
        ],
    )
    table(
        "Rentals",
        ["#", "item", "out", "due", "status", "price"],
        [
            (
                r["id"],
                r["item_id"],
                when(r["start_at"]),
                when(r["due_at"]),
                r["status"],
                money(r["quote_cents"]),
            )
            for r in history
        ],
    )


@app.command("add")
def add(
    full_name: str,
    email: str | None = typer.Option(None),
    phone: str | None = typer.Option(None),
    born: str | None = typer.Option(None, help="Date of birth, YYYY-MM-DD."),
    document: str | None = typer.Option(None, help="Identity document number."),
    tier: str = typer.Option("standard"),
    marketing: bool = typer.Option(False, help="The customer agreed to receive offers."),
) -> None:
    birth = None if born is None else date.fromisoformat(born).isoformat()
    with api() as client:
        customer = client.add_customer(
            full_name=full_name,
            email=email,
            phone=phone,
            birth_date=birth,
            id_document=document,
            tier=tier,
            marketing_ok=marketing,
        )
    if not emit(customer):
        ok(f"registered {customer['full_name']} as customer #{customer['id']}")


@app.command("edit")
def edit(
    customer_id: int,
    email: str | None = typer.Option(None),
    phone: str | None = typer.Option(None),
    born: str | None = typer.Option(None),
    document: str | None = typer.Option(None),
    tier: str | None = typer.Option(None),
) -> None:
    fields: dict[str, object] = {}
    for key, value in (
        ("email", email),
        ("phone", phone),
        ("id_document", document),
        ("tier", tier),
    ):
        if value is not None:
            fields[key] = value
    if born is not None:
        fields["birth_date"] = date.fromisoformat(born).isoformat()
    if not fields:
        ok("nothing to change")
        return
    with api() as client:
        customer = client.change_customer(customer_id, **fields)
    if not emit(customer):
        ok(f"customer #{customer_id} updated")


@app.command("verify")
def verify(customer_id: int) -> None:
    """Record that the identity document was checked at the counter."""
    with api() as client:
        customer = client.verify_customer(customer_id)
    if not emit(customer):
        ok(f"{customer['full_name']}: identity checked")


@app.command("block")
def block(customer_id: int, reason: str = typer.Option(..., "--reason", "-r")) -> None:
    with api() as client:
        client.block_customer(customer_id, True, reason)
    ok(f"customer #{customer_id} blocked")


@app.command("unblock")
def unblock(customer_id: int) -> None:
    with api() as client:
        client.block_customer(customer_id, False)
    ok(f"customer #{customer_id} unblocked")


@app.command("erase")
def erase(customer_id: int, yes: bool = typer.Option(False, "--yes", "-y")) -> None:
    """Erase a customer's personal data, on their request."""
    if not yes:
        typer.confirm(f"Erase the personal data of customer #{customer_id}?", abort=True)
    with api() as client:
        client.erase_customer(customer_id)
    ok(f"customer #{customer_id} erased")
