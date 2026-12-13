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


def test_cargo_preserves_table_alias_and_target_without_claiming_a_resolution(tmp_path):
    manifest = project(tmp_path, {"Cargo.toml": """
[dependencies]
serde = "1"
[dev-dependencies]
old = { package = "serde", version = "=1.0.200" }
[target.'cfg(unix)'.build-dependencies]
serde = { version = ">=1.0.210" }
[workspace.dependencies]
member = { path = "member" }
"""})
    record = premap.write(manifest, (premap.module_graph, premap.cargo))
    assert not record["units"] and not record.get("package_graphs")
    assert {(p["name"], p["version"], p.get("group"), p.get("target"), p.get("alias"))
            for p in record["packages"]} == {
        ("serde", "1", "dependencies", None, None),
        ("serde", "=1.0.200", "dev-dependencies", None, "old"),
        ("serde", ">=1.0.210", "build-dependencies", "cfg(unix)", None),
    }


def test_condition_errors_leave_sibling_constraints_and_no_credentials(tmp_path):
    manifest = project(tmp_path, {"pyproject.toml": """[tool.poetry]
name = "app"
[tool.poetry.dependencies]
demo = [{version="^2", python=">=3.12"}, {version="~1", python="<3.12"}]
broken = {version="*", markers="python_version ???"}
remote = {git="https://u:do-not-export@example.org/project"}
"""})
    facts = premap.write(manifest, (premap.module_graph, premap.python_build))
    assert "packages" in facts, facts["gaps"]
    rows = [p for p in facts["packages"] if p["name"] == "demo"]
    assert len(rows) == 2 and len({p["marker"] for p in rows}) == 2
    assert any(g.get("cause") == "invalid Poetry constraint" for g in facts["gaps"])
    assert "do-not-export" not in json.dumps(facts)


def test_project_history_keeps_declaration_resolution_and_installation_separate(tmp_path):
    from contextlib import closing

    from daodan.core import project_file, project_rows
    from test_codebase_map_project_file import ANALYSIS, HASHES, _envelope

    def rows(version):
        envelope = _envelope()
        module = next(e for e in envelope["entities"] if e["ref"] == "module:core")
        module.update(libraries=[dict(ecosystem="pypi", name="demo", version=version, marker='sys_platform == "win32"',
                                     group="project.dependencies", path="pyproject.toml", line=4, sources=["reader@1"])],
                      resolved_libraries=[dict(ecosystem="pypi", name="demo", version="2", direct=True,
                                               path="uv.lock", sources=["uv@1"])],
                      installed_libraries=[dict(ecosystem="pypi", name="demo", version="1", source="venv")])
        return project_rows.from_envelope(envelope, HASHES)

    path = tmp_path / "demo.daodan"
    source = {"git_commit": "a" * 40}
    project_file.create(path, name="demo", source=source, analysis=ANALYSIS,
                        rows=project_rows.assign(rows(">=1"), {}), author="daodan")
    with closing(project_file.open_project(path, write=True)) as db:
        project_file.analyse(db, rows=rows(">=2"), hashes=HASHES, source=source, analysis=ANALYSIS, author="daodan")
        assert len(project_file.history(db)) == 2
        core = next(e for e in project_rows.to_envelope(db)["entities"] if e["ref"] == "module:core")
        assert core["libraries"][0]["version"] == ">=2"
        assert core["libraries"][0]["group"] == "project.dependencies"
        assert core["resolved_libraries"][0]["sources"] == ["uv@1"]
        assert core["installed_libraries"][0]["version"] == "1"
        assert len(app_view._dependencies(core)) == 3
