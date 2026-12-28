"""Replay only changed module questions from a Windows capture. The labels stay with the scorer."""
import json
import os
from pathlib import Path
import time

import pytest

import ask
import corpus
import score
from daodan.core import delegated_tasks, secret_mask, semantic_store
from daodan.core.delegated_tasks import stack_review

# The pair to replay: the current questions against the indexed use (A,B), the first use against one per role (B,C), or
# against the source of a use (B,D).
ARMS = tuple(os.getenv("STACK_ARMS", "A,B").split(","))
if ARMS not in (("A", "B"), ("B", "C"), ("B", "D")):
    raise ValueError("STACK_ARMS is A,B, B,C or B,D")
OLD, NEW = ARMS
FAILED = ("box_engine_failed", "box_answer_malformed", "box_prompt_withheld")


def changed(data):
    calls = {arm: {} for arm in ARMS}
    for arm in ARMS:
        for call in data[arm]["calls"]:  # D asks a module in more than one call
            calls[arm].setdefault(call["module"], []).append(call)
    modules = {m for m in calls[OLD].keys() | calls[NEW].keys() if calls[OLD].get(m) != calls[NEW].get(m)}
    return {arm: {**data[arm], "calls": [c for c in data[arm]["calls"] if c["module"] in modules]} for arm in ARMS}


def questions(given):
    return {(c["module"], q["candidate"], q["issue"]) for c in given["calls"] for q in c["questions"]}


def rule(question, sites):
    """The role without a model, from the sites the model reads. Cargo's own groups decide first: a package only in
    dev-dependencies or build-dependencies is not in the program. Then a shown use, a test file or not. Then the group."""
    held = [sites[i] for i in question["evidence"]]
    declared = [s["fact"] for s in held if s["kind"] == "declaration"]
    groups = [fact.partition("; group ")[2].partition(";")[0].lower() for fact in declared]
    uses = [s["path"] for s in held if s["fact"].startswith("Step 5 ")]
    if uses and not all(fact.startswith("crates ") for fact in declared):
        return "test" if all(map(semantic_store._is_test_path, uses)) else "application"
    named = [g for g in groups if g]
    if named and all("dev" in g or "test" in g for g in named):
        return "test"
    if named and all("build" in g for g in named):
        return "build"
    return "test" if uses and all(map(semantic_store._is_test_path, uses)) else "application"


def roles(data, labels, base, given, proposals=()):
    """Each labelled question of an arm: its module and candidate, the label's role, the rule's and the answer's."""
    said = {(p["module"], p["candidate"]): p["scope"] for p in proposals}
    aliases, found = score._aliases(data), []
    for call in given["calls"]:
        rows = [r for r in base["rows"] if r["module"] == call["module"]]
        sites = {s["id"]: s for s in call["sites"]}
        for q in call["questions"]:
            row = score._row(rows, labels, data["modules"][call["module"]], q["candidate"], aliases)
            if row and labels[row["label"]].get("scope"):
                found.append([call["module"], q["candidate"], labels[row["label"]]["scope"], rule(q, sites),
                              said.get((call["module"], q["candidate"]))])
    return found


def test_the_rule_reads_cargo_groups_then_a_use_then_the_group():
    def asked(*sites):
        return rule({"evidence": list(range(len(sites)))}, dict(enumerate(
            {"kind": kind, "fact": fact, "path": path} for kind, fact, path in sites)))

    def use(path):
        return "source", "Step 5 scip reference to x", path

    cargo, npm = "crates package x; group ", "npm package x; group "
    assert asked(("declaration", cargo + "dev-dependencies", "Cargo.toml"), use("src/cli.rs")) == "test"
    assert asked(("declaration", cargo + "build-dependencies", "Cargo.toml"), use("build.rs")) == "build"
    assert asked(("declaration", cargo + "dependencies", "Cargo.toml"),
                 ("declaration", cargo + "dev-dependencies", "Cargo.toml")) == "application"
    assert asked(("declaration", npm + "devDependencies", "package.json"), use("src/index.tsx")) == "application"
    assert asked(("declaration", npm + "dependencies", "package.json"), use("src/a.test.ts")) == "test"
    assert asked(("declaration", npm + "devDependencies", "package.json")) == "test"
    assert asked(("declaration", "pypi package x", "requirements.txt")) == "application"


def test_roles_pair_the_label_with_the_rule_and_the_answer():
    question = {"candidate": "pypi:x", "issue": "omission", "evidence": [1]}
    given = {"calls": [{"module": "m", "questions": [question, {**question, "candidate": "pypi:unlabelled"}],
                        "sites": [{"id": 1, "kind": "declaration", "fact": "pypi package x", "path": "r.txt"}]}]}
    data = {"modules": {"m": {"paths": ["."], "technologies": []}}}
    labels = [{"module": ".", "ids": ["pypi:x"], "present": True, "scope": "build"}]
    base = score.baseline(data, labels)
    answer = [{"module": "m", "candidate": "pypi:x", "scope": "build"}]
    assert roles(data, labels, base, given, answer) == [["m", "pypi:x", "build", "application", "build"]]
    assert roles(data, labels, base, given) == [["m", "pypi:x", "build", "application", None]]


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
        known = roles(data, labels, base, arms[arm])
        stats[arm]["roles"] = len(known)
        stats[arm]["rule_right"] = sum(role == guess for _, _, role, guess, _ in known)
    new = questions(arms[NEW]) - questions(arms[OLD])
    direct = [{"module": module, "candidate": candidate, "decision": "suggest", "scope": "unknown"}
              for module, candidate, issue in new if issue == "omission"]
    result = score.run_score(data, labels, base, {"output": {"proposals": direct}})
    stats["direct"] = {"added": len(direct), **{k: result[k] for k in (
        "corrected", "components_corrected", "false_addition", "unlabelled_proposals")}}
    return base, stats


def test_identical_calls_cost_nothing_and_a_new_component_is_not_a_registry_hit():
    same = {"module": "worker", "sites": [], "questions": [{"candidate": "redis", "issue": "scope", "evidence": []}]}
    new = {"module": "shop", "sites": [],
           "questions": [{"candidate": "pypi:my-client", "issue": "omission", "evidence": []}]}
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


def answer_stats(data: dict, labels: list, base: dict, given: dict, results: list, calls: list, elapsed: int) -> dict:
    gaps = [gap["kind"] for result in results for gap in result["gaps"]]
    failed = (len(results) != len(given["calls"]) or len(calls) != len(results) or
              any(result["state"] != "ran" for result in results) or any(kind in FAILED for kind in gaps))
    stats = {"calls": len(calls), "gaps": sorted(set(gaps))}
    if failed:
        return {**stats, "failed": True, "attempts": diagnostics(calls)}
    proposals = [p for result in results for p in result["output"]["proposals"]]
    run = {"state": "ran", "output": {"proposals": proposals}, "calls": calls, "ms": elapsed}
    stats.update(score.run_score(data, labels, base, run))
    stats["roles"] = roles(data, labels, base, given, proposals)
    if not all("cost_usd" in c for c in calls):
        stats["cost_usd"] = None
    return stats


def test_replay_reports_the_outcome_of_all_calls():
    data = {"modules": {}}
    given = {"calls": [{"module": "m", "sites": [], "questions": []}] * 2}
    completed = {"state": "ran", "gaps": [], "output": {"proposals": []}}
    base = score.baseline(data, [])
    calls = [{"input_tokens": 2}, {"input_tokens": 3}]

    ok = answer_stats(data, [], base, given, [completed, completed], calls, 10)
    assert not ok["failed"] and ok["tokens_in"] == 5
    stopped = {"state": "ran", "gaps": [{"kind": "box_engine_failed"}]}
    failed = answer_stats(data, [], base, given, [completed, stopped], calls, 10)
    assert failed["failed"] and "roles" not in failed
    assert answer_stats(data, [], base, given, [completed], calls[:1], 10)["failed"]
    assert answer_stats(data, [], base, given, [completed, completed], calls[:1], 10)["failed"]
    skipped = {"state": "skipped", "gaps": []}
    assert answer_stats(data, [], base, given, [completed, skipped], calls, 10)["failed"]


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
        if len({stack_review._text(c) for c in given["calls"]}) != len(given["calls"]) or any(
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
    # One run per call: the review's check joins the answers by module, and D asks a module in more than one call.
    # A failed call loses the pair, so none follows it.
    results = []
    for call in given["calls"]:
        results.append(delegated_tasks.run(stack_review.TASK, {**given, "calls": [call]}, engine))
        if any(gap["kind"] in FAILED for gap in results[-1]["gaps"]):
            break
    elapsed = round((time.perf_counter() - started) * 1000)
    stats = {"case": data["case"], "index": data["index"], "trial": trial, "arm": arm, "effort": engine.effort,
             **answer_stats(data, labels, base, given, results, calls, elapsed)}
    print("STACK-ANSWERS", json.dumps(stats), flush=True)
    assert not stats["failed"]
