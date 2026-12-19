from datetime import date, timedelta
from pathlib import Path

from shop_domain import rentals as desk_rentals
from shop_store import customers, items, reservations
from shop_transfer import backup, bookings, catalog_csv, customers_csv, export

CATALOGUE = """serial;name;category;daily_rate;deposit;condition
BK-101;Gravel bike;bikes;18,00;;good
BK-102;Child seat;bikes;4,50;20;new
"""


def test_catalogue_import_adds_and_updates(desk, catalogue) -> None:
    catalogue.category()
    result = catalog_csv.import_text(desk, CATALOGUE, actor="test")
    assert (result.created, result.updated, result.errors) == (2, 0, [])
    with desk.db.reading() as conn:
        seat = items.find_by_serial(conn, "BK-102")
        gravel = items.find_by_serial(conn, "BK-101")
    assert seat is not None and seat.deposit_cents == 2000
    assert gravel is not None and gravel.deposit_cents is None
    again = catalog_csv.import_text(desk, CATALOGUE.replace("18,00", "19,00"), actor="test")
    assert (again.created, again.updated, again.skipped) == (0, 1, 1)


def test_catalogue_dry_run_changes_nothing(desk, catalogue) -> None:
    catalogue.category()
    result = catalog_csv.import_text(desk, CATALOGUE, actor="test", dry_run=True)
    assert result.created == 2
    with desk.db.reading() as conn:
        assert items.find_by_serial(conn, "BK-101") is None


def test_catalogue_row_errors_are_reported(desk, catalogue) -> None:
    catalogue.category()
    text = "serial,name,category,daily_rate\nBK-1,Bike,bikes,10\nX,,bikes,10\nBK-3,Bike,boats,10\n"
    result = catalog_csv.import_text(desk, text, actor="test")
    assert result.created == 1
    assert [e.line for e in result.errors] == [3, 4]


def test_missing_columns(desk) -> None:
    result = catalog_csv.import_text(desk, "serial,name\nA,B\n", actor="test")
    assert result.errors[0].message.startswith("missing columns")


def test_catalogue_round_trip(desk, catalogue) -> None:
    catalogue.item("BK-001", rate=1250)
    with desk.db.reading() as conn:
        text = catalog_csv.export_text(conn)
    assert "BK-001,Item BK-001,bikes,12.50,,good,,available" in text


def test_customers_import(desk) -> None:
    text = (
        "full_name,email,phone,birth_date,marketing\n"
        "Elena Costa,elena@example.org,333 123 4567,12/03/1988,yes\n"
        "Bruno Ferri,bruno@example.org,+41 79 555 1234,,no\n"
    )
    result = customers_csv.import_text(desk, text, actor="test")
    assert result.created == 2, result.errors
    with desk.db.reading() as conn:
        elena = customers.find_by_email(conn, "elena@example.org")
        bruno = customers.find_by_email(conn, "bruno@example.org")
    assert elena is not None and elena.phone == "+393331234567"
    assert elena.birth_date == date(1988, 3, 12) and elena.marketing_ok
    assert bruno is not None and bruno.phone == "+41795551234"


def test_phone_normalisation() -> None:
    assert customers_csv.normalise_phone(None) is None
    assert customers_csv.normalise_phone("0044 20 7946 0000") == "+442079460000"
    assert customers_csv.normalise_phone("(02) 1234-5678") == "+390212345678"


def test_bookings_import(desk, catalogue, clock) -> None:
    catalogue.item("BK-001")
    catalogue.customer()
    text = "email,serial,start,end\ngiulia@example.org,BK-001,10/03/2026 09:00,12/03/2026 18:00\n"
    result = bookings.import_text(desk, text, actor="test")
    assert result.created == 1, result.errors
    with desk.db.reading() as conn:
        page = reservations.search(conn)
    row = page.rows[0]
    assert row["status"] == "confirmed" and row["source"] == "import"


def test_bookings_import_errors(desk, catalogue) -> None:
    catalogue.item("BK-001")
    catalogue.customer()
    text = (
        "email,serial,start,end\n"
        "nobody@example.org,BK-001,2026-03-10 09:00,2026-03-11 09:00\n"
        "giulia@example.org,BK-999,2026-03-10 09:00,2026-03-11 09:00\n"
        "giulia@example.org,BK-001,2026-03-01 09:00,2026-03-02 09:00\n"
    )
    result = bookings.import_text(desk, text, actor="test")
    assert result.created == 0
    assert len(result.errors) == 3


def test_payments_export(desk, people, catalogue, clock) -> None:
    item = catalogue.item(rate=2000)
    customer = catalogue.customer()
    with desk.db.transaction() as conn:
        desk_rentals.checkout(
            desk,
            conn,
            customer_id=customer.id,
            item_id=item.id,
            due_at=clock.now() + timedelta(days=1),
            staff=people.clerk,
        )
    with desk.db.reading() as conn:
        text = export.payments_text(conn, date(2026, 3, 1), date(2026, 3, 31), desk.settings.zone)
    lines = text.strip().splitlines()
    assert lines[0].startswith("id;time;rental")
    assert len(lines) == 3
    assert ";rental;card;20.00;" in lines[1]


def test_backup_and_check(desk, catalogue, tmp_path: Path) -> None:
    catalogue.item()
    with desk.db.reading() as conn:
        target = backup.backup(conn, tmp_path / "backups", desk.clock.now())
    report = backup.check(target)
    assert report["integrity"] == "ok"
    assert report["rows"]["items"] == 1  # type: ignore[index]
