"""Connection handling and the conventions every table follows.

* Timestamps are stored as ISO-8601 text in UTC, written by :func:`ts` and read by
  :func:`parse_ts`. Because the format is fixed, text comparison in SQL orders them
  correctly, and queries that filter on time take the bound already passed through
  :func:`ts`.
* Calendar dates (birth dates, business days) are stored as ``YYYY-MM-DD``.
* Money is stored in integer cents.
"""

from __future__ import annotations

import sqlite3
import threading
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from shop_store.schema import apply_migrations


def ts(moment: datetime) -> str:
    """Return the stored form of an aware datetime."""
    if moment.tzinfo is None:
        raise ValueError("naive datetimes are not stored; attach a time zone first")
    return moment.astimezone(UTC).isoformat(timespec="seconds")


def parse_ts(text: str) -> datetime:
    moment = datetime.fromisoformat(text)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=UTC)
    return moment.astimezone(UTC)


def parse_ts_or_none(text: str | None) -> datetime | None:
    return None if text is None else parse_ts(text)


def day(value: date) -> str:
    return value.isoformat()


def parse_day(text: str | None) -> date | None:
    return None if not text else date.fromisoformat(text)


@dataclass(frozen=True)
class Page:
    """One slice of a longer result."""

    rows: list[sqlite3.Row]
    total: int
    limit: int
    offset: int


def connect(path: Path | str) -> sqlite3.Connection:
    target = str(path)
    if target != ":memory:":
        Path(target).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(target, check_same_thread=False, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    if target != ":memory:":
        conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn


class Database:
    """Owns one connection and serialises transactions on it.

    The server runs handlers in a thread pool, so the lock keeps two requests from
    interleaving statements of different transactions on the shared connection.
    """

    def __init__(self, path: Path | str) -> None:
        self.path = path
        self.conn = connect(path)
        self._lock = threading.RLock()
        self._depth = 0
        apply_migrations(self.conn)

    def close(self) -> None:
        self.conn.close()

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        with self._lock:
            outer = self._depth == 0
            if outer:
                self.conn.execute("BEGIN IMMEDIATE")
            self._depth += 1
            try:
                yield self.conn
            except BaseException:
                self._depth -= 1
                if outer:
                    self.conn.execute("ROLLBACK")
                raise
            else:
                self._depth -= 1
                if outer:
                    self.conn.execute("COMMIT")

    @contextmanager
    def reading(self) -> Iterator[sqlite3.Connection]:
        with self._lock:
            yield self.conn


def fetch_one(conn: sqlite3.Connection, sql: str, params: Sequence[Any] = ()) -> sqlite3.Row | None:
    row: sqlite3.Row | None = conn.execute(sql, params).fetchone()
    return row


def fetch_all(conn: sqlite3.Connection, sql: str, params: Sequence[Any] = ()) -> list[sqlite3.Row]:
    return list(conn.execute(sql, params).fetchall())


def paged(
    conn: sqlite3.Connection,
    base_sql: str,
    params: Sequence[Any],
    order_by: str,
    limit: int,
    offset: int,
) -> Page:
    """Run ``base_sql`` (a SELECT without ORDER BY) and return one page of it."""
    total = conn.execute(f"SELECT COUNT(*) FROM ({base_sql})", params).fetchone()[0]
    rows = fetch_all(
        conn, f"{base_sql} ORDER BY {order_by} LIMIT ? OFFSET ?", [*params, limit, offset]
    )
    return Page(rows=rows, total=int(total), limit=limit, offset=offset)


def insert(conn: sqlite3.Connection, table: str, values: dict[str, Any]) -> int:
    columns = ", ".join(values)
    marks = ", ".join("?" for _ in values)
    cursor = conn.execute(
        f"INSERT INTO {table} ({columns}) VALUES ({marks})", list(values.values())
    )
    if cursor.lastrowid is None:
        raise RuntimeError(f"insert into {table} returned no row id")
    return cursor.lastrowid


def update(
    conn: sqlite3.Connection, table: str, key: str, key_value: Any, values: dict[str, Any]
) -> int:
    if not values:
        return 0
    assignments = ", ".join(f"{column} = ?" for column in values)
    cursor = conn.execute(
        f"UPDATE {table} SET {assignments} WHERE {key} = ?", [*values.values(), key_value]
    )
    return cursor.rowcount
