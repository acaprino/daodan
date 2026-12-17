"""Daodan's engine for the secret rules (`daodan.secrets.engine`) and the RE2 writer it reads them with
(`translate.re2`)."""
from __future__ import annotations

import pytest

from daodan.secrets import engine as engine_module, translate
from daodan.secrets.engine import Engine, Refused, Rule


@pytest.mark.parametrize("expression, dialect, written, take, text, secret", [
    # Rust's `x` (Kingfisher's): spaces and comments go, the groups and their names stay
    ("(?xi) \\b api [._-]? key \\s* = \\s* (?P<TOKEN> [a-z0-9]{32} ) # the key", "re2",
     "(?i)\\bapi[._\\-]?key[\\t\\n\\f\\r ]*=[\\t\\n\\f\\r ]*(?P<TOKEN>[a-z0-9]{32})", "TOKEN",
     "API_KEY = " + "a1" * 16, "a1" * 16),
    # regexp2's `Multiline` (Titus's): `^` and `$` end a line; under `x` a space inside a class is a member
    ("(?x) ^ k [ =] (\\w{9}) $", "regexp2", "(?m:^)k[ =]([0-9A-Za-z_]{9})(?m:$)", 1, "x\nk abcdefghi\ny",
     "abcdefghi"),
    # RE2 counts a repetition to 1000: a longer one is written open, and matches more, never less
    ("t=([a-z]{8,2400})", "re2", "t=([a-z]{8,})", 1, "t=abcdefgh", "abcdefgh"),
])
def test_a_catalogue_expression_is_written_in_re2_with_its_groups(expression, dialect, written, take, text, secret):
    assert translate.re2(expression, dialect) == written
    [found] = Engine([Rule("t:r", written, take)]).findings(text)
    assert text[found.start:found.end] == secret


@pytest.mark.parametrize("expression, take, text, secret", [
    # Betterleaks: the first group that matched with some text, here in the second alternative
    (r"(?:a=(\w+)|b=(\w+))", "first", "b=hello", "hello"),
    (r"key=\w+", "first", "key=abc", "key=abc"),  # no group: the whole match
    (r"(\w+):(?P<pw>\w+)@", "pw", "user:hunter2@host", "hunter2"),
    (r"(\w+):(\w+)@", 2, "user:hunter2@host", "hunter2"),
    # Titus's `SecretCapture`: the group named `token` in any case, else the only named one, else the second of the
    # groups that matched, else the first
    (r"(?P<user>\w+):(?P<Token>\w+)@", "participating", "user:t0ken@", "t0ken"),
    (r"(\w+)=(?P<value>\w+)", "participating", "name=v4lue", "v4lue"),
    (r"(u=\w+;)?p=(\w+)(;\w+)?", "participating", "p=s3cret;x", ";x"),
    (r"(u=\w+;)?p=(\w+)", "participating", "p=s3cret", "s3cret"),
    # a class that lets the secret wrap over lines takes the line break after it: the secret ends before the break
    (r"k=([a-z\r\n]{8,})", 1, "k=abcd\nefgh\r\n", "abcd\nefgh"),
])
def test_the_secret_is_the_group_its_tool_takes(expression, take, text, secret):
    [found] = Engine([Rule("t:r", expression, take)]).findings(text)
    assert text[found.start:found.end] == secret


def test_a_rule_runs_where_its_keywords_and_its_path_say_and_offsets_count_characters():
    engine = Engine([Rule("t:key", r"key=(\w{5})", keywords=("KEY",)), Rule("t:any", r"tok_(\w{4})"),
                     Rule("t:env", r"pw=(\w+)", path=r"\.env$")])
    text = "é·ü Key=abcde tok_wxyz pw=s3cret"
    assert [(found.rule, text[found.start:found.end]) for found in engine.findings(text, "app/.env")] == [
        ("t:any", "wxyz"), ("t:env", "s3cret")]  # `Key=` is no `key=`, the keyword is matched in any case only
    assert [found.rule for found in engine.findings("key=abcde pw=s3cret", "main.py")] == ["t:key"]
    assert engine.findings("tok_ab") == []


@pytest.mark.parametrize("rule, reason", [
    (Rule("t:look", r"(?<=key=)\w+"), "RE2 does not read it"),
    (Rule("t:group", r"key=(\w+)", "secret"), "no group secret"),
    (Rule("t:number", r"key=(\w+)", 2), "no group 2"),
])
def test_a_rule_the_engine_cannot_run_is_refused_with_its_reason(rule, reason):
    with pytest.raises(Refused, match=reason):
        Engine([rule])
    if rule.name == "t:look":
        with pytest.raises(translate.Refused, match="lookaround"):
            translate.re2(rule.expression)


@pytest.mark.parametrize("text", [
    "x" * 7 + "API_KEY" + "y" * 7,  # a keyword across pieces
    "\u212aey=1 api_\u212aEY",  # the Kelvin sign lowers to `k`
    "\u0130api_key \u0130",  # `İ` lowers to two characters
    "\u03a3API_KEY \u03a3\u03a3 api_key\u03a3 token",  # `Σ` lowers by the characters around it: the text whole
    "\u00e9" * 9 + "TOKEN" + "\U0001F600" * 9,
    "",
])
def test_the_keywords_are_found_piece_by_piece_as_in_the_whole_text(monkeypatch, text):
    """Rule 29 of the benchmark: the prefilter lowers and reads a text a piece at a time, and finds the rules that the
    whole text lowered finds."""
    scanner = Engine([Rule(f"t:{word}", word, keywords=(word,)) for word in ("api_key", "key", "token", "ey=1")])
    whole = {scanner.rules[index].rule.name for _end, found in scanner._keywords.iter(text.lower()) for index in found}
    for piece in (1, 2, 3, 5, 1 << 20):
        monkeypatch.setattr(engine_module, "PIECE", piece)
        assert {compiled.rule.name for compiled in scanner._candidates(text, "a.txt")} == whole


def test_many_keywords_on_a_single_line_preserve_all_matches_and_next_line():
    text = ("key=" * 10000) + "key=AB12\nkey=CD34"
    scanner = Engine([Rule("fixture.key", r"key=([A-Z0-9]{4})", take=1, keywords=("key=",), line=True)])
    assert [text[f.start:f.end] for f in scanner.findings(text)] == ["AB12", "CD34"]


def test_a_check_that_cannot_decide_keeps_the_match_masked(monkeypatch):
    """A check that raises (Python's `json` refuses a value nested deeper than its recursion limit, which
    JavaScript's `JSON.parse` reads) neither drops the secret nor escapes the engine."""
    from daodan.secrets import checks

    def undecided(match):
        raise RecursionError("too deep")

    monkeypatch.setitem(checks.CHECKS, "fixture_undecided", undecided)
    scanner = Engine([Rule("t:key", r"key=(\w{8})", 1, check="fixture_undecided")])
    assert [(f.start, f.end) for f in scanner.findings("key=abcd1234")] == [(4, 12)]


@pytest.mark.parametrize("check, line", [
    # base64 of a JSON object nested 50000 times: Secretlint's `1password` and `sentry` checks parse it
    ("onepassword", lambda b64: "OP_TOKEN=" + "op" + "s_" + b64('{"a":' + "[" * 50000 + "]" * 50000 + "}") + "\n"),
    ("sentry_organization", lambda b64: "SENTRY=" + "sntr" + "ys_" + b64("[" * 50000) + "_" + "a1B2c3D4e5" * 4 + "a1B\n"),
])
def test_a_deeply_nested_payload_is_masked_not_a_crash(check, line):
    import base64

    from daodan.secrets import catalog

    text = line(lambda value: base64.b64encode(value.encode()).decode())
    found = catalog.scanner().findings(text, ".env")
    assert (text.index("=") + 1, len(text) - 1) in {(f.start, f.end) for f in found}  # the whole token


def test_a_rule_of_lines_without_keywords_is_refused():
    with pytest.raises(Refused, match="needs keywords"):
        Engine([Rule("t:line", r"key=(\w+)", 1, line=True)])
