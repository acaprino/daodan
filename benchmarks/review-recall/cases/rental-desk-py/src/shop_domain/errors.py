"""Failures the desk reports to the person at the counter."""

from __future__ import annotations


class DomainError(Exception):
    code = "invalid"

    def __init__(self, message: str, **detail: object) -> None:
        super().__init__(message)
        self.message = message
        self.detail = detail


class InvalidRequest(DomainError):
    code = "invalid"


class NotAllowed(DomainError):
    code = "forbidden"


class NotEligible(DomainError):
    """The customer may not rent right now."""

    code = "not_eligible"


class Unavailable(DomainError):
    """The item cannot be had for the requested period."""

    code = "unavailable"
