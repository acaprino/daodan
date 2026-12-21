"""What the pre-map reads of a project's own declarations: the members of a JavaScript workspace and their links, the
commands a Python project declares, and the module a CI's system package belongs to. A test marked `xfail` asserts the
correct behaviour of a defect still open (its reason says which); once the defect is fixed it passes, the strict marker
fails the run, and the marker goes. A test whose name says `documents` pins today's behaviour where the correct one
waits for a decision, named beside it.

The container's answers come from the corpus (`tests/fixtures/benchmarks/project-model/results/premap-runs/`); a
command not recorded there is a `model_not_run` of its source, never an invented answer."""
from __future__ import annotations

import gzip
import json
import shutil
from pathlib import Path

import pytest

from daodan.core import premap, snapshot
from daodan.core.entry_points import flow_entries
from daodan.core.premap import tsc
from tests.fixtures.premap.recording import NotRecorded

BENCH = Path(__file__).resolve().parent / "fixtures/benchmarks/project-model"


def _key(command: dict) -> tuple:
    return command["tool"], json.dumps(command["argv"]), command["cwd"]


def replay(name: str):
    runs = json.loads(gzip.decompress((BENCH / f"results/premap-runs/{name}.json.gz").read_bytes()).decode("utf-8"))
    table = {_key(run["command"]): run["result"] for run in runs["runs"]}

    def run(commands):
        missing = [c for c in commands if _key(c) not in table]
        if missing:
            raise NotRecorded(f"{len(missing)} commands not recorded: {[c['argv'][:3] for c in missing][:3]}")
        return [table[_key(c)] for c in commands]
    return run


def corpus_premap(tmp_path: Path, name: str) -> dict:
    """Every source of the pre-map, as `find_modules` runs them, on a corpus project and its recorded answers."""
    project = tmp_path / "proj"
    shutil.copytree(BENCH / "fixtures" / name, project, ignore=shutil.ignore_patterns("expected.json"))
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return premap.write(manifest, runner=replay(name))


def summary(record: dict) -> dict:
    return {"units": [(u.get("name"), u["kind"], u["root"], u.get("depends_on")) for u in record.get("units", ())],
            "workspace": record.get("workspace"),
            "packages": sorted({(p.get("ecosystem"), p.get("name"), p.get("declared_in"))
                                for p in record.get("packages", ())}),
            "gaps": [(g.get("kind"), g.get("path"), g.get("source"), (g.get("detail") or "")[:160])
                     for g in record.get("gaps", ())]}


@pytest.mark.parametrize("name", ["js-angular", "js-bun", "js-nextjs", "js-pnpm-workspace", "js-sveltekit",
                                  "js-vite-react-ts", "js-vue-pnpm"])
def test_the_corpus_answers_every_command_the_pre_map_asks_typescript(tmp_path, name):
    """TypeScript's answers in the corpus are those its source asks today (`--showConfig` of each tsconfig and its
    `getPathsBasePath` script): a command not recorded would leave the whole source `model_not_run`, and its facts out."""
    record = corpus_premap(tmp_path, name)
    assert [gap["detail"] for gap in record["gaps"]
            if gap["kind"] == "model_not_run" and gap["source"].startswith("tsc@")] == []


def test_every_corpus_archive_with_typescript_runs_holds_its_paths_base_command():
    """Each archive of the corpus that holds TypeScript's runs, the real projects of `examples/` included, which no
    test replays here, holds those of the plan the source asks today, whose last command is its `getPathsBasePath`
    script (`tsc.BASES`): the replay of an older plan leaves the whole tsc source `model_not_run`."""
    older = []
    for path in sorted((BENCH / "results/premap-runs").glob("*.json.gz")):
        argvs = [run["command"]["argv"] for run in json.loads(gzip.decompress(path.read_bytes()))["runs"]
                 if run["command"]["tool"] == "tsc"]
        if argvs and not any(argv[:len(tsc.BASES)] == tsc.BASES for argv in argvs):
            older.append(path.name)
    assert older == []


def workspace_case(tmp_path, manager, *, failure=False):
    """The original replay predates these commands. Model just their documented JSON contracts explicitly."""
    case = {"pnpm": "js-pnpm-workspace", "yarn": "js-yarn-berry"}[manager]
    root = tmp_path / "source"
    shutil.copytree(BENCH / "fixtures" / case, root, ignore=shutil.ignore_patterns("expected.json"))
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    recorded = replay(case)
    calls = []

    def runner(commands):
        if commands[0]["tool"] != "npm":
            return recorded(commands)
        calls.extend(commands)
        if failure:
            return [{"returncode": 1, "stdout": "", "stderr": "unavailable"} for _ in commands]
        if manager == "pnpm":
            answer = json.dumps([{"path": "/work", "name": "acme-pnpm"},
                                 {"path": "/work/apps/web", "name": "@acme/web"},
                                 {"path": "/work/packages/shared", "name": "@acme/shared"}])
        else:
            answer = "\n".join(json.dumps({"location": path, "name": name, "workspaceDependencies": deps})
                               for path, name, deps in [(".", None, []), ("packages/app", "@acme/app", ["packages/lib"]),
                                                        ("packages/lib", "@acme/lib", [])])
        return [{"returncode": 0, "root": "/work", "stdout": answer, "stderr": ""} for _ in commands]

    facts = premap.write(manifest, runner=runner)
    assert len(calls) == 1 and calls[0]["env"]["DAODAN_WORKSPACE"] == manager
    assert calls[0]["cwd"] == "." and calls[0]["phase"] == "prepare"
    return facts


def test_a_pnpm_workspace_member_depends_on_the_member_it_names(tmp_path):
    record = workspace_case(tmp_path, "pnpm")
    web, = [u for u in record["units"] if u["root"] == "apps/web" and u["kind"] == "npm-package"]
    assert web["depends_on"] == ["@acme/shared"], summary(record)


def test_a_pnpm_workspace_member_is_not_an_external_package(tmp_path):
    record = workspace_case(tmp_path, "pnpm")
    names = {p["name"] for p in record.get("packages", ())}
    assert "@acme/shared" not in names and "clsx" in names, summary(record)


def test_yarn_workspace_members_are_linked_units(tmp_path):
    record = workspace_case(tmp_path, "yarn")
    roots = {u["root"]: u for u in record["units"] if u["kind"] == "npm-package"}
    assert {"packages/app", "packages/lib"} <= set(roots), summary(record)
    assert "@acme/lib" in (roots["packages/app"].get("depends_on") or ()), summary(record)
    assert not any(p["name"] == "@acme/lib" for p in record.get("packages", ())), summary(record)


def test_an_unread_yarn_workspace_names_yarn_and_asks_for_no_npm_lockfile(tmp_path):
    record = workspace_case(tmp_path, "yarn", failure=True)
    details = [g.get("detail", "") for g in record["gaps"] if g.get("source", "").startswith("npm@")]
    assert any("yarn" in d.lower() for d in details), summary(record)
    assert not any("Supply it" in d or "Supply the package lockfile" in d for d in details)
    assert not any(p["name"] == "@acme/lib" for p in record.get("packages", ())), summary(record)


def test_a_member_its_root_s_answer_does_not_list_keeps_the_failure_of_its_own_query(tmp_path):
    """An unavailable manager leaves a failure for each affected manifest, never invented npm units."""
    record = workspace_case(tmp_path, "yarn", failure=True)
    failed = [g for g in record["gaps"] if g["kind"] == "model_failed" and g["source"].startswith("npm@")]
    assert {"packages/app", "packages/lib"} <= {g["path"] for g in failed}, summary(record)
    assert not [u for u in record["units"] if u["kind"] == "npm-package"], summary(record)


SETUP_CFG = ("[metadata]\nname = mytool\nversion = 0.1\n\n[options]\npackages = find:\n\n"
             "[options.entry_points]\nconsole_scripts =\n    mytool = pkg.cli:main\n")
CLI = {"pkg/__init__.py": "", "pkg/cli.py": "def main():\n    print('hi')\n"}


def starts_and_rows(tmp_path: Path, contents: dict) -> tuple[dict, list, list, dict]:
    """The pre-map with every source (the model's wait for a container: no runner) and the entry rows it gives."""
    project = tmp_path / "proj"
    for rel, text in contents.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest)
    rows, gaps = flow_entries.evidence(manifest)
    seen = {"starts": record.get("starts"), "rows": [(r.get("shape"), r.get("label"), r.get("symbol")) for r in rows],
            "gaps": [(g.get("kind"), g.get("path"), g.get("source")) for g in [*record.get("gaps", ()), *gaps]]}
    return record, rows, gaps, seen


def test_project_scripts_give_a_start_and_an_entry(tmp_path):
    """Control: `[project.scripts] mytool = "pkg.cli:main"` gives a start and an entry row on `pkg/cli.py::main`."""
    record, rows, _, seen = starts_and_rows(tmp_path, {
        "pyproject.toml": '[project]\nname = "mytool"\nversion = "0.1"\n\n[project.scripts]\nmytool = "pkg.cli:main"\n',
        **CLI})
    assert any(s.get("runner") == "mytool" for s in record.get("starts", ())), seen
    assert any(r.get("label") == "mytool" and r.get("symbol") == "pkg/cli.py::main" for r in rows), seen


def test_setup_cfg_console_scripts_give_a_start_and_an_entry_or_a_gap(tmp_path):
    """`setup.cfg` `[options.entry_points] console_scripts = mytool = pkg.cli:main`, with `pkg/cli.py` `def main()`.
    Correct: a start `mytool` and an entry row on `pkg/cli.py::main`, or a gap naming the unread entry points."""
    record, rows, gaps, seen = starts_and_rows(tmp_path, {"setup.cfg": SETUP_CFG, **CLI})
    told = [g for g in [*record.get("gaps", ()), *gaps]
            if "entry" in json.dumps(g).lower() and "setup.cfg" in json.dumps(g)]
    start = any(s.get("runner") == "mytool" for s in record.get("starts", ()))
    row = any(r.get("label") == "mytool" for r in rows)
    assert (start and row) or told, seen


# ------------------------------------------------------------------- where a CI's system package belongs

CI = ".github/workflows/ci.yml"


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "An APT package whose CI step runs in a folder below a module (`backend/tests` under `backend`) is scoped to no "
    "module, with no gap, since its root must be a module's root exactly (C04.1, R1-G.2)"))
def test_an_apt_package_of_a_folder_inside_a_module_belongs_to_that_module():
    """`libpq-dev` installed by a step whose folder is `backend/tests`; the module `backend`. Correct: it belongs to
    `backend`."""
    from daodan.core.module_derive import package_scopes
    package = {"ecosystem": "apt", "name": "libpq-dev", "root": "backend/tests", "declared_in": CI + "#jobs.t.steps.1"}
    scopes = package_scopes([{"id": "backend", "provenance": "build", "paths": ["backend"]}], [package])
    assert list(scopes[("apt", "libpq-dev", CI)]) == ["backend"], scopes


def test_documents_that_an_apt_package_of_colocated_modules_belongs_to_none():
    """`libpq-dev` installed for the root, where two modules are colocated: it belongs to no module, and no gap says
    so (`package_scopes` never guesses between colocated units)."""
    # Open (C04.1): which of two colocated modules a package serves, or whether a gap says it serves none, is not
    # decided.
    from daodan.core.module_derive import package_scopes
    modules = [{"id": "app", "provenance": "build", "paths": ["."]},
               {"id": "app@.+", "provenance": "build", "paths": ["."]}]
    package = {"ecosystem": "apt", "name": "libpq-dev", "root": ".", "declared_in": CI + "#jobs.test.steps.1"}
    assert package_scopes(modules, [package])[("apt", "libpq-dev", CI)] == {}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "The App's view gives an optional CI installation as a `declared` dependency: that it is only an offer is lost "
    "(C04.2, R1-G.3)"))
def test_an_optional_ci_install_is_not_shown_as_declared():
    """`pandoc`, offered by a CI step that no suite links (`optional`). Correct: the row says it is optional."""
    from daodan.core import app_view
    library = {"ecosystem": "apt", "name": "pandoc", "path": CI, "line": None, "declared_in": CI + "#jobs.docs.steps.0",
               "optional": True}
    rows = app_view._dependencies({"libraries": [library]})
    assert rows and all(row.get("optional") or row["state"] != "declared" for row in rows), rows


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A setup.py whose name is computed gets two `not_executed` gaps on the same file, one per source that reads it, "
    "where a finding has one source and one remedy (R1-G.6)"))
def test_a_setup_py_that_needs_running_has_one_gap(tmp_path):
    """`setup(name=NAME)` with `NAME = open('n').read()`. Correct: one `not_executed` gap on setup.py."""
    project = tmp_path / "project"
    project.mkdir()
    (project / "setup.py").write_text("from setuptools import setup\nNAME = open('n').read()\nsetup(name=NAME)\n",
                                      encoding="utf-8")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(premap.module_graph, premap.python_build, premap.requirements,
                                             premap.python_tests, premap.uv), runner=None)
    found = [gap for gap in record["gaps"] if gap["kind"] == "not_executed" and gap.get("path") == "setup.py"]
    assert len(found) == 1, found


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "The APT package name `graphviz` joins a module's `dependencies`, and the runnable task reads it as a use of the "
    "project's own module named `graphviz` (C11.2, R1-G.8)"))
def test_an_apt_package_is_not_a_use_of_a_module_with_its_name(tmp_path):
    """`api` (Python) runs its tests after `apt install graphviz`; the project also has an npm package `graphviz`.
    Correct: `api` uses no module."""
    import subprocess
    from daodan.core import modules
    from daodan.core.delegated_tasks import runnable
    from daodan.core.premap import renovate
    app = tmp_path / "app"
    for rel, text in {"api/pyproject.toml": '[project]\nname = "api"\n', "graphviz/package.json": '{"name":"graphviz"}',
                      "package.json": '{"name":"root"}', CI: "jobs: {}\n"}.items():
        (app / rel).parent.mkdir(parents=True, exist_ok=True)
        (app / rel).write_text(text, encoding="utf-8")
    for command in (["git", "init", "-q"], ["git", "add", "-A"],
                    ["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "fixture"]):
        subprocess.run(command, cwd=app, check=True, capture_output=True)
    manifest = tmp_path / "snapshot" / "manifest.sqlite"
    snapshot.main(["write", str(app), "--out", str(manifest), "--no-engine", "--no-index", "--no-modules"])
    suite = {"runner": "pytest", "root": "api", "declared_in": "api/pyproject.toml"}
    doc = {"jobs": {"check": {"runs-on": "ubuntu-latest", "daodanUbuntu": True, "steps": [
        {"daodanUbuntu": True, "run": "apt install graphviz"},
        {"daodanUbuntu": True, "run": "pytest", "working-directory": "api"}]}}}
    facts, _ = renovate._workflows({"returncode": 0, "stdout": f"{CI}\n{json.dumps(doc)}\n", "stderr": ""},
                                   lambda _: None, [suite])
    joined = premap.join([{"source": premap.label(renovate), "rank": renovate.RANK,
                           "facts": {"tests": [suite], **facts}}])
    joined.update(inputs_digest="scan", sources=[], gaps=[], units=[
        {"kind": "npm-package", "root": ".", "name": "root", "manifest": "package.json"},
        {"kind": "npm-package", "root": "graphviz", "name": "graphviz", "manifest": "graphviz/package.json"},
        {"kind": "python-project", "root": "api", "name": "api", "manifest": "api/pyproject.toml"}])
    graph = modules.sync_with_premap(manifest, joined)
    rows = [row for row in runnable._rows(manifest, graph, joined, nodes=[]) if row["root"] == "api"]
    if not rows:
        pytest.fail(f"setup: no runnable row for api: {[m['paths'] for m in graph['modules']]}")
    assert [row["uses"] for row in rows] == [[]], rows
