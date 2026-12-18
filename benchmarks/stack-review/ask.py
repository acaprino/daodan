"""Arms B and C on the frozen inputs, in the isolated live worker: one line per run, scored offline by score.py.

    modal run tests/modal_live_llm.py --args "benchmarks/stack-review/ask.py -m live_llm -s -q -k normcap" \
        | tee benchmarks/stack-review/results/<date>-normcap.log

B asks with the task contract only, C with the three guidance texts too; both send the same calls, numbered the same
(`stack_review.build` reserves the longest instructions before it selects). Each call is checked before it leaves:
one frozen call text, no tools. Nothing of a project is fetched or run here.
"""
import json
from pathlib import Path
import sys
import time

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from corpus import ARMS, CASES, REPEATS, frozen  # noqa: E402
from daodan.core import delegated_tasks  # noqa: E402
from daodan.core.delegated_tasks import stack_review  # noqa: E402

USAGE = ("input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "reasoning_tokens", "cost_usd")


def arm(given: dict, name: str) -> dict:
    return {**given, "guidance": sorted(stack_review.GUIDANCE) if name == "C" else []}


def guard(monkeypatch, given: dict, calls: list) -> None:
    """Let through only the frozen call texts, masked as `run` masks them, each with no tools; keep the usage."""
    from daodan.core import engines
    expected = {delegated_tasks._masked(stack_review._text(call)) for call in given["calls"]}
    send = engines._run_tool_json

    def counted(argv, **kwargs):
        if "--no-tools" not in argv or kwargs.get("stdin_text") not in expected:
            pytest.fail("unexpected request, withheld before dispatch", pytrace=False)
        started = time.perf_counter()
        result = send(argv, **kwargs)
        usage = (result[2] or {}).get("usage") or {}
        calls.append({"ms": round((time.perf_counter() - started) * 1000),
                      **{k: usage[k] for k in USAGE if type(usage.get(k)) in (int, float)}})
        return result

    monkeypatch.setattr(engines, "_run_tool_json", counted)


def test_the_guard_lets_only_the_frozen_calls_through(monkeypatch):
    from daodan.core import engines
    given = stack_review.build(
        {"units": [{"id": "m", "libraries": [{"ecosystem": "pypi", "name": "redis", "id": "redis", "path": "m/p.toml",
                                              "line": 3, "group": "dependency-groups.test"}],
                    "technologies": ["redis"], "technology_evidence": {"redis": {"path": "m/p.toml", "line": 3}}}],
         "technologies": []},
        {"inputs_digest": "s"},
        {"modules": [{"id": "m", "provenance": "build", "paths": ["m"], "excluded": [], "files": ["m/p.toml"],
                      "manifests": ["m/p.toml"], "kind": "python-package"}]})
    sent = []

    def answer(argv, *, stdin_text, **kwargs):
        sent.append((argv, stdin_text))
        return "done", 0, {"schema": "mukade.ask/1", "ok": True, "usage": {"input_tokens": 9},
                           "text": json.dumps({"reviews": [{"question": 1, "decision": "unclear", "scope": "unknown",
                                                            "evidence": []}]})}, ""

    monkeypatch.setattr(engines, "mukade_executable", lambda _: "unused")
    monkeypatch.setattr(engines, "_run_tool_json", answer)
    calls = []
    guard(monkeypatch, given, calls)
    for name in ARMS:
        record = delegated_tasks.run(stack_review.TASK, arm(given, name), engines.MukadeRemote(endpoint="offline"))
        assert record["state"] == "ran" and not record["gaps"]
    assert len(sent) == 2 and sent[0][1] == sent[1][1] and [c["input_tokens"] for c in calls] == [9, 9]
    systems = [argv[argv.index("--system") + 1] for argv, _ in sent]
    assert "GUIDANCE" not in systems[0] and all(f"GUIDANCE ({name})" in systems[1] for name in stack_review.GUIDANCE)


@pytest.mark.live_llm
@pytest.mark.parametrize("case", CASES)
def test_live_arms(case, tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(Path(__file__).resolve().parents[2] / "tests")
    import llm_gateway

    if not llm_gateway.live_enabled():
        pytest.skip("requires the isolated live LLM worker")
    given = frozen(case)["given"]
    for repeat in range(1, REPEATS + 1):
        for name in ARMS:
            calls = []
            guard(monkeypatch, given, calls)
            engine = llm_gateway.remote_engine(llm_gateway.BENCH_PROFILE, seconds=300,
                                               data_dir=tmp_path / f"profiles-{name}-{repeat}")
            started = time.perf_counter()
            record = delegated_tasks.run(stack_review.TASK, arm(given, name), engine)
            print("STACK-REVIEW-RUN", json.dumps({
                "case": case, "arm": name, "repeat": repeat, "profile": llm_gateway.BENCH_PROFILE,
                "ms": round((time.perf_counter() - started) * 1000), "calls": calls,
                "state": record["state"], "output": record["output"], "gaps": record["gaps"]}, sort_keys=True),
                flush=True)
