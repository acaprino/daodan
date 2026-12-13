"""Build declarations survive a missing scanner, changing models and the module projection."""
import json

import pytest

from daodan.core import app_view, modules, premap, snapshot, technologies


def project(tmp_path, files):
    root = tmp_path / "source"
    for path, content in files.items():
        file = root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content, encoding="utf-8")
    manifest = tmp_path / "map/manifest.sqlite"
    snapshot.read_project(root, manifest)
    return manifest


@pytest.mark.parametrize("locked", [False, True])
def test_conditional_requirements_survive_without_the_scanner(tmp_path, locked):
    manifest = project(tmp_path, {
        "pyproject.toml": """[project]
name = "app"
dependencies = [
    "demo==1 ; sys_platform == 'win32'",
    "demo>=2 ; sys_platform != 'win32'",
]
""",
        **({"uv.lock": "version = 1\n"} if locked else {}),
    })
    facts = premap.write(manifest, (premap.module_graph, premap.python_build, premap.uv))
    expected = {("==1", 'sys_platform == "win32"'), (">=2", 'sys_platform != "win32"')}
    assert {(p["version"], p.get("marker")) for p in facts["packages"]} == expected
    if locked:
        assert not facts["units"]
        assert any(g["kind"] == "model_not_run" for g in facts["gaps"])
    else:
        [module] = technologies.ensure(manifest, facts=facts)["units"]
        assert {(r["version"], r["marker"]) for r in app_view._dependencies(module)} == expected


def test_local_edges_do_not_remove_another_ecosystems_package():
    units = [
        {"name": "app", "kind": "npm-package", "root": ".", "manifest": "package.json",
         "depends_on": ["shared", "only-js"]},
        {"name": "shared", "kind": "python-project", "root": "py", "manifest": "py/pyproject.toml"},
        {"name": "only-js", "kind": "npm-package", "root": "js", "manifest": "js/package.json"},
    ]
    packages = [{"name": name, "ecosystem": "npm", "declared_in": "package.json"}
                for name in ("shared", "only-js", "only.js")]
    assert premap.module_graph.external_packages({"modules": [], "edges": []}, packages, units) == [
        packages[0], packages[2]]


def test_workspace_change_invalidates_the_projection_and_replaces_old_membership(tmp_path):
    manifest = project(tmp_path, {"go.work": "go 1.22\n", "a/main.go": "package a\n", "b/main.go": "package b\n"})
    facts = premap.write(manifest, (premap.module_graph,))
    facts["units"] = [{"name": name, "kind": "go-module", "root": name,
                       "depends_on": ["b" if name == "a" else "a"]} for name in ("a", "b")]
    facts["workspace"] = [{"tool": "go", "root": ".", "members": ["a"]}]
    technologies.ensure(manifest, facts=facts)
    facts["workspace"][0]["members"] = ["b"]
    assert technologies.state(manifest, facts=facts) == "stale"
    technologies.ensure(manifest, facts=facts)
    graph = modules.load_graph(modules.graph_name(manifest))
    assert {e["target"] for e in graph["edges"] if e["kind"] == "contains"} == {"b"}
    assert {(e["source"], e["target"]) for e in graph["edges"] if e["kind"] == "declares"} == {
        ("a", "b"), ("b", "a")}


def test_two_scopes_at_one_npm_site_keep_both_constraints_and_lines(tmp_path):
    manifest = project(tmp_path, {"index.js": "export const app = 1", "package.json": json.dumps({
        "name": "app", "devDependencies": {"lib": "^3"}, "peerDependencies": {"lib": ">=2"},
    }, indent=2)})
    facts = premap.write(manifest, (premap.npm_lock,))
    assert {(p["version"], p["declared_in"]) for p in facts["packages"]} == {
        ("^3", "package.json#L4"), (">=2", "package.json#L7")}
    [unit] = technologies.ensure(manifest, facts=facts)["units"]
    assert {p["version"] for p in unit["libraries"]} == {"^3", ">=2"}


def test_changed_premap_before_pipeline_sync_replaces_stale_structure(tmp_path):
    manifest = project(tmp_path, {"go.mod": "module example.com/a\n", "main.go": "package main\n"})
    facts = premap.write(manifest, (premap.module_graph,))
    modules.sync_with_premap(manifest, facts)
    facts["units"] = [{"kind": "go-module", "root": ".", "name": "example.com/a", "manifest": "go.mod"}]
    premap.path(manifest).write_text(json.dumps(facts), encoding="utf-8")
    assert modules.ensure_graph(manifest)["state"] == "fresh"
    graph = modules.load_graph(modules.graph_name(manifest))
    assert [m["kind"] for m in graph["modules"]] == ["go-module"]
