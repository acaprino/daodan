"""Negative and open-exploration controls for the pinned ConvertX benchmark."""
import asyncio
import sys
from pathlib import Path
from unittest.mock import AsyncMock, Mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks/ui-vision"))
import convertx_probe as probe  # noqa: E402
import ui_agent  # noqa: E402


def test_unknown_source_is_rejected_before_extraction_or_launch(tmp_path, monkeypatch):
    launch = Mock()
    monkeypatch.setattr(probe.container, "run_in_container", launch)
    archive = tmp_path / "source.tgz"
    archive.write_bytes(b"unexpected archive")
    with pytest.raises(ValueError, match="Unexpected ConvertX"):
        probe.run(archive, "script")
    launch.assert_not_called()


def _baseline_fixture():
    origin = "http://localhost:3000"
    calls = [{"source": path, "line": line, "count": 1} for path, line in probe.LOCATIONS]
    link = {"state": "pressed", "role": "link", "name": "History", "navigated": origin + "/history"}
    checkbox = {"state": "pressed", "role": "checkbox", "name": "Select all", "calls": calls[1:]}
    form = {
        "state": "pressed",
        "role": "button",
        "calls": calls[:1],
        "revealed": [link, checkbox],
        "arrival": {"url": origin + "/", "login": False, "controls": [{"role": "link", "name": "History"}]},
    }
    report = {
        "origin": origin,
        "pages": [{"controls": [form]}],
        "totals": {"failed": 0, "pressed": 3},
        "visits": {"opened": 3, "closed": 3},
    }
    proof = {"users": 1, "jobs": 1, "file_names": 0}
    return origin, calls, link, checkbox, form, report, proof


@pytest.mark.parametrize(
    "fault",
    ["navigation", "count", "missing", "extra", "wrong_action", "replay", "unclosed", "repeated", "self_link"],
)
def test_visible_success_alone_does_not_prove_coverage(fault):
    origin, calls, link, checkbox, form, report, proof = _baseline_fixture()
    assert probe.evidence(report, proof, "native")["verified"]
    if fault == "navigation":
        checkbox["navigated"] = link["navigated"]
    elif fault == "count":
        calls[-1]["count"] = 0
    elif fault == "missing":
        checkbox["calls"].pop()
    elif fault == "extra":
        checkbox["calls"].append({"source": "/private", "line": 2, "count": 1})
    elif fault == "wrong_action":
        link["calls"] = [checkbox["calls"].pop()]
    elif fault == "replay":
        proof["users"] = 2
    elif fault == "unclosed":
        report["visits"]["closed"] -= 1
    elif fault == "repeated":
        duplicate = {"state": "pressed", "role": "checkbox", "name": "Select all", "calls": []}
        form["revealed"].append(duplicate)
        report["totals"]["pressed"] = 4
    else:
        link["navigated"] = origin + "/"
    result = probe.evidence(report, proof, "native")
    assert not result["verified"] and "/private" not in str(result)


def test_open_exploration_accepts_additional_routes_and_client_functions():
    origin, _, link, checkbox, form, report, proof = _baseline_fixture()
    account = {"state": "pressed", "role": "link", "name": "Account", "navigated": origin + "/account"}
    format_pick = {
        "state": "pressed",
        "role": "button",
        "name": "png",
        "calls": [{"source": "/script.ts", "line": 88, "count": 1}],
    }
    form["revealed"] = [format_pick, account, link, checkbox]
    report["totals"]["pressed"] = 5
    measures = probe.evidence(report, proof, "native")
    assert measures["verified"] and measures["routes"] == 3
    assert "public/script.ts:88" in measures["locations"]
    assert "guided_names" not in probe.evaluate("script", probe.evidence(
        {**report, "pages": [{"controls": [{**form, "revealed": []}]}], "totals": {"failed": 0, "pressed": 1}},
        proof,
        "script",
    ))
    assert probe.GOAL == ui_agent.GOAL


@pytest.mark.parametrize("raw", [
    None, {"recorded": False, "calls": []}, {"recorded": True, "calls": [], "joined": []},
    {"recorded": True, "calls": [{"source": "/secret.ts", "line": 2, "count": 1}]},
    {"recorded": True, "calls": [{"source": "/history.ts", "line": 45, "count": True}]},
    {"recorded": True, "calls": [], "server_sites": [{"file": "src/index.tsx", "line": 3, "name": "private"}]},
    {"recorded": True, "calls": [], "server_sites": [{"file": "", "line": 3}]},
    {"recorded": True, "calls": [], "server_sites": None},
])
def test_invalid_or_unmapped_live_evidence_is_unknown(raw):
    assert probe._browser_interval(raw) is None


def test_server_sites_pass_with_file_and_line_only():
    sites = [{"file": "src/pages/history.tsx", "line": 12}]
    assert probe._browser_interval({"recorded": True, "calls": [], "server_sites": sites}) == {
        "recorded": True, "calls": [], "server_sites": sites}


@pytest.mark.parametrize("mode", ["native", "frontier"])
@pytest.mark.parametrize("swap", [False, True])
def test_each_live_interval_must_match_its_press_even_with_the_same_total(monkeypatch, swap, mode):
    _, _, _, checkbox, _, report, proof = _baseline_fixture()
    empty, selection = [], checkbox["calls"]
    before, after = (selection, empty) if swap else (empty, selection)
    exchange = AsyncMock(side_effect=[
        {"snapshot_id": "s1", "heading": "Home", "buttons": ["History"]},
        {"status": "executed", "hit": "History", "code": {"recorded": True, "calls": before},
         "view": {"snapshot_id": "s2", "heading": "History", "buttons": ["Select all"]}},
        {"status": "executed", "hit": "Select all", "code": {"recorded": True, "calls": after},
         "view": {"snapshot_id": "s3", "heading": "Selected", "buttons": []}},
        {"closed": True},
    ])

    async def loop(session, profile, binary):
        assert mode == "native", "The local planner must not invoke Mukade"
        await session.call("ui_snapshot")
        for sid in ("s1", "s2"):
            view, _ = await session.call("ui_click", snapshot_id=sid, ref="r0")
            assert "history.ts" not in str(view) and "code" not in view
        return {
            "schema": "mukade.ask/1", "ok": True, "truncated": False, "text": "DONE", "tool_rounds": 3,
            "tool_calls": [{"server": "daodan", "name": name, "is_error": False} for name in session.calls],
        }

    monkeypatch.setattr(probe.agent_probe, "run_loop", loop)
    outcome = asyncio.run(probe.guide(exchange, mode, None, None))
    expected_author = "script" if mode == "frontier" else "model"
    assert [edge.author for edge in outcome[0].memory.edges] == [expected_author] * 2
    result = probe.evaluate(mode, probe.evidence(report, proof, mode), outcome)
    assert result["verified"] and sum(result["new_browser_sites"]) == 3
    assert result["passed"] == result["intervals_match"] == (not swap)
    assert result["status"] == ("evidence_mismatch" if swap else "confirmed")
    assert "guided_sites" not in result and "guided_names" not in result
