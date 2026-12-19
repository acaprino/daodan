"""Uploading the catalogue spreadsheet from the counter."""

from __future__ import annotations

from fastapi import APIRouter, Body, Depends

from shop_api.deps import get_desk, require
from shop_api.schemas import ImportOut, ImportRowError
from shop_domain import Desk
from shop_store.records import Staff
from shop_transfer import catalog_csv

router = APIRouter(prefix="/imports", tags=["imports"])
MAX_BYTES = 2_000_000


@router.post("/catalog", response_model=ImportOut)
def import_catalog(
    text: str = Body(..., media_type="text/csv", max_length=MAX_BYTES),
    dry_run: bool = False,
    desk: Desk = Depends(get_desk),
    member: Staff = Depends(require("items.write")),
) -> ImportOut:
    result = catalog_csv.import_text(desk, text, actor=member.username, dry_run=dry_run)
    return ImportOut(
        created=result.created,
        updated=result.updated,
        skipped=result.skipped,
        errors=[ImportRowError(line=e.line, message=e.message) for e in result.errors],
    )
