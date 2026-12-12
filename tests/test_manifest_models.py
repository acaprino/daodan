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
