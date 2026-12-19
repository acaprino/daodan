"""Database schema and its migrations, applied in order at connection time."""

from __future__ import annotations

import sqlite3

MIGRATIONS: list[str] = [
    # 1: catalogue, customers, staff
    """
    CREATE TABLE categories (
        id INTEGER PRIMARY KEY,
        code TEXT NOT NULL UNIQUE,
        name TEXT NOT NULL,
        deposit_cents INTEGER NOT NULL DEFAULT 0 CHECK (deposit_cents >= 0),
        hourly_late_cents INTEGER NOT NULL DEFAULT 0 CHECK (hourly_late_cents >= 0),
        daily_late_cap_cents INTEGER NOT NULL DEFAULT 0 CHECK (daily_late_cap_cents >= 0),
        service_every INTEGER NOT NULL DEFAULT 0 CHECK (service_every >= 0),
        rate_multiplier_pct INTEGER NOT NULL DEFAULT 100 CHECK (rate_multiplier_pct > 0),
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );
    CREATE TABLE items (
        id INTEGER PRIMARY KEY,
        serial TEXT NOT NULL UNIQUE,
        name TEXT NOT NULL,
        category_id INTEGER NOT NULL REFERENCES categories(id),
        daily_rate_cents INTEGER NOT NULL CHECK (daily_rate_cents >= 0),
        deposit_cents INTEGER CHECK (deposit_cents IS NULL OR deposit_cents >= 0),
        status TEXT NOT NULL DEFAULT 'available'
            CHECK (status IN ('available', 'out', 'maintenance', 'retired')),
        condition TEXT NOT NULL DEFAULT 'good'
            CHECK (condition IN ('new', 'good', 'worn', 'damaged')),
        rentals_since_service INTEGER NOT NULL DEFAULT 0,
        notes TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );
    CREATE INDEX items_category ON items(category_id);
    CREATE TABLE customers (
        id INTEGER PRIMARY KEY,
        email TEXT UNIQUE,
        full_name TEXT NOT NULL,
        phone TEXT,
        birth_date TEXT,
        id_document TEXT,
        id_verified INTEGER NOT NULL DEFAULT 0,
        tier TEXT NOT NULL DEFAULT 'standard',
        blocked INTEGER NOT NULL DEFAULT 0,
        blocked_reason TEXT NOT NULL DEFAULT '',
        marketing_ok INTEGER NOT NULL DEFAULT 0,
        erased_at TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );
    CREATE TABLE staff (
        id INTEGER PRIMARY KEY,
        username TEXT NOT NULL UNIQUE,
        display_name TEXT NOT NULL,
        role TEXT NOT NULL CHECK (role IN ('clerk', 'manager')),
        password_hash TEXT NOT NULL,
        salt TEXT NOT NULL,
        active INTEGER NOT NULL DEFAULT 1,
        created_at TEXT NOT NULL
    );
    CREATE TABLE api_tokens (
        token_hash TEXT PRIMARY KEY,
        staff_id INTEGER NOT NULL REFERENCES staff(id),
        label TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL,
        expires_at TEXT NOT NULL,
        revoked INTEGER NOT NULL DEFAULT 0
    );
    """,
    # 2: bookings, rentals and money
    """
    CREATE TABLE reservations (
        id INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL REFERENCES customers(id),
        item_id INTEGER NOT NULL REFERENCES items(id),
        start_at TEXT NOT NULL,
        end_at TEXT NOT NULL,
        status TEXT NOT NULL
            CHECK (status IN ('held', 'confirmed', 'picked_up', 'cancelled', 'expired')),
        hold_until TEXT NOT NULL,
        quote_cents INTEGER NOT NULL,
        source TEXT NOT NULL DEFAULT 'desk',
        note TEXT NOT NULL DEFAULT '',
        created_by INTEGER REFERENCES staff(id),
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        CHECK (end_at > start_at)
    );
    CREATE INDEX reservations_item ON reservations(item_id, start_at);
    CREATE TABLE rentals (
        id INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL REFERENCES customers(id),
        item_id INTEGER NOT NULL REFERENCES items(id),
        reservation_id INTEGER REFERENCES reservations(id),
        start_at TEXT NOT NULL,
        due_at TEXT NOT NULL,
        returned_at TEXT,
        status TEXT NOT NULL CHECK (status IN ('open', 'returned', 'void')),
        rate_cents INTEGER NOT NULL,
        quote_cents INTEGER NOT NULL,
        deposit_cents INTEGER NOT NULL DEFAULT 0,
        late_fee_cents INTEGER NOT NULL DEFAULT 0,
        damage_cents INTEGER NOT NULL DEFAULT 0,
        condition_out TEXT NOT NULL DEFAULT 'good',
        condition_in TEXT,
        void_reason TEXT NOT NULL DEFAULT '',
        created_by INTEGER REFERENCES staff(id),
        closed_by INTEGER REFERENCES staff(id),
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );
    CREATE INDEX rentals_item ON rentals(item_id, status);
    CREATE INDEX rentals_customer ON rentals(customer_id, status);
    CREATE INDEX rentals_due ON rentals(status, due_at);
    CREATE TABLE payments (
        id INTEGER PRIMARY KEY,
        rental_id INTEGER REFERENCES rentals(id),
        customer_id INTEGER NOT NULL REFERENCES customers(id),
        kind TEXT NOT NULL CHECK (kind IN ('rental', 'deposit', 'deposit_refund',
            'deposit_applied', 'late_fee', 'damage', 'adjustment')),
        amount_cents INTEGER NOT NULL,
        method TEXT NOT NULL CHECK (method IN ('cash', 'card', 'transfer', 'deposit')),
        reference TEXT NOT NULL DEFAULT '',
        staff_id INTEGER REFERENCES staff(id),
        created_at TEXT NOT NULL
    );
    CREATE INDEX payments_rental ON payments(rental_id);
    CREATE INDEX payments_created ON payments(created_at);
    CREATE TABLE damage_reports (
        id INTEGER PRIMARY KEY,
        rental_id INTEGER NOT NULL REFERENCES rentals(id),
        item_id INTEGER NOT NULL REFERENCES items(id),
        description TEXT NOT NULL,
        cost_cents INTEGER NOT NULL CHECK (cost_cents >= 0),
        created_by INTEGER REFERENCES staff(id),
        created_at TEXT NOT NULL
    );
    """,
    # 3: maintenance, notifications, audit, totals, job bookkeeping
    """
    CREATE TABLE maintenance (
        id INTEGER PRIMARY KEY,
        item_id INTEGER NOT NULL REFERENCES items(id),
        reason TEXT NOT NULL,
        opened_at TEXT NOT NULL,
        closed_at TEXT,
        opened_by INTEGER REFERENCES staff(id),
        closed_by INTEGER REFERENCES staff(id),
        notes TEXT NOT NULL DEFAULT '',
        cost_cents INTEGER NOT NULL DEFAULT 0
    );
    CREATE INDEX maintenance_item ON maintenance(item_id, closed_at);
    CREATE TABLE notifications (
        id INTEGER PRIMARY KEY,
        customer_id INTEGER REFERENCES customers(id),
        kind TEXT NOT NULL,
        dedupe_key TEXT NOT NULL UNIQUE,
        recipient TEXT NOT NULL,
        subject TEXT NOT NULL,
        body TEXT NOT NULL,
        created_at TEXT NOT NULL,
        send_after TEXT NOT NULL,
        sent_at TEXT,
        attempts INTEGER NOT NULL DEFAULT 0,
        last_error TEXT NOT NULL DEFAULT ''
    );
    CREATE INDEX notifications_pending ON notifications(sent_at, send_after);
    CREATE TABLE audit_log (
        id INTEGER PRIMARY KEY,
        at TEXT NOT NULL,
        actor TEXT NOT NULL,
        action TEXT NOT NULL,
        entity TEXT NOT NULL,
        entity_id INTEGER,
        detail TEXT NOT NULL DEFAULT '{}'
    );
    CREATE INDEX audit_entity ON audit_log(entity, entity_id);
    CREATE TABLE daily_totals (
        day TEXT PRIMARY KEY,
        rentals_cents INTEGER NOT NULL,
        late_fees_cents INTEGER NOT NULL,
        damage_cents INTEGER NOT NULL,
        refunds_cents INTEGER NOT NULL,
        checkouts INTEGER NOT NULL,
        returns INTEGER NOT NULL,
        computed_at TEXT NOT NULL
    );
    CREATE TABLE job_runs (
        id INTEGER PRIMARY KEY,
        job TEXT NOT NULL,
        started_at TEXT NOT NULL,
        finished_at TEXT,
        status TEXT NOT NULL DEFAULT 'running',
        processed INTEGER NOT NULL DEFAULT 0,
        message TEXT NOT NULL DEFAULT ''
    );
    """,
    # 4: one run of each job at a time
    """
    CREATE UNIQUE INDEX job_runs_active ON job_runs(job) WHERE status = 'running';
    UPDATE job_runs SET status = 'abandoned', finished_at = started_at
        WHERE status = 'running';
    """,
]


def current_version(conn: sqlite3.Connection) -> int:
    conn.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER NOT NULL)")
    row = conn.execute("SELECT MAX(version) FROM schema_version").fetchone()
    return int(row[0] or 0)


def apply_migrations(conn: sqlite3.Connection) -> int:
    """Bring the database to the latest schema; return the number of steps applied."""
    applied = 0
    version = current_version(conn)
    for number, script in enumerate(MIGRATIONS, start=1):
        if number <= version:
            continue
        conn.executescript(
            f"BEGIN;\n{script}\nINSERT INTO schema_version VALUES ({number});\nCOMMIT;"
        )
        applied += 1
    return applied
