"""What Daodan said of each start before it ran, beside how it ended: the attempts `daodan/core/dynamic/recipe.py`
records, read as a matrix, by reason and by cause.

    python -B benchmarks/start-recipe/summary.py shop=<dynamic-runs/app/attempts.jsonl> <corpus shard>.json

Each argument is `<project>=<record>`, or a shard of `benchmarks/module-runtime` with the attempts of its projects.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from daodan.core.dynamic import recipe  # noqa: E402
from daodan.core.dynamic.module_runtime import STARTED  # noqa: E402

STATES = (recipe.READY, recipe.TO_VERIFY, recipe.INCOMPLETE)
OUTCOMES = ("started", "failed", "inconclusive")
# The gap that says a doubt was right. The other doubts leave none of their own: the run cannot tell (`unknown`).
CONFIRMED = {"image_port": "image_port_missing", "process_port": "port_not_declared",
             "served_address": "port_not_declared", "image_outside_project": "image_build_failed"}
ANSWERS = ("started", "stopped by it", "another cause", "external cause", "unknown", "inconclusive")


def attempts(rows: list[dict]) -> list[dict]:
    """One dictionary per prediction, with its `ended` row, None for an interrupted run."""
    ends = {row["attempt"]: row for row in rows if row["event"] == "ended"}
    return [{**row, "ended": ends.get(row["attempt"])} for row in rows if row["event"] == "predicted"]


def outcome(attempt: dict) -> str:
    """A failed verification does not undo a start, and a start whose stopping point nobody knows is inconclusive."""
    ended = attempt["ended"] or {}
    return "started" if ended.get("state") in STARTED else "failed" if ended.get("stopped_at") else "inconclusive"


def answer(attempt: dict, kind: str) -> str:
    """What became of the attempt as to one of its reasons."""
    found, ended = outcome(attempt), attempt["ended"]
    if found != "failed":
        return found
    if CONFIRMED.get(kind, kind) in ended["causes"]:
        return "stopped by it"
    if ended["environment"]:
        return "external cause"
    return "unknown" if kind not in CONFIRMED and ended["stopped_at"] in ("launch", "readiness") else "another cause"


def summary(projects: dict[str, list[dict]]) -> dict:
    """The figures of the record of each project: `{attempts, reused, interrupted, refused, matrix, reasons, causes}`,
    a figure being `[attempts, distinct projects]`. A kept result is counted apart and enters no other figure."""
    held = [(name, one) for name, rows in projects.items() for one in attempts(rows)]
    fresh = [(name, one) for name, one in held if not (one["ended"] or {}).get("reused")]

    def figure(found) -> list[int]:
        names = [name for name, _ in found]
        return [len(names), len(set(names))]

    matrix, reasons, causes = defaultdict(list), defaultdict(list), defaultdict(list)
    for name, one in fresh:
        matrix[one["state"], outcome(one)].append((name, one))
        for kind in {reason["kind"] for reason in one["reasons"]}:
            reasons[kind, answer(one, kind)].append((name, one))
        if outcome(one) == "failed":
            ended = one["ended"]
            causes[one["state"], ended["stopped_at"], ", ".join(ended["causes"]),
                   ", ".join(ended["environment"])].append((name, one))
    return {
        "attempts": figure(fresh), "reused": figure((name, one) for name, one in held if (one["ended"] or {}).get("reused")),
        "interrupted": figure((name, one) for name, one in fresh if one["ended"] is None),
        "refused": figure((name, one) for name, one in fresh if (one["ended"] or {}).get("stopped_at") == "plan"),
        "matrix": {state: {found: figure(matrix[state, found]) for found in OUTCOMES} for state in STATES},
        "reasons": {kind: {found: figure(reasons[kind, found]) for found in ANSWERS}
                    for kind in sorted({kind for kind, _ in reasons})},
        "causes": [[*key, *figure(found)] for key, found in sorted(causes.items(), key=lambda row: (-len(row[1]), row[0]))],
    }


def text(found: dict) -> str:
    def cell(figure: list[int]) -> str:
        return f"{figure[0]} ({figure[1]})" if figure[0] else "0"

    def table(head: list[str], rows: list[list]) -> list[str]:
        return ["", *("| " + " | ".join(map(str, row)) + " |" for row in (head, ["---"] * len(head), *rows))]

    total = found["attempts"][0]
    doubtful = sum(figure[0] for figure in found["matrix"][recipe.TO_VERIFY].values())
    return "\n".join([
        "Attempts, and distinct projects in brackets.", "",
        f"- attempts: {cell(found['attempts'])}",
        f"- to verify: {doubtful} of {total}" + (f", {doubtful / total:.0%}" if total else ""),
        f"- refused by the plan: {cell(found['refused'])}",
        f"- interrupted: {cell(found['interrupted'])}",
        f"- kept results, in no table below: {cell(found['reused'])}",
        *table(["prediction", *OUTCOMES],
               [[state, *(cell(found["matrix"][state][one]) for one in OUTCOMES)] for state in STATES]),
        *table(["reason", *ANSWERS], [[kind, *(cell(row[one]) for one in ANSWERS)] for kind, row in found["reasons"].items()]),
        *table(["prediction", "stopped at", "causes", "external in the run", "attempts", "projects"], found["causes"]),
    ])


def read(arguments: list[str]) -> dict[str, list[dict]]:
    projects = defaultdict(list)
    for argument in arguments:
        name, found, path = argument.partition("=")
        if found:
            projects[name] += [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]
            continue
        for case, row in json.loads(Path(argument).read_text(encoding="utf-8"))["projects"].items():
            projects[case] += row.get("attempts") or []
    return projects


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    print(text(summary(read(sys.argv[1:]))))
