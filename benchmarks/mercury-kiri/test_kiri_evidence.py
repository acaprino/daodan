"""The comparison of the historical pairs on one invented shop: what it published before `candidate.py` shared it.

python -B -m pytest benchmarks/mercury-kiri/test_kiri_evidence.py -q
"""

from __future__ import annotations

import collections
import csv
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kiri_evidence as evidence  # noqa: E402


def side(version, readers, packages, toolchains):
    """What `read_arm` gives of a finished side."""
    library = {"ecosystem": "npm", "name": "react", "version": "18.3.1", "path": "package.json"}
    return {
        "meta": {
            "mode": "github",
            "slot": "42",
            "seconds": 9.5,
            "steps": {"recognize_stack": 1.0, "find_modules": 8.0},
            "started": "2027-01-01T09:00:00+00:00",
            "network": [{"host": "registry.npmjs.org", "port": "443", "answer": "once"}],
            "sources": {**readers, "npm": {"state": "ran", "seconds": 4.0}},
            "commit": "1" * 40,
            "kiri": "0.3.2",
            "analyzer": f"1.27.6-daodan.{version}",
        },
        "inventory": {
            "header": ["daodan/snapshot/v1", "/shop", ".", {}],
            "files": {"package.json": ["1", "JSON"], "go.mod": ["2", None]},
        },
        "stack": {"found": ["nodejs", "react"], "digest": "d" * 64},
        "modules": {"modules": [{"id": "shop", "kind": "npm", "name": "shop", "provenance": "build"}]},
        "premap": {
            "packages": [
                {"ecosystem": ecosystem, "name": name, "version": wanted, "declared_in": where, "used_in": ["."]}
                for ecosystem, name, wanted, where in packages
            ],
            "toolchains": [
                {"tool": tool, "version": wanted, "declared_in": where} for tool, wanted, where in toolchains
            ],
            "starts": [{"root": ".", "runner": "npm", "declared_in": "package.json", "argv": ["npm", "run", "secret"]}],
            "node_installations": [
                {
                    "root": ".",
                    "partial": True,
                    "installed": [{"name": "react", "version": "18.3.1", "location": "node_modules/react"}],
                }
            ],
            "gaps": [{"kind": "model_partial", "source": next(iter(readers))}],
        },
        "technologies": {"units": [{"kind": "npm", "name": "shop", "id": "shop", "resolved_libraries": [library]}]},
    }


def pair():
    react, money = ("npm", "react", "^18.2.0", "package.json#L4"), ("go", "example.com/money", "v1.2.0", "go.mod#L5")
    return (
        side("35", {"renovate": {"state": "ran", "seconds": 2.5}}, [react, money], [("go", "1.22", "go.mod#L3")]),
        side("44", {"mercury-ci": {"state": "ran", "seconds": 0.5}}, [react], []),
    )


EXPECTED = {
    "case": "shop",
    "evidence": {
        "reclassified": [],
        "identity": [["go", "example.com/money", "go.mod", "v1.2.0", []]],
        "toolchains": [["go", "1.22", "go.mod"]],
    },
    "resolved_evidence": [],
    "commit": "1" * 40,
    "digest": "d" * 64,
    "after_digest": "d" * 64,
    "inventory_changes": {},
    "before": {
        "mode": "github",
        "slot": "42",
        "started": "2027-01-01T09:00:00+00:00",
        "s": 9.5,
        "stack": 1.0,
        "modules": 8.0,
        "reader": 2.5,
        "errors": {},
        "partial": {"model_partial renovate": 1},
        "answers": 1,
        "gaps": {"model_partial": 1},
        "partial_installs": ["."],
        "ran": ["renovate"],
        "rss_kib": None,
        "bytes": None,
    },
    "after": {
        "mode": "github",
        "slot": "42",
        "started": "2027-01-01T09:00:00+00:00",
        "s": 9.5,
        "stack": 1.0,
        "modules": 8.0,
        "reader": 0.5,
        "errors": {},
        "partial": {"model_partial mercury-ci": 1},
        "answers": 1,
        "gaps": {"model_partial": 1},
        "partial_installs": ["."],
        "ran": ["mercury-ci"],
        "rss_kib": None,
        "bytes": None,
    },
    "totals": {
        "identity": [2, 1, 1, 0],
        "modules": [1, 1, 0, 0],
        "npm_installed": [1, 1, 0, 0],
        "package_detail": [2, 1, 1, 0],
        "request": [2, 1, 1, 0],
        "resolved_libraries": [1, 1, 0, 0],
        "resolved_libraries_detail": [1, 1, 0, 0],
        "resolved_libraries_id": [1, 1, 0, 0],
        "site": [2, 1, 1, 0],
        "starts": [1, 1, 0, 0],
        "technology": [2, 2, 0, 0],
        "toolchains": [1, 0, 1, 0],
        "use": [2, 1, 1, 0],
    },
    "changes": {
        "identity": {"lost": [("go", "example.com/money")], "added": []},
        "request": {"lost": [("go", "example.com/money", "go.mod", "v1.2.0")], "added": []},
        "toolchains": {"lost": [("go", "1.22", "go.mod")], "added": []},
    },
}


def test_a_historical_pair_gives_the_record_it_always_gave():
    """The expected record is the output of the comparison as it was at 37b49904, before it was shared. What it says of
    npm came later: `test_npm_evidence.py` reads it."""
    record = evidence.compare("shop", *pair())
    assert record.pop("npm").keys() == {"a", "b"} and record == EXPECTED


@pytest.mark.parametrize(
    "change, cause",
    [
        (lambda b: b["meta"].update(analyzer="1.27.6-daodan.43"), None),
        (lambda b: b["meta"].update(kiri="0.4.0"), None),
        (lambda b: b["meta"].update(commit="2" * 40), None),
        (lambda b: (b["stack"].update(digest="e" * 64), b["inventory"]["header"].append("more")), "different scope"),
        (
            lambda b: (b["stack"].update(digest="e" * 64), b["inventory"]["files"].update({"go.mod": ["3", None]})),
            "changed",
        ),
    ],
)
def test_the_historical_comparison_refuses_another_pair(change, cause):
    a, b = pair()
    change(b)
    with pytest.raises(AssertionError, match=cause):
        evidence.compare("shop", a, b)


@pytest.mark.parametrize(
    "text, published",
    [
        ("setup failed", "setup failed"),
        ("maven setup failed: hunter2", "… setup failed …"),
        ("setup failed: setup failed!", "setup failed: setup failed!"),
        ("presetup failed", ""),
        ("setup failed2", ""),
        ("hunter2", ""),
        ("", ""),
    ],
)
def test_an_error_is_published_in_whole_words_of_daodan_alone(text, published):
    assert evidence.told(text, {"setup failed"}) == published


def outlines(before=None, after=None):
    """The two outlines of a pair, each with the changes given."""

    def one(reader, changes):
        return {"errors": {}, "partial": {}, "partial_installs": [], "ran": [reader], **(changes or {})}

    return one("renovate", before), one("mercury-ci", after)


@pytest.mark.parametrize(
    "before, after, kind, reasons",
    [
        ({}, {"ran": []}, "comparable", []),  # a project that declares nothing for the new readers
        ({"partial": {"model_partial renovate": 4}}, {}, "comparable", []),  # not a failure that changes the work
        # the same failure, stated by the reader that took the other's place
        ({"partial": {"model_failed renovate": 2}}, {"partial": {"model_failed mercury-ci": 2}}, "comparable", []),
        (
            {"partial": {"model_failed cargo": 1}},
            {"partial": {"model_failed cargo": 2}},
            "different_outcomes",
            ["model_failed cargo: 1 / 2"],
        ),
        ({}, {"partial_installs": ["web"]}, "different_outcomes", ["partial installs: 0 / 1"]),
        ({"ran": []}, {}, "source_missing", ["a: renovate absent"]),
        ({"ran": [], "errors": {"renovate": "failed"}}, {}, "source_missing", ["a: renovate failed"]),
        (
            {"partial": {"model_failed go": 1}},
            {"errors": {"gradle": "unavailable"}},
            "source_missing",
            ["b: gradle unavailable"],
        ),
    ],
)
def test_the_class_of_a_pair_says_why_its_times_cannot_be_compared(before, after, kind, reasons):
    assert evidence.outcome(*outlines(before, after)) == (kind, reasons)


def test_the_rule_gives_the_published_subset():
    """`outcomes.csv` has what the rule reads of each of the 254 pairs, `timing.csv` the subset that was published."""

    def table(name):
        with Path(evidence.__file__).with_name(name).open(encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))

    published = {row["case"]: row["comparable"] == "1" for row in table("timing.csv")}
    pairs = {case: outlines() for case in published}
    for row in table("outcomes.csv"):
        for side, count in zip(pairs[row["case"]], (int(row["old"]), int(row["mercury"])), strict=True):
            if count and row["kind"] == "partial_install":
                side["partial_installs"].append(row["source"])
            elif count and row["kind"] in evidence.MAJOR:
                side["partial"][f"{row['kind']} {row['source']}"] = count
            elif count:
                side["errors"][row["source"]] = row["kind"]
    classes = {case: evidence.outcome(*pair)[0] for case, pair in pairs.items()}
    assert collections.Counter(classes.values()) == {"comparable": 205, "different_outcomes": 38, "source_missing": 11}
    assert {case: kind == "comparable" for case, kind in classes.items()} == published
