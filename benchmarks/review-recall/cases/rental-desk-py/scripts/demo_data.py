"""Fill an empty database with a few staff accounts, categories, items and customers."""

from __future__ import annotations

from datetime import date

from shop_config import load_settings
from shop_domain import Desk
from shop_store import categories, customers, items
from shop_store import staff as staff_store

CATEGORIES = [
    ("bikes", "Bicycles", 5000, 300, 2500, 20),
    ("kayaks", "Kayaks and paddles", 10000, 500, 4000, 15),
    ("skis", "Skis and boots", 8000, 400, 3000, 10),
    ("tools", "Garden and DIY tools", 3000, 200, 1500, 0),
]
ITEMS = [
    ("BK-001", "City bike", "bikes", 1500),
    ("BK-002", "City bike", "bikes", 1500),
    ("BK-010", "E-bike", "bikes", 3500),
    ("KY-001", "Sit-on-top kayak", "kayaks", 4000),
    ("SK-001", "All-mountain skis 170", "skis", 2500),
    ("TL-001", "Hedge trimmer", "tools", 1200),
]


def main() -> None:
    desk = Desk.open(load_settings())
    now = desk.clock.now()
    with desk.db.transaction() as conn:
        if staff_store.find(conn, "admin") is None:
            staff_store.create(
                conn,
                username="admin",
                display_name="Shop manager",
                role="manager",
                password="admin-pass",
                now=now,
            )
            staff_store.create(
                conn,
                username="clerk",
                display_name="Counter",
                role="clerk",
                password="clerk-pass",
                now=now,
            )
        for code, name, deposit, hourly, cap, every in CATEGORIES:
            if categories.get_by_code(conn, code) is None:
                categories.create(
                    conn,
                    code=code,
                    name=name,
                    now=now,
                    deposit_cents=deposit,
                    hourly_late_cents=hourly,
                    daily_late_cap_cents=cap,
                    service_every=every,
                )
        for serial, name, code, rate in ITEMS:
            category = categories.get_by_code(conn, code)
            if category is not None and items.find_by_serial(conn, serial) is None:
                items.create(
                    conn,
                    serial=serial,
                    name=name,
                    category_id=category.id,
                    daily_rate_cents=rate,
                    now=now,
                )
        if customers.find_by_email(conn, "giulia.rossi@example.org") is None:
            created = customers.create(
                conn,
                full_name="Giulia Rossi",
                email="giulia.rossi@example.org",
                phone="+393331112233",
                birth_date=date(1991, 4, 2),
                id_document="CA0000001",
                now=now,
            )
            customers.set_verified(conn, created.id, True, now)
    print(f"demo data ready in {desk.settings.db_path}")


if __name__ == "__main__":
    main()
