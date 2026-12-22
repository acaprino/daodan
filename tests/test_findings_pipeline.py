"""The pipeline's contract across steps: whose observed calls step 8 reports, and that step 9 runs whenever selected. A
test marked `xfail` asserts the correct behaviour of a defect still open (its reason says which); once the defect is
fixed it passes, the strict marker fails the run, and the marker goes."""
from __future__ import annotations

from pathlib import Path

import pytest

from daodan.core import modules, pipeline, resolve_edges, snapshot
from daodan.core.pipeline import events

OBSERVED = {"edges": 4, "sites": 3, "closed": {"unresolved": 1}, "resolver": "python-sys-monitoring",
            "at": "2026-12-01T10:00:00.000000Z", "tests": [{"root": ".", "runner": "pytest", "state": "ran"}],
            "files": {"executed": 2, "not_executed": []}}


@pytest.mark.parametrize("dynamic_result", [
    pytest.param({"requested": True, "languages": {"python": {
        "state": "unavailable", "reason": "the tests run only in a container: no container engine"}}},
        id="this-run-unavailable"),
    pytest.param({"requested": True, "languages": {"python": {
        "state": "failed", "reason": "restore failed: uv sync exited 1"}}}, id="this-run-failed"),
    pytest.param({"languages": {}, "requested": False, "skipped": "the dynamic step is off (run_commands=none)"},
                 id="this-run-off"),
])
def test_observed_rows_of_an_earlier_run_are_not_presented_as_this_run(tmp_path, monkeypatch, dynamic_result):
    """The store still holds the observed rows of an earlier run (coverage `observed` with its `at`), and this
    analysis's dynamic step was unavailable, failed or off. Correct: step 8 says the observed calls are not this
    analysis's: a gap for python, and a verdict other than `ready` (F9, R3-29)."""
    monkeypatch.setattr(modules, "ensure_graph", lambda manifest, **kwargs: {"state": "fresh"})
    monkeypatch.setattr(resolve_edges, "edge_state", lambda manifest: {
        "state": "fresh", "languages": {"python": {"state": "fresh", "coverage": {"observed": OBSERVED}}}})
    monkeypatch.setattr(pipeline.AssembleGraph, "routes", staticmethod(lambda context, say: None))
    seen: list[dict] = []
    bus = events.Bus()
    bus.subscribe(seen.append)
    context = pipeline.Context(tmp_path / "manifest.sqlite", bus)
    context.results[pipeline.RunAndObserve.NAME] = dynamic_result
    assembly = pipeline.AssembleGraph.run(context)["assembly"]
    assert assembly["state"] != "ready" and any(g.get("language") == "python" for g in assembly["gaps"]), {
        "assembly": assembly, "events": [(e["kind"], e["message"][:80]) for e in seen]}
    [historical] = [gap for gap in assembly["gaps"] if gap["kind"] == "observed-earlier"]
    assert historical["at_by_run"] == {"tests": OBSERVED["at"]}
    reason = dynamic_result.get("skipped") or dynamic_result["languages"]["python"]["reason"]
    assert reason in historical["detail"]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "When `link_calls` fails, `check_dependencies` (step 9) does not start, although step 9 runs whenever selected, "
    "independent of the graph's completeness (F16, R3-33)"))
@pytest.mark.parametrize("failure", [OSError("No space left on device"),
                                     pipeline.StepFailed("the analyzers' pass could not start", "analyze again")],
                         ids=["unforeseen-error", "step-failed"])
def test_check_dependencies_runs_when_link_calls_fails(tmp_path, monkeypatch, failure):
    """`link_calls` fails with an unforeseen error or a `StepFailed`. Correct: `check_dependencies` still starts, so
    the security record of an earlier pass is not left as this one's."""
    project = tmp_path / "proj"
    project.mkdir()
    (project / "app.py").write_text("def main():\n    return 1\n", encoding="utf-8")
    (project / "requirements.txt").write_text("requests==2.0.0\n", encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(Path(project), manifest)
    pipeline.run(manifest, stop="find_modules", fast_scan=True)

    def broken(*args, **kwargs):
        raise failure
    monkeypatch.setattr(resolve_edges, "run_pass", broken)
    seen: list[dict] = []
    raised = None
    try:
        pipeline.run(manifest, start="link_calls", fast_scan=True, listeners=[seen.append])
    except Exception as error:  # noqa: BLE001 - an unforeseen error reaches the caller; the events are the evidence
        raised = f"{type(error).__name__}: {error}"
    steps = [(e["step"], e["kind"]) for e in seen if e["kind"].startswith("step.")]
    if ("link_calls", "step.failed") not in steps:
        pytest.fail(f"setup: link_calls did not fail: {steps} {raised}")
    assert any(step == "check_dependencies" for step, _ in steps), {"steps": steps, "raised": raised}
