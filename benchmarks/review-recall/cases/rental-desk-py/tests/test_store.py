from datetime import timedelta

import pytest

from shop_store import Conflict, Database, NotFound, audit, customers, notifications
from shop_store import staff as staff_store
from shop_store.db import parse_ts, ts
from shop_store.schema import MIGRATIONS, apply_migrations, current_version


def test_migrations_run_once(tmp_path) -> None:
    db = Database(tmp_path / "a.sqlite3")
    assert current_version(db.conn) == len(MIGRATIONS)
    assert apply_migrations(db.conn) == 0
    db.close()
    reopened = Database(tmp_path / "a.sqlite3")
    assert current_version(reopened.conn) == len(MIGRATIONS)


def test_timestamps_round_trip(clock) -> None:
    assert parse_ts(ts(clock.now())) == clock.now()
    with pytest.raises(ValueError):
        ts(clock.now().replace(tzinfo=None))


def test_transaction_rolls_back(desk, clock) -> None:
    with pytest.raises(RuntimeError), desk.db.transaction() as conn:
        customers.create(conn, full_name="Temp Person", email="t@example.org", now=clock.now())
        raise RuntimeError
    with desk.db.reading() as conn:
        assert customers.find_by_email(conn, "t@example.org") is None


def test_unique_email(desk, clock) -> None:
    with desk.db.transaction() as conn:
        customers.create(conn, full_name="One", email="same@example.org", now=clock.now())
        with pytest.raises(Conflict):
            customers.create(conn, full_name="Two", email="SAME@example.org", now=clock.now())


def test_tokens_expire_and_revoke(desk, clock) -> None:
    with desk.db.transaction() as conn:
        member = staff_store.create(
            conn,
            username="Ada",
            display_name="Ada",
            role="clerk",
            password="long-enough",
            now=clock.now(),
        )
        token = staff_store.issue_token(conn, member.id, clock.now(), timedelta(hours=1))
        assert staff_store.staff_for_token(conn, token, clock.now()) == member
        assert staff_store.staff_for_token(conn, token, clock.now() + timedelta(hours=2)) is None
        assert staff_store.revoke_token(conn, token)
        assert staff_store.staff_for_token(conn, token, clock.now()) is None
        assert staff_store.check_password(conn, "ada", "long-enough") == member
        assert staff_store.check_password(conn, "ada", "wrong-one") is None


def test_short_password_is_refused(desk, clock) -> None:
    with desk.db.transaction() as conn, pytest.raises(ValueError):
        staff_store.create(
            conn, username="bo", display_name="Bo", role="clerk", password="short", now=clock.now()
        )


def test_outbox_dedupe_and_retry(desk, clock) -> None:
    with desk.db.transaction() as conn:
        first = notifications.enqueue(
            conn,
            kind="x",
            dedupe_key="k1",
            recipient="a@b.c",
            subject="s",
            body="b",
            now=clock.now(),
        )
        assert first is not None
        assert (
            notifications.enqueue(
                conn,
                kind="x",
                dedupe_key="k1",
                recipient="a@b.c",
                subject="s",
                body="b",
                now=clock.now(),
            )
            is None
        )
        for _ in range(notifications.MAX_ATTEMPTS):
            notifications.mark_failed(conn, first, "mailbox full")
        assert [n.id for n in notifications.failed(conn)] == [first]
        assert notifications.pending(conn, clock.now(), 10) == []
        assert notifications.retry(conn, first)
        assert [n.id for n in notifications.pending(conn, clock.now(), 10)] == [first]


def test_audit_detail_is_json(desk, clock) -> None:
    with desk.db.transaction() as conn:
        audit.write(
            conn,
            actor="marta",
            action="item.change",
            entity="item",
            entity_id=3,
            now=clock.now(),
            daily_rate_cents=1200,
        )
        entries = audit.for_entity(conn, "item", 3)
    assert entries[0].detail == {"daily_rate_cents": 1200}


def test_missing_rows(desk) -> None:
    with desk.db.reading() as conn, pytest.raises(NotFound):
        customers.get(conn, 42)
