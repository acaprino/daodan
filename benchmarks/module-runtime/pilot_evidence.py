"""Project the five base pilot rows onto public command, status and timing fields. No environment or raw logs."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = {"verify": True, "discovery": False, "planner": False, "explore": False, "automatic_approvals": True,
        "skills": "off", "correct": 0, "memory_gb": None}


def fields(item, *keys):
    return {key: item[key] for key in keys if key in item}


def project(case, revision, row):
    commands = [fields(item, "root", "type", "runner", "argv", "declared_in") for item in row["goals"]["base"]]
    apps = []
    for app in row.get("apps", []):
        receipt = fields(app, "root", "declared_in", "state", "probe", "port", "seconds", "stopped", "tests",
                         "voices", "read", "controls", "explored", "versions", "exit")
        if app.get("window"):
            receipt["window"] = fields(app["window"], "dialog")
        if app.get("tests") and any(t["state"] != "passed" for t in app["tests"]) and app["state"] == "ready":
            raise ValueError(f"{case}: a failed or missing check cannot verify a launch")
        apps.append(receipt)
    observers = []
    for obs in row.get("test_only", []):
        runs = []
        for run in obs.get("runs", []):
            item = fields(run, "root", "declared_in", "runner", "argv", "state", "exit_code", "seconds", "processes")
            if isinstance(run.get("tests"), dict):
                item["tests"] = fields(run["tests"], "passed", "failed", "skipped")
            runs.append(item)
        observers.append({**fields(obs, "runner", "state"), "runs": runs,
                          "gaps": sorted({gap["kind"] for gap in obs.get("gaps", [])})})
    return {"case": case, "daodan": revision, **fields(row, "commit", "state", "seconds", "kiri_seconds"),
            "planned": commands, "apps": apps, "other_tests": observers,
            "gaps": sorted({gap["kind"] for gap in row.get("gaps", [])})}


def evidence(paths):
    with (HERE / "pilot-targets.tsv").open(encoding="utf-8") as table:
        pins = {row["case"]: row["commit"] for row in csv.DictReader(table, delimiter="\t")}
    revision = None
    rows = {}
    for path in paths:
        data = json.loads(path.read_bytes())
        if (revision and revision != data["daodan"]) or any(data[k] != v for k, v in BASE.items()):
            raise ValueError(f"{path}: different revision or profile")
        revision = data["daodan"]
        for case, row in data["projects"].items():
            if case in rows or row["commit"] != pins[case]:
                raise ValueError(f"{case}: duplicate result or different pin")
            rows[case] = project(case, revision, row)
    if rows.keys() != pins.keys():
        raise ValueError(f"missing cases: {sorted(pins.keys() - rows.keys())}")
    return [rows[case] for case in sorted(rows)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path, nargs="+", help="disjoint base-1/kiri-corpus-0.json reports")
    for result in evidence(parser.parse_args().reports):
        print(json.dumps(result, sort_keys=True))
