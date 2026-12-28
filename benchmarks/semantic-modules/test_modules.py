"""The code around the questions, on the example shop: who owns a file, what a box holds, what is counted, what is kept. No model.

    pytest --noconftest benchmarks/semantic-modules/test_modules.py
"""
import sqlite3
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]

import asked as answers  # noqa: E402
import judged  # noqa: E402
import measure  # noqa: E402
import modules_by_words as by_words  # noqa: E402
import questions  # noqa: E402
import rule  # noqa: E402

FILES = ["shop/api/order_list.py", "shop/api/refunds.py", "shop/core/order_rules.py", "shop/core/refund_rules.py", "shop/pages/orders.css",
         "shop/pages/orders.html", "shop/search/engine.py", "shop/search/words.py", "tests/orders.py"]
SHOWN = by_words.lines(FILES)
ORDERS = {"name": "Orders", "does": "Takes an order.", "kind": "feature", "words": ["orders"],
          "parts": [{"name": "Refunds", "does": "Pays an order back.", "words": ["refund"]}]}
SEARCH = {"name": "Search", "does": "Finds products.", "kind": "component", "words": ["search"], "parts": []}


def owners(modules: list[dict], apart: tuple[int, ...] = ()) -> dict[str, str]:
    listed = by_words.entries(modules)
    return {file: listed[entry]["name"] for line, entry in by_words.gather(SHOWN, listed, apart).items() for file in SHOWN[line - 1]["files"]}


def test_the_question_shows_every_code_file_of_the_project_and_no_copy_of_others(tmp_path: Path) -> None:
    for file in ("shop/Orders.hs", "shop/orders.py", "shop/logo.png", "tests/orders.py", "vendor/grid.js", "web/basket.js"):
        (tmp_path / file).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / file).write_text("")
    db = sqlite3.connect(":memory:")
    db.execute("create table files(path)")
    db.executemany("insert into files values (?)", [("shop/orders.py",), ("tests/orders.py",), ("vendor/grid.js",), ("web/basket.js",), ("compose.yaml",)])
    labels = {"vendor/": "vendored", "web/": "vendored"}  # the first by Linguist's list of folders, the second by the project's own label
    assert measure.software(tmp_path, db, labels) == ["compose.yaml", "shop/Orders.hs", "shop/orders.py", "web/basket.js"]


def test_files_with_one_stem_share_a_line() -> None:
    line, = (line for line in SHOWN if line.get("name", "").startswith("orders ") and "shop/pages/orders.css" in line["files"])
    assert line == {"name": "orders .css .html", "files": ["shop/pages/orders.css", "shop/pages/orders.html"]}


def test_a_file_goes_to_the_module_whose_words_its_name_holds_in_every_folder() -> None:
    assert owners([ORDERS, SEARCH]) == {
        "shop/api/order_list.py": "Orders", "shop/core/order_rules.py": "Orders", "shop/pages/orders.css": "Orders", "shop/pages/orders.html": "Orders",
        "tests/orders.py": "Orders", "shop/api/refunds.py": "Refunds", "shop/core/refund_rules.py": "Refunds",
        "shop/search/engine.py": "Search", "shop/search/words.py": "Search"}


def test_a_word_of_nearly_every_path_marks_no_module() -> None:
    assert "shop/search/engine.py" not in owners([{**ORDERS, "words": ["orders", "shop"]}])


def test_a_file_two_modules_claim_alike_is_nobodys() -> None:
    twin = {**SEARCH, "name": "Index"}
    assert "shop/search/engine.py" not in owners([SEARCH, twin])


def test_a_file_of_a_folder_put_apart_has_no_module() -> None:
    apart = questions.outside(SHOWN, ["tests"])
    assert "tests/orders.py" not in owners([ORDERS], tuple(apart))
    assert "tests" not in questions.first("fine", "", SHOWN, apart, {})[1]


def test_the_question_says_what_else_the_code_knows() -> None:
    at = {file: number for number, line in enumerate(SHOWN, 1) if "name" in line for file in line["files"]}
    known = {"uses": {str(at["shop/api/refunds.py"]): [at["shop/core/refund_rules.py"]]}, "declares": {str(at["shop/search/words.py"]): ["stem"]}}
    system, text = questions.first("one", "uses", SHOWN, set(), known)
    assert "refunds.py (uses core/refund_rules.py)" in text and questions.TOLD["uses"] in system
    assert "words.py (stem)" in questions.first("one", "declares", SHOWN, set(), known)[1]
    assert questions.first("one", "", SHOWN, set(), known) == (questions.ONE, questions.first("one", "", SHOWN, set(), {})[1])


def test_a_box_draws_only_what_joins_two_modules() -> None:
    listed = by_words.entries([ORDERS, SEARCH])
    alone = by_words.picture(listed, [{"name": "Orders again", "does": "", "modules": [1, 2]}])
    assert [(one["name"], one["holds"], one["parts"]) for one in alone] == [("Orders", [0], [1]), ("Search", [2], [])]
    both, = by_words.picture(listed, [{"name": "Shop", "does": "Sells.", "modules": [1, 3, 9]}])
    assert (both["name"], both["parts"]) == ("Shop", [0, 1, 2])


def test_the_longest_path_of_a_written_list_owns_a_file_and_more_than_half_of_the_files_is_alike() -> None:
    top = {"name": "Orders", "does": "", "inside": None, "files": ["shop/api/", "shop/core/order_rules.py", "shop/pages/"], "may": []}
    inside = {"name": "Refunds", "does": "", "inside": "Orders", "files": ["shop/api/refunds.py", "shop/core/refund_rules.py"], "may": []}
    wanted = by_words.written({"modules": [top, inside], "shared": [], "other": ["tests/"]}, FILES)
    assert wanted[0]["files"] == {file for file in FILES if not file.startswith(("shop/search", "tests"))}
    assert wanted[1]["files"] == {"shop/api/refunds.py", "shop/core/refund_rules.py"}
    listed = by_words.entries([ORDERS, SEARCH])
    made = by_words.with_files(by_words.picture(listed), listed, SHOWN, by_words.gather(SHOWN, listed, questions.outside(SHOWN, ["tests"])))
    assert by_words.by_files(made, wanted) == {"written": 1, "seen": 1, "boxes": 2, "confirmed": 1}
    assert by_words.placed(made, wanted, {(0, 0)}) == {"placed": 6, "misplaced": 0, "nowhere": 0}
    assert by_words.placed(made, wanted, {(1, 0)}) == {"placed": 0, "misplaced": 6, "nowhere": 0}


def test_verdicts_are_counted_on_the_boxes_and_a_missing_one_is_said() -> None:
    made = [{**ORDERS, "parts": ORDERS["parts"]}, SEARCH]
    true = judged.as_tree({"modules": [{"name": "Orders", "does": "", "inside": None}, {"name": "Refunds", "does": "", "inside": None}, {"name": "Payments", "does": "", "inside": None}]})
    page, letter = judged.pair("shop", "fine/1", made, true)
    other = "BA"["AB".index(letter)]
    said = {f"{letter}1": ("same", [f"{other}1"]), f"{letter}2": ("same", [f"{other}1.1"]), f"{letter}3": ("none", []),
            f"{other}1": ("same", [f"{letter}1"]), f"{other}1.1": ("same", [f"{letter}2"]), f"{other}2": ("none", [])}
    verdicts = [{"id": entry, "verdict": verdict, "with": rests} for entry, (verdict, rests) in said.items()]
    assert judged.wrong(page, verdicts) == [] and judged.wrong(page, verdicts[1:]) == [f"{letter}1: 0 verdicts"]
    assert judged.tied(verdicts, letter) == {(0, 0), (0, 1)}
    count = judged.by_meaning(verdicts, letter)
    assert {name: count[name] for name in ("written", "there", "as_box", "boxes", "right", "wrong", "parts_right")} == {
        "written": 3, "there": 2, "as_box": 1, "boxes": 2, "right": 1, "wrong": 1, "parts_right": 1}


def test_a_lost_answer_is_asked_once_more_and_a_closed_gateway_keeps_nothing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def turn(ended: str, seconds: int, answer: dict | None = None) -> dict:
        return {"ended": ended, "answer": answer, "seconds": seconds, "input": 100 if answer else 0, "output": 50 if answer else 0}

    said = iter([turn("failed", 250), turn("done", 60, {"modules": []}), turn("unreachable", 2), turn("unreachable", 602)])
    monkeypatch.setattr(answers, "_turn", lambda *_: next(said))
    asked = answers.Asked(tmp_path / "answers.jsonl")
    row = asked.ask("shop", "every", 1, "system", {}, "text")
    assert (row["answer"], row["lost"]) == ({"modules": []}, ["failed"]) and asked.ask("shop", "every", 1, "system", {}, "text") is row
    with pytest.raises(SystemExit, match="nothing kept"):
        asked.ask("shop", "every", 2, "system", {}, "text")
    assert asked.ask("shop", "every", 3, "system", {}, "text")["lost"] == ["unreachable"] * 2  # cut after five minutes, and again
    assert [measure.cost(asked, "shop", "every", repeat) for repeat in (1, 2, 3)] == [(310, 150 + answers.LIMIT), (0, 0), (602, 2 * answers.LIMIT)]
    assert set(answers.Asked(tmp_path / "answers.jsonl").kept) == {("shop", "every", 1), ("shop", "every", 3)}


PROJECTS = [f"p{number}" for number in range(8)]
FLAT = {way: [5] * 8 for way in (*rule.REQUESTS, "every+picture")}
SPENT = {way: at for at, way in enumerate(("one", "every", "one-declares", "every-uses", "every-groups", "every-declares"))}


def told(**ways: list[int]) -> dict:
    """What the rule says when each project has 10 written modules and 10 boxes, and a way finds this many of them in each."""
    counts = {(case, way, repeat): {"written": 10, "there": found, "split": 0, "boxes": 10, "right": found}
              for way, each in {**FLAT, **ways}.items() for case, found in zip(PROJECTS, each) for repeat in rule.REPEATS}
    return rule.decided(counts, SPENT, PROJECTS)


def test_a_dearer_way_takes_the_place_of_a_cheaper_one_only_with_enough_points_in_enough_projects() -> None:
    assert told()["request"] == "one"
    five = told(every=[6, 6, 6, 6, 6, 5, 5, 5])  # 6 points more, higher in five projects
    assert five["request"] == "every" and five["without"] == {case: "one" if at < 5 else "every" for at, case in enumerate(PROJECTS)}
    assert told(every=[9, 9, 9, 9, 5, 5, 5, 5])["request"] == "one"  # 20 points more, in four
    assert told(every=[6, 6, 6, 6, 4, 6, 4, 5])["request"] == "one"  # five projects, 4 points more
    last = told(every=[6] * 8, **{"every-uses": [6] * 8, "every-declares": [7] * 8})
    assert last["request"] == "every-declares" and [way for way, shown in last["show"].items() if shown] == ["every-declares"]


def test_the_map_draws_a_list_that_shows_enough_and_is_right_enough() -> None:
    high = told(every=[9] * 8, **{"every+picture": [8] * 8})
    assert (high["request"], high["picture"], high["drawn"]) == ("every", False, True)  # the picture loses ten points
    assert told(every=[9] * 8, **{"every+picture": [9] * 7 + [6]})["picture"] and not told(every=[8] * 8)["drawn"]


def test_two_judges_agree_as_far_as_chance_would_not_make_them() -> None:
    said = lambda *verdicts: [{"id": entry, "verdict": verdict, "with": []} for entry, verdict in zip(("A1", "A2", "B1", "B2"), verdicts)]  # noqa: E731
    got = judged.agreement([(said("same", "none", "same", "none"), said("same", "none", "none", "same"), "A")])
    assert got == {"entries": 4, "verdicts": 0, "there": 1, "right": -1}
