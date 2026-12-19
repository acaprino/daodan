"""Settings of the job runner.

The runner is started by the system scheduler on the counter PC, often with a
smaller environment than the server, so it reads only the keys it needs.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from shop_config.settings import PREFIX, SettingsError, read_env_file


@dataclass(frozen=True)
class JobSettings:
    db_path: Path = Path("var/rentdesk.sqlite3")
    mail_dir: Path = Path("var/outbox")
    reservation_hold_hours: int = 4
    reminder_lead_hours: int = 24
    batch: int = 200
    keep_sent_days: int = 90
    max_send_per_run: int = 500
    run_timeout_minutes: int = 30


def _int(values: Mapping[str, str], key: str, default: int) -> int:
    raw = values.get(PREFIX + key)
    if raw is None or raw == "":
        return default
    try:
        value = int(raw)
    except ValueError as exc:
        raise SettingsError(f"{PREFIX}{key} must be a whole number, got {raw!r}") from exc
    if value < 0:
        raise SettingsError(f"{PREFIX}{key} cannot be negative")
    return value


def load_job_settings(
    environ: Mapping[str, str] | None = None, env_file: Path | None = Path(".env")
) -> JobSettings:
    values: dict[str, str] = {}
    if env_file is not None:
        values.update(read_env_file(env_file))
    values.update(os.environ if environ is None else environ)
    defaults = JobSettings()
    return JobSettings(
        db_path=Path(values.get(PREFIX + "DB_PATH") or defaults.db_path),
        mail_dir=Path(values.get(PREFIX + "MAIL_DIR") or defaults.mail_dir),
        reservation_hold_hours=_int(
            values, "RESERVATION_HOLD_HOURS", defaults.reservation_hold_hours
        ),
        reminder_lead_hours=_int(values, "REMINDER_LEAD_HOURS", defaults.reminder_lead_hours),
        batch=_int(values, "JOB_BATCH", defaults.batch),
        keep_sent_days=_int(values, "KEEP_SENT_DAYS", defaults.keep_sent_days),
        max_send_per_run=_int(values, "MAX_SEND_PER_RUN", defaults.max_send_per_run),
        run_timeout_minutes=_int(values, "RUN_TIMEOUT_MINUTES", defaults.run_timeout_minutes),
    )
