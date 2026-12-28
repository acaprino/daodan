"""The black box `compose_services` (`daodan.core.delegated_tasks.compose_services`): which module each Compose service starts.

Covers its calls (the modules in every one, the services in as many as its count holds, none for a project with no service),
its answer checked against the input (the graph's ids in place of the numbers, what does not fit dropped, the services left
without one told), its input from what Compose resolved, its record beside a snapshot and the relation the map draws of it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import delegated_tasks, mcp_service, modules, pipeline, premap, secret_mask, snapshot, visual  # noqa: E402
from daodan.core.delegated_tasks import commands, compose_services as box  # noqa: E402
from daodan.core.pipeline import Context, FindModules, RecognizeStack, events  # noqa: E402
from daodan.core.snapshot_store import resolve_run_snapshot  # noqa: E402
from model_answers import answered, npm_package  # noqa: E402
from test_boxes import SECRET, Said, masked  # noqa: E402,F401  (`masked`: a stand-in that masks `SECRET` in every text)
from test_codebase_map_dynamic_javascript import write  # noqa: E402

CHECK = secret_mask.masked  # the real one, which `masked` replaces in every test
COMPOSE = """services:
  admin:
    image: example/shop-admin
    depends_on: [db]
  api:
    build: {context: ./api}
  db:
    image: postgres:16
"""


def module(at: int, name: str, **said) -> dict:
    return {"at": at, "id": name.lower(), "name": name, "kind": "npm-package", "folder": name.lower(),
            "manifest": f"{name.lower()}/package.json", "files": 4, "starts": False, **said}


def service(at: int, name: str, **said) -> dict:
    return {"at": at, "id": f"{name}-service", "name": name, "file": "compose.yaml", "image": f"{name}:1", "build": None,
            "command": None, "after": [], **said}


def given(listed, services) -> dict:
    return {"schema": box.INPUT, "project": "example/shop", "modules": list(listed), "services": list(services)}


def answer(*said) -> str:
    return json.dumps({"services": [{"service": at, "whose": whose, "module": of} for at, whose, of in said]})


def test_the_services_go_in_one_call_after_the_modules_and_each_answer_gets_the_graph_s_ids():
    asked = given([module(3, "Admin", starts=True), module(4, "Lib")],
                  [service(1, "web", image=None, build={"folder": ".", "dockerfile": "docker/web.Dockerfile"},
                           command="node server.js", after=[2]),
                   service(2, "db"), service(5, "tool", image=None, build={"folder": "tool", "dockerfile": None}),
                   service(6, "cloud", image=None)])
    engine = Said(answer((1, "project", 3), (2, "others", 0), (5, "project", 0), (6, "others", 0)))
    record = delegated_tasks.run(box.TASK, asked, engine)
    assert record["state"] == "ran" and record["gaps"] == [] and len(engine.tasks) == 1
    assert engine.tasks[0]["prompt"].splitlines() == [
        "Project: example/shop", "", "## Modules",
        "[3] Admin: npm-package, folder admin, admin/package.json, 4 source files, starts a program",
        "[4] Lib: npm-package, folder lib, lib/package.json, 4 source files",
        "", "## Services",
        "[1] web: built from . with docker/web.Dockerfile, command node server.js, in compose.yaml, waits for [2]",
        "[2] db: image db:1, in compose.yaml",
        "[5] tool: built from tool with its own Dockerfile, in compose.yaml",
        "[6] cloud: no image, in compose.yaml"]
    assert record["output"]["services"] == [
        {"id": "web-service", "whose": "project", "module": "admin"},
        {"id": "db-service", "whose": "others", "module": None},
        {"id": "tool-service", "whose": "project", "module": None},  # made here, by no module of the list
        {"id": "cloud-service", "whose": "others", "module": None}]


def test_what_does_not_fit_the_list_is_dropped_and_its_service_is_told():
    asked = given([module(5, "Admin")], [service(1, "web"), service(2, "db"), service(3, "mail"), service(4, "job")])
    record = delegated_tasks.run(box.TASK, asked, Said(answer(
        (1, "project", 5), (1, "others", 0),  # twice
        (2, "others", 5),  # somebody else's, and a module of the project
        (3, "project", 1),  # a service is no module
        (9, "others", 0))))  # no service
    assert record["output"]["services"] == [{"id": "web-service", "whose": "project", "module": "admin"}]
    *dropped, unanswered = record["gaps"]
    assert [gap["kind"] for gap in dropped] == ["box_modules_dropped"] * 4
    assert [gap["detail"].partition(") ")[2] for gap in dropped] == [
        "is answered twice: the first answer stays", "is somebody else's product and a module of the project",
        "starts [1], which is no module of the list", "is no service of the list"]
    assert unanswered == {"kind": "box_modules_unanswered", "detail": "3 Compose services have no answer: db, mail, job"}


def test_more_services_than_a_call_holds_go_in_several_and_each_call_holds_the_modules(monkeypatch):
    asked = given([module(9, "Admin")], [service(at, f"s{at}") for at in range(1, 7)])
    whole, = box.texts(asked)
    head, lines = whole.partition("\n[1] ")[0], whole.partition("## Services\n")[2].splitlines(keepends=True)
    monkeypatch.setattr(commands, "PIECE", len(head) + sum(map(len, lines[:3])))  # three services a call
    parts = box.texts(asked)
    assert len(parts) == 2 and all(part.startswith(head) for part in parts)
    assert "".join(part.removeprefix(head) for part in parts) == whole.removeprefix(head)

    class Half(Said):
        def run(self, task, say=lambda kind, **data: None, cancelled=lambda: False):
            self.state = "failed" if "[4] " in task["prompt"] else "done"
            return super().run(task)

    half = delegated_tasks.run(box.TASK, asked, Half(answer(*((at, "others", 0) for at in (1, 2, 3)))))
    assert half["state"] == "ran" and [one["id"] for one in half["output"]["services"]] == ["s1-service", "s2-service", "s3-service"]
    assert [gap["kind"] for gap in half["gaps"]] == ["box_engine_failed", "box_modules_unanswered"]
    monkeypatch.setattr(commands, "PIECE", 1)  # shorter than the modules alone: a service a call, none is lost
    assert len(box.texts(asked)) == 6
    none = delegated_tasks.run(box.TASK, asked, Said("", state="failed"))
    assert none["state"] == "failed" and none["output"] is None


def test_the_input_is_what_compose_resolved_of_each_service_on_the_modules_of_the_graph(tmp_path):
    """The image a second file gives a service, its build, its command and the services it waits for, as the unit of the
    pre-map holds them; the value of an env file stays a name."""
    from daodan.core import compose_env
    project = write(tmp_path / "shop", {
        "compose.yaml": COMPOSE, "admin/package.json": '{"name": "shop-admin"}', "admin/main.js": "console.log(1)\n",
        "api/package.json": '{"name": "shop-api"}', "api/Dockerfile": "FROM node\n"})
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    token = compose_env.placeholder(".env", {"TOKEN": "hunter2"}).strip().partition("=")[2]
    model = {"services": {
        "admin": {"image": "example/shop-admin:2", "depends_on": {"db": {"condition": "service_started"}},
                  "entrypoint": ["node", "main.js"], "command": ["--token", token, "a\n  b"]},
        "api": {"image": "example/shop-api", "build": {"context": "/work/api", "dockerfile": "Dockerfile"}},
        "db": {"image": "postgres:16", "command": "x" * 500},
        "jobs": {"build": {"context": "/work/api", "dockerfile_inline": "FROM node"},
                 "depends_on": {f"step{n}": {"condition": "service_started"} for n in range(9)}},
        **{f"step{n}": {"image": "busybox"} for n in range(9)}}}

    def runner(calls):
        return [{"returncode": 0, "stdout": "\n".join(model["services"]) if "--services" in one["argv"] else json.dumps(model),
                 "stderr": "", "root": "/work"} for one in calls]

    with answered(premap.npm, [npm_package("admin", "shop-admin"), npm_package("api", "shop-api")]):
        record = premap.write(manifest, sources=(premap.npm, premap.compose), runner=runner)
    graph = modules.sync_with_premap(manifest, record)
    read = box.given(manifest, graph=graph, premap_record=record)
    assert read["project"] == "shop"  # no repository: the folder's name
    listed = {one["name"]: one for one in read["modules"]}
    assert set(listed) == {"shop-admin", "shop-api"} and listed["shop-admin"]["folder"] == "admin"
    services = {one["name"]: one for one in read["services"]}
    assert services["admin"] == {
        "at": services["admin"]["at"], "id": services["admin"]["id"], "name": "admin", "file": "compose.yaml",
        "image": "example/shop-admin:2", "build": None, "command": "node main.js --token ${TOKEN} a b",
        "after": [services["db"]["at"]]}
    assert services["api"]["image"] is None and services["api"]["build"] == {"folder": "api", "dockerfile": "api/Dockerfile"}
    assert len(services["db"]["command"]) == box.COMMAND
    assert services["jobs"]["build"] == {"folder": "api", "dockerfile": None}  # its Dockerfile is in the Compose file
    assert len(services["jobs"]["after"]) == box.AFTER
    numbers = [one["at"] for one in [*read["modules"], *read["services"]]]
    assert len(set(numbers)) == len(numbers) == 2 + len(model["services"])
    named = {**graph, "binding": {**graph["binding"], "git": {"repository": "example/shop"}}}
    assert box.given(manifest, graph=named, premap_record=record)["project"] == "example/shop"
    assert not any(one["starts"] for one in read["modules"])
    starts = [{"root": "admin", "argv": ["node", "main.js"]}, {"mode": "image", "image": {"dockerfile": "api/Dockerfile"}}]
    assert all(one["starts"] for one in box.given(manifest, graph=graph, premap_record={**record, "starts": starts})["modules"])


def test_the_command_passes_the_secret_check_whole_before_it_is_cut():
    """A secret that the cut leaves in halves is no secret for the check of the prompt."""
    before = "x" * (box.COMMAND - len("serve ") - 6)
    said = box._runs({"command": ["serve", before, SECRET]}, "compose.yaml")["command"]
    assert said == f"serve {before} *****" and len(said) == box.COMMAND


def test_a_word_of_the_command_passes_the_secret_check_as_an_item_of_a_list(monkeypatch):
    """The check reads `NAME=value` in an item of a YAML list, not among the words of a line."""
    monkeypatch.setattr(secret_mask, "masked", CHECK)
    value = "0123456789abcdef" * 2
    said = box._runs({"entrypoint": ["env"], "command": [f"DB_PASSWORD={value}", "serve"]}, "compose.yaml")["command"]
    assert said == f"env DB_PASSWORD={'*' * len(value)} serve"


def test_a_project_with_no_service_reads_nothing_and_asks_nothing(monkeypatch, tmp_path):
    from daodan.core.delegated_tasks import runnable
    monkeypatch.setattr(runnable, "_nodes", lambda *_: pytest.fail("no file is read"))
    graph = {"modules": [{"id": "shop", "name": "shop", "provenance": "build", "kind": "npm-package", "paths": ["."]}],
             "binding": {"root": "/home/jane/shop"}}
    read = box.given(tmp_path / "manifest.sqlite", graph=graph, premap_record={})
    assert (read["project"], read["modules"], read["services"]) == ("shop", [], [])
    engine = Said("")
    record = delegated_tasks.run(box.TASK, read, engine)
    assert record["state"] == "ran" and record["output"] == {"services": []} and engine.tasks == [] == record["gaps"]


def test_a_module_without_a_manifest_has_no_word_for_it_and_an_input_without_a_field_is_refused():
    module = {"at": 1, "id": "m", "name": "agent", "kind": "python-project", "folder": "agent", "manifest": None, "files": 6, "starts": False}
    service = {"at": 2, "id": "s", "name": "db", "file": "compose.yaml", "image": "postgres:16", "build": None, "command": None, "after": []}
    read = {"schema": box.INPUT, "project": "shop", "modules": [module], "services": [service]}
    said, = box.texts(read)
    assert "[1] agent: python-project, folder agent, 6 source files\n" in said and "[2] db: image postgres:16, in compose.yaml" in said
    assert box.TASK.accepts(read)
    for key, one in [("modules", module), ("services", service)]:
        for field in one:
            assert not box.TASK.accepts({**read, key: [{name: value for name, value in one.items() if name != field}]}), field


def test_the_record_is_fresh_while_its_sources_are_and_the_map_says_that_the_module_runs_on_the_service(tmp_path):
    project = write(tmp_path / "shop", {
        "compose.yaml": COMPOSE, "admin/package.json": '{"name": "shop-admin"}', "admin/main.js": "console.log(1)\n",
        "api/package.json": '{"name": "shop-api"}'})
    unit = {"kind": "compose-service", "root": ".", "manifest": "compose.yaml", "depends_on": []}
    units = [{**unit, "name": "admin", "image": "example/shop-admin", "origin": {"path": "compose.yaml", "line": 2}},
             {**unit, "name": "db", "image": "postgres:16"}]
    with answered(premap.npm, [npm_package("admin", "shop-admin"), npm_package("api", "shop-api")]), \
            answered(premap.compose, units):
        mcp_service.MapService(project).create_run(".", "r1", engine=False)
        run = project / ".daodan/map/runs/r1"
        manifest = resolve_run_snapshot(run, json.loads((run / "state.json").read_text(encoding="utf-8")))
        assert box.recorded(manifest)["state"] == "stub" and box.state(manifest, environment={}) == "fresh"
        before, stamp = visual.build_envelope(run, symbols=False), visual.inputs_stamp(run)
        assert not [one for one in before["relations"] if one["kind"] == "on"]
        read = box.given(manifest)
        at = {one["name"]: one["at"] for one in [*read["modules"], *read["services"]]}
        record = box.ensure(manifest, environment={}, engine=Said(answer(
            (at["admin"], "project", at["shop-admin"]), (at["db"], "others", 0))))
        assert record["state"] == "ran" and box.state(manifest, environment={}) == "fresh"
        assert visual.inputs_stamp(run) != stamp
        changed = {**premap.load_record(manifest), "units": [{**one, "image": "example/shop-admin:3"} for one in units]}
        assert box.state(manifest, premap_record=changed, environment={}) == "stale"
        envelope = visual.build_envelope(run, symbols=False)
        drawn, = [one for one in envelope["relations"] if one["kind"] == "on"]
        refs = {one["name"]: one["ref"] for one in envelope["entities"] if one["type"] == "build"}
        assert (drawn["source"], drawn["target"]) == (refs["shop-admin"], refs["admin"])
        assert (drawn["status"], drawn["generators"], drawn["evidence"]) == (
            "inferred", ["model"], [{"path": "compose.yaml", "line": 2}])
        assert set(refs) == {"shop-admin", "shop-api", "admin", "db"}  # the answer takes no module away
        other = {"DAODAN_TASK_COMPOSE_SERVICES": json.dumps({"engine": "claude_code"})}
        assert box.state(manifest, environment=other) == "stale"  # another engine answers another record
        box.path(manifest).write_text("{}", encoding="utf-8")
        said = [gap["reason"] for gap in visual.build_envelope(run, symbols=False)["gaps"]]
        assert f"{box.FILE}: unreadable or incompatible version" in said


def test_a_question_that_fails_is_told_and_the_modules_stay(tmp_path, monkeypatch):
    manifest, bus, told = tmp_path / "out" / "manifest.sqlite", events.Bus(), []
    snapshot.read_project(write(tmp_path / "shop", {"compose.yaml": COMPOSE, "main.py": "print(1)\n"}), manifest)
    monkeypatch.setattr(box, "ensure", lambda *_, **__: 1 / 0)
    bus.subscribe(told.append)
    context = Context(manifest, bus, fast_scan=True)
    RecognizeStack.run(context)
    assert FindModules.run(context)["modules"] == 1
    assert [one["data"]["gap"] for one in told if one["message"].startswith("the answers of")] == [
        {"kind": "box_compose_services_failed", "detail": "the answers of compose_services are unavailable (ZeroDivisionError)"}]
    assert pipeline._fresh(FindModules, context) is None
    monkeypatch.setattr(box, "state", lambda *_, **__: 1 / 0)
    assert pipeline._fresh(FindModules, context) is None  # the step runs, which tells the failure
