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


@pytest.mark.parametrize("fmt", ["5.0", "5.1", "5.2", "5.3", "5.4", "6.0", "6.1"])
def test_pnpm_importer_selects_one_of_two_compatible_releases(real_stack, tmp_path, database, fmt):
    old = fmt.startswith("5.")
    spec = "specifiers:\n  '@scope/example': ^2\n" if old else ""
    version = "2.1.0_react@18.1.0" if old else "2.1.0(react@18.1.0)"
    entry = version if old else "{specifier: ^2, version: " + version + "}"
    prefix = "/@scope/example/" if old else "/@scope/example@"
    files = {"package.json": {"dependencies": {"@scope/example": "^2"}},
             "pnpm-lock.yaml": f"""lockfileVersion: '{fmt}'
{spec}dependencies:
  '@scope/example': {entry}
packages:
  {prefix}{version}: {{resolution: {{integrity: sha512-A==}}, dev: false}}
  {prefix}2.3.0: {{resolution: {{integrity: sha512-B==}}, dev: true}}
"""}
    rows, findings = locked_report(tmp_path, files, database)
    direct = rows["@scope/example", "2.1.0"]
    assert [site.get("requirement") for site in direct["evidence"] if site["kind"] == "declared"] == ["^2"]
    other = rows["@scope/example", "2.3.0"]
    assert other["scope"] == ["dev"] and all(e["kind"] == "locked" for e in other["evidence"])
    assert any(hit["version"] == "2.1.0" and hit["evidence"] == direct["evidence"] for hit in findings)


def test_pnpm_importers_keep_their_own_alias_and_private_origin(real_stack, tmp_path, database):
    files = {"web/a/package.json": {"dependencies": {"paint": "^1"}},
             "web/b/package.json": {"devDependencies": {"ink": "npm:paint@^1"}},
             "web/pnpm-lock.yaml": """lockfileVersion: '6.0'
importers:
  a:
    dependencies:
      paint: {specifier: ^1, version: 1.1.0}
  b:
    devDependencies:
      ink: {specifier: 'npm:paint@^1', version: /paint@1.3.0}
packages:
  /paint@1.1.0: {resolution: {integrity: sha512-A==}, dev: false}
  /paint@1.3.0: {resolution: {tarball: 'https://reader:canary@repo.example/pkg?x=secret'}, dev: true}
"""}
    stack, facts = recognize(tmp_path, files)
    assert "canary" not in json.dumps([stack, facts])
    [lock] = facts["lockfiles"]
    assert {edge["key"] for edge in lock["requests"]} == {"/paint@1.1.0", "/paint@1.3.0"}
    report = scan.report(database, {"modules": []}, facts)
    for version, path, alias in (("1.1.0", "web/a/package.json", None), ("1.3.0", "web/b/package.json", "ink")):
        row, = [r for r in report["components"] if r.get("version") == version and r["name"] == "paint"]
        [site] = [e for e in row["evidence"] if e["kind"] == "declared"]
        assert (site["path"], site.get("alias")) == (path, alias)
        assert row["state"] == "unsupported_source"


@pytest.mark.parametrize("entry", ["{specifier: ~1.1, version: 1.1.0}", "{specifier: ^1, version: 1.1.0(react@18)}",
                                   "{specifier: ^1, version: 'link:lib'}", "{}"])
def test_pnpm_incomplete_importer_cannot_borrow_a_transitive_release(real_stack, tmp_path, database, entry):
    files = {"package.json": {"dependencies": {"paint": "^1"}},
             "pnpm-lock.yaml": f"""lockfileVersion: '6.0'
dependencies:
  paint: {entry}
packages:
  /paint@1.1.0: {{resolution: {{integrity: sha512-A==}}, dev: false}}
"""}
    _, facts = recognize(tmp_path, files)
    report = scan.report(database, {"modules": []}, facts)
    assert [row["requirement"] for row in report["unresolved"]] == ["^1"]
    assert any(row.get("version") == "1.1.0" for row in report["components"])


@pytest.mark.parametrize("parent", ["""lockfileVersion: '6.0'
importers:
  app:
    dependencies:
      paint: {specifier: ^1, version: 1.1.0}
packages:
  /paint@1.1.0: {resolution: {integrity: sha512-A==}, dev: false}
""", """lockfileVersion: '9.0'
importers:
  app:
    dependencies:
      paint: {specifier: ^1, version: 1.1.0}
packages:
  paint@1.1.0: {resolution: {integrity: sha512-A==}}
snapshots:
  paint@1.1.0: {}
"""])
def test_pnpm_member_lock_takes_precedence_and_stays_in_its_section(real_stack, tmp_path, database, parent):
    files = {"app/package.json": {"dependencies": {"paint": "^1"}, "peerDependencies": {"paint": "^1"}},
             "pnpm-lock.yaml": parent, "app/pnpm-lock.yaml": """lockfileVersion: 5.4
specifiers:
  paint: ^1
dependencies:
  paint: 1.2.0
packages:
  /paint/1.2.0: {resolution: {integrity: sha512-B==}, dev: false}
"""}
    _, facts = recognize(tmp_path, files)
    facts["workspace"] = [{"tool": "pnpm", "root": ".", "members": ["app"]}]
    report = scan.report(database, {"modules": []}, facts)
    assert {site["group"]: row.get("version") for row in report["components"]
            for site in row["evidence"] if site["kind"] == "declared"} == {
                "dependencies": "1.2.0", "peerDependencies": None}


def test_pnpm_importer_needs_a_real_site_and_a_release_from_mercury():
    doc = npm_lock.pnpm_lock("""lockfileVersion: '6.0'
importers:
  ../other:
    dependencies:
      paint: {specifier: ^1, version: 1.3.0}
  .:
    dependencies:
      paint: {specifier: ^1, version: 1.2.0}
    optionalDependencies:
      patched: {specifier: ^1, version: 1.3.0(patch_hash=abc)}
      local: {specifier: ^1, version: 1.3.0}
packages:
  /paint@1.2.0: {}
  /paint@1.3.0: {}
  /patched@1.3.0(patch_hash=abc): {}
  /local@1.3.0: {resolution: {directory: lib}}
""")
    documents = dict.fromkeys(["web", "other"], {"dependencies": {"paint": "^1"},
                                                "optionalDependencies": {"patched": "^1", "local": "^1"}})
    releases = [[name, "1.3.0", "dev"] for name in ("paint", "patched", "local")]
    assert not list(npm_lock._pnpm_requests(doc, "@", "web", documents, releases))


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


def test_override_needs_the_right_parent_slot_target_and_release(real_stack, tmp_path):
    from daodan.core import technologies

    doc = {"dependencies": {"parent": "^1"}, "overrides": {
        "parent@1": {".": "$parent", "leaf": "npm:@shop/fork@^2", "wrong": "^3", "scoped": "^1"},
        "sibling": {"unrelated": "^3"}, "missing": "2", "unchanged": "4"}}
    lock = {"lockfileVersion": 3, "packages": {
        "": {"dependencies": doc["dependencies"]},
        "node_modules/parent": {"version": "1.1.0", "dependencies": {
            "leaf": "1", "wrong": "^1", "scoped": "1", "unrelated": "^3", "unchanged": "4"}},
        "node_modules/leaf": {"name": "@shop/fork", "version": "2.1.0"},
        "node_modules/wrong": {"version": "1.0.0"},
        "node_modules/scoped": {"version": "1.1.0"},
        "node_modules/parent/node_modules/scoped": {"version": "2.1.0"},
        "node_modules/unrelated": {"version": "3.2.0"},
        "node_modules/missing": {"version": "2.0.0"},
        "node_modules/unchanged": {"version": "4.0.1"}}}
    manifest, _ = record(tmp_path, {"package.json": doc, "package-lock.json": lock}, ())
    stack = stack_recognition.ensure(manifest)
    facts = premap.write(manifest, sources=(npm_lock, stack_packages))
    [unit] = facts["node_declarations"]
    assert len(unit["overrides"]) == 7
    assert next(r for r in unit["overrides"] if r["name"] == "parent")["locations"] == ["node_modules/parent"]
    assert {row["name"] for row in facts["packages"]} == {"parent"}
    assert {row["lock"] for row in unit["overrides"]} == {"package-lock.json"}
    graph = {"modules": [
        {"name": kind, "id": kind, "kind": kind, "paths": ["."], "provenance": "build",
         "manifests": [path], "files": ["package.json", "package-lock.json"]}
        for kind, path in [("npm-package", "package.json"), ("python-project", "pyproject.toml"),
                           ("nx-project", "package.json")]]}

    def derive(facts):
        return technologies.derive(manifest, {"entries": []}, facts, recognized=stack,
                                   inputs=("digest", str(tmp_path), {}, graph))

    def ruled(unit):
        return {row["name"] for row in unit.get("resolved_libraries", ()) if row.get("role") == "override"}

    result = derive(facts)
    app, sibling, built = result["modules"]
    pins = {row["name"]: row for row in app["resolved_libraries"]}
    assert set(pins) == {"parent", "@shop/fork", "unchanged"}
    assert len(app["resolved_libraries"]) == len(pins)
    assert pins["parent"]["direct"] and "role" not in pins["parent"]
    assert not pins["@shop/fork"]["direct"] and pins["@shop/fork"]["alias"] == "leaf"
    assert pins["@shop/fork"]["location"] == "node_modules/leaf"
    assert pins["unchanged"]["role"] == "override"
    # The folder is the same. Only the units built from the manifest have a part in its rules, whatever their kind.
    assert not ruled(sibling) and {row["name"] for row in built["resolved_libraries"]} == set(pins)
    assert not any(map(ruled, derive({**facts, "excluded": [{"path": "package.json", "why": "generated"}]})["modules"]))
    report = scan.report(None, result, facts)
    evidence = [e for row in report["components"] if row["name"] == "@shop/fork" for e in row["evidence"]]
    assert {e["kind"] for e in evidence} == {"locked"}
    del graph["modules"][2], graph["modules"][0]["manifests"]  # no model says who builds from the manifest
    assert all(map(ruled, derive(facts)["modules"]))


@pytest.mark.parametrize("request_text, parent_rule, applies", [("*", {}, True), ("*", {".": "2"}, True), ("2", {}, False)])
def test_override_key_is_matched_against_the_request_not_the_selected_release(real_stack, tmp_path, request_text,
                                                                              parent_rule, applies):
    """npm 11.21.3 and 12.2.3 install `leaf` 3.0.0 in the first two cases and keep 1.x in the last one: the range of a
    key meets the range that was asked for, and the parent keeps its rules when it is a release outside the key."""
    doc = {"dependencies": {"app": "1"}, "overrides": {"parent@1": {**parent_rule, "leaf": "3"}}}
    lock = {"lockfileVersion": 3, "packages": {
        "": {"dependencies": doc["dependencies"]},
        "node_modules/app": {"version": "1.0.0", "dependencies": {"parent": request_text}},
        "node_modules/parent": {"version": "2.0.0", "dependencies": {"leaf": "1"}},
        "node_modules/leaf": {"version": "3.0.0" if applies else "1.0.0"}}}
    _, facts = recognize(tmp_path, {"package.json": doc, "package-lock.json": lock})
    [unit] = facts["node_declarations"]
    leaf = next(r for r in unit["overrides"] if r["name"] == "leaf")
    assert leaf["locations"] == (["node_modules/leaf"] if applies else [])


def _npm(packages, requests):
    return {"lockfileVersion": 3, "packages": {"": {"workspaces": ["web"]}, "web": {"dependencies": requests},
                                               "node_modules/web": {"resolved": "web", "link": True}, **packages}}


REQUEST = {"dependencies": {"paint": "^1"}}
SPACE = {"web/package.json": REQUEST}
MOVED = {
    "npm": {**SPACE, "package.json": {"workspaces": ["web"], "overrides": {"paint": "2"}},
            "package-lock.json": _npm({"node_modules/paint": {"version": "2.0.0"}}, REQUEST["dependencies"])},
    "npm-fork": {**SPACE, "package.json": {"workspaces": ["web"], "overrides": {"paint": "npm:@shop/fork@2"}},
                 "package-lock.json": _npm({"node_modules/paint": {"name": "@shop/fork", "version": "2.0.0"}},
                                           REQUEST["dependencies"])},
    "pnpm": {"package.json": {**REQUEST, "pnpm": {"overrides": {"paint": "2"}}}, "pnpm-lock.yaml": """lockfileVersion: '9.0'
overrides: {paint: '2'}
importers:
  .:
    dependencies:
      paint: {specifier: '2', version: 2.0.0}
packages:
  paint@2.0.0: {resolution: {integrity: sha512-A==}}
snapshots:
  paint@2.0.0: {}
"""},
    "yarn": {"package.json": {"name": "shop", **REQUEST, "resolutions": {"paint": "2.0.0"}}, "yarn.lock": """__metadata:
  version: 10
"paint@npm:2.0.0":
  version: 2.0.0
  resolution: "paint@npm:2.0.0"
  checksum: 10/abc
  languageName: node
  linkType: hard
"shop@workspace:.":
  version: 0.0.0-use.local
  resolution: "shop@workspace:."
  dependencies:
    paint: "npm:^1"
  languageName: unknown
  linkType: soft
"""},
    "bun": {"package.json": {**REQUEST, "overrides": {"paint": "2"}}, "bun.lock": """{"lockfileVersion": 1,
  "workspaces": {"": {"name": "shop", "dependencies": {"paint": "^1"}}}, "overrides": {"paint": "2"},
  "packages": {"paint": ["paint@2.0.0", "", {}, "sha512-A=="]}}"""},
}


@pytest.mark.parametrize("case", MOVED)
def test_a_request_that_an_override_moved_has_the_release_at_its_place(real_stack, tmp_path, database, case):
    _, facts = recognize(tmp_path, MOVED[case])
    assert not facts["gaps"]
    if case.startswith("npm"):
        facts["workspace"] = [{"tool": "npm", "root": ".", "members": ["web"]}]
    report = scan.report(database, {"modules": []}, facts)
    [row] = [row for row in report["components"] if row["ecosystem"] == "npm"]
    [declared] = [site for site in row["evidence"] if site["kind"] == "declared"]
    assert (row["name"], row["version"]) == ("@shop/fork" if case == "npm-fork" else "paint", "2.0.0")
    assert declared["requirement"] == "^1" and declared.get("alias") == ("paint" if case == "npm-fork" else None)
    assert not report["unresolved"]


@pytest.mark.parametrize("case", ["npm", "bun"])
def test_a_lock_older_than_a_request_answers_nothing_without_an_override(real_stack, tmp_path, database, case):
    files = {path: {k: v for k, v in text.items() if k != "overrides"} if path == "package.json" else text
             for path, text in MOVED[case].items()}
    if case == "bun":
        files["bun.lock"] = files["bun.lock"].replace('"overrides": {"paint": "2"},', "")
    _, facts = recognize(tmp_path, files)
    facts["workspace"] = [{"tool": "npm", "root": ".", "members": ["web"]}] if case == "npm" else []
    report = scan.report(database, {"modules": []}, facts)
    assert [row["requirement"] for row in report["unresolved"]] == ["^1"]


@pytest.mark.parametrize("case", ["npm", "npm-key", "npm-legacy-peer", "pnpm", "bun"])
def test_a_rule_answers_only_the_requests_that_it_moved(real_stack, tmp_path, database, case):
    """The release that a rule chose for `cart` stands where the request of `web` is looked up. npm and pnpm refuse this
    lockfile, older than that request, and npm with `legacy-peer-deps` accepts it."""
    web = {"peerDependencies" if case == "npm-legacy-peer" else "dependencies": {"paint": "^3"}}
    root = {"dependencies": {"cart": "1.0.0"}}
    rules = {"npm": {"cart": {"paint": "2.0.0"}}, "npm-key": {"paint@1": "2.0.0"}, "npm-legacy-peer": {"paint": "2.0.0"},
             "pnpm": {"cart>paint": "2.0.0"}, "bun": {"cart": {"paint": "2.0.0"}}}[case]
    lock = {"pnpm": {"pnpm-lock.yaml": {
        "lockfileVersion": "9.0", "overrides": rules,
        "importers": {".": {"dependencies": {"cart": {"specifier": "1.0.0", "version": "1.0.0"}}}, "web": {
            "dependencies": {"paint": {"specifier": "2.0.0", "version": "2.0.0"}}}},
        "packages": {"cart@1.0.0": {}, "paint@2.0.0": {}},
        "snapshots": {"cart@1.0.0": {"dependencies": {"paint": "2.0.0"}}, "paint@2.0.0": {}}}},
        "bun": {"bun.lock": {
            "lockfileVersion": 1, "overrides": rules,
            "workspaces": {"": {"name": "shop", **root}, "web": {"name": "web", **web}},
            "packages": {"cart": ["cart@1.0.0", "", {"dependencies": {"paint": "^1"}}, ""],
                         "web": ["web@workspace:web"], "paint": ["paint@2.0.0", "", {}, ""]}}},
    }.get(case) or {"package-lock.json": {"lockfileVersion": 3, "packages": {
        "": {**root, "workspaces": ["web"]}, "web": web, "node_modules/web": {"resolved": "web", "link": True},
        "node_modules/cart": {"version": "1.0.0", "dependencies": {"paint": "^1"}, "peerDependencies": {
            "wax": "1"} if case == "npm-legacy-peer" else {}},
        "node_modules/paint": {"version": "2.0.0"}}}}
    _, facts = recognize(tmp_path, {
        "package.json": {**root, "workspaces": ["web"], **({"pnpm": {"overrides": rules}} if case == "pnpm" else {
            "overrides": rules})}, "web/package.json": web, **lock})
    facts["workspace"] = [{"tool": case.partition("-")[0], "root": ".", "members": ["web"]}]
    unit = next(row for row in facts["node_declarations"] if row["root"] == ".")
    assert [len(rule["locations"]) for rule in unit["overrides"]] == [1]  # for the paint of cart
    report = scan.report(database, {"modules": []}, facts)
    assert [row["requirement"] for row in report["unresolved"]] == ["^3"]


@pytest.mark.parametrize("case", ["pnpm", "yarn", "bun"])
def test_an_override_of_a_direct_dependency_keeps_it_direct(real_stack, tmp_path, case):
    from daodan.core import technologies

    manifest, _ = record(tmp_path, MOVED[case], ())
    stack = stack_recognition.ensure(manifest)
    facts = premap.write(manifest, sources=(npm_lock, stack_packages))
    graph = {"modules": [{"name": "shop", "id": "shop", "kind": "npm-package", "paths": ["."], "provenance": "build",
                          "manifests": ["package.json"], "files": list(MOVED[case])}]}
    result = technologies.derive(manifest, {"entries": []}, facts, recognized=stack,
                                 inputs=("digest", str(tmp_path), {}, graph))
    [pin] = result["modules"][0]["resolved_libraries"]
    assert (pin["name"], pin["version"], pin["direct"], pin["role"]) == ("paint", "2.0.0", True, "override")


def test_two_lockfiles_that_move_a_request_to_different_releases_leave_it_open(real_stack, tmp_path, database):
    own = MOVED["pnpm"]
    files = {"package.json": {"workspaces": ["web"], "overrides": {"paint": "3"}},
             "package-lock.json": _npm({"web/node_modules/paint": {"version": "3.0.0"}}, REQUEST["dependencies"]),
             "web/package.json": own["package.json"], "web/pnpm-lock.yaml": own["pnpm-lock.yaml"]}
    _, facts = recognize(tmp_path, files)
    assert [rule["locations"] for unit in facts["node_declarations"] for rule in unit["overrides"]] == [
        ["web/node_modules/paint"], ["paint@2.0.0"]]
    report = scan.report(database, {"modules": []}, facts)
    assert [row["requirement"] for row in report["unresolved"]] == ["^1"]


def test_each_request_that_one_rule_moved_has_the_release_at_its_own_place(real_stack, tmp_path, database):
    lock = _npm({"": {"workspaces": ["api", "web"]}, "api": REQUEST, "node_modules/api": {"resolved": "api", "link": True},
                 "node_modules/paint": {"version": "2.0.0"}, "web/node_modules/paint": {"version": "3.0.0"}},
                REQUEST["dependencies"])
    _, facts = recognize(tmp_path, {
        "package.json": {"workspaces": ["api", "web"], "overrides": {"paint": ">=2"}}, "package-lock.json": lock,
        "api/package.json": REQUEST, "web/package.json": REQUEST})
    facts["workspace"] = [{"tool": "npm", "root": ".", "members": ["api", "web"]}]
    report = scan.report(database, {"modules": []}, facts)
    assert {site["path"]: row["version"] for row in report["components"] for site in row["evidence"]
            if site["kind"] == "declared"} == {"api/package.json": "2.0.0", "web/package.json": "3.0.0"}
    assert not report["unresolved"]


def test_an_override_of_one_parent_moves_no_direct_request(real_stack, tmp_path, database):
    files = {"package.json": {"dependencies": {"cart": "1", "paint": "^1"}, "overrides": {"cart": {"paint": "2"}}},
             "package-lock.json": {"lockfileVersion": 3, "packages": {
                 "": {"dependencies": {"cart": "1", "paint": "^1"}},
                 "node_modules/cart": {"version": "1.0.0", "dependencies": {"paint": "1"}},
                 "node_modules/cart/node_modules/paint": {"version": "2.0.0"},
                 "node_modules/paint": {"version": "1.5.0"}}}}
    _, facts = recognize(tmp_path, files)
    [unit] = facts["node_declarations"]
    assert [rule["locations"] for rule in unit["overrides"]] == [["node_modules/cart/node_modules/paint"]]
    report = scan.report(database, {"modules": []}, facts)
    assert {(row["version"], site["kind"]) for row in report["components"] if row["name"] == "paint"
            for site in row["evidence"]} == {("2.0.0", "locked"), ("1.5.0", "locked"), ("1.5.0", "declared")}


@pytest.mark.parametrize("manifest, locks, rules, reasons", [
    ({"packageManager": "yarn@1.22.22", "overrides": {"paint": "2"}, "resolutions": {"paint": "3.0.0"}},
     ("package-lock.json", "yarn.lock"), {"overrides": None, "resolutions": "yarn.lock"}, ["unread"]),
    ({"engines": {"npm": "^7"}, "overrides": {"paint": "2"}}, ("package-lock.json",), {"overrides": None}, ["old-npm"]),
    ({"engines": {"npm": "8.2.0"}, "overrides": {"paint": "2"}}, ("package-lock.json",), {"overrides": None}, ["old-npm"]),
    ({"engines": {"npm": "8.3.0"}, "overrides": {"paint": "2"}}, ("package-lock.json",), {"overrides": "package-lock.json"}, []),
    ({"engines": {"npm": "^8"}, "overrides": {"paint": "2"}}, ("package-lock.json",), {"overrides": "package-lock.json"}, []),
    ({"engines": {"npm": "please use yarn"}, "overrides": {"paint": "2"}}, ("package-lock.json",),
     {"overrides": "package-lock.json"}, []),
    ({"overrides": {"paint": "2"}}, (), {"overrides": None}, ["alone"]),
    # The manager in use reads the field, and its lockfile is not here.
    ({"engines": {"npm": ">=12"}, "overrides": {"paint": "2"}}, ("npm-shrinkwrap.json",), {"overrides": None}, ["alone"]),
    ({"packageManager": "npm@11.6.0", "overrides": {"paint": "2"}}, ("bun.lock",), {"overrides": None}, ["alone"]),
    ({"packageManager": "pnpm@9.0.0", "resolutions": {"paint": "3.0.0"}}, ("yarn.lock",), {"resolutions": None}, ["alone"]),
    ({"packageManager": "yarn@4.5.0", "resolutions": {"paint": "2"}}, ("package-lock.json",), {"resolutions": None}, ["alone"]),
    ({"resolutions": {"paint": "2"}}, ("package-lock.json",), {"resolutions": None}, ["unread"]),
    ({"overrides": {"paint": "2", "@": "1"}}, ("package-lock.json",), {}, ["refused"]),
])
def test_only_the_package_manager_in_use_says_where_an_override_applies(real_stack, tmp_path, manifest, locks, rules, reasons):
    files = {"package.json": {"dependencies": {"cart": "1"}, **manifest},
             "package-lock.json": {"lockfileVersion": 3, "packages": {
                 "": {"dependencies": {"cart": "1"}},
                 "node_modules/cart": {"version": "1.0.0", "dependencies": {"paint": "1"}},
                 "node_modules/paint": {"version": "2.0.0"}}},
             "yarn.lock": """# yarn lockfile v1
cart@1:
  version "1.0.0"
  resolved "https://registry.yarnpkg.com/cart/-/cart-1.0.0.tgz#a"
  dependencies:
    paint "1"
paint@3.0.0:
  version "3.0.0"
  resolved "https://registry.yarnpkg.com/paint/-/paint-3.0.0.tgz#b"
""",
             "bun.lock": {"lockfileVersion": 1, "workspaces": {"": {"dependencies": {"cart": "1"}}},
                          "overrides": {"paint": "2"}, "packages": {
                              "cart": ["cart@1.0.0", "", {"dependencies": {"paint": "1"}}, ""],
                              "paint": ["paint@2.0.0", "", {}, ""]}}}
    files["npm-shrinkwrap.json"] = files["package-lock.json"]
    stack, facts = recognize(tmp_path, {path: files[path] for path in ("package.json", *locks)})
    [unit] = facts["node_declarations"]
    assert {rule["group"]: rule.get("lock") for rule in unit.get("overrides", ())} == rules
    said = {detail: reason for reason, (_, detail, _) in mercury.OVERRIDE_GAPS.items()}
    gaps = [gap for gap in [*stack["gaps"], *facts["gaps"]] if gap["kind"].startswith("override_")]
    assert [said[gap["detail"]] for gap in gaps] == reasons
    assert all(gap["path"] == "package.json" and gap["remedy"] for gap in gaps)


def test_a_rule_without_a_place_never_enters_the_inventory(real_stack, tmp_path, database):
    from daodan.security.coverage import coverage_gaps

    stack, facts = recognize(tmp_path, {"package.json": {"overrides": {"paint": "2"}, "resolutions": {"paint": "2"}},
                                        "package-lock.json": {"lockfileVersion": 3, "packages": {"": {}}}})
    assert len(facts["node_declarations"][0]["overrides"]) == 2
    assert not scan.report(database, {"modules": []}, facts)["components"]
    # An idle rule hides no package, so it leaves the coverage whole.
    assert [gap["kind"] for gap in stack["gaps"]] == ["override_inactive"] and not list(coverage_gaps(stack, facts))


def test_a_newer_lock_keeps_its_releases_and_ties_no_request(real_stack, tmp_path, database):
    stack, facts = recognize(tmp_path, {
        "package.json": {"dependencies": {"paint": "^1"}}, "pnpm-lock.yaml": """{
	"lockfileVersion": "13.0",
	"projects": {".": {"dependencies": {"cart": "1.0.0", "paint": {"specifier": "2", "version": "2.0.0"}}}},
	"packages": {
		"cart@1.0.0": {"integrity": "sha512-A==", "dependencies": {"paint": "1.5.0"}},
		"paint@1.5.0": {"integrity": "sha512-B=="},
		"paint@2.0.0": {"integrity": "sha512-C=="},
	},
}
"""})
    assert [(gap["kind"], gap["path"]) for gap in stack["gaps"]] == [("lock_format_unsupported", "pnpm-lock.yaml")]
    report = scan.report(database, {"modules": []}, facts)
    assert {row["version"] for row in report["components"] if row.get("version")} == {"1.0.0", "1.5.0", "2.0.0"}
    assert [row["requirement"] for row in report["unresolved"]] == ["^1"]


def test_a_folder_name_and_a_byte_order_mark_lose_no_lock(real_stack, tmp_path):
    lock = {"lockfileVersion": 3, "packages": {
        "": {"workspaces": ["app/*"]}, "app/il conto è qui": {"dependencies": {"paint": "1"}},
        "node_modules/conto": {"resolved": "app/il conto è qui", "link": True},
        "app/il conto è qui/node_modules/paint": {"version": "1.5.0"}}}
    _, facts = recognize(tmp_path, {
        "package.json": "\ufeff" + json.dumps({"workspaces": ["app/*"]}),
        "app/il conto è qui/package.json": {"name": "conto", "dependencies": {"paint": "1"}},
        "package-lock.json": "\ufeff" + json.dumps(lock)})
    assert not facts["gaps"]
    root = next(row for row in facts["node_declarations"] if row["root"] == ".")
    assert [(row["version"], row["declared_in"]) for row in root["locked"]] == [("1.5.0", "app/il conto è qui/package.json")]


def test_override_with_a_foreign_manager_cannot_claim_an_npm_lock(real_stack, tmp_path):
    doc = {"packageManager": "pnpm@10.0.0", "dependencies": {"parent": "^1"}, "overrides": {"leaf": "2"}}
    lock = {"lockfileVersion": 2, "packages": {
        "": {"dependencies": doc["dependencies"]},
        "node_modules/parent": {"version": "1.1.0", "dependencies": {"leaf": "1"}},
        "node_modules/leaf": {"version": "2.0.0"}}}
    _, facts = recognize(tmp_path, {"package.json": doc, "package-lock.json": lock})
    [unit] = facts["node_declarations"]
    [rule] = unit["overrides"]
    assert rule["name"] == "leaf" and "locations" not in rule


@pytest.mark.parametrize("fmt, key", [("6.0", "/paint@2.0.0"), ("5.4", "/paint/2.0.0")])
def test_a_rule_beside_a_lockfile_that_mercury_does_not_relate_has_a_gap(real_stack, tmp_path, fmt, key):
    stack, facts = recognize(tmp_path, {
        "package.json": {"dependencies": {"paint": "^1"}, "pnpm": {"overrides": {"paint": "2"}}},
        "pnpm-lock.yaml": f"lockfileVersion: '{fmt}'\noverrides: {{paint: '2'}}\nspecifiers: {{paint: '2'}}\n"
                          f"dependencies: {{paint: 2.0.0}}\npackages:\n  {key}: {{dev: false}}\n"})
    [rule] = facts["node_declarations"][0]["overrides"]
    assert "lock" not in rule
    assert ("override_unresolved", "pnpm-lock.yaml") in {(gap["kind"], gap["path"]) for gap in stack["gaps"]}


def test_override_rules_need_a_current_scanner_and_a_verified_manifest():
    from daodan.core import stack_analyser

    rule = {"path": "pnpm-workspace.yaml", "selector": [{"name": "paint", "range": "<2"}],
            "group": "pnpm.overrides", "name": "paint", "version": "^2"}
    gaps = []
    inventory = mercury.facts({"nodeOverrides": [rule, {**rule, "path": "../pnpm-workspace.yaml"},
                                                {**rule, "selector": [{"name": "https://private"}]},
                                                {**rule, "selector": []}, {**rule, "selector": rule["selector"] * 33}]},
                              {rule["path"]}, gaps, "stack-analyser")
    assert len(gaps) == 4 and inventory == {"node_overrides": [rule]}
    lock = {"path": "pnpm-lock.yaml", "manager": "pnpm", "skipped": 0, "edges": [], "roots": [],
            "nodes": [{"key": "paint@2.0.0", "name": "paint", "version": "2.0.0"},
                      {"key": "oil@2.0.0", "name": "oil", "version": "2.0.0"}]}
    placed = {**rule, "lock": "pnpm-lock.yaml", "locations": ["paint@2.0.0"]}
    asked = {"from": "web", "to": "paint@2.0.0"}
    gaps = []
    inventory = mercury.facts({"nodeLocks": [lock], "nodeOverrides": [
        {**placed, "requests": [asked, {**asked, "from": "gone"}]}, {**placed, "requests": [{**asked, "to": "oil@2.0.0"}]},
        {**placed, "requests": [{**asked, "from": "../web"}]}, {**rule, "requests": [asked]}]},
        {rule["path"], lock["path"], "web/package.json"}, gaps, "stack-analyser")
    assert len(gaps) == 3 and inventory["node_overrides"] == [
        {**placed, "requests": [{"declared_in": "web/package.json", "to": "paint@2.0.0"}]}]
    gaps = []
    inventory = mercury.facts({"nodeLocks": [lock], "nodeOverrides": [
        placed, {**placed, "path": "pnpm-lock.yaml"}, {**placed, "locations": ["oil@2.0.0"]},  # another package
        {**placed, "locations": ["paint@3.0.0"]}, {**placed, "lock": "app/pnpm-lock.yaml", "locations": []},
        {**rule, "locations": []}]},
        {rule["path"], lock["path"], "app/pnpm-lock.yaml"}, gaps, "stack-analyser")
    assert len(gaps) == 4 and inventory["node_overrides"] == [placed, {**placed, "path": "pnpm-lock.yaml"}]
    stack = {**inventory, "ran": ["stack-analyser"], "package_source": stack_analyser.VERSION}
    assert npm_lock.stack_inputs(stack) != npm_lock.stack_inputs({**stack, "node_overrides": []})
    assert npm_lock._overrides({**stack, "package_source": "old"}) == []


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


@pytest.mark.parametrize("npm, lock, version", [
    (None, "npm-shrinkwrap.json", "1.0.0"), (">=9", "npm-shrinkwrap.json", "1.0.0"), (">=12", "package-lock.json", "2.0.0")])
def test_npm_12_reads_package_lock_alone(real_stack, tmp_path, npm, lock, version):
    def locked(release):
        return {"lockfileVersion": 3, "packages": {"": {"dependencies": {"paint": "*"}}, "node_modules/paint": {"version": release}}}

    files = {"package.json": {"dependencies": {"paint": "*"}, **({"engines": {"npm": npm}} if npm else {})},
             "npm-shrinkwrap.json": locked("1.0.0")}
    _, facts = recognize(tmp_path / "both", {**files, "package-lock.json": locked("2.0.0")})
    [unit] = facts["node_declarations"]
    assert [(row["path"], row["version"]) for row in unit["locked"]] == [(lock, version)]
    assert facts["gaps"] == []
    _, facts = recognize(tmp_path / "alone", files)
    [unit] = facts["node_declarations"]
    assert bool(unit.get("locked")) is (lock == "npm-shrinkwrap.json")
    assert [(gap["kind"], gap["path"]) for gap in facts["gaps"]] == (
        [] if unit.get("locked") else [("lock_format_unsupported", "npm-shrinkwrap.json")])


@pytest.mark.parametrize("shrinkwrap, lock, npm, known", [
    (1, None, ">=12", set()), (1, 1, ">=12", {"2.0.0"}), (1, 3, ">=12", {"2.0.0"}), (3, 1, ">=12", {"2.0.0"}),
    (1, 1, ">=9", {"1.0.0"}), (1, 3, ">=9", {"1.0.0"}), (3, 1, ">=9", {"1.0.0"})])
def test_one_lockfile_of_npm_speaks_for_a_folder_whatever_its_format(real_stack, tmp_path, database, shrinkwrap, lock, npm,
                                                                    known):
    def written(form, release):
        return {"lockfileVersion": form, **({"dependencies": {"paint": {"version": release}}} if form == 1 else {
            "packages": {"": {"dependencies": {"paint": "*"}}, "node_modules/paint": {"version": release}}})}

    _, facts = recognize(tmp_path, {
        "package.json": {"dependencies": {"paint": "*"}, "engines": {"npm": npm}},
        "npm-shrinkwrap.json": written(shrinkwrap, "1.0.0"), **({"package-lock.json": written(lock, "2.0.0")} if lock else {})})
    report = scan.report(database, {"modules": []}, facts)
    assert {row["version"] for row in report["components"] if row.get("version")} == known
    assert len(report["unresolved"]) == (not known)


def test_archive_has_no_external_manager_runtime_or_transitive_install(mercury_package):
    assert not (mercury_package / "node_modules/renovate").exists()
    for path in [mercury_package / "package.json", *(mercury_package / "node_modules").rglob("package.json")]:
        package = json.loads(path.read_text(encoding="utf-8"))
        assert package.get("name") != "renovate", path
        for key in ("dependencies", "optionalDependencies", "peerDependencies"):
            assert "renovate" not in (package.get(key) or {}), path


@pytest.mark.parametrize("file, kind, graph", [
    ("uv.lock", "pypi", {"edges": [[0, 1]]}),
    ("Cargo.lock", "cargo", {"roots": [[True, "cargo:shop"]]}),
    ("Gemfile.lock", "gem", {"roots": [[0, "dev"]]}),
    ("uv.lock", "pypi", {"roots": [[0, "cargo:shop"]]}),
    ("uv.lock", "pypi", {"edges": [[-1, 0]]}),
    ("uv.lock", "pypi", {"partial": 1}),
    ("uv.lock", "pypi", {"extraComplete": [1]}),
    ("uv.lock", "pypi", {"extraComplete": [True], "conditional": [[1, 2]]}),
    ("uv.lock", "pypi", {"conditional": [[True, 0]]}),
    ("uv.lock", "pypi", {"markers": ["x"], "conditional": [["dev", 0, True]]}),
    ("uv.lock", "pypi", {"markers": ["x"], "conditional": [[False, 0, 0]]}),
    ("uv.lock", "pypi", {"markers": ["x"], "conditional": [["prod", 1, 0]]}),
    ("uv.lock", "pypi", {"markers": ["x"], "conditional": [[0, 0, -1]]}),
    ("uv.lock", "pypi", {"markers": ["x"], "conditional": [["test", 0, 0]]}),
    ("uv.lock", "pypi", {"markers": [42], "conditional": [[0, 0, 0]]}),
    ("uv.lock", "pypi", {"markers": ["https://reader:canary@example.org"], "conditional": [[0, 0, 0]]}),
    ("uv.lock", "pypi", {"markers": ["x" * 1025], "conditional": [[0, 0, 0]]}),
    ("Cargo.lock", "cargo", {"markers": ["x"]}),
    ("Cargo.lock", "cargo", {"extraComplete": [True]}),
    ("Gemfile.lock", "gem", {"conditional": [[0, 0]]}),
])
def test_bad_graph_never_retargets_a_release(file, kind, graph):
    bad = {"path": file, "type": kind, "packages": [["one", "1.0.0"]], **graph}
    good = {"path": "api/uv.lock", "type": "pypi", "packages": [["two", "2"]]}
    found = []
    _, gaps = stack_recognition.found({"lockfiles": [bad, good]}, {"entries": []},
                                      {file, good["path"]}, (), lockfiles=found)
    assert [row["path"] for row in found] == ["api/uv.lock"]
    assert {"kind": "evidence_malformed", "count": 1} in gaps


def test_a_partial_graph_cannot_prove_development_only():
    lock = {"path": "uv.lock", "packages": [["only", "1"], ["both", "2"], ["lost", "3"]],
            "ecosystem": "pypi", "roots": [[0, "dev"], [1, "prod"]], "edges": [[0, 1]], "partial": True}
    [row] = mercury.grouped_locks([lock], [])
    assert row["packages"] == [["only", "1"], ["both", "2", "prod", "dev"], ["lost", "3"]]
    assert lock["packages"][1] == ["both", "2"]


@pytest.mark.parametrize("requested", [False, True])
def test_only_a_reachable_broken_uv_extra_makes_a_gap(requested):
    lock = {"path": "uv.lock", "type": "pypi", "packages": [["runner", "1"]],
            "roots": [[0, "dev"]], "extraComplete": [False], "edges": [[0, 1]] if requested else []}
    found = []
    _, gaps = stack_recognition.found({"lockfiles": [lock]}, {"entries": []}, {"uv.lock"}, (), lockfiles=found)
    assert any(gap["kind"] == "model_partial" for gap in gaps) is requested
    [row] = mercury.grouped_locks(found, [])
    assert row["packages"] == ([["runner", "1"]] if requested else [["runner", "1", "dev"]])
    assert not set(row).intersection(mercury.GRAPH_FIELDS)


def test_uv_markers_on_an_extra_follow_only_reachable_paths():
    lock = {"path": "uv.lock", "ecosystem": "pypi", "packages": [["web", "1"], ["maybe", "1"], ["leaf", "1"]],
            "roots": [[0, "prod"], [2, "dev"]], "extraComplete": [True], "edges": [[3, 1]],
            "markers": ["sys_platform == 'win32'"], "conditional": [[1, 2, 0]]}
    [inactive] = mercury.grouped_locks([lock], [])
    assert inactive["packages"][2] == ["leaf", "1", "dev"]
    lock["conditional"].append([0, 3, 0])
    [conditional] = mercury.grouped_locks([lock], [])
    assert conditional["packages"] == [["web", "1", "prod"], ["maybe", "1"], ["leaf", "1"]]


def test_uv_marked_ancestor_keeps_ordinary_groups_without_enabling_an_extra():
    lock = {"path": "uv.lock", "ecosystem": "pypi", "packages": [["web", "1"], ["api", "1"], ["log", "1"]],
            "roots": [[2, "dev"]], "edges": [[0, 1], [1, 3], [3, 2]],
            "markers": ["sys_platform == 'win32'"], "conditional": [["prod", 0, 0]],
            "extraComplete": [True]}
    [row] = mercury.grouped_locks([lock], [])
    assert row["packages"] == [["web", "1", "prod"], ["api", "1", "prod"], ["log", "1"]]
    lock.update(roots=[[0, "dev"]], edges=[[1, 3], [3, 2]], conditional=[[0, 1, 0]])
    [row] = mercury.grouped_locks([lock], [])
    assert row["packages"] == [["web", "1", "dev"], ["api", "1", "dev"], ["log", "1"]]


@pytest.mark.parametrize("marker", ["", "not a marker", "extra == 'debug'", "sys_platform ~= 'a'",
                                    "python_version < '3.10'", "platform_machine == 'mips'"])
def test_unknown_uv_marker_cannot_prove_development_only(marker, monkeypatch):
    import packaging.markers
    monkeypatch.setattr(packaging.markers, "default_environment", lambda: pytest.fail("read the host"))
    lock = {"path": "uv.lock", "packages": [["api", "1"], ["log", "1"]], "roots": [[1, "dev"]],
            "markers": [marker], "conditional": [["prod", 0, 0]], "edges": [[0, 1]]}
    [universal] = mercury.grouped_locks([lock], [])
    assert universal["packages"] == [["api", "1", "prod"], ["log", "1", "prod", "dev"]]
    target = {"uv.lock": {"sys_platform": "linux", "extra": "other"}}
    assert mercury.targeted_lock(universal, target)["packages"] == [["api", "1"], ["log", "1"]]


def test_invalid_uv_marker_keeps_its_slot_without_publishing_its_text():
    lock = {"path": "uv.lock", "type": "pypi", "packages": [["api", "1"], ["log", "1"]],
            "markers": ["invalid canary", "sys_platform == 'linux'"], "conditional": [["prod", 0, 0], ["dev", 1, 1]]}
    found = []
    stack_recognition.found({"lockfiles": [lock]}, {"entries": []}, {"uv.lock"}, (), lockfiles=found)
    assert found[0]["markers"] == ["", "sys_platform == 'linux'"]
    [universal] = mercury.grouped_locks(found, [])
    assert mercury.targeted_lock(universal, {"uv.lock": {"sys_platform": "linux"}})["packages"] == [
        ["api", "1"], ["log", "1", "dev"]]


def test_uv_only_conditional_roots_and_broken_extras_depend_on_the_target():
    lock = {"path": "uv.lock", "packages": [["log", "1"]], "extraComplete": [False],
            "markers": ["sys_platform == 'win32'", "'linux' == sys_platform"],
            "conditional": [["prod", 1, 0], ["dev", 0, 1]]}
    [universal] = mercury.grouped_locks([lock], [])
    assert universal["packages"] == [["log", "1"]]
    assert mercury.targeted_lock(universal, {"uv.lock": {"sys_platform": "linux"}})["packages"] == [["log", "1", "dev"]]
    assert mercury.targeted_lock(universal, {"uv.lock": {"sys_platform": "win32"}})["packages"] == [["log", "1"]]


def test_uv_platforms_select_paths_for_the_recorded_interpreter_only(real_stack, tmp_path, database):
    lock = """version = 1
[[package]]
name = "shop"
version = "1"
source = { virtual = "." }
dependencies = [
    { name = "api", version = "1", marker = "sys_platform == 'win32'" },
    { name = "api", version = "2", extra = ["trace"], marker = "sys_platform == 'linux'" },
]
[package.dev-dependencies]
test = [{ name = "our-lib" }]
[[package]]
name = "api"
version = "1"
source = { registry = "https://pypi.org/simple" }
dependencies = [{ name = "legacy" }]
[[package]]
name = "api"
version = "2"
source = { registry = "https://pypi.org/simple" }
[package.optional-dependencies]
trace = [{ name = "our-lib", marker = "python_full_version >= '3.12.1' and platform_machine == 'x86_64'" }]
[[package]]
name = "legacy"
version = "1"
source = { registry = "https://pypi.org/simple" }
[[package]]
name = "our-lib"
version = "1.9"
source = { registry = "https://pypi.org/simple" }
"""
    _, facts = recognize(tmp_path, {"shop/uv.lock": lock})
    before = json.dumps(facts)

    def scopes(path, **target):
        environment = {"source": "scip-python", "uv_targets": {path: target}}
        report = scan.report(database, {"modules": []}, facts, environment)
        releases = {(row["name"], row["version"]): row.get("scope") for row in report["components"]}
        assert len(releases) == 4
        sites = [site for row in report["components"] for site in row["evidence"]]
        assert all(site["kind"] == "locked" for site in sites)
        assert all(("target" in site) == (path == "shop/uv.lock") for site in sites)
        if path == "shop/uv.lock":
            assert all(site["target"].startswith(f"Kiri {target['sys_platform']}") for site in sites)
        assert report["findings"] and all(hit.get("scope") == releases["our-lib", "1.9"]
                                          for hit in report["findings"])
        return releases

    linux = dict(sys_platform="linux", platform_machine="x86_64", python_full_version="3.12.1")
    assert scopes("shop/uv.lock", **linux) == {
        ("api", "1"): None, ("api", "2"): ["runtime"], ("legacy", "1"): None, ("our-lib", "1.9"): ["runtime", "dev"]}
    assert scopes("shop/uv.lock", sys_platform="win32") == {
        ("api", "1"): ["runtime"], ("api", "2"): None, ("legacy", "1"): ["runtime"], ("our-lib", "1.9"): ["dev"]}
    assert scopes("shop/uv.lock", **{**linux, "python_full_version": "3.12.0"})["our-lib", "1.9"] == ["dev"]
    assert scopes("shop/uv.lock", sys_platform="linux")["our-lib", "1.9"] is None
    assert scopes("other/uv.lock", **linux) == {
        ("api", "1"): ["runtime"], ("api", "2"): ["runtime"], ("legacy", "1"): ["runtime"], ("our-lib", "1.9"): None}
    assert json.dumps(facts) == before


def test_two_cargo_aliases_in_one_crate_reach_only_the_requested_release():
    lock = {"path": "Cargo.lock", "packages": [["api", "1.0.0"], ["api", "2.0.0"], ["mock", "3.0.0"]],
            "ecosystem": "crates", "roots": [[0, "cargo:shop"], [1, "cargo:shop"]], "edges": [[1, 2]]}
    request = {"ecosystem": "crates", "name": "api", "declared_in": "Cargo.toml", "crate": "shop"}
    [row] = mercury.grouped_locks([lock], [
        {**request, "alias": "old", "group": "dependencies", "version": "1"},
        {**request, "alias": "new", "group": "dev-dependencies", "version": "2"},
    ])
    assert row["packages"] == [["api", "1.0.0", "prod"], ["api", "2.0.0", "dev"], ["mock", "3.0.0", "dev"]]


def locked_report(tmp_path, files, database):
    stack, facts = recognize(tmp_path, files)
    assert not [gap for gap in stack["gaps"] if gap["kind"] in {"lockfile_unreadable", "evidence_malformed"}]
    report = scan.report(database, {"modules": []}, facts)
    rows = {(row["name"], row.get("version")): row for row in report["components"]
            if any(site["kind"] == "locked" for site in row["evidence"])}
    assert not any(site["kind"] == "installed" for row in rows.values() for site in row["evidence"])
    return rows, report["findings"]


@pytest.mark.parametrize("lock", ["yarn.lock", "bun.lock"])
def test_node_graph_groups_reach_the_advisory(real_stack, tmp_path, database, lock):
    manifest = {"dependencies": {"service": "1"}, "devDependencies": {"runner": "1"}}
    edges = {"service": {"@scope/example": "2", "server": "1"},
             "runner": {"@scope/example": "2", "mock": "1"}, "mock": {"runner": "1"},
             "server": {}, "@scope/example": {}, "unused": {}}
    versions = {name: "2.1.0" if name == "@scope/example" else "1.0.0" for name in edges}
    if lock == "yarn.lock":
        content = "# yarn lockfile v1\n\n"
        for name, deps in edges.items():
            content += (f'"{name}@{versions[name][0]}":\n  version "{versions[name]}"\n'
                        f'  resolved "https://registry.yarnpkg.com/{name}/-/file.tgz"\n')
            if deps:
                content += "  dependencies:\n" + "".join(f'    "{k}" "{v}"\n' for k, v in deps.items())
            content += "\n"
    else:
        content = json.dumps({"lockfileVersion": 1, "workspaces": {"": manifest},
                              "packages": {name: [f"{name}@{versions[name]}", "", {"dependencies": deps}, ""]
                                           for name, deps in edges.items()}})
    rows, findings = locked_report(tmp_path, {"package.json": manifest, lock: content}, database)
    assert rows["server", "1.0.0"]["scope"] == ["runtime"]
    assert rows["mock", "1.0.0"]["scope"] == ["dev"]
    assert "scope" not in rows["unused", "1.0.0"]
    [finding] = findings
    assert finding["scope"] == rows["@scope/example", "2.1.0"]["scope"] == ["runtime", "dev"]


def test_uv_workspace_uses_the_locked_fork_and_keeps_extras_separate(real_stack, tmp_path, database):
    lock = """version = 1
[manifest]
members = ["shop"]
[[package]]
name = "shop"
version = "1"
source = { editable = "apps/shop" }
dependencies = [{ name = "api" }]
[package.dev-dependencies]
test = [{ name = "tester" }]
[[package]]
name = "api"
version = "1"
source = { registry = "https://pypi.org/simple" }
dependencies = [{ name = "common" }, { name = "leaf", version = "1" }]
[package.optional-dependencies]
unused = [{ name = "extra" }]
[[package]]
name = "tester"
version = "1"
source = { registry = "https://pypi.org/simple" }
dependencies = [{ name = "common" }, { name = "leaf", version = "2" }]
""" + "".join(f'[[package]]\nname = "{name}"\nversion = "{v}"\nsource = {{ registry = "https://pypi.org/simple" }}\n'
              for name, v in [("common", "1"), ("leaf", "1"), ("leaf", "2"), ("extra", "1")])
    rows, _ = locked_report(tmp_path, {"uv.lock": lock}, database)
    assert rows["common", "1"]["scope"] == ["runtime", "dev"]
    assert rows["leaf", "1"]["scope"] == ["runtime"]
    assert rows["leaf", "2"]["scope"] == ["dev"]
    assert "scope" not in rows["extra", "1"]
    assert ("shop", "1") not in rows


def test_uv_extra_belongs_to_the_requesting_path(real_stack, tmp_path, database):
    lock = """version = 1
[[package]]
name = "shop"
version = "1"
source = { virtual = "." }
dependencies = [{ name = "api" }, { name = "storage", extra = ["export"] }]
[package.dev-dependencies]
test = [{ name = "api", extra = ["debug"] }]
[[package]]
name = "api"
version = "1"
source = { registry = "https://pypi.org/simple" }
dependencies = [{ name = "base" }]
[package.optional-dependencies]
debug = [{ name = "storage", extra = ["trace"] }]
unused = [{ name = "unused" }]
[[package]]
name = "storage"
version = "1"
source = { registry = "https://pypi.org/simple" }
[package.optional-dependencies]
export = [{ name = "writer" }, { name = "common" }]
trace = [{ name = "logger" }, { name = "common" }, { name = "api", extra = ["debug"] }]
[[package]]
name = "logger"
version = "1"
source = { registry = "https://pypi.org/simple" }
dependencies = [{ name = "our-lib" }]
[[package]]
name = "our-lib"
version = "1.9"
source = { registry = "https://pypi.org/simple" }
""" + "".join(f'[[package]]\nname = "{name}"\nversion = "1"\nsource = {{ registry = "https://pypi.org/simple" }}\n'
              for name in ("base", "writer", "common", "unused"))
    rows, findings = locked_report(tmp_path, {"uv.lock": lock}, database)
    assert {name: row.get("scope") for (name, _), row in rows.items()} == {
        "api": ["runtime", "dev"], "storage": ["runtime", "dev"], "base": ["runtime", "dev"],
        "common": ["runtime", "dev"], "writer": ["runtime"], "logger": ["dev"], "our-lib": ["dev"], "unused": None}
    assert findings and all(hit["scope"] == ["dev"] for hit in findings)


def test_uv_local_extra_needs_an_explicit_unconditional_path(real_stack, tmp_path, database):
    lock = """version = 1
[manifest]
members = ["shop", "tools"]
[[package]]
name = "shop"
version = "1"
source = { virtual = "." }
dependencies = [{ name = "tools", extra = ["pdf"], marker = "sys_platform == 'win32'" }]
[package.dev-dependencies]
test = [{ name = "tools", extra = ["pdf", "preview"] }]
[[package]]
name = "tools"
version = "1"
source = { editable = "tools" }
[package.optional-dependencies]
pdf = [{ name = "platform" }]
preview = [{ name = "render", version = "2" }]
unused = [{ name = "render", version = "1" }]
""" + "".join(f'[[package]]\nname = "{name}"\nversion = "{v}"\nsource = {{ registry = "https://pypi.org/simple" }}\n'
              for name, v in [("platform", "1"), ("render", "1"), ("render", "2")])
    rows, _ = locked_report(tmp_path, {"uv.lock": lock}, database)
    assert rows["render", "2"]["scope"] == ["dev"]
    assert "scope" not in rows["render", "1"]
    assert "scope" not in rows["platform", "1"]
    assert len(rows) == 3


@pytest.mark.parametrize("requested", [False, True])
def test_uv_ambiguous_optional_fork_cannot_supply_a_group(real_stack, tmp_path, requested):
    option = ', extra = ["export"]' if requested else ""
    lock = f"""version = 1
[[package]]
name = "shop"
version = "1"
source = {{ virtual = "." }}
dependencies = [{{ name = "api"{option} }}]
[package.dev-dependencies]
test = [{{ name = "writer", version = "1" }}]
[[package]]
name = "api"
version = "1"
source = {{ registry = "https://pypi.org/simple" }}
[package.optional-dependencies]
export = [{{ name = "writer" }}]
""" + "".join(f'[[package]]\nname = "writer"\nversion = "{v}"\nsource = {{ registry = "https://pypi.org/simple" }}\n'
              for v in ("1", "2"))
    stack, facts = recognize(tmp_path, {"uv.lock": lock})
    assert any(g["kind"] == "model_partial" for g in stack["gaps"]) is requested
    [result] = facts["lockfiles"]
    assert result["packages"] == [["api", "1", "prod"], ["writer", "1", *([] if requested else ["dev"])],
                                  ["writer", "2"]]


def test_cargo_local_owners_do_not_mix_releases(real_stack, tmp_path, database):
    files = {"Cargo.toml": '[workspace]\nmembers = ["shop", "test"]\n',
             "shop/Cargo.toml": '[package]\nname="shop"\nversion="1.0.0"\n[dependencies]\napi="1"\n',
             "test/Cargo.toml": '[package]\nname="test"\nversion="1.0.0"\n[dev-dependencies]\n'
                                'alias={package="api", version="2"}\n'}
    lock = 'version = 4\n'
    for name, version, deps in (("shop", 1, ["api 1.0.0"]), ("test", 1, ["api 2.0.0"]),
                                ("api", 1, ["common", "server"]), ("api", 2, ["common", "mock"]),
                                ("common", 1, []), ("server", 1, []), ("mock", 1, [])):
        lock += f'[[package]]\nname = "{name}"\nversion = "{version}.0.0"\ndependencies = {json.dumps(deps)}\n'
        if name not in ("shop", "test"):
            lock += 'source = "registry+https://github.com/rust-lang/crates.io-index"\n'
    rows, _ = locked_report(tmp_path, {**files, "Cargo.lock": lock}, database)
    assert rows["common", "1.0.0"]["scope"] == ["runtime", "dev"]
    assert rows["mock", "1.0.0"]["scope"] == ["dev"]
    assert rows["server", "1.0.0"]["scope"] == ["runtime"]


@pytest.mark.parametrize("manifest, lock", [("Gemfile", "Gemfile.lock"), ("gems.rb", "gems.locked")])
def test_bundler_uses_literal_groups_without_executing_ruby(real_stack, tmp_path, database, manifest, lock):
    sentinel = tmp_path / "ran"
    files = {manifest: f"""File.write("{sentinel}", "ran")
gem 'shop'
group :development, :test do
  gem "runner"
end
gem 'tool', group: :test
gem 'other', group: ENV['GROUP']
""", lock: """GEM
  remote: https://rubygems.org/
  specs:
    shop (1.0.0)
      common
      server
    runner (1.0.0)
      common
      mock
    tool (1.0.0)
      helper
    other (1.0.0)
      unresolved
    unresolved (1.0.0)
    helper (1.0.0)
    mock (1.0.0)
    server (1.0.0)
    common (1.0.0)

DEPENDENCIES
  shop
  runner
  tool
  other
"""}
    rows, findings = locked_report(tmp_path, files, database)
    assert not sentinel.exists() and not findings
    assert rows["common", "1.0.0"]["state"] == "unsupported_ecosystem"
    assert rows["common", "1.0.0"]["scope"] == ["runtime", "dev"]
    assert rows["mock", "1.0.0"]["scope"] == ["dev"]
    assert rows["server", "1.0.0"]["scope"] == ["runtime"]
    assert rows["helper", "1.0.0"]["scope"] == ["dev"]
    assert "scope" not in rows["unresolved", "1.0.0"]


def test_yarn_classic_direct_descriptor_beats_a_compatible_transitive(real_stack, tmp_path, database):
    files = {"package.json": {"dependencies": {"@scope/example": "^2", "tool": "1"}},
             "yarn.lock": """# yarn lockfile v1

"@scope/example@^2":
  version "2.1.0"
  resolved "https://registry.yarnpkg.com/@scope/example/-/example-2.1.0.tgz"

"@scope/example@^2.2":
  version "2.3.0"
  resolved "https://registry.yarnpkg.com/@scope/example/-/example-2.3.0.tgz"

tool@1:
  version "1.0.0"
  resolved "https://registry.yarnpkg.com/tool/-/tool-1.0.0.tgz"
  dependencies:
    "@scope/example" "^2.2"
"""}
    rows, findings = locked_report(tmp_path, files, database)
    direct = rows["@scope/example", "2.1.0"]
    assert [site.get("requirement") for site in direct["evidence"] if site["kind"] == "declared"] == ["^2"]
    assert all(site["kind"] == "locked" for site in rows["@scope/example", "2.3.0"]["evidence"])
    assert any(hit["version"] == "2.1.0" and hit["evidence"] == direct["evidence"] for hit in findings)


def test_yarn_berry_consumers_keep_their_own_alias_and_private_origin(real_stack, tmp_path, database):
    files = {"package.json": {"private": True, "workspaces": ["apps/*"]},
             "apps/a/package.json": {"name": "a", "dependencies": {"paint": "^1"}},
             "apps/b/package.json": {"name": "b", "devDependencies": {"ink": "npm:paint@^1.2"}},
             "yarn.lock": """__metadata:
  version: 8

"root@workspace:.":
  resolution: "root@workspace:."
  linkType: soft
"a@workspace:apps/a":
  resolution: "a@workspace:apps/a"
  linkType: soft
"b@workspace:apps/b":
  resolution: "b@workspace:apps/b"
  linkType: soft
"paint@npm:^1":
  version: 1.1.0
  resolution: "paint@npm:1.1.0"
"ink@npm:paint@^1.2":
  version: 1.3.0
  resolution: "paint@npm:1.3.0"
""", ".yarnrc.yml": 'npmRegistryServer: "https://registry.corp.example"\n'}
    rows, findings = locked_report(tmp_path, files, database)
    assert not findings
    for version, path, alias, scope in (("1.1.0", "apps/a/package.json", None, "runtime"),
                                       ("1.3.0", "apps/b/package.json", "ink", "dev")):
        row = rows["paint", version]
        assert row["scope"] == [scope] and row["state"] == "unsupported_source"
        [site] = [e for e in row["evidence"] if e["kind"] == "declared"]
        assert (site["path"], site.get("alias")) == (path, alias)


def test_yarn_missing_descriptor_cannot_borrow_a_transitive_selection(real_stack, tmp_path, database):
    files = {"package.json": {"dependencies": {"paint": "^1"}}, "yarn.lock": """# yarn lockfile v1

paint@~1.2:
  version "1.2.3"
  resolved "https://registry.yarnpkg.com/paint/-/paint-1.2.3.tgz"
"""}
    _, facts = recognize(tmp_path, files)
    report = scan.report(database, {"modules": []}, facts)
    assert [row["requirement"] for row in report["unresolved"]] == ["^1"]
    assert any(row.get("version") == "1.2.3" for row in report["components"])


def test_yarn_request_uses_its_section_and_workspace_then_yields_to_an_installation(database):
    def graph(path, folder, version):
        root = {"declared_in": "app/package.json", "name": "paint", "from": folder, "group": "dependencies",
                "to": "paint@" + version}
        return mercury.selection_graph({"manager": "yarn", "path": path, "roots": [root], "skipped": 0, "edges": [],
                                        "nodes": [{"name": "paint", "version": version, "key": root["to"]}]})

    facts = {"workspace": [{"tool": "yarn", "root": ".", "members": ["app"]}],
             "packages": [{"ecosystem": "npm", "declared_in": "app/package.json", "name": "paint",
                           "version": "^1", "group": group} for group in ("dependencies", "peerDependencies")],
             "node_lockfiles": [graph("yarn.lock", "app", "1.1.0"), graph("app/yarn.lock", ".", "1.2.0")]}

    def declared():
        report = scan.report(database, {"modules": []}, facts)
        return {site["group"]: row.get("version") for row in report["components"]
                for site in row["evidence"] if site["kind"] == "declared"}

    assert declared() == {"dependencies": "1.1.0", "peerDependencies": None}
    facts["node_installations"] = [{"root": "app", "observed_at": 1, "installed": [
        {"name": "paint", "location": "node_modules/paint", "direct": True, "version": "1.3.0"}]}]
    assert declared() == {"dependencies": "1.3.0", "peerDependencies": "1.3.0"}
