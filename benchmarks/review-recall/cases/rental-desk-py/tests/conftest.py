"""Shared fixtures: a desk on a temporary database, a stopped clock and signed-in staff."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from shop_api import create_app
from shop_cli.api_client import ApiClient
from shop_cli.session import Session
from shop_config import Settings
from shop_domain import Desk
from shop_domain.clock import FixedClock
from shop_jobs.base import JobContext
from shop_jobs.config import JobSettings
from shop_store import categories, customers, items
from shop_store import staff as staff_store
from shop_store.records import Customer, Item, Staff

# A Wednesday, 11:00 in Rome.
START = datetime(2026, 3, 4, 10, 0, tzinfo=UTC)


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(
        db_path=tmp_path / "desk.sqlite3",
        mail_dir=tmp_path / "outbox",
        export_dir=tmp_path / "exports",
    )


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(START)


@pytest.fixture
def desk(settings: Settings, clock: FixedClock) -> Iterator[Desk]:
    opened = Desk.open(settings, clock)
    yield opened
    opened.db.close()


@dataclass
class People:
    manager: Staff
    clerk: Staff
    manager_token: str
    clerk_token: str


@pytest.fixture
def people(desk: Desk) -> People:
    now = desk.clock.now()
    with desk.db.transaction() as conn:
        manager = staff_store.create(
            conn,
            username="marta",
            display_name="Marta",
            role="manager",
            password="manager-pw",
            now=now,
        )
        clerk = staff_store.create(
            conn,
            username="luca",
            display_name="Luca",
            role="clerk",
            password="clerk-pw-1",
            now=now,
        )
        ttl = timedelta(days=30)
        return People(
            manager=manager,
            clerk=clerk,
            manager_token=staff_store.issue_token(conn, manager.id, now, ttl),
            clerk_token=staff_store.issue_token(conn, clerk.id, now, ttl),
        )


@pytest.fixture
def http(desk: Desk) -> TestClient:
    return TestClient(create_app(desk))


def auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


@dataclass
class Catalogue:
    desk: Desk

    def category(self, code: str = "bikes", **fields: Any) -> int:
        with self.desk.db.transaction() as conn:
            found = categories.get_by_code(conn, code)
            if found is not None:
                return found.id
            values = {"deposit_cents": 5000, "hourly_late_cents": 300, "daily_late_cap_cents": 2500}
            values.update(fields)
            return categories.create(
                conn, code=code, name=code.title(), now=self.desk.clock.now(), **values
            ).id

    def item(
        self, serial: str = "BK-001", rate: int = 2000, code: str = "bikes", **fields: Any
    ) -> Item:
        category_id = self.category(code)
        with self.desk.db.transaction() as conn:
            return items.create(
                conn,
                serial=serial,
                name=fields.pop("name", f"Item {serial}"),
                category_id=category_id,
                daily_rate_cents=rate,
                now=self.desk.clock.now(),
                **fields,
            )

    def customer(
        self,
        name: str = "Giulia Rossi",
        email: str | None = "giulia@example.org",
        born: date = date(1990, 5, 1),
        verified: bool = True,
        **fields: Any,
    ) -> Customer:
        with self.desk.db.transaction() as conn:
            created = customers.create(
                conn,
                full_name=name,
                email=email,
                birth_date=born,
                id_document=fields.pop("id_document", "CA1234567"),
                now=self.desk.clock.now(),
                **fields,
            )
            if verified:
                customers.set_verified(conn, created.id, True, self.desk.clock.now())
            return customers.get(conn, created.id)


@pytest.fixture
def catalogue(desk: Desk) -> Catalogue:
    return Catalogue(desk)


@pytest.fixture
def jobs(desk: Desk, settings: Settings) -> JobContext:
    return JobContext(
        desk=desk, jobs=JobSettings(db_path=settings.db_path, mail_dir=settings.mail_dir)
    )


@pytest.fixture
def cli_client(
    http: TestClient, people: People, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[ApiClient]:
    """Point the CLI at the in-process server, signed in as the manager."""
    monkeypatch.setenv("RENTDESK_PROFILE", str(tmp_path / "profile.json"))
    client = ApiClient("http://testserver", people.manager_token, http=http)
    previous = Session.factory
    Session.factory = staticmethod(lambda profile: client)  # type: ignore[assignment]
    Session.reset()
    yield client
    Session.factory = previous
    Session.reset()
