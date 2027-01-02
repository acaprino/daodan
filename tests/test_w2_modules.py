"""Small step 4 regressions. Use real readers on data and supply model answers explicitly."""
from collections import Counter
import json

import pytest

from daodan.core import modules, premap, snapshot, technologies, versions
from daodan.security.inventory import inventory


def project(tmp_path, files):
    root = tmp_path / "source"
    for path, content in files.items():
        file = root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content, encoding="utf-8")
    manifest = tmp_path / "map/manifest.sqlite"
    snapshot.read_project(root, manifest)
    return manifest


def test_workspace_lock_selections_keep_the_requesting_modules(tmp_path):
    files = {"package.json": '{"name":"top","workspaces":["apps/*"]}'}
    packages = {"": {"name": "top"}}
    units, installations = [], []
    for folder, major in (("apps/a", 1), ("apps/b", 2)):
        name = folder.rsplit("/", 1)[1]
        packages[folder] = {"name": name, "dependencies": {"demo": f"^{major}"}}
        files[f"{folder}/package.json"] = json.dumps(packages[folder])
        files[f"{folder}/main.js"] = "export default 1;"
        location = f"{folder}/node_modules/demo"
        packages[location] = {"version": f"{major}.1.0", "resolved": "https://registry.npmjs.org/demo/-/demo.tgz"}
        units.append({"kind": "npm-package", "root": folder, "name": name,
                      "manifest": f"{folder}/package.json", "sources": ["npm@fixture"]})
        installations.append({"root": folder, "observed_at": 123, "installed": [
            {"name": "demo", "version": f"{major}.2.0", "direct": True, "location": location}]})
    files["package-lock.json"] = json.dumps({"lockfileVersion": 3, "packages": packages})
    manifest = project(tmp_path, files)
    facts = premap.write(manifest, (premap.npm_lock,))
    facts.update(units=units, node_installations=installations)
    modules.sync_with_premap(manifest, facts)
    result = technologies.ensure(manifest, facts=facts)
    seen = set()
    for module in result["modules"]:
        if module["name"] not in ("a", "b"):
            continue
        [request] = module["libraries"]
        [pin] = module["resolved_libraries"]
        [installed] = module["installed_libraries"]
        assert pin["declared_in"] == request["path"] == installed["path"]
        assert versions.library_match(request, pin) is True
        assert versions.library_match(request, installed) is True
        assert pin["path"] == "package-lock.json" and installed["observed_at"] == 123
        seen.add((module["name"], request["version"], pin["version"], installed["version"]))
    assert seen == {("a", "^1", "1.1.0", "1.2.0"), ("b", "^2", "2.1.0", "2.2.0")}
    observations = list(inventory(result, facts, {}, Counter()))
    assert sorted((version, site["declared_in"]) for eco, name, version, site in observations
                  if eco == "npm" and name == "demo" and site["kind"] == "locked") == [
        ("1.1.0", "apps/a/package.json"), ("2.1.0", "apps/b/package.json")]
    # Identical restores refresh the observation time without invalidating all downstream inputs.
    installations[0]["observed_at"] = 456
    again = technologies.ensure(manifest, facts=facts)
    assert again["inputs_digest"] == result["inputs_digest"]
    for group in ("modules", "units"):
        assert {lib["root"]: lib["observed_at"] for unit in again[group]
                for lib in unit.get("installed_libraries", [])} == {"apps/a": 456, "apps/b": 123}
    installations[0]["installed"][0]["version"] = "1.3.0"
    assert technologies.ensure(manifest, facts=facts)["inputs_digest"] != result["inputs_digest"]


def test_the_lockfile_of_a_workspace_answers_the_requests_of_a_member_s_module(tmp_path):
    """npm puts the package at the root, and `workspace = true` leaves its version to the Cargo.toml there."""
    manifest = project(tmp_path, {"app/package.json": "{}", "app/main.js": "export default 1;", "app/Cargo.toml": "[package]\n"})
    facts = premap.write(manifest, (premap.npm_lock,))
    facts.update(
        units=[{"kind": kind, "root": "app", "name": kind, "manifest": f"app/{file}", "sources": ["fixture@1"]}
               for kind, file in (("npm-package", "package.json"), ("cargo-crate", "Cargo.toml"))],
        workspace=[{"root": ".", "tool": tool, "members": ["app"]} for tool in ("npm", "cargo")],
        packages=[{"ecosystem": "npm", "name": "demo", "version": "^1", "declared_in": "app/package.json"},
                  {"ecosystem": "crates", "name": "demo", "inherited": True, "declared_in": "app/Cargo.toml"}],
        node_declarations=[{"root": ".", "locked": [
            {"name": "demo", "version": "1.1.0", "path": "package-lock.json", "location": "node_modules/demo"}]}],
        lockfiles=[{"path": "Cargo.lock", "ecosystem": "crates", "packages": [["demo", "1.2.0"]]}])
    modules.sync_with_premap(manifest, facts)
    result = technologies.ensure(manifest, facts=facts)
    assert {(eco, version, site["requirement"], bool(site["module"])) for eco, _, version, site
            in inventory(result, facts, {}, Counter()) if site["kind"] == "declared"} == {
        ("npm", "1.1.0", "^1", True), ("crates", "1.2.0", "*", True)}


def test_lock_gaps_withhold_private_values_and_report_missing_versions():
    packages = {
        "node_modules/private": {"version": "2.0.0", "resolved": "https://name:secret@corp.invalid/x.tgz"},
        "node_modules/incomplete": {},
        "node_modules/internal": {"link": True, "resolved": "apps/a"},
        "node_modules/outer/node_modules/nested": {"version": "1.0.0"},
    }
    result = premap.npm_lock.locked(packages, "package-lock.json")
    assert (result["ignored_lock_entries"], result["lock_gaps"]) == (1, {"missing_identity_or_version": 1})
    assert "secret" not in str(result) and "corp.invalid" not in str(result)
    private, transitive = result["locked"]
    assert private["name"] == "private" and "declared_in" not in transitive
    before = premap.npm_lock.locked(packages, "package-lock.json", public_only=True)
    assert "locked" not in before and before["lock_gaps"] == {"non_public_source": 1}


def test_technical_parent_keeps_its_own_code_and_only_direct_members(tmp_path):
    """Supply the model separately so the same path layout can be tested without membership."""
    roots = {"suite": ".", "library": "lib", "plugin": "lib/plugins/one", "other": "lib/other"}
    files, units = {}, []
    for name, root in roots.items():
        prefix = "" if root == "." else root + "/"
        files[prefix + "package.json"] = json.dumps({"name": name, "exports": "./index.js"})
        files[prefix + "index.js"] = "export default 1;"
        units.append({"kind": "npm-package", "root": root, "name": name,
                      "manifest": prefix + "package.json", "sources": ["npm@fixture"]})
    manifest = project(tmp_path, files)
    facts = premap.write(manifest, (premap.npm_lock,))
    facts.update(units=units, workspace=[
        {"tool": "npm", "root": ".", "manifest": "package.json", "members": ["lib"]},
        {"tool": "npm", "root": "lib", "manifest": "lib/package.json", "members": ["lib/plugins/one"]},
    ])
    graph = modules.sync_with_premap(manifest, facts)
    links = [(e["source"], e["target"]) for e in graph["edges"] if e["kind"] == "contains"]
    assert sorted(links) == [("library", "plugin"), ("suite", "library")]
    assert modules.owners_of(graph, "lib/index.js") == ["library"]
    assert modules.owners_of(graph, "lib/plugins/one/index.js") == ["plugin"]
    assert modules.owners_of(graph, "lib/other/index.js") == ["other"]
    assert not any(e["kind"] == "declares" for e in graph["edges"])
    standalone = modules.sync_with_premap(manifest, {**facts, "workspace": []})
    assert not any(e["kind"] == "contains" for e in standalone["edges"])
    assert modules.owners_of(standalone, "lib/plugins/one/index.js") == ["plugin"]


def test_python_sources_can_establish_a_unit_with_requirements(tmp_path):
    manifest = project(tmp_path, {
        "package.json": '{"name":"web"}', "main.js": "export default 1",
        "api/requirements.txt": "fastapi==0.115.2", "api/main.py": "from fastapi import FastAPI",
        "support/requirements.txt": "pytest", "support/readme.txt": "pip list",
    })
    facts = premap.write(manifest, (premap.requirements,))
    facts["units"].append({"kind": "npm-package", "root": ".", "name": "web",
                           "manifest": "package.json", "sources": ["npm@fixture"]})
    graph = modules.sync_with_premap(manifest, facts)
    python = [m for m in graph["modules"] if m["kind"] == "python-project"]
    assert [m["members"][0]["path"] for m in python] == ["api"]
    result = technologies.ensure(manifest, facts=facts)
    owner, = [m["id"] for m in result["modules"] if any(lib["name"] == "fastapi" for lib in m["libraries"])]
    assert owner == python[0]["id"]


def test_mixed_stack_routes_include_manifest_signals_and_explain_omissions():
    from daodan.core import stack_analyser

    stack = {"ran": ["stack-analyser"], "tools": ["golang"], "package_source": stack_analyser.VERSION,
             "packages": [{"name": "alpha", "ecosystem": "npm", "declared_in": "web/package.json#L4"},
                          {"name": "demo", "ecosystem": "pypi", "declared_in": "api/requirements.txt#L1"}]}
    selected, reasons = premap.routes(None, stack["tools"], stack)
    assert {"go", "npm-files", "requirements"} <= {source.NAME for source in selected}
    assert reasons["npm-files"]["via"] == "declaration"
    assert reasons["go"]["via"] == "tool"
    assert reasons["cargo"]["via"] == "skipped"
    assert reasons["mercury-manifests"]["via"] == "universal"
    assert set(reasons) == {s.NAME for s in premap.SOURCES}
    assert premap.routes(None, None, {})[0] == premap.SOURCES
    assert premap.routes(None, [], {})[0] == premap.SOURCES
    assert "npm-files" not in {s.NAME for s in premap.routes(
        None, ["golang"], {**stack, "package_source": "old"})[0]}


def test_terraform_units_with_no_local_calls_and_shared_folder(tmp_path):
    manifest = project(tmp_path, {
        "infra/main.tf": 'resource "example" "service" {}',
        "infra/outputs.tf": 'output "id" { value = "example" }',
        "storage/main.tf.json": '{"module":{"bucket":{"source":"example/storage/aws"}}}',
        "empty/comments.tf": '# resource "example" "ignored" {}',
    })
    graph = modules.sync_with_premap(manifest, premap.write(manifest, (premap.module_graph,)))
    units = [m for m in graph["modules"] if m["provenance"] == "build"]
    assert sorted(m["members"][0]["path"] for m in units) == ["infra", "storage"]
    assert not [e for e in graph["edges"] if e["kind"] == "declares"]


def test_an_exact_reference_cannot_fall_back_to_another_local_package(tmp_path):
    packages = {"app": "caller", "lib": "unrelated", "old": "lib"}
    manifest = project(tmp_path, {f"{p}/pyproject.toml": f'[project]\nname = "{name}"\nversion = "1"\n'
                                 for p, name in packages.items()})
    units = [{"kind": "python-project", "root": p, "name": name, "manifest": f"{p}/pyproject.toml",
              "sources": ["uv@fixture"]} for p, name in packages.items()]
    # The folder named lib is not the package named lib. Neither matches both facts.
    units[0].update(depends_on=["lib"], dependency_roots={"lib": "lib"})
    graph = modules.sync_with_premap(manifest, {"units": units})
    assert not [e for e in graph["edges"] if e["kind"] == "declares"]
    assert any(g["kind"] == "dependency_unresolved" for g in graph["gaps"])


def test_bun_membership_and_links_are_scoped_to_the_selected_root():
    from daodan.core.premap import node_workspaces

    docs = {"nested": {}, "nested/ui": {"name": "ui", "dependencies": {"local": "workspace:*", "also-public": "^1"}},
            "nested/lib": {"name": "local"}, "nested/public": {"name": "also-public"}}
    command = node_workspaces.command("nested", "bun")
    answer = {"returncode": 0, "stdout": json.dumps({"members": ["", "ui", "lib", "public"],
                                                      "links": ["local", "also-public"]})}
    members, missing = node_workspaces.read(command, answer, docs, None)
    assert members["nested/ui"] == ["local"] and not missing
    assert "--ignore-scripts" in command["argv"][-1]


def test_local_request_does_not_hide_an_independent_public_request():
    local = {"ecosystem": "npm", "declared_in": "app/package.json", "name": "local"}
    public = {**local, "group": "dependencies", "version": "^2"}
    other = {**local, "declared_in": "external/package.json"}
    record = {"node_declarations": [{"root": "app", "workspace_dependencies": [
        {"name": "local", "group": "devDependencies"}]}], "packages": [local, public, other]}
    premap.npm_lock.attach(record)
    assert record["packages"] == [public, other]


def test_yarn_classic_resolves_names_and_rejects_an_outside_location():
    import pytest
    from daodan.core.premap import node_workspaces

    docs = {"apps": {"name": "app", "dependencies": {"local": "*"}}, "lib": {"name": "local"}}
    response = {"app": {"location": "apps", "workspaceDependencies": ["local"]},
                "local": {"location": "lib", "workspaceDependencies": []}}
    command = node_workspaces.command(".", "yarn")
    members, missing = node_workspaces.read(command, {"returncode": 0, "stdout": json.dumps(response)}, docs, None)
    assert members["apps"] == ["local"] and not missing
    response["local"]["location"] = "../lib"
    with pytest.raises(ValueError):
        node_workspaces.read(command, {"returncode": 0, "stdout": json.dumps(response)}, docs, None)


def test_workspace_identity_follows_evidence_across_names_and_layouts():
    """Same structure, changed names and depth. Remove proof while keeping every path."""
    from daodan.core.premap import node_workspaces

    for folder, package in (("tools/editor", "@studio/theme"), ("vendor/zone/worker", "layout-kit"),
                            ("cache/b", "@teamone/common"), ("apps/example", "shared")):
        slot = f"{folder}/node_modules/{package}"
        packages = {folder: {"dependencies": {package: "^3"}}, slot: {"version": "3.2.1"}}
        [direct] = premap.npm_lock.locked(packages, "package-lock.json")["locked"]
        assert direct["declared_in"] == f"{folder}/package.json"
        packages[folder]["dependencies"].clear()
        [unbound] = premap.npm_lock.locked(packages, "package-lock.json")["locked"]
        assert "declared_in" not in unbound

        docs = {folder: {"name": "client", "dependencies": {package: "workspace:*"}}, "source": {"name": package}}
        command = node_workspaces.command(".", "yarn")
        for edges in (["source"], []):
            rows = [{"name": "client", "location": folder, "workspaceDependencies": edges},
                    {"location": "source", "name": package, "workspaceDependencies": []}]
            result = {"returncode": 0, "stdout": "\n".join(map(json.dumps, rows))}
            members, gaps = node_workspaces.read(command, result, docs, None)
            assert members[folder] == ([package] if edges else [])
            assert [g["path"] for g in gaps] == ([] if edges else [folder])


def test_pnpm_distinguishes_the_environment_from_the_project():
    import pytest
    from daodan.core.premap.npm_lock import pnpm_lock

    tools = "---\nimporters: {'.': {configDependencies: {}, packageManagerDependencies: {pnpm: 12}}}\n"
    graph = "---\nimporters: {widget: {dependencies: {ui: {version: 'link:../ui'}}}}\n"
    assert pnpm_lock(tools) == {}
    assert pnpm_lock(tools + graph) == pnpm_lock(graph)
    assert pnpm_lock(graph)["importers"]["widget"]["dependencies"]["ui"]["version"] == "link:../ui"
    for bad in (graph + graph, tools + graph + graph, tools + "---\n[broken"):
        with pytest.raises(ValueError):
            pnpm_lock(bad)


def test_stale_link_for_another_request_does_not_confirm_a_workspace_edge():
    from types import SimpleNamespace
    from daodan.core.premap import node_workspaces

    docs = {"client": {"dependencies": {"package": "workspace:*"}}, "lib": {"name": "package"}}
    answer = {"returncode": 0, "root": "/work", "stdout": json.dumps([{"path": "/work/" + d} for d in docs])}
    command = node_workspaces.command(".", "pnpm")
    for key in ("old-name", "package"):
        dependencies = {key: {"version": "link:../lib"}}
        inv = SimpleNamespace(_pnpm_importers={".": {"client": {"dependencies": dependencies}}})
        members, gaps = node_workspaces.read(command, answer, docs, inv)
        assert members["client"] == (["package"] if key == "package" else [])
        assert bool(gaps) == (key != "package")


def test_colliding_workspace_names_keep_members_and_unrelated_links():
    from daodan.core.premap import node_workspaces

    documents = {"client": {"dependencies": {"format": "workspace:*", "theme": "workspace:*"}},
                 "lib": {"name": "format"}, "blue": {"name": "theme"}, "red": {"name": "theme"}}
    lines = [{"location": path, "workspaceDependencies": ["lib", "red"] if path == "client" else []}
             for path in documents]
    answer = {"returncode": 0, "stdout": "\n".join(map(json.dumps, lines))}
    result, gaps = node_workspaces.read(node_workspaces.command(".", "yarn"), answer, documents, None)
    assert result == {"client": ["format"], "lib": [], "blue": [], "red": []}
    assert {g["path"] for g in gaps} == {"client", "blue", "red"}


def test_pnpm_reads_its_local_project_without_recursing_outside_a_workspace(tmp_path):
    from daodan.core.premap import npm, npm_lock

    # A manager pin is inherited by a nested package. Only the inner workspace registers members.
    manifest = project(tmp_path, {
        "package.json": '{"private":true,"packageManager":"pnpm@10.0.0"}',
        "pnpm-lock.yaml": "importers: {'.': {}}",
        "tool/package.json": '{"name":"cmd","dependencies":{"lib":"*"}}',
        "tool/file.ts": "export {};",
        "inner/package.json": '{"name":"workspace"}',
        "inner/pnpm-workspace.yaml": "packages: ['child']",
        "inner/child/package.json": '{"name":"child"}',
    })
    requests = []

    def run(commands):
        answers = []
        for cmd in commands:
            folder = cmd["cwd"]
            requests.append((folder, "--recursive" in cmd["argv"]))
            paths = ["/work"] if folder == "." else ["/work/inner", "/work/inner/child"]
            answers.append({"returncode": 0, "root": "/work", "stderr": "",
                            "stdout": json.dumps([{"path": p} for p in paths])})
        return answers

    report = premap.write(manifest, sources=(npm_lock, npm), runner=run)
    assert sorted(requests) == [(".", False), ("inner", True)]
    assert {u["root"] for u in report["units"]} == {".", "tool", "inner", "inner/child"}
    [workspace] = report["workspace"]
    assert workspace["root"] == "inner" and workspace["members"] == ["inner/child"]
    assert any(g.get("path") == "tool" and g["kind"] == "model_partial" for g in report["gaps"])


def test_local_pnpm_query_rejects_an_unrequested_child():
    from types import SimpleNamespace
    import pytest
    from daodan.core.premap import node_workspaces

    command = node_workspaces.command(".", "pnpm", workspace=False)
    answer = {"returncode": 0, "root": "/work", "stdout": '[{"path":"/work"},{"path":"/work/lib"}]'}
    with pytest.raises(ValueError, match="unexpected pnpm project scope"):
        node_workspaces.read(command, answer, {".": {}, "lib": {}}, SimpleNamespace(_pnpm_importers={".": {}}))


def test_omitted_packages_keep_launch_evidence_separate_from_local_resolution(tmp_path):
    from daodan.core.premap import npm, npm_lock, npm_start

    application = json.dumps({"scripts": {"dev": "vite", "build": "vite build"},
                              "dependencies": {"ui": "workspace:*", "vite": "7"}})
    library = json.dumps({"name": "tool", "exports": {".": "./src/index.ts"},
                          "peerDependencies": {"events": "*"}})
    manifest = project(tmp_path, {
        "package.json": '{"packageManager":"pnpm@10.0.0"}',
        "pnpm-workspace.yaml": "packages: ['packages/*']",
        "packages/ui/package.json": '{"name":"ui"}',
        "app/package.json": application, "app/index.js": "export {};",
        "empty/package.json": application,
        "empty/nested/package.json": "{}", "empty/nested/index.js": "export {};",
        "other/package.json": application.replace('"vite"', '"vitest"', 1), "other/index.js": "export {};",
        "blank/package.json": application.replace("vite build", "  "), "blank/index.js": "export {};",
        "original/package.json": library, "original/src/index.ts": "export function run() {}",
        "generated/package.json": library, "generated/src/index.ts": "export { {{ api_name }} };",
        "generated/valid.ts": "export {};",
    })

    def run(commands):
        return [{"returncode": 0, "root": "/work", "stderr": "",
                 "stdout": '[{"path":"/work"},{"path":"/work/packages/ui"}]'} for cmd in commands]

    record = premap.write(manifest, sources=(npm_lock, npm_start, npm), runner=run)
    assert record["workspace"][0]["members"] == ["packages/ui"]
    independent = {unit["root"] for unit in record["units"] if unit.get("config", {}).get("independent")}
    assert independent == {"app", "original"}
    assert not any(u.get("depends_on") for u in record["units"])
    assert independent <= {g.get("path") for g in record["gaps"]}


def test_independent_code_outside_a_workspace_survives_without_inventing_links(tmp_path):
    from daodan.core.premap import npm, npm_lock

    doc = json.dumps({"devDependencies": {"timer": "^1"}})
    files = {"package.json": '{"name":"hub","packageManager":"pnpm@10.0.0"}',
             "pnpm-workspace.yaml": "packages: ['packages/*']",
             "packages/a/package.json": '{"name":"a"}',
             "extras/package.json": doc, "extras/tool/package.json": doc, "extras/tool/src/index.ts": "export {};",
             "vendor/run/package.json": doc, "vendor/run/check.mjs": "export {};",
             "empty/package.json": doc, "partial/package.json": '{"dependencies":{"x":"workspace:*"}}',
             "partial/file.js": "export {};", "another/yarn.lock": "",
             "another/package.json": '{"scripts":{"build":"vite build"},"dependencies":{"vite":"*"}}',
             "another/source/index.js": "export {};"}
    manifest = project(tmp_path, files)

    def run(commands):
        return [{"returncode": 0, "root": "/work", "stdout": '[{"path":"/work"},{"path":"/work/packages/a"}]',
                 "stderr": ""} if cmd["cwd"] == "." else {"returncode": 1, "stdout": "", "stderr": ""}
                for cmd in commands]

    report = premap.write(manifest, sources=(npm_lock, npm), runner=run)
    units = {u["root"]: u for u in report["units"]}
    assert set(units) == {".", "packages/a", "vendor/run", "extras/tool", "another"}
    assert report["workspace"][0]["members"] == ["packages/a"]
    for folder in ("vendor/run", "extras/tool", "another"):
        assert units[folder]["config"]["independent"] and not units[folder].get("depends_on")
        assert any(g.get("path") == folder for g in report["gaps"])


def test_non_build_tools_do_not_veto_premap_routes_and_declarations_activate_scripts_and_tests():
    from daodan.core import stack_analyser

    selected, reasons = premap.routes(None, ["docker", "eslint"], {})
    assert selected == premap.SOURCES
    assert reasons["uv"]["via"] == "fallback"
    assert reasons["npm"]["via"] == "fallback"

    stack = {"ran": ["stack-analyser"], "tools": ["golang"], "package_source": stack_analyser.VERSION,
             "packages": [{"name": "alpha", "ecosystem": "npm", "declared_in": "web/package.json#L4"},
                          {"name": "demo", "ecosystem": "pypi", "declared_in": "api/requirements.txt#L1"}]}
    selected, reasons = premap.routes(None, stack["tools"], stack)
    names = {source.NAME for source in selected}
    assert {"npm-start", "npm-tests", "python-tests", "tox"} <= names
    for reader in ("npm-start", "npm-tests", "python-tests", "tox"):
        assert reasons[reader]["via"] == "declaration"


def test_requirements_unit_survives_nested_python_sources_but_not_nested_project(tmp_path):
    manifest = project(tmp_path, {
        "api/requirements.txt": "fastapi==0.115.2\n",
        "api/app/main.py": "from fastapi import FastAPI\n",
        "parent/requirements.txt": "requests==2.32.0\n",
        "parent/child/pyproject.toml": '[project]\nname = "child"\nversion = "0.1.0"\n',
        "parent/child/a.py": "x = 1\n",
    })
    facts = premap.write(manifest, (premap.module_graph, premap.requirements))
    graph = modules.sync_with_premap(manifest, facts)
    py_roots = sorted(m["members"][0]["path"] for m in graph["modules"]
                      if m["kind"] in ("python-package", "python-project"))
    assert py_roots == ["api", "parent/child"]


def test_workspace_skips_missing_member_with_partial_gap_and_upgrades_pnpm_root_kind(tmp_path):
    from daodan.core.premap import node_workspaces

    docs = {".": {"name": "root"},
            "packages/web": {"name": "@acme/web", "dependencies": {"@acme/lib": "workspace:*"}},
            "packages/lib": {"name": "@acme/lib"}}
    rows = [{"location": ".", "workspaceDependencies": []},
            {"location": "packages/web", "workspaceDependencies": ["packages/lib"]},
            {"location": "packages/lib", "workspaceDependencies": []},
            {"location": "packages/excluded", "workspaceDependencies": []}]
    command = node_workspaces.command(".", "yarn")
    members, gaps = node_workspaces.read(
        command, {"returncode": 0, "stdout": "\n".join(map(json.dumps, rows))}, docs, None)
    assert members == {".": [], "packages/web": ["@acme/lib"], "packages/lib": []}
    assert any(g["kind"] == "model_partial" and g["path"] == "packages/excluded" for g in gaps)

    manifest = project(tmp_path, {
        "pnpm-workspace.yaml": "packages:\n  - packages/*\n",
        "package.json": '{"name":"acme-root"}\n',
        "packages/web/package.json": '{"name":"@acme/web"}\n',
    })
    facts = {"units": [
        {"kind": "npm-package", "root": ".", "name": "acme-root", "manifest": "package.json",
         "sources": ["npm@fixture"]},
        {"kind": "npm-package", "root": "packages/web", "name": "@acme/web",
         "manifest": "packages/web/package.json", "sources": ["npm@fixture"]},
    ], "workspace": [{"tool": "pnpm", "root": ".", "manifest": "pnpm-workspace.yaml",
                      "members": ["packages/web"]}]}
    graph = modules.sync_with_premap(manifest, facts)
    root_mod = next(m for m in graph["modules"] if m["provenance"] == "build" and m["members"][0]["path"] == ".")
    assert root_mod["kind"] == "npm-package"
    assert "npm" in root_mod["ecosystems"]


@pytest.mark.parametrize("marks,groups", [
    ({}, ["prod"]), ({"peer": True}, ["prod"]), ({"dev": True}, ["dev"]), ({"optional": True}, ["optional"]),
    ({"dev": True, "optional": True}, ["dev"]),  # an optional dependency of one for development
    ({"devOptional": True}, ["dev", "optional"])])
def test_npm_marks_every_locked_package_that_production_does_not_need(marks, groups, tmp_path):
    manifest = project(tmp_path, {"package.json": '{"name":"shop"}\n', "package-lock.json": json.dumps(
        {"lockfileVersion": 3, "packages": {"node_modules/demo": {"version": "1.0.0", **marks}}})})
    [shop] = premap.write(manifest, sources=(premap.npm_lock,))["node_declarations"]
    assert [row["groups"] for row in shop["locked"]] == [groups]


def test_npm_lock_v1_emits_lock_format_unsupported_and_tracks_stack_inputs(tmp_path):
    from daodan.core import stack_analyser
    from daodan.core.premap import npm_lock

    stack = {"package_source": stack_analyser.VERSION, "ran": ["stack-analyser"]}
    read = {"path": "package-lock.json", "ecosystem": "npm", "packages": [["lodash", "4.17.21"]]}
    assert npm_lock.stack_inputs(stack) != npm_lock.stack_inputs({**stack, "lockfiles": [read]})
    manifest = project(tmp_path, {
        "package.json": '{"name":"legacy","dependencies":{"lodash":"^4.17.21"}}\n',
        "package-lock.json": json.dumps({"name": "legacy", "lockfileVersion": 1,
                                         "dependencies": {"lodash": {"version": "4.17.21"}}}),
    })
    record = premap.write(manifest, sources=(npm_lock,))
    assert any(g["kind"] == "lock_format_unsupported" and g["path"] == "package-lock.json" for g in record["gaps"])


@pytest.mark.parametrize("dependencies, lockfiles", [
    # Mercury read the file, and its one package comes from a repository.
    ({"cart": {"version": "git+ssh://git@example.org/shop/cart.git#0123abc"}},
     [{"path": "package-lock.json", "ignored": 1}]),
    ({}, []),
], ids=["a repository alone", "no dependency"])
def test_npm_lock_v1_without_a_release_to_attribute_is_no_gap(tmp_path, monkeypatch, dependencies, lockfiles):
    from daodan.core import stack_analyser, stack_recognition

    stack = {"package_source": stack_analyser.VERSION, "ran": ["stack-analyser"], "lockfiles": lockfiles}
    monkeypatch.setattr(stack_recognition, "for_inventory", lambda manifest, digest: stack)
    manifest = project(tmp_path, {
        "package.json": '{"name":"shop"}\n',
        "package-lock.json": json.dumps({"name": "shop", "lockfileVersion": 1, "dependencies": dependencies}),
    })
    record = premap.write(manifest, sources=(premap.npm_lock,))
    assert not [gap for gap in record["gaps"] if gap["kind"] == "lock_format_unsupported"]


def test_tox_env_rank_uses_shared_python_version_policy():
    from daodan.core.premap import tox

    assert tox._env_rank("cpython-3.11", "cpython-3.11") is None
    assert tox._env_rank("pypy-3.10", "pypy-3.10") is None
    r313 = tox._env_rank("py313", "py313")
    r312 = tox._env_rank("py312", "py312")
    assert r313 is not None and r312 is not None and r313 < r312


def test_used_preserves_non_group_site_metadata():
    central = {"ecosystem": "npm", "name": "react", "declared_in": "pnpm-workspace.yaml",
               "catalog": "catalog:default", "version": "^19.0.0", "used_in": ["web/package.json"],
               "sources": ["mercury-manifests@1"]}
    use = {"ecosystem": "npm", "name": "react", "declared_in": "web/package.json#L4",
           "catalog": "catalog:default", "package_name": "preact-compat", "optional": True,
           "sources": ["npm-files@1"]}
    [folded] = premap._used([central, use])
    assert folded["use_sites"]["web/package.json"] == [{
        "declared_in": "web/package.json#L4", "package_name": "preact-compat", "optional": True}]
