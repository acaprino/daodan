"""Who may rent, and what happens to a customer's data."""

from __future__ import annotations

import re
import sqlite3
from datetime import date, datetime

from shop_config import Settings
from shop_domain.errors import InvalidRequest, NotEligible
from shop_store import audit, customers, rentals
from shop_store.records import Customer, Staff

EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def age_on(born: date, today: date) -> int:
    """Completed years of a person born on ``born``."""
    before_birthday = (today.month, today.day) <= (born.month, born.day)
    return today.year - born.year - int(before_birthday)


def problems(customer: Customer, today: date, settings: Settings) -> list[str]:
    """Reasons the customer cannot take equipment out today; empty when they can."""
    found: list[str] = []
    if customer.erased:
        found.append("the customer record was erased")
        return found
    if customer.blocked:
        reason = f": {customer.blocked_reason}" if customer.blocked_reason else ""
        found.append(f"the customer is blocked{reason}")
    if not customer.id_verified:
        found.append("the identity document has not been checked")
    if customer.birth_date is None:
        found.append("the date of birth is missing")
    elif age_on(customer.birth_date, today) < settings.min_customer_age:
        found.append(f"customers must be at least {settings.min_customer_age}")
    return found


def ensure_can_rent(customer: Customer, today: date, settings: Settings) -> None:
    found = problems(customer, today, settings)
    if found:
        raise NotEligible("; ".join(found), customer_id=customer.id)


def validate_contact(email: str | None, phone: str | None) -> None:
    if email is not None and not EMAIL.match(email.strip()):
        raise InvalidRequest(f"not an e-mail address: {email!r}")
    if phone is not None:
        digits = re.sub(r"[\s().-]", "", phone)
        if not re.fullmatch(r"\+?\d{6,15}", digits):
            raise InvalidRequest(f"not a phone number: {phone!r}")
    if email is None and phone is None:
        raise InvalidRequest("a customer needs an e-mail address or a phone number")


def erase(conn: sqlite3.Connection, customer_id: int, staff: Staff, now: datetime) -> None:
    """Erase a customer's personal data on their request."""
    customer = customers.get(conn, customer_id)
    if customer.erased:
        return
    if rentals.open_for_customer(conn, customer_id):
        raise InvalidRequest("the customer still has equipment out")
    customers.erase(conn, customer_id, now)
    audit.write(
        conn,
        actor=staff.username,
        action="customer.erase",
        entity="customer",
        entity_id=customer_id,
        now=now,
    )
