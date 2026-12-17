"""Private MCP session. No model or project is needed for these checks."""
import asyncio
import json
import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from unittest.mock import AsyncMock, Mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks/ui-vision"))
import agent_probe  # noqa: E402
import ui_agent  # noqa: E402
import ui_guided  # noqa: E402

PARTIAL = {"snapshot_id": "s1", "heading": "Preferences", "buttons": ["Cancel"],
           "confirmed": False, "capture": True, "point": True}
FRAME = {"status": "captured", "view": {**PARTIAL, "snapshot_id": "s2"},
         "width": 640, "height": 340, "image_id": "i1", "png": b"synthetic"}
POINT = {"snapshot_id": "s2", "image_id": "i1", "x": 320, "y": 50}
CLICK = {"snapshot_id": "s1", "ref": "r0"}
PERMISSIONS = {"capture": True, "share_pixels": True, "point": True}


def session(*replies, **options):
    return ui_agent.Session(AsyncMock(side_effect=replies), goal="Save", allowed=("Save", "Cancel", "Duplicate"),
                            **{**PERMISSIONS, **options})


def call(agent, name, **args):
    return asyncio.run(agent.call(name, **args))


def test_partial_reader_preserves_goal_expires_references_and_returns_to_native():
    final = {"snapshot_id": "s3", "heading": "Settings", "buttons": [], "message": "Saved", "confirmed": True}
    agent = session(PARTIAL, FRAME, {"status": "executed", "hit": "Save", "view": final})
    first, png = call(agent, "ui_snapshot")
    assert png is None and first["buttons"] == {"r0": "Cancel"}
    assert first["actions"] == ["ui_click", "ui_screenshot"]
    crop, png = call(agent, "ui_screenshot", snapshot_id="s1")
    assert png == FRAME["png"] and crop["actions"] == ["ui_click", "ui_click_point"]
    last, png = call(agent, "ui_click_point", **POINT)
    assert first["goal"] == crop["goal"] == last["goal"] == "Save"
    assert last["remaining"] == first["remaining"] - 2
    assert last["message"] == "Saved" and last["actions"] == [] and agent.status == "confirmed"
    assert last["previous"] == {"button": "Save", "via": "point", "changed": True}
    assert png is None and "image_id" not in last and "confirmed" not in last
    assert [a.args[0] for a in agent.adapter.await_args_list] == [None, {"snapshot_id": "s1", "capture": True}, POINT]


@pytest.mark.parametrize("changes,reason", [
    ({"snapshot_id": "s1"}, "stale"), ({"image_id": "expired"}, "stale"),
    ({"x": -1}, "denied"), ({"x": 640}, "denied"), ({"y": 340}, "denied"),
    ({"y": False}, "denied"), ({"x": 30.0}, "denied"), ({"selector": "body"}, "denied"),
])
def test_points_bound_to_one_fresh_crop(changes, reason):
    agent = session(PARTIAL, FRAME)
    call(agent, "ui_snapshot")
    call(agent, "ui_screenshot", snapshot_id="s1")
    call(agent, "ui_click_point", **{**POINT, **changes})
    call(agent, "ui_click_point", **POINT)
    assert agent.status == reason and agent.adapter.await_count == 2


@pytest.mark.parametrize("option", ["capture", "share_pixels"])
def test_no_capture_if_either_permission_missing(option):
    agent = session(PARTIAL, **{option: False})
    first, _ = call(agent, "ui_snapshot")
    assert first["actions"] == ["ui_click"]
    call(agent, "ui_screenshot", snapshot_id="s1")
    assert agent.status == "denied" and agent.adapter.await_count == 1


@pytest.mark.parametrize("options,view", [({"point": False}, PARTIAL), ({}, {**PARTIAL, "point": False})])
def test_a_crop_alone_never_authorizes_input(options, view):
    agent = session(view, {**FRAME, "view": {**view, "snapshot_id": "s2"}}, **options)
    call(agent, "ui_snapshot")
    data, png = call(agent, "ui_screenshot", snapshot_id="s1")
    assert png and data["actions"] == ["ui_click"]
    call(agent, "ui_click_point", **POINT)
    assert agent.status == "denied" and agent.adapter.await_count == 2


def test_a_revoked_capture_never_leaves_the_host():
    agent = session(PARTIAL, {**FRAME, "view": {**FRAME["view"], "capture": False}})
    call(agent, "ui_snapshot")
    _, png = call(agent, "ui_screenshot", snapshot_id="s1")
    assert agent.status == "denied" and png is None


def test_no_repeat_point_on_an_unchanged_screen():
    agent = session(PARTIAL, FRAME, {"status": "executed", "hit": "Save",
                                    "view": {**PARTIAL, "snapshot_id": "s3"}})
    call(agent, "ui_snapshot")
    call(agent, "ui_screenshot", snapshot_id="s1")
    next_view, _ = call(agent, "ui_click_point", **POINT)
    assert next_view["actions"] == ["ui_click"] and not next_view["previous"]["changed"]
    call(agent, "ui_screenshot", snapshot_id="s3")
    assert agent.status == "denied" and agent.adapter.await_count == 3


def test_cancellation_during_dispatch_leaves_the_outcome_unknown():
    agent = session(PARTIAL, asyncio.CancelledError())
    call(agent, "ui_snapshot")
    with pytest.raises(asyncio.CancelledError):
        call(agent, "ui_click", **CLICK)
    call(agent, "ui_snapshot")
    assert agent.status == "unknown" and agent.adapter.await_count == 2


@pytest.mark.parametrize("response,reason", [
    (TimeoutError("private"), "unknown"), (EOFError(), "unknown"), (None, "unknown"),
    ({"status": "denied"}, "denied"), ({"status": "stale"}, "stale"),
    ({"status": "executed", "hit": "Save", "view": PARTIAL}, "event_mismatch"),
    ({"status": "executed", "hit": "Cancel", "view": PARTIAL}, "stale"),
])
def test_no_second_attempt_even_as_a_visual_action(response, reason):
    agent = session(PARTIAL, response)
    call(agent, "ui_snapshot")
    call(agent, "ui_click", **CLICK)
    data, png = call(agent, "ui_screenshot", snapshot_id="s1")
    assert png is None and data == {"status": reason, "actions": []}
    assert agent.adapter.await_count == 2


def test_only_one_concurrent_command_consumes_the_view():
    agent = session(PARTIAL, {"status": "executed", "hit": "Cancel", "view": FRAME["view"]})

    async def concurrent():
        await agent.call("ui_snapshot")
        return await asyncio.gather(agent.call("ui_click", **CLICK), agent.call("ui_click", **CLICK))

    (first, _), (second, _) = asyncio.run(concurrent())
    assert first["buttons"] == {} and second["status"] == "stale"
    assert agent.adapter.await_count == 2


def test_repeated_state_hides_prior_choice_and_stops_after_two_unchanged_views():
    initial = {**PARTIAL, "buttons": ["Cancel", "Save", "Hidden", "Duplicate", "Duplicate"]}
    agent = session(initial, {"status": "executed", "hit": "Cancel", "view": {**initial, "snapshot_id": "s2"}},
                    {"status": "executed", "hit": "Save", "view": {**initial, "snapshot_id": "s3"}})
    first, _ = call(agent, "ui_snapshot")
    assert first["buttons"] == {"r0": "Cancel", "r1": "Save"}
    second, _ = call(agent, "ui_click", **CLICK)
    assert second["buttons"] == {"r1": "Save"} and not second["previous"]["changed"]
    call(agent, "ui_click", snapshot_id="s2", ref="r1")
    assert agent.status == "no_progress"


def test_deadline_and_calls_are_both_bounded():
    agent = session(PARTIAL, seconds=0)
    call(agent, "ui_snapshot")
    assert agent.status == "budget" and not agent.adapter.called
    agent = session(PARTIAL, FRAME, turns=2)
    call(agent, "ui_snapshot")
    _, png = call(agent, "ui_screenshot", snapshot_id="s1")
    call(agent, "ui_click_point", **POINT)
    assert agent.status == "budget" and png is None and agent.adapter.await_count == 2


def test_mask_fails_closed(monkeypatch):
    agent = session(PARTIAL)
    monkeypatch.setattr(ui_agent, "mask_prompt", Mock(side_effect=ValueError()))
    result, png = call(agent, "ui_snapshot")
    assert png is None and result == {"status": "mask_unavailable", "actions": []}


def test_done_alone_does_not_confirm_a_goal(monkeypatch):
    async def fake_loop(session, *_):
        await session.call("ui_snapshot")
        return {"schema": "mukade.ask/1", "ok": True, "truncated": False, "text": "DONE", "tool_rounds": 1,
                "tool_calls": [{"name": "ui_snapshot", "server": "daodan", "is_error": False}]}

    @asynccontextmanager
    async def visit(*_):
        yield AsyncMock(side_effect=[PARTIAL, {"confirmed": False}])

    monkeypatch.setattr(agent_probe, "run_loop", fake_loop)
    monkeypatch.setattr(ui_guided, "visit", visit)
    result = asyncio.run(agent_probe.run_case("theme", None, None))
    assert result["protocol_ok"] and result["status"] == "unconfirmed" and not result["passed"]


def test_no_implicit_model_or_fallback(monkeypatch):
    monkeypatch.setenv("DAODAN_LIVE_LLM", "0")
    for choice in ({}, {"engine": "codex"}, {"engine": "remote", "endpoint": "openrouter-sonnet"}):
        monkeypatch.setenv("DAODAN_UI_ENGINE", json.dumps(choice))
        with pytest.raises(SystemExit):
            agent_probe.settings("--configured")


@pytest.mark.parametrize("vision", [True, False])
def test_configured_profile_and_only_its_key_reach_mukade(monkeypatch, tmp_path, vision):
    profile = "janura-fast"
    binary = tmp_path.resolve() / "mukade"
    monkeypatch.setenv("DAODAN_UI_ENGINE", json.dumps({"engine": "remote", "endpoint": profile}))
    monkeypatch.setenv("DAODAN_API_KEY", "synthetic_selected")
    monkeypatch.setenv("OPENROUTER_API_KEY", "synthetic_other")
    monkeypatch.setattr(agent_probe.ui_vision, "local_settings", lambda p: (binary, p))
    cli = Mock(return_value=("done", 0, {"ok": True}, ""))
    monkeypatch.setattr(agent_probe.engines, "_run_tool_json", cli)
    agent_probe.ask(session(share_pixels=vision), "http://127.0.0.1:1234/test", *agent_probe.settings("--configured"))
    argv, = cli.call_args.args
    env = cli.call_args.kwargs["env"]
    assert argv[:3] == [str(binary), "ask", "remote"]
    assert argv[argv.index("--endpoint") + 1] == profile and "--base-url" not in argv
    assert argv[argv.index("--system") + 1] == ui_agent.SYSTEM
    assert "--mcp" in argv and ("--vision" in argv) == vision
    assert env["DAODAN_API_KEY"] == "synthetic_selected" and "OPENROUTER_API_KEY" not in env
    assert "synthetic_" not in str(argv)


def require_browser():
    if not os.environ.get("DAODAN_PLAYWRIGHT"):
        pytest.skip("requires Playwright Core and Chromium")


def test_repaint_after_capture_prevents_point_delivery():
    require_browser()

    async def repaint():
        async with ui_guided.visit("web-partial", "agent.cjs", "repaint") as exchange:
            view = await exchange(None)
            for label in ("Reports", "Weekly"):
                ref = "r" + str(view["buttons"].index(label))
                view = (await exchange({"snapshot_id": view["snapshot_id"], "ref": ref}))["view"]
            assert view["buttons"] == ["Cancel"]
            frame = await exchange({"snapshot_id": view["snapshot_id"], "capture": True})
            assert frame["view"]["snapshot_id"] != view["snapshot_id"]
            reply = await exchange({"snapshot_id": frame["view"]["snapshot_id"], "image_id": frame["image_id"],
                                    "x": 320, "y": 50})
            assert reply == {"status": "stale"}
            evidence = await exchange(False)
            assert not evidence["confirmed"]
            assert [e["label"] for e in evidence["events"]] == ["Reports", "Weekly"]

    asyncio.run(repaint())


@pytest.mark.parametrize("case,route", [
    ("theme", ["ref"]), ("reports", ["ref", "ref", "ref"]),
    ("web-mixed", ["ref", "point", "ref"]), ("web-partial", ["ref", "ref", "point"]),
])
def test_one_mukade_session_against_a_scripted_endpoint(case, route):
    require_browser()
    if not os.environ.get("DAODAN_MUKADE"):
        pytest.skip("requires the pinned Mukade and mukade-chat")
    result = asyncio.run(agent_probe.run_case(case, *agent_probe.settings("--offline")))
    assert result["passed"] and result["profile"] == "scripted"
    assert result["submissions"] == 1 and result["events"] == len(route)
    assert [step["via"] for step in result["steps"]] == route
    assert (result["bytes"] > 0) == ("point" in route)
    assert not any(key in json.dumps(result) for key in ["snapshot_id", "image_id", "base64", "prompt"])
