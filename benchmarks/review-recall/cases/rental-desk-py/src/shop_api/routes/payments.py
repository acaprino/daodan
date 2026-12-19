"""Money taken at the counter after check-out, and manager adjustments."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends

from shop_api.deps import get_desk, require, transaction
from shop_api.schemas import AdjustmentIn, PaymentIn, PaymentOut
from shop_domain import Desk, InvalidRequest, accounts
from shop_store import audit, payments, rentals
from shop_store.records import Staff

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("", response_model=PaymentOut, status_code=201)
def take_payment(
    body: PaymentIn,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("payments.write")),
) -> PaymentOut:
    rental = rentals.get(conn, body.rental_id)
    account = accounts.rental_account(conn, rental.id)
    if body.amount_cents > account.balance_cents:
        raise InvalidRequest(
            "the payment is more than what is owed",
            owed_cents=account.balance_cents,
        )
    now = desk.clock.now()
    entry = payments.record(
        conn,
        customer_id=rental.customer_id,
        rental_id=rental.id,
        kind=body.kind,
        amount_cents=body.amount_cents,
        method=body.method,
        reference=body.reference,
        staff_id=member.id,
        now=now,
    )
    audit.write(
        conn,
        actor=member.username,
        action="payment.take",
        entity="rental",
        entity_id=rental.id,
        now=now,
        amount=body.amount_cents,
        kind=body.kind,
    )
    return PaymentOut.of(entry)


@router.post("/adjustments", response_model=PaymentOut, status_code=201)
def adjust(
    body: AdjustmentIn,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("payments.adjust")),
) -> PaymentOut:
    if body.amount_cents == 0:
        raise InvalidRequest("an adjustment of zero changes nothing")
    rental = rentals.get(conn, body.rental_id)
    now = desk.clock.now()
    entry = payments.record(
        conn,
        customer_id=rental.customer_id,
        rental_id=rental.id,
        kind="adjustment",
        amount_cents=body.amount_cents,
        method="cash" if body.amount_cents < 0 else "transfer",
        reference=body.reason,
        staff_id=member.id,
        now=now,
    )
    audit.write(
        conn,
        actor=member.username,
        action="payment.adjust",
        entity="rental",
        entity_id=rental.id,
        now=now,
        amount=body.amount_cents,
        reason=body.reason,
    )
    return PaymentOut.of(entry)


@router.get("/{payment_id}", response_model=PaymentOut)
def get_payment(
    payment_id: int,
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("payments.read")),
) -> PaymentOut:
    return PaymentOut.of(payments.get(conn, payment_id))
