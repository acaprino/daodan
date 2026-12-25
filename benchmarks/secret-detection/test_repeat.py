"""Checks on saved counts and synthetic findings. No project fetch and no live secrets."""
from collections import Counter

import repeat


def test_replaying_the_original_findings_preserves_every_group():
    cases = repeat.reference()
    assert len(cases) == 80
    assert sum(case["files"] for case in cases.values()) == 98177
    totals = Counter()
    for case in cases.values():
        score = repeat.score(case["groups"], case["findings"]["daodan"])
        assert score["outside"] == 0
        for label, counts in score["by_label"].items():
            assert not counts["gained"] and not counts["lost"]
            totals[label] += sum(counts.values())
    assert totals == {"provider_token": 40, "chosen_secret": 116, "placeholder": 137, "not_secret": 159}


def test_one_gain_for_a_repeated_value_and_a_loss_cannot_cancel_out():
    groups = [
        {"members": [("a", 1, "x"), ("b", 2, "x")], "label": "chosen_secret", "scanners": []},
        {"members": [("c", 1, "y")], "label": "chosen_secret", "scanners": ["daodan"]},
        {"members": [("d", 3, "z")], "label": "not_secret", "scanners": []},
    ]
    findings = [{"file": "a", "line": 1, "sha256": "new-span", "length": 1},
                {"file": "another", "line": 3, "sha256": "x", "length": 1},
                {"file": "d", "line": 3, "sha256": "changed", "length": 1}]
    assert repeat.score(groups, findings) == {
        "by_label": {"chosen_secret": {"gained": 1, "lost": 1}, "not_secret": {"gained": 1}},
        "outside": 0,
    }


def test_empty_store_values_cannot_match_an_unrelated_file():
    groups = [{"members": [("a", 0, "empty")], "label": "provider_token", "scanners": ["gitleaks"]}]
    finding = {"file": "b", "line": 0, "sha256": "empty", "length": 0}
    assert repeat.score(groups, [finding]) == {"by_label": {"provider_token": {"missed": 1}}, "outside": 1}
    finding["file"] = "a"
    assert repeat.score(groups, [finding]) == {"by_label": {"provider_token": {"gained": 1}}, "outside": 0}
