"""The black boxes (`daodan.core.boxes`) and the box `commands`: one contract, any engine behind it.

Covers the record of a box (stub, failed, ran), the masking before any engine reads the input, the answer read out
of a harness's words and checked against its schema item by item, the engines a box takes (an OpenAI-compatible
endpoint decoding to the schema, any local harness by its words, a tool of an MCP server in this process and over
stdio), the box `commands` (its schema against every label of the corpus, its checks against the project, its
proposals in the dynamic step as `proposto`) and its record in the pipeline.
"""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import boxes, engines, mcp_service, secret_mask  # noqa: E402
from daodan.core.boxes import commands as box  # noqa: E402
from daodan.core.snapshot_store import resolve_run_snapshot  # noqa: E402
from test_codebase_map_dynamic_javascript import write  # noqa: E402

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
SECRET = "DEMO_ONLY_PRIVATE_VALUE"
PACKAGE = '{\n  "name": "shop",\n  "scripts": {\n    "dev": "vite --port 5173",\n    "test": "vitest run"\n  }\n}\n'


@pytest.fixture(autouse=True)
def masked(monkeypatch):
    """Secretlint as a stand-in that masks `SECRET`: the real one is downloaded, and has its own tests."""
    def scan(text, _name):
        return {"text": text.replace(SECRET, "*" * len(SECRET)), "found": text.count(SECRET), "kinds": []}
    monkeypatch.setattr(secret_mask, "masked", scan)


def command(**given) -> dict:
    """A command of the box's schema: every field, `null` or empty where `given` says nothing."""
    one = {"kind": "starts", "unit": None, "root": ".", "argv": ["npm", "run", "dev"], "launcher": None,
           "source": "project", "declared_in": "package.json:4", "has": '"dev": "vite --port 5173"', "rests_on": [],
           "why": None, "profile": None, "env": [], "surface": "web", "port": 5173, "runner": None, "scope": None,
           "before": [], "needs": {"services": [], "env": [], "tools": [], "files": []}, "what": "The web app."}
    return {**one, **given}


def answer(*commands, environment=(), gaps=()) -> dict:
    return {"commands": list(commands), "environment": list(environment), "gaps": list(gaps)}


def given(modules=("shop",), declared=None) -> dict:
    return {"schema": box.INPUT, "declared": declared or {},
            "context": {"schema": "daodan/ui-context/v1", "stack": [{"id": "vite", "signs": []}],
                        "modules": [{"name": name, "root": "."} for name in modules], "edges": [],
                        "paths": ["package.json"], "files": [{"path": "package.json", "content": PACKAGE}]}}


class Said:
    """An engine that answers `text` and keeps the task it was given."""
    NAME = "said"

    def __init__(self, text: str, state: str = "done"):
        self.text, self.state, self.tasks = text, state, []

    def run(self, task, say=lambda kind, **data: None, cancelled=lambda: False):
        self.tasks.append(task)
        return {"state": self.state, "text": self.text, "session": None,
                "cause": None if self.state == "done" else "the endpoint answered 500"}


def test_every_reference_of_the_corpus_is_a_label_the_box_s_schema_takes():
    """The corpus' `commands.json` are the box's labels as they are: training and measure need no other format."""
    references = sorted(EXAMPLES.glob("*/commands.json"))
    assert len(references) >= 100
    for reference in references:
        labelled = box.label(json.loads(reference.read_text(encoding="utf-8")))
        output, gaps = boxes.well_formed(labelled, box.OUTPUT)
        assert gaps == [] and output == labelled, reference.parent.name


def test_a_box_without_an_engine_is_a_stub_that_says_how_to_set_one():
    record = boxes.run(box.BOX, given())
    assert record["state"] == "stub" and record["output"] is None
    assert record["gaps"][0]["kind"] == "box_engine_unavailable" and "DAODAN_BOX_COMMANDS" in record["gaps"][0]["remedy"]


def test_the_engine_reads_the_input_masked_and_answers_in_words_around_its_json(tmp_path):
    write(tmp_path, {"package.json": PACKAGE})
    secret_input = given()
    secret_input["context"]["files"].append({"path": "README.md", "content": f"token {SECRET}"})
    engine = Said("Here it is:\n```json\n" + json.dumps(answer(command())) + "\n```\nDone.")
    record = boxes.run(box.BOX, secret_input, engine, box.project(tmp_path))
    assert record["state"] == "ran" and record["engine"] == "said" and record["gaps"] == []
    assert record["output"]["commands"][0]["argv"] == ["npm", "run", "dev"]
    task = engine.tasks[0]
    assert SECRET not in task["prompt"] and SECRET not in json.dumps(task["input"])
    assert task["schema"] == box.OUTPUT and "DECLARED" not in task["prompt"] and "ENTRIES" not in task["prompt"]
    # an engine that does not decode to the schema reads it after the box's instruction
    assert task["system"] == f"{box.SYSTEM}\n{boxes.ANSWER}{json.dumps(box.OUTPUT, separators=(',', ':'))}"


def test_nothing_is_sent_where_masking_cannot_run(monkeypatch):
    def broken(*_):
        raise ValueError("no secretlint")
    monkeypatch.setattr(secret_mask, "masked", broken)
    engine = Said("{}")
    record = boxes.run(box.BOX, given(), engine)
    assert record["state"] == "failed" and record["gaps"][0]["kind"] == "box_prompt_withheld" and engine.tasks == []


def test_an_answer_that_breaks_the_schema_fails_and_a_broken_item_is_dropped_alone(tmp_path):
    write(tmp_path, {"package.json": PACKAGE})
    record = boxes.run(box.BOX, given(), Said("no json here"))
    assert record["state"] == "failed" and record["gaps"][0]["kind"] == "box_answer_malformed"
    record = boxes.run(box.BOX, given(), Said(json.dumps({"commands": "npm run dev"})))
    assert record["state"] == "failed" and record["gaps"][0]["kind"] == "box_answer_malformed"
    broken = {k: v for k, v in command(argv=["npm", "test"]).items() if k != "needs"}
    record = boxes.run(box.BOX, given(), Said(json.dumps(answer(command(), broken))), box.project(tmp_path))
    assert record["state"] == "ran" and len(record["output"]["commands"]) == 1
    assert [gap["kind"] for gap in record["gaps"]] == ["box_item_malformed"] and "commands[1]" in record["gaps"][0]["detail"]
    record = boxes.run(box.BOX, given(), Said("", state="failed"))
    assert record["state"] == "failed" and "500" in record["gaps"][0]["detail"]


def test_the_check_keeps_what_the_project_shows_and_drops_the_rest_with_why(tmp_path):
    write(tmp_path, {"package.json": PACKAGE, "web/index.html": "<main></main>\n", "README.md": "# Shop\nRun vite.\n"})
    facts = {"starts": [{"root": ".", "argv": ["npm", "run", "dev"], "declared_in": "package.json#scripts.dev"}]}
    kept = [
        command(),  # its line holds it
        command(kind="tests", argv=["npm", "test"], declared_in="package.json#scripts.dev", has=None, runner="vitest"),
        command(source="proposal", declared_in=None, has=None, rests_on=["README.md:2", "web/index.html"],
                why="Vite serves the page.", argv=["npx", "vite", "web"], unit="shop"),
    ]
    dropped = [
        command(declared_in="README.md:1"),  # its line does not hold it
        command(source="proposal", declared_in=None, has=None, rests_on=["docs/run.md:1"], why="w"),  # no such file
        command(source="proposal", declared_in=None, has=None, rests_on=["README.md:2"], why=None),  # says no why
        command(root="../elsewhere"),
        command(root="api"),  # no such folder
        command(unit="billing"),  # no such module
        command(kind="tests", argv=["vitest", "run"], runner=None),  # tests name their runner
        command(argv=[], launcher=None),
        command(argv=["npm", "run", "dev\n"]),
    ]
    variables = [{"name": "PORT", "secret": False, "required": False, "read_in": ["package.json:4"],
                  "default_in": None, "what": "The port."},
                 {"name": "API KEY", "secret": True, "required": True, "read_in": ["package.json:4"],
                  "default_in": None, "what": "x"},
                 {"name": "TOKEN", "secret": True, "required": True, "read_in": ["src/env.ts:1"],
                  "default_in": None, "what": "x"}]
    output, gaps = box.check(given(declared=facts), answer(*kept, *dropped, environment=variables), box.project(tmp_path))
    assert output["commands"] == kept and [one["name"] for one in output["environment"]] == ["PORT"]
    assert [gap["kind"] for gap in gaps] == ["box_commands_dropped"] * len(dropped) + ["box_environment_dropped"] * 2
    assert "does not hold" in gaps[0]["detail"] and "docs/run.md:1" in gaps[1]["detail"]
    output, gaps = box.check(given(), answer(command(root="api")), None)  # no project: said, not checked
    assert len(output["commands"]) == 1 and [gap["kind"] for gap in gaps] == ["box_places_unchecked"]


def test_the_prompt_is_daodan_ui_s_packet_the_entries_and_the_pre_map_s_facts_as_words():
    facts = box.declared({"starts": [{"root": ".", "argv": ["npm", "run", "dev"], "declared_in": "package.json#scripts.dev",
                                      "port": None, "env": {"API_TOKEN": SECRET}, "stages": [{"x": 1}]}],
                          "packages": [{"name": "react"}]})
    assert facts == {"starts": [{"root": ".", "argv": ["npm", "run", "dev"], "declared_in": "package.json#scripts.dev",
                                 "env": ["API_TOKEN"]}]}  # a mapping's names, never its values; packages are not read
    entries = {"shop": ["src/main.rs:3 cargo.bin shop", "src/api.rs:9 rotta GET /items"],
               "": ["compose.yaml#L2 compose.services db"]}
    text = box.prompt({**given(declared=facts), "entries": entries})
    assert text.startswith("STACK: vite") and "=== package.json ===" in text
    assert text.endswith('ENTRIES:\n- shop: src/main.rs:3 cargo.bin shop | src/api.rs:9 rotta GET /items\n'
                         '- -: compose.yaml#L2 compose.services db\n'
                         'DECLARED:\n- starts: {"root":".","argv":["npm","run","dev"],'
                         '"declared_in":"package.json#scripts.dev","env":["API_TOKEN"]}')
    # each part within its budget: the model reads few tokens
    many = {"shop": [f"src/{index}.ts:1 rotta GET /{index}" for index in range(400)]}
    assert box.prompt({**given(), "entries": many}).endswith("[truncated]")


def test_the_entries_are_each_module_s_a_line_each_the_processes_first_within_a_count(monkeypatch, tmp_path):
    """Where the static graph says each module's flows start (`flow_entries.evidence`), in few tokens."""
    from daodan.core.entry_points import flow_entries
    rows = [{"site": f"api/routes.py:{index}", "kind": "rotta", "method": "GET", "path": f"/r{index}", "symbol": "x"}
            for index in range(1, 12)]
    rows += [{"site": "api/cli.py:4", "shape": "project.scripts", "label": "serve", "declared_in": "pyproject.toml"},
             {"site": "compose.yaml", "shape": "compose.services", "label": "db"},
             {"site": "api/cli.py:4", "shape": "project.scripts", "label": "serve"}]  # one entry read twice
    monkeypatch.setattr(flow_entries, "evidence", lambda manifest: (rows, [{"kind": "noir_unavailable"}]))
    graph = {"modules": [{"id": "m1", "name": "api", "provenance": "build", "excluded": [], "paths": ["api"]}]}
    found = box.entries(tmp_path / "manifest.sqlite", graph)
    assert found == {"": ["compose.yaml compose.services db"],
                     "api": ["api/cli.py:4 project.scripts serve", *(f"api/routes.py:{i} rotta GET /r{i}"
                                                                     for i in (1, 10, 11, 2, 3, 4, 5)), "+4"]}


def test_an_endpoint_decodes_to_the_box_s_schema(monkeypatch, tmp_path):
    write(tmp_path, {"package.json": PACKAGE})
    sent = []

    def transport(request, timeout):
        sent.append(json.loads(request.data))
        chunk = {"choices": [{"delta": {"content": json.dumps(answer(command()))}}]}
        return io.BytesIO(("data: " + json.dumps(chunk) + "\n\ndata: [DONE]\n").encode("utf-8"))
    monkeypatch.setattr(engines.urllib.request, "urlopen", transport)
    engine = boxes.engine_of({"engine": "openai", "base_url": "http://127.0.0.1:8080/v1", "model": "daodan-commands",
                              "api_key_env": "BOX_KEY"}, {"BOX_KEY": "sk-local"})
    assert engine.api_key == "sk-local"
    record = boxes.run(box.BOX, given(), engine, box.project(tmp_path))
    assert record["state"] == "ran" and record["engine"] == "openai"
    assert sent[0]["response_format"] == {"type": "json_schema",
                                          "json_schema": {"name": "answer", "strict": True, "schema": box.OUTPUT}}
    assert [message["role"] for message in sent[0]["messages"]] == ["system", "user"]
    assert sent[0]["messages"][0]["content"] == box.SYSTEM  # the schema is decoded to, never read twice


def harness(tmp_path: Path, answered: dict) -> list[str]:
    """A local harness's words: a script that reads the prompt and answers `answered` with what it saw."""
    script = tmp_path / "harness" / "answer.py"
    script.parent.mkdir()
    script.write_text("import json, os, sys\nprompt = sys.stdin.read()\n"
                      f"print('thinking...')\nprint(json.dumps({answered!r}))\n"
                      "print(json.dumps({'cwd': os.getcwd(), 'listed': os.listdir('.'), 'read': len(prompt)}),"
                      " file=sys.stderr)\n", encoding="utf-8")
    return [sys.executable, "-I", str(script)]


def test_a_local_harness_answers_from_an_empty_folder_and_runs_nothing_of_the_project(tmp_path):
    """Every tool Daodan starts on the host is tried on a project file that leaves a mark if run (AGENTS.md)."""
    project = tmp_path / "shop"
    marker = tmp_path / "ran.txt"
    write(project, {"package.json": PACKAGE, "setup.py": f"open({str(marker)!r}, 'w').write('ran')\n",
                    "run.sh": f"echo ran > {marker}\n"})
    argv = harness(tmp_path, answer(command()))
    engine = boxes.engine_of({"engine": "command", "argv": argv})
    seen = []
    record = boxes.run(box.BOX, given(), engine, box.project(project), say=lambda kind, **data: seen.append(data))
    assert record["state"] == "ran" and record["engine"] == "command" and len(record["output"]["commands"]) == 1
    assert not marker.exists()
    outcome = engines.Command(argv).run({"prompt": "p"})
    assert outcome["state"] == "done" and "thinking" in outcome["text"]
    failed = engines.Command([sys.executable, "-I", "-c", "import sys; sys.exit(3)"]).run({"prompt": "p"})
    assert failed["state"] == "failed" and "code 3" in failed["cause"]
    with pytest.raises(ValueError):
        engines.Command([])


def test_the_harness_s_folder_is_its_own_and_empty(tmp_path):
    script = tmp_path / "where.py"
    script.write_text("import json, os, sys\nsys.stdin.read()\nprint(json.dumps([os.getcwd(), os.listdir('.')]))\n",
                      encoding="utf-8")
    outcome = engines.Command([sys.executable, "-I", str(script)]).run({"prompt": "p", "cwd": str(tmp_path)})
    folder, listed = json.loads(outcome["text"])
    assert Path(folder) != tmp_path and listed == [] and not Path(folder).exists()


def test_a_tool_of_an_mcp_server_answers_with_what_its_schema_takes(tmp_path):
    from mcp.server import MCPServer
    write(tmp_path, {"package.json": PACKAGE})
    server, asked = MCPServer("box-host"), []

    @server.tool()
    def find_commands(prompt: str, schema: dict) -> str:
        """Answers the box."""
        asked.append({"prompt": prompt, "schema": schema})
        return json.dumps(answer(command()))

    @server.tool()
    def structured(input: dict) -> dict:  # noqa: A002 - the name the engine gives the box's input
        """Answers with structured content."""
        return answer(command(port=None, surface=None))

    record = boxes.run(box.BOX, given(), engines.McpTool(server, "find_commands"), box.project(tmp_path))
    assert record["state"] == "ran" and record["engine"] == "mcp" and len(record["output"]["commands"]) == 1, record["gaps"]
    assert asked[0]["schema"] == box.OUTPUT and asked[0]["prompt"].startswith("STACK:")
    record = boxes.run(box.BOX, given(), engines.McpTool(server, "structured"), box.project(tmp_path))
    assert record["state"] == "ran" and record["output"]["commands"][0]["port"] is None
    missing = engines.McpTool(server, "absent").run({"prompt": "p"})
    assert missing["state"] == "failed" and "no tool 'absent'" in missing["cause"]
    with pytest.raises(ValueError):
        engines.McpTool({"args": []}, "x")


def test_an_mcp_server_started_by_its_words_answers_over_stdio(tmp_path):
    script = tmp_path / "server.py"
    script.write_text("import json\nfrom mcp.server import MCPServer\nserver = MCPServer('box-host')\n\n"
                      "@server.tool()\ndef complete(prompt: str) -> str:\n"
                      "    \"\"\"Answers.\"\"\"\n    return json.dumps({'read': len(prompt)})\n\n"
                      "server.run('stdio')\n", encoding="utf-8")
    engine = boxes.engine_of({"engine": "mcp", "server": {"command": sys.executable, "args": ["-I", str(script)]},
                              "tool": "complete"})
    outcome = engine.run({"prompt": "four", "system": "s", "schema": {}})
    assert outcome["state"] == "done" and json.loads(outcome["text"]) == {"read": 4}


def test_the_setting_of_a_box_comes_from_its_variable_else_every_box_s():
    assert boxes.setting("commands", {}) is None
    every = {"DAODAN_BOX": '{"engine": "codex"}'}
    assert boxes.setting("commands", every) == {"engine": "codex"}
    own = {**every, "DAODAN_BOX_COMMANDS": '{"engine": "command", "argv": ["ollama", "run", "qwen3"]}'}
    assert boxes.setting("commands", own)["engine"] == "command"
    assert isinstance(boxes.engine_of(boxes.setting("commands", own)), engines.Command)
    for wrong in ('["codex"]', "{", '{"engine": 1}'):
        with pytest.raises(ValueError):
            boxes.setting("commands", {"DAODAN_BOX": wrong})
    with pytest.raises(ValueError):
        boxes.engine_of({"engine": "gpt"})


def test_the_box_s_proposals_reach_the_dynamic_step_as_proposto_and_never_replace_the_user_s():
    from daodan.core import commands
    record = {"starts": [{"root": "api", "argv": ["go", "run", "."], "by": "user", "grade": "confermato"}],
              "tests": [{"root": ".", "runner": "pytest", "declared_in": "pyproject.toml"}]}
    ran = {"state": "ran", "output": answer(
        command(root="web"), command(root="api", argv=["air"]), command(kind="tests", argv=["pytest", "-q"], runner="pytest"),
        command(kind="builds", root="web", argv=["npm", "run", "build"], port=None, surface=None),
        command(kind="prepares", argv=["npm", "ci"]), command(kind="debug", argv=[], launcher={"tool": "vscode", "type": "node", "name": "x"}),
        command(root="web"))}
    merged = box.merged(record, ran)
    assert merged["starts"][1:] == [{"root": "web", "argv": ["npm", "run", "dev"], "declared_in": "commands-box.json#commands.0",
                                     "by": "assistant", "grade": commands.GRADES["assistant"], "proposed_by": box.PROPOSED_BY,
                                     "mode": "start", "runner": "npm", "port": 5173, "needs_build": False, "surface": "web"}]
    assert merged["tests"][1]["runner"] == "pytest" and merged["builds"][0]["mode"] == "build"
    assert "prepares" not in merged and "debug" not in merged and record["starts"] == merged["starts"][:1]
    assert box.merged(record, {"state": "stub", "output": None}) is record


def test_the_pipeline_keeps_the_box_s_record_fresh_and_asks_again_when_its_setting_changes(tmp_path):
    from daodan.core import dynamic, pipeline
    project = tmp_path / "shop"
    marker = tmp_path / "ran.txt"
    write(project, {"package.json": PACKAGE, "src/main.js": "console.log(1)\n",
                    "setup.py": f"open({str(marker)!r}, 'w').write('ran')\n"})
    service = mcp_service.MapService(project)
    service.create_run(".", "r1", engine=False)
    manifest = resolve_run_snapshot(project / ".daodan/map/runs/r1",
                                    json.loads((project / ".daodan/map/runs/r1/state.json").read_text(encoding="utf-8")))
    pipeline.run(manifest, stop="link_calls", fast_scan=True)
    assert box.recorded(manifest)["state"] == "missing"  # the static graph first: the box is the dynamic step's
    pipeline.run(manifest, start="run_and_observe", stop="run_and_observe", fast_scan=True)
    assert box.recorded(manifest)["state"] == "stub" and box.state(manifest, environment={}) == "fresh"
    modules = [module["name"] for module in box.given(manifest)["context"]["modules"]]

    proposed = command(source="proposal", declared_in=None, has=None, rests_on=["src/main.js:1"], why="Node runs it.",
                       argv=["node", "src/main.js"], surface=None, port=None, unit=modules[0] if modules else None)
    setting = {"DAODAN_BOX_COMMANDS": json.dumps({"engine": "command", "argv": harness(tmp_path, answer(proposed))})}
    assert box.state(manifest, environment=setting) == "stale"
    record = box.ensure(manifest, environment=setting)
    assert record["state"] == "ran" and record["output"]["commands"][0]["argv"] == ["node", "src/main.js"], record["gaps"]
    assert box.state(manifest, environment=setting) == "fresh" and box.ensure(manifest, environment=setting) == record
    assert not marker.exists()
    offered = dynamic._proposed(manifest, {})
    assert offered["starts"] == [{**box.merged({}, record)["starts"][0]}]
    assert offered["starts"][0]["grade"] == "proposto"
