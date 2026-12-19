"""Offline checks for locating one synthetic button through a screenshot."""
import asyncio
import base64
import json
import sys
from pathlib import Path

import pytest

from daodan.core import engines

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks/ui-vision"))
import ui_click as click  # noqa: E402


@pytest.mark.parametrize("text", [
    "UNKNOWN", "null", "[0,0,1]", "[false,1]", "[0.5,2]", "[1,-1]", "[600,0]", "[0,320]",
    '{"x": 9, "y": 2}', "click [1,2]", "[1,2] [2,3]", '["1",2]',
])
def test_invalid_point_never_reaches_playwright(text):
    assert click.point_of(text, 600, 320) is None


def test_pixel_edges_are_inclusive_only_at_the_origin():
    assert click.point_of("[0,0]", 600, 320) == [0, 0]
    assert click.point_of("[599,319]", 600, 320) == [599, 319]


@pytest.mark.parametrize("presses,saved,expected", [
    ([], False, "event_error"),
    ([{"trusted": False, "hit": "Save"}], True, "event_error"),
    ([{"trusted": True, "hit": "Save"}] * 2, True, "event_error"),
    ([{"trusted": True, "at": [98, 80], "hit": "Save"}], True, "shifted_click"),
    ([{"trusted": True, "at": [100, 80], "hit": "Edit"}], False, "wrong_button"),
    ([{"trusted": True, "at": [100, 80], "hit": None}], False, "miss"),
    ([{"trusted": True, "at": [100, 80], "hit": "Save"}], False, "no_state_change"),
])
def test_a_coordinate_alone_never_proves_a_press(presses, saved, expected):
    assert click.verdict([100, 80], {"presses": presses, "saved": saved}) == expected


@pytest.mark.parametrize("control,vision,point,status", [
    ("[300,80]", None, None, "unexpected_control_answer"),
    ("UNKNOWN", "[999,80]", None, "invalid_point"),
    ("UNKNOWN", "[300,80]", [300, 80], "point"),
])
def test_only_validated_position_crosses_browser_pipe(monkeypatch, control, vision, point, status):
    import llm_gateway

    png = b"\x89PNG\r\n\x1a\n" + b"synthetic"
    frame = {"width": 600, "height": 320, "png": base64.b64encode(png).decode()}
    asks = []

    class Browser:
        returncode = None

        async def communicate(self, payload):
            assert json.loads(payload) == point
            self.returncode = 0
            return json.dumps({"center": [300, 80], "saved": bool(point),
                               "presses": [{"trusted": True, "at": point, "hit": "Save"}] if point else []}).encode(), None

    async def launch(*args, env, **kwargs):
        assert args[0] == "node" and args[-1] == "--buttons"
        assert set(env) == {"HOME", "PATH", "DAODAN_PLAYWRIGHT", "PLAYWRIGHT_BROWSERS_PATH"}
        browser = Browser()
        browser.stdout = asyncio.StreamReader()
        browser.stdout.feed_data(json.dumps(frame).encode() + b"\n")
        browser.stdout.feed_eof()
        return browser

    def fake_cli(argv, *, env, stdin_text, **kwargs):
        assert env["OPENROUTER_API_KEY"] == "selected" and "JANURA_LLM_API_KEY" not in env
        assert argv[argv.index("--endpoint") + 1] == click.ui_vision.ALTERNATE
        assert "Save" in stdin_text and "300" not in stdin_text and "80" not in stdin_text
        path = Path(json.loads(argv[argv.index("--mcp") + 1])["cwd"]) / "screen.png"
        assert path.read_bytes() == png
        path.unlink()
        asks.append("--vision" in argv)
        return "done", 0, {"schema": "mukade.ask/1", "endpoint": click.ui_vision.ALTERNATE,
                           "ok": True, "tool_rounds": 1, "truncated": False,
                           "tool_calls": [{"name": "ui_screenshot", "server": "daodan", "is_error": False}],
                           "text": vision if asks[-1] else control}, "private"

    monkeypatch.setenv("DAODAN_LIVE_LLM", "1")
    monkeypatch.setenv("JANURA_LLM_API_KEY", "unrelated")
    monkeypatch.setenv("OPENROUTER_API_KEY", "selected")
    monkeypatch.setenv("DAODAN_PLAYWRIGHT", "/opt/pw")
    monkeypatch.setattr(llm_gateway, "ensure_mukade", lambda: "/opt/test/mukade")
    monkeypatch.setattr(llm_gateway, "_verify_mukade_binary", lambda binary: engines.MUKADE_VERSION)
    monkeypatch.setattr(asyncio, "create_subprocess_exec", launch)
    monkeypatch.setattr(engines, "_run_tool_json", fake_cli)
    result = asyncio.run(click.run(click.ui_vision.ALTERNATE))
    assert asks == ([False] if vision is None else [False, True])
    assert result["point"] == point and result["attempts"][-1]["status"] == status
    assert result["status"] == ("pass" if point else "no_click")
    for private in ("private", "selected", "unrelated", "UNKNOWN", frame["png"]):
        assert private not in json.dumps(result)
