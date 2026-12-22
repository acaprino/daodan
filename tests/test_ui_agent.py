"""Private MCP session for generic open-ended UI exploration. No model or project is needed here."""
import asyncio
import json
import os
import shutil
import subprocess
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from unittest.mock import AsyncMock, Mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks/ui-vision"))
import agent_probe  # noqa: E402
import ui_agent  # noqa: E402
import ui_guided  # noqa: E402

PARTIAL = {"snapshot_id": "s1", "heading": "Preferences", "buttons": ["Cancel"], "capture": True, "point": True}
FRAME = {"status": "captured", "view": {**PARTIAL, "snapshot_id": "s2"},
         "width": 640, "height": 340, "image_id": "i1", "png": b"synthetic"}
POINT = {"snapshot_id": "s2", "image_id": "i1", "x": 320, "y": 50}
CLICK = {"snapshot_id": "s1", "ref": "r0"}
PERMISSIONS = {"capture": True, "share_pixels": True, "point": True}


def session(*replies, **options):
    return ui_agent.Session(AsyncMock(side_effect=replies), **{**PERMISSIONS, **options})


def call(agent, name, **args):
    return asyncio.run(agent.call(name, **args))


def test_partial_reader_preserves_generic_goal_expires_references_and_exhausts_cleanly():
    final = {"snapshot_id": "s3", "heading": "Settings", "buttons": [], "message": "Saved"}
    agent = session(PARTIAL, FRAME, {"status": "executed", "hit": "Save", "view": final})
    first, png = call(agent, "ui_snapshot")
    assert png is None and first["buttons"] == {"r0": "Cancel"}
    assert first["actions"] == ["ui_click", "ui_screenshot"]
    crop, png = call(agent, "ui_screenshot", snapshot_id="s1")
    assert png == FRAME["png"] and crop["actions"] == ["ui_click", "ui_click_point"]
    last, png = call(agent, "ui_click_point", **POINT)
    assert first["goal"] == crop["goal"] == last["goal"] == ui_agent.GOAL
    assert last["remaining"] == first["remaining"] - 2
    assert last["message"] == "Saved" and last["actions"] == [] and agent.status == "exhausted"
    assert last["previous"] == {"button": "Save", "via": "point", "changed": True}
    assert last["history"] == [last["previous"]]
    assert last["visited"] == ["Preferences", "Settings"]
    assert png is None and "image_id" not in last and "confirmed" not in last
    assert [a.args[0] for a in agent.adapter.await_args_list] == [None, {"snapshot_id": "s1", "capture": True}, POINT]


def test_default_goal_exposes_distinct_roles_without_whitelist_and_prunes_self_links():
    initial = {
        "snapshot_id": "s1",
        "location": "/",
        "heading": "Convert",
        "buttons": [
            {"role": "link", "name": "Convert", "target": "/"},
            {"role": "button", "name": "Convert"},
            {"role": "link", "name": "History", "target": "/history"},
        ],
    }
    agent = session(initial, share_pixels=False)
    first, _ = call(agent, "ui_snapshot")
    assert first["goal"] == ui_agent.GOAL
    assert first["location"] == "/" and first["visited"] == ["/"]
    assert first["buttons"] == {
        "r1": "Convert",
        "r2": {"role": "link", "name": "History", "target": "/history"},
    }


def test_observation_rejects_external_confirmed_oracle():
    agent = session({**PARTIAL, "confirmed": True})
    result, png = call(agent, "ui_snapshot")
    assert png is None and result == {"status": "observation_failed", "actions": []}
    assert agent.status == "observation_failed"


def test_visited_routes_with_no_open_local_controls_are_pruned_across_pages():
    home = {
        "snapshot_id": "s1",
        "location": "/",
        "heading": "Convert",
        "buttons": [
            {"role": "link", "name": "Convert", "target": "/"},
            {"role": "link", "name": "History", "target": "/history"},
            {"role": "link", "name": "Account", "target": "/account"},
        ],
    }
    history_unchecked = {
        "snapshot_id": "s2",
        "location": "/history",
        "heading": "Results",
        "buttons": [
            {"role": "link", "name": "Convert", "target": "/"},
            {"role": "link", "name": "History", "target": "/history"},
            {"role": "link", "name": "Account", "target": "/account"},
            {"role": "checkbox", "name": "Select all", "checked": False},
        ],
    }
    history_checked = {
        **history_unchecked,
        "snapshot_id": "s3",
        "buttons": [
            *history_unchecked["buttons"][:3],
            {"role": "checkbox", "name": "Select all", "checked": True},
        ],
    }
    account = {
        "snapshot_id": "s4",
        "location": "/account",
        "heading": "Account",
        "buttons": [
            {"role": "link", "name": "Convert", "target": "/"},
            {"role": "link", "name": "History", "target": "/history"},
            {"role": "link", "name": "Account", "target": "/account"},
        ],
    }
    agent = session(
        home,
        {"status": "executed", "hit": "History", "view": history_unchecked},
        {"status": "executed", "hit": "Select all", "view": history_checked},
        {"status": "executed", "hit": "Account", "view": account},
        share_pixels=False,
    )
    first, _ = call(agent, "ui_snapshot")
    assert set(first["buttons"]) == {"r1", "r2"}
    second, _ = call(agent, "ui_click", snapshot_id="s1", ref="r1")
    assert set(second["buttons"]) == {"r2", "r3"}
    third, _ = call(agent, "ui_click", snapshot_id="s2", ref="r3")
    assert third["previous"] == {"button": "Select all", "via": "ref", "changed": True}
    assert set(third["buttons"]) == {"r2"}
    fourth, _ = call(agent, "ui_click", snapshot_id="s3", ref="r2")
    assert fourth["buttons"] == {} and fourth["actions"] == []
    assert fourth["visited"] == ["/", "/history", "/account"]
    assert agent.status == "exhausted"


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


def test_a_session_opened_with_no_permission_offers_neither_pixels_nor_points():
    agent = ui_agent.Session(AsyncMock(side_effect=[PARTIAL]))
    first, _ = call(agent, "ui_snapshot")
    assert first["actions"] == ["ui_click"] and set(agent.commands) == {"ui_snapshot", "ui_click"}


def test_two_controls_that_cannot_be_told_apart_are_never_a_target():
    agent = session({**PARTIAL, "buttons": ["Delete", "Save", "Delete"]})
    first, _ = call(agent, "ui_snapshot")
    assert first["buttons"] == {"r1": "Save"}
    call(agent, "ui_click", snapshot_id="s1", ref="r0")
    assert agent.status == "denied" and agent.adapter.await_count == 1


def test_a_revoked_capture_never_leaves_the_host():
    agent = session(PARTIAL, {**FRAME, "view": {**FRAME["view"], "capture": False}})
    call(agent, "ui_snapshot")
    _, png = call(agent, "ui_screenshot", snapshot_id="s1")
    assert agent.status == "denied" and png is None
    assert agent.image_bytes == 0


@pytest.mark.parametrize("change", [
    {"heading": "Another screen"}, {"structure": "dialog"}, {"point": False},
    {"buttons": [{"name": "Cancel", "group": "other"}]},
    {"buttons": [{"name": "Cancel", "idempotent": True}]},
])
def test_capture_of_a_different_screen_is_not_forwarded(change):
    agent = session(PARTIAL, {**FRAME, "view": {**FRAME["view"], **change}})
    call(agent, "ui_snapshot")
    _, png = call(agent, "ui_screenshot", snapshot_id="s1")
    assert agent.status == "stale" and png is None and agent.image_bytes == 0


def test_no_repeat_point_on_an_unchanged_screen():
    agent = session(PARTIAL, FRAME, {"status": "executed", "hit": "Save",
                                    "view": {**PARTIAL, "snapshot_id": "s3"}})
    call(agent, "ui_snapshot")
    call(agent, "ui_screenshot", snapshot_id="s1")
    next_view, _ = call(agent, "ui_click_point", **POINT)
    assert next_view["actions"] == ["ui_click"] and not next_view["previous"]["changed"]
    call(agent, "ui_screenshot", snapshot_id="s3")
    assert agent.status == "denied" and agent.adapter.await_count == 3


def test_a_stop_between_two_gestures_sends_nothing_more():
    agent = session(PARTIAL)
    call(agent, "ui_snapshot")
    agent.cancel()
    result, _ = call(agent, "ui_click", **CLICK)
    assert result == {"status": "cancelled", "actions": []} and agent.adapter.await_count == 1


def test_cancellation_during_dispatch_leaves_the_outcome_unknown():
    agent = session(PARTIAL, asyncio.CancelledError())
    call(agent, "ui_snapshot")
    with pytest.raises(asyncio.CancelledError):
        call(agent, "ui_click", **CLICK)
    call(agent, "ui_snapshot")
    assert agent.status == "unknown" and agent.adapter.await_count == 2


def test_late_click_confirmation_cannot_reopen_a_cancelled_session():
    async def dispatch():
        started = asyncio.Event()
        finish = asyncio.Event()

        async def adapter(command):
            if command is None:
                return PARTIAL
            started.set()
            await finish.wait()
            return {"status": "executed", "hit": "Cancel", "view": {**FRAME["view"], "buttons": []}}

        agent = ui_agent.Session(adapter)
        await agent.call("ui_snapshot")
        task = asyncio.create_task(agent.call("ui_click", **CLICK))
        await asyncio.wait_for(started.wait(), 2)
        agent.cancel()
        finish.set()
        result, _ = await task
        assert result["status"] == agent.status == "unknown" and not agent.steps

    asyncio.run(dispatch())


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
    agent = session(PARTIAL, {"status": "executed", "hit": "Cancel", "view": {**FRAME["view"], "buttons": []}})

    async def concurrent():
        await agent.call("ui_snapshot")
        return await asyncio.gather(agent.call("ui_click", **CLICK), agent.call("ui_click", **CLICK))

    (first, _), (second, _) = asyncio.run(concurrent())
    assert first["buttons"] == {} and second["status"] == "stale"
    assert agent.adapter.await_count == 2


def test_repeated_state_hides_prior_choice_and_stops_after_two_unchanged_views():
    self_link = {"role": "link", "name": "Preferences", "target": "/prefs"}
    initial = {**PARTIAL, "location": "/prefs", "buttons": ["Cancel", "Save", self_link, "Duplicate", "Duplicate"]}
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
    next_screen = {"snapshot_id": "s2", "heading": "Advanced", "buttons": ["More"]}
    productive = session(PARTIAL, {"status": "executed", "hit": "Cancel", "view": next_screen},
                         turns=2, share_pixels=False)
    call(productive, "ui_snapshot")
    final_view, _ = call(productive, "ui_click", **CLICK)
    # Controls were still offered: the budget ended the session, nothing exhausted it.
    assert productive.status == "budget" and productive.spent
    assert final_view["actions"] == [] and final_view["remaining"] == 0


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
    monkeypatch.setenv("DAODAN_UI_ENGINE", '{"engine":"remote","endpoint":"a","endpoint":"janura-fast"}')
    with pytest.raises(SystemExit, match="Invalid DAODAN_UI_ENGINE"):
        agent_probe.settings("--configured")


@pytest.mark.parametrize("vision", [True, False])
def test_configured_profile_and_only_its_key_reach_mukade(monkeypatch, tmp_path, vision):
    profile = "janura-fast"
    binary = tmp_path.resolve() / "mukade"
    monkeypatch.setenv("DAODAN_UI_ENGINE", json.dumps({"engine": "remote", "endpoint": profile}))
    monkeypatch.setenv("JANURA_LLM_API_KEY", "synthetic_selected")
    monkeypatch.setenv("OPENROUTER_API_KEY", "synthetic_other")
    monkeypatch.setattr(agent_probe.ui_vision, "local_settings", lambda p: (binary, p))
    system: list[str] = []
    cli = Mock(side_effect=lambda argv, **_: system.append(
        Path(argv[argv.index("--system-file") + 1]).read_text(encoding="utf-8")) or ("done", 0, {"ok": True}, ""))
    monkeypatch.setattr(agent_probe.engines, "_run_tool_json", cli)
    agent_probe.ask(session(share_pixels=vision), "http://127.0.0.1:1234/test", *agent_probe.settings("--configured"))
    argv, = cli.call_args.args
    env = cli.call_args.kwargs["env"]
    assert argv[:3] == [str(binary), "ask", "remote"]
    assert argv[argv.index("--endpoint") + 1] == profile and "--base-url" not in argv
    assert system == [ui_agent.SYSTEM] and "--system" not in argv
    assert cli.call_args.kwargs["stdin_text"] == ui_agent.GOAL
    assert "--mcp" in argv and ("--vision" in argv) == vision
    assert env["JANURA_LLM_API_KEY"] == "synthetic_selected" and "OPENROUTER_API_KEY" not in env
    assert "synthetic_" not in str(argv)


def require_browser():
    if not os.environ.get("DAODAN_PLAYWRIGHT"):
        pytest.skip("requires Playwright Core and Chromium")


@pytest.mark.parametrize("change", ["repaint", "replace"])
def test_changed_canvas_after_capture_prevents_point_delivery(change):
    require_browser()

    async def change_canvas():
        async with ui_guided.visit("web-partial", "agent.cjs", change) as exchange:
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

    asyncio.run(change_canvas())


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


def test_mcp_keeps_the_original_argument_set_and_blocks_an_extra_field():
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    from agent_mcp import serve

    agent = session(PARTIAL, share_pixels=False)

    async def invoke():
        async with serve(agent, scripted=False) as url:
            async with streamable_http_client(url + "/mcp") as streams, ClientSession(*streams) as client:
                await client.initialize()
                tools = (await client.list_tools()).tools
                assert {t.name for t in tools} == {"ui_snapshot", "ui_click"}
                assert all(t.input_schema["additionalProperties"] is False for t in tools)
                await client.call_tool("ui_snapshot", {})
                result = await client.call_tool("ui_click", {**CLICK, "selector": "body"})
                assert json.loads(result.content[0].text)["status"] == "denied"

    asyncio.run(invoke())
    agent.adapter.assert_awaited_once_with(None)


@pytest.mark.parametrize("failure,expected", [
    ("lost_trace", "engine_failed"), ("truncated", "protocol_error"), ("batch", "protocol_error"),
    ("stop", "stopped"), ("missing_events", "evidence_mismatch"), ("untrusted", "evidence_mismatch"),
    ("wrong_count", "evidence_mismatch"), ("lost_evidence", "evidence_missing"), ("prose", "protocol_error"),
])
def test_final_status_requires_browser_and_mukade_agreement(monkeypatch, failure, expected):
    view = {**PARTIAL, "buttons": ["Dark"]}
    after = {**view, "snapshot_id": "s2", "buttons": [], "message": "Dark mode enabled"}
    evidence = {"submissions": 1, "scripted": 1, "confirmed": True, "visits": {"opened": 2, "closed": 2},
                "events": [{"label": "Dark", "trusted": True}]}
    if failure == "untrusted":
        evidence["events"][0]["trusted"] = 1  # Python normally accepts 1 == True.
    if failure == "missing_events":
        evidence["events"] = None
    if failure == "wrong_count":
        evidence["submissions"] = True

    @asynccontextmanager
    async def visit(*_):
        yield AsyncMock(side_effect=[view, {"status": "executed", "hit": "Dark", "view": after},
                                     EOFError() if failure == "lost_evidence" else evidence])

    async def fake_loop(session, *_):
        await session.call("ui_snapshot")
        await session.call("ui_click", **CLICK)
        assert session.status == "exhausted"
        if failure == "lost_trace":
            return {}
        answer = {"stop": "STOP", "prose": "DONE private reply"}.get(failure, "DONE")
        return {"schema": "mukade.ask/1", "ok": True, "truncated": failure == "truncated",
                "text": answer, "tool_rounds": 1 if failure == "batch" else 2,
                "tool_calls": [{"name": t, "server": "daodan", "is_error": False} for t in session.calls]}

    monkeypatch.setattr(ui_guided, "visit", visit)
    monkeypatch.setattr(agent_probe, "run_loop", fake_loop)
    result = asyncio.run(agent_probe.run_case("theme", None, None))
    assert result["status"] == expected and not result["passed"]
    if failure == "prose":
        assert result["protocol_error"] == "final_text" and "private reply" not in json.dumps(result)


def test_bad_initial_observation_never_starts_mukade(monkeypatch):
    @asynccontextmanager
    async def visit(*_):
        yield AsyncMock(return_value={**PARTIAL, "confirmed": 1})

    loop = AsyncMock()
    monkeypatch.setattr(ui_guided, "visit", visit)
    monkeypatch.setattr(agent_probe, "run_loop", loop)
    result = asyncio.run(agent_probe.run_case("theme", None, None))
    loop.assert_not_awaited()
    assert result["status"] == "observation_failed" and not result["passed"]


def test_late_browser_reply_cannot_be_read_as_closure_evidence(monkeypatch):
    proc = Mock()
    proc.stdin.drain = AsyncMock()
    proc.stdout.readline = AsyncMock(side_effect=[TimeoutError(), b'{"confirmed":true}\n'])

    @asynccontextmanager
    async def browser(*args, **kwargs):
        yield proc

    async def run():
        async with ui_guided.visit("theme") as exchange:
            with pytest.raises(TimeoutError):
                await exchange(CLICK)
            with pytest.raises(EOFError):
                await exchange(CLICK)
            assert await exchange(False) == {}

    monkeypatch.setattr(ui_guided.ui_click, "browser", browser)
    asyncio.run(run())
    proc.stdin.write.assert_called_once()
    proc.stdout.readline.assert_awaited_once()


def test_cancelling_the_loop_stops_the_cli_worker(monkeypatch):
    from threading import Event

    started, stopped = Event(), Event()

    def ask(session, url, profile, binary, cancelled):
        started.set()
        for _ in range(100):
            if cancelled():
                stopped.set()
                return {}
            stopped.wait(.02)
        raise AssertionError("CLI was left running")

    async def cancel():
        task = asyncio.create_task(agent_probe.run_loop(session(), None, None))
        assert await asyncio.to_thread(started.wait, 5)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert stopped.is_set()

    monkeypatch.setattr(agent_probe, "ask", ask)
    asyncio.run(cancel())


def require_window(case):
    if not all(shutil.which(name) for name in ("node", "xvfb-run", "dbus-run-session")):
        pytest.skip("requires a private Xvfb and D-Bus session")
    if case in ("tk-visual", "tk-partial", "tk-mixed") and not os.environ.get("MIDSCENE_NODE_MODULES"):
        pytest.skip("requires the local ComputerDevice and sharp")


@pytest.mark.parametrize("case,route", [
    ("tk-window", ["tk"]), ("gtk-theme", ["atspi"]), ("tk-mixed", ["tk", "visual", "tk"]),
    ("tk-partial", ["tk", "tk", "visual"]), ("tk-visual", ["visual"]),
])
def test_one_mukade_session_against_a_private_window(case, route, monkeypatch):
    require_window(case)
    if not os.environ.get("DAODAN_MUKADE"):
        pytest.skip("requires the pinned Mukade and mukade-chat")
    monkeypatch.delenv("DAODAN_PLAYWRIGHT", raising=False)
    if "visual" not in route:
        monkeypatch.delenv("MIDSCENE_NODE_MODULES", raising=False)
    result = asyncio.run(agent_probe.run_case(case, *agent_probe.settings("--offline")))
    assert result["passed"] and result["profile"] == "scripted"
    assert result["readers"] == route and result["events"] == len(route)
    assert [s["via"] for s in result["steps"]] == ["point" if r == "visual" else "ref" for r in route]
    assert result["tools"].count("ui_screenshot") == route.count("visual")
    assert (result["bytes"] > 0) == ("visual" in route)
    assert not any(key in json.dumps(result) for key in ["submissions", "snapshot_id", "image_id", "base64", "prompt"])


@pytest.mark.parametrize("case,fault,status", [
    ("tk-window", "replace", "stale"), ("tk-visual", "repaint", "stale"), ("tk-visual", "miss", "denied"),
    ("tk-window", "capture", "denied"), ("tk-visual", "old", "stale"), ("tk-visual", "focus", "blocked"),
])
def test_window_refuses_before_dispatch_and_consumes_the_view(case, fault, status):
    import agent_adapters

    require_window(case)

    async def probe():
        async with agent_adapters.window(case, fault) as exchange:
            view = await exchange(None)
            command = {"snapshot_id": view["snapshot_id"], "ref": "r1"}
            if fault == "capture":
                command = {"snapshot_id": view["snapshot_id"], "capture": True}
            elif case == "tk-visual":
                crop = await exchange({"snapshot_id": view["snapshot_id"], "capture": True})
                command = {"snapshot_id": crop["view"]["snapshot_id"],
                           "image_id": "expired" if fault == "old" else crop["image_id"],
                           "x": 480, "y": 2 if fault == "miss" else 290}
            assert await exchange(command) == {"status": status}
            assert await exchange(command) == {"status": "stale"}
            evidence = await exchange(False)
            assert evidence == {"readers": [], "events": [], "confirmed": False, "closed": True}

    asyncio.run(probe())


@pytest.mark.parametrize("bad", [
    {"closed": 1}, {"confirmed": 1}, {"readers": ["atspi"]}, {"events": [{"label": "Light"}]},
    {"events": [{"label": "Dark"}] * 2}, {"events": []},
])
def test_window_requires_the_expected_reader_and_one_callback_after_closure(bad):
    import agent_adapters

    proof = {"closed": True, "confirmed": True, "readers": ["tk"], "events": [{"label": "Dark"}]}
    assert agent_adapters.matches("tk-window", proof, ["Dark"])
    assert not agent_adapters.matches("tk-window", {**proof, **bad}, ["Dark"])


def test_offline_endpoint_stops_on_a_confirmed_choice_but_continues_to_new_controls():
    import scripted

    before = {"snapshot_id": "s1", "heading": "Options", "buttons": {"r0": "A", "r1": "B"},
              "actions": ["ui_click"]}
    after = {**before, "snapshot_id": "s2", "heading": "Selected A", "previous": {"changed": True}}

    def choose(view):
        return scripted.choose([{"role": "tool", "content": json.dumps(v)} for v in (before, view)])

    assert choose(after) == ("DONE", {})
    assert choose({**after, "buttons": {"r0": "Next"}}) == ("ui_click", {"snapshot_id": "s2", "ref": "r0"})


def test_evaluator_accepts_any_non_repeating_feature_branch():
    import agent_adapters

    for choice in ("Light", "Dark"):
        proof = {"closed": True, "confirmed": True, "readers": ["tk"], "events": [{"label": choice}]}
        assert agent_adapters.evaluate("tk-window", proof, [{"button": choice, "via": "ref"}])[0]
    flow_proof = {
        "closed": True,
        "confirmed": True,
        "readers": ["tk", "visual", "tk"],
        "events": [{"label": "Offers"}, {"label": "Daily"}, {"label": "Save"}],
    }
    flow_steps = [
        {"button": "Offers", "via": "ref"},
        {"button": "Daily", "via": "point"},
        {"button": "Save", "via": "ref"},
    ]
    assert agent_adapters.evaluate("tk-mixed", flow_proof, flow_steps)[0]


def test_desktop_child_never_inherits_a_display_or_provider_credentials(monkeypatch):
    import agent_adapters

    for key in ("JANURA_LLM_API_KEY", "OPENROUTER_API_KEY", "DISPLAY", "XAUTHORITY", "DBUS_SESSION_BUS_ADDRESS"):
        monkeypatch.setenv(key, "private-value")
    proc = Mock(returncode=0, wait=AsyncMock())
    create = AsyncMock(return_value=proc)
    monkeypatch.setattr(asyncio, "create_subprocess_exec", create)

    async def open_window():
        async with agent_adapters.window("tk-window"):
            pass
        with pytest.raises(ValueError):
            async with agent_adapters.window("unknown"):
                pass

    asyncio.run(open_window())
    create.assert_awaited_once()
    assert create.call_args.args[0] == "xvfb-run" and "dbus-run-session" in create.call_args.args
    assert "private-value" not in str(create.call_args)
    assert "NODE_PATH" not in create.call_args.kwargs["env"]
    proc.stdin.close.assert_called_once()
    proc.wait.assert_awaited_once()


def test_receipts_must_use_the_expected_route_and_hide_unknown_reader_names():
    import agent_adapters

    proof = {"closed": True, "confirmed": True, "readers": ["tk"], "events": [{"label": "Dark"}]}
    steps = [{"button": "Dark", "via": "point"}]
    assert not agent_adapters.evaluate("tk-window", proof, steps)[0]
    assert not agent_adapters.evaluate("tk-visual", proof, steps)[0]
    result = agent_adapters.evaluate("tk-visual", {**proof, "readers": ["private-name"]}, steps)
    assert result == (False, {"readers": None})


@pytest.mark.skipif(not shutil.which("node"), reason="the native drivers use Node")
def test_native_gestures_verify_delivery_and_both_interval_boundaries():
    subprocess.run(["node", "--test", Path(__file__).with_name("ui_gestures.test.cjs")],
                   check=True, timeout=30)


@pytest.mark.parametrize("forged", [{"joined": []}, {"handler_id": "untrusted"}])
def test_the_driver_cannot_claim_a_graph_join_for_a_guided_press(tmp_path, forged):
    import step7_probe

    out = tmp_path / "out"
    out.mkdir()
    child = {"role": "button", "name": "Save", "state": "pressed", **forged}
    form = {"role": "button", "name": "Start", "state": "pressed", "revealed": [child]}
    report = {"pages": [{"url": "/", "controls": [form]}], "totals": {"pressed": 2}}
    (out / "explore-0.json").write_text(json.dumps(report), encoding="utf-8")
    assert step7_probe.evaluate("web", {}, tmp_path) == {}
    assert not (tmp_path / "run").exists()


def test_kiri_unavailable_cannot_select_local_execution(monkeypatch):
    import step7_probe
    from daodan.core import container
    from daodan.core import preparation

    monkeypatch.setattr(container, "lease", Mock(side_effect=RuntimeError("unavailable")))
    monkeypatch.setattr(step7_probe, "local", AsyncMock())
    monkeypatch.setattr(preparation, "fetched", Mock(return_value=Path("unused")))
    with pytest.raises(RuntimeError, match="unavailable"):
        step7_probe.run("tk", None, "mukade", kiri=True)
    step7_probe.local.assert_not_called()
