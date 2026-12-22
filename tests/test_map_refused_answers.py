"""The answers that ended the system map on Bank of Anthos, given again to the App without a model (D20.1, D20.2).

The texts are read from the sessions kept in `benchmarks/blind-discovery/results`, never copied here. Run 1 kept only its
cause: its answer is written here from that cause."""
from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

import pytest

from daodan.core import app as launcher
from daodan.core import engines, flow_questions, mcp_service, premap, system_map

RESULTS = Path(__file__).parents[1] / "benchmarks" / "blind-discovery" / "results"
CONTROL = {"kind": "controllo dell'interfaccia"}
OPEN = {"disposition": "unresolved", "reason": "no write is proved"}
EXCLUDED = {"disposition": "excluded", "reason": "it starts nothing"}
NO_STORE = "no entry can be followed to a store: the links prove no write to one"
NO_PARTS = "the product node still needs to be recorded"  # the engines here that answer every question but the parts'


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
WRITES = [{"callee": "panel.py::write", "link": "scrive", "store": "db", "key": "arg0"}]
AREA = "funzioni principali"
PRODUCT = {"name": "Prodotto", "type": "altro", "members": ["."]}


def drawn(*effects) -> dict:
    """A whole map with one flow from `save` to each member of `effects`; one the code does not call is not proved."""
    return {"areas": [{"name": area, "present": area == AREA and bool(effects)} for area in system_map.AREAS],
            "nodes": [PRODUCT, *({"name": name, "type": "funzionalità", "members": [f"panel.py::{name}"], "inside": "Prodotto"}
                                 for name in ("save", *effects) if effects)],
            "flows": [{"name": f"To {name}", "area": AREA, "types": ["funzionale"], "nodes": ["save", name],
                       "entries": ["save"], "effects": [name], "arrows": [{"from": "save", "to": name, "data": "message"}]}
                      for name in effects]}


def mapped(app, monkeypatch, answer) -> tuple[dict, list[str]]:
    """Map with an engine that gives `answer(prompt)`: the state the page reads at the end, and the prompts."""
    prompts = []

    class Engine:
        def run(self, task, say, cancelled):
            prompts.append(task["prompt"])
            time.sleep(0.03)  # a turn of a real engine leaves the project's lock to whoever reads the state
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
        # the entries behind a shape left open are not known yet: the cause never says that every entry is answered
        assert state["cause"].split("; ") == [
            *(["entry forms still pending", "0 entries pending"] if "shape" in on else ["1 entries pending"]),
            "1 unresolved", "1 question left without an answer that could be taken", NO_PARTS, NO_STORE]
        assert state["discovery"].get("remaining_shapes") == (1 if "shape" in on else None)
        # the valid answer after it is kept, and nothing is recorded for the refused one
        assert state["discovery"]["reviewed"] == {"accepted": 0, "excluded": 0, "unresolved": 1}
        assert service.flows("map", next_question=True)["remaining"] == (0 if "shape" in on else 1)
        # asked again only by another map, which asks nothing already answered
        state, later = mapped(app, monkeypatch, refusing("", on, times=0))
        assert state["discovery"]["reviewed"]["unresolved"] == 2 and "unanswered" not in state["discovery"]
        assert len(later) == (3 if "shape" in on else 2)  # what was left open, then the parts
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
    assert len(prompts) == 1 + 2 * 3  # one shape, then three entries asked twice
    assert state["state"] == "incomplete" and "429 characters" in state["cause"]
    assert state["discovery"]["remaining"] == 8 and state["discovery"]["unanswered"]["count"] == 3


def test_questions_left_open_between_valid_answers_do_not_end_the_map(tmp_path, monkeypatch):
    names = [f"act{n}" for n in range(8)]
    app, _ = project(tmp_path, "def write(key): pass\ndef subscribe(callback): pass\n" + "".join(
        f"def {name}(): write('orders')\nsubscribe({name})\n" for name in names), rules=WRITES)
    monkeypatch.setattr(flow_questions, "SHOWN", 3)
    turns = iter(range(100))

    def answer(prompt):
        if TRACE not in prompt:
            return CONTROL
        turn = next(turns)
        if turn % 3 < 2:  # two refused answers, then one the App takes
            return {"disposition": "maybe", "reason": "r"}
        return {"name": f"Order {turn}", "area": AREA, "types": ["funzionale"], "steps": [1], "data": ["order"]}
    try:
        state, _ = mapped(app, monkeypatch, answer)
    finally:
        app.close()
    left = state["discovery"]["unanswered"]
    assert (state["discovery"]["reviewed"]["accepted"], state["discovery"]["remaining"]) == (4, 4)
    assert (left["count"], len(left["questions"])) == (4, 3)
    assert left["questions"][0]["cause"] == "the disposition 'maybe' is neither excluded nor unresolved"
    assert "4 questions left without an answer that could be taken" in state["cause"].split("; ")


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
    assert NO_STORE in state["cause"]


def test_the_parts_are_asked_when_no_entry_proves_a_flow(tmp_path, monkeypatch):
    """Linkding, 2026-12-22: 154 of 155 entries unresolved, no write in the links, and an empty map."""
    app, service = project(tmp_path, ENTRIES)

    def answer(prompt):
        if "whole-system structure" in prompt:
            part = {"name": "Pannello", "type": "applicazione", "members": ["panel.py"], "inside": "Prodotto"}
            return service.flows("map", map={**drawn(), "nodes": [PRODUCT, part]}) and "recorded"
        return CONTROL if "Classify this code shape" in prompt else OPEN
    try:
        state, prompts = mapped(app, monkeypatch, answer)
        assert service.system_map("map")["nodes"] == {"accepted": 2}
        _, later = mapped(app, monkeypatch, answer)
    finally:
        app.close()
    assert sum("whole-system structure" in prompt for prompt in prompts) == 1 and later == []
    assert state["cause"] == f"every entry is answered and no flow is proved: 2 unresolved, 0 excluded; {NO_STORE}"


def test_with_a_store_rule_a_map_without_flows_does_not_blame_the_links(tmp_path, monkeypatch):
    app, _ = project(tmp_path, "def write(key): pass\n" + ENTRIES.replace("save(): pass", "save(): write('orders')"),
                     rules=WRITES)
    try:
        state, _ = mapped(app, monkeypatch, refusing("", TRACE, times=0))
    finally:
        app.close()
    assert state["discovery"]["effect_coverage"]["writes"] == 1
    assert state["cause"] == f"every entry is answered and no flow is proved: 2 unresolved, 0 excluded; {NO_PARTS}"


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
        app.link({})  # the App links before every map: the rules are still those of the session that did not finish
        assert app._settled("linked")["cause"] == cause
        app.map({})
        assert cause in app._settled("mapped")["cause"]
    finally:
        app.close()


def test_a_flow_the_whole_map_proves_is_not_denied_by_the_cause(tmp_path, monkeypatch):
    app, service = project(tmp_path, "def send(): pass\n" + ENTRIES.replace("save(): pass", "save(): send()"))
    try:
        service.flows("map", map=drawn("send"))
        state, _ = mapped(app, monkeypatch, refusing("", TRACE, times=0))
        assert service.system_map("map")["reachability"] == {"verified": 1}
    finally:
        app.close()
    assert state["state"] == "incomplete" and state["cause"] == "0 entries pending; 2 unresolved"


def test_the_cause_the_page_words_itself_stays_whole(tmp_path, monkeypatch):
    """`viewer/app/notices.ts` knows the cause of stale records by its whole text."""
    app, service = project(tmp_path, "def send(): pass\n" + ENTRIES.replace("save(): pass", "save(): send()"))
    try:
        service.flows("map", map=drawn("send", "cancel"))
        state, _ = mapped(app, monkeypatch, refusing(recorded(4), TRACE, times=2))
    finally:
        app.close()
    assert state["needs_review"] and state["cause"] == launcher.STALE_MAP
    assert state["discovery"]["unanswered"]["count"] == 1


def test_a_finished_map_without_a_write_says_why_it_has_no_flow(tmp_path, monkeypatch):
    app, service = project(tmp_path, ENTRIES)

    def answer(prompt):
        if TRACE in prompt:
            return EXCLUDED
        if "Classify this code shape" in prompt:
            return CONTROL
        return service.flows("map", map=drawn()) and "recorded"
    try:
        state, _ = mapped(app, monkeypatch, answer)
    finally:
        app.close()
    assert state["state"] == "done" and state["discovery"]["reviewed"]["excluded"] == 2
    assert state["cause"] == NO_STORE


@pytest.mark.parametrize("source, on", [(ENTRIES, TRACE), (SHAPES, "Classify this code shape")], ids=["entry", "shape"])
def test_a_question_left_open_and_answered_later_with_the_tool_is_not_open_any_more(tmp_path, monkeypatch, source, on):
    app, service = project(tmp_path, "def write(key): pass\n" + source.replace("(): pass", "(): write('orders')"), rules=WRITES)
    asked = refusing("```json\n{}\n```", on, times=2)
    names = iter(("Save an order", "Cancel an order"))

    def flow():
        return {"name": next(names), "area": AREA, "types": ["funzionale"], "steps": [1], "data": ["order"]}

    def answer(prompt):
        said = asked(prompt)
        if said is not OPEN and (TRACE in prompt or "Classify this code shape" in prompt):
            return said
        if TRACE in prompt:
            return flow()
        # the turn on the whole map follows the format, which asks for the forms and the entries still open first
        forms = service.flows("map", shape_offset=0, limit=100)
        if forms["questions"]:
            service.flows("map", shape_offset=0, limit=1, shape_answers={
                "id": forms["id"], "answers": {str(row["row"]): CONTROL["kind"] for row in forms["questions"]}})
        while card := service.flows("map", next_question=True)["question"]:
            assert service.flows("map", trace_decision={**flow(), "card_id": card["card_id"]})["status"] == "accepted"
        part = {"name": "Pannello", "type": "altro", "members": ["panel.py"], "inside": "Prodotto"}
        assert service.flows("map", map={"scope": [AREA], "nodes": [PRODUCT, part], "flows": []})["status"] == "ok"
        return "recorded"
    try:
        state, prompts = mapped(app, monkeypatch, answer)
    finally:
        app.close()
    assert sum(prompt.startswith("Your last answer was not taken") for prompt in prompts) == 1
    assert (state["state"], state["cause"]) == ("done", None)
    assert state["discovery"]["reviewed"]["accepted"] == 2 and state["discovery"]["remaining"] == 0
    assert not {"unanswered", "remaining_shapes"} & set(state["discovery"])


HALF = "\ud83d"  # half of an emoji: `json.dumps` escapes it, so the answer is valid JSON that UTF-8 cannot hold


@pytest.mark.parametrize("text", [pytest.param(json.dumps(decision), id=name) for name, decision in {
    "steps-as-an-object": {"steps": {"1": "x"}, "data": {"1": "y"}},
    "disposition-as-a-list": {"disposition": ["unresolved"], "reason": "r"},
    "reason-as-an-object": {"disposition": "unresolved", "reason": {"text": "r"}},
    "wrong-types": {"name": 1, "area": None, "types": 3, "steps": ["1"], "data": 5},
    "empty-types": {"name": "n", "area": "a", "types": [], "steps": [1], "data": [None], "corrections": [7]},
    "empty": {}, "half-emoji-in-a-reason": {"disposition": "unresolved", "reason": f"no write {HALF}"},
    "half-emoji-in-a-name": {"name": f"Save {HALF}", "area": AREA, "types": ["x"], "steps": [1], "data": ["order"]},
}.items()] + [pytest.param("[" * 200_000, id="nested-too-deep")])
def test_an_answer_of_any_shape_is_refused_with_a_cause_and_never_ends_the_map(tmp_path, monkeypatch, text):
    app, _ = project(tmp_path, "def write(key): pass\n" + ENTRIES.replace("(): pass", "(): write('orders')"), rules=WRITES)
    try:
        state, _ = mapped(app, monkeypatch, refusing(text, TRACE, times=2))
    finally:
        app.close()
    assert state["discovery"]["unanswered"]["count"] == 1
    cause = state["discovery"]["unanswered"]["questions"][0]["cause"]
    assert cause.startswith(flow_questions.NOT_TEXT) if "ud83d" in text else cause
    assert state["discovery"]["reviewed"]["unresolved"] == 1
    assert json.dumps(state, ensure_ascii=False).encode()  # as the App sends it to the page


@pytest.mark.parametrize("work", ["link", "map"])
def test_no_engine_is_asked_on_a_stale_pre_map_as_nothing_it_writes_could_be_applied(tmp_path, monkeypatch, work):
    """Run 6: 704 seconds of rules on a pre-map that had been stale since the first call."""
    app, service = project(tmp_path, SHAPES)
    run = service.root / "runs" / "map" / "snapshot"
    (run / "flow-rules.json").unlink()
    record = json.loads((run / "premap.json").read_text(encoding="utf-8"))
    (run / "premap.json").write_text(json.dumps({**record, "inputs_digest": "0" * 64}), encoding="utf-8")
    asked = []
    monkeypatch.setattr(engines, "configured", lambda *_: asked.append(1))
    getattr(app, work)({})
    told = app._settled("linked" if work == "link" else "mapped")
    assert told["state"] == "failed" and told["cause"] == premap.Unavailable(
        "stale", "snapshot or sources changed since the pre-map").args[0]
    assert not asked
