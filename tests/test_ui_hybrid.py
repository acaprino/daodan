"""One session, two authors: the planner drives and leases the model only where it cannot choose.

Also the closure of the ledger, the three kinds of code interval and the links step 6 bound to a function.
No model, browser or project runs here: the driver and the model are scripted in the test.
"""
import asyncio
import base64
import json
import struct
import sys
import zlib
from pathlib import Path
from unittest.mock import AsyncMock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks/ui-vision"))
import agent_probe  # noqa: E402
import convertx_probe as probe  # noqa: E402
import scripted  # noqa: E402
import test_ui_convertx  # noqa: E402
import ui_agent  # noqa: E402
import ui_memory  # noqa: E402


def _png(width: int, height: int) -> bytes:
    def chunk(tag: bytes, payload: bytes) -> bytes:
        return struct.pack(">I4s", len(payload), tag) + payload + struct.pack(">I", zlib.crc32(tag + payload))

    raw = b"".join(b"\0" + bytes(width) for _ in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


HOME = {"snapshot_id": "s1", "heading": "Home", "buttons": ["Open"]}
CANVAS = {"snapshot_id": "s2", "heading": "Canvas", "buttons": ["Cancel"], "capture": True, "point": True}
CROP = {"status": "captured", "view": {**CANVAS, "snapshot_id": "s3"}, "png": _png(40, 20),
        "image_id": "i1", "width": 40, "height": 20}
REPORTS = {"snapshot_id": "s4", "heading": "Reports", "buttons": ["Weekly", "Cancel"]}
SAVED = {"snapshot_id": "s5", "heading": "Saved", "buttons": []}
VISUAL_FLOW = (HOME, {"status": "executed", "hit": "Open", "view": CANVAS}, CROP,
               {"status": "executed", "hit": "Reports", "view": REPORTS},
               {"status": "executed", "hit": "Weekly", "view": SAVED})


def executed(hit: str, view: dict) -> dict:
    return {"status": "executed", "hit": hit, "view": view}


def hybrid(*replies, **options) -> ui_agent.Session:
    permissions = {"capture": True, "share_pixels": True, "point": True, "actions": ui_agent.ACTIONS}
    return ui_agent.Session(AsyncMock(side_effect=list(replies)), **{**permissions, **options})


def reply(made: list[str], text: str = "DONE") -> dict:
    """What Mukade answers for one loop: one round per accepted tool call."""
    return {"schema": "mukade.ask/1", "ok": True, "truncated": False, "text": text, "tool_rounds": len(made),
            "tool_calls": [{"server": "daodan", "name": name, "is_error": False} for name in made]}


async def point_once(session: ui_agent.Session) -> dict:
    """The model of a visual gap: read the view, ask for the crop, press once inside it."""
    view, _ = await session.call("ui_snapshot")
    assert "ui_screenshot" in view["actions"] and "recommended" not in view
    crop, png = await session.call("ui_screenshot", snapshot_id=view["snapshot_id"])
    assert png and "ui_click_point" in crop["actions"]
    closing, png = await session.call("ui_click_point", snapshot_id=crop["snapshot_id"],
                                      image_id=crop["image_id"], x=10, y=10)
    # The planner has a choice again: the model gets a view with nothing to press.
    assert closing["actions"] == [] and closing["buttons"] == {} and closing["remaining"] == 0
    assert "recommended" not in closing and png is None
    return reply(["ui_snapshot", "ui_screenshot", "ui_click_point"])


def test_the_planner_leases_one_visual_gap_and_takes_the_session_back():
    agent = hybrid(*VISUAL_FLOW)
    asyncio.run(agent.explore(point_once))
    assert agent.status == "exhausted"
    assert agent.calls == ["ui_snapshot", "ui_click", "ui_snapshot", "ui_screenshot", "ui_click_point", "ui_click"]
    assert agent.authors == ["script", "script", "model", "model", "model", "script"]
    # The lease's snapshot is the view the planner stopped on: it never reaches the driver again.
    assert [c.args[0] for c in agent.adapter.await_args_list] == [
        None, {"snapshot_id": "s1", "ref": "r0"}, {"snapshot_id": "s2", "capture": True},
        {"snapshot_id": "s3", "image_id": "i1", "x": 10, "y": 10}, {"snapshot_id": "s4", "ref": "r0"},
    ]
    summary = agent.summary()
    assert summary["leases"] == [{"reason": "visual_gap", "calls": 3, "end": "handed_back"}]
    assert summary["gestures"] == {"script": 2, "model": 1} and summary["late_calls"] == 0
    assert [(s["via"], s["by"]) for s in agent.steps] == [("ref", "script"), ("point", "model"), ("ref", "script")]
    # One memory and one history across both authors.
    assert [e.author for e in agent.memory.edges] == ["script", "model", "script"]
    assert len(agent.memory.nodes) == 4
    # The two Cancel never pressed say why: no verified way back to their screens.
    assert summary["pending_reasons"] == {"unreachable": 2} and summary["closure"] == "unreachable"
    assert agent_probe.lease_errors(agent, None) == [None]
    assert agent_probe.hybrid_verdict(agent, True, True, 1, None) == "confirmed"


def test_a_model_call_after_the_hand_back_presses_nothing_and_breaks_its_lease():
    async def late(session):
        answered = await point_once(session)
        out, png = await session.call("ui_click", snapshot_id="s4", ref="r0")
        assert out == {"status": "handed_back", "actions": []} and png is None
        return reply([*(c["name"] for c in answered["tool_calls"]), "ui_click"])

    agent = hybrid(*VISUAL_FLOW)
    asyncio.run(agent.explore(late))
    assert agent.late_calls == 1 and agent.adapter.await_count == 5 and agent.status == "exhausted"
    assert agent_probe.lease_errors(agent, None) == ["round_count"]
    assert agent_probe.hybrid_verdict(agent, False, True, 1, None) == "protocol_error"


def test_without_a_gap_the_model_is_never_asked():
    advisor = AsyncMock()
    agent = hybrid(HOME, executed("Open", SAVED))
    asyncio.run(agent.explore(advisor))
    advisor.assert_not_awaited()
    assert agent.status == "exhausted" and agent.leases == [] and agent.closure() == "complete"
    assert agent.authors == ["script", "script"]


def test_without_an_advisor_or_a_shared_budget_the_planner_never_leases():
    for agent, advisor in ((hybrid(HOME, executed("Open", CANVAS)), None),
                           (hybrid(HOME, executed("Open", CANVAS), actions=0), AsyncMock())):
        asyncio.run(agent.explore(advisor))
        assert agent.status == "blocked" and agent.leases == [] and agent.image_bytes == 0
        if advisor is not None:
            advisor.assert_not_awaited()


def test_a_model_that_declines_leaves_the_planner_blocked_and_is_not_asked_again():
    asked = []

    async def decline(session):
        asked.append(session.public["state_id"])
        return reply([], "STOP")

    agent = hybrid(HOME, executed("Open", CANVAS))
    asyncio.run(agent.explore(decline))
    assert asked == ["st1"] and agent.status == "blocked"
    assert agent.summary()["leases"] == [{"reason": "visual_gap", "calls": 0, "end": "returned"}]
    assert agent_probe.lease_errors(agent, None) == ["round_count"]
    assert agent_probe.hybrid_verdict(agent, False, True, 1, None) == "blocked"


@pytest.mark.parametrize("tool,args,end", [
    ("ui_click", {"snapshot_id": "s1", "ref": "r0"}, "stale"),
    ("ui_click_point", {"snapshot_id": "s2", "image_id": "i0", "x": 1, "y": 1}, "denied"),
    ("ui_type", {"text": "anything"}, "denied"),
])
def test_a_refused_call_ends_the_lease_never_the_session_or_the_driver(tool, args, end):
    async def refused(session):
        await session.call("ui_snapshot")
        out, _ = await session.call(tool, **args)
        assert out == {"status": end, "actions": []}
        out, _ = await session.call("ui_snapshot")  # The lease is over.
        assert out == {"status": "handed_back", "actions": []}
        return reply(["ui_snapshot"])

    agent = hybrid(HOME, executed("Open", CANVAS))
    asyncio.run(agent.explore(refused))
    assert agent.adapter.await_count == 2 and agent.late_calls == 1
    assert agent.leases[0]["end"] == end and agent.status == "blocked"


def test_a_model_circling_on_one_screen_loses_its_lease_not_the_session():
    dialog = {"snapshot_id": "s2", "heading": "Dialog", "buttons": ["Cancel", "Close", "Back"]}

    async def circle(session):
        view, _ = await session.call("ui_snapshot")
        assert view["buttons"] == {"r0": "Cancel", "r1": "Close", "r2": "Back"} and "recommended" not in view
        view, _ = await session.call("ui_click", snapshot_id="s2", ref="r0")
        assert view["actions"] == ["ui_click"] and view["remaining"] > 0
        view, _ = await session.call("ui_click", snapshot_id="s3", ref="r1")
        assert view["actions"] == [] and view["remaining"] == 0
        return reply(["ui_snapshot", "ui_click", "ui_click"])

    agent = ui_agent.Session(AsyncMock(side_effect=[
        HOME, executed("Open", dialog), executed("Cancel", {**dialog, "snapshot_id": "s3"}),
        executed("Close", {**dialog, "snapshot_id": "s4"}),
    ]), actions=ui_agent.ACTIONS)
    asyncio.run(agent.explore(circle))
    assert agent.summary()["leases"] == [{"reason": "abort_only", "calls": 3, "end": "no_progress"}]
    assert agent.status == "blocked" and agent.adapter.await_count == 4
    back = agent.memory.nodes["st1"].ledger[("button", "Back", "", "")]
    assert back.status == "pending" and back.reason == "blocked"


def test_the_shared_budget_ends_a_session_as_budget_never_as_exhausted():
    home = {"snapshot_id": "s1", "heading": "Home", "buttons": ["Open", "More"]}
    tools = {"snapshot_id": "s2", "heading": "Tools", "buttons": ["Alpha", "Beta"]}
    result = {"snapshot_id": "s3", "heading": "Result", "buttons": ["Gamma"]}
    agent = ui_agent.Session(AsyncMock(side_effect=[home, executed("Open", tools), executed("Alpha", result)]),
                             actions=2)
    asyncio.run(agent.explore(AsyncMock()))
    assert agent.status == "budget" and agent.spent and agent.adapter.await_count == 3
    summary = agent.summary()
    assert summary["pending_reasons"] == {"budget": 1, "unreachable": 2} and summary["closure"] == "budget"
    # A budget the last verified gesture spent is a clean end. One a clock or a refusal ended is not.
    assert agent_probe.verdict(agent, reply(agent.calls), True, True, False) == "confirmed"
    timed_out = ui_agent.Session(AsyncMock(side_effect=[home]), seconds=0)
    asyncio.run(timed_out.call("ui_snapshot"))
    assert timed_out.status == "budget" and not timed_out.spent
    assert agent_probe.verdict(timed_out, reply(timed_out.calls), True, True, False) == "budget"


def test_links_to_a_route_already_visited_close_as_known_routes():
    account_link = {"role": "link", "name": "Account", "target": "/account"}
    home = {"snapshot_id": "s1", "location": "/", "heading": "Convert", "buttons": [
        {"role": "link", "name": "History", "target": "/history"}, account_link]}
    history = {"snapshot_id": "s2", "location": "/history", "heading": "History", "buttons": [
        account_link, {"role": "checkbox", "name": "Select all", "checked": False}]}
    selected = {**history, "snapshot_id": "s3", "buttons": [
        account_link, {"role": "checkbox", "name": "Select all", "checked": True}]}
    account = {"snapshot_id": "s4", "location": "/account", "heading": "Account", "buttons": []}
    agent = ui_agent.Session(AsyncMock(side_effect=[
        home, executed("History", history), executed("Select all", selected), executed("Account", account),
    ]), actions=ui_agent.ACTIONS)
    asyncio.run(agent.explore())
    assert [s["button"] for s in agent.steps] == ["History", "Select all", "Account"]
    summary = agent.summary()
    assert agent.status == "exhausted" and summary["closure"] == "complete"
    assert summary["ledger"]["pending"] == 0 and summary["pending_reasons"] == {}
    for state in ("st0", "st1"):
        record = agent.memory.nodes[state].ledger[("link", "Account", "/account", "")]
        assert (record.status, record.reason) == ("presumed_duplicate", "known_route")


@pytest.mark.parametrize("raw,interval,cause", [
    (None, "absent", "no_recorder"),
    ({"recorded": False}, "absent", "no_recorder"),
    ({"gap": "call_tree_not_recorded"}, "absent", "no_recorder"),
    ({"declarations": ["forged"]}, "absent", "invalid"),
    ({"recorded": True, "calls": []}, "empty", "no_calls"),
    ({"calls": [{"source": "app/timer.js", "line": 12, "count": 1}]}, "empty", "idle_only"),
    ({"calls": [{"source": "app/cache.js", "line": 44, "count": 1}]}, "verified", ""),
])
def test_an_interval_is_absent_empty_or_verified_and_says_why(raw, interval, cause):
    tracker = ui_memory.CodeTracker()
    tracker.record_idle({"calls": [{"source": "app/timer.js", "line": 12, "count": 3}]})
    outcome = tracker.evaluate_gesture({"role": "button", "name": "Save"}, raw)
    assert (outcome.interval, outcome.cause) == (interval, cause)
    assert (outcome.novelty == "unknown") == (interval == "absent")


def test_a_link_whose_bound_route_reaches_more_unexplored_code_goes_first():
    tracker = ui_memory.CodeTracker(static_calls={"app.py::order": ["app.py::load", "app.py::price"]})
    assert tracker.link_routes([
        {"symbol": "app.py::order", "schema": "/orders/{}", "method": "GET"},
        {"symbol": "app.py::about", "schema": "/about"},
        {"symbol": "app.py::create", "schema": "/orders", "method": "POST"},
        {"symbol": "app.py::<module>", "schema": "/static"},
        {"symbol": "app.py::any", "schema": "/any", "method": "GET", "gap": "no single path schema"},
        {"schema": "/nobody", "method": "GET"},
    ]) == 2
    reach = tracker.unexplored_reach
    assert reach(ui_memory.ControlSpec(name="Order 7", role="link", target="/orders/7")) == 3
    assert reach(ui_memory.ControlSpec(name="About", role="link", target="/about")) == 1
    assert reach(ui_memory.ControlSpec(name="Orders", role="link", target="/orders")) == 0
    screen = {"snapshot_id": "s1", "location": "/", "heading": "Shop", "buttons": [
        {"role": "link", "name": "About", "target": "/about"},
        {"role": "link", "name": "Order 7", "target": "/orders/7"},
    ]}
    agent = ui_agent.Session(AsyncMock(side_effect=[screen]), code_tracker=tracker)
    view, _ = asyncio.run(agent.call("ui_snapshot"))
    assert view["recommended"] == ["r1", "r0"]


def test_the_handler_joined_for_a_control_ranks_the_same_control_elsewhere():
    tracker = ui_memory.CodeTracker(static_calls={"app.py::save": ["app.py::write"]},
                                    joiner=lambda probe: {**probe, "handler_id": "app.py::save"})
    save = ui_memory.ControlSpec(name="Save")
    assert tracker.unexplored_reach(save) == 0
    outcome = tracker.evaluate_gesture({"role": "button", "name": "Save", "target": ""},
                                       {"calls": [{"source": "app.py", "line": 3, "count": 1}]})
    assert outcome.interval == "verified" and outcome.profile.handler_id == "app.py::save"
    assert tracker.unexplored_reach(save) == 1  # `write` is reachable and never ran


def _convertx_exchange():
    _, calls, *_ = _baseline()
    first = {"snapshot_id": "s1", "location": "/", "heading": "Convert", "buttons": [], "capture": True, "point": True}
    png = _png(60, 24)
    history = {"snapshot_id": "s3", "location": "/history", "heading": "History",
               "buttons": [{"role": "checkbox", "name": "Select all", "checked": False}]}
    return AsyncMock(side_effect=[
        first,
        {"status": "captured", "view": {**first, "snapshot_id": "s2"}, "png": base64.b64encode(png).decode(),
         "image_id": "i1", "width": 60, "height": 24},
        {**executed("History", history), "code": {"recorded": True, "calls": []}},
        {**executed("Select all", {**history, "snapshot_id": "s4", "buttons": []}),
         "code": {"recorded": True, "calls": calls[1:]}},
        {"closed": True},
    ])


def _baseline():
    return test_ui_convertx._baseline_fixture()


@pytest.mark.parametrize("late", [False, True])
def test_convertx_hybrid_passes_only_on_the_app_s_own_log_and_a_clean_lease(monkeypatch, late):
    async def loop(session, profile, binary):
        assert profile is None and binary is None
        answered = await point_once(session)
        if late:
            await session.call("ui_click", snapshot_id="s3", ref="r0")
            return reply([*(c["name"] for c in answered["tool_calls"]), "ui_click"])
        return answered

    monkeypatch.setattr(probe.agent_probe, "run_loop", loop)
    outcome = asyncio.run(probe.guide(_convertx_exchange(), "hybrid", None, None))
    _, _, _, _, _, report, proof = _baseline()
    result = probe.evaluate("hybrid", probe.evidence(report, proof, "hybrid"), outcome)
    assert result["intervals_match"] and result["model_calls"] == 3 and result["model_runs"] == 1
    assert result["gestures"] == {"model": 1, "script": 1} and result["intervals"] == {
        "absent": 0, "empty": 1, "verified": 1}
    if late:
        assert result["status"] == "protocol_error" and result["protocol_error"] == "round_count"
    else:
        assert result["status"] == "confirmed" and result["passed"] and result["bytes"] > 0


def test_the_offline_endpoint_presses_the_first_link_of_a_strip():
    view = {"snapshot_id": "s2", "heading": "Convert", "buttons": {}, "actions": ["ui_click_point"],
            "image_id": "i1", "width": 300, "height": 30}
    messages = [
        {"role": "tool", "content": json.dumps(view)},
        {"role": "user", "content": [{"type": "image_url", "image_url": {"url": "data:image/png;base64,AA=="}}]},
    ]
    assert scripted.choose(messages) == ("ui_click_point", {"snapshot_id": "s2", "image_id": "i1", "x": 4, "y": 15})


@pytest.mark.parametrize("kind,cause", [("timeout", "engine_timeout"), ("spawn", "engine_spawn"),
                                        ("prose about the key", "engine_failed")])
def test_a_provider_that_never_answers_is_an_engine_failure_with_mukade_s_own_kind(monkeypatch, kind, cause):
    failure = {"schema": "mukade.ask/1", "ok": False, "harness": "remote",
               "error": {"kind": kind, "message": "private detail", "leftover": False}}
    monkeypatch.setattr(agent_probe.engines, "_run_tool_json", lambda *a, **k: ("done", 4, failure, "private"))
    session = ui_agent.Session(AsyncMock())
    got = agent_probe.ask(session, "http://127.0.0.1:1/x", None, Path("/opt/mukade/mukade"))
    assert got == failure and agent_probe.protocol_error(got, session, None) == cause
    assert agent_probe.verdict(session, got, False, True, False) == "engine_failed"
    assert agent_probe.verdict(session, reply([], text="?"), False, True, False) == "protocol_error"


def test_a_lease_whose_model_never_answers_closes_blocked_never_complete():
    """The live janura-fast hybrid row of `convertx-hybrid-kiri.jsonl`: the first view's links were only in the crop,
    the provider timed out, and the ledger held nothing pending. That is a stop, not an exhausted app."""
    strip = {"snapshot_id": "s1", "heading": "Convert", "buttons": [], "capture": True, "point": True}
    failure = {"schema": "mukade.ask/1", "ok": False, "error": {"kind": "timeout", "message": "", "leftover": False}}
    agent = hybrid(strip)
    asyncio.run(agent.explore(AsyncMock(return_value=failure)))
    assert agent.status == "blocked" and agent.closure() == "blocked" and agent.summary()["closure"] == "blocked"
    assert agent_probe.lease_errors(agent, "janura-fast") == ["engine_timeout"]


def test_server_sites_count_apart_from_browser_locations_without_an_index():
    """Bun's preload on ConvertX: History ran no browser function but ten server sites (`convertx.md`)."""
    tracker = ui_memory.CodeTracker()
    site = {"file": "src/pages/history.tsx", "line": 12, "column": 3, "name": "history"}
    server_only = tracker.evaluate_gesture({"role": "link", "name": "History"},
                                           {"recorded": True, "calls": [], "server_sites": [site]})
    assert server_only.interval == "verified" and server_only.new_units == {"server:src/pages/history.tsx:12"}
    same_file = {"source": "src/pages/history.tsx", "line": 12, "count": 1}
    browser = tracker.evaluate_gesture({"role": "checkbox", "name": "Select all"},
                                       {"recorded": True, "calls": [same_file], "server_sites": [site]})
    assert browser.new_units == {"src/pages/history.tsx:12"} and browser.interval == "verified"
