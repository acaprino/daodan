"""pip's requirements files: uv's resolution of a unit's files (`uv pip compile`) as a package graph, and every
requirements file the pre-map names in the analyzer's environment and in the dynamic step's restore.

The answer here is in the shape uv 0.11 prints it (`uv_pip.COMPILE`); the run on a real
project is on Modal (`tests/test_real_package_build_tools.py`).
"""
from __future__ import annotations

from pathlib import Path

import pytest

from daodan.core import engine_tools, premap, preparation, snapshot
from daodan.core.indexers import python
from daodan.core.premap import requirements, uv_pip

# `-e ./lib`: an unnamed line, whose `via` is its own; `-c constraints.txt` constrains and requires nothing
COMPILED = ("certifi==2026.11.20\n    # via requests\nflask==3.1.0\n    # via -r requirements/base.txt\n"
            "-e ./lib\n    # via requests\n"
            "idna==3.21\n    # via\n    #   -c constraints.txt\n    #   requests\n    #   yarl\nrequests==2.32.3\n"
            "    # via -r requirements/base.txt\npytest==8.3.2\n    # via -r requirements-dev.txt\n"
            "yarl==1.18.0\n    # via requests[socks]\n")


def project(tmp_path: Path, files: dict) -> Path:
    root = tmp_path / "proj"
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8", newline="\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    return manifest


def test_uv_resolves_the_files_pip_is_given_and_its_via_lines_are_the_edges(tmp_path):
    manifest = project(tmp_path, {"requirements/base.txt": "flask\nrequests\n",
                                  "requirements-dev.txt": "-r requirements/base.txt\npytest\n",
                                  "constraints.txt": "idna<4\n", "requirements.txt": "-r requirements/base.txt\n"
                                                                                     "-c constraints.txt\n",
                                  # pip-tools' layered `.in`: constrained by the lock pip is still given
                                  "requirements/prod.in": "flask\n",
                                  "requirements/prod.txt": "# pip-compile --output-file=prod.txt prod.in\nflask==3.1.0\n",
                                  "requirements/dev.in": "-c prod.txt\npytest\n"})
    asked = []

    def run(commands, **_):
        asked.extend(commands)
        return [{"returncode": 0, "stdout": COMPILED, "stderr": "", "root": "/work"} for _ in commands]

    record = premap.write(manifest, sources=(requirements, uv_pip), runner=run)
    assert [(c["cwd"], c["argv"]) for c in asked] == [(".", [*uv_pip.COMPILE, "requirements-dev.txt"]),
                                                       (".", [*uv_pip.COMPILE, "requirements.txt"]),
                                                       (".", [*uv_pip.COMPILE, "requirements/prod.txt"])]  # one at a time
    graph, _, _ = record["package_graphs"]
    assert (graph["ecosystem"], graph["path"]) == ("pypi", "requirements-dev.txt")
    nodes = graph["nodes"]
    assert nodes[0]["manifest"] == "requirements-dev.txt"
    edges = {(nodes[i]["name"] if i else "unit", nodes[e["to"]]["name"]) for i, node in enumerate(nodes)
             for e in node["dependencies"]}
    assert edges == {("unit", "flask"), ("unit", "requests"), ("unit", "pytest"), ("requests", "certifi"),
                     ("requests", "idna"), ("yarl", "idna"), ("requests", "yarl")}
    assert [(node["name"], node["version"]) for node in nodes[1:3]] == [("certifi", "2026.11.20"), ("flask", "3.1.0")]


def test_uv_resolves_the_own_list_of_a_folder_also_when_its_tests_take_it_as_a_limit(tmp_path):
    """A file that only limits is in no unit, so uv is not asked for it; the folder's `requirements.txt` is."""
    manifest = project(tmp_path, {"requirements.txt": "flask==3.0.0\n", "requirements/limits.txt": "idna<4\n",
                                  "requirements-dev.txt": "-c requirements.txt\n-c requirements/limits.txt\npytest\n"})
    asked = []

    def run(commands, **_):
        asked.extend(commands)
        return [{"returncode": 0, "stdout": "", "stderr": "", "root": "/work"} for _ in commands]

    premap.write(manifest, sources=(requirements, uv_pip), runner=run)
    assert [(c["cwd"], c["argv"][-1]) for c in asked] == [(".", "requirements-dev.txt"), (".", "requirements.txt")]


def test_a_resolution_that_fails_is_a_model_failed_gap_with_uv_s_words(tmp_path):
    manifest = project(tmp_path, {"requirements.txt": "nosuchpackage==9\n"})
    record = premap.write(manifest, sources=(requirements, uv_pip), runner=lambda commands, **_: [
        {"returncode": 1, "stdout": "", "stderr": "  x No solution found when resolving dependencies", "root": "/work"}
        for _ in commands])
    [declared] = record["packages"]
    assert (declared["name"], declared["version"], declared["declared_in"]) == ("nosuchpackage", "==9", "requirements.txt#L1")
    assert "package_graphs" not in record
    [gap] = [g for g in record["gaps"] if g["kind"] == "model_failed"]
    assert gap["path"] == "." and "No solution" in gap["detail"]


def test_uv_says_where_it_took_each_package_from(tmp_path):
    """The index of each package, and the URL of one that a requirement or a dependency names, which has no version."""
    manifest = project(tmp_path, {"requirements.txt": "-r base.txt\nrequests\n", "base.txt": "corp-lib\nidna\n"})
    compiled = ("corp-lib==1.0\n    # via -r base.txt\n    # from https://user:token@corp.example/simple\n"
                "idna==3.21\n    # via\n    #   -r base.txt\n    #   requests\n    # from https://pypi.org/simple\n"
                "requests==2.32.3\n    # via -r requirements.txt\n    # from https://pypi.org/simple\n"
                "tool @ git+https://git.example/tool.git@0123456789012345678901234567890123456789\n    # via corp-lib\n")
    record = premap.write(manifest, sources=(requirements, uv_pip), runner=lambda commands, **_: [
        {"returncode": 0, "stdout": compiled, "stderr": "", "root": "/work"} for _ in commands])
    [graph] = record["package_graphs"]
    assert [(node["name"], node["version"]) for node in graph["nodes"][1:]] == [
        ("corp-lib", "1.0"), ("idna", "3.21"), ("requests", "2.32.3"), ("tool", None)]
    assert {row["path"]: row["origins"] for row in record["package_origins"]} == {
        "requirements.txt": {"==": "https://pypi.org", "corp-lib": "https://corp.example", "tool": "https://git.example"},
        "base.txt": {"corp-lib": "https://corp.example", "idna": "https://pypi.org"}}
    assert "token" not in str(record)


def test_a_parent_whose_name_starts_with_via_keeps_its_edge():
    nodes = uv_pip._graph("grpclib==0.4.7\n    # via\n    #   viam-sdk\n    #   other\nother==1\n    # via -r requirements.txt\n"
                          "viam-sdk==0.1\n    # via -r requirements.txt\n", "requirements.txt")
    edges = {(nodes[i]["name"], nodes[e["to"]]["name"]) for i, node in enumerate(nodes) if i for e in node["dependencies"]}
    assert edges == {("viam-sdk", "grpclib"), ("other", "grpclib")}


def test_nested_includes_are_read_to_the_last_and_one_the_snapshot_lacks_is_a_gap(tmp_path):
    manifest = project(tmp_path, {"requirements.txt": "-r base.txt\nflask\n",
                                  "base.txt": "-r common.txt\n-r gone.txt\nrequests\n", "common.txt": "django==4.2\n"})
    record = premap.write(manifest, sources=(requirements,))
    assert {(p["name"], p["declared_in"]) for p in record["packages"]} == {
        ("flask", "requirements.txt#L2"), ("requests", "base.txt#L3"), ("django", "common.txt#L1")}
    [unit] = record["units"]
    assert unit["config"]["requirements"] == ["base.txt", "common.txt", "requirements.txt"]
    [gap] = [g for g in record["gaps"] if g["kind"] == "manifest_partial"]
    assert gap["path"] == "base.txt" and "-r gone.txt" in gap["detail"] and gap["remedy"]


def test_an_included_in_file_beside_the_others_is_read_and_a_url_include_is_named_by_its_origin(tmp_path):
    manifest = project(tmp_path, {"requirements.txt": "-r https://deploy:ghp_SECRET123@git.example.com/reqs.txt\n"
                                                      "flask\n"})
    (tmp_path / "proj" / "requirements.in").write_text("-r base.in\nrequests\n", encoding="utf-8")
    (tmp_path / "proj" / "base.in").write_text("django==4.2\n", encoding="utf-8")
    record = premap.write(manifest, sources=(requirements,))
    assert ("django", "base.in#L1") in {(p["name"], p["declared_in"]) for p in record["packages"]}
    assert "base.in" in record["units"][0]["config"]["requirements"]
    [gap] = [g for g in record["gaps"] if g["kind"] == "manifest_partial"]
    assert gap["path"] == "requirements.txt" and "https://git.example.com" in gap["detail"]
    assert "ghp_SECRET123" not in str(record["gaps"]) and "deploy" not in str(record["gaps"])


def test_a_linked_requirements_in_is_its_own_gap_and_the_other_files_are_read_and_resolved(tmp_path):
    shared = tmp_path / "shared" / "requirements.in"
    shared.parent.mkdir()
    shared.write_text("django==4.2\n", encoding="utf-8")
    (tmp_path / "proj" / "svc").mkdir(parents=True)
    (tmp_path / "proj" / "svc" / "requirements.in").symlink_to(shared)
    manifest = project(tmp_path, {"requirements.txt": "flask\n", "svc/requirements.txt": "requests\n"})
    asked = []

    def run(commands, **_):
        asked.extend(commands)
        return [{"returncode": 0, "stdout": "", "stderr": "", "root": "/work"} for _ in commands]

    record = premap.write(manifest, sources=(requirements, uv_pip), runner=run)
    assert not [g for g in record["gaps"] if g["kind"] == "source_failed"]
    assert sorted(p["name"] for p in record["packages"]) == ["flask", "requests"]
    [gap] = [g for g in record["gaps"] if g["kind"] == "manifest_unreadable"]
    assert gap["path"] == "svc/requirements.in" and gap["remedy"] and str(tmp_path) not in str(gap)  # no host path
    assert [(c["cwd"], c["argv"][-1]) for c in asked] == [(".", "requirements.txt"), ("svc", "requirements.txt")]


def test_uv_sites_stay_within_the_units_recorded_requirements():
    nodes = uv_pip._graph("one==1\n    # via -r ../other/requirements.txt\n"
                          "two==2\n    # via\n    #   -r /work/api/requirements/base.txt\n    #   -r requirements.txt\n",
                          "api/requirements.txt", cwd="api", root="/work", members={"api/requirements/base.txt"})
    assert nodes[1]["requested_in"] == []
    assert nodes[2]["requested_in"] == ["api/requirements/base.txt", "api/requirements.txt"]


@pytest.mark.parametrize("root", ["api", "."])
def test_included_requirements_keep_their_site_and_share_the_indexers_environment(tmp_path, root):
    from daodan.core import app_view, technologies
    from daodan.security import scan

    manifest = project(tmp_path, {"api/requirements.txt": "-r requirements/base.txt\n",
                                  "api/requirements/base.txt": "idna>=3\n"})
    facts = premap.write(manifest, sources=(requirements, uv_pip), runner=lambda commands, **_: [
        {"returncode": 0, "stdout": "idna==3.10\n    # via -r requirements/base.txt\n", "root": "/work"}
        for _ in commands])
    if root == ".":
        facts["workspace"] = [{"tool": "uv", "root": "."}]
    unit = {"id": "api", "name": "api", "kind": "python-project", "provenance": "build",
            "paths": ["api"], "ecosystems": ["python"], "manifests": ["api/requirements.txt"]}
    record = technologies.derive(manifest, {"entries": []}, facts,
                                 recognized={"found": [], "ran": ["stack-analyser"], "inputs_digest": "stack",
                                             "gaps": [], "checkers": []},
                                 inputs=("digest", "project", ".", {"modules": [unit]}))
    [module] = record["units"]
    [resolution] = module["resolved_libraries"]
    assert resolution["declared_in"] == "api/requirements.txt"
    assert resolution["requested_in"] == ["api/requirements/base.txt"]
    [row] = app_view._dependencies(module)
    assert (row["source"], row["resolved_version"]) == ("api/requirements/base.txt:1", "3.10")
    assert not scan.report(None, record, facts)["unresolved"]

    environment = {"source": "indexer", "packages": {root: {"idna": "3.11"}}}
    if root == ".":
        environment["packages"][root]["sibling-only"] = "1.0"
    module["installed_libraries"] = technologies.python_installed(unit, environment, module)
    [row] = app_view._dependencies(module)
    assert (row["version"], row["resolved_version"], row["installed_version"]) == (">=3", "3.10", "3.11")
    module.pop("resolved_libraries")
    assert not scan.report(None, record, {**facts, "package_graphs": []}, environment)["unresolved"]


def test_a_new_resolution_of_the_same_requirements_invalidates_the_edges_and_the_index(tmp_path, monkeypatch):
    """Replay uv and SCIP. A second package first appears in the index, outside the requirements graph."""
    from contextlib import nullcontext
    from daodan.core import container, edge_view, engine_pass
    from test_codebase_map_code_graph import document, occurrence

    manifest = project(tmp_path, {"requirements.txt": "idna>=3\n", "app.py":
                                 "import idna, requests\nidna.encode('example.org')\nrequests.get('https://example.org')\n"})
    spec = next(spec for spec in engine_pass.ENGINES if spec.indexer == "python")
    runs = []

    def index(root, work, **options):
        runs.append(version)
        path = work / "scip-python-0.scip"
        path.write_bytes(document("app.py", [
            occurrence(2, 5, 11, f"scip-python python idna {version} `idna.core`/encode()."),
            occurrence(3, 9, 12, "scip-python python requests 2.32.3 `requests.api`/get().")]))
        return {"indexes": [[str(path), ""]], "runs": [], "indexer": {"name": python.NAME, "version": python.VERSION}}

    monkeypatch.setattr(container, "lease", lambda engine=None: nullcontext("fixture"))
    monkeypatch.setattr(python, "index", index)
    monkeypatch.setattr(premap, "SOURCES", (requirements, uv_pip))
    for version in ("3.10", "3.10", "3.11"):
        facts = premap.write(manifest, sources=(requirements, uv_pip), runner=lambda commands, **_: [
            {"returncode": 0, "stdout": f"idna=={version}\n    # via -r requirements.txt\n", "stderr": "", "root": "/work"}
            for _ in commands])
        assert facts["package_graphs"][0]["nodes"][1]["version"] == version
        if runs:
            previous = edge_view.load_edge_view(manifest)["references"]
            assert any(ref.get("external") for ref in previous) == (runs[-1] == version)
        report = engine_pass.index_stage(spec, manifest, tmp_path / "proj")
        assert report["available"], report
        refs = edge_view.load_edge_view(manifest)["references"]
        assert {ref["external"]["package"]: ref["external"]["version"] for ref in refs if ref.get("external")} == {
            "idna": version, "requests": "2.32.3"}
        [declared] = premap.load_record(manifest)["packages"]
        assert (declared["name"], declared["version"]) == ("idna", ">=3")
    assert runs == ["3.10", "3.11"]


def test_every_requirements_file_the_pre_map_names_is_read_and_restored(tmp_path):
    for rel in ("requirements/base.txt", "requirements-dev.txt", "requirements.in", "setup.py"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text("x\n", encoding="utf-8")
    names = ["requirements/base.txt", "requirements-dev.txt", "requirements.in", "setup.py"]
    assert engine_tools.python_manifests(tmp_path, names) == ["requirements-dev.txt", "requirements/base.txt",
                                                               "setup.py"]
    line = preparation.restore("pip", ["."])
    # the root file, the project's own dependencies, always; every other requirements file beside it
    assert 'set -- -r "$r"; for x in *requirements*.txt requirements/*.txt' in line and '"$@" --overrides' in line


def test_python_index_uses_pips_parsed_requirements_without_reading_the_files_again(tmp_path, monkeypatch):
    manifest = project(tmp_path, {
        "requirements.txt": (
            "httpx[socks]==0.27 ; python_version >= '3.10' \\\n    --hash=sha256:abc\n"
            "attrs==24.2.0 --hash=sha256:def  # pinned\n"
            "-r dev.txt\n-r local.txt\n-c constraints.txt\n--extra-index-url https://example.org/simple\n"
            "-e ./local\n./local\nlocal @ file:../local\n"
            "direct @ https://example.org/direct.whl\ngit+https://example.org/tool.git#egg=tool\n"
            "invalid requirement!\n"),
        "dev.txt": "pytest~=8.0\nattrs==24.2.0\n",
        "local.txt": "-e ./local\nhttps://example.org/other-1.0-py3-none-any.whl\n",
        "constraints.txt": "idna==3.10\n",
    })
    record = premap.write(manifest, sources=(requirements,))
    [unit] = premap.python_runs(record)
    monkeypatch.setattr(requirements, "read", lambda text: pytest.fail("requirements parsed twice"))
    inputs, gaps = python._unit_manifests(tmp_path / "proj", unit)
    assert not gaps
    assert inputs == {"manifests": [], "requirements": [
        "attrs==24.2.0", 'httpx[socks]==0.27; python_version >= "3.10"', "pytest~=8.0"]}
