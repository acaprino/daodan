"""Late-return fees.

A return inside the grace period costs nothing. Past it, the customer pays for every
started hour since the due time. A category may cap what one day of lateness costs.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timedelta

HOUR = timedelta(hours=1)


@dataclass(frozen=True)
class LateFee:
    hours: int
    cents: int


def late_fee(
    due_at: datetime,
    returned_at: datetime,
    *,
    grace: timedelta,
    hourly_cents: int,
    daily_cap_cents: int = 0,
) -> LateFee:
    if returned_at <= due_at + grace:
        return LateFee(hours=0, cents=0)
    hours = math.ceil((returned_at - due_at) / HOUR)
    if daily_cap_cents <= 0:
        return LateFee(hours=hours, cents=hours * hourly_cents)
    full_days, rest = divmod(hours, 24)
    cents = full_days * daily_cap_cents + min(rest * hourly_cents, daily_cap_cents)
    return LateFee(hours=hours, cents=cents)


def is_late(due_at: datetime, now: datetime, grace: timedelta) -> bool:
    return now > due_at + grace
