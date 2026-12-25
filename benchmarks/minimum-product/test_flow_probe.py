"""Reconcile guided Kiri runs and the two labelled paths. No contact with a live deployment."""
import json
import os
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
CASES = ("linkding", "robot-shop")


def route(case, request):
    """Replay one press against the pinned reference routes, with the gateway addresses as seen by Chromium."""
    from daodan.core import flows
    from daodan.core.link_types import REST

    reference = json.loads((HERE.parents[1] / "examples" / case / "graph.json").read_bytes())
    # Only the web client initiated the gestures. The load generator has an identical route.
    offers = [{"symbol": row["handler"], "site": row["caller"],
               "key": REST.key(case, row["method"], row.get("address", row["path"]))}
              for row in reference["routes"] if row.get("handler") and row.get("from", "web") == "web"]
    call = {"symbol": "browser", "site": request["path"],
            "key": REST.key(case, request["method"], request["path"]),
            "control": {k: request[k] for k in ("run_id", "press_id")},
            "request": {k: request[k] for k in ("method", "path", "status")}}
    gaps = []
    [edge] = flows._join_observed_routes([call], [o for o in offers if o["key"]], [], gaps)
    assert not gaps and edge["observed"]["control"] == call["control"]
    assert edge["observed"]["request"] == call["request"]
    return edge["to"]


def outcome(case, row):
    """Use only the observations. Withhold a verdict when the two sides disagree."""
    requests = row["requests"]
    assert requests[0]["run_id"] and len({r["run_id"] for r in requests}) == 1
    assert [r["press_id"] for r in requests] == ([1] if case == "linkding" else [1, 2])
    if case == "linkding":
        [request] = requests
        assert request["status"] == 302 and row["location"] == "/bookmarks/close"
        assert route(case, request) == "bookmarks/views/bookmarks.py::new"
        assert row["recorded"] and row["calls"] == [
            ["bookmarks/views/bookmarks.py", 225, "save"], ["bookmarks/forms.py", 97, "create_bookmark"],
            ["bookmarks/services/bookmarks.py", 35, "save"]]
        assert row["confirmation"] == "You can now close this window." and row["before"] == 0
        if row["after"] == 1 and row["visible"] is True:
            return "verified"
        if row["after"] == 0 and row["visible"] is False:
            return "missing bookmark"
    else:
        assert case == "robot-shop"
        assert all(route(case, r) == "cart/server.js:139" for r in requests)
        status = [r["status"] for r in requests]
        totals = row["totals"]
        assert row["replies"] == [[200, t] for t in totals]
        assert row["menu"] == [f"€{t}.00" for t in totals]
        if row["log"] == ["product", "cart"] * 2 and totals == [67, 134]:
            if status == [200, 200] and row["stored"] == [[1, 67], [2, 134]]:
                return "verified"
        if row["log"] == ["product", "product", "cart", "cart"] and totals == [67, 67]:
            if status == ["unanswered", 200] and row["stored"] == [[1, 67]]:
                return "missing second item"
    return "incomplete"


def check(report):
    case = report["case"]
    reference = HERE.parents[1] / "examples" / case
    assert report["commit"] == json.loads((reference / "source.json").read_bytes())["commit"]
    assert report["commit"] == json.loads((reference / "system.json").read_bytes())["commit"]
    missing = "missing bookmark" if case == "linkding" else "missing second item"
    return [(row["control"], outcome(case, row), missing if row["control"] else "verified")
            for row in report["trials"]]


@pytest.mark.parametrize("case", CASES)
def test_real_kiri_flow(case, tmp_path):
    if os.getenv("W4_FLOW") != case:
        pytest.skip("requires a Kiri VM and a selected W4 case")
    from flow_probe import run
    report = run(case, tmp_path)
    trials = check(report)
    retry = case == "robot-shop" and os.getenv("W4_CONTROL_ONLY") == "1"
    assert [control for control, _, _ in trials] == ([True] if retry else [False, True])
    assert len({t["requests"][0]["run_id"] for t in report["trials"]}) == len(trials)
    print("W4_FLOW_RESULT", json.dumps(report), flush=True)
    for _, result, expected in trials:
        assert result == expected


def saved():
    return [json.loads(line) for line in (HERE / "results/web-flows.jsonl").read_bytes().splitlines()]


def test_frozen_runs():
    passed, failed, seen = {}, [], set()
    for report in saved():
        assert report["run"] and len(report["daodan"]) == 40
        successes = passed.setdefault(report["daodan"], [])
        for trial, (control, result, expected) in zip(report["trials"], check(report), strict=True):
            visit = trial["requests"][0]["run_id"]
            assert visit not in seen
            seen.add(visit)
            if result == expected:
                successes.append((report["case"], control))
            else:
                failed.append((report["run"], report["case"], control, result))
    assert failed == [("ap-NogoRHGWU8uyWiI5xfNHRm", "robot-shop", True, "incomplete")]
    assert len(passed) >= 2
    for successes in passed.values():
        assert sorted(successes) == [(case, control) for case in CASES for control in (False, True)]


def test_separate_runs_and_incomplete_evidence_cannot_be_combined():
    for report in saved():
        for row in report["trials"]:
            if report["case"] == "robot-shop":
                row["requests"][1]["run_id"] = "another run"
                with pytest.raises(AssertionError):
                    outcome(report["case"], row)
            else:
                row["visible"] = not row["visible"]
                assert outcome(report["case"], row) == "incomplete"
