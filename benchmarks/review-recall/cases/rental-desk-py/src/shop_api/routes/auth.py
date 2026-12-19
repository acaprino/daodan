"""Signing in and out of the desk."""

from __future__ import annotations

from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status

from shop_api.deps import bearer_token, current_staff, get_desk
from shop_api.schemas import LoginIn, LoginOut, StaffOut
from shop_domain import Desk
from shop_store import audit
from shop_store import staff as staff_store
from shop_store.records import Staff

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=LoginOut)
def login(body: LoginIn, desk: Desk = Depends(get_desk)) -> LoginOut:
    now = desk.clock.now()
    ttl = timedelta(hours=desk.settings.token_ttl_hours)
    with desk.db.transaction() as conn:
        member = staff_store.check_password(conn, body.username, body.password)
        if member is None:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "wrong username or password")
        token = staff_store.issue_token(conn, member.id, now, ttl, body.label)
        audit.write(
            conn,
            actor=member.username,
            action="auth.login",
            entity="staff",
            entity_id=member.id,
            now=now,
            label=body.label,
        )
    return LoginOut(token=token, expires_at=now + ttl, username=member.username, role=member.role)


@router.post("/logout", status_code=204, response_model=None)
def logout(token: str = Depends(bearer_token), desk: Desk = Depends(get_desk)) -> None:
    with desk.db.transaction() as conn:
        staff_store.revoke_token(conn, token)


@router.get("/me", response_model=StaffOut)
def me(member: Staff = Depends(current_staff)) -> StaffOut:
    return StaffOut.of(member)
