"""Verify native Nx discovery and probe Turborepo inside Daodan's engine.

A listing counts when the named target has a command and a project directory.
For Nx at least one target must be inferred by a plugin rather than declared
as a package script or project target. Turborepo's dry run is checked only for
the requested build plan. Production integration needs independent examples.
"""
from __future__ import annotations

import json
import os
import shutil

import pytest

from daodan.core import container, container_runner, modules, premap, preparation, snapshot, stack_recognition
from daodan.core.dynamic import javascript as dynamic_js
from daodan.core.snapshot_store import open_snapshot
from real_build_tools import checkout, report


ENGINE = pytest.mark.skipif(
    os.environ.get("DAODAN_BUILD_TOOLS_SMOKE") != "1", reason="set DAODAN_BUILD_TOOLS_SMOKE=1 to run a real container")

NX = ("nrwl/nx-recipes", "92439b943c0b9547aca818fc2492dd5399d29773")
TURBO = ("vercel/turborepo", "adcc3e4bad4e9683a8b0076920328b1a859225cb")
MINURL = ("PallabDev/Monorepo-Setup", "42bba63eb7cd57aebfb303af760cc609e108f0b6")
TURBO_ENV = {"TURBO_TELEMETRY_DISABLED": "1", "PATH": f"{preparation.T}/corepack/bin:{preparation.PATH}"}
TURBO_QUERY = """query {
  packages { items { name path tasks { items {
    fullName script command directDependencies { items { fullName } }
  } } } }
}"""


def _read(tmp_path, case, subfolder):
    project = tmp_path / "source"
    checkout(project, *case)
    if subfolder != ".":
        project = shutil.copytree(project / subfolder, tmp_path / "project")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return project, manifest, container_runner.runner(manifest)


def _measure(run, tool, case, subfolder, argv, env):
    command = {"tool": "tsc", "cwd": ".", "argv": argv, "phase": "execute", "env": env}
    try:
        [answer] = run([command])
    except (container.Gap, RuntimeError) as error:
        message = error.cause if isinstance(error, container.Gap) else str(error)
        report(tool, *case, "discovery", argv, cwd=subfolder, gap=message)
        pytest.fail(message)
    gaps = " | ".join(gap["detail"] for gap in answer.get("gaps", ()))
    output = (answer["stdout"] + "\n" + answer["stderr"]).strip()[-1500:]
    if answer["returncode"] != 0:
        report(tool, *case, "discovery", argv, cwd=subfolder, returncode=answer["returncode"], evidence=output, gap=gaps)
        pytest.fail(output)
    try:
        return json.loads(answer["stdout"]), gaps
    except ValueError:
        report(tool, *case, "discovery", argv, cwd=subfolder, returncode=0, verified=False, evidence=output,
               gap="the command did not return JSON")
        pytest.fail(output)


NX_CASES = pytest.mark.parametrize(("subfolder", "name", "directory", "inferred"), [
    ("npm-workspaces", "@tuskdesign/demo", "apps/demo", "vite:build"),
    ("react-monorepo", "@react-monorepo/inventory", "apps/inventory", "build"),
])


@NX_CASES
def test_real_nx_stack(tmp_path, real_stack, subfolder, name, directory, inferred):
    _, manifest, _ = _read(tmp_path, NX, subfolder)
    stack = stack_recognition.ensure(manifest)
    tools = stack_recognition.tools(stack)
    record = premap.write(manifest, sources=(premap.nx,))
    routed = any(source["source"].startswith("nx@") and source["state"] == "not_run" for source in record["sources"])
    recognized = tools is not None and "nxjs" in tools
    passed = recognized and routed
    report("nx", *NX, "stack", ["stack-analyser"], cwd=subfolder, returncode=0 if passed else None,
           evidence="stack recognized nxjs; the nx.json inventory selects the Nx adapter" if passed else "",
           gap="" if passed else str(stack["gaps"])[:500])
    assert passed, (tools, record["sources"], stack["gaps"])


@ENGINE
@NX_CASES
def test_real_nx_resolves_inferred_targets(tmp_path, subfolder, name, directory, inferred):
    project, manifest, run = _read(tmp_path, NX, subfolder)
    package = json.loads((project / directory / "package.json").read_text(encoding="utf-8"))
    config = project / directory / "project.json"
    targets = json.loads(config.read_text(encoding="utf-8")).get("targets", {}) if config.is_file() else {}
    declared = set(package.get("scripts", {})) | set(package.get("nx", {}).get("targets", {})) | set(targets)
    record = premap.write(manifest, sources=(premap.npm, premap.nx), runner=run)
    listing_file = f"{directory}/{'project.json' if config.is_file() else 'package.json'}"
    listed = {listing["path"]: listing["nodes"] for listing in record.get("command_files") or ()}
    target = next((node for node in listed.get(listing_file, ()) if node["name"] == f"{name}:{inferred}"), None)
    with open_snapshot(manifest) as store:
        graph = modules.derive(store, edges=False)
    owner_ids = set(modules.owners_of(graph, listing_file))
    owned = any(module["id"] in owner_ids and directory in module["paths"] for module in graph["modules"])
    argv = ["./node_modules/.bin/nx", "show", "projects", "--json"]
    verified = (inferred not in declared and owned and target is not None and target["file"] == listing_file
                and target["line"] is None and target["root"] == "."
                and target["call"] == [*premap.nx.CLI, "run", f"{name}:{inferred}"])
    report("nx", *NX, "discovery", argv, cwd=subfolder, returncode=0, verified=verified,
           evidence=f"{listing_file} owns inferred {inferred}: {target['call']}" if verified else "",
           gap="" if verified else str(record["gaps"])[:1000])
    assert verified, (target, owner_ids, record["gaps"])
    assert set(package.get("scripts", {})) <= {node["name"] for node in listed.get(f"{directory}/package.json", ())}

    if subfolder == "npm-workspaces":
        # The workspace's declared build schedules ^build before evaluating its inferred Vite target.
        orchestrated = [*premap.nx.CLI, "run", f"{name}:build"]
        env = {**premap.nx.ENV, "NX_SKIP_NX_CACHE": "true"}
        prerequisite, answer = run([{"tool": "nx", "cwd": target["root"], "argv": one, "env": env}
                                    for one in (orchestrated, target["call"])])
        say = (prerequisite["stdout"] + "\n" + prerequisite["stderr"])[-1800:]
        report("nx", *NX, "prerequisite", orchestrated, cwd=subfolder, returncode=prerequisite["returncode"],
               evidence=say)
        assert prerequisite["returncode"] == 0, say
        say = (answer["stdout"] + "\n" + answer["stderr"])[-1800:]
        passed = "built in" in answer["stdout"]
        report("nx", *NX, "build", target["call"], cwd=subfolder, returncode=answer["returncode"],
               evidence=say, verified=passed, gap="" if passed else "Vite did not report a compiled bundle")
        assert answer["returncode"] == 0 and passed, say


@ENGINE
def test_real_nx_workspace_graph_and_observed_tests(tmp_path):
    """nrwl/nx-recipes (`react-monorepo`): upgraded `premap.nx` emits workspace, project `depends_on`, starts,
    builds, and `tests`, and Step 7 observes `@react-monorepo/orders:test` under `javascript_record.js`."""
    subfolder = "react-monorepo"
    project, manifest, run = _read(tmp_path, NX, subfolder)
    record = premap.write(manifest, sources=(premap.nx,), runner=run)
    units = {u["name"]: u for u in record.get("units") or ()}
    starts = {s["declared_in"]: s for s in record.get("starts") or ()}
    nx_tests = [t for t in record.get("tests") or () if t.get("runner") == "nx"]
    orders_test = next((t for t in nx_tests if t["argv"][-1] == "@react-monorepo/orders:test"), None)
    modeled = bool(record.get("workspace") and "@react-monorepo/orders" in units.get("@react-monorepo/products", {}).get("depends_on", ())
                   and starts and orders_test is not None)
    report("nx", *NX, "model", ["nx", "graph"], cwd=subfolder, returncode=0 if modeled else None, verified=modeled,
           evidence=f"{len(units)} units, {len(starts)} starts, {len(nx_tests)} tests" if modeled else "",
           gap="" if modeled else str(record.get("gaps"))[-1500:])
    assert modeled, (units, starts, nx_tests, record.get("gaps"))

    files = preparation.perimeter_files(project)
    read = lambda rel: (project / rel).read_text(encoding="utf-8", errors="replace")
    planned = dynamic_js.plan({**record, "tests": [orders_test]}, files, read)
    observed = dynamic_js.observe(project, planned, tmp_path / "nx-observe")
    ran = bool(observed.get("state") == "ran" and observed.get("runs")
               and observed["runs"][0]["state"] == "ran" and observed["runs"][0]["exit_code"] == 0
               and len(observed.get("sites") or ()) > 0)
    report("nx", *NX, "observe", orders_test["argv"], cwd=subfolder,
           returncode=observed["runs"][0]["exit_code"] if observed.get("runs") else None, verified=ran,
           evidence=f"sites={len(observed.get('sites') or ())}" if ran else "",
           gap="" if ran else str(observed.get("gaps") or observed)[-1500:])
    assert ran, observed


@ENGINE
def test_real_turborepo_dry_run_locates_build_tasks(tmp_path):
    subfolder = "examples/with-vite"
    _, _, run = _read(tmp_path, TURBO, subfolder)
    argv = ["./node_modules/.bin/turbo", "run", "build", "--dry=json"]
    facts, gaps = _measure(run, "turborepo", TURBO, subfolder, argv, TURBO_ENV)
    found = {row["taskId"]: (row.get("directory"), row.get("command")) for row in facts.get("tasks", ())}
    expected = {"web#build": ("apps/web", "tsc && vite build"), "docs#build": ("apps/docs", "tsc && vite build")}
    verified = expected.items() <= found.items()
    report("turborepo", *TURBO, "discovery", argv, cwd=subfolder, returncode=0, verified=verified,
           evidence=json.dumps(found), gap=gaps if verified else "the dry run did not bind both builds to their paths")
    assert verified, facts


@ENGINE
@pytest.mark.parametrize(("case", "subfolder", "task", "directory", "command", "dependency"), [
    pytest.param(TURBO, "examples/with-vite", "web#build", "apps/web", "tsc && vite build", None, id="with-vite"),
    pytest.param(MINURL, ".", "@minurl/api#build", "apps/api", "tsc", "@minurl/utils#build", id="minurl"),
])
def test_real_turborepo_query_resolves_tasks_and_package_paths(tmp_path, case, subfolder, task, directory,
                                                            command, dependency):
    _, _, run = _read(tmp_path, case, subfolder)
    # 2.10.12 has script, but rejects the newer RepositoryTask.command field.
    query = TURBO_QUERY if case == MINURL else TURBO_QUERY.replace("script command", "script")
    argv = ["./node_modules/.bin/turbo", "query", query]
    facts, gaps = _measure(run, "turborepo", case, subfolder, argv, TURBO_ENV)
    found = {row["fullName"]: (package["path"], row["script"], row.get("command"),
                                sorted(item["fullName"] for item in row["directDependencies"]["items"]))
             for package in facts.get("data", {}).get("packages", {}).get("items", ())
             for row in package["tasks"]["items"]}
    chosen = found.get(task)
    verified = bool(chosen and chosen[:3] == (directory, command, command if case == MINURL else None)
                    and (not dependency or dependency in chosen[3]))
    report("turborepo", *case, "task-query", argv, cwd=subfolder, returncode=0, verified=verified,
           evidence=json.dumps({key: value for key, value in found.items()
                                if key == task or key == dependency or key.endswith("#preview")}),
           gap=gaps if verified else f"expected {task} and its dependency in the package task graph")
    assert verified, facts


@ENGINE
def test_real_turborepo_probes_a_script_with_no_task_configuration(tmp_path):
    subfolder = "examples/with-vite"
    _, _, run = _read(tmp_path, TURBO, subfolder)
    argv = ["./node_modules/.bin/turbo", "run", "web#preview", "--dry=json"]
    unscoped_argv = ["./node_modules/.bin/turbo", "run", "--dry=json"]
    answer, unscoped = run([{"tool": "tsc", "cwd": ".", "argv": command, "phase": "execute", "env": TURBO_ENV}
                            for command in (argv, unscoped_argv)])
    evidence = (answer["stderr"] or answer["stdout"]).strip()
    report("turborepo", *TURBO, "task-call", argv, cwd=subfolder, returncode=answer["returncode"],
           evidence=evidence[-800:], gap="the package script listed by query is not callable as a Turbo task")
    assert answer["returncode"] == 1 and "Could not find task `web#preview`" in evidence, evidence
    output = (unscoped["stdout"] + "\n" + unscoped["stderr"]).strip()
    try:
        catalogue = json.loads(unscoped["stdout"])
    except ValueError:
        catalogue = None
    report("turborepo", *TURBO, "unscoped-catalogue", unscoped_argv, cwd=subfolder,
           returncode=unscoped["returncode"], verified=bool(catalogue), evidence=output[-1000:],
           gap="" if catalogue else "unscoped dry run did not return machine-readable task rows")
    assert unscoped["returncode"] == 1 and catalogue is None and "No tasks provided" in output, output


@ENGINE
def test_real_turborepo_builds_a_package_and_its_dependency(tmp_path):
    _, _, run = _read(tmp_path, MINURL, ".")
    argv = ["./node_modules/.bin/turbo", "run", "@minurl/api#build"]
    dry, built, artifact = run([{"tool": "tsc", "cwd": ".", "argv": command, "phase": "execute", "env": TURBO_ENV}
                                for command in ([*argv, "--dry=json"], argv,
                                                ["sh", "-c", "test -s packages/utils/dist/index.js && "
                                                 "test -s apps/api/dist/index.js"])])
    found = {row["taskId"]: row for row in json.loads(dry["stdout"]).get("tasks", ())} if not dry["returncode"] else {}
    ordered = "@minurl/utils#build" in found.get("@minurl/api#build", {}).get("dependencies", ())
    report("turborepo", *MINURL, "dry-run", [*argv, "--dry=json"], returncode=dry["returncode"], verified=ordered,
           evidence="@minurl/api#build depends on @minurl/utils#build" if ordered else dry["stderr"][-800:])
    output = (built["stdout"] + "\n" + built["stderr"]).strip()[-1000:]
    verified = artifact["returncode"] == 0
    report("turborepo", *MINURL, "build", argv, returncode=built["returncode"], verified=verified, evidence=output,
           gap="" if verified else "expected both dist/index.js outputs")
    assert ordered, found
    assert built["returncode"] == 0 and verified, output


@ENGINE
def test_real_turborepo_model_and_build(tmp_path):
    """PallabDev/Monorepo-Setup: `premap.turbo` discovers root and per-package command nodes with task
    dependencies, builds, and persistent dev starts via `turbo run ... --dry=json`, then builds `@minurl/api#build`."""
    project, manifest, run = _read(tmp_path, MINURL, ".")
    record = premap.write(manifest, sources=(premap.turbo,), runner=run)
    by_path = {cf["path"]: {n["name"]: n for n in cf["nodes"]} for cf in record.get("command_files") or ()}
    api_build_node = (by_path.get("apps/api/package.json") or {}).get("turbo:@minurl/api#build")
    builds = {b["argv"][-1]: b for b in record.get("builds") or ()}
    starts = {s["argv"][-1]: s for s in record.get("starts") or ()}
    modeled = bool(
        "turbo.json" in by_path and "build" in by_path["turbo.json"]
        and api_build_node is not None and "@minurl/utils#build" in api_build_node.get("needs", ())
        and "@minurl/api#build" in builds and "@minurl/api#dev" in starts
    )
    report("turborepo", *MINURL, "model", ["turbo", "run", "--dry=json"],
           returncode=0 if modeled else None, verified=modeled,
           evidence=f"builds={sorted(builds)}, starts={sorted(starts)}" if modeled else "",
           gap="" if modeled else str(record.get("gaps"))[-1500:])
    assert modeled, (by_path, builds, starts, record.get("gaps"))

    built, artifact = run([
        {"tool": "turbo", "cwd": ".", "argv": builds["@minurl/api#build"]["argv"], "phase": "execute"},
        {"tool": "turbo", "cwd": ".", "argv": ["sh", "-c", "test -s packages/utils/dist/index.js && test -s apps/api/dist/index.js"],
         "phase": "execute"},
    ])
    ok = built["returncode"] == 0 and artifact["returncode"] == 0
    report("turborepo", *MINURL, "build-model", builds["@minurl/api#build"]["argv"],
           returncode=built["returncode"], verified=ok,
           evidence=(built["stdout"] + "\n" + built["stderr"]).strip()[-800:],
           gap="" if ok else "expected dist outputs from premap.turbo build argv")
    assert ok, (built, artifact)


@ENGINE
def test_real_turborepo_with_vitest_model_and_observed_tests(tmp_path):
    """vercel/turborepo (`examples/with-vitest`): `premap.turbo` discovers builds, starts, and `turbo-run` test tasks
    (including upstream `@repo/vitest-config#build` deps), and Step 7 observes a test task under V8 recording."""
    subfolder = "examples/with-vitest"
    project, manifest, run = _read(tmp_path, TURBO, subfolder)
    record = premap.write(manifest, sources=(premap.npm, premap.turbo), runner=run)
    turbo_tests = [t for t in record.get("tests") or () if t.get("runner") == "turbo-run"]
    builds = record.get("builds") or []
    starts = record.get("starts") or []
    by_path = {cf["path"]: {n["name"]: n for n in cf["nodes"]} for cf in record.get("command_files") or ()}
    modeled = bool("turbo.json" in by_path and builds and turbo_tests)
    report("turborepo", *TURBO, "model", ["turbo", "run", "--dry=json"], cwd=subfolder,
           returncode=0 if modeled else None, verified=modeled,
           evidence=f"builds={len(builds)}, starts={len(starts)}, tests={[t['argv'][-1] for t in turbo_tests]}" if modeled else "",
           gap="" if modeled else str(record.get("gaps"))[-1500:])
    assert modeled, (builds, starts, turbo_tests, record.get("gaps"))

    chosen = sorted(turbo_tests, key=lambda t: t["root"])[0]
    files = preparation.perimeter_files(project)
    read = lambda rel: (project / rel).read_text(encoding="utf-8", errors="replace")
    planned = dynamic_js.plan({**record, "tests": [chosen]}, files, read)
    observed = dynamic_js.observe(project, planned, tmp_path / "turbo-observe")
    ran = bool(observed.get("state") == "ran" and observed.get("runs")
               and observed["runs"][0]["state"] == "ran" and observed["runs"][0]["exit_code"] == 0
               and len(observed.get("sites") or ()) > 0)
    report("turborepo", *TURBO, "observe", chosen["argv"], cwd=subfolder,
           returncode=observed["runs"][0]["exit_code"] if observed.get("runs") else None, verified=ran,
           evidence=f"task={chosen['argv'][-1]}, sites={len(observed.get('sites') or ())}" if ran else "",
           gap="" if ran else str(observed.get("gaps") or observed)[-1500:])
    assert ran, observed



@ENGINE
def test_real_turborepo_answers_a_root_turbo_run_test(tmp_path):
    """vercel/turborepo (`examples/with-vitest`), whose root `test` script is `turbo run test`: Turborepo's dry run of
    that command lists each package's `test` task with what it depends on, `@repo/vitest-config#build` and a `transit`
    task no package has a script for (`<NONEXISTENT>`), with its own dependencies. Each `test` task runs on its own
    (`turbo-run`), so `premap.turbo` says the root script's suites run elsewhere. The `transit` tasks reach only other
    `transit` tasks (`dependsOn: ["^transit"]`), all `<NONEXISTENT>`: that a task with a command reached only through
    one is followed, tests/test_codebase_map_premap_turbo.py proves alone."""
    subfolder = "examples/with-vitest"
    _, manifest, run = _read(tmp_path, TURBO, subfolder)
    asked = []

    def kept(commands, *args, **kwargs):
        results = run(commands, *args, **kwargs)
        asked.extend(zip(commands, results))
        return results
    record = premap.write(manifest, sources=(premap.npm, premap.npm_tests, premap.turbo), runner=kept)
    argv = ["./node_modules/.bin/turbo", "run", "test", "--dry=json"]
    answer = next((result for command, result in asked if command["argv"] == argv), {"returncode": None, "stdout": ""})
    tasks = {item["taskId"]: item for item in json.loads(answer["stdout"])["tasks"]} if answer["returncode"] == 0 else {}
    tests = {task_id for task_id, item in tasks.items() if item["task"] == "test" and item["command"] != "<NONEXISTENT>"}
    listed = bool(tests == {"web#test", "docs#test", "@repo/math#test"}
                  and all("@repo/vitest-config#build" in tasks[task_id]["dependencies"] for task_id in tests)
                  and tasks.get("web#transit", {}).get("command") == "<NONEXISTENT>"
                  and tasks["web#transit"]["dependencies"])
    elsewhere = any(gap["kind"] == "tests_run_elsewhere" and gap["path"] == "package.json#scripts.test"
                    for gap in record.get("gaps") or ())
    report("turborepo", *TURBO, "root-script", argv, cwd=subfolder, returncode=answer["returncode"],
           verified=listed and elsewhere, evidence=f"tests={sorted(tests)}, tasks={len(tasks)}",
           gap="" if listed and elsewhere else str(record.get("gaps"))[-1500:])
    assert listed, tasks
    assert elsewhere, record.get("gaps")
