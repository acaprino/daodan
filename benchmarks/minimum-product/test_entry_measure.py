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
