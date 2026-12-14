"""Replay only the attested site coordinates in the isolated Modal worker. No project downloads."""
import json
from pathlib import Path
import time

import pytest

from corpus import CASES, MISSED, PIN

FIELDS = ("basis", "tech", "host", "path", "line")


def scores(selected, *, dynamic):
    labelled = {i: row["truth"] for i, row in enumerate(CASES, 1)
                if row["truth"] != "mixed" and (not dynamic or row["basis"] != "literal")}
    positives = {i for i, value in labelled.items() if value == "yes"}
    accepted = selected & labelled.keys()
    tp = len(accepted & positives)
    return {"tp": tp, "fp": len(accepted) - tp, "fn": len(positives) - tp,
            "precision": tp / len(accepted) if accepted else None, "recall": tp / len(positives)}


def report(name, ids):
    print("HOST-SCORES", name, json.dumps([scores(ids, dynamic=d) for d in (False, True)]), flush=True)


def test_scoring_distinguishes_mixed_wrong_and_missing():
    assert scores({1, 4, 8, 20}, dynamic=True) == {"tp": 1, "fp": 1, "fn": 9, "precision": 0.5, "recall": 0.1}
    assert scores(set(), dynamic=False) == {"tp": 0, "fp": 0, "fn": 15, "precision": None, "recall": 0}
    offered = set(range(1, len(CASES) + 1)) - MISSED
    report("literals", {i for i in offered if CASES[i - 1]["basis"] == "literal"})
    report("unfiltered", offered)


def guard_batch(monkeypatch, expected, metrics):
    """Allow one no-tools request with exactly the prepared rows. Mukade alone reports token usage."""
    from daodan.core import engines

    assert 0 < len(expected) <= 60
    send = engines._run_tool_json
    metrics.update(calls=0, rows=len(expected))
    received = []

    def counted(argv, **kwargs):
        # Check the final masked payload and bound even the adapter's transient retries.
        text = kwargs["stdin_text"]
        if metrics["calls"] or "--no-tools" not in argv or [json.loads(row) for row in text.splitlines()] != expected:
            pytest.fail("unexpected request, withheld before dispatch", pytrace=False)
        metrics["calls"] += 1
        metrics["bytes"] = len(text.encode())
        result = send(argv, **kwargs)
        received.append((result[2] or {}).get("text"))
        cause = engines._remote_retry_cause(result[0], result[2], transient=True)
        metrics["timed_out"] = cause == "timeout"
        if cause:
            metrics["cause"] = cause
        usage = (result[2] or {}).get("usage") or {}
        metrics.update({k: usage[k] for k in ("input_tokens", "output_tokens", "cache_read_tokens",
                                             "cache_write_tokens", "reasoning_tokens", "cost_usd")
                        if type(usage.get(k)) in (int, float)})
        return result

    monkeypatch.setattr(engines, "_run_tool_json", counted)
    return received


def review(monkeypatch, engine, metrics):
    from daodan.core import delegated_tasks, stack_analyser
    from daodan.core.delegated_tasks import hosts

    assert stack_analyser.VERSION == PIN
    # Order independently of truth. Keep the original case numbers and labels local.
    offered = {i: {key: c[key] for key in FIELDS}
               for i, c in sorted(enumerate(CASES, 1), key=lambda pair: pair[1]["repo"]) if i not in MISSED}
    guard_batch(monkeypatch, [{"site": i, **row} for i, row in enumerate(offered.values(), 1)], metrics)
    result = delegated_tasks.run(hosts.TASK, {"sites": list(offered.values())}, engine)
    assert metrics.get("bytes") and result["state"] == "ran" and not result["gaps"], result["gaps"]
    decisions = dict.fromkeys(offered, "unclear")
    for proposal in result["output"]["proposals"]:
        [i] = [i for i, c in offered.items() if all(proposal[k] == c[k] for k in FIELDS)]
        assert proposal["strength"] == ("mentioned" if offered[i]["basis"] == "literal" else "inferred")
        decisions[i] = proposal["context"]
    literal = {i for i, c in offered.items() if c["basis"] == "literal"}
    kept = literal | {i for i, context in decisions.items() if context != "unclear"}
    return decisions, literal, kept


def test_masked_batch_keeps_only_controls_on_full_abstention(monkeypatch):
    from daodan.core import engines

    def abstain(argv, *, stdin_text, **kwargs):
        replies = [{"site": json.loads(row)["site"], "context": "unclear"} for row in stdin_text.splitlines()]
        return "done", 0, {"schema": "mukade.ask/1", "ok": True, "text": json.dumps({"reviews": replies})}, ""

    monkeypatch.setattr(engines, "mukade_executable", lambda _: "unused")
    monkeypatch.setattr(engines, "_run_tool_json", abstain)
    metrics = {}
    decisions, literal, kept = review(monkeypatch, engines.MukadeRemote(endpoint="offline"), metrics)
    assert metrics["calls"] == 1 and metrics["rows"] == len(decisions) == len(CASES) - len(MISSED)
    assert kept == literal == {16, 17, 18, 19, 20}


@pytest.mark.live_llm
def test_live_review(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(Path(__file__).resolve().parents[2] / "tests")
    import llm_gateway

    if not llm_gateway.live_enabled():
        pytest.skip("requires the isolated live LLM worker")
    profile = llm_gateway.BENCH_PROFILE
    engine = llm_gateway.remote_engine(profile, seconds=300, data_dir=tmp_path / "profiles")
    metrics = {}
    start = time.perf_counter()
    try:
        decisions, literal, kept = review(monkeypatch, engine, metrics)
    finally:
        metrics["ms"] = round((time.perf_counter() - start) * 1000)
        print("HOST-METRICS", json.dumps(metrics, sort_keys=True), flush=True)
    print("HOST-REVIEW", json.dumps({"contexts": decisions, "dynamic_abstentions": sorted(set(decisions) - kept),
                                    "literal_controls": sorted(literal)}, sort_keys=True), flush=True)
    report("reviewed", kept)
