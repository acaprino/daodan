"""The answers that ended the system map on Bank of Anthos, given again to the App without a model (D20.1, D20.2).

The texts are read from the sessions kept in `benchmarks/blind-discovery/results`, never copied here. Run 1 kept only its
cause: its answer is written here from that cause."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from daodan.core import app as launcher
from daodan.core import engines, flow_questions, mcp_service

RESULTS = Path(__file__).parents[1] / "benchmarks" / "blind-discovery" / "results"
CONTROL = {"kind": "controllo dell'interfaccia"}
OPEN = {"disposition": "unresolved", "reason": "no write is proved"}


def session(run: int) -> dict:
    return json.loads((RESULTS / f"bank-of-anthos-qwen4-sessions{run}.json").read_text(encoding="utf-8"))["models"][0]


def recorded(run: int) -> str:
    return session(run)["mapped"]["last_answer"]["text"]


def project(tmp_path, source: str, rules=()):
    """An app on a run of one file, and its service. Nothing of the file is executed."""
    root = tmp_path / "repo"
    root.mkdir()
    (root / "panel.py").write_text(source, encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    service = mcp_service.MapService(root)
    service.create_run(".", "map", engine=False)
    service.flows("map", rules=list(rules))
    app = launcher.App(tmp_path / "work", environment={})
    app.service, app.context = service, {"run_id": "map", "path": str(root)}
    return app, service


ENTRIES = ("def subscribe(callback): pass\ndef save(): pass\ndef cancel(): pass\n"
           "subscribe(save)\nsubscribe(cancel)\n")
SHAPES = ("def subscribe(callback): pass\ndef listen(callback): pass\ndef save(): pass\ndef cancel(): pass\n"
          "subscribe(save)\nlisten(cancel)\n")


def mapped(app, monkeypatch, answer) -> tuple[dict, list[str]]:
    """Map with an engine that gives `answer(prompt)`: the state the page reads at the end, and the prompts."""
    prompts = []

    class Engine:
        def run(self, task, say, cancelled):
            prompts.append(task["prompt"])
            said = answer(task["prompt"])
            return {"state": "done", "cause": None, "text": said if isinstance(said, str) else json.dumps(said)}

    monkeypatch.setattr(engines, "configured", lambda *_: Engine())
    monkeypatch.setattr(launcher, "TURN", 0.01)
    app.map({})
    return app._settled("mapped"), prompts


def refusing(bad: str, on: str, times: int):
    """The recorded answer for the first `times` questions that contain `on`, then answers the App takes."""
    left = [times]

    def answer(prompt):
        if on in prompt and left[0]:
            left[0] -= 1
            return bad
        return CONTROL if "Classify this code shape" in prompt else OPEN
    return answer


TRACE = "numbered step"
STOPS = [
    pytest.param(lambda: json.dumps({"disposition": "unresolved"}), TRACE, "requires a short reason", id="run-1-no-reason"),
    pytest.param(lambda: recorded(2), TRACE, flow_questions.NOT_JSON, id="run-2-json-in-a-fence"),
    pytest.param(lambda: recorded(3), "Classify this code shape", flow_questions.NOT_JSON, id="run-3-note-after-json"),
    pytest.param(lambda: recorded(4), TRACE, "the reason is 429 characters long; at most 400", id="run-4-long-reason"),
    pytest.param(lambda: recorded(5), TRACE, "the reason is 453 characters long; at most 400", id="run-5-long-reason"),
]


@pytest.mark.parametrize("text, on, violation", STOPS)
def test_an_answer_that_ended_the_map_is_corrected_after_its_violation(tmp_path, monkeypatch, text, on, violation):
    app, _ = project(tmp_path, ENTRIES)
    try:
        state, prompts = mapped(app, monkeypatch, refusing(text(), on, times=1))
    finally:
        app.close()
    again = [prompt for prompt in prompts if prompt.startswith("Your last answer was not taken")]
    assert len(again) == 1 and violation in again[0]
    assert state["discovery"]["remaining"] == 0 and state["discovery"]["reviewed"]["unresolved"] == 2
    assert "unanswered" not in state["discovery"]


@pytest.mark.parametrize("text, on, violation", STOPS)
def test_an_answer_refused_twice_leaves_its_question_open_and_the_map_goes_on(tmp_path, monkeypatch, text, on, violation):
    app, service = project(tmp_path, SHAPES if "shape" in on else ENTRIES)
    try:
        state, prompts = mapped(app, monkeypatch, refusing(text(), on, times=2))
        assert state["state"] == "incomplete"
        left = state["discovery"]["unanswered"]
        assert left["count"] == 1 and violation in left["questions"][0]["cause"]
        assert "panel.py" in left["questions"][0]["site"]
        assert "1 question left without an answer that could be taken" in state["cause"]
        # the valid answer after it is kept, and nothing is recorded for the refused one
        assert state["discovery"]["reviewed"] == {"accepted": 0, "excluded": 0, "unresolved": 1}
        assert service.flows("map", next_question=True)["remaining"] == (0 if "shape" in on else 1)
        # asked again only by another map, which asks nothing already answered
        state, later = mapped(app, monkeypatch, refusing("", on, times=0))
        assert state["discovery"]["reviewed"]["unresolved"] == 2 and "unanswered" not in state["discovery"]
        assert len(later) == (2 if "shape" in on else 1)
    finally:
        app.close()


def test_a_model_that_never_answers_as_asked_is_not_asked_every_entry(tmp_path, monkeypatch):
    names = [f"act{n}" for n in range(8)]
    app, _ = project(tmp_path, "def subscribe(callback): pass\n" + "".join(
        f"def {name}(): pass\nsubscribe({name})\n" for name in names))
    try:
        state, prompts = mapped(app, monkeypatch, refusing(recorded(4), TRACE, times=100))
    finally:
        app.close()
    assert len(prompts) == 1 + 2 * flow_questions.IN_A_ROW
    assert state["state"] == "incomplete" and "429 characters" in state["cause"]
    assert state["discovery"]["remaining"] == 8
    assert state["discovery"]["unanswered"]["count"] == flow_questions.IN_A_ROW


def test_the_fifth_run_had_no_store_rule_and_the_map_says_so(tmp_path, monkeypatch):
    """Run 5 went through 105 of 131 entries and could prove no flow: a cause of its own, before any refused answer."""
    fifth = session(5)
    counts = fifth["mapped"]["discovery"]
    assert (counts["count"], counts["count"] - counts["remaining"]) == (131, 105)
    assert fifth["links"]["stores"] == counts["effect_coverage"]["writes"] == 0
    failed = fifth["links"]["last_answer"]  # the link session's engine had failed, and its state said only `done`
    assert failed["state"] == "failed" and fifth["links"]["state"] == "done" and fifth["links"]["cause"] is None

    app, _ = project(tmp_path, ENTRIES)
    try:
        state, _ = mapped(app, monkeypatch, refusing("", TRACE, times=0))
    finally:
        app.close()
    assert state["state"] == "incomplete" and state["discovery"]["effect_coverage"]["writes"] == 0
    assert "no flow can be proved: the link rules find no write to a store" in state["cause"]


def test_with_a_store_rule_a_map_without_flows_does_not_blame_the_links(tmp_path, monkeypatch):
    app, _ = project(tmp_path, "def write(key): pass\n" + ENTRIES.replace("save(): pass", "save(): write('orders')"),
                     rules=[{"callee": "panel.py::write", "link": "scrive", "store": "db", "key": "arg0"}])
    try:
        state, _ = mapped(app, monkeypatch, refusing("", TRACE, times=0))
    finally:
        app.close()
    assert state["discovery"]["effect_coverage"]["writes"] == 1
    assert state["cause"] == "every entry is answered and no flow is proved: 2 unresolved, 0 excluded"


def test_a_link_session_whose_engine_failed_keeps_the_cause_beside_its_links(tmp_path, monkeypatch):
    app, service = project(tmp_path, ENTRIES)
    (rules,) = service.root.rglob("flow-rules.json")
    rules.unlink()  # as before the link session
    cause = session(5)["links"]["last_answer"]["cause"]

    class Engine:
        def run(self, task, say, cancelled):
            if "Classify this code shape" in task["prompt"]:
                return {"state": "done", "cause": None, "text": json.dumps(CONTROL)}
            if TRACE in task["prompt"]:
                return {"state": "done", "cause": None, "text": json.dumps(OPEN)}
            service.flows("map", rules=[])
            return {"state": "failed", "cause": cause, "text": ""}

    monkeypatch.setattr(engines, "configured", lambda *_: Engine())
    monkeypatch.setattr(launcher, "TURN", 0.01)
    try:
        app.link({})
        linked = app._settled("linked")
        assert linked["state"] == "done" and linked["cause"] == cause
        app.map({})
        assert cause in app._settled("mapped")["cause"]
    finally:
        app.close()


@pytest.mark.parametrize("decision", [
    {"steps": {"1": "x"}, "data": {"1": "y"}}, {"disposition": ["unresolved"], "reason": "r"},
    {"disposition": "unresolved", "reason": {"text": "r"}}, {"name": 1, "area": None, "types": 3, "steps": ["1"], "data": 5},
    {"name": "n", "area": "a", "types": [], "steps": [1], "data": [None], "corrections": [7]}, {},
], ids=lambda decision: ",".join(decision) or "empty")
def test_an_object_of_any_shape_is_refused_with_a_cause_and_never_ends_the_map(tmp_path, monkeypatch, decision):
    app, _ = project(tmp_path, ENTRIES)
    try:
        state, _ = mapped(app, monkeypatch, refusing(json.dumps(decision), TRACE, times=2))
    finally:
        app.close()
    assert state["discovery"]["unanswered"]["count"] == 1 and state["discovery"]["unanswered"]["questions"][0]["cause"]
    assert state["discovery"]["reviewed"]["unresolved"] == 1
