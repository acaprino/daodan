"""Reading the spreadsheets the shop keeps, whatever program saved them."""

from __future__ import annotations

import csv
import io
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import UTC, datetime
from zoneinfo import ZoneInfo

BOM = "\ufeff"


@dataclass(frozen=True)
class RowError:
    line: int
    message: str


@dataclass
class ImportResult:
    created: int = 0
    updated: int = 0
    skipped: int = 0
    errors: list[RowError] = field(default_factory=list)

    def fail(self, line: int, message: str) -> None:
        self.errors.append(RowError(line, message))

    @property
    def ok(self) -> bool:
        return not self.errors


class MissingColumns(ValueError):
    def __init__(self, missing: list[str]) -> None:
        super().__init__(f"missing columns: {', '.join(missing)}")
        self.missing = missing


def header_key(name: str) -> str:
    return name.strip().lower().replace(" ", "_").replace("-", "_")


def rows(text: str, required: tuple[str, ...]) -> Iterator[tuple[int, dict[str, str]]]:
    """Yield ``(line number, row)`` with normalised header names and stripped values.

    Comma, semicolon and tab separated files are accepted; Italian spreadsheets
    usually save with semicolons.
    """
    if text.startswith(BOM):
        text = text[1:]
    sample = text[:4096]
    try:
        dialect: type[csv.Dialect] | csv.Dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel
    reader = csv.reader(io.StringIO(text), dialect)
    try:
        header = next(reader)
    except StopIteration:
        return
    keys = [header_key(h) for h in header]
    missing = [name for name in required if name not in keys]
    if missing:
        raise MissingColumns(missing)
    for values in reader:
        if not any(v.strip() for v in values):
            continue
        row = {key: (values[i].strip() if i < len(values) else "") for i, key in enumerate(keys)}
        yield reader.line_num, row


def parse_local_time(text: str, zone: ZoneInfo) -> datetime:
    """Read ``2026-05-02 09:30`` or ``02/05/2026 09:30`` as shop time; keep explicit offsets."""
    value = text.strip()
    for fmt in ("%d/%m/%Y %H:%M", "%d/%m/%Y"):
        try:
            return datetime.strptime(value, fmt).replace(tzinfo=zone).astimezone(UTC)
        except ValueError:
            pass
    try:
        moment = datetime.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"not a date and time: {text!r}") from exc
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=zone)
    return moment.astimezone(UTC)


def write_csv(header: list[str], records: list[list[object]], delimiter: str = ",") -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter=delimiter, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(records)
    return buffer.getvalue()


def money(cents: int) -> str:
    sign = "-" if cents < 0 else ""
    return f"{sign}{abs(cents) // 100}.{abs(cents) % 100:02d}"
