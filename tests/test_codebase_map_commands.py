"""The commands of the user (`confermato`) and of the assistant (`proposto`), kept in the project's file `.daodan`,
or for the run alone where the project has none (`commands`).

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_commands.py
"""
from __future__ import annotations

import json
import sys
from contextlib import closing
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"

from daodan.core import commands  # noqa: E402
from daodan.core import dynamic  # noqa: E402
from daodan.core import egress  # noqa: E402
from daodan.core import project_file  # noqa: E402
from daodan.core import repository  # noqa: E402
from daodan.core.dynamic import app  # noqa: E402

NPM_START = {"root": "web", "mode": "start", "runner": "npm", "argv": ["npm", "run", "start"],
             "declared_in": "web/package.json#scripts.start", "port": 3000, "needs_build": False}
CI_TESTS = {"root": ".", "runner": "pytest", "argv": ["pytest", "-q"], "source": "ci",
            "declared_in": ".github/workflows/ci.yml#jobs.t.steps.1"}


@pytest.fixture
def project(tmp_path):
    """A folder of its own, as MCP and the command line analyse: it has no project file."""
    folder = tmp_path / "project"
    (folder / "web").mkdir(parents=True)
    return str(folder.resolve())


@pytest.fixture
def checkout(tmp_path):
    """A project laid out as the app's checkout (`repository.checkout`), whose project file keeps its commands."""
    folder = tmp_path / "repositories" / "owner" / "app" / "commit" / repository.CHECKOUT
    (folder / "web").mkdir(parents=True)
    return str(folder.resolve())


def bare(rows: list[dict]) -> list[dict]:
    """The entries without their author and instant, which each one has."""
    assert all(row["author"] == egress.person() and row["stated_at"].endswith("+00:00") for row in rows)
    return [{key: value for key, value in row.items() if key not in ("author", "stated_at")} for row in rows]


def test_without_a_project_file_the_command_holds_for_the_run_and_is_written_nowhere(project, tmp_path):
    kept = commands.set(project, {"kind": "tests", "root": "./", "argv": ["pytest", "-m", "integration"]}, "user")
    assert bare(kept) == [{"kind": "tests", "root": ".", "argv": ["pytest", "-m", "integration"], "by": "user",
                           "grade": "confermato", "runner": "pytest"}]
    assert commands.listed(project) == kept and commands.listed(project + "-other") == []
    assert [path.name for path in Path(project).rglob("*")] == ["web"]  # nothing is written in the project
    assert list(tmp_path.rglob("*.daodan")) == []  # nor a project file anywhere
    assert not (egress.shared_cache_dir() / "commands.json").exists()  # nor the shared folder's file of before
    commands.HELD.clear()  # another process: what the run kept is gone
    assert commands.listed(project) == []


def test_the_memory_of_a_project_s_runs_is_kept_on_this_machine_for_that_project_alone(project, checkout, tmp_path,
                                                                                       monkeypatch):
    """`memory_gb`: what the person gave the containers that build, test and start a project, in the user's machine
    cache (it says what this machine can give), never in the project nor in a `.daodan`; null forgets it, and a value
    that is no whole number of GB from 1 is refused and changes nothing."""
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    kept = tmp_path / "shared" / commands.MEMORY_FILE
    assert commands.memory_gb(project) is None and not kept.exists()
    assert commands.set_memory_gb(project, 8) == 8 and commands.memory_gb(project) == 8
    assert commands.memory_gb(checkout) is None  # another project has its own
    commands.set_memory_gb(checkout, 2)
    assert json.loads(kept.read_text(encoding="utf-8")) == {project: 8, checkout: 2}
    assert [path.name for path in Path(project).rglob("*")] == ["web"] and list(tmp_path.rglob("*.daodan")) == []
    for wrong in (0, -1, 1.5, "8", True):
        with pytest.raises(ValueError, match="memory_gb"):
            commands.set_memory_gb(project, wrong)
    assert commands.memory_gb(project) == 8
    assert commands.set_memory_gb(project, None) is None and commands.memory_gb(project) is None
    assert json.loads(kept.read_text(encoding="utf-8")) == {checkout: 2}
    kept.write_text(json.dumps({checkout: "many"}), encoding="utf-8")  # a file written by hand: no number, no setting
    assert commands.memory_gb(checkout) is None


def test_the_app_s_checkout_keeps_them_in_its_project_file_with_author_and_instant_never_in_the_checkout(checkout):
    path = egress.project_file_of(checkout)
    commands.set(checkout, {"kind": "starts", "root": "web", "argv": ["npm", "run", "serve"], "port": 4000}, "user")
    commands.choose(checkout, [])
    assert path.is_file() and not project_file.started(path)  # the schema and the rows: the analysis fills it later
    assert [item.name for item in Path(checkout).rglob("*")] == ["web"] and commands.HELD == {}
    with closing(project_file.open_project(path)) as db:
        [row] = project_file.commands_kept(db)
        held = project_file.choice_kept(db)
    assert bare([row]) == [{"kind": "starts", "root": "web", "argv": ["npm", "run", "serve"], "by": "user",
                            "port": 4000}]
    assert (held["choices"], held["author"]) == ([], egress.person()) and held["chosen_at"].endswith("+00:00")
    commands.HELD.clear()  # another process, the analysis's: it reads them from the file
    assert bare(commands.listed(checkout)) == [{**bare([row])[0], "grade": "confermato"}]
    assert commands.chosen(checkout) == []
    assert commands.remove(checkout, "starts", "web") == [] and commands.listed(checkout) == []
    assert commands.choose(checkout, None) is None and commands.chosen(checkout) is None


def test_a_command_of_another_author_is_proposed_never_preselected_until_the_person_confirms_it(checkout, monkeypatch):
    """A file received from someone: their commands are listed with their author as `proposto`, so no slot arrives with
    them (`dynamic.preselected`, `app.chosen`: MCP and the command line run only preselections); their choice is none.
    The person's confirmation makes the command theirs."""
    me = egress.person()
    monkeypatch.setattr(egress, "person", lambda: f"not-{me}")
    commands.set(checkout, {"kind": "starts", "root": "web", "argv": ["npm", "run", "serve"]}, "user")
    commands.set(checkout, {"kind": "tests", "root": ".", "argv": ["pytest", "-x"]}, "user")
    commands.choose(checkout, [{"kind": "tests", "root": ".", "runner": "pytest", "source": "user",
                                "declared_in": commands.FILE, "argv": ["pytest", "-x"]}])
    monkeypatch.setattr(egress, "person", lambda: me)
    (egress.shared_cache_dir() / egress.APPROVALS_FILE).unlink()  # received: this computer approved none of them
    assert [(row["kind"], row["by"], row["grade"], row["author"]) for row in commands.listed(checkout)] == [
        ("starts", "user", "proposto", f"not-{me}"), ("tests", "user", "proposto", f"not-{me}")]
    assert commands.chosen(checkout) is None
    record = commands.merged({"starts": [NPM_START], "tests": [CI_TESTS]}, checkout)
    assert app.chosen(record)["web"] is NPM_START
    alternatives = dynamic.offered(None, record)
    assert [(one["source"], one.get("author")) for one in alternatives] == [("user", f"not-{me}"), ("project", None)]
    assert [one["source"] for one in dynamic.preselected(alternatives)] == ["project"]
    confirmed = commands.confirm(checkout, "starts", "web")
    assert [(row["kind"], row["grade"], row["author"]) for row in confirmed] == [
        ("starts", "confermato", me), ("tests", "proposto", f"not-{me}")]
    assert "proposed_by" not in confirmed[0]  # the user's of another author: no assistant proposed it
    assert app.chosen(commands.merged({"starts": [NPM_START]}, checkout))["web"]["argv"] == ["npm", "run", "serve"]
    with pytest.raises(ValueError, match="nothing to confirm"):
        commands.confirm(checkout, "starts", "web")


def test_a_document_confirms_only_the_row_shown_and_rejects_invalid_commands(tmp_path):
    path = tmp_path / "opened.daodan"
    project_file.create(path)
    start = {"kind": "starts", "root": "web", "argv": ["npm", "start"], "by": "user",
             "author": "other", "stated_at": "2026-12-10T12:00:00Z"}
    with closing(project_file.open_project(path, write=True)) as db:
        rows = [start, {**start, "root": "./web", "argv": ["npm", "run", "dev"]},
                {**start, "root": "../outside"}, {**start, "root": "server", "argv": [42]}]
        for row in rows:
            project_file.add_command(db, lambda _, row=row: ("set", row))
        with pytest.raises(ValueError, match="outside the project"):
            commands.confirm(db, "starts", "../outside")
        with pytest.raises(ValueError, match="argv"):
            commands.confirm(db, "starts", "server")
        assert project_file.commands_kept(db) == rows
        commands.confirm(db, "starts", "./web")
        assert [row["argv"] for row in commands.listed(db) if row["grade"] == "confermato"] == [["npm", "run", "dev"]]


def test_the_assistant_proposes_never_replaces_the_user_s_and_the_user_confirms_or_removes(project):
    commands.set(project, {"kind": "starts", "root": "web", "argv": ["npm", "run", "serve"], "port": 4000}, "assistant")
    assert bare(commands.listed(project)) == [{"kind": "starts", "root": "web", "argv": ["npm", "run", "serve"],
                                               "by": "assistant", "grade": "proposto", "port": 4000}]
    commands.set(project, {"kind": "starts", "root": "web", "argv": ["npm", "run", "dev"]}, "assistant")  # its own
    confirmed = commands.confirm(project, "starts", "web")
    assert bare(confirmed) == [{"kind": "starts", "root": "web", "argv": ["npm", "run", "dev"], "by": "user",
                                "grade": "confermato", "proposed_by": "assistant"}]
    with pytest.raises(ValueError, match="does not replace"):
        commands.set(project, {"kind": "starts", "root": "web", "argv": ["npm", "start"]}, "assistant")
    with pytest.raises(ValueError, match="nothing to confirm"):
        commands.confirm(project, "starts", "web")
    commands.set(project, {"kind": "starts", "root": "web", "argv": ["npm", "start"]}, "user")  # the user's own
    assert [row["argv"] for row in commands.listed(project)] == [["npm", "start"]]
    assert commands.remove(project, "starts", "web") == [] and commands.listed(project) == []
    with pytest.raises(ValueError, match="no single starts command"):
        commands.remove(project, "starts", "web")


def test_a_surface_is_one_of_the_registry_s_and_is_kept(project):
    """`surface` is a name of `registry_build.SURFACES`, the ones the registry's entries carry."""
    from daodan.core import registry_build
    for surface in registry_build.SURFACES:
        kept = commands.set(project, {"kind": "starts", "root": "web", "argv": ["npm", "start"], "surface": surface},
                            "user")
        assert [row.get("surface") for row in kept] == [surface]


def test_a_start_the_user_states_on_a_surface_not_run_yet_is_its_gap_and_does_not_start(project):
    """The user's start stands before the pre-map's of the same folder, and a surface the exploration does not run yet
    keeps it from starting: `ui_execution_deferred:<surface>`, naming the project file."""
    from daodan.core import registry_build
    surface = next(surface for surface in registry_build.SURFACES if surface not in app.ACTIVE)
    commands.set(project, {"kind": "starts", "root": "web", "argv": ["npm", "run", "phone"], "surface": surface},
                 "user")
    planned = app.plan(commands.merged({"starts": [NPM_START]}, project))
    assert planned["apps"] == []
    assert [(gap["kind"], gap["root"], gap["path"]) for gap in planned["gaps"]] == [
        (f"ui_execution_deferred:{surface}", "web", commands.FILE)]


@pytest.mark.parametrize("given, said", [
    ({"kind": "tests", "root": ".", "argv": "pytest -q"}, "argv must be"),
    ({"kind": "tests", "root": ".", "argv": []}, "argv must be"),
    ({"kind": "tests", "root": ".", "argv": ["pytest", 3]}, "argv must be"),
    ({"kind": "lint", "root": ".", "argv": ["ruff"]}, "kind must be"),
    ({"kind": "tests", "root": "../elsewhere", "argv": ["pytest"]}, "outside the project"),
    ({"kind": "tests", "root": "web/../..", "argv": ["pytest"]}, "outside the project"),
    ({"kind": "tests", "root": "/etc", "argv": ["pytest"]}, "relative to its root"),
    ({"kind": "starts", "root": "web", "argv": ["npm", "start"], "port": 0}, "port must be"),
    ({"kind": "starts", "root": "web", "argv": ["npm", "start"], "port": "80"}, "port must be"),
    ({"kind": "starts", "root": "web", "argv": ["npm", "start"], "surface": "macos"}, "surface must be one of web, "),
    ({"kind": "starts", "root": "web", "argv": ["npm", "start"], "surface": ""}, "surface must be one of"),
    ("npm start", "an object"),
])
def test_a_command_that_is_not_well_formed_is_refused_and_nothing_is_kept(project, checkout, given, said):
    for where in (project, checkout):
        with pytest.raises(ValueError, match=said):
            commands.set(where, given, "user")
        with pytest.raises(ValueError, match="by must be"):
            commands.set(where, {"kind": "tests", "root": ".", "argv": ["pytest"]}, "ci")
        assert commands.listed(where) == []


def test_merged_puts_them_before_the_pre_map_s_and_the_observers_and_the_app_take_them_first(project):
    record = {"tests": [CI_TESTS], "starts": [NPM_START]}
    assert commands.merged(record, project) is record  # none kept: the record as it is
    commands.set(project, {"kind": "tests", "root": ".", "argv": ["pytest", "-m", "slow"]}, "assistant")
    commands.set(project, {"kind": "starts", "root": "web", "argv": ["npm", "run", "serve"], "port": 4000}, "user")
    merged = commands.merged(record, project)
    assert record == {"tests": [CI_TESTS], "starts": [NPM_START]}  # not changed
    assert merged["tests"][1:] == [CI_TESTS] and merged["starts"][1:] == [NPM_START]
    assert dynamic.declared(merged, "pytest", "")["argv"] == ["pytest", "-m", "slow"]  # the assistant before the CI
    assert dynamic.declared(merged, "pytest", "")["grade"] == "proposto"
    assert "surface" not in merged["starts"][0]  # stated by nobody: its module's decides it (`app.surface`)
    assert merged["starts"][0]["author"] == egress.person() and "stated_at" not in merged["starts"][0]
    planned = app.plan(merged)
    assert [(one["root"], one["by"], one["port"], one["surface"]) for one in planned["apps"]] == [
        ("web", "user", 4000, "web")]  # no module decides one: `web`, the address it opens, as the pre-map's
    assert app._command(planned["apps"][0]) == "npm run serve"
    assert app._command(NPM_START) == "npm run start"
    commands.set(project, {"kind": "starts", "root": "web", "argv": ["pnpm", "dev"]}, "user")
    planned = app.plan(commands.merged(record, project))  # pnpm runs with corepack: its words as the user wrote them
    assert [app._command(one) for one in planned["apps"]] == ["pnpm dev"]
    commands.set(project, {"kind": "starts", "root": "web", "argv": ["deno", "task", "dev"]}, "user")
    planned = app.plan(commands.merged(record, project))  # the user's command stands, even where it cannot run yet
    assert planned["apps"] == [] and [gap["kind"] for gap in planned["gaps"]] == ["start_runner_not_supported"]
    assert planned["gaps"][0]["path"] == commands.FILE


def test_a_proposed_build_never_runs_before_a_start(project):
    """The build a start needs is the user's, else the project's: the assistant's proposal (`proposto`) does not run."""
    record = {"starts": [{**NPM_START, "needs_build": True}],
              "builds": [{"root": "web", "mode": "build", "runner": "npm", "argv": ["npm", "run", "build"],
                          "declared_in": "web/package.json#scripts.build", "port": None, "needs_build": False}]}
    commands.set(project, {"kind": "builds", "root": "web", "argv": ["npm", "run", "compile"]}, "assistant")
    [started] = app.plan(commands.merged(record, project))["apps"]
    assert started["build"]["argv"] == ["npm", "run", "build"]


CHOICE = {"kind": "tests", "root": "./", "runner": "pytest", "source": "ci",
          "declared_in": ".github/workflows/ci.yml#jobs.t.steps.1", "argv": ["pytest", "-q"]}


def test_passive_choice_is_local_explicit_and_revocable(checkout):
    start = {"kind": "starts", "root": "web", "runner": None, "source": "project",
             "declared_in": "web/package.json", "argv": ["npm", "start"]}
    yes = {**start, "passive_scan": True}
    commands.choose(checkout, [yes])
    assert commands.chosen(checkout) == [yes]
    for bad in ({"passive_scan": 1}, {"passive_scan": "true"}, {"source": None}, {"argv": None},
                {"source": "assistant"}, {"kind": "tests"}):
        with pytest.raises(ValueError, match="passive_scan"):
            commands.choose(checkout, [{**yes, **bad}])
    commands.choose(checkout, [{**start, "passive_scan": False}])
    assert commands.chosen(checkout) == [start]
    # A new row in a file brought from elsewhere has no matching local approval.
    with closing(project_file.open_project(egress.project_file_of(checkout), write=True)) as db:
        project_file.keep_choice(db, [yes], "elsewhere")
    assert commands.chosen(checkout) is None


def test_the_choice_is_none_until_the_button_is_pressed_and_an_empty_one_is_kept_apart_from_the_commands(checkout):
    """Never pressed is None; pressed with nothing ticked is `[]`, which a write and a read keep; the choice is a row of
    its own in the project file, beside the commands, never in the project."""
    assert commands.chosen(checkout) is None
    assert commands.choose(checkout, []) == [] and commands.chosen(checkout) == []
    with closing(project_file.open_project(egress.project_file_of(checkout))) as db:
        assert project_file.choice_kept(db)["choices"] == [] and project_file.commands_kept(db) == []
    assert [path.name for path in Path(checkout).rglob("*")] == ["web"]
    assert commands.chosen(checkout + "-other") is None


@pytest.mark.parametrize("where", ["project", "checkout"])
def test_a_stored_choice_reads_back_none_forgets_it_and_a_bad_one_is_refused(where, request):
    """A choice reads back as kept, its folder as `_root` gives it; `source` None says none for that slot; None removes
    the project's choice; a choice not well formed is refused, naming what is wrong, and nothing changes."""
    project = request.getfixturevalue(where)
    none = {"kind": "starts", "root": "web", "runner": None, "source": None, "declared_in": None, "argv": None}
    kept = commands.choose(project, [CHOICE, none])
    assert kept == [{**CHOICE, "root": "."}, none] and commands.chosen(project) == kept
    for bad, said in (({**CHOICE, "source": "someone"}, "source must be one of user, assistant, ci, project, "),
                      ({**CHOICE, "kind": "lint"}, "kind must be"), ({**CHOICE, "root": "../x"}, "outside the project"),
                      ({**CHOICE, "argv": ["pytest", ""]}, "argv must be"), ({**CHOICE, "runner": 3}, "runner must be"),
                      ("pytest", "an object"), ({**CHOICE, "port": 80}, "only a start has a port"),
                      ({**none, "port": 70000}, "port must be"), ({**none, "port": "80"}, "port must be")):
        with pytest.raises(ValueError, match=said):
            commands.choose(project, [CHOICE, bad])
    assert commands.chosen(project) == kept
    assert commands.choose(project, None) is None and commands.chosen(project) is None
