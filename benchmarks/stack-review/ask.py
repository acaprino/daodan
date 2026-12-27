"""Arms B and C on the frozen inputs, in the isolated live worker: one line per run, scored offline by score.py.

    modal run tests/modal_live_llm.py --args "benchmarks/stack-review/ask.py -m live_llm -s -q -k normcap-r1" \
        | tee benchmarks/stack-review/results/<date>-normcap-r1.log

B asks with the task contract only, C with the three guidance texts too; both send the same calls, numbered the same
(`stack_review.build` reserves the longest instructions before it selects). Each call is checked before it leaves:
one frozen call text, no tools. Nothing of a project is fetched or run here. One repetition per invocation: a call
takes up to two minutes, and four calls of two arms stay within the worker's half hour. Each call keeps how it ended:
the tool's state and exit code, Mukade's reason (an HTTP status, a transport error, a timeout or its error kind) and
whether it cut the answer, and which frozen call it carried; never a message, which can quote the request.
"""
import json
from pathlib import Path
import sys
import time

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from corpus import ARMS, CASES, PROFILE, REPEATS, frozen  # noqa: E402
from daodan.core import delegated_tasks  # noqa: E402
from daodan.core.delegated_tasks import stack_review  # noqa: E402

USAGE = ("input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "reasoning_tokens", "cost_usd")


def _ending(engines, state: str, payload: dict) -> dict:
    """How a call ended, by fixed codes only: the reason Daodan retries on (`engines._remote_retry_cause`), else the
    HTTP status in Mukade's fixed words (`engines.HTTP_ANSWER`, one Daodan does not retry, such as 400 or 402), else
    Mukade's error kind; and its cut answer."""
    error = payload.get("error") if isinstance(payload.get("error"), dict) else {}
    kind, message = error.get("kind"), error.get("message")
    if kind == "answer" and isinstance(message, str) and "spent its output limit before writing an answer" in message:
        return {"failure": "output_limit"}
    status = message.removeprefix(engines.HTTP_ANSWER) if isinstance(message, str) else ""
    failure = engines._remote_retry_cause(state, payload, True) or (
        f"http_{status}" if len(status) == 3 and status.isascii() and status.isdigit() else None) or (
        kind if isinstance(kind, str) and kind.isidentifier() and len(kind) <= 32 else None)
    return {**({"failure": failure} if failure else {}), **({"truncated": True} if payload.get("truncated") else {})}


def arm(given: dict, name: str) -> dict:
    return {**given, "guidance": sorted(stack_review.GUIDANCE) if name == "C" else []}


def guard(monkeypatch, given: dict, calls: list) -> None:
    """Let through only the frozen call texts, masked as `run` masks them, each with no tools; keep the usage, how each
    call ended and which frozen call it carried, so that a retried attempt keeps its call."""
    from daodan.core import engines
    expected = {delegated_tasks._masked(stack_review._text(call)): index for index, call in enumerate(given["calls"])}
    send = engines._run_tool_json

    def counted(argv, **kwargs):
        if "--no-tools" not in argv or kwargs.get("stdin_text") not in expected:
            pytest.fail("unexpected request, withheld before dispatch", pytrace=False)
        started = time.perf_counter()
        result = send(argv, **kwargs)
        state, code, payload = result[0], result[1], result[2] if isinstance(result[2], dict) else {}
        usage = payload.get("usage") or {}
        calls.append({"call": expected[kwargs["stdin_text"]], "ms": round((time.perf_counter() - started) * 1000),
                      "state": state, "code": code if type(code) is int else None, **_ending(engines, state, payload),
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

    def answer(argv, *, stdin_text, **kwargs):  # the system prompt's file goes when the call ends: read it here
        sent.append((Path(argv[argv.index("--system-file") + 1]).read_text(encoding="utf-8"), stdin_text))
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
    assert [(c["call"], c["state"], c["code"]) for c in calls] == [(0, "done", 0), (0, "done", 0)]
    systems = [system for system, _ in sent]
    assert "GUIDANCE" not in systems[0] and all(f"GUIDANCE ({name})" in systems[1] for name in stack_review.GUIDANCE)


def test_a_call_keeps_how_it_ended_by_codes_only():
    from daodan.core import engines
    failed = {"schema": "mukade.ask/1", "ok": False}
    limit = {"kind": "answer", "message": "the model spent its output limit before writing an answer: raise --max-tokens"}
    assert _ending(engines, "done", {**failed, "error": limit}) == {"failure": "output_limit"}
    assert _ending(engines, "done", {**failed, "error": {"kind": "failed", "message": engines.HTTP_ANSWER + "429"}}) == {
        "failure": "http_429"}
    assert _ending(engines, "done", {**failed, "error": {"kind": "failed", "message": engines.HTTP_ANSWER + "402"}}) == {
        "failure": "http_402"}
    assert _ending(engines, "done", {**failed, "error": {"kind": "failed", "message": engines.HTTP_ANSWER + "40x"}}) == {
        "failure": "failed"}
    assert _ending(engines, "done", {**failed, "error": {"kind": "auth", "message": "key sk-123 refused"}}) == {
        "failure": "auth"}
    assert _ending(engines, "done", {**failed, "error": {"kind": "see https://gw/v1", "message": "x"}}) == {}
    assert _ending(engines, "timeout", {}) == {"failure": "timeout"}
    assert _ending(engines, "done", {"schema": "mukade.ask/1", "ok": True, "truncated": True}) == {"truncated": True}


@pytest.mark.live_llm
@pytest.mark.parametrize("case,repeat", [(case, repeat) for case in CASES for repeat in range(1, REPEATS + 1)],
                         ids=[f"{case}-r{repeat}" for case in CASES for repeat in range(1, REPEATS + 1)])
def test_live_arms(case, repeat, tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(Path(__file__).resolve().parents[2] / "tests")
    import llm_gateway

    if not llm_gateway.live_enabled(key_env=llm_gateway.profile_config(PROFILE)["key_env"]):
        pytest.skip("requires the isolated live LLM worker")
    given = frozen(case)["given"]
    for name in ARMS:
        calls = []
        guard(monkeypatch, given, calls)
        engine = llm_gateway.remote_engine(PROFILE, seconds=300,
                                           data_dir=tmp_path / f"profiles-{name}-{repeat}")
        started = time.perf_counter()
        record = delegated_tasks.run(stack_review.TASK, arm(given, name), engine)
        print("STACK-REVIEW-RUN", json.dumps({
            "case": case, "arm": name, "repeat": repeat, "profile": PROFILE,
            "ms": round((time.perf_counter() - started) * 1000), "calls": calls,
            "state": record["state"], "output": record["output"], "gaps": record["gaps"]}, sort_keys=True),
            flush=True)
