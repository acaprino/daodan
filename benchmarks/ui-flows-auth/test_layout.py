"""The rule of `layout.md` on hand-made runs, and the measure's places in the product's explorer, without a browser.

    python -m pytest benchmarks/ui-flows-auth/test_layout.py -q
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import layout_corpus  # noqa: E402
import layout_driver  # noqa: E402
import layout_rule as rule  # noqa: E402
from modal_measure import CASES  # noqa: E402

NEXT = {"role": "button", "name": "Next", "occurrence": 0}


def press(number: int, clue: bool, **more) -> dict:
    layout = {"counts": {"moved": 1}, "moved": [{"by": [0, 48], "count": 1, "controls": [NEXT]}]} if clue else {"counts": {}}
    return {"id": ["/", "p", ["button", f"B{number}", 0]], "state": "pressed", "effect": "same_page", "layout_ms": 100, "press_ms": 2000, "gesture_ms": 500,
            "layout": {**layout, "check": {"boxes": 100, "agree": 100, "covered": 1, "refused": 1}}, **more}


def projects(presses: int = 20, clues: int = 4) -> dict:
    run = {"watch_ms": 0, "presses": [press(n, n < clues) for n in range(presses)]}
    return {name: {"runs": [copy.deepcopy(run), copy.deepcopy(run)]} for name in "abcd"}


def every(rows: dict, change) -> dict:
    for project in rows.values():
        change(project["runs"])
    return rows


def test_the_measure_enters_when_every_rule_holds():
    found = rule.decide(projects())
    assert found["enters"] and all(found["rules"].values())
    assert found["projects"]["a"]["with_clue"] == 0.2 and found["projects"]["a"]["cost"] == 0.05


def fewer_boxes(runs):
    runs[0]["presses"][0]["layout"]["check"]["agree"] = 50


def not_refused(runs):
    runs[0]["presses"][0]["layout"]["check"].update(covered=9, refused=0)


def farther(runs):
    for one in runs[1]["presses"][:3]:
        one["layout"]["moved"][0]["by"] = [0, 60]


def slower(runs):
    runs[0]["watch_ms"] = 5000


def failing(runs):
    runs[0]["presses"][9]["layout"] = {"failed": "gone"}


@pytest.mark.parametrize(("rows", "broken"), [
    (every(projects(), fewer_boxes), "2 agrees"), (every(projects(), not_refused), "2 agrees"),
    (every(projects(), farther), "3 repeats"), (projects(clues=1), "4 speaks"), (projects(clues=11), "4 speaks"),
    (every(projects(), slower), "5 costs little"), (every(projects(), failing), "5 costs little"),
])
def test_each_rule_alone_keeps_the_measure_out(rows, broken):
    found = rule.decide(rows)
    assert not found["enters"] and [name for name, holds in found["rules"].items() if not holds] == [broken]


def test_too_few_explored_projects_decide_nothing():
    rows = projects()
    rows["d"]["runs"][1]["presses"] = rows["d"]["runs"][1]["presses"][:9]
    found = rule.decide(rows)
    assert found["explored"] == ["a", "b", "c"] and not found["valid"] and not found["enters"]
    assert not rule.decide({"a": {"runs": []}})["enters"]


def test_the_kept_runs_give_the_kept_decision():
    held = json.loads(Path(__file__).with_name("layout.json").read_text(encoding="utf-8"))
    assert rule.decide(held["projects"]) == held["decision"]


def test_a_press_that_loads_the_page_again_does_not_stay():
    again = {key: value for key, value in press(1, False).items() if key != "layout"}
    run = {"watch_ms": 0, "presses": [press(0, True), again, press(2, False, effect="navigated")]}
    assert rule.figures([run, run])["stay"] == [1, 1] and rule.figures([run, run])["presses"] == 6


def test_clues_are_the_same_within_a_pixel_and_a_failed_measure_repeats_nothing():
    near, failed = press(1, True), press(1, True, layout={"failed": "x"})
    near["layout"]["moved"][0]["by"] = [0, 48.9]
    assert rule.same_clues(press(1, True), near) and rule.same_clues(press(1, False), press(1, False))
    assert not rule.same_clues(failed, failed) and not rule.same_clues(press(1, True), press(1, False))


def explored() -> dict:
    """Two pages that differ by their query, which the explorer hides, each with two rows whose «Confirm» has one name."""
    timed = {"state": "pressed", "effect": "same_page", "layout": {"counts": {}}, "layout_ms": 1, "press_ms": 9, "gesture_ms": 3}
    rows = [{**timed, "role": "button", "name": "Delete", "occurrence": n, "calls": [], "revealed": [
        {**timed, "role": "button", "name": "Confirm", "occurrence": 0, "opened_by": ["Delete"]}]} for n in range(2)]
    late = {**NEXT, "state": "failed", "layout_ms": 1, "press_ms": 3000}
    return {"pages": [{"url": "http://localhost/list", "layout_page": page, "layout_ms": 7, "controls": [
        *copy.deepcopy(rows), late, {**NEXT, "state": "skipped"}]} for page in ("one", "two")]}


def test_every_press_has_an_id_of_its_own_and_a_failed_one_costs_its_time():
    run = rule.run_of(explored())
    assert run["watch_ms"] == 14 and len(run["presses"]) == 10
    assert run["presses"][1]["id"] == ["/list", "one", ["button", "Delete", 0], ["button", "Confirm", 0]]
    assert "calls" not in run["presses"][0]
    found = rule.figures([run, run])
    assert found["stay"] == [8, 8] and found["common"] == 8 and found["same"] == 1
    assert found["cost"] == round((2 * 10 + 28) / (2 * (8 * 9 + 2 * 3000)), 4)


def test_presses_with_the_same_id_are_an_error_not_a_comparison():
    run = {"watch_ms": 0, "presses": [press(1, True), press(1, False)]}
    with pytest.raises(ValueError):
        rule.figures([run, run])


def test_paid_runs_give_way_only_to_two_new_ones():
    held = {"a": {"runs": [1, 2], "notes": []}, "b": {"runs": [1], "notes": []}}
    new = {name: rule.begun(held, name) for name in "abc"}
    assert [len(new[name]["runs"]) for name in "abc"] == [0, 1, 0]
    new["a"]["runs"].append(3)
    new["b"]["runs"].append(3)
    for name in "abc":
        rule.keep(held, name, new[name])
    assert held["a"]["runs"] == [1, 2] and held["b"]["runs"] == [1, 3] and held["c"]["runs"] == []
    new["a"]["runs"].append(4)
    rule.keep(held, "a", new["a"])
    assert held["a"]["runs"] == [3, 4]


def test_the_measure_finds_its_places_in_the_explorer_and_stops_without_one():
    text = (layout_driver.DYNAMIC / "explore.cjs").read_text(encoding="utf-8")
    assert layout_driver.instrumented(text).count("layout.hold(") == 1
    with pytest.raises(SystemExit):
        layout_driver.instrumented(text.replace("await tab.load(url);", "", 1))


@pytest.mark.parametrize("name", layout_driver.BROKEN)
def test_each_way_to_break_the_measure_still_finds_its_place(name, tmp_path):
    layout_driver.write(tmp_path / "whole")
    layout_driver.write(tmp_path / "broken", name)
    assert (tmp_path / "whole/layout.cjs").read_text(encoding="utf-8") != (tmp_path / "broken/layout.cjs").read_text(encoding="utf-8")


def test_step_seven_explores_with_the_copy(tmp_path, monkeypatch):
    from daodan.core.dynamic import app
    before = app.DRIVERS
    monkeypatch.setattr(app, "DRIVERS", before)
    monkeypatch.setattr(app, "EXPLORER", app.EXPLORER)
    layout_driver.use(tmp_path)
    assert app.EXPLORER == tmp_path / "explore.cjs" and {path.name for path in app.DRIVERS} == {path.name for path in before} | {"layout.cjs"}


def test_the_second_trial_runs_the_projects_its_criterion_gives():
    added = [name for name, case in CASES.items() if "layout" in case]
    assert added == [name for _, name in layout_corpus.ranked(set(CASES) - set(added))[:layout_corpus.MANY]]
    assert not any(CASES[name]["ui"] for name in added)  # the measure of README keeps its own projects


@pytest.mark.parametrize("change", [
    {"logins": [{}]},
    {"environment": [{"required": True, "used_for": ["starts"], "units": ["web"]}]},
    {"commands": [{"interface": "Docs site"}]},
    {"commands": [{"source": "proposal"}]},
    {"commands": [{"argv": ["tilt", "up"]}]},
    {"commands": [{"needs": {"services": [{"name": "postgres"}]}}]},
    {"commands": [{}, {"surface": "desktop"}]},
])
def test_each_condition_alone_leaves_a_project_out(change):
    start = {"kind": "starts", "unit": "web", "interface": "Web app", "surface": "web", "source": "project", "argv": ["npm", "start"]}
    free = {"commands": [start], "environment": [], "logins": []}
    assert layout_corpus.qualifies(free)
    changed = {**free, **change}
    changed["commands"] = [{**start, **one} for one in changed["commands"]]
    assert not layout_corpus.qualifies(changed)
