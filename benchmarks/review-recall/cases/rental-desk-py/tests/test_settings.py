from pathlib import Path

import pytest

from shop_config import SettingsError, load_settings
from shop_config.settings import read_env_file


def test_defaults_without_environment() -> None:
    settings = load_settings({}, env_file=None)
    assert settings.late_grace_minutes == 60
    assert settings.page_max == 100
    assert settings.tier_discounts["gold"] == 10


def test_environment_overrides(tmp_path: Path) -> None:
    settings = load_settings(
        {
            "RENTDESK_DB_PATH": str(tmp_path / "x.db"),
            "RENTDESK_MAX_RENTAL_DAYS": "21",
            "RENTDESK_TIER_DISCOUNTS": "silver:3, gold:8",
        },
        env_file=None,
    )
    assert settings.db_path == tmp_path / "x.db"
    assert settings.max_rental_days == 21
    assert settings.tier_discounts == {"silver": 3, "gold": 8, "standard": 0}


def test_env_file_is_read_and_environment_wins(tmp_path: Path) -> None:
    env = tmp_path / ".env"
    env.write_text('# desk\nRENTDESK_SHOP_NAME="Noleggio Po"\nRENTDESK_PAGE_MAX=80\n')
    settings = load_settings({"RENTDESK_PAGE_MAX": "90"}, env_file=env)
    assert settings.shop_name == "Noleggio Po"
    assert settings.page_max == 90


@pytest.mark.parametrize(
    "environ",
    [
        {"RENTDESK_PAGE_MAX": "ten"},
        {"RENTDESK_TIMEZONE": "Mars/Olympus"},
        {"RENTDESK_PAGE_DEFAULT": "500"},
        {"RENTDESK_CURRENCY": "EURO"},
    ],
)
def test_bad_values_are_refused(environ: dict[str, str]) -> None:
    with pytest.raises(SettingsError):
        load_settings(environ, env_file=None)


def test_env_file_syntax_error(tmp_path: Path) -> None:
    env = tmp_path / ".env"
    env.write_text("JUST A LINE\n")
    with pytest.raises(SettingsError):
        read_env_file(env)
