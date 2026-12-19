"""Times typed at the counter: ``now``, ``+3d``, ``tomorrow 18:00``, ``2026-06-01 09:30``."""

from __future__ import annotations

import re
from datetime import UTC, datetime, time, timedelta
from zoneinfo import ZoneInfo

RELATIVE = re.compile(r"^\+(\d+)\s*([hdw])$")
WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
DEFAULT_HOUR = time(18, 0)


def parse_when(text: str, zone: ZoneInfo, now: datetime | None = None) -> datetime:
    """Read a counter time as shop time and return it in UTC."""
    current = (now or datetime.now(UTC)).astimezone(zone).replace(second=0, microsecond=0)
    value = text.strip().lower()
    if value == "now":
        return current.astimezone(UTC)
    match = RELATIVE.match(value)
    if match:
        amount, unit = int(match.group(1)), match.group(2)
        step = {"h": timedelta(hours=1), "d": timedelta(days=1), "w": timedelta(weeks=1)}[unit]
        return (current + amount * step).astimezone(UTC)
    word, _, clock = value.partition(" ")
    at = _clock(clock) if clock else DEFAULT_HOUR
    if word in ("today", "tomorrow"):
        day = current.date() + timedelta(days=1 if word == "tomorrow" else 0)
        return datetime.combine(day, at, tzinfo=zone).astimezone(UTC)
    if word in WEEKDAYS:
        ahead = (WEEKDAYS.index(word) - current.weekday()) % 7 or 7
        day = current.date() + timedelta(days=ahead)
        return datetime.combine(day, at, tzinfo=zone).astimezone(UTC)
    for fmt in ("%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            parsed = datetime.strptime(text.strip(), fmt)
        except ValueError:
            continue
        if "%H" not in fmt:
            parsed = datetime.combine(parsed.date(), DEFAULT_HOUR)
        return parsed.replace(tzinfo=zone).astimezone(UTC)
    try:
        explicit = datetime.fromisoformat(text.strip())
    except ValueError as exc:
        raise ValueError(f"cannot read the time {text!r}") from exc
    if explicit.tzinfo is None:
        explicit = explicit.replace(tzinfo=zone)
    return explicit.astimezone(UTC)


def _clock(text: str) -> time:
    try:
        hours, _, minutes = text.partition(":")
        return time(int(hours), int(minutes or 0))
    except ValueError as exc:
        raise ValueError(f"cannot read the hour {text!r}") from exc
