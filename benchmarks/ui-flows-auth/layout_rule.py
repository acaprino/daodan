"""The decision rule of `layout.md` on the presses of the projects. Pure: standard library, no Modal, no Daodan.

    python -B benchmarks/ui-flows-auth/layout_rule.py [layout.json]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

# `layout.md` «Decision rule»: change both places together.
MIN_PRESSES = 10  # presses that stay on the page, in each run, for a project to count as explored
EXPLORED = 4  # explored projects rules 2 to 5 need
BOXES, REFUSED = 0.99, 0.90  # rule 2
SAME, REPEATING = 0.90, 0.75  # rule 3
SOME, SOME_PROJECTS, ALWAYS = 0.10, 3, 0.50  # rule 4
COST, FAILED = 0.10, 0.01  # rule 5
PX = 1.0
KEPT = ("effect", "layout", "layout_ms", "press_ms", "gesture_ms")


def _walk(controls: list) -> list:
    """The controls of a page and those their presses revealed (`modal_measure._walk`)."""
    return [one for control in controls or () for one in (control, *_walk(control.get("revealed")))]


def run_of(app: dict) -> dict:
    """What one run of a project's app says to the rule: its presses, and the time spent watching each page alone."""
    presses = []
    for page in app.get("pages") or ():
        at = urlsplit(page["url"])
        for one in _walk(page.get("controls")):
            if one.get("state") == "pressed":
                presses.append({"id": [f"{at.path}?{at.query}", *(one.get("opened_by") or ()), one["role"], one["name"],
                                       one.get("occurrence", 0)], **{key: one[key] for key in KEPT if key in one}})
    return {"watch_ms": sum(page.get("layout_ms", 0) for page in app.get("pages") or ()), "presses": presses}


def _stays(run: dict) -> list[dict]:
    """The presses that stay on the page: same address and same document. One that loads the page again has no `layout`."""
    return [one for one in run["presses"] if one.get("effect") == "same_page" and "layout" in one]


def _clues(press: dict) -> dict:
    return (press.get("layout") or {}).get("counts") or {}


def _named(press: dict, kind: str) -> dict:
    """The examples of a clue by control: where each moved, or nothing more."""
    held = (press.get("layout") or {}).get(kind) or ()
    rows = ((one, shift["by"]) for shift in held for one in shift["controls"]) if kind == "moved" else ((one, [0, 0]) for one in held)
    return {(one["role"], one["name"], one["occurrence"]): by for one, by in rows}


def same_clues(a: dict, b: dict) -> bool:
    """The same counts and the same examples, with distances within 1 px. A press whose measure failed has none to compare."""
    if "failed" in (a.get("layout") or {"failed": 1}) or "failed" in (b.get("layout") or {"failed": 1}) or _clues(a) != _clues(b):
        return False
    for kind in _clues(a):
        one, two = _named(a, kind), _named(b, kind)
        if one.keys() != two.keys() or any(abs(x - y) > PX for key in one for x, y in zip(one[key], two[key])):
            return False
    return True


def _share(part: float, whole: float) -> float | None:
    return round(part / whole, 4) if whole else None


def figures(runs: list[dict]) -> dict:
    """The figures of one project over its two runs."""
    first, second = ({json.dumps(one["id"]): one for one in _stays(run)} for run in runs)
    common = first.keys() & second.keys()
    presses = [one for run in runs for one in run["presses"]]
    stays = [one for run in runs for one in _stays(run)]
    checks = [one["layout"]["check"] for one in stays if (one.get("layout") or {}).get("check")]
    spent = sum(one.get("layout_ms", 0) for one in presses) + sum(run["watch_ms"] for run in runs)
    return {
        "presses": len(presses), "stay": [len(first), len(second)], "common": len(common),
        "same": _share(sum(same_clues(first[key], second[key]) for key in common), len(common)),
        "with_clue": _share(sum(1 for one in stays if _clues(one)), len(stays)),
        "clues": {kind: sum(1 for one in stays if kind in _clues(one)) for kind in ("moved", "covered", "gone", "replaced")},
        "check": {key: sum(one[key] for one in checks) for key in ("boxes", "agree", "covered", "refused")},
        "cost": _share(spent, sum(one.get("press_ms", 0) for one in presses)),
        "cost_of_gesture": _share(spent, sum(one.get("gesture_ms", 0) for one in presses)),
        "failed": _share(sum(1 for one in presses if "failed" in (one.get("layout") or {})), len(presses)),
    }


def decide(projects: dict) -> dict:
    """Rules 2 to 5 on `{project: {"runs": [run_of(...), run_of(...)]}}`. Rule 1 is decided by the pages with known answers."""
    found = {name: figures(one["runs"]) for name, one in sorted(projects.items()) if len(one.get("runs") or ()) == 2}
    explored = {name: one for name, one in found.items() if min(one["stay"]) >= MIN_PRESSES}
    many, rows = len(explored), list(explored.values())
    total = {key: sum(one["check"][key] for one in rows) for key in ("boxes", "agree", "covered", "refused")}
    boxes, refused = _share(total["agree"], total["boxes"]), _share(total["refused"], total["covered"])
    speaking = sum(one["with_clue"] >= SOME for one in rows)
    rules = {
        # without a covered control on the projects the second half rests on the page of pairs alone: `refused` is None
        "2 agrees": boxes is not None and boxes >= BOXES and (refused is None or refused >= REFUSED),
        "3 repeats": sum((one["same"] or 0) >= SAME for one in rows) >= REPEATING * many,
        "4 speaks": speaking >= SOME_PROJECTS and 2 * speaking >= many and 2 * sum(one["with_clue"] < ALWAYS for one in rows) >= many,
        "5 costs little": all((one["cost"] if one["cost"] is not None else 1) <= COST and one["failed"] <= FAILED for one in rows),
    }
    valid = many >= EXPLORED
    return {"projects": found, "explored": sorted(explored), "valid": valid, "boxes": boxes, "refused": refused, "check": total,
            "rules": rules, "enters": valid and all(rules.values())}


if __name__ == "__main__":
    file = Path(sys.argv[1]) if sys.argv[1:] else Path(__file__).with_name("layout.json")
    print(json.dumps(decide(json.loads(file.read_text(encoding="utf-8"))["projects"]), indent=1, ensure_ascii=False))
