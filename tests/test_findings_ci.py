"""What Daodan takes from a project's CI: the services and steps of each job, the suite each step belongs to, the
command each observer runs, and the system packages the jobs install. A test marked `xfail` asserts the correct
behaviour of a defect still open (its reason says which); once the defect is fixed it passes, the strict marker fails
the run, and the marker goes. A test whose name says `documents` pins today's behaviour where the correct one waits for
an owner's decision, named beside it.

The `real_kiri` tests run the project's code only in Daodan's Kiri on a Modal VM:

    modal run tests/modal_engine_pytest.py --smoke MODULE_RUNTIME --args "tests/test_findings_ci.py -q -rA -k real_kiri"

Each analysis there runs within `egress.analysis(..., allow_all_hosts=True)`, which answers «once» to each public host
for that analysis alone; the decisions are printed (`network_decisions`), and no host joins a preapproved list."""
from __future__ import annotations

import contextlib
import importlib
import json
import os
from pathlib import Path

import pytest

from daodan.core import container, container_runner, dynamic, egress, preparation, premap, snapshot
from daodan.core.dynamic import app, jvm
from daodan.core.premap import cmake, renovate
from daodan.core.snapshot_store import open_snapshot

NEEDS_KIRI = pytest.mark.skipif(os.environ.get("DAODAN_MODULE_RUNTIME_SMOKE") != "1",
                                reason="requires Kiri in a Modal VM")
PYTEST = {"runner": "pytest", "root": ".", "declared_in": "pyproject.toml"}


def workflows(*documents: tuple[str, dict], tests=()) -> tuple[dict, list[dict]]:
    """The facts and gaps of the CI reader for documents as `workflow_linux.mjs` annotates them."""
    stdout = "".join(f"{rel}\n{json.dumps(doc)}\n" for rel, doc in documents)
    return renovate._workflows({"returncode": 0, "stdout": stdout, "stderr": ""}, lambda _: None, list(tests))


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


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A GitLab job that runs `cd <folder>` before its tests is read from the repository root, so every suite is bound "
    "to the first job whose folder contains it, and its setup runs in the wrong folder (F3, R3-26)"))
def test_a_gitlab_cd_binds_each_suite_to_its_own_job():
    """`api-test` runs `cd api`, `pip install -r requirements.txt`, `pytest`; `worker-test` the same in `worker`.
    Correct: the worker suite's test step is in `worker-test`."""
    doc = {job: {"script": [f"cd {folder}", "pip install -r requirements.txt", "pytest"]}
           for job, folder in (("api-test", "api"), ("worker-test", "worker"))}
    facts, _ = workflows((".gitlab-ci.yml", doc), tests=TWO_SUITES)
    assert bound(facts).get("worker/pyproject.toml", "").startswith(".gitlab-ci.yml#worker-test"), {
        "bound": bound(facts), "prepares": facts.get("prepares")}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A GitHub job that runs `cd <folder> && pytest` without `working-directory` is read from the repository root, so "
    "every suite is bound to the first job (F3, R3-26)"))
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


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "The JVM observer takes the first CI Gradle command, `./gradlew assembleDebug` (a build), as its test command, "
    "ahead of the CI's `./gradlew test` (F3, R1-4)"))
def test_an_android_assemble_is_not_the_gradle_test_command():
    """`android.yml` runs `./gradlew assembleDebug`, `ci.yml` runs `./gradlew test` (Renovate lists them in glob order).
    Correct: the JVM observer's run for `.` does not run `assembleDebug`."""
    facts, plan = jvm_run(((".github/workflows/android.yml", job("./gradlew assembleDebug")),
                           (".github/workflows/ci.yml", job("./gradlew test"))), "gradle-project", "gradlew")
    [run] = plan["runs"]
    assert "assembleDebug" not in run["argv"], {"run": run, "ci_tests": [(t["argv"], t["declared_in"])
                                                                        for t in facts.get("tests", [])]}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "The JVM observer runs a CI `mvn package -DskipTests` as the command that should observe the tests (F3, R1-4)"))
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
    """The real pre-map of the project above: Renovate with `workflow_linux.mjs` and CMake's configure, in Kiri."""
    base = tmp_path_factory.mktemp("ci-packages")
    project, manifest = write(base / "proj", FILES), base / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with egress.analysis(str(project), allow_all_hosts=True):
        try:
            record = premap.write(manifest, sources=(premap.module_graph, premap.requirements, premap.python_tests,
                                                      renovate, cmake), runner=container_runner.runner(manifest))
        finally:
            print("network_decisions", egress.answered(str(project)), flush=True)
    return {"base": base, "project": project, "record": record}


def steps_of(record: dict, workflow: str) -> list[dict]:
    return [s for s in record.get("ci_steps") or () if workflow in s.get("declared_in", "")]


@NEEDS_KIRI
@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "An `apt-get install` that follows a step adding its APT repository is lifted to the start of the preparation, "
    "while the repository step runs after the restore, so the package cannot be found (F2, R2-4)"))
def test_real_kiri_an_install_after_a_repository_step_keeps_its_place_in_the_job(pre):
    """Job `api`: one step adds Chrome's repository (`curl | gpg`, `echo deb | tee`), the next installs
    `google-chrome-stable`. Correct: the install keeps its place after the repository step, or it is a gap with the
    cause; it is not `packages` to install ahead of a `run` step that adds the repository."""
    steps = steps_of(pre["record"], "api.yml")
    lifted = [s for s in steps if "google-chrome-stable" in (s.get("packages") or ()) and not s.get("cause")]
    after = [s for s in steps if s.get("run") and "dl.google.com" in s["run"]]
    assert not (lifted and after), {"lifted": lifted, "repository_step_run_after_restore": after}


@NEEDS_KIRI
@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A CI job on `ubuntu-20.04` has its APT packages offered for installation on the image's Ubuntu 24.04, with no "
    "cause naming the job's release (F2, R3-24)"))
def test_real_kiri_a_job_on_another_ubuntu_release_is_not_installed_on_the_image_s_release(pre):
    """Job `legacy`: `runs-on: ubuntu-20.04`, `apt-get install -y python3.8-dev`. Correct: the evaluator does not
    take a job of another release as runnable on the image; its step has a cause (the release), not `packages`."""
    steps = steps_of(pre["record"], "legacy.yml")
    assert not [s for s in steps if "python3.8-dev" in (s.get("packages") or ()) and not s.get("cause")], steps


@NEEDS_KIRI
@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "Step 7 runs the install of a CI job of `ubuntu-20.04` on the image's Ubuntu 24.04, and nothing it reports names "
    "the job's release: no cause on the step, no gap of the run (F2, R3-24)"))
def test_real_kiri_a_job_of_another_ubuntu_release_ends_with_a_cause_naming_its_release(pre, tmp_path):
    """The `legacy` suite's CI steps as step 7 takes them (`dynamic.ci_steps`), run as it runs them (`container.beside`
    and `run_in_container`). Correct: a gap or a cause names the job's release (20.04), whether the step is held back
    or fails. An exit 0 is no proof: APT exits 0 there without installing the package (see the test below)."""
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
    assert "20.04" in json.dumps(told), {"steps": given["steps"], "told": told, "stepped": stepped,
                                         "result": {k: result.get(k) for k in ("state", "exit_code", "cause")},
                                         "prepare_log": log}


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
    return {"planned": planned, "seen": seen, "prepare_log": tail(out / "prepare.log")}


@NEEDS_KIRI
@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "One module's CI package that APT cannot install fails the whole step-7 run, so another module with no CI never "
    "starts and has no row (F2, R2-4 and R3-24)"))
def test_real_kiri_one_module_s_ci_package_does_not_stop_another_module(two_modules):
    """`app.plan` and `app.observe` of `api` and `web` in one run. Correct: the failed install is an outcome of the
    step of `api` (`ci_step_failed`), the run is `ran`, and `web` is `ready`."""
    seen = two_modules["seen"]
    state = {**{k: seen.get(k) for k in ("state", "cause", "apps", "gaps")},
             "beside_steps": two_modules["planned"]["beside"]["steps"], "prepare_log": two_modules["prepare_log"]}
    assert seen.get("state") == "ran", state
    assert [one["state"] for one in seen["apps"] if one["root"] == "web"] == ["ready"], state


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
            {"kind": "model_failed", "path": "gtk", "source": "renovate@44.239.1", "detail": "extract failed."}]
    found = premap._prerequisites(record, gaps, {"cmake@4.4.5"})
    assert found[0]["kind"] == "model_failed" and found[0]["packages"] == ["libgtk-3-dev"], found
    assert found[0]["cause"] == "system prerequisites not applied" and "libgtk-3-dev" in found[0]["detail"], found
    assert found[1:] == gaps[1:], found


def test_an_offered_installation_and_a_source_s_own_cause_stay_as_they_are():
    """An APT install only offered (`optional`, the folder's choice) is no job's for the folder, and a cause the
    source gave stays: the packages are added beside it."""
    record = {"packages": [{"ecosystem": "apt", "name": "lcov", "root": ".", "declared_in": f"{CI}#jobs.w",
                            "optional": True},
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
@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A CI step's `apt-get install` of a package absent from Ubuntu 24.04 (`python3.8-dev`) is recorded as exited 0 "
    "although the package is not installed (F2, R4-kiri2-1)"))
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
    assert installed or result.get("exit_code") not in (0, None) or "python3.8-dev" in str(result.get("cause")), {
        "result": {k: result.get(k) for k in ("state", "exit_code", "cause")}, "steps": said.ci_steps,
        "prepare_log": log}


# ------------------------------------------------------------------------ what the CI reader keeps of a job

CI = ".github/workflows/ci.yml"


def ubuntu(*steps, **more) -> dict:
    """A job on a resolved Ubuntu runner, its steps (a `run` text, or a step) resolved too."""
    return {"runs-on": "ubuntu-latest", "daodanUbuntu": True, **more,
            "steps": [{"daodanUbuntu": True, **(step if isinstance(step, dict) else {"run": step})} for step in steps]}


def planned(facts: dict, tests=(PYTEST,)) -> dict:
    """The default steps and the gaps of the plan of `tests`, from the reader's `facts`."""
    return dynamic.ci_steps({"tests": list(tests), **facts}, list(tests))


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A GitHub job the evaluator leaves unresolved (`daodanUbuntu: null`, here a `container:` job) loses its test "
    "command and its image build with no gap (F3, C01.1, R2-A.1)"))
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


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "The test command of a GitLab job guarded by `rules: [{if: ...}]` is dropped from the pre-map with no gap (F3, "
    "C01.1, R1-B.1)"))
def test_the_test_command_of_a_gitlab_job_with_rules_is_kept_or_told():
    """Job `test` with `rules` runs `cargo test --workspace`. Correct: the command is a `tests` entry, or a gap names
    the job."""
    doc = {"test": {"rules": [{"if": "$CI_PIPELINE_SOURCE == 'merge_request_event'"}],
                    "script": ["cargo test --workspace"]}}
    facts, gaps = workflows((".gitlab-ci.yml", doc))
    told = [gap for gap in gaps if gap.get("path", "").startswith(".gitlab-ci.yml#test") or "cargo test" in
            json.dumps(gap)]
    assert facts.get("tests") or told, {"facts": facts, "gaps": gaps}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "When two jobs run the same suite, the first in the file binds it and the installs of the other are neither "
    "bound, offered nor told (C03.3, R2-A.4)"))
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
    facts, gaps = workflows((renovate.GITLAB, doc), tests=[PYTEST])
    told = [gap for gap in gaps if gap["path"] == f"{renovate.GITLAB}#check" and "libpq-dev" in gap["detail"]]
    assert told and told[0]["kind"] == "model_partial", gaps


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A guarded job that reruns a suite another job already binds gives every run of the suite a `ci_step_not_run` "
    "gap saying its test step «does not run before the tests», which is false (R4-V1.N1)"))
def test_a_guarded_job_rerunning_a_bound_suite_gives_no_false_gap():
    """Job `check` runs `pytest`; job `nightly`, under `if: github.event_name == 'schedule'` (unresolved), runs it
    again. Correct: no gap calls the nightly test step a step before the tests."""
    doc = {"jobs": {"check": ubuntu("pytest"),
                    "nightly": {"daodanUbuntu": None, "if": "github.event_name == 'schedule'",
                                "steps": [{"daodanUbuntu": None, "run": "pytest"}]}}}
    facts = renovate._ci_steps(CI, doc, [PYTEST], lambda _: None, set())
    plan = dynamic.ci_steps({"ci_steps": facts}, [PYTEST])
    false = [gap for gap in plan["gaps"] if "jobs.nightly" in gap["path"] and "does not run before the tests" in
             gap["detail"]]
    assert not false, plan["gaps"]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "An unlinked `npm ci` written after `cd frontend` in the same step is offered to run in the repository root: "
    "the `cd` before it is ignored (C08.5, R1-A.6)"))
def test_an_offered_install_after_a_cd_runs_in_that_folder():
    """One step: `cd frontend`, `npm ci`, `./check`; no suite. Correct: `npm ci` is offered in `frontend`, or not
    offered."""
    facts, _ = workflows((CI, {"jobs": {"check": ubuntu("cd frontend\nnpm ci\n./check")}}))
    offered = [step.get("cwd") for step in facts.get("ci_steps", ()) if step.get("run") == "npm ci"]
    assert offered in ([], ["frontend"]), facts.get("ci_steps")


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A command that installs the test runner (`conda install -y pytest`, `pipx install pytest`, `pip3.11 install "
    "pytest`) is taken for the job's test step, so the real test step and the setup between them are lost (C03.4, "
    "R1-A.7, R1-C.8, R1-B.7)"))
@pytest.mark.parametrize("install", ["conda install -y pytest", "pipx install pytest", "pip3.11 install pytest"],
                         ids=["conda", "pipx", "versioned-pip"])
def test_an_install_of_the_runner_is_not_the_test_step(install):
    """The install, `sudo apt-get install -y jq`, then `pytest`. Correct: the test step is `steps.2` and `jq` is a
    default step of the suite."""
    facts, _ = workflows((CI, {"jobs": {"check": ubuntu(install, "sudo apt-get install -y jq", "pytest")}}),
                         tests=[PYTEST])
    tested = [step["declared_in"] for step in facts.get("ci_steps", ()) if step.get("test")]
    plan = planned(facts)
    assert tested == [f"{CI}#jobs.check.steps.2"] and any(step.get("packages") == ["jq"] for step in plan["steps"]), {
        "test_steps": tested, "plan": plan}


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


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A CI step declares a suite only when its first word is the runner: `python -m pytest`, `uv run pytest`, `npx "
    "jest` and the like declare none, and the job's installs fall to optional offers with no gap (C03.4, R4-H1.1)"))
@pytest.mark.parametrize("script,runner", [
    ("python -m pytest", "pytest"), ("uv run pytest", "pytest"), ("poetry run pytest", "pytest"),
    ("coverage run -m pytest", "pytest"), ("python -m unittest discover", "unittest"), ("npx jest --ci", "jest"),
    ("npx playwright test", "playwright")])
def test_a_runner_started_through_another_program_declares_its_suite(script, runner):
    """The same job, its test step starting the runner through another program. Correct: as with the bare runner."""
    facts = runner_job(script)
    assert [test["runner"] for test in facts.get("tests", ())] == [runner] and installs(facts) == [(None, True)], {
        "tests": facts.get("tests"), "ci_steps": facts.get("ci_steps")}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A local action whose folder is named `setup` (`./.github/actions/setup`) is taken for a toolchain's setup action "
    "and dropped with no cause, so what it does never runs and nothing says so (C08.7, R1-A.8)"))
def test_a_local_setup_action_is_told():
    """`uses: ./.github/actions/setup`, then `pytest`. Correct: a gap names the step."""
    facts, gaps = workflows((CI, {"jobs": {"check": ubuntu({"uses": "./.github/actions/setup"}, "pytest")}}),
                            tests=[PYTEST])
    plan = planned(facts)
    assert [gap for gap in gaps + plan["gaps"] if gap.get("path") == f"{CI}#jobs.check.steps.0"], {
        "gaps": gaps, "plan": plan}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A failure of the workflow evaluator (its module not found) is reported as «Renovate's YAML library does not read "
    "it», with Node's version line as the cause (C08.10, R2-C.10)"))
def test_an_evaluator_failure_is_told_as_such():
    """The evaluator's stderr says `ERR_MODULE_NOT_FOUND`, then Node's version. Correct: the gap names that error, not
    the YAML library."""
    err = (f"{CI}: Error [ERR_MODULE_NOT_FOUND]: Cannot find module '/daodan/state/in/expressions/dist/index.js'\n"
           f"{CI}: Node.js v24.22.3\n")
    _, gaps = renovate._workflows({"returncode": 0, "stdout": f"{CI}\nnull\n", "stderr": err}, lambda _: None, [])
    details = [gap["detail"] for gap in gaps]
    assert any("ERR_MODULE_NOT_FOUND" in detail and "YAML library" not in detail for detail in details), details


GITLAB_SUITES = [{"runner": "pytest", "root": ".", "declared_in": "pyproject.toml"},
                 {"runner": "jest", "root": ".", "declared_in": "package.json"}]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "The setup GitLab gives the second suite of a job is every line before its test line, the first suite's test "
    "line included, so preparing jest runs pytest (C03.6, R1-B.4)"))
def test_the_setup_of_a_second_gitlab_suite_does_not_run_the_first_suite():
    """Job `all`: `pip install -r requirements.txt`, `pytest`, `npm ci`, `jest`. Correct: no setup of jest runs
    `pytest`."""
    doc = {"all": {"script": ["pip install -r requirements.txt", "pytest", "npm ci", "jest"]}}
    facts = renovate._gitlab_steps(".gitlab-ci.yml", doc, GITLAB_SUITES, lambda _: None, set())
    wrong = [fact for fact in facts if fact.get("tests") == "package.json" and not fact.get("test")
             and "pytest" in str(fact.get("run", "")).splitlines()]
    assert not wrong, wrong


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "The setups of two suites of one GitLab job carry the same `declared_in` (the job's first line), so when both "
    "suites run, the second one's setup and its packages are dropped as a repeat (R1-E.5)"))
def test_the_second_suite_of_a_gitlab_job_keeps_its_setup():
    """Job `qa`: `pip install -r requirements.txt`, `pytest`, `apt install -y graphviz`, `jest`; both suites run.
    Correct: `graphviz` is a default step, or a gap names it."""
    doc = {"qa": {"script": ["pip install -r requirements.txt", "pytest", "apt install -y graphviz", "jest"]}}
    facts = renovate._gitlab_steps(".gitlab-ci.yml", doc, GITLAB_SUITES, lambda _: None, set())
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


def renovate_read(tmp_path: Path, files: dict, package_files: dict) -> dict:
    """What the reader keeps of a Renovate report with `package_files` for a project of `files`."""
    report = {"repositories": {"local": {"packageFiles": package_files}}}
    with context(tmp_path, files) as ctx:
        return renovate.read(ctx, renovate.commands(ctx), [{"returncode": 0, "stdout": json.dumps(report),
                                                            "stderr": ""}])


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A CI other than GitHub Actions and GitLab (here Travis) is not read and no gap says so, so its setup and test "
    "commands are silently missing (C08.11, R1-B.9)"))
def test_a_ci_daodan_does_not_read_is_told(tmp_path):
    """A project whose only CI is `.travis.yml`. Correct: a fact or a gap names it."""
    out = renovate_read(tmp_path, {"package.json": "{}\n", ".travis.yml": "script: npm test\n"}, {})
    assert ".travis.yml" in json.dumps([out.get("facts"), out.get("gaps")]), out


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "Without the Bash grammar the CI reader finds no setup and no test command in a GitLab job and says nothing, "
    "where `shell.package_script` gives `shell_grammar_unavailable` (C08.12, R1-B.12)"))
def test_a_missing_shell_grammar_is_told(monkeypatch):
    """The Bash grammar is unavailable; job `unit` installs ffmpeg and runs `pytest`. Correct: a gap says the grammar
    is missing, or names the job."""
    from daodan.core.languages import _treesitter
    monkeypatch.setattr(_treesitter, "get_parser", lambda _name: None)
    doc = {"unit": {"before_script": ["apt-get install -y ffmpeg"], "script": ["pytest"]}}
    facts, gaps = workflows((".gitlab-ci.yml", doc), tests=[PYTEST])
    assert [gap for gap in gaps if gap["kind"] == "shell_grammar_unavailable"
            or gap.get("path", "").startswith(".gitlab-ci.yml")], {"facts": facts, "gaps": gaps}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "`_applies` takes a step without the evaluator's `daodanUbuntu` mark as running on Ubuntu, a default for "
    "unannotated reports that the evaluator never writes (C07.2, R1-G.7)"))
def test_a_step_the_evaluator_did_not_mark_does_not_apply():
    """A step with no `daodanUbuntu`. Correct: like a step the evaluator left unresolved, it does not apply."""
    assert renovate._applies({"run": "pytest"}) is False


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A `container:` job's gap says «the Ubuntu job or step condition is unresolved» on its test step, naming neither "
    "the job's image, the real cause, nor the packages it installs, which are dropped (C01.3, R4-H1.4)"))
def test_the_gap_of_a_container_job_names_its_image_and_packages():
    """Job `check` in `container: python:3.12` installs `libpq-dev`, then runs `pytest`. Correct: a gap names the
    image, and `libpq-dev` is in a fact or a gap."""
    doc = {"jobs": {"check": {"runs-on": "ubuntu-latest", "container": "python:3.12", "daodanUbuntu": None, "steps": [
        {"run": "apt-get update && apt-get install -y libpq-dev"}, {"run": "pytest"}]}}}
    facts, gaps = workflows((CI, doc), tests=[PYTEST])
    plan = planned(facts)
    assert "python:3.12" in json.dumps(gaps + plan["gaps"]) and "libpq-dev" in json.dumps([facts, gaps, plan]), {
        "gaps": gaps + plan["gaps"], "ci_steps": facts.get("ci_steps")}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A CI test command with an unevaluated `${{ … }}` among its words is still declared as the suite's command, "
    "with the words the shell grammar makes of the expression (R3-C.1)"))
def test_a_test_command_with_a_ci_expression_is_not_declared_as_written():
    """`cargo test --target=${{ matrix.target }}`. Correct: the step declares no `tests` entry."""
    found = renovate._ci_tests(CI, {"jobs": {"build": ubuntu("cargo test --target=${{ matrix.target }}")}}, [],
                               lambda _: None, renovate._runners())
    assert found == []


TEST_THEN_INSTALL = {"jobs": {"check": ubuntu("ruff check .", "pytest", "sudo apt-get install -y pandoc")}}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "An installation written after the job's test step is in no fact and no gap: it is neither offered nor told "
    "(R3-C.8)"))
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


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A workflow variable whose value is a CI expression (`${{ secrets.GITHUB_TOKEN }}`) gives every setup step of the "
    "workflow a cause, even one that does not use it, so the suite runs without its dependencies (C08.8, R3-C.5)"))
def test_a_secret_variable_does_not_stop_a_step_that_does_not_use_it():
    """Workflow `env: {GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}}`; `pip install -r requirements.txt`, then `pytest`.
    Correct: the install is a default step, without the expression."""
    doc = {"env": {"GH_TOKEN": "${{ secrets.GITHUB_TOKEN }}"},
           "jobs": {"check": ubuntu("pip install -r requirements.txt", "pytest")}}
    facts, _ = workflows((CI, doc), tests=[PYTEST])
    steps = planned(facts)["steps"]
    assert [step.get("run") for step in steps] == ["pip install -r requirements.txt"] and "${{" not in json.dumps(
        steps), {"steps": steps, "ci_steps": facts.get("ci_steps")}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A `pytest api/tests` step run from the repository root is taken to run every suite below the root, so the worker "
    "suite gets the api job's packages and the worker job's are lost with no gap (C03.3, R3-C.9)"))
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
    return premap.join([{"source": premap.label(renovate), "rank": renovate.RANK, "facts": facts},
                        {"source": premap.label(tool), "rank": tool.RANK, "facts": {"tests": [entry]}}])


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "When the pre-map joins a CI test command with a build tool's own entry for the same suite, the joined entry "
    "keeps the tool's `declared_in`, so the CI steps bound to the step no longer reach the suite and a false "
    "`tests_not_in_ci` gap says the CI does not run it (F3, C03.1, R2-C.1)"))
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


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A CI step whose link to its suite the pre-map's join lost counts as the root folder's: the Rust job's APT install "
    "is preselected for the root's start and not for `cargo test` in `src-tauri` (C03.1, R3-C.4)"))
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


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "Joining tox's own test command with the CI's keeps tox's command under the label `source: ci`, so a command the "
    "CI never runs is shown as the CI's (C03.1, R4-V3.N1)"))
def test_a_joined_suite_is_the_ci_s_only_with_the_ci_s_command():
    """CI runs `tox -e py311,lint`; tox states `tox run -e py313` for the same slot. Correct: an entry whose source is
    `ci` has the CI's command."""
    tox = {"source": "tox@1", "rank": "model", "facts": {"tests": [
        {"root": ".", "runner": "tox", "argv": ["tox", "run", "-e", "py313"], "declared_in": "tox.ini#testenv",
         "args": []}]}}
    ci = {"source": "renovate@1", "rank": "reader", "facts": {"tests": [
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


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "The Python version a workflow gives `actions/setup-python` is kept as a `github-actions` package named `python`, "
    "not as a toolchain, so the run does not install that Python (C08.9, R1-G.5)"))
def test_a_python_version_given_to_setup_python_is_a_toolchain(tmp_path):
    """Renovate's report gives the workflow's `python` dependency, version 3.9, as a `uses-with` input. Correct: a
    python 3.9 toolchain."""
    # The `uses-with` form is the one Renovate's table documents for Bun's setup action; that Renovate 44.239.1 gives
    # setup-python's the same form is this finding's premise, not checked here.
    out = renovate_read(tmp_path, {"main.py": "x = 1\n"}, {"github-actions": [{
        "packageFile": CI, "deps": [{"depName": "python", "currentValue": "3.9", "depType": "uses-with"}]}]})
    toolchains = out["facts"].get("toolchains") or []
    assert ("python", "3.9") in [(one.get("tool"), one.get("version")) for one in toolchains], out["facts"]


def test_a_ci_gap_of_what_a_job_runs_leaves_the_security_coverage_whole():
    """A `model_partial` of a CI file (a job's services or tests, an installation) says what the job runs, and hides no
    dependency: the security report stays whole. The same kind on a manifest still makes it partial."""
    from daodan.security.coverage import coverage_gaps
    source = f"{renovate.NAME}@{renovate.VERSION}"
    gaps = [{"kind": "model_partial", "source": source, "path": f"{renovate.WORKFLOWS}/ci.yml#jobs.test.services.db"},
            {"kind": "model_partial", "source": source, "path": f"{renovate.GITLAB}#test.services.0"},
            {"kind": "model_partial", "source": source, "path": "package.json"}]
    assert list(coverage_gaps({}, {"gaps": gaps})) == [{"kind": "model_partial", "path": "package.json", "source": source}]
