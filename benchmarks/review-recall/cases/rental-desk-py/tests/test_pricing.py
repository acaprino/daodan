from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from shop_config import Settings
from shop_domain import pricing
from shop_domain.money import format_cents, parse_amount, percent_of

ROME = ZoneInfo("Europe/Rome")


def at(day: int, hour: int, month: int = 3) -> datetime:
    return datetime(2026, month, day, hour, tzinfo=ROME).astimezone(UTC)


def test_started_days_are_billed() -> None:
    assert pricing.billable_days(at(4, 9), at(4, 18), ROME, 10) == 1
    assert pricing.billable_days(at(4, 9), at(5, 9), ROME, 10) == 1
    assert pricing.billable_days(at(4, 9), at(5, 10), ROME, 10) == 2


def test_period_must_be_positive() -> None:
    with pytest.raises(ValueError):
        pricing.billable_days(at(4, 9), at(4, 9), ROME, 10)


def test_tier_and_long_rental_discounts_add_up() -> None:
    settings = Settings()
    quote = pricing.quote(settings, 1000, at(2, 9), at(9, 9), "gold")
    assert quote.days == 7
    assert quote.discount_pct == 20
    assert quote.total_cents == 5600


def test_standard_tier_short_rental_has_no_discount() -> None:
    quote = pricing.quote(Settings(), 1250, at(4, 9), at(6, 9), "standard")
    assert (quote.days, quote.discount_cents, quote.total_cents) == (2, 0, 2500)


def test_price_book_caches_until_invalidated(desk, catalogue) -> None:
    item = catalogue.item(rate=1800)
    with desk.db.reading() as conn:
        assert desk.prices.rate_for(conn, item.id) == 1800
    assert len(desk.prices) == 1
    desk.prices.invalidate(item.id)
    assert len(desk.prices) == 0


@pytest.mark.parametrize(
    ("text", "cents"),
    [("12", 1200), ("12.5", 1250), ("12,50", 1250), ("€ 7.05", 705), ("0.99", 99)],
)
def test_amounts_typed_at_the_counter(text: str, cents: int) -> None:
    assert parse_amount(text) == cents


def test_amount_with_three_decimals_is_refused() -> None:
    with pytest.raises(ValueError):
        parse_amount("1.005")


def test_money_helpers() -> None:
    assert format_cents(123456) == "€1,234.56"
    assert format_cents(-5, "GBP") == "-£0.05"
    assert percent_of(1999, 10) == 200
    assert percent_of(1000, 0) == 0
    assert timedelta(days=1) == pricing.DAY
