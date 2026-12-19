from datetime import UTC, datetime, timedelta

from shop_domain import deposits, fees

DUE = datetime(2026, 3, 4, 17, 0, tzinfo=UTC)
GRACE = timedelta(minutes=60)


def test_on_time_and_within_grace_cost_nothing() -> None:
    assert fees.late_fee(DUE, DUE - timedelta(hours=2), grace=GRACE, hourly_cents=300).cents == 0
    assert fees.late_fee(DUE, DUE + GRACE, grace=GRACE, hourly_cents=300).cents == 0


def test_long_lateness_is_capped_per_day() -> None:
    fee = fees.late_fee(
        DUE, DUE + timedelta(hours=30), grace=GRACE, hourly_cents=300, daily_cap_cents=2500
    )
    assert fee.hours == 30
    assert fee.cents == 2500 + 1800


def test_without_cap_every_hour_counts() -> None:
    fee = fees.late_fee(DUE, DUE + timedelta(hours=26), grace=GRACE, hourly_cents=100)
    assert fee.cents == 2600


def test_is_late() -> None:
    assert not fees.is_late(DUE, DUE + timedelta(minutes=59), GRACE)
    assert fees.is_late(DUE, DUE + timedelta(minutes=61), GRACE)


def test_outstanding_after_deposit() -> None:
    assert deposits.outstanding(5000, 7000) == 2000
    assert deposits.outstanding(5000, 100) == 0
