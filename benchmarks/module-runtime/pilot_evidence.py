"""Project five pinned pilot rows onto public evidence, without model text, environment or raw logs."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = {"verify": True, "discovery": False, "planner": False, "explore": False, "automatic_approvals": True,
        "skills": "off", "correct": 0, "memory_gb": None}
JANURA = {**BASE, "discovery": True, "planner": True, "skills": "both", "correct": 3, "endpoint": "janura-bench"}


def fields(item, *keys):
    return {key: item[key] for key in keys if key in item}


def launches(case, row):
    apps = []
    for app in row.get("apps", []):
        receipt = fields(app, "root", "declared_in", "state", "port", "seconds", "stopped",
                         "read", "controls", "explored", "versions", "exit")
        if app.get("probe"):
            receipt["probe"] = fields(app["probe"], "path", "status")
        if "tests" in app:
            receipt["tests"] = [fields(t, "path", "state", "exit", "seconds") for t in app["tests"]]
        if "voices" in app:
            receipt["voices"] = [fields(v, "voice", "state", "exit_code") for v in app["voices"]]
        if app.get("window"):
            receipt["window"] = fields(app["window"], "dialog")
        if app.get("tests") and any(t["state"] != "passed" for t in app["tests"]) and app["state"] == "ready":
            raise ValueError(f"{case}: a failed or missing check cannot verify a launch")
        apps.append(receipt)
    return apps


def sent_characters(call):
    chars, attempts = call.get("sent_chars"), call.get("attempts", 1)
    if type(chars) is not int or chars < 0 or type(attempts) is not int or attempts < 1:
        raise ValueError("invalid planner call measurements")
    return chars * attempts


def module_inputs(calls, *, default_round=None):
    """Group follow-ups and retries together. Selection belongs to the project as a whole."""
    totals = Counter()
    for call in calls:
        if call.get("task") == "runnable":
            continue
        module, turn = call.get("module"), call.get("round", default_round)
        if not isinstance(module, str) or type(turn) is not int or turn < 1:
            return None
        totals[module, turn] += sent_characters(call)
    return totals


def usage(source):
    """Include selection, extra reading and retries. A missing meter is unknown."""
    gateway = source.get("gateway") or {}
    if "calls" not in gateway:
        return None
    if gateway["profile"] != JANURA["endpoint"]:
        raise ValueError("unexpected planner endpoint")
    calls = gateway["calls"]
    totals = module_inputs(calls)
    # Publish only the reader's known categories. An unanswered call alone cannot identify the cause.
    limits = Counter(call["output_limit"] for call in calls if not call["answered"]
                     and call.get("output_limit") in ("before_answer", "partial_json", "unspecified"))
    return {"calls": len(calls), "answered": sum(call["answered"] for call in calls),
            "sent_chars": sum(map(sent_characters, calls)),
            **({"output_limits": dict(limits)} if limits else {}),
            "peak_module_chars": max(totals.values()) if totals else None}


def planner(case, row):
    discovery = row.get("discovery") or {}
    history = []
    for turn in row.get("rounds", []):
        entry = fields(turn, "round", "seconds", "missing_roots")
        if "apps" in turn:
            entry["apps"] = launches(case, turn)
        if turn["round"]:
            entry["usage"] = usage(turn)
        history.append(entry)
    return {"state": discovery.get("state"), "fallback": row.get("planner_fallback"),
            "usage": usage(discovery), "rounds": history, "end": row.get("correction"),
            "gaps": sorted({gap["kind"] for gap in discovery.get("gaps", [])}),
            "added": [fields(item, "root", "type", "runner", "declared_in")
                      for item in row.get("goals", {}).get("added", [])]}


def project(case, revision, row, *, assisted=False):
    if row["state"] == "ran" and ("goals" not in row or "apps" not in row):
        raise ValueError(f"{case}: missing goals or observations")
    args = () if assisted else ("argv",)
    commands = [fields(item, "root", "type", "runner", "declared_in", *args)
                for item in row.get("goals", {}).get("base", [])]
    observers = []
    for obs in row.get("test_only", []):
        runs = []
        for run in obs.get("runs", []):
            item = fields(run, "root", "declared_in", "runner", "state", "exit_code", "seconds",
                          "python", "python_request", "versions", *args)
            if not assisted:
                item.update(fields(run, "processes"))
            if isinstance(run.get("tests"), dict):
                item["tests"] = fields(run["tests"], "passed", "failed", "skipped")
            runs.append(item)
        observers.append({**fields(obs, "runner", "state"), "runs": runs,
                          "gaps": sorted({gap["kind"] for gap in obs.get("gaps", [])})})
    toolchains = [fields(item, "tool", "version", "declared_in")
                  for item in row.get("declared_toolchains", []) if isinstance(item, dict) and item.get("tool")]
    return {"case": case, "daodan": revision, **fields(row, "commit", "state", "phase", "seconds", "kiri_seconds"),
            "planned": commands, "apps": launches(case, row), "other_tests": observers,
            **({"declared_toolchains": toolchains} if toolchains else {}),
            **({"planner": planner(case, row)} if assisted else {}),
            "gaps": sorted({gap["kind"] for gap in row.get("gaps", [])})}


def evidence(paths, *, assisted=False):
    with (HERE / "pilot-targets.tsv").open(encoding="utf-8") as table:
        pins = {row["case"]: row["commit"] for row in csv.DictReader(table, delimiter="\t")}
    profile = dict(JANURA if assisted else BASE)
    revision = None
    rows = {}
    for path in paths:
        data = json.loads(path.read_bytes())
        profile.setdefault("repetition", data["repetition"])
        if (revision and revision != data["daodan"]) or any(data[k] != v for k, v in profile.items()):
            raise ValueError(f"{path}: different revision or profile")
        revision = data["daodan"]
        for case, row in data["projects"].items():
            if case in rows or row["commit"] != pins[case]:
                raise ValueError(f"{case}: duplicate result or different pin")
            rows[case] = {**project(case, revision, row, assisted=assisted), "repetition": data["repetition"]}
    if rows.keys() != pins.keys():
        raise ValueError(f"missing cases: {sorted(pins.keys() - rows.keys())}")
    return [rows[case] for case in sorted(rows)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path, nargs="+", help="disjoint reports from one pilot group")
    parser.add_argument("--janura", action="store_true", help="project the assisted run and its correction history")
    args = parser.parse_args()
    for result in evidence(args.reports, assisted=args.janura):
        print(json.dumps(result, sort_keys=True))
