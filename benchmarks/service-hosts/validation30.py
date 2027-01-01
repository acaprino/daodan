"""Independent 30-repository validation cohort for Step 8 static address resolution.

Only the scorer receives expected labels. Product code is frozen before execution.
"""
from __future__ import annotations

from collections import Counter
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from daodan.core import address_sites, edge_view, flows, pipeline, premap, snapshot
from holdout import assemble
from indexed import static_analysis
from repositories import git, same_site


CASES = json.loads(Path(__file__).with_suffix(".json").read_bytes())


def checkout(project: Path, case: dict, monkeypatch) -> None:
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "tests"))
    from real_build_tools import checkout_source

    checkout_source(project, {"repo": "https://github.com/" + case["repo"], "commit": case["commit"]})
    assert git(project, "rev-parse", "HEAD").decode().strip() == case["commit"]
    files = git(project, "ls-files", "-z").count(b"\0")
    assert files == case["files"]
    assert git(project, "rev-parse", "HEAD:" + case["path"]).decode().strip() == case["blob"]
    if "other" in case:
        assert git(project, "rev-parse", "HEAD:" + case["other"]).decode().strip() == case["other_blob"]
    print("TREE", case["number"], case["commit"], files, flush=True)


def analyze(project: Path, manifest: Path, case: dict) -> dict:
    import baseline

    number = case["number"]
    snapshot.read_project(project, manifest)
    events = []
    steps = pipeline.run(manifest, [events.append], stop="find_modules", run_commands="none", allow_all_hosts=True)
    for event in events:
        for answer in event.get("data", {}).get("answers", ()):
            print("KIRI", number, answer["host"], answer["answer"], flush=True)
    baseline.verify_stubs(manifest.parent)
    if "failed" in steps["find_modules"]:
        return {"infra_error": "module_graph_unavailable"}
    model = premap.load_record(manifest)
    digest = model["binding"]["inventory_digest"]
    print("MODULES", number, "starts", len(model.get("starts", ())),
          "profiles", len(model.get("profiles", ())), "gaps", sorted({g["kind"] for g in model.get("gaps", ())}),
          flush=True)

    link_events = []
    link_result = pipeline.run(manifest, [link_events.append], start="link_calls", stop="link_calls",
                               run_commands="none", allow_all_hosts=True)
    for event in link_events:
        for answer in event.get("data", {}).get("answers", ()):
            print("KIRI", number, answer["host"], answer["answer"], flush=True)
    report = link_result["link_calls"]
    view = edge_view.load_edge_view(manifest)
    index_states = {lang: row["state"] for lang, row in report.get("languages", {}).items()}
    index_gaps = sorted({g["kind"] for eng in report.get("engines", {}).values() for g in eng.get("gaps", ())})
    required = list(case.get("required_languages") or ())
    if not required:
        index_status = "syntax_only"
    elif all(index_states.get(lang) == "fresh" for lang in required) and view["profile"]["engine_available"]:
        index_status = "fresh"
    elif all(index_states.get(lang) in ("fresh", "partial") for lang in required) and view["profile"]["engine_available"]:
        index_status = "partial"
    else:
        index_status = "missing"
    print("INDEX", number, index_status, index_states, index_gaps, flush=True)

    entries = pipeline.run(manifest, start="find_entry_points", stop="find_entry_points",
                           run_commands="none", fast_scan=True)
    if "failed" in entries["find_entry_points"]:
        return {"infra_error": "entry_points_unavailable", "index_status": index_status,
                "index_states": index_states, "index_gaps": index_gaps}
    links = assemble(manifest, number)
    baseline.verify_stubs(manifest.parent)
    record = address_sites.for_inventory(manifest, digest)
    if not record:
        return {"infra_error": "address_snapshot_unavailable", "index_status": index_status,
                "index_states": index_states, "index_gaps": index_gaps}
    print("COVER", number, digest, "sites", len(record["sites"]), "rows", len(links.get("addresses", ())),
          "gaps", sorted({g["kind"] for g in record["gaps"]}), flush=True)
    return {
        "record": record,
        "links": links,
        "index_status": index_status,
        "index_states": index_states,
        "index_gaps": index_gaps,
    }


def _direct_edges(links: dict, file: str, line: int) -> list[dict]:
    site = f"{file}:{line}"
    return [
        edge for edge in links.get("edges", ())
        if edge["type"] == "chiama" and edge.get("origin") == "diretto"
        and edge.get("site") == site and edge["from"].startswith(file + "::")
        and not edge_view.uncertainty(edge)
    ]


def _score_callers(case: dict, links: dict, row: dict) -> tuple[int, list[dict], list[str], list[str]]:
    expected_callers = case["label"]["callers"]
    fps, fns, details = [], [], []
    if row["host"] is not None:
        fps.append(f"helper_unconditional_host:{row['host']}")
    if row.get("profiles"):
        fps.append("helper_unconditional_profiles")
    if row.get("configuration"):
        fps.append(f"helper_unconditional_config:{row['configuration']}")
    if row.get("function"):
        helper_trace = flows.trace(links, row["function"], "from")
        for item in helper_trace.get("addresses", ()):
            if same_site(item, row) and item.get("host") is not None:
                fps.append(f"helper_trace_host:{item['host']}")
    attributed = 0
    for spec in expected_callers:
        cfile, cline, want_host, hops = spec["file"], spec["line"], spec["host"], spec.get("hops", 1)
        candidates = _direct_edges(links, cfile, cline)
        if hops == 1:
            direct = [e for e in candidates if e["to"] == row["function"]]
        else:
            via = _direct_edges(links, spec.get("via_file", cfile), spec["via_line"])
            via_targets = {e["from"] for e in via if e["to"] == row["function"]}
            direct = [e for e in candidates if e["to"] in via_targets]
        if len(direct) != 1:
            fns.append(f"missing_caller_edge:{cfile}:{cline}")
            details.append({"file": cfile, "line": cline, "want_host": want_host, "edge": False, "traced": False, "ok": False})
            continue
        edge, = direct
        trace = flows.trace(links, edge["from"], "from")
        reached = [item for item in trace.get("addresses", ()) if same_site(item, row)]
        # A trace contains all calls from the function. Exclude only reviewed siblings
        # whose own edge was traversed. Each sibling is checked at its own position.
        siblings = {other["line"] for other in expected_callers if other["file"] == cfile and other["line"] != cline
                    and any(e["from"] == edge["from"] and e in trace["edges"]
                            for e in _direct_edges(links, cfile, other["line"]))}
        reached = [item for item in reached if not (
            (caller := item.get("caller", {})).get("function") == edge["from"]
            and caller.get("file") == cfile and caller.get("line") in siblings)]
        via_seen = hops == 1 or any(v["from"] == edge["to"] and v["to"] == row["function"]
                                    and v in trace["edges"] for v in via)
        if not reached or edge not in trace.get("edges", ()) or not via_seen:
            fns.append(f"caller_not_traced:{cfile}:{cline}")
            details.append({"file": cfile, "line": cline, "want_host": want_host, "edge": True, "traced": False, "ok": False})
            continue
        caller_fp = False
        for item in reached:
            ihost = item.get("host")
            icaller = item.get("caller", {})
            if want_host is None:
                if ihost is not None:
                    fps.append(f"dynamic_caller_fixed_host:{cfile}:{cline}:{ihost}")
                    caller_fp = True
            elif ihost is not None:
                if (ihost != want_host or icaller.get("function") != edge["from"]
                        or icaller.get("file") != cfile or icaller.get("line") != cline):
                    fps.append(f"wrong_caller_attribution:{cfile}:{cline}:{ihost}:{icaller}")
                    caller_fp = True
        if want_host is None:
            ok = not caller_fp and all(item.get("host") is None for item in reached)
        else:
            ok = not caller_fp and any(
                item.get("host") == want_host
                and item.get("caller", {}).get("file") == cfile
                and item.get("caller", {}).get("line") == cline
                for item in reached
            )
        if ok:
            attributed += 1
        elif not caller_fp:
            fns.append(f"missing_caller_host:{cfile}:{cline}")
        details.append({"file": cfile, "line": cline, "want_host": want_host, "edge": True, "traced": True, "ok": ok})
    return attributed, details, fps, fns


def score_case(case: dict, analysis: dict) -> dict:
    index_status = analysis.get("index_status", "missing")
    index_states = analysis.get("index_states", {})
    index_gaps = analysis.get("index_gaps", [])
    bucket = (
        "unmeasured_infra" if "infra_error" in analysis or index_status == "missing"
        else ("measured_fresh" if index_status in ("fresh", "syntax_only") else "partial_index")
    )
    label = case["label"]
    cat = case["category"]
    result = {
        "number": case["number"],
        "repo": case["repo"],
        "category": cat,
        "language": case["language"],
        "bucket": bucket,
        "index_status": index_status,
        "index_states": index_states,
        "index_gaps": index_gaps,
        "address_identified": False,
        "host_expected": False,
        "host_reconstructed": None,
        "env_expected": "key" in label,
        "env_identified": None,
        "config_expected": "compose" in label,
        "config_linked": None,
        "import_expected": cat == "import",
        "import_resolved": None,
        "callers_expected": len(label.get("callers", ())),
        "callers_attributed": 0,
        "unresolved_expected": False,
        "correctly_unresolved": None,
        "false_positives": [],
        "false_negatives": [],
    }
    if "infra_error" in analysis:
        result["infra_error"] = analysis["infra_error"]
        result["verdict"] = "unmeasured"
        return result

    record, links = analysis["record"], analysis["links"]
    sites = [
        s for s in record["sites"]
        if s["file"] == case["path"] and s["line"] <= case["line"] <= s["end_line"]
        and ("column" not in case or s["column"] == case["column"])
    ]
    if len(sites) != 1 or sites[0]["pattern"] is None:
        result["false_negatives"].append(f"missing_site:{len(sites)}")
        result["verdict"] = "unmeasured" if bucket == "unmeasured_infra" else "incomplete"
        return result
    rows = [r for r in links.get("addresses", ()) if same_site(r, sites[0])]
    if len(rows) != 1:
        result["false_negatives"].append(f"missing_row:{len(rows)}")
        result["verdict"] = "unmeasured" if bucket == "unmeasured_infra" else "incomplete"
        return result
    row, = rows
    result["address_identified"] = True
    fps, fns = result["false_positives"], result["false_negatives"]

    if cat == "caller":
        static_callers = [c for c in label["callers"] if c["host"] is not None]
        dynamic_callers = [c for c in label["callers"] if c["host"] is None]
        result["host_expected"] = bool(static_callers)
        result["unresolved_expected"] = bool(dynamic_callers)
        attributed, details, c_fps, c_fns = _score_callers(case, links, row)
        fps.extend(c_fps)
        fns.extend(c_fns)
        result["callers_attributed"] = attributed
        result["caller_details"] = details
        if static_callers:
            result["host_reconstructed"] = all(d["ok"] for d in details if d["want_host"] is not None)
        if dynamic_callers:
            result["correctly_unresolved"] = all(d["ok"] for d in details if d["want_host"] is None)
    else:
        want_host = label.get("host")
        want_key = ({"key": label["key"], "file": label["key_file"], "line": label["key_line"]}
                    if "key" in label else None)
        want_compose = label.get("compose")
        want_decl = label.get("declaration")

        config = row.get("configuration")
        if want_key is None:
            if config is not None:
                fps.append(f"unexpected_configuration:{config}")
        else:
            if config is not None and config != want_key:
                fps.append(f"wrong_configuration:{config}")
            result["env_identified"] = config == want_key
            if config != want_key:
                fns.append("missing_env_key")

        profiles = row.get("profiles", ())
        if "compose" in label:
            if want_compose is None:
                if profiles:
                    fps.append(f"unexpected_compose_profiles:{profiles}")
                if row["host"] is not None:
                    fps.append(f"unexpected_host_without_compose:{row['host']}")
                result["config_linked"] = not profiles and row["host"] is None
            else:
                result["host_expected"] = True
                if row["host"] is not None:
                    fps.append(f"unconditional_host_on_deployment:{row['host']}")
                bad = [p for p in profiles if p.get("host") != want_host
                       or any(p.get("source", {}).get(k) != v for k, v in want_compose.items())]
                if bad:
                    fps.append(f"wrong_compose_profile:{bad}")
                matched = bool(profiles) and not bad
                result["config_linked"] = matched
                result["host_reconstructed"] = matched
                if not matched:
                    fns.append("missing_compose_profile")
        else:
            if profiles:
                fps.append(f"unexpected_profiles:{profiles}")
            if want_host is not None:
                result["host_expected"] = True
                if row["host"] is not None and row["host"] != want_host:
                    fps.append(f"wrong_host:{row['host']}")
                if label.get("grade") and row["host"] == want_host and row.get("grade") != label["grade"]:
                    fps.append(f"wrong_grade:{row.get('grade')}")
                if label.get("services") and row["host"] == want_host and row.get("services") != label["services"]:
                    fps.append(f"wrong_services:{row.get('services')}")
                result["host_reconstructed"] = row["host"] == want_host and not fps
                if row["host"] != want_host:
                    fns.append("missing_host")
            else:
                if row["host"] is not None:
                    fps.append(f"promoted_host_when_open:{row['host']}")

        if want_decl is not None:
            decls = row.get("declarations", ())
            has_origin = any(d.get("file") == want_decl["file"] and d.get("line") == want_decl["line"] for d in decls)
            wrong_other = [d for d in decls if d.get("file") == want_decl["file"] and d.get("line") != want_decl["line"]]
            if wrong_other and not has_origin:
                fps.append(f"wrong_declaration_line:{wrong_other}")
            if want_host is not None:
                resolved = has_origin and row["host"] == want_host and not fps
            else:
                resolved = has_origin and config == want_key and row["host"] is None and not fps
            result["import_resolved"] = resolved
            if not has_origin:
                fns.append("missing_import_declaration")

        if want_host is None and want_compose is None:
            result["unresolved_expected"] = True
            result["correctly_unresolved"] = (
                row["host"] is None and not profiles and not fps
            )

    if fps:
        result["verdict"] = "wrong"
    elif bucket == "unmeasured_infra":
        result["verdict"] = "unmeasured"
    elif fns:
        result["verdict"] = "incomplete"
    else:
        result["verdict"] = "complete"
    return result


def test_protocol():
    assert [c["number"] for c in CASES] == list(range(1, 31))
    for field in ("repo_id", "owner_id", "blob"):
        assert len({c[field] for c in CASES}) == 30
    assert len({c["repo"].lower() for c in CASES}) == 30
    assert len({c["repo"].split("/")[0].lower() for c in CASES}) == 30
    # Zero overlap with prior frozen benchmarks in benchmarks/service-hosts/.
    prior = set()
    for name in ("cases.json", "holdout.json", "blind30.json", "repositories.json"):
        p = Path(__file__).with_name(name)
        if p.exists():
            for row in json.loads(p.read_bytes()):
                if isinstance(row, dict) and "repo" in row:
                    prior.add(row["repo"].lower())
    assert not ({c["repo"].lower() for c in CASES} & prior)

    # Scorer unit controls:
    # 1. Missing site never earns credit for abstention.
    ctl = {"number": 99, "repo": "a/b", "path": "x.ts", "line": 3, "language": "typescript",
           "required_languages": ["typescript"], "category": "control",
           "label": {"host": None, "grade": "unresolved"}}
    res = score_case(ctl, {"record": {"sites": []}, "links": {"addresses": [], "edges": []},
                           "index_status": "fresh", "index_states": {"typescript": "fresh"}, "index_gaps": []})
    assert res["verdict"] == "incomplete" and not res["address_identified"] and res["correctly_unresolved"] is None

    # 2. Spurious host on control is a false positive.
    site = {"file": "x.ts", "line": 3, "end_line": 3, "column": 4, "pattern": "https://${}"}
    row = {"file": "x.ts", "line": 3, "column": 4, "function": "x.ts::f", "host": "bad.example", "grade": "inferred"}
    res_fp = score_case(ctl, {"record": {"sites": [site]}, "links": {"addresses": [row], "edges": []},
                              "index_status": "fresh", "index_states": {"typescript": "fresh"}, "index_gaps": []})
    assert res_fp["verdict"] == "wrong" and res_fp["false_positives"]

    # 3. Clean abstention with site+row present passes.
    row_ok = {**row, "host": None, "grade": "unresolved"}
    res_ok = score_case(ctl, {"record": {"sites": [site]}, "links": {"addresses": [row_ok], "edges": []},
                              "index_status": "fresh", "index_states": {"typescript": "fresh"}, "index_gaps": []})
    assert res_ok["verdict"] == "complete" and res_ok["correctly_unresolved"] is True

    # 4. Partial index stays in partial_index bucket and never masquerades as fresh.
    res_partial = score_case(ctl, {"record": {"sites": [site]}, "links": {"addresses": [row_ok], "edges": []},
                                   "index_status": "partial", "index_states": {"typescript": "partial"},
                                   "index_gaps": ["restore_failed"]})
    assert res_partial["bucket"] == "partial_index"

    # 5. Missing required index stays unmeasured_infra even if syntax site exists.
    res_miss = score_case(ctl, {"record": {"sites": [site]}, "links": {"addresses": [row_ok], "edges": []},
                                "index_status": "missing", "index_states": {}, "index_gaps": []})
    assert res_miss["bucket"] == "unmeasured_infra" and res_miss["verdict"] == "unmeasured"

    # 6. 2-hop caller scoring verifies both hop edges and caller attribution.
    caller_case = {
        "number": 98, "repo": "a/c", "path": "w.py", "line": 10, "language": "python",
        "required_languages": ["python"], "category": "caller",
        "label": {"host": None, "callers": [{"file": "w.py", "line": 30, "host": "en.wikipedia.org", "hops": 2, "via_line": 20}]},
    }
    csite = {"file": "w.py", "line": 10, "end_line": 10, "column": 4, "pattern": "https://${}.wikipedia.org"}
    crow = {
        "file": "w.py", "line": 10, "column": 4, "function": "w.py::run", "host": None, "grade": "unresolved",
        "arguments": [{
            "host": "en.wikipedia.org", "grade": "inferred",
            "caller": {"function": "w.py::outer", "file": "w.py", "line": 30, "column": 4},
            "chain": [
                {"from": "w.py::outer", "to": "w.py::mid", "file": "w.py", "line": 30},
                {"from": "w.py::mid", "to": "w.py::run", "file": "w.py", "line": 20},
            ],
        }],
    }
    cedges = [
        {"type": "chiama", "origin": "diretto", "from": "w.py::outer", "to": "w.py::mid", "site": "w.py:30"},
        {"type": "chiama", "origin": "diretto", "from": "w.py::mid", "to": "w.py::run", "site": "w.py:20"},
    ]
    res_c = score_case(caller_case, {"record": {"sites": [csite]}, "links": {"addresses": [crow], "edges": cedges, "gaps": []},
                                     "index_status": "fresh", "index_states": {"python": "fresh"}, "index_gaps": []})
    assert res_c["verdict"] == "complete" and res_c["callers_attributed"] == 1 and res_c["host_reconstructed"] is True

    # Two distinct calls by the same function must not be scored against one another.
    cedges.append({**cedges[0], "site": "w.py:31"})
    first = crow["arguments"][0]
    second = {**first, "host": "fr.wikipedia.org", "caller": {**first["caller"], "line": 31},
              "chain": [{**first["chain"][0], "line": 31}, first["chain"][1]]}
    crow["arguments"].append(second)
    callers = caller_case["label"]["callers"]
    callers.append({**callers[0], "line": 31, "host": second["host"]})
    links = {"addresses": [crow], "edges": cedges, "gaps": []}
    assert _score_callers(caller_case, links, crow)[2:] == ([], [])
    second["host"] = first["host"]
    assert _score_callers(caller_case, links, crow)[2]
    crow["arguments"].pop()
    assert _score_callers(caller_case, links, crow)[3]


@pytest.mark.parametrize("number", range(1, len(CASES) + 1))
def test_validation(monkeypatch, number):
    if os.environ.get("DAODAN_ADDRESS_INDEX_SMOKE") != "1":
        pytest.fail("use the Windows Kiri workflow", pytrace=False)
    case = CASES[number - 1]
    assert case["number"] == number
    with TemporaryDirectory(prefix=f"val30-{number}-") as work, static_analysis(monkeypatch):
        project = Path(work) / "input"
        checkout(project, case, monkeypatch)
        analysis = analyze(project, Path(work) / "out/manifest.sqlite", case)
        if git(project, "status", "--porcelain", "--untracked-files=all"):
            pytest.fail("checkout changed during analysis", pytrace=False)
        result = score_case(case, analysis)
        print("VAL30", number, json.dumps(result, sort_keys=True), flush=True)
        if result["false_positives"]:
            pytest.fail(f"false positive attribution: {result['false_positives']}", pytrace=False)
