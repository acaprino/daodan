"""Tests for `daodan.core.premap.turbo`, static `command_nodes._turbo`, and Bun/Turborepo integration."""
from __future__ import annotations

import json
from types import SimpleNamespace

from daodan.core import premap, preparation
from daodan.core.dynamic import javascript as dynamic_js
from daodan.core.dynamic import runner as dynamic_runner
from daodan.core.premap import command_nodes, npm_tests, turbo


def _ctx(files: dict[str, str | dict]) -> SimpleNamespace:
    texts = {rel: val if isinstance(val, str) else json.dumps(val, indent=2) for rel, val in files.items()}
    return SimpleNamespace(inventory=SimpleNamespace(files=sorted(texts), headers=dict.fromkeys(texts, {}),
                                                     text=texts.__getitem__), stated={})


def test_command_nodes_reads_turbo_json_and_jsonc_with_dependencies():
    turbo_jsonc = """{
  // root pipeline
  "tasks": {
    "build": {
      "dependsOn": ["^build"],
      "outputs": ["dist/**"]
    },
    "test": {
      "dependsOn": ["build"]
    },
  }
}
"""
    nodes, variables, gaps = command_nodes.read("turbo.jsonc", turbo_jsonc)
    assert variables == {} and gaps == []
    by_name = {n["name"]: n for n in nodes}
    assert set(by_name) == {"build", "test"}
    assert by_name["build"]["call"] == ["npx", "--no", "turbo", "run", "build"]
    assert by_name["build"]["needs"] == ["^build"]
    assert by_name["build"]["line"] == 4
    assert by_name["test"]["needs"] == ["build"]
    assert by_name["test"]["line"] == 8

    v1 = json.dumps({"pipeline": {"lint": {"dependsOn": ["^build"]}}})
    v1_nodes, _, v1_gaps = command_nodes.read("turbo.json", v1)
    assert v1_gaps == [] and [n["name"] for n in v1_nodes] == ["lint"]
    assert v1_nodes[0]["needs"] == ["^build"]


def test_turbo_commands_skips_package_level_extending_configs():
    ctx = _ctx({
        "turbo.json": {"tasks": {"build": {"dependsOn": ["^build"]}, "dev": {"persistent": True}, "test": {}}},
        "apps/web/turbo.json": {"extends": ["//"], "tasks": {"build": {"outputs": [".next/**"]}}},
        "package.json": {"name": "root"},
    })
    cmds = turbo.commands(ctx)
    assert len(cmds) == 1
    assert cmds[0]["cwd"] == "."
    assert cmds[0]["tool"] == "turbo"
    assert cmds[0]["argv"] == ["./node_modules/.bin/turbo", "run", "build", "dev", "test", "--dry=json"]


def test_turbo_read_emits_command_files_builds_starts_and_tests():
    ctx = _ctx({
        "turbo.json": {"tasks": {"build": {"dependsOn": ["^build"]}, "dev": {"persistent": True}, "test": {}}},
        "package.json": {"name": "root"},
        "packages/utils/package.json": {"name": "@acme/utils", "scripts": {"build": "tsc", "dev": "tsc --watch"}},
        "apps/api/package.json": {"name": "@acme/api", "scripts": {
            "build": "tsc", "dev": "tsx watch src/server.ts --port 4000", "test": "vitest run"}},
    })
    cmds = turbo.commands(ctx)
    dry_payload = {
        "tasks": [
            {"taskId": "@acme/utils#build", "task": "build", "package": "@acme/utils", "directory": "packages/utils",
             "command": "tsc", "dependencies": [], "resolvedTaskDefinition": {"persistent": False}},
            {"taskId": "@acme/utils#dev", "task": "dev", "package": "@acme/utils", "directory": "packages/utils",
             "command": "tsc --watch", "dependencies": [], "resolvedTaskDefinition": {"persistent": True}},
            {"taskId": "@acme/utils#test", "task": "test", "package": "@acme/utils", "directory": "packages/utils",
             "command": "<NONEXISTENT>", "dependencies": [], "resolvedTaskDefinition": {"persistent": False}},
            {"taskId": "@acme/api#build", "task": "build", "package": "@acme/api", "directory": "apps/api",
             "command": "tsc", "dependencies": ["@acme/utils#build"], "resolvedTaskDefinition": {"persistent": False}},
            {"taskId": "@acme/api#dev", "task": "dev", "package": "@acme/api", "directory": "apps/api",
             "command": "tsx watch src/server.ts --port 4000", "dependencies": [],
             "resolvedTaskDefinition": {"persistent": True}},
            {"taskId": "@acme/api#test", "task": "test", "package": "@acme/api", "directory": "apps/api",
             "command": "vitest run", "dependencies": ["@acme/api#build"],
             "resolvedTaskDefinition": {"persistent": False}},
        ],
    }
    read = turbo.read(ctx, cmds, [{"returncode": 0, "stdout": json.dumps(dry_payload), "stderr": ""}])
    assert read["gaps"] == []
    facts = read["facts"]

    assert [(b["root"], b["argv"]) for b in facts["builds"]] == [
        ("packages/utils", ["npx", "--no", "turbo", "run", "@acme/utils#build"]),
        ("apps/api", ["npx", "--no", "turbo", "run", "@acme/api#build"]),
    ]
    # `tsc --watch` in @acme/utils is filtered out by `npm_start._is_start`, keeping only the real dev server.
    assert facts["starts"] == [{
        "root": "apps/api", "mode": "dev", "runner": "npx",
        "argv": ["npx", "--no", "turbo", "run", "@acme/api#dev"],
        "declared_in": "turbo.json#tasks.@acme/api#dev", "port": 4000, "needs_build": False,
    }]
    assert facts["tests"] == [{
        "root": "apps/api", "runner": "turbo-run",
        "argv": ["npx", "--no", "turbo", "run", "@acme/api#test"],
        "declared_in": "turbo.json#tasks.@acme/api#test", "args": [],
    }]

    by_path = {cf["path"]: {n["name"]: n for n in cf["nodes"]} for cf in facts["command_files"]}
    assert {"build", "dev", "test"} <= set(by_path["turbo.json"])
    assert all(n["line"] for n in by_path["turbo.json"].values())
    api_build = by_path["apps/api/package.json"]["turbo:@acme/api#build"]
    assert api_build["needs"] == ["@acme/utils#build"] and api_build["line"]
    assert "turbo:@acme/utils#test" not in by_path["packages/utils/package.json"]

    # Dynamic JS step schedules `turbo-run` via `dynamic.scripted()` and sets TURBO_FORCE=true.
    record = {"units": [{"root": "apps/api", "kind": "npm-package"}], "tests": facts["tests"]}
    planned = dynamic_js.plan(record, ["apps/api/package.json"], lambda _: "{}")
    assert planned["gaps"] == []
    assert planned["runs"] == [{
        "root": "apps/api", "runner": "turbo-run", "declared_in": "turbo.json#tasks.@acme/api#test",
        "argv": ["npx", "--no", "turbo", "run", "@acme/api#test"], "script": True,
    }]
    _, execute, _ = dynamic_js.scripts(planned, [])
    assert "TURBO_FORCE=true" in execute and "TURBO_TELEMETRY_DISABLED=1" in execute

    # Dynamic app runner sets TURBO_TELEMETRY_DISABLED=1 for turbo starts/builds.
    _, run_exec = dynamic_runner.build_scripts({"apps": [{**facts["starts"][0], "family": "node"}]}, [])
    assert "TURBO_TELEMETRY_DISABLED=1" in run_exec

    # Where npm-tests already states the package's own `test` script, Turbo's run stays for the task that depends on
    # a build (`@acme/api#build`); one that depends on nothing runs once, through that script.
    ctx.stated = {"tests": [{"root": "apps/api", "runner": "vitest", "declared_in": "apps/api/package.json#scripts.test",
                             "args": []}]}
    again = turbo.read(ctx, cmds, [{"returncode": 0, "stdout": json.dumps(dry_payload), "stderr": ""}])
    assert again["facts"]["tests"] == facts["tests"]
    assert again["gaps"] == [{"kind": "tests_run_elsewhere", "path": "apps/api/package.json#scripts.test",
                              "detail": "apps/api/package.json#scripts.test: Turborepo runs it as @acme/api#test with "
                                        "`npx --no turbo run @acme/api#test`, after the tasks it depends on "
                                        "(@acme/api#build); step 7 does not run the script again unless it starts "
                                        "Playwright or Bun"}]
    alone = {"tasks": [{**task, "dependencies": []} if task["task"] == "test" else task for task in dry_payload["tasks"]]}
    again = turbo.read(ctx, cmds, [{"returncode": 0, "stdout": json.dumps(alone), "stderr": ""}])
    assert "tests" not in again["facts"] and again["facts"]["builds"] == facts["builds"]


def test_a_package_suite_under_a_root_turbo_run_test_runs_once():
    """The root's `test` runs `turbo run test` and apps/web's `vitest run`; web#test depends on a build. Step 7 runs
    apps/web's suite once, through `turbo run web#test`: neither the root's script nor the package's runs it again."""
    build = {"taskId": "@acme/ui#build", "task": "build", "package": "@acme/ui", "directory": "packages/ui",
             "command": "tsc", "dependencies": [], "resolvedTaskDefinition": {"persistent": False}}
    task = {"taskId": "web#test", "task": "test", "package": "web", "directory": "apps/web", "command": "vitest run",
            "dependencies": ["@acme/ui#build"], "resolvedTaskDefinition": {"persistent": False}}
    units = [{"root": root, "kind": "npm-package"} for root in (".", "apps/web", "packages/ui")]

    def planned(tasks, root_scripts=None, web="vitest run", more=None):
        """`tasks`: Turborepo's answer to Daodan's dry run and to the root script's command, apps/web's `test` script
        `web` beside its `more` scripts."""
        ctx = _ctx({
            "turbo.json": {"tasks": {"build": {"dependsOn": ["^build"]}, "test": {"dependsOn": ["^build"]},
                                     "test:integration": {}}},
            "package.json": {"name": "root", "scripts": root_scripts or {"test": "turbo run test"}},
            "packages/ui/package.json": {"name": "@acme/ui", "scripts": {"build": "tsc"}},
            "apps/web/package.json": {"name": "web", "scripts": {"build": "tsc", "test": web, **(more or {})}},
        })
        npm = npm_tests.run(ctx)
        assert [(t["root"], t["runner"]) for t in npm["facts"]["tests"]] == [(".", "turbo"), ("apps/web", web.split()[0])]
        ctx.stated = npm["facts"]
        asked = turbo.commands(ctx)
        script = ctx.inventory.text("package.json")
        # Turborepo is asked the root script's own command where that is its only one, `--dry=json` before the `--` of
        # what it passes to the tasks
        words = json.loads(script)["scripts"]["test"].split()[1:]
        at = (words + ["--"]).index("--")
        assert [query["argv"] for query in asked[1:]] == (
            [["./node_modules/.bin/turbo", *words[:at], "--dry=json", *words[at:]]]
            if "&&" not in script and "posttest" not in script else [])
        found = turbo.read(ctx, asked, [{"returncode": 0, "stdout": json.dumps({"tasks": tasks}), "stderr": ""}] * len(asked))
        joined = premap.join([{"source": "npm-tests", "rank": "reader", "facts": npm["facts"]},
                              {"source": "turbo", "rank": "model", "facts": found["facts"]}])
        record = {**joined, "units": units, "gaps": [*npm["gaps"], *found["gaps"]]}
        plan = dynamic_js.plan(record, sorted(ctx.inventory.files), ctx.inventory.text)
        ran = {run["declared_in"] for run in plan["runs"]}
        assert sorted(gap["path"] for gap in plan["unrun"]) == sorted(
            gap["path"] for gap in found["gaps"] if gap["kind"] == "tests_run_elsewhere" and gap["path"] not in ran)
        return plan

    def runs(*args):
        return [(run["root"], run["runner"]) for run in planned(*args)["runs"]]

    assert runs([build, task]) == [("apps/web", "turbo-run")]
    # Turborepo runs what a task without the script (`<NONEXISTENT>`) depends on: web#test after web#lint, which ui's
    # build precedes (Turborepo's answer to `test: dependsOn [lint]`, `lint: dependsOn [^build]`, from 1.13.4 to
    # 2.11.10 in tests/modal_pytest.py's image; the `transit` tasks of the real-tool test's with-vitest reach none)
    lint = {**task, "taskId": "web#lint", "task": "lint", "command": "<NONEXISTENT>", "dependencies": ["@acme/ui#build"]}
    assert runs([build, {**task, "dependencies": ["web#lint"]}, lint]) == [("apps/web", "turbo-run")]
    # a task that depends on nothing runs the package's script alone: the suite runs once, through it
    assert runs([{**task, "dependencies": []}]) == [("apps/web", "vitest")]
    # a root script whose tasks Turborepo gives arguments (`cliArguments`, Turborepo 2.0.14 to 2.11.10's answer to
    # `turbo run test --dry=json -- --coverage`) runs as written: the tasks' own runs do not get them; a bare `--`
    # gives none
    passed = [{**item, "cliArguments": ["--coverage"]} for item in (build, task)]
    assert runs(passed, {"test": "turbo run test -- --coverage"}) == [(".", "turbo"), ("apps/web", "turbo-run")]
    assert runs([{**item, "cliArguments": []} for item in (build, task)], {"test": "turbo run test --"}) == [
        ("apps/web", "turbo-run")]
    # a root script that runs a suite beside the tasks runs as written, or that suite would run nowhere: a step of its
    # own, or a task Turborepo's answer to its command lists that no run of its own runs (npm-tests states no run of
    # `test:integration`, as the package's `test` script already starts Vitest there)
    integration = {**task, "taskId": "web#test:integration", "task": "test:integration", "dependencies": [],
                   "command": "vitest run --config vitest.integration.ts"}
    for scripts in ({"test": "turbo run test && playwright test"},
                    {"test": "turbo run test", "posttest": "playwright test"},
                    {"test": "turbo run test test:integration"}):
        assert runs([build, task, integration], scripts, "vitest run",
                    {"test:integration": integration["command"]}) == [(".", "turbo"), ("apps/web", "turbo-run")]
    # a script the observer prepares (Playwright's browsers and controls, Bun) runs beside the task, which gets none of
    # that: the suite may run twice, and none is lost
    plan = planned([build, task], None, "playwright test")
    assert [(run["root"], run["runner"]) for run in plan["runs"]] == [("apps/web", "playwright"), ("apps/web", "turbo-run")]
    prepare, execute, _ = dynamic_js.scripts(plan, [])
    assert dynamic_js.PLAYWRIGHT_PREPARE.name in prepare and dynamic_js.PLAYWRIGHT_CONTROLS.name in execute
    plan = planned([build, task], None, "bun test")
    assert [(run["root"], run["runner"]) for run in plan["runs"]] == [("apps/web", "bun"), ("apps/web", "turbo-run")]
    prepare, _, chains = dynamic_js.scripts(plan, [])
    assert "apps/web" in plan["roots"] and "latest bun" in prepare and preparation.MISE in chains["files"]


def test_turbo_read_reports_model_failed_on_nonzero():
    ctx = _ctx({"turbo.json": {"tasks": {"build": {}}}, "package.json": {"name": "root"}})
    cmds = turbo.commands(ctx)
    read = turbo.read(ctx, cmds, [{"returncode": 1, "stdout": "", "stderr": "Could not find packageManager"}])
    assert read["facts"] == {}
    assert len(read["gaps"]) == 1 and read["gaps"][0]["kind"] == "model_failed"
    # where the dry run of a root script's command gives no answer, the script runs as written, and the failure says so
    ctx = _ctx({"turbo.json": {"tasks": {"test": {}}}, "package.json": {"name": "root", "scripts": {"test": "turbo test"}}})
    ctx.stated = npm_tests.run(ctx)["facts"]
    cmds = turbo.commands(ctx)
    read = turbo.read(ctx, cmds, [{"returncode": 0, "stdout": json.dumps({"tasks": []}), "stderr": ""},
                                  {"returncode": 1, "stdout": "", "stderr": "x Missing tasks in project"}])
    assert read["gaps"] == [{"kind": "model_failed", "path": "package.json#scripts.test",
                             "detail": "turbo test --dry=json failed (status 1): x Missing tasks in project; the script "
                                       "runs as written"}]


def test_bun_stack_routing_and_npm_tests_bun_run_through():
    chosen = {source.NAME for source in premap._chosen(None, ["bunsh"])}
    assert {"npm", "npm-files", "npm-tests", "npm-start"} <= chosen

    ctx = _ctx({
        "package.json": {"name": "app", "scripts": {"test": "bun run test:unit", "test:unit": "vitest run"}},
    })
    read = npm_tests.run(ctx)
    assert read["facts"]["tests"] == [{
        "root": ".", "runner": "vitest", "declared_in": "package.json#scripts.test", "args": [],
    }]
