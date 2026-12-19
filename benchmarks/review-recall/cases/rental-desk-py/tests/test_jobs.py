from datetime import date, timedelta

from shop_domain import booking
from shop_domain import rentals as desk_rentals
from shop_jobs import dispatch, expiry, overdue, reminders, totals, upkeep
from shop_jobs.base import run_logged
from shop_jobs.mailer import MemoryMailer
from shop_store import items, jobruns, notifications, reservations
from shop_store import totals as stored_totals


def checkout(desk, people, item, customer, due):
    with desk.db.transaction() as conn:
        return desk_rentals.checkout(
            desk, conn, customer_id=customer.id, item_id=item.id, due_at=due, staff=people.clerk
        ).rental


def test_due_soon_reminder_is_queued_once(desk, jobs, people, catalogue, clock) -> None:
    item = catalogue.item()
    customer = catalogue.customer()
    checkout(desk, people, item, customer, clock.now() + timedelta(hours=20))
    assert reminders.due_soon(jobs) == 1
    assert reminders.due_soon(jobs) == 0
    with desk.db.reading() as conn:
        queued = notifications.recent(conn)
    assert queued[0].kind == "due_soon"
    assert queued[0].recipient == "giulia@example.org"


def test_overdue_notice_for_rentals_late_since_yesterday(
    desk, jobs, people, catalogue, clock
) -> None:
    item = catalogue.item()
    customer = catalogue.customer()
    checkout(desk, people, item, customer, clock.now() + timedelta(hours=6))
    clock.advance(days=2)
    assert overdue.overdue(jobs) == 1
    with desk.db.reading() as conn:
        assert notifications.recent(conn)[0].kind == "overdue"


def test_dispatch_writes_messages_to_the_folder(desk, jobs, people, catalogue, clock) -> None:
    item = catalogue.item()
    customer = catalogue.customer()
    checkout(desk, people, item, customer, clock.now() + timedelta(hours=20))
    reminders.due_soon(jobs)
    assert dispatch.send_pending(jobs) == 1
    files = list(jobs.jobs.mail_dir.glob("*.eml"))
    assert len(files) == 1
    assert "giulia@example.org" in files[0].read_text()
    assert dispatch.send_pending(jobs) == 0


def test_dispatch_with_memory_mailer(desk, jobs, people, catalogue, clock) -> None:
    item = catalogue.item()
    customer = catalogue.customer()
    checkout(desk, people, item, customer, clock.now() + timedelta(hours=20))
    reminders.due_soon(jobs)
    mailer = MemoryMailer()
    assert dispatch.send_pending(jobs, mailer) == 1
    assert mailer.sent[0][1].subject.endswith("is due back soon")


def test_old_held_reservations_expire(desk, jobs, people, catalogue, clock) -> None:
    item = catalogue.item()
    customer = catalogue.customer()
    start = clock.now() + timedelta(days=1)
    with desk.db.transaction() as conn:
        held = booking.book(
            desk,
            conn,
            customer_id=customer.id,
            item_id=item.id,
            start=start,
            end=start + timedelta(days=1),
            staff=people.clerk,
        )
    clock.set(start + timedelta(hours=30))
    assert expiry.expire_holds(jobs) == 1
    with desk.db.reading() as conn:
        assert reservations.get(conn, held.id).status == "expired"
        assert notifications.recent(conn)[0].kind == "hold_ended"


def test_confirmed_reservations_do_not_expire(desk, jobs, people, catalogue, clock) -> None:
    item = catalogue.item()
    customer = catalogue.customer()
    start = clock.now() + timedelta(days=1)
    with desk.db.transaction() as conn:
        held = booking.book(
            desk,
            conn,
            customer_id=customer.id,
            item_id=item.id,
            start=start,
            end=start + timedelta(days=1),
            staff=people.clerk,
        )
        booking.confirm(desk, conn, held.id, people.clerk)
    clock.set(start + timedelta(days=3))
    assert expiry.expire_holds(jobs) == 0


def test_totals_close_finished_days(desk, jobs, people, catalogue, clock) -> None:
    item = catalogue.item(rate=2000)
    customer = catalogue.customer()
    checkout(desk, people, item, customer, clock.now() + timedelta(days=1))
    clock.advance(days=1)
    closed = totals.close_days(jobs)
    assert closed == totals.CATCH_UP_DAYS
    with desk.db.reading() as conn:
        day = stored_totals.get(conn, date(2026, 3, 4))
    assert day is not None
    assert day.rentals_cents == 2000
    assert day.checkouts == 1
    assert totals.close_days(jobs) == 0


def test_service_flagging(desk, jobs, catalogue) -> None:
    catalogue.category("skis", service_every=2)
    item = catalogue.item("SK-001", code="skis")
    with desk.db.transaction() as conn:
        items.bump_usage(conn, item.id, desk.clock.now())
        items.bump_usage(conn, item.id, desk.clock.now())
    assert upkeep.flag_service(jobs) == 1
    with desk.db.reading() as conn:
        assert items.get(conn, item.id).status == "maintenance"


def test_runs_are_recorded(desk, jobs) -> None:
    run_logged("clean", upkeep.clean, jobs)
    with desk.db.reading() as conn:
        runs = jobruns.latest(conn)
    assert [(r.job, r.status) for r in runs] == [("clean", "ok")]


def test_a_job_already_running_is_left_alone(desk, jobs) -> None:
    calls = []

    def nested(ctx) -> int:
        calls.append("inner")
        return 1

    def outer(ctx) -> int:
        calls.append("outer")
        return run_logged("clean", nested, ctx)

    assert run_logged("clean", outer, jobs) == 0
    assert calls == ["outer"]
    assert run_logged("clean", nested, jobs) == 1
