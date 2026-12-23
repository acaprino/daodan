"""The rule of `layout.md` on hand-made runs, and the measure's places in the product's explorer, without a browser.

    python -m pytest benchmarks/ui-flows-auth/test_layout.py -q
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import layout_driver  # noqa: E402
import layout_rule as rule  # noqa: E402

NEXT = {"role": "button", "name": "Next", "occurrence": 0}


def press(number: int, clue: bool, **more) -> dict:
    layout = {"counts": {"moved": 1}, "moved": [{"by": [0, 48], "count": 1, "controls": [NEXT]}]} if clue else {"counts": {}}
    return {"id": ["/?", "button", f"B{number}", 0], "effect": "same_page", "layout_ms": 100, "press_ms": 2000, "gesture_ms": 500,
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


def test_a_press_that_loads_the_page_again_does_not_stay():
    again = {key: value for key, value in press(1, False).items() if key != "layout"}
    run = {"watch_ms": 0, "presses": [press(0, True), again, press(2, False, effect="navigated")]}
    assert rule.figures([run, run])["stay"] == [1, 1] and rule.figures([run, run])["presses"] == 6


def test_clues_are_the_same_within_a_pixel_and_a_failed_measure_repeats_nothing():
    near, failed = press(1, True), press(1, True, layout={"failed": "x"})
    near["layout"]["moved"][0]["by"] = [0, 48.9]
    assert rule.same_clues(press(1, True), near) and rule.same_clues(press(1, False), press(1, False))
    assert not rule.same_clues(failed, failed) and not rule.same_clues(press(1, True), press(1, False))


def test_a_run_keeps_the_pressed_controls_with_the_revealed():
    app = {"pages": [{"url": "http://localhost:80/a?b=1", "layout_ms": 7, "controls": [
        {**NEXT, "state": "pressed", "effect": "same_page", "layout": {"counts": {}}, "calls": [], "revealed": [
            {**NEXT, "name": "In", "state": "pressed", "opened_by": ["Next"]}, {**NEXT, "state": "failed"}]}]}]}
    assert rule.run_of(app) == {"watch_ms": 7, "presses": [
        {"id": ["/a?b=1", "button", "Next", 0], "effect": "same_page", "layout": {"counts": {}}},
        {"id": ["/a?b=1", "Next", "button", "In", 0]}]}


def test_the_measure_finds_its_places_in_the_explorer_and_stops_without_one():
    text = (layout_driver.DYNAMIC / "explore.cjs").read_text(encoding="utf-8")
    assert layout_driver.instrumented(text).count("layout.hold(") == 1
    with pytest.raises(SystemExit):
        layout_driver.instrumented(text.replace("await tab.load(url);", "", 1))


def test_step_seven_explores_with_the_copy(tmp_path, monkeypatch):
    from daodan.core.dynamic import app
    before = app.DRIVERS
    monkeypatch.setattr(app, "DRIVERS", before)
    monkeypatch.setattr(app, "EXPLORER", app.EXPLORER)
    layout_driver.use(tmp_path)
    assert app.EXPLORER == tmp_path / "explore.cjs" and {path.name for path in app.DRIVERS} == {path.name for path in before} | {"layout.cjs"}
