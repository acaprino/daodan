"""Time and check the corpus reader's replies before its Modal worker has to return."""
import json
import posixpath
from copy import copy
from dataclasses import replace
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from daodan.core import delegated_tasks
from daodan.core.delegated_tasks import commands, module_commands, runnable


def output_limit(outcome):
    """Mukade v0.1.22 distinguishes two failures in its CLI diagnostics. Never keep provider text."""
    cause = (outcome.get("cause") or "").lower()
    if outcome.get("state") != "failed" or "output limit" not in cause:
        return None
    if "output limit before writing an answer" in cause:
        return "before_answer"
    if "output limit before finishing the json" in cause:
        return "partial_json"
    return "unspecified"


def _contributions(items, inventory):
    """Compare actual invocations independently of changes in a start's surface, port or citation.
    The planner's item ID includes those options. Keep that stricter test for losses between arms.
    Return only classifications and one-based reference positions, never command text.
    """
    def invocation(entry):
        kind = entry.get("kind") or module_commands.TYPES[entry["type"]][1]
        return kind, posixpath.normpath(entry.get("root") or "."), tuple(entry["argv"])

    base = {item["id"] for item in inventory["base"]}
    planned = {invocation(item) for item in inventory["base"] if item.get("argv")}
    found = {invocation(item) for item in inventory["found"] if item.get("argv")}
    references = {}
    for number, item in enumerate(inventory["references"], 1):
        if item.get("argv"):
            references.setdefault(invocation(item), []).append(number)
    seen, rows = set(), []
    for item in items:
        # A convention or an image without argv can only be a base item. Keep distinct ones separate.
        key = invocation(item) if item["argv"] else item["id"]
        if key in seen:
            origin = "repeat"
        elif item["id"] in base or key in planned:
            origin = "base"
        elif key in found:
            origin = "found"
        else:
            origin = "new"
        seen.add(key)
        rows.append({"type": item["type"], "origin": origin, "references": references.get(key, [])})
    return rows


def compare_output(given, project, engine, commit, *, deadline, reverse=False, inventory=None):
    """Run one unit through the ordinary planner and checker twice. Only the temporary profile's cap changes."""
    import llm_gateway

    if engine.endpoint != llm_gateway.BENCH_PROFILE or len(given["modules"]) != 1:
        raise ValueError("the output comparison needs janura-bench and a single planning unit")
    [name] = given["modules"]
    config = llm_gateway.profile_config(engine.endpoint, Path(engine.environment["MUKADE_DATA_DIR"]) / "endpoints.json")
    results, commands_kept = [], {}
    with TemporaryDirectory() as folder:
        # Mukade takes max_output from its profile. Keep the staged original and the process environment intact.
        path = Path(folder) / "endpoints.json"
        larger = copy(engine)
        larger.environment = {**engine.environment, "MUKADE_DATA_DIR": folder}
        extended = {**config, "max_output": 2 * config["max_output"]}
        path.write_text(json.dumps({"endpoints": {engine.endpoint: extended}}), encoding="utf-8")
        llm_gateway.load_endpoints(path)
        arms = [(engine, config), (larger, extended)]
        if reverse:
            arms.reverse()
        for reader, profile in arms:
            record = read(given, project, reader, commit, deadline=deadline)
            unit = (record.get("output") or {}).get("modules", {}).get(name)
            kept = [item for item in (unit or {}).get("plan", [])
                    if item["type"] in ("command", "test", "start") and item["declared_in"]]
            commands_kept[profile["max_output"]] = {item["id"] for item in kept}
            row = {"max_output": profile["max_output"], "calls": record["gateway"]["calls"],
                   "answered": unit is not None, "declared": len(kept),
                   "gaps": sorted({gap["kind"] for gap in record["gaps"]})}
            if inventory is not None:
                row["commands"] = _contributions(kept, inventory)
            results.append(row)
            if record["gateway"].get("unreachable") or "inference_budget_exhausted" in row["gaps"]:
                return {"module": name, "commit": commit, "results": results, "lost": None}
    lost = commands_kept[config["max_output"]] - commands_kept[extended["max_output"]]
    return {"module": name, "commit": commit, "results": results, "lost": len(lost)}


def _compare(given, project, engine, commit, deadline, clock, number):
    """Replay the chosen request after masking. Return counters only, even when the call was never reached."""
    measurements = []
    index = 0

    class Compared(Exception):
        pass

    def run(task, say, cancelled):
        nonlocal index
        # A queued unit can start before pool.map propagates the previous unit's exception.
        if index >= number:
            raise Compared
        index += 1
        if index != number:
            return engine.run(task, say, cancelled)
        for effort in ("", "low"):
            if cancelled():
                break
            candidate = copy(engine)
            candidate.effort = effort
            started = clock()
            outcome = candidate.run(task, say, cancelled)
            used = None
            if outcome["state"] == "done":
                try:
                    used, _ = delegated_tasks.well_formed(delegated_tasks.answer_of(outcome["text"]), task["schema"])
                except (ValueError, RecursionError):
                    pass
            cause = (outcome.get("cause") or "").lower()
            label = ("usable" if used is not None else "output_limit" if output_limit(outcome)
                     else "http_error" if "http" in cause else "unusable")
            measurements.append({"effort": effort or "default", "outcome": label, "seconds": round(clock() - started, 2)})
        raise Compared

    reader = copy(engine)
    reader.run = run
    try:
        read(given, project, reader, commit, deadline=deadline, clock=clock)
    except Compared:
        pass
    return {"call": number, "results": measurements}


def read(given, project, engine, commit, *, deadline, clock=monotonic, compare_call=0, runnable_given=None):
    if compare_call:
        return _compare(given, project, engine, commit, deadline, clock, compare_call)
    calls = []
    retry_causes = []
    expired = False
    down = []  # the task stopped calling an unreachable provider: the calls it does not send are not counted
    per_module = isinstance(given.get("modules"), dict)
    base_task = module_commands.TASK if per_module else commands.TASK
    asker = (partial(module_commands.asked, for_unit=lambda name, ask: partial(ask, module=name))
             if per_module else commands.asked)

    # One worker. Measure the masked input at the engine boundary, counting the schema once even when Mukade
    # receives it separately. A withheld prompt never reaches run.
    reader = copy(engine)
    sent_chars = 0
    limit = None

    def measured(task, say, cancelled):
        nonlocal sent_chars, limit
        sent_chars = len(task["system"]) + len(task["prompt"])
        if getattr(engine, "DECODES", False):
            sent_chars += len(json.dumps(task["schema"], separators=(",", ":")))
        result = engine.run(task, say, cancelled)
        limit = output_limit(result)
        return result

    reader.run = measured

    def exhausted():
        nonlocal expired
        if clock() >= deadline:
            expired = True
        return expired

    def emit(event, number, **fields):
        record = {"profile": engine.endpoint, "project_commit": commit, "call": number, "event": event, **fields}
        print("KIRI_LLM_REQUEST " + json.dumps(record), flush=True)

    def on_event(kind, **fields):
        if kind == "retry":
            retry_causes.append(fields["cause"])
            emit("retry", len(calls) + 1, **fields)
        elif kind == "unreachable":
            down.append(fields["cause"])
            emit("unreachable", len(calls) + 1, **fields)

    def wrapped(delegate):
        def ask_timed(given_input, ask, proj):
            def timed(system, schema, text, *, module=None):
                nonlocal sent_chars, limit
                if exhausted() or down:
                    return None
                sent_chars = 0
                limit = None
                started, before = clock(), len(retry_causes)
                number = len(calls) + 1
                emit("start", number)
                answer = ask(system, schema, text)
                causes = retry_causes[before:]
                outcome = {"answered": answer is not None, "seconds": round(clock() - started, 2),
                           "attempts": 1 + len(causes), "retry_causes": causes,
                           "sent_chars": sent_chars}
                if limit:
                    outcome["output_limit"] = limit
                if per_module:
                    # The project-wide runnable selection precedes the pilot's single planning round.
                    outcome.update({"task": "runnable"} if module is None else {"module": module, "round": 1})
                calls.append(outcome)
                emit("end", number, **outcome)
                return answer

            return delegate(given_input, timed, proj)

        return ask_timed

    selection = None
    if per_module and isinstance(runnable_given, dict):
        selection = delegated_tasks.run(replace(runnable.TASK, asked=wrapped(runnable.asked)), runnable_given, reader,
                                        None, say=on_event, cancelled=exhausted)
        kept = set(runnable.units(runnable_given, selection)) | ({""} & set(given["modules"]))
        given = {**given, "modules": {k: v for k, v in given["modules"].items() if k in kept}}

    result = delegated_tasks.run(
        replace(base_task, asked=wrapped(
            lambda g, t, p: asker(g, t, p, workers=1, stopped=lambda: exhausted() or bool(down)))),
        given, reader, project, say=on_event, cancelled=exhausted)
    if selection is not None:
        result["runnable"] = {"state": selection["state"], "gaps": selection["gaps"]}
    if per_module:
        cards = {name: unit["skills"] for name, unit in given["modules"].items() if unit.get("skills")}
        if cards:
            result["skills"] = cards
    if expired:
        # This reader's only cancellation source is its own deadline.
        result["gaps"] = [gap for gap in result["gaps"] if not (
            gap["kind"] == "box_engine_failed" and gap.get("detail") in ("the engine was cancelled", "the run was cancelled"))]
        result["gaps"].append(delegated_tasks.gap("inference_budget_exhausted", "the command reader reached its time budget"))
        if not any(call["answered"] for call in calls):
            result.update(state="failed", output=None)
    result["gateway"] = {"profile": engine.endpoint, "timeout_seconds": engine.seconds, "calls": calls,
                         **({"unreachable": down[0]} if down else {})}
    return result
