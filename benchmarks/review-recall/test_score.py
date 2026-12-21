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
    row = score.score(CASE, run("map-docs", "f1", "f2", "f3", "f4"), {"f1": "D1", "f2": "D1", "f3": "new", "f4": "false"})
    assert row["found"] == ["D1"] and row["missed"] == ["D2"]
    assert row["recall"] == 0.5
    assert row["precision"] == 0.75
    assert (row["false_positives"], row["new"], row["unjudged"]) == (1, 1, 0)
    assert row["tokens_per_real_defect"] == pytest.approx(1000 / 3)
    assert row["cost_per_real_defect"] == pytest.approx(1.0)


def test_an_unconfirmed_defect_is_reported_and_stays_out_of_recall():
    row = score.score(CASE, run("map-docs", "f1"), {"f1": "D3"})
    assert row["found"] == ["D3"] and row["recall"] == 0.0 and row["missed"] == ["D1", "D2"]


def test_correct_controls_stay_out_of_recall_and_cannot_be_matched_as_defects():
    case = {**CASE, "controls": [{"id": "C1", "for": "D1"}]}
    report = run("map-docs", "f1", "f2")
    row = score.score(case, report, {"f1": "D1", "f2": "false"})
    assert row["recall"] == 0.5 and row["false_positives"] == 1
    assert "C1" not in score.matrix(case, [row])["map-docs"]["defects"]
    with pytest.raises(ValueError, match="defects the case does not have"):
        score.score(case, report, {"f1": "D1", "f2": "C1"})


def test_process_trial_without_annotations_has_no_recall_even_with_a_real_finding():
    case = {**CASE, "defects": []}
    row = score.score(case, run("source-only", "f1"), {"f1": "new"})
    summary = score.matrix(case, [row])["source-only"]
    assert row["recall"] is None and row["new"] == 1
    assert summary["recall"] is None and summary["recall_range"] is None and summary["defects"] == {}


def test_an_unjudged_finding_withholds_precision():
    row = score.score(CASE, run("map-docs", "f1", "f2"), {"f1": "D1"})
    assert row["unjudged"] == 1 and row["precision"] is None and row["recall"] == 0.5


def test_a_verdict_on_an_unknown_finding_or_defect_is_refused():
    with pytest.raises(ValueError, match="findings the run does not have"):
        score.score(CASE, run("map-docs", "f1"), {"f9": "D1"})
    with pytest.raises(ValueError, match="defects the case does not have"):
        score.score(CASE, run("map-docs", "f1"), {"f1": "D9"})


def test_the_matrix_counts_each_defect_over_the_runs_of_a_configuration():
    rows = [score.score(CASE, run("map-docs", "f1"), {"f1": "D1"}),
            score.score(CASE, run("map-docs", "f1", "f2", tokens=3000, cost=5.0), {"f1": "D1", "f2": "D2"}),
            score.score(CASE, run("flow-groups", "f1", "f2"), {"f1": "D1", "f2": "D2"})]
    table = score.matrix(CASE, rows)
    assert table["map-docs"]["runs"] == 2 and table["map-docs"]["defects"] == {"D1": 2, "D2": 1, "D3": 0}
    assert table["map-docs"]["recall"] == 0.75 and table["map-docs"]["recall_range"] == [0.5, 1.0] and table["map-docs"]["tokens"] == 2000
    assert table["map-docs"]["cost_usd"] == 4.0
    assert table["flow-groups"]["recall"] == 1.0 and table["flow-groups"]["precision"] == 1.0


def test_the_matrix_lists_each_set_of_reviewers_its_runs_had():
    def with_roles(*roles):
        return score.score(CASE, run("map-docs", "f1") | {"map_use": {"roles": list(roles)}}, {"f1": "D1"})

    rows = [with_roles("code-auditor", "python-auditor"), with_roles("code-auditor", "python-auditor"),
            with_roles("code-auditor", "prior-art-auditor", "python-auditor"),
            score.score(CASE, run("map-docs", "f1"), {"f1": "D1"})]  # a run before the record: no roles
    assert rows[0]["roles"] == ["code-auditor", "python-auditor"] and rows[-1]["roles"] is None
    assert score.matrix(CASE, rows)["map-docs"]["roles"] == [
        ["code-auditor", "prior-art-auditor", "python-auditor"], ["code-auditor", "python-auditor"]]
    assert score.matrix(CASE, rows[-1:])["map-docs"]["roles"] == []


def test_findings_are_counted_by_provenance_and_by_a_cited_map_line():
    findings = [
        {"id": "f1", "premise_provenance": "shared-context", "evidence": ".daodan/map/runs/review/05-risks.md:42"},
        {"id": "f2", "premise_provenance": "mixed", "evidence": "store.py:10; .team-review/01-context.md:3 says so"},
        {"id": "f3", "premise_provenance": "independent", "evidence": "02-interfaces.md:7 names it; notes.md:3"},
        {"id": "f4"},
    ]
    row = score.score(CASE, {**run("map-docs"), "findings": findings}, {})
    assert row["provenance"] == {"shared-context": 1, "mixed": 1, "independent": 1, "none": 1}
    assert row["map_cited"] == 2
    table = score.matrix(CASE, [row, score.score(CASE, run("map-docs", "f1"), {})])
    assert table["map-docs"]["provenance"] == {"independent": 0.5, "mixed": 0.5, "none": 1.0, "shared-context": 0.5}
    assert table["map-docs"]["map_cited"] == 1


def test_recall_splits_by_the_defects_the_map_named_and_a_run_not_reported_is_refused():
    row = score.score(CASE, run("source-only", "f1", "f2"), {"f1": "D1", "f2": "D3"}, named=["D1", "D3"])
    assert (row["named_recall"], row["unnamed_recall"]) == (1.0, 0.0)
    assert score.score(CASE, run("source-only", "f1"), {"f1": "D1"})["named_recall"] is None
    with pytest.raises(ValueError, match="named.json names defects"):
        score.score(CASE, run("source-only"), {}, named=["D9"])
    with pytest.raises(ValueError, match="'invalid', not reported: job-02 carries no map"):
        score.score(CASE, {**run("map-docs"), "state": "invalid", "cause": "job-02 carries no map"}, {})


def test_the_share_of_workers_that_read_the_map_is_carried_and_its_median_needs_every_run():
    rows = [score.score(CASE, {**run("map-docs"), "map_use": {"map_read_rate": rate}}, {}) for rate in (0.5, 1.0)]
    assert [row["map_read_rate"] for row in rows] == [0.5, 1.0]
    assert score.matrix(CASE, rows)["map-docs"]["map_read_rate"] == 0.75
    rows.append(score.score(CASE, run("map-docs"), {}))
    assert rows[-1]["map_read_rate"] is None and score.matrix(CASE, rows)["map-docs"]["map_read_rate"] is None
    cut = [score.score(CASE, {**run("flow-groups"), "map_use": {"cut_read_rate": rate}}, {}) for rate in (0.2, 0.6)]
    assert score.matrix(CASE, cut)["flow-groups"]["cut_read_rate"] == 0.4 and rows[0]["cut_read_rate"] is None
    asked = [score.score(CASE, {**run("map-queries"), "map_use": {"map_queries": n, "uncertain_queries": 1}}, {}) for n in (2, 6)]
    assert (score.matrix(CASE, asked)["map-queries"]["map_queries"], score.matrix(CASE, asked)["map-queries"]["uncertain_queries"]) == (4, 1)
    assert cut[0]["map_queries"] is None and score.matrix(CASE, cut)["flow-groups"]["map_queries"] is None


NEEDS = {**CASE, "defects": [{**CASE["defects"][0], "needs": ["srv/orders.py", "web/api.ts"]}, *CASE["defects"][1:]]}


def job(paths, read=None, context=(), cut=(), unbriefed=None):
    """A discovery job as the launcher keeps it: `read` is None when no worker delivered it."""
    return {"paths": paths, "context": list(context), "cut_files": list(cut),
            "read": {} if read is None else {"w": read}, "unbriefed": {"w": unbriefed} if unbriefed else {}}


def missed(jobs, linked=(), case=NEEDS):
    return score.score(case, {**run("flow-groups"), "map_use": {"jobs": jobs}, "linked": linked}, {})["causes"]


def test_a_missed_defect_gets_the_cause_where_the_maps_evidence_stopped():
    apart = [job(["srv/orders.py"], read=["srv/orders.py"]), job(["web/api.ts"], read=["web/api.ts"])]
    assert missed(apart) == {"D1": "extraction"}
    assert missed(apart, linked=[["srv/orders.py", "web/api.ts"]]) == {"D1": "selection"}
    # A link to a third file joins nothing among the files the defect needs.
    assert missed(apart, linked=[["srv/orders.py", "srv/x.py"], ["srv/x.py", "web/api.ts"]]) == {"D1": "extraction"}
    held = dict(paths=["srv/orders.py"], cut=["web/api.ts"])
    assert missed([job(**held)]) == {"D1": "delivery"}  # no worker delivered the job
    assert missed([job(**held, read=["srv/orders.py"], unbriefed=["web/api.ts"])]) == {"D1": "delivery"}
    assert missed([job(**held, read=["srv/orders.py"])]) == {"D1": "use"}
    assert missed([job(**held, read=["srv/orders.py", "web/api.ts", "README.md"])]) == {"D1": "interpretation"}
    # A worker that Read both on its own consulted them, whatever its job named.
    assert missed([job(["srv/orders.py"], read=["srv/orders.py", "web/api.ts"])]) == {"D1": "interpretation"}
    one = {**CASE, "defects": [{**CASE["defects"][0], "needs": ["srv/orders.py"]}]}
    assert missed([job(["web/api.ts"], read=["web/api.ts"])], case=one) == {"D1": "selection"}


def test_a_cause_is_withheld_without_needs_or_without_the_runs_record_and_bad_needs_are_refused():
    assert missed([job(["srv/orders.py"], read=["srv/orders.py"])], case=CASE) == {}
    assert score.score(NEEDS, {**run("flow-groups"), "map_use": {"jobs": [{"cut_files": []}]}}, {})["causes"] == {}
    assert missed([job(["srv/orders.py"], read=["srv/orders.py"])], linked=None) == {}
    found = score.score(NEEDS, {**run("flow-groups", "f1"), "map_use": {"jobs": [job(["a.py"], read=[])]}}, {"f1": "D1"})
    assert found["causes"] == {}  # a found defect has no cause
    with pytest.raises(ValueError, match="needs must be a list of files"):
        score.score({**CASE, "defects": [{**CASE["defects"][0], "needs": "srv/orders.py"}]}, run("flow-groups"), {})


def test_the_matrix_counts_the_causes_of_each_missed_defect_over_the_runs():
    held = dict(paths=["srv/orders.py"], cut=["web/api.ts"])
    rows = [score.score(NEEDS, {**run("flow-groups"), "map_use": {"jobs": [job(**held, read=read)], "brief_rate": rate},
                                "linked": []}, {}) for read, rate in ((["srv/orders.py"], 0.5), (["srv/orders.py"], 1.0),
                                                                     (["srv/orders.py", "web/api.ts"], 1.0))]
    table = score.matrix(NEEDS, rows)["flow-groups"]
    assert table["causes"] == {"D1": {"use": 2, "interpretation": 1}} and table["brief_rate"] == 1.0


def test_a_link_and_a_flow_count_as_seen_when_one_worker_read_both_ends_of_each_link():
    jobs = [job(["srv/orders.py", "srv/report.py"], read=["srv/orders.py", "srv/report.py", "docs/api.md"]),
            job(["web/api.ts"], read=["web/api.ts"])]
    record = {**run("flow-groups"), "map_use": {"jobs": jobs},
              # The link to a file outside the jobs' paths is no link of the review.
              "linked": [["srv/orders.py", "srv/report.py"], ["srv/orders.py", "web/api.ts"], ["docs/api.md", "srv/orders.py"]],
              "flows": {"web/api.ts::save": [["srv/orders.py", "web/api.ts"], ["srv/orders.py", "srv/report.py"]],
                        "srv/report.py::total": [["srv/orders.py", "srv/report.py"]],
                        "docs/build.py::main": [["docs/api.md", "docs/build.py"]]}}
    row = score.score(CASE, record, {})
    assert (row["link_read_rate"], row["flow_read_rate"]) == (0.5, 0.5)
    assert score.matrix(CASE, [row])["flow-groups"]["link_read_rate"] == 0.5
    jobs[1]["read"]["w"].append("srv/orders.py")
    assert score.seen(record) == (1.0, 1.0)
    assert score.seen({**record, "linked": []}) == (None, 1.0) and score.seen({**record, "flows": None})[1] is None
    assert score.seen({**record, "linked": None}) == (None, None)
    assert score.seen(run("flow-groups")) == (None, None)  # a run from before the record
