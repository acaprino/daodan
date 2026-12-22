"""Poetry: its own resolution of a lock (`poetry show --format json`) as a package graph, the scripts its table
declares, and its lock read for the analyzer's wheel-only environment.

The answers here are in the shape Poetry 2.5.0's `show` command prints them (`poetry/console/commands/show.py`);
the run on a real project is on Modal (`tests/test_real_package_build_tools.py`).
"""
from __future__ import annotations

import json
from pathlib import Path

from packaging.requirements import Requirement

from daodan.core import engine_tools, premap, snapshot
from daodan.core.indexers import python_prep
from daodan.core.premap import command_nodes, poetry

PYPROJECT = ('[tool.poetry]\nname = "svc"\nversion = "1.2.0"\n\n[tool.poetry.dependencies]\npython = "^3.11"\n'
             'requests = "^2.31"\n\n[tool.poetry.group.dev.dependencies]\npytest = "^8"\n\n'
             '[tool.poetry.scripts]\nsvc = "svc.cli:main"\nsvc-file = { reference = "bin/svc.sh", type = "file" }\n')
LOCK = ('[[package]]\nname = "requests"\nversion = "2.32.3"\ngroups = ["main"]\nfiles = []\n\n'
        '[[package]]\nname = "urllib3"\nversion = "2.2.2"\ngroups = ["main"]\nfiles = []\n\n'
        '[[package]]\nname = "colorama"\nversion = "0.4.6"\ngroups = ["dev"]\nmarkers = {dev = "sys_platform == \\"win32\\""}\n'
        'files = []\n\n'
        '[[package]]\nname = "pytest"\nversion = "8.3.2"\ngroups = ["dev"]\nfiles = []\n\n'
        '[[package]]\nname = "tool"\nversion = "0.1"\ngroups = ["main"]\nfiles = []\n'
        '[package.source]\ntype = "git"\nurl = "https://example.org/tool.git"\n')
SHOWN = {"--why": [{"name": "colorama", "version": "0.4.6", "installed_status": "not-installed",
                    "required_by": ["pytest"]},
                   {"name": "pytest", "version": "8.3.2", "installed_status": "not-installed"},
                   {"name": "requests", "version": "2.32.3", "installed_status": "not-installed"},
                   {"name": "urllib3", "version": "2.2.2", "installed_status": "not-installed",
                    "required_by": ["Requests"]}],
         "--top-level": [{"name": "pytest", "version": "8.3.2"}, {"name": "requests", "version": "2.32.3"}]}


def project(tmp_path: Path, files: dict) -> Path:
    root = tmp_path / "proj"
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8", newline="\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    return manifest


def test_poetry_s_show_of_the_lock_is_the_package_graph_of_the_project(tmp_path):
    manifest = project(tmp_path, {"api/pyproject.toml": PYPROJECT, "api/poetry.lock": LOCK, "api/svc/__init__.py": "",
                                  "other/pyproject.toml": '[project]\nname = "o"\n'})
    asked = []

    def run(commands, **_):
        asked.extend(commands)
        return [{"returncode": 0, "stdout": "Some note\n" + json.dumps(SHOWN[c["argv"][-1]]) + "\n", "stderr": "",
                 "root": "/work"} for c in commands]

    record = premap.write(manifest, sources=(poetry,), runner=run)
    assert [(c["cwd"], c["argv"], c["needs"]) for c in asked] == [
        ("api", [*poetry.SHOW, "--why"], ["poetry"]), ("api", [*poetry.SHOW, "--top-level"], ["poetry"])]
    assert asked[0]["env"]["POETRY_VIRTUALENVS_CREATE"] == "false"  # Poetry creates no environment
    [graph] = record["package_graphs"]
    assert (graph["ecosystem"], graph["path"]) == ("pypi", "api/poetry.lock")
    named = [(node["name"], node["version"], [graph["nodes"][e["to"]]["name"] for e in node["dependencies"]])
             for node in graph["nodes"]]
    assert named == [("svc", "1.2.0", ["pytest", "requests"]), ("colorama", "0.4.6", []),
                     ("pytest", "8.3.2", ["colorama"]), ("requests", "2.32.3", ["urllib3"]), ("urllib3", "2.2.2", [])]
    assert graph["nodes"][0]["manifest"] == "api/pyproject.toml"


def test_the_lock_names_the_packages_pypi_does_not_give_and_pypi_for_the_others(tmp_path):
    lock = LOCK + ('\n[[package]]\nname = "Corp_Lib"\nversion = "1.0"\n[package.source]\ntype = "legacy"\n'
                   'url = "https://user:token@pypi.corp.example/simple"\nreference = "corp"\n'
                   '\n[[package]]\nname = "near"\nversion = "1.0"\n[package.source]\ntype = "directory"\nurl = "../near"\n')
    manifest = project(tmp_path, {"pyproject.toml": PYPROJECT, "poetry.lock": lock})
    record = premap.write(manifest, sources=(poetry,), runner=lambda commands, **_: [
        {"returncode": 0, "stdout": json.dumps(SHOWN[c["argv"][-1]]), "stderr": "", "root": "/work"} for c in commands])
    [unit], [said] = record["units"], record["package_origins"]
    assert unit["registries"] == ["https://example.org", "https://pypi.corp.example", "https://pypi.org"]
    assert (said["path"], said["origins"]) == (unit["root"], {
        "==": "https://pypi.org", "corp-lib": "https://pypi.corp.example", "near": "file:", "tool": "https://example.org"})


def test_a_linked_lock_keeps_the_graphs_and_says_that_its_sources_are_not_known(tmp_path):
    root = tmp_path / "proj"
    (root / "b").mkdir(parents=True)
    (root / "b/poetry.lock").symlink_to("../a/poetry.lock")
    manifest = project(tmp_path, {"a/pyproject.toml": PYPROJECT, "a/poetry.lock": LOCK, "b/pyproject.toml": PYPROJECT})
    record = premap.write(manifest, sources=(poetry,), runner=lambda commands, **_: [
        {"returncode": 0, "stdout": json.dumps(SHOWN[c["argv"][-1]]), "stderr": "", "root": "/work"} for c in commands])
    assert [graph["path"] for graph in record["package_graphs"]] == ["a/poetry.lock", "b/poetry.lock"]
    assert [unit["root"] for unit in record["units"]] == ["a"]
    [gap] = [gap for gap in record["gaps"] if gap["path"] == "b/poetry.lock"]
    assert gap["kind"] == "model_partial" and str(tmp_path) not in json.dumps(gap)


def test_a_show_that_fails_is_a_model_failed_gap_naming_poetry_s_words(tmp_path):
    manifest = project(tmp_path, {"pyproject.toml": PYPROJECT, "poetry.lock": LOCK})
    record = premap.write(manifest, sources=(poetry,), runner=lambda commands, **_: [
        {"returncode": 1, "stdout": "", "stderr": "pyproject.toml changed significantly since poetry.lock was last "
                                                  "generated. Run `poetry lock` to fix the lock file.",
         "root": "/work"} for _ in commands])
    assert "package_graphs" not in record
    [gap] = [g for g in record["gaps"] if g["kind"] == "model_failed"]
    assert gap["path"] == "." and "poetry lock" in gap["detail"]


def test_poetry_s_scripts_are_starts_and_command_nodes_beside_pep_621_s(tmp_path):
    manifest = project(tmp_path, {"pyproject.toml": PYPROJECT + '\n[project]\nname = "svc"\nversion = "1.2.0"\n'
                                                                '[project.scripts]\nsvc = "svc.web:main"\n',
                                  "svc/__init__.py": ""})
    record = premap.write(manifest, sources=(premap.python_build,))
    assert sorted((s["runner"], s["declared_in"]) for s in record["starts"]) == [
        ("svc", "pyproject.toml#project.scripts.svc"), ("svc-file", "pyproject.toml#tool.poetry.scripts.svc-file")]
    nodes = {node["name"]: node for node in command_nodes.read("pyproject.toml", PYPROJECT)[0]}
    assert {name: (node["line"], node["call"], node["runs"]) for name, node in nodes.items()} == {
        "svc": (13, ["svc"], [[13, "svc.cli:main"]]), "svc-file": (14, ["svc-file"], [[14, "bin/svc.sh"]])}


def test_the_lock_pins_every_group_with_its_markers_and_leaves_out_what_is_no_registry_package(tmp_path):
    (tmp_path / "poetry.lock").write_text(LOCK, encoding="utf-8")
    pins = ["requests==2.32.3", "urllib3==2.2.2", 'colorama==0.4.6 ; (sys_platform == "win32")', "pytest==8.3.2"]
    assert python_prep._poetry_locked(tmp_path / "poetry.lock") == pins
    expected = sorted(pins)
    assert python_prep._declared_requirements(tmp_path, ["poetry.lock"], "uv", {}) == expected
    (tmp_path / "pyproject.toml").write_text(PYPROJECT, encoding="utf-8")
    assert engine_tools._declared_requirements(tmp_path, ["pyproject.toml"], "uv") == expected
    assert python_prep._declared_requirements(tmp_path, ["pyproject.toml"], "uv", {}) == expected
    (tmp_path / "poetry.lock").unlink()
    # Without a lock, Poetry's constraints still bind both wheel environments.
    inputs = engine_tools.python_inputs(tmp_path, ["pyproject.toml"])
    host = engine_tools._declared_requirements(tmp_path, ["pyproject.toml"], "uv")
    assert host == python_prep._declared_requirements(tmp_path, uv="uv", env={}, **inputs)
    assert set(map(Requirement, host)) == {Requirement("pytest>=8,<9"), Requirement("requests>=2.31,<3.0")}


def test_poetry_keeps_plain_markers_and_accepts_a_package_when_any_group_allows_it(tmp_path):
    (tmp_path / "poetry.lock").write_text("""
[[package]]
name = "a"
version = "1"
markers = 'sys_platform == "win32"'
[[package]]
name = "private"
version = "1"
source = {type = "legacy", url = "https://example.org/simple/"}
[[package]]
name = "b"
version = "2"
groups = ["main", "dev"]
markers = {main = 'sys_platform == "linux"', dev = 'python_version >= "3.12"'}
[[package]]
name = "c"
version = "3"
groups = ["main", "dev"]
markers = {dev = 'sys_platform == "win32"'}
""", encoding="utf-8")
    assert python_prep._declared_requirements(tmp_path, ["poetry.lock"], "uv", {}) == [
        'a==1 ; sys_platform == "win32"', 'b==2 ; (sys_platform == "linux") or (python_version >= "3.12")', "c==3"]


def test_a_lock_with_only_non_registry_packages_does_not_fall_back_to_project_dependencies(tmp_path):
    (tmp_path / "pyproject.toml").write_text(PYPROJECT, encoding="utf-8")
    lock = "".join(f'[[package]]\nname = "pkg-{kind}"\nversion = "1"\n[package.source]\ntype = "{kind}"\n'
                   for kind in ("git", "directory", "file", "url", "legacy"))
    (tmp_path / "poetry.lock").write_text(lock, encoding="utf-8")
    assert engine_tools._declared_requirements(tmp_path, ["pyproject.toml"], "uv") == []
    assert python_prep._declared_requirements(tmp_path, ["pyproject.toml"], "uv", {}) == []
