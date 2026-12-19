"""Several rental changes in one request, for the end-of-day clean-up screen."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends

from shop_api.deps import get_desk, require
from shop_api.schemas import BulkIn, BulkOp, BulkOut, BulkResult
from shop_domain import Desk, DomainError
from shop_domain import rentals as desk_rentals
from shop_store.errors import StoreError
from shop_store.records import Staff

log = logging.getLogger(__name__)
router = APIRouter(prefix="/rentals", tags=["rentals"])


def _apply(desk: Desk, op: BulkOp, member: Staff) -> str:
    with desk.db.transaction() as conn:
        if op.action == "extend":
            if op.due_at is None:
                raise ValueError("an extension needs due_at")
            rental = desk_rentals.extend(desk, conn, op.rental_id, due_at=op.due_at, staff=member)
            return f"due {rental.due_at.isoformat()}"
        desk_rentals.void_rental(desk, conn, op.rental_id, staff=member, reason=op.reason)
        return "voided"


@router.post("/bulk", response_model=BulkOut)
def bulk_change(
    body: BulkIn,
    desk: Desk = Depends(get_desk),
    member: Staff = Depends(require("rentals.bulk")),
) -> BulkOut:
    """Apply each operation in its own transaction and report each outcome."""
    results: list[BulkResult] = []
    for op in body.operations:
        try:
            message = _apply(desk, op, member)
        except (DomainError, StoreError, ValueError) as exc:
            log.info("bulk %s of rental %s refused: %s", op.action, op.rental_id, exc)
            results.append(
                BulkResult(rental_id=op.rental_id, action=op.action, ok=False, message=str(exc))
            )
            if body.stop_on_error:
                break
            continue
        results.append(
            BulkResult(rental_id=op.rental_id, action=op.action, ok=True, message=message)
        )
    succeeded = sum(1 for r in results if r.ok)
    return BulkOut(results=results, succeeded=succeeded, failed=len(results) - succeeded)
