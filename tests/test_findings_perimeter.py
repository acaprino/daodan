"""The project's perimeter: the files the snapshot inventories are the ones the index, the scope selection and the
pre-map read, and a file left out is named. A test marked `xfail` asserts the correct behaviour of a defect still open
(its reason says which); once the defect is fixed it passes, the strict marker fails the run, and the marker goes."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from daodan.core import module_inventory, retrieval, scope_planner, snapshot, tree_scope, usage_finder
from daodan.core.delegated_tasks import commands
from daodan.core.snapshot_store import open_snapshot
from daodan.core.tree_scope import Perimeter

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


def test_build_tool_files_reach_the_scanner_even_inside_vendor(tmp_path):
    inputs = {
        "flake.nix": "{ inputs = {}; outputs = x: x; }",
        "nix/package.nix": "{ pkgs }: pkgs.hello",
        "vendor/lib/ios/App.xcodeproj/project.pbxproj": "{}",
        "vendor/lib/ios/Package.swift": "// swift-tools-version: 5.9\nimport PackageDescription\n",
        "src/App.vcxproj": "<Project/>",
    }
    manifest, gaps = read(tmp_path, {**inputs, "node_modules/other/flake.nix": "{}"})
    assert not gaps
    with open_snapshot(manifest) as store:
        assert {path for path, _ in store.iter_listed()} == set(inputs)


def test_cocoapods_inputs_are_inventoried_without_evaluating_ruby(tmp_path):
    marker = tmp_path / "evaluated"
    inputs = {
        "ios/Podfile": f"File.write({json.dumps(str(marker))}, 'ran')\n",
        "ios/Podfile.lock": "COCOAPODS: 1.16.2\n",
        "vendor/lib/ios/Podfile": "target 'Demo' do\nend\n",
        "vendor/lib/ios/Podfile.lock": "COCOAPODS: 1.15.2\n",
    }
    manifest, gaps = read(tmp_path, {**inputs, "ios/unrelated.lock": "other\n"})
    assert not marker.exists()
    assert not gaps
    with open_snapshot(manifest) as store:
        assert {path for path, _ in store.iter_listed()} == set(inputs)


def test_hidden_build_configuration_is_inventoried_without_admitting_other_hidden_folders(tmp_path):
    inputs = {
        ".mvn/wrapper/maven-wrapper.properties": "distributionUrl=https://repo.maven.apache.org/maven2/example.zip",
        "nested/.buildkite/pipeline.yml": "steps:\n  - command: echo ready",
        ".pipelines/azure-pipelines.yml": "steps:\n  - task: UseDotNet@2",
    }
    manifest, _ = read(tmp_path, {**inputs, ".private/pipeline.yml": "steps: []"})
    with open_snapshot(manifest) as store:
        assert {path for path, _ in store.iter_listed()} == set(inputs)


def test_a_dot_folder_nobody_names_gives_only_the_requirements_files_git_tracks(tmp_path):
    """pip fixes neither the name nor the place of a requirements file: the command gives its path. A project can keep
    its own in a dot folder no criterion names, where tools write too, and Git alone tells the two apart. The tracked
    ones directly in the folder or in its `requirements/` are inventoried; nothing else of it is, and the scope still
    names the folder. `covers` answers as the walk does."""
    own = {"app.py": "x = 1\n", ".ops/requirements-build.txt": "build\n", ".ops/requirements/test.in": "pytest\n",
           "api/.ops/requirements.txt": "httpx\n"}
    project = files(tmp_path / "proj", {
        **own, ".ops/release.py": "x = 1\n", ".ops/notes.txt": "x\n", ".ops/pyproject.toml": "[project]\n",
        ".ops/.cache/requirements.txt": "x\n", ".skills/pdf/requirements.txt": "x\n", ".daodan/requirements.txt": "x\n"})
    (project / ".ops/requirements-link.txt").symlink_to(tmp_path / "outside.txt")
    git(project)
    (project / ".git/info/exclude").write_text(".env/\n", encoding="utf-8")
    files(project, {".ops/requirements-local.txt": "x\n", ".venv/requirements.txt": "x\n", ".env/requirements.txt": "x\n"})
    manifest = tmp_path / "out" / "manifest.sqlite"
    paths, _ = walked(project, manifest)
    with open_snapshot(manifest) as store:
        skipped = store.get("scope")["skipped"]
    assert set(paths) == set(own)
    assert skipped["dot_directories"] == [".env", ".ops", ".skills", ".venv", "api/.ops"]
    assert skipped["links"] == [".ops/requirements-link.txt"]
    perimeter = Perimeter(project)
    present = (path.relative_to(project) for path in project.rglob("*") if path.is_file())
    assert {rel.as_posix() for rel in present if rel.parts[0] != ".git" and perimeter.covers(project / rel)} == set(own)


@pytest.mark.parametrize("git_says", ["nothing", "that it ignores the project", "its index alone"])
def test_without_git_a_dot_folder_nobody_names_stays_out_whole(tmp_path, monkeypatch, git_says):
    """Nothing says which files of the folder are the project's: no repository holds it, or one that ignores it. Git's
    index does not say it alone, when Git does not answer in time whether it ignores the project."""
    project = files(tmp_path / "proj", {"app.py": "x = 1\n", ".ops/requirements.txt": "build\n"})
    if git_says == "that it ignores the project":
        git(files(tmp_path, {".gitignore": "proj/\n"}))
    elif git_says == "its index alone":
        ask = tree_scope.run_git

        def slow(program, *argv, **options):
            if "check-ignore" in argv:
                raise subprocess.TimeoutExpired(argv, 1)
            return ask(program, *argv, **options)

        git(project)
        monkeypatch.setattr(tree_scope, "run_git", slow)
    paths, _ = walked(project, tmp_path / "out" / "manifest.sqlite")
    assert paths == ["app.py"]


@pytest.mark.parametrize("target,why", [
    (".", "ignored by Git, outside the map perimeter"),
    ("requirements.txt", "present on disk but not in this snapshot; refresh the snapshot")], ids=["a folder", "one file"])
def test_the_rules_of_the_walk_say_nothing_of_what_stands_beside_the_one_file_a_person_names(tmp_path, target, why):
    """A scan of one file walks no folder, so no rule of the walk left out the file that Git ignores."""
    project = git(files(tmp_path / "proj", {"requirements.txt": "-r requirements-mine.in\n", ".gitignore": "*mine.in\n"}))
    files(project, {"requirements-mine.in": "httpx\n"})
    assert module_inventory._Inventory(Listed(root=str(project), target=target)).absence("requirements-mine.in") == why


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


def git(project: Path) -> Path:
    for argv in (["git", "init", "-q"], ["git", "add", "-A"]):
        subprocess.run(argv, cwd=project, check=True, timeout=60)
    return project


def walked(folder: Path, manifest: Path) -> tuple[list, list]:
    """The paths the snapshot of `folder` inventories, and the dependency directories its scope names."""
    snapshot.read_project(folder, manifest)
    with open_snapshot(manifest) as store:
        return sorted(store.iter_paths()), store.get("scope")["skipped"]["dependency_directories"]


def test_gitattributes_decide_whether_a_build_folder_is_vendored(tmp_path):
    """As the inventory reads a file, `.gitattributes` comes before Linguist's expressions: a tracked `dist/` the
    project says is not vendored is walked, a tracked `build/` it says is vendored stays out and is named."""
    project = git(files(tmp_path / "proj", {
        ".gitattributes": "dist/** linguist-vendored=false\nbuild/** linguist-vendored\n",
        "main.py": "x = 1\n", "dist/app.py": "x = 1\n", "build/gen.py": "x = 1\n"}))
    paths, named = walked(project, tmp_path / "out" / "manifest.sqlite")
    assert ("dist/app.py" in paths, "build/gen.py" in paths, named) == (True, False, ["build"])


def test_linguist_reads_a_build_folder_from_the_work_tree_top(tmp_path):
    """Linguist's `docs/build/` expression holds for a tracked `docs/build/` whether the target is the repository
    or its `docs/` folder: the path it reads starts at the work tree's top, as the scope names it."""
    project = git(files(tmp_path / "proj", {"main.py": "x = 1\n", "docs/conf.py": "x = 1\n",
                                            "docs/build/gen.py": "x = 1\n"}))
    whole = walked(project, tmp_path / "out" / "whole" / "manifest.sqlite")
    docs = walked(project / "docs", tmp_path / "out" / "docs" / "manifest.sqlite")
    assert ("docs/build/gen.py" in whole[0], whole[1], "build/gen.py" in docs[0], docs[1]) == (
        False, ["docs/build"], False, ["docs/build"])


def test_a_usage_search_reads_every_file_of_the_snapshot(tmp_path):
    """A tracked `src/build/` is in the snapshot, so a search for the modules importing a symbol reads it too."""
    project = git(files(tmp_path / "proj", {"core.py": "def save():\n    return 1\n",
                                            "src/build/use.py": "from core import save\n\nsave()\n"}))
    assert usage_finder.find_importing_modules("save", "core", [project]) == ["proj/src/build/use.py"]


def test_tracked_files_outside_the_snapshot_follow_the_perimeter_rule(tmp_path):
    """The files Git tracks that the snapshot does not record are listed for the commands' evidence, but for those
    in a dependency folder the perimeter leaves out: a tracked `build/` is the project's, a `node_modules/` is not."""
    project = git(files(tmp_path / "proj", {"main.go": "package main\n", "build/tool.cfg": "a = 1\n",
                                            "node_modules/a/index.js": "var a;\n"}))
    found, why = commands._tracked(SimpleNamespace(root=project, headers={}))
    assert (sorted(found), why) == (["build/tool.cfg", "main.go"], None)


class Listed(dict):
    """A snapshot store as `module_inventory._Inventory` reads it, with no inventoried file."""

    def iter_listed(self):
        return iter(())


def test_a_dependency_folder_outside_the_target_keeps_its_reason(tmp_path):
    """A cited `node_modules/` beside the target `app/` is outside the perimeter by its name, not "on disk but not in
    this snapshot"."""
    project = files(tmp_path / "proj", {"app/main.py": "x = 1\n", "node_modules/a/index.js": "var a;\n"})
    inventory = module_inventory._Inventory(Listed(root=str(project), target="app"))
    assert inventory.absence("node_modules/a/index.js") == (
        "inside a dependency or build directory, outside the map perimeter")


def test_vendored_sources_survive_repeated_walks_and_a_rename(tmp_path, monkeypatch):
    """Labels describe provenance. Git ignores and links still limit the files that can enter the scanner."""
    from daodan.core import file_inventory, stack_analyser, stack_recognition

    project = git(files(tmp_path / "source", {
        "vendor/ui/theme.css": ".badge { color: red }\n",
        "vendor/ui/app.js": "export const badge = true;\n",
        "internal/entry.js": "export const entry = true;\n",
        "internal/cache/package.json": '{"dependencies":{"sample":"1.0.0"}}',
        ".gitignore": "vendor/ignored/\n",
    }))
    files(project, {"vendor/ignored/debug.js": "debug()"})
    (project / "vendor/link.js").symlink_to(tmp_path / "outside.js")
    (tmp_path / "outside.js").write_text("outside()")
    manifest = tmp_path / "inventory.sqlite"

    def read_inventory():
        header = file_inventory.write(project, manifest)
        with open_snapshot(manifest) as store:
            return dict(store.iter_listed()), header["excluded"], header["scope"]

    rows, labels, scope = read_inventory()
    assert read_inventory() == (rows, labels, scope)
    assert rows["vendor/ui/theme.css"]["language"] == "css"
    assert rows["vendor/ui/app.js"]["language"] == "javascript"
    assert {"internal/cache/package.json", "vendor/ui/app.js", "vendor/ui/theme.css"} <= rows.keys()
    assert not {"vendor/link.js", "vendor/ignored/debug.js"} & rows.keys()
    assert {"vendor/", "internal/cache/"} <= {e["path"] for e in labels if e["why"] == "vendored"}
    # Inspect the actual copy and both lists at the external scanner boundary.
    staged = {}

    def scan(copy, *, skip_dirs, ignore):
        staged.update(files={p.relative_to(copy).as_posix(): p.read_bytes() for p in copy.rglob("*") if p.is_file()},
                      skip=skip_dirs, ignore=ignore)
        return {"childs": [], "evidence": [], "hostGaps": [], "mentions": [],
                "declarations": [{"type": "npm", "name": "sample", "version": "1.0.0",
                                  "path": "internal/cache/package.json", "source": "stack-analyser"}]}

    monkeypatch.setattr(stack_analyser, "run", scan)
    record = stack_recognition.run(manifest, {"entries": []})
    assert not record["gaps"]
    assert record["packages"] == [{"ecosystem": "npm", "name": "sample", "version": "1.0.0",
                                   "declared_in": "internal/cache/package.json"}]
    assert not {"vendor", "cache", "ui", "internal"} & set(staged["skip"])
    assert not {"vendor", "vendor/ui", "internal", "internal/cache"} & set(staged["ignore"])
    assert not {"vendor/link.js", "vendor/ignored/debug.js"} & staged["files"].keys()
    for path in ("vendor/ui/app.js", "vendor/ui/theme.css", "internal/cache/package.json"):
        assert staged["files"][path] == (project / path).read_bytes()
    old, new = "vendor/ui/app.js", "vendor/ui/main.js"
    (project / old).rename(project / new)
    renamed, after, _ = read_inventory()
    rows[new] = rows.pop(old)
    assert renamed == rows
    assert after == labels


def test_vendored_declarations_reach_security_without_implying_installation():
    from daodan.security.inventory import inventory

    facts = {"excluded": [{"path": "internal/cache/", "why": "vendored"},
                          {"path": "vendor/", "why": "vendored"},
                          {"path": "sub/", "why": "submodule"}],
             "packages": [{"ecosystem": "npm", "name": name, "version": "1.2.3",
                           "declared_in": f"{path}/package.json"}
                          for path, name in (("internal/cache", "cache-lib"), ("vendor", "ui-lib"), ("sub", "other"))]}
    found = list(inventory({}, facts, {}, {}))
    assert {(name, site["kind"], site["path"]) for _, name, _, site in found} == {
        ("cache-lib", "declared", "internal/cache/package.json"), ("ui-lib", "declared", "vendor/package.json")}


def test_vendored_binary_and_node_modules_stay_out_of_scanner_input(tmp_path):
    from daodan.core import file_inventory, stack_recognition
    from daodan.core.service_registry import _is_excluded

    project = files(tmp_path / "source", {"vendor/ui/theme.css": "a { color: red }",
                                          "node_modules/demo/index.js": "demo()"})
    (project / "vendor/lib.js").write_bytes(b"\0binary")
    header = file_inventory.write(project, tmp_path / "inventory.sqlite")
    hidden = stack_recognition._left_out(header)
    assert _is_excluded("vendor/lib.js", hidden)
    assert not _is_excluded("vendor/ui/theme.css", hidden)
    assert header["scope"]["skipped"]["dependency_directories"] == ["node_modules"]


def test_explicit_generated_and_documentation_flags_still_apply_to_bundled_files(tmp_path):
    from daodan.core import file_inventory, stack_recognition

    project = git(files(tmp_path / "source", {
        ".gitattributes": "vendor/generated.js linguist-generated\nvendor/manual.css linguist-documentation\n",
        "vendor/main.js": "run()",
        "vendor/generated.js": "generated()",
        "vendor/manual.css": "a { color: red }",
    }))
    header = file_inventory.write(project, tmp_path / "inventory.sqlite")
    assert set(stack_recognition._left_out(header)) == {"vendor/generated.js", "vendor/manual.css"}


def test_a_generated_lockfile_alone_in_its_folder_is_still_evidence(tmp_path):
    """The mark on the file folds it in a diff. The one on the folder says that nothing in it is the project's own."""
    from daodan.core import file_inventory, stack_recognition

    project = git(files(tmp_path / "source", {
        ".gitattributes": "*.lock linguist-generated\ngen/** linguist-generated\n", "app.py": "x = 1\n",
        "locks/poetry.lock": "version = 1\n", "gen/poetry.lock": "version = 1\n", "gen/client.py": "x = 1\n"}))
    header = file_inventory.write(project, tmp_path / "inventory.sqlite")
    assert stack_recognition._left_out(header) == ("gen/",)


def test_documentation_build_inputs_reach_the_scanner_and_security(tmp_path, monkeypatch):
    from daodan.core import file_inventory, stack_analyser, stack_recognition
    from daodan.security.inventory import inventory

    manifests = {"docs/requirements.txt": "mkdocs==1.6.1\n",
                 "docs/pyproject.toml": '[project]\ndependencies = ["mkdocs-material"]\n',
                 **dict.fromkeys(("docs/uv.lock", "docs/poetry.lock", "docs/pdm.lock", "docs/pylock.toml",
                                  "docs/pylock.site.toml"), "version = 1\n")}
    project = git(files(tmp_path / "source", {
        **manifests, ".gitattributes": "docs/requirements-dev.txt linguist-documentation\n"
                                      "docs/requirements-build.txt linguist-generated\n",
        "docs/requirements-dev.txt": "private\n", "docs/requirements-build.txt": "generated\n",
        "docs/intro.md": "example", "docs/example/pyproject.toml": "[project]\n",
        "docs/compose.yml": "services: {}", "examples/requirements.txt": "sample\n",
    }))
    manifest = tmp_path / "inventory.sqlite"
    header = file_inventory.write(project, manifest)
    staged = set()

    def scan(copy, *, skip_dirs, ignore):
        staged.update(p.relative_to(copy).as_posix() for p in copy.rglob("*") if p.is_file())
        return {"childs": [], "evidence": [], "hostGaps": [], "mentions": [], "declarations": []}

    monkeypatch.setattr(stack_analyser, "run", scan)
    assert not stack_recognition.run(manifest, {"entries": []})["gaps"]
    assert staged - {".gitattributes"} == set(manifests)
    facts = {"excluded": header["excluded"], "packages": [
        {"ecosystem": "pypi", "name": "mkdocs", "version": "1.6.1", "declared_in": path}
        for path in ("docs/requirements.txt", "docs/requirements-dev.txt", "examples/requirements.txt")]}
    assert [(site["kind"], site["path"]) for _, _, _, site in inventory({}, facts, {}, {})] == [
        ("declared", "docs/requirements.txt")]


def test_virtual_tree_keeps_its_own_declarations_and_waits_for_nested_python_models():
    from daodan.core import technologies

    nested = {"client/pyproject.toml", "client/uv.lock"}
    local = {"pyproject.toml", "uv.lock", "client/main.py", "config/requirements.txt", "other/pyproject.toml"}
    unit = {"provenance": "virtual", "kind": "source-tree", "paths": ["."],
            "files": sorted(local | nested | {"docs/requirements.txt"})}
    requirements = {".": ("config/requirements.txt",), "docs": ("docs/requirements.txt",)}
    assert technologies.owned_files(unit, [unit], requirements) == local
    owner = {"provenance": "build", "kind": "python-package", "ecosystems": ["python"],
             "paths": ["client"], "files": sorted(nested)}
    assert technologies.owned_files(owner, [owner], requirements) == nested
    docs = {**owner, "paths": ["docs"], "files": []}
    assert technologies.owned_files(docs, [docs], requirements) == {"docs/requirements.txt"}


def test_unreadable_and_non_regular_files_stay_out_of_walked_for_git_binary(tmp_path, monkeypatch):
    import os
    from daodan.core import confinement, file_inventory

    project = files(tmp_path / "proj", {"app.py": "x = 1\n", "locked.py": "y = 2\n", "secret.bin": "raw\n"})
    if hasattr(os, "mkfifo"):
        os.mkfifo(project / "pipe.dat")

    real_stream = confinement._source_stream

    def refusing_stream(path, *args, **kwargs):
        if path.name == "locked.py":
            raise PermissionError(13, "Permission denied", str(path))
        return real_stream(path, *args, **kwargs)

    real_access = os.access

    def refusing_access(path, mode, *args, **kwargs):
        if isinstance(path, (str, os.PathLike)) and Path(path).name == "secret.bin":
            return False
        return real_access(path, mode, *args, **kwargs)

    asked: list[list[str]] = []
    real_binary = file_inventory.git_binary

    def spy_binary(root, paths):
        asked.append(list(paths))
        return real_binary(root, paths)

    monkeypatch.setattr(confinement, "_source_stream", refusing_stream)
    monkeypatch.setattr(file_inventory.os, "access", refusing_access)
    monkeypatch.setattr(file_inventory, "git_binary", spy_binary)

    header = file_inventory.write(project, tmp_path / "inventory.sqlite")
    assert len(asked) == 1
    assert "app.py" in asked[0]
    assert "locked.py" not in asked[0]
    assert "secret.bin" not in asked[0]
    assert "pipe.dat" not in asked[0]
    assert "excluded_unknown" not in header
    assert ("file_unreadable", "locked.py") in {(g["kind"], g["path"]) for g in header.get("gaps", [])}


def test_gitattributes_folder_glob_vendored_appears_in_inventory_excluded(tmp_path):
    from daodan.core import file_inventory

    project = git(files(tmp_path / "proj", {
        ".gitattributes": "build/** linguist-vendored\n",
        "main.py": "x = 1\n",
        "build/gen.py": "x = 1\n",
    }))
    header = file_inventory.write(project, tmp_path / "inventory.sqlite")
    assert header["scope"]["skipped"]["dependency_directories"] == ["build"]
    assert {"path": "build/", "why": "vendored"} in header["excluded"]
