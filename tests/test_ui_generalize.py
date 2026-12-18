"""Only recorded control evidence can qualify an arm in the cross-project benchmark."""
import asyncio
import base64
from hashlib import sha256
import io
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks/ui-vision"))
import generalize  # noqa: E402
from test_codebase_map_dynamic import BOX_LIB, GET, PUT, static_store, write_project  # noqa: E402

APP = {"family": "python", "declared_in": "pyproject.toml"}


def test_only_the_exact_reviewed_crop_may_cross_the_advisor_boundary():
    from test_ui_hybrid import CROP

    png = CROP["png"]
    response = {**CROP, "png": base64.b64encode(png).decode()}
    policy = {"region": [10, 12, 40, 20], "sha256": sha256(png).hexdigest()}
    assert generalize.approved_crop(response, policy, len(png)) == CROP
    for changed in (None, {}, dict(policy, region=[10, 12, 20, 40]), dict(policy, sha256="wrong")):
        with pytest.raises(ValueError):
            generalize.approved_crop(response, changed, len(png))
    with pytest.raises(ValueError):
        generalize.approved_crop(response, policy, len(png) - 1)
    with pytest.raises(ValueError):
        generalize.approved_crop(dict(response, png=base64.b64encode(png + b"hidden").decode()), policy, 1000)


def test_visual_press_and_code_attribution_are_separate(tmp_path):
    row = measured(tmp_path, [control(role="point", name="Visual action", server_sites=[])])
    assert row["totals"]["pressed"] == row["intervals"] == 1
    assert row["joined"] == 0 and row["functions"] == []


def test_visual_credit_needs_agreement_between_both_processes_and_the_report():
    def evaluate(role="point", **overrides):
        row = {"closed": True, "functions": ["a"], "protocol": [None], "session": {"gestures": {"model": 1}},
               "visual": {"captures": 1, "confirmed": 1, "bytes": 150}, **overrides}
        generalize.check_receipt(row, ["Go"], {"pages": [{"controls": [control(role=role, occurrence=0)]}]})
        return row

    assert evaluate()["visual"]["confirmed"] == 1
    for row in (evaluate(role="button"), evaluate(closed=False), evaluate(protocol=["tool_trace"]),
                evaluate(session={"gestures": {"script": 1}})):
        assert row["gap"] == "evidence_mismatch" and row["visual"]["confirmed"] == 0
        assert "functions" not in row


def test_host_validates_the_new_region_and_never_approves_the_same_image_twice():
    from test_ui_hybrid import CROP

    raw = CROP["png"]
    response = {**CROP, "png": base64.b64encode(raw).decode(), "view": {"structure": "region-1"}}
    available = {"region-1": {"region": [1, 3, 40, 20], "sha256": sha256(raw).hexdigest()}}
    with pytest.raises(ValueError):
        generalize.consume_crop({**response, "view": {"structure": "region-0"}}, available, 1000)
    assert generalize.consume_crop(response, available, 1000)["png"] == raw
    with pytest.raises(ValueError):
        generalize.consume_crop(response, available, 1000)


def test_hash_only_grant_is_still_single_use_and_bound_to_the_image():
    from test_ui_hybrid import CROP

    raw = CROP["png"]
    response = {**CROP, "png": base64.b64encode(raw).decode(), "view": {"structure": "region-0"}}
    for grant in ({"sha256": "wrong"}, {"region": [10, 12, 40, 20]}):
        with pytest.raises(ValueError):
            generalize.consume_crop(response, {"region-0": grant}, 1000)
    available = {"region-0": {"sha256": sha256(raw).hexdigest()}}
    assert generalize.consume_crop(response, available, 1000)["png"] == raw
    with pytest.raises(ValueError):
        generalize.consume_crop(response, available, 1000)


def test_mixed_receipts_require_the_same_gesture_order_and_capture_evidence():
    def evaluate(order=("ref", "point"), captures=1, protocol=(None,)):
        row = {"closed": True, "functions": ["a"], "protocol": list(protocol), "automatic": True,
               "session": {"gestures": {"model": 1, "script": 1}},
               "visual": {"captures": captures, "confirmed": 1, "bytes": 130, "order": list(order)}}
        items = [control(role="button"), control(role="point", occurrence=0)]
        generalize.check_receipt(row, ["Go", "Go"], {"pages": [{"controls": items}]})
        return row

    assert evaluate()["visual"]["confirmed"] == 1
    for row in (evaluate(("point", "ref")), evaluate(captures=0), evaluate(protocol=())):
        assert row["gap"] == "evidence_mismatch" and row["visual"]["confirmed"] == 0
        assert "functions" not in row


def test_two_visual_receipts_in_order_or_keep_the_confirmed_prefix():
    def evaluate(order, intervals):
        row = {"closed": True, "protocol": [None], "sequence": True, "intervals": intervals,
               "session": {"gestures": {"model": 2}, "status": "exhausted" if len(order) == 2 else "unknown"},
               "visual": {"captures": 2, "confirmed": len(order), "bytes": 130}}
        items = [control(role="point", occurrence=i) for i in order]
        generalize.check_receipt(row, ["Go"] * len(order), {"pages": [{"controls": items}]})
        return row["visual"]

    assert evaluate([0, 1], 2)["complete"]
    assert not evaluate([0, 1], 1)["complete"]
    assert evaluate([1, 0], 2)["confirmed"] == 0
    assert evaluate([0], 1)["confirmed"] == 1
    assert not evaluate([0], 1)["complete"]


@pytest.mark.parametrize("vision", [False, True])
def test_advisor_returns_pixels_only_as_a_separate_image_on_a_visual_lease(monkeypatch, capsys, vision):
    from test_ui_hybrid import CROP

    view = {"snapshot_id": "id", "actions": []}
    payload = {"view": view, "png": base64.b64encode(CROP["png"]).decode()}
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(payload) + "\n"))
    monkeypatch.setattr(generalize.agent_probe, "settings", lambda _: ("test", None))

    async def loop(session, profile, binary):
        assert ("ui_screenshot" in session.commands) is vision
        assert ("ui_click_point" in session.commands) is vision
        assert await session.call("ui_screenshot", snapshot_id="id") == (view, CROP["png"] if vision else None)
        return {"text": "DONE"}

    monkeypatch.setattr(generalize.agent_probe, "run_loop", loop)
    asyncio.run(generalize.brain(vision))
    assert [json.loads(line) for line in capsys.readouterr().out.splitlines()] == [
        {"tool": "ui_screenshot", "args": {"snapshot_id": "id"}}, {"reply": {"text": "DONE"}}]


def measured(tmp_path, controls, *, left=None):
    _, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    static_store(manifest)
    out = tmp_path / "out"
    (out / "app-0.json").write_text(json.dumps({"state": "ready", "left": left or []}))
    (out / "explore-0.json").write_text(json.dumps({
        "pages": [{"url": "window:/", "controls": controls}], "totals": {"pressed": 1},
    }))
    result = {}
    generalize.measure(manifest, APP, tmp_path, result)
    return result


def control(**kwargs):
    return {"role": "button", "name": "Go", "state": "pressed", **kwargs}


def test_only_project_functions_from_confirmed_intervals_count(tmp_path):
    pressed = control(server_sites=[GET, GET], handler={"url": "lib.py", "line": 17, "name": "twice"})
    failed = control(state="failed", server_sites=[PUT])
    row = measured(tmp_path, [pressed, failed])
    assert len(row["functions"]) == 2  # use and get, once each, no put or twice
    assert row["totals"] == {"pressed": 1, "failed": 1, "skipped": 0}
    assert row["intervals"] == row["joined"] == 1
    assert "Go" not in json.dumps(row)


@pytest.mark.parametrize(("extra", "gap"), [
    ({}, "no_recorded_interval"),
    ({"server_sites": [{"line": 3}]}, "invalid_interval"),
    ({"server_sites": [GET], "joined": []}, "no_exploration"),
    ({"state": "failed"}, "count_mismatch"),
])
def test_gaps_are_not_zero_coverage(tmp_path, extra, gap):
    row = measured(tmp_path, [control(**extra)])
    assert row["gap"] == gap and "functions" not in row


def test_recorded_empty_interval_is_distinct_from_failed_teardown(tmp_path):
    assert measured(tmp_path / "a", [control(server_sites=[])])["functions"] == []
    assert measured(tmp_path / "b", [control(server_sites=[GET])], left=["pid"])["gap"] == "driver_incomplete"


def test_replacements_are_not_gains_and_missing_evidence_is_inconclusive():
    first = {"stage": "frontier", "functions": ["a", "b"], "intervals": 2, "case": "one",
             "commit": "rev", "surface": "desktop", "index": {}, "totals": {"pressed": 2, "failed": 0}}
    first["session"] = {"status": "budget", "leases": []}
    second = {**first, "stage": "hybrid", "functions": ["b", "c"], "session": {"status": "budget", "leases": [{}]}}
    first["before_press"] = ["c"]
    assert generalize.compare(first, second) == {
        "comparison": "measured", "added": ["c"], "lost": ["a"], "added_seen_before_press": ["c"]}
    for change in ({"gap": "no_exploration"}, {"intervals": 1}, {"commit": "other"}):
        assert generalize.compare(first, {**second, **change})["comparison"] != "measured"
    assert generalize.compare(first, {**second, "session": first["session"]})["comparison"] == "no_handoff"
    assert generalize.compare(first, {**second, "session": {"status": "stale"}})["comparison"] == "incomplete"


def test_pre_click_marker_depends_on_driver_and_never_uses_the_closing_mark(tmp_path):
    _, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    static_store(manifest)
    folder = tmp_path / "out" / "intervals-0"
    folder.mkdir()
    for mark, site in enumerate((GET, PUT)):
        (folder / f"interval-{mark}-20.json").write_text(json.dumps({"sites": [site]}))
    one = {**APP, "surface": "web"}
    prior = generalize.before_press(manifest, one, folder.parent, "hybrid")
    assert "lib.py::get" in prior and "lib.py::put" not in prior
    for surface, stage in (("web", "script"), ("desktop", "hybrid")):
        prior = generalize.before_press(manifest, {**APP, "surface": surface}, folder.parent, stage)
        assert "lib.py::put" in prior and "lib.py::get" not in prior
