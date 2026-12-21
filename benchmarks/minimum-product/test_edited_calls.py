"""Exercise the D05.2 benchmark on data only. No project build, restore or indexer."""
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
