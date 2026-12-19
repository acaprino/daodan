"""``rentdesk-transfer``: imports, exports and backups, run next to the database."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import typer

from shop_config import load_settings
from shop_config.logging_setup import configure
from shop_domain import Desk
from shop_domain.reports import business_day
from shop_transfer import backup, bookings, catalog_csv, customers_csv, export
from shop_transfer.csvutil import ImportResult

app = typer.Typer(help=__doc__, no_args_is_help=True)
ACTOR = "transfer"


def _desk() -> Desk:
    configure()
    return Desk.open(load_settings())


def _report(result: ImportResult, what: str) -> None:
    typer.echo(
        f"{what}: {result.created} added, {result.updated} updated, {result.skipped} skipped, "
        f"{len(result.errors)} errors"
    )
    for error in result.errors:
        typer.echo(f"  line {error.line}: {error.message}", err=True)
    if result.errors:
        raise typer.Exit(code=1)


def _read(path: Path) -> str:
    for encoding in ("utf-8", "cp1252"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    raise typer.BadParameter(f"{path} is neither UTF-8 nor Windows-1252 text")


@app.command("import-catalog")
def import_catalog(
    path: Path = typer.Argument(..., exists=True, dir_okay=False),
    dry_run: bool = typer.Option(False, "--dry-run", help="Check the file and change nothing."),
) -> None:
    """Add or update items from a catalogue spreadsheet."""
    desk = _desk()
    _report(catalog_csv.import_text(desk, _read(path), actor=ACTOR, dry_run=dry_run), "catalogue")


@app.command("import-customers")
def import_customers(path: Path = typer.Argument(..., exists=True, dir_okay=False)) -> None:
    """Add customers from a list."""
    desk = _desk()
    _report(customers_csv.import_text(desk, _read(path), actor=ACTOR), "customers")


@app.command("import-bookings")
def import_bookings(path: Path = typer.Argument(..., exists=True, dir_okay=False)) -> None:
    """Carry bookings over from the old diary."""
    desk = _desk()
    _report(bookings.import_text(desk, _read(path), actor=ACTOR), "bookings")


def _period(first: str | None, last: str | None, desk: Desk) -> tuple[date, date]:
    today = business_day(desk.clock.now(), desk.settings.zone)
    end = date.fromisoformat(last) if last else today
    start = date.fromisoformat(first) if first else end.replace(day=1)
    if end < start:
        raise typer.BadParameter("the period ends before it starts")
    if (end - start) > timedelta(days=366):
        raise typer.BadParameter("export at most one year at a time")
    return start, end


def _write(text: str, out: Path | None, desk: Desk, name: str) -> None:
    target = out or desk.settings.export_dir / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    typer.echo(f"wrote {target}")


@app.command("export-catalog")
def export_catalog(
    out: Path | None = typer.Option(None, "--out", "-o"),
    include_retired: bool = typer.Option(False, "--include-retired"),
) -> None:
    desk = _desk()
    with desk.db.reading() as conn:
        text = catalog_csv.export_text(conn, include_retired=include_retired)
    _write(text, out, desk, "catalog.csv")


@app.command("export-customers")
def export_customers(
    out: Path | None = typer.Option(None, "--out", "-o"),
    marketing_only: bool = typer.Option(False, "--marketing-only"),
) -> None:
    desk = _desk()
    with desk.db.reading() as conn:
        text = customers_csv.export_text(conn, marketing_only=marketing_only)
    _write(text, out, desk, "customers.csv")


@app.command("export-payments")
def export_payments(
    first: str | None = typer.Option(None, help="First day, YYYY-MM-DD (default: 1st of month)"),
    last: str | None = typer.Option(None, help="Last day, YYYY-MM-DD (default: today)"),
    out: Path | None = typer.Option(None, "--out", "-o"),
) -> None:
    desk = _desk()
    start, end = _period(first, last, desk)
    with desk.db.reading() as conn:
        text = export.payments_text(conn, start, end, desk.settings.zone)
    _write(text, out, desk, f"payments-{start}-{end}.csv")


@app.command("export-rentals")
def export_rentals(
    first: str | None = typer.Option(None),
    last: str | None = typer.Option(None),
    out: Path | None = typer.Option(None, "--out", "-o"),
) -> None:
    desk = _desk()
    start, end = _period(first, last, desk)
    with desk.db.reading() as conn:
        text = export.rentals_text(conn, start, end, desk.settings.zone)
    _write(text, out, desk, f"rentals-{start}-{end}.csv")


@app.command("backup")
def make_backup(folder: Path = typer.Option(Path("var/backups"), "--folder")) -> None:
    """Copy the database while it is in use."""
    desk = _desk()
    with desk.db.reading() as conn:
        target = backup.backup(conn, folder, desk.clock.now())
    typer.echo(f"backup written to {target}")


@app.command("check-backup")
def check_backup(path: Path = typer.Argument(..., exists=True, dir_okay=False)) -> None:
    report = backup.check(path)
    for key, value in report.items():
        typer.echo(f"{key}: {value}")
    if report["integrity"] != "ok":
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
