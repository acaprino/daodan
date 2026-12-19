"""Builds the FastAPI application around one desk."""

from __future__ import annotations

from fastapi import Depends, FastAPI

from shop_api import errors
from shop_api.deps import require
from shop_api.routes import (
    audit,
    auth,
    bulk,
    categories,
    customers,
    health,
    imports,
    items,
    maintenance,
    notifications,
    payments,
    rentals,
    reports,
    reservations,
    returns,
    staff,
)
from shop_domain import Desk

API_VERSION = "1"


def create_app(desk: Desk) -> FastAPI:
    app = FastAPI(
        title="Rental desk",
        version=API_VERSION,
        description="Catalogue, bookings, check-out and returns of the shop.",
    )
    app.state.desk = desk
    errors.install(app)
    app.include_router(customers.router, dependencies=[Depends(require("customers.read"))])
    for module in (
        health,
        auth,
        categories,
        items,
        reservations,
        rentals,
        returns,
        bulk,
        payments,
        maintenance,
        notifications,
        reports,
        staff,
        audit,
        imports,
    ):
        app.include_router(module.router)
    return app
