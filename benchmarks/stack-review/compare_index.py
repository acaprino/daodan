"""Replay only changed module questions from a Windows capture. The labels stay with the scorer."""
import json
import os
from pathlib import Path
import time

import pytest

import ask
import corpus
import score
from daodan.core import delegated_tasks, secret_mask
from daodan.core.delegated_tasks import stack_review

# The pair to replay: the current questions against the indexed use (A,B), or the first use against one per role (B,C).
ARMS = tuple(os.getenv("STACK_ARMS", "A,B").split(","))
if ARMS not in (("A", "B"), ("B", "C")):
    raise ValueError("STACK_ARMS is A,B or B,C")
OLD, NEW = ARMS


def changed(data):
    calls = {arm: {c["module"]: c for c in data[arm]["calls"]} for arm in ARMS}
    modules = {m for m in calls[OLD].keys() | calls[NEW].keys() if calls[OLD].get(m) != calls[NEW].get(m)}
    return {arm: {**data[arm], "calls": [c for m, c in calls[arm].items() if m in modules]} for arm in ARMS}


def questions(given):
    return {(c["module"], q["candidate"], q["issue"]) for c in given["calls"] for q in c["questions"]}


def test_failed_turn_preserves_only_the_guard_diagnostics():
    call = {"call": 0, "ms": 219000, "state": "done", "code": 1, "failure": "http_504",
            "message": "provider text", "text": "source"}
    assert diagnostics([call]) == [{"call": 0, "ms": 219000, "state": "done", "code": 1, "failure": "http_504"}]


def diagnostics(calls):
    return [{k: c[k] for k in ("call", "ms", "state", "code", "failure", "truncated") if k in c}
            for c in calls]


def measure(data, labels, arms):
    base = score.baseline(data, labels)
    stats = {"case": data["case"], "index": data["index"], "unscored": base["unscored_labels"],
             "errors": sum(bool(r["error"]) for r in base["rows"])}
    for arm in ARMS:
        proposed = questions(data[arm])
        stats[arm] = {"questions": len(proposed), "changed_calls": len(arms[arm]["calls"]),
                      "reachable": score.asked(data, labels, base["rows"], proposed)}
    new = questions(arms[NEW]) - questions(arms[OLD])
    direct = [{"module": module, "candidate": candidate, "decision": "suggest", "scope": "unknown"}
              for module, candidate, issue in new if issue == "omission"]
    result = score.run_score(data, labels, base, {"output": {"proposals": direct}})
    stats["direct"] = {"added": len(direct), **{k: result[k] for k in (
        "corrected", "components_corrected", "false_addition", "unlabelled_proposals")}}
    return base, stats


def test_identical_calls_cost_nothing_and_a_new_component_is_not_a_registry_hit():
    same = {"module": "worker", "questions": [{"candidate": "redis", "issue": "scope"}]}
    new = {"module": "shop", "questions": [{"candidate": "pypi:my-client", "issue": "omission"}]}
    data = {"case": "test", "index": "partial", OLD: {"calls": [same]}, NEW: {"calls": [same, new]},
            "modules": {name: {"paths": [name], "technologies": []} for name in ("worker", "shop")}}
    arms = changed(data)
    assert arms == {OLD: {"calls": []}, NEW: {"calls": [new]}}
    label = {"module": "shop", "ids": ["pypi:my_client"], "present": True}
    _, stats = measure(data, [label], arms)
    assert stats[OLD]["reachable"] == 0 and stats[NEW]["reachable"] == 1
    assert stats["direct"] == {"added": 1, "corrected": 1, "components_corrected": 1, "false_addition": 0,
                               "unlabelled_proposals": 0}
    _, control = measure(data, [{**label, "present": False}], arms)
    assert control["direct"]["false_addition"] == 1


@pytest.fixture(scope="module")
def replay():
    if os.getenv("DAODAN_LIVE_LLM") != "1":
        pytest.skip("explicit opt-in is required")
    if os.getenv("GITHUB_ACTIONS") != "true" or os.getenv("RUNNER_OS") != "Windows":
        pytest.fail("requires Windows Actions")
    case = os.environ["CASE"]
    if case not in corpus.CASES:
        pytest.fail("unknown case")
    data = json.loads((Path(os.environ["RUNNER_TEMP"]) / "replay" / f"stack-{case}.json").read_bytes())
    if (data["case"] != case or data["commit"] != corpus.source(case)["commit"] or not set(ARMS) <= data.keys()
            or data["index"] not in {"fresh", "partial", "missing"} or secret_mask.tool_result(data) != data):
        pytest.fail("unverified input")
    for arm in ARMS:
        given = data[arm]
        if not stack_review.TASK.accepts(given) or given["guidance"] != sorted(stack_review.ON):
            pytest.fail("unexpected task contract")
        if len({c["module"] for c in given["calls"]}) != len(given["calls"]) or any(
                stack_review.RESERVED + len(stack_review._text(c)) > stack_review.CHARS for c in given["calls"]):
            pytest.fail("unexpected call budget")
    arms = changed(data)
    [reference] = [r for r in corpus.labels()["cases"] if r["case"] == case and r["commit"] == data["commit"]]
    labels = reference["labels"]
    base, stats = measure(data, labels, arms)
    print("STACK-COMPARISON", json.dumps(stats), flush=True)
    if data["index"] == "missing" or not any(a["calls"] for a in arms.values()):
        pytest.skip("missing index or identical module questions")
    return data, labels, base, arms


@pytest.mark.live_llm
@pytest.mark.parametrize("arm", ARMS)
@pytest.mark.parametrize("trial", range(1, corpus.REPEATS + 1))
def test_live_index(replay, trial, arm, monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(Path(__file__).resolve().parents[2] / "tests")
    import llm_gateway

    data, labels, base, arms = replay
    if not llm_gateway.live_enabled():
        pytest.fail("Janura unavailable")
    given, calls = arms[arm], []
    ask.guard(monkeypatch, given, calls)
    engine = llm_gateway.remote_engine(llm_gateway.BENCH_PROFILE, seconds=300, data_dir=tmp_path / "profiles")
    engine.effort = "low"
    run = engine.run
    monkeypatch.setattr(engine, "run", lambda task, say, cancelled:
                        run({**task, "retry_on_transient": False}, say, cancelled))
    started = time.perf_counter()
    result = delegated_tasks.run(stack_review.TASK, given, engine)
    elapsed = round((time.perf_counter() - started) * 1000)
    gaps = [gap["kind"] for gap in result["gaps"]]
    failed = (result["state"] != "ran" or len(calls) != len(given["calls"]) or
              any(kind in ("box_engine_failed", "box_answer_malformed", "box_prompt_withheld") for kind in gaps))
    stats = {"case": data["case"], "index": data["index"], "trial": trial, "arm": arm, "calls": len(calls),
             "gaps": sorted(set(gaps)), "failed": failed, "effort": engine.effort}
    if failed:
        stats["attempts"] = diagnostics(calls)
    else:
        stats.update(score.run_score(data, labels, base, {**result, "calls": calls, "ms": elapsed}))
        if not all("cost_usd" in c for c in calls):
            stats["cost_usd"] = None
    print("STACK-ANSWERS", json.dumps(stats), flush=True)
    assert not failed
