"""Scores blind Senior Review runs against a case's known defects. Reads files, starts nothing.

    python benchmarks/review-recall/score.py CASE.json RUN_DIR [RUN_DIR ...]

CASE.json    {"name", "source": {"repo", "commit"}, "target": "<folder the review covers, . by default>",
              "defects": [{"id", "title", "confirmed": true|false}]}
RUN_DIR      run.json      {"configuration", "findings": [{"id", ...}], "cost_usd", "tokens", "seconds"}
             matches.json  {"<finding id>": "<defect id>" | "new" | "false"}, the judge's verdict on each finding:
                           a known defect, a real defect the case does not list, or not a defect.

A case stays outside this repository (README, `## Method`): its defects must not reach the reviewers.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from statistics import median

NEW, FALSE = "new", "false"


def score(case: dict, run: dict, matches: dict[str, str]) -> dict:
    """One run's figures. Recall counts confirmed defects only; an unjudged finding withholds precision."""
    known = {defect["id"]: bool(defect.get("confirmed")) for defect in case["defects"]}
    findings = [finding["id"] for finding in run["findings"]]
    stray = sorted(set(matches) - set(findings))
    if stray:
        raise ValueError(f"matches name findings the run does not have: {stray}")
    wrong = sorted({verdict for verdict in matches.values() if verdict not in known and verdict not in (NEW, FALSE)})
    if wrong:
        raise ValueError(f"matches name defects the case does not have: {wrong}")
    verdicts = [matches.get(finding) for finding in findings]
    found = sorted({verdict for verdict in verdicts if verdict in known})
    confirmed = sorted(defect for defect, yes in known.items() if yes)
    hits = [defect for defect in found if known[defect]]
    unjudged = verdicts.count(None)
    real = sum(1 for verdict in verdicts if verdict in known or verdict == NEW)
    return {
        "configuration": run["configuration"],
        "found": found,
        "missed": [defect for defect in confirmed if defect not in found],
        "recall": len(hits) / len(confirmed) if confirmed else None,
        "precision": real / len(findings) if findings and not unjudged else None,
        "false_positives": verdicts.count(FALSE),
        "new": verdicts.count(NEW),
        "unjudged": unjudged,
        "tokens": run.get("tokens"),
        "seconds": run.get("seconds"),
        "tokens_per_real_defect": run["tokens"] / real if real and run.get("tokens") else None,
        "cost_usd": run.get("cost_usd"),
        "cost_per_real_defect": run["cost_usd"] / real if real and run.get("cost_usd") else None,
    }


def matrix(case: dict, scored: list[dict]) -> dict:
    """Per configuration: in how many of its runs each defect was found, and the medians of the figures."""
    by_configuration: dict[str, list[dict]] = {}
    for row in scored:
        by_configuration.setdefault(row["configuration"], []).append(row)

    def middle(rows: list[dict], key: str):
        values = [row[key] for row in rows if row[key] is not None]
        return median(values) if len(values) == len(rows) else None

    return {name: {
        "runs": len(rows),
        "defects": {defect["id"]: sum(defect["id"] in row["found"] for row in rows) for defect in case["defects"]},
        **{key: middle(rows, key) for key in ("recall", "precision", "cost_usd", "tokens", "seconds")},
        "recall_range": [min(row["recall"] for row in rows), max(row["recall"] for row in rows)]
        if all(row["recall"] is not None for row in rows) else None,
    } for name, rows in sorted(by_configuration.items())}


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        sys.stderr.write(__doc__)
        return 2
    case = load(Path(argv[0]))
    scored = [score(case, load(Path(folder) / "run.json"), load(Path(folder) / "matches.json")) for folder in argv[1:]]
    json.dump({"case": case["name"], "runs": scored, "matrix": matrix(case, scored)}, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
