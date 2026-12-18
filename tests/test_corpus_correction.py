"""The correction rounds of the corpus run (`benchmarks/module-runtime/correction.py`): which folders a round is told,
when a batch ends, and how a round's run is laid over the result it corrects."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "module-runtime"))

import correction  # noqa: E402


def _app(root: str, state: str, place: str | None = None, **more) -> dict:
    return {"root": root, "state": state, "declared_in": place or f"{root}/package.json#scripts.dev", **more}


def _result(*apps, gaps=(), reports=None, state="ran", **more) -> dict:
    return {"state": state, "apps": list(apps), "gaps": list(gaps), "reports": reports or {}, **more}


def _record(revision: str, calls: int = 1, state: str = "ran") -> dict:
    return {"state": "ran", "output": {"revision": revision}, "gateway": {"calls": [{}] * calls}, "round": {"state": state}}


def _said(failed: str) -> dict:
    return {"text": f"\n build failed gap build_failed {failed}", "failed": failed}


def test_the_flag_gives_a_batch_at_most_and_none_by_default():
    assert correction.rounds({}) == 0 and correction.rounds({"KIRI_CORRECT": "3"}) == correction.ROUNDS == 3
    for raw in ("4", "-1", "two"):
        with pytest.raises(ValueError):
            correction.rounds({"KIRI_CORRECT": raw})


def test_a_round_s_run_replaces_the_apps_of_its_folders_and_the_gaps_at_their_places():
    before = _result(
        _app("api", "ready"), _app("web", "not_started", tests=[{"path": "web/package.json", "state": "not_run"}]),
        gaps=[{"kind": "build_failed", "path": "web/package.json#scripts.dev"},
              {"kind": "no_tests", "path": "web/package.json"}, {"kind": "module_test_failed", "path": "api/Makefile:3"},
              {"kind": "memory_limit_reached"}],
        network_decisions=[{"host": "a"}], logs={"apps/build-1.log": "old"})
    after = _result(
        _app("web", "ready", "commands-box.json#x"),
        gaps=[{"kind": "not_ready", "path": "commands-box.json#x"},
              {"kind": "start_deferred", "path": "api/package.json#scripts.dev"}, {"kind": "approval_required"}],
        reports={"web": _said("b")}, network_decisions=[{"host": "b"}], logs={"apps/build-1.log": "new"})
    laid = correction.laid(before, after, {"web"})
    assert [(app["root"], app["state"]) for app in laid["apps"]] == [("api", "ready"), ("web", "ready")]
    # the old gaps of the folder leave; of the new run, those at its app's place and the run's own stay
    assert [(gap["kind"], gap.get("path")) for gap in laid["gaps"]] == [
        ("module_test_failed", "api/Makefile:3"), ("memory_limit_reached", None),
        ("not_ready", "commands-box.json#x"), ("approval_required", None)]
    assert laid["reports"] == {"web": _said("b")} and laid["logs"] == {"apps/build-1.log": "new"}
    assert laid["network_decisions"] == [{"host": "a"}, {"host": "b"}]


def test_a_batch_runs_only_what_failed_and_ends_when_nothing_is_left():
    asked, ran = [], []

    def ask(record, reports):
        asked.append((record["output"]["revision"], reports))
        return _record(f"r{len(asked)}")

    def run(record, roots):
        ran.append((record["output"]["revision"], roots))
        return _result(_app("web", "ready"), seconds=7)

    first = _result(_app(".", "ready"), _app("web", "not_started"), reports={"web": _said("a")}, seconds=40)
    result, model, history, ended = correction.correct(first, _record("r0"), ask, run, 3)
    assert ended == "corrected" and model["output"]["revision"] == "r1"
    assert asked == [("r0", {"web": _said("a")["text"]})] and ran == [("r1", ["web"])]
    assert sorted((app["root"], app["state"]) for app in result["apps"]) == [(".", "ready"), ("web", "ready")]
    # round 0 is the plan as first run: the arm with no correction of the same run
    assert history[0] == {"round": 0, "seconds": 40, "apps": [{"root": ".", "state": "ready"},
                                                              {"root": "web", "state": "not_started"}]}
    assert history[1] == {"round": 1, "roots": ["web"], "reports": {"web": _said("a")["text"]}, "calls": 1,
                          "gateway": {"calls": [{}]}, "seconds": 7, "apps": [{"root": "web", "state": "ready"}]}


def test_a_folder_that_fails_the_same_way_twice_is_not_asked_again():
    def run(record, roots):
        return _result(_app("web", "not_started"), reports={"web": _said("a")})

    first = _result(_app("web", "not_started"), reports={"web": _said("a")})
    result, model, history, ended = correction.correct(first, _record("r0"), lambda record, reports: _record("r1"), run, 3)
    assert ended == "same_failure" and [row["round"] for row in history] == [0, 1]
    assert model["output"]["revision"] == "r1" and result["apps"][0]["state"] == "not_started"


def test_a_batch_ends_at_its_limit_and_a_new_failure_is_told_in_the_next_round():
    number = iter(range(1, 9))

    def run(record, roots):
        return _result(_app("web", "not_started"), reports={"web": _said(record["output"]["revision"])})

    first = _result(_app("web", "not_started"), reports={"web": _said("r0")})
    _result_, model, history, ended = correction.correct(
        first, _record("r0"), lambda record, reports: _record(f"r{next(number)}"), run, 3)
    assert ended == "rounds" and [row["round"] for row in history] == [0, 1, 2, 3]
    assert model["output"]["revision"] == "r3"


def test_an_unchanged_plan_or_a_model_that_did_not_answer_runs_nothing():
    def run(record, roots):
        raise AssertionError("nothing to run")

    first = _result(_app("web", "not_started"), reports={"web": _said("a")})
    for answer, why in ((_record("r0"), "plan_unchanged"), (_record("r0", 0, "failed"), "inference_failed"),
                        ({"state": "failed", "gaps": []}, "inference_failed")):
        result, model, history, ended = correction.correct(first, _record("r0"), lambda record, reports: answer, run, 3)
        assert ended == why and result is first and model["output"]["revision"] == "r0"
        assert [row["round"] for row in history] == [0, 1] and "apps" not in history[1]


def test_a_revision_kiri_does_not_run_leaves_the_result_and_its_plan():
    first = _result(_app("web", "not_started"), reports={"web": _said("a")})
    result, model, history, ended = correction.correct(
        first, _record("r0"), lambda record, reports: _record("r1"),
        lambda record, roots: {"state": "blocked", "cause": "exit 1"}, 3)
    assert ended == "run_blocked" and result is first and model["output"]["revision"] == "r0"
    assert history[1]["apps"] == []
