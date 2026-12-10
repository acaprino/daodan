"""Daodan's black boxes: a task of the analysis with a fixed input and a fixed output, and any model behind it.

    boxes.run(box, given, engine, project) -> {"schema", "box", "version", "state", "engine", "output", "gaps", ...}

A box (`Box`) says what the pipeline asks a model for, never how it is answered: `asked(given, ask, project)` gives
the answer from the box's input in as many calls as it needs, each `ask(system, schema, text)` one call of the engine
(its instruction, the JSON Schema of that call's answer, the text the model reads) that returns the answer or None;
`schema` is the answer's own; `check(given, output, project)` keeps of it what the project shows and gives a gap for
what it drops. A box that asks in several calls gives the model only what each call needs: the context is Daodan's to
build, the answer the model's. The engine is any of `engines` (`engines.configured`): a `remote` HTTP API
(OpenAI Chat/Responses, Anthropic, or a local server such as Ollama, vLLM or `llama-server`) or a local harness
(`claude_code`, `codex`, `opencode`, `pi`, …), all invoked through Mukade CLI. Whatever answers, the record is the
same, and what the pipeline reads of it is `output` after the checks.

`state` is `stub` where no engine is set (`output` None, the gap `box_engine_unavailable`), `failed` where the setting
fails (`box_setting_invalid`) or no call is answered, else `ran`. A call that fails leaves its gap and the others go
on: `box_prompt_withheld` (masking cannot run: nothing is sent), `box_engine_failed`, `box_answer_malformed`. An item
of a top-level list of an answer that breaks the schema is dropped with the gap `box_item_malformed`, and the others
are kept. An engine that does not decode to a schema (`DECODES`) reads it after the instruction (`instruction`).

The engine of a box is its setting, a JSON object in `DAODAN_BOX_<NAME>`, else in `DAODAN_BOX` for every box:
`{"engine": "remote", "base_url", "model", "protocol"?, "api_key_env"?}` (OpenAI Chat/Responses, Anthropic,
Ollama, vLLM, or `llama-server` via Mukade CLI) or a local harness (`{"engine": "claude_code"}`, `{"engine": "codex"}`,
`{"engine": "opencode"}`, `{"engine": "pi"}`, … via Mukade CLI). No key is in it: `api_key_env` names the variable
that holds one. The text of every call is masked by Secretlint (`secret_mask.tool_result`) before any engine reads it;
where masking cannot run nothing is sent. Every engine starts in an empty folder of its own: no engine is given the project.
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
# each box's module: `BOX`, `given`, `project`, `ensure`
BOXES = {"commands": "daodan.core.boxes.commands", "runnable": "daodan.core.boxes.runnable"}
GAP_TEXT = 300  # the characters of a message a gap keeps
ANSWER = "Answer with one JSON object of this schema and nothing else:\n"


@dataclass(frozen=True)
class Box:
    name: str
    version: int  # a new version answers again what an older one answered
    schema: dict
    asked: Callable[[dict, Callable[[str, dict, str], dict | None], Any], dict | None]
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
    env_name = chosen.get("api_key_env")
    if env_name is not None:
        if not isinstance(env_name, str) or "\x00" in env_name:
            raise ValueError("api_key_env must be a string")
        key = environment.get(env_name) if env_name else None
    else:
        key = None
    return engines.configured({**chosen, "api_key": key}, environment=environment)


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


def _masked(text: str) -> str | None:
    """`text` with the secrets Secretlint finds masked, None where masking cannot run (nothing is sent then)."""
    from daodan.core import secret_mask
    checked = secret_mask.tool_result({"input": {"text": text}}).get("input")
    return checked.get("text") if isinstance(checked, dict) and isinstance(checked.get("text"), str) else None


def instruction(system: str, schema: dict, engine) -> str:
    """The instruction `engine` reads: `system`, then the schema of the answer, except for an engine that decodes to
    the schema (`DECODES`), which is given it apart: its tokens are not spent twice."""
    if getattr(engine, "DECODES", False):
        return system
    return f"{system}\n{ANSWER}{json.dumps(schema, separators=(',', ':'))}"


def _record(box: Box, engine, state: str, output: dict | None = None, gaps=()) -> dict:
    return {"schema": SCHEMA, "box": box.name, "version": box.version, "state": state,
            "engine": getattr(engine, "NAME", None), "output": output, "gaps": list(gaps)}


def run(box: Box, given: dict, engine=None, project=None, *, say=lambda kind, **data: None,
        cancelled=lambda: False) -> dict:
    """The record of `box` asked of `engine` on `given`, its answer checked against `project` (see the module)."""
    if engine is None:
        return _record(box, engine, "stub", gaps=[gap(
            "box_engine_unavailable", f"no engine answers the box {box.name}",
            f"set {ENV}{box.name.upper()} or {ENV_EVERY}: an engine's JSON setting")])
    failed: list[dict] = []  # a call's gaps: calls may run side by side, and a list takes each whole

    def ask(system: str, schema: dict, text: str) -> dict | None:
        from daodan.core import secret_mask
        masked = None if cancelled() else _masked(text)
        if masked is None:
            failed.append(gap("box_engine_failed", "the run was cancelled") if cancelled() else
                          gap("box_prompt_withheld", secret_mask.UNAVAILABLE))
            return None
        with tempfile.TemporaryDirectory(prefix="daodan-box-") as folder:
            outcome = engine.run(
                {"system": instruction(system, schema, engine), "prompt": masked, "schema": schema, "cwd": folder,
                 **({"retry_on_transient": True} if box.name == "commands" else {})},
                say, cancelled,
            )
        if outcome["state"] != "done":
            failed.append(gap("box_engine_failed", outcome["cause"] or f"the engine was {outcome['state']}"))
            return None
        try:
            answer = answer_of(outcome["text"])
        except ValueError as error:
            failed.append(gap("box_answer_malformed", f"{error}: {outcome['text'][:200]}"))
            return None
        output, dropped = well_formed(answer, schema)
        failed.extend(dropped)
        return output

    answer = box.asked(given, ask, project)
    gaps = list({json.dumps(one, sort_keys=True): one for one in failed}.values())  # one cause said once
    if answer is None:
        return _record(box, engine, "failed", gaps=gaps)
    output, checked = box.check(given, answer, project)
    return _record(box, engine, "ran", output, [*gaps, *checked])


def first(box: Box, given: dict, project=None) -> list[str]:
    """The texts `box` sends before any answer, nothing asked: what its first calls cost."""
    sent: list[str] = []
    box.asked(given, lambda system, schema, text: sent.append(text), project)
    return sent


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
            and raw.get("version") == box.version and raw.get("state") in STATES:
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
    """`daodan box <name> SOURCE`: the record of a box, its input (`--input`) or the texts of its first calls
    (`--prompt`). SOURCE is a snapshot's manifest (the input from the analysis's records, the record kept beside it)
    or an input's JSON file (`-` its standard input), read and checked against the project in `--root`."""
    parser = argparse.ArgumentParser(prog=prog, description="Daodan's black boxes: a model behind a fixed contract.")
    parser.add_argument("box", choices=sorted(BOXES))
    parser.add_argument("source", help="manifest.sqlite of an analysis, or a JSON input file ('-' for stdin)")
    parser.add_argument("--root", help="the project's folder: an input file's box reads and checks its files there")
    parser.add_argument("--engine", help=f"the engine's JSON setting, in place of {ENV}<NAME> and {ENV_EVERY}")
    shown = parser.add_mutually_exclusive_group()
    shown.add_argument("--input", action="store_true", help="print the box's input, ask nothing")
    shown.add_argument("--prompt", action="store_true", help="print the texts of the box's first calls, ask nothing")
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
        there = module.project(Path(args.root)) if args.root else None
        if args.input or args.prompt:
            print(json.dumps(given, ensure_ascii=False, indent=1) if args.input else
                  "\n\n".join(first(module.BOX, given, there)))
            return 0
        chosen = setting(args.box, environment)
        record = run(module.BOX, given, engine_of(chosen, environment) if chosen else None, there)
    except (OSError, ValueError) as error:
        print(f"{prog}: {error}", file=sys.stderr)
        return 2
    print(json.dumps(record, ensure_ascii=False, indent=1))
    return 0
