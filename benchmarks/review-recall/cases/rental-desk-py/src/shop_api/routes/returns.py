"""Returns at the counter, with the settlement of the deposit."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends

from shop_api.deps import get_desk, require, transaction
from shop_api.schemas import RentalOut, ReturnIn, ReturnOut
from shop_domain import Desk, deposits
from shop_domain import returns as desk_returns
from shop_store import payments
from shop_store.records import Staff

router = APIRouter(prefix="/rentals", tags=["rentals"])


@router.post("/{rental_id}/return", response_model=ReturnOut)
def return_rental(
    rental_id: int,
    body: ReturnIn,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("rentals.return")),
) -> ReturnOut:
    outcome = desk_returns.return_item(
        desk,
        conn,
        rental_id,
        condition=body.condition,
        damage_cents=body.damage_cents,
        damage_note=body.damage_note,
        staff=member,
    )
    rental = outcome.rental
    held = payments.sum_by_kind(conn, rental_id)["deposit"]
    refund, kept = deposits.settle(held, outcome.charges_cents)
    now = desk.clock.now()
    if refund:
        payments.record(
            conn,
            customer_id=rental.customer_id,
            rental_id=rental_id,
            kind="deposit_refund",
            amount_cents=-refund,
            method=body.refund_method,
            staff_id=member.id,
            now=now,
        )
    if kept:
        payments.record(
            conn,
            customer_id=rental.customer_id,
            rental_id=rental_id,
            kind="deposit_applied",
            amount_cents=-kept,
            method="deposit",
            staff_id=member.id,
            now=now,
        )
        to_late = min(kept, outcome.late_fee_cents)
        if to_late:
            payments.record(
                conn,
                customer_id=rental.customer_id,
                rental_id=rental_id,
                kind="late_fee",
                amount_cents=to_late,
                method="deposit",
                staff_id=member.id,
                now=now,
            )
        if kept - to_late:
            payments.record(
                conn,
                customer_id=rental.customer_id,
                rental_id=rental_id,
                kind="damage",
                amount_cents=kept - to_late,
                method="deposit",
                staff_id=member.id,
                now=now,
            )
    return ReturnOut(
        rental=RentalOut.of(rental),
        late_hours=outcome.late_hours,
        late_fee_cents=outcome.late_fee_cents,
        damage_cents=outcome.damage_cents,
        deposit_kept_cents=kept,
        deposit_refund_cents=refund,
        outstanding_cents=outcome.charges_cents - kept,
        sent_to_service=outcome.sent_to_service,
    )
