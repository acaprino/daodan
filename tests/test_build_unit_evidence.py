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


def _fork_packages(*declarations):
    """The packages the stack step keeps from Stack Analyzer's sited declarations (`stack_recognition._package`)."""
    from daodan.core import stack_recognition

    packages = []
    files = {item["path"] for item in declarations}
    stack_recognition.found({"childs": [], "declarations": [{"source": "stack-analyser", **item} for item in declarations]},
                            {"entries": []}, files, (), packages=packages)
    return packages


def test_cargo_tables_target_alias_and_inheritance_come_from_the_fork_with_their_lines():
    rows = _fork_packages(
        {"type": "rust", "name": "serde", "path": "Cargo.toml", "version": "1", "group": "dependencies", "line": 2},
        {"type": "rust", "name": "serde", "path": "Cargo.toml", "version": "=1.0.200", "group": "dev-dependencies",
         "alias": "old", "line": 4},
        {"type": "rust", "name": "serde", "path": "Cargo.toml", "version": ">=1.0.210", "group": "build-dependencies",
         "target": "cfg(unix)", "line": 6},
        {"type": "rust", "name": "serde", "path": "app/Cargo.toml", "group": "dependencies", "inherited": True, "line": 3},
        {"type": "rust", "name": "bad", "path": "Cargo.toml", "inherited": "yes"},
        {"type": "rust", "name": "bad", "path": "Cargo.toml", "group": ["dependencies"]},
    )
    assert {(p["declared_in"], p.get("version"), p.get("group"), p.get("target"), p.get("alias"), p.get("inherited"))
            for p in rows} == {
        ("Cargo.toml#L2", "1", "dependencies", None, None, None),
        ("Cargo.toml#L4", "=1.0.200", "dev-dependencies", None, "old", None),
        ("Cargo.toml#L6", ">=1.0.210", "build-dependencies", "cfg(unix)", None, None),
        ("app/Cargo.toml#L3", None, "dependencies", None, None, True),
    }


def test_an_imported_bom_keeps_its_role_in_step_3_and_leaves_when_it_is_a_unit_of_the_project():
    """What a BOM is, a list of versions and no dependency, comes from Mercury with the import. One that a module of the
    same reactor is, the project's own list, is no external package where the model names that module."""
    rows = _fork_packages({"type": "maven", "name": "org.invented:platform-bom", "path": "app/pom.xml", "version": "7",
                           "role": "bom"},
                          {"type": "maven", "name": "com.acme:shop-bom", "path": "app/pom.xml", "version": "1", "role": "bom"},
                          {"type": "maven", "name": "org.invented:core", "path": "app/pom.xml"},
                          {"type": "maven", "name": "bad", "path": "app/pom.xml", "role": ["bom"]})
    assert [(p["name"], p.get("role")) for p in rows] == [
        ("org.invented:platform-bom", "bom"), ("com.acme:shop-bom", "bom"), ("org.invented:core", None)]
    units = [{"name": f"com.acme:{name}", "kind": "maven-module", "root": name, "manifest": f"{name}/pom.xml",
              "depends_on": []} for name in ("app", "shop-bom")]
    graph = {"modules": [], "edges": []}
    assert [p["name"] for p in premap.module_graph.external_packages(graph, rows, units)] == [
        "org.invented:platform-bom", "org.invented:core"]
    assert premap.module_graph.external_packages(graph, rows) == rows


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
    assert not any(p["name"] == "broken" for p in facts["packages"])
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


def test_conditional_path_does_not_replace_a_registry_alternative(tmp_path):
    manifest = project(tmp_path, {
        "pyproject.toml": """[tool.poetry]
name = "app"
[tool.poetry.dependencies]
demo = [{path="demo", python="<3.12"}, {version="^2", python=">=3.12"}]
""",
        "demo/pyproject.toml": '[project]\nname="demo"\n',
    })
    facts = premap.write(manifest, (premap.module_graph, premap.python_build))
    assert facts["units"][0]["depends_on"] == ["demo"]
    [remote] = facts["packages"]
    assert remote["version"] == "^2" and "3.12" in remote["marker"]


def test_npm_lock_cannot_settle_two_requests_by_name(tmp_path):
    manifest = project(tmp_path, {
        "index.js": "export const app = 1",
        "package.json": '{"name":"app","devDependencies":{"lib":"^3"},"peerDependencies":{"lib":"^2"}}',
        "package-lock.json": '{"lockfileVersion":3,"packages":{"node_modules/lib":{"version":"3.1.0"}}}',
    })
    facts = premap.write(manifest, (premap.npm_lock,))
    [unit] = technologies.ensure(manifest, facts=facts)["units"]
    rows = app_view._dependencies(unit)
    assert sorted(row["state"] for row in rows) == ["declared", "declared", "resolved"]
    assert [r["resolved_version"] for r in rows if r["state"] == "resolved"] == ["3.1.0"]


def test_alias_resolves_to_the_package_named_by_npm_with_its_source(tmp_path, real_stack):
    manifest = project(tmp_path, {
        "index.js": "export const app = 1",
        "package.json": '{"name":"app","dependencies":{"pretty":"npm:real@^2"}}',
        "package-lock.json": '{"lockfileVersion":3,"packages":{"node_modules/pretty":{"name":"real","version":"2.1.0"}}}',
    })
    facts = premap.write(manifest, (premap.npm_lock,))
    [unit] = technologies.ensure(manifest, facts=facts)["units"]
    [resolved] = unit["resolved_libraries"]
    assert (resolved["name"], resolved["alias"]) == ("real", "pretty")
    [row] = app_view._dependencies(unit)
    assert (row["version"], row["package_name"]) == ("^2", "real")
    assert (row["name"], row["resolved_name"], row["resolved_version"]) == ("pretty", "real", "2.1.0")
    assert row["sources"] == [premap.label(premap.npm_lock)]


def test_standalone_alias_parser_batches_requests_and_never_exposes_a_private_spec(tmp_path, real_stack, monkeypatch):
    from daodan.core import stack_analyser
    from unittest.mock import Mock

    parser = Mock(wraps=stack_analyser.npm_aliases)
    monkeypatch.setattr(stack_analyser, "npm_aliases", parser)
    manifest = project(tmp_path, {"package.json": json.dumps({"dependencies": {
        "one": "npm:@scope/lib@latest", "bad": "npm:any@https://user:password@example.invalid/lib",
        "two": "NpM:@scope/lib@>=1 <3", "nested": "npm:x@npm:y"}})})
    facts = premap.write(manifest, (premap.npm_lock,))
    parser.assert_called_once()
    assert {(p["name"], p["package_name"], p["version"]) for p in facts["packages"]} == {
        ("one", "@scope/lib", "latest"), ("two", "@scope/lib", ">=1 <3")}
    assert any(g["kind"] == "dependency_unresolved" for g in facts["gaps"])
    assert "password" not in json.dumps(facts)


def test_missing_parser_does_not_turn_an_alias_into_an_unrestricted_dependency(tmp_path, monkeypatch):
    from daodan.core import stack_analyser
    from daodan.core.container import Gap
    from unittest.mock import Mock

    monkeypatch.setattr(stack_analyser, "npm_aliases", Mock(side_effect=Gap("Node unavailable", "restore Node")))
    manifest = project(tmp_path, {"package.json": '{"dependencies":{"pretty":"npm:real@^2","plain":"^1"}}',
                                  "package-lock.json": '{"packages":{"node_modules/pretty":{"name":"real","version":"1.0.0"}}}'})
    facts = premap.write(manifest, (premap.npm_lock,))
    assert [p["name"] for p in facts["packages"]] == ["plain"]
    assert facts["node_declarations"][0]["locked"][0]["name"] == "real"
    assert any(g["kind"] == "dependency_unresolved" and g["path"] == "package.json"
               and "Node unavailable" in g["detail"] for g in facts["gaps"])


def test_cargo_central_use_does_not_erase_a_member_override():
    fork = _fork_packages(
        {"type": "rust", "name": "serde", "path": "Cargo.toml", "version": "1", "group": "workspace.dependencies",
         "line": 2},
        {"type": "rust", "name": "serde", "path": "app/Cargo.toml", "group": "dependencies", "inherited": True, "line": 2},
        {"type": "rust", "name": "serde", "path": "app/Cargo.toml", "version": "=1.0.200", "group": "dev-dependencies",
         "line": 4},
    )
    central = {"ecosystem": "crates", "name": "serde", "version": "1", "declared_in": "Cargo.toml",
               "used_in": ["app/Cargo.toml"]}
    joined = premap.join([
        {"rank": "scanner", "source": "stack-analyser@1", "facts": {"packages": fork}},
        {"rank": "reader", "source": "stack-analyser@1", "facts": {"packages": [central]}},
    ])["packages"]
    assert any(p.get("version") == "=1.0.200" and p["group"] == "dev-dependencies" for p in joined)
    assert next(p for p in joined if p.get("version") == "1")["used_in"] == ["app/Cargo.toml#L2"]


def test_older_in_memory_model_cannot_validate_the_current_disk_model(tmp_path):
    manifest = project(tmp_path, {"go.mod": "module example.com/a\n", "main.go": "package main\n"})
    old = premap.write(manifest, (premap.module_graph,))
    newer = dict(old, units=[{"kind": "go-module", "root": ".", "name": "example.com/a", "manifest": "go.mod"}])
    premap.path(manifest).write_text(json.dumps(newer), encoding="utf-8")
    modules.sync_with_premap(manifest, old)
    assert modules.graph_state(manifest)["state"] == "stale"
    assert modules.ensure_graph(manifest)["state"] == "fresh"
    assert modules.load_graph(modules.graph_name(manifest))["modules"][0]["kind"] == "go-module"
    premap.path(manifest).unlink()
    assert modules.graph_state(manifest)["state"] == "stale"


def test_pub_workspace_root_is_also_a_package(tmp_path):
    manifest = project(tmp_path, {
        "pubspec.yaml": "name: root\nworkspace: [child]\n",
        "child/pubspec.yaml": "name: child\nresolution: workspace\n",
    })
    facts = premap.write(manifest, (premap.module_graph,))
    assert {(u["kind"], u["name"]) for u in facts["units"]} == {("pub-package", "root"), ("pub-package", "child")}
    assert [(w["tool"], w["members"]) for w in facts["workspace"]] == [("pub", ["child"])]


def test_gemspec_and_bundle_keep_their_own_sites(tmp_path):
    manifest = project(tmp_path, {"Gemfile": 'gem "rake"\n',
                                  "lib.gemspec": 'Gem::Specification.new do |s|\n  s.name = "lib"\nend\n'})
    facts = premap.write(manifest, (premap.module_graph,))
    assert {u["kind"]: u["manifest"] for u in facts["units"]} == {"gem": "lib.gemspec", "bundler-project": "Gemfile"}


def test_node_sources_share_one_decode_per_manifest_and_inventory(tmp_path, monkeypatch):
    package = json.dumps({"engines": {"node": ">=18"}, "dependencies": {"demo": "1"},
                          "scripts": {"test": "jest", "start": "node app.js"}})
    broken = '{"token": "private",'
    manifest = project(tmp_path, {"package.json": package, "bad/package.json": broken})
    decoded = []
    decode = json.JSONDecoder.decode

    def counted(self, text, *args, **kwargs):
        if text in (package, broken):
            decoded.append(text)
        return decode(self, text, *args, **kwargs)

    monkeypatch.setattr(json.JSONDecoder, "decode", counted)
    with modules.open_snapshot(manifest) as store:
        for count in (1, 2):
            context = premap.Context(manifest, store)
            assert premap.npm_start.run(context)
            context.stated = premap.npm_tests.run(context)["facts"]
            workflow = {"jobs": {"tests": {"steps": [{"run": "npm test"}]}}}
            answers = [{"returncode": 0, "stdout": f".github/workflows/ci.yml\n{json.dumps(workflow)}\n", "stderr": ""}]
            manifest_facts = premap.mercury_manifests.run(context)["facts"]
            assert manifest_facts["toolchains"] == [{"tool": "node", "version": ">=18", "declared_in": "package.json"}]
            ci = premap.mercury_ci.read(context, [], answers)
            assert premap.npm.commands(context)
            [install] = premap.npm_installed.commands(context)
            assert json.loads(install["inputs"][premap.npm_installed.ROOTS]) == ["."]
            result = premap.npm_lock.run(context)
            [gap] = result["gaps"]
            assert gap["path"] == "bad/package.json" and "private" not in str(gap)
            assert result["facts"]["packages"][0]["declared_in"] == "package.json#L1"
            assert (decoded.count(package), decoded.count(broken)) == (count, count)


def test_package_script_reader_stays_inside_the_project(tmp_path):
    manifest = project(tmp_path, {"package.json": "{}"})
    outside = tmp_path / "outside"
    outside.write_text("outside", encoding="utf-8")
    with modules.open_snapshot(manifest) as store:
        context = premap.Context(manifest, store)
        (context.root / "ci").write_text("npm test", encoding="utf-8")
        read = premap.compose.Reader(context)
        assert read("ci") == "npm test"
        assert read("../outside") is None
        assert read(str(outside)) is None
        assert read(r"..\outside") is None


def test_the_registry_digest_follows_an_edit_without_one_string_of_the_whole_registry(tmp_path):
    import copy
    import tracemalloc

    from daodan.core import service_registry, stack_recognition

    manifest = project(tmp_path, {"main.py": "pass\n"})
    registry = copy.deepcopy(service_registry.load())
    size = len(json.dumps(registry, sort_keys=True))
    tracemalloc.start()
    before, _ = stack_recognition._inputs(manifest, registry)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    assert peak < size // 4, (peak, size)
    registry["entries"][-1] = {**registry["entries"][-1], "name": "edited in memory"}
    assert stack_recognition._inputs(manifest, registry)[0] != before
