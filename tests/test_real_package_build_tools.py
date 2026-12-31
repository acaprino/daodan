"""Package and frontend tool proofs using pinned upstream projects in Daodan's engine."""
from __future__ import annotations

import json
import os
import shlex
import shutil
from collections import Counter
from pathlib import Path

import pytest

from daodan.core import container, container_runner, egress, node_preparation, premap, preparation, snapshot
from daodan.core.dynamic import app, python as dynamic_python
from real_build_tools import checkout, report


pytestmark = pytest.mark.skipif(
    os.environ.get("DAODAN_BUILD_TOOLS_SMOKE") != "1", reason="set DAODAN_BUILD_TOOLS_SMOKE=1 to run a real container")

GLANCES = ("nicolargo/glances", "9c8548e8f14c91d928784b2c1897e11c6ff47cf5")
MINURL = ("PallabDev/Monorepo-Setup", "42bba63eb7cd57aebfb303af760cc609e108f0b6")
ZUSTAND = ("pmndrs/zustand", "5d66d53be80363b94491868b41325ea058fd16bb")
SEMVER = ("python-semver/python-semver", "b6e83e3e40d3a7570386e8d694ae8011477a55c1")
YARN_EXAMPLE = ("yarnpkg/example-yarn-package", "0b8f43f77361ff7739bcb42de7787b09208bcece")
BUN_APP = ("elysiajs/elysia", "e212071ad4197cadcb9d95027ba8b9d1dea9dd20")
BUN_IDR = ("k-ardliyan/idr-exchange-rates", "a439f70bac5071a72a4570478870175e1821cb5c")
ANGULAR_APP = ("gothinkster/angular-realworld-example-app", "a7a19c511b0b25aab1d929a4c0fe6ba55aaeff5c")
ANGULAR_SPEC = ("realworld-apps/realworld", "4248dbe042138a357578c15a655a38c12abba353")
IONIC_APP = ("ionic-team/ionic-conference-app", "bfc859271135290d6f448e16ab3a7c40069a6374")  # unit-test: Vitest, jsdom
JHIPSTER_APP = ("jhipster/jhipster-sample-app", "6b000b5d23a36c45e01472471b84a44fa2464044")
NEST_CONFIG = ("nestjs/config", "c22dd3aa860a8a4751641c2bdc78eb97053ed23a")
PYPA_SAMPLE = ("pypa/sampleproject", "621e4974ca25ce531773def586ba3ed8e736b3fc")
POETRY = ("python-poetry/poetry", "3cc663a738522c90dc2b50fcadc74e39ada4b73a")
FLASK = ("pallets/flask", "c12a5d874c5a014495eb2db8a73f40037bc813ac")  # 3.0.3: requirements/*.txt from pip-compile


def _read(tmp_path: Path, case: tuple, sources, *, submodules=()):
    project = tmp_path / "project"
    checkout(project, *case)
    for folder, repository, commit in submodules:
        checkout(project / folder, repository, commit)
    manifest = tmp_path / "snapshot" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    run = container_runner.runner(manifest)
    return project, run, premap.write(manifest, sources=sources, runner=run)


def _listing(record, tool: str, case: tuple, argv: list[str], cwd: str, nodes: set[str]):
    buildfile = (Path(cwd) / "package.json").as_posix()
    files = [one for one in record.get("command_files", ()) if one["path"] == buildfile]
    found = {node["name"]: node for item in files for node in item["nodes"]}
    ok = nodes <= found.keys()
    report(tool, *case, "discovery", argv, cwd=cwd, returncode=0 if ok else None,
           evidence=", ".join(sorted(found)), gap="" if ok else f"missing scripts: {sorted(nodes - found.keys())}")
    assert ok, record["gaps"]
    return found


def _run(run, setup: str, tool: str, case: tuple, phase: str, argv: list[str], cwd: str = ".",
         *, prepare=False, expected=""):
    try:
        result, = run([{"tool": setup, "argv": argv, "cwd": cwd,
                        "phase": "prepare" if prepare else "execute"}])
    except container.Gap as error:
        report(tool, *case, phase, argv, cwd=cwd, gap=error.cause)
        pytest.fail(error.cause)
    output = result["stderr"] + "\n" + result["stdout"]
    verified = not expected or expected in output
    report(tool, *case, phase, argv, cwd=cwd, returncode=result["returncode"], evidence=output.strip()[-1000:],
           verified=verified, gap="" if verified else f"missing expected output {expected!r}")
    return result


def _corepack(argv: list[str]) -> list[str]:
    return [f"{preparation.T}/corepack/bin/corepack", *argv]


def test_real_webpack_build_and_dev_server_via_npm(tmp_path):
    project, run, record = _read(tmp_path, GLANCES, (premap.npm_start, premap.npm))
    folder = "glances/outputs/static"
    nodes = _listing(record, "npm", GLANCES, premap.npm.QUERY, folder, {"build", "start"})
    assert "webpack" in nodes["build"]["runs"][0][1]
    build = _run(run, "tsc", "webpack", GLANCES, "build", nodes["build"]["call"], folder, expected="compiled successfully")
    assert build["returncode"] == 0 and "compiled" in build["stdout"].lower(), build

    start, = [one for one in record["starts"] if one["root"] == folder and one["argv"] == nodes["start"]["call"]]
    port = 61209  # the port defined in this project's webpack.config.js
    plan = app.plan({**record, "starts": [{**start, "port": port, "surface": "web"}]}, project=project)
    observed = app.observe(project, plan, tmp_path / "observe")
    ready = any(one["state"] == "ready" and one["port"] == port for one in observed.get("apps", ()))
    report("webpack", *GLANCES, "start", start["argv"], cwd=folder, returncode=0 if ready else None,
           evidence=f"port {port} ready" if ready else "", gap="" if ready else str(observed.get("gaps", ()))[:1000])
    assert ready, observed


def test_real_pnpm_scripts_and_typescript_configuration(tmp_path):
    _, run, record = _read(tmp_path, ZUSTAND, (premap.npm, premap.tsc))
    nodes = _listing(record, "pnpm", ZUSTAND, premap.npm.QUERY, ".", {"test:types", "test:spec"})
    assert nodes["test:types"]["call"] == ["pnpm", "run", "test:types"]
    source = next(one for one in record["sources"] if one["source"].startswith("tsc@"))
    gaps = [gap for gap in record["gaps"] if (gap.get("source") or "").startswith("tsc@")]
    ok = source["state"] == "ran" and not any(gap["kind"] == "model_failed" for gap in gaps)
    report("typescript", *ZUSTAND, "discovery", ["tsc", "--showConfig"], returncode=0 if ok else None,
           evidence=source["source"], gap=str(gaps)[:1000])
    result = _run(run, "tsc", "typescript", ZUSTAND, "check", _corepack(nodes["test:types"]["call"]))
    assert result["returncode"] == 0, result
    result = _run(run, "tsc", "pnpm", ZUSTAND, "test", _corepack(nodes["test:spec"]["call"]), expected="Tests ")
    assert result["returncode"] == 0 and "Tests " in result["stdout"], result


def test_real_uv_lock_model_and_wheel(tmp_path):
    _, run, record = _read(tmp_path, SEMVER, (premap.uv,))
    units = [one["name"] for one in record["units"] if one["kind"] == "python-project"]
    report("uv", *SEMVER, "discovery", premap.uv.EXPORT, returncode=0 if "semver" in units else None,
           evidence=", ".join(name for name in units if name), gap="" if "semver" in units else str(record["gaps"])[:1000])
    assert "semver" in units, record["gaps"]
    result = _run(run, "uv", "uv", SEMVER, "build", ["uv", "build", "--wheel"], prepare=True, expected=".whl")
    assert result["returncode"] == 0 and ".whl" in result["stderr"] + result["stdout"], result


def test_real_yarn_installs_locked_dependencies_and_runs_jest(tmp_path):
    project, run, record = _read(tmp_path, YARN_EXAMPLE, (premap.npm,))
    nodes = _listing(record, "yarn", YARN_EXAMPLE, premap.npm.QUERY, ".", {"test"})
    assert nodes["test"]["call"] == ["yarn", "run", "test"]
    scope = egress.name(project)
    with egress.analysis(scope):
        egress.respond("repo.yarnpkg.com", scope, "once")
        result = _run(run, "tsc", "yarn", YARN_EXAMPLE, "test", _corepack(nodes["test"]["call"]), expected="1 test passed")
    assert result["returncode"] == 0 and "1 test passed" in result["stderr"], result


def test_real_bun_builds_elysia(tmp_path):
    with node_preparation.analysis():
        _, run, record = _read(tmp_path, BUN_APP, (premap.npm,))
        nodes = _listing(record, "bun", BUN_APP, premap.npm.QUERY, ".", {"build"})
        argv = nodes["build"]["call"]
        assert argv == ["bun", "run", "build"]
        result, files = run([{"tool": "tsc", "argv": argv}, {"tool": "tsc", "argv": ["find", "dist", "-type", "f"]}])
    said = (result["stderr"] + "\n" + result["stdout"]).strip()[-1000:]
    built = files["returncode"] == 0 and bool(files["stdout"].strip())
    report("bun", *BUN_APP, "build", argv, returncode=result["returncode"],
           evidence=f"{len(files['stdout'].splitlines())} dist files\n{said}", verified=built,
           gap="" if built else "no build artifacts under dist")
    assert result["returncode"] == files["returncode"] == 0 and files["stdout"].strip(), (said, files)


def test_real_bun_inspector_locates_a_test_call(tmp_path):
    fixture = Path(__file__).with_name("fixtures") / "dynamic" / "bun-inspector"
    project = tmp_path / "project"
    for folder in ("src", "test"):
        shutil.copytree(fixture / folder, project / folder)
    (project / "package.json").write_text(json.dumps({
        "name": "bun-inspector-probe", "private": True, "packageManager": f"bun@{preparation.BUN}",
    }), encoding="utf-8")
    manifest = tmp_path / "snapshot" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    name = "bun-inspector-probe.cjs"
    argv = ["node", f"{container_runner.IN}/{name}"]
    run = container_runner.runner(manifest)
    result, = run([{"tool": "tsc", "argv": argv, "inputs": {name: (fixture / "probe.cjs").read_text(encoding="utf-8")}}])
    prefix = "BUN_INSPECTOR_RESULT "
    evidence = next((line.removeprefix(prefix) for line in result["stdout"].splitlines()
                     if line.startswith(prefix)), "")
    details = json.loads(evidence) if evidence else {}
    verified = result["returncode"] == 0 and details.get("bun") == preparation.BUN
    report("bun", "tests/fixtures/dynamic/bun-inspector", "", "inspector", argv, returncode=result["returncode"],
           verified=verified, evidence=evidence,
           gap="" if verified else details.get("error") or result["stderr"][-3000:])
    assert verified, result


@pytest.mark.parametrize("case,argv,test_file,call", [
    (BUN_APP, ["bun", "test", "./test/schema/schema-utils.test.ts", "-t", "returns properties for Object schema"],
     "test/schema/schema-utils.test.ts", (12, "getSchemaProperties", "src/schema.ts", 1142)),
    (BUN_IDR, ["npm", "run", "test"], "test/utils/errors.test.ts", (6, "mapErrorToHttp", "src/utils/errors.ts", 33)),
], ids=["elysia", "idr"])
def test_real_bun_records_calls_without_pausing(tmp_path, case, argv, test_file, call):
    from daodan.core.dynamic import javascript

    project, run, record = _read(tmp_path, case, (premap.npm, premap.npm_tests))
    normal, = run([{"tool": "tsc", "argv": argv}])
    if argv[0] == "bun":
        # Exercise the observer's explicitly confirmed command path with one Elysia test.
        record["tests"] = [{"root": ".", "runner": "bun", "argv": argv, "declared_in": test_file, "source": "user"}]
    planned = javascript.plan(record, [], lambda rel: None)
    [planned_run] = planned["runs"]
    assert planned_run["runner"] == "bun"
    if argv[0] == "bun":
        assert javascript._command(planned_run) == shlex.join(argv)
    else:
        assert not planned_run.get("script") and planned_run["declared_in"] == "package.json#scripts.test"
    output = tmp_path / "observe"
    traced = javascript.observe(project, planned, output)
    outcome, = traced.get("runs") or [{}]
    line, name, target, target_line = call
    sites = traced.get("sites") or ()
    found = [site for site in sites
             if (site["file"], site["line"], site["name"]) == (test_file, line, name)
             and any((callee.get("file"), callee.get("line")) == (target, target_line)
                     and callee.get("kind") == "project" and callee.get("column") is not None
                     for callee in site["callees"])]
    exit_code = outcome.get("exit_code")
    seen = {"baseline_exit": normal["returncode"], "recorded_exit": exit_code, "sites": len(sites), "expected_call": found}
    verified = normal["returncode"] == exit_code == 0 and bool(found)
    said = str(traced.get("gaps"))[-2000:] if not verified else ""
    report("bun", *case, "recorded-tests", argv, returncode=exit_code, verified=verified,
           evidence=json.dumps(seen), gap=said)
    assert verified, (seen, normal["stderr"], said)


def test_real_angular_workspace_resolves_build_and_serve(tmp_path):
    project, run, record = _read(tmp_path, ANGULAR_APP, (premap.angular_workspace, premap.npm),
                                 submodules=[("realworld", *ANGULAR_SPEC)])
    builds = record.get("builds") or ()
    starts = record.get("starts") or ()
    report("angular", *ANGULAR_APP, "discovery", [premap.angular_workspace.SCRIPT],
           returncode=0 if builds and starts else None, evidence=str(builds)[:600],
           gap="" if builds and starts else str(record["gaps"])[:1000])
    assert builds and starts, record["gaps"]
    build = builds[0]
    # This workspace's default production configuration requests Google Fonts.
    # Its development configuration is declared by the project and builds offline.
    answer = _run(run, "angular-workspace", "angular", ANGULAR_APP, "build",
                  [*build["argv"], "--configuration", "development"], build["root"], expected="Output location:")
    assert answer["returncode"] == 0 and "Output location:" in answer["stdout"], answer

    start, = starts
    port = 4200  # Angular CLI's default development server port
    planned = app.plan({**record, "starts": [{**start, "port": port, "surface": "web"}]}, project=project)
    observed = app.observe(project, planned, tmp_path / "observe")
    ready = any(one["state"] == "ready" and one["port"] == port for one in observed.get("apps", ()))
    report("angular", *ANGULAR_APP, "start", start["argv"], cwd=start["root"], returncode=0 if ready else None,
           evidence=f"port {port} ready" if ready else "", gap="" if ready else str(observed.get("gaps", ()))[:1000])
    assert ready, observed


def test_real_angular_targets_are_command_nodes_and_ng_test_runs_in_the_dynamic_step(tmp_path):
    """The Ionic conference app: every target and configuration `readWorkspace` gives is a command node of
    `angular.json`; its `test` target (`@angular/build:unit-test`, Vitest on jsdom) is `ng test --watch=false`, which
    the dynamic step runs as written, under the recorder; its build and its `ng serve` as the CLI declares them."""
    from daodan.core.dynamic import javascript
    project, run, record = _read(tmp_path, IONIC_APP, (premap.angular_workspace, premap.npm))
    nodes = {node["name"]: node for listed in record.get("command_files") or () if listed["path"] == "angular.json"
             for node in listed["nodes"]}
    tests = [one for one in record.get("tests") or () if one["runner"] == "ng"]
    found = {"app:test", "app:build:ci", "app:serve:production"} <= nodes.keys() and len(tests) == 1
    report("angular", *IONIC_APP, "discovery", [premap.angular_workspace.SCRIPT], returncode=0 if found else None,
           evidence=f"command nodes {sorted(nodes)}; tests {[one['argv'] for one in tests]}",
           gap="" if found else str(record["gaps"])[:1000])
    assert found, record["gaps"]
    assert all(node["line"] for node in nodes.values()), nodes

    build, = record["builds"]
    answer = _run(run, "angular-workspace", "angular", IONIC_APP, "build", build["argv"], build["root"],
                  expected="Output location:")
    assert answer["returncode"] == 0, answer

    files = sorted(path.relative_to(project).as_posix() for path in project.rglob("*")
                   if path.is_file() and ".git" not in path.relative_to(project).parts)
    planned = javascript.plan(record, files, lambda rel: (project / rel).read_text(encoding="utf-8", errors="replace"))
    [one] = [item for item in planned["runs"] if item["runner"] == "ng"]
    observed = javascript.observe(project, planned, tmp_path / "tests")
    [done] = [item for item in observed.get("runs") or () if item["runner"] == "ng"] or [{}]
    ran = observed.get("state") == "ran" and done.get("state") == "ran" and done.get("exit_code") == 0
    sites = observed.get("sites") or ()
    sources = {file for file in files if file.endswith(".ts")}
    placed = [site for site in sites if site["file"] in sources
              and any(callee.get("file") in sources and callee.get("column") is not None
                      for callee in site["callees"] if callee.get("kind") == "project")]
    said = str([(gap.get("kind"), gap.get("detail", "")[:300]) for gap in observed.get("gaps") or ()])[-1500:]
    report("angular", *IONIC_APP, "tests", one["argv"], returncode=done.get("exit_code"), verified=ran and bool(placed),
           evidence=f"{one['declared_in']}: ran, exit 0; {len(sites)} sites in {len({s['file'] for s in sites})} files, "
                    f"{len(placed)} sites reach a function placed in project TypeScript" if ran else "",
           gap="" if ran and placed else (said if ran else str({k: observed.get(k) for k in
                                                               ("state", "cause", "runs", "gaps")})[-2000:]))
    assert ran and placed, observed.get("gaps")

    start, = record["starts"]
    port = 4200  # Angular CLI's default development server port
    planned = app.plan({**record, "starts": [{**start, "port": port, "surface": "web"}]}, project=project)
    observed = app.observe(project, planned, tmp_path / "observe")
    ready = any(one["state"] == "ready" and one["port"] == port for one in observed.get("apps", ()))
    report("angular", *IONIC_APP, "start", start["argv"], cwd=start["root"], returncode=0 if ready else None,
           evidence=f"port {port} ready" if ready else "", gap="" if ready else str(observed.get("gaps", ()))[:1000])
    assert ready, observed


def _source_map_runs(tmp_path, monkeypatch, project, planned):
    """Read V8's script metadata and placed sites for each variant of the same command."""
    from daodan.core.dynamic import javascript

    run, = planned["runs"]
    fixture = Path(__file__).with_name("fixtures") / "dynamic" / "script-source-maps.cjs"
    recorder = tmp_path / javascript.RECORDER.name
    recorder.write_bytes(javascript.RECORDER.read_bytes() + b"\n" + fixture.read_bytes())
    monkeypatch.setattr(javascript, "RECORDER", recorder)

    preload = f"--require {javascript.IN}/{recorder.name}"
    control = ["env", "DYN_TEST_INSPECTOR=0"]
    plain = [*control, *run["argv"]]
    debug = [*control, f"NODE_OPTIONS={preload} --inspect=127.0.0.1:0", *run["argv"]]
    output = tmp_path / "source-maps"
    observed = javascript.observe(project, {**planned, "runs": [{**run, "argv": plain}, {**run, "argv": debug}]}, output)
    log_dir = output / Path(javascript.OUT).name
    for number, (phase, argv) in enumerate((("default", plain), ("inspector", debug))):
        outcome = observed["runs"][number] if number < len(observed["runs"]) else {}
        log = log_dir / f"tests-{number}.log"
        scripts = {}
        if log.is_file():
            for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
                if line.startswith("DAODAN_SOURCE_MAP "):
                    entry = json.loads(line.removeprefix("DAODAN_SOURCE_MAP "))
                    scripts[entry["file"], entry["map"]] = entry
        sites = javascript.sites(log_dir, number)
        yield phase, argv, outcome, list(scripts.values()), sites, observed.get("gaps")


@pytest.mark.parametrize("case", [IONIC_APP, JHIPSTER_APP], ids=["ionic", "jhipster"])
def test_real_angular_unit_test_source_maps(tmp_path, monkeypatch, case):
    from daodan.core.dynamic import javascript

    project, _, record = _read(tmp_path, case, (premap.angular_workspace, premap.npm))
    tests = [test for test in record["tests"] if test["runner"] == "ng"]
    planned = javascript.plan({**record, "tests": tests}, [], lambda rel: None)
    for phase, argv, outcome, scripts, sites, gaps in _source_map_runs(tmp_path, monkeypatch, project, planned):
        chunks = [entry for entry in scripts if Path(entry["file"]).name.startswith("chunk-")]
        evidence = {"scripts": dict(Counter(entry["map"] for entry in scripts)),
                    "chunks": dict(Counter(entry["map"] for entry in chunks)),
                    "example_chunk": next(iter(chunks), None), "sites": len(sites),
                    "source_files_with_sites": len({site["file"] for site in sites})}
        report("angular", *case, f"source-maps-{phase}", argv, returncode=outcome.get("exit_code"),
               evidence=json.dumps(evidence), verified=bool(chunks),
               gap="" if chunks and outcome.get("exit_code") == 0 else str(gaps)[-2000:])
        assert outcome.get("exit_code") == 0 and chunks, (outcome, evidence, gaps)


@pytest.fixture
def nest_config(tmp_path):
    from daodan.core.dynamic import javascript

    project, _, record = _read(tmp_path, NEST_CONFIG, (premap.npm, premap.npm_tests))
    planned = javascript.plan(record, [], lambda rel: None)
    run, = planned["runs"]
    assert (run["runner"], run["declared_in"]) == ("vitest", "package.json#scripts.test:integration")
    return project, planned


def _nest_config_calls(sites):
    """The `configService.get` on source line 27 and its declaration on source line 178."""
    calls = [site for site in sites if site["file"] == "tests/e2e/cache.spec.ts" and site["name"] == "get"]
    exact = [site for site in calls if (site["line"], site["column"]) == (26, 27)
             and any((callee.get("kind"), callee.get("file"), callee.get("line"), callee.get("column"),
                      callee.get("name")) == ("project", "lib/config.service.ts", 177, 2, "get")
                     for callee in site["callees"])]
    return calls, exact


def test_real_vitest_records_nest_config_call(tmp_path, nest_config):
    from daodan.core.dynamic import javascript

    project, planned = nest_config
    observed = javascript.observe(project, planned, tmp_path / "tests")
    done, = observed.get("runs") or [{}]
    sites = observed.get("sites") or ()
    _, edges = _nest_config_calls(sites)
    ran = done.get("state") == "ran" and done.get("exit_code") == 0
    evidence = {"sites": len(sites), "source_files_with_sites": len({site["file"] for site in sites}),
                "expected_call": edges}
    report("vitest", *NEST_CONFIG, "tests", ["npm", "run", "test:integration"], returncode=done.get("exit_code"),
           evidence=json.dumps(evidence), verified=ran and bool(edges),
           gap="" if ran and edges else str(observed.get("gaps"))[-2000:])
    assert ran and edges, (evidence, observed.get("gaps"))


def test_real_vitest_source_maps_place_nest_config_call(tmp_path, monkeypatch, nest_config):
    project, planned = nest_config
    run, = planned["runs"]
    caller, target = "tests/e2e/cache.spec.ts", "lib/config.service.ts"
    argv = ["env", "VITEST_FS_MODULE_CACHE=false", "npm", "run", "test:integration", "--", caller]
    planned["runs"] = [{**run, "argv": argv, "script": True}]

    exact = {}
    for phase, argv, outcome, scripts, sites, gaps in _source_map_runs(tmp_path, monkeypatch, project, planned):
        traced = [entry for entry in scripts if entry["file"] in (caller, target)]
        calls, edges = _nest_config_calls(sites)
        exact[phase] = bool(edges)
        evidence = {"scripts": dict(Counter(entry["map"] for entry in scripts)), "target_scripts": traced,
                    "sites": len(sites), "source_files_with_sites": len({site["file"] for site in sites}),
                    "expected_call": edges, "calls_in_spec": calls}
        ran = outcome.get("exit_code") == 0 and {entry["file"] for entry in traced} == {caller, target}
        report("vitest", *NEST_CONFIG, f"source-maps-{phase}", argv, returncode=outcome.get("exit_code"),
               evidence=json.dumps(evidence), verified=ran, gap="" if ran else str(gaps)[-2000:])
        assert ran, (outcome, evidence, gaps)

    assert exact == {"default": False, "inspector": True}, exact


def _python_command(tmp_path: Path, case: tuple, manager: str, phase: str, argv: list[str], env=None):
    project = tmp_path / "project"
    checkout(project, *case)
    plan = container_runner._python(project)
    assert plan["needs"] == preparation.RESTORES[manager]["needs"] and plan["lines"], plan
    setup = preparation.setup(plan["needs"])
    prep = " && ".join(f"( {line} )" for line in plan["lines"])
    if manager == "pip":
        prep += f' && "{preparation.python.venv(".")}/bin/python" -c "import peppercorn; print(\'Imported peppercorn\')"'
    else:
        prep += ' && poetry --version && poetry run python -c "import poetry.core; print(\'Imported poetry.core\')"'
    commands = [{"tool": manager, "phase": "prepare", "argv": ["sh", "-c", prep]},
                {"tool": manager, "phase": "execute", "argv": argv, **({"env": env} if env else {})}]
    run = container.run_commands(
        project, commands, image=container_runner.IMAGE, out_dir=tmp_path / "out", env=preparation.ENV,
        registries=container.REGISTRIES + (*setup["hosts"], *plan["hosts"]), memory=4 * 2**30, timeout=600,
        tools={"lines": setup["lines"], "caps": setup["caps"]},
        inputs=lambda: {f"{preparation.IN}/{name}": preparation.fetched(url, sha, name)
                        for url, sha, name in setup["files"]},
    )
    initial, measured = run["results"]
    output = (measured["stderr"] + "\n" + measured["stdout"]).strip()[-1000:]
    restore_gaps = preparation.restore_gaps(initial["stderr"])
    # This operation targets the root. Poetry's deliberately broken nested fixtures remain in the report.
    root_gaps = [gap for gap in restore_gaps if gap["path"] == "."]
    gaps = [f"{gap['path']}: {gap['detail']}" for gap in restore_gaps]
    expected = ("Ran " in measured["stderr"] and "Ran 0 tests" not in measured["stderr"]
                if phase == "test" else ".whl" in measured["stdout"] + measured["stderr"])
    if cause := run.get("cause"):
        gaps.append(cause)
    if not expected:
        gaps.append("no executed tests or wheel reported")
    evidence = "\n".join(text for text in (initial["stdout"].strip(), output) if text)
    report(manager, *case, phase, argv, returncode=measured["returncode"], evidence=evidence,
           verified=expected and initial["returncode"] == 0 and run["state"] == "done" and not root_gaps,
           gap="\n".join(gaps))
    assert initial["returncode"] == measured["returncode"] == 0, (initial["stderr"], output)
    assert not root_gaps, root_gaps
    return measured


def test_real_pip_restores_pyproject_dependencies_and_runs_unittest(tmp_path):
    python = f"{preparation.python.venv('.')}/bin/python"
    result = _python_command(tmp_path, PYPA_SAMPLE, "pip", "test", [python, "-m", "unittest", "discover", "-s", "tests"],
                             env={"PYTHONPATH": "/work/src"})
    assert "Ran " in result["stderr"] and "Ran 0 tests" not in result["stderr"], result


def test_real_poetry_lock_and_build(tmp_path):
    result = _python_command(tmp_path, POETRY, "poetry", "build", ["poetry", "build", "--format", "wheel"])
    assert ".whl" in result["stdout"] + result["stderr"], result


def test_real_poetry_show_gives_the_package_graph_of_the_lock(tmp_path):
    """Poetry's own `show --format json` of python-poetry/poetry's lock: the project's node, every locked package,
    the edges Poetry's `required_by` gives; no environment created, nothing written in the project."""
    _, _, record = _read(tmp_path, POETRY, (premap.poetry,))
    graph = next((one for one in record.get("package_graphs") or () if one["path"] == "poetry.lock"), None)
    edges = sum(len(node["dependencies"]) for node in graph["nodes"]) if graph else 0
    root = graph["nodes"][0] if graph else {}
    found = bool(graph and root.get("manifest") == "pyproject.toml" and root["dependencies"] and edges > len(
        root["dependencies"]))
    names = {node["name"] for node in (graph or {}).get("nodes", ())}
    report("poetry", *POETRY, "model", [*premap.poetry.SHOW, "--why"], returncode=0 if found else None,
           evidence=f"{len(graph['nodes']) - 1} locked packages, {len(root['dependencies'])} the project requires, "
                    f"{edges} edges; poetry-core: {'poetry-core' in names}" if found else "",
           gap="" if found else str(record.get("gaps"))[-2000:])
    assert found and "poetry-core" in names, record.get("gaps")


def test_real_uv_resolves_each_requirements_file_pip_is_given(tmp_path):
    """pallets/flask 3.0.3: its requirements files live in `requirements/`, compiled by pip-compile; `dev.txt` includes
    `docs.txt`, `tests.txt` and `typing.txt`, so pip is given `build.txt` and `dev.txt`; uv resolves each, in the
    container, and its `via` lines are the graph's edges."""
    _, _, record = _read(tmp_path, FLASK, (premap.requirements, premap.uv_pip))
    graphs = {one["path"]: one for one in record.get("package_graphs") or ()}
    tests = graphs.get("requirements/dev.txt")
    names = {node["name"] for node in (tests or {}).get("nodes", ())}
    edges = sum(len(node["dependencies"]) for node in tests["nodes"]) if tests else 0
    found = bool(set(graphs) == {"requirements/build.txt", "requirements/dev.txt", "examples/celery/requirements.txt"}
                 and tests and "pytest" in names and edges >= len(tests["nodes"]) - 1)
    report("pip", *FLASK, "model", [*premap.uv_pip.COMPILE, "requirements/dev.txt"], returncode=0 if found else None,
           evidence=f"{len(graphs)} requirements files resolved ({', '.join(sorted(graphs))}); dev.txt: "
                    f"{len(names) - 1} packages, {edges} edges" if found else "",
           gap="" if found else f"graphs {sorted(graphs)}; gaps {record.get('gaps')}"[-2000:])
    assert found, (sorted(graphs), record.get("gaps"))


def test_real_tox_model_and_observed_tests(tmp_path):
    """python-semver: native `tox list` + `tox config` discovers environments and Step 7 runs `tox run -e py313`
    under `python_record.py` offline after `--notest`, capturing real Python call sites."""
    project, run, record = _read(tmp_path, SEMVER, (premap.tox,))
    files = {item["path"]: {n["name"]: n for n in item["nodes"]} for item in record.get("command_files") or ()}
    tox_nodes = files.get("tox.ini") or {}
    tox_tests = [t for t in record.get("tests") or () if t.get("runner") == "tox"]
    modeled = bool("py313" in tox_nodes and "mypy" in tox_nodes and tox_tests
                   and tox_tests[0]["argv"] == ["tox", "run", "-e", "py313"])
    report("tox", *SEMVER, "model", ["tox", "config", "-e", "ALL"], returncode=0 if modeled else None,
           verified=modeled,
           evidence=f"{len(tox_nodes)} envs ({', '.join(sorted(tox_nodes)[:8])}); test={tox_tests[0]['argv']}" if modeled else "",
           gap="" if modeled else str(record.get("gaps"))[-1500:])
    assert modeled, (tox_nodes.keys(), tox_tests, record.get("gaps"))

    planned = dynamic_python.plan({**record, "units": [{"root": ".", "kind": "python-project", "name": "semver"}]},
                                  preparation.perimeter_files(project),
                                  lambda rel: (project / rel).read_text(encoding="utf-8", errors="replace")
                                  if (project / rel).is_file() else "")
    observed = dynamic_python.observe(project, planned, tmp_path / "tox-observe")
    ran = bool(observed.get("state") == "ran" and observed.get("runs")
               and observed["runs"][0]["state"] == "ran" and observed["runs"][0]["exit_code"] == 0
               and len(observed.get("sites") or ()) >= 100)
    report("tox", *SEMVER, "observe", tox_tests[0]["argv"],
           returncode=observed["runs"][0]["exit_code"] if observed.get("runs") else None,
           verified=ran,
           evidence=f"state={observed.get('state')}, sites={len(observed.get('sites') or ())}" if ran else "",
           gap="" if ran else str(observed.get("gaps") or observed)[-1500:])
    assert ran, (observed, (tmp_path / "tox-observe" / "prepare.log").read_text(errors="replace")[-1500:]
                 if (tmp_path / "tox-observe" / "prepare.log").is_file() else "")


def test_real_tsc_uses_local_binary_and_emits_command_nodes(tmp_path):
    """PallabDev/Monorepo-Setup (TypeScript 7.x): `TOOLS['tsc']` wrapper prefers the project's restored
    `node_modules/.bin/tsc` over Daodan's 6.0.3 fallback, and `premap.tsc` emits `command_files` with declaration
    lines for each resolved tsconfig."""
    project, run, record = _read(tmp_path, MINURL, (premap.tsc,))
    files = {cf["path"]: cf["nodes"] for cf in record.get("command_files") or ()}
    api_nodes = files.get("apps/api/tsconfig.json") or []
    version_res, = run([{"tool": "tsc", "argv": ["tsc", "--version"], "cwd": "apps/api", "phase": "execute"}])
    version_text = version_res["stdout"].strip()
    uses_local = version_res["returncode"] == 0 and version_text.startswith("Version ") and premap.tsc.VERSION not in version_text
    ok = bool(api_nodes and api_nodes[0].get("line") and uses_local)
    report("typescript", *MINURL, "local-tsc", ["tsc", "--version"], cwd="apps/api",
           returncode=version_res["returncode"], verified=ok,
           evidence=f"{version_text}; nodes={[n['name'] for n in api_nodes]}; files={sorted(files)}",
           gap="" if ok else f"expected local tsc != {premap.tsc.VERSION} and command_files; got {version_text!r}")
    assert ok, (version_res, files, record.get("gaps"))


def test_real_bun_stack_routing_and_pinned_app_start(tmp_path):
    """explore-fixtures/bun-dev: `bunsh` stack routing activates npm readers, `.bun-version` pins Bun 1.4.4 via
    Mercury, and Step 7 (`app.observe`) restores `bun.lock` and starts the Bun server to `ready`."""
    import shutil

    routed = {source.NAME for source in premap._chosen(None, ["bunsh"])}
    assert {"npm", "npm-files", "npm-tests", "npm-start"} <= routed
    fixture = Path(__file__).resolve().parent / "fixtures/benchmarks/project-model/explore-fixtures/bun-dev"
    project = shutil.copytree(fixture, tmp_path / "bun-dev")
    manifest = tmp_path / "snapshot" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    run = container_runner.runner(manifest)
    record = premap.write(manifest, sources=(premap.npm_start, premap.mercury_manifests), runner=run)
    bun_starts = [s for s in record.get("starts") or () if s.get("runner") == "bun"]
    bun_tc = [t for t in record.get("toolchains") or () if t.get("tool") == "bun"]
    assert bun_starts and bun_tc, (record.get("starts"), record.get("toolchains"), record.get("gaps"))
    planned = app.plan({**record, "starts": [{**bun_starts[0], "surface": "web"}]}, project=project)
    assert planned["apps"] and not planned["gaps"], planned
    scope = egress.name(project)
    with egress.analysis(scope):
        for host in (*preparation.MISE_HOSTS["bun"], *preparation.MISE_OWN):
            egress.respond(host, scope, "once")
        observed = app.observe(project, planned, tmp_path / "bun-observe")
    ready = any(one.get("state") == "ready" for one in observed.get("apps") or ())
    report("bun", "daodan/explore-fixtures", "bun-dev", "start", bun_starts[0]["argv"],
           returncode=0 if ready else None, verified=ready,
           evidence=f"toolchain={bun_tc[0]['version']}, apps={observed.get('apps')}" if ready else "",
           gap="" if ready else str(observed.get("gaps") or observed)[-1500:])
    assert ready, observed

