"""Time and check the corpus reader's replies before its Modal worker has to return."""
import json
from dataclasses import replace
from time import monotonic

from daodan.core import delegated_tasks
from daodan.core.delegated_tasks import commands


def read(given, project, engine, commit, *, deadline, clock=monotonic):
    calls = []
    retry_causes = []
    expired = False
    down = []  # the task stopped calling an unreachable provider: the calls it does not send are not counted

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

    def read_units(given, ask, project):
        def timed(system, schema, text):
            if exhausted() or down:
                return None
            started, before = clock(), len(retry_causes)
            number = len(calls) + 1
            emit("start", number)
            answer = ask(system, schema, text)
            causes = retry_causes[before:]
            outcome = {"answered": answer is not None, "seconds": round(clock() - started, 2),
                       "attempts": 1 + len(causes), "retry_causes": causes}
            calls.append(outcome)
            emit("end", number, **outcome)
            return answer

        return commands.asked(given, timed, project, workers=1, stopped=lambda: exhausted() or bool(down))

    result = delegated_tasks.run(replace(commands.TASK, asked=read_units), given, engine, project,
                       say=on_event, cancelled=exhausted)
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
