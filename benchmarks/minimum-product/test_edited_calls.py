"""Exercise the D05.2 benchmark on data only. No project build, restore or indexer."""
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
    from test_codebase_map_edge_view import ImplementationTests, end, write_answers

    project = tmp_path / "source"
    for rel, text in ImplementationTests.SOURCES.items():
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
