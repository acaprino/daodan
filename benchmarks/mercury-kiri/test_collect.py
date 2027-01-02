"""The collector on an invented campaign of 254 cases, and on the published table of the historical one.

python -B -m pytest benchmarks/mercury-kiri/test_collect.py -q
"""

from __future__ import annotations

import copy
import csv
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collect  # noqa: E402
import revisions  # noqa: E402

HEADER = (
    *("fase", "caso", "commit_progetto", "storico", "stato", "sha_candidata"),
    *("runner_effettivo", "id_prova", "esito_passi_1_4", "esito_passo_9", "evidenza"),
)
CASES = [(phase, f"{phase.lower()}-shop-{n}") for phase, size in collect.PHASES.items() for n in range(size)]


def commit(case):
    return f"{CASES.index(next(one for one in CASES if one[1] == case)):040x}"


def record(case, order="ab", a=100.0, b=70.0, **changes):
    """A complete pair of `candidate.py`, reduced to what the collector reads."""

    def outline(seconds, reader):
        return {
            **{"mode": "invented", "slot": "1", "s": seconds, "stack": 1.0, "modules": seconds - 1},
            **{"errors": {}, "partial": {}, "partial_installs": [], "ran": [reader]},
        }

    def arm(clock, node, reader, took):
        return {
            **{"state": "ran", "monotonic": clock, "seconds": took + 50, "step9": {"state": "ran", "seconds": 0.5}},
            "engines_before": ["kiri/1"],
            "sources": {
                **{reader: ["ran", took], "npm-files": ["ran", 0.25]},
                **{"tsc": ["ran", 40.0], "compose": ["ran", 5.0]},
            },
            "containers": {"tsc": {"installed": [node, "pnpm@11.9.0"]}, "compose": {"installed": []}},
        }

    clocks = dict(zip(order, ([0, 9], [10, 19]), strict=True))
    sides = {"a": ("node@20.19.5", "renovate", 50.0), "b": ("node@18.20.8", "mercury-ci", 20.0)}
    return {
        "schema": revisions.SCHEMA,
        "case": case,
        "order": order,
        "state": "complete",
        "class": "comparable",
        "reasons": [],
        "cause": None,
        "phase": None,
        "pins": revisions.pins(),
        "project": {"commit": commit(case)},
        "runner": {"name": "invented", "slot": "1"},
        "arms": {key: arm(clock, *sides[key]) for key, clock in clocks.items()},
        "before": outline(a, "renovate"),
        "after": outline(b, "mercury-ci"),
        "totals": {"identity": [4, 4, 1, 1]},
        "changes": {"identity": {"lost": [["npm", "zod"]], "added": [["npm", "yup"]]}},
        "traced": {
            "premap.packages": {
                "rows": [4, 4],
                "lost": [["npm", "zod", "package.json", ["renovate"], "package-lock.json"]],
                "added": [["npm", "yup", "package.json", ["mercury-manifests"]]],
                "moved": {"renovate > mercury-manifests": 2},
                "unattributed": [["npm", "react", "package.json"]],
            }
        },
        **changes,
    }


@pytest.fixture
def campaign(tmp_path):
    """`run(edit, *options)` writes the register and a log per case, edited, and collects them."""
    register = tmp_path / "register.csv"
    with register.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)  # with the line ends of the real register
        writer.writerow(HEADER)
        writer.writerows([phase, case, commit(case), "kept", "da_eseguire", *[""] * 6] for phase, case in CASES)
    logs, out = tmp_path / "logs", tmp_path / "out"

    def run(edit=lambda pairs: None, *options):
        pairs = {f"run-1/{case}.log": record(case, "ab" if n % 2 else "ba") for n, (_, case) in enumerate(CASES)}
        edit(pairs)
        for name, one in pairs.items():
            (logs / name).parent.mkdir(parents=True, exist_ok=True)
            (logs / name).write_text(one if isinstance(one, str) else json.dumps(one))
        code = collect.main(["--register", str(register), "--out", str(out), *options, str(logs)])
        if code == 2:
            return code, None, None
        return code, json.loads((out / "summary.json").read_bytes()), {row["caso"]: row for row in table("corpus")}

    def table(name):
        with (out / f"{name}.csv").open(encoding="utf-8-sig", newline="") as handle:
            return list(csv.DictReader(handle))

    run.register, run.out, run.table = register, out, table
    return run


def test_a_finished_campaign_has_the_three_phases_and_one_pair_per_case(campaign):
    code, summary, rows = campaign()
    assert code == 0 and (summary["cases"], summary["complete"], summary["not_complete"]) == (254, 254, [])
    assert {phase: part["pairs"] for phase, part in summary["by_phase"].items()} == collect.PHASES
    assert {name: part["pairs"] for name, part in summary["by_order"].items()} == {
        "mercury-first": 127,
        "old-first": 127,
    }
    assert summary["all_pairs"]["saving_percent"] == 30.0 and summary["comparable_pairs"]["pairs"] == 254
    first = rows["a-shop-0"]
    assert (first["storico"], first["stato"], first["esito_passi_1_4"]) == ("kept", "completo", "Confrontabile")
    assert (first["sha_candidata"], first["id_prova"]) == (revisions.pins()["b"]["commit"], "1")


def test_missing_failed_and_never_started_cases_stay_in_the_count(campaign):
    """The sums go over what was measured and say so. The cases that were not keep their row and their cause."""

    def edit(pairs):
        del pairs["run-1/a-shop-0.log"]
        pairs["run-1/a-shop-1.log"].update(state="incomplete", cause="b timeout: not ended within 3900 s")
        pairs["run-1/a-shop-1.log"]["class"] = "incomplete"
        pairs["run-1/b-shop-0.log"].update(state="running", phase="side b", cause=None)
        pairs["run-1/b-shop-0.log"]["class"] = "incomplete"
        pairs["run-1/c-shop-0.log"] = {
            **{k: record("c-shop-0")[k] for k in ("schema", "case", "order", "pins", "runner", "reasons")},
            "state": "not_started",
            "class": "incomplete",
            "cause": "the disk is full",
            "arms": {},
        }

    code, summary, rows = campaign(edit)
    assert code == 1 and (summary["cases"], summary["complete"], summary["all_pairs"]["pairs"]) == (254, 250, 250)
    assert [(one["case"], one["state"], one["cause"]) for one in summary["not_complete"]] == [
        ("a-shop-0", "missing", "no record"),
        ("a-shop-1", "incomplete", "b timeout: not ended within 3900 s"),
        ("b-shop-0", "running", "stopped during side b"),
        ("c-shop-0", "not_started", "the disk is full"),
    ]
    assert len(rows) == 254 and [rows[one["case"]]["stato"] for one in summary["not_complete"]] == [
        "da_eseguire",
        "incompleto",
        "interrotto",
        "non_avviato",
    ]
    assert rows["a-shop-1"]["esito_passi_1_4"] == "b timeout: not ended within 3900 s"


def test_without_records_the_register_comes_back_as_it_was(campaign):
    """What the collector fills in is all a comparison with the register shows."""
    code, summary, _ = campaign(dict.clear)
    assert code == 1 and (summary["complete"], summary["all_pairs"]) == (0, {"pairs": 0})
    assert (campaign.out / "corpus.csv").read_bytes() == campaign.register.read_bytes()


def test_a_pair_that_is_not_comparable_is_measured_but_left_out_of_the_comparable_subset(campaign):
    """Its reasons are in the summary, and what it failed on in a table like the historical one."""
    reasons = ["restore_failed npm-installed: 2 / 0", "b: lerna failed", "partial installs: 1 / 0"]

    def edit(pairs):
        one = pairs["run-1/a-shop-0.log"]
        one.update({"class": "source_missing", "reasons": reasons})
        one["before"]["partial"] = {"restore_failed npm-installed": 2, "model_partial npm": 9}
        one["before"]["partial_installs"] = ["web"]
        one["after"]["errors"] = {"lerna": "failed"}

    _, summary, _ = campaign(edit)
    assert (summary["all_pairs"]["pairs"], summary["comparable_pairs"]["pairs"]) == (254, 253)
    assert summary["classes"] == {"source_missing": 1, "comparable": 253}
    assert summary["not_comparable"] == [{"case": "a-shop-0", "class": "source_missing", "reasons": reasons}]
    assert {name: one["pairs"] for name, one in summary["by_class"].items()} == summary["classes"]
    assert campaign.table("outcomes") == [
        {"case": "a-shop-0", "kind": "failed", "source": "lerna", "old": "0", "mercury": "1"},
        {"case": "a-shop-0", "kind": "restore_failed", "source": "npm-installed", "old": "2", "mercury": "0"},
        {"case": "a-shop-0", "kind": "partial_install", "source": "web", "old": "1", "mercury": "0"},
    ]


@pytest.mark.parametrize(
    "change, cause",
    [
        (lambda one: one["pins"]["b"].update(commit="d" * 40), "other revisions of Daodan"),
        (lambda one: one["project"].update(commit="e" * 40), "project at " + "e" * 40),
        (lambda one: one["arms"]["b"].update(monotonic=[5, 19]), "the two sides overlap"),
        (lambda one: one.update(order="ba"), "the sides did not follow the order"),
        (lambda one: one.update({"class": "invalid", "reasons": ["changed contents"]}), "invalid; changed contents"),
        (lambda one: one["after"].update(s=0.0), "a side without a time"),
    ],
)
def test_a_record_of_another_comparison_is_rejected_and_says_why(campaign, change, cause):
    def edit(pairs):
        pairs["run-1/a-shop-1.log"] = record("a-shop-1", "ab")
        change(pairs["run-1/a-shop-1.log"])

    code, summary, rows = campaign(edit)
    assert code == 1 and summary["complete"] == 253
    assert [(one["case"], one["cause"]) for one in summary["rejected"]] == [("a-shop-1", cause)]
    assert (rows["a-shop-1"]["stato"], rows["a-shop-1"]["esito_passi_1_4"]) == ("rifiutato", cause)


def test_a_phase_without_a_measure_has_no_figures(campaign):
    def edit(pairs):
        for name, one in pairs.items():
            if name.startswith("run-1/a-"):
                one["before"]["s"] = one["after"]["s"] = 0.0

    code, summary, _ = campaign(edit)
    assert code == 1 and summary["by_phase"]["A"] == {"pairs": 0} and summary["all_pairs"]["pairs"] == 236


def test_two_records_of_one_case_need_an_explicit_choice(campaign, capsys):
    def edit(pairs):
        pairs["run-2/a-shop-1.log"] = record("a-shop-1", a=100.0, b=10.0)
        pairs["run-3/a-shop-2.log"] = pairs["run-1/a-shop-2.log"]  # the same artifact downloaded twice is one record

    assert campaign(edit)[0] == 2 and not campaign.out.exists()
    said = capsys.readouterr().err
    assert "a-shop-1: " in said and "run-2/a-shop-1.log" in said and "a-shop-2" not in said
    code, summary, rows = campaign(edit, "--main", "a-shop-1=run-2/a-shop-1.log")
    assert code == 0 and rows["a-shop-1"]["evidenza"] == "run-2/a-shop-1.log"
    assert summary["main_records"] == {"a-shop-1": "run-2/a-shop-1.log"}
    assert [(one["log"], one["state"], one["seconds"]) for one in summary["attempts"]] == [
        ("run-1/a-shop-1.log", "complete", {"a": 100.0, "b": 70.0})
    ]
    assert campaign(edit, "--main", "a-shop-1=run-9/a-shop-1.log")[0] == 2
    assert campaign(edit, "--main", "a-shop-1=run-2/a-shop-1.log", "--main", "nowhere=x")[0] == 2


def test_an_attempt_that_failed_keeps_its_cause_beside_the_one_that_counts(campaign):
    """One lies in a folder of its own. The other is in the record of a list that was started again."""
    lost = {"state": "incomplete", "class": "incomplete", "cause": "b timeout: not ended within 3900 s"}

    def edit(pairs):
        pairs["run-0/a-shop-1.log"] = record("a-shop-1", **lost)
        pairs["run-1/a-shop-0.log"]["earlier"] = [{"state": "incomplete", "cause": "a crashed: no outcome"}]

    code, summary, _ = campaign(edit, "--main", "a-shop-1=run-1/a-shop-1.log")
    assert code == 0 and [(one["case"], one["log"], one["cause"]) for one in summary["attempts"]] == [
        ("a-shop-0", "run-1/a-shop-0.log earlier 1", "a crashed: no outcome"),
        ("a-shop-1", "run-0/a-shop-1.log", lost["cause"]),
    ]


def test_a_log_that_is_no_whole_record_is_named(campaign):
    """One is cut, one is empty and one has no case. A case with nothing else says which file to look for."""

    def edit(pairs):
        pairs["run-1/a-shop-0.log"] = json.dumps(pairs["run-1/a-shop-0.log"])[:200]
        pairs["run-2/a-shop-1.log"], pairs["run-2/odd.log"] = "", {"schema": revisions.SCHEMA}

    code, summary, rows = campaign(edit)
    assert code == 1 and summary["complete"] == 253 and summary["other_logs"] == 0
    assert [one["log"] for one in summary["unreadable_logs"]] == [
        "run-1/a-shop-0.log",
        "run-2/a-shop-1.log",
        "run-2/odd.log",
    ]
    assert rows["a-shop-0"]["stato"] == "illeggibile"
    assert rows["a-shop-0"]["esito_passi_1_4"] == "run-1/a-shop-0.log: cut before its end"


def test_a_register_that_was_filled_in_says_only_what_the_logs_say_now(campaign):
    campaign()
    empty = campaign.register.read_bytes()
    campaign.register.write_bytes((campaign.out / "corpus.csv").read_bytes())
    for log in campaign.register.parent.glob("logs/run-1/*.log"):
        log.unlink()
    assert campaign(dict.clear)[0] == 1 and (campaign.out / "corpus.csv").read_bytes() == empty


def test_no_file_names_a_folder_of_this_computer(campaign):
    def edit(pairs):
        pairs["run-1/a-shop-1.log"]["class"] = "invalid"
        pairs["run-1/a-shop-1.log"]["reasons"] = ["changed contents"]
        pairs["run-2/cut.log"] = "{"

    campaign(edit)
    for path in campaign.out.iterdir():
        assert str(campaign.out.parent) not in path.read_text(encoding="utf-8-sig"), path.name


def test_other_logs_are_counted_and_never_read_as_pairs(campaign):
    def edit(pairs):
        pairs["run-1/daodan-prepare.log"] = "DAODAN-RESOLVED node@26"
        pairs["run-1/a-shop-1.step9-a.log"] = {"schema": "daodan/mercury-step9/v1", "case": "a-shop-1"}

    code, summary, _ = campaign(edit)
    assert code == 0 and summary["other_logs"] == 2


def test_every_difference_has_its_key_and_who_states_it(campaign):
    """A program that the two sides ran at another release is one too: their facts and times are of another work. A
    lost package says which file still holds it for the candidate."""

    def edit(pairs):
        one = pairs["run-1/a-shop-0.log"]
        one["inventory_changes"] = {"before": 5, "after": 4, "lost": ["api/main.py"], "added": []}

    campaign(edit)
    with (campaign.out / "differences.csv").open(encoding="utf-8", newline="") as handle:
        rows = [tuple(row.values())[1:] for row in csv.DictReader(handle) if row["case"] == "a-shop-0"]
    assert rows == [
        ("inventory", "lost", '["api/main.py"]', "", "1", ""),
        ("facts.identity", "lost", '["npm", "zod"]', "", "1", ""),
        ("facts.identity", "added", '["npm", "yup"]', "", "1", ""),
        ("premap.packages", "lost", '["npm", "zod", "package.json"]', "renovate", "1", "package-lock.json"),
        ("premap.packages", "added", '["npm", "yup", "package.json"]', "mercury-manifests", "1", ""),
        ("premap.packages", "unattributed", '["npm", "react", "package.json"]', "", "1", ""),
        ("premap.packages", "moved", "", "renovate > mercury-manifests", "2", ""),
        ("installed", "lost", '["tsc", "node@20.19.5"]', "", "1", ""),
        ("installed", "added", '["tsc", "node@18.20.8"]', "", "1", ""),
    ]


@pytest.mark.parametrize("change", ["twice", "short", "phase"])
def test_another_register_is_refused(campaign, change):
    campaign()
    lines = campaign.register.read_text(encoding="utf-8-sig").splitlines()
    edited = {
        "twice": [*lines[:-1], lines[-2]],
        "short": lines[:-1],
        "phase": [lines[0], lines[1].replace("A,", "B,", 1), *lines[2:]],
    }[change]
    campaign.register.write_text("\n".join(edited) + "\n", encoding="utf-8-sig")
    with pytest.raises(collect.Untrusted):
        collect.register(campaign.register)


def test_the_figures_are_those_published_for_the_historical_pairs():
    """The same arithmetic on the committed `timing.csv` gives the README's numbers, for each runner and in all."""
    with (Path(collect.__file__).with_name("timing.csv")).open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    whole = collect.figures(rows)
    assert (whole["pairs"], whole["reference_s"], whole["candidate_s"], whole["saving_percent"]) == (
        254,
        77164.402,
        56535.803,
        26.7,
    )
    assert (whole["reference_median"], whole["candidate_median"]) == (257.014, 176.402)
    assert (whole["reference_p95"], whole["candidate_p95"]) == (777.844, 690.808)
    same = collect.figures([row for row in rows if row["comparable"] == "1"])
    assert (same["pairs"], same["reference_s"], same["candidate_s"]) == (205, 53724.738, 38350.123)
    assert (same["saving_percent"]) == 28.6
    runners = {
        name: collect.figures([row for row in rows if row["runner"] == name])
        for name in ("aws-serial", "aws-parallel", "github-windows")
    }
    assert {name: (one["pairs"], one["saving_percent"], one["faster"]) for name, one in runners.items()} == {
        "aws-serial": (151, 27.5, 150),
        "aws-parallel": (62, 27.4, 60),
        "github-windows": (41, 24.0, 41),
    }


def test_the_records_of_the_historical_driver_are_read_against_their_own_pins(campaign):
    """They have no state or class: the class comes from the published rule, here with a source that failed."""
    side = {"mode": "github", "slot": "7", "stack": 1.0, "errors": {}, "partial": {}, "partial_installs": [], "ran": []}
    side["reader"] = 2.0
    old = {**side, "s": 9.0, "modules": 8.0, "ran": ["renovate"]}
    new = {**side, "s": 6.0, "modules": 5.0}

    def edit(pairs):
        for name in list(pairs):
            case = name.removeprefix("run-1/").removesuffix(".log")
            pairs[name] = {"case": case, "commit": commit(case), "order": "ab", "pins": revisions.HISTORICAL}
            pairs[name].update(before=copy.deepcopy(old), after=copy.deepcopy(new))
        pairs["run-1/a-shop-3.log"]["after"]["errors"] = {"gradle": "failed"}

    code, summary, _ = campaign(edit, "--historical")
    assert code == 0 and (summary["complete"], summary["comparable_pairs"]["pairs"]) == (254, 253)
    assert campaign(edit)[1]["complete"] == 0  # against the candidate's pins they are another comparison
