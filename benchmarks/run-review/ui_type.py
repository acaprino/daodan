"""Stage 2: how often `daodan.ui` gets the type of an interface wrong at step 4, on the questions stage 1 left open.

    python benchmarks/run-review/ui_type.py freeze <folder outside the repository> [case ...]
    python benchmarks/run-review/ui_type.py ask <that folder> benchmarks/run-review/results/<date>.jsonl
    python benchmarks/run-review/ui_type.py score benchmarks/run-review/results/<date>.jsonl
    pytest --noconftest benchmarks/run-review/ui_type.py

`freeze` fetches each project at its pin, runs Daodan's steps 1 to 4 on it with no model and keeps the masked prompt.
Nothing of a project runs: with no Kiri a build tool's own model is a gap, kept in `gaps`. `ask` sends the frozen prompts
through Mukade (`DAODAN_MUKADE`), one call at a time: the gateway has one model slot. The rule is in the README.
"""
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]), str(HERE.parents[1] / "tests")]

import measure  # noqa: E402

PROFILE, REPEATS = "janura-bench", 3
RIGHT, WRONG, MISSING = "right", "wrong", "missing"
MALFORMED = "ui_model_malformed"


def questions() -> list[dict]:
    return measure.read(HERE / "ui_type.json")["questions"]


def pin(case: str) -> dict:
    folder = next(one for one in (measure.EXAMPLES / case, measure.BENCH / "gui-python" / "cases" / case)
                  if (one / "source.json").is_file())
    return measure.read(folder / "source.json")


def packet(case: str) -> dict:
    from daodan.core import llm_orchestrator, pipeline, snapshot, ui_context
    from daodan.ui import packet as ui_packet
    from real_build_tools import checkout_source

    source = pin(case)
    with tempfile.TemporaryDirectory() as folder:
        project, manifest = Path(folder) / case, Path(folder) / "snapshot" / "manifest.sqlite"
        checkout_source(project, source)
        snapshot.read_project(project, manifest)
        pipeline.run(manifest, stop="find_modules")
        found = ui_context.build_packet(manifest)
        record = measure.read(manifest.with_name("premap.json"))
    prompt = ui_packet.masked_prompt(found, llm_orchestrator.mask_prompt)
    return {"case": case, "repo": source["repo"], "commit": source["commit"], "prompt": prompt,
            "sha256": hashlib.sha256(prompt.encode()).hexdigest(),
            "modules": [[one.name, one.root] for one in found.modules],
            "gaps": sorted({one["kind"] for one in record.get("gaps") or ()})}


def freeze(out: Path, cases: list[str]) -> None:
    if out.is_relative_to(HERE.parents[1]):
        raise SystemExit("the prompts quote the projects: write them outside the repository")
    for name in list(os.environ):  # no step may ask a model, and no tool of a step has a key to read
        if name.startswith("DAODAN_") or name.endswith(("_KEY", "_TOKEN", "_SECRET", "_KEY_ID")):
            del os.environ[name]
    out.mkdir(parents=True, exist_ok=True)
    for case in cases or sorted({one["project"] for one in questions()}):
        one = packet(case)
        (out / f"{case}.json").write_text(json.dumps(one, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(case, one["sha256"][:12], len(one["prompt"]), one["modules"], one["gaps"], flush=True)


class Kept:
    """The engine Daodan would use, keeping how its one call ended."""
    DECODES = True

    def __init__(self, engine):
        self.engine, self.outcome = engine, {}

    def run(self, task: dict, *listeners) -> dict:
        self.outcome = self.engine.run(task, *listeners)
        return self.outcome


def answer(prompt: str, engine) -> dict:
    """One call as step 4 makes it (`ui_context._EngineUIModel`: its instructions, schema and reader), on a frozen prompt."""
    from daodan import ui
    from daodan.core import ui_context

    kept, started = Kept(engine), time.perf_counter()
    with mock.patch.object(ui_context.ui_packet, "masked_prompt", return_value=prompt):
        targets, gaps = ui_context._EngineUIModel(kept)((), context=ui.ContextPacket())
    return {"state": kept.outcome.get("state"), "cause": kept.outcome.get("cause"),
            "truncated": bool(kept.outcome.get("truncated")), "ms": round((time.perf_counter() - started) * 1000),
            "text": kept.outcome.get("text") or "", "targets": [one.to_dict() for one in targets],
            "malformed": any(one.kind == MALFORMED for one in gaps)}


def rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.is_file() else []


def up(engine) -> None:
    outcome = engine.run({"prompt": "Reply with OK"})
    if outcome.get("state") != "done":
        raise SystemExit(f"the model does not answer: {outcome.get('cause')}")


def ask(packets: Path, out: Path) -> None:
    """The calls not in `out` yet. A failed call is written, and asked once more by a new run. When a minimal request fails
    too, the model is down: nothing is written, and the run stops there."""
    import llm_gateway

    out.parent.mkdir(parents=True, exist_ok=True)
    before = defaultdict(list)
    for one in rows(out):
        before[one["case"], one["repeat"]].append(one["state"])
    with tempfile.TemporaryDirectory() as folder:
        engine = llm_gateway.remote_engine(PROFILE, seconds=300, data_dir=Path(folder))
        up(engine)
        for repeat in range(1, REPEATS + 1):
            for case in sorted({one["project"] for one in questions()}):
                if "done" in before[case, repeat] or len(before[case, repeat]) > 1:
                    continue
                given = measure.read(packets / f"{case}.json")
                one = {"case": case, "repeat": repeat, "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                       "commit": given["commit"], "prompt": given["sha256"], **answer(given["prompt"], engine)}
                if one["state"] != "done":
                    up(engine)
                with out.open("a", encoding="utf-8") as stream:
                    stream.write(json.dumps(one, ensure_ascii=False, sort_keys=True) + "\n")
                print(case, repeat, one["state"], one["cause"], one["ms"],
                      [(target["root"], target["surface"], target["kind"]) for target in one["targets"]], flush=True)


def readable(row: dict) -> bool:
    return row["state"] == "done" and not row["truncated"] and not row["malformed"]


def judged(question: dict, targets: list[dict]) -> str:
    """The answer on one question. `folder`: only the interfaces named there, or started from there; otherwise every
    interface of the question's surface, since the project has one product."""
    folder = question.get("folder")
    about = [one for one in targets
             if (folder in (one["root"], (one["command"] or {}).get("cwd"), one.get("name")) if folder
                 else one["surface"] == question["surface"])]
    if not about:
        return RIGHT if question["type"] is None else MISSING
    return RIGHT if all(one["kind"] == question["type"] for one in about) else WRONG


def score(found: list[dict]) -> dict:
    last = {(one["case"], one["repeat"]): one for one in found}  # a call asked again counts once
    table = []
    for question in questions():
        answers = [judged(question, last[question["project"], n]["targets"])
                   if (question["project"], n) in last and readable(last[question["project"], n]) else "unreadable"
                   for n in range(1, REPEATS + 1)]
        table.append({"project": question["project"], "root": question["root"], "expected": question["type"],
                      "answers": answers})
    wrong = lambda states: sorted({one["project"] for one in table  # noqa: E731
                                   if sum(state in states for state in one["answers"]) >= 2})
    good = sum(readable(one) for one in last.values())
    return {"questions": table, "calls": len(last), "readable": good,
            "enough": len(last) == REPEATS * len({one["project"] for one in questions()}) and good >= 0.95 * len(last),
            "wrong_projects": wrong({WRONG}), "goes_on": len(wrong({WRONG})) >= 2,
            "wrong_or_missing_projects": wrong({WRONG, MISSING}),
            "at_worst_projects": wrong({WRONG, MISSING, "unreadable"})}


def main(argv: list[str]) -> int:
    command, *paths = argv
    if command == "freeze":
        freeze(Path(paths[0]).resolve(), paths[1:])
    elif command == "ask":
        ask(Path(paths[0]), Path(paths[1]))
    elif command == "score":
        print(json.dumps(score(rows(Path(paths[0]))), indent=1))
    else:
        raise SystemExit(__doc__)
    return 0


def _target(kind="app", root=".", surface="web", **more) -> dict:
    return {"technology": "t", "kind": kind, "surface": surface, "root": root, "command": None, **more}


def test_an_answer_is_judged_on_its_own_question():
    product = {"project": "p", "root": ".", "surface": "desktop", "type": "app"}
    assert judged(product, [_target("docs"), _target(surface="desktop")]) == RIGHT  # the docs are another interface
    assert judged(product, [_target("docs")]) == MISSING
    assert judged(product, [_target("workbench", surface="desktop")]) == WRONG
    docs = {"project": "p", "root": "docs", "folder": "docs", "type": "docs"}
    assert judged(docs, [_target(), _target("docs", "docs")]) == RIGHT
    assert judged(docs, [_target(), _target("app", ".", command={"argv": ["npm"], "cwd": "docs"})]) == WRONG
    service = {"project": "p", "root": "cart", "folder": "cart", "type": None}
    assert judged(service, [_target(root="web")]) == RIGHT and judged(service, [_target(root="cart")]) == WRONG


def test_the_questions_are_those_stage_1_left_open():
    left = {(one["project"], one["root"]) for one in measure.read(HERE / "counts.json")["questions"]
            if one["ui_type"] == measure.OPEN}
    assert {(one["project"], one["root"]) for one in questions()} == left


def test_two_projects_wrong_twice_go_on_and_a_cut_answer_is_not_read():
    def row(case, repeat, kind="app", **more):
        shown = next(one for one in questions() if one["project"] == case)
        return {"case": case, "repeat": repeat, "state": "done", "truncated": False, "malformed": False,
                "targets": [_target(kind, shown.get("folder") or ".", shown.get("surface") or "web")], **more}
    cases = sorted({one["project"] for one in questions()})
    every = [row(case, n, "docs" if case == "linkding" else "app") for case in cases if case != "robot-shop"
             for n in (1, 2, 3)] + [{**row("suncal", n), "case": "robot-shop"} for n in (1, 2, 3)]
    assert (score(every)["wrong_projects"], score(every)["goes_on"], score(every)["enough"]) == ([], False, True)
    bad = every + [row(case, n, "workbench") for case in ("suncal", "normcap") for n in (1, 3)]
    assert score(bad)["wrong_projects"] == ["normcap", "suncal"] and score(bad)["goes_on"]
    cut = every + [row("suncal", n, truncated=True) for n in (1, 2)]
    assert score(cut)["readable"] == 37 and not score(cut)["enough"]


def test_the_saved_answers_give_the_result_of_the_readme():
    found = score(rows(HERE / "results" / "2026-12-27.jsonl"))
    assert (found["calls"], found["readable"], found["enough"], found["wrong_projects"]) == (39, 37, False, [])
    assert found["at_worst_projects"] == ["convertx"]


def test_the_call_is_the_one_of_step_4():
    from daodan.ui import remote_model
    sent = []

    class Fake:
        def run(self, task, *_):
            sent.append(task)
            return {"state": "done", "text": json.dumps({"targets": [
                {"name": "a", "technology": "t", "kind": "docs", "surface": "web", "root": "docs", "command": None}],
                "gaps": []})}
    found = answer("the frozen prompt", Fake())
    assert sent[0]["prompt"] == "the frozen prompt" and sent[0]["system"] == remote_model.SYSTEM_PROMPT
    assert [one["kind"] for one in found["targets"]] == ["docs"] and not found["malformed"]


def test_a_model_that_is_down_writes_no_answer(tmp_path, monkeypatch):
    import llm_gateway

    class Down:
        def run(self, task, *_):
            return {"state": "failed", "cause": "the provider answered HTTP 500"}
    monkeypatch.setattr(llm_gateway, "remote_engine", lambda *_, **__: Down())
    try:
        ask(tmp_path, tmp_path / "out.jsonl")
    except SystemExit as stop:
        assert "HTTP 500" in str(stop)
    assert not (tmp_path / "out.jsonl").exists()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
