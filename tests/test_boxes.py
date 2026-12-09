"""The black boxes (`daodan.core.boxes`) and the box `commands`: one contract, any engine behind it.

Covers the record of a box (stub, failed, ran), the masking of every call before any engine reads it, the answer read
out of a harness's words and checked against its schema item by item, the engines a box takes (an OpenAI-compatible
endpoint decoding to the schema, any local harness by its words, a tool of an MCP server in this process and over
stdio), the box `commands` (its calls a unit at a time on the index of the evidence, the files Git tracks outside
the snapshot, its schema against every label of the corpus, its checks against the project, its proposals in the
dynamic step as `proposto`) and its record in the pipeline.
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
    one = {"kind": "starts", "status": "added", "root": ".", "argv": ["npm", "run", "dev"], "source": "project",
           "declared_in": "package.json:4", "has": '"dev": "vite --port 5173"', "rests_on": [], "why": None,
           "surface": "web", "port": 5173, "runner": None}
    return {**one, **given}


def answer(*commands, gaps=()) -> dict:
    return {"commands": list(commands), "gaps": list(gaps)}


def given(modules=("shop",), found=None, evidence=None) -> dict:
    return {"schema": box.INPUT, "modules": [{"name": name, "root": "."} for name in modules], "entries": {},
            "found": found or {}, "evidence": {"shop": {"package.json": len(PACKAGE)}} if evidence is None else evidence,
            "evidence_partial": None}


def said_to(task: dict, text: str, picked=("package.json",)) -> str:
    """What a stand-in model answers a call: the files `picked` to a pick, `text` to a read."""
    return json.dumps({"files": picked and list(picked)}) if "FILES:\n" in task["prompt"] else text


class Said:
    """An engine that answers `text` to a read (and `picked` to a pick) and keeps the tasks it was given."""
    NAME = "said"

    def __init__(self, text: str, state: str = "done", picked=("package.json",)):
        self.text, self.state, self.picked, self.tasks = text, state, picked, []

    def run(self, task, say=lambda kind, **data: None, cancelled=lambda: False):
        self.tasks.append(task)
        return {"state": self.state, "text": said_to(task, self.text, self.picked), "session": None,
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


def test_the_engine_reads_each_call_masked_and_answers_in_words_around_its_json(tmp_path):
    write(tmp_path, {"package.json": PACKAGE, "README.md": f"token {SECRET}\n"})
    engine = Said("Here it is:\n```json\n" + json.dumps(answer(command())) + "\n```\nDone.", picked=("package.json", "README.md"))
    asked = given(evidence={"shop": {"package.json": len(PACKAGE), "README.md": 30_000}})  # more than a unit reads
    record = boxes.run(box.BOX, asked, engine, box.project(tmp_path))
    assert record["state"] == "ran" and record["engine"] == "said" and record["gaps"] == []
    assert record["output"]["commands"][0]["argv"] == ["npm", "run", "dev"]
    pick, read = engine.tasks
    # the model chooses in an index of paths and sizes, then reads the files it chose, each line after its number
    assert pick["schema"] == box.PICKED and pick["prompt"] == "UNIT: shop\nroot=.\nFILES:\nREADME.md 30000\npackage.json 97\n"
    assert read["schema"] == box.OUTPUT and read["prompt"].startswith('UNIT: shop\nroot=.\n=== package.json ===\n1| {\n')
    assert '4|     "dev": "vite --port 5173",\n' in read["prompt"] and read["prompt"].endswith("SO FAR: -\nLAST")
    assert SECRET not in read["prompt"] and "=== README.md ===\n1| token ***" in read["prompt"]
    # an engine that does not decode to the schema reads it after the call's instruction
    assert read["system"] == f"{box.SYSTEM}\n{boxes.ANSWER}{json.dumps(box.OUTPUT, separators=(',', ':'))}"
    assert pick["system"] == f"{box.PICK.format(read=box.READ)}\n{boxes.ANSWER}{json.dumps(box.PICKED, separators=(',', ':'))}"
    assert boxes.first(box.BOX, asked) == [pick["prompt"]]  # what the first calls cost, nothing asked
    small = Said(json.dumps(answer(command())))
    assert boxes.run(box.BOX, given(), small, box.project(tmp_path))["state"] == "ran"
    assert [task["schema"] for task in small.tasks] == [box.OUTPUT]  # files that fit are all read: no choice asked


def test_nothing_is_sent_where_masking_cannot_run(monkeypatch, tmp_path):
    def broken(*_):
        raise ValueError("no secretlint")
    write(tmp_path, {"package.json": PACKAGE})
    monkeypatch.setattr(secret_mask, "masked", broken)
    engine = Said("{}")
    record = boxes.run(box.BOX, given(), engine, box.project(tmp_path))
    assert record["state"] == "failed" and record["gaps"][0]["kind"] == "box_prompt_withheld" and engine.tasks == []


def test_an_answer_that_breaks_the_schema_fails_and_a_broken_item_is_dropped_alone(tmp_path):
    write(tmp_path, {"package.json": PACKAGE})
    there = box.project(tmp_path)
    record = boxes.run(box.BOX, given(), Said("no json here"), there)
    assert record["state"] == "failed" and record["gaps"][0]["kind"] == "box_answer_malformed"  # no call answered
    record = boxes.run(box.BOX, given(), Said(json.dumps({"commands": "npm run dev"})), there)
    assert record["state"] == "failed" and record["gaps"][0]["kind"] == "box_answer_malformed"
    broken = {k: v for k, v in command(argv=["npm", "test"]).items() if k != "runner"}
    record = boxes.run(box.BOX, given(), Said(json.dumps(answer(command(), broken))), there)
    assert record["state"] == "ran" and len(record["output"]["commands"]) == 1
    assert [gap["kind"] for gap in record["gaps"]] == ["box_item_malformed"] and "commands[1]" in record["gaps"][0]["detail"]
    record = boxes.run(box.BOX, given(), Said("", state="failed"), there)
    assert record["state"] == "failed" and "500" in record["gaps"][0]["detail"]
    record = boxes.run(box.BOX, given(), Said(json.dumps(answer(command()))), there, cancelled=lambda: True)
    assert record["state"] == "failed" and "cancelled" in record["gaps"][0]["detail"]


def test_the_check_keeps_what_the_project_shows_and_drops_the_rest_with_why(tmp_path):
    write(tmp_path, {"package.json": PACKAGE, "web/index.html": "<main></main>\n", "README.md": "# Shop\nRun vite.\n"})
    facts = {"starts": [{"root": ".", "argv": ["npm", "run", "dev"], "declared_in": "package.json#scripts.dev"}]}
    kept = [
        command(),  # its line holds it
        command(kind="tests", argv=["npm", "test"], declared_in="package.json#scripts.dev", has=None, runner="vitest"),
        command(kind="tests", argv=["vitest", "run"], declared_in="package.json:5", has="vitest run", runner=None),
        # a place with no line, as the pre-map writes one inside a manifest: the file holds the text, spaces as one
        command(argv=["npx", "vite"], declared_in="package.json#scripts.dev", has='"dev":   "vite --port 5173"'),
        command(source="proposal", declared_in=None, has=None, rests_on=["README.md:2", "web/index.html"],
                why="Vite serves the page.", argv=["npx", "vite", "web"]),
    ]
    dropped = [
        command(declared_in="README.md:1"),  # its line does not hold it
        command(declared_in="README.md#run"),  # nor does its file
        command(source="proposal", declared_in=None, has=None, rests_on=["docs/run.md:1"], why="w"),  # no such file
        command(source="proposal", declared_in=None, has=None, rests_on=["README.md:2"], why=None),  # says no why
        command(root="../elsewhere"),
        command(root="api"),  # no such folder
        command(argv=[]),
        command(argv=["npm", "run", "dev\n"]),
    ]
    output, gaps = box.check(given(found=facts), answer(*kept, *dropped), box.project(tmp_path))
    assert output["commands"] == kept
    assert [gap["kind"] for gap in gaps] == ["box_commands_dropped"] * len(dropped)
    assert "does not hold" in gaps[0]["detail"] and "docs/run.md:1" in gaps[2]["detail"]
    output, gaps = box.check(given(), answer(command(root="api")), None)  # no project: said, not checked
    assert len(output["commands"]) == 1 and [gap["kind"] for gap in gaps] == ["box_places_unchecked"]


def test_a_unit_s_calls_hold_its_header_the_files_chosen_within_the_count_and_only_the_last_proposes(monkeypatch):
    facts = box.declared({"starts": [{"root": ".", "argv": ["npm", "run", "dev"], "declared_in": "package.json#scripts.dev",
                                      "port": None, "env": {"API_TOKEN": SECRET}, "stages": [{"x": 1}]}],
                          "packages": [{"name": "react"}]})
    assert facts == {"starts": [{"root": ".", "argv": ["npm", "run", "dev"], "declared_in": "package.json#scripts.dev",
                                 "env": ["API_TOKEN"]}]}  # a mapping's names, never its values; packages are not read
    asked = {**given(modules=("shop", "api"), found={**facts, "tests": [{"root": "api", "runner": "pytest"}]}),
             "entries": {"shop": ["src/main.ts:3 bin shop"], "": ["compose.yaml#L2 compose.services db"]}}
    assert box.header(asked, "shop") == (
        'UNIT: shop\nroot=.\nENTRY: src/main.ts:3 bin shop\n'
        'FOUND starts: {"root":".","argv":["npm","run","dev"],"declared_in":"package.json#scripts.dev",'
        '"env":["API_TOKEN"]}')
    assert box.header(asked, "").startswith("UNIT: the whole system\nMODULES: shop @., api @.\n"
                                            "ENTRY: compose.yaml#L2 compose.services db\nFOUND starts:")
    assert 'FOUND tests: {"root":"api","runner":"pytest"}' in box.header(asked, "")  # the system reads all of it

    monkeypatch.setattr(box, "PIECE", 1_000)
    monkeypatch.setattr(box, "READ", 1_000)
    monkeypatch.setattr(box, "FOUND_CHARS", 100)
    texts = {"a.yml": "run: make a\n" * 30, "b.yml": "run: make b\n" * 40, "huge.md": "x\n" * 600, "c.yml": "run: c\n" * 30}
    asked = given(evidence={"shop": {rel: len(text) for rel, text in texts.items()},
                            "": {f"docs/{index:03}.md": 11 for index in range(100)}})
    sent = []

    def ask(system, schema, text):
        sent.append((system, text))
        if schema == box.PICKED:  # the model's choice, a path that is not the unit's among them
            return {"files": ["b.yml", "huge.md", "a.yml", "../etc/passwd", "c.yml", "a.yml"]}
        return answer(command(argv=["make", "b" if "=== b.yml" in text else "a"]))
    there = box.Project(frozenset(texts), frozenset({"."}), texts.get)
    output = box.asked(asked, ask, there)
    picks = [text for system, text in sent if system == box.PICK.format(read=1_000)]
    reads = [text for system, text in sent if system == box.SYSTEM]
    assert len(picks) == 3 and all(len(text) <= 1_000 for _system, text in sent)  # an index longer than a call, in pieces
    assert sum(text.count("docs/") for text in picks) == 100
    # b.yml, then a.yml: huge.md is over the count of the unit, c.yml over what is left of it; no file twice
    assert [rel for text in reads for rel in ("a.yml", "b.yml", "huge.md", "c.yml") if f"=== {rel} ===" in text] == ["b.yml", "a.yml"]
    assert "40| run: make b\n" in reads[0] and "LAST" not in reads[0]
    assert reads[-1].endswith("SO FAR: starts make b\nLAST")  # only the unit's last call may propose, knowing what was found
    assert [one["argv"] for one in output["commands"]] == [["make", "b"], ["make", "a"]]  # joined, each once
    assert box.asked(asked, lambda *_: None, there) is None  # calls made, none answered
    assert box.asked(asked, ask, None)["commands"] == []  # without a project no file is read


def test_the_entries_are_each_module_s_processes_a_line_each_within_a_count(monkeypatch, tmp_path):
    """The processes the static graph says start each module (`flow_entries.evidence`), in few tokens: no route."""
    from daodan.core.entry_points import flow_entries
    rows = [{"site": f"api/routes.py:{index}", "kind": "rotta", "method": "GET", "path": f"/r{index}", "symbol": "x"}
            for index in range(1, 12)]
    rows += [{"site": "api/cli.py:4", "shape": "project.scripts", "label": "serve", "declared_in": "pyproject.toml"},
             {"site": "compose.yaml", "shape": "compose.services", "label": "db"},
             {"site": "api/cli.py:4", "shape": "project.scripts", "label": "serve"}]  # one entry read twice
    rows += [{"site": f"api/cli{index}.py:1", "shape": "project.scripts", "label": f"s{index}"} for index in range(10)]
    monkeypatch.setattr(flow_entries, "evidence", lambda manifest: (rows, [{"kind": "noir_unavailable"}]))
    graph = {"modules": [{"id": "m1", "name": "api", "provenance": "build", "excluded": [], "paths": ["api"]}]}
    found = box.entries(tmp_path / "manifest.sqlite", graph)
    assert found == {"": ["compose.yaml compose.services db"],
                     "api": ["api/cli.py:4 project.scripts serve",
                             *(f"api/cli{i}.py:1 project.scripts s{i}" for i in range(7)), "+3"]}


def test_two_modules_with_one_name_are_two_units_told_apart_by_their_folder(monkeypatch, tmp_path):
    """Modules with the same name in two folders (a crate and its Android app) are two units; with the same folder
    too (two manifests of one folder) they hold the same files and are one."""
    from daodan.core.entry_points import flow_entries
    monkeypatch.setattr(flow_entries, "evidence", lambda manifest: ([{"site": "app/src/main.rs:1", "shape": "bin"},
                                                                     {"site": "app/android/build.gradle", "shape": "apk"}], []))
    graph = {"modules": [{"id": "app@app", "name": "app", "provenance": "build", "excluded": [], "paths": ["app"]},
                         {"id": "app@app/android", "name": "app", "provenance": "build", "excluded": [],
                          "paths": ["app/android"]},
                         {"id": "web@.", "name": "web", "provenance": "build", "excluded": [], "paths": ["."]},
                         {"id": "web@.+", "name": "web", "provenance": "build", "excluded": [], "paths": ["."]}]}
    assert box.entries(tmp_path / "manifest.sqlite", graph) == {
        "app@app": ["app/src/main.rs:1 bin"], "app@app/android": ["app/android/build.gradle apk"]}
    asked = {**given(modules=()), "modules": [{"name": "app", "root": "app"}, {"name": "app", "root": "app/android"}],
             "evidence": {"app@app/android": {"package.json": len(PACKAGE)}}}
    assert box.header(asked, "app@app/android").startswith("UNIT: app@app/android\nroot=app/android")
    there = box.Project(frozenset({"package.json"}), frozenset({"."}), {"package.json": PACKAGE}.get)
    output = box.asked(asked, lambda system, schema, text: {"files": ["package.json"]} if schema == box.PICKED
                       else answer(command()), there)
    assert [one["unit"] for one in output["commands"]] == ["app@app/android"]  # the call's unit
    assert box.check(asked, output, there)[0]["commands"] == output["commands"]
    # Cross-ecosystem same-root disambiguation via module_taxonomy.unit_key
    cross = [{"name": "app", "root": ".", "tool": "cargo"}, {"name": "app", "root": ".", "tool": "npm"}]
    assert [box.unit(m, cross) for m in cross] == ["app@.@cargo", "app@.@npm"]


def test_an_endpoint_decodes_to_the_box_s_schema(monkeypatch, tmp_path):
    write(tmp_path, {"package.json": PACKAGE})
    sent = []

    def transport(request, timeout):
        sent.append(json.loads(request.data))
        text = said_to({"prompt": sent[-1]["messages"][-1]["content"]}, json.dumps(answer(command())))
        chunk = {"choices": [{"delta": {"content": text}}]}
        return io.BytesIO(("data: " + json.dumps(chunk) + "\n\ndata: [DONE]\n").encode("utf-8"))
    monkeypatch.setattr(engines.urllib.request, "urlopen", transport)
    engine = boxes.engine_of({"engine": "openai", "base_url": "http://127.0.0.1:8080/v1", "model": "daodan-commands",
                              "api_key_env": "BOX_KEY"}, {"BOX_KEY": "sk-local"})
    assert engine.api_key == "sk-local"
    record = boxes.run(box.BOX, given(), engine, box.project(tmp_path))
    assert record["state"] == "ran" and record["engine"] == "openai"
    assert [one["response_format"]["json_schema"] for one in sent] == [
        {"name": "answer", "strict": True, "schema": box.OUTPUT}]
    assert [message["role"] for message in sent[0]["messages"]] == ["system", "user"]
    # each call's schema is decoded to, never read twice
    assert [one["messages"][0]["content"] for one in sent] == [box.SYSTEM]


def harness(tmp_path: Path, answered: dict, picked=("package.json",)) -> list[str]:
    """A local harness's words: a script that reads the prompt and answers `picked` to a pick and `answered` to a
    read, with what it saw."""
    script = tmp_path / "harness" / "answer.py"
    script.parent.mkdir()
    script.write_text("import json, os, sys\nprompt = sys.stdin.read()\nprint('thinking...')\n"
                      f"print(json.dumps({{'files': {list(picked)!r}}} if 'FILES:\\n' in prompt else {answered!r}))\n"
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
        return said_to({"prompt": prompt}, json.dumps(answer(command())))

    @server.tool()
    def structured(prompt: str) -> dict:
        """Answers with structured content."""
        return json.loads(said_to({"prompt": prompt}, json.dumps(answer(command(port=None, surface=None)))))

    record = boxes.run(box.BOX, given(), engines.McpTool(server, "find_commands"), box.project(tmp_path))
    assert record["state"] == "ran" and record["engine"] == "mcp" and len(record["output"]["commands"]) == 1, record["gaps"]
    assert [one["schema"] for one in asked] == [box.OUTPUT] and asked[0]["prompt"].startswith("UNIT: shop")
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
        command(root="web"))}
    merged = box.merged(record, ran)
    assert merged["starts"][1:] == [{"root": "web", "argv": ["npm", "run", "dev"], "declared_in": "commands-box.json#commands.0",
                                     "by": "assistant", "grade": commands.GRADES["assistant"], "proposed_by": box.PROPOSED_BY,
                                     "mode": "start", "runner": "npm", "port": 5173, "needs_build": False, "surface": "web"}]
    assert merged["tests"][1]["runner"] == "pytest" and record["starts"] == merged["starts"][:1]
    assert box.merged(record, {"state": "stub", "output": None}) is record


def test_the_pipeline_keeps_the_box_s_record_fresh_and_asks_again_when_its_setting_changes(tmp_path):
    """The record in the pipeline, on a Git checkout: the evidence holds the text files Git tracks that the snapshot
    does not record. The checkout's Git configuration names its own programs (an fsmonitor hook, a hooks folder, a
    filter on every file), each of which, run, leaves a mark: listing what Git tracks and telling binary files apart
    run nothing of the project (AGENTS.md)."""
    import subprocess
    from daodan.core import dynamic, pipeline
    project, marks = tmp_path / "shop", tmp_path / "marks"
    marker = tmp_path / "ran.txt"
    marks.mkdir()
    mark = f"#!/bin/sh\ntouch {marks}/\"$(basename \"$0\")\"\ncat\n"
    write(project, {"package.json": PACKAGE, "src/main.js": "console.log(1)\n",
                    "setup.py": f"open({str(marker)!r}, 'w').write('ran')\n",
                    "justfile": "dev:\n    node src/main.js\n", ".devcontainer/devcontainer.json": '{"postCreateCommand": "npm ci"}\n',
                    "docker/app.Dockerfile": "FROM node:22\n", ".env": f"TOKEN={SECRET}\n", "node_modules/a/run": "x\n",
                    "tools/mark": mark, **{f"tools/hooks/{hook}": mark for hook in ("post-index-change", "pre-commit")}})
    (project / "logo.bin").write_bytes(b"\x00\x01\x02 not text")
    for script in (project / "tools").rglob("*"):
        script.chmod(0o755)
    subprocess.run(["git", "init", "-q", str(project)], check=True)
    subprocess.run(["git", "-C", str(project), "add", "-A", "-f"], check=True)
    (project / ".gitattributes").write_text("* filter=evil diff=evil\n", encoding="utf-8")
    for key, value in (("core.fsmonitor", str(project / "tools/mark")), ("core.hooksPath", str(project / "tools/hooks")),
                       ("filter.evil.clean", str(project / "tools/mark")), ("filter.evil.smudge", str(project / "tools/mark")),
                       ("filter.evil.required", "true"), ("diff.evil.textconv", str(project / "tools/mark"))):
        subprocess.run(["git", "-C", str(project), "config", key, value], check=True)
    service = mcp_service.MapService(project)
    service.create_run(".", "r1", engine=False)
    manifest = resolve_run_snapshot(project / ".daodan/map/runs/r1",
                                    json.loads((project / ".daodan/map/runs/r1/state.json").read_text(encoding="utf-8")))
    pipeline.run(manifest, stop="link_calls", fast_scan=True)
    assert box.recorded(manifest)["state"] == "missing"  # the static graph first: the box is the dynamic step's
    pipeline.run(manifest, start="run_and_observe", stop="run_and_observe", fast_scan=True)
    assert box.recorded(manifest)["state"] == "stub" and box.state(manifest, environment={}) == "fresh"
    asked = box.given(manifest)
    files = {rel for found in asked["evidence"].values() for rel in found}
    assert {"package.json", "justfile", ".devcontainer/devcontainer.json", "docker/app.Dockerfile"} <= files
    assert not files & {".env", "logo.bin", "node_modules/a/run", "src/main.js", "setup.py"} and asked["evidence_partial"] is None

    proposed = command(source="proposal", declared_in=None, has=None, rests_on=["src/main.js:1"], why="Node runs it.",
                       argv=["node", "src/main.js"], surface=None, port=None)
    written = command(argv=["just", "dev"], declared_in="justfile:2", has="node src/main.js", surface=None, port=None)
    setting = {"DAODAN_BOX_COMMANDS": json.dumps({"engine": "command", "argv": harness(
        tmp_path, answer(proposed, written), picked=("package.json", "justfile"))})}
    assert box.state(manifest, environment=setting) == "stale"
    record = box.ensure(manifest, environment=setting)
    assert record["state"] == "ran", record["gaps"]
    # the line of a file outside the snapshot is read where it stands and checked as any other
    assert [one["argv"] for one in record["output"]["commands"]] == [["node", "src/main.js"], ["just", "dev"]], record["gaps"]
    assert box.state(manifest, environment=setting) == "fresh" and box.ensure(manifest, environment=setting) == record
    (project / ".devcontainer/devcontainer.json").write_text('{"postCreateCommand": "npm ci && npm test"}\n', encoding="utf-8")
    assert box.state(manifest, environment=setting) == "stale"  # a file of the evidence outside the snapshot changed
    assert not marker.exists() and list(marks.iterdir()) == []
    offered = dynamic._proposed(manifest, {})
    assert offered["starts"] == box.merged({}, record)["starts"] and len(offered["starts"]) == 2
    assert offered["starts"][0]["grade"] == "proposto"


def test_commands_units_and_header_disambiguate_ecosystems_and_reject_v4_cache(tmp_path):
    """Same-root cross-ecosystem modules (`ecosystems` from `module_derive`) get distinct unit_keys in `_units`,
    `header()` matches them cleanly, and `commands.VERSION == 5` invalidates/drops v4 records."""
    graph = {"modules": [
        {"id": "m-php", "name": "demo", "provenance": "build", "paths": ["."], "manifests": ["composer.json"],
         "ecosystems": ["composer"], "toolchains": [{"tool": "php"}]},
        {"id": "m-js", "name": "demo", "provenance": "build", "paths": ["."], "manifests": ["package.json"],
         "ecosystems": ["npm"], "toolchains": [{"tool": "node"}]},
    ]}
    units = box._units(graph)
    assert units == {"m-php": "demo@.@composer", "m-js": "demo@.@npm"}
    mods = box._modules(graph)
    assert {m["tool"] for m in mods} == {"composer", "npm"}
    asked = {"schema": box.INPUT, "modules": mods, "found": {}, "entries": {}, "evidence": {},
             "evidence_partial": None}
    hdr = box.header(asked, "demo@.@composer")
    assert hdr.startswith("UNIT: demo@.@composer\nroot=.")
    assert "UNIT: the whole system" not in hdr

    assert box.VERSION == 5
    manifest = tmp_path / "manifest.sqlite"
    manifest.write_bytes(b"")
    old = {"schema": boxes.SCHEMA, "box": box.NAME, "version": 4, "state": "ran",
           "output": {"commands": [], "gaps": []}, "gaps": [], "digest": "stale"}
    box.path(manifest).write_text(json.dumps(old), encoding="utf-8")
    assert box.recorded(manifest)["state"] == "missing"
    assert box.state(manifest, environment={}) == "missing"
