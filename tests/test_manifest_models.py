"""What reaches modules.json when only the build tool supplies the unit."""
from daodan.core import modules
from test_codebase_map_modules_core import assert_no_invented_paths, build, by_id, edges


def test_model_workspace_scopes_and_gap_refresh(tmp_path):
    manifest, _ = build(tmp_path, {"go.work": "go 1.22\n", "a/a.go": "package a\n", "b/b.go": "package b\n"})
    record = {"inputs_digest": "same", "units": [
        {"root": name, "name": name, "kind": "go-module", "manifest": None, "depends_on": ["b"] if name == "a" else []}
        for name in ("a", "b")], "workspace": [{"tool": "go", "root": ".", "members": ["a", "b"]}]}
    graph = modules.sync_with_premap(manifest, record)
    assert_no_invented_paths(graph, manifest)
    assert ("a", "b") in edges(graph, "declares")
    assert by_id(graph)["a"]["registered_by"] == ["."]
    assert {dst for _, dst in edges(graph, "contains")} == {"a", "b"}
    assert modules.ensure_graph(manifest)["action"] == "completed"
    record["gaps"] = [{"kind": "model_failed", "detail": "build failed"}]
    changed = modules.sync_with_premap(manifest, record)
    assert any(g.get("cause") == "build failed" and g["remedy"] for g in changed["gaps"])


def test_two_targets_and_catalog_use_sites(tmp_path):
    manifest, _ = build(tmp_path, {"lib/a.csproj": "<Project/>", "lib/b.csproj": "<Project/>"})
    record = {"units": [{"root": "lib", "name": name, "kind": "dotnet-project", "manifest": f"lib/{name}.csproj"}
                        for name in ("a", "b")],
              "packages": [{"name": "Lib", "declared_in": "Directory.Packages.props", "used_in": ["lib/a.csproj#L3"]}]}
    graph = modules.sync_with_premap(manifest, record)
    assert by_id(graph)["a"]["external"] == ["Lib"]
    assert by_id(graph)["b"]["external"] == []
    assert by_id(graph)["b"]["evidence"] == [{"path": "lib/b.csproj", "line": None}]


def test_versions_follow_their_manifest_and_skip_mentions_in_comments(tmp_path):
    from daodan.core import premap
    manifest, _ = build(tmp_path, {
        "pyproject.toml": '# other>=9\n# requests>=0\n[project]\nname = "web"\ndependencies = ["requests>=2"]\n',
        "setup.cfg": "[metadata]\nname = web\n[options]\ninstall_requires =\n    other>=1\n",
    })
    record = premap.write(manifest, sources=(premap.module_graph,))
    assert {(p["name"], p["declared_in"], p["version"]) for p in record["packages"]} == {
        ("requests", "pyproject.toml#L5", ">=2"), ("other", "setup.cfg", ">=1")}


def test_two_literal_sites_leave_file_evidence_only(tmp_path):
    from daodan.core import premap
    manifest, _ = build(tmp_path, {"composer.json": '{"description": "vendor/pkg", "require": {"vendor/pkg": "1"}}'})
    [package] = premap.write(manifest, sources=(premap.module_graph,))["packages"]
    assert package["declared_in"] == "composer.json"


def test_a_partial_answer_and_a_failed_tool_reach_both_records(tmp_path):
    from types import SimpleNamespace
    from daodan.core import premap

    manifest, _ = build(tmp_path, {"dune-project": "(name test)", "main.py": "pass\n"})
    tool = SimpleNamespace(NAME="test-model", RANK="model", VERSION="1", run=lambda _: {"gaps": [
        {"kind": "model_failed", "detail": "configuration failed"},
        {"kind": "model_partial", "detail": "no lock file", "remedy": "Supply the lock file."},
    ]})
    record = premap.write(manifest, sources=(premap.module_graph, tool))
    graph = modules.sync_with_premap(manifest, record)
    for result in (record, graph):
        [failed] = [g for g in result["gaps"] if g["kind"] == "model_failed"]
        assert failed["cause"] == "configuration failed" and failed["remedy"]
        [partial] = [g for g in result["gaps"] if g["kind"] == "model_partial"]
        assert partial["cause"] == "no lock file" and partial["remedy"] == "Supply the lock file."
        [dune] = [g for g in result["gaps"] if g["kind"] == "manifest_partial"]
        assert dune["path"] == "dune-project" and dune["remedy"]


def test_a_rebuilt_graph_keeps_the_modules_only_the_model_states(tmp_path):
    from types import SimpleNamespace
    from daodan.core import premap

    import json
    declared = {"schema": modules.DECLARED_SCHEMA, "modules": [{
        "name": "Runner", "kind": "component", "responsibility": "Run", "members": ["a/a.go::Run"], "evidence": ["a/a.go"]}]}
    manifest, _ = build(tmp_path, {"go.work": "go 1.22\n", "a/a.go": "package a\n\nfunc Run() {}\n", "b/b.go": "package b\n",
                                   "codebase-modules.json": json.dumps(declared)})
    tool = SimpleNamespace(NAME="test-model", RANK="model", VERSION="1", run=lambda _: {"facts": {"units": [
        {"root": name, "name": name, "kind": "go-module", "manifest": None} for name in ("a", "b")]}})
    record = premap.write(manifest, sources=(premap.module_graph, tool))
    synced = modules.sync_with_premap(manifest, record)
    rebuilt = modules.write_graph(manifest)  # what a proposal, a forced build and a stale graph run
    assert {"a", "b"} <= set(by_id(rebuilt)) == set(by_id(synced))
    assert rebuilt["premap_digest"] == synced["premap_digest"] and "structure_only" not in rebuilt
    assert modules.graph_state(manifest) == {**modules.graph_state(manifest), "state": "fresh"}
    assert "structure_only" not in modules.graph_state(manifest)
    again = modules.write_graph(manifest)["changes"]  # compared after the edges, with the members' digests of the completion
    assert again["changed"] == [] and set(again["unchanged"]) == set(by_id(rebuilt))
