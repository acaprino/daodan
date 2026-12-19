"""Entry point of ``rentdesk``."""

from __future__ import annotations

import typer

from shop_cli.commands import account, admin, bookings, customers, items, rentals, reports
from shop_cli.output import Format

app = typer.Typer(
    help="Rental desk at the counter. Sign in with `rentdesk login` first.",
    no_args_is_help=True,
)


@app.callback()
def main(
    json_output: bool = typer.Option(False, "--json", help="Print JSON instead of tables."),
) -> None:
    Format.json = json_output


for command in account.app.registered_commands:
    app.registered_commands.append(command)
app.add_typer(items.app, name="items")
app.add_typer(customers.app, name="customers")
app.add_typer(bookings.app, name="book")
app.add_typer(rentals.app, name="rentals")
app.add_typer(reports.app, name="reports")
app.add_typer(admin.app, name="admin")


if __name__ == "__main__":
    app()
