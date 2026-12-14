"""The project's perimeter: the files the snapshot inventories are the ones the index, the scope selection and the
pre-map read, and a file left out is named. A test marked `xfail` asserts the correct behaviour of a defect still open
(its reason says which); once the defect is fixed it passes, the strict marker fails the run, and the marker goes."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from daodan.core import retrieval, scope_planner, snapshot
from daodan.core.snapshot_store import open_snapshot

APP = {"app.py": "def main():\n    return 1\n"}
OVER_THE_LIMIT = 21_000_000  # bytes: over `source_files.MAX_FILE_BYTES`, a `file_too_large` gap of the inventory


def files(project: Path, contents: dict) -> Path:
    for rel, text in contents.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    return project


def read(tmp_path: Path, contents: dict, big: bool = False) -> tuple[Path, list]:
    """The snapshot of a project, with `data/big.sql` over the size limit when `big`: its manifest and header gaps."""
    project = files(tmp_path / "proj", contents)
    if big:
        (project / "data").mkdir(exist_ok=True)
        (project / "data/big.sql").write_bytes(b"INSERT INTO t VALUES (1);\n" * (OVER_THE_LIMIT // 26 + 1))
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with open_snapshot(manifest) as store:
        return manifest, store.get("gaps")


def test_the_index_of_a_project_without_a_large_file_is_fresh(tmp_path):
    """Control: the same project as below without the large file gives a fresh lexical index."""
    manifest, _ = read(tmp_path, APP)
    state = retrieval.ensure_index(manifest)
    assert state["state"] == "fresh", state


def test_a_file_over_the_size_limit_leaves_the_index_fresh(tmp_path):
    """`app.py` and `data/big.sql` of 21 MB, over the limit. Correct: the index is `fresh`, the inventory's gap says
    the file was left out. Otherwise each search, and `refresh_working` at every change, fails."""
    manifest, gaps = read(tmp_path, APP, big=True)
    state = retrieval.ensure_index(manifest)
    assert state["state"] == "fresh", {"index": {k: state.get(k) for k in ("state", "action", "reason")},
                                       "snapshot_gaps": gaps}


def test_a_file_over_the_size_limit_leaves_scope_selection_working(tmp_path):
    """The second copy of the rule, `scope_planner._verify_source` over the boundary `.`, on the same project. Correct:
    it accepts the inventory, where the large file is a `file_too_large` gap."""
    manifest, gaps = read(tmp_path, APP, big=True)
    refused = None
    with open_snapshot(manifest) as store:
        try:
            scope_planner._verify_source(store, ["."])
        except ValueError as error:
            refused = str(error)
    assert refused is None, {"refused": refused, "snapshot_gaps": gaps}


def test_tracked_build_folders_are_inventoried_or_named(tmp_path):
    """A Git repository that tracks `src/build/__main__.py` and `build/package/Dockerfile` beside `src/app/__main__.py`.
    Correct: each tracked file is inventoried, or its folder is named with a reason in `excluded` or `scope`."""
    project = files(tmp_path / "proj", {
        "src/app/__main__.py": "def main():\n    pass\n", "src/build/__main__.py": "def main():\n    pass\n",
        "build/package/Dockerfile": "FROM golang:1.22\n", "go.mod": "module x\n\ngo 1.22\n",
        "main.go": "package main\n\nfunc main() {}\n"})
    for argv in (["git", "init", "-q"], ["git", "add", "-A"]):
        subprocess.run(argv, cwd=project, check=True, timeout=60)
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with open_snapshot(manifest) as store:
        paths = set(store.iter_paths())
        trace = json.dumps({"excluded": store.get("excluded"), "scope": store.get("scope"), "gaps": store.get("gaps")})
    if "src/app/__main__.py" not in paths:
        pytest.fail(f"setup: the control file is not inventoried: {sorted(paths)}")
    dropped = [rel for rel, folder in (("src/build/__main__.py", "src/build"), ("build/package/Dockerfile", "build"))
               if rel not in paths and folder not in trace]
    assert not dropped, {"dropped": dropped, "paths": sorted(paths), "header": trace}


def test_build_output_git_tracks_nothing_in_and_committed_dependencies_stay_out_and_are_named(tmp_path):
    """The other side of the rule. In a Git repository, a `target/` Git tracks nothing in and a committed
    `node_modules/` (other people's code, as Linguist says) stay out of the inventory; without Git a `build/` stays out
    by its name. Each is named in the scope."""
    project = files(tmp_path / "proj", {"main.go": "package main\n\nfunc main() {}\n",
                                        "node_modules/a/index.js": "var a;\n"})
    for argv in (["git", "init", "-q"], ["git", "add", "-A"]):
        subprocess.run(argv, cwd=project, check=True, timeout=60)
    files(project, {"target/debug/out.json": "{}\n"})
    plain = files(tmp_path / "plain", {"app.py": "x = 1\n", "build/lib/app.py": "x = 1\n"})
    found = {}
    for name, folder in (("git", project), ("plain", plain)):
        manifest = tmp_path / "out" / name / "manifest.sqlite"
        snapshot.read_project(folder, manifest)
        with open_snapshot(manifest) as store:
            found[name] = (sorted(store.iter_paths()), store.get("scope")["skipped"]["dependency_directories"])
    assert found == {"git": (["main.go"], ["node_modules", "target"]), "plain": (["app.py"], ["build"])}
