"""How the CLI prints: tables for people, JSON for scripts."""

from __future__ import annotations

import json
from collections.abc import Iterable, Sequence
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

import typer
from rich.console import Console
from rich.table import Table

console = Console()
errors = Console(stderr=True)
SYMBOLS = {"EUR": "€", "GBP": "£", "USD": "$"}


class Format:
    json = False
    zone = ZoneInfo("Europe/Rome")
    currency = "EUR"


def money(cents: int | None) -> str:
    if cents is None:
        return "-"
    sign = "-" if cents < 0 else ""
    whole, part = divmod(abs(cents), 100)
    return f"{sign}{SYMBOLS.get(Format.currency, Format.currency + ' ')}{whole:,}.{part:02d}"


def when(value: str | None) -> str:
    if not value:
        return "-"
    moment = datetime.fromisoformat(value)
    return moment.astimezone(Format.zone).strftime("%a %d/%m %H:%M")


def emit(data: Any) -> bool:
    """Print ``data`` as JSON when asked to; return whether it did."""
    if Format.json:
        typer.echo(json.dumps(data, indent=2, default=str))
        return True
    return False


def table(title: str, columns: Sequence[str], rows: Iterable[Sequence[object]]) -> None:
    grid = Table(title=title, title_justify="left", header_style="bold")
    for column in columns:
        justify = (
            "right" if column.endswith(("€", "price", "deposit", "fee", "total", "#")) else "left"
        )
        grid.add_column(column, justify=justify)  # type: ignore[arg-type]
    count = 0
    for row in rows:
        grid.add_row(*(str(v) for v in row))
        count += 1
    if count:
        console.print(grid)
    else:
        console.print(f"[dim]{title}: nothing to show[/dim]")


def detail(title: str, fields: Sequence[tuple[str, object]]) -> None:
    console.print(f"[bold]{title}[/bold]")
    width = max((len(k) for k, _ in fields), default=0)
    for key, value in fields:
        console.print(f"  {key:<{width}}  {value}")


def ok(message: str) -> None:
    console.print(f"[green]✓[/green] {message}")


def warn(message: str) -> None:
    errors.print(f"[yellow]![/yellow] {message}")


def fail(message: str, code: int = 1) -> None:
    errors.print(f"[red]✗[/red] {message}")
    raise typer.Exit(code=code)
