"""The start recipe and the record of its prediction beside the outcome (`dynamic/recipe.py`). The container is a double.

    python -B -m pytest -q -p no:cacheprovider tests/test_start_recipe.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from unittest import mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import commands, container, dynamic, preparation  # noqa: E402
from daodan.core.dynamic import app, module_runtime, recipe  # noqa: E402
from test_codebase_map_dynamic_app import ELECTRON, TAURI, image_start, start, tracked_project  # noqa: E402
from test_codebase_map_dynamic_javascript import Played, write  # noqa: E402

WEB = {**start(".", "start"), "surface": "web"}
SECRET = "SENTINEL-7f3a"
ENGINE = container.Engine("fake", ("fake",))


@pytest.fixture(autouse=True)
def own_cache(tmp_path, monkeypatch):
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))


def described(record: dict, project: Path | None = None, **options) -> dict:
    """The one recipe of `record`'s start, as `app.explore` asks for it."""
    planned = app.plan(record, project=project, verify=True, **options)
    [attempt] = recipe.recipes(record, planned, project, options.get("picked"), options.get("choices"))
    return attempt.row


def reasons(row: dict) -> list[tuple]:
    return [(one["kind"], one.get("about")) for one in row["reasons"]]


def explored(tmp_path: Path, record: dict, played=None, built: dict | None = None, project: Path | None = None,
             **options) -> dict:
    """`app.explore` with the container played by `played` and the image build by `built`."""
    with mock.patch.object(container, "run_in_container", played or Played()), \
            mock.patch.object(container, "build_image", return_value=built), \
            mock.patch.object(container, "remove_image"), \
            mock.patch.object(container, "free_memory", return_value=64 * 2**30), \
            mock.patch.object(preparation, "fetched", lambda url, digest, name: Path(name)):
        return app.explore(tmp_path / "manifest.sqlite", project or write(tmp_path / "proj", {"package.json": "{}"}),
                           record, "snapshot", tmp_path / "runs", engine=ENGINE, **options)


def rows(tmp_path: Path) -> list[dict]:
    return [json.loads(line) for line in (tmp_path / "runs" / recipe.FILE).read_text(encoding="utf-8").splitlines()]


def pair(tmp_path: Path) -> tuple[dict, dict]:
    predicted, ended = rows(tmp_path)
    assert (predicted["event"], ended["event"]) == ("predicted", "ended")
    assert predicted["attempt"] == ended["attempt"]
    return predicted, ended


def ends(ended: dict) -> tuple:
    return ended["state"], ended["stopped_at"], ended["causes"], ended["launched"]


def driver(**record) -> str:
    return json.dumps({"port": 3000, "address": "http://127.0.0.1:3000", "seconds": 1, "stopped": "term", "left": [],
                       "tail": SECRET, **record})


def done(exit_code: int = 0, **record) -> Played:
    return Played({"app-0.json": driver(**record)}, {"execute.log": f"DAODAN-APP 0 exit {exit_code} 3\n"})


# --- one gathering, for the run and for the recipe ------------------------------------------------------------------

def test_the_run_and_the_recipe_share_one_reading_of_the_sources(tmp_path):
    project = tracked_project(tmp_path, {"package.json": "{}", ".env.example": "LABEL=x\n"})
    app.plan({"starts": [WEB]}, project=project)  # the check of the example loads its scanner here, not under the doubles
    with mock.patch.object(dynamic, "variables_of", wraps=dynamic.variables_of) as read:
        explored(tmp_path, {"starts": [WEB]}, done(), project=project)
    assert read.call_count == 1
    predicted, _ = pair(tmp_path)
    assert [one["name"] for one in predicted["recipe"]["variables"]] == ["LABEL"]


def test_a_new_source_of_variables_is_one_more_function(tmp_path, monkeypatch):
    def manifest(at):
        yield "PORT", {"id": f"manifest:{at.root}", "kind": "manifest", "source": "app.yaml", "value": "8080",
                       "hidden": False, "other_folder": False}
    monkeypatch.setattr(dynamic, "VARIABLE_SOURCES", (*dynamic.VARIABLE_SOURCES, manifest))
    [item] = dynamic.variables_of({}, tmp_path, "starts", "web")["items"]
    assert (item["name"], [one["id"] for one in item["options"]]) == ("PORT", ["manifest:web"])


def test_the_sources_of_one_name_keep_their_order_and_the_ci_with_a_service_wins(tmp_path):
    project = tracked_project(tmp_path, {".env.example": "LOG_LEVEL=info\n"})
    record = {
        "tests": [{"root": ".", "runner": "pytest", "declared_in": "ci.yml#t"}],
        "ci_steps": [{"declared_in": "ci.yml#jobs.t.steps.1", "tests": "ci.yml#t", "test": True, "env": {"LOG_LEVEL": "warn"}}],
        "services": [{"name": "db", "image": "postgres:17", "ports": [], "declared_in": "ci.yml#jobs.t.services.db",
                      "job_env": {"LOG_LEVEL": "debug"}}]}
    order = ["ci:ci.yml#jobs.t", "ci:ci.yml#jobs.t.steps.1", "example:.env.example", "user"]
    [item] = dynamic.variables_of(record, project, "starts", ".", user_values={"LOG_LEVEL": "x"})["items"]
    assert ([one["id"] for one in item["options"]], item["preselected"]) == (order, order[0])
    del record["services"]
    [item] = dynamic.variables_of(record, project, "starts", ".")["items"]
    assert ([one["id"] for one in item["options"]], item["preselected"]) == (order[1:3], order[2])


@pytest.mark.parametrize("starts, expected", [
    ([start(".", "dev"), start(".", "start")], "package.json#scripts.start"),
    ([{**start(".", "start"), "grade": commands.GRADES["assistant"]}], None),
])
def test_the_run_and_the_app_preselect_the_same_start(starts, expected):
    record = {"starts": starts}
    shown = [one["declared_in"] for one in dynamic.preselected(dynamic.offered(None, record))]
    assert [one["declared_in"] for one in app.chosen(record).values()] == shown == ([expected] if expected else [])


def test_of_two_images_one_step_builds_the_one_with_a_port_starts():
    worker, web = ({**image_start(port=port, dockerfile=name), "declared_in": "ci.yml#jobs.b.steps.0"}
                   for name, port in (("worker.Dockerfile", None), ("web.Dockerfile", 8080)))
    [only] = app.chosen({"starts": [worker, web]}).values()
    assert only is web


# --- before the approval --------------------------------------------------------------------------------------------

def foreseen(record: dict, choices: list[dict] | None = None, project: Path | None = None) -> list[tuple]:
    offered = dynamic.offered(None, record)
    said = recipe.foreseen(record, offered, choices, project=project, held={"examples": {}})
    return [(one["state"], reasons(one)) for one in (said[id(each)] for each in offered)]


def test_every_start_the_person_can_approve_says_what_it_lacks():
    image = image_start(port=None)
    record = {"starts": [start(".", "start", port=3000), image, start("api", "dev", needs_build=True)]}
    assert foreseen(record) == [
        ("ready", []), ("to_verify", [("image_port", "port")]),
        ("incomplete", [("build_command_missing", None)])]


@pytest.mark.parametrize("pilot", [ELECTRON, TAURI], ids=lambda one: one["pilot"])
def test_a_window_a_pilot_opens_has_no_port_to_look_for(pilot):
    assert foreseen({"starts": [pilot]}) == [("ready", [])]


def test_the_port_is_of_the_start_it_was_given_for(tmp_path):
    record = {"starts": [start(".", "start", port=None), start(".", "dev", port=None)]}
    [asked] = commands.choose(str(tmp_path), [{**dynamic.offered(None, record)[0], "port": 4173}])
    assert foreseen(record, [asked]) == [("ready", []), ("to_verify", [("served_address", "port")])]


def test_a_command_written_in_place_of_another_does_not_take_its_port(tmp_path):
    project = str(tmp_path)
    commands.set(project, {"kind": "starts", "root": ".", "argv": ["npm", "start"]}, "user")
    record = commands.merged({"starts": []}, project)
    commands.choose(project, [{**dynamic.offered(None, record)[0], "port": 4173}])
    assert app.plan(record, choices=commands.chosen(project))["apps"][0]["port"] == 4173
    commands.set(project, {"kind": "starts", "root": ".", "argv": ["python3", "app.py"], "port": 5000}, "user")
    record, choices = commands.merged({"starts": []}, project), commands.chosen(project)
    [offered] = dynamic.offered(None, record)
    assert app.plan(record, choices=choices)["apps"][0]["port"] == 5000 and dynamic.given_port(offered, choices) is None


def test_the_suites_chosen_are_planned_only_where_they_change_what_a_start_lacks(tmp_path):
    project = write(tmp_path / "p", {"api/pyproject.toml": "[tool.pytest.ini_options]\n", "api/tests/test_a.py": "def test_a(): pass\n"})
    record = {"starts": [{**start("api", "start", port=8000), "runner": "python", "argv": ["python", "app.py"]}]}
    suite = {"kind": "tests", "root": "api", "runner": "pytest", "source": "convention", "declared_in": None, "argv": None}
    private = {**suite, "env": {"TOKEN": "user"}}
    for choices, planned, said in (([suite], 0, ("ready", [])), ([{**private, "root": "web"}], 0, ("ready", [])), ([private], 1, None)):
        with mock.patch.object(module_runtime, "_conventional_tests", wraps=module_runtime._conventional_tests) as read:
            found = foreseen(record, choices, project)
        assert read.call_count == planned and (said is None or found == [said])


@pytest.mark.parametrize("declared", [0, 3000, 99999])
def test_a_yes_to_every_command_keeps_no_declared_port_as_given(tmp_path, declared):
    offered = {dynamic.APP: dynamic.offered(None, {"starts": [start(".", "start", port=declared)]})}
    [kept] = commands.choose(str(tmp_path), dynamic.all_commands(offered, []))
    assert "port" not in kept
    [kept] = commands.choose(str(tmp_path), dynamic.all_commands(offered, [{**kept, "port": 4173}]))
    assert kept["port"] == 4173


def test_a_name_no_source_gives_stays_in_the_list_once_the_person_leaves_it_out(tmp_path):
    [item] = dynamic.variables_of({}, tmp_path, "starts", ".", choice={"kind": "starts", "root": ".", "env": {"SHA": None}})["items"]
    assert item == {"name": "SHA", "preselected": None, "chosen": None, "options": [], "left_out": True}


def test_a_port_the_person_gives_reaches_the_image_and_settles_its_doubt(tmp_path):
    image = image_start(port=None)
    record = {"starts": [image]}
    choice = {"kind": "starts", "root": ".", "source": "project", "declared_in": image["declared_in"], "argv": None}
    [asked] = commands.choose(str(tmp_path), [{**choice, "port": 8080}])
    assert foreseen(record, [asked]) == [("ready", [])]
    planned = app.plan(record, picked=dynamic.offered(None, record), choices=[asked])
    assert planned["apps"][0]["port"] == 8080 and record["starts"][0]["port"] is None
    explored(tmp_path, record, built={"state": "built", "image": "app:1", "exposed_ports": []},
             picked=dynamic.offered(None, record), choices=[asked])
    predicted, ended = pair(tmp_path)
    assert predicted["recipe"]["port"] == 8080 and "image_port_missing" not in ended["causes"]


def test_the_settings_saved_in_a_folder_are_said_of_each_of_its_starts(tmp_path, monkeypatch):
    record = {"starts": [start(".", "start", port=3000), start(".", "dev", port=3000)]}
    choice = {"kind": "starts", "root": ".", "source": "project", "declared_in": "package.json#scripts.start",
              "argv": record["starts"][0]["argv"], "env": {"DB_PASSWORD": "user"}}
    assert foreseen(record, [choice], tmp_path) == [("incomplete", [("value_missing", "DB_PASSWORD")])] * 2
    commands.set_env_values(str(tmp_path), [{"kind": "starts", "root": ".", "values": {"DB_PASSWORD": SECRET}}])
    assert foreseen(record, [choice], tmp_path) == [("ready", [])] * 2


def test_the_project_is_read_once_for_all_the_starts_and_walked_only_for_a_file_git_does_not_track(tmp_path):
    folders = ("api", "web", "shop")
    project = tracked_project(tmp_path, {".gitignore": "shop/.env\n", **{f"{folder}/.env.example": "LABEL=x\n" for folder in folders}})
    record = {"starts": [start(folder, mode, port=3000) for folder in folders for mode in ("start", "dev")]}
    dynamic.prepare_examples(str(project))
    examples = commands._read_store(dynamic.example_store(str(project)))
    private = [{"kind": "starts", "root": "shop", "source": "project", "declared_in": "shop/package.json#scripts.start",
                "argv": None, "env": {}, "file_env": {"shop/.env": ["TOKEN"]}}]
    write(project, {"shop/.env": "TOKEN=x\n"})
    for choices, walks in ((None, 0), (private, 1)):
        with (mock.patch.object(container, "tracked", wraps=container.tracked) as tracked,
              mock.patch.object(container, "carried", wraps=container.carried) as carried):
            said = recipe.foreseen(record, dynamic.offered(None, record), choices, project=project, held={"examples": examples})
        assert len(said) == 6 and carried.call_count == walks and tracked.call_count == 1 + walks  # the walk asks Git again


def test_a_description_that_fails_leaves_the_list_of_the_commands(caplog):
    record = {"starts": [WEB]}
    with mock.patch.object(app, "plan", side_effect=RuntimeError(SECRET)):
        assert recipe.foreseen(record, dynamic.offered(None, record), None) == {}
    assert "RuntimeError" in caplog.text and SECRET not in caplog.text


# --- the three states ---------------------------------------------------------------------------------------------

def test_a_start_with_every_known_input_is_ready():
    row = described({"starts": [{**WEB, "port": 3000}]})
    assert (row["state"], row["reasons"]) == ("ready", [])
    assert row["recipe"]["port"] == 3000 and row["recipe"]["success"] == "http_answer"
    assert row["recipe"]["command"] == {"mode": "start", "family": "node"}  # its arguments stay out


def test_a_start_the_plan_refuses_is_incomplete_with_the_plan_own_gap():
    unsupported = {**start(".", "start", runner="nobody-prepares-this"), "argv": ["nobody-prepares-this"]}
    phone = {**start(".", "start"), "surface": "android"}
    for record, reason in (
        ({"starts": [unsupported]}, "start_runner_not_supported"),
        ({"starts": [start(".", "start", needs_build=True)]}, "build_command_missing"),
        ({"starts": [phone]}, "ui_execution_deferred:android"),
    ):
        planned = app.plan(record, verify=True)
        assert planned["apps"] == []
        row = described(record)
        assert row["state"] == "incomplete" and reasons(row)[0] == (reason, None), reason


def private(name: str) -> list[dict]:
    return [{"kind": "starts", "root": ".", "runner": None, "source": "project", "argv": ["npm", "run", "start"],
             "declared_in": "package.json#scripts.start", "env_profile": None, "env": {name: "user"}}]


def test_a_value_the_person_chose_to_supply_is_incomplete_until_it_is_written(tmp_path):
    project = write(tmp_path / "proj", {"package.json": "{}"})
    record = {"starts": [start(".", "start", port=3000)]}
    row = described(record, project, choices=private("DB_PASSWORD"))
    assert (row["state"], reasons(row)) == ("incomplete", [("value_missing", "DB_PASSWORD")])
    assert row["recipe"]["variables"] == [{"name": "DB_PASSWORD", "source": "user", "has_value": False}]
    commands.set_env_values(str(project), [{"kind": "starts", "root": ".", "values": {"DB_PASSWORD": SECRET}}])
    row = described(record, project, choices=private("DB_PASSWORD"))
    assert row["state"] == "ready" and SECRET not in json.dumps(row)
    assert row["recipe"]["variables"] == [{"name": "DB_PASSWORD", "source": "user", "has_value": True}]


def test_a_login_the_vault_does_not_give_stops_no_start_and_one_it_gives_is_delivered(tmp_path):
    project = write(tmp_path / "proj", {"package.json": "{}"})
    record = {"starts": [start(".", "start", port=3000)]}
    login = [{**private("")[0], "env": dict.fromkeys(recipe.LOGIN, "user")}]
    assert "user_vars" not in recipe.Needs(record, project, login).of(record["starts"][0])
    assert "value_missing" not in [kind for kind, _ in reasons(described(record, project, choices=login))]
    seen = explored(tmp_path, record, done(state="ready"), project=project, choices=login)
    assert [one["state"] for one in seen["apps"]] == ["ready"]  # explored as a visitor
    commands.set_env_values(str(project), [{"kind": "starts", "root": ".", "values": dict.fromkeys(recipe.LOGIN, SECRET)}])
    assert recipe.Needs(record, project, login).of(record["starts"][0])["user_vars"] == [(".", name) for name in sorted(recipe.LOGIN)]


def test_private_settings_of_another_command_are_incomplete(tmp_path):
    project = write(tmp_path / "proj", {"package.json": "{}"})
    changed = [{**private("DB_PASSWORD")[0], "argv": ["npm", "run", "old"]}]
    record = {"starts": [start(".", "start", port=3000)]}
    assert reasons(described(record, project, choices=changed))[0] == ("private_settings_unavailable", None)


@pytest.mark.parametrize("entry, reason, settled_by", [
    (image_start(service=None, port=None), "image_port", "built_image_ports"),
    (WEB, "process_port", "process_listener"),
    (start(".", "start"), "served_address", "listener_exit_or_live_process"),
])
def test_an_undeclared_port_is_to_verify_with_what_settles_it(entry, reason, settled_by):
    row = described({"starts": [entry]})
    assert row["state"] == "to_verify"
    assert row["reasons"] == [{"kind": reason, "state": "to_verify", "about": "port", "settled_by": settled_by}]


def test_a_variable_named_by_a_source_and_chosen_by_none_is_to_verify_and_never_required(tmp_path):
    project = tracked_project(tmp_path, {"package.json": "{}", ".env.example": "ONLY_EXAMPLE=x\nSHARED=y\n"})
    record = {
        "starts": [start(".", "start", port=3000)],
        "tests": [{"root": ".", "runner": "node:test", "declared_in": "package.json#scripts.test"}],
        "services": [
            {"name": name, "image": f"{name}:1", "ports": [], "declared_in": f"ci.yml#jobs.{job}.services.{name}",
             "job_env": {"LOG_FORMAT": value, "SHARED": "same"}}
            for job, name, value in (("one", "redis", "json"), ("two", "kafka", "text"))],
        "ci_steps": [{"declared_in": f"ci.yml#jobs.{job}.steps.1", "tests": "package.json#scripts.test", "test": True,
                      "env": {"ONLY_TEST": "1"}} for job in ("one", "two")],
    }
    row = described(record, project)
    found = {one["about"]: one["kind"] for one in row["reasons"] if one["kind"].startswith("variable")}
    assert found == {"LOG_FORMAT": "variable_sources_disagree", "ONLY_EXAMPLE": "variable_not_selected"}
    assert row["state"] == "to_verify"  # reading a name never says that it is required
    # what the person left out on purpose is no doubt
    left_out = [{**private("X")[0], "env": {"LOG_FORMAT": None, "ONLY_EXAMPLE": None}, "env_profile": "ci"}]
    assert not [one for one in described(record, project, choices=left_out)["reasons"]
                if one["kind"].startswith("variable")]


def test_a_service_the_plan_cannot_resolve_is_to_verify():
    service = {"name": "db", "image": "${{ matrix.db }}", "ports": [],
               "declared_in": "ci.yml#jobs.test.services.db"}
    record = {"starts": [start(".", "start", port=3000)], "services": [service],
              "tests": [{"root": ".", "runner": "node:test", "declared_in": "package.json#scripts.test"}],
              "ci_steps": [{"declared_in": "ci.yml#jobs.test.steps.1", "tests": "package.json#scripts.test", "test": True}]}
    [one] = described(record)["reasons"]
    assert (one["kind"], one["settled_by"]) == ("companion_unresolved", "start_without_it")
    assert one["gap"] == "service_unavailable"


def test_a_compose_sibling_that_cannot_run_as_declared_is_to_verify():
    db = {"name": "db", "image": "${REGISTRY}/pg", "ports": [], "declared_in": "docker-compose.yml#services.db"}
    row = described({"starts": [image_start("api", siblings=[db])]})
    assert [(one["kind"], one["gap"]) for one in row["reasons"]] == [("companion_unresolved", "service_unavailable")]


def two_jobs() -> dict:
    """A start beside the services of two jobs that give `LOG_FORMAT` two values, one of them in a job that is gone."""
    return {
        "starts": [start(".", "start", port=3000)],
        "tests": [{"root": ".", "runner": "node:test", "declared_in": "package.json#scripts.test"}],
        "services": [{"name": name, "image": f"{name}:1", "ports": [], "job_env": {"LOG_FORMAT": value},
                      "declared_in": f"ci.yml#jobs.{job}.services.{name}"}
                     for job, name, value in (("one", "redis", "json"), ("two", "kafka", "text"))],
        "ci_steps": [{"declared_in": f"ci.yml#jobs.{job}.steps.1", "tests": "package.json#scripts.test", "test": True}
                     for job in ("one", "two")]}


@pytest.mark.parametrize("env, kinds", [
    ({}, ["variable_sources_disagree"]),  # said once, as a variable and not also as a service
    ({"LOG_FORMAT": "ci:ci.yml#jobs.one"}, []),
    ({"LOG_FORMAT": None}, []),
    ({"LOG_FORMAT": "ci:ci.yml#jobs.old"}, ["variable_sources_disagree"]),  # its source is gone
    ({"LOG_FORMAT": None, "NOWHERE": "ci:ci.yml#jobs.old"}, ["variable_not_selected"]),
])
def test_a_choice_settles_a_variable_only_while_its_source_exists(tmp_path, env, kinds):
    project = tracked_project(tmp_path, {"package.json": "{}"})
    row = described(two_jobs(), project, choices=[{**private("X")[0], "env": env, "env_profile": "ci"}])
    assert [one["kind"] for one in row["reasons"]] == kinds


def test_an_image_does_not_receive_the_example_values_of_a_run_that_is_not_private(tmp_path):
    project = tracked_project(tmp_path, {"api/.env.example": "LABEL=x\nOWN=y\n"})
    record = {"starts": [image_start("api", env={"OWN": "1"})]}
    chosen = {"kind": "starts", "root": "api", "runner": None, "source": "project", "argv": None,
              "declared_in": record["starts"][0]["declared_in"], "env_profile": None,
              "env": {"LABEL": "example:api/.env.example", "OWN": "example:api/.env.example"}}
    row = described(record, project, choices=[chosen])
    assert reasons(row) == [("variable_not_delivered", "LABEL")]
    own = {"name": "OWN", "source": chosen["declared_in"], "has_value": True}  # Compose's own value wins
    assert row["recipe"]["variables"] == [{"name": "LABEL", "source": None, "has_value": False}, own]
    # a value the person supplies makes the run private, and a private run gives its files to the image
    commands.set_env_values(str(project), [{"kind": "starts", "root": "api", "values": {"TOKEN": SECRET}}])
    row = described(record, project, choices=[{**chosen, "env": {**chosen["env"], "TOKEN": "user"}}])
    assert (row["state"], reasons(row)) == ("ready", [])
    assert [one["name"] for one in row["recipe"]["variables"] if one["has_value"]] == ["LABEL", "OWN", "TOKEN"]


def test_an_empty_value_of_compose_is_no_value():
    [name] = described({"starts": [image_start("api", env={"API_KEY": ""})]})["recipe"]["variables"]
    assert name["has_value"] is False


def test_a_service_the_ci_gives_under_the_same_name_is_the_one_that_runs(tmp_path):
    def db(image: str, where: str) -> dict:
        return {"name": "db", "image": image, "ports": [], "declared_in": where}

    record = {"starts": [image_start(".", siblings=[db("postgres:16", "docker-compose.yml#services.db")])],
              "services": [db("mysql:8", "ci.yml#jobs.a.services.db")]}
    row = described(record)
    assert row["recipe"]["services"] == [{"name": "db", "source": "ci.yml#jobs.a.services.db"}]
    assert reasons(row) == [("companion_unresolved", "docker-compose.yml#services.db")]
    record["services"][0]["image"] = "postgres:16"
    assert described(record)["state"] == "ready"


def test_a_service_without_a_password_the_ci_computes_stays_a_doubt_whatever_the_start_gets(tmp_path):
    project = tracked_project(tmp_path, {"package.json": "{}"})
    given = {"POSTGRES_PASSWORD": "$CI_DB_PASSWORD"}
    record = {"starts": [start(".", "start", port=3000)], "services": [
        {"name": "db", "image": "postgres:16", "ports": [], "env": given, "job_env": given,
         "computed": ["POSTGRES_PASSWORD"], "declared_in": ".gitlab-ci.yml#test.services.0"}]}
    row = described(record, project, choices=[{**private("X")[0], "env": {"POSTGRES_PASSWORD": None}}])
    assert [(one["kind"], one["gap"]) for one in row["reasons"]] == [("companion_unresolved", "service_incomplete")]


def test_a_chosen_private_file_the_copy_does_not_carry_is_incomplete(tmp_path):
    project = tracked_project(tmp_path, {"package.json": "{}", ".gitignore": ".env\n"})
    write(project, {".env": "DB_PASSWORD=x\n"})  # ignored: it stays on the computer
    record = {"starts": [start(".", "start", port=3000)]}
    for choice, about in (({"env": {"DB_PASSWORD": "dotenv:.env"}}, "DB_PASSWORD"),
                          ({"env": {}, "file_env": {".env": ["DB_PASSWORD"]}}, ".env")):
        row = described(record, project, choices=[{**private("X")[0], **choice}])
        assert (row["state"], reasons(row)) == ("incomplete", [("private_settings_unavailable", about)])
    (project / ".gitignore").unlink()  # neither tracked nor ignored: the copy carries it
    for choice in ({"env": {"DB_PASSWORD": "dotenv:.env"}}, {"env": {}, "file_env": {".env": ["DB_PASSWORD"]}}):
        assert described(record, project, choices=[{**private("X")[0], **choice}])["state"] == "ready"


def test_the_text_of_a_saved_choice_nothing_confirms_stays_out(tmp_path):
    project = tracked_project(tmp_path, {"package.json": "{}"})
    chosen = {**private("X")[0], "env": {"DB_PASSWORD": f"dotenv:/home/{SECRET}/.env"},
              "ci_steps": [f"API_KEY={SECRET} npm run x"]}
    row = described({"starts": [start(".", "start", port=3000)]}, project, choices=[chosen])
    assert ("companion_unresolved", "ci_steps") in reasons(row) and SECRET not in json.dumps(row)
    assert row["recipe"]["variables"][0]["source"] == "dotenv:outside"
    recipe.gone(tmp_path / "runs", {**chosen, "declared_in": SECRET})
    assert SECRET not in (tmp_path / "runs" / recipe.FILE).read_text(encoding="utf-8")


def chosen_image(entry: dict, **more) -> list[dict]:
    return [{"kind": "starts", "root": entry["root"], "runner": None, "source": "project", "argv": None,
             "declared_in": entry["declared_in"], "env_profile": None, "env": {}, **more}]


def test_an_image_that_cannot_take_its_private_settings_is_incomplete_and_the_run_says_the_same(tmp_path):
    project = tracked_project(tmp_path, {"package.json": "{}", ".env": "DB_PASSWORD=x\n"})
    commands.set_env_values(str(project), [{"kind": "starts", "root": ".", "values": {"TOKEN": SECRET}}])
    entry = image_start()
    record = {"starts": [entry],
              "tests": [{"root": ".", "runner": "node:test", "declared_in": "package.json#scripts.test"}],
              "ci_steps": [{"declared_in": "ci.yml#jobs.a.steps.1", "tests": "package.json#scripts.test",
                            "argv": ["cp", "a", "b"]}]}
    beside_steps = chosen_image(entry, env={"TOKEN": "user"})
    row = described(record, project, choices=beside_steps)
    assert (row["state"], reasons(row)[0]) == ("incomplete", ("private_settings_unavailable", None))
    built = {"state": "built", "image": "daodan-app-1", "exposed_ports": [], "registry_entry": None, "gaps": []}
    stopped = Played(result={"state": "gap", "cause": container.not_isolated("daodan-app-0"), "remedy": "x"})
    explored(tmp_path, record, stopped, built=built, project=project, choices=beside_steps)
    assert ends(pair(tmp_path)[1]) == ("not_started", "preparation", ["private_settings_unavailable"], False)

    alone = described(record, project, choices=chosen_image(entry, env={"TOKEN": "user"}, ci_steps=[]))
    assert alone["state"] == "ready"  # the steps turned off, as the App suggests

    del record["ci_steps"]
    of_file = chosen_image(entry, env={"TOKEN": None}, file_env={".env": ["DB_PASSWORD"]})
    row = described(record, project, choices=of_file)
    assert (row["state"], reasons(row)) == ("incomplete", [("private_settings_unavailable", ".env")])
    entry["image"]["binds"] = [".env:/app/.env"]
    assert described(record, project, choices=of_file)["state"] == "ready"


def test_an_image_built_outside_the_project_is_incomplete_and_leaves_no_path_of_the_computer():
    for path in ("/home/somebody/shared", "../shared"):
        entry = image_start(path)
        entry["root"] = "api"
        row = described({"starts": [entry]})
        assert (row["state"], reasons(row)) == ("incomplete", [("image_outside_project", None)])
        assert (row["recipe"]["command"]["context"], "shared" in json.dumps(row)) == ("outside", False)


@pytest.mark.parametrize("explore", [True, False])
@pytest.mark.parametrize("pilot", ["electron", "tauri"])
def test_a_start_that_opens_a_window_has_no_port_to_find(pilot, explore):
    row = described({"starts": [{**start(".", "start"), "surface": "webview", "pilot": pilot}]}, explore=explore)
    assert (row["state"], row["recipe"]["success"]) == ("ready", "window")


def test_a_start_refused_for_the_surface_of_its_unit_gives_that_reason():
    record = {"starts": [start("app", "start")]}
    planned = app.plan(record, verify=True, units=[
        {"paths": ["app"], "kind": "npm-package", "name": "app", "technologies": ["android"]}])
    assert planned["apps"] == []
    [attempt] = recipe.recipes(record, planned)
    assert reasons(attempt.row)[0] == ("ui_execution_deferred:android", None)
    entry = {**start("app", "start"), "needs_build": False}
    gap = {"kind": "ui_execution_deferred:android", "path": "app/build.gradle", "root": "./app"}
    assert recipe._refusal(entry, {"gaps": [gap]}, {}) == gap["kind"]
    assert recipe._refusal(entry, {"gaps": []}, {}) == "not_planned"  # never a build nobody needs


def test_incomplete_wins_over_to_verify_and_keeps_every_reason(tmp_path):
    project = write(tmp_path / "proj", {"package.json": "{}"})
    row = described({"starts": [start(".", "start")]}, project, choices=private("DB_PASSWORD"))
    assert row["state"] == "incomplete"
    assert reasons(row) == [("value_missing", "DB_PASSWORD"), ("served_address", "port")]


# --- the outcome beside the prediction ----------------------------------------------------------------------------

def test_the_prediction_is_written_before_the_run_and_the_outcome_after_it(tmp_path):
    seen = []

    def played(project, command, **options):
        seen.extend(rows(tmp_path))
        return done(state="ready")(project, command, **options)

    explored(tmp_path, {"starts": [start(".", "start", port=3000)]}, played)
    assert [one["event"] for one in seen] == ["predicted"]
    predicted, ended = pair(tmp_path)
    assert (predicted["snapshot"], predicted["state"]) == ("snapshot", "ready")
    assert ends(ended) == ("ready", None, [], True) and ended["reused"] is False


@pytest.mark.parametrize("record, expected", [
    ({"state": "exited", "exit": 1}, ("not_started", "launch", ["app_not_started"], True)),
    ({"state": "not_launched", "detail": SECRET}, ("not_started", "launch", ["app_not_started"], None)),
    ({"state": "port_in_use"}, ("not_started", "launch", ["app_port_in_use"], False)),
    ({"state": "not_ready"}, ("not_started", "readiness", ["not_ready"], True)),
    ({"state": "no_address", "address": None, "port": None}, ("not_started", "readiness", ["port_not_declared"], True)),
])
def test_a_failed_start_says_where_it_stopped_and_whether_it_was_launched(tmp_path, record, expected):
    explored(tmp_path, {"starts": [{**WEB, "port": 3000}]}, done(1, **record), picked=None, choices=[])
    assert ends(pair(tmp_path)[1]) == expected
    assert SECRET not in (tmp_path / "runs" / recipe.FILE).read_text(encoding="utf-8")


def test_a_failed_build_or_environment_stops_before_the_launch(tmp_path):
    record = {"starts": [start(".", "start", port=3000, needs_build=True)],
              "builds": [{"root": ".", "runner": "npm", "argv": ["npm", "run", "build"],
                          "declared_in": "package.json#scripts.build"}]}
    explored(tmp_path / "a", record, Played({}, {"execute.log": "DAODAN-APP 0 build 2 3\n"}), choices=[])
    assert ends(pair(tmp_path / "a")[1]) == ("not_started", "build", ["build_failed"], False)
    explored(tmp_path / "b", record, Played({}, {"execute.log": "DAODAN-ENVIRONMENT 0 failed\n"}), choices=[])
    assert ends(pair(tmp_path / "b")[1]) == ("not_started", "preparation", ["module_environment_failed"], False)


def test_a_verification_that_fails_after_the_start_is_not_a_failed_start(tmp_path):
    record = {"starts": [start(".", "start", port=3000)],
              "tests": [{"root": ".", "runner": "node:test", "argv": ["npm", "run", "test"],
                         "declared_in": "package.json#scripts.test"}]}
    log = "DAODAN-MODULE 0 test 0 1\nDAODAN-APP 0 exit 0 3\n"
    explored(tmp_path, record, Played({"app-0.json": driver(state="ready")}, {"execute.log": log}),
             picked=dynamic.offered(None, record))
    state, stopped_at, causes, launched = ends(pair(tmp_path)[1])
    assert (state, stopped_at, launched) == ("not_verified", "verification", True) and causes


def test_an_image_without_a_port_keeps_the_doubt_and_its_answer(tmp_path):
    """The case of Bank of Anthos: the Dockerfile exposes nothing, and only the built image can tell."""
    record = {"starts": [image_start(service=None, port=None)]}
    built = {"state": "built", "image": "daodan-app-1", "exposed_ports": [], "registry_entry": None, "gaps": []}
    explored(tmp_path, record, built=built, choices=[])
    predicted, ended = pair(tmp_path)
    assert reasons(predicted) == [("image_port", "port")]
    assert ends(ended) == ("not_started", "build", ["image_port_missing"], False)


def test_a_failed_image_build_reaches_its_start_through_the_dockerfile(tmp_path):
    record = {"starts": [image_start(service="api", port=3000)]}
    built = {"state": "failed", "dockerfile": "Dockerfile", "line": 4, "cause": SECRET, "gaps": []}
    explored(tmp_path, record, built=built, choices=[])
    assert ends(pair(tmp_path)[1]) == ("not_started", "build", ["image_build_failed"], False)
    asked = {**built, "asked": [{"host": "registry-1.docker.io", "port": "443"}],
             "gaps": [{"kind": "approval_required", "hosts": ["registry-1.docker.io"], "detail": "approve"}]}
    explored(tmp_path / "asked", record, built=asked, choices=[])
    ended = pair(tmp_path / "asked")[1]
    assert ends(ended) == ("not_started", None, [], None) and ended["environment"] == ["approval_required"]


def test_a_refused_start_is_recorded_as_stopped_in_the_plan(tmp_path):
    explored(tmp_path, {"starts": [start(".", "start", needs_build=True)]})
    predicted, ended = pair(tmp_path)
    assert predicted["state"] == "incomplete"
    assert ends(ended) == ("not_started", "plan", ["build_command_missing"], False)


def test_a_missing_value_stops_only_its_own_start_and_is_the_predicted_reason(tmp_path):
    record = {"starts": [start(".", "start", port=3000), start("api", "start", port=4000)]}
    chosen = [*private("DB_PASSWORD"), {"kind": "starts", "root": "api", "runner": None, "source": "project",
                                        "argv": ["npm", "run", "start"], "declared_in": "api/package.json#scripts.start"}]
    seen = explored(tmp_path, record, done(state="ready"), choices=chosen)
    assert [one["state"] for one in seen["apps"]] == ["not_started", "ready"]
    first, second = (one for one in rows(tmp_path) if one["event"] == "ended")
    assert ends(first) == ("not_started", "preparation", ["value_missing"], False)
    assert ends(second) == ("ready", None, [], True)


def typed(root: str, kind: str = "starts", **more) -> dict:
    return {**start(root, "start", **more), "declared_in": commands.FILE, "source": "user"}


@pytest.mark.parametrize("options", [{}, {"choices": []}])
def test_a_start_whose_own_run_stopped_whole_takes_nothing_from_another(tmp_path, options):
    """Two typed starts share the declaration `project.daodan`: the gap of one is not the cause of the other."""
    service = {"name": "db", "image": "postgres:16", "ports": [], "declared_in": "ci.yml#jobs.a.services.db"}
    record = {"starts": [typed("api", port=3000), typed("web", port=4000)], "services": [service],
              "tests": [{"root": "api", "runner": "node:test", "declared_in": "api/package.json#scripts.test"}],
              "ci_steps": [{"declared_in": "ci.yml#jobs.a.steps.1", "tests": "api/package.json#scripts.test", "test": True}]}
    played = [done(1, state="not_ready"), Played(result={"state": "failed", "cause": SECRET, "remedy": "x"})]
    explored(tmp_path, record, lambda *args, **more: played.pop(0)(*args, **more), **options)
    assert not played  # each start had its own run
    first, second = (one for one in rows(tmp_path) if one["event"] == "ended")
    assert ends(second) == ("not_started", None, ["app_not_started"], None)
    assert "app_not_started" not in first["causes"]


@pytest.mark.parametrize("killed", [False, True])
@pytest.mark.parametrize("state, expected", [
    ("not_ready", ("not_started", "readiness", ["not_ready"], True)),
    ("port_in_use", ("not_started", "launch", ["app_port_in_use"], False))])
def test_a_failed_typed_test_is_not_the_cause_of_a_typed_start(tmp_path, killed, state, expected):
    record = {"starts": [typed(".", port=3000)],
              "tests": [{"root": ".", "runner": "node:test", "argv": ["npm", "run", "test"], "source": "user",
                         "declared_in": commands.FILE}]}
    log = "DAODAN-MODULE 0 test 0 1\nDAODAN-APP 0 exit 1 3\n"
    memory = "DAODAN-MEMORY - begin - 0\nDAODAN-MEMORY 0 test 0 1\n" if killed else ""
    seen = explored(tmp_path, record, Played({"app-0.json": driver(state=state)}, {"execute.log": memory + log}),
                    picked=dynamic.offered(None, record))
    assert ("memory_limit_reached" in {gap["kind"] for gap in seen["gaps"]}) is killed
    assert ends(pair(tmp_path)[1]) == expected


def test_a_dockerfile_two_starts_share_names_neither(tmp_path):
    api, web = image_start("api"), image_start("web", service="web")
    api["image"]["dockerfile"] = web["image"]["dockerfile"] = "docker/Dockerfile"
    asked = {"state": "failed", "cause": "x", "asked": [{"host": "h", "port": "443"}],
             "gaps": [{"kind": "approval_required", "hosts": ["h"], "detail": "approve"}]}
    with mock.patch.object(container, "build_image", side_effect=[{"state": "failed", "cause": "x", "gaps": []}, asked]):
        built = container.build_image
        with mock.patch.object(container, "remove_image"), \
                mock.patch.object(container, "free_memory", return_value=64 * 2**30):
            app.explore(tmp_path / "manifest.sqlite", write(tmp_path / "proj", {"package.json": "{}"}),
                        {"starts": [api, web]}, "snapshot", tmp_path / "runs", engine=ENGINE, choices=[])
    assert built.call_count == 2
    ended = [one for one in rows(tmp_path) if one["event"] == "ended"]
    assert [(one["stopped_at"], one["causes"]) for one in ended] == [(None, []), (None, [])]


def test_memory_that_ran_out_without_a_voice_names_no_step():
    one = {"root": ".", "declared_in": "package.json#scripts.start"}
    attempt = recipe.Attempt({}, one)
    seen = {"state": "ran", "apps": [{"root": ".", "state": "not_started"}],
            "gaps": [{"kind": "memory_limit_reached", "path": one["declared_in"]}]}
    said = recipe._ending(attempt, {"apps": [one], "gaps": []}, seen)
    assert (said["stopped_at"], said["causes"], said["launched"]) == (None, ["memory_limit_reached"], None)


def test_a_run_that_stops_whole_says_nothing_of_a_start(tmp_path):
    record = {"starts": [start(".", "start", port=3000)]}
    explored(tmp_path, record, Played(result={"state": "gap", "cause": "no engine", "remedy": "start it"}))
    assert ends(pair(tmp_path)[1]) == ("gap", None, [], None)


def test_an_exception_ends_the_attempts_and_an_interruption_leaves_them_open(tmp_path):
    record = {"starts": [start(".", "start", port=3000)]}
    with pytest.raises(RuntimeError):
        explored(tmp_path / "failed", record, mock.Mock(side_effect=RuntimeError(SECRET)))
    assert ends(pair(tmp_path / "failed")[1]) == ("failed", None, ["explore_failed"], None)
    with pytest.raises(KeyboardInterrupt):
        explored(tmp_path / "stopped", record, mock.Mock(side_effect=KeyboardInterrupt))
    [predicted] = rows(tmp_path / "stopped")
    assert predicted["event"] == "predicted"


def test_a_kept_result_is_a_new_attempt_marked_reused(tmp_path):
    record, project = {"starts": [start(".", "start", port=3000)]}, tmp_path / "proj"
    write(project, {"package.json": "{}"})
    first = explored(tmp_path, record, done(state="ready"), project=project, graphs={})
    again = explored(tmp_path, record, mock.Mock(side_effect=AssertionError("started twice")), project=project, graphs={})
    assert not first.get("reused") and again["reused"] is True
    one, two = (row for row in rows(tmp_path) if row["event"] == "ended")
    assert one["attempt"] != two["attempt"]
    assert (one["reused"], two["reused"]) == (False, True) and ends(one) == ends(two)


def test_a_chosen_start_no_longer_offered_is_recorded(tmp_path):
    recipe.gone(tmp_path / "runs", {**private("X")[0]})
    predicted, ended = pair(tmp_path)
    assert (predicted["state"], reasons(predicted)) == ("incomplete", [("chosen_command_gone", None)])
    assert ends(ended) == ("not_started", "plan", ["chosen_command_gone"], False)


# --- what the record must not do ----------------------------------------------------------------------------------

def test_no_value_argument_or_output_reaches_the_record(tmp_path):
    project = tracked_project(tmp_path, {"package.json": "{}", ".env.example": f"LABEL={SECRET}-example\n",
                                         ".env": f"KEY={SECRET}-dotenv\n"})
    commands.set_env_values(str(project), [{"kind": "starts", "root": ".", "values": {"TOKEN": f"{SECRET}-user"}}])
    entry = {**start(".", "start"), "argv": ["npm", "run", "start", "--", f"--key={SECRET}-argument"]}
    sibling = {"name": "db", "image": "postgres:16", "ports": [], "env": {"PASSWORD": f"{SECRET}-service"},
               "declared_in": "docker-compose.yml#services.db"}
    image = image_start("api", port=None, env={"API_KEY": f"{SECRET}-image"}, siblings=[sibling])
    image["image"]["args"] = {"NPM_TOKEN": f"{SECRET}-build"}
    image["image"]["binds"] = ["./conf:/etc/conf"]
    job = {"name": "redis", "image": "redis:7", "ports": [], "declared_in": "ci.yml#jobs.test.services.redis",
           "job_env": {"CI_KEY": f"{SECRET}-ci"}}
    chosen = [{**private("TOKEN")[0], "argv": entry["argv"], "env_profile": "ci",
               "env": {"TOKEN": "user", "LABEL": "example:.env.example", "KEY": "dotenv:.env"}},
              {"kind": "starts", "root": "api", "runner": None, "source": "project", "argv": None,
               "declared_in": image["declared_in"]}]
    record = {"starts": [entry, image], "services": [job]}
    app.plan(record, project=project)  # the check of the example loads its scanner here, not under the doubles
    explored(tmp_path, record, done(1, state="exited", exit=1), project=project,
             built={"state": "failed", "cause": SECRET, "gaps": []}, choices=chosen)
    written = (tmp_path / "runs" / recipe.FILE).read_text(encoding="utf-8")
    assert SECRET not in written
    for name in ("TOKEN", "LABEL", "KEY", "API_KEY"):
        assert f'"{name}"' in written, name
    assert '"path": "conf"' in written and '"name": "db"' in written


def test_the_record_changes_neither_the_plan_nor_the_key_nor_the_run(tmp_path):
    record = {"starts": [{**WEB, "port": 3000}, image_start("api", port=None)]}
    built = {"state": "failed", "cause": "x", "gaps": []}
    project = write(tmp_path / "proj", {"package.json": "{}"})

    def run(folder: Path) -> tuple:
        played = done(state="ready")
        seen = explored(folder, record, played, built=built, project=project, graphs={})
        given = {key: value for key, value in played.given.items() if key in ("command", "prepare", "secret_env")}
        kept = folder / "runs/explore.json"
        return seen["apps"], seen["gaps"], given, json.loads(kept.read_text())["key"] if kept.exists() else None

    before = app.plan(record, project=project)
    recorded = run(tmp_path / "with")
    assert recorded[-1]
    with mock.patch.object(recipe, "predict", return_value=[]), mock.patch.object(recipe, "ended"):
        assert run(tmp_path / "without") == recorded
    assert app.plan(record, project=project) == before


def test_a_record_that_cannot_be_written_or_a_recipe_that_fails_changes_no_run(tmp_path, caplog):
    record = {"starts": [start(".", "start", port=3000)]}
    write(tmp_path / "runs", {f"{recipe.FILE}/occupied": ""})  # a folder in the record's place
    assert explored(tmp_path, record, done(state="ready"))["apps"][0]["state"] == "ready"
    with mock.patch.object(recipe, "recipes", side_effect=KeyError(SECRET)):
        assert explored(tmp_path / "other", record, done(state="ready"))["apps"][0]["state"] == "ready"
    assert "KeyError" in caplog.text and SECRET not in caplog.text


def test_an_outcome_that_cannot_be_written_changes_no_run(tmp_path, caplog):
    write_row, record = recipe._write, {"starts": [start(".", "start", port=3000)]}

    def full(folder: Path, written: list[dict]) -> None:
        if written[-1]["event"] == "ended":
            raise OSError(SECRET)
        write_row(folder, written)

    with mock.patch.object(recipe, "_write", full):
        assert explored(tmp_path, record, done(state="ready"))["apps"][0]["state"] == "ready"
        recipe.gone(tmp_path / "gone", private("X")[0])
    assert [one["event"] for one in rows(tmp_path)] == ["predicted"]
    assert caplog.text.count("OSError") == 2 and SECRET not in caplog.text


def test_a_typed_assignment_and_a_remote_context_leave_no_value_in_the_record(tmp_path):
    typed_secret = {**typed("web"), "runner": f"API_KEY={SECRET}", "argv": [f"API_KEY={SECRET}", "npm", "start"]}
    accepted = {**typed_secret, "root": "job"}  # in a Python project any first word is taken
    address = f"https:/user:{SECRET}@example.org/o/r.git#main"
    record = {"starts": [typed_secret, accepted, image_start(address)],
              "units": [{"root": "job", "kind": "python-project", "name": "job"}]}
    assert "job" in {one["root"] for one in app.plan(record)["apps"]}
    explored(tmp_path, record, built={"state": "failed", "cause": SECRET, "gaps": []}, choices=[])
    assert SECRET not in (tmp_path / "runs" / recipe.FILE).read_text(encoding="utf-8")
    remote = next(one for one in rows(tmp_path) if one.get("root") == "remote")
    assert remote["recipe"]["command"] == {"mode": "image", "family": "image", "dockerfile": "remote",
                                           "context": "remote"}
