"""Step 8 on pinned single files. Labels are consulted only after graph assembly."""
import json
import os
from pathlib import Path

import pytest

from indexed import index_snapshot, static_analysis
from sites import caller_scores, site_snapshot, traced_callers
from daodan.core import edge_view, flows, pipeline, protocol_stores


PROJECTS = json.loads(Path(__file__).with_name("holdout.json").read_bytes())


def assemble(manifest, number):
    result = pipeline.run(manifest, start="assemble_graph", stop="assemble_graph",
                          run_commands="none", fast_scan=True)["assemble_graph"]
    assembly = result["assembly"]
    print("ASSEMBLY", number, assembly["state"], sorted({gap["kind"] for gap in assembly["gaps"]}))
    # Do not silently recompute links if the step failed to publish them.
    cached = flows.read_cached_links(manifest, [])
    if assembly["state"] == "failed" or not cached:
        pytest.fail("no usable Step 8 graph", pytrace=False)
    return cached[1]


def site_grade(path, label, row):
    host = row.get("host")
    if host != label["host"]:
        return "wrong" if host else "missing"
    if "setting" in label:
        setting = row.get("configuration")
        if not setting:
            return "missing-key"
        expected = {"key": label["setting"], "file": path, "line": label["line"]}
        return "key" if setting == expected else "wrong"
    if host is None:
        return "abstained"
    if "declaration" in label:
        proof = {"file": path, "line": label["declaration"]}
        if not row.get("declarations"):
            return "missing-proof"
        return "constant" if row["grade"] == "inferred" and row["declarations"] == [proof] else "wrong"
    return "literal" if row["grade"] == "mentioned" else "wrong"


def score_calls(path, labels, found):
    exact, absent, wrong, extra = caller_scores({"path": path, "caller_lines": labels}, found)
    missing = [line for line in absent if labels[str(line)] is not None]
    return exact, missing, len(absent) - len(missing), wrong, extra


def report_key_evidence(manifest, path, line):
    """Distinguish a missing index from a reader gap without printing project names or values."""
    view = edge_view.load_edge_view(manifest)
    def grade(symbol):
        key = protocol_stores._symbol_key(symbol)
        if not key or key[:2] != ("npm", "@types/node"):
            return "other"
        public = {"process", "env", "global", "NodeJS", "Process", "ProcessEnv", "process.d.ts", "globals.d.ts"}
        return [(name if name in public else "?", kind) for name, kind in key[2]]
    for edge in view["occurrences"]:
        if edge["file"] == path and edge["l0"] == line:
            print("KEY occurrence", line, edge["c0"], grade(edge["symbol"]))
    for read in view["reads"]:
        if read["file"] == path and read["span"][0] == line:
            print("KEY read", line, read["span"][1], len(read["parts"]),
                  [grade(s) for s in read.get("external_symbols", ())])


def test_scoring():
    labels = {"3": "checkout.example", "8": None}
    right = ("shop.py", 3, "checkout.example")
    assert score_calls("shop.py", labels, []) == (0, [3], 1, [], 0)
    assert score_calls("shop.py", labels, [right]) == (1, [], 1, [], 0)
    assert score_calls("shop.py", labels, [right, ("shop.py", 8, right[2])]) == (1, [], 0, [8], 0)
    env = {"line": 7, "setting": "STORE_URL", "host": None}
    assert site_grade("shop.py", env, {"host": right[2]}) == "wrong"
    assert site_grade("shop.py", env, {"host": None}) == "missing-key"
    wrong_file = {"file": "other.py", "line": 7, "key": "STORE_URL"}
    assert site_grade("shop.py", env, {"host": None, "configuration": wrong_file}) == "wrong"
    label = {"host": right[2], "declaration": 5}
    row = {"host": right[2], "grade": "inferred", "declarations": [{"file": "shop.py", "line": 5}]}
    assert site_grade("shop.py", label, row) == "constant"
    assert site_grade("other.py", label, row) == "wrong"


@pytest.mark.parametrize("number", range(1, len(PROJECTS) + 1))
def test_holdout(tmp_path, monkeypatch, number):
    if os.environ.get("DAODAN_ADDRESS_INDEX_SMOKE") != "1":
        pytest.fail("run this benchmark on the Windows container runner", pytrace=False)
    case = PROJECTS[number - 1]
    with static_analysis(monkeypatch):
        manifest, record = site_snapshot(tmp_path, number, case)
        index_snapshot(manifest, number)
        links = assemble(manifest, number)
        errors = []
        for label in case["sites"]:
            line, path = label["line"], case["path"]
            sites = [s for s in record["sites"] if s["file"] == path and s["line"] <= line <= s["end_line"]]
            if len(sites) != 1 or sites[0]["pattern"] is None:
                print("HOLDOUT", number, line, "unmeasured candidate", len(sites))
                errors.append(line)
                continue
            rows = [r for r in links.get("addresses", ())
                    if all(r[k] == sites[0][k] for k in ("file", "line", "column"))]
            if len(rows) != 1:
                print("HOLDOUT", number, line, "unmeasured graph rows", len(rows))
                errors.append(line)
                continue
            row, = rows
            grade = site_grade(path, label, row)
            if grade == "missing-key":
                report_key_evidence(manifest, path, line)
            callers, found = traced_callers(links, row)
            exact, missing, abstained, wrong, extra = score_calls(path, label.get("caller_lines", {}), found)
            print("HOLDOUT", number, line, grade, "callers", len(callers), "exact", exact,
                  "missing", missing, "abstained", abstained, "wrong", wrong, "extra", extra, flush=True)
            if grade == "wrong" or wrong or extra:
                errors.append(line)
        assert not errors
