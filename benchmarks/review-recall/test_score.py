"""The figures of `score.py` on a hand-made case, without a review or a model.

    python -m pytest benchmarks/review-recall/test_score.py -q
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location("review_recall_score", Path(__file__).with_name("score.py"))
score = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(score)

CASE = {"name": "sample", "source": {"repo": "https://example.com/sample.git", "commit": "0" * 40}, "defects": [
    {"id": "D1", "title": "lost update", "confirmed": True},
    {"id": "D2", "title": "export skips rows", "confirmed": True},
    {"id": "D3", "title": "event lost at start", "confirmed": False},
]}


def run(configuration, *findings, tokens=1000, cost=3.0):
    return {"configuration": configuration, "state": "reported", "findings": [{"id": finding} for finding in findings],
            "tokens": tokens, "cost_usd": cost, "seconds": 60}


def test_recall_counts_confirmed_defects_once_and_precision_counts_new_ones_as_real():
    row = score.score(CASE, run("B", "f1", "f2", "f3", "f4"), {"f1": "D1", "f2": "D1", "f3": "new", "f4": "false"})
    assert row["found"] == ["D1"] and row["missed"] == ["D2"]
    assert row["recall"] == 0.5
    assert row["precision"] == 0.75
    assert (row["false_positives"], row["new"], row["unjudged"]) == (1, 1, 0)
    assert row["tokens_per_real_defect"] == pytest.approx(1000 / 3)
    assert row["cost_per_real_defect"] == pytest.approx(1.0)


def test_an_unconfirmed_defect_is_reported_and_stays_out_of_recall():
    row = score.score(CASE, run("B", "f1"), {"f1": "D3"})
    assert row["found"] == ["D3"] and row["recall"] == 0.0 and row["missed"] == ["D1", "D2"]


def test_an_unjudged_finding_withholds_precision():
    row = score.score(CASE, run("B", "f1", "f2"), {"f1": "D1"})
    assert row["unjudged"] == 1 and row["precision"] is None and row["recall"] == 0.5


def test_a_verdict_on_an_unknown_finding_or_defect_is_refused():
    with pytest.raises(ValueError, match="findings the run does not have"):
        score.score(CASE, run("B", "f1"), {"f9": "D1"})
    with pytest.raises(ValueError, match="defects the case does not have"):
        score.score(CASE, run("B", "f1"), {"f1": "D9"})


def test_the_matrix_counts_each_defect_over_the_runs_of_a_configuration():
    rows = [score.score(CASE, run("B", "f1"), {"f1": "D1"}),
            score.score(CASE, run("B", "f1", "f2", tokens=3000, cost=5.0), {"f1": "D1", "f2": "D2"}),
            score.score(CASE, run("C", "f1", "f2"), {"f1": "D1", "f2": "D2"})]
    table = score.matrix(CASE, rows)
    assert table["B"]["runs"] == 2 and table["B"]["defects"] == {"D1": 2, "D2": 1, "D3": 0}
    assert table["B"]["recall"] == 0.75 and table["B"]["recall_range"] == [0.5, 1.0] and table["B"]["tokens"] == 2000
    assert table["B"]["cost_usd"] == 4.0
    assert table["C"]["recall"] == 1.0 and table["C"]["precision"] == 1.0


def test_findings_are_counted_by_provenance_and_by_a_cited_map_line():
    findings = [
        {"id": "f1", "premise_provenance": "shared-context", "evidence": ".daodan/map/runs/review/05-risks.md:42"},
        {"id": "f2", "premise_provenance": "mixed", "evidence": "store.py:10; .team-review/01-context.md:3 says so"},
        {"id": "f3", "premise_provenance": "independent", "evidence": "02-interfaces.md:7 names it; notes.md:3"},
        {"id": "f4"},
    ]
    row = score.score(CASE, {**run("B"), "findings": findings}, {})
    assert row["provenance"] == {"shared-context": 1, "mixed": 1, "independent": 1, "none": 1}
    assert row["map_cited"] == 2
    table = score.matrix(CASE, [row, score.score(CASE, run("B", "f1"), {})])
    assert table["B"]["provenance"] == {"independent": 0.5, "mixed": 0.5, "none": 1.0, "shared-context": 0.5}
    assert table["B"]["map_cited"] == 1


def test_recall_splits_by_the_defects_the_map_named_and_a_run_not_reported_is_refused():
    row = score.score(CASE, run("A", "f1", "f2"), {"f1": "D1", "f2": "D3"}, named=["D1", "D3"])
    assert (row["named_recall"], row["unnamed_recall"]) == (1.0, 0.0)
    assert score.score(CASE, run("A", "f1"), {"f1": "D1"})["named_recall"] is None
    with pytest.raises(ValueError, match="named.json names defects"):
        score.score(CASE, run("A"), {}, named=["D9"])
    with pytest.raises(ValueError, match="'invalid', not reported: B carries no map"):
        score.score(CASE, {**run("B"), "state": "invalid", "cause": "B carries no map"}, {})


def test_the_share_of_workers_that_read_the_map_is_carried_and_its_median_needs_every_run():
    rows = [score.score(CASE, {**run("B"), "map_use": {"map_read_rate": rate}}, {}) for rate in (0.5, 1.0)]
    assert [row["map_read_rate"] for row in rows] == [0.5, 1.0]
    assert score.matrix(CASE, rows)["B"]["map_read_rate"] == 0.75
    rows.append(score.score(CASE, run("B"), {}))
    assert rows[-1]["map_read_rate"] is None and score.matrix(CASE, rows)["B"]["map_read_rate"] is None
    cut = [score.score(CASE, {**run("C"), "map_use": {"cut_read_rate": rate}}, {}) for rate in (0.2, 0.6)]
    assert score.matrix(CASE, cut)["C"]["cut_read_rate"] == 0.4 and rows[0]["cut_read_rate"] is None
    asked = [score.score(CASE, {**run("D"), "map_use": {"map_queries": n, "uncertain_queries": 1}}, {}) for n in (2, 6)]
    assert (score.matrix(CASE, asked)["D"]["map_queries"], score.matrix(CASE, asked)["D"]["uncertain_queries"]) == (4, 1)
    assert cut[0]["map_queries"] is None and score.matrix(CASE, cut)["C"]["map_queries"] is None
