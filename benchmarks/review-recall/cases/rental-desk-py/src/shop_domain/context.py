"""Everything a desk operation needs besides its own arguments."""

from __future__ import annotations

from dataclasses import dataclass, field

from shop_config import Settings
from shop_domain.clock import Clock, SystemClock
from shop_domain.pricing import PriceBook
from shop_store import Database


@dataclass
class Desk:
    db: Database
    settings: Settings
    clock: Clock = field(default_factory=SystemClock)
    prices: PriceBook = field(default_factory=PriceBook)

    @classmethod
    def open(cls, settings: Settings, clock: Clock | None = None) -> Desk:
        return cls(db=Database(settings.db_path), settings=settings, clock=clock or SystemClock())
