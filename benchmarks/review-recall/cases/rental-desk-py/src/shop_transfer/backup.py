"""Copies of the database that can be taken while the desk is open."""

from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

KEEP = 14


def backup(conn: sqlite3.Connection, folder: Path, now: datetime) -> Path:
    """Write a consistent copy of the open database into ``folder``; return its path."""
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"rentdesk-{now:%Y%m%d-%H%M%S}.sqlite3"
    copy = sqlite3.connect(target)
    try:
        conn.backup(copy)
    finally:
        copy.close()
    prune(folder)
    return target


def prune(folder: Path, keep: int = KEEP) -> list[Path]:
    copies = sorted(folder.glob("rentdesk-*.sqlite3"))
    removed = copies[:-keep] if len(copies) > keep else []
    for old in removed:
        old.unlink()
    return removed


def check(path: Path) -> dict[str, object]:
    """Open a copy read-only and report its schema version and integrity."""
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        status = conn.execute("PRAGMA integrity_check").fetchone()[0]
        version = conn.execute("SELECT MAX(version) FROM schema_version").fetchone()[0] or 0
        counts = {
            table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in ("items", "customers", "rentals", "payments")
        }
    finally:
        conn.close()
    return {"integrity": status, "schema_version": version, "rows": counts}
