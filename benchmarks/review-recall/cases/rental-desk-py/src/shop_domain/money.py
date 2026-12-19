"""Amounts in cents, parsed from and shown to people."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

SYMBOLS = {"EUR": "€", "GBP": "£", "USD": "$", "CHF": "CHF "}


def percent_of(cents: int, pct: int) -> int:
    """``pct`` percent of ``cents``, rounded half up to a whole cent."""
    value = (Decimal(cents) * Decimal(pct) / Decimal(100)).quantize(
        Decimal(1), rounding=ROUND_HALF_UP
    )
    return int(value)


def parse_amount(text: str) -> int:
    """Read an amount typed at the counter (``12``, ``12.5``, ``12,50``) into cents."""
    cleaned = text.strip().replace(" ", "")
    for symbol in ("€", "£", "$", "EUR", "CHF"):
        cleaned = cleaned.replace(symbol, "")
    if cleaned.count(",") == 1 and "." not in cleaned:
        cleaned = cleaned.replace(",", ".")
    try:
        value = Decimal(cleaned)
    except InvalidOperation as exc:
        raise ValueError(f"not an amount: {text!r}") from exc
    if value.as_tuple().exponent < -2:  # type: ignore[operator]
        raise ValueError(f"more than two decimals in {text!r}")
    return int((value * 100).to_integral_value())


def format_cents(cents: int, currency: str = "EUR") -> str:
    sign = "-" if cents < 0 else ""
    whole, part = divmod(abs(cents), 100)
    symbol = SYMBOLS.get(currency, f"{currency} ")
    return f"{sign}{symbol}{whole:,}.{part:02d}"
