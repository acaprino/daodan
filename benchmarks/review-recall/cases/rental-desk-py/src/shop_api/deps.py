"""Request dependencies: the desk, a transaction, the signed-in staff member."""

from __future__ import annotations

import sqlite3
from collections.abc import Callable, Iterator

from fastapi import Depends, Header, HTTPException, Request, status

from shop_domain import Desk
from shop_domain.permissions import allowed
from shop_store import staff as staff_store
from shop_store.db import connect
from shop_store.records import Staff


def get_desk(request: Request) -> Desk:
    desk: Desk = request.app.state.desk
    return desk


def transaction(desk: Desk = Depends(get_desk)) -> Iterator[sqlite3.Connection]:
    """One transaction for the whole request, on a connection of its own.

    The framework may enter and leave a dependency on different worker threads, and
    the lock of the desk's shared connection belongs to the thread that took it.
    """
    conn = connect(desk.db.path)
    try:
        conn.execute("BEGIN")
        try:
            yield conn
        except BaseException:
            conn.execute("ROLLBACK")
            raise
        conn.execute("COMMIT")
    finally:
        conn.close()


def bearer_token(authorization: str | None = Header(default=None)) -> str:
    if not authorization:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "sign in first",
            headers={"WWW-Authenticate": "Bearer"},
        )
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "use a bearer token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return token.strip()


def current_staff(token: str = Depends(bearer_token), desk: Desk = Depends(get_desk)) -> Staff:
    with desk.db.reading() as conn:
        member = staff_store.staff_for_token(conn, token, desk.clock.now())
    if member is None:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "the session has ended; sign in again",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return member


def require(permission: str) -> Callable[..., Staff]:
    """Dependency that lets the request through only with ``permission``."""

    def check(member: Staff = Depends(current_staff)) -> Staff:
        if not allowed(member.role, permission):
            raise HTTPException(status.HTTP_403_FORBIDDEN, f"{permission} is not allowed")
        return member

    check.__name__ = f"require_{permission.replace('.', '_')}"
    return check


def page_limit(desk: Desk, requested: int | None) -> int:
    """The page size actually served: the default when absent, never above the maximum."""
    if requested is None:
        return desk.settings.page_default
    return max(1, min(requested, desk.settings.page_max))
