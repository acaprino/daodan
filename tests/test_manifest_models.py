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
