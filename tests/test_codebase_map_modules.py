"""Manifest readers and module contracts, independent of the benchmark corpus."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from daodan.core import modules, premap, snapshot
from daodan.core.premap import go
from daodan.core.snapshot_store import open_snapshot

FIXTURES = Path(__file__).with_name("fixtures") / "modules"
READERS = json.loads((FIXTURES / "readers.json").read_text(encoding="utf-8"))
REGRESSIONS = json.loads((FIXTURES / "regressions.json").read_text(encoding="utf-8"))


def build(tmp_path, files, *, ledger=()):
    project = tmp_path / "proj"
    for name, text in files.items():
        path = project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with open_snapshot(manifest) as store:
        graph = modules.derive(store, ledger=list(ledger))
    return project, manifest, graph


def relations(graph, kind):
    names = {m["id"]: m["name"] for m in graph["modules"]}
    return sorted([names[e["source"]], names[e["target"]]] for e in graph["edges"] if e["kind"] == kind)


def assert_case(graph, case):
    actual = [[m["name"], m["kind"], m["members"][0]["path"], m["external"]]
              for m in graph["modules"] if m["provenance"] == "build"]
    assert sorted(actual) == sorted(case["units"])
    assert relations(graph, "declares") == sorted(case["declares"])
    assert relations(graph, "contains") == sorted(case["contains"])


def go_record(manifest, edit, use=()):
    """Replay the JSON contracts of go mod/work edit and go list. No Go command runs in the test."""
    def runner(commands):
        results = []
        for command in commands:
            folder, argv = command["cwd"], command["argv"]
            if argv[1] == "mod":
                row = edit[folder]
            elif argv[1] == "work":
                row = {"Use": [{"DiskPath": path} for path in use]}
            elif argv[1:3] == ["list", "-m"]:
                row = {"Dir": str(Path("/project") / folder), "Path": edit[folder]["Module"]["Path"]}
            else:
                row = {} if argv[1] == "env" else None
            results.append({"returncode": 0, "root": "/project", "stderr": "",
                            "stdout": json.dumps(row) if row is not None else ""})
        return results

    return premap.write(manifest, sources=(go,), runner=runner)


def check_case(tmp_path, case):
    for directory in case.get("empty_dirs", ()):
        (tmp_path / "proj" / directory).mkdir(parents=True)
    _, manifest, graph = build(tmp_path, case["files"])
    if "model_manifests" in case:
        assert not any(m["provenance"] == "build" for m in graph["modules"])
        fast = premap.write(manifest, sources=(premap.module_graph,))
        gaps = [g for g in fast.get("gaps", []) if g["kind"] == "model_unit_missing"]
        assert sorted(g["path"] for g in gaps) == sorted(case["model_manifests"])
        assert all(g["cause"] and g["remedy"] for g in gaps)
    # Model fixtures are the input to the graph consumer, separate from the expected modules and edges.
    if "go_edit" in case:
        record = go_record(manifest, case["go_edit"], case.get("go_use", ()))
        assert all(premap.label(go) in unit["sources"] for unit in record["units"])
        graph = modules.sync_with_premap(manifest, record)
    elif "record" in case:
        graph = modules.sync_with_premap(manifest, case["record"])
    assert_case(graph, case)
    for directory in case.get("empty_dirs", ()):
        [unit] = [m for m in graph["modules"] if m["paths"] == [directory]]
        assert unit["files"] == []
    return graph


def test_every_registered_reader_has_a_case():
    paths = [Path(rel) for case in READERS.values() for rel in case["files"]]
    registrations = {*modules.READERS.values(), *modules.SUFFIX_READERS.values()}
    assert registrations == {modules.READERS.get(p.name) or modules.SUFFIX_READERS.get(p.suffix)
                             for p in paths if p.name in modules.READERS or p.suffix in modules.SUFFIX_READERS}


@pytest.mark.parametrize("reader", sorted(READERS))
def test_reader_manifest_units_dependencies_and_workspace(tmp_path, reader):
    case = READERS[reader]
    graph = check_case(tmp_path, case)
    assert all(m["status"] == "confirmed" for m in graph["modules"])
    assert sorted(g["path"] for g in graph["gaps"]) == sorted(case.get("partial", ()))
    assert all(g["kind"] == "manifest_partial" and g["detail"] and g["remedy"] for g in graph["gaps"])


@pytest.mark.parametrize("cause", sorted(REGRESSIONS))
def test_regression(tmp_path, cause):
    check_case(tmp_path, REGRESSIONS[cause])


def test_contract_record_and_evidence_are_bound_to_snapshot(tmp_path):
    _, manifest, graph = build(tmp_path, READERS["_composer"]["files"])
    assert graph["schema"] == modules.SCHEMA
    assert graph["binding"]["manifest"] == str(manifest.resolve())
    assert len(graph["binding"]["logical_digest"]) == 64
    required = {"id", "name", "kind", "provenance", "status", "members", "manifests", "evidence",
                "files", "paths", "external", "coverage", "gaps", "conflicts"}
    ids = {m["id"] for m in graph["modules"]}
    assert len(ids) == len(graph["modules"])
    with open_snapshot(manifest) as store:
        inventory = set(store.iter_paths())
        assert modules.derive(store, ledger=[]) == graph
    for record in graph["modules"]:
        assert required <= record.keys()
        assert record["provenance"] == "build"
        assert set(record["manifests"]) <= inventory
        assert set(record["files"]) <= inventory
        assert all(e["path"] in inventory for e in record["evidence"])
        assert record["coverage"]["files"] == len(record["files"])
    for edge in graph["edges"]:
        assert {edge["source"], edge["target"]} <= ids
        assert edge["evidence"]
        assert all(e["path"] in inventory for e in edge["evidence"])


def test_contract_provenances_stay_distinct(tmp_path):
    declared = {"name": "Declared", "kind": "component", "members": ["README.md"], "evidence": ["README.md"]}
    proposed = {**declared, "name": "Proposed"}
    _, manifest, graph = build(tmp_path, {
        "composer.json": '{"name":"Build"}', "README.md": "# Design\n",
        "codebase-modules.json": json.dumps({"schema": modules.DECLARED_SCHEMA, "modules": [declared]}),
    }, ledger=modules.validate_modules([proposed], source="test"))
    assert {m["name"]: (m["provenance"], m["status"]) for m in graph["modules"]} == {
        "Build": ("build", "confirmed"), "Declared": ("declared", "confirmed"), "Proposed": ("proposed", "inferred")}
    with open_snapshot(manifest) as store:
        assert modules.derive(store, ledger=modules.validate_modules([proposed], source="test")) == graph


def test_contract_directory_and_source_do_not_declare_module(tmp_path):
    """No folder becomes a module by its name or its README: code outside every build unit is the one implicit
    `source-tree` at the root (`docs/concepts/modules.md`, «What is not a module»)."""
    _, _, graph = build(tmp_path, {"feature/logic.py": "def run():\n    return 1\n", "README.md": "# A component\n"})
    [tree] = graph["modules"]
    assert (tree["provenance"], tree["kind"], tree["nature"], tree["named"]) == ("virtual", "source-tree", "virtual", False)
    assert [m["path"] for m in tree["members"]] == ["."]
    assert graph["edges"] == []


def test_contract_unknown_member_is_an_explicit_gap(tmp_path):
    proposal = {"name": "Unknown", "kind": "component", "members": ["missing.py"], "evidence": ["README.md"]}
    _, _, graph = build(tmp_path, {"README.md": "# Project\n"},
                        ledger=modules.validate_modules([proposal], source="test"))
    record, = graph["modules"]
    assert record["provenance"] == "proposed" and record["status"] == "incomplete"
    assert record["members"][0]["resolved"] is False
    assert record["gaps"] == [{"kind": "member_missing", "detail": "missing.py: absent from the tree"}]


@pytest.mark.parametrize("name,text", [("composer.json", "{"), ("pyproject.toml", "[project")])
def test_contract_unreadable_manifest_is_a_gap(tmp_path, name, text):
    _, _, graph = build(tmp_path, {name: text})
    assert graph["modules"] == []
    gap, = graph["gaps"]
    assert gap["kind"] == "manifest_unreadable" and gap["path"] == name and gap["detail"]
    assert gap["cause"] and gap["remedy"]


def test_contract_missing_workspace_path_is_a_gap(tmp_path):
    _, _, graph = build(tmp_path, {"deno.json": '{"name":"hub","workspace":["absent"]}'})
    assert [m["name"] for m in graph["modules"]] == ["hub"]
    assert graph["gaps"] == [{"kind": "member_missing", "path": "deno.json",
                               "detail": "workspace member absent: absent from the tree"}]


def test_contract_stale_manifest_is_rejected(tmp_path):
    project, manifest, _ = build(tmp_path, {"composer.json": '{"name":"before"}'})
    (project / "composer.json").write_text('{"name":"after"}', encoding="utf-8")
    with open_snapshot(manifest) as store, pytest.raises(modules.StaleSource, match="source changed"):
        modules.derive(store, ledger=[])


def test_contract_setup_py_is_read_without_execution(tmp_path):
    project, _, graph = build(tmp_path, {"setup.py": "from pathlib import Path\n"
        "Path(__file__).with_name('executed.txt').write_text('executed')\n"
        "from setuptools import setup\nsetup(name='static-name')\n"})
    assert [m["name"] for m in graph["modules"]] == ["static-name"]
    assert not (project / "executed.txt").exists()


def test_contract_a_unit_says_whether_a_file_names_it(tmp_path):
    _, _, graph = build(tmp_path, {"Gemfile": 'gem "rails"\n', "web/composer.json": '{"name":"web"}'})
    assert {m["name"]: m["named"] for m in graph["modules"]} == {"proj": False, "web": True}


def test_gradle_include_is_not_include_group(tmp_path):
    _, manifest, graph = build(tmp_path, {
        "settings.gradle.kts": 'pluginManagement { repositories { google { content { includeGroup("com.android") } } } }\n'
                               'include(":lib")\n',
        "lib/build.gradle.kts": ""})
    assert not relations(graph, "contains")
    graph = modules.sync_with_premap(manifest, {
        "units": [{"name": ":", "kind": "gradle-project", "root": ".", "manifest": None},
                  {"name": ":lib", "kind": "gradle-project", "root": "lib", "manifest": "lib/build.gradle.kts"}],
        "workspace": [{"tool": "gradle", "root": ".", "members": [".", "lib"], "manifest": "settings.gradle.kts"}]})
    assert relations(graph, "contains") == [["proj", "lib"]]
    assert graph["gaps"] == []


def test_regression_ambiguous_dependency_is_a_gap(tmp_path):
    _, _, graph = build(tmp_path, {"composer.json": '{"name":"app","require":{"acme/core":"1"}}',
        "left/composer.json": '{"name":"acme/core"}', "right/composer.json": '{"name":"acme/core"}'})
    app = next(m for m in graph["modules"] if m["name"] == "app")
    assert relations(graph, "declares") == []
    assert any(g["kind"] == "dependency_ambiguous" and "core" in g["detail"] for g in app["gaps"])


def test_path_dependency_without_a_unit_stays_a_declared_dependency(tmp_path):
    _, _, graph = build(tmp_path, {
        "pyproject.toml": '[project]\nname="app"\ndependencies=["proto-py","httpx"]\n'
                          '[tool.uv.sources]\nproto-py = { path = "libs/proto-py" }\n'})
    app, = graph["modules"]
    assert app["external"] == ["httpx", "proto-py"]
    assert app["gaps"] == [{"kind": "dependency_unresolved",
                            "detail": "proto-py -> libs/proto-py: no build unit there"}]


@pytest.mark.parametrize("manifest, text", [
    ("pyproject.toml", '[project]\nname="app"\ndependencies=["till"]\n'
                       '[tool.uv.sources]\ntill = { path = "ADDRESS" }\n'),
    ("pyproject.toml", '[tool.poetry]\nname="app"\n[tool.poetry.dependencies]\ntill = { path = "ADDRESS" }\n'),
    ("Pipfile", '[packages]\ntill = { path = "ADDRESS" }\n'),
    ("pubspec.yaml", "name: app\ndependencies:\n  till:\n    path: ADDRESS\n"),
    ("mix.exs", 'defmodule App.MixProject do\n  use Mix.Project\n  def project, do: [app: :app, deps: deps()]\n'
                '  defp deps, do: [{:till, path: "ADDRESS"}]\nend\n'),
    ("Package.swift", 'import PackageDescription\n'
                      'let package = Package(name: "app", dependencies: [.package(path: "ADDRESS")])\n'),
], ids=["uv", "Poetry", "Pipfile", "Pub", "Mix", "SwiftPM"])
def test_an_address_given_as_a_path_is_not_in_the_gap(tmp_path, manifest, text):
    """It can hold a password, and as a path it has lost the slash by which the mask knows an address."""
    _, _, graph = build(tmp_path, {manifest: text.replace("ADDRESS", "https://shop:s3cr3t@private.example.test/till")})
    app, = graph["modules"]
    assert app["gaps"] == [{"kind": "dependency_unresolved",
                            "detail": "till -> outside the project: no build unit there"}]


@pytest.mark.parametrize("manifest, text", [
    ("pyproject.toml", '[project]\nname="app"\n[tool.uv.workspace]\nmembers = ["MEMBER"]\n'),
    ("pnpm-workspace.yaml", "packages:\n  - MEMBER\n"),
    ("pubspec.yaml", "name: app\nworkspace:\n  - MEMBER\n"),
    ("composer.json", '{"name":"shop/app","repositories":[{"type":"path","url":"MEMBER"}]}'),
], ids=["uv", "pnpm", "Pub", "Composer"])
@pytest.mark.parametrize("member, said", [
    ("https://shop:s3cr3t@private.example.test/till", "outside the project: not a project-relative path"),
    ("git+ssh://shop:s3cr3t@private.example.test/till", "outside the project: not a project-relative path"),
    ("libs/till", "libs/till: absent from the tree"),
], ids=["address", "git address", "folder"])
def test_an_address_given_as_a_workspace_member_is_not_in_the_gap(tmp_path, manifest, text, member, said):
    """It can hold a password, and the mask knows the one of `https://` alone. A missing folder keeps its path."""
    files = {"package.json": '{"name":"app"}'} if manifest.startswith("pnpm") else {}
    _, _, graph = build(tmp_path, {**files, manifest: text.replace("MEMBER", member)})
    assert [gap for gap in graph["gaps"] if gap["kind"] == "member_missing"] == [
        {"kind": "member_missing", "path": manifest, "detail": f"workspace member {said}"}]


def test_only_the_perimeter_leaves_a_manifest_unread(tmp_path):
    """`tree_scope.DEPENDENCY_DIRS` keeps `node_modules/` out of the snapshot; a folder with the word in its name is
    the project's own, and its manifest is read."""
    _, _, graph = build(tmp_path, {"tools/node_modules-audit/project.json": '{"name":"audit"}',
                                   "node_modules/dep/project.json": '{"name":"dep"}'})
    assert [(m["name"], m["kind"]) for m in graph["modules"] if m["provenance"] == "build"] == [("audit", "nx-project")]


def test_colocated_builds_do_not_claim_exclusive_import_ownership(tmp_path):
    files = {"composer.json": '{"name":"web"}',
             "pyproject.toml": '[project]\nname="api"\n',
             "main.py": "from lib import run\n",
             "lib/pyproject.toml": '[project]\nname="library"\n',
             "lib/__init__.py": "def run():\n    return 1\n"}
    _, _, graph = build(tmp_path, files)
    assert relations(graph, "imports") == []
    assert any(g["kind"] == "ownership_ambiguous" and g["path"] == "." for g in graph["gaps"])


def test_nx_project_file_beside_package_json_is_one_unit(tmp_path):
    _, manifest, graph = build(tmp_path, {
        "libs/a/package.json": '{"name":"@acme/a"}', "libs/a/project.json": '{"name":"a"}',
        "libs/a/index.ts": 'import { b } from "../b/index";\nexport const a = b;\n',
        "libs/b/package.json": '{"name":"@acme/b"}', "libs/b/index.ts": "export const b = 1;\n"})
    assert [m["name"] for m in graph["modules"] if m["provenance"] == "build"] == ["a"]
    modules.sync_with_premap(manifest, {"units": [
        {"root": f"libs/{key}", "name": f"@acme/{key}", "kind": "npm-package", "manifest": f"libs/{key}/package.json"}
        for key in ("a", "b")]})
    assert modules.ensure_graph(manifest)["action"] == "completed"
    graph = modules.load_graph(modules.graph_name(manifest))
    left, = [m for m in graph["modules"] if m["members"][0]["path"] == "libs/a"]
    assert {"a", "@acme/a"} <= {left["name"], *left["aliases"]}
    assert relations(graph, "imports") == [[left["name"], "@acme/b"]]
    assert graph["gaps"] == []


def test_colocated_builds_remain_available_as_review_scope(tmp_path):
    proposal = {"name": "Feature", "kind": "component", "members": ["README.md"], "evidence": ["README.md"]}
    _, _, graph = build(tmp_path, {"composer.json": '{"name":"web"}',
        "pyproject.toml": '[project]\nname="api"\n', "README.md": "# Feature\n"},
        ledger=modules.validate_modules([proposal], source="test"))
    result = modules.query(graph, "Feature", state="fresh")
    assert {r["name"] for r in result["candidates"][0]["read_scope"] if r["relation"] == "owned_by"} == {"api", "web"}


@pytest.mark.parametrize("root_use", [".", "./", None], ids=["dot", "dot-slash", "not-included"])
def test_go_root_workspace_membership_is_explicit(tmp_path, root_use):
    members = f" {root_use}\n ./lib\n" if root_use else " ./lib\n"
    _, manifest, _ = build(tmp_path, {
        "go.work": f"go 1.22\nuse (\n{members})\n",
        "go.mod": "module example/app\nrequire (\n example/core v1.0.0\n)\n",
        "lib/go.mod": "module example/core\n",
    })
    response = go_record(manifest, {
        ".": {"Module": {"Path": "example/app"}, "Require": [{"Path": "example/core", "Version": "v1.0.0"}]},
        "lib": {"Module": {"Path": "example/core"}}}, [root_use, "./lib"] if root_use else ["./lib"])
    graph = modules.sync_with_premap(manifest, response)
    app = next(m for m in graph["modules"] if m["name"] == "example/app")
    assert relations(graph, "declares") == ([["example/app", "example/core"]] if root_use else [])
    assert app["external"] == ([] if root_use else ["example/core"])
    assert not any(e["source"] == e["target"] for e in graph["edges"])


def test_go_edit_supplies_requirements_independent_of_manifest_whitespace(tmp_path):
    _, manifest, _ = build(tmp_path, {
        "go.mod": "module example/app\nrequire\t(\n example/core v1.0.0\n)\n",
    })
    record = go_record(manifest, {".": {"Module": {"Path": "example/app"},
                                       "Require": [{"Path": "example/core", "Version": "v1.0.0"}]}})
    app, = modules.sync_with_premap(manifest, record)["modules"]
    assert app["external"] == ["example/core"]


def test_compose_modules_show_both_sides_of_each_declared_dependency_within_their_stack(tmp_path):
    text = "services:\n  web:\n    depends_on: [api]\n  api:\n    depends_on: [db]\n  db:\n    image: postgres:16\n"
    _, manifest, _ = build(tmp_path, {"compose.yaml": text, "second/compose.yaml": text, "main.py": "pass"})
    model = {"services": {"web": {"build": {"context": "."}, "depends_on": {"api": {}}},
                          "api": {"build": {"context": "."}, "depends_on": {"db": {}}},
                          "db": {"image": "postgres:16"}}}

    def runner(commands):
        return [{"returncode": 0, "stdout": "web\napi\ndb\n" if "--services" in cmd["argv"] else json.dumps(model),
                 "stderr": "", "root": "/work"} for cmd in commands]

    record = premap.write(manifest, sources=(premap.compose,), runner=runner)
    graph = modules.sync_with_premap(manifest, record)
    services = {m["id"]: m for m in graph["modules"] if m["kind"] == "compose-service"}
    assert len(services) == 6 and all(not m["files"] for m in services.values())
    assert relations(graph, "declares") == [["api", "db"], ["api", "db"], ["web", "api"], ["web", "api"]]
    apis = modules.query(graph, "api", state="fresh")["candidates"]
    assert len(apis) == 2
    for api in apis:
        assert {(r["direction"], services[r["module"]]["name"]) for r in api["relations"]} == {
            ("incoming", "web"), ("outgoing", "db")}
        for relation in api["relations"]:
            assert services[relation["module"]]["manifests"] == api["manifests"]
            assert relation["evidence"][0]["path"] == api["manifests"][0] and relation["evidence"][0]["line"]


def test_maven_dependency_uses_declared_project_group(tmp_path):
    _, manifest, _ = build(tmp_path, {
        "pom.xml": "<project><groupId>org.example</groupId><artifactId>app</artifactId>"
                   "<modules><module>core</module></modules><dependencies><dependency>"
                   "<groupId>${project.groupId}</groupId><artifactId>core</artifactId>"
                   "</dependency></dependencies></project>",
        "core/pom.xml": "<project><groupId>org.example</groupId><artifactId>core</artifactId></project>",
    })
    graph = modules.sync_with_premap(manifest, {"units": [
        {"name": "org.example:app", "kind": "maven-module", "root": ".", "manifest": "pom.xml",
         "depends_on": ["org.example:core"]},
        {"name": "org.example:core", "kind": "maven-module", "root": "core", "manifest": "core/pom.xml"}]})
    app = next(m for m in graph["modules"] if "pom.xml" in m["manifests"])
    assert relations(graph, "declares") == [["org.example-app", "org.example-core"]]
    assert app["external"] == []


MANIFEST_OF = {  # the manifest of a small module of each ecosystem, and the kind of its unit
    "maven": ("pom.xml", "<project/>\n", "maven-module"), "go": ("go.mod", "module example/app\n", "go-module"),
    "nuget": ("App.csproj", "<Project/>\n", "dotnet-project"), "npm": ("package.json", '{"name":"app"}\n', "npm-package"),
    "cargo": ("Cargo.toml", '[package]\nname = "app"\n', "cargo-crate"),
    "pypi": ("pyproject.toml", '[project]\nname = "app"\n', "python-project")}


@pytest.mark.parametrize("ecosystem, said, depends", [
    pytest.param("maven", {"role": "bom"}, False, id="BOM"),
    pytest.param("maven", {"role": "parent"}, False, id="parent pom"),
    pytest.param("nuget", {"group": "msbuild-sdks"}, False, id="MSBuild SDK"),
    pytest.param("go", {"group": "indirect"}, False, id="go indirect"),
    pytest.param("npm", {"group": "tools"}, False, id="mise tool"),
    # A tool that the manifest asks for among its dependencies stays one of them, also where only the build runs it.
    pytest.param("npm", {"group": "devDependencies"}, True, id="npm dev"),
    pytest.param("cargo", {"group": "build-dependencies"}, True, id="cargo build"),
    pytest.param("pypi", {"group": "build-system.requires"}, True, id="python build"),
    pytest.param("maven", {}, True, id="maven"), pytest.param("nuget", {}, True, id="nuget"),
    pytest.param("go", {}, True, id="go")])
def test_a_module_depends_on_the_packages_that_its_manifest_asks_for(tmp_path, ecosystem, said, depends):
    name, text, kind = MANIFEST_OF[ecosystem]
    _, manifest, _ = build(tmp_path, {f"app/{name}": text})
    graph = modules.sync_with_premap(manifest, {
        "units": [{"name": "app", "kind": kind, "root": "app", "manifest": f"app/{name}", "depends_on": []}],
        "packages": [{"ecosystem": ecosystem, "name": "example", "declared_in": f"app/{name}#L1", **said}]})
    app, = (module for module in graph["modules"] if f"app/{name}" in module["manifests"])
    assert (app["external"], app["dependencies"]) == ((["example"], ["example"]) if depends else ([], []))


def test_maven_profiles_require_the_effective_model(tmp_path):
    _, manifest, graph = build(tmp_path, REGRESSIONS["maven_inactive_profile"]["files"])
    assert not relations(graph, "contains")
    record = premap.write(manifest, sources=(premap.module_graph,))
    assert any(g["kind"] == "model_unit_missing" and g["path"] == "pom.xml" and g["remedy"]
               for g in record["gaps"])


def test_package_name_and_directory_alias_are_one_dependency_target(tmp_path):
    _, manifest, _ = build(tmp_path, {
        "package.json": '{"name":"app","dependencies":{"@acme/data":"workspace:*"},"workspaces":["acme-data"]}',
        "acme-data/package.json": '{"name":"@acme/data"}',
    })
    graph = modules.sync_with_premap(manifest, {"units": [
        {"name": "app", "kind": "npm-package", "root": ".", "manifest": "package.json",
         "depends_on": ["@acme/data", "acme-data"]},
        {"name": "@acme/data", "kind": "npm-package", "root": "acme-data", "manifest": "acme-data/package.json"}]})
    app = next(m for m in graph["modules"] if m["name"] == "app")
    assert relations(graph, "declares") == [["app", "@acme/data"]]
    assert app["external"] == []
    assert app["gaps"] == []


def test_workspace_registration_cites_its_declaring_manifest(tmp_path):
    _, _, graph = build(tmp_path, {
        "pnpm-workspace.yaml": "packages:\n  - 'libs/*'\n",
        "libs/core/project.json": '{"name":"core"}',
    })
    assert relations(graph, "contains") == [["proj", "core"]]
    registration, = [e for e in graph["edges"] if e["kind"] == "contains"]
    assert registration["evidence"] == [{"path": "pnpm-workspace.yaml", "line": 2}]
