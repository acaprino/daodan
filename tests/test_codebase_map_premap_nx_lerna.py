"""Unit tests for upgraded Nx (`premap.nx`) and native Lerna (`premap.lerna`, `lerna_major`, `npm_tests`) support."""
from __future__ import annotations

import json
from pathlib import Path

from daodan.core import build_units, premap, preparation, snapshot
from daodan.core.dynamic import javascript as dynamic_js
from daodan.core.indexers import typescript as ts_indexer
from daodan.core.snapshot_store import open_snapshot


def _context(tmp_path: Path, files: dict[str, str]):
    project = tmp_path / "project"
    for rel, text in files.items():
        target = project / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    store = open_snapshot(manifest)
    return premap.Context(manifest, store)


def test_nx_read_emits_workspace_units_starts_builds_tests_and_lines(tmp_path):
    project_json = json.dumps({
        "name": "web",
        "projectType": "application",
        "targets": {
            "build": {"executor": "@nx/vite:build", "configurations": {"production": {}}},
            "serve": {"executor": "@nx/vite:dev-server", "options": {"port": 4200}},
            "test": {"executor": "@nx/vite:test"},
        },
    }, indent=2)
    ctx = _context(tmp_path, {
        "nx.json": "{}\n",
        "apps/web/project.json": project_json,
        "libs/ui/package.json": json.dumps({"name": "@org/ui", "scripts": {"build": "tsc"}}, indent=2),
    })
    cmds = premap.nx.commands(ctx)
    assert not premap.module_graph.run(ctx)["facts"]["units"]
    payload = {
        "projects": [
            {
                "name": "web",
                "root": "apps/web",
                "projectType": "application",
                "dependsOn": ["@org/ui"],
                "targets": {
                    "build": {"executor": "@nx/vite:build", "configurations": ["production"], "dependsOn": ["^build"]},
                    "serve": {"executor": "@nx/vite:dev-server", "options": {"port": 4200}},
                    "test": {"executor": "@nx/vite:test"},
                    "vite:preview": {"executor": "nx:run-commands", "options": {"command": "vite preview"}},
                },
            },
            {
                "name": "@org/ui",
                "root": "libs/ui",
                "projectType": "library",
                "dependsOn": [],
                "targets": {"build": {"executor": "nx:run-script", "options": {"script": "build"}}},
            },
        ],
        "gaps": [],
    }
    out = premap.nx.read(ctx, cmds, [{"returncode": 0, "stdout": json.dumps(payload), "stderr": ""}])
    facts = out["facts"]
    assert facts["workspace"] == [{"root": ".", "tool": "nx", "members": ["apps/web", "libs/ui"]}]

    units = {u["name"]: u for u in facts["units"]}
    assert units["web"]["kind"] == "nx-project" and units["web"]["depends_on"] == ["@org/ui"]
    assert units["@org/ui"]["kind"] == "npm-package"

    assert [s["argv"] for s in facts["starts"]] == [["npx", "--no", "nx", "run", "web:serve"]]
    assert facts["starts"][0]["port"] == 4200 and facts["starts"][0]["root"] == "apps/web"
    assert sorted(b["argv"][-1] for b in facts["builds"]) == ["@org/ui:build", "web:build"]
    assert facts["tests"] == [{"root": "apps/web", "runner": "nx", "argv": ["npx", "--no", "nx", "run", "web:test"],
                               "declared_in": "apps/web/project.json#targets.test", "args": []}]
    # Where npm-tests already states the project's own `test` script, a target that depends on nothing runs once,
    # through it; one with a `dependsOn` stays, since Nx runs those targets first.
    ctx.stated = {"tests": [{"root": "apps/web", "runner": "vitest", "declared_in": "apps/web/package.json#scripts.test",
                             "args": []}]}
    again = premap.nx.read(ctx, cmds, [{"returncode": 0, "stdout": json.dumps(payload), "stderr": ""}])
    assert "tests" not in again["facts"] and again["facts"]["builds"] == facts["builds"]
    def planned(target):
        payload["projects"][0]["targets"]["test"] = target
        found = premap.nx.read(ctx, cmds, [{"returncode": 0, "stdout": json.dumps(payload), "stderr": ""}])
        assert found["facts"]["tests"] == facts["tests"]
        assert all(gap["detail"].endswith("; step 7 does not run the script again unless it starts Playwright or Bun")
                   for gap in found["gaps"])
        record = {"units": [{"root": "apps/web", "kind": "npm-package"}], "gaps": found["gaps"],
                  "tests": [*ctx.stated["tests"], *found["facts"]["tests"]]}
        runs = [(run["root"], run["runner"]) for run in dynamic_js.plan(record, [], None)["runs"]]
        return [(gap["kind"], gap["path"]) for gap in found["gaps"]], runs

    # Nx's answer is that the target runs the script, after the targets it depends on: step 7 does not run the script
    # again, and the project's suite runs once
    assert planned({"executor": "nx:run-script", "options": {"script": "test"}, "dependsOn": ["^build"]}) == (
        [("tests_run_elsewhere", "apps/web/package.json#scripts.test")], [("apps/web", "nx")])
    # a target of its own executor runs beside the script, which `npm test` still runs
    assert planned({"executor": "@nx/vite:test", "dependsOn": ["^build"]}) == (
        [], [("apps/web", "vitest"), ("apps/web", "nx")])

    by_path = {item["path"]: {n["name"]: n for n in item["nodes"]} for item in facts["command_files"]}
    web_nodes = by_path["apps/web/project.json"]
    assert web_nodes["web:build"]["line"] is not None
    assert web_nodes["web:build"]["needs"] == ["^build"]
    assert web_nodes["web:build:production"]["call"] == ["npx", "--no", "nx", "run", "web:build:production"]
    assert web_nodes["web:vite:preview"]["line"] is None
    assert "nx-project" in ts_indexer.UNIT_KINDS and "nx" in ts_indexer.WORKSPACES


def test_lerna_model_emits_workspace_units_graph_and_command_files(tmp_path):
    ctx = _context(tmp_path, {
        "lerna.json": json.dumps({"version": "1.0.0"}),
        "packages/a/package.json": json.dumps({"name": "pkg-a", "scripts": {"build": "tsc", "test": "jest"}}),
        "packages/b/package.json": json.dumps({"name": "pkg-b", "scripts": {"test": "jest"}}),
    })
    assert "lerna.json" not in build_units.READERS
    assert not premap.module_graph.run(ctx)["facts"]["workspace"]

    cmds = premap.lerna.commands(ctx)
    assert len(cmds) == 2 and all(c["tool"] == "lerna" for c in cmds)
    list_json = json.dumps([
        {"name": "pkg-a", "version": "1.0.0", "private": False, "location": "/work/packages/a"},
        {"name": "pkg-b", "version": "1.0.0", "private": True, "location": "/work/packages/b"},
    ])
    graph_json = json.dumps({"pkg-a": ["jest"], "pkg-b": ["pkg-a", "jest"]})
    out = premap.lerna.read(ctx, cmds, [
        {"returncode": 0, "stdout": list_json, "stderr": ""},
        {"returncode": 0, "stdout": graph_json, "stderr": ""},
    ])
    facts = out["facts"]
    assert facts["workspace"] == [{"root": ".", "tool": "lerna", "members": ["packages/a", "packages/b"]}]
    units = {u["name"]: u for u in facts["units"]}
    assert "depends_on" not in units["pkg-a"]
    assert units["pkg-b"]["depends_on"] == ["pkg-a"]
    partial = premap.lerna.read(ctx, cmds, [
        {"returncode": 0, "stdout": list_json, "stderr": ""},
        {"returncode": 1, "stdout": "", "stderr": "unable to graph"},
    ])
    assert partial["gaps"][0]["kind"] == "model_partial" and "--graph" in partial["gaps"][0]["detail"]
    [listing] = facts["command_files"]
    assert listing["path"] == "lerna.json"
    assert [n["call"] for n in listing["nodes"]] == [["npx", "--no", "lerna", "run", "build"],
                                                     ["npx", "--no", "lerna", "run", "test"]]


def test_lerna_major_reads_yarn_and_pnpm_lockfiles():
    yarn_lock = '# yarn lockfile v1\n\nlerna@^5.1.0:\n  version "5.6.2"\n  resolved "https://registry.yarnpkg.com/lerna/-/lerna-5.6.2.tgz"\n'
    assert preparation.lerna_major({}, yarn_lock, "yarn.lock") == 5
    pnpm_lock = "lockfileVersion: '9.0'\nimporters:\n  .:\n    devDependencies:\n      lerna:\n        specifier: ^8.0.0\n        version: 8.1.9\n"
    assert preparation.lerna_major({}, pnpm_lock, "pnpm-lock.yaml") == 8


def test_lerna_major_takes_the_yarn_lock_entry_of_the_range_the_root_declares():
    """A dependency can hold another Lerna: Yarn resolves the root's from the entry of the range it declares."""
    classic = ('# yarn lockfile v1\n\nlerna@^6.0.0:\n  version "6.6.2"\n\n'
               'lerna@^7.1.0, lerna@^7.2.0:\n  version "7.4.2"\n')
    berry = ('__metadata:\n  version: 8\n\n"lerna@npm:^6.0.0":\n  version: 6.6.2\n\n'
             '"lerna@npm:^7.1.0":\n  version: 7.4.2\n')
    root = {"devDependencies": {"lerna": "^7.1.0"}}
    assert [preparation.lerna_major(root, lock, "yarn.lock") for lock in (classic, berry)] == [7, 7]
    # Berry's lockfile is YAML, read as YAML: any spelling of a key, its descriptors split at their commas
    spelled = ("__metadata:\n  version: 8\n\n'lerna@npm:^6.0.0':\n  version: 6.6.2\n\n"
               "'lerna@npm:7.4.2, lerna@npm:>=6.0.0': {version: 7.4.2}\n")
    assert preparation.lerna_major({"devDependencies": {"lerna": ">=6.0.0"}}, spelled, "yarn.lock") == 7


def test_npm_tests_detects_lerna_and_javascript_scripts_sets_nx_env(tmp_path):
    ctx = _context(tmp_path, {
        "package.json": json.dumps({"scripts": {"test": "lerna run test"}}),
    })
    out = premap.npm_tests.run(ctx)
    assert out["facts"]["tests"][0]["runner"] == "lerna"

    planned = {
        "runs": [
            {"root": "apps/web", "runner": "nx", "declared_in": "apps/web/project.json#targets.test",
             "argv": ["npx", "--no", "nx", "run", "web:test"], "script": True},
        ],
        "toolchains": [],
    }
    _, execute, _ = dynamic_js.scripts(planned, [])
    assert "NX_DAEMON=false" in execute and "NX_NO_CLOUD=true" in execute and "NX_SKIP_NX_CACHE=true" in execute
    assert "CI=true exec npx --no nx run web:test" in execute
