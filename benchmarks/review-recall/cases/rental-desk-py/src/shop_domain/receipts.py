"""Printable receipts for check-outs and returns."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass, field
from zoneinfo import ZoneInfo

from shop_config import Settings
from shop_domain.money import format_cents
from shop_store import customers, items, payments, rentals

LABELS = {
    "rental": "Rental",
    "deposit": "Deposit taken",
    "deposit_refund": "Deposit returned",
    "deposit_applied": "Deposit used for charges",
    "late_fee": "Late return",
    "damage": "Damage",
    "adjustment": "Adjustment",
}


@dataclass(frozen=True)
class ReceiptLine:
    label: str
    amount_cents: int
    method: str


@dataclass(frozen=True)
class Receipt:
    rental_id: int
    customer_name: str
    item_label: str
    start: str
    due: str
    returned: str | None
    lines: list[ReceiptLine] = field(default_factory=list)

    @property
    def total_cents(self) -> int:
        return sum(line.amount_cents for line in self.lines)


def build(conn: sqlite3.Connection, rental_id: int, zone: ZoneInfo) -> Receipt:
    rental = rentals.get(conn, rental_id)
    customer = customers.get(conn, rental.customer_id)
    item = items.get(conn, rental.item_id)
    lines = [
        ReceiptLine(LABELS.get(p.kind, p.kind), p.amount_cents, p.method)
        for p in payments.for_rental(conn, rental_id)
    ]
    fmt = "%d/%m/%Y %H:%M"
    return Receipt(
        rental_id=rental_id,
        customer_name=customer.full_name,
        item_label=f"{item.name} ({item.serial})",
        start=rental.start_at.astimezone(zone).strftime(fmt),
        due=rental.due_at.astimezone(zone).strftime(fmt),
        returned=None
        if rental.returned_at is None
        else rental.returned_at.astimezone(zone).strftime(fmt),
        lines=lines,
    )


def render(receipt: Receipt, settings: Settings, width: int = 44) -> str:
    out = [settings.shop_name.center(width), "=" * width]
    out.append(f"Rental #{receipt.rental_id}")
    out.append(f"Customer: {receipt.customer_name}")
    out.append(f"Item:     {receipt.item_label}")
    out.append(f"Out:      {receipt.start}")
    out.append(f"Due:      {receipt.due}")
    if receipt.returned:
        out.append(f"Returned: {receipt.returned}")
    out.append("-" * width)
    for line in receipt.lines:
        amount = format_cents(line.amount_cents, settings.currency)
        label = f"{line.label} ({line.method})"
        out.append(f"{label[: width - len(amount) - 1]:<{width - len(amount)}}{amount}")
    out.append("-" * width)
    total = format_cents(receipt.total_cents, settings.currency)
    out.append(f"{'Total':<{width - len(total)}}{total}")
    out.append("")
    out.append(settings.shop_email.center(width))
    return "\n".join(out)
