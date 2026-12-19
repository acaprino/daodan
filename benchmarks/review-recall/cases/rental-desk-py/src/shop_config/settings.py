"""Settings of the rental desk, read once from the environment.

Every key is optional and starts with ``RENTDESK_``. A ``.env`` file in the working
directory is read first, so a counter PC can keep its configuration next to the
database without touching the shell profile. Values already present in the
environment win over the file.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

PREFIX = "RENTDESK_"


class SettingsError(ValueError):
    """A configuration value cannot be used."""


@dataclass(frozen=True)
class Settings:
    db_path: Path = Path("var/rentdesk.sqlite3")
    timezone: str = "Europe/Rome"
    currency: str = "EUR"
    late_grace_minutes: int = 60
    reservation_hold_hours: int = 24
    max_rental_days: int = 14
    max_open_rentals: int = 3
    min_customer_age: int = 18
    weekend_return_hour: int = 10
    token_ttl_hours: int = 12
    page_default: int = 50
    page_max: int = 100
    mail_dir: Path = Path("var/outbox")
    export_dir: Path = Path("var/exports")
    reminder_lead_hours: int = 24
    shop_name: str = "Rental desk"
    shop_email: str = "desk@example.org"
    long_rental_days: int = 7
    long_rental_discount_pct: int = 10
    tier_discounts: Mapping[str, int] = field(
        default_factory=lambda: {"standard": 0, "silver": 5, "gold": 10}
    )

    @property
    def zone(self) -> ZoneInfo:
        return ZoneInfo(self.timezone)

    def with_overrides(self, **changes: object) -> Settings:
        """Return a copy with some fields replaced; used by tests and the CLI."""
        return replace(self, **changes)  # type: ignore[arg-type]


_INT_FIELDS = (
    "late_grace_minutes",
    "reservation_hold_hours",
    "max_rental_days",
    "max_open_rentals",
    "min_customer_age",
    "weekend_return_hour",
    "token_ttl_hours",
    "page_default",
    "page_max",
    "reminder_lead_hours",
    "long_rental_days",
    "long_rental_discount_pct",
)
_PATH_FIELDS = ("db_path", "mail_dir", "export_dir")
_TEXT_FIELDS = ("timezone", "currency", "shop_name", "shop_email")


def read_env_file(path: Path) -> dict[str, str]:
    """Parse a minimal ``KEY=value`` file; blank lines and ``#`` comments are skipped."""
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        key, sep, value = line.partition("=")
        if not sep:
            raise SettingsError(f"{path}:{number}: expected KEY=value")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        values[key.strip()] = value
    return values


def _parse_int(name: str, raw: str, minimum: int = 0) -> int:
    try:
        value = int(raw)
    except ValueError as exc:
        raise SettingsError(f"{PREFIX}{name.upper()} must be a whole number, got {raw!r}") from exc
    if value < minimum:
        raise SettingsError(f"{PREFIX}{name.upper()} must be at least {minimum}, got {value}")
    return value


def _parse_tiers(raw: str) -> dict[str, int]:
    tiers: dict[str, int] = {}
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        name, sep, pct = part.partition(":")
        if not sep:
            raise SettingsError(f"{PREFIX}TIER_DISCOUNTS: expected tier:percent, got {part!r}")
        tiers[name.strip()] = _parse_int("tier_discounts", pct.strip())
    if "standard" not in tiers:
        tiers["standard"] = 0
    return tiers


def load_settings(
    environ: Mapping[str, str] | None = None, env_file: Path | None = Path(".env")
) -> Settings:
    """Build settings from ``environ`` (default: the process environment) and ``env_file``."""
    merged: dict[str, str] = {}
    if env_file is not None:
        merged.update(read_env_file(env_file))
    merged.update(os.environ if environ is None else environ)

    values: dict[str, object] = {}
    for name in _INT_FIELDS:
        raw = merged.get(PREFIX + name.upper())
        if raw is not None and raw != "":
            values[name] = _parse_int(name, raw)
    for name in _PATH_FIELDS:
        raw = merged.get(PREFIX + name.upper())
        if raw:
            values[name] = Path(raw)
    for name in _TEXT_FIELDS:
        raw = merged.get(PREFIX + name.upper())
        if raw:
            values[name] = raw
    raw_tiers = merged.get(PREFIX + "TIER_DISCOUNTS")
    if raw_tiers:
        values["tier_discounts"] = _parse_tiers(raw_tiers)

    settings = Settings(**values)  # type: ignore[arg-type]
    validate(settings)
    return settings


def validate(settings: Settings) -> None:
    try:
        ZoneInfo(settings.timezone)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise SettingsError(f"unknown time zone {settings.timezone!r}") from exc
    if settings.page_default > settings.page_max:
        raise SettingsError("RENTDESK_PAGE_DEFAULT cannot be larger than RENTDESK_PAGE_MAX")
    if not 0 <= settings.weekend_return_hour <= 23:
        raise SettingsError("RENTDESK_WEEKEND_RETURN_HOUR must be an hour of the day (0-23)")
    if settings.max_rental_days < 1:
        raise SettingsError("RENTDESK_MAX_RENTAL_DAYS must be at least 1")
    if len(settings.currency) != 3 or not settings.currency.isalpha():
        raise SettingsError(
            f"RENTDESK_CURRENCY must be an ISO 4217 code, got {settings.currency!r}"
        )
    for tier, pct in settings.tier_discounts.items():
        if pct > 50:
            raise SettingsError(f"discount for tier {tier!r} is above 50%")
