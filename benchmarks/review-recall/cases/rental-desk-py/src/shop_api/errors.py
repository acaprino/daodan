"""Translation of desk and store errors into HTTP answers."""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from shop_domain.errors import DomainError, InvalidRequest, NotAllowed, NotEligible, Unavailable
from shop_store.errors import Conflict, NotFound

STATUS: dict[type[Exception], int] = {
    InvalidRequest: 400,
    NotAllowed: 403,
    NotEligible: 409,
    Unavailable: 409,
}


def _body(code: str, message: str, detail: dict[str, object] | None = None) -> dict[str, object]:
    return {"error": code, "message": message, "detail": detail or {}}


def install(app: FastAPI) -> None:
    @app.exception_handler(DomainError)
    async def domain_error(_: Request, exc: DomainError) -> JSONResponse:
        code = STATUS.get(type(exc), 400)
        return JSONResponse(_body(exc.code, exc.message, dict(exc.detail)), status_code=code)

    @app.exception_handler(NotFound)
    async def not_found(_: Request, exc: NotFound) -> JSONResponse:
        return JSONResponse(
            _body("not_found", str(exc), {"entity": exc.entity, "key": str(exc.key)}),
            status_code=404,
        )

    @app.exception_handler(Conflict)
    async def conflict(_: Request, exc: Conflict) -> JSONResponse:
        return JSONResponse(_body("conflict", str(exc)), status_code=409)

    @app.exception_handler(ValueError)
    async def bad_value(_: Request, exc: ValueError) -> JSONResponse:
        return JSONResponse(_body("invalid", str(exc)), status_code=400)
