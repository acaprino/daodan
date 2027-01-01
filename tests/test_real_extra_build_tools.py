"""Run legacy Lerna restore and Vite project scripts in Daodan's engine."""
from __future__ import annotations

import os

import pytest

from daodan.core import container, container_runner, premap, preparation, snapshot
from daodan.core.dynamic import app, javascript as dynamic_js
from real_build_tools import checkout, report


pytestmark = pytest.mark.skipif(
    os.environ.get("DAODAN_BUILD_TOOLS_SMOKE") != "1", reason="set DAODAN_BUILD_TOOLS_SMOKE=1 to run a real container")

LERNA = ("lerna/getting-started-example", "71f430ff5df8ca48de465dcb288983bf472c5cc1")
STENCIL = ("bitflower/stencil-lerna", "97227ee043988c5329f31543e1e88b02eaaee6ec")
VITE = ("mutoe/vue3-realworld-example-app", "741c215ef0f674f90fcb03c5493a1b3a3a7f1b03")


def _read(tmp_path, case, sources):
    project = tmp_path / "project"
    checkout(project, *case)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    run = container_runner.runner(manifest)
    return project, run, premap.write(manifest, sources=sources, runner=run)


def _run(run, tool, case, commands):
    specs = [{"tool": "tsc", "cwd": cwd, "argv": argv, "phase": "execute"} for cwd, argv in commands]
    try:
        return run(specs)
    except (container.Gap, RuntimeError) as error:
        gap = error.cause if isinstance(error, container.Gap) else str(error)
        for cwd, argv in commands:
            report(tool, *case, "execute", argv, cwd=cwd, gap=gap)
        pytest.fail(gap)


def _said(result):
    return (result["stdout"] + "\n" + result["stderr"]).strip()[-1200:]


@pytest.mark.parametrize(("case", "member", "dependency", "folder", "script"), [
    pytest.param(LERNA, "remixapp", "header", "header", "test", id="lerna-example"),
    pytest.param(STENCIL, "pkg2", "@ryancavanaugh/pkg1", "pkg1", "build", id="stencil-lerna"),
])
def test_real_legacy_lerna_bootstraps_locked_members(tmp_path, case, member, dependency, folder, script):
    project, run, record = _read(tmp_path, case, (premap.npm,))
    files = preparation.perimeter_files(project)
    restored = preparation.node_prepare(files, lambda rel: (project / rel).read_text(encoding="utf-8"))
    argv = preparation.RESTORES["lerna"]["line"].split()
    legacy = restored["restores"] == {"npm": ["."], "lerna": ["."]}
    report("lerna", *case, "discovery", argv, returncode=0 if legacy else None,
           evidence="legacy bootstrap selected after the root's npm restore" if legacy else "",
           gap="" if legacy else str(restored["restores"]))
    assert legacy, restored

    [node] = [item for listing in record["command_files"] if listing["path"] == f"packages/{folder}/package.json"
              for item in listing["nodes"] if item["name"] == script]
    link_argv = ["readlink", "-f", f"packages/{member}/node_modules/{dependency}"]
    task_argv = [*node["call"], "--", "--runInBand"] if script == "test" else node["call"]
    commands = [(".", link_argv), (node["root"], task_argv)]
    if script == "build":
        commands.append((node["root"], ["test", "-s", "lib/index.js"]))
    link, tested, *artifact = _run(run, "lerna", case, commands)
    linked = link["returncode"] == 0 and link["stdout"].strip() == f"/work/packages/{folder}"
    gaps = " | ".join(gap["detail"] for gap in link.get("gaps", ()))
    report("lerna", *case, "restore", argv, returncode=link["returncode"], verified=linked,
           evidence=_said(link), gap=gaps or ("" if linked else f"{member} did not link {dependency}"))
    ran = (artifact[0]["returncode"] == 0 if artifact else
           "Test Suites:" in tested["stderr"] and "passed" in tested["stderr"])
    evidence = _said(tested) + ("\nlib/index.js is nonempty" if artifact and ran else "")
    report("lerna", *case, script, task_argv, cwd=node["root"], returncode=tested["returncode"],
           evidence=evidence, verified=ran, gap="" if ran else "no passing Jest suite or compiled artifact")
    assert linked, (link, gaps)
    assert tested["returncode"] == 0 and ran, tested


def test_real_lerna_model_graph_and_observed_tests(tmp_path):
    """lerna/getting-started-example: native `premap.lerna` discovers all 3 packages and internal graph
    (`remixapp -> footer, header`) plus `lerna.json` command nodes, and Step 7 observes `packages/header` tests."""
    project, _, record = _read(tmp_path, LERNA, (premap.lerna, premap.npm_tests))
    ws = next((w for w in record.get("workspace") or () if w.get("tool") == "lerna"), None)
    units = {u["name"]: u for u in record.get("units") or ()}
    lerna_file = next((c for c in record.get("command_files") or () if c["path"] == "lerna.json"), None)
    modeled = bool(ws and set(ws["members"]) == {"packages/footer", "packages/header", "packages/remixapp"}
                   and set(units.get("remixapp", {}).get("depends_on") or ()) == {"footer", "header"}
                   and lerna_file and any(n["name"] == "run:test" for n in lerna_file["nodes"]))
    report("lerna", *LERNA, "model", ["lerna", "list", "--all", "--json"], returncode=0 if modeled else None,
           verified=modeled,
           evidence=f"members={ws['members'] if ws else []}; remixapp deps={units.get('remixapp', {}).get('depends_on')}" if modeled else "",
           gap="" if modeled else str(record.get("gaps"))[-1500:])
    assert modeled, (ws, units, lerna_file, record.get("gaps"))

    header_test = [t for t in record.get("tests") or () if t["root"] == "packages/header"]
    files = preparation.perimeter_files(project)
    read = lambda rel: (project / rel).read_text(encoding="utf-8", errors="replace")
    planned = dynamic_js.plan({**record, "tests": header_test}, files, read)
    observed = dynamic_js.observe(project, planned, tmp_path / "lerna-observe")
    ran = bool(observed.get("state") == "ran" and observed.get("runs")
               and observed["runs"][0]["state"] == "ran" and observed["runs"][0]["exit_code"] == 0
               and len(observed.get("sites") or ()) > 0)
    report("lerna", *LERNA, "observe", ["npm", "test"], cwd="packages/header",
           returncode=observed["runs"][0]["exit_code"] if observed.get("runs") else None, verified=ran,
           evidence=f"sites={len(observed.get('sites') or ())}" if ran else "",
           gap="" if ran else str(observed.get("gaps") or observed)[-1500:])
    assert ran, observed


def test_real_vite_builds_and_starts_the_realworld_app(tmp_path):
    project, run, record = _read(tmp_path, VITE, (premap.npm_start, premap.npm))
    [build] = [row for row in record["builds"] if row["declared_in"] == "package.json#scripts.build"]
    [start] = [row for row in record["starts"] if row["declared_in"] == "package.json#scripts.dev"]
    [listing] = [row for row in record["command_files"] if row["path"] == "package.json"]
    nodes = {node["name"]: node for node in listing["nodes"]}
    scripts = {name: nodes[name]["runs"][0][1] for name in ("build", "dev")}
    assert scripts == {"build": "vite build", "dev": "vite --port 4173"}, scripts
    assert build["argv"] == nodes["build"]["call"] and start["argv"] == nodes["dev"]["call"]
    report("vite", *VITE, "discovery", premap.npm.QUERY, returncode=0,
           evidence="package.json#scripts.build (vite build); package.json#scripts.dev (vite --port 4173)")

    argv = [f"{preparation.T}/corepack/bin/corepack", *build["argv"]]
    built, index = _run(run, "vite", VITE, [(build["root"], argv), (build["root"], ["test", "-s", "dist/index.html"])])
    say = _said(built)
    report("vite", *VITE, "build", argv, cwd=build["root"], returncode=built["returncode"],
           verified=index["returncode"] == 0, evidence=say, gap="" if index["returncode"] == 0 else "dist/index.html missing")
    assert built["returncode"] == index["returncode"] == 0, (built, index)

    plan = app.plan({**record, "starts": [{**start, "surface": "web"}]}, project=project)
    seen = app.observe(project, plan, tmp_path / "observe")
    ready = any(one["state"] == "ready" and one.get("port") == 4173 for one in seen.get("apps", ()))
    report("vite", *VITE, "start", start["argv"], cwd=start["root"], returncode=0 if ready else None,
           evidence="port 4173 ready" if ready else "", gap="" if ready else str(seen.get("gaps", ()))[:1000])
    assert ready, seen
