"""Step 8 on pinned whole trees. Only the scorer receives a label."""
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import pytest

from daodan.core import address_sites, edge_view, flows, pipeline, premap, snapshot
from holdout import assemble
from indexed import index_snapshot, static_analysis


CASES = json.loads(Path(__file__).with_suffix(".json").read_bytes())


def git(project, *words):
    return subprocess.check_output(["git", *words], cwd=project, timeout=60, stderr=subprocess.PIPE)


def checkout(project, case, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "tests"))
    from real_build_tools import checkout_source

    checkout_source(project, {"repo": "https://github.com/" + case["repo"], "commit": case["commit"]})
    assert git(project, "rev-parse", "HEAD").decode().strip() == case["commit"]
    files = git(project, "ls-files", "-z").count(b"\0")
    assert files == case["files"]
    for path, blob in (("path", "blob"), ("other", "other_blob")):
        assert git(project, "rev-parse", "HEAD:" + case[path]).decode().strip() == case[blob]
    print("TREE", case["number"], case["commit"], files, flush=True)


def analyze(project, manifest, number, languages, mode):
    import baseline

    snapshot.read_project(project, manifest)
    events = []
    steps = pipeline.run(manifest, [events.append], stop="find_modules", run_commands="none", allow_all_hosts=True)
    for event in events:
        for answer in event.get("data", {}).get("answers", ()):
            print("KIRI", number, answer["host"], answer["answer"], flush=True)
    baseline.verify_stubs(manifest.parent)
    model = premap.load_record(manifest)
    digest = model["binding"]["inventory_digest"]
    print("MODULES", number, "failed", "failed" in steps["find_modules"], "starts", len(model.get("starts", ())),
          "profiles", len(model.get("profiles", ())), "gaps", sorted({g["kind"] for g in model.get("gaps", ())}),
          flush=True)
    if "failed" in steps["find_modules"]:
        pytest.fail("module graph unavailable", pytrace=False)
    if mode == "NO_INDEX":
        print("INDEX", number, "omitted for the unindexed control", flush=True)
    else:
        index_snapshot(manifest, number, required=languages, diagnostic=mode == "DIAGNOSTIC")
    entries = pipeline.run(manifest, start="find_entry_points", stop="find_entry_points",
                           run_commands="none", fast_scan=True)
    if "failed" in entries["find_entry_points"]:
        pytest.fail("entry points unavailable", pytrace=False)
    links = assemble(manifest, number)
    baseline.verify_stubs(manifest.parent)
    record = address_sites.for_inventory(manifest, digest)
    if not record:
        pytest.fail("address snapshot unavailable", pytrace=False)
    print("COVER", number, digest, "sites", len(record["sites"]), "rows", len(links.get("addresses", ())),
          "gaps", sorted({g["kind"] for g in record["gaps"]}), flush=True)
    return record, links


def same_site(row, site):
    return all(row[k] == site[k] for k in ("file", "line", "column"))


def check_calls(links, row, file, expected):
    matched, traced, correct = 0, 0, 0
    wrong = bool(row["host"] or row.get("profiles") or row.get("configuration"))
    host = expected["host"]
    for line in expected["calls"]:
        direct = [edge for edge in links["edges"] if edge["type"] == "chiama" and edge.get("origin") == "diretto"
                  and edge.get("site") == f"{file}:{line}" and edge["to"] == row["function"]
                  and edge["from"].startswith(file + "::") and not edge_view.uncertainty(edge)]
        if len(direct) != 1:
            continue
        edge, = direct
        matched += 1
        trace = flows.trace(links, edge["from"], "from")
        reached = [item for item in trace.get("addresses", ()) if same_site(item, row)]
        if not reached or edge not in trace["edges"]:
            continue
        traced += 1
        for item in reached:
            caller = item.get("caller", {})
            if item["host"] and (item["host"] != host or caller.get("function") != edge["from"]
                                 or caller.get("file") != file or caller.get("line") not in expected["calls"]):
                wrong = True
        if host is None or any(item["host"] == host and item.get("caller", {}).get("line") == line
                               for item in reached):
            correct += 1
    wanted = len(expected["calls"])
    details = {"direct": matched, "traced": traced, "correct": correct, "wanted": wanted}
    return details, correct == wanted, wrong


def check_configuration(case, row):
    expected = case["label"]
    deployment = case["category"] == "deployment"
    proof = {"file": case["other"], "line": expected["line"]}
    key = None
    if "key" in expected:
        key = {"key": expected["key"], **({"file": case["path"], "line": case["line"]} if deployment else proof)}
    config = row.get("configuration")
    wrong = bool(config and config != key)
    if deployment:
        source = {**proof, "unit": expected["unit"]}
        profiles = row.get("profiles", ())
        wrong |= bool(row["host"]) or any(p["host"] != expected["host"] or
                                         any(p["source"].get(k) != v for k, v in source.items()) for p in profiles)
        return {"read": config == key, "profiles": len(profiles)}, config == key and bool(profiles), wrong
    declared = row.get("declarations", ())
    origin = any(all(d.get(k) == v for k, v in proof.items()) for d in declared)
    wrong |= bool(row.get("profiles")) or bool(row["host"] and row["host"] != expected["host"])
    wrong |= bool(declared and not origin)
    exact = config == key and row["host"] == expected["host"] and origin
    details = {"read": config == key if key else None, "declaration": origin, "host": row["host"] == expected["host"]}
    return details, exact, wrong


def measure(case, record, links, *, tag):
    number = case["number"]
    sites = [s for s in record["sites"] if s["file"] == case["path"] and s["line"] <= case["line"] <= s["end_line"]
             and ("column" not in case or s["column"] == case["column"])]
    if len(sites) != 1 or sites[0]["pattern"] is None:
        print(tag, number, "missing-site", len(sites), flush=True)
        return
    rows = [r for r in links.get("addresses", ()) if same_site(r, sites[0])]
    if len(rows) != 1:
        print(tag, number, "missing-row", len(rows), flush=True)
        return
    row, = rows
    if case["category"] == "caller":
        details, complete, wrong = check_calls(links, row, case["other"], case["label"])
    else:
        details, complete, wrong = check_configuration(case, row)
    print(tag, number, "wrong" if wrong else "complete" if complete else "incomplete", details, flush=True)
    if wrong:
        pytest.fail("incorrect attribution", pytrace=False)


def test_scoring():
    for field in ("owner_id", "repo_id", "blob"):
        assert len({case[field] for case in CASES}) == len(CASES) == 9
    assert all(c["path"] != c["other"] for c in CASES)
    assert [c["category"] for c in CASES] == ["deployment"] * 3 + ["import"] * 3 + ["caller"] * 3
    # A default matching Compose earns nothing without the exact service and assignment.
    case = {"category": "deployment", "path": "api.py", "line": 7, "other": "compose.yaml",
            "label": {"key": "SHOP_HOST", "line": 2, "unit": "shop", "host": "shop.example"}}
    row = {"host": None, "configuration": {"key": "SHOP_HOST", "file": "api.py", "line": 7}}
    assert check_configuration(case, row)[1:] == (False, False)
    project = {"file": "compose.yaml", "line": 2, "unit": "shop"}
    row["profiles"] = [{"host": "shop.example", "source": project}]
    assert check_configuration(case, row)[1:] == (True, False)
    project["unit"] = "elsewhere"
    assert check_configuration(case, row)[2]
    # Absence of an edge cannot establish a correctly unresolved host.
    site = {"file": "helper.py", "line": 3, "column": 4, "function": "helper.py::url", "host": None}
    links = {"edges": [], "addresses": [site], "gaps": []}
    wanted = {"calls": [8], "host": None}
    assert check_calls(links, site, "api.py", wanted)[1:] == (False, False)
    links["edges"].append({"type": "chiama", "origin": "diretto", "from": "api.py::run",
                           "to": site["function"], "site": "api.py:8"})
    assert check_calls(links, site, "api.py", wanted)[1:] == (True, False)
    site["host"] = "guessed.example"
    assert check_calls(links, site, "api.py", wanted)[2]


@pytest.mark.parametrize("number", range(1, len(CASES) + 1))
def test_repository(monkeypatch, number):
    run_repository(monkeypatch, number, mode="WHOLE")


@pytest.mark.parametrize("number", range(1, len(CASES) + 1))
def test_partial_index(monkeypatch, number, request):
    """Separate evidence only. Never count this as a fresh-index measurement."""
    if not any(item.endswith(f"::test_partial_index[{number}]") for item in request.config.args):
        pytest.skip("select the single repository whose index was partial")
    run_repository(monkeypatch, number, mode="DIAGNOSTIC")


@pytest.mark.parametrize("number", range(1, len(CASES) + 1))
def test_without_index(monkeypatch, number, request):
    """Inspect the Step 8 fallback when there was no usable index at all."""
    if not any(item.endswith(f"::test_without_index[{number}]") for item in request.config.args):
        pytest.skip("select the single repository whose index was unavailable")
    run_repository(monkeypatch, number, mode="NO_INDEX")


def run_repository(monkeypatch, number, *, mode):
    if os.environ.get("DAODAN_ADDRESS_INDEX_SMOKE") != "1":
        pytest.fail("use the Windows Kiri workflow", pytrace=False)
    case = CASES[number - 1]
    assert case["number"] == number
    languages = {case["language"]}
    if case["other"].endswith(".ts"):
        languages.add("typescript")
    # Keep third-party trees and analysis output outside the workflow's artifact directory.
    with TemporaryDirectory(prefix="whole-") as work, static_analysis(monkeypatch):
        project = Path(work) / "input"
        checkout(project, case, monkeypatch)
        record, links = analyze(project, Path(work) / "out/manifest.sqlite", number, languages, mode)
        if git(project, "status", "--porcelain", "--untracked-files=all"):
            pytest.fail("checkout changed during analysis", pytrace=False)
        measure(case, record, links, tag=mode)
