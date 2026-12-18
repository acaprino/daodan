"""Unit, integration, and calibration tests for `ui_memory`, `ui_planner`, and `ui_agent.Session`."""
from __future__ import annotations

import asyncio
from pathlib import Path
import struct
import sys
from unittest.mock import AsyncMock
import zlib

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks/ui-vision"))
from daodan.core import snapshot  # noqa: E402
import ui_agent  # noqa: E402
import ui_memory  # noqa: E402
import ui_planner  # noqa: E402


def _call(agent: ui_agent.Session, tool: str, **args: object) -> tuple[dict[str, object], bytes | None]:
    return asyncio.run(agent.call(tool, **args))


def _png_chunk(tag: bytes, payload: bytes) -> bytes:
    crc = zlib.crc32(tag + payload) & 0xFFFFFFFF
    return struct.pack(">I4s", len(payload), tag) + payload + struct.pack(">I", crc)


def _make_gray_png(rows: list[list[int]], *, filter_kind: int = 0) -> bytes:
    """Synthesize a valid 8-bit grayscale PNG from luminance rows using stdlib `struct` + `zlib`."""
    height = len(rows)
    width = len(rows[0])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    raw = bytearray()
    prev = [0] * width
    for row in rows:
        raw.append(filter_kind)
        if filter_kind == 1:
            for idx, val in enumerate(row):
                left = row[idx - 1] if idx > 0 else 0
                raw.append((val - left) & 0xFF)
        elif filter_kind == 2:
            for idx, val in enumerate(row):
                raw.append((val - prev[idx]) & 0xFF)
        else:
            raw.extend(val & 0xFF for val in row)
        prev = list(row)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", zlib.compress(bytes(raw)))
        + _png_chunk(b"IEND", b"")
    )


# --- Stage 1: State graph & complete per-control ledger ---


def test_same_url_separates_page_menu_modal_and_selection_states():
    page_unchecked = {
        "snapshot_id": "s1",
        "location": "/history",
        "context": "page",
        "heading": "History",
        "buttons": [
            {"role": "button", "name": "Actions", "expanded": False},
            {"role": "checkbox", "name": "Select all", "checked": False},
            {"role": "button", "name": "Export selected", "disabled": True},
        ],
    }
    menu_open = {
        **page_unchecked,
        "snapshot_id": "s2",
        "context": "menu",
        "buttons": [
            {"role": "button", "name": "Actions", "expanded": True},
            {"role": "menuitem", "name": "Open delete modal"},
        ],
    }
    modal_open = {
        "snapshot_id": "s3",
        "location": "/history",
        "context": "modal",
        "heading": "Confirm archive",
        "buttons": [
            {"role": "button", "name": "Archive now"},
            {"role": "button", "name": "Cancel"},
        ],
    }
    page_checked = {
        **page_unchecked,
        "snapshot_id": "s5",
        "buttons": [
            {"role": "button", "name": "Actions", "expanded": False},
            {"role": "checkbox", "name": "Select all", "checked": True},
            {"role": "button", "name": "Export selected", "disabled": False},
        ],
    }
    agent = ui_agent.Session(
        AsyncMock(
            side_effect=[
                page_unchecked,
                {"status": "executed", "hit": "Actions", "view": menu_open},
                {"status": "executed", "hit": "Open delete modal", "view": modal_open},
                {"status": "executed", "hit": "Archive now", "view": {**page_unchecked, "snapshot_id": "s4"}},
                {"status": "executed", "hit": "Select all", "view": page_checked},
            ]
        )
    )

    v1, _ = _call(agent, "ui_snapshot")
    assert v1["state_id"] == "st0"
    assert set(v1["buttons"]) == {"r0", "r1"}  # r2 disabled -> blocked

    v2, _ = _call(agent, "ui_click", snapshot_id="s1", ref="r0")
    assert v2["state_id"] == "st1"

    v3, _ = _call(agent, "ui_click", snapshot_id="s2", ref="r1")
    assert v3["state_id"] == "st2"

    v4, _ = _call(agent, "ui_click", snapshot_id="s3", ref="r0")
    assert v4["state_id"] == "st0"  # Recognized exact return to underlying page!
    assert set(v4["buttons"]) == {"r1"}  # Actions already explored on st0; Select all still pending

    v5, _ = _call(agent, "ui_click", snapshot_id="s4", ref="r1")
    assert v5["state_id"] == "st3"  # Selection checked + Export enabled is a distinct state on /history
    assert "r1" not in v5["buttons"]  # Select all not oscillated
    assert v5["buttons"]["r2"] == "Export selected" and "r0" in v5["buttons"]
    assert len(agent.memory.nodes) == 4


def test_control_ledger_accounts_for_every_observed_control_outcome():
    initial = {
        "snapshot_id": "s1",
        "location": "/items",
        "heading": "Items",
        "buttons": [
            {"role": "link", "name": "Items", "target": "/items"},
            {"role": "button", "name": "Disabled save", "disabled": True},
            "Ambiguous",
            "Ambiguous",
            {"role": "button", "name": "Noop"},
            {"role": "link", "name": "Open 1", "target": "/items/1"},
            {"role": "link", "name": "Open 2", "target": "/items/2"},
            {"role": "link", "name": "Open 3", "target": "/items/3"},
            {"role": "button", "name": "Failing action"},
            {"role": "button", "name": "Untouched"},
        ],
    }
    detail_one = {"snapshot_id": "s3", "location": "/items/1", "heading": "Item 1", "buttons": [
        {"role": "link", "name": "Items", "target": "/items", "idempotent": True},
    ]}
    detail_three = {"snapshot_id": "s5", "location": "/items/3", "heading": "Item 3", "buttons": [
        {"role": "link", "name": "Items", "target": "/items", "idempotent": True},
    ]}
    agent = ui_agent.Session(
        AsyncMock(
            side_effect=[
                initial,
                {"status": "executed", "hit": "Noop", "view": {**initial, "snapshot_id": "s2"}},
                {"status": "executed", "hit": "Open 1", "view": detail_one},
                {"status": "executed", "hit": "Items", "view": {**initial, "snapshot_id": "s4"}},
                {"status": "executed", "hit": "Open 3", "view": detail_three},
                {"status": "executed", "hit": "Items", "view": {**initial, "snapshot_id": "s6"}},
                TimeoutError("driver timeout"),
            ]
        )
    )

    _call(agent, "ui_snapshot")
    _call(agent, "ui_click", snapshot_id="s1", ref="r4")  # Noop -> no_visible_change (recorder_absent)
    _call(agent, "ui_click", snapshot_id="s2", ref="r5")  # Family sample 1 (Open 1) -> explored
    _call(agent, "ui_click", snapshot_id="s3", ref="r0")  # Return to /items
    _call(agent, "ui_click", snapshot_id="s4", ref="r7")  # Family sample 2 (Open 3) -> collapses Open 2 as presumed_duplicate
    _call(agent, "ui_click", snapshot_id="s5", ref="r0")  # Return to /items
    _call(agent, "ui_click", snapshot_id="s6", ref="r8")  # TimeoutError -> failed (unknown), Untouched -> pending(reason="unknown")

    summary = agent.summary()["ledger"]
    assert summary["explored"] == 3
    assert summary["blocked"] == 2  # Disabled save + Ambiguous
    assert summary["duplicate"] >= 1  # self_link /items
    assert summary["presumed_duplicate"] == 1  # Open 2 collapsed without recorder proof
    assert summary["no_visible_change"] == 1  # Noop
    assert summary["failed"] == 1  # Failing action
    assert summary["pending"] == 1  # Untouched
    untouched = agent.memory.nodes["st0"].ledger[("button", "Untouched", "", "")]
    assert untouched.status == "pending" and untouched.reason == "unknown"


# --- Stage 2: Frontier ranking, journey distribution & verified idempotent replay ---


def test_frontier_exhausts_ephemeral_modal_and_non_repeatable_states_before_leaving():
    # Part A: Open modal ranks inner non-abort controls (tier 0) above background route links (tier 2) and Cancel (tier 3).
    modal_view = {
        "snapshot_id": "s1",
        "location": "/settings",
        "context": "modal",
        "heading": "API Token Modal",
        "buttons": [
            {"role": "link", "name": "Dashboard", "target": "/dashboard"},
            {"role": "button", "name": "Cancel"},
            {"role": "button", "name": "Generate token"},
        ],
    }
    modal_session = ui_agent.Session(AsyncMock(return_value=modal_view))
    first, _ = _call(modal_session, "ui_snapshot")
    assert first["recommended"][0] == "r2"  # Generate token first!
    top_modal = modal_session.next_candidate()
    assert top_modal is not None and top_modal.control.name == "Generate token" and top_modal.tier == 0

    # Part B: Non-repeatable state (st1 reached via non-idempotent checkbox) ranks local action (tier 1)
    # ahead of leaving to an unvisited route /account (tier 2), even when /history already has more journey pops!
    history_unchecked = {
        "snapshot_id": "h1",
        "location": "/history",
        "heading": "History",
        "buttons": [
            {"role": "link", "name": "Account", "target": "/account"},
            {"role": "checkbox", "name": "Select all", "checked": False},
            {"role": "button", "name": "Batch export", "disabled": True},
        ],
    }
    history_checked = {
        "snapshot_id": "h2",
        "location": "/history",
        "heading": "History",
        "buttons": [
            {"role": "link", "name": "Account", "target": "/account"},
            {"role": "checkbox", "name": "Select all", "checked": True},
            {"role": "button", "name": "Batch export", "disabled": False},
        ],
    }
    non_rep = ui_agent.Session(
        AsyncMock(
            side_effect=[
                history_unchecked,
                {"status": "executed", "hit": "Select all", "view": history_checked},
            ]
        )
    )
    _call(non_rep, "ui_snapshot")
    non_rep.frontier.journey_pops["/history"] = 5  # Even with high pops on /history vs 0 on /account!
    after_toggle, _ = _call(non_rep, "ui_click", snapshot_id="h1", ref="r1")
    cand = non_rep.next_candidate()
    assert cand is not None
    assert cand.control.name == "Batch export" and cand.tier == 1
    assert after_toggle["recommended"][0] == "r2"


def test_verified_idempotent_paths_replay_only_consistent_idempotent_edges():
    hub = {
        "snapshot_id": "s1",
        "location": "/",
        "heading": "Hub",
        "buttons": [
            {"role": "link", "name": "History", "target": "/history", "idempotent": True},
            {"role": "button", "name": "One-time wizard"},
        ],
    }
    history = {
        "snapshot_id": "s2",
        "location": "/history",
        "heading": "History",
        "buttons": [
            {"role": "link", "name": "Hub", "target": "/"},
            {"role": "button", "name": "Export CSV"},
        ],
    }
    wizard = {
        "snapshot_id": "s4",
        "location": "/wizard",
        "heading": "Wizard step",
        "buttons": [
            {"role": "link", "name": "Hub", "target": "/"},
            {"role": "button", "name": "Finish wizard"},
        ],
    }
    exported = {**history, "snapshot_id": "s7", "message": "CSV exported"}
    agent = ui_agent.Session(
        AsyncMock(
            side_effect=[
                hub,
                {"status": "executed", "hit": "History", "view": history},
                {"status": "executed", "hit": "Hub", "view": {**hub, "snapshot_id": "s3"}},
                {"status": "executed", "hit": "One-time wizard", "view": wizard},
                {"status": "executed", "hit": "Hub", "view": {**hub, "snapshot_id": "s5"}},
                {"status": "executed", "hit": "History", "view": {**history, "snapshot_id": "s6"}},
                {"status": "executed", "hit": "Export CSV", "view": exported},
            ]
        )
    )

    _call(agent, "ui_snapshot")
    _call(agent, "ui_click", snapshot_id="s1", ref="r0")  # st0 -> st1 via idempotent link History
    _call(agent, "ui_click", snapshot_id="s2", ref="r0")  # st1 -> st0 via idempotent link Hub
    _call(agent, "ui_click", snapshot_id="s3", ref="r1")  # st0 -> st2 via NON-idempotent button One-time wizard
    hub_again, _ = _call(agent, "ui_click", snapshot_id="s4", ref="r0")  # st2 -> st0 via link Hub

    paths = ui_planner.verified_idempotent_paths(agent.memory, "st0")
    assert "st1" in paths and len(paths["st1"]) == 1  # History is verified idempotent -> replayable!
    assert "st2" not in paths  # Wizard was reached only via non-idempotent button -> NEVER replayed!
    assert set(hub_again["buttons"]) == {"r0"}  # Only History offered to replay back to st1's pending Export CSV

    replayed, _ = _call(agent, "ui_click", snapshot_id="s5", ref="r0")
    assert agent.memory.edges[-1].author == "replay"
    assert set(replayed["buttons"]) == {"r1"}  # Export CSV on st1
    done_view, _ = _call(agent, "ui_click", snapshot_id="s6", ref="r1")
    assert done_view["actions"] == [] and agent.status == "exhausted"

    # Also verify diverging edges: if an idempotent control ever transitioned to two different states, exclude it.
    agent.memory.edges.append(
        ui_memory.ActionEdge(
            from_state="st0",
            to_state="st2",
            author="model",
            verb="ui_click",
            control=("link", "History", "/history", ""),
            idempotent=True,
            gui_novelty=True,
            code_novelty="unknown",
        )
    )
    assert "st1" not in ui_planner.verified_idempotent_paths(agent.memory, "st0")


@pytest.mark.parametrize("permitted,revoked", [(False, False), (True, True)])
def test_link_replay_requires_permission_on_both_readings(permitted, revoked):
    link = {"name": "Details", "role": "link", "target": "/details"}
    home = {"snapshot_id": "s1", "heading": "Home", "location": "/",
            "buttons": [{**link, "idempotent": True} if permitted else link, "Other"]}
    detail = {"snapshot_id": "s2", "heading": "Details", "location": "/details", "buttons": ["Return", "More"]}
    returned = {**home, "snapshot_id": "s3", "buttons": [{**link, "idempotent": False} if revoked else link, "Other"]}
    agent = ui_agent.Session(AsyncMock(side_effect=[
        home, {"status": "executed", "hit": "Details", "view": detail},
        {"status": "executed", "hit": "Return", "view": returned},
    ]))
    _call(agent, "ui_snapshot")
    _call(agent, "ui_click", snapshot_id="s1", ref="r0")
    assert agent.memory.is_repeatable("st1") == permitted
    view, _ = _call(agent, "ui_click", snapshot_id="s2", ref="r0")
    assert not agent.memory.is_repeatable("st1")
    assert ui_planner.verified_idempotent_paths(agent.memory, "st0") == {"st0": ()}
    assert set(view["buttons"]) == {"r1"}


def test_native_planner_uses_new_evidence_and_never_chooses_an_abort_or_visual_gesture():
    tracker = ui_memory.CodeTracker(
        static_calls={"a.js:1": ["a.js:2"]},
        entrypoints={"Small": ["b.js:1"], "Rich": ["a.js:1"], "Same": ["a.js:1"]},
    )
    screen = {"snapshot_id": "s1", "heading": "Tools", "buttons": ["Small", "Rich", "Same", "Cancel"]}
    interval = {"calls": [{"source": "a.js", "line": line, "count": 1} for line in (1, 2)]}
    driver = AsyncMock(side_effect=[
        screen,
        {"status": "executed", "hit": "Rich", "view": {**screen, "snapshot_id": "s2"}, "code": interval},
        {"status": "executed", "hit": "Small", "view": {
            "snapshot_id": "s3", "heading": "Preview", "buttons": ["Cancel"], "capture": True, "point": True,
        }},
    ])
    agent = ui_agent.Session(driver, code_tracker=tracker, capture=True, point=True, share_pixels=True)
    asyncio.run(agent.explore_native())
    assert [c.args[0] for c in driver.await_args_list] == [
        None, {"snapshot_id": "s1", "ref": "r1"}, {"snapshot_id": "s2", "ref": "r0"},
    ]
    assert agent.status == "blocked" and agent.image_bytes == 0
    assert [e.author for e in agent.memory.edges] == ["script", "script"]


def test_native_planner_stops_on_lost_receipt():
    driver = AsyncMock(side_effect=[
        {"snapshot_id": "s1", "heading": "Settings", "buttons": ["View", "More"]}, EOFError(),
    ])
    agent = ui_agent.Session(driver)
    asyncio.run(agent.explore_native())
    assert agent.status == "unknown" and driver.await_count == 2
    assert agent.memory.ledger_summary()["failed"] == 1


def test_recommendations_do_not_spend_a_turn_and_replay_preserves_the_verified_prefix():
    def page(number):
        return {
            "snapshot_id": f"s{number}", "location": f"/step-{number}", "heading": "Wizard",
            "buttons": [{"name": label, "role": "link", "target": f"/step-{number + 1}", "idempotent": True}
                        for label in ("Next", "Continue")],
        }

    agent = ui_agent.Session(AsyncMock(side_effect=[
        page(0), {"status": "executed", "hit": "Next", "view": page(1)},
        {"status": "executed", "hit": "Next", "view": page(2)},
    ]))
    _call(agent, "ui_snapshot")
    for _ in range(2):
        candidate = agent.next_candidate()
        assert candidate is not None and candidate.control.name == "Next"
    assert not agent.frontier.journey_pops
    for number in range(2):
        _call(agent, "ui_click", snapshot_id=f"s{number}", ref="r0")
    paths = ui_planner.verified_idempotent_paths(agent.memory, "st0")
    assert paths["st2"] == (
        ui_planner.ReplayStep("st0", "st1", ("link", "Next", "/step-1", "")),
        ui_planner.ReplayStep("st1", "st2", ("link", "Next", "/step-2", "")),
    )


def test_frontier_balances_journey_pops_across_sibling_routes():
    home = {
        "snapshot_id": "s1",
        "location": "/",
        "heading": "Home",
        "buttons": [
            {"role": "link", "name": "History", "target": "/history", "idempotent": True},
            {"role": "link", "name": "Account", "target": "/account"},
            {"role": "link", "name": "Filters", "target": "/filters"},
        ],
    }
    history_page = {
        "snapshot_id": "s2",
        "location": "/history",
        "heading": "History",
        "buttons": [
            {"role": "button", "name": "Deep history 1"},
            {"role": "button", "name": "Deep history 2"},
            {"role": "link", "name": "Account", "target": "/account", "idempotent": True},
            {"role": "link", "name": "Filters", "target": "/filters"},
        ],
    }
    account_page = {
        "snapshot_id": "s3",
        "location": "/account",
        "heading": "Account",
        "buttons": [
            {"role": "button", "name": "Profile details"},
            {"role": "link", "name": "History", "target": "/history"},
            {"role": "link", "name": "Filters", "target": "/filters"},
        ],
    }
    agent = ui_agent.Session(
        AsyncMock(
            side_effect=[
                home,
                {"status": "executed", "hit": "History", "view": history_page},
                {"status": "executed", "hit": "Account", "view": account_page},
            ]
        )
    )

    _call(agent, "ui_snapshot")
    first_pick = agent.next_candidate()
    assert first_pick is not None and first_pick.control.name == "History"

    # After 1 pop on /history, Frontier prioritizes unpopped sibling /account (pops=0) over Deep history 1 (pops=1)!
    _call(agent, "ui_click", snapshot_id="s1", ref="r0")
    second_pick = agent.next_candidate()
    assert second_pick is not None and second_pick.control.name == "Account"

    # After 1 pop on /account, Frontier prioritizes unpopped sibling /filters (pops=0) next!
    _call(agent, "ui_click", snapshot_id="s2", ref="r2")
    third_pick = agent.next_candidate()
    assert third_pick is not None and third_pick.control.name == "Filters"


# --- Stage 3: Dual GUI + code novelty, idle subtraction & real incremental host join ---


@pytest.mark.parametrize("raw_interval", [
    None, {}, {"recorded": False}, {"recorded": True}, {"gap": "call_tree_not_recorded"},
    {"declarations": ["fake"]}, {"handler_id": "fake"}, {"joined": [{"callee": "fake"}]},
    {"calls": [{"source": "a.js", "line": True, "count": 1}]},
    {"calls": [{"source": "a.js", "line": 1, "count": 0}]},
    {"calls": [{"source": "a.js", "line": 1, "count": 1, "handler_id": "fake"}]},
])
def test_absent_or_unanswered_recorder_reports_unknown_never_zero_or_false(raw_interval):
    tracker = ui_memory.CodeTracker()
    outcome = tracker.evaluate_gesture({"role": "button", "name": "Save"}, raw_interval)
    assert outcome.novelty == "unknown"
    assert outcome.novelty is not False
    assert outcome.new_units is None
    assert outcome.profile is None
    assert tracker.unknown_intervals == 1
    assert not tracker.observed_units


def test_recorded_empty_interval_is_known_and_adds_no_code():
    tracker = ui_memory.CodeTracker()
    result = tracker.evaluate_gesture({}, {"recorded": True, "calls": []})
    assert result.novelty is False and result.new_units == frozenset()
    assert tracker.unknown_intervals == 0


def test_idle_background_calls_are_subtracted_and_code_only_self_loop_prevents_false_stall():
    initial = {
        "snapshot_id": "s1",
        "location": "/cache",
        "heading": "Cache Tools",
        "buttons": ["Warm cache", "Dead button"],
    }
    idle_timer = {"calls": [{"source": "app/timer.js", "line": 12, "count": 3}]}
    warm_interval = {
        "calls": [
            {"source": "app/timer.js", "line": 12, "count": 1},
            {"source": "app/cache.js", "line": 44, "count": 1},
        ]
    }
    only_idle_interval = {"calls": [{"source": "app/timer.js", "line": 12, "count": 2}]}

    agent = ui_agent.Session(
        AsyncMock(
            side_effect=[
                initial,
                {"status": "executed", "hit": "Warm cache", "code": warm_interval, "view": {**initial, "snapshot_id": "s2"}},
                {"status": "executed", "hit": "Dead button", "code": only_idle_interval, "view": {**initial, "snapshot_id": "s3"}},
            ]
        )
    )
    removed = agent.record_idle(idle_timer)
    assert "app/timer.js:12" in removed

    _call(agent, "ui_snapshot")
    # Gesture 1: GUI stays completely identical, but Warm cache executes new non-idle app/cache.js:44!
    after_warm, _ = _call(agent, "ui_click", snapshot_id="s1", ref="r0")
    assert after_warm["previous"] == {"button": "Warm cache", "via": "ref", "changed": True, "gui_unchanged": True}
    assert agent.stalled == 0
    assert len(agent.memory.edges) == 1
    self_loop = agent.memory.edges[0]
    assert self_loop.from_state == self_loop.to_state == "st0"
    assert self_loop.gui_unchanged is True and self_loop.code_novelty is True
    assert agent.memory.nodes["st0"].ledger[("button", "Warm cache", "", "")].status == "explored"

    # Gesture 2: Dead button leaves GUI identical AND executes only the subtracted idle timer -> zero_code_delta!
    _call(agent, "ui_click", snapshot_id="s2", ref="r1")
    dead_rec = agent.memory.nodes["st0"].ledger[("button", "Dead button", "", "")]
    assert dead_rec.status == "no_visible_change"
    assert dead_rec.reason == "zero_code_delta"
    assert dead_rec.code_novelty is False
    assert agent.status == "no_progress"


def test_incremental_host_join_against_real_snapshot_updates_frontier_immediately(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    (project / "app.py").write_text(
        "def step_b():\n"
        "    return 2\n"
        "\n"
        "def step_a():\n"
        "    return step_b()\n"
        "\n"
        "def branch_rich():\n"
        "    return step_a()\n"
        "\n"
        "def branch_small():\n"
        "    return 1\n"
        "\n"
        "def dispatch(kind):\n"
        "    if kind == 'rich':\n"
        "        return branch_rich()\n"
        "    return branch_small()\n",
        encoding="utf-8",
    )
    manifest = tmp_path / "run" / "manifest.sqlite"
    snapshot.read_project(project, manifest)

    tracker = ui_memory.CodeTracker(
        manifest=manifest,
        declared_in="app.py",
        family="python",
        entrypoints={
            "Small": ["app.py::branch_small"],
            "Rich": ["app.py::branch_rich"],
            "Same branch": ["app.py::branch_rich"],
        },
    )
    screen = {
        "snapshot_id": "s1",
        "location": "/tools",
        "heading": "Tools",
        "buttons": ["Other", "Rich", "Same branch", "Small"],
    }
    rich_sites = [
        {
            "file": "app.py",
            "line": 14,
            "column": 15,
            "name": "branch_rich",
            "role": "call",
            "callees": [{"kind": "project", "file": "app.py", "line": 6, "name": "branch_rich", "type": "function"}],
        },
        {
            "file": "app.py",
            "line": 7,
            "column": 11,
            "name": "step_a",
            "role": "call",
            "callees": [{"kind": "project", "file": "app.py", "line": 3, "name": "step_a", "type": "function"}],
        },
        {
            "file": "app.py",
            "line": 4,
            "column": 11,
            "name": "step_b",
            "role": "call",
            "callees": [{"kind": "project", "file": "app.py", "line": 0, "name": "step_b", "type": "function"}],
        },
    ]

    agent = ui_agent.Session(
        AsyncMock(
            side_effect=[
                screen,
                {
                    "status": "executed",
                    "hit": "Rich",
                    "code": {"server_sites": rich_sites},
                    "view": {**screen, "snapshot_id": "s2"},
                },
            ]
        ),
        code_tracker=tracker,
    )

    first, _ = _call(agent, "ui_snapshot")
    # Before clicking Rich: Rich reaches {branch_rich, step_a, step_b} (3 declarations) vs Small {branch_small} (1)!
    cand1 = agent.next_candidate()
    assert cand1 is not None
    assert cand1.control.name == "Rich" and cand1.unexplored_code == 3
    assert first["recommended"] == ["r1", "r2", "r3"]

    # Clicking Rich joins server_sites incrementally via daodan.core.dynamic.app._join_control_calls on the host!
    second, _ = _call(agent, "ui_click", snapshot_id="s1", ref="r1")
    assert {"app.py::branch_rich", "app.py::step_a", "app.py::step_b"} <= tracker.observed_declarations
    assert tracker.unexplored_reach(ui_memory.ControlSpec(name="Rich")) == 0

    # The unclicked sibling stays available. It drops below Small only because
    # its three reachable declarations were observed on the previous turn.
    assert tracker.unexplored_reach(ui_memory.ControlSpec(name="Same branch")) == 0
    assert "r2" in second["buttons"]
    cand2 = agent.next_candidate()
    assert cand2 is not None
    assert cand2.control.name == "Small" and cand2.unexplored_code == 1
    assert second["recommended"] == ["r3", "r0", "r2"]


# --- Stage 4: Repetitive sibling family sampling (verified duplicate vs presumed duplicate) ---


@pytest.mark.parametrize("with_recorder,expected_status,expected_reason", [
    (False, "presumed_duplicate", "recorder_absent"),
    ("empty", "presumed_duplicate", "empty_interval"),
    (True, "duplicate", "family_verified"),
])
def test_family_sampling_distinguishes_verified_duplicate_from_presumed_duplicate(
    with_recorder,
    expected_status,
    expected_reason,
):
    rows_view = {
        "snapshot_id": "s1",
        "location": "/docs",
        "heading": "Documents",
        "buttons": [
            {"role": "button", "name": "Details", "group": "docs-table"}
            for _ in range(5)
        ],
    }
    detail_first = {
        "snapshot_id": "s2",
        "location": "/docs/1",
        "heading": "Document 1",
        "buttons": [{"role": "link", "name": "Back to docs", "target": "/docs"}],
    }
    detail_last = {
        "snapshot_id": "s4",
        "location": "/docs/5",
        "heading": "Document 5",
        "buttons": [{"role": "link", "name": "Back to docs", "target": "/docs"}],
    }
    shared_code = {"calls": [{"source": "views.js", "line": 11, "count": 1}]} if with_recorder else None
    if with_recorder == "empty":
        shared_code = {"recorded": True, "calls": []}
    agent = ui_agent.Session(
        AsyncMock(
            side_effect=[
                rows_view,
                {"status": "executed", "hit": "Details", **({"code": shared_code} if shared_code else {}), "view": detail_first},
                {"status": "executed", "hit": "Back to docs", "view": {**rows_view, "snapshot_id": "s3"}},
                {"status": "executed", "hit": "Details", **({"code": shared_code} if shared_code else {}), "view": detail_last},
            ]
        )
    )

    # Initial view exposes ONLY the 2 non-adjacent samples: first (r0) and last (r4)!
    first, _ = _call(agent, "ui_snapshot")
    assert set(first["buttons"]) == {"r0", "r4"}

    _call(agent, "ui_click", snapshot_id="s1", ref="r0")
    back_once, _ = _call(agent, "ui_click", snapshot_id="s2", ref="r0")
    assert set(back_once["buttons"]) == {"r4"}

    final_view, _ = _call(agent, "ui_click", snapshot_id="s3", ref="r4")
    assert final_view["actions"] == [] and agent.status == "exhausted"

    st0 = agent.memory.nodes["st0"]
    for idx in (1, 2, 3):
        rec = st0.ledger[("button", "Details", "", f"docs-table#{idx}")]
        assert rec.status == expected_status
        assert rec.reason == expected_reason
        assert rec.sample_of == (
            ("button", "Details", "", "docs-table#0"),
            ("button", "Details", "", "docs-table#4"),
        )


def test_last_row_first_and_matching_unmarked_endpoints_do_not_hide_a_different_row():
    rows = {
        "snapshot_id": "s1", "heading": "Documents",
        "buttons": [{"name": "Details", "group": "docs", "discriminator": disc}
                    for disc in ("", "", "restricted", "", "")],
    }
    detail = {"snapshot_id": "s2", "heading": "Details", "buttons": ["Return"]}
    agent = ui_agent.Session(AsyncMock(side_effect=[
        rows, {"status": "executed", "hit": "Details", "view": detail},
        {"status": "executed", "hit": "Return", "view": {**rows, "snapshot_id": "s3"}},
        {"status": "executed", "hit": "Details", "view": {**detail, "snapshot_id": "s4"}},
    ]))
    _call(agent, "ui_snapshot")
    _call(agent, "ui_click", snapshot_id="s1", ref="r4")
    returned, _ = _call(agent, "ui_click", snapshot_id="s2", ref="r0")
    assert set(returned["buttons"]) == {"r0"}
    _call(agent, "ui_click", snapshot_id="s3", ref="r0")
    table = agent.memory.nodes["st0"]
    assert table.ledger[("button", "Details", "", "docs#1")].status == "presumed_duplicate"
    assert table.ledger[("button", "Details", "", "docs#2")].status == "pending"


def test_family_divergence_on_code_profile_triggers_third_sample_and_keeps_heterogeneous_siblings():
    discriminators = ["draft", "draft", "draft", "published", "published"]
    table_view = {
        "snapshot_id": "s1",
        "location": "/posts",
        "heading": "Posts",
        "buttons": [
            {"role": "button", "name": "Inspect", "group": "posts", "discriminator": disc}
            for disc in discriminators
        ],
    }
    detail_template = {
        "location": "/posts/1",
        "heading": "Post detail",
        "buttons": [{"role": "link", "name": "Posts", "target": "/posts", "idempotent": True}],
    }
    draft_code = {"calls": [{"source": "posts.js", "line": 10, "count": 1}]}
    pub_code = {"calls": [{"source": "posts.js", "line": 20, "count": 1}]}

    agent = ui_agent.Session(
        AsyncMock(
            side_effect=[
                table_view,
                {"status": "executed", "hit": "Inspect", "code": draft_code, "view": {**detail_template, "snapshot_id": "s2"}},
                {"status": "executed", "hit": "Posts", "view": {**table_view, "snapshot_id": "s3"}},
                {"status": "executed", "hit": "Inspect", "code": pub_code, "view": {**detail_template, "snapshot_id": "s4"}},
                {"status": "executed", "hit": "Posts", "view": {**table_view, "snapshot_id": "s5"}},
                {"status": "executed", "hit": "Inspect", "code": draft_code, "view": {**detail_template, "snapshot_id": "s6"}},
            ]
        )
    )

    _call(agent, "ui_snapshot")
    _call(agent, "ui_click", snapshot_id="s1", ref="r0")  # Sample 1: posts#0 (draft)
    _call(agent, "ui_click", snapshot_id="s2", ref="r0")
    _call(agent, "ui_click", snapshot_id="s3", ref="r4")  # Sample 2: posts#4 (published) -> code diverges!
    after_diverge, _ = _call(agent, "ui_click", snapshot_id="s4", ref="r0")

    # Family did NOT collapse; middle sample posts#2 (r2, draft) is scheduled as sample #3 (k_max = 3)!
    assert set(after_diverge["buttons"]) == {"r2"}

    _call(agent, "ui_click", snapshot_id="s5", ref="r2")  # Sample 3: posts#2 (draft) matches posts#0 (draft)!
    st0 = agent.memory.nodes["st0"]
    # Remaining draft sibling posts#1 collapses as verified duplicate, while published sibling posts#3 stays pending!
    assert st0.ledger[("button", "Inspect", "", "posts#1")].status == "duplicate"
    pub_remaining = st0.ledger[("button", "Inspect", "", "posts#3")]
    assert pub_remaining.status == "pending" and pub_remaining.reason == "family_diverged"


# --- Stage 5: Fuzzy SimHash/dHash recognition & experimental threshold calibration ---


def test_fuzzy_simhash_absorbs_dynamic_counters_without_merging_distinct_controls():
    controls = [ui_memory.ControlSpec(name="Refresh"), ui_memory.ControlSpec(name="Settings", role="link", target="/settings")]
    body_prefix = (
        "Workspace telemetry pipeline connected primary storage replica active queue consumer ready "
        "background indexer online audit stream verified retention policy enforced metrics collector "
        "reporting cluster quorum established checkpoint persisted"
    )
    sig_a = ui_memory.build_signature(
        location="/dashboard?tab=live",
        context="page",
        structure="main>section+table",
        heading="Live Dashboard",
        message=f"{body_prefix} processed 142 events in 18 ms at 2026-12-17 19:01:02 status healthy",
        controls=controls,
    )
    sig_b = ui_memory.build_signature(
        location="/dashboard?tab=live",
        context="page",
        structure="main>section+table",
        heading="Live Dashboard",
        message=f"{body_prefix} processed 987 events in 21 ms at 2026-12-17 19:04:55 status healthy",
        controls=controls,
    )
    # Pure digit counters/timestamps drop out cleanly; minor one-word status drift stays within SimHash <= 6.
    assert ui_memory.match_signatures(sig_a, sig_b, ui_memory.IdentityConfig()) == "exact"

    sig_minor_word = ui_memory.build_signature(
        location="/dashboard",
        context="page",
        structure="main>section+table+span",
        heading="Live Dashboard",
        message=f"{body_prefix} processed 987 events in 21 ms at 2026-12-17 19:04:55 status nominal",
        controls=controls,
    )
    assert ui_memory.hamming64(sig_a.simhash, sig_minor_word.simhash) <= ui_memory.SIMHASH_THRESHOLD
    assert ui_memory.match_signatures(sig_a, sig_minor_word, ui_memory.IdentityConfig()) == "fuzzy"

    # Changing control enabled state MUST NOT merge even if text is identical!
    disabled_controls = [
        ui_memory.ControlSpec(name="Refresh", disabled=True),
        ui_memory.ControlSpec(name="Settings", role="link", target="/settings"),
    ]
    sig_disabled = ui_memory.build_signature(
        location="/dashboard",
        context="page",
        structure="main>section+table",
        heading="Live Dashboard",
        message="Processed 142 events in 18 ms at 2026-12-17 19:01:02 status healthy",
        controls=disabled_controls,
    )
    assert ui_memory.match_signatures(sig_a, sig_disabled, ui_memory.IdentityConfig()) is None


def test_identity_keeps_unicode_labels_and_ignores_only_standalone_counters():
    save = ui_memory.simhash64("保存 1")
    assert save == ui_memory.simhash64("保存 200")
    assert ui_memory.hamming64(save, ui_memory.simhash64("削除 1")) > ui_memory.SIMHASH_THRESHOLD
    assert ui_memory.simhash64("A12") != ui_memory.simhash64("A13")


def test_index_compares_only_the_current_route_and_context(monkeypatch):
    memory = ui_memory.SessionMemory()
    view = dict(structure="list", heading="Items", message="", controls=[(1, ui_memory.ControlSpec("Open"))])
    for location in ("/other", "/account", "/search"):
        memory.observe_state(location=location, context="page", **view)
    memory.observe_state(location="/items/12", context="modal", **view)
    page, _ = memory.observe_state(location="/items/12", context="page", **view)
    compared = []
    match = ui_memory.match_signatures

    def trace(left, right, config):
        compared.append(left)
        return match(left, right, config)

    monkeypatch.setattr(ui_memory, "match_signatures", trace)
    node, kind = memory.observe_state(location="/items/34?ref=ignored", context="page", **view)
    assert compared == [page.signature]
    assert node is page and kind == "exact"


def test_live_index_prefers_an_exact_late_crop_to_an_earlier_fuzzy_match():
    memory = ui_memory.SessionMemory()
    view = dict(location="", heading="Canvas", context="window", message="", controls=[])
    first, _ = memory.observe_state(structure="first", **view)
    second, _ = memory.observe_state(structure="second", **view)
    assert first is not second
    rows = [list(range(9)) for _ in range(8)]
    exact = _make_gray_png(rows)
    rows[0][0] = 8
    near = _make_gray_png(rows)
    assert memory.attach_crop_hash(first.state_id, near) is not None
    assert memory.attach_crop_hash(second.state_id, exact) is not None
    node, kind = memory.observe_state(structure="second", png=exact, **view)
    assert ui_memory.match_signatures(first.signature, node.signature, memory.identity) == "fuzzy"
    assert node is second and kind == "exact"
    opposite = _make_gray_png([list(reversed(range(9))) for _ in range(8)])
    _, kind = memory.observe_state(structure="second", png=opposite, **view)
    assert kind == "new"


def test_png_decoder_bounds_metadata_palette_and_compressed_payload():
    gray = _make_gray_png([list(range(9)) for _ in range(8)])
    signature, body = gray[:8], gray[33:]
    header = _png_chunk(b"IHDR", struct.pack(">IIBBBBB", 9, 8, 8, 3, 0, 0, 0))
    palette = _png_chunk(b"PLTE", b"".join(bytes([n]) * 3 for n in range(9)))
    assert ui_memory.dhash64_png(signature + header + palette + body) == ui_memory.dhash64_png(gray)
    assert ui_memory.dhash64_png(signature + header + body) is None
    assert ui_memory.dhash64_png(signature + header + _png_chunk(b"PLTE", b"oops") + body) is None
    # Untrusted compressed text must never reach the decoder.
    extra = _png_chunk(b"zTXt", b"label\0\0" + zlib.compress(bytes(2**21)))
    assert ui_memory.dhash64_png(gray[:33] + extra + body) == ui_memory.dhash64_png(gray)
    assert ui_memory.dhash64_png(gray[:33] + gray[8:]) is None
    assert ui_memory.dhash64_png(gray + b"extra") is None
    for w, h in ((8193, 1), (1, 8193), (2048, 1025)):
        ihdr = _png_chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0))
        assert ui_memory.dhash64_png(signature + ihdr + body) is None
    for raw in (bytes([5]) + bytes(79), bytes(79), bytes(81)):
        assert ui_memory.dhash64_png(gray[:33] + _png_chunk(b"IDAT", zlib.compress(raw)) + gray[-12:]) is None


def test_corrupt_or_overlong_png_does_not_contribute_a_hash():
    png = _make_gray_png([[0, 1, 2]])
    assert ui_memory.dhash64_png(png[:-12]) is None
    assert ui_memory.dhash64_png(png[:-1] + b"\0") is None
    overlong = png[:33] + _png_chunk(b"IDAT", zlib.compress(bytes(100_000))) + png[-12:]
    assert ui_memory.dhash64_png(overlong) is None


def test_visual_only_click_without_changed_observation_cannot_be_retried():
    screen = {"snapshot_id": "s1", "buttons": [], "heading": "Canvas", "capture": True, "point": True}
    png = _make_gray_png([list(range(9)) for _ in range(8)])
    agent = ui_agent.Session(AsyncMock(side_effect=[
        screen,
        {"status": "captured", "view": {**screen, "snapshot_id": "s2"}, "png": png,
         "image_id": "i1", "width": 9, "height": 8},
        {"status": "executed", "hit": "Dot", "view": {**screen, "snapshot_id": "s3"}},
    ]), capture=True, point=True, share_pixels=True)
    _call(agent, "ui_snapshot")
    _call(agent, "ui_screenshot", snapshot_id="s1")
    final, _ = _call(agent, "ui_click_point", snapshot_id="s2", image_id="i1", x=1, y=1)
    assert agent.status == "no_progress" and final["actions"] == []
    assert len(agent.memory.nodes) == 1


def test_visual_only_png_dhash_matches_minor_noise_and_never_merges_modal_with_page():
    # 18 levels must fit in 8 bits. A step of 20 wrapped at column 13.
    horiz_ramp = [[col * 14 for col in range(18)] for _ in range(16)]
    # dHash compares cell means: a 2x2 cell brighter by 40 flips the one comparison it wins.
    slightly_noisy = [
        [(col * 14 + (40 if (r in (6, 7) and col in (8, 9)) else 0)) for col in range(18)]
        for r in range(16)
    ]
    inverted_ramp = [[(17 - col) * 14 for col in range(18)] for _ in range(16)]

    png_base = _make_gray_png(horiz_ramp, filter_kind=1)
    png_noisy = _make_gray_png(slightly_noisy, filter_kind=2)
    png_inverted = _make_gray_png(inverted_ramp, filter_kind=0)

    dh_base = ui_memory.dhash64_png(png_base)
    dh_noisy = ui_memory.dhash64_png(png_noisy)
    dh_inverted = ui_memory.dhash64_png(png_inverted)
    assert dh_base is not None and dh_noisy is not None and dh_inverted is not None
    assert ui_memory.hamming64(dh_base, dh_noisy) == 1 <= ui_memory.DHASH_THRESHOLD
    assert ui_memory.hamming64(dh_base, dh_inverted) == 64

    sig_canvas_a = ui_memory.build_signature(
        location="", context="window", structure="canvas", heading="Canvas App", message="Frame 1", controls=[], png=png_base
    )
    sig_canvas_b = ui_memory.build_signature(
        location="", context="window", structure="canvas", heading="Canvas App", message="Frame 2", controls=[], png=png_noisy
    )
    sig_canvas_inv = ui_memory.build_signature(
        location="", context="window", structure="canvas", heading="Canvas App", message="Frame 3", controls=[], png=png_inverted
    )
    sig_modal_same_png = ui_memory.build_signature(
        location="", context="modal", structure="canvas", heading="Canvas App", message="Frame 1", controls=[], png=png_base
    )

    cfg = ui_memory.IdentityConfig()
    assert ui_memory.match_signatures(sig_canvas_a, sig_canvas_b, cfg) == "fuzzy"
    assert ui_memory.match_signatures(sig_canvas_a, sig_canvas_inv, cfg) is None
    assert ui_memory.match_signatures(sig_canvas_a, sig_modal_same_png, cfg) is None


def test_dhash_reads_every_pixel_of_a_cell_not_one_sample():
    # Same even columns, opposite odd ones: one pixel per cell read both crops as the same image.
    ramp = [[col * 14 for col in range(18)] for _ in range(16)]
    stripes = [[col * 14 if col % 2 == 0 else 255 - col * 14 for col in range(18)] for _ in range(16)]
    assert [row[::2] for row in ramp] == [row[::2] for row in stripes]
    ramp_hash = ui_memory.dhash64_png(_make_gray_png(ramp))
    stripes_hash = ui_memory.dhash64_png(_make_gray_png(stripes))
    assert ui_memory.hamming64(ramp_hash, stripes_hash) == 64


def test_calibrate_thresholds_minimizes_false_merges_before_false_splits():
    ctrl = [ui_memory.ControlSpec(name="Run")]
    base = ui_memory.StateSignature(
        container="/lab",
        raw_location="/lab",
        context="page",
        structure="s1",
        action_signature=(ctrl[0].action_item(),),
        control_states=(ctrl[0].state_item(),),
        simhash=0b0,
        dhash=0b0,
        visual_only=False,
    )
    same_pair = ui_memory.StateSignature(
        container="/lab",
        raw_location="/lab",
        context="page",
        structure="s2",
        action_signature=base.action_signature,
        control_states=base.control_states,
        simhash=(1 << 5) - 1,  # Hamming distance 5
        dhash=(1 << 7) - 1,    # Hamming distance 7
        visual_only=False,
    )
    distinct_pair = ui_memory.StateSignature(
        container="/lab",
        raw_location="/lab",
        context="page",
        structure="s3",
        action_signature=base.action_signature,
        control_states=base.control_states,
        simhash=(1 << 8) - 1,  # Hamming distance 8 -> would falsely merge if simhash_threshold >= 8!
        dhash=(1 << 7) - 1,
        visual_only=False,
    )

    result = ui_memory.calibrate_thresholds(
        pairs=[(base, same_pair, True), (base, distinct_pair, False)],
        simhash_candidates=(4, 6, 8, 10),
        dhash_candidates=(6, 8, 10),
    )
    assert result.false_merges == 0
    assert result.false_splits == 0
    assert result.simhash_threshold == 6
    assert result.dhash_threshold == 8
