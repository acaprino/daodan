"""A fresh whole-tree check with the same Step 6, Step 8 and trace requirements as validation30."""
from collections import Counter
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from indexed import static_analysis
from repositories import git
from validation30 import analyze, checkout, score_case


CASES = json.loads(Path(__file__).with_suffix(".json").read_bytes())


def test_protocol():
    assert [case["number"] for case in CASES] == list(range(1, 31))
    assert Counter(case["category"] for case in CASES) == {
        "deployment": 8, "import": 6, "caller": 6, "dynamic": 5, "control": 5,
    }
    for field in ("repo_id", "owner_id", "blob"):
        assert len({case[field] for case in CASES}) == 30
    owners = {case["repo"].split("/")[0].lower() for case in CASES}
    assert len(owners) == 30
    for name in ("cases", "holdout", "blind30", "repositories", "validation30"):
        prior = json.loads(Path(__file__).with_name(name + ".json").read_bytes())
        for row in prior:
            if isinstance(row, dict) and "repo" in row:
                owner = row["repo"].removeprefix("https://github.com/").split("/")[0]
                assert owner.lower() not in owners
                assert row.get("owner_id") not in {case["owner_id"] for case in CASES}
                assert row.get("repo_id") not in {case["repo_id"] for case in CASES}
                assert row.get("blob") not in {case["blob"] for case in CASES}
    for case in CASES:
        assert case["files"] > 0 and case["line"] > 0 and case["why"]
        assert case["required_languages"] == [case["language"]]
        assert all(len(case[field]) == 40 for field in ("commit", "blob"))
        label = case["label"]
        if case["category"] == "deployment":
            assert label["host"] and label["key"] and label["compose"]["file"] == case["other"]
        if case["category"] == "import":
            assert label["declaration"]["file"] == case["other"]
        if case["category"] == "caller":
            assert label["host"] is None and label["callers"]
        if case["category"] == "control":
            assert label == {"host": None, "grade": "unresolved"}


@pytest.mark.parametrize("number", range(1, len(CASES) + 1))
def test_evidence(monkeypatch, number):
    if os.environ.get("DAODAN_ADDRESS_INDEX_SMOKE") != "1":
        pytest.fail("use the Windows Kiri workflow", pytrace=False)
    case = CASES[number - 1]
    assert case["number"] == number
    with TemporaryDirectory(prefix=f"ev-{number}-") as work, static_analysis(monkeypatch):
        project = Path(work) / "input"
        checkout(project, case, monkeypatch)
        analysis = analyze(project, Path(work) / "out/manifest.sqlite", {
            "number": number, "required_languages": case["required_languages"],
        })
        if git(project, "status", "--porcelain", "--untracked-files=all"):
            pytest.fail("checkout changed during analysis", pytrace=False)
        result = score_case(case, analysis)
        # An unexpected host, configuration or declaration must never reach the log.
        for field in ("false_positives", "false_negatives"):
            result[field] = [reason.partition(":")[0] for reason in result[field]]
        print("EVIDENCE", number, json.dumps(result, sort_keys=True), flush=True)
        if result["false_positives"]:
            pytest.fail("wrong attribution", pytrace=False)
        if result["bucket"] == "unmeasured_infra":
            pytest.skip("required evidence unavailable")
