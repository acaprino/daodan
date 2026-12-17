"""Negative and open-exploration controls for the pinned ConvertX benchmark."""
import sys
from pathlib import Path
from unittest.mock import Mock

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
