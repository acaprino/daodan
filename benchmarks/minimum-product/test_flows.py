"""D08.1. Two labelled flows, and a control for each that keeps the confirmation and loses the effect."""
import json
import sqlite3

import pytest

from inventory import REPO, table

FLOWS = table("flows.tsv")
CASES = sorted({row["case"] for row in FLOWS})


def steps(case):
    return [row for row in FLOWS if row["case"] == case]


@pytest.mark.parametrize("case", CASES)
def test_each_step_is_settled_by_the_source_or_names_what_a_run_reads(case):
    rows = steps(case)
    [flow] = {row["flow"] for row in rows}
    assert flow in {f["name"] for f in json.loads((REPO / "examples" / case / "system.json").read_bytes())["flows"]}
    for row in rows:
        assert row["condition"] and row["proof"] in {"source", "browser", "service", "store"}
        assert (row["proof"] == "source") == (row["observe"] == "-")
        if row["proof"] == "source":
            assert row["expected"] == row["control"] == "-"
        elif row["stage"] == "fault":
            assert row["expected"] == "-" != row["control"]
        else:
            assert row["expected"] != "-"


@pytest.mark.parametrize("case", CASES)
def test_the_control_confirms_the_last_gesture_and_misses_its_effect_on_the_page_and_in_the_store(case):
    rows = [row for row in steps(case) if row["proof"] != "source"]
    last = max(row["turn"] for row in rows)
    ended = {stage: [row for row in rows if row["turn"] == last and row["stage"] == stage]
             for stage in ("confirmation", "effect")}
    assert [row["control"] for row in ended["confirmation"]] == ["="]
    assert {row["proof"] for row in ended["effect"]} == {"browser", "store"}
    assert all(row["control"] not in {"=", "-", row["expected"]} for row in ended["effect"])


def test_every_total_of_the_cart_is_the_seeded_price_times_the_articles_that_were_kept():
    [seed] = [row for row in steps("robot-shop") if row["stage"] == "setup" and "price: " in row["has"]]
    price = int(seed["has"].split("price: ")[1])
    assert seed["expected"] == str(price)
    totals = [row for row in steps("robot-shop") if "total" in row["observe"] and row["turn"] != "0"]
    assert len(totals) == 8  # Redis, the answer, the menu and the stored cart, for each of the two gestures
    for row in totals:
        turn = int(row["turn"])
        for text, articles in ((row["expected"], turn), (row["control"], 1)):
            if text not in {"=", "-"}:
                assert float(text.split()[-1].lstrip("€")) == price * articles, row


@pytest.mark.parametrize("fault, kept", [(False, 1), (True, 0)])
def test_the_trigger_answers_the_insert_and_keeps_no_row(fault, kept):
    [trigger] = [row["control"] for row in steps("linkding") if row["stage"] == "fault"]
    database = sqlite3.connect(":memory:")
    database.execute("CREATE TABLE bookmarks_bookmark (id INTEGER PRIMARY KEY, url TEXT)")
    if fault:
        database.execute(trigger)
    # Linkding saves twice. Django asks the insert for its id, then updates that row and inserts it when none is left.
    [(identity,)] = database.execute("INSERT INTO bookmarks_bookmark (url) VALUES ('u') RETURNING id").fetchall()
    if not database.execute("UPDATE bookmarks_bookmark SET url = 'u' WHERE id = ?", (identity,)).rowcount:
        database.execute("INSERT INTO bookmarks_bookmark (id, url) VALUES (?, 'u')", (identity,))
    assert database.execute("SELECT count(*) FROM bookmarks_bookmark").fetchone() == (kept,)
