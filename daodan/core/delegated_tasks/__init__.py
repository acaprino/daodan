"""Tasks Daodan delegates to a tool chosen by the user.

Each task defines its input, output schema and checks against the project. Daodan builds the input,
validates the result and stores it beside the snapshot. The current model adapters use Mukade for
remote APIs and local harnesses. They mask project text and work in an empty directory.

A task-specific DAODAN_TASK_<NAME> setting overrides the shared DAODAN_TASK setting. Records retain
their versioned JSON format so existing snapshots and saved command choices can be reused.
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
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA = "daodan/box/v1"
STATES = ("ran", "stub", "failed")
ENV, ENV_EVERY = "DAODAN_TASK_", "DAODAN_TASK"
# each task's module: `TASK`, `given`, `project`, `ensure`
TASKS = {name: f"daodan.core.delegated_tasks.{name}"
         for name in ("commands", "runnable", "compose_services", "hosts", "addresses", "stack_review")}
GAP_TEXT = 300  # the characters of a message a gap keeps
CUT = "Mukade says the model's answer was cut before its end: nothing of it is used"
STOPPED = "the run was cancelled"
CALLS = "model-calls.jsonl"  # beside a snapshot: a line for each process a model call started (`_log`)
ANSWER = "Answer with one JSON object of this schema and nothing else:\n"


@dataclass(frozen=True)
class Task:
    name: str
    version: int  # a new version answers again what an older one answered
    schema: dict
    asked: Callable[[dict, Callable[[str, dict, str], dict | None], Any], dict | None]
    check: Callable[[dict, dict, Any], tuple[dict, list[dict]]]
    private: bool = False  # verified snapshots only, with no free-form provider diagnostics
    input_schema: dict | None = None
    auxiliary: dict | None = None
    settled: tuple[str, ...] = ()  # gap kinds of a private record that no new run removes (a budget's), so not stale

    # A partial batch can hide a second, malformed answer to the same question.
    atomic_reply: bool = False

    def accepts(self, given: dict) -> bool:
        from jsonschema import Draft202012Validator
        return isinstance(given, dict) and (self.input_schema is None or
                                           Draft202012Validator(self.input_schema).is_valid(given))

    def contract(self) -> dict:
        """Local evidence in, provider's answer per call out. The checked record can enrich or drop items."""
        return deepcopy({"version": self.version, "private": self.private, "input": self.input_schema,
                         "output": self.schema, "auxiliary": self.auxiliary or {}})


def contracts() -> dict:
    from daodan.core.delegated_tasks import module_commands
    result = {name: importlib.import_module(module).TASK.contract() for name, module in TASKS.items()}
    # Module-level inference shares the commands policy but consumes different evidence.
    result[module_commands.TASK.name]["variants"] = {"module_commands": module_commands.TASK.contract()}
    return result


def gap(kind: str, detail: str, remedy: str | None = None) -> dict:
    return {"kind": kind, "detail": detail, **({"remedy": remedy} if remedy else {})}


def named(head: str, names: list[str]) -> list[str]:
    """`head` and `names` in as many details of a gap's `GAP_TEXT` characters as they take, each name whole in one."""
    details, said = [], []
    for item in names:
        if said and len(head) + len(", ".join([*said, item])) > GAP_TEXT:
            details.append(head + ", ".join(said))
            said = []
        said.append(item)
    return [detail[:GAP_TEXT] for detail in [*details, *([head + ", ".join(said)] if said else [])]]


def raw_setting(name: str, environment=os.environ) -> str | None:
    """The text of the setting of the task `name`, as the environment holds it: its own, else every task's,
    else `DAODAN_PROFILE`, else `DAODAN_ENGINE` (`engines.task_setting`, with keys never copied into JSON)."""
    explicit = environment.get(f"{ENV}{name.upper()}") or environment.get(ENV_EVERY) or None
    if explicit is not None:
        return explicit
    from daodan.core import engines
    if (environment.get(engines.PROFILE_ENV) or "").strip():
        payload = engines.profile_task_setting(environment)
        return json.dumps(payload, sort_keys=True, separators=(",", ":")) if payload else None
    if not (environment.get("DAODAN_ENGINE") or "").strip():
        return None
    chosen = engines.setting(environment)
    key_env = None
    if not chosen.get("endpoint"):
        if environment.get("DAODAN_API_KEY"):
            key_env = "DAODAN_API_KEY"
        elif engines.general_key(environment, chosen.get("base_url")):
            key_env = "OPENAI_API_KEY"
    payload = engines.task_setting(chosen, api_key_env=key_env)
    return json.dumps(payload, sort_keys=True, separators=(",", ":")) if payload else None


def setting(name: str, environment=os.environ) -> dict | None:
    """The setting of the task `name` (see the module's docstring), None where none is set; a ValueError says why one
    cannot be read."""
    raw = raw_setting(name, environment)
    if raw is None:
        return None
    chosen = json.loads(raw)
    if not isinstance(chosen, dict) or not isinstance(chosen.get("engine"), str):
        raise ValueError(f"the setting of the task {name} is a JSON object with its engine")
    return chosen


def engine_of(chosen: dict, environment=os.environ):
    """The engine of a task's setting, its key read from `api_key_env` or from the saved profile's secret deposit."""
    from daodan.core import engines
    env_name = chosen.get("api_key_env")
    if env_name is not None:
        if not isinstance(env_name, str) or "\x00" in env_name:
            raise ValueError("api_key_env must be a string")
        key = environment.get(env_name) if env_name else None
    else:
        key = None
    if not key and chosen.get("engine") == "remote" and not chosen.get("endpoint") and chosen.get("profile_id"):
        key, _ = engines.deposit_key(str(chosen["profile_id"]))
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
    """`text` with the secrets the secret check finds masked, None where masking cannot run (nothing is sent then)."""
    from daodan.core import secret_mask
    checked = secret_mask.tool_result({"input": {"text": text}}).get("input")
    return checked.get("text") if isinstance(checked, dict) and isinstance(checked.get("text"), str) else None


def instruction(system: str, schema: dict, engine) -> str:
    """The instruction `engine` reads: `system`, then the schema of the answer, except for an engine that decodes to
    the schema (`DECODES`), which is given it apart: its tokens are not spent twice."""
    if getattr(engine, "DECODES", False):
        return system
    return f"{system}\n{ANSWER}{json.dumps(schema, separators=(',', ':'))}"


def _record(task: Task, engine, state: str, output: dict | None = None, gaps=()) -> dict:
    """The record of a run of `task`. `model` is the model the engine's setting names, where it names one: with an
    endpoint profile and no model of its own, the profile chooses and the record says none, never the profile's name."""
    model = getattr(engine, "model", None)
    if task.private:
        # Schema errors, engine failures and settings can quote whole URLs. Keep only the reason code.
        from daodan.core.stack_recognition import _identifier
        if not _identifier(model):
            model = None
        gaps = [gap(g["kind"], f"{task.name} unavailable or incomplete") if g["kind"] in (
            "box_answer_malformed", "box_item_malformed", "box_engine_failed", "box_setting_invalid"
        ) else g for g in gaps]
    return {"schema": SCHEMA, "box": task.name, "version": task.version, "state": state,
            "engine": getattr(engine, "NAME", None), **({"model": model} if isinstance(model, str) and model else {}),
            "output": output, "gaps": list(gaps)}


def _log(path: Path | None, name: str, ended: str, attempts: list[dict]) -> None:
    """A line of `CALLS` for each process a turn started: numbers and codes, no text of the project or of the model."""
    if path is None or not attempts:
        return
    at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    rows = [{"at": at, "task": name, "attempt": number, "ended": ended, **one} for number, one in enumerate(attempts, 1)]
    try:
        with path.open("a", encoding="utf-8", newline="\n") as stream:  # one write: calls may end side by side
            stream.write("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))
    except OSError:
        pass  # a measure that cannot be kept never costs the answer


def turn(engine, name: str, system: str, schema: dict, prompt, *, mask, log: Path | None = None,
         say=lambda kind, **data: None, cancelled=lambda: False) -> dict:
    """One structured call to a model, the same for every caller: `prompt` through `mask`, sent with no tools from an
    empty folder, its reply refused or read. `{ended, answer, text, cause}`: `answer` holds the JSON object only where
    `ended` is `done`; else `ended` is `withheld`, `cancelled`, `timeout`, `unreachable` (failed twice, as a provider
    that is down does), `failed`, `truncated` or `malformed`, and `cause` says it. The schema of the answer is the
    caller's to check. Only the engine asks again, and only after a transient failure. `log` is `CALLS` of a snapshot."""
    def ended(how: str, cause: str | None = None, **more) -> dict:
        return {"ended": how, "answer": None, "text": "", "cause": cause, **more}

    if cancelled():
        return ended("cancelled", STOPPED)
    try:
        masked = mask(prompt)
    except ValueError as error:
        return ended("withheld", str(error))
    if masked is None:
        from daodan.core import secret_mask
        return ended("withheld", secret_mask.UNAVAILABLE)
    with tempfile.TemporaryDirectory(prefix="daodan-task-") as folder:
        outcome = engine.run({"system": instruction(system, schema, engine), "prompt": masked, "schema": schema,
                              "schema_name": name, "cwd": folder, "retry_on_transient": True}, say, cancelled)
    text = outcome.get("text") or ""
    if outcome["state"] == "cancelled":  # a whole answer that came first is kept: a stopped run asks no other
        result = ended("cancelled", STOPPED)
    elif outcome["state"] != "done":
        how = "unreachable" if outcome.get("unreachable") else "timeout" if outcome.get("timeout") else "failed"
        result = ended(how, outcome.get("cause") or f"the engine was {outcome['state']}")
    elif outcome.get("truncated"):  # before `answer_of`: the first object of a cut answer can be whole
        result = ended("truncated", CUT)
    else:
        try:
            answer = answer_of(text)
        except (ValueError, RecursionError):
            answer = None
        result = ({"ended": "done", "answer": answer, "text": text, "cause": None} if isinstance(answer, dict) else
                  ended("malformed", "the answer holds no JSON object", text=text))
    _log(log, name, result["ended"], outcome.get("attempts") or [])
    return result


def run(task: Task, given: dict, engine=None, project=None, *, say=lambda kind, **data: None,
        cancelled=lambda: False, log: Path | None = None) -> dict:
    """The record of `task` asked of `engine` on `given`, its answer checked against `project` (see the module)."""
    if engine is None:
        return _record(task, engine, "stub", gaps=[gap(
            "box_engine_unavailable", f"no engine answers the task {task.name}",
            f"set {ENV}{task.name.upper()} or {ENV_EVERY}: an engine's JSON setting")])
    if not task.accepts(given):
        return _record(task, engine, "failed", gaps=[gap("box_input_malformed", f"invalid input for {task.name}")])
    failed: list[dict] = []  # a call's gaps: calls may run side by side, and a list takes each whole
    down: list[bool] = []  # the provider failed a call twice (`unreachable`): no further call is sent

    def ask(system: str, schema: dict, text: str) -> dict | None:
        if down:
            return None
        try:
            made = turn(engine, task.name, system, schema, text, mask=_masked, log=log,
                        say=(lambda *_args, **_kwargs: None) if task.private else say, cancelled=cancelled)
        except Exception:
            if not task.private:
                raise
            # A provider exception may quote its request, even for an otherwise valid schema.
            failed.append(gap("box_engine_failed", "provider failure"))
            down.append(True)
            return None
        ended, cause = made["ended"], made["cause"]
        if ended == "done":
            output, dropped = well_formed(made["answer"], schema)
            failed.extend(dropped)
            return None if dropped and task.atomic_reply else output
        if ended == "unreachable":
            down.append(True)
            if not task.private:
                say("unreachable", cause=cause)
            failed.append(gap("box_engine_failed", f"{cause}, twice: no further call of the task was sent"[:GAP_TEXT],
                              "retry later: the next run asks the task again"))
        elif ended == "malformed":
            failed.append(gap("box_answer_malformed", f"{cause}: {made['text'][:200]}"))
        else:
            failed.append(gap("box_prompt_withheld" if ended == "withheld" else "box_engine_failed", cause))
        return None

    answer = task.asked(given, ask, project)
    gaps = list({json.dumps(one, sort_keys=True): one for one in failed}.values())  # one cause said once
    if answer is None:
        return _record(task, engine, "failed", gaps=gaps)
    output, checked = task.check(given, answer, project)
    return _record(task, engine, "ran", output, [*gaps, *checked])


def first(task: Task, given: dict, project=None) -> list[str]:
    """The texts `task` sends before any answer, nothing asked: what its first calls cost."""
    if not task.accepts(given):
        raise ValueError(f"invalid input for {task.name}")
    sent: list[str] = []
    task.asked(given, lambda system, schema, text: sent.append(text), project)
    return sent


def digest(task: Task, sources: str, raw: str | None) -> str:
    """What a record answers: the task's version, the digest of its input's sources and the setting's text."""
    return hashlib.sha256(json.dumps([SCHEMA, task.name, task.version, sources, raw]).encode("utf-8")).hexdigest()


def recorded(path: Path, task: Task) -> dict:
    """The record of `task` kept at `path`, or a `missing` one."""
    try:
        if task.private:
            from daodan.core.stack_recognition import verified_record
            raw = verified_record(path, SCHEMA)
        else:
            raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raw = None
    if isinstance(raw, dict) and raw.get("schema") == SCHEMA and raw.get("box") == task.name \
            and raw.get("version") == task.version and raw.get("state") in STATES:
        return raw
    return {"schema": SCHEMA, "box": task.name, "state": "missing", "output": None, "gaps": []}


def state(task: Task, path: Path, sources: str, environment=os.environ) -> str:
    """`fresh` where the record at `path` answers these sources with this setting and did not fail (a failed one, or
    one with a call that failed or a unit no call answered, is asked again), `stale` where not, `missing`."""
    there = recorded(path, task)
    if there["state"] == "missing":
        return "missing"
    if there["state"] == "ran" and any(task.private and g.get("kind") not in task.settled
                                       or g.get("kind") in ("box_engine_failed", "box_modules_unanswered")
                                       for g in there["gaps"]):
        return "stale"
    key = digest(task, sources, raw_setting(task.name, environment))
    return "fresh" if there["state"] != "failed" and there.get("digest") == key else "stale"


def ensure(task: Task, path: Path, sources: str, given: Callable[[], dict], project=None, *, environment=os.environ,
           engine=None, say=lambda kind, **data: None, cancelled=lambda: False) -> dict:
    """The record of `task` at `path`: the one there where it is fresh (`state`), else asked now of the setting's
    engine (or `engine`) on `given()` and written whole in its place. A stub is kept too: it is asked again once a
    setting is there. `sources` is the digest of what `given()` reads, so freshness costs no input."""
    from daodan.core import confinement
    key = digest(task, sources, raw_setting(task.name, environment))
    if engine is None and state(task, path, sources, environment) == "fresh":
        return recorded(path, task)
    try:
        chosen = setting(task.name, environment)
        engine = engine if engine is not None else engine_of(chosen, environment) if chosen else None
    except ValueError as error:
        said = f"{ENV}{task.name.upper()}: {error}"[:GAP_TEXT]
        made = _record(task, None, "failed", gaps=[gap("box_setting_invalid", said)])
    else:
        made = run(task, given(), engine, project, say=say, cancelled=cancelled, log=Path(path).with_name(CALLS))
    made = {**made, "digest": key}
    target = Path(path)
    if task.private:
        from daodan.core.stack_recognition import publish_record
        publish_record(target, made)
        return made
    confinement.reject_link_chain(target)
    descriptor, temporary = tempfile.mkstemp(prefix=f".{task.name}-", dir=target.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(json.dumps(made, indent=1, ensure_ascii=False, sort_keys=True).encode("utf-8"))
        os.replace(temporary, target)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise
    return made


def main(argv: list[str] | None = None, *, prog: str = "daodan delegate") -> int:
    """`daodan delegate <name> SOURCE`: the record of a task, its input (`--input`) or the texts of its first calls
    (`--prompt`). SOURCE is a snapshot's manifest (the input from the analysis's records, the record kept beside it)
    or an input's JSON file (`-` its standard input), read and checked against the project in `--root`."""
    parser = argparse.ArgumentParser(prog=prog, description="Run a delegated analysis task with the configured tool.")
    parser.add_argument("task", choices=sorted(TASKS))
    parser.add_argument("source", help="manifest.sqlite of an analysis, or a JSON input file ('-' for stdin)")
    parser.add_argument("--root", help="the project's folder: an input file's task reads and checks its files there")
    parser.add_argument("--engine", help=f"the engine's JSON setting, in place of {ENV}<NAME> and {ENV_EVERY}")
    parser.add_argument("--profile", help="named AI profile from settings.sqlite or MUKADE_DATA_DIR/endpoints.json")
    shown = parser.add_mutually_exclusive_group()
    shown.add_argument("--input", action="store_true", help="print the task's input, ask nothing")
    shown.add_argument("--prompt", action="store_true", help="print the texts of the task's first calls, ask nothing")
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    module = importlib.import_module(TASKS[args.task])
    environment = {
        **os.environ,
        **({"DAODAN_PROFILE": args.profile} if args.profile else {}),
        **({f"{ENV}{args.task.upper()}": args.engine} if args.engine else {}),
    }
    try:
        manifest = Path(args.source) if args.source != "-" and args.source.endswith(".sqlite") else None
        if module.TASK.private and (manifest is None or args.root):
            raise ValueError(f"{args.task} requires the verified snapshot of an analysis")
        if manifest is not None and not (args.input or args.prompt):
            if args.task == "commands":
                from daodan.core.delegated_tasks import module_commands
                if module_commands.enabled(environment):
                    module = module_commands
            print(json.dumps(module.ensure(manifest, environment=environment), ensure_ascii=False, indent=1))
            return 0
        given = (module.given(manifest) if manifest is not None else
                 json.loads(sys.stdin.read() if args.source == "-" else Path(args.source).read_text(encoding="utf-8")))
        there = module.project(Path(args.root)) if args.root else None
        if args.input or args.prompt:
            print(json.dumps(given, ensure_ascii=False, indent=1) if args.input else
                  "\n\n".join(first(module.TASK, given, there)))
            return 0
        chosen = setting(args.task, environment)
        record = run(module.TASK, given, engine_of(chosen, environment) if chosen else None, there)
    except (OSError, ValueError) as error:
        print(f"{prog}: {error}", file=sys.stderr)
        return 2
    print(json.dumps(record, ensure_ascii=False, indent=1))
    return 0
