"""What a run leaves to a model: the questions of step 4 a start observed at step 7 settles, leaves open or only fails.

    python benchmarks/run-review/measure.py
    pytest benchmarks/run-review/measure.py

It calls no model, runs no project and imports nothing of Daodan: it reads records of this repository and `visits.json`,
writes counts.json and prints the summary. The rule is in the README, written before the counts.
"""
from collections import Counter, defaultdict
from collections.abc import Iterator
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BENCH, EXAMPLES = HERE.parent, HERE.parents[1] / "examples"
CAME_UP = {"ready", "not_verified"}  # `runner.py`: `not_verified` started, and a check after it failed
UNTOUCHED, SETTLED, OPEN, FAILED = "untouched", "settled", "open", "failed"
RUN_TASKS = ("runnable", "ui_presence", "ui_type")


def read(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def _saved() -> Iterator[dict]:
    results = BENCH / "minimum-product" / "results"
    for path in sorted([*results.glob("pilot-*.jsonl"), *results.glob("web-*.jsonl")]):
        yield from (json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line)
    for path in sorted(results.glob("pilot-*.json")):
        found = read(path)
        yield from found if isinstance(found, list) else [found]
    for path in sorted((BENCH / "gui-python" / "results").glob("*/kiri-corpus-*.json")):
        yield from ({**one, "case": case} for case, one in read(path)["projects"].items())


def records() -> Iterator[dict]:
    """The projects of every saved run in Kiri that keeps its starts."""
    yield from (one for one in _saved() if "case" in one and ("apps" in one or "app" in one))


def starts(record: dict) -> Iterator[dict]:
    """The starts of a record, where it says their folder; a record of one start alone says it has none."""
    for one in [*(record.get("apps") or ()), *([record["app"]] if isinstance(record.get("app"), dict) else ())]:
        if one.get("root"):
            yield one


def seen(start: dict, *, controls_only: bool = False) -> bool:
    """Whether the start showed something: its window, or a page read (with `controls_only`, one with controls)."""
    explored = start.get("explored") or {}
    if start.get("window") is not None:
        return True
    return bool(explored.get("controls") or not controls_only and explored.get("pages"))


def states(start: dict) -> dict[str, str]:
    """What one start does to the three questions of its folder a run can touch."""
    if start.get("state") not in CAME_UP:
        return dict.fromkeys(RUN_TASKS, FAILED)
    shown = seen(start)
    return {"runnable": SETTLED, "ui_presence": SETTLED if shown else UNTOUCHED,
            "ui_type": OPEN if shown else UNTOUCHED}


def merged(found: set[str]) -> str:
    """One question over all its runs: open if one run leaves it so, then settled, failed, untouched."""
    return next((state for state in (OPEN, SETTLED, FAILED) if state in found), UNTOUCHED)


def modules(case: str, root: str) -> list[dict]:
    """The modules the reference has in that folder; none where the project has no reference."""
    path = EXAMPLES / case / "graph.json"
    return [{key: one.get(key) for key in ("name", "kind", "runnable", "surfaces")}
            for one in read(path)["modules"] if (one.get("root") or ".") == root] if path.is_file() else []


def questions() -> list[dict]:
    """One row per folder a run started, with the state of each question over all its runs."""
    rows: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for record in records():
        for start in starts(record):
            rows[record["case"], start["root"]].append(start)
    return [{"project": case, "root": root, "starts": len(found),
             **{task: merged({states(one)[task] for one in found}) for task in RUN_TASKS},
             "with_controls": any(seen(one, controls_only=True) for one in found if one.get("state") in CAME_UP),
             "reference": modules(case, root)} for (case, root), found in sorted(rows.items())]


def packages_called() -> dict[str, list[str]]:
    """The packages each project's presses reached, by the SCIP names `joined` keeps (`<language> <package> <version>
    <symbol>`), the standard library left out."""
    found: dict[str, set[str]] = defaultdict(set)
    for record in records():
        for press in record.get("presses") or ():
            for name in press.get("joined") or () if isinstance(press, dict) else ():
                words = name.split()
                if len(words) > 3 and words[1] != "python-stdlib":
                    found[record["case"]].add(words[1].lower())
    return {case: sorted(names) for case, names in sorted(found.items())}


def stack_review() -> dict:
    """The labelled errors of `stack-review` in the projects a run observed, and those whose package a press reached."""
    called, ran = packages_called(), {record["case"] for record in records()}
    errors = [one for one in read(BENCH / "stack-review" / "received.json")["errors"] if one["case"] in ran]
    reached = [one for one in errors if one["error"] == "omission"
               and {name.rpartition(":")[2].lower() for name in one["ids"]} & set(called.get(one["case"], ()))]
    return {"errors": len(errors), "projects": sorted({one["case"] for one in errors}),
            "projects_with_calls": sorted({one["case"] for one in errors} & set(called)),
            "settled": [[one["case"], one["ids"]] for one in reached]}


def hosts() -> dict:
    """The contacts the records keep, and how many of them name the file they came from."""
    kept = {(record["case"], one["host"], one.get("site") or one.get("path"))
            for record in records() for one in record.get("network_decisions") or ()}
    return {"contacts": sorted([case, host] for case, host, _ in kept), "with_a_file": sum(bool(one[2]) for one in kept)}


def visits() -> dict:
    """The answers of step 4 on `runnable` in the 111 visits, on the folders whose start came up in that same visit.
    Only an exclusion is an error here: the reference says each of these modules starts."""
    found: dict[str, Counter] = defaultdict(Counter)
    for one in read(HERE / "visits.json"):
        if one["runnable"] != "ran":
            continue
        for root in {start[0] for start in one["starts"] if start[2] in CAME_UP}:
            unit = "project" if one["project"] == "healthchecks" else one["project"]
            found[one["project"]]["excluded" if unit not in one["asked"] else "kept"] += 1
    return {case: dict(sorted(count.items())) for case, count in sorted(found.items())}


def summary(rows: list[dict]) -> dict:
    of = lambda task, state: [one for one in rows if one[task] == state]  # noqa: E731
    tasks = {task: {state: len(of(task, state)) for state in (SETTLED, OPEN, FAILED, UNTOUCHED)}
             | {"open_projects": sorted({one["project"] for one in of(task, OPEN)})} for task in RUN_TASKS}
    shows = lambda one: any(module["surfaces"] for module in one["reference"])  # noqa: E731
    settled = [one for one in of("ui_presence", SETTLED) if one["reference"]]
    return {"projects": len({one["project"] for one in rows}), "folders": len(rows),
            "starts": sum(one["starts"] for one in rows), "tasks": tasks,
            "presence_against_reference": {
                "page_or_window": [f"{one['project']}/{one['root']}" for one in settled if not shows(one)],
                "controls_or_window": [f"{one['project']}/{one['root']}" for one in settled
                                       if not shows(one) and one["with_controls"]]},
            "ready_on_modules_that_do_not_start": [f"{one['project']}/{one['root']}" for one in of("runnable", SETTLED)
                                                  if one["reference"]
                                                  and not any(module["runnable"] for module in one["reference"])],
            "failed_on_modules_that_start": sum(any(module["runnable"] for module in one["reference"])
                                                for one in of("runnable", FAILED)),
            "stack_review": stack_review(), "hosts": hosts(), "visits": visits()}


def main() -> int:
    rows = questions()
    lines = ",\n".join("  " + json.dumps(one, sort_keys=True) for one in rows)
    counts = summary(rows)
    (HERE / "counts.json").write_text(f'{{\n "questions": [\n{lines}\n ],\n "summary": {json.dumps(counts, indent=1)}\n}}\n',
                                      encoding="utf-8")
    print(json.dumps(counts, indent=1))
    return 0


def test_each_state():
    page = {"state": "ready", "root": ".", "explored": {"pages": 1, "controls": 3}}
    assert states(page) == {"runnable": SETTLED, "ui_presence": SETTLED, "ui_type": OPEN}
    assert states({"state": "ready", "port": 80}) == {"runnable": SETTLED, "ui_presence": UNTOUCHED,
                                                       "ui_type": UNTOUCHED}
    assert states({"state": "ready", "window": {}})["ui_presence"] == SETTLED  # a window with no title is a window
    assert states({**page, "state": "not_verified"}) == states(page)
    for state in ("not_started", "completed", "running"):
        assert set(states({**page, "state": state}).values()) == {FAILED}
    assert not seen({"explored": {"pages": 1, "controls": 0}}, controls_only=True)


def test_one_open_run_leaves_the_question_open():
    assert merged({SETTLED, OPEN}) == OPEN
    assert merged({FAILED, SETTLED}) == SETTLED
    assert merged(set()) == UNTOUCHED


def test_the_saved_counts_are_these():
    assert read(HERE / "counts.json")["summary"] == summary(questions())


if __name__ == "__main__":
    raise SystemExit(main())
