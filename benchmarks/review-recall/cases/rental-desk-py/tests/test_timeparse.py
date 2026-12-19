from datetime import UTC, datetime
from zoneinfo import ZoneInfo

import pytest

from shop_cli.timeparse import parse_when

ROME = ZoneInfo("Europe/Rome")
NOW = datetime(2026, 3, 4, 10, 0, tzinfo=UTC)  # Wednesday, 11:00 in Rome


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("now", datetime(2026, 3, 4, 10, 0, tzinfo=UTC)),
        ("+3h", datetime(2026, 3, 4, 13, 0, tzinfo=UTC)),
        ("+2d", datetime(2026, 3, 6, 10, 0, tzinfo=UTC)),
        ("tomorrow", datetime(2026, 3, 5, 17, 0, tzinfo=UTC)),
        ("tomorrow 09:30", datetime(2026, 3, 5, 8, 30, tzinfo=UTC)),
        ("friday", datetime(2026, 3, 6, 17, 0, tzinfo=UTC)),
        ("wednesday", datetime(2026, 3, 11, 17, 0, tzinfo=UTC)),
        ("2026-04-01 12:00", datetime(2026, 4, 1, 10, 0, tzinfo=UTC)),
        ("01/04/2026", datetime(2026, 4, 1, 16, 0, tzinfo=UTC)),
        ("2026-04-01T12:00:00+00:00", datetime(2026, 4, 1, 12, 0, tzinfo=UTC)),
    ],
)
def test_counter_times(text: str, expected: datetime) -> None:
    assert parse_when(text, ROME, now=NOW) == expected


def test_nonsense_is_refused() -> None:
    with pytest.raises(ValueError):
        parse_when("soonish", ROME, now=NOW)
