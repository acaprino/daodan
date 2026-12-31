"""Static inventory acceptance. No install or project command, and no Renovate report."""
import json
from pathlib import Path

import pytest

from daodan.core import mercury, premap, stack_recognition
from daodan.core.premap import npm_lock, stack_packages
from daodan.security import scan
from test_security_sources import database, record

FIXTURES = Path(__file__).parent / "fixtures/benchmarks/project-model/fixtures"
NPM = {"lodash@4.17.21", "ms@2.1.3"}


def recognize(tmp_path, files):
    manifest, _ = record(tmp_path, files, ())
    stack = stack_recognition.ensure(manifest)
    assert "stack-analyser" in stack["ran"]
    facts = premap.write(manifest, sources=(npm_lock, stack_packages))
    assert not [gap for gap in facts["gaps"] if gap["kind"] == "source_failed"]
    return stack, facts


@pytest.mark.parametrize("project, expected", [
    ("js-npm-single", NPM),
    ("js-npm-workspaces", NPM | {"kleur@4.1.5"}),
    ("js-pnpm-workspace", {"clsx@2.1.1", "ms@2.1.3", "typescript@5.6.3"}),
    ("js-yarn-berry", {"clsx@2.1.1", "ms@2.1.3"}),
    ("js-bun", {"typescript@5.6.3", "zod@3.23.8"}),
])
def test_lock_selections_reach_report(real_stack, tmp_path, database, project, expected):
    folder = FIXTURES / project
    files = {f.relative_to(folder).as_posix(): f.read_text() for f in folder.rglob("*")
             if f.name in {*mercury.LOCKS, "package-lock.json", "package.json", "pnpm-workspace.yaml"}}
    stack, facts = recognize(tmp_path, files)
    assert not [gap for gap in stack["gaps"] if gap["kind"] in {"model_partial", "evidence_malformed"}]
    report = scan.report(database, {"modules": []}, facts)
    rows = {f"{row['name']}@{row['version']}": row for row in report["components"]
            if row["ecosystem"] == "npm" and any(site["kind"] == "locked" for site in row["evidence"])}
    assert rows.keys() == expected
    assert all("origin" not in row for row in rows.values())
    assert all(site["kind"] != "installed" for row in rows.values() for site in row["evidence"])
    if project == "js-pnpm-workspace":
        site = next(e for e in rows["typescript@5.6.3"]["evidence"] if e["kind"] == "locked")
        assert site["declared_in"] == "apps/web/package.json"
        assert site["dev_only"] is True


def test_private_alias_stays_private(real_stack, tmp_path, database):
    stack, facts = recognize(tmp_path, {"package.json": {"dependencies": {"alias": "npm:real@^1.0.0"}},
        "pnpm-lock.yaml": """lockfileVersion: '9.0'
importers:
  .:
    dependencies:
      alias: {version: real@1.2.3}
packages:
  real@1.2.3:
    resolution: {tarball: 'https://reader:canary@repo.example/pkg?x=secret'}
snapshots:
  real@1.2.3: {}
"""})
    assert "canary" not in json.dumps(stack)
    report = scan.report(database, {"modules": []}, facts)
    row, = [r for r in report["components"] if r["name"] == "real" and r.get("version") == "1.2.3"]
    assert row["origin"] == "https://repo.example"
    assert row["state"] == "unsupported_source"
    assert row["evidence"][0]["alias"] == "alias"


def test_toolchain_survives_without_packages_and_invalid_lock_is_a_gap(real_stack, tmp_path):
    stack, facts = recognize(tmp_path, {".node-version": "22.1.0", "Chart.yaml": "name: example",
                                       "pnpm-lock.yaml": "lockfileVersion: '6.0'\nimporters: {}"})
    assert not facts.get("node_lockfiles")
    assert any(row["tool"] == "node" and row["version"] == "22.1.0" for row in facts["toolchains"])
    assert {"path": "Chart.yaml", "managers": ["helmv3"]} in stack["manager_files"]
    assert any(gap["kind"] == "model_partial" and gap["path"] == "pnpm-lock.yaml" for gap in stack["gaps"])


def test_invalid_sites_do_not_invalidate_other_locks():
    empty = dict(manager="pnpm", nodes=[], roots=[], edges=[], skipped=0)
    payload = {"nodeLocks": [dict(empty, path="pnpm-lock.yaml"), dict(empty, path="../pnpm-lock.yaml"),
                             dict(empty, path="a/pnpm-lock.yaml", roots=[{"to": "missing"}])]}
    gaps = []
    actual = mercury.facts(payload, {"pnpm-lock.yaml", "a/pnpm-lock.yaml"}, gaps, "stack-analyser")
    assert [row["path"] for row in actual["node_lockfiles"]] == ["pnpm-lock.yaml"]
    assert [gap["kind"] for gap in gaps] == ["evidence_malformed"] * 2


def test_cyclic_peer_graph_and_partial_locks():
    def node(key):
        return {"key": key, "name": key.split("@")[0], "version": "1.0.0"}
    lock = dict(manager="pnpm", nodes=[node(key) for key in ["prod", "dev", "shared@a", "shared@b", "test"]],
                roots=[{"to": "prod", "group": "dependencies"}, {"to": "dev", "group": "devDependencies"}],
                edges=[{"from": a, "to": b} for a, b in [("prod", "shared@a"), ("dev", "shared@b"),
                                                         ("dev", "test"), ("test", "dev")]], skipped=0)
    assert [n["key"] for n in mercury.selection_graph(lock)["nodes"] if n.get("dev_only")] == ["dev", "test"]
    lock["skipped"] = 1
    assert not any(n.get("dev_only") for n in mercury.selection_graph(lock)["nodes"])


def test_kiri_stages_mercury_for_auxiliary_parsers_only():
    from daodan.core import container_runner, stack_analyser
    from daodan.core.premap import mercury_readers

    for command in [mercury_readers.EACH, mercury_readers.YARN_LOCKS]:
        assert "command -v renovate" not in command
        setup, files, *_ = container_runner.plan("mercury", [{"env": mercury_readers.ENV}])
        assert (stack_analyser.verified_archive, None, "mercury.tgz") in files
        assert "mercury.tgz" in setup["argv"][-1]
        assert "npm install" not in setup["argv"][-1] and "renovate" not in setup["argv"][-1]
        assert "registries" not in container_runner.TOOLS["mercury"]
        assert "expressions.tgz" not in setup["argv"][-1]
    assert "renovate" not in container_runner.TOOLS
    assert "renovate" not in {source.NAME for source in premap.SOURCES}


def test_upstream_changes_separate_reader_code_from_manager_defaults(tmp_path):
    """The pinned review tool parses metadata. Neither changing file is loaded as program code."""
    from io import BytesIO
    from tarfile import TarInfo, open as tar_open
    from mercury.upstream import refresh

    def snapshot(pattern, implementation):
        archive = tmp_path / "example.tgz"
        pin = {"version": "1", "license": "test"}
        root = "package/dist/modules/manager/"
        files = {
            "package/package.json": json.dumps({"name": "renovate", **pin}),
            "package/renovate-schema.json": json.dumps({"x-renovate-version": "1", "definitions": {
                name: {"default": {"managerFilePatterns": [pattern] if name == "npm" else []}}
                for name in ("npm", "github-actions")}}),
            root + "api.js": 'api.set("npm", a); api.set("github-actions", b);',
            root + "custom/api.js": 'api.set("regex", a); api.set("jsonata", b);',
            root + "npm/extract.js": implementation,
        }
        for name in ("npm", "github-actions", "custom/regex", "custom/jsonata"):
            files[root + name + "/index.js"] = 'const categories = ["js"]; throw Error("must never run");'
        with tar_open(archive, "w:gz") as pkg:
            for name, content in files.items():
                member = TarInfo(name)
                member.size = len(content.encode())
                pkg.addfile(member, BytesIO(content.encode()))
        return refresh.managers(archive, pin)

    rows, first = snapshot("package.json", "old()")
    assert rows["npm"] == {"automatic": True, "categories": ["js"]}
    same, changed = snapshot("package.json", "newReader()")
    assert rows == same
    assert {name for name in first if first[name] != changed[name]} == {"npm"}
    assert list(refresh.differences(first, changed)) == [("npm", "changed implementation")]
    assert first["npm"]["defaults"] == changed["npm"]["defaults"]
    _, renamed = snapshot("new.json", "newReader()")
    assert list(refresh.differences(changed, renamed)) == [("npm", "changed defaults")]
    assert renamed["npm"]["defaults"] != changed["npm"]["defaults"]
    assert renamed["npm"]["implementation"] == changed["npm"]["implementation"]


def test_pnpm_members_are_confirmed_by_pnpm_and_scripts_keep_the_declared_manager(real_stack, tmp_path):
    files = {"package.json": {"name": "root", "packageManager": "pnpm@10.0.0"},
             "pnpm-workspace.yaml": "packages:\n  - 'packages/*'\n",
             "packages/site/package.json": {"name": "site", "scripts": {"bundle": "webpack serve"}}}
    manifest, _ = record(tmp_path, files, ())
    stack_recognition.ensure(manifest)

    def simulate(commands):
        [query] = commands
        assert query["env"]["DAODAN_WORKSPACE"] == "pnpm"
        assert "--recursive" in query["argv"]
        return [{"returncode": 0, "root": "/copy", "stderr": "",
                 "stdout": json.dumps([{"path": "/copy"}, {"path": "/copy/packages/site"}])}]

    facts = premap.write(manifest, sources=(npm_lock, stack_packages, premap.npm), runner=simulate)
    assert any(t["tool"] == "pnpm" and t["version"] == "10.0.0" for t in facts["toolchains"])
    assert any(w["tool"] == "pnpm" and w["members"] == ["packages/site"] for w in facts["workspace"])
    assert not facts.get("command_files")  # list --depth -1 reports paths, no script listing
    from daodan.core.premap import command_nodes
    nodes, _, gaps = command_nodes.read("packages/site/package.json", json.dumps(files["packages/site/package.json"]),
                                       npm="pnpm")
    assert not gaps
    assert nodes[0]["call"] == ["pnpm", "run", "bundle"]


def test_scalibr_change_is_local_to_its_reader_directory(tmp_path):
    from io import BytesIO
    from tarfile import TarInfo, open as tar_open
    from mercury.upstream import refresh

    def scan_reader(content):
        archive = tmp_path / "scalibr.tgz"
        with tar_open(archive, "w:gz") as pkg:
            for name in ("pnpmlock", "yarnlock", "bunlock"):
                source = content if name == "pnpmlock" else b"unchanged"
                item = TarInfo(f"osv-scalibr-abc/extractor/filesystem/language/javascript/{name}/reader.go")
                item.size = len(source)
                pkg.addfile(item, BytesIO(source))
        return refresh.extractors(archive, {"version": "abc"})

    old, new = scan_reader(b"old"), scan_reader(b"changed")
    assert old.keys() == new.keys()
    assert [key for key in old if old[key] != new[key]] == ["language/javascript/pnpmlock"]


def test_git_vertex_preserves_reachability_and_cannot_become_an_npm_package():
    lock = {"manager": "pnpm", "path": "pnpm-lock.yaml", "skipped": 0, "nonRegistry": ["git-0"],
            "nodes": [{"key": "ms@2.1.3", "name": "ms", "version": "2.1.3"}],
            "roots": [{"from": ".", "name": "external", "group": "dependencies", "to": "git-0"},
                      {"from": ".", "name": "ms", "group": "devDependencies", "to": "ms@2.1.3"}],
            "edges": [{"from": "git-0", "name": "ms", "group": "dependencies", "to": "ms@2.1.3"}]}
    gaps = []
    actual = mercury.facts({"nodeLocks": [lock]}, {"pnpm-lock.yaml", "package.json"}, gaps, "stack-analyser")
    assert not gaps
    selected = mercury.selection_graph(actual["node_lockfiles"][0])
    assert selected["nodes"] == lock["nodes"]
    assert "dev_only" not in selected["nodes"][0]
    assert selected["non_registry"] == ["git-0"]


def test_npm_snapshot_reuses_the_winning_lock_and_preserves_workspace_aliases(real_stack, tmp_path, monkeypatch):
    manifest, _ = record(tmp_path, {
        "package.json": {"name": "root", "workspaces": ["web"]},
        "web/package.json": {"name": "web", "dependencies": {"alias": "npm:real@1"}},
        "package-lock.json": {"lockfileVersion": 3, "packages": {"node_modules/stale": {"version": "0.1.0"}}},
        "npm-shrinkwrap.json": {"lockfileVersion": 3, "packages": {
            "web": {"dependencies": {"alias": "npm:real@1"}},
            "node_modules/web": {"link": True, "resolved": "web"},
            "web/node_modules/alias": {"name": "real", "version": "1.0.0",
                                       "resolved": "https://user:canary@registry.example/real.tgz"},
            "web/node_modules/alias/node_modules/transitive": {"version": "2.0.0"}}},
        "renovate.json": {"extends": ["github>private/example"]},
    }, ())
    stack = stack_recognition.ensure(manifest)
    assert any(row["id"] == "renovate" for row in stack["found"])
    assert "canary" not in json.dumps(stack)

    def unexpected(*args, **kwargs):
        pytest.fail("the verified selection already exists")

    monkeypatch.setattr(npm_lock, "locked", unexpected)
    facts = premap.write(manifest, sources=(npm_lock, stack_packages), runner=unexpected)
    [root] = [row for row in facts["node_declarations"] if row["root"] == "."]
    assert [(r["name"], r["version"], r.get("declared_in")) for r in root["locked"]] == [
        ("real", "1.0.0", "web/package.json"), ("transitive", "2.0.0", None)]
    assert {r["path"] for r in root["locked"]} == {"npm-shrinkwrap.json"}
    assert "canary" not in json.dumps(facts)


def test_archive_has_no_external_manager_runtime_or_transitive_install(mercury_package):
    assert not (mercury_package / "node_modules/renovate").exists()
    for path in [mercury_package / "package.json", *(mercury_package / "node_modules").rglob("package.json")]:
        package = json.loads(path.read_text(encoding="utf-8"))
        assert package.get("name") != "renovate", path
        for key in ("dependencies", "optionalDependencies", "peerDependencies"):
            assert "renovate" not in (package.get(key) or {}), path
