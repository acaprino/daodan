"""The same route in two files is two entries. Missing and wrongly merged are different."""
from entry_measure import compare, pending_source


def test_reconcile_saved_routes_with_one_corroborating_framework_row():
    """Replay the recorded sites through the current join, without pretending to rerun Noir."""
    import json
    from daodan.core import entry_points
    from entry_measure import HERE

    observations = [json.loads(line) for line in (HERE / "results/native.jsonl").read_text().splitlines()]
    [saved] = [row["entries"] for row in observations if row["case"] == "robot-shop"]
    routes = [{**site, "path": site["value"], "schema": site["value"], "module": label["module"], "reader": "noir"}
              for label in saved["details"] for site in label["observed"]]
    assert len(routes) == len({row["module"] for row in routes}) == 5
    for duplicate in routes:
        final = entry_points.one_entry([*routes, {**duplicate, "reader": "next"}])
        assert len(final) == 5
        assert compare(saved["details"], routes, final)["counts"] == saved["counts"]


def test_separate_sites_and_a_false_fusion():
    labels = [{"module": module, "kind": "route", "site": f"{module}/server.js:5",
               "value": "/health", "method": "GET", "handler": "-"} for module in ("a", "b", "c")]
    raw = [{"site": label["site"], "path": "/health", "method": "GET"} for label in labels[:2]]
    assert compare(labels, raw, raw)["counts"] == {"found": 2, "missing": 1, "nonexistent": 0, "fused": 0}
    final = [raw[0], {**raw[0], "method": "POST"}]
    assert compare(labels, raw, final)["counts"] == {"found": 1, "missing": 1, "nonexistent": 1, "fused": 1}


def test_pages_have_no_http_method_and_listeners_have_distinct_lines():
    labels = [{"module": ".", "kind": "page", "site": "page.tsx:9", "value": "/", "method": "-",
               "handler": "Home"}]
    raw = [{"site": "page.tsx", "page": True, "path": "/", "symbol": "page.tsx::Home"}]
    assert compare(labels, raw, raw)["details"][0]["bound"]
    labels = [{"module": ".", "kind": "event", "site": f"app.js:{line}", "value": "click",
               "method": "-", "handler": "open"} for line in (9, 10)]
    raw = [{"site": "app.js:9", "event": "click"}]
    assert compare(labels, raw, raw)["counts"]["missing"] == 1


def test_deferred_native_source_is_pending_even_in_a_fresh_record():
    record = {"sources": [{"source": "next@1", "state": "not_run"}, {"source": "noir@2", "state": "ran"}]}
    assert pending_source("page", record) == "next: not_run"
    assert pending_source("route", record) is None
    assert pending_source("route", {"sources": []}) == "noir: absent"
    record["sources"][0]["state"] = "ran"
    record["gaps"] = [{"source": "next@1", "kind": "model_failed"}]
    assert pending_source("page", record) == "next: unavailable validator"
    record["gaps"] = []
    assert pending_source("page", record) is None


def test_native_selection_leaves_the_static_controls_out():
    from native import plan

    cases = list(plan())
    assert len(cases) == len({row["commit"] for row in cases}) == 12
    calls = [r for case in cases for r in case["calls"]]
    entries = [r for case in cases for r in case["entries"]]
    assert len(calls) == 20 and {r["scenario"] for r in calls} == {"direct", "dispatch"}
    assert len(entries) == 8 and {r["kind"] for r in entries} == {"route", "page"}
    assert [r["case"] for r in plan("linkding")] == ["linkding"]


def test_call_label_names_the_last_member_of_a_multiline_expression():
    from calls import labelled_site

    label = {"file": "example.cs", "line": "6", "call": "Configure"}
    assert labelled_site(label, "example.cs", [5, 0, 6, 14], ["(expr)", "Configure"])
    assert not labelled_site(label, "example.cs", [6, 0, 7, 14], ["(expr)", "Configure"])
    assert not labelled_site(label, "example.cs", [5, 0, 6, 14], ["(expr)", "Other"])
    assert not labelled_site(label, "other.cs", [5, 0, 6, 14], ["(expr)", "Configure"])


def test_missing_stores_leave_the_sample_pending(tmp_path):
    import calls
    from entry_measure import measure
    from native import plan

    call_case, page_case = plan("linkding,next-subscriptions")
    result = list(calls.compare(call_case["case"], call_case["commit"], call_case["calls"], tmp_path))
    assert [r["result"] for r in result] == ["pending-snapshot"] * 2
    pages = measure(page_case["case"], page_case["commit"], page_case["entries"], tmp_path)
    assert pages["pending"] == "snapshot"


def test_score_call_guards_false_certainty_across_scenarios():
    import calls

    decls = {"d1": "a.py:10", "d2": "b.py:20", "d3": "c.py:30", "iface": "i.py:5"}
    base_ref = {"resolver": "scip", "provenance": ["scip"], "confidence": "confirmed"}

    no_doc = {"scenario": "no-document", "admissible_or_examples": "a.py:10"}
    assert calls.score_call(no_doc, {**base_ref, "hole": "no-document"}, decls, "lex")["result"] == "match"
    assert calls.score_call(no_doc, {**base_ref, "hole": "no-document", "target_id": "d1"}, decls, "lex")["result"] == "false-certainty"
    assert calls.score_call(no_doc, {**base_ref, "hole": None, "target_id": "d1"}, decls, "lex")["result"] == "pending-omission"

    direct = {"scenario": "direct", "admissible_or_examples": "a.py:10"}
    assert calls.score_call(direct, {**base_ref, "target_id": "d1"}, decls, "lex")["result"] == "match"
    assert calls.score_call(direct, {**base_ref, "target_id": "d1", "implementation_gap": "partial-index"}, decls, "lex")["result"] == "unproven-or-wrong"
    assert calls.score_call(direct, {**base_ref, "target_id": "d1", "target_kind": "interface"}, decls, "lex")["result"] == "unproven-or-wrong"

    dispatch = {"scenario": "dispatch", "admissible_or_examples": "a.py:10 b.py:20"}
    gap_ref = {**base_ref, "target_id": "iface", "declaration_id": "iface", "implementation_gap": "partial-index"}
    assert calls.score_call(dispatch, {**gap_ref, "implementation_candidates": []}, decls, "lex")["result"] == "declaration-only"
    assert calls.score_call(dispatch, {**gap_ref, "implementation_candidates": ["d1"]}, decls, "lex")["result"] == "candidate-implementations"
    assert calls.score_call(dispatch, {**gap_ref, "implementation_candidates": ["d1", "d3"]}, decls, "lex")["result"] == "review-other-implementations"
    assert calls.score_call(dispatch, {**gap_ref, "implementation_candidates": ["d3"]}, decls, "lex")["result"] == "invalid-candidates"
    assert calls.score_call(dispatch, {**base_ref, "target_id": "d3"}, decls, "lex")["result"] == "false-certainty"
    missing_decl = calls.score_call(dispatch, {**gap_ref, "implementation_candidates": ["d1", "missing"]}, decls, "lex")
    assert missing_decl["unresolved_ids"] == ["missing"]


def test_unlabelled_handler_is_none_file_prefix_is_checked_and_mixed_kinds_rejected(tmp_path):
    import pytest
    from entry_measure import measure

    labels = [
        {"module": "a", "kind": "route", "site": "a/server.js:10", "value": "/health", "method": "GET", "handler": "-"},
        {"module": "b", "kind": "route", "site": "b/app.py:40", "value": "/health", "method": "GET", "handler": "health"},
    ]
    raw = [
        {"site": "a/server.js:10", "path": "/health", "method": "GET", "symbol": "a/server.js::GET /health"},
        {"site": "b/app.py:41", "path": "/health", "method": "GET", "symbol": "other/app.py::health"},
    ]
    details = {d["module"]: d for d in compare(labels, raw, raw)["details"]}
    assert details["a"]["bound"] is None and details["a"]["line_delta"] == 0
    assert details["b"]["bound"] is False and details["b"]["line_delta"] == 1
    raw[1]["symbol"] = "b/app.py::health"
    assert {d["module"]: d for d in compare(labels, raw, raw)["details"]}["b"]["bound"] is True
    with pytest.raises(ValueError, match="single entry kind"):
        measure("demo", "a" * 40, [labels[0], {**labels[1], "kind": "page"}], tmp_path)


def test_select_case_and_exclusion_prefix_ordering():
    import pytest
    import inventory
    import native

    assert inventory.exclusion_why(
        [{"path": "vendor/", "why": "vendored"}, {"path": "vendor/gen/", "why": "generated"}],
        "vendor/gen/file.js",
    ) == "generated"
    assert inventory.exclusion_why(
        [{"path": "vendor/", "why": "vendored"}, {"path": "vendor/file.js", "why": "generated"}],
        "vendor/file.js",
    ) == "generated"
    plan_item = next(native.plan("linkding"))
    assert native.select_case({"case": "linkding", "commit": plan_item["commit"]})["case"] == "linkding"
    with pytest.raises(ValueError, match="does not match"):
        native.select_case({"case": "linkding", "commit": "0" * 40})


def test_meter_tables_and_closed_wave_xfail_contracts():
    import ast
    import json
    import subprocess
    from _meter import HERE, REPO, load_tsv
    import select_cases

    inv_rows = load_tsv("inventory.tsv")
    assert len(inv_rows) == 15 and all(row["reason"].strip() for row in inv_rows)
    assert all(row["source"] and row["source"] != "-" for row in inv_rows if row["change"] == "rename")
    call_rows = load_tsv("calls.tsv")
    assert len(call_rows) == 30 and all(row["basis"].strip() for row in call_rows)
    iface_rows = load_tsv("interfaces.tsv")
    assert len(iface_rows) == 7 and {row["expected"] for row in iface_rows} == {"interface", "concrete"}

    # Every active @pytest.mark.xfail in tests/test_findings_*.py must belong to an open wave in registro.json.
    registro = json.loads((REPO / "docs/plans/prodotto-minimo/ciclo/registro.json").read_bytes())
    closed_waves = {wave["sigla"] for wave in registro["wave"] if wave.get("stato") == "passato"}
    assigned_wave = {}
    for line in (HERE / "findings.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("| [test_findings_"):
            cells = [cell.strip() for cell in line.split("|")]
            filename = cells[1].split("[", 1)[1].split(":", 1)[0]
            func_name = cells[2].strip("`")
            assigned_wave[(filename, func_name)] = cells[6]
    for path in sorted((REPO / "tests").glob("test_findings_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            has_xfail = any(
                (isinstance(expr := (dec.func if isinstance(dec, ast.Call) else dec), ast.Attribute) and expr.attr == "xfail")
                or (isinstance(expr, ast.Name) and expr.id == "xfail")
                for dec in node.decorator_list
            )
            if has_xfail:
                key = (path.name, node.name)
                assert key in assigned_wave, f"unassigned xfail {key}"
                assert assigned_wave[key] not in closed_waves, f"xfail {key} remains in closed wave {assigned_wave[key]}"

    has_base = subprocess.run(
        ["git", "cat-file", "-e", f"{select_cases.BASE}^{{commit}}"],
        cwd=REPO, capture_output=True, timeout=15,
    ).returncode == 0
    if has_base:
        reproduced = "case\tcommit\tlanguages\n" + "".join(f"{c}\t{s}\t{l}\n" for c, s, l in select_cases.selection())
        assert reproduced == (HERE / "cases.tsv").read_text(encoding="utf-8")
