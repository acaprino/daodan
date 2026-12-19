"""Errors raised by the store modules."""


class StoreError(Exception):
    """Base class of store failures."""


class NotFound(StoreError):
    def __init__(self, entity: str, key: object) -> None:
        super().__init__(f"{entity} {key!r} not found")
        self.entity = entity
        self.key = key


class Conflict(StoreError):
    """A write would break a uniqueness or state rule kept by the database."""
