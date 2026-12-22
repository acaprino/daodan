"""What a project needs to run beyond its packages (a native library, an external executable, a data package), on
projects Daodan has never seen: where Daodan finds it (CI, wrapper, Dockerfile, README, script, model), whether step 7
installs it, and what the person is told when it is missing. A test marked `xfail` asserts the correct behaviour of a
defect still open (its reason says which); once the defect is fixed it passes, the strict marker fails the run, and
the marker goes.

The projects (each one a Git repository written here):

  a_ffmpeg       `ffmpeg` called with subprocess, declared only in the README (no CI)
  b1_zbar_ci     `libzbar.so.0` loaded with ctypes (pyzbar), `apt-get install libzbar0` in the CI, then `pytest`
  b2_zbar_make   as b1, the CI runs the tests with `make test`
  b3_zbar_docker as b1, the APT install only in the Dockerfile (no CI)
  c_nltk_script  NLTK's `stopwords` data, downloaded by `scripts/fetch_data.sh`, which the README cites
  c2_nltk_ci     as c, the CI runs `python -m nltk.downloader stopwords` before `pytest`
  local_fixture  a documented script that creates test data in the project's isolated copy
  d_zbar_desktop a Tk desktop app importing pyzbar, with a native dependency absent from the linkage scan
  d_enchant_desktop a Tk desktop app using the spelling library through pyenchant

The project's code runs only in Daodan's Kiri on a Modal VM, the pre-map and the Python observer as the product runs
them:

    modal run tests/modal_engine_pytest.py --smoke MODULE_RUNTIME --args "tests/test_findings_requirements.py -q -rA"

Each analysis there runs within `egress.analysis(..., allow_all_hosts=True)`, which answers «once» to each public host
for that analysis alone; the decisions are printed (`network_decisions`), and no host joins a preapproved list."""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest

from daodan.core import container, container_runner, dynamic, egress, modules, premap, snapshot
from daodan.core.delegated_tasks import commands
from daodan.core.dynamic import app, python

NEEDS_KIRI = pytest.mark.skipif(os.environ.get("DAODAN_MODULE_RUNTIME_SMOKE") != "1",
                                reason="requires Kiri in a Modal VM")
pytestmark = NEEDS_KIRI

PYTEST_INI = "[pytest]\npythonpath = .\n"
ZBAR_TEST = ("def test_zbar_loads():\n    from pyzbar import pyzbar\n"
             "    assert pyzbar.decode((bytes(100), 10, 10)) == []\n")
NLTK_CODE = "from nltk.corpus import stopwords\n\n\ndef stop():\n    return set(stopwords.words('english'))\n"
NLTK_TEST = "from text import stop\n\n\ndef test_stop():\n    assert 'the' in stop()\n"
NLTK_README = ("# wordy\n\nBefore running anything, fetch the NLTK corpora the app needs:\n\n"
               "    sh scripts/fetch_data.sh\n\nThen run the tests with `pytest`.\n")
ZBAR_CI = """name: ci
on: [push]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: sudo apt-get update && sudo apt-get install -y libzbar0
      - run: pip install -r requirements.txt
      - run: {test}
"""
README_FFMPEG = ("# clipper\n\nCuts video clips.\n\n## Requirements\n\nclipper calls FFmpeg, which must be on PATH. "
                 "On Ubuntu:\n\n    sudo apt-get install ffmpeg\n\nRun the tests with `pytest`.\n")
FFMPEG_FILES = {
    "requirements.txt": "pytest\n",
    "pytest.ini": PYTEST_INI,
    "media.py": ("import subprocess\n\n\ndef version():\n    out = subprocess.run(['ffmpeg', '-version'], "
                 "capture_output=True, text=True, check=True)\n    return out.stdout.splitlines()[0]\n"),
    "tests/test_media.py": "from media import version\n\n\ndef test_version():\n    assert version().startswith('ffmpeg')\n",
}
ZBAR_FILES = {"requirements.txt": "pyzbar==0.1.9\npytest\n", "pytest.ini": PYTEST_INI, "tests/test_scan.py": ZBAR_TEST,
              "README.md": "# scanner\n\nDecodes barcodes with zbar.\n"}
NLTK_FILES = {"requirements.txt": "nltk==3.9.1\npytest\n", "pytest.ini": PYTEST_INI, "text.py": NLTK_CODE,
              "tests/test_text.py": NLTK_TEST, "README.md": NLTK_README,
              "scripts/fetch_data.sh": "#!/bin/sh\nset -e\npython -m nltk.downloader stopwords\n"}

PROJECTS = {
    "a_ffmpeg": {**FFMPEG_FILES, "README.md": README_FFMPEG},
    "b1_zbar_ci": {**ZBAR_FILES, ".github/workflows/ci.yml": ZBAR_CI.format(test="pytest -q")},
    "b2_zbar_make": {**ZBAR_FILES, ".github/workflows/ci.yml": ZBAR_CI.format(test="make test"),
                     "Makefile": "test:\n\tpytest -q\n"},
    "b3_zbar_docker": {**ZBAR_FILES, "Dockerfile": (
        "FROM python:3.12-slim\nRUN apt-get update && apt-get install -y --no-install-recommends libzbar0\n"
        "WORKDIR /app\nCOPY . /app\nRUN pip install -r requirements.txt\nCMD [\"pytest\", \"-q\"]\n")},
    "c_nltk_script": dict(NLTK_FILES),
    "local_fixture": {"requirements.txt": "pytest\n", "README.md": "# Setup\n\n```sh\nbash fixtures/create.sh\n```\n",
                      "fixtures/create.sh": "echo prepared > fixture.txt\n",
                      "test_fixture.py": ("from pathlib import Path\n\ndef test_ready():\n"
                                          "    assert Path('fixture.txt').read_text().strip() == 'prepared'\n")},
    "c2_nltk_ci": {**NLTK_FILES, ".github/workflows/ci.yml": """name: ci
on: [push]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt
      - run: python -m nltk.downloader stopwords
      - run: pytest -q
"""},
    "d_enchant_desktop": {"requirements.txt": "pyenchant==3.2.2\n", "README.md": "# Spell\n\nRun `python app.py`.\n",
                          "app.py": ("import tkinter as tk\nimport enchant\n\nroot = tk.Tk()\n"
                                     "root.title('Spelling')\ntk.Label(root, text=str(enchant.list_languages())).pack()\n"
                                     "root.mainloop()\n")},
    "d_zbar_desktop": {"requirements.txt": "pyzbar==0.1.9\n", "README.md": "# scanner\n\nRun `python app.py`.\n",
                       "app.py": ("import tkinter as tk\nfrom pyzbar import pyzbar\n\nroot = tk.Tk()\n"
                                  "root.title('Scanner')\ntk.Label(root, text='zbar %s' % pyzbar.ZBarSymbol.QRCODE)"
                                  ".pack()\nroot.mainloop()\n")},
}


def repository(base: Path, name: str) -> Path:
    project = base / name
    for rel, text in PROJECTS[name].items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    git = ["git", "-c", "user.email=findings@example.invalid", "-c", "user.name=findings", "-c", "init.defaultBranch=main"]
    for argv in ([*git, "init", "-q"], [*git, "add", "-A"], [*git, "commit", "-qm", "init"]):
        subprocess.run(argv, cwd=project, check=True, timeout=60)
    return project


def apt(steps) -> list:
    return sorted({name for step in steps or () for name in step.get("packages") or ()})


def discover(base: Path, name: str) -> dict:
    """Discovery as the product makes it before step 7: snapshot, pre-map in Kiri, graph, and the default test context
    (`dynamic._test_context`) and offered CI steps (`dynamic.variables_of`) of each run the Python observer plans."""
    project = repository(base, name)
    manifest = base / f"{name}-map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with egress.analysis(str(project), allow_all_hosts=True):
        try:
            record = premap.write(manifest, runner=container_runner.runner(manifest))
        finally:
            print("network_decisions", name, egress.answered(str(project)), flush=True)
    modules.sync_with_premap(manifest, record)
    planned = python.plan(record, sorted(PROJECTS[name]), lambda rel: PROJECTS[name].get(rel, ""))
    defaults = []
    for run in planned["runs"]:
        context, gaps = dynamic._test_context(record, project, run, None, {}, {})
        bundle = dynamic.variables_of(record, project, "tests", run["root"], run["runner"],
                                      declared_in=run.get("declared_in"))
        defaults.append({"steps": context["steps"], "gaps": gaps, "offered": bundle["ci_steps"]})
    return {"name": name, "project": project, "record": record, "python_plan": planned, "defaults": defaults,
            "found_prepares": commands.declared(record).get("prepares", [])}


def observe(base: Path, found: dict, choices=None) -> dict:
    """The Python observer in Kiri with the default steps, unless the test explicitly selects an offer."""
    project, record, planned = found["project"], found["record"], found["python_plan"]
    if not planned["runs"]:
        return {"state": "no_runs", "plan_gaps": planned.get("gaps")}
    context, _ = dynamic._test_context(record, project, planned["runs"][0], choices, {}, {})
    out = base / f"{found['name']}-observed"
    with egress.analysis(str(project), allow_all_hosts=True):
        try:
            with container.beside([], {}, context["steps"]) as said:
                result = python.observe(project, planned, out)
        finally:
            print("network_decisions", found["name"], egress.answered(str(project)), flush=True)
    logs = {log.name: log.read_text(errors="replace")[-1200:] for log in sorted(out.rglob("*.log"))
            if log.name.startswith(("tests-", "prepare", "execute"))}
    return {"state": result.get("state"), "cause": result.get("cause"), "runs": result.get("runs"),
            "gaps": result.get("gaps"), "ci_steps": said.ci_steps, "steps_given": context["steps"], "logs": logs}


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    base = tmp_path_factory.mktemp("requirements")
    found, errors = {}, {}
    for name in ("a_ffmpeg", "b1_zbar_ci", "b2_zbar_make", "b3_zbar_docker", "c_nltk_script", "c2_nltk_ci"):
        try:
            found[name] = discover(base, name)
        except Exception as error:  # noqa: BLE001 - one project's failure is that project's tests' setup failure
            errors[name] = repr(error)
    for name in ("a_ffmpeg", "b1_zbar_ci", "c_nltk_script", "c2_nltk_ci"):
        if name in found:
            try:
                found[name]["observed"] = observe(base, found[name])
            except Exception as error:  # noqa: BLE001 - as above
                errors[f"{name}.observe"] = repr(error)
    return {"found": found, "errors": errors}


def need(world, name: str, observed: bool = False) -> dict:
    if name not in world["found"]:
        pytest.fail(f"setup: discovery of {name} failed: {world['errors'].get(name)}")
    if observed and "observed" not in world["found"][name]:
        pytest.fail(f"setup: the observer did not run on {name}: {world['errors'].get(name + '.observe')}")
    return world["found"][name]


def test_real_kiri_a_ci_apt_install_linked_to_pytest_is_installed_and_the_suite_passes(world):
    """Control (b1_zbar_ci): the CI installs `libzbar0` with APT, then runs `pytest`. The pre-map links the step to the
    suite, the default plan takes it, Kiri installs it, and the test that loads zbar with ctypes passes: the mechanism
    that installs Tesseract for NormCap carries to another library declared the same way."""
    found = need(world, "b1_zbar_ci", observed=True)
    assert apt(step for d in found["defaults"] for step in d["steps"]) == ["libzbar0"], found["defaults"]
    seen = found["observed"]
    assert seen.get("runs") and seen["runs"][0].get("exit_code") == 0, seen


def test_real_kiri_a_ci_apt_install_behind_a_make_wrapper_is_preselected_for_the_suite_or_told(world):
    """b2_zbar_make: the CI of b1, with the tests run by `make test`. Correct: the APT install of the job that runs the
    tests holds for the suite the pre-map finds (pytest), as in b1, or a gap names the package and the job: behind a
    common wrapper (make, tox, nox, poe, just), as NormCap's `uv run poe cicd-check`, the default test otherwise fails
    for the missing library with no word (F2, R4-GEN-2)."""
    found = need(world, "b2_zbar_make")
    default = apt(step for d in found["defaults"] for step in d["steps"])
    offered = [(s.get("packages"), s.get("preselected"), s.get("declared_in"))
               for d in found["defaults"] for s in d["offered"]]
    told = [g for g in found["record"].get("gaps") or () if "libzbar0" in json.dumps(g) and "jobs.test" in json.dumps(g)]
    assert default == ["libzbar0"] or told, {"default": default, "offered": offered, "told": told}


def test_real_kiri_an_apt_install_declared_only_in_the_dockerfile_reaches_the_plan(world):
    """b3_zbar_docker: the only declaration of `libzbar0` is a `RUN apt-get install` of the Dockerfile. Correct: Daodan
    finds it and offers it, at least as a proposed installation (as it does for a CI step not linked to the suite)."""
    found = need(world, "b3_zbar_docker")
    assert "libzbar0" not in apt(s for d in found["defaults"] for s in d["steps"])
    offered = apt(s for d in found["defaults"] for s in d["offered"])
    declared = sorted({word for p in found["found_prepares"] for word in p.get("argv", [])[2:]
                       if p.get("argv", [])[:2] == ["apt-get", "install"]})
    assert "libzbar0" in offered or "libzbar0" in declared, {"offered": offered, "found": found["found_prepares"],
                                                             "packages": found["record"].get("packages")}


def test_real_kiri_a_red_test_for_an_executable_named_only_in_the_readme_names_it(world):
    """Control (a_ffmpeg): `ffmpeg` is declared only in the README, so without the model Daodan installs nothing; the
    red test reaches the person with a cause that names the missing executable."""
    found = need(world, "a_ffmpeg", observed=True)
    assert not found["found_prepares"], found["found_prepares"]
    seen = found["observed"]
    assert "ffmpeg" in json.dumps([seen.get("gaps"), seen.get("runs")]), seen


def test_real_kiri_a_data_package_in_a_script_cited_by_the_readme_is_offered(world):
    """c_nltk_script: the `stopwords` data come from `scripts/fetch_data.sh`, which the README cites. Correct: Daodan
    finds the script (a project file that writes a command) and the person sees at least a proposed preparation."""
    found = need(world, "c_nltk_script")
    offered = [s for d in found["defaults"] for s in d["offered"]]
    assert offered or found["found_prepares"], {"defaults": found["defaults"],
                                                "observed": (found.get("observed") or {}).get("gaps")}


def test_real_kiri_a_chosen_documented_script_prepares_only_the_copy(tmp_path):
    found = discover(tmp_path, "local_fixture")
    [run] = found["python_plan"]["runs"]
    [step] = found["record"]["ci_steps"]
    assert not found["defaults"][0]["steps"] and step["optional"]
    choices = [{"kind": "tests", "root": run["root"], "runner": run["runner"], "declared_in": run.get("declared_in"),
                "ci_steps": [step["declared_in"]]}]
    seen = observe(tmp_path, found, choices)
    assert seen["steps_given"] and seen["runs"] and seen["runs"][0].get("exit_code") == 0, seen
    assert not (found["project"] / "fixture.txt").exists()


def test_real_kiri_a_data_download_in_ci_before_pytest_is_replayed_and_the_suite_passes(world):
    """c2_nltk_ci: the CI runs `python -m nltk.downloader stopwords` before `pytest`. Correct: the step is linked to the
    suite, taken by default, run in the preparation (its network allowed once) with the module's Python, and the data
    are there for the tests, which pass."""
    found = need(world, "c2_nltk_ci", observed=True)
    default = [s for d in found["defaults"] for s in d["steps"]]
    if not any("nltk.downloader" in (s.get("run") or "") for s in default):
        pytest.fail(f"setup: the download step is not in the default plan: {default}")
    seen = found["observed"]
    assert seen.get("runs") and seen["runs"][0].get("exit_code") == 0, seen


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "The README reader offers the cited local script independently. Model validation still lacks a way to "
    "bind a proposal to that exact, content-checked offer and rejects arbitrary downloads (F11, R4-GEN-3)."))
def test_real_kiri_a_model_proposal_for_a_data_package_survives_validation(world):
    """c_nltk_script, with a model's answer written here and true citations: `python -m nltk.downloader stopwords`
    citing the script, and `sh scripts/fetch_data.sh` citing the README. Correct: at least one reaches the person as a
    proposal (`merged`, not preselected)."""
    found = need(world, "c_nltk_script")
    base = {"kind": "prepares", "status": "added", "root": ".", "port": None, "surface": None, "runner": None}
    answer = {"commands": [
        {**base, "source": "project", "argv": ["python", "-m", "nltk.downloader", "stopwords"],
         "declared_in": "scripts/fetch_data.sh:3", "has": "python -m nltk.downloader stopwords", "rests_on": [],
         "why": "text.py reads the NLTK stopwords corpus"},
        {**base, "source": "project", "argv": ["sh", "scripts/fetch_data.sh"], "declared_in": "README.md:5",
         "has": "sh scripts/fetch_data.sh", "rests_on": [], "why": "the README says to fetch the corpora first"},
        {**base, "source": "proposal", "argv": ["python", "-m", "nltk.downloader", "stopwords"], "declared_in": None,
         "has": None, "rests_on": ["scripts/fetch_data.sh:3", "text.py:5"], "why": "text.py reads stopwords"},
    ], "gaps": []}
    kept, gaps = commands.check({"found": commands.declared(found["record"])}, answer, commands.project(found["project"]))
    merged = commands.merged(found["record"], {"state": "ran", "output": kept})
    proposals = [s for s in merged.get("ci_steps") or () if s.get("proposed_by") == commands.PROPOSED_BY]
    assert proposals, {"kept": kept["commands"], "gaps": gaps}


@pytest.mark.parametrize("case", ["d_zbar_desktop", "d_enchant_desktop"])
def test_real_kiri_the_library_scan_installs_a_library_loaded_with_ctypes_for_a_desktop_start(tmp_path, case):
    """Two pure Python wheels with different shared libraries, neither linked by a native extension."""
    project = repository(tmp_path, case)
    manifest = tmp_path / "d-map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    out = tmp_path / "runs"
    with egress.analysis(str(project), allow_all_hosts=True):
        try:
            record = premap.write(manifest, runner=container_runner.runner(manifest))
            start = {"root": ".", "mode": "start", "runner": "python", "argv": ["python", "app.py"],
                     "declared_in": "README.md:3", "port": None, "needs_build": False, "surface": "desktop"}
            planned = app.plan({**record, "starts": [start]}, project=project)
            seen = app.observe(project, planned, out)
        finally:
            print("network_decisions", case, egress.answered(str(project)), flush=True)
    logs = {p.name: p.read_text(errors="replace") for p in out.rglob("*.log")}
    libraries = [line for text in logs.values() for line in text.splitlines() if "DAODAN-LIBRARIES" in line]
    [observed] = seen["apps"]
    assert observed["state"] == "ready", {"state": observed.get("state"), "gaps": seen.get("gaps"),
                                          "libraries": libraries[:20],
                                          "app_log": {k: v[-1200:] for k, v in logs.items() if k.startswith("app-")}}
