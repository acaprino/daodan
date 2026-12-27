"""The black box `runnable` (`daodan.core.delegated_tasks.runnable`): which modules of the project start, on what Daodan knows.

Covers its calls (a JSON line a module, as many a call as its count holds), its answer checked against the input (the
graph's id on each, one for no module and a second one dropped, the modules left without one told, the model's word
on a module left as it is), what stays in the step after it where there is no judgement (a record that did not run,
a module with no answer, a broken item, a `false` its own classification contradicts), the registry
(each row with the model's words), a row's join of the graph, the stack, the entries and the pre-map, and its record
beside a snapshot, from the pipeline's records.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import delegated_tasks, mcp_service  # noqa: E402
from daodan.core.delegated_tasks import commands, runnable  # noqa: E402
from daodan.core.snapshot_store import resolve_run_snapshot  # noqa: E402
from test_boxes import PACKAGE, Said, masked  # noqa: E402,F401  (`masked`: every call's text is masked first)
from test_codebase_map_dynamic_javascript import write  # noqa: E402


def row(unit: str, **given) -> dict:
    """A row of the box's input: a module the graph calls `unit`, with what `given` says of it."""
    one = {"id": unit.lower(), "unit": unit, "root": unit.lower(), "manifest": f"{unit.lower()}/package.json",
           "kind": "npm-package", "says": None, "languages": ["typescript"], "files": 4, "tools": ["node"],
           "frameworks": [], "surfaces": [], "entries": [], "starts": [], "uses": [], "used_by": []}
    return {**one, **given}


def given(*rows) -> dict:
    return {"schema": runnable.INPUT, "modules": list(rows)}


def verdict(unit: str, **said) -> dict:
    return {"unit": unit, "category": None, "kind": None, "surfaces": [], "runnable": True, "description": None, **said}


def answer(*verdicts) -> str:
    return json.dumps({"modules": list(verdicts)})


class Judge:
    """An engine that says every unit of a call runs, and fails the calls that hold a unit of `fails`."""
    NAME = "judge"

    def __init__(self, fails=()):
        self.fails, self.tasks = set(fails), []

    def run(self, task, say=lambda kind, **data: None, cancelled=lambda: False):
        self.tasks.append(task)
        units = [json.loads(line)["unit"] for line in task["prompt"].splitlines()[1:]]
        failed = bool(self.fails.intersection(units))
        return {"state": "failed" if failed else "done", "text": answer(*map(verdict, units)), "session": None,
                "cause": "the endpoint answered 500" if failed else None}


def test_the_modules_go_in_one_call_a_line_each_and_each_answer_gets_the_graph_s_id():
    asked = given(row("Web", frameworks=["react"], surfaces=["web"], starts=["npm run dev"], uses=["Lib"]),
                  row("Lib", used_by=["Web"]))
    engine = Said(answer(verdict("Web", category="module", kind="app", surfaces=["web"], description="The shop's pages."),
                         verdict("Lib", category="module", kind="library", runnable=False)))
    record = delegated_tasks.run(runnable.TASK, asked, engine)
    assert record["state"] == "ran" and record["gaps"] == [] and len(engine.tasks) == 1
    prompt = engine.tasks[0]["prompt"]
    assert prompt.startswith("MODULES:\n") and len(prompt.splitlines()) == 3
    said = json.loads(prompt.splitlines()[1])
    assert said["unit"] == "Web" and said["starts"] == ["npm run dev"] and said["uses"] == ["Lib"]
    assert not {"id", "says", "entries"} & set(said)  # the graph's id is Daodan's; what is empty is not sent
    assert record["output"]["modules"] == [
        {"id": "web", "unit": "Web", "category": "module", "kind": "app", "surfaces": ["web"],
         "runnable": True, "description": "The shop's pages."},
        {"id": "lib", "unit": "Lib", "category": "module", "kind": "library", "surfaces": [],
         "runnable": False, "description": None}]
    assert runnable.units(asked, record) == ["Web"]


def test_what_is_not_known_stays_in():
    """A wrong `false` takes a module away from the steps after this one: only a record that ran takes one out."""
    asked = given(row("Web"), row("Lib"), row("Cli"))
    everything = ["Web", "Lib", "Cli"]
    stub = delegated_tasks.run(runnable.TASK, asked)
    assert stub["state"] == "stub" and "DAODAN_TASK_RUNNABLE" in stub["gaps"][0]["remedy"]
    failed = delegated_tasks.run(runnable.TASK, asked, Said(answer(), state="failed"))
    assert failed["state"] == "failed"
    for record in (stub, failed, None, {"state": "missing", "output": None}):
        assert runnable.units(asked, record) == everything
    # `Lib` does not run; `Web` is not answered; the answer for `Cli` breaks the schema (`engine` removed) and is dropped alone
    broken = delegated_tasks.run(runnable.TASK, asked, Said(answer(
        verdict("Lib", category="module", kind="library", runnable=False),
        verdict("Cli", category="module", kind="engine"))))
    assert broken["state"] == "ran" and [one["unit"] for one in broken["output"]["modules"]] == ["Lib"]
    assert [gap["kind"] for gap in broken["gaps"]] == ["box_item_malformed", "box_modules_unanswered"]
    assert "2 modules" in broken["gaps"][1]["detail"] and "Web, Cli" in broken["gaps"][1]["detail"]
    assert runnable.units(asked, broken) == ["Web", "Cli"]
    names = [f"unit-{index}-{'x' * 40}" for index in range(10)]  # more than one gap's text holds
    gaps = runnable.check(given(*map(row, names)), {"modules": []})[1]
    head = "10 modules have no answer and stay in: "
    assert len(gaps) > 1 and all(len(gap["detail"]) <= delegated_tasks.GAP_TEXT for gap in gaps)
    assert [name for gap in gaps for name in gap["detail"].removeprefix(head).split(", ")] == names  # each whole


def test_an_answer_for_no_module_and_a_second_one_for_a_module_are_dropped_with_why():
    asked = given(row("Web"))
    record = delegated_tasks.run(runnable.TASK, asked, Said(answer(
        verdict("Web", category="module", kind="app", surfaces=["web"]),
        verdict("Ghost"),
        verdict("Web", category="module", kind="library", runnable=False))))
    assert record["output"]["modules"] == [
        {"id": "web", "unit": "Web", "category": "module", "kind": "app", "surfaces": ["web"],
         "runnable": True, "description": None}]
    assert [gap["kind"] for gap in record["gaps"]] == ["box_modules_dropped"] * 2
    assert "'Ghost') is no module" in record["gaps"][0]["detail"] and "twice" in record["gaps"][1]["detail"]


def test_the_code_decides_nothing_and_the_model_s_word_on_a_module_stands():
    """The owner's rule: the code gathers what is certain, and whether a module runs is the model's judgement alone,
    also against what the row shows; taxonomy contradictions are flagged as `box_module_inconsistent` without
    overwriting the model's answer."""
    asked = given(row("Docs", starts=["npm run start"], frameworks=["docusaurus"]), row("Desk", surfaces=["desktop"]),
                  row("Lib"), row("Cfg"))
    record = delegated_tasks.run(runnable.TASK, asked, Said(answer(
        verdict("Docs", category="support", kind="docs", runnable=False),
        verdict("Desk", category=None, kind=None, runnable=False),
        verdict("Lib", category="module", kind="library", runnable=True),
        verdict("Cfg", category="support", kind="config", runnable=False))))
    assert [one["runnable"] for one in record["output"]["modules"]] == [False, False, True, False]
    assert [gap["kind"] for gap in record["gaps"]] == ["box_module_inconsistent"] * 2
    assert "'Desk'" in record["gaps"][0]["detail"] and "'Lib'" in record["gaps"][1]["detail"]
    assert runnable.units(asked, record) == ["Desk", "Lib"]  # a `false` with no classification takes nothing out


def test_a_false_its_own_classification_contradicts_takes_no_module_out():
    asked = given(row("Tools", entries=["package.json bin tools"]), row("Panel"), row("Lib"), row("Docs"))
    record = delegated_tasks.run(runnable.TASK, asked, Said(answer(
        verdict("Tools", category="module", kind="cli", runnable=False),  # a command line starts
        verdict("Panel", category="support", kind="app", surfaces=["web"], runnable=False),  # no kind of support
        verdict("Lib", category="module", kind="library", runnable=False),
        verdict("Docs", category="support", kind="docs", runnable=False))))
    assert record["state"] == "ran"
    assert [one["runnable"] for one in record["output"]["modules"]] == [False] * 4  # the model's words stay
    assert [gap["kind"] for gap in record["gaps"]] == ["box_module_inconsistent"] * 2
    assert "'Tools'" in record["gaps"][0]["detail"] and "requires runnable=True" in record["gaps"][0]["detail"]
    assert "'Panel'" in record["gaps"][1]["detail"]
    assert runnable.units(asked, record) == ["Tools", "Panel"]


def test_multi_surface_and_library_with_aux_cli_round_trip():
    """Review Focus #5 (box layer): multi-surface app, library with auxiliary CLI script, workspace, and removed engine."""
    asked = given(
        row("bsky.app", frameworks=["react-native", "expo"], surfaces=["android", "ios", "web"],
            starts=["pnpm start"]),
        row("@blueprintjs/core", frameworks=["react"], entries=["package.json bin blueprint-migrate"]),
        row("repo-root", kind="npm-workspace", root=".", files=0),
        row("lapce-proxy", languages=["rust"], entries=["Cargo.toml bin lapce-proxy"]),
    )
    record = delegated_tasks.run(runnable.TASK, asked, Said(answer(
        verdict("bsky.app", category="module", kind="app", surfaces=["android", "ios", "web"], runnable=True,
                description="Multi-platform Bluesky client."),
        verdict("@blueprintjs/core", category="module", kind="library", surfaces=[], runnable=False,
                description="Core React UI component library with helper scripts."),
        verdict("repo-root", category="support", kind="workspace", surfaces=[], runnable=False,
                description="Monorepo workspace root."),
        verdict("lapce-proxy", category="module", kind="engine", surfaces=[], runnable=True,
                description="Removed kind must be dropped as malformed."),
    )))
    assert record["state"] == "ran"
    assert [one["unit"] for one in record["output"]["modules"]] == ["bsky.app", "@blueprintjs/core", "repo-root"]
    bsky = record["output"]["modules"][0]
    assert bsky["category"] == "module" and bsky["kind"] == "app" and bsky["surfaces"] == ["android", "ios", "web"]
    bp = record["output"]["modules"][1]
    assert bp["category"] == "module" and bp["kind"] == "library" and bp["surfaces"] == [] and bp["runnable"] is False
    assert [gap["kind"] for gap in record["gaps"]] == ["box_item_malformed", "box_modules_unanswered"]
    # bsky.app runs; @blueprintjs/core and repo-root do not; unanswered lapce-proxy stays in until judged
    assert runnable.units(asked, record) == ["bsky.app", "lapce-proxy"]


def test_the_registry_is_each_row_with_the_model_s_words():
    web, lib = row("Web", surfaces=["web"]), row("Lib")
    asked = given(web, lib)
    record = delegated_tasks.run(runnable.TASK, asked, Said(answer(
        verdict("Web", category="module", kind="app", surfaces=["web"], description="The pages."))))
    # Input `kind` (manifest kind) and stack `surfaces` stay intact; model words live under module_* fields.
    assert runnable.registry(asked, record) == [
        {**web, "module_category": "module", "module_kind": "app", "module_surfaces": ["web"],
         "runnable": True, "description": "The pages."},
        {**lib, "module_category": None, "module_kind": None, "module_surfaces": None,
         "runnable": None, "description": None}]
    assert runnable.registry(asked, None) == [
        {**one, "module_category": None, "module_kind": None, "module_surfaces": None,
         "runnable": None, "description": None}
        for one in (web, lib)]
    assert runnable.registry(asked, None)[0]["kind"] == "npm-package"
    assert runnable.registry(asked, None)[0]["surfaces"] == ["web"]


def test_more_modules_than_a_call_holds_go_in_several_and_a_failed_call_leaves_its_modules_in(monkeypatch):
    asked = given(*(row(f"M{index}") for index in range(6)))
    names = [one["unit"] for one in asked["modules"]]
    monkeypatch.setattr(commands, "PIECE", 3 * len(runnable.line(asked["modules"][0])))  # three rows a call
    engine = Judge()
    record = delegated_tasks.run(runnable.TASK, asked, engine)
    assert len(engine.tasks) == 2 and [one["unit"] for one in record["output"]["modules"]] == names
    assert record["gaps"] == []
    half = delegated_tasks.run(runnable.TASK, asked, Judge(fails={"M4"}))
    assert half["state"] == "ran" and [one["unit"] for one in half["output"]["modules"]] == names[:3]
    assert [gap["kind"] for gap in half["gaps"]] == ["box_engine_failed", "box_modules_unanswered"]
    assert runnable.units(asked, half) == names
    none = delegated_tasks.run(runnable.TASK, asked, Judge(fails={"M0", "M4"}))
    assert none["state"] == "failed" and none["output"] is None and runnable.units(asked, none) == names


def test_a_row_joins_what_the_graph_the_stack_the_entries_and_the_pre_map_say_of_a_module(monkeypatch, tmp_path):
    from daodan.core import technologies
    from daodan.core.dynamic import app

    def module(ident: str, name: str, root: str, **more) -> dict:
        return {"id": ident, "name": name, "provenance": "build", "paths": [root], "excluded": [], "kind": "npm-package",
                "manifests": [f"{root}/package.json"], "toolchains": [{"tool": "node"}], **more}
    graph = {"modules": [
        module("shop", "shop", ".", description="A shop", coverage={"source_files": 12},
               languages={"sql": 1, "typescript": 9, "html": 2, "css": 2}),
        module("desk", "desk", "apps/desk", dependencies=["core", "left-pad"], external=["left-pad"]),
        module("core", "core", "libs/core"), module("core-2", "core", "libs/core"),  # one name, one folder: one unit
        module("tool-a", "tool", "tools/a"), module("tool-b", "tool", "tools/b"),  # one name, two folders: two units
        {"id": "left-pad", "name": "left-pad", "provenance": "declared", "location": "external", "paths": []}]}
    stack = {"modules": [  # a module of others has no folder: its technologies are not the root module's
        {"id": "left-pad", "paths": [], "frameworks": [], "technologies": ["electron"]},
        {"id": "desk", "paths": ["apps/desk"], "frameworks": ["electron"], "technologies": ["electron"]},
        {"id": "shop", "paths": ["."], "frameworks": [], "technologies": []}]}
    monkeypatch.setattr(technologies, "recorded", lambda manifest: stack)
    monkeypatch.setattr(app, "_surfaces", lambda: {"electron": ["webview"]})
    monkeypatch.setattr(commands, "entries",
                        lambda manifest, graph=None, rows=None: {"desk": ["apps/desk/package.json main"]})
    # the names of the command nodes go to the module that holds their file, a name once
    monkeypatch.setattr(runnable, "_nodes", lambda manifest, graph, record: ([
        {"id": "apps/desk/package.json:dev", "file": "apps/desk/package.json", "name": "dev"},
        {"id": "Makefile:up", "file": "Makefile", "name": "up"},
        {"id": "compose.yaml:up", "file": "compose.yaml", "name": "up"}], {}, []))
    found = {"starts": [{"root": "apps/desk", "argv": ["npm", "run", "dev"]}, {"root": ".", "argv": ["npm", "start"]}],
             "tests": [{"root": "libs/core", "argv": ["npm", "test"]}]}
    rows = {one["unit"]: one for one in runnable.given(tmp_path / "manifest.sqlite", graph=graph,
                                                       premap_record=found)["modules"]}
    assert list(rows) == ["core@libs/core", "desk", "shop", "tool@tools/a", "tool@tools/b"]
    assert rows["desk"] == {
        "id": "desk", "unit": "desk", "root": "apps/desk", "manifest": "apps/desk/package.json", "kind": "npm-package",
        "says": None, "languages": [], "files": 0, "tools": ["node"], "frameworks": ["electron"],
        "surfaces": ["webview"], "entries": ["apps/desk/package.json main"], "starts": ["npm run dev"],
        "commands": ["dev"], "uses": ["core"], "used_by": []}
    shop = rows["shop"]
    assert (shop["says"], shop["languages"], shop["files"]) == ("A shop", ["typescript", "css", "html"], 12)
    assert shop["surfaces"] == [] and shop["starts"] == ["npm start"] and shop["commands"] == ["up"]
    core = rows["core@libs/core"]
    assert (core["id"], core["used_by"], core["starts"]) == ("core", ["desk"], [])  # a test is no start


def test_the_input_comes_from_the_analysis_s_records_and_the_record_is_fresh_while_they_are(tmp_path):
    """The record beside a snapshot, after the static steps: of the project only its command files are read, none is run."""
    from daodan.core import pipeline, premap
    from model_answers import answered, npm_package
    project = write(tmp_path / "shop", {"package.json": PACKAGE, "src/main.js": "console.log(1)\n"})
    service = mcp_service.MapService(project)
    with answered(premap.npm, [npm_package(".", "shop")]):
        service.create_run(".", "r1", engine=False)
        manifest = resolve_run_snapshot(
            project / ".daodan/map/runs/r1",
            json.loads((project / ".daodan/map/runs/r1/state.json").read_text(encoding="utf-8")))
        pipeline.run(manifest, stop="find_entry_points", fast_scan=True)
    asked = runnable.given(manifest)
    assert [(one["unit"], one["root"], one["manifest"]) for one in asked["modules"]] == [("shop", ".", "package.json")]
    assert asked["modules"][0]["starts"] == ["npm run dev"] and asked["modules"][0]["languages"] == ["javascript"]
    assert asked["modules"][0]["commands"] == ["dev", "test"]  # the scripts of its package.json, by name
    assert runnable.recorded(manifest)["state"] == "stub" and runnable.state(manifest, environment={}) == "fresh"
    runnable.path(manifest).unlink()
    assert runnable.recorded(manifest)["state"] == "missing" and runnable.state(manifest, environment={}) == "missing"
    stub = runnable.ensure(manifest, environment={})
    assert stub["state"] == "stub" and runnable.state(manifest, environment={}) == "fresh"
    assert runnable.path(manifest).name == runnable.FILE and runnable.recorded(manifest) == stub
    record = runnable.ensure(manifest, environment={}, engine=Said(answer(
        verdict("shop", category="module", kind="app", surfaces=["web"]))))
    assert record["state"] == "ran" and record["output"]["modules"][0]["id"] == asked["modules"][0]["id"]
    assert runnable.state(manifest, environment={}) == "fresh" and runnable.ensure(manifest, environment={}) == record
    reg = runnable.registry(asked, record)[0]
    assert (reg["module_category"], reg["module_kind"], reg["module_surfaces"]) == ("module", "app", ["web"])
    assert reg["kind"] == "npm-package"
    assert runnable.units(asked, record) == ["shop"]
    other = {"starts": [{"root": ".", "argv": ["npm", "start"]}]}  # the pre-map found another start: asked again
    assert runnable.state(manifest, premap_record=other, environment={}) == "stale"
    setting = {"DAODAN_TASK_RUNNABLE": json.dumps({"engine": "claude_code"})}
    assert runnable.state(manifest, environment=setting) == "stale"  # another engine answers another record


def test_a_row_s_starts_skip_image_plans_and_show_a_start_too_long_for_the_text_cut(monkeypatch, tmp_path):
    from daodan.core import technologies
    from daodan.core.dynamic import app

    graph = {"modules": [
        {"id": "shop", "name": "shop", "provenance": "build", "paths": ["."], "excluded": [], "kind": "npm-package",
         "manifests": ["package.json"], "toolchains": [{"tool": "node"}]}]}
    monkeypatch.setattr(technologies, "recorded", lambda manifest: {"modules": []})
    monkeypatch.setattr(app, "_surfaces", lambda: {})
    monkeypatch.setattr(commands, "entries", lambda manifest, graph=None, rows=None: {})
    monkeypatch.setattr(runnable, "_nodes", lambda manifest, graph, record: ([], {}, []))
    found = {"starts": [
        {"root": ".", "mode": "image", "runner": "docker", "argv": None, "declared_in": "compose.yaml#services.shop"},
        {"root": ".", "mode": "start", "runner": "npm", "argv": ["npm", "start"],
         "declared_in": "package.json#scripts.start"},
        {"root": ".", "argv": ["sh", "-c", "x" * commands.FOUND_CHARS], "declared_in": "Makefile:4"},
    ]}
    [shop] = runnable.given(tmp_path / "manifest.sqlite", graph=graph, premap_record=found)["modules"]
    assert shop["starts"] == ["npm start", "sh …"]  # its first word alone (`partial`) is never a whole start


def test_an_image_plan_is_an_entry_of_the_module_that_builds_it(monkeypatch, tmp_path):
    """A Compose service's plan goes to the owner of its node's resolved Dockerfile, a lone Dockerfile's to that
    file's owner; a service no node builds, and a plan with no image, give none."""
    from daodan.core import technologies
    from daodan.core.dynamic import app

    module = lambda ident, root: {"id": ident, "name": ident, "provenance": "build", "paths": [root],  # noqa: E731
                                  "excluded": [], "kind": "go-module", "manifests": [f"{root}/go.mod"]}
    graph = {"modules": [module("root", "."), module("currency", "src/currency"), module("proto", "src/proto")]}
    monkeypatch.setattr(technologies, "recorded", lambda manifest: {"modules": []})
    monkeypatch.setattr(app, "_surfaces", lambda: {})
    monkeypatch.setattr(commands, "entries", lambda manifest, graph=None, rows=None: {})
    nodes = [{"id": "compose.yaml:currency", "name": "currency", "file": "compose.yaml", "line": 3,
              "owner_file": "src/currency/Dockerfile", "call": ["docker", "compose", "up", "currency"], "root": "."}]
    monkeypatch.setattr(runnable, "_nodes", lambda manifest, graph, record: (nodes, {}, []))
    image = lambda **given: {"root": ".", "mode": "image", "runner": "docker", "argv": None, **given}  # noqa: E731
    found = {"starts": [
        image(declared_in="compose.yaml#services.currency",
              image={"compose_file": "compose.yaml", "compose_service": "currency", "dockerfile": "${DOCKERFILE}"}),
        image(declared_in="compose.yaml#services.cache", image={"compose_file": "compose.yaml", "compose_service": "cache"}),
        image(root="src/proto", declared_in="src/proto/Dockerfile", image={"dockerfile": "src/proto/Dockerfile"}),
        image(declared_in="compose.yaml#services.old")]}
    rows = {one["unit"]: one for one in runnable.given(tmp_path / "manifest.sqlite", graph=graph,
                                                         premap_record=found)["modules"]}
    assert rows["currency"]["entries"] == ["compose.yaml#services.currency service currency"]
    assert rows["proto"]["entries"] == ["src/proto/Dockerfile image"]
    assert rows["root"]["entries"] == [] and rows["root"]["starts"] == []


def test_recorded_rejects_v8_or_corrupt_runnable_box_and_build_envelope_emits_gap(tmp_path):
    """`delegated_tasks.recorded()` rejects v8 or corrupt `runnable-box.json`, and `visual.build_envelope()` skips partial
    v8 verdicts while recording an explicit gap."""
    from daodan.core import premap, snapshot, visual
    from daodan.core.snapshot_store import STORAGE_VERSION

    project = tmp_path / "proj"
    project.mkdir()
    (project / "package.json").write_text('{"name":"web","scripts":{"dev":"vite"}}\n', encoding="utf-8")
    (project / "index.js").write_text("console.log(1)\n", encoding="utf-8")
    run_dir = tmp_path / "run"
    manifest = run_dir / "snapshot" / "manifest.sqlite"
    manifest.parent.mkdir(parents=True)
    snapshot.read_project(project, manifest)
    premap.write(manifest)  # step 4 owns the pre-map the envelope's stack reads
    (run_dir / "state.json").write_text(json.dumps({
        "snapshot": {"format": "sqlite", "storage_version": STORAGE_VERSION, "path": "snapshot/manifest.sqlite"},
    }), encoding="utf-8")
    rpath = runnable.path(manifest)

    # Stale v8 record without category/kind/surfaces must be ignored and surfaced as a gap.
    rpath.write_text(json.dumps({
        "schema": delegated_tasks.SCHEMA, "box": runnable.NAME, "version": 8, "state": "ran",
        "output": {"modules": [{"id": "web", "unit": "web", "runnable": True, "type": "web"}]}, "gaps": [],
    }), encoding="utf-8")
    assert runnable.recorded(manifest)["state"] == "missing"
    env_v8 = visual.build_envelope(run_dir, symbols=False)
    assert any(runnable.FILE in g["reason"] for g in env_v8["gaps"])
    assert all("runnable" not in e for e in env_v8["entities"] if e.get("type") in ("module", "build", "component"))

    # Truncated/corrupt JSON must likewise be rejected and reported in envelope["gaps"].
    rpath.write_text('{"schema": "daodan/box/v1", "box": "runnable"', encoding="utf-8")
    assert runnable.recorded(manifest)["state"] == "missing"
    env_bad = visual.build_envelope(run_dir, symbols=False)
    assert any(runnable.FILE in g["reason"] for g in env_bad["gaps"])
