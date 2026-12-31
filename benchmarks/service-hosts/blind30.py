"""A separate frozen cohort. Only the scorer receives the expected answers."""
import json
import os
from collections import Counter
from pathlib import Path

import pytest

import holdout
from indexed import index_snapshot, static_analysis
from sites import site_snapshot, traced_callers


PROJECTS = json.loads(Path(__file__).with_suffix(".json").read_bytes())


def grade_site(path, label, row):
    if "setting" not in label and row.get("configuration"):
        return "wrong"
    # The variable read may precede the URL. Compare its own location.
    return holdout.site_grade(path, {**label, "line": label.get("read", label["line"])}, row)


def test_protocol():
    assert [p["number"] for p in PROJECTS] == list(range(1, 31))
    for key in ("repo_id", "owner_id", "blob"):
        assert len({p[key] for p in PROJECTS}) == 30
    counts = Counter((p["language"], p["category"]) for p in PROJECTS)
    assert counts == {(language, category): 2 for language in ("Python", "TypeScript", "JavaScript")
                      for category in ("literal", "constant", "environment", "caller", "open")}
    assert not {p["repo"].lower() for p in PROJECTS} & {p["repo"].lower() for p in holdout.PROJECTS}
    label = {"line": 8, "read": 2, "host": None, "setting": "SHOP_HOST"}
    row = {"host": None, "configuration": {"key": "SHOP_HOST", "line": 2, "file": "app.js"}}
    assert grade_site("app.js", label, row) == "key"
    assert grade_site("app.js", {**label, "read": 8}, row) == "wrong"
    assert grade_site("app.js", label, {"host": None}) == "missing-key"
    assert grade_site("app.js", label, {**row, "host": "shop.example"}) == "wrong"


def measure(number, case, record, links):
    path, label = case["path"], case["label"]
    line = label["line"]
    sites = [s for s in record["sites"] if s["file"] == path and s["line"] <= line <= s["end_line"]]
    if len(sites) != 1 or sites[0]["pattern"] is None:
        print("BLIND30", number, "missing-site", len(sites), flush=True)
        return
    rows = [r for r in links.get("addresses", ())
            if all(r[k] == sites[0][k] for k in ("file", "line", "column"))]
    if len(rows) != 1:
        print("BLIND30", number, "missing-row", len(rows), flush=True)
        return
    row, = rows
    grade = grade_site(path, label, row)
    callers, found = traced_callers(links, row)
    expected = label.get("caller_lines", {})
    exact, missing, abstained, wrong, extra = holdout.score_calls(path, expected, found)
    unsafe = bool(grade == "wrong" or wrong or extra)
    complete = not unsafe and not missing and grade in {"literal", "constant", "key", "abstained"}
    print("BLIND30", number, "wrong" if unsafe else "complete" if complete else "incomplete",
          "grade", grade, "host_match", row["host"] == label["host"], "callers", len(callers),
          "exact", exact, "missing", missing, "abstained", abstained, "wrong", wrong, "extra", extra,
          flush=True)
    if unsafe:
        pytest.fail("unsafe address attribution", pytrace=False)


@pytest.mark.parametrize("number", range(1, 31))
def test_blind30(tmp_path, monkeypatch, number):
    if os.environ.get("DAODAN_ADDRESS_INDEX_SMOKE") != "1":
        pytest.fail("run on the Windows container runner", pytrace=False)
    case = PROJECTS[number - 1]
    source = {key: case[key] for key in ("repo", "commit", "path", "blob")}
    with static_analysis(monkeypatch):
        manifest, record = site_snapshot(tmp_path, number, source)
        index_snapshot(manifest, number)
        from daodan.core import edge_view, secret_mask
        view = edge_view.load_edge_view(manifest)
        for item in view["occurrences"]:
            if item["l0"] == case["label"]["line"]:
                symbol = item["symbol"]
                print("ENV occurrence", item["c0"], symbol if "python-stdlib " in symbol else "other")
        for item in view["reads"]:
            if item.get("span") and item["span"][0] == case["label"]["line"]:
                print("ENV read", item["span"], bool(item.get("target_id")), bool(item.get("binding_id")),
                      bool(edge_view.uncertainty(item)), [s for s in item.get("external_symbols") or () if "python-stdlib " in s])
        key = case["label"]["setting"]
        print("ENV sensitive", secret_mask.named_credential(key, "x"), secret_mask.mask_prompt(key) != key)
        links = holdout.assemble(manifest, number)
        measure(number, case, record, links)
