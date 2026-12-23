"""The delegated command discovery task, its configured engines and the records consumed by the pipeline."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import delegated_tasks, engines, mcp_service, secret_mask  # noqa: E402
from daodan.core.delegated_tasks import commands as box  # noqa: E402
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


def test_installation_confirmation_matches_the_module_command_and_site(tmp_path):
    workflow = ".github/workflows/test.yml"
    text = "jobs:\n  qa:\n    runs-on: ubuntu-latest\n    steps:\n      - run: apt install graphviz\n      - run: pytest\n"
    write(tmp_path, {workflow: text, "web/package.json": PACKAGE})
    site = workflow + "#jobs.qa.steps.0"
    found = {"prepares": [{"root": ".", "argv": ["apt-get", "install", "graphviz"], "declared_in": site}],
             "tests": [{"root": ".", "declared_in": workflow + "#jobs.qa.steps.1"}]}
    valid = command(kind="prepares", source="ci", status="confirmed", surface=None, port=None,
                    argv=found["prepares"][0]["argv"], declared_in=site, has=None)
    wrong = {**valid, "argv": ["apt-get", "install", "ffmpeg"]}
    engine = Said(json.dumps(answer(valid, wrong, {**valid, "root": "web"},
                                    {**valid, "declared_in": found["tests"][0]["declared_in"]},
                                    {**wrong, "status": "corrected", "has": "apt install graphviz", "why": "video"},
                                    {**wrong, "status": "added", "has": "apt install ffmpeg", "why": "video"})),
                  picked=[workflow])
    ran = delegated_tasks.run(box.TASK, given(found=found, evidence={"shop": {workflow: len(text)}}),
                              engine, box.project(tmp_path))
    assert ran["state"] == "ran"
    assert [item["argv"] for item in ran["output"]["commands"]] == [valid["argv"]]
    assert len(ran["gaps"]) == 5
    assert "ci_steps" not in box.merged(found, ran)


def test_pip_installation_cited_by_the_model_may_use_kiris_installer(tmp_path):
    write(tmp_path, {"setup.sh": "pip install colorama\n"})
    correction = command(kind="prepares", source="project", status="corrected", surface=None, port=None,
                         argv=["uv", "pip", "install", "colorama"], declared_in="setup.sh:1",
                         has="pip install colorama", why="Use the installer available in Kiri")
    checked, gaps = box.check({}, answer(correction), box.project(tmp_path))
    assert not gaps and checked["commands"] == [correction]
    [step] = box.merged({}, {"state": "ran", "output": checked})["ci_steps"]
    assert step["optional"] and step["run"] == "uv pip install colorama"


def test_every_reference_of_the_corpus_is_a_label_the_box_s_schema_takes():
    """The corpus' `commands.json` are the box's labels as they are: training and measure need no other format."""
    references = sorted(EXAMPLES.glob("*/commands.json"))
    assert len(references) >= 100
    for reference in references:
        labelled = box.label(json.loads(reference.read_text(encoding="utf-8")))
        output, gaps = delegated_tasks.well_formed(labelled, box.OUTPUT)
        assert gaps == [] and output == labelled, reference.parent.name


def test_a_box_without_an_engine_is_a_stub_that_says_how_to_set_one():
    record = delegated_tasks.run(box.TASK, given())
    assert record["state"] == "stub" and record["output"] is None
    assert record["gaps"][0]["kind"] == "box_engine_unavailable" and "DAODAN_TASK_COMMANDS" in record["gaps"][0]["remedy"]


def test_delegate_and_legacy_box_cli_share_the_python_contract(tmp_path, monkeypatch, capsys):
    from daodan.__main__ import main
    from daodan.core import boxes as legacy
    from daodan.core.boxes.commands import BOX

    for key in ("DAODAN_TASK_COMMANDS", "DAODAN_BOX_COMMANDS", "DAODAN_TASK", "DAODAN_BOX"):
        monkeypatch.delenv(key, raising=False)
    source = tmp_path / "input.json"
    source.write_text(json.dumps(given()), encoding="utf-8")
    assert legacy.Box is delegated_tasks.Task and BOX is box.TASK
    record = legacy.run(box=BOX, given=given())
    assert (record["schema"], record["box"], record["state"]) == ("daodan/box/v1", "commands", "stub")
    for verb in ("delegate", "box"):
        with pytest.raises(SystemExit) as exited:
            main([verb, "commands", str(source)])
        assert exited.value.code == 0
        assert json.loads(capsys.readouterr().out) == record


def test_existing_settings_and_snapshot_survive_the_rename(tmp_path):
    import hashlib

    raw = '{"engine":"codex"}'
    old = {"DAODAN_BOX_COMMANDS": raw}
    new = {"DAODAN_TASK_COMMANDS": raw}
    assert delegated_tasks.setting("commands", {"DAODAN_BOX": raw}) == {"engine": "codex"}
    assert delegated_tasks.raw_setting("commands", {**old, "DAODAN_TASK": "default"}) == raw
    assert delegated_tasks.raw_setting("commands", {**new, "DAODAN_BOX_COMMANDS": "old"}) == raw
    assert delegated_tasks.raw_setting("runnable", {"DAODAN_BOX": "old", "DAODAN_TASK": raw}) == raw

    path = tmp_path / "commands-box.json"
    key = hashlib.sha256(json.dumps(["daodan/box/v1", "commands", box.VERSION, "sources", raw]).encode()).hexdigest()
    saved = {"schema": "daodan/box/v1", "box": "commands", "version": box.VERSION, "state": "ran",
             "engine": "codex", "digest": key, "output": answer(), "gaps": []}
    path.write_text(json.dumps(saved), encoding="utf-8")
    assert delegated_tasks.state(box.TASK, path, "sources", new) == "fresh"
    assert delegated_tasks.recorded(path, box.TASK) == saved


def test_daodan_engine_environment_feeds_delegated_tasks_without_exposing_api_keys():
    assert delegated_tasks.raw_setting("commands", {"OPENAI_API_KEY": "sk-only"}) is None
    assert delegated_tasks.setting("commands", {"DAODAN_ENGINE": "claude_code"}) == {"engine": "claude_code"}
    remote_env = {
        "DAODAN_ENGINE": "remote",
        "DAODAN_API_BASE_URL": "https://e.example/v1",
        "DAODAN_API_MODEL": "m",
        "DAODAN_API_KEY": "sk-secret",
    }
    raw = delegated_tasks.raw_setting("commands", remote_env)
    assert raw is not None and "sk-secret" not in raw
    assert json.loads(raw) == {
        "api_key_env": "DAODAN_API_KEY",
        "base_url": "https://e.example/v1",
        "engine": "remote",
        "model": "m",
        "protocol": "openai-chat",
    }
    assert delegated_tasks.raw_setting("commands", {**remote_env, "DAODAN_TASK": '{"engine":"codex"}'}) == '{"engine":"codex"}'


def test_the_engine_reads_each_call_masked_and_answers_in_words_around_its_json(tmp_path):
    readme = f"token {SECRET}\n"
    write(tmp_path, {"package.json": PACKAGE, "README.md": readme})
    engine = Said("Here it is:\n```json\n" + json.dumps(answer(command())) + "\n```\nDone.", picked=("package.json", "README.md"))
    asked = given(evidence={"shop": {"package.json": len(PACKAGE), "README.md": len(readme),
                                     "CHANGELOG.md": 30_000}})  # more than a unit reads
    record = delegated_tasks.run(box.TASK, asked, engine, box.project(tmp_path))
    assert record["state"] == "ran" and record["engine"] == "said" and record["gaps"] == []
    assert record["output"]["commands"][0]["argv"] == ["npm", "run", "dev"]
    pick, read = engine.tasks
    # the model chooses in an index of paths and sizes, then reads the files it chose, each line after its number
    assert pick["schema"] == box.PICKED and pick["prompt"] == (
        f"UNIT: shop\nroot=.\nFILES:\nCHANGELOG.md 30000\nREADME.md {len(readme)}\npackage.json 97\n")
    assert read["schema"] == box.OUTPUT and read["prompt"].startswith('UNIT: shop\nroot=.\n=== package.json ===\n1| {\n')
    assert '4|     "dev": "vite --port 5173",\n' in read["prompt"] and read["prompt"].endswith("SO FAR: -\nLAST")
    assert SECRET not in read["prompt"] and "=== README.md ===\n1| token ***" in read["prompt"]
    # an engine that does not decode to the schema reads it after the call's instruction
    assert read["system"] == f"{box.SYSTEM}\n{delegated_tasks.ANSWER}{json.dumps(box.OUTPUT, separators=(',', ':'))}"
    assert pick["system"] == f"{box.PICK.format(read=box.READ)}\n{delegated_tasks.ANSWER}{json.dumps(box.PICKED, separators=(',', ':'))}"
    # the index's unit (the snapshot's sizes), which the read checks and counts by
    assert "its size in bytes" in pick["system"] and f"at most {box.READ} bytes in all" in pick["system"]
    assert delegated_tasks.first(box.TASK, asked) == [pick["prompt"]]  # what the first calls cost, nothing asked
    small = Said(json.dumps(answer(command())))
    assert delegated_tasks.run(box.TASK, given(), small, box.project(tmp_path))["state"] == "ran"
    assert [task["schema"] for task in small.tasks] == [box.OUTPUT]  # files that fit are all read: no choice asked


@pytest.mark.parametrize("reference", ["[user:NEVER_GRANTED]", "[.env:OLD_PIN]"])
def test_private_output_reference_in_a_model_answer_never_grants_a_value(tmp_path, reference):
    from daodan.core import container

    write(tmp_path, {"package.json": PACKAGE})
    log = tmp_path / "failure.log"
    log.write_text(f"login: a-plain-password code=6732 {SECRET}", encoding="utf-8")
    values = {"user": {"PASSWORD": "a-plain-password", "PIN": "6732"}}
    kept, gaps = container.scrubbed([str(log)], container.masker(values), values, tmp_path)
    assert kept and not gaps
    diagnostic = log.read_text(encoding="utf-8")
    assert diagnostic == f"login: [user:PASSWORD] code=[user:PIN] {'*' * len(SECRET)}"
    write(tmp_path, {"README.md": diagnostic + "\n"})
    engine = Said(json.dumps(answer(command(env={"PIN": reference}, file_env={".env": ["PIN"]}))))
    record = delegated_tasks.run(box.TASK, given(evidence={"shop": {"package.json": len(PACKAGE), "README.md": 90}}),
                                 engine, box.project(tmp_path))
    assert diagnostic in engine.tasks[-1]["prompt"]
    assert not record["output"]["commands"] and record["gaps"][0]["kind"] == "box_item_malformed"
    assert "a-plain-password" not in json.dumps(record) and "6732" not in json.dumps(record)


def test_nothing_is_sent_where_masking_cannot_run(monkeypatch, tmp_path):
    def broken(*_):
        raise ValueError("no secretlint")
    write(tmp_path, {"package.json": PACKAGE})
    monkeypatch.setattr(secret_mask, "masked", broken)
    engine = Said("{}")
    record = delegated_tasks.run(box.TASK, given(), engine, box.project(tmp_path))
    assert record["state"] == "failed" and record["gaps"][0]["kind"] == "box_prompt_withheld" and engine.tasks == []


def test_an_answer_that_breaks_the_schema_fails_and_a_broken_item_is_dropped_alone(tmp_path):
    write(tmp_path, {"package.json": PACKAGE})
    there = box.project(tmp_path)
    record = delegated_tasks.run(box.TASK, given(), Said("no json here"), there)
    assert record["state"] == "failed" and record["gaps"][0]["kind"] == "box_answer_malformed"  # no call answered
    record = delegated_tasks.run(box.TASK, given(), Said(json.dumps({"commands": "npm run dev"})), there)
    assert record["state"] == "failed" and record["gaps"][0]["kind"] == "box_answer_malformed"
    broken = {k: v for k, v in command(argv=["npm", "test"]).items() if k != "runner"}
    record = delegated_tasks.run(box.TASK, given(), Said(json.dumps(answer(command(), broken))), there)
    assert record["state"] == "ran" and len(record["output"]["commands"]) == 1
    assert [gap["kind"] for gap in record["gaps"]] == ["box_item_malformed"] and "commands[1]" in record["gaps"][0]["detail"]
    record = delegated_tasks.run(box.TASK, given(), Said("", state="failed"), there)
    assert record["state"] == "failed" and "500" in record["gaps"][0]["detail"]
    record = delegated_tasks.run(box.TASK, given(), Said(json.dumps(answer(command()))), there, cancelled=lambda: True)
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
    assert [one["argv"] for one in output["commands"]] == [["make", "b"], ["make", "a"]]  # each call's, in order
    assert box.asked(asked, lambda *_: None, there) is None  # calls made, none answered
    assert box.asked(asked, ask, None)["commands"] == []  # without a project no file is read


def test_a_pick_that_names_no_file_of_the_index_reads_the_index_in_its_order(monkeypatch):
    monkeypatch.setattr(box, "READ", 100)
    texts = {"a.yml": "run: make a\n", "b.yml": "x" * 200}  # more than a unit reads: a pick chooses
    asked = given(evidence={"shop": {rel: len(text) for rel, text in texts.items()}})
    reads = []

    def ask(system, schema, text):
        if schema == box.PICKED:
            return {"files": ["./a.yml"]}  # no path of the index
        reads.append(text)
        return answer(command(argv=["make", "a"]))
    output = box.asked(asked, ask, box.Project(frozenset(texts), frozenset({"."}), texts.get))
    assert ["=== a.yml ===" in text and "=== b.yml ===" not in text for text in reads] == [True]  # b.yml is over READ
    assert [one["argv"] for one in output["commands"]] == [["make", "a"]]


def test_a_pick_that_names_no_file_reads_no_text_over_what_is_left_by_its_size_in_the_index():
    """With an empty pick the index is read in its order: once what is left of READ is under a file's size in the
    index, the model's own count, that file's text is never read, however many follow."""
    texts = {f"ci/{n:04}.yml": "x" * 5_000 for n in range(3_000)}
    asked = given(evidence={"shop": {rel: len(text) for rel, text in texts.items()}})
    read = []

    def text(rel):
        read.append(rel)
        return texts.get(rel)
    box.asked(asked, lambda system, schema, prompt: {"files": []} if schema == box.PICKED else answer(),
              box.Project(frozenset(texts), frozenset({"."}), text))
    assert read == sorted(texts)[:box.READ // 5_000]


def test_what_is_left_of_a_units_read_is_counted_in_bytes_as_the_index(monkeypatch):
    """A file's text takes its bytes from READ, the unit the index and the pick give: a file of 40 two-byte characters
    leaves 20 of 100, under the 30 of the next."""
    monkeypatch.setattr(box, "READ", 100)
    texts = {"a.yml": "é" * 40, "b.yml": "x" * 30}
    asked = given(evidence={"shop": {rel: len(text.encode("utf-8")) for rel, text in texts.items()}})
    reads = []

    def ask(system, schema, text):
        if schema == box.PICKED:
            return {"files": []}
        reads.append(text)
        return answer()
    box.asked(asked, ask, box.Project(frozenset(texts), frozenset({"."}), texts.get))
    assert ["=== a.yml ===" in text and "=== b.yml ===" not in text for text in reads] == [True]


def test_a_unit_no_call_answers_is_named_in_a_gap_and_its_record_is_asked_again(tmp_path):
    write(tmp_path, {"package.json": PACKAGE, "api/package.json": PACKAGE})
    asked = given(modules=("shop", "api"), evidence={"shop": {"package.json": len(PACKAGE)},
                                                     "api": {"api/package.json": len(PACKAGE)}})

    class Halves:
        NAME = "halves"

        def run(self, task, say=lambda kind, **data: None, cancelled=lambda: False):
            text = json.dumps(answer(command())) if task["prompt"].startswith("UNIT: shop") else "no json here"
            return {"state": "done", "text": text, "session": None, "cause": None}
    path = tmp_path / box.FILE
    record = delegated_tasks.ensure(box.TASK, path, "sources", lambda: asked, box.project(tmp_path),
                                    environment={}, engine=Halves())
    assert record["state"] == "ran" and [one["unit"] for one in record["output"]["commands"]] == ["shop"]
    assert [(gap["kind"], gap["detail"]) for gap in record["gaps"] if gap["kind"] != "box_answer_malformed"] == [
        ("box_modules_unanswered", "no answer: api")]
    assert delegated_tasks.state(box.TASK, path, "sources", {}) == "stale"
    assert record["version"] == box.VERSION > 8  # a record of 8, which may have left a unit with no gap, is not read
    names = [f"unit-{index}-{'x' * 40}" for index in range(10)]  # more than one gap's text holds
    gaps = box.check(asked, {**answer(), "unanswered": names}, None)[1]
    details = [gap["detail"] for gap in gaps if gap["kind"] == "box_modules_unanswered"]
    assert len(details) > 1 and all(len(detail) <= delegated_tasks.GAP_TEXT for detail in details)
    assert [name for detail in details for name in detail.removeprefix("no answer: ").split(", ")] == names  # whole


def test_a_long_found_command_is_whole_or_its_first_word_partial_and_never_offered_cut(tmp_path):
    long = ["java", *(f"-Dp{index}=v" for index in range(27)), "-jar", "app.jar"]  # more than 20 words
    script = ["sh", "-c", "x" * box.FOUND_CHARS]  # more than a FOUND command's characters
    suites = [f"tests/t{index}" for index in range(30)]
    record = {"starts": [{"root": ".", "argv": long, "declared_in": "Makefile:2"},
                         {"root": ".", "argv": script, "declared_in": "Makefile:4"}],
              "tests": [{"root": ".", "runner": "pytest", "args": suites, "declared_in": "pytest.ini"}]}
    found = box.declared(record)
    assert [one["argv"] for one in found["starts"]] == [long, ["sh"]] and found["starts"][1]["partial"]
    assert found["tests"] == [{"root": ".", "runner": "pytest", "args": suites, "declared_in": "pytest.ini"}]
    write(tmp_path, {"Makefile": "start:\n\tjava -jar app.jar\nshell:\n\tsh -c x\n"})
    confirmed = command(status="confirmed", argv=long, declared_in="Makefile:2", has=None, surface=None, port=None)
    echoed = {**confirmed, "argv": ["sh"], "declared_in": "Makefile:4"}
    # the echo from another spelling of its folder, and a command at the cut one's place that quotes nothing
    unquoted = {**echoed, "status": "corrected", "argv": ["sh", "-c"]}
    output, gaps = box.check(given(found=found), answer(confirmed, echoed, {**echoed, "root": "./"}, unquoted),
                             box.project(tmp_path))
    assert output["commands"] == [confirmed]
    assert [gap["kind"] for gap in gaps] == ["box_commands_dropped"] * 3
    assert ["partial" in gap["detail"] for gap in gaps] == [True, True, False]
    assert "'Makefile:4' does not hold None" in gaps[2]["detail"]
    assert box.merged(record, {"state": "ran", "output": output})["starts"] == record["starts"]  # the record's own


def test_a_command_two_units_give_is_kept_once_from_the_copy_the_project_shows(tmp_path):
    write(tmp_path, {"apps/web/package.json": PACKAGE, "README.md": "# Shop\n"})
    asked = given(modules=("web",), evidence={"": {"README.md": 7}, "web": {"apps/web/package.json": len(PACKAGE)}})
    dev = command(root="apps/web", declared_in="apps/web/package.json:4")

    def ask(system, schema, text):
        if text.startswith(f"UNIT: {box.WHOLE}"):  # asked first, as "" sorts first
            return answer({**dev, "declared_in": "apps/web/package.json:9"})  # a line the file has not
        return answer(dev, dev)
    there = box.project(tmp_path)
    output, gaps = box.check(asked, box.asked(asked, ask, there), there)
    assert [(one["unit"], one["declared_in"]) for one in output["commands"]] == [("web", "apps/web/package.json:4")]
    assert [gap["kind"] for gap in gaps] == ["box_commands_dropped"] and "package.json:9" in gaps[0]["detail"]


def test_a_line_ends_at_a_newline_alone_as_tree_sitter_and_the_pre_map_count_lines(tmp_path):
    assert box._numbered("a\n\fb\nc\u2028d\n") == "1| a\n2| \fb\n3| c\u2028d\n"
    assert box._pieces(box._numbered("x\na\u2028b\n"), 10) == ["1| x\n", "2| a\u2028b\n"]  # a piece ends at a line's end
    write(tmp_path, {"package.json": '{\n  "description": "one\u2028two",\n  "scripts": {\n    "dev": "vite"\n  }\n}\n'})
    grounds = box._Grounds({}, box.project(tmp_path), exact_manifests=True)
    assert grounds.cited("package.json:4", '"dev": "vite"') and not grounds.cited("package.json:5", '"dev": "vite"')


def test_with_no_engine_and_no_setting_the_stub_reads_nothing_of_the_snapshot(tmp_path, monkeypatch):
    def read(*_args, **_kwargs):
        raise AssertionError("the snapshot is read")
    monkeypatch.setattr(box, "_read", read)
    manifest = tmp_path / "manifest.sqlite"
    record = box.ensure(manifest, environment={})
    assert record["state"] == "stub" and record["gaps"][0]["kind"] == "box_engine_unavailable"
    assert box.state(manifest, environment={}) == "fresh" and box.ensure(manifest, environment={}) == record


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
    log_path = tmp_path / "mukade-calls.jsonl"
    py_script = tmp_path / "fake_mukade.py"
    py_script.write_text(
        "import json, os, pathlib, sys\n"
        "args = sys.argv[1:]\n"
        "prompt = sys.stdin.read()\n"
        "schema_path = args[args.index('--schema') + 1] if '--schema' in args else None\n"
        "schema = json.loads(pathlib.Path(schema_path).read_text(encoding='utf-8')) if schema_path else None\n"
        "key_env = args[args.index('--key-env') + 1] if '--key-env' in args else None\n"
        "rec = {'argv': args, 'prompt': prompt, 'schema': schema, 'key': os.environ.get(key_env) if key_env else None}\n"
        f"with open({str(log_path)!r}, 'a', encoding='utf-8') as f: f.write(json.dumps(rec) + '\\n')\n"
        f"text = json.dumps({answer(command())!r})\n"
        "print(json.dumps({'schema': 'mukade.ask/1', 'ok': True, 'harness': 'remote', 'text': text, 'ephemeral': True}))\n",
        encoding="utf-8",
    )
    if os.name == "nt":
        mukade_bin = tmp_path / "mukade.cmd"
        mukade_bin.write_text(f'@"{sys.executable}" "{py_script}" %*\r\n', encoding="utf-8")
    else:
        mukade_bin = tmp_path / "mukade"
        mukade_bin.write_text(f"#!{sys.executable}\n" + py_script.read_text(encoding="utf-8"), encoding="utf-8")
        mukade_bin.chmod(0o755)
    env = {"BOX_KEY": "sk-local", "DAODAN_MUKADE": str(mukade_bin)}
    engine = delegated_tasks.engine_of({"engine": "remote", "base_url": "http://127.0.0.1:8080/v1", "model": "daodan-commands",
                              "api_key_env": "BOX_KEY"}, env)
    assert isinstance(engine, engines.MukadeRemote) and engine.api_key == "sk-local"
    record = delegated_tasks.run(box.TASK, given(), engine, box.project(tmp_path))
    assert record["state"] == "ran" and record["engine"] == "remote"
    assert record["model"] == "daodan-commands" and record["version"] == box.TASK.version  # who answered, for the map
    sent = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    assert len(sent) == 1
    assert sent[0]["schema"] == box.OUTPUT
    assert sent[0]["key"] == "sk-local" and "sk-local" not in sent[0]["argv"]
    assert "--base-url" in sent[0]["argv"] and "http://127.0.0.1:8080/v1" in sent[0]["argv"]
    assert "--protocol" in sent[0]["argv"] and "openai-chat" in sent[0]["argv"]
    assert "--no-tools" in sent[0]["argv"]
    # each call's schema is passed via --schema, never duplicated as text in the prompt
    assert delegated_tasks.ANSWER not in sent[0]["prompt"]


def test_a_local_harness_answers_from_an_empty_folder_and_runs_nothing_of_the_project(tmp_path):
    """Every tool Daodan starts on the host is tried on a project file that leaves a mark if run (AGENTS.md)."""
    project = tmp_path / "shop"
    marker = tmp_path / "ran.txt"
    write(project, {"package.json": PACKAGE, "setup.py": f"open({str(marker)!r}, 'w').write('ran')\n",
                    "run.sh": f"echo ran > {marker}\n"})
    cwd_log = tmp_path / "cwd.json"
    py_script = tmp_path / "fake_mukade_harness.py"
    py_script.write_text(
        "import json, os, sys\n"
        "args = sys.argv[1:]\n"
        "if args[:1] == ['harnesses']:  # `--no-tools` takes every tool away\n"
        "    print(json.dumps({'schema': 'mukade.harnesses/1', 'harnesses': [{'harness': args[1],\n"
        "        'no_tools': {'supported': True, 'partial': False, 'how': 'switches'},\n"
        "        'system': {'mode': 'native', 'how': 'its switch'}}]}))\n"
        "    sys.exit(0)\n"
        "prompt = sys.stdin.read()\n"
        "cwd = args[args.index('--cwd') + 1]\n"
        f"open({str(cwd_log)!r}, 'w', encoding='utf-8').write(json.dumps([cwd, os.listdir(cwd)]))\n"
        f"text = json.dumps({{'files': ['package.json']}} if 'FILES:\\n' in prompt else {answer(command())!r})\n"
        "print(json.dumps({'schema': 'mukade.ask/1', 'ok': True, 'harness': 'claude_code', 'text': text, 'ephemeral': True}))\n",
        encoding="utf-8",
    )
    if os.name == "nt":
        mukade_bin = tmp_path / "mukade_h.cmd"
        mukade_bin.write_text(f'@"{sys.executable}" "{py_script}" %*\r\n', encoding="utf-8")
    else:
        mukade_bin = tmp_path / "mukade_h"
        mukade_bin.write_text(f"#!{sys.executable}\n" + py_script.read_text(encoding="utf-8"), encoding="utf-8")
        mukade_bin.chmod(0o755)
    engine = delegated_tasks.engine_of({"engine": "claude_code"}, {"DAODAN_MUKADE": str(mukade_bin), "PATH": ""})
    assert isinstance(engine, engines.MukadeHarness)
    record = delegated_tasks.run(box.TASK, given(), engine, box.project(project))
    assert record["state"] == "ran" and record["engine"] == "claude_code" and len(record["output"]["commands"]) == 1
    assert not marker.exists()
    folder, listed = json.loads(cwd_log.read_text(encoding="utf-8"))
    assert Path(folder) != project.resolve() and listed == [] and not Path(folder).exists()


def test_the_setting_of_a_box_comes_from_its_variable_else_every_box_s():
    assert delegated_tasks.setting("commands", {}) is None
    every = {"DAODAN_TASK": '{"engine": "codex"}'}
    assert delegated_tasks.setting("commands", every) == {"engine": "codex"}
    own = {**every, "DAODAN_TASK_COMMANDS": '{"engine": "remote", "base_url": "http://127.0.0.1:11434/v1", "model": "qwen3"}'}
    assert delegated_tasks.setting("commands", own)["engine"] == "remote"
    assert isinstance(delegated_tasks.engine_of(delegated_tasks.setting("commands", own)), engines.MukadeRemote)
    for wrong in ('["codex"]', "{", '{"engine": 1}'):
        with pytest.raises(ValueError):
            delegated_tasks.setting("commands", {"DAODAN_TASK": wrong})
    for legacy in ({"engine": "gpt"}, {"engine": "openai", "base_url": "https://a.test/v1", "model": "m"},
                   {"engine": "claude"}, {"engine": "command", "argv": ["x"]},
                   {"engine": "mcp", "server": {"url": "http://127.0.0.1:1"}, "tool": "t"},
                   {"engine": "remote", "base_url": "https://a.test/v1", "model": "m", "api_key_env": 123},
                   {"engine": "remote", "base_url": "https://a.test/v1", "model": "-bad"}):
        with pytest.raises(ValueError):
            delegated_tasks.engine_of(legacy)


def test_the_box_s_proposals_reach_the_dynamic_step_as_proposto_and_never_replace_the_user_s():
    from daodan.core import commands
    record = {"starts": [{"root": "api", "argv": ["go", "run", "."], "by": "user", "grade": "confermato"}],
              "tests": [{"root": ".", "runner": "pytest", "declared_in": "pyproject.toml"}]}
    ran = {"state": "ran", "output": answer(
        command(root="web"), command(root="api", argv=["air"]), command(kind="tests", argv=["pytest", "-q"], runner="pytest"),
        command(root="web"))}
    merged = box.merged(record, ran)
    site = box._proposal_site(command(root="web"))
    assert site.startswith("commands-box.json#commands.") and len(site.split(".")[-1]) == 20
    assert merged["starts"][1:] == [{"root": "web", "argv": ["npm", "run", "dev"], "declared_in": site,
                                     "by": "assistant", "grade": commands.GRADES["assistant"], "proposed_by": box.PROPOSED_BY,
                                     "mode": "start", "runner": "npm", "port": 5173, "needs_build": False, "surface": "web"}]
    assert merged["tests"][1]["runner"] == "pytest" and record["starts"] == merged["starts"][:1]
    assert box.merged(record, {"state": "stub", "output": None}) is record


def test_install_feedback_checks_evidence_and_needs_a_choice_for_each_new_command(tmp_path, monkeypatch):
    from daodan.core import dynamic, premap
    from daodan.core.pipeline import plan
    from daodan.core.preparation import system_packages

    write(tmp_path, {"package.json": PACKAGE, "README.md": "The screenshots require OCR with English data.\n"})
    place = ".github/workflows/test.yml#jobs.test.steps.2"
    native = system_packages.option(".", ["apt-get", "install", "tesseract-ocr"], place)
    steps, prepares = system_packages.installations([{**native, "env": {"TOKEN": SECRET}}], [])
    record = {"ci_steps": steps, "prepares": prepares, "packages": system_packages.packages(prepares)}
    found = box.declared(record)
    assert found["prepares"] == [{"root": ".", "declared_in": place, "optional": True,
                                  "argv": ["apt-get", "install", "tesseract-ocr"]}]
    confirmed = command(kind="prepares", status="confirmed", source="ci", declared_in=place,
                        argv=found["prepares"][0]["argv"], surface=None, port=None, has=None)
    addition = {**confirmed, "status": "added", "source": "proposal", "declared_in": None,
                "argv": ["apt-get", "install", "tesseract-ocr-eng"], "rests_on": ["README.md:1"], "why": "English OCR"}
    engine = Said(json.dumps(answer(confirmed, addition,
                                    {**addition, "argv": ["sh", "-c", "echo bad"]},
                                    {**addition, "argv": ["npm", "ci"], "rests_on": ["missing:7"]})))
    asked = given(found=found, evidence={"shop": {"README.md": 50}})
    ran = delegated_tasks.run(box.TASK, asked, engine, box.project(tmp_path))
    assert len(engine.tasks) == 1
    assert "FOUND prepares:" in engine.tasks[0]["prompt"] and SECRET not in engine.tasks[0]["prompt"]
    assert [c["status"] for c in ran["output"]["commands"]] == ["confirmed", "added"]
    assert [g["kind"] for g in ran["gaps"]] == ["box_commands_dropped"] * 2
    merged = box.merged(record, ran)
    initial, proposed = merged["ci_steps"]
    assert len(merged["prepares"]) == 2 and merged["prepares"][1]["grade"] == "proposto"
    assert box.declared(merged) == found
    assert merged["packages"] == record["packages"]
    assert initial == record["ci_steps"][0] and len(record["ci_steps"]) == 1
    assert proposed["grade"] == "proposto" and proposed["optional"] and "README.md:1" in proposed["name"]
    suite = {"runner": "pytest", "root": ".", "declared_in": "pyproject.toml"}
    manifest = tmp_path / "manifest.sqlite"
    monkeypatch.setattr(premap, "load_record", lambda _: record)
    box.path(manifest).write_text(json.dumps(ran))
    ctx = plan._env_context(manifest, None)
    alternatives = [{**suite, "kind": "tests"}, {"root": ".", "kind": "starts"}]
    bundles = plan._listed(alternatives, None, ctx)["variables"]
    assert len(bundles) == 2 and SECRET not in json.dumps(bundles)
    for bundle in bundles:
        [suggestion] = [step for step in bundle["ci_steps"] if step.get("by") == "assistant"]
        assert suggestion["grade"] == "proposto" and not suggestion["chosen"]
        assert suggestion["packages"] == ["tesseract-ocr-eng"]
    choice = {**suite, "kind": "tests", "ci_steps": [proposed["declared_in"]]}
    for selected, wanted in ((None, []), ([choice], [["tesseract-ocr-eng"]])):
        resolved, _ = dynamic._test_context(merged, tmp_path, suite, selected, {}, {})
        assert [step["packages"] for step in resolved["steps"]] == wanted
    revised = box.merged(record, {"state": "ran", "output": answer(
        {**addition, "status": "corrected", "argv": ["apt", "install", "tesseract-ocr-jpn"]})})
    assert dynamic._test_context(revised, tmp_path, suite, [choice], {}, {})[0]["steps"] == []
    assert box.check(asked, answer(addition), None)[0]["commands"] == []


def test_model_can_complete_a_native_start_without_changing_its_preselection():
    from daodan.core import dynamic
    from daodan.core.dynamic import app

    native = {"root": "web", "runner": "npm", "mode": "dev", "argv": ["npm", "run", "dev"],
              "declared_in": "web/package.json#scripts.dev", "needs_build": True, "port": None}
    record = {"starts": [native], "builds": [{"root": "web", "runner": "npm", "argv": ["npm", "run", "build"],
                                            "declared_in": "web/package.json#scripts.build"}]}
    model = command(root="web", port=5173, surface="web")
    combined = box.merged(record, {"state": "ran", "output": answer(model, model)})
    options = dynamic.offered(None, combined)
    assert len(options) == 2 and app.chosen(combined) == {"web": native}
    [selected] = app.plan(combined, picked=[options[1]], verify=True)["apps"]
    assert selected["port"] == 5173 and selected["build"] == record["builds"][0]


def test_the_pipeline_keeps_the_box_s_record_fresh_and_asks_again_when_its_setting_changes(tmp_path):
    """The record in the pipeline, on a Git checkout: the evidence holds the text files Git tracks that the snapshot
    does not record. The checkout's Git configuration names its own programs (an fsmonitor hook, a hooks folder, a
    filter on every file), each of which, run, leaves a mark: listing what Git tracks and telling binary files apart
    run nothing of the project (AGENTS.md)."""
    import subprocess
    from daodan.core import pipeline, script_discovery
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
    pipeline.run(manifest, stop="find_entry_points", fast_scan=True)
    assert box.recorded(manifest)["state"] == "missing"  # the static graph first: the box is the dynamic step's
    pipeline.run(manifest, start="run_and_observe", stop="run_and_observe", fast_scan=True)
    assert box.recorded(manifest)["state"] == "stub" and box.state(manifest, environment={}) == "fresh"
    asked = box.given(manifest)
    files = {rel for found in asked["evidence"].values() for rel in found}
    # `.env`: a tracked file as any other (the owner's rule of 10 December 2026); Secretlint masks each text of a call
    assert {"package.json", "justfile", ".devcontainer/devcontainer.json", "docker/app.Dockerfile", ".env"} <= files
    assert not files & {"logo.bin", "node_modules/a/run", "src/main.js", "setup.py"} and asked["evidence_partial"] is None

    proposed = command(source="proposal", declared_in=None, has=None, rests_on=["src/main.js:1"], why="Node runs it.",
                       argv=["node", "src/main.js"], surface=None, port=None)
    written = command(argv=["just", "dev"], declared_in="justfile:2", has="node src/main.js", surface=None, port=None)
    fake_py = tmp_path / "fake_mukade_pipe.py"
    fake_py.write_text(
        "import json, sys\n"
        "prompt = sys.stdin.read()\n"
        f"text = json.dumps({{'files': ['package.json', 'justfile']}} if 'FILES:\\n' in prompt else {answer(proposed, written)!r})\n"
        "print(json.dumps({'schema': 'mukade.ask/1', 'ok': True, 'harness': 'remote', 'text': text, 'ephemeral': True}))\n",
        encoding="utf-8",
    )
    if os.name == "nt":
        mukade_pipe = tmp_path / "mukade_pipe.cmd"
        mukade_pipe.write_text(f'@"{sys.executable}" "{fake_py}" %*\r\n', encoding="utf-8")
    else:
        mukade_pipe = tmp_path / "mukade_pipe"
        mukade_pipe.write_text(f"#!{sys.executable}\n" + fake_py.read_text(encoding="utf-8"), encoding="utf-8")
        mukade_pipe.chmod(0o755)
    setting = {
        "DAODAN_MUKADE": str(mukade_pipe),
        "DAODAN_TASK_COMMANDS": json.dumps({"engine": "remote", "base_url": "http://127.0.0.1:8080/v1", "model": "m"}),
    }
    assert box.state(manifest, environment=setting) == "stale"
    record = box.ensure(manifest, environment=setting)
    assert record["state"] == "ran", record["gaps"]
    # the line of a file outside the snapshot is read where it stands and checked as any other
    assert [one["argv"] for one in record["output"]["commands"]] == [["node", "src/main.js"], ["just", "dev"]], record["gaps"]
    assert box.state(manifest, environment=setting) == "fresh" and box.ensure(manifest, environment=setting) == record
    (project / ".devcontainer/devcontainer.json").write_text('{"postCreateCommand": "npm ci && npm test"}\n', encoding="utf-8")
    assert box.state(manifest, environment=setting) == "stale"  # a file of the evidence outside the snapshot changed
    assert not marker.exists() and list(marks.iterdir()) == []
    offered = script_discovery.proposed(manifest, {})
    assert offered["starts"] == box.merged({}, record)["starts"] and len(offered["starts"]) == 2
    assert offered["starts"][0]["grade"] == "proposto"


def test_commands_units_and_header_disambiguate_ecosystems_and_reject_an_older_version_s_cache(tmp_path):
    """Same-root cross-ecosystem modules (`ecosystems` from `module_derive`) get distinct unit_keys in `_units`,
    `header()` matches them cleanly, and a record of an older `commands.VERSION` is dropped."""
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

    manifest = tmp_path / "manifest.sqlite"
    manifest.write_bytes(b"")
    old = {"schema": delegated_tasks.SCHEMA, "box": box.NAME, "version": box.VERSION - 1, "state": "ran",
           "output": {"commands": [], "gaps": []}, "gaps": [], "digest": "stale"}
    box.path(manifest).write_text(json.dumps(old), encoding="utf-8")
    assert box.recorded(manifest)["state"] == "missing"
    assert box.state(manifest, environment={}) == "missing"
