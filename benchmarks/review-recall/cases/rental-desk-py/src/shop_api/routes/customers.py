"""Customers, their eligibility and their history at the shop."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, Query

from shop_api.deps import get_desk, page_limit, require, transaction
from shop_api.schemas import (
    BlockIn,
    CustomerIn,
    CustomerOut,
    CustomerPage,
    CustomerPatch,
    EligibilityOut,
    NotificationOut,
    PaymentOut,
    RentalOut,
)
from shop_domain import Desk, InvalidRequest, accounts
from shop_domain import customers as rules
from shop_store import audit, customers, notifications, payments, rentals
from shop_store.records import Customer, Rental, Staff

router = APIRouter(prefix="/customers", tags=["customers"])


@router.get("", response_model=CustomerPage)
def search_customers(
    q: str = "",
    blocked: bool | None = None,
    limit: int | None = Query(default=None, ge=1),
    offset: int = Query(default=0, ge=0),
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
) -> CustomerPage:
    page = customers.search(
        conn, text=q, blocked=blocked, limit=page_limit(desk, limit), offset=offset
    )
    return CustomerPage(
        customers=[CustomerOut.of(Customer.from_row(r)) for r in page.rows],
        total=page.total,
        limit=page.limit,
        offset=page.offset,
    )


@router.post("", response_model=CustomerOut, status_code=201)
def register_customer(
    body: CustomerIn,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("customers.write")),
) -> CustomerOut:
    rules.validate_contact(body.email, body.phone)
    now = desk.clock.now()
    customer = customers.create(conn, now=now, **body.model_dump())
    audit.write(
        conn,
        actor=member.username,
        action="customer.create",
        entity="customer",
        entity_id=customer.id,
        now=now,
    )
    return CustomerOut.of(customer)


@router.get("/{customer_id}", response_model=CustomerOut)
def get_customer(customer_id: int, conn: sqlite3.Connection = Depends(transaction)) -> CustomerOut:
    return CustomerOut.of(customers.get(conn, customer_id))


@router.patch("/{customer_id}", response_model=CustomerOut)
def change_customer(
    customer_id: int,
    body: CustomerPatch,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("customers.write")),
) -> CustomerOut:
    fields = body.model_dump(exclude_unset=True)
    current = customers.get(conn, customer_id)
    if "email" in fields or "phone" in fields:
        rules.validate_contact(
            fields.get("email", current.email), fields.get("phone", current.phone)
        )
    now = desk.clock.now()
    customer = customers.change(conn, customer_id, now, **fields)
    audit.write(
        conn,
        actor=member.username,
        action="customer.change",
        entity="customer",
        entity_id=customer_id,
        now=now,
        **fields,
    )
    return CustomerOut.of(customer)


@router.post("/{customer_id}/verify", response_model=CustomerOut)
def verify_identity(
    customer_id: int,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("customers.write")),
) -> CustomerOut:
    current = customers.get(conn, customer_id)
    if not current.id_document:
        raise InvalidRequest("record the identity document before verifying it")
    now = desk.clock.now()
    customers.set_verified(conn, customer_id, True, now)
    audit.write(
        conn,
        actor=member.username,
        action="customer.verify",
        entity="customer",
        entity_id=customer_id,
        now=now,
    )
    return CustomerOut.of(customers.get(conn, customer_id))


@router.post("/{customer_id}/block", response_model=CustomerOut)
def block_customer(
    customer_id: int,
    body: BlockIn,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("customers.block")),
) -> CustomerOut:
    now = desk.clock.now()
    customers.set_blocked(conn, customer_id, body.blocked, body.reason, now)
    audit.write(
        conn,
        actor=member.username,
        action="customer.block" if body.blocked else "customer.unblock",
        entity="customer",
        entity_id=customer_id,
        now=now,
        reason=body.reason,
    )
    return CustomerOut.of(customers.get(conn, customer_id))


@router.delete("/{customer_id}", status_code=204, response_model=None)
def erase_customer(
    customer_id: int,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("customers.erase")),
) -> None:
    rules.erase(conn, customer_id, member, desk.clock.now())


@router.get("/{customer_id}/eligibility", response_model=EligibilityOut)
def eligibility(
    customer_id: int,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
) -> EligibilityOut:
    customer = customers.get(conn, customer_id)
    today = desk.clock.now().astimezone(desk.settings.zone).date()
    found = rules.problems(customer, today, desk.settings)
    open_count = len(rentals.open_for_customer(conn, customer_id))
    if open_count >= desk.settings.max_open_rentals:
        found.append(f"already has {open_count} rentals open")
    return EligibilityOut(
        customer_id=customer_id,
        can_rent=not found,
        problems=found,
        open_rentals=open_count,
        balance_cents=accounts.customer_balance(conn, customer_id),
    )


@router.get("/{customer_id}/rentals", response_model=list[RentalOut])
def customer_rentals(
    customer_id: int,
    status: str | None = None,
    conn: sqlite3.Connection = Depends(transaction),
) -> list[RentalOut]:
    customers.get(conn, customer_id)
    page = rentals.search(conn, customer_id=customer_id, status=status, limit=200)
    return [RentalOut.of(Rental.from_row(r)) for r in page.rows]


@router.get("/{customer_id}/payments", response_model=list[PaymentOut])
def customer_payments(
    customer_id: int, conn: sqlite3.Connection = Depends(transaction)
) -> list[PaymentOut]:
    customers.get(conn, customer_id)
    return [PaymentOut.of(p) for p in payments.for_customer(conn, customer_id)]


@router.get("/{customer_id}/notifications", response_model=list[NotificationOut])
def customer_notifications(
    customer_id: int, conn: sqlite3.Connection = Depends(transaction)
) -> list[NotificationOut]:
    customers.get(conn, customer_id)
    return [NotificationOut.of(n) for n in notifications.recent(conn, customer_id=customer_id)]
