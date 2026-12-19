"""Deposits taken at check-out and settled at return."""

from __future__ import annotations

from shop_store.records import Category, Item


def deposit_for(item: Item, category: Category) -> int:
    """The item's own deposit, or its category's when the item has none set."""
    return category.deposit_cents if item.deposit_cents is None else item.deposit_cents


def settle(held_cents: int, charges_cents: int) -> tuple[int, int]:
    """Split a held deposit against the charges of a return.

    Returns ``(kept, refunded)``: the part of the deposit the shop keeps to cover the
    charges, and the part handed back. Charges above the deposit stay owed.
    """
    if held_cents < 0 or charges_cents < 0:
        raise ValueError("deposits and charges are not negative")
    kept = min(held_cents, charges_cents)
    return kept, held_cents - kept


def outstanding(held_cents: int, charges_cents: int) -> int:
    """What the customer still owes after the deposit has been used."""
    return max(0, charges_cents - held_cents)
