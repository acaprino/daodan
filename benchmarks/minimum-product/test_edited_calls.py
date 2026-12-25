"""Exercise the call benchmarks on data only. No project build, restore or indexer."""
import hashlib
import json
from pathlib import Path
import subprocess

import pytest

import calls
import edited_calls
import native
from daodan.core import edge_store, snapshot


def test_the_ten_pinned_pairs_shift_without_relabelling_their_targets():
    pairs = [case for case in native.sample().values() if case["calls"]]
    assert len(pairs) == 10
    for case in pairs:
        old = case["calls"]
        assert {r["scenario"] for r in old} == {"direct", "dispatch"}
        for row, after in zip(old, edited_calls.shifted(old), strict=True):
            assert calls.labelled_site(after, row["file"], (0, 0, int(row["line"]) + 1), [row["call"]])
            assert not calls.labelled_site(after, row["file"], (0, 0, int(row["line"])), [row["call"]])
    rows = [{"file": "a", "line": "1", "admissible_or_examples": "a:12 b:4"}] * 2
    assert [r["admissible_or_examples"] for r in edited_calls.shifted(rows)] == ["a:13 b:4"] * 2


def test_native_and_partial_views_are_bound_to_the_same_edit(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "tests"))
    from edge_view_helpers import IMPLEMENTATION_SOURCES, end, write_answers

    project = tmp_path / "source"
    for rel, text in IMPLEMENTATION_SOURCES.items():
        path = project / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def git(*args):
        return subprocess.check_output(["git", "-c", "core.autocrlf=false", *args], cwd=project, text=True).strip()

    git("init", "--quiet")
    git("add", ".")
    git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "fixture")
    commit = git("rev-parse", "HEAD")
    rows = [{"file": "app/use.ts", "line": "4", "call": "start", "language": "typescript",
             "scenario": "dispatch", "admissible_or_examples": "app/web.ts:3"}]
    changes = edited_calls.edit(project, commit, rows * 2)
    assert list(changes) == ["app/use.ts"]
    with pytest.raises(ValueError):
        edited_calls.edit(project, commit, rows)

    manifest = tmp_path / "sample" / "manifest.sqlite"
    manifest.parent.mkdir()
    snapshot.read_project(project, manifest)
    store = edge_store.default_edge_store(manifest)
    # Each call needs an answer. One uncovered sibling already makes the entire index partial.
    endpoints = [end("app/contracts.ts", "start", 2), end("app/web.ts", "start", 3, "implementation")]
    write_answers(manifest, store, {("app/use.ts", line): endpoints for line in (5, 6, 7)},
                  languages=("typescript",))
    labels = edited_calls.shifted(rows)
    with pytest.raises(ValueError):
        list(calls.compare("sample", commit, labels, tmp_path))
    control = edited_calls.partial_copy(manifest, "typescript")
    assert control and control != store
    [partial] = calls.compare("sample", commit, labels, tmp_path, edited=True, engine_store=control)
    [actual] = calls.compare("sample", commit, labels, tmp_path, edited=True, engine_store=store)
    assert partial["coverage"] == "lower-bound" and partial["implementation_gap"] == "partial-index"
    assert partial["candidates"] == [actual["target"]] == ["app/web.ts:3"]
    assert partial["target"] == "app/contracts.ts:2" and actual["coverage"] == "complete"


def observations(name):
    return [json.loads(line) for line in (native.HERE / "results" / name).read_bytes().splitlines()]


def test_native_observations_keep_the_confirmed_direct_links_after_the_edit():
    """Compare by pinned site and target. An aggregate improvement could otherwise hide a loss."""

    baseline = {}
    for record in observations("native.jsonl"):
        for row in record.get("calls", []):
            key = row["case"], row["scenario"]
            # The W1 retry corrected one missing direct label. Never replace a dispatch answer.
            if key not in baseline or baseline[key]["result"] == "absent-site":
                baseline[key] = row
    records = observations("native-edited.jsonl")
    assert len(baseline) == 20
    assert len(records) == len({r["case"] for r in records}) == 10
    assert len({r["daodan"] for r in records}) == 1
    confirmed = set()
    for record in records:
        case = record["case"]
        previous = [baseline[case, scenario] for scenario in ("direct", "dispatch")]
        labels = edited_calls.shifted(previous)
        assert record["state"] == "ran" and not record["failed_steps"]
        assert record["commit"] == previous[0]["commit"]
        assert set(record["edits"]) == {row["file"] for row in labels}
        for old, label, actual, partial in zip(previous, labels, record["calls"], record["partial_control"], strict=True):
            for field in ("case", "commit", "language", "scenario", "call", "file", "line", "admissible_or_examples"):
                assert label[field] == actual[field] == partial[field]
            assert partial["coverage"] == "lower-bound"
            assert label["target"] == actual["target"] == partial["target"]
            for answer in (actual, partial):
                assert set(label["candidates"]) <= set(answer["candidates"])
                # A known base declaration can still have multiple possible implementations.
                if old["scenario"] == "dispatch" and answer["target"]:
                    assert answer["target"] == answer.get("declaration") and answer.get("implementation_gap")
            if old["scenario"] == "direct" and old["result"] == "match":
                assert actual["result"] == partial["result"] == "match"
                assert actual["target"] == partial["target"] == label["admissible_or_examples"]
                confirmed.add(case)
    assert len(confirmed) == 9


def test_native_interface_correction_keeps_the_same_edges():
    original = {r["case"]: r for r in observations("native-edited.jsonl")}
    current = observations("native-interfaces.jsonl")
    assert len(current) == 3
    assert {r["case"] for r in current} == {"javapoet", "klaxon", "ardalis-cleanarchitecture"}
    for record in current:
        before = original[record["case"]]
        assert record["state"] == "ran" and not record["failed_steps"]
        assert record["commit"] == before["commit"] and record["edits"] == before["edits"]
        for field in ("calls", "partial_control"):
            for old, new in zip(before[field], record[field], strict=True):
                if old["language"] == "kotlin" and old["scenario"] == "dispatch":
                    assert old["target_kind"] == "concrete"
                    assert new == {**old, "target_kind": "interface"}
                else:
                    assert new == old


def test_the_graph_keeps_each_saved_answer_and_chooses_no_candidate():
    """D08.2 over the edited sites. This control has no observations, only simulations."""
    saved = {(call["case"], call["scenario"]): call for record in observations("native-edited.jsonl")
             for call in record["calls"]}
    rows = {(row["case"], row["scenario"]): row for row in observations("graph-calls.jsonl")}
    assert rows.keys() == saved.keys() and len(rows) == 20
    concrete = set()
    for key, row in rows.items():
        call, edges, still_open = saved[key], row["graph"]["edges"], row["graph"]["open"]
        assert all(row["static"][field] == call.get(field) for field in row["static"])
        assert row["observation"] is None and row["lost"] == row["unsupported"] == []
        assert [(edge["origin"], edge["status"], edge["generators"]) for edge in edges] == \
            [("diretto", "confirmed", ["analysis"])] * bool(call["target"])
        assert len(still_open) == bool(call["candidates"] or call.get("implementation_gap"))
        assert all((item["status"], item["generators"]) == ("uncertain", ["analysis"]) for item in still_open)
        if edges and not still_open:
            concrete.add(key)
        if call["candidates"]:  # one simulated run of one candidate: a link of its own, and nothing else moves
            [added] = row["simulated"]["added"]
            assert (added["origin"], added["status"], added["generators"]) == ("osservato", "observed", ["run"])
            assert row["simulated"]["open_unchanged"] and row["simulated"]["entered"] == []
    assert {scenario for _, scenario in concrete} == {"direct"} and len(concrete) == 9


def test_the_graph_replay_reads_a_pinned_commit_and_reports_what_each_site_keeps(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "tests"))
    import graph_calls
    from edge_view_helpers import IMPLEMENTATION_SOURCES

    source = tmp_path / "source"
    for rel, text in IMPLEMENTATION_SOURCES.items():
        graph_calls.put(source, rel, text.encode())

    def git(*args):
        return subprocess.check_output(["git", "-c", "core.autocrlf=false", *args], cwd=source, text=True).strip()

    git("init", "--quiet")
    git("add", ".")
    git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "fixture")
    commit = git("rev-parse", "HEAD")
    source.rename(tmp_path / f"sample-{commit[:8]}")
    monkeypatch.setattr(graph_calls.engine_pass, "superseded_languages", lambda *a, **k: set())
    call = {"case": "sample", "commit": commit, "language": "typescript", "scenario": "dispatch", "file": "app/use.ts",
            "line": "5", "call": "start", "target": "app/contracts.ts:2", "candidates": ["app/web.ts:3"], "resolver": "stub"}
    [row] = graph_calls.measure({"case": "sample", "commit": commit, "edits": {"app/use.ts": ""}, "calls": [call]}, tmp_path)
    assert row["lost"] == row["unsupported"] == [] and [edge["status"] for edge in row["graph"]["edges"]] == ["confirmed"]
    [still_open] = row["graph"]["open"]
    assert still_open["status"] == "uncertain" and len(still_open["candidates"]) == 1
    assert row["simulated"]["open_unchanged"] and [edge["status"] for edge in row["simulated"]["added"]] == ["observed"]

    original = IMPLEMENTATION_SOURCES["app/use.ts"].encode()
    record = {"case": "sample", "commit": commit, "edits": {"app/use.ts": hashlib.sha256(b"\n" + original).hexdigest()},
              "calls": [{**call, "admissible_or_examples": "app/web.ts:3"}]}
    trace = {"line": 4, "column": 11, "events": 1, "observer": "recorder", "targets": ["app/web.ts:3"]}
    panel = {"case": "sample", "commit": commit, "state": "ran", "run": "one",
             "calls": [{**call, "line": "4", "result": "confirmed", "traces": [trace]}]}
    [row] = graph_calls.measure(record, tmp_path, panel)
    assert row["observation"]["locations"] == trace["targets"] and "simulated" not in row
    trace["column"] += 1
    with pytest.raises(ValueError, match="callee"):
        list(graph_calls.measure(record, tmp_path, panel))
    record["edits"]["app/use.ts"] = "wrong"
    with pytest.raises(ValueError, match="unexpected edit"):
        list(graph_calls.measure(record, tmp_path, panel))


def recorded_sites(filename):
    projects = {name: case for name, case in native.sample().items() if case["calls"]}
    panels = observations(filename)
    assert len(panels) == len(projects) == 10 and {p["case"] for p in panels} == projects.keys()
    for panel in panels:
        case = projects[panel["case"]]
        assert case["commit"] == panel["commit"] and panel["run"] and panel["daodan"]
        assert panel["vm_seconds"] > 0 and "network" not in panel and "test_seconds" not in panel
        batches = {batch["batch"]: batch for batch in panel.get("suites", [])}
        for label, site in zip(case["calls"], panel["calls"], strict=True):
            for field in ("language", "scenario", "file", "line", "call"):
                assert label[field] == site[field]
            targets = set()
            for event in site["traces"]:
                batch = batches[event["batch"]]
                assert panel["state"] == batch["state"] == "ran" and batch["sites"] >= event["events"] > 0
                assert event["observer"].startswith(batch["observer"] + "@")
                assert event["line"] == int(site["line"]) and event["column"] >= 0
                targets.update(event["targets"])
            if targets:
                extra = targets - set(label["admissible_or_examples"].split())
                assert site["result"] == ("review-target" if extra else "confirmed")
            elif panel["state"] == "blocked":
                assert site["result"] == panel["cause"] and not site["traces"]
            else:
                assert site["result"] not in ("confirmed", "review-target")
            yield panel, label, site, targets


def test_original_sites_keep_only_destinations_in_the_recorded_runs():
    links = observations("graph-observed.jsonl")
    by_site = {(row["case"], row["scenario"]): row for row in links}
    assert len(links) == len(by_site) == 20
    for panel, label, site, targets in recorded_sites("observed-calls.jsonl"):
        row = by_site[panel["case"], label["scenario"]]
        assert row["commit"] == panel["commit"] and not row["lost"] and not row["unsupported"]
        for field in ("language", "scenario", "file", "line", "call"):
            assert site[field] == row[field]
        found = row["observation"]
        assert "simulated" not in row and found["run"] == panel["run"] and found["result"] == site["result"]
        assert found["open_unchanged"] and found["static_kept"]
        assert sorted(targets) == found["locations"] and len(targets) == len(found["edges"])
        assert all(e["generators"] == ["run"] and e["status"] == "observed" for e in found["edges"])
        assert targets - set(label["admissible_or_examples"].split()) <= set(row["static"]["candidates"])


def test_repeat_checks_each_location_and_reports_the_single_lost_site():
    def locations(filename):
        return {(panel["case"], site["scenario"], event["line"], event["column"], target)
                for panel, _, site, _ in recorded_sites(filename)
                for event in site["traces"] for target in event["targets"]}

    original = locations("observed-calls.jsonl")
    repeat = locations("observed-calls-2026-12-23.jsonl")
    assert repeat < original and len(repeat) == 29
    [missing] = original - repeat
    assert missing[:2] == ("ardalis-cleanarchitecture", "direct")
    for scenario in ("direct", "dispatch"):
        assert len({case for case, kind, *_ in repeat if kind == scenario}) == 4


def test_a_selected_recording_must_belong_to_just_that_command(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "tests"))
    from test_codebase_map_dynamic import BOX_LIB, GET, observer, write_project
    from observed_calls import selected

    _, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    label = {"language": "python", "scenario": "dispatch", "file": "lib.py", "line": "14",
             "call": "get", "admissible_or_examples": "lib.py:6"}
    choice = {"root": ".", "runner": "pytest", "argv": ["-m", "pytest", "cart"]}
    run = {**choice, "state": "timeout", "exit_code": 124}
    record = {"state": "ran", "runs": [run], "sites": [GET], "gaps": []}

    def check(**changes):
        receipt = selected(manifest, [label], observer, "choice-1", choice, {**record, **changes})
        return receipt["calls"][0]

    seen = check()
    assert seen["result"] == "confirmed" and seen["traces"][0]["batch"] == "choice-1"
    named = {"root": ".", "runner": "pytest", "declared_in": "ci.yml:5"}
    by_path = selected(manifest, [label], observer, "choice-2", named,
                       {**record, "runs": [{**named, "state": "ran"}]})
    assert by_path["calls"][0]["result"] == "confirmed"
    assert check(sites=[{**GET, "column": GET["column"] + 1}])["result"] == "site-not-observed"
    for bad in ({"runs": []}, {"runs": [run, run]}, {"runs": [{**run, "root": "other"}]},
                {"runs": [{**run, "declared_in": "ci.yml:6"}]},
                {"runs": [{**run, "argv": None}]}, {"runs": [{k: v for k, v in run.items() if k != "argv"}]},
                {"runs": [{**run, "argv": ["-m", "pytest", "other"]}]},
                {"runs": [{**run, "state": "not_started"}]}, {"sites": [{}]}, {"state": "failed"}):
        gap = check(**bad)
        assert gap["result"] == "no-recording" and not gap["traces"]


def test_shorter_suites_preserve_timeouts_and_need_matching_traces():
    full = {row["case"]: row for row in observations("observed-calls-2026-12-23.jsonl")}
    controls = observations("observed-calls-2026-12-23-900s.jsonl")
    assert {row["case"] for row in controls} == {"chi", "atuin", "geolibre"}
    for row in controls:
        case = row["case"]
        assert row["test_seconds"] == 900 and row["recovered"] and row["driver_seconds"] < 3480
        assert row["commit"] == full[case]["commit"]
        [batch] = row["suites"]
        exits = [run["exit_code"] for run in batch["runs"]]
        assert exits == {"chi": [0], "atuin": [124], "geolibre": [1, 124, 0]}[case]
        for prior, call in zip(full[case]["calls"], row["calls"], strict=True):
            assert all(call[k] == prior[k] for k in ("scenario", "file", "line", "call"))
            if case == "chi":
                assert call["traces"] and call["traces"] == prior["traces"]
            else:
                assert full[case]["state"] == "blocked" and not call["traces"]
                assert call["result"] == ("site-not-observed" if batch["sites"] else "no-recording")


def test_selected_suites_recover_a_call_without_changing_the_full_panel():
    baseline = {r["case"]: r for r in observations("observed-calls-2026-12-23.jsonl")}
    rows = observations("observed-calls-2026-12-23-selected.jsonl")
    assert len(rows) == len({r["run"] for r in rows}) == 5
    assert {(r["case"], r["number"]) for r in rows} == {
        ("chi", 3), ("atuin", 48), ("atuin", 50), ("geolibre", 30), ("normcap", 10)}
    seen = set()
    for row in rows:
        name, number = row["case"], row["number"]
        commands = json.loads((native.REPO / "examples" / name / "commands.json").read_bytes())
        # `number` is the command's position on the day of the run. A review of the reference moves it.
        source, = [c for c in commands["commands"] if c["kind"] == "tests" and c["root"] == row["root"]
                   and c.get("declared_in") == row["declared_in"]]
        assert commands["commit"] == row["commit"] == baseline[name]["commit"]
        assert source["grade"] == "dichiarato"
        assert row["selected"] == row["matched"] == 1 and not row["preselected"]
        assert row["test_seconds"] == 900 and row["state"] == "ran"
        run, = row["runs"]
        assert row["root"] == run["root"]
        for old, site in zip(baseline[name]["calls"], row["calls"], strict=True):
            assert all(site[k] == old[k] for k in ("language", "file", "line", "scenario", "call"))
            if not site["traces"]:
                assert site["result"] == ("site-not-observed" if row["sites"] else "no-recording")
                continue
            trace, = site["traces"]
            assert trace["batch"] == row["batch"] == f"{row['observer']}/choice-{number}"
            assert site["result"] == "confirmed" and row["sites"] >= trace["events"] > 0
            if name == "chi":
                previous, = old["traces"]
                assert all(trace[k] == previous[k] for k in ("line", "column", "targets"))
            else:
                assert run["exit_code"] == 101 and run["tests"] == {"passed": 943, "failed": 7}
                assert not old["traces"] and (trace["line"], trace["column"]) == (529, 14)
                assert trace["targets"] == ["crates/atuin-client/src/database.rs:499"]
            seen.add((name, number, site["call"]))
    assert seen == {("chi", 3, "Find"), ("chi", 3, "ServeHTTP"), ("atuin", 48, "save_raw")}


def test_w4_coverage_counts_sites_once_and_keeps_unobserved_dispatch_open():
    rows = observations("graph-observed.jsonl")
    static, observed = set(), set()
    for row in rows:
        key = row["case"], row["scenario"]
        graph, run = row["graph"], row["observation"]
        if graph["edges"] and not graph["open"]:
            static.add(key)
        if run["locations"] and run["edges"]:
            observed.add(key)
        if key[1] == "dispatch" and graph["edges"]:
            assert graph["open"]  # a declaration does not settle the implementation
    assert len(static) == len(observed) == 9
    assert len(observed - static) == 5
    assert len(static | observed) == 14
    assert sum(group == "direct" for _, group in static | observed) == 10
