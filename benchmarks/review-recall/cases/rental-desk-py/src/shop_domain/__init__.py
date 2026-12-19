"""Rules of the rental desk: prices, availability, bookings, rentals and returns."""

from shop_domain.context import Desk
from shop_domain.errors import DomainError, InvalidRequest, NotAllowed, NotEligible, Unavailable

__all__ = ["Desk", "DomainError", "InvalidRequest", "NotAllowed", "NotEligible", "Unavailable"]
