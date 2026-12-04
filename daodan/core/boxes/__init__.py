"""Daodan's black boxes: a task of the analysis with a fixed input and a fixed output, and any model behind it.

    boxes.run(box, given, engine, project) -> {"schema", "box", "version", "state", "engine", "output", "gaps", ...}

A box (`Box`) says what the pipeline asks a model for, never how it is answered: its `system` instruction (its
schema is added to it, `system`, for an engine that does not decode to it),
`prompt(given)` (the text the model reads, written from the box's input), the JSON Schema of the answer (`schema`)
and `check(given, output, project)`, which keeps of a well-formed answer what the project shows and gives a gap for
what it drops. The engine is any of `engines` (`engines.configured`): an OpenAI-compatible endpoint (a small model
under llama-server, vLLM or Ollama, a hosted API), a local harness by its words, Claude Code, Codex, a tool of an MCP
server. Whatever answers, the record is the same, and what the pipeline reads of it is `output` after the checks.

`state` is `stub` where no engine is set (`output` None, the gap `box_engine_unavailable`), `failed` where the setting,
the masking, the engine or the answer fails (`box_setting_invalid`, `box_prompt_withheld`, `box_engine_failed`,
`box_answer_malformed`), else `ran`. An item of a top-level list of the answer that breaks the schema is dropped with
the gap `box_item_malformed`, and the others are kept.

The engine of a box is its setting, a JSON object in `DAODAN_BOX_<NAME>`, else in `DAODAN_BOX` for every box:
`{"engine": "openai", "base_url", "model", "api_key_env"?}`, `{"engine": "command", "argv"}`,
`{"engine": "mcp", "server": {"command", "args"?, "env"?} | {"url"}, "tool"}`, `{"engine": "claude"}`,
`{"engine": "codex"}`. No key is in it: `api_key_env` names the variable that holds one. The input is masked by
Secretlint (`secret_mask.tool_result`) before any engine reads it or the prompt written from it; where masking cannot
run nothing is sent. A harness or an MCP server starts in an empty folder of its own: no engine is given the project.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import os
import sys
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SCHEMA = "daodan/box/v1"
STATES = ("ran", "stub", "failed")
ENV, ENV_EVERY = "DAODAN_BOX_", "DAODAN_BOX"  # a box's own setting (`DAODAN_BOX_COMMANDS`), else every box's
BOXES = {"commands": "daodan.core.boxes.commands"}  # each box's module: `BOX`, `given`, `project`, `ensure`
GAP_TEXT = 300  # the characters of a message a gap keeps
ANSWER = "Answer with one JSON object of this schema and nothing else:\n"


@dataclass(frozen=True)
class Box:
    name: str
    version: int  # a new version answers again what an older one answered
    system: str
    schema: dict
    prompt: Callable[[dict], str]
    check: Callable[[dict, dict, Any], tuple[dict, list[dict]]]


def gap(kind: str, detail: str, remedy: str | None = None) -> dict:
    return {"kind": kind, "detail": detail, **({"remedy": remedy} if remedy else {})}


def raw_setting(name: str, environment=os.environ) -> str | None:
    """The text of the setting of the box `name`, as the environment holds it: its own, else every box's."""
    return environment.get(f"{ENV}{name.upper()}") or environment.get(ENV_EVERY) or None


def setting(name: str, environment=os.environ) -> dict | None:
    """The setting of the box `name` (see the module's docstring), None where none is set; a ValueError says why one
    cannot be read."""
    raw = raw_setting(name, environment)
    if raw is None:
        return None
    chosen = json.loads(raw)
    if not isinstance(chosen, dict) or not isinstance(chosen.get("engine"), str):
        raise ValueError(f"the setting of the box {name} is a JSON object with its engine")
    return chosen


def engine_of(chosen: dict, environment=os.environ):
    """The engine of a box's setting, its key read from the variable `api_key_env` names."""
    from daodan.core import engines
    key = environment.get(chosen["api_key_env"]) if chosen.get("api_key_env") else None
    return engines.configured({**chosen, "api_key": key})


def answer_of(text: str):
    """The JSON object an engine answered: its whole text, else the first object in it (a harness may wrap it in
    words or in a fenced block), each read by the JSON parser."""
    text = text.strip()
    try:
        return json.loads(text)
    except ValueError:
        pass
    decoder, start = json.JSONDecoder(), text.find("{")
    while start != -1:
        try:
            return decoder.raw_decode(text, start)[0]
        except ValueError:
            start = text.find("{", start + 1)
    raise ValueError("the answer holds no JSON object")


def well_formed(answer, schema: dict) -> tuple[dict | None, list[dict]]:
    """`answer` with the items of its top-level lists that break `schema` dropped, each with its gap; None, with the
    gap, where the answer itself breaks it."""
    from jsonschema import Draft202012Validator
    dropped: dict[tuple[str, int], str] = {}
    for error in Draft202012Validator(schema).iter_errors(answer):
        place = list(error.absolute_path)
        if len(place) >= 2 and isinstance(place[0], str) and isinstance(place[1], int):
            dropped.setdefault((place[0], place[1]), f"{'/'.join(map(str, place[2:])) or 'the item'}: {error.message}")
        else:
            where = "/".join(map(str, place)) or "the answer"
            return None, [gap("box_answer_malformed", f"{where}: {error.message}"[:GAP_TEXT])]
    kept = dict(answer)
    for field in {field for field, _ in dropped}:
        kept[field] = [item for index, item in enumerate(answer[field]) if (field, index) not in dropped]
    return kept, [gap("box_item_malformed", f"{field}[{index}]: {why}"[:GAP_TEXT])
                  for (field, index), why in sorted(dropped.items())]


def _masked(given: dict) -> dict | None:
    """`given` with the secrets Secretlint finds masked, None where masking cannot run (nothing is sent then)."""
    from daodan.core import secret_mask
    checked = secret_mask.tool_result({"input": given})
    return checked.get("input") if isinstance(checked.get("input"), dict) else None


def system(box: Box, engine) -> str:
    """The instruction `engine` reads: the box's, then its schema, except for an engine that decodes to the schema
    (`DECODES`), which is given it apart: its tokens are not spent twice."""
    if getattr(engine, "DECODES", False):
        return box.system
    return f"{box.system}\n{ANSWER}{json.dumps(box.schema, separators=(',', ':'))}"


def _record(box: Box, engine, state: str, output: dict | None = None, gaps=()) -> dict:
    return {"schema": SCHEMA, "box": box.name, "version": box.version, "state": state,
            "engine": getattr(engine, "NAME", None), "output": output, "gaps": list(gaps)}


def run(box: Box, given: dict, engine=None, project=None, *, say=lambda kind, **data: None,
        cancelled=lambda: False) -> dict:
    """The record of `box` asked of `engine` on `given`, its answer checked against `project` (see the module)."""
    def record(state: str, output: dict | None = None, gaps=()) -> dict:
        return _record(box, engine, state, output, gaps)

    if engine is None:
        return record("stub", gaps=[gap("box_engine_unavailable", f"no engine answers the box {box.name}",
                                        f"set {ENV}{box.name.upper()} or {ENV_EVERY}: an engine's JSON setting")])
    masked = _masked(given)
    if masked is None:
        from daodan.core import secret_mask
        return record("failed", gaps=[gap("box_prompt_withheld", secret_mask.UNAVAILABLE)])
    task = {"system": system(box, engine), "prompt": box.prompt(masked), "schema": box.schema, "input": masked}
    outcome = engine.run(task, say, cancelled)
    if outcome["state"] != "done":
        cause = outcome["cause"] or f"the engine was {outcome['state']}"
        return record("failed", gaps=[gap("box_engine_failed", cause)])
    try:
        answer = answer_of(outcome["text"])
    except ValueError as error:
        return record("failed", gaps=[gap("box_answer_malformed", f"{error}: {outcome['text'][:200]}")])
    output, gaps = well_formed(answer, box.schema)
    if output is None:
        return record("failed", gaps=gaps)
    output, checked = box.check(given, output, project)
    return record("ran", output, [*gaps, *checked])


def digest(box: Box, sources: str, raw: str | None) -> str:
    """What a record answers: the box's version, the digest of its input's sources and the setting's text."""
    return hashlib.sha256(json.dumps([SCHEMA, box.name, box.version, sources, raw]).encode("utf-8")).hexdigest()


def recorded(path: Path, box: Box) -> dict:
    """The record of `box` kept at `path`, or a `missing` one."""
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raw = None
    if isinstance(raw, dict) and raw.get("schema") == SCHEMA and raw.get("box") == box.name \
            and raw.get("state") in STATES:
        return raw
    return {"schema": SCHEMA, "box": box.name, "state": "missing", "output": None, "gaps": []}


def state(box: Box, path: Path, sources: str, environment=os.environ) -> str:
    """`fresh` where the record at `path` answers these sources with this setting and did not fail (a failed one is
    asked again), `stale` where not, `missing`."""
    there = recorded(path, box)
    if there["state"] == "missing":
        return "missing"
    key = digest(box, sources, raw_setting(box.name, environment))
    return "fresh" if there["state"] != "failed" and there.get("digest") == key else "stale"


def ensure(box: Box, path: Path, sources: str, given: Callable[[], dict], project=None, *, environment=os.environ,
           engine=None, say=lambda kind, **data: None, cancelled=lambda: False) -> dict:
    """The record of `box` at `path`: the one there where it is fresh (`state`), else asked now of the setting's
    engine (or `engine`) on `given()` and written whole in its place. A stub is kept too: it is asked again once a
    setting is there. `sources` is the digest of what `given()` reads, so freshness costs no input."""
    from daodan.core import confinement
    key = digest(box, sources, raw_setting(box.name, environment))
    if engine is None and state(box, path, sources, environment) == "fresh":
        return recorded(path, box)
    try:
        chosen = setting(box.name, environment)
        engine = engine if engine is not None else engine_of(chosen, environment) if chosen else None
    except ValueError as error:
        said = f"{ENV}{box.name.upper()}: {error}"[:GAP_TEXT]
        made = _record(box, None, "failed", gaps=[gap("box_setting_invalid", said)])
    else:
        made = run(box, given(), engine, project, say=say, cancelled=cancelled)
    made = {**made, "digest": key}
    target = Path(path)
    confinement.reject_link_chain(target)
    descriptor, temporary = tempfile.mkstemp(prefix=f".{box.name}-", dir=target.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(json.dumps(made, indent=1, ensure_ascii=False, sort_keys=True).encode("utf-8"))
        os.replace(temporary, target)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise
    return made


def main(argv: list[str] | None = None, *, prog: str = "daodan box") -> int:
    """`daodan box <name> SOURCE`: the record of a box, its input (`--input`) or its prompt (`--prompt`). SOURCE is a
    snapshot's manifest (the input from the analysis's records, the record kept beside it) or an input's JSON file
    (`-` its standard input), checked against `--root` where given."""
    parser = argparse.ArgumentParser(prog=prog, description="Daodan's black boxes: a model behind a fixed contract.")
    parser.add_argument("box", choices=sorted(BOXES))
    parser.add_argument("source", help="manifest.sqlite of an analysis, or a JSON input file ('-' for stdin)")
    parser.add_argument("--root", help="the project's folder, to check an input file's answer against")
    parser.add_argument("--engine", help=f"the engine's JSON setting, in place of {ENV}<NAME> and {ENV_EVERY}")
    shown = parser.add_mutually_exclusive_group()
    shown.add_argument("--input", action="store_true", help="print the box's input, ask nothing")
    shown.add_argument("--prompt", action="store_true", help="print the text the model reads, ask nothing")
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    module = importlib.import_module(BOXES[args.box])
    environment = {**os.environ, **({f"{ENV}{args.box.upper()}": args.engine} if args.engine else {})}
    try:
        manifest = Path(args.source) if args.source != "-" and args.source.endswith(".sqlite") else None
        if manifest is not None and not (args.input or args.prompt):
            print(json.dumps(module.ensure(manifest, environment=environment), ensure_ascii=False, indent=1))
            return 0
        given = (module.given(manifest) if manifest is not None else
                 json.loads(sys.stdin.read() if args.source == "-" else Path(args.source).read_text(encoding="utf-8")))
        if args.input or args.prompt:
            print(json.dumps(given, ensure_ascii=False, indent=1) if args.input else module.BOX.prompt(given))
            return 0
        chosen = setting(args.box, environment)
        record = run(module.BOX, given, engine_of(chosen, environment) if chosen else None,
                     module.project(Path(args.root)) if args.root else None)
    except (OSError, ValueError) as error:
        print(f"{prog}: {error}", file=sys.stderr)
        return 2
    print(json.dumps(record, ensure_ascii=False, indent=1))
    return 0
