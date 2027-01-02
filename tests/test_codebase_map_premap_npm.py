"""Replay the npm script listing through the pre-map and the two command boxes; run `npm.MODEL` with Modal's npm."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess

import pytest

from daodan.core import premap, snapshot
from daodan.core.premap import mercury_readers
from daodan.core.delegated_tasks import commands, module_commands
from daodan.core.snapshot_store import open_snapshot


def _model(command, nodes):
    """What `npm.MODEL` prints: npm answers `nodes` and no link in its first folder, whose answer is the others' too."""
    first, *others = command["argv"][len(premap.npm.MODEL):]
    said = {"returncode": 0, "stdout": json.dumps(nodes), "stderr": ""}
    return json.dumps({first: {"lock": said, "tree": said, "links": {**said, "stdout": "[]"}},
                       **dict.fromkeys(others, first)})


def test_native_npm_scripts_keep_their_package_and_declaration(tmp_path):
    project = tmp_path / "project"
    member = project / "packages" / "site"
    member.mkdir(parents=True)
    root = {"name": "root", "workspaces": ["packages/*"], "packageManager": "npm@11.6.0",
            "scripts": {"bundle": "webpack --mode production", "verify": "node --test"}}
    site = {"name": "site", "scripts": {"bundle": "webpack serve --port 8081"}}
    root_text = json.dumps(root, indent=2).replace("{\n", '{\n  "scripts": {"old": "echo old"},\n', 1)
    root_text = root_text.replace('"bundle": "webpack', '"bundle": "echo old",\n    "bundle": "webpack', 1)
    (project / "package.json").write_text(root_text, encoding="utf-8")
    (member / "package.json").write_text(json.dumps(site, indent=2), encoding="utf-8")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)

    def run(queries):
        packages = [{**root, "location": "", "scripts": {"bundle": root["scripts"]["bundle"], "extra": "exit 1"}},
                    {**site, "location": "packages/site"}]
        return [{"returncode": 0, "stdout": "11.6.0" if query["argv"][-1] == "--version" else _model(query, packages),
                 "stderr": ""} for query in queries]

    record = premap.write(manifest, sources=(premap.npm,), runner=run)
    root_listing, member_listing = record["command_files"]
    assert root_listing["sources"] == member_listing["sources"] == ["npm@11.6.0"]
    assert root_listing["partial"] and not member_listing["partial"]
    assert root_listing["nodes"][0]["runs"][0][1] == "webpack --mode production"
    [native] = member_listing["nodes"]
    assert (native["root"], native["line"], native["call"]) == ("packages/site", 4, ["npm", "run", "bundle"])

    graph = {"modules": [{"id": "site", "name": "site", "provenance": "build", "paths": ["packages/site"],
                          "manifests": ["packages/site/package.json"], "excluded": []}], "edges": []}
    given = commands.given(manifest, graph=graph, premap_record=record)
    assert '"root":"packages/site","argv":["npm","run","bundle"]' in commands.header(given, "site")
    assert "packages/site/package.json" not in commands.header(given, "")
    with commands._read(manifest, graph) as (checked, *_), open_snapshot(manifest) as store:
        nodes, _, _ = module_commands._nodes(checked, manifest, store, record)
        assert {node["id"]: node["by"] for node in nodes} == {
            "package.json:bundle": "tool", "package.json:verify": "static", "packages/site/package.json:bundle": "tool"}
        exact = {"kind": "starts", "unit": "site", "root": "packages/site", "argv": native["call"], "source": "project",
                 "declared_in": "packages/site/package.json:4", "has": None, "port": None}
        different = {**exact, "argv": ["npm", "run", "invented"]}
        misplaced = {**exact, "unit": None}
        output, gaps = commands.check(given, {"commands": [exact, different, misplaced], "gaps": []}, checked)
        assert output["commands"] == [exact]
        assert [gap["kind"] for gap in gaps].count("box_commands_dropped") == 2

    (member / "package.json").write_text("{}", encoding="utf-8")
    stale = commands.given(manifest, graph=graph, premap_record=record)
    assert "CALL:" not in commands.header(stale, "site")


def _project(tmp_path, files):
    project = tmp_path / "project"
    for rel, text in files.items():
        path = project / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return manifest


def test_a_registry_alias_is_external_even_when_a_workspace_has_its_import_name(tmp_path, real_stack):
    root = {"name": "root", "workspaces": ["packages/*"], "dependencies": {"member": "NPM:external@^2"}}
    member = {"name": "member"}
    manifest = _project(tmp_path, {"package.json": json.dumps(root), "packages/member/package.json": json.dumps(member)})

    def run(commands, **_):
        packages = [{**root, "location": ""}, {**member, "location": "packages/member"}]
        return [{"returncode": 0, "stdout": "11.6.0" if "--version" in command["argv"] else _model(command, packages),
                 "stderr": ""} for command in commands]

    facts = premap.write(manifest, (premap.npm_lock, premap.npm), runner=run)
    assert next(unit for unit in facts["units"] if unit["name"] == "root")["depends_on"] == []
    [request] = facts["packages"]
    assert (request["name"], request["package_name"], request["version"]) == ("member", "external", "^2")


@pytest.mark.parametrize("protocol", ["file:", "link:", "portal:"])
@pytest.mark.parametrize("address", ["https://shop:s3cr3t@private.example.test/till", "git+ssh://shop:s3/cr3t@host/till"])
def test_an_address_after_the_protocol_of_a_path_is_no_path(tmp_path, protocol, address):
    """It can hold a password. A folder outside the package keeps its path."""
    package = {"name": "app", "dependencies": {"shop": f"{protocol}../shop", "till": f"{protocol}{address}"}}
    manifest = _project(tmp_path, {"app/package.json": json.dumps(package, indent=2)})
    facts = premap.write(manifest, sources=(premap.module_graph, premap.npm_lock, premap.npm))
    [row] = facts["node_declarations"]
    assert row["path_dependencies"] == [{"name": "shop", "path": "shop"}, {"name": "till", "path": None}]
    assert "cr3t" not in json.dumps(facts)


def test_only_the_container_can_supply_the_package_name_or_a_hosted_git_origin(tmp_path):
    package = {"name": "written", "description": "A package", "dependencies": {
        "tool": "acme/tool", "other": "gitlab:acme/other", "path": "link:../shared", "front": "^2.3.4"}}
    manifest = _project(tmp_path, {"app/package.json": json.dumps(package, indent=2)})
    sources = (premap.module_graph, premap.npm_lock, premap.npm)
    fast = premap.write(manifest, sources=sources)
    assert fast["units"] == []
    [row] = fast["node_declarations"]
    assert row["path_dependencies"] == [{"name": "path", "path": "shared"}]
    assert row["description"] == "A package" and "registries" not in row
    assert {p["name"]: p.get("version") for p in fast["packages"]} == {
        "tool": None, "other": None, "path": None, "front": "^2.3.4"}
    assert any(g["kind"] == "model_not_run" and g["source"].startswith("npm@") for g in fast["gaps"])

    def replay(queries):
        assert any(q["argv"] == premap.npm.ORIGINS and q["cwd"] == "app" for q in queries)
        output = {"--version": "11.6.0",
                  "node": '[["tool", "https://github.com"], ["other", "https://gitlab.com"]]'}
        return [{"returncode": 0, "stderr": "",
                 "stdout": output["--version"] if q["argv"][-1] == "--version" else output["node"]
                 if q["argv"] == premap.npm.ORIGINS else _model(q, [{"name": "reported", "location": ""}])}
                for q in queries]

    full = premap.write(manifest, sources=sources, runner=replay)
    [unit] = full["units"]
    assert unit["name"] == "reported" and unit["sources"] == ["npm@11.6.0"]
    assert unit["registries"] == ["https://github.com", "https://gitlab.com"]
    assert full["package_origins"] == [{"ecosystem": "npm", "path": "app", "sources": ["npm@11.6.0", row["sources"][0]],
                                        "origins": {"other": "https://gitlab.com", "path": "file:", "tool": "https://github.com"}}]
    assert unit["description"] == "A package" and unit["path_dependencies"] == row["path_dependencies"]

    def failed(queries):
        return [{"returncode": 1 if q["argv"] == premap.npm.ORIGINS else 0, "stderr": "",
                 "stdout": _model(q, []) if q["argv"][:len(premap.npm.MODEL)] == premap.npm.MODEL else "[]"}
                for q in queries]

    failed_record = premap.write(manifest, sources=sources, runner=failed)
    assert not failed_record["units"]
    assert any(g["kind"] == "model_failed" and "npm query" in g["detail"] for g in failed_record["gaps"])
    assert any(g["kind"] == "model_partial" and "npm-package-arg" in g["detail"] for g in failed_record["gaps"])


def test_a_query_the_memory_limit_killed_names_the_limit_on_each_folder_it_answers(tmp_path):
    """`npm.MODEL` asks the root alone and answers the member from it: where the run's memory limit killed the queries
    (137), the root and the member each have the cause with the run's limit, as their own queries would."""
    root = {"name": "root", "workspaces": ["packages/*"]}
    manifest = _project(tmp_path, {"package.json": json.dumps(root), "packages/a/package.json": '{"name": "a"}'})
    killed = {"returncode": 137, "stdout": "", "stderr": ""}
    said = json.dumps({".": dict.fromkeys(premap.npm.QUERIES, killed), "packages/a": "."})

    def run(commands, **_):
        return [{"returncode": 0, "stderr": "", "memory": 2 * 2**30,
                 "stdout": "11.6.0" if "--version" in command["argv"] else said} for command in commands]

    record = premap.write(manifest, sources=(premap.npm,), runner=run)
    assert {g["path"] for g in record["gaps"] if g["kind"] == "model_failed"
            and g.get("cause") == "killed at the memory limit of its run (2 GB)"} == {".", "packages/a"}


def test_npm_model_gives_a_query_the_code_the_runner_s_shell_gives_a_command(tmp_path):
    """`npm.MODEL` with the image's npm: a query a signal ended has 128 + its number (137 for the kill of the memory
    limit), one that did not start 127; never no code, which `premap._killed` reads as a kill of the run."""
    if not shutil.which("npm"):
        pytest.skip("needs Node and npm")
    bundled = str(Path(shutil.which("npm")).resolve().parents[1])
    script = [shutil.which("node"), *(word.replace(premap.npm.NPM, bundled) for word in premap.npm.MODEL[1:]), "."]
    (tmp_path / "package.json").write_text("{}", encoding="utf-8")
    killer = tmp_path / "bin" / "npm"
    killer.parent.mkdir()
    killer.write_text("#!/bin/sh\nkill -9 $$\n", encoding="utf-8")
    killer.chmod(0o755)
    for folder, code in ((killer.parent, 137), (tmp_path / "none", 127)):
        done = subprocess.run(script, cwd=tmp_path, env={"PATH": str(folder)}, capture_output=True, text=True,
                              timeout=60, check=True)
        codes = {query: answer["returncode"] for query, answer in json.loads(done.stdout)["."].items()}
        assert codes == dict.fromkeys(premap.npm.QUERIES, code)


def test_npm_s_own_config_gives_the_registries_of_a_project_s_npmrc_at_its_root(tmp_path):
    """`npm.ORIGINS` with the image's npm: the registry of every package, a scope's, and the hosted Git names."""
    if not shutil.which("npm"):
        pytest.skip("needs Node and npm")
    manifest = _project(tmp_path, {
        "package.json": '{"name": "root", "workspaces": ["packages/*"]}',
        "packages/a/package.json": '{"name": "a", "dependencies": {"tool": "acme/tool"}}',
        ".npmrc": "registry=https://user:token@npm.corp.example/npm/\n@acme:registry=https://acme.example/npm/\n"
                  "//npm.corp.example/npm/:_authToken=token\n"})
    asked = []
    premap.write(manifest, sources=(premap.npm,), runner=lambda queries, **_: asked.extend(queries) or [
        {"returncode": 1, "stdout": "", "stderr": ""} for _ in queries])
    assert {q["cwd"] for q in asked if q["argv"] == premap.npm.ORIGINS} == {".", "packages/a"}
    bundled = str(Path(shutil.which("npm")).resolve().parents[1])
    script = [shutil.which("node"), *(word.replace(premap.npm.NPM, bundled) for word in premap.npm.ORIGINS[1:])]
    said = {folder: json.loads(subprocess.run(script, cwd=tmp_path / "project" / folder, capture_output=True, text=True,
                                              timeout=60, check=True).stdout) for folder in (".", "packages/a")}
    registries = [["*", "https://npm.corp.example"], ["@acme/", "https://acme.example"]]
    assert sorted(said["."]) == registries
    assert said["packages/a"] == [["tool", "https://github.com"]]  # npm read the root's `.npmrc`: the root states it


def test_deno_jsonc_retains_nested_workspace_imports_and_has_a_specifier_gap(tmp_path):
    manifest = _project(tmp_path, {
        "deno.jsonc": '''{
          // "imports": {"ghost": "npm:ghost@2"},
          "name": "@scope/root",
          "workspace": {"members": ["./tool",],},
          "imports": {"alias": "jsr:@std/assert@^1.0.0/mod.ts", "remote": "https://example.org/a",},
          "importMap": "imports.json",
        }''',
        "imports.json": '{"imports": {"preact": "npm:preact@10", "local": "./impl.ts"}}',
        "tool/deno.json": '{"name": "@scope/tool"}',
    })
    record = premap.write(manifest, sources=(premap.module_graph,))
    assert [(u["root"], u["name"]) for u in record["units"]] == [(".", "@scope/root"), ("tool", "@scope/tool")]
    assert [(w["tool"], w["members"]) for w in record["workspace"]] == [("deno", ["tool"])]
    assert not record.get("packages")  # an alias of an npm:, jsr: or URL specifier is no package name
    gaps = [g for g in record["gaps"] if g["kind"] == "deno_specifier_unread"]
    assert {g["path"] for g in gaps} == {"deno.jsonc", "imports.json"}
    assert all("parser" in g["detail"] and "packages" in g["detail"] and "Check" in g["remedy"] for g in gaps)


def test_an_external_deno_mapping_owns_its_specifier_gap(tmp_path):
    manifest = _project(tmp_path, {
        "app/deno.json": '{"name":"@scope/app", "importMap":"imports.json"}',
        "app/imports.json": '{"imports":{\n"alias":"npm:react@18"}}',
    })
    record = premap.write(manifest, sources=(premap.module_graph,))
    assert not record.get("packages")
    [gap] = [g for g in record["gaps"] if g["kind"] == "deno_specifier_unread"]
    assert gap["path"] == "app/imports.json" and gap["cause"] and gap["remedy"]


def test_invalid_jsonc_and_missing_import_map_do_not_erase_other_entries(tmp_path):
    manifest = _project(tmp_path, {
        "app/deno.json": '{"name":"@scope/app", "importMap":"absent.json"}',
        "bad/deno.jsonc": '{"name": (() => "computed")() }',
        "web/package.json": '{"dependencies": {"react": "^18"}}',
        "web/pnpm-lock.yaml": "packages: [broken",
    })
    record = premap.write(manifest, sources=(premap.module_graph, premap.npm_lock))
    assert [u["name"] for u in record["units"]] == ["@scope/app"]
    assert {p["name"] for p in record["packages"]} == {"react"}
    assert {g["path"] for g in record["gaps"] if g["kind"] == "manifest_unreadable"} == {
        "app/absent.json", "bad/deno.jsonc", "web/pnpm-lock.yaml"}


def test_only_standalone_named_nx_projects_are_static(tmp_path):
    manifest = _project(tmp_path, {
        "standalone/project.json": '{"name":"lib","implicitDependencies":["@scope/ui"]}',
        "other/project.json": '{"name":"@scope/ui"}',
        "workspace/nx.json": "{}",
        "workspace/apps/app/project.json": '{"name":"workspace-project"}',
        "angular.json": '{"projects":{"shop":{"root":"shop"}}}',
        "lerna.json": '{"packages":["standalone"]}',
    })
    record = premap.write(manifest, sources=(premap.module_graph, premap.nx, premap.lerna, premap.angular_workspace))
    assert {u["name"] for u in record["units"]} == {"lib", "@scope/ui"}
    assert next(u for u in record["units"] if u["name"] == "lib")["depends_on"] == ["@scope/ui"]
    assert {g["source"].partition("@")[0] for g in record["gaps"] if g["kind"] == "model_not_run"} == {
        "nx", "lerna", "angular-workspace"}


@pytest.mark.parametrize("lock,name", [
    ({"packages": {"node_modules/tool": {"resolved": "git+ssh://git@github.com/acme/tool.git#01"},
                   "node_modules/x": {"resolved": "https://registry.npmjs.org/x/-/x-1.0.0.tgz"}}}, "package-lock.json"),
    ({"dependencies": {"x": {"resolved": "http://registry.npmjs.org/x/-/x-1.0.0.tgz", "dependencies": {
        "tool": {"version": "git+ssh://git@github.com:acme/tool.git#01"}}}}}, "package-lock.json"),
    ({"packages": {"/tool/1.0.0_x@1.0.0": {"resolution": {"tarball": "ssh://github.com/tool.tgz"}},
                   "/x/1.0.0": {"resolution": {"integrity": "sha512-x"}}}}, "pnpm-lock.yaml"),
], ids=["npm", "npm-1", "pnpm-5"])
def test_a_git_dependency_says_nothing_of_the_other_packages(tmp_path, lock, name):
    """The manifest writes GitHub's address in one way and the lock in another: neither is a registry of the folder."""
    package = {"dependencies": {"tool": "git+https://github.com/acme/tool.git", "x": "^1", "near": "~/near", "old": "~2.1.0"}}
    manifest = _project(tmp_path, {"package.json": json.dumps(package), name: json.dumps(lock)})
    record = premap.write(manifest, sources=(premap.npm_lock,))
    [row], [said] = record["node_declarations"], record["package_origins"]
    assert said["origins"].pop("tool") == "ssh://github.com" and said["origins"].pop("near") == "file:"
    # pnpm writes no address for a package of the registry its settings give: the lock alone does not say it is the public one
    assert [*said["origins"]] == ([] if name.startswith("pnpm") else ["=="])
    assert "registry.npmjs.org" in said["origins"].get("==", "registry.npmjs.org")
    assert "https://github.com" in row["registries"]


def test_an_alias_in_the_lockfile_of_npm_6_is_the_package_it_names(tmp_path):
    """`ui` is the name that the project gives it. A private package under its own name must not pass for the public one."""
    lock = {"lockfileVersion": 1, "dependencies": {
        "ui": {"version": "npm:@acme/ui@1.2.0", "resolved": "https://npm.acme.example/@acme/ui/-/ui-1.2.0.tgz"},
        "x": {"version": "1.0.0", "resolved": "https://registry.npmjs.org/x/-/x-1.0.0.tgz"}}}
    manifest = _project(tmp_path, {"package.json": "{}", "package-lock.json": json.dumps(lock)})
    [said] = premap.write(manifest, sources=(premap.npm_lock,))["package_origins"]
    assert said["origins"] == {"==": "https://registry.npmjs.org", "@acme/ui": "https://npm.acme.example"}


def test_a_lockfile_is_read_without_its_package_json(tmp_path):
    """The rest of the project can stay out of the repository, or be a template that no parser reads."""
    release = {"version": "3.5.10", "resolved": "https://registry.npmjs.org/vue/-/vue-3.5.10.tgz"}
    manifest = _project(tmp_path, {
        "layer/package-lock.json": json.dumps({"lockfileVersion": 3, "packages": {"node_modules/vue": release}}),
        "web/pnpm-lock.yaml": "packages:\n  '@acme/ui@1.2.0':\n    resolution: {tarball: https://npm.acme.example/ui.tgz}\n"})
    record = premap.write(manifest, sources=(premap.npm_lock,))
    assert {row["path"]: row["origins"] for row in record["package_origins"]} == {
        "layer": {"==": "https://registry.npmjs.org"}, "web": {"@acme/ui": "https://npm.acme.example"}}
    [declaration] = record["node_declarations"]
    assert (declaration["root"], [(row["name"], row["version"]) for row in declaration["locked"]]) == ("layer", [("vue", "3.5.10")])


def test_yarn_s_locks_give_each_package_the_host_it_is_taken_from(tmp_path):
    """Yarn's own parser is in the image: a stand-in of its version reads the entries as JSON."""
    parsers = tmp_path / "parsers"
    parsers.mkdir()
    (parsers / "package.json").write_text(json.dumps({"version": mercury_readers.YARN_PARSERS, "main": "index.js"}))
    (parsers / "index.js").write_text("exports.parseSyml = JSON.parse;")
    (tmp_path / "read.cjs").write_text(mercury_readers.YARN_READ)
    (tmp_path / "yarn.lock").write_text(json.dumps({
        "x@^1.0.0": {"resolved": "https://user:token@npm.example/x/-/x-1.0.0.tgz#ab"},
        "@acme/ui@npm:^1.0.0": {"resolution": "@acme/ui@npm:1.0.0::__archiveUrl=https%3A%2F%2Fnpm.corp.example%2Fui.tgz"},
        "tool@git@git.example:acme/tool.git": {"resolution": "tool@git@git.example:acme/tool.git#commit=01"},
        "log@git+ssh://git@github.com:acme/log.git": {"resolved": "git+ssh://git@github.com:acme/log.git#01"},
        "y@npm:^1.0.0": {"resolution": "y@npm:1.0.0"}, "near@file:../near": {"resolution": "near@file:../near"}}))
    (tmp_path / "bad.lock").write_text("<<<<<<< HEAD\n")
    done = subprocess.run(["node", "read.cjs", str(parsers), "bad.lock", "yarn.lock"], cwd=tmp_path, capture_output=True,
                          text=True)
    said = json.loads(done.stdout)
    assert said["yarn.lock"]["origins"] == [
        ["x", "https://npm.example"], ["@acme/ui", "https://npm.corp.example"], ["tool", "ssh://git.example"],
        ["log", "ssh://github.com"]], done.stderr
    assert "berry" not in said["yarn.lock"]
    assert said["bad.lock"] is None  # and the other locks are read


def test_yarn_origins_are_joined_with_configuration_only_from_the_parser_answer(tmp_path):
    manifest = _project(tmp_path, {
        "package.json": "{}",
        "yarn.lock": "# https://comment.example\n",
        ".yarnrc.yml": 'npmRegistryServer: "https://user:token@corp.example/npm/"',
        "old/package.json": "{}", "old/yarn.lock": "<<<<<<< HEAD\n",
        "berry/package.json": "{}", "berry/yarn.lock": "__metadata:\n  version: 8\n",
    })
    def replay(queries):
        assert any(q["argv"][3:4] == [premap.mercury_yarn.YARN_NAME] for q in queries)
        parsed = {"old/yarn.lock": None, "yarn.lock": {"descriptors": ["near@file:./near"], "origins": [
            ["p", "https://parsed.example"], ["https://user:token@files.example/q.tgz", "https://files.example"]]},
                  "berry/yarn.lock": {"berry": True, "descriptors": [], "origins": [["odd", "https://registry.yarnpkg.com"]]}}
        return [{"returncode": 0, "stderr": "", "stdout": json.dumps(parsed)
                 if q["argv"][3:4] == [premap.mercury_yarn.YARN_NAME] else "{}"} for q in queries]

    record = premap.write(manifest, sources=(premap.npm_lock, premap.mercury_yarn), runner=replay)
    [row] = [row for row in record["node_declarations"] if row["root"] == "."]
    assert row["registries"] == ["https://corp.example", "https://files.example", "https://parsed.example"]
    said, berry = record["package_origins"]  # a key that is a URL names no package
    assert said["origins"] == {"*": "https://corp.example", "near": "file:", "p": "https://parsed.example"}
    assert berry["origins"] == {"odd": "https://registry.yarnpkg.com"}  # its other packages: the registry of the settings
    assert "old/yarn.lock" in {gap["path"] for gap in record["gaps"] if gap["kind"] == "model_failed"}
    assert "token" not in json.dumps(record) and record["units"] == []


def test_shell_arguments_are_not_commands_or_options(tmp_path):
    manifest = _project(tmp_path, {
        "package.json": json.dumps({"scripts": {
            "test": "echo 'jest --watch' && npm run spec -- 'two words'",
            "spec": "cross-env MODE=test vitest run",
            "build": "echo jest mocha 'npm run e2e' 'playwright test' 'node --test' # bun test",
            "once": "jest --testNamePattern='literal --watch'",
            "dev": "vitest --watch",
            "e2e": "npx playwright test --debug",
            "check": "node app.js --test",
            "lint": "echo 'turbo run test' && echo 'lerna run test'",
        }}),
        "other/package.json": json.dumps({"scripts": {"test": "echo 'no test specified' && node --test"}}),
    })
    record = premap.write(manifest, sources=(premap.npm_tests,))
    assert [(t["runner"], t["declared_in"]) for t in record["tests"]] == [
        ("vitest", "package.json#scripts.test"), ("jest", "package.json#scripts.once"),
        ("node:test", "other/package.json#scripts.test")]
    assert [(g["runner"], g["scripts"]) for g in record["gaps"] if g["kind"] == "tests_not_declared"] == [
        ("playwright", ["e2e"])]


def test_unreadable_package_scripts_do_not_fall_back_to_words(tmp_path, monkeypatch):
    from daodan.core.languages import _treesitter
    manifest = _project(tmp_path, {"package.json": json.dumps({"scripts": {"test": "jest '", "dev": "vite '"}})})
    sources = (premap.npm_tests, premap.npm_start)
    unread = premap.write(manifest, sources=sources)
    assert not unread.get("tests") and not unread.get("starts")
    assert any(g["kind"] == "manifest_unreadable" and "syntax" in g["detail"] for g in unread["gaps"])
    original = _treesitter.get_parser
    monkeypatch.setattr(_treesitter, "get_parser", lambda language: None if language == "bash" else original(language))
    missing = premap.write(manifest, sources=sources)
    assert not missing.get("tests") and not missing.get("starts")
    assert any(g["kind"] == "shell_grammar_unavailable" and "Restore" in g["detail"] for g in missing["gaps"])
