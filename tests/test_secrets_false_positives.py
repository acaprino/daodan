"""False positives: what Daodan's engine must not mask (rule 22 of `benchmarks/secret-detection/README.md`).

    python -B -m pytest -q -p no:cacheprovider tests/test_secrets_false_positives.py

- placeholders: Betterleaks's catalogue filter, read from its catalogue and run on every rule's secret
  (`engine.Placeholders`, `patterns._placeholders`; the owner's decision of 16 December 2026, «Solo i segnaposto»);
- the catalogues' own negative examples (Kingfisher's and Titus's `negative_examples`, Betterleaks's tests that expect
  no finding): what the engine masks in them is the list `benchmarks/secret-detection/results/false-positives.json`
  holds, each with its cause, and a change of that list fails here. That test downloads the catalogues, so it runs on
  Modal.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
from pathlib import Path

import pytest

from daodan.secrets import engine, patterns

HERE = Path(__file__).resolve().parents[1] / "benchmarks" / "secret-detection"
_spec = importlib.util.spec_from_file_location("false_positives", HERE / "false_positives.py")
false_positives = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(false_positives)

FILTER = '''(matchesAny(finding["secret"], [
  `^\\$(?:[A-Z_]+|[a-z_]+)$`,
  `^\\${(?:[A-Z_]+|[a-z_]+)}$`,
  `^\\{\\{[ \\t]*[\\w ().|]+[ \\t]*}}$`,
  `^(?i:x+|\\*+)$`
]) || containsAny(finding["secret"], [
  "abcdefghijklmnopqrstuvwxyz"
]))'''


def test_scoped_negatives_exercise_the_rule_and_never_report_the_value():
    false_positives.check_settings([("fixture", "reference", "POSTGRES_PASSWORD=${DB_PASSWORD}")])
    value = hashlib.sha256(b"synthetic configuration example").hexdigest()
    with pytest.raises(ValueError, match="fixture:literal under .env") as refused:
        false_positives.check_settings([("fixture", "literal", "POSTGRES_PASSWORD=" + value)])
    assert value not in str(refused.value)


def _catalogue(program: str) -> bytes:
    return ("filter = '''" + program + "'''\n").encode("utf-8")


@pytest.fixture(scope="module")
def scanner():
    return patterns.scanner()


def test_the_placeholders_are_read_from_betterleaks_s_filter_as_it_writes_them():
    assert patterns._placeholders(_catalogue(FILTER)) == {
        "matches": ["^\\$(?:[A-Z_]+|[a-z_]+)$", "^\\${(?:[A-Z_]+|[a-z_]+)}$", "^\\{\\{[ \\t]*[\\w ().|]+[ \\t]*}}$",
                    "^(?i:x+|\\*+)$"],
        "contains": ["abcdefghijklmnopqrstuvwxyz"]}


@pytest.mark.parametrize("program", [
    'matchesAny(finding["secret"], [`a`]) && containsAny(finding["secret"], ["b"])',  # not an `||`
    'matchesAny(finding["match"], [`a`]) || containsAny(finding["secret"], ["b"])',  # not the secret
    'entropy(finding["secret"]) < 3 || containsAny(finding["secret"], ["b"])',  # another call
    'matchesAny(finding["secret"], [`a${b}`]) || containsAny(finding["secret"], ["b"])',  # not a plain string
    'matchesAny(finding["secret"], [`a`]) || containsAny(finding["secret"], ["\\u0062"])',  # an escape
    'matchesAny(finding["secret"], [`a`]) || containsAny(finding["secret"], ["b"]) || x',  # more than the two
])
def test_a_filter_of_another_form_is_refused_so_that_it_is_read_again(program):
    with pytest.raises(ValueError, match="read it again"):
        patterns._placeholders(_catalogue(program))


def test_a_placeholder_is_no_finding_whichever_rule_finds_it():
    rule = engine.Rule("t:value", r"value=(\S+)", take=1, keywords=("value=",))
    found = engine.Placeholders(**{key: tuple(value) for key, value in patterns._placeholders(_catalogue(FILTER)).items()})
    scanner = engine.Engine([rule], found)
    texts = ["value=$DB_PASSWORD", "value=${DB_PASSWORD}", "value={{db.password}}", "value=XXXX",
             "value=A" + "bcdefghijklmnopqrstuvwxyz" + "1"]  # the words: case ignored
    assert [scanner.findings(text) for text in texts] == [[]] * len(texts)
    chosen = hashlib.sha256(b"a value of a real shape").hexdigest()[:16]  # built, so no scanner reads a secret here
    text = "value=" + chosen
    assert [text[f.start:f.end] for f in scanner.findings(text)] == [chosen]
    assert [f.end - f.start for f in engine.Engine([rule]).findings("value=XXXX")] == [4]  # no placeholders given


def test_the_engine_uses_the_reviewed_placeholders(scanner):
    """The written ones: a variable and a run of one letter are left, a key is masked. `ghp_` and thirty-six `x`
    stays masked: Betterleaks drops it by its rule's entropy, which is no placeholder (and not run)."""
    key = "ghp_" + "".join(chr(ord("A") + (7 * n) % 26) + str(n % 10) for n in range(18))
    for text in ("HELPSCOUT_CLIENT_SECRET=" + "A" * 34, "DATABASE_URL=postgres://alice:$DB_PASSWORD@db/app"):
        assert scanner.findings(text, ".env") == [], text
    assert [f.rule for f in scanner.findings(f"GITHUB_TOKEN={key}", ".env")] != []
    assert scanner.findings("GITHUB_TOKEN=ghp_" + "x" * 36, ".env") != []


def test_betterleaks_tests_are_read_from_their_literals_and_the_built_ones_are_counted():
    """Betterleaks 2.0 writes a rule's examples as its tests (`rules/*.go`): those that expect no finding are its
    negatives, with the path a test gives; a test whose text the Go code builds is counted, not read."""
    source = b'''package rules
var _ = rulebuilder.Add(config.Rule{
    ID: "r",
    Tests: []config.RuleTest{
        rulebuilder.Match("tp", `key = "abc"`, "abc"),
        rulebuilder.NoMatch("fp", "ghp_xxxx"),
        rulebuilder.NoMatchComponent("part", `raw\\n`),
        rulebuilder.MatchComponent("part", "id=x", "x"),
        rulebuilder.NoMatch("built", "a" + "b"),
        pairOf("built", "c"),
        {Name: "file", Input: "esc\\"aped", Attributes: map[string]string{"path": "a/nx.json"},
            Expect: []config.ExpectedFinding{}},
        {Name: "two", Input: "k=v w=u", Expect: []config.ExpectedFinding{{Secret: "v"}, {Secret: "u"}}},
    },
})
var _ = helper("h", rulebuilder.NoMatch("fp", "s=1"), config.RuleTest{Input: "t=2", Expect: []config.ExpectedFinding{}})
'''
    read, built = false_positives._go_tests(source)
    assert sorted(read, key=repr) == sorted([
        ('key = "abc"', ["abc"], None), ("ghp_xxxx", [], None), ("raw\\n", [], None), ("id=x", ["x"], None),
        ('esc"aped', [], "a/nx.json"), ("k=v w=u", ["v", "u"], None), ("s=1", [], None), ("t=2", [], None)], key=repr)
    assert built == 2


@pytest.mark.skipif(not os.environ.get("MODAL_TASK_ID"), reason="downloads the catalogues: Modal (tests/modal_pytest.py)")
def test_what_the_engine_masks_in_the_catalogues_negative_examples_is_the_measured_list():
    """A new false positive, or one gone, fails until the benchmark is run again and its result read (rule 22)."""
    measured = false_positives.result([])
    assert measured == json.loads(false_positives.RESULT.read_text(encoding="utf-8"))
