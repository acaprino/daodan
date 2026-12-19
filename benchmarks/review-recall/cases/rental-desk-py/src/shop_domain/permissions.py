"""What each staff role may do at the desk."""

from __future__ import annotations

from shop_domain.errors import NotAllowed

CLERK = frozenset(
    {
        "items.read",
        "items.write",
        "customers.read",
        "customers.write",
        "reservations.read",
        "reservations.write",
        "rentals.read",
        "rentals.checkout",
        "rentals.return",
        "rentals.extend",
        "rentals.bulk",
        "payments.read",
        "payments.write",
        "maintenance.read",
        "maintenance.write",
        "notifications.read",
    }
)
MANAGER = CLERK | frozenset(
    {
        "categories.write",
        "items.retire",
        "items.price",
        "customers.block",
        "customers.erase",
        "rentals.void",
        "payments.adjust",
        "reports.read",
        "staff.read",
        "staff.write",
        "audit.read",
        "notifications.write",
    }
)
ROLES: dict[str, frozenset[str]] = {"clerk": CLERK, "manager": MANAGER}


def allowed(role: str, permission: str) -> bool:
    return permission in ROLES.get(role, frozenset())


def ensure_allowed(role: str, permission: str) -> None:
    if not allowed(role, permission):
        raise NotAllowed(f"the {role} role cannot do {permission}", permission=permission)
