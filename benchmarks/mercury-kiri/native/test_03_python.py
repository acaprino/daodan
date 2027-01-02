"""What pip and uv do with the requirements files that Daodan declares, and what reaches the security check.

The real cases run in Daodan's container, by hand on `windows-containers.yml`, one item per case:

    benchmarks/mercury-kiri/native/test_03_python.py::test_real_case[tqdm]

Each writes `<case>.log`, a JSON with four facts per requirements file, apart: `declared` (step 4), `resolved` (the
`uv pip compile` of the pre-map), `installed` (what pip's own report says that it would install because the file asks
for it: https://pip.pypa.io/en/stable/reference/installation-report/) and `checked` (step 9). It holds names, versions,
files and commits, never a command or an address. An item fails with the facts that do not agree (`differences`) or with
the commands whose answer is missing (`unproved`).
"""
from __future__ import annotations

import json
import os
import posixpath
import subprocess
import sys
import time
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tests"))
from real_build_tools import checkout_source  # noqa: E402

from daodan.core import (  # noqa: E402
    container_runner, pipeline, premap, snapshot, stack_analyser, stack_recognition, technologies)
from daodan.core.build_units import normalize_pypi_name as canonical  # noqa: E402
from daodan.core.premap import uv_pip  # noqa: E402
from daodan.security import scan  # noqa: E402

SMOKE = "DAODAN_PIP_REQUIREMENTS_SMOKE"
SOURCES = (premap.module_graph, premap.python_build, premap.requirements, premap.python_tests, premap.mercury_manifests,
           uv_pip, premap.stack_packages)
# `requested` in the report is a name that the file asks for, and not one that another package needs.
PIP = ["uv", "tool", "run", "--from", "pip", "pip", "install", "--dry-run", "--ignore-installed", "--quiet", "--report", "-", "-r"]
# A shop that keeps its lists in a hidden folder: `limits` only limits, as its one command shows, and the tests take the list
# of the shop as a limit. Its extra asks for `idna` too, and nobody resolves an extra: the one name is two rows of step 9.
SHOP = {"pyproject.toml": '[project]\nname = "shop"\nversion = "1"\noptional-dependencies.names = ["idna>=2"]\n\n'
                          '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n',
        "Makefile": "install:\n\tpip install -r .ops/requirements.txt -r .ops/requirements-test.txt\n",
        ".ops/requirements.txt": "-c limits-requirements.txt\nidna\n",
        ".ops/limits-requirements.txt": "idna==3.7\ncertifi==2024.7.4\n",
        ".ops/requirements-test.txt": "-c requirements.txt\npytest==8.3.4\n"}


def write_shop(project: Path) -> None:
    for rel, text in SHOP.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")
    for words in (("init", "-q"), ("add", ".")):
        subprocess.run(["git", *words], cwd=project, check=True, timeout=60, capture_output=True)


def file_of(command: dict) -> str:
    return posixpath.normpath(posixpath.join(command["cwd"], command["argv"][-1]))


def asked_by(report: dict, file: str) -> dict[str, dict]:
    """What step 9 says of the packages that one file asks for: another file can ask for the same name with its own answer."""
    rows = [row for row in report["components"]
            if row["ecosystem"] == "pypi" and any(one.get("path") == file for one in row["evidence"])]
    return {canonical(row["name"]): row for row in sorted(rows, key=lambda row: "version" in row)}


def reduce(facts: dict, report: dict, installs: dict[str, dict]) -> dict:
    """The four facts of each file, and where they do not agree. `installs` has pip's answer by requirements file."""
    files, differences = {}, []
    rows = [row for row in facts.get("packages", ()) if row["ecosystem"] == "pypi"]
    graphs = {graph["path"]: graph["nodes"] for graph in facts.get("package_graphs", ()) if graph["ecosystem"] == "pypi"}
    every = {canonical(row["name"]) for row in report["components"] if row["ecosystem"] == "pypi"}
    for file, answer in installs.items():
        checked = asked_by(report, file)
        held = json.loads(answer["stdout"]) if answer["returncode"] == 0 else None
        declared = {canonical(row["name"]): {key: row[key] for key in ("declared_in", "version", "marker", "sources") if key in row}
                    for row in rows if row["declared_in"].partition("#")[0] == file and not row.get("catalog")}
        nodes = graphs.get(file) or [{"dependencies": []}]
        resolved = {canonical(nodes[edge["to"]]["name"]): nodes[edge["to"]]["version"] for edge in nodes[0]["dependencies"]}
        installed = {}
        for one in (held or {}).get("install", ()):
            if one["requested"]:
                vcs = one["download_info"].get("vcs_info") or {}
                installed[canonical(one["metadata"]["name"])] = {
                    "version": one["metadata"]["version"], "direct": one["is_direct"],
                    **{key: vcs[key] for key in ("requested_revision", "commit_id") if key in vcs}}
        final = {name: {key: checked[name][key] for key in ("version", "requirement", "origin", "scope", "state")
                        if checked[name].get(key)} for name in declared if name in checked}
        files[file] = {"state": "ran" if held else "failed", "pip": (held or {}).get("pip_version"), "declared": declared,
                       "resolved": resolved, "installed": installed, "checked": final}
        if not held:
            continue
        differences += [f"pip installs {name} because {file} asks for it, step 4 does not declare it"
                        for name in installed if name not in declared]
        differences += [f"{file} declares {name}, pip does not install it for that"
                        for name, row in declared.items() if name not in installed and "marker" not in row]
        for name, one in installed.items():
            said = final.get(name, {})
            if one["direct"]:
                revision = one.get("requested_revision")  # only of a repository whose address says a branch, a tag or a commit
                if revision and revision in (said.get("version"), said.get("requirement")) or not said.get("origin"):
                    differences.append(f"step 9 takes {name}, from an address, for a release of the index")
            elif name in resolved and said.get("version") != resolved[name]:
                differences.append(f"step 9 checks {name} {said.get('version')}, uv resolved {resolved[name]}")
    limits = {canonical(row["name"]) for row in rows if row.get("catalog") == "constraints"}
    asked = {canonical(row["name"]) for row in rows if not row.get("catalog")}
    required = {canonical(node["name"]) for nodes in graphs.values() for node in nodes[1:]}
    differences += [f"step 9 checks {name}, which a constraint only limits" for name in sorted(limits - asked - required)
                    if name in every]
    return {"files": files, "limits": sorted(limits - asked), "differences": differences,
            "unproved": [f"pip on {file}" for file, said in files.items() if said["state"] != "ran"]
            + [f"uv on {file}" for file in files if file not in graphs]}


def measure(manifest: Path, run) -> tuple[dict, dict, dict]:
    """Steps 3, 4 and 9 on a snapshot, `run` being the container's runner, and pip on the files uv resolved."""
    seen = []

    def observed(commands, toolchains=(), refused=()):
        results = run(commands, toolchains=toolchains, refused=refused)
        if commands[0]["tool"] == uv_pip.NAME:
            seen.append((commands, toolchains))
        return results

    with pipeline.analysis_scope(manifest, allow_all_hosts=True):  # each public host, for this analysis alone
        stack_recognition.ensure(manifest)
        facts = premap.write(manifest, SOURCES, runner=observed)
        assert seen, [(gap["kind"], gap.get("path")) for gap in facts["gaps"]]
        [(commands, toolchains)] = seen
        answers = run([{**command, "argv": [*PIP, command["argv"][-1]]} for command in commands], toolchains=toolchains)
    report = scan.report(None, technologies.ensure(manifest, facts=facts), facts)
    return facts, report, {file_of(command): answer for command, answer in zip(commands, answers)}


@pytest.mark.skipif(os.environ.get(SMOKE) != "1", reason=f"set {SMOKE}=1 to run a real container")
@pytest.mark.parametrize("case", ["tqdm", "constraints"])
def test_real_case(tmp_path, case):
    project, manifest, began, commit = tmp_path / "project", tmp_path / "map" / "manifest.sqlite", time.monotonic(), None
    if case == "constraints":
        write_shop(project)
    else:
        source = json.loads((REPO / "examples" / case / "source.json").read_text(encoding="utf-8"))
        commit = source["commit"]
        checkout_source(project, source)
    snapshot.read_project(project, manifest)
    facts, report, installs = measure(manifest, container_runner.runner(manifest))
    result = {"case": case, "commit": commit, "analyser": stack_analyser.VERSION, "uv": uv_pip.VERSION,
              "tests": [{key: one.get(key) for key in ("root", "runner", "deps")} for one in facts.get("tests", ())],
              "gaps": sorted({(gap["kind"], gap.get("path") or "") for gap in facts["gaps"]}),
              **reduce(facts, report, installs), "seconds": round(time.monotonic() - began)}
    (tmp_path / f"{case}.log").write_text(json.dumps(result, indent=1, sort_keys=True), encoding="utf-8")
    assert not result["differences"] and not result["unproved"], (result["differences"], result["unproved"])


# The same path on the made-up shop, with the two programs' answers written here: no container, no network.

UV = {".ops/requirements.txt": "idna==3.7\n    # via -r .ops/requirements.txt\n    # from https://pypi.org/simple\n",
      ".ops/requirements-test.txt": "iniconfig==2.0.0\n    # via pytest\npytest==8.3.4\n    # via -r .ops/requirements-test.txt\n"}


def installation(*rows, **vcs) -> dict:
    return {"returncode": 0, "stderr": "", "stdout": json.dumps({"version": "1", "pip_version": "1.0", "install": [
        {"metadata": {"name": name, "version": version}, "requested": requested, "is_direct": name in vcs,
         "download_info": {"vcs_info": vcs[name]} if name in vcs else {}} for name, version, requested in rows]})}


ASKED = {".ops/requirements.txt": installation(("idna", "3.7", True)),
         ".ops/requirements-test.txt": installation(("pytest", "8.3.4", True), ("iniconfig", "2.0.0", False))}


@pytest.fixture(scope="module")
def shop(tmp_path_factory):
    place = tmp_path_factory.mktemp("shop")
    project, manifest = place / "project", place / "map" / "manifest.sqlite"
    write_shop(project)
    snapshot.read_project(project, manifest)

    def run(commands, toolchains=(), refused=()):
        answers = UV if commands[0]["argv"][:3] == uv_pip.COMPILE[:3] else ASKED
        return [answers[file_of(command)] if answers is ASKED else
                {"returncode": 0, "stdout": answers[file_of(command)], "stderr": "", "root": "/work"} for command in commands]

    return measure(manifest, run)


def test_the_four_facts_of_a_hidden_folder_agree(shop):
    facts, report, installs = shop
    result = reduce(facts, report, installs)
    assert (result["differences"], result["unproved"], result["limits"]) == ([], [], ["certifi"])
    test = result["files"][".ops/requirements-test.txt"]
    assert (list(test["declared"]), test["resolved"], list(test["installed"])) == (["pytest"], {"pytest": "8.3.4"}, ["pytest"])
    assert result["files"][".ops/requirements.txt"]["checked"]["idna"]["version"] == "3.7"
    assert [(one["root"], one["deps"]["declared_in"]) for one in facts["tests"]] == [(".", ".ops/requirements-test.txt")]


@pytest.mark.parametrize("answer,difference", [
    (installation(("idna", "3.7", True), ("certifi", "1", True)), "pip installs certifi"),
    (installation(), "declares idna, pip does not install it"),
    (installation(("idna", "3.7", True), idna={"requested_revision": "master"}), "for a release of the index"),
], ids=["undeclared", "not installed", "address"])
def test_a_fact_that_does_not_agree_is_a_difference(shop, answer, difference):
    facts, report, installs = shop
    assert any(difference in one for one in reduce(facts, report, {**installs, ".ops/requirements.txt": answer})["differences"])


@pytest.mark.parametrize("vcs,version,differs", [
    ({}, None, False), ({"commit_id": "0" * 40}, None, False),
    ({"requested_revision": "main", "commit_id": "0" * 40}, None, False),
    ({"requested_revision": "main", "commit_id": "0" * 40}, "main", True),
], ids=["an archive", "a repository", "its branch", "its branch as a version"])
def test_an_address_agrees_unless_its_revision_is_taken_for_a_version(vcs, version, differs):
    """pip's report has no revision for an archive, nor for a repository whose address says none."""
    facts = {"packages": [{"ecosystem": "pypi", "name": "bolt", "declared_in": "requirements.txt#L1"}], "package_graphs": [
        {"ecosystem": "pypi", "path": "requirements.txt", "nodes": [
            {"name": ".", "version": None, "dependencies": [{"to": 1}]}, {"name": "bolt", "version": "1.2", "dependencies": []}]}]}
    report = {"components": [{"ecosystem": "pypi", "name": "bolt", "origin": "https://files.example.com", "version": version,
                              "state": "unsupported_source", "evidence": [{"path": "requirements.txt"}]}]}
    result = reduce(facts, report, {"requirements.txt": installation(("bolt", "1.2", True), bolt=vcs)})
    assert result["files"]["requirements.txt"]["checked"]["bolt"]["origin"] == "https://files.example.com"
    assert result["differences"] == (["step 9 takes bolt, from an address, for a release of the index"] if differs else [])


def test_a_command_that_failed_proves_nothing(shop):
    facts, report, installs = shop
    failed = {"returncode": 1, "stdout": "", "stderr": "ERROR: no matching distribution at https://x"}
    result = reduce({**facts, "package_graphs": []}, report, {**installs, ".ops/requirements.txt": failed})
    assert result["unproved"] == ["pip on .ops/requirements.txt", *(f"uv on {file}" for file in installs)]
    assert "https" not in json.dumps(result["files"][".ops/requirements.txt"])
