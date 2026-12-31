"""Paired step 5 comparison using the same snapshot. No project command, endpoint or model."""
import os
from contextlib import contextmanager
from pathlib import Path

import pytest

from sites import CASES, candidate, compare_callers, evidence, flow_literal
from daodan.core import edge_view, flows, pipeline


@contextmanager
def static_analysis(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "step4-baseline"))
    import baseline

    with baseline.no_model():
        baseline.require_kiri()
        yield


def index_snapshot(manifest, number, *, required=()):
    # Kiri still asks. The analysis answers once for public downloads only and records each answer.
    events = []
    result = pipeline.run(manifest, [events.append], start="link_calls", stop="link_calls",
                          run_commands="none", allow_all_hosts=True)
    for event in events:
        for answer in event.get("data", {}).get("answers", ()):
            print("KIRI", number, answer["host"], answer["answer"], flush=True)
    report = result["link_calls"]
    view = edge_view.load_edge_view(manifest)
    states = {language: row["state"] for language, row in report.get("languages", {}).items()}
    print("INDEX", number, states, view["coverage"]["status"], flush=True)
    if not states or not view["profile"]["engine_available"] or any(
            states.get(language) != "fresh" for language in required or states):
        pytest.fail("no usable index for the comparison", pytrace=False)


@pytest.mark.skipif(os.environ.get("DAODAN_ADDRESS_INDEX_SMOKE") != "1", reason="requires Kiri")
@pytest.mark.parametrize("number", [7, 8, 9, 13])
def test_indexed(tmp_path, monkeypatch, number):
    with static_analysis(monkeypatch):
        case = CASES[number - 1]
        manifest, matches = candidate(tmp_path, number)
        if len(matches) != 1 or matches[0]["pattern"] is None:
            pytest.fail("missing, ambiguous or withheld address", pytrace=False)
        before = evidence(case, matches, flow_literal(manifest, matches[0]))[1]
        index_snapshot(manifest, number)
        after = evidence(case, matches, flow_literal(manifest, matches[0]))[1]
        print("SCIP", number, "before", before, "after", after, flush=True)
        assert before == "unanswered" and after != "wrong"
        site = matches[0]
        links = flows.cached_links(manifest, [])
        row, = [item for item in links["addresses"]
                if all(item[key] == site[key] for key in ("file", "line", "column"))]
        compare_callers(number, links, row)
        print("INDEXED GRAPH", number, row["grade"], flush=True)
        if after == "exact":
            assert row["host"] == case["host"] and row["grade"] == "inferred"
            assert {"file": case["path"], "line": case["proof"]} in row["declarations"]
        else:
            assert row["host"] is None
