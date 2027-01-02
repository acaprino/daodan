"""What Daodan takes from a project's CI: the services and steps of each job, the suite each step belongs to, the
command each observer runs, and the system packages the jobs install. A test marked `xfail` asserts the correct
behaviour of a defect still open (its reason says which); once the defect is fixed it passes, the strict marker fails
the run, and the marker goes. A test whose name says `documents` pins today's behaviour where the correct one waits for
an owner's decision, named beside it.

The `real_kiri` tests run the project's code only in Daodan's Kiri:

    gh workflow run windows-containers.yml --ref develop -f 'tests=tests/test_findings_ci.py -k real_kiri'

Each analysis there runs within `egress.analysis(..., allow_all_hosts=True)`, which answers «once» to each public host
for that analysis alone; the decisions are printed (`network_decisions`), and no host joins a preapproved list."""
from __future__ import annotations

import contextlib
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from daodan.core import container, container_runner, dynamic, egress, preparation, premap, snapshot
from daodan.core.dynamic import app, jvm
from daodan.core.premap import cmake, mercury_ci, mercury_ci_files, mercury_manifests
from daodan.core.snapshot_store import open_snapshot

NEEDS_KIRI = pytest.mark.skipif(os.environ.get("DAODAN_MODULE_RUNTIME_SMOKE") != "1",
                                reason="set DAODAN_MODULE_RUNTIME_SMOKE=1 to run a real container")
PYTEST = {"runner": "pytest", "root": ".", "declared_in": "pyproject.toml"}


def workflows(*documents: tuple[str, dict], tests=()) -> tuple[dict, list[dict]]:
    """The facts and gaps of the CI reader for documents as `workflow_linux.mjs` annotates them."""
    stdout = "".join(f"{rel}\n{json.dumps(doc)}\n" for rel, doc in documents)
    return mercury_ci._workflows({"returncode": 0, "stdout": stdout, "stderr": ""}, lambda _: None, list(tests))


def tail(path: Path, size: int = 2500) -> str:
    return path.read_text(encoding="utf-8", errors="replace")[-size:] if path.is_file() else ""


# ------------------------------------------------------------------------------------------------ services

def test_the_services_of_a_container_job_and_of_an_unresolved_if_are_kept_or_told():
    """Two jobs as `workflow_linux.mjs` annotates them (`daodanUbuntu: null`): `a` runs in `container: node:22` with
    redis, `b` has `if: github.event_name == 'push'` and postgres. Correct: each service is in `services` (redis with
    host `redis`, since the job runs in a container), or a gap names it."""
    doc = {"on": "push", "jobs": {
        "a": {"runs-on": "ubuntu-latest", "container": "node:22", "daodanUbuntu": None,
              "services": {"redis": "redis:7"}, "steps": [{"daodanUbuntu": None, "run": "pytest"}]},
        "b": {"runs-on": "ubuntu-latest", "if": "github.event_name == 'push'", "daodanUbuntu": None,
              "services": {"postgres": {"image": "postgres:16"}}, "steps": [{"daodanUbuntu": None, "run": "pytest"}]}}}
    facts, gaps = workflows((".github/workflows/ci.yml", doc), tests=[PYTEST])
    services = {s["name"]: s for s in facts.get("services", ())}
    seen = {"services": facts.get("services"), "ci_steps": facts.get("ci_steps"), "gaps": gaps}
    for name in ("redis", "postgres"):
        assert name in services or [g for g in gaps if name in json.dumps(g)], seen
    if "redis" in services:
        assert services["redis"]["host"] == "redis", seen


def test_the_services_of_a_gitlab_job_with_rules_are_kept_or_told():
    """A GitLab job with `rules: [{if: ...}]` and `services: [postgres:16]`. Correct: postgres in `services`, or a gap
    names it."""
    doc = {"test": {"rules": [{"if": "$CI_PIPELINE_SOURCE == \"push\""}], "services": ["postgres:16"],
                    "script": ["pytest"]}}
    facts, gaps = workflows((".gitlab-ci.yml", doc), tests=[PYTEST])
    told = [g for g in gaps if "postgres" in json.dumps(g)]
    assert facts.get("services") or told, {"services": facts.get("services"), "ci_steps": facts.get("ci_steps"),
                                           "gaps": gaps}


# --------------------------------------------------------------------------------- step -> suite binding

TWO_SUITES = [{"runner": "pytest", "root": "api", "declared_in": "api/pyproject.toml"},
              {"runner": "pytest", "root": "worker", "declared_in": "worker/pyproject.toml"}]


def bound(facts: dict) -> dict:
    return {f["tests"]: f["declared_in"] for f in facts.get("ci_steps", ()) if f.get("test")}


def test_a_gitlab_cd_binds_each_suite_to_its_own_job():
    """`api-test` runs `cd api`, `pip install -r requirements.txt`, `pytest`; `worker-test` the same in `worker`.
    Correct: the worker suite's test step is in `worker-test`."""
    doc = {job: {"script": [f"cd {folder}", "pip install -r requirements.txt", "pytest"]}
           for job, folder in (("api-test", "api"), ("worker-test", "worker"))}
    facts, _ = workflows((".gitlab-ci.yml", doc), tests=TWO_SUITES)
    assert bound(facts).get("worker/pyproject.toml", "").startswith(".gitlab-ci.yml#worker-test"), {
        "bound": bound(facts), "prepares": facts.get("prepares")}


def test_a_github_cd_binds_each_suite_to_its_own_job():
    """Job `api` runs `cd api && pytest`, job `worker` `cd worker && pytest`. Correct: the worker suite is bound to
    `jobs.worker`."""
    doc = {"on": "push", "jobs": {job: {"runs-on": "ubuntu-latest", "daodanUbuntu": True,
                                        "steps": [{"daodanUbuntu": True, "run": f"cd {job} && pytest"}]}
                                  for job in ("api", "worker")}}
    facts, _ = workflows((".github/workflows/ci.yml", doc), tests=TWO_SUITES)
    assert bound(facts).get("worker/pyproject.toml", "").startswith(".github/workflows/ci.yml#jobs.worker."), bound(facts)


# ---------------------------------------------------------------------------- the JVM observer's command

JUNIT = "import org.junit.jupiter.api.Test;\nclass AppTest { @Test void t() {} }\n"


def jvm_run(documents, unit_kind: str, wrapper: str | None) -> tuple[dict, dict]:
    facts, _ = workflows(*documents)
    record = {"units": [{"kind": unit_kind, "root": ".", "name": "app"}], "tests": facts.get("tests", [])}
    listed = ["src/test/java/AppTest.java", "build.gradle" if unit_kind == "gradle-project" else "pom.xml"]
    listed += [wrapper] if wrapper else []
    plan = jvm.plan(record, listed, lambda rel: JUNIT if rel.endswith(".java") else "")
    return facts, plan


def job(run: str) -> dict:
    return {"on": "push", "jobs": {"build": {"runs-on": "ubuntu-latest", "daodanUbuntu": True,
                                             "steps": [{"daodanUbuntu": True, "run": run}]}}}


def test_an_android_assemble_is_not_the_gradle_test_command():
    """`android.yml` runs `./gradlew assembleDebug`, `ci.yml` runs `./gradlew test` (the reader lists them in glob order).
    Correct: the JVM observer's run for `.` does not run `assembleDebug`."""
    facts, plan = jvm_run(((".github/workflows/android.yml", job("./gradlew assembleDebug")),
                           (".github/workflows/ci.yml", job("./gradlew test"))), "gradle-project", "gradlew")
    [run] = plan["runs"]
    assert "assembleDebug" not in run["argv"], {"run": run, "ci_tests": [(t["argv"], t["declared_in"])
                                                                        for t in facts.get("tests", [])]}


def test_a_maven_package_that_skips_the_tests_is_not_the_test_command():
    """The only CI step is `mvn -B package -DskipTests`. Correct: the observer does not run a command that skips the
    tests (the convention `mvn test`, or the CI command kept as an alternative)."""
    _, plan = jvm_run(((".github/workflows/ci.yml", job("mvn -B package -DskipTests")),), "maven-module", None)
    [run] = plan["runs"]
    assert "-DskipTests" not in jvm.executed(run), {"run": run, "executed": jvm.executed(run)}


# ------------------------------------------------------------------- system packages of the jobs, in Kiri

FILES = {
    # the job adds Chrome's APT repository in one step, installs google-chrome-stable in the next, then runs pytest
    ".github/workflows/api.yml": """name: api
on: push
jobs:
  api:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Add the Google Chrome repository
        run: |
          curl -fsSL https://dl.google.com/linux/linux_signing_key.pub | sudo gpg --dearmor -o /usr/share/keyrings/google-chrome.gpg
          echo "deb [arch=amd64 signed-by=/usr/share/keyrings/google-chrome.gpg] https://dl.google.com/linux/chrome/deb/ stable main" | sudo tee /etc/apt/sources.list.d/google-chrome.list
      - name: Install Chrome
        run: sudo apt-get update && sudo apt-get install -y google-chrome-stable
      - name: Test
        working-directory: api
        run: pytest
""",
    "api/pyproject.toml": ('[project]\nname = "api"\nversion = "0.1.0"\ndependencies = []\n\n'
                           '[project.optional-dependencies]\ntest = ["pytest"]\n\n[tool.pytest.ini_options]\n'),
    "api/test_api.py": "def test_ok():\n    assert True\n",
    "api/index.html": "<!doctype html><title>api</title>\n",
    # a module with no CI: it starts whatever the APT of `api` does
    "web/index.html": "<!doctype html><title>web</title>\n",
    # a job on ubuntu-20.04 with a package that Ubuntu 24.04 (the image's release) does not have
    ".github/workflows/legacy.yml": """name: legacy
on: push
jobs:
  legacy:
    runs-on: ubuntu-20.04
    steps:
      - uses: actions/checkout@v4
      - run: sudo apt-get update && sudo apt-get install -y python3.8-dev
      - working-directory: legacy
        run: pytest
""",
    "legacy/pyproject.toml": ('[project]\nname = "legacy"\nversion = "0.1.0"\ndependencies = []\n\n'
                              '[project.optional-dependencies]\ntest = ["pytest"]\n\n[tool.pytest.ini_options]\n'),
    "legacy/test_legacy.py": "def test_ok():\n    assert True\n",
    # CMake with pkg_check_modules(gtk+-3.0); the CI installs libgtk-3-dev before the build and ctest
    ".github/workflows/gtk.yml": """name: gtk
on: push
jobs:
  gtk:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: sudo apt-get update && sudo apt-get install -y libgtk-3-dev
      - working-directory: gtk
        run: cmake -S . -B build && cmake --build build && ctest --test-dir build
""",
    "gtk/CMakeLists.txt": ("cmake_minimum_required(VERSION 3.16)\nproject(gtkdemo C)\nenable_testing()\n"
                           "find_package(PkgConfig REQUIRED)\npkg_check_modules(GTK3 REQUIRED gtk+-3.0)\n"
                           "add_executable(gtkdemo main.c)\ntarget_include_directories(gtkdemo PRIVATE ${GTK3_INCLUDE_DIRS})\n"
                           "target_link_libraries(gtkdemo PRIVATE ${GTK3_LIBRARIES})\nadd_test(NAME runs COMMAND gtkdemo --version)\n"),
    "gtk/main.c": "#include <gtk/gtk.h>\nint main(int argc, char **argv) { gtk_init(&argc, &argv); return 0; }\n",
}


def write(root: Path, contents: dict) -> Path:
    for rel, text in contents.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8", newline="\n")
    return root


@pytest.fixture(scope="module")
def pre(tmp_path_factory):
    """The real pre-map of the project above: Mercury with `workflow_linux.mjs` and CMake's configure, in Kiri."""
    base = tmp_path_factory.mktemp("ci-packages")
    project, manifest = write(base / "proj", FILES), base / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with egress.analysis(str(project), allow_all_hosts=True):
        try:
            record = premap.write(manifest, sources=(premap.module_graph, premap.requirements, premap.python_tests,
                                                      mercury_ci, cmake), runner=container_runner.runner(manifest))
        finally:
            print("network_decisions", egress.answered(str(project)), flush=True)
    return {"base": base, "project": project, "record": record}


def steps_of(record: dict, workflow: str) -> list[dict]:
    return [s for s in record.get("ci_steps") or () if workflow in s.get("declared_in", "")]


@NEEDS_KIRI
def test_real_kiri_an_install_after_a_repository_step_keeps_its_place_in_the_job(pre):
    """Job `api`: one step adds Chrome's repository (`curl | gpg`, `echo deb | tee`), the next installs
    `google-chrome-stable`. Correct: the install keeps its place after the repository step, or it is a gap with the
    cause; it is not `packages` to install ahead of a `run` step that adds the repository."""
    steps = steps_of(pre["record"], "api.yml")
    lifted = [s for s in steps if "google-chrome-stable" in (s.get("packages") or ()) and not s.get("cause")]
    after = [s for s in steps if s.get("run") and "dl.google.com" in s["run"]]
    assert not (lifted and after), {"lifted": lifted, "repository_step_run_after_restore": after}


@NEEDS_KIRI
def test_real_kiri_a_job_on_another_ubuntu_release_installs_on_the_image_beside_its_release(pre):
    """Job `legacy`: `runs-on: ubuntu-20.04`, `apt-get install -y python3.8-dev`. Correct: the step runs on the image
    with its name as `packages`, which dpkg checks there, and its name says the job's release."""
    steps = steps_of(pre["record"], "legacy.yml")
    assert [s for s in steps if "python3.8-dev" in (s.get("packages") or ()) and not s.get("cause")
            and "ubuntu-20.04" in s.get("name", "")], steps


@NEEDS_KIRI
def test_real_kiri_a_job_of_another_ubuntu_release_ends_with_a_cause_naming_its_release(pre, tmp_path):
    """The `legacy` suite's CI steps as step 7 takes them (`dynamic.ci_steps`), run as it runs them (`container.beside`
    and `run_in_container`). Correct: the step fails on the name Ubuntu 24.04 lacks, and its gap names the job's
    release (20.04). An exit 0 is no proof: APT exits 0 there without installing the package (see the test below)."""
    legacy = [test for test in pre["record"].get("tests") or () if test.get("root") == "legacy"]
    if not legacy:
        pytest.fail(f"setup: the pre-map found no suite in legacy/: {pre['record'].get('tests')}")
    given = dynamic.ci_steps(pre["record"], legacy)
    stepped, result, log = [], {}, ""
    if given["steps"]:
        with egress.analysis(str(pre["project"]), allow_all_hosts=True):
            try:
                with container.beside([], {}, given["steps"]) as said:
                    result = container.run_in_container(pre["project"], ["true"], image=preparation.IMAGE,
                                                        out_dir=tmp_path / "legacy", prepare=["true"],
                                                        env=preparation.ENV)
            finally:
                print("network_decisions", egress.answered(str(pre["project"])), flush=True)
        stepped, log = said.ci_steps, tail(tmp_path / "legacy" / "prepare.log")
    told = [*(g for g in pre["record"].get("gaps") or () if "legacy.yml" in json.dumps(g)), *given["gaps"],
            *dynamic._step_gaps(stepped), {"cause": result.get("cause")}]
    failed = [g for g in told if g.get("kind") == "ci_step_failed" and "python3.8-dev" in g.get("detail", "")]
    assert failed and "20.04" in failed[0]["detail"], {
        "steps": given["steps"], "told": told, "stepped": stepped,
        "result": {k: result.get(k) for k in ("state", "exit_code", "cause")}, "prepare_log": log}


@pytest.fixture(scope="module")
def two_modules(pre):
    """Step 7 on `api` (whose job installs Chrome after adding its repository) and `web` (no CI), in one run."""
    record = {**pre["record"], "starts": [
        {"root": "api", "mode": "start", "runner": "python3", "argv": ["python3", "-m", "http.server", "8000",
         "--bind", "127.0.0.1"], "declared_in": "api/pyproject.toml", "port": 8000, "needs_build": False},
        {"root": "web", "mode": "start", "runner": "python3", "argv": ["python3", "-m", "http.server", "8001",
         "--bind", "127.0.0.1"], "declared_in": "web/index.html", "port": 8001, "needs_build": False},
    ]}
    planned = app.plan(record, verify=True, project=pre["project"])
    out = pre["base"] / "two-modules"
    with egress.analysis(str(pre["project"]), allow_all_hosts=True):
        try:
            seen = app.observe(pre["project"], planned, out)
        finally:
            print("network_decisions", egress.answered(str(pre["project"])), flush=True)
    return seen


@NEEDS_KIRI
def test_real_kiri_one_module_s_ci_package_does_not_stop_another_module(two_modules):
    """The API's package setup must leave the independent web server running and responsive."""
    assert two_modules["state"] == "ran", two_modules.get("cause")
    [web] = [one for one in two_modules["apps"] if one["root"] == "web"]
    assert web["state"] == "ready", (web, two_modules["gaps"])
    assert web["probe"] == {"path": "/", "status": 200}


@NEEDS_KIRI
def test_real_kiri_ci_system_packages_reach_the_cmake_configure_of_the_pre_map(pre):
    """gtk/CMakeLists.txt with `pkg_check_modules(GTK3 REQUIRED gtk+-3.0)`; the CI installs `libgtk-3-dev` before the
    build and ctest. Correct: the pre-map's configure runs with that package and gives the `cmake-target` units, or a
    gap says the declared requirements were not applied (and the configure does not fail silently) (F2, R3-8)."""
    record = pre["record"]
    targets = [u for u in record.get("units") or () if u.get("kind") == "cmake-target" and u.get("root") == "gtk"]
    failed = [g for g in record.get("gaps") or () if g.get("kind") == "model_failed" and "gtk" in str(g.get("path"))]
    told = [g for g in record.get("gaps") or () if "libgtk-3-dev" in json.dumps(g)]
    silent = [g for g in failed if g not in told]
    declared = [s for s in record.get("ci_steps") or () if "libgtk-3-dev" in (s.get("packages") or ())]
    assert targets or (told and not silent), {"model_failed": failed, "declared": declared, "told": told}


def test_a_model_that_failed_where_the_ci_installs_system_packages_names_them():
    """A model source's failure inside the root of a suite whose job installs APT packages keeps its kind and names
    them; a reader's failure, and one outside that root, stay as they are (R3-8)."""
    record = {"packages": [{"ecosystem": "apt", "name": "libgtk-3-dev", "root": "gtk", "declared_in": f"{CI}#jobs.g"},
                           {"ecosystem": "apt", "name": "lcov", "root": "web", "declared_in": f"{CI}#jobs.w"},
                           {"ecosystem": "npm", "name": "left-pad", "root": "gtk", "declared_in": "gtk/package.json"}]}
    gaps = [{"kind": "model_failed", "path": "gtk", "source": "cmake@4.4.5", "detail": "configure failed."},
            {"kind": "model_failed", "path": "api", "source": "cmake@4.4.5", "detail": "configure failed."},
            {"kind": "model_failed", "path": "gtk", "source": "mercury-ci@1", "detail": "extract failed."}]
    found = premap._prerequisites(record, gaps, {"cmake@4.4.5"})
    assert found[0]["kind"] == "model_failed" and found[0]["packages"] == ["libgtk-3-dev"], found
    assert found[0]["cause"] == "system prerequisites not applied" and "libgtk-3-dev" in found[0]["detail"], found
    assert found[1:] == gaps[1:], found


def test_an_offered_installation_and_a_source_s_own_cause_stay_as_they_are():
    """An APT install only offered (`optional`, the folder's choice) is no job's for the folder, nor are the libraries
    the crates of a program declare, and a cause the source gave stays: the packages are added beside it."""
    record = {"packages": [{"ecosystem": "apt", "name": "lcov", "root": ".", "declared_in": f"{CI}#jobs.w",
                            "optional": True},
                           {"ecosystem": "apt", "name": "libgtk-4-dev", "root": ".", "declared_in": "Cargo.toml",
                            "sources": [premap.label(premap.cargo)]},
                           {"ecosystem": "apt", "name": "libgtk-3-dev", "root": "gtk", "declared_in": f"{CI}#jobs.g"}]}
    gaps = [{"kind": "model_failed", "path": "gtk", "source": "cmake@4.4.5", "detail": "configure failed.",
             "cause": "out of memory"}]
    found = premap._prerequisites(record, gaps, {"cmake@4.4.5"})
    assert (found[0]["cause"], found[0]["packages"]) == ("out of memory", ["libgtk-3-dev"]), found


@NEEDS_KIRI
def test_real_kiri_the_package_the_ci_declares_is_what_the_cmake_configure_lacks(pre, tmp_path):
    """Control of the test above: the same CI step of gtk given to a container run as step 7 gives it, then
    `pkg-config --modversion gtk+-3.0`, ends with 0. So the declared package is what the pre-map's configure lacks."""
    steps = [s for s in pre["record"].get("ci_steps") or () if "libgtk-3-dev" in (s.get("packages") or ())]
    step = dynamic._runnable_step(steps[0]) if steps else {"declared_in": "control", "packages": ["libgtk-3-dev"]}
    probe = ["sh", "-ec", "pkg-config --modversion gtk+-3.0"]
    with egress.analysis(str(pre["project"]), allow_all_hosts=True):
        try:
            with container.beside([], {}, [step]):
                result = container.run_in_container(pre["project"], probe, image=preparation.IMAGE,
                                                    out_dir=tmp_path / "gtk", prepare=probe, env=preparation.ENV)
        finally:
            print("network_decisions", egress.answered(str(pre["project"])), flush=True)
    assert result.get("exit_code") == 0, {"result": {k: result.get(k) for k in ("state", "exit_code", "cause")},
                                          "prepare_log": tail(tmp_path / "gtk" / "prepare.log")}


@NEEDS_KIRI
def test_real_kiri_a_ci_package_absent_from_the_image_s_release_is_not_reported_installed(tmp_path):
    """The CI step `apt-get install -y python3.8-dev` given to a run as step 7 gives it; after Daodan's APT the
    preparation asks dpkg whether the package is there. Correct: APT fails (a cause naming the package), or the package
    is installed (`dpkg-query -W python3.8-dev` ends with 0)."""
    project = write(tmp_path / "proj", {"x.txt": "x\n"})
    step = {"declared_in": ".github/workflows/legacy.yml#jobs.legacy.steps.1", "packages": ["python3.8-dev"],
            "run": ":", "cwd": "."}
    probe = ["sh", "-c", "apt-get install -s --no-install-recommends --no-remove python3.8-dev 2>&1 | head -20; "
             "echo SIM=$?; dpkg-query -W python3.8-dev 2>&1; echo DPKG=$?; apt-get --version | head -1"]
    with egress.analysis(str(project), allow_all_hosts=True):
        try:
            with container.beside([], {}, [step]) as said:
                result = container.run_in_container(project, ["true"], image=preparation.IMAGE,
                                                    out_dir=tmp_path / "apt", prepare=probe, env=preparation.ENV)
        finally:
            print("network_decisions", egress.answered(str(project)), flush=True)
    log = tail(tmp_path / "apt" / "prepare.log", 3000)
    installed = "DPKG=0" in log
    assert result.get("exit_code") == 0, (result.get("cause"), log)
    [status] = said.ci_steps
    assert status["outcome"] == "exited" and (status["exit_code"] == 0) == installed, (status, log)
    if not installed:
        assert "python3.8-dev" in status["cause"]
        assert "python3.8-dev" in json.dumps(dynamic._step_gaps(said.ci_steps))


# ------------------------------------------------------------------------ what the CI reader keeps of a job

CI = ".github/workflows/ci.yml"


def ubuntu(*steps, **more) -> dict:
    """A job on a resolved Ubuntu runner, its steps (a `run` text, or a step) resolved too."""
    return {"runs-on": "ubuntu-latest", "daodanUbuntu": True, **more,
            "steps": [{"daodanUbuntu": True, **(step if isinstance(step, dict) else {"run": step})} for step in steps]}


def planned(facts: dict, tests=(PYTEST,)) -> dict:
    """The default steps and the gaps of the plan of `tests`, from the reader's `facts`."""
    return dynamic.ci_steps({"tests": list(tests), **facts}, list(tests))


def test_an_unresolved_job_keeps_its_tests_and_builds_or_is_told():
    """Job `unit` runs `go test ./...` and `docker/build-push-action` in `container: node:22`, annotated `null`; the
    same job resolved declares both. Correct: the test command and the build are kept, or a gap names the job."""
    job = {"runs-on": "ubuntu-latest", "container": "node:22", "daodanUbuntu": None,
           "steps": [{"daodanUbuntu": None, "run": "go test ./..."},
                     {"daodanUbuntu": None, "uses": "docker/build-push-action@v6",
                      "with": {"file": "Dockerfile", "target": "prod"}}]}
    resolved = {**job, "daodanUbuntu": True, "steps": [{**step, "daodanUbuntu": True} for step in job["steps"]]}
    kept, _ = workflows((CI, {"on": "push", "jobs": {"unit": resolved}}))
    if not {"tests", "ci_builds"} <= set(kept):
        pytest.fail(f"setup: the resolved job does not declare its tests and build: {sorted(kept)}")
    facts, gaps = workflows((CI, {"on": "push", "jobs": {"unit": job}}))
    told = [gap for gap in gaps if "jobs.unit" in json.dumps(gap)]
    assert {"tests", "ci_builds"} <= set(facts) or told, {"facts": sorted(facts), "gaps": gaps}


def test_the_test_command_of_a_gitlab_job_with_rules_is_kept_or_told():
    """Job `test` with `rules` runs `cargo test --workspace`. Correct: the command is a `tests` entry, or a gap names
    the job."""
    doc = {"test": {"rules": [{"if": "$CI_PIPELINE_SOURCE == 'merge_request_event'"}],
                    "script": ["cargo test --workspace"]}}
    facts, gaps = workflows((".gitlab-ci.yml", doc))
    told = [gap for gap in gaps if gap.get("path", "").startswith(".gitlab-ci.yml#test") or "cargo test" in
            json.dumps(gap)]
    assert facts.get("tests") or told, {"facts": facts, "gaps": gaps}


def test_the_installs_of_a_second_job_running_the_same_suite_are_offered_or_told():
    """Jobs `coverage` (`apt install lcov`, `pytest`) and `tests` (`apt install libpq-dev`, `pytest`). Correct:
    `libpq-dev` is offered, or a gap names it."""
    doc = {"jobs": {"coverage": ubuntu("apt install lcov", "pytest"),
                    "tests": ubuntu("apt install libpq-dev", "pytest")}}
    facts, gaps = workflows((CI, doc), tests=[PYTEST])
    assert "libpq-dev" in json.dumps([facts, gaps]), {"packages": facts.get("packages"), "gaps": gaps}


def test_an_apt_install_of_a_job_whose_tests_a_wrapper_runs_is_told():
    """Job `check` installs `libpq-dev`, then runs `make test`, which Daodan does not read as a test runner. The
    install is offered by folder, not chosen, and a gap names the package and the job (F2, R4-GEN-2)."""
    facts, gaps = workflows((CI, {"jobs": {"check": ubuntu("sudo apt-get install -y libpq-dev", "make test")}}),
                            tests=[PYTEST])
    told = [gap for gap in gaps if gap["path"] == f"{CI}#jobs.check" and "libpq-dev" in gap["detail"]]
    assert told and told[0]["kind"] == "model_partial", gaps


def test_an_apt_install_another_job_binds_to_the_suite_is_not_told_as_lost():
    """Job `check` installs `libpq-dev` and runs `pytest`; job `lint` installs it too and runs `make lint`. The suite
    runs with the package, so no gap says the tests run without it; one `lint` installs alone is still told."""
    facts, gaps = workflows((CI, {"jobs": {"check": ubuntu("sudo apt-get install -y libpq-dev", "pytest"),
                                           "lint": ubuntu("sudo apt-get install -y libpq-dev graphviz", "make lint")}}),
                            tests=[PYTEST])
    told = [gap["detail"] for gap in gaps if gap["path"] == f"{CI}#jobs.lint"]
    assert len(told) == 1 and "graphviz" in told[0] and "libpq-dev" not in told[0], gaps


def test_a_gitlab_apt_install_of_a_job_whose_tests_a_wrapper_runs_is_told():
    """The same job in GitLab's pipeline: `apt-get install -y libpq-dev`, then `make test`. A gap names the package
    and the job, as for a workflow's."""
    doc = {"check": {"script": ["apt-get install -y libpq-dev", "make test"]}}
    facts, gaps = workflows((mercury_ci.GITLAB, doc), tests=[PYTEST])
    told = [gap for gap in gaps if gap["path"] == f"{mercury_ci.GITLAB}#check" and "libpq-dev" in gap["detail"]]
    assert told and told[0]["kind"] == "model_partial", gaps


def test_a_guarded_job_rerunning_a_bound_suite_gives_no_false_gap():
    """Job `check` runs `pytest`; job `nightly`, under `if: github.event_name == 'schedule'` (unresolved), runs it
    again. Correct: no gap calls the nightly test step a step before the tests."""
    doc = {"jobs": {"check": ubuntu("pytest"),
                    "nightly": {"daodanUbuntu": None, "if": "github.event_name == 'schedule'",
                                "steps": [{"daodanUbuntu": None, "run": "pytest"}]}}}
    facts = mercury_ci._ci_steps(CI, doc, [PYTEST], lambda _: None, set())
    plan = dynamic.ci_steps({"ci_steps": facts}, [PYTEST])
    false = [gap for gap in plan["gaps"] if "jobs.nightly" in gap["path"] and "does not run before the tests" in
             gap["detail"]]
    assert not false, plan["gaps"]


def test_an_offered_install_after_a_cd_runs_in_that_folder():
    """One step: `cd frontend`, `npm ci`, `./check`; no suite. Correct: `npm ci` is offered in `frontend`, or not
    offered."""
    facts, _ = workflows((CI, {"jobs": {"check": ubuntu("cd frontend\nnpm ci\n./check")}}))
    offered = [step.get("cwd") for step in facts.get("ci_steps", ()) if step.get("run") == "npm ci"]
    assert offered in ([], ["frontend"]), facts.get("ci_steps")


@pytest.mark.parametrize("install", ["conda install -y pytest", "pipx install pytest", "pip3.11 install pytest"],
                         ids=["conda", "pipx", "versioned-pip"])
def test_an_install_of_the_runner_is_not_the_test_step(install):
    """The test is always steps.2. Only a leading APT installation can precede the restore."""
    apt = "sudo apt-get install -y jq"
    for first, second in [(install, apt), (apt, install)]:
        facts, _ = workflows((CI, {"jobs": {"check": ubuntu(first, second, "pytest")}}), tests=[PYTEST])
        tested = [step["declared_in"] for step in facts.get("ci_steps", ()) if step.get("test")]
        plan = planned(facts)
        assert tested == [f"{CI}#jobs.check.steps.2"]
        assert any(step.get("packages") == ["jq"] for step in plan["steps"]) == (first == apt)
        if first != apt:
            assert "jq" in json.dumps(plan["gaps"])


def runner_job(script: str) -> dict:
    """The facts of a job that installs `libpq-dev` with APT, then runs `script`; no suite given."""
    facts, _ = workflows((CI, {"jobs": {"check": ubuntu("sudo apt-get install -y libpq-dev", script)}}))
    return facts


def installs(facts: dict) -> list[tuple]:
    """`(optional, bound to a suite)` of each APT step."""
    return [(step.get("optional"), bool(step.get("tests"))) for step in facts.get("ci_steps", ())
            if step.get("packages")]


def test_a_ci_step_that_starts_the_runner_declares_its_suite_and_binds_the_installs():
    """`pytest` as the step's first word: a `tests` entry from CI, and the APT step bound to it, not optional."""
    facts = runner_job("pytest")
    assert [test["runner"] for test in facts["tests"]] == ["pytest"]
    assert installs(facts) == [(None, True)]


@pytest.mark.parametrize("script,runner", [
    ("python -m pytest", "pytest"), ("uv run pytest", "pytest"), ("poetry run pytest", "pytest"),
    ("coverage run -m pytest", "pytest"), ("python -m unittest discover", "unittest"), ("npx jest --ci", "jest"),
    ("npx playwright test", "playwright")])
def test_a_runner_started_through_another_program_declares_its_suite(script, runner):
    """The same job, its test step starting the runner through another program. Correct: as with the bare runner."""
    facts = runner_job(script)
    assert [test["runner"] for test in facts.get("tests", ())] == [runner] and installs(facts) == [(None, True)], {
        "tests": facts.get("tests"), "ci_steps": facts.get("ci_steps")}


def test_a_local_setup_action_is_told():
    """`uses: ./.github/actions/setup`, then `pytest`. Correct: a gap names the step."""
    facts, gaps = workflows((CI, {"jobs": {"check": ubuntu({"uses": "./.github/actions/setup"}, "pytest")}}),
                            tests=[PYTEST])
    plan = planned(facts)
    assert [gap for gap in gaps + plan["gaps"] if gap.get("path") == f"{CI}#jobs.check.steps.0"], {
        "gaps": gaps, "plan": plan}


def test_an_evaluator_failure_is_told_as_such():
    """The evaluator's stderr says `ERR_MODULE_NOT_FOUND`, then Node's version. Correct: the gap names that error, not
    the YAML library."""
    err = (f"{CI}: Error [ERR_MODULE_NOT_FOUND]: Cannot find module '/daodan/state/in/expressions/dist/index.js'\n"
           f"{CI}: Node.js v24.22.3\n")
    _, gaps = mercury_ci._workflows({"returncode": 0, "stdout": f"{CI}\nnull\n", "stderr": err}, lambda _: None, [])
    details = [gap["detail"] for gap in gaps]
    assert any("ERR_MODULE_NOT_FOUND" in detail and "YAML library" not in detail for detail in details), details


GITLAB_SUITES = [{"runner": "pytest", "root": ".", "declared_in": "pyproject.toml"},
                 {"runner": "jest", "root": ".", "declared_in": "package.json"}]


def test_the_setup_of_a_second_gitlab_suite_does_not_run_the_first_suite():
    """Job `all`: `pip install -r requirements.txt`, `pytest`, `npm ci`, `jest`. Correct: no setup of jest runs
    `pytest`."""
    doc = {"all": {"script": ["pip install -r requirements.txt", "pytest", "npm ci", "jest"]}}
    facts = mercury_ci._gitlab_steps(".gitlab-ci.yml", doc, GITLAB_SUITES, lambda _: None, set())
    wrong = [fact for fact in facts if fact.get("tests") == "package.json" and not fact.get("test")
             and "pytest" in str(fact.get("run", "")).splitlines()]
    assert not wrong, wrong


def test_the_second_suite_of_a_gitlab_job_keeps_its_setup():
    """Job `qa`: `pip install -r requirements.txt`, `pytest`, `apt install -y graphviz`, `jest`; both suites run.
    Correct: `graphviz` is a default step, or a gap names it."""
    doc = {"qa": {"script": ["pip install -r requirements.txt", "pytest", "apt install -y graphviz", "jest"]}}
    facts = mercury_ci._gitlab_steps(".gitlab-ci.yml", doc, GITLAB_SUITES, lambda _: None, set())
    plan = dynamic.ci_steps({"ci_steps": facts}, GITLAB_SUITES)
    assert any(step.get("packages") == ["graphviz"] for step in plan["steps"]) or "graphviz" in json.dumps(
        plan["gaps"]), plan


@contextlib.contextmanager
def context(tmp_path: Path, files: dict):
    """The pre-map's context of a snapshot of `files`."""
    project, manifest = write(tmp_path / "proj", files), tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with open_snapshot(manifest) as store:
        yield premap.Context(manifest, store)


def test_a_ci_daodan_does_not_read_is_told(tmp_path):
    """A project whose only CI is `.travis.yml`. Correct: a fact or a gap names it."""
    with context(tmp_path, {"package.json": "{}\n", ".travis.yml": "script: npm test\n"}) as ctx:
        out = mercury_ci_files.run(ctx)
    assert ".travis.yml" in json.dumps([out.get("facts"), out.get("gaps")]), out


def test_a_missing_shell_grammar_is_told(monkeypatch):
    """The Bash grammar is unavailable; job `unit` installs ffmpeg and runs `pytest`. Correct: a gap says the grammar
    is missing, or names the job."""
    from daodan.core.languages import _treesitter
    monkeypatch.setattr(_treesitter, "get_parser", lambda _name: None)
    doc = {"unit": {"before_script": ["apt-get install -y ffmpeg"], "script": ["pytest"]}}
    facts, gaps = workflows((".gitlab-ci.yml", doc), tests=[PYTEST])
    assert [gap for gap in gaps if gap["kind"] == "shell_grammar_unavailable"
            or gap.get("path", "").startswith(".gitlab-ci.yml")], {"facts": facts, "gaps": gaps}


def test_a_step_the_evaluator_did_not_mark_does_not_apply():
    """A step with no `daodanUbuntu`. Correct: like a step the evaluator left unresolved, it does not apply."""
    assert mercury_ci._applies({"run": "pytest"}) is False


def test_the_gap_of_a_container_job_names_its_image_and_packages():
    """Job `check` in `container: python:3.12` installs `libpq-dev`, then runs `pytest`. Correct: a gap names the
    image, and `libpq-dev` is in a fact or a gap."""
    doc = {"jobs": {"check": {"runs-on": "ubuntu-latest", "container": "python:3.12", "daodanUbuntu": None, "steps": [
        {"run": "apt-get update && apt-get install -y libpq-dev"}, {"run": "pytest"}]}}}
    facts, gaps = workflows((CI, doc), tests=[PYTEST])
    plan = planned(facts)
    assert "python:3.12" in json.dumps(gaps + plan["gaps"]) and "libpq-dev" in json.dumps([facts, gaps, plan]), {
        "gaps": gaps + plan["gaps"], "ci_steps": facts.get("ci_steps")}


def test_a_test_command_with_a_ci_expression_is_not_declared_as_written():
    """`cargo test --target=${{ matrix.target }}`. Correct: the step declares no `tests` entry."""
    found = mercury_ci._ci_tests(CI, {"jobs": {"build": ubuntu("cargo test --target=${{ matrix.target }}")}}, [],
                               lambda _: None, mercury_ci._runners())
    assert found == []


TEST_THEN_INSTALL = {"jobs": {"check": ubuntu("ruff check .", "pytest", "sudo apt-get install -y pandoc")}}


def test_an_install_after_the_test_step_is_offered_or_told():
    """`ruff check .`, `pytest`, then `sudo apt-get install -y pandoc`. Correct: `pandoc` is offered, or a gap names
    it."""
    facts, gaps = workflows((CI, TEST_THEN_INSTALL), tests=[PYTEST])
    assert "pandoc" in json.dumps([facts, gaps]), {"ci_steps": facts.get("ci_steps"), "gaps": gaps}


def test_documents_that_every_step_before_the_test_step_is_a_default_step():
    """The same job: `ruff check .`, a lint that prepares nothing, is a default step of the suite's run."""
    # Open (R3-C.8): whether a step before the tests that prepares nothing should be offered rather than replayed by
    # default; the spec replays every linked step before the test, and the report records no decision on it.
    facts, _ = workflows((CI, TEST_THEN_INSTALL), tests=[PYTEST])
    assert [step["run"] for step in planned(facts)["steps"]] == ["ruff check ."]


def test_a_secret_variable_does_not_stop_a_step_that_does_not_use_it():
    """Workflow `env: {GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}}`; `pip install -r requirements.txt`, then `pytest`.
    Correct: the install is a default step, without the expression."""
    doc = {"env": {"GH_TOKEN": "${{ secrets.GITHUB_TOKEN }}"},
           "jobs": {"check": ubuntu("pip install -r requirements.txt", "pytest")}}
    facts, _ = workflows((CI, doc), tests=[PYTEST])
    steps = planned(facts)["steps"]
    assert [step.get("run") for step in steps] == ["pip install -r requirements.txt"] and "${{" not in json.dumps(
        steps), {"steps": steps, "ci_steps": facts.get("ci_steps")}


def test_a_root_step_that_runs_one_folder_s_tests_binds_that_suite_only():
    """Job `test-api` installs `libpq-dev` and runs `pytest api/tests`; job `test-worker` installs `ffmpeg` and runs
    `pytest worker/tests`, both from the root. Correct: the worker suite does not get `libpq-dev`, and `ffmpeg` is in
    a fact or a gap."""
    doc = {"jobs": {"test-api": ubuntu("sudo apt-get install -y libpq-dev", "pytest api/tests"),
                    "test-worker": ubuntu("sudo apt-get install -y ffmpeg", "pytest worker/tests")}}
    facts, gaps = workflows((CI, doc), tests=TWO_SUITES)
    for_worker = planned(facts, [TWO_SUITES[1]])["steps"]
    assert ["libpq-dev"] not in [step.get("packages") for step in for_worker] and "ffmpeg" in json.dumps(
        [facts, gaps]), {"worker": for_worker, "packages": facts.get("packages"), "gaps": gaps}


def joined(tool, entry: dict, doc: dict) -> dict:
    """The pre-map of a project as `premap.join` joins the CI reader's part (it runs before the tool's source, so it
    does not see the tool's suite) and the tool's part, `entry`."""
    facts, _ = workflows((CI, doc))
    return premap.join([{"source": premap.label(mercury_ci), "rank": mercury_ci.RANK, "facts": facts},
                        {"source": premap.label(tool), "rank": tool.RANK, "facts": {"tests": [entry]}}])


@pytest.mark.parametrize("name,runner,command,manifest,extra", [
    ("cargo", "cargo test", "cargo test", "Cargo.toml", {"args": []}),
    ("dotnet", "dotnet test", "dotnet test", "App.sln", {}),
    ("cmake", "ctest", "ctest --output-on-failure", "CMakeLists.txt", {"count": 3})], ids=["cargo", "dotnet", "cmake"])
def test_the_ci_steps_of_a_joined_suite_reach_it(name, runner, command, manifest, extra):
    """A job installs `libssl-dev`, then runs the tool's test command; the tool states the same suite. Correct: the
    suite's default steps hold `libssl-dev`, with no `tests_not_in_ci`."""
    tool = importlib.import_module(f"daodan.core.premap.{name}")
    record = joined(tool, {"root": ".", "runner": runner, "declared_in": manifest, **extra},
                    {"jobs": {"check": ubuntu("sudo apt-get install -y libssl-dev", command)}})
    chosen = dynamic.declared(record, runner, ".")
    if chosen is None:
        pytest.fail(f"setup: no joined entry runs the CI's command: {record.get('tests')}")
    plan = dynamic.ci_steps(record, [{"root": ".", "runner": runner, "declared_in": chosen["declared_in"]}])
    assert any(step.get("packages") == ["libssl-dev"] for step in plan["steps"]) and not [
        gap for gap in plan["gaps"] if gap["kind"] == "tests_not_in_ci"], {"suite": chosen, "plan": plan}


def test_a_step_whose_suite_is_in_a_folder_is_preselected_for_that_suite_only():
    """A job installs `libwebkit2gtk-4.1-dev`, then runs `cargo test` in `src-tauri`, whose Cargo states the suite.
    Correct: the install is preselected for that suite, and not for a start at the root."""
    from daodan.core.premap import cargo
    doc = {"jobs": {"check": ubuntu("sudo apt-get install -y libwebkit2gtk-4.1-dev",
                                    {"run": "cargo test", "working-directory": "src-tauri"})}}
    record = joined(cargo, {"root": "src-tauri", "runner": "cargo test", "declared_in": "src-tauri/Cargo.toml",
                            "args": []}, doc)
    for_root = dynamic.variables_of(record, None, "starts", ".")["ci_steps"]
    for_suite = dynamic.variables_of(record, None, "tests", "src-tauri", "cargo test",
                                     declared_in="src-tauri/Cargo.toml")["ci_steps"]
    assert not [step for step in for_root if step["preselected"]] and [
        step["preselected"] for step in for_suite] == [True], {"root": for_root, "suite": for_suite}


def test_a_joined_suite_is_the_ci_s_only_with_the_ci_s_command():
    """CI runs `tox -e py311,lint`; tox states `tox run -e py313` for the same slot. Correct: an entry whose source is
    `ci` has the CI's command."""
    tox = {"source": "tox@1", "rank": "model", "facts": {"tests": [
        {"root": ".", "runner": "tox", "argv": ["tox", "run", "-e", "py313"], "declared_in": "tox.ini#testenv",
         "args": []}]}}
    ci = {"source": "mercury-ci@1", "rank": "reader", "facts": {"tests": [
        {"root": ".", "runner": "tox", "argv": ["tox", "-e", "py311,lint"], "declared_in": f"{CI}#jobs.test.steps.2",
         "source": "ci"}]}}
    suites = premap.join([ci, tox])["tests"]
    assert all(suite["argv"] == ["tox", "-e", "py311,lint"] or dynamic.source(suite) != "ci"
               for suite in suites), suites


@pytest.mark.parametrize("command", ["go build ./...", "uv run poe cicd-check"], ids=["no-test-command", "task-runner"])
def test_the_installs_of_a_job_without_a_test_step_it_reads_are_offered_not_installed(command):
    """A job installs `libmpv-dev`, then runs a command Daodan does not read as running the suite (a build; a task
    runner whose task runs the tests): the install is an optional offer by folder, which the suite's default run does
    not install (spec «Preparation»: unlinked installations require selection)."""
    # R3-F.2 asks the reader to see through a task runner (`poe`, whose task in pyproject.toml runs pytest) and bind
    # the job to the suite; Daodan has no reader of task runners and the report records no decision on one (C03.5).
    facts, _ = workflows((CI, {"jobs": {"check": ubuntu("sudo apt-get install -y libmpv-dev", command)}}),
                         tests=[PYTEST])
    offered = [step for step in facts.get("ci_steps", ()) if step.get("packages") == ["libmpv-dev"]]
    assert [(step.get("optional"), "tests" in step) for step in offered] == [(True, False)], facts.get("ci_steps")
    assert planned(facts)["steps"] == []


def test_a_python_version_given_to_setup_python_is_a_toolchain():
    step = {"uses": "actions/setup-python@v5", "with": {"python-version": "3.9"}}
    facts, _ = workflows((CI, {"jobs": {"check": ubuntu(step)}}))
    assert [(one["tool"], one["version"]) for one in facts["toolchains"]] == [("python", "3.9")]


def test_setup_action_respects_scope_and_does_not_invent_a_matrix_version():
    setup = {"uses": "actions/setup-python@v5", "with": {"python-version": "3.12"}, "working-directory": "api"}
    jobs = {"check": ubuntu(setup, {**setup, "with": {"python-version": "${{ matrix.python }}"}})}
    facts, gaps = workflows((CI, {"jobs": jobs}))
    tool, = facts["toolchains"]
    assert (tool["root"], tool["version"]) == ("api", "3.12")
    assert any(g["path"].endswith("steps.1") for g in gaps)


def test_gitlab_distinguishes_build_targets_and_never_resolves_external_includes():
    doc = {"include": [{"project": "team/templates", "file": "publish.yml"}],
           "images": {"script": ["cd backend", "docker build --target api .", "docker build --target jobs ."]}}
    facts, gaps = workflows((mercury_ci.GITLAB, doc))
    assert [(b["cwd"], b["argv"][-2]) for b in facts["ci_builds"]] == [("backend", "api"), ("backend", "jobs")]
    assert any(g["kind"] == "include_not_read" for g in gaps)


def test_ci_keeps_conditional_sites_without_turning_them_into_runs_or_exporting_shell_text():
    gitlab = {"release": {"script": ["set -e\ncd app\nmake first\ncd lib\nmake second"]}}
    facts, _ = workflows((mercury_ci.GITLAB, gitlab))
    sites = facts["ci_jobs"][0]["alternatives"]
    assert [(s["line"], s["cwd"]) for s in sites] == [(1, "."), (3, "app"), (5, "app/lib")]
    assert "make second" not in json.dumps(sites)
    script = 'case "${{ matrix.job }}" in\n  a) go test ./store/... ;;\nesac'
    facts, _ = workflows((CI, {"jobs": {"unit": ubuntu(script)}}))
    assert any(s.get("nested") and s["line"] == 2 for s in facts["ci_jobs"][0]["alternatives"])
    assert not facts.get("tests")


def test_conditional_chdir_does_not_assign_commands_to_the_wrong_package():
    for script, expected in (("cd api && make", "api"), ("cd api || make", None),
                             ("(cd api && make)", None), ("cd api & make", None)):
        job = {}
        mercury_ci._alternatives(job, [("job", script, ".", ())])
        assert job["alternatives"][-1]["cwd"] == expected


def test_a_ci_gap_of_what_a_job_runs_leaves_the_security_coverage_whole():
    """A `model_partial` of a CI file (a job's services or tests, an installation) says what the job runs, and hides no
    dependency: the security report stays whole. The same kind on a manifest still makes it partial."""
    from daodan.security.coverage import coverage_gaps
    source = f"{mercury_ci.NAME}@{mercury_ci.VERSION}"
    gaps = [{"kind": "model_partial", "source": source, "path": f"{mercury_ci.WORKFLOWS}/ci.yml#jobs.test.services.db"},
            {"kind": "model_partial", "source": source, "path": f"{mercury_ci.GITLAB}#test.services.0"},
            {"kind": "model_partial", "source": source, "path": "package.json"}]
    assert list(coverage_gaps({}, {"gaps": gaps})) == [{"kind": "model_partial", "path": "package.json", "source": source}]


def test_shell_folder_exports_word_and_cache_edge_cases():
    from types import SimpleNamespace
    from daodan.core.premap import shell

    assert shell.folder("set -e\ncd api\npytest", ".") == "api"
    assert shell.folder("export FOO=1\nset -euo pipefail\ncd api && pytest", ".") == "api"
    assert shell.folder("if [ -f x ]; then echo ok; fi\npytest", ".") == "."
    assert shell.folder("cd api || exit 1\npytest", ".") is None
    assert shell.folder("(cd api && pytest)", ".") is None
    assert shell.folder("if true; then cd api; fi\npytest", ".") is None
    assert shell.folder("cd api && 'unclosed", ".") is None

    assert ("FOO", "1", True) in shell.exports("export bar-f FOO=1")
    assert ("FOO", "1", True) in shell.exports("export FOO=1 bar-f")
    assert ("BAR", "2", True) in shell.exports("export -- BAR=2")
    assert shell.exports("export -n FOO") == [("FOO", None, True)]
    assert shell.exports("export -f myfn") == []
    assert shell._word(SimpleNamespace(type="raw_string", start_byte=0, end_byte=9), b"'unclosed") == "unclosed"
    assert shell._word(SimpleNamespace(type="string", start_byte=0, end_byte=9), b'"unclosed') == "unclosed"
    assert shell._word(SimpleNamespace(type="raw_string", start_byte=0, end_byte=1), b"'") == ""
    assert isinstance(shell.command_sites("echo hi"), tuple)
    assert isinstance(shell.direct_commands("echo hi"), tuple)


def test_other_ci_detects_hidden_ci_directories(tmp_path):
    hidden = {
        ".circleci/config.yml": "version: 2.1\n",
        ".azuredevops/ci.yml": "trigger: [main]\n",
        ".buildkite/pipeline.yml": "steps: []\n",
        ".woodpecker/ci.yml": "steps: {}\n",
        ".crow/ci.yml": "steps: {}\n",
    }
    read = {f"{folder}/ci.yml": "on: push\n" for folder in mercury_ci.WORKFLOW_FOLDERS}
    with context(tmp_path, {"README.md": "# demo\n", **hidden, **read}) as ctx:
        write(Path(ctx.root), {"late/Jenkinsfile": "pipeline {}\n"})
        found = {gap["path"] for gap in mercury_ci_files._other_ci(ctx) if gap["kind"] == "ci_not_read"}
    assert set(hidden) == found
    assert not set(read) & found


def test_setup_tools_skips_foreign_and_rejects_escaped_or_multiline_versions():
    doc = {"jobs": {
        "win": {"runs-on": "windows-latest", "daodanUbuntu": False, "steps": [
            {"daodanUbuntu": False, "daodanElsewhere": True, "uses": "actions/setup-python@v5",
             "with": {"python-version": "3.11"}},
        ]},
        "check": ubuntu(
            {"uses": "actions/setup-python@v5", "with": {"python-version": "3.11\n3.12"}},
            {"uses": "actions/setup-node@v4", "with": {"node-version": "22"}, "working-directory": "sub/../../outside"},
            {"uses": "actions/setup-go@v5", "with": {"go-version": "1.22"}, "working-directory": "sub/../svc"},
        ),
    }}
    facts, gaps = workflows((CI, doc))
    assert [(t["tool"], t["version"], t["root"]) for t in facts.get("toolchains", ())] == [("go", "1.22", "svc")]
    gap_paths = {g["path"] for g in gaps if g["kind"] == "model_partial"}
    assert {f"{CI}#jobs.check.steps.0", f"{CI}#jobs.check.steps.1"} <= gap_paths
    assert not any("jobs.win" in path for path in gap_paths)


@pytest.mark.parametrize("read, said", [
    ("job = {}; ci._alternatives(job, [('job', script + 'make test', '.', ())]); print(job['alternatives'][0]['line'])", "301"),
    ("print(ci._gitlab_setup([('first', script + 'apt-get install -y curl'), ('second', 'make')], {}, {})"
     "['prepares'][0]['declared_in'])", "first"),
])
def test_a_command_far_down_a_long_script_leaves_the_memory_whole(read, said):
    """tree-sitter 0.26.0 lends the number behind `Point.row`. Above 256 Python shares no number, so the read frees it and the
    process ends later, anywhere: its debug allocator ends it here. In a process of its own, for the tests that follow."""
    code = f"from daodan.core.premap import mercury_ci as ci; script = '\\n' * 300; {read}"
    ended = subprocess.run([sys.executable, "-c", code], cwd=Path(__file__).resolve().parents[1], capture_output=True,
                           text=True, env={**os.environ, "PYTHONMALLOC": "debug"})
    assert (ended.returncode, ended.stdout.strip()) == (0, said)


def setup(tool: str, version: str, *, system: bool | None, elsewhere: bool | None = None) -> dict:
    """A job that sets `tool` up on Daodan's Ubuntu (true), on another system (false) or where its runner says (null).
    `elsewhere`, the evaluator's mark of a step that only Windows or macOS runs, follows from `system` unless given."""
    mark = {"daodanElsewhere": True} if (system is False if elsewhere is None else elsewhere) else {}
    return {"daodanUbuntu": system, "steps": [
        {"daodanUbuntu": system, **mark, "uses": f"actions/setup-{tool}@v5", "with": {f"{tool}-version": version}}]}


def setups(*documents: tuple[str, dict]) -> list[tuple]:
    facts, gaps = workflows(*documents)
    assert not gaps
    return [(t["tool"], t["version"], t["declared_in"], t["root"]) for t in facts.get("toolchains", ())]


def test_the_version_only_a_windows_or_macos_job_sets_up_is_the_projects():
    """A runner's system does not change the version a project builds with: a desktop app built only on Windows still
    names its SDK there, and nothing else does."""
    release = ".github/workflows/release.yml"
    docs = (CI, {"jobs": {"lint": ubuntu("make lint")}}), (release, {"jobs": {
        "win": setup("dotnet", "9.0.x", system=False), "mac": setup("dotnet", "9.0.x", system=False)}})
    assert setups(*docs) == [
        ("dotnet", "9.0.x", f"{release}#jobs.win.steps.0", "."), ("dotnet", "9.0.x", f"{release}#jobs.mac.steps.0", ".")]


@pytest.mark.parametrize("folder, root", [
    (".\\src\\app", "src/app"), ("src/app", "src/app"), ("D:\\a\\shop", None), ("D:shop", None), ("\\shop", None),
    ("\\\\host\\share\\shop", None), ("/Users/runner/shop", None), ("..\\shop", None), ("src\\..\\..\\shop", None),
])
def test_the_folder_of_a_windows_job_is_one_of_the_checkout(folder, root):
    """A drive, a share and an absolute path are none, as they are none for a Linux job: no version comes from there."""
    job = setup("dotnet", "9.0.x", system=False) | {"defaults": {"run": {"working-directory": folder}}}
    assert setups((CI, {"jobs": {"win": job}})) == (
        [("dotnet", "9.0.x", f"{CI}#jobs.win.steps.0", root)] if root else [])


def test_an_absolute_windows_folder_is_none_of_the_checkout_on_a_runner_of_the_persons_own():
    """The system of such a runner is not known, and the record says the version was not taken."""
    job = setup("dotnet", "9.0.x", system=None) | {"defaults": {"run": {"working-directory": "D:\\a\\shop"}}}
    facts, gaps = workflows((CI, {"jobs": {"own": job}}))
    assert "toolchains" not in facts
    assert [gap["path"] for gap in gaps] == [f"{CI}#jobs.own.steps.0"]


def test_a_job_that_github_never_runs_names_no_version():
    """`if: false`: the evaluator marks no step of the job as another system's. The old version such a job still names
    does not compete with the one a Windows job sets up either."""
    legacy, windows = setup("node", "16", system=False, elsewhere=False), setup("node", "20", system=False)
    assert setups((CI, {"jobs": {"legacy": legacy}})) == []
    assert setups((CI, {"jobs": {"legacy": legacy, "win": windows}})) == [("node", "20", f"{CI}#jobs.win.steps.0", ".")]


@pytest.mark.parametrize("system", [False, None])
def test_windows_and_macos_jobs_that_disagree_name_no_version(system):
    """No rank tells the two apart, and two versions of one tool stop a restore that runs without either. The condition
    of a job can be unresolved (null): its system is known all the same."""
    jobs = {"win": setup("python", "3.8", system=system, elsewhere=True),
            "mac": setup("python", "3.12", system=system, elsewhere=True), "app": setup("node", "24", system=False)}
    assert setups((CI, {"jobs": jobs})) == [("node", "24", f"{CI}#jobs.app.steps.0", ".")]


@pytest.mark.parametrize("system", [True, None])
def test_the_job_daodan_can_run_names_the_version_before_a_job_of_another_system(system):
    """The Linux job may be in another workflow, read after the Windows one."""
    docs = [(".github/workflows/a.yml", {"jobs": {"win": setup("go", "1.24", system=False),
                                                 "app": setup("node", "24", system=False)}}),
            (".github/workflows/b.yml", {"jobs": {"test": setup("go", "stable", system=system)}})]
    assert setups(*docs) == [("go", "stable", ".github/workflows/b.yml#jobs.test.steps.0", "."),
                             ("node", "24", ".github/workflows/a.yml#jobs.app.steps.0", ".")]


@pytest.mark.parametrize("given", [{"node-version-file": ".nvmrc"}, {"node-version": "${{ env.NODE }}"}, {}],
                         ids=["from a file", "computed", "the default"])
@pytest.mark.parametrize("system", [False, None], ids=["a windows job", "a windows job under a condition"])
def test_a_job_daodan_can_run_goes_first_also_without_a_version_of_its_own(given, system):
    """Its action takes the version from a file, which has a reader of its own, or from a default, or the CI computes it.
    What a Windows job sets up is not the version this one runs on, also where the condition of that job is unresolved."""
    linux = setup("node", "", system=True)
    linux["steps"][0]["with"] = given
    windows = setup("node", "20", system=system, elsewhere=True)
    facts, _ = workflows((CI, {"jobs": {"win": windows, "test": linux}}))
    assert "toolchains" not in facts


@pytest.mark.parametrize("tool, version, files, chosen", [
    ("node", "20", {".nvmrc": "22\n"}, ({"node": "22"}, {})),
    ("node", "20", {"web/package.json": '{"name": "shop", "engines": {"node": "^22.3"}}\n'}, ({}, {"node": ["^22.3"]})),
    ("python", "3.11", {".python-version": "3.12\n"}, ({"python": "3.12"}, {})),
    ("dotnet", "9.0.304", {"global.json": '{"sdk": {"version": "10.0.100"}}\n'}, ({"dotnet": "10.0.100"}, {})),
])
def test_a_file_of_the_project_names_the_version_before_a_windows_job(tmp_path, tool, version, files, chosen):
    """The file and the Windows job name two versions of the tool. The file's is the one Daodan prepares, and no conflict
    stops the restore. Without the file, the job's is the one statement there is."""
    facts, _ = workflows((CI, {"jobs": {"win": setup(tool, version, system=False)}}))
    ci = {"source": premap.label(mercury_ci), "rank": mercury_ci.RANK, "facts": facts}
    with context(tmp_path, files) as ctx:
        read = {"source": premap.label(mercury_manifests), "rank": mercury_manifests.RANK,
                "facts": mercury_manifests.run(ctx)["facts"]}
    for parts, expected in (([ci, read], chosen), ([ci], ({tool: version}, {}))):
        wanted, ranges, gaps, _hosts = preparation._requests(premap.join(parts)["toolchains"])
        assert (wanted, ranges, gaps) == (*expected, [])


def test_steps_resolves_cd_and_reports_dynamic_cd_for_compose():
    doc = {"jobs": {"svc": ubuntu("cd deploy && docker compose up -d", "cd $DIR && docker compose up -d")}}
    facts, gaps = workflows((CI, doc))
    assert [c["cwd"] for c in facts.get("compose", ())] == ["deploy"]
    assert any(g["kind"] == "compose_not_read" and g["path"] == f"{CI}#jobs.svc.steps.1" for g in gaps), gaps


def test_gitlab_include_masks_credentials_and_steps_avoid_bogus_apt_gap():
    doc = {
        "include": [
            "https://oauth2:glpat-secret@gitlab.example.com/team/ci.yml?ref=main",
            {"remote": "https://user:pass@ci.example.com/base.yml"},
        ],
        "lint": {"image": "python:3.12", "script": ["pip install -r requirements.txt", "ruff check ."]},
        "guarded": {"rules": [{"if": "$CI"}], "script": ["pytest", "pytest"]},
    }
    facts, gaps = workflows((mercury_ci.GITLAB, doc), tests=[PYTEST])
    inc_gaps = [g for g in gaps if g["kind"] == "include_not_read"]
    assert len(inc_gaps) == 2
    dumped = json.dumps(inc_gaps)
    assert "glpat-secret" not in dumped and "user:pass" not in dumped and "?ref=main" not in dumped
    assert "https://gitlab.example.com/team/ci.yml" in dumped
    assert not any("APT targets python:3.12" in json.dumps(g) for g in gaps)
    guarded_causes = [s for s in facts.get("ci_steps", ())
                      if s.get("cause") == mercury_ci.GITLAB_UNRESOLVED and s.get("tests") == PYTEST["declared_in"]]
    assert len(guarded_causes) == 1


def test_workflows_skips_empty_yaml_and_read_keeps_workflow_facts_on_bad_json(tmp_path):
    facts, gaps = mercury_ci._workflows({"returncode": 0, "stdout": f"{CI}\nnull\n", "stderr": ""}, lambda _: None, [])
    assert facts == {} and gaps == []

    doc = {"on": "push", "jobs": {"unit": ubuntu("pytest")}}
    with context(tmp_path, {"README.md": "# demo\n", CI: "on: push\n"}) as ctx:
        result = {"returncode": 0, "stdout": f"{CI}\n{json.dumps(doc)}\n", "stderr": ""}
        out = mercury_ci.read(ctx, mercury_ci.commands(ctx), [result])
    assert [t["runner"] for t in out["facts"].get("tests", ())] == ["pytest"]
    assert not any(g["kind"] == "model_failed" for g in out.get("gaps", []))


def test_runner_filters_jvm_non_tests_and_pytest_targets_skip_flag_values():
    runners = mercury_ci._runners()
    for non_test in (
        ["./gradlew", "assembleAndroidTest"],
        ["./gradlew", "compileTest"],
        ["./gradlew", "build", "--exclude-task=test"],
        ["mvn", "-P", "test", "compile"],
        ["mvn", "-pl", "test", "compile"],
        ["mvn", "-f", "test/pom.xml", "compile"],
    ):
        assert mercury_ci._runner(non_test, runners) is None, non_test
    assert mercury_ci._runner(["./gradlew", "integrationTest"], runners) is not None
    assert mercury_ci._runner(["mvn", "-B", "test"], runners) is not None

    api_only = [entry["declared_in"] for entry, _ in mercury_ci._tests_of("pytest api", ".", TWO_SUITES, lambda _: None)]
    assert api_only == ["api/pyproject.toml"]
    junit = [entry["declared_in"]
             for entry, _ in mercury_ci._tests_of("pytest --junitxml reports/out.xml", ".", TWO_SUITES, lambda _: None)]
    assert junit == ["api/pyproject.toml", "worker/pyproject.toml"]


# ------------------------------------------- Lotto 1: CI visibility & ci_not_read matrix of the services not read
# (the numbers are the plan's; 2 and 3, Forgejo and Gitea Actions, are read: tests/test_forgejo_gitea_actions.py)

CI_VISIBILITY_MATRIX: tuple[tuple[str, tuple[str, ...]], ...] = (
    # 1. Jenkins
    ("jenkins", (
        "Jenkinsfile", ".jenkins/Jenkinsfile", ".jenkins/pipeline.yml", ".jenkins/build.groovy",
        "services/api/Jenkinsfile",
    )),
    # 4. Travis CI
    ("travis-ci", (".travis.yml", ".travis.yaml", "services/api/.travis.yml")),
    # 5. Google Cloud Build
    ("google-cloud-build", ("cloudbuild.yaml", "cloudbuild.yml", "services/api/cloudbuild.yaml")),
    # 6. Buildkite
    ("buildkite", (".buildkite/pipeline.yml", "buildkite.yml", "services/api/.buildkite/pipeline.yaml")),
    # 7. Tekton
    ("tekton", (".tekton/pipeline.yaml", ".tekton/pull-request.yml", "services/api/.tekton/pipeline.yaml")),
    # 8. CircleCI
    ("circleci", (".circleci/config.yml", "circle.yml", "services/api/.circleci/config.yaml")),
    # 9. Azure Pipelines
    ("azure-pipelines", (
        "azure-pipelines.yml", ".azuredevops/ci.yml", ".azure-pipelines/ci.yml", "services/api/azure-pipelines.yaml",
    )),
    # 10. Bitbucket Pipelines
    ("bitbucket-pipelines", ("bitbucket-pipelines.yml", "services/api/bitbucket-pipelines.yaml")),
    # 11. AppVeyor
    ("appveyor", ("appveyor.yml", ".appveyor.yml", "AppVeyor.yml", "services/api/.appveyor.yaml")),
    # 12. AWS CodeBuild
    ("aws-codebuild", ("buildspec.yml", "services/api/buildspec.yaml")),
    # 13. Woodpecker CI
    ("woodpecker-ci", (".woodpecker.yml", ".woodpecker/ci.yml", "services/api/.woodpecker/build.yaml")),
    # 14. Drone CI
    ("drone-ci", (".drone.yml", "services/api/.drone.yaml")),
    # 15. Crow CI
    ("crow-ci", (".crow.yml", ".crow/ci.yml", "services/api/.crow/build.yaml")),
    # 16. Cirrus CI
    ("cirrus-ci", (".cirrus.yml", ".cirrus.yaml", "services/api/.cirrus.yml")),
    # 17a. Bitrise
    ("bitrise", ("bitrise.yml", "services/api/bitrise.yaml")),
    # 17b. Vela CI
    ("vela-ci", (".vela.yml", "services/api/.vela.yaml")),
    # 18a. Semaphore
    ("semaphore", (".semaphore/semaphore.yml", "services/api/.semaphore/deploy.yaml")),
    # 18b. Concourse
    ("concourse", ("concourse-ci/pipeline.yml", "services/api/concourse-ci/build.yaml")),
    # 18c. TeamCity
    ("teamcity", (".teamcity/settings.kts", ".teamcity/MyProject/project-config.xml", "services/api/.teamcity/settings.kts")),
)

EXPECTED_CI_MANAGERS: dict[str, list[str]] = {
    "jenkins": ["jenkins"],
    "travis-ci": ["travis"],
    "google-cloud-build": ["cloudbuild"],
    "buildkite": ["buildkite"],
    "tekton": ["tekton"],
    "circleci": ["circleci"],
    "azure-pipelines": ["azure-pipelines"],
    "bitbucket-pipelines": ["bitbucket-pipelines"],
    "appveyor": ["appveyor"],
    "aws-codebuild": ["aws-codebuild"],
    "woodpecker-ci": ["woodpecker"],
    "drone-ci": ["droneci"],
    "crow-ci": ["crow"],
    "cirrus-ci": ["cirrus"],
    "bitrise": ["bitrise"],
    "vela-ci": ["velaci"],
    "semaphore": ["semaphore"],
    "concourse": ["concourse"],
    "teamcity": ["teamcity"],
}

NESTED_UNREAD_PIPELINES_OF_READ_SYSTEMS: tuple[tuple[str, list[str]], ...] = (
    ("services/api/.build.yml", ["sourcehut"]),
    ("services/api/.builds/linux.yml", ["sourcehut"]),
    (".build.yaml", ["sourcehut"]),
    ("services/api/.gitlab-ci.yml", ["gitlabci"]),
    (".gitlab-ci.yaml", ["gitlabci"]),
    ("services/api/.github/workflows/ci.yml", ["github-actions"]),
    ("services/api/.forgejo/workflows/ci.yml", ["github-actions"]),
    ("services/api/.gitea/workflows/ci.yml", ["github-actions"]),
    (".forgejo/workflows/nightly/ci.yml", ["github-actions"]),
    (".gitea/workflows/nightly/ci.yml", ["github-actions"]),
)

READ_CI_PIPELINES: tuple[str, ...] = (
    ".github/workflows/ci.yml",
    ".github/workflows/release.yaml",
    ".forgejo/workflows/ci.yml",
    ".forgejo/workflows/release.yaml",
    ".gitea/workflows/ci.yml",
    ".gitea/workflows/release.yaml",
    ".gitlab-ci.yml",
    ".build.yml",
    ".builds/linux.yml",
    ".builds/freebsd.yaml",
)

NON_CI_FILES: dict[str, str] = {
    "pyproject.toml": '[project]\nname = "shop"\nversion = "0.1.0"\n',
    "services/api/package.json": '{"name": "api", "version": "0.1.0"}\n',
    "plugins.txt": "git:5.0.0\nworkflow-aggregator:2.6\n",
    "plugins.yml": "plugins:\n  - artifactId: git\n",
    "plugins.yaml": "plugins:\n  - artifactId: credentials\n",
    "action.yml": "name: Shop helper\nruns:\n  using: composite\n  steps: []\n",
    ".github/actions/setup/action.yml": "name: Local setup\nruns:\n  using: composite\n  steps: []\n",
    "workflow-templates/starter.yml": "name: Starter template\non: push\n",
    "project.toml": '[project]\nid = "io.buildpacks.shop"\nversion = "0.1.0"\n',
    "docker-compose.yml": "services:\n  db:\n    image: postgres:16\n",
    "compose.yaml": "services:\n  cache:\n    image: redis:7\n",
    "k8s/deployment.yaml": "apiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: shop\n",
    "k8s/service.yml": "apiVersion: v1\nkind: Service\nmetadata:\n  name: shop\n",
    "k8s/pipeline.yaml": "apiVersion: v1\nkind: ConfigMap\nmetadata:\n  name: pipeline\n",
    "k8s/data-pipelines.yml": "apiVersion: v1\nkind: ConfigMap\nmetadata:\n  name: data-pipelines\n",
    "k8s/kustomization.yaml": "resources:\n  - deployment.yaml\n",
    "docs/azure/data-pipeline/config.yml": "retention_days: 14\n",
    "xazuredevops/ci.yml": "kind: unrelated\n",
    "cloudbuild.yaml.md": "# Cloud Build notes\n",
    "foo.buildkite/bar.yml": "kind: unrelated\n",
    "foo.gitlab-ci.yml": "kind: unrelated\n",
    "charts/shop/Chart.yaml": "apiVersion: v2\nname: shop\nversion: 0.1.0\n",
    "charts/shop/values.yaml": "replicas: 2\n",
    "charts/shop/templates/deployment.yaml": "apiVersion: apps/v1\nkind: Deployment\n",
    ".teamcity/pom.xml": "<project><modelVersion>4.0.0</modelVersion></project>\n",
    ".github/dependabot.yml": "version: 2\nupdates: []\n",
    ".forgejo/actions/my-action/action.yml": "name: Local action\nruns:\n  using: composite\n  steps: []\n",
    ".gitea/ISSUE_TEMPLATE/bug.yml": "name: Bug\nbody: []\n",
}

EXCLUDED_UNTRACKED_CI_FILES: tuple[str, ...] = (
    "build/Jenkinsfile",
    "target/.circleci/config.yml",
    "venv/appveyor.yml",
    "__pycache__/Jenkinsfile",
    ".daodan/Jenkinsfile",
    ".daodan/.circleci/config.yml",
)

EXCLUDED_GITIGNORED_CI_FILES: tuple[str, ...] = (
    "ignored-ci/Jenkinsfile",
    "ignored-ci/.circleci/config.yml",
)

EXCLUDED_VENDORED_DEP_CI_FILES: tuple[str, ...] = (
    "node_modules/pkg/Jenkinsfile",
    "dist/cloudbuild.yaml",
)


def _sample_ci_content(rel: str) -> str:
    if rel.endswith("Jenkinsfile") or rel.endswith(".groovy"):
        return "pipeline {\n  agent any\n  stages {\n    stage('Test') { steps { sh 'pytest' } }\n  }\n}\n"
    if rel.endswith(".kts"):
        return 'version = "2024.12"\nproject {\n  buildType { name = "Test" }\n}\n'
    if rel.endswith(".xml"):
        return '<?xml version="1.0" encoding="UTF-8"?>\n<project name="Shop" />\n'
    return "steps:\n  - name: test\n    run: pytest\n"


def _build_ci_checkout(tmp_path: Path, *, with_git: bool) -> tuple[Path, set[str]]:
    import subprocess

    assert len(CI_VISIBILITY_MATRIX) == 19
    project = tmp_path / ("repo-git" if with_git else "repo-nogit")
    tracked_contents = {
        **NON_CI_FILES,
        **({".gitignore": "ignored-ci/\n"} if with_git else {}),
        **{rel: _sample_ci_content(rel) for _, paths in CI_VISIBILITY_MATRIX for rel in paths},
        **{rel: _sample_ci_content(rel) for rel in READ_CI_PIPELINES},
        **{rel: _sample_ci_content(rel) for rel in EXCLUDED_VENDORED_DEP_CI_FILES},
    }
    write(project, tracked_contents)
    if with_git:
        git = ["git", "-C", str(project), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
               "-c", "commit.gpgsign=false"]
        subprocess.run(["git", "init", "-q", str(project)], check=True)
        subprocess.run([*git, "add", "."], check=True)
        subprocess.run([*git, "commit", "-q", "-m", "init"], check=True)
        write(project, {rel: _sample_ci_content(rel) for rel in EXCLUDED_GITIGNORED_CI_FILES})
    write(project, {".git/hooks/Jenkinsfile": _sample_ci_content("Jenkinsfile")})
    write(project, {rel: _sample_ci_content(rel) for rel in EXCLUDED_UNTRACKED_CI_FILES})

    excluded = {
        *EXCLUDED_VENDORED_DEP_CI_FILES,
        *EXCLUDED_UNTRACKED_CI_FILES,
        *(EXCLUDED_GITIGNORED_CI_FILES if with_git else ()),
        ".git/hooks/Jenkinsfile",
    }
    outside = tmp_path / "outside"
    write(outside, {"Jenkinsfile": _sample_ci_content("Jenkinsfile"),
                    "ci-dir/config.yml": _sample_ci_content("config.yml")})
    try:
        os.symlink(outside / "Jenkinsfile", project / "linked-Jenkinsfile")
        os.symlink(outside / "ci-dir", project / ".circleci-link")
        os.symlink(outside / "ci-dir", project / "services" / "linked-ci")
        excluded.update({"linked-Jenkinsfile", ".circleci-link/config.yml", "services/linked-ci/config.yml"})
    except OSError:
        if os.name != "nt":
            raise
    return project, excluded


def test_formats_register_and_linguist_catalog_cover_ci_manifests_and_dot_directories():
    from daodan.core import languages
    from daodan.formats import catalog as format_catalog, register as file_formats

    assert format_catalog.check(supported=languages.SUPPORTED_LANGUAGES) == []
    assert format_catalog.main(["check"]) == 0
    assert {"Jenkinsfile", "*.groovy"} <= file_formats.CRITERIA.keys()
    expected_ci_dot_dirs = {
        ".azure-pipelines", ".azuredevops", ".buildkite", ".builds", ".circleci", ".crow", ".forgejo",
        ".gitea", ".github", ".jenkins", ".semaphore", ".teamcity", ".tekton", ".woodpecker",
    }
    assert expected_ci_dot_dirs <= file_formats.READ_DOT_DIRECTORIES
    assert not ({".git", ".daodan"} & file_formats.READ_DOT_DIRECTORIES)


@pytest.mark.parametrize("service,paths", CI_VISIBILITY_MATRIX, ids=[s for s, _ in CI_VISIBILITY_MATRIX])
def test_ci_pipeline_pattern_matrix_matches_each_service_not_read(service: str, paths: tuple[str, ...]):
    assert paths, service
    expected = EXPECTED_CI_MANAGERS[service]
    for rel in paths:
        assert mercury_ci_files.unread_ci_file(rel), f"{service}: expected {rel!r} to match unread CI patterns"
        assert mercury_ci_files.matching_ci_managers(rel) == expected, f"{service}: wrong manager attribution on {rel!r}"


def test_ci_pipeline_patterns_exclude_read_pipelines_and_non_ci_files():
    for rel in (*READ_CI_PIPELINES, *NON_CI_FILES, "my-buildkite.yml.bak", "cloudbuild.yml.tmpl"):
        assert not mercury_ci_files.unread_ci_file(rel), f"unexpected unread CI match on {rel!r}"
        assert mercury_ci_files.matching_ci_managers(rel) == [], f"unexpected manager match on {rel!r}"
    for rel, expected in NESTED_UNREAD_PIPELINES_OF_READ_SYSTEMS:
        assert mercury_ci_files.matching_ci_managers(rel) == expected, f"unexpected manager match on {rel!r}"


@pytest.mark.parametrize("with_git", [False, True], ids=["without-git", "with-git"])
def test_ci_visibility_snapshot_inventory_and_model_evidence_with_and_without_git(tmp_path: Path, with_git: bool):
    from daodan.core import modules
    from daodan.core.delegated_tasks import commands as commands_task

    project, excluded = _build_ci_checkout(tmp_path, with_git=with_git)
    manifest = tmp_path / f"out-{with_git}" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    modules.ensure_graph(manifest)

    with open_snapshot(manifest) as store:
        inventoried = set(dict(store.iter_inventory()))
        headers = set(dict(store.iter_file_headers_only()))
    assert inventoried == headers

    expected_visible = (
        {rel for _, paths in CI_VISIBILITY_MATRIX for rel in paths}
        | set(READ_CI_PIPELINES)
        | set(NON_CI_FILES)
    )
    missing_inventory = expected_visible - inventoried
    assert not missing_inventory, f"with_git={with_git} missing from snapshot: {sorted(missing_inventory)}"
    leaked_inventory = excluded & inventoried
    assert not leaked_inventory, f"with_git={with_git} excluded paths leaked into snapshot: {sorted(leaked_inventory)}"

    given = commands_task.given(manifest)
    if with_git:
        assert given["evidence_partial"] is None
    else:
        assert given["evidence_partial"] is not None
    evidence_files = {rel for unit_files in given["evidence"].values() for rel in unit_files}
    expected_evidence = {rel for _, paths in CI_VISIBILITY_MATRIX for rel in paths} | set(READ_CI_PIPELINES)
    missing_evidence = expected_evidence - evidence_files
    assert not missing_evidence, f"with_git={with_git} missing from commands evidence: {sorted(missing_evidence)}"
    leaked_evidence = excluded & evidence_files
    assert not leaked_evidence, f"with_git={with_git} excluded paths leaked into evidence: {sorted(leaked_evidence)}"


@pytest.mark.parametrize("with_git", [False, True], ids=["without-git", "with-git"])
def test_ci_not_read_emits_once_per_unread_pipeline_without_false_positives_with_and_without_git(
    tmp_path: Path, with_git: bool
):
    from collections import Counter

    project, excluded = _build_ci_checkout(tmp_path, with_git=with_git)
    manifest = tmp_path / f"out-ci-{with_git}" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with open_snapshot(manifest) as store:
        ctx = premap.Context(manifest, store)
        out = mercury_ci_files.run(ctx)

    ci_gaps = [gap for gap in (out.get("gaps") or ()) if gap.get("kind") == "ci_not_read"]
    counts = Counter(gap["path"] for gap in ci_gaps)
    expected_unread = {rel for _, paths in CI_VISIBILITY_MATRIX for rel in paths}

    assert set(counts) == expected_unread, {
        "missing": sorted(expected_unread - set(counts)),
        "unexpected": sorted(set(counts) - expected_unread),
    }
    duplicates = {path: count for path, count in counts.items() if count != 1}
    assert not duplicates, f"expected exactly 1 ci_not_read per file, got: {duplicates}"
    assert not (set(READ_CI_PIPELINES) & set(counts))
    assert not (set(NON_CI_FILES) & set(counts))
    assert not (excluded & set(counts))


def test_teamcity_kotlin_dsl_does_not_pollute_non_kotlin_modules_premap_or_plan(tmp_path: Path):
    from daodan.core import modules
    from daodan.core.pipeline import plan as planning

    project, _ = _build_ci_checkout(tmp_path, with_git=False)
    write(project, {"app.py": "def main():\n    return 0\n"})
    manifest = tmp_path / "out-tc" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    modules.ensure_graph(manifest)
    graph = modules.load_graph(modules.graph_name(manifest))

    for module in graph["modules"]:
        assert "kotlin" not in (module.get("languages") or {}), module
        assert not any(t.get("tool") == "kotlin" for t in module.get("toolchains") or ()), module

    with open_snapshot(manifest) as store:
        headers = dict(store.iter_file_headers_only())
        assert headers[".teamcity/settings.kts"]["language"] is None
        assert headers["services/api/.teamcity/settings.kts"]["language"] is None
        ctx = premap.Context(manifest, store)
        coverage_gaps = premap._coverage(
            {"units": [{"kind": "python-project", "root": "."}, {"kind": "npm-package", "root": "services/api"}],
             "excluded": store.get("excluded") or []},
            ctx,
        )
        assert not [g for g in coverage_gaps if g.get("language") == "Kotlin"], coverage_gaps
        planned_ids = {node["id"] for node in planning.plan(planning.stored(store))["nodes"]}
    assert not ({"read_code:kotlin", "link_calls:scip-kotlin", "run_and_observe:jvm"} & planned_ids), planned_ids

    # A genuine Kotlin project checked out inside a host `.teamcity/work/...` folder keeps its Kotlin language.
    kt_checkout = write(tmp_path / ".teamcity" / "work" / "kt-shop", {
        "build.gradle.kts": 'plugins { kotlin("jvm") version "2.0.0" }\n',
        "src/Main.kt": "fun main() = println(1)\n",
    })
    kt_manifest = tmp_path / "out-kt" / "manifest.sqlite"
    snapshot.read_project(kt_checkout, kt_manifest)
    with open_snapshot(kt_manifest) as store:
        kt_headers = dict(store.iter_file_headers_only())
    assert kt_headers["src/Main.kt"]["language"] == "kotlin"
    assert kt_headers["build.gradle.kts"]["language"] == "kotlin"


def test_module_commands_exposes_teamcity_and_shared_root_unread_ci_across_monorepo_layouts(tmp_path: Path):
    from daodan.core import mcp_service
    from daodan.core.delegated_tasks import module_commands
    from daodan.core.snapshot_store import resolve_run_snapshot

    def _run_manifest(folder: Path, run_id: str) -> Path:
        service = mcp_service.MapService(folder)
        service.create_run(".", run_id, engine=False)
        run_dir = folder / f".daodan/map/runs/{run_id}"
        return resolve_run_snapshot(run_dir, json.loads((run_dir / "state.json").read_text(encoding="utf-8")))

    # 1. Single-module repository with `.teamcity/settings.kts` and `.jenkins/build.groovy`
    single = write(tmp_path / "single", {
        "pyproject.toml": '[project]\nname = "shop"\nversion = "0.1.0"\n',
        "app.py": "def main():\n    return 0\n",
        "Jenkinsfile": _sample_ci_content("Jenkinsfile"),
        ".jenkins/build.groovy": _sample_ci_content(".jenkins/build.groovy"),
        ".tekton/pipeline.yaml": _sample_ci_content(".tekton/pipeline.yaml"),
        ".teamcity/settings.kts": _sample_ci_content(".teamcity/settings.kts"),
    })
    with module_commands.prepared(_run_manifest(single, "r1")) as (given, proj):
        unit = given["modules"]["shop"]
        for rel in ("Jenkinsfile", ".jenkins/build.groovy", ".tekton/pipeline.yaml", ".teamcity/settings.kts"):
            assert rel in unit["text"], f"single-module missing {rel}"
            assert unit["readable"].get(rel) is True, f"single-module {rel} not whole-readable"
        blocks, notes = module_commands._requested(
            unit,
            [{"path": ".teamcity/settings.kts", "from": None, "to": None},
             {"path": ".jenkins/build.groovy", "from": None, "to": None}],
            proj.text,
        )
        assert notes == []
        assert "=== .teamcity/settings.kts ===" in blocks and 'buildType { name = "Test" }' in blocks
        assert "=== .jenkins/build.groovy ===" in blocks and "sh 'pytest'" in blocks

    # 2. Rootless monorepo (no root module) with new shared root CI folders
    rootless = write(tmp_path / "rootless", {
        "apps/api/pyproject.toml": '[project]\nname = "api"\nversion = "0.1.0"\n',
        "apps/api/main.py": "def serve():\n    return 0\n",
        "apps/web/deno.json": '{"name": "web", "version": "0.1.0"}\n',
        "apps/web/index.ts": "export const ok = 1;\n",
        "Jenkinsfile": _sample_ci_content("Jenkinsfile"),
        ".tekton/pipeline.yaml": _sample_ci_content(".tekton/pipeline.yaml"),
        ".circleci/config.yml": _sample_ci_content(".circleci/config.yml"),
        ".azure-pipelines/ci.yml": _sample_ci_content(".azure-pipelines/ci.yml"),
        "concourse-ci/pipeline.yml": _sample_ci_content("concourse-ci/pipeline.yml"),
        ".teamcity/settings.kts": _sample_ci_content(".teamcity/settings.kts"),
    })
    shared_ci = (
        "Jenkinsfile", ".tekton/pipeline.yaml", ".circleci/config.yml",
        ".azure-pipelines/ci.yml", "concourse-ci/pipeline.yml", ".teamcity/settings.kts",
    )
    with module_commands.prepared(_run_manifest(rootless, "r2")) as (given, _):
        for unit_name in ("api", "web"):
            unit = given["modules"][unit_name]
            for rel in shared_ci:
                assert rel in unit["text"], f"rootless {unit_name} missing {rel}"
                assert unit["readable"].get(rel) is True, f"rootless {unit_name} {rel} not readable"

    # 3. Workspace monorepo (root workspace owns root files; only child `"web"` is selected)
    workspace = write(tmp_path / "workspace", {
        "pyproject.toml": '[project]\nname = "monorepo"\nversion = "0.1.0"\n[tool.uv.workspace]\nmembers = ["apps/*"]\n',
        "apps/web/pyproject.toml": '[project]\nname = "web"\nversion = "0.1.0"\n',
        "apps/web/main.py": "def run():\n    return 0\n",
        "apps/other/pyproject.toml": '[project]\nname = "other"\nversion = "0.1.0"\n',
        "apps/other/main.py": "def other():\n    return 1\n",
        "apps/other/Jenkinsfile": _sample_ci_content("apps/other/Jenkinsfile"),
        "Jenkinsfile": _sample_ci_content("Jenkinsfile"),
        ".tekton/pipeline.yaml": _sample_ci_content(".tekton/pipeline.yaml"),
        ".teamcity/settings.kts": _sample_ci_content(".teamcity/settings.kts"),
    })
    with module_commands.prepared(_run_manifest(workspace, "r3"), units=["web"]) as (given, _):
        web = given["modules"]["web"]
        for rel in ("Jenkinsfile", ".tekton/pipeline.yaml", ".teamcity/settings.kts"):
            assert rel in web["text"], f"workspace web missing root {rel}"
            assert web["readable"].get(rel) is True, f"workspace web {rel} not readable"
        assert "apps/other/Jenkinsfile" not in web["readable"]


def test_other_ci_confines_scoped_targets_and_groovy_only_checkouts_are_reported(tmp_path: Path, monkeypatch):
    outside = write(tmp_path / "outside-secret", {
        "Jenkinsfile": _sample_ci_content("Jenkinsfile"),
        ".circleci/config.yml": _sample_ci_content(".circleci/config.yml"),
    })
    project = write(tmp_path / "confined", {"pyproject.toml": '[project]\nname = "shop"\nversion = "0.1.0"\n'})
    manifest = tmp_path / "out-conf" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    linked_available = False
    try:
        os.symlink(outside, project / "linked-sub")
        linked_available = True
    except OSError:
        if os.name != "nt":
            raise

    with open_snapshot(manifest) as store:
        ctx = premap.Context(manifest, store)
        for escaped in ("../outside-secret", *(["linked-sub"] if linked_available else [])):
            monkeypatch.setattr(ctx.inventory, "target", escaped)
            leaked = [gap["path"] for gap in mercury_ci_files._other_ci(ctx)]
            assert leaked == [], f"target={escaped!r} leaked {leaked}"

    groovy_only = write(tmp_path / "groovy-only", {".jenkins/build.groovy": _sample_ci_content(".jenkins/build.groovy")})
    groovy_manifest = tmp_path / "out-groovy" / "manifest.sqlite"
    snapshot.read_project(groovy_only, groovy_manifest)
    with open_snapshot(groovy_manifest) as store:
        assert dict(store.iter_inventory()) and ".jenkins/build.groovy" in dict(store.iter_inventory())
        g_ctx = premap.Context(groovy_manifest, store)
        out = mercury_ci_files.run(g_ctx)
    assert [g["path"] for g in out["gaps"] if g["kind"] == "ci_not_read"] == [".jenkins/build.groovy"]


def test_mercury_ci_files_cache_key_bump_invalidates_stale_premap_and_recomputes_ci_not_read(tmp_path: Path, monkeypatch):
    project = write(tmp_path / "proj", {
        "pyproject.toml": '[project]\nname = "shop"\nversion = "0.1.0"\n',
        "Jenkinsfile": _sample_ci_content("Jenkinsfile"),
        "plugins.txt": "git:5.0.0\n",
        "action.yml": "name: Local action\nruns:\n  using: composite\n  steps: []\n",
    })
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    sources = (premap.module_graph, mercury_ci_files, mercury_manifests)
    runs = 0

    def fake_runner(cmds, **_kwargs):
        nonlocal runs
        runs += 1
        return [{"returncode": 0, "stdout": "", "stderr": ""} for i in range(len(cmds))]

    monkeypatch.setattr(mercury_ci_files, "CACHE_KEYS", ("old-ci-patterns",))
    stale_record = premap.write(manifest, sources=sources, runner=fake_runner)
    stale_record["gaps"] = [{"kind": "ci_not_read", "path": "action.yml", "source": premap.label(mercury_ci_files),
                             "detail": "stale finding from old patterns"}]
    premap.path(manifest).write_text(json.dumps(stale_record), encoding="utf-8")
    assert premap.state(manifest, sources=sources, runner=fake_runner)["state"] == "fresh"

    monkeypatch.undo()
    assert premap.state(manifest, sources=sources, runner=fake_runner)["state"] == "stale"
    with pytest.raises(premap.Unavailable) as exc_info:
        premap.current(manifest, sources=sources, runner=fake_runner)
    assert exc_info.value.state == "stale"

    fresh_record = premap.write(manifest, sources=sources, runner=fake_runner)
    assert runs == 0
    assert premap.state(manifest, sources=sources, runner=fake_runner)["state"] == "fresh"
    assert [g["path"] for g in fresh_record["gaps"] if g["kind"] == "ci_not_read"] == ["Jenkinsfile"]
