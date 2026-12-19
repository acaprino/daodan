"""Figures for the manager."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import typer

from shop_cli.output import detail, emit, money, ok, table, when
from shop_cli.session import api

app = typer.Typer(help="Turnover, overdue equipment and the fleet.")


def _day(text: str | None) -> date | None:
    return None if text is None else date.fromisoformat(text)


@app.command("daily")
def daily(
    first: str | None = typer.Option(None, help="YYYY-MM-DD; default a week before --last"),
    last: str | None = typer.Option(None, help="YYYY-MM-DD; default today"),
    csv_out: Path | None = typer.Option(None, "--csv", help="Also write the figures as CSV."),
) -> None:
    with api() as client:
        days = client.daily(_day(first), _day(last))
        if csv_out is not None and days:
            text = client.daily_csv(
                date.fromisoformat(days[0]["day"]), date.fromisoformat(days[-1]["day"])
            )
            csv_out.write_text(text, encoding="utf-8")
    if emit(days):
        return
    table(
        "Turnover",
        ["day", "rentals", "late fees", "damage", "refunds", "net total", "out", "back"],
        [
            (
                d["day"] + (" *" if d["live"] else ""),
                money(d["rentals_cents"]),
                money(d["late_fees_cents"]),
                money(d["damage_cents"]),
                money(d["refunds_cents"]),
                money(d["net_cents"]),
                d["checkouts"],
                d["returns"],
            )
            for d in days
        ],
    )
    if any(d["live"] for d in days):
        typer.echo("* still open: figures can change")
    if csv_out is not None:
        ok(f"CSV written to {csv_out}")


@app.command("overdue")
def overdue() -> None:
    with api() as client:
        late = client.overdue()
    if emit(late):
        return
    table(
        "Overdue",
        ["#", "customer", "item", "due"],
        [(r["id"], r["customer_id"], r["item_id"], when(r["due_at"])) for r in late],
    )


@app.command("fleet")
def fleet() -> None:
    with api() as client:
        body = client.fleet()
    if emit(body):
        return
    detail(
        "Fleet",
        [
            ("in use", f"{body['utilisation_pct']}%"),
            ("due for service", body["due_for_service"]),
            *sorted(body["by_status"].items()),
        ],
    )
