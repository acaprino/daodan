"""What a customer has paid and still owes."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from shop_store import payments, rentals


@dataclass(frozen=True)
class RentalAccount:
    rental_id: int
    charged_cents: int
    paid_cents: int
    deposit_held_cents: int

    @property
    def balance_cents(self) -> int:
        """Positive when the customer owes the shop."""
        return self.charged_cents - self.paid_cents


def rental_account(conn: sqlite3.Connection, rental_id: int) -> RentalAccount:
    rental = rentals.get(conn, rental_id)
    sums = payments.sum_by_kind(conn, rental_id)
    charged = rental.quote_cents + rental.late_fee_cents + rental.damage_cents
    if rental.status == "void":
        charged = 0
    paid = sums["rental"] + sums["adjustment"] + sums["late_fee"] + sums["damage"]
    held = sums["deposit"] + sums["deposit_refund"] + sums["deposit_applied"]
    return RentalAccount(
        rental_id=rental_id, charged_cents=charged, paid_cents=paid, deposit_held_cents=held
    )


def customer_balance(conn: sqlite3.Connection, customer_id: int) -> int:
    total = 0
    rows = conn.execute(
        "SELECT id FROM rentals WHERE customer_id = ? AND status != 'void'", (customer_id,)
    ).fetchall()
    for row in rows:
        total += rental_account(conn, row[0]).balance_cents
    return total
