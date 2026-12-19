"""Rental prices.

A rental is billed per started day. With the weekend offer, a Saturday pickup
returned by the Monday opening hour is billed as one day. Discounts for the
customer's tier and for long rentals add up.
"""

from __future__ import annotations

import math
import sqlite3
import threading
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from shop_config import Settings
from shop_domain.money import percent_of
from shop_store import categories, items

DAY = timedelta(days=1)
SATURDAY = 5


def billable_days(start: datetime, end: datetime, zone: ZoneInfo, weekend_return_hour: int) -> int:
    if end <= start:
        raise ValueError("a rental ends after it starts")
    local_start = start.astimezone(zone)
    if local_start.weekday() == SATURDAY:
        monday = local_start.date() + timedelta(days=2)
        weekend_end = datetime.combine(monday, time(hour=weekend_return_hour), tzinfo=zone)
        if end <= weekend_end:
            return 1
    return max(1, math.ceil((end - start) / DAY))


@dataclass(frozen=True)
class Quote:
    days: int
    daily_rate_cents: int
    base_cents: int
    discount_pct: int
    discount_cents: int
    total_cents: int


def discount_pct(settings: Settings, tier: str, days: int) -> int:
    pct = settings.tier_discounts.get(tier, 0)
    if days >= settings.long_rental_days:
        pct += settings.long_rental_discount_pct
    return min(pct, 50)


def quote(
    settings: Settings, daily_rate_cents: int, start: datetime, end: datetime, tier: str
) -> Quote:
    days = billable_days(start, end, settings.zone, settings.weekend_return_hour)
    base = daily_rate_cents * days
    pct = discount_pct(settings, tier, days)
    discount = percent_of(base, pct)
    return Quote(
        days=days,
        daily_rate_cents=daily_rate_cents,
        base_cents=base,
        discount_pct=pct,
        discount_cents=discount,
        total_cents=base - discount,
    )


class PriceBook:
    """Effective daily rate of each item: its own rate times its category multiplier.

    Quotes are asked for on every keystroke of the booking form, so the rates are
    kept in memory. Whoever changes an item's rate or category calls
    :meth:`invalidate`; whoever changes a category's multiplier calls :meth:`clear`.
    """

    def __init__(self) -> None:
        self._rates: dict[int, int] = {}
        self._lock = threading.Lock()

    def rate_for(self, conn: sqlite3.Connection, item_id: int) -> int:
        with self._lock:
            cached = self._rates.get(item_id)
        if cached is not None:
            return cached
        item = items.get(conn, item_id)
        category = categories.get(conn, item.category_id)
        rate = percent_of(item.daily_rate_cents, category.rate_multiplier_pct)
        with self._lock:
            self._rates[item_id] = rate
        return rate

    def invalidate(self, item_id: int) -> None:
        with self._lock:
            self._rates.pop(item_id, None)

    def clear(self) -> None:
        with self._lock:
            self._rates.clear()

    def __len__(self) -> int:
        with self._lock:
            return len(self._rates)
