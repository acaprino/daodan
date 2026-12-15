"""Daodan's secret rules: what the pinned Secretlint looks for, joined from Secretlint, Betterleaks and Daodan's own.

The register `data/secret-rules.json` (schema `daodan/secret-rules/v2`, kept by hand) says which:
- `secretlint`: the ids of Secretlint's built-in presets and rules, as its configuration names them;
- `betterleaks`: every rule of Betterleaks's catalogue (`config/betterleaks.toml` at `VERSION`, MIT) that `convert`
  writes, but those under `except`, each with the measured harm that keeps it out (the owner's decision of
  15 December 2026: every rule enters, since a project can be any project; a rule stays out only for a harm measured
  in `benchmarks/secret-detection`, never because the corpus holds none of its secrets). A rule Betterleaks itself
  never reports (`skipReport`: a part of another rule, such as a client id or a domain) is no secret and is not taken;
- `patterns`: Daodan's own, as entries of the options of Secretlint's `@secretlint/secretlint-rule-pattern`.
`build` reads the catalogue at `VERSION`, checked by `SHA256` and read as data (nothing of Betterleaks is installed or
run), writes each rule with `convert`, and writes `daodan/data/secretlintrc.json` (`CONFIG`), the configuration
`daodan.core.secret_mask` hands to Secretlint, with the catalogue it was written from under `betterleaks` (Secretlint
ignores a key it does not know): one engine runs all three, and one mask covers what they find.

`convert`: Secretlint's pattern rule reads a JavaScript expression and masks its whole match; Betterleaks reads RE2 and
keeps the secret in a group. A rule is written only in two forms:
- a token rule made by Betterleaks's `GenerateUniqueTokenRegex` (`cmd/generate/config/utils/generate.go`: `\\b(` token
  `)(?:\\\\?['"\\x60]|[\\s;]|\\\\[nr]|$)`), written `\\b(?:` token `)(?=` the same alternatives `)` so the match is the
  token alone;
- an expression without a capturing group, whose match is the secret.
A leading `(?i)` becomes the flag `i`, and the rule's `keywords` go with it: the pattern rule, like Betterleaks, runs an
entry only where one of them is (Secretlint 14.1.0 reads them per file, Betterleaks per fragment of up to 125 kB, and
Secretlint's documentation says per match). Secretlint folds only ASCII letters, Betterleaks also the Unicode letters
that fold to one (`internal/ahocorasick`): a keyword written with U+212A in a file is found by Betterleaks alone. Any
other rule is refused, with its reason. Python's parser (`re`) counts the capturing groups and refuses what is not one
expression; `DIALECT` refuses the RE2 constructs JavaScript reads otherwise or not at all. Secretlint compiles every
expression with the flags `ug` (`DEFAULT_FLAGS` of `@textlint/regexp-string-matcher`), stricter than Python (an
escaped `-` or `:`, a lone `]` or `{`): whether each rule `convert` writes compiles there is told by the pinned
Secretlint itself, in the measure and in `test_the_real_secretlint_compiles_every_rule_convert_writes`, and one it
refuses is under `except`. Read the same way except: JavaScript's `\\s` also takes the vertical tab and the Unicode
spaces, so after a token Secretlint accepts a no-break space where Betterleaks does not; its `.` does not take `\\r`,
U+2028 or U+2029; and with `iu`, `\\w`, `\\b` and a class take U+017F and U+212A as `s` and `k`. Not written: a rule's
`filter` (entropy, placeholders and paths, as Expr programs the pattern rule cannot run), the catalogue's `prefilter`
and `filter`, a rule's `path`, `components` and `validate` (a request that carries the secret to its provider): a
filter only takes findings away, so without it a rule masks more, never less; the measure counts what that costs.

Evaluated: running Betterleaks beside Secretlint (a second engine and a second mask for each text; rejected, one
engine masks); translating every RE2 expression to JavaScript (a hand-written translator of a regex dialect; the two
forms above need none); reading the expression with tree-sitter's `regex` grammar, in the pinned pack (its loader is
`daodan.core`'s, which this package does not import, and what `u` refuses is still told by the engine that compiles);
`regress`, an ECMAScript engine for Python (a new dependency for what the pinned Secretlint already tells); committing
the catalogue (it holds Google's sample keys, which secret scanners report); gitleaks 8.30.1, the catalogue
Betterleaks continues (its author declared it feature complete, with security fixes only).

    daodan secrets build [--toml FILE]     # FILE: betterleaks.toml already fetched, checked by SHA256; else downloaded
    daodan secrets check
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import tempfile
import tomllib
import warnings

DATA_DIR = Path(__file__).resolve().parent / "data"
PATH = DATA_DIR / "secret-rules.json"
SCHEMA = "daodan/secret-rules/v2"
CONFIG = Path(__file__).resolve().parents[1] / "data" / "secretlintrc.json"
VERSION = "1.10.1"
URL = f"https://raw.githubusercontent.com/betterleaks/betterleaks/v{VERSION}/config/betterleaks.toml"
SHA256 = "3489c5044d3a6e5abfd17a381e9de188b6f4fdee49f7f44bae89e2f8932464fa"
MAX_BYTES = 1024 * 1024  # upper bound on the downloaded catalogue (571 KB at 1.10.1)
SOURCE = "betterleaks"
PATTERN_RULE = "@secretlint/secretlint-rule-pattern"
CASE_INSENSITIVE = "(?i)"
TOKEN_HEAD = "\\b("  # Betterleaks's `secretPrefixUnique`
CLOSE = "\\\\?['\"\\x60]|[\\s;]|\\\\[nr]|$"  # the alternatives of Betterleaks's `secretSuffix`, `)(?:` CLOSE `)`
TOKEN_TAIL = f")(?:{CLOSE})"
# RE2 constructs (https://github.com/google/re2/wiki/Syntax) that JavaScript reads otherwise or not at all: POSIX
# classes (`[:alpha:]`, anywhere in a class), Unicode classes, `\z`, `\A`, `\C`, `\Q…\E`, `\x{…}`, named groups, and flag
# groups (a leading `(?i)` is taken first).
DIALECT = ("[:", "\\p", "\\P", "\\z", "\\A", "\\C", "\\Q", "\\x{", "(?P", "(?<", "(?i", "(?m", "(?s", "(?U", "(?-")


def load(path: Path | None = None) -> dict:
    """The register, refused when its schema is not `SCHEMA`."""
    target = PATH if path is None else path
    data = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("schema") != SCHEMA:
        raise ValueError(f"{target.name}: schema is not {SCHEMA}")
    return data


def _groups(expression: str) -> int | str:
    """The capturing groups of `expression` by Python's parser, or why it does not read it as one expression."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error")  # a set Python will read otherwise (`[[`, `--`, `&&`) is refused too
            return re.compile(expression).groups
    except (re.error, FutureWarning) as error:
        return f"not one expression both engines read: {error}"


def convert(rule: dict) -> dict | str:
    """The entry of Secretlint's pattern rule for one rule of Betterleaks's catalogue, or why it has none."""
    expression = rule.get("regex")
    if not isinstance(expression, str) or not expression:
        return "no expression: a rule on file paths"
    flags = ""
    if expression.startswith(CASE_INSENSITIVE):
        flags, expression = "i", expression[len(CASE_INSENSITIVE):]
    dialect = [construct for construct in DIALECT if construct in expression]
    if dialect:
        return f"RE2 reads `{dialect[0]}` otherwise than JavaScript"
    if expression.startswith(TOKEN_HEAD) and expression.endswith(TOKEN_TAIL):
        token = expression[len(TOKEN_HEAD):-len(TOKEN_TAIL)]
        groups = _groups(token)
        if isinstance(groups, str):
            return groups
        body = f"\\b(?:{token})(?={CLOSE})"
    else:
        groups = _groups(expression)
        if isinstance(groups, str):
            return groups
        if groups:
            return "the secret is a group inside a wider match, and Secretlint's pattern rule masks the whole match"
        body = expression
    entry = {"name": f"{SOURCE}:{rule['id']}", "patterns": [f"/{body}/{flags}"]}
    if rule.get("keywords"):  # without them Secretlint finds keywords in the expression, as for every pattern
        entry["keywords"] = list(rule["keywords"])
    return entry


def catalogue(toml: Path | None = None) -> dict:
    """Betterleaks's catalogue at `VERSION`: `toml` when given, else downloaded; checked by `SHA256` either way."""
    with tempfile.TemporaryDirectory() as folder:
        if toml is None:
            from daodan.formats import catalog  # its HTTPS-only, size-capped, sha256-checked download
            toml = catalog._download(URL, Path(folder) / "betterleaks.toml", sha256=SHA256, max_bytes=MAX_BYTES)
        data = toml.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError(f"{toml}: not Betterleaks {VERSION}'s config/betterleaks.toml (sha256 differs)")
    return tomllib.loads(data.decode("utf-8"))


def entries(register: dict, rules: list[dict]) -> list[dict]:
    """The entries of the catalogue's `rules`, in its order: each one `convert` writes, but those the register leaves
    out and those Betterleaks never reports (`skipReport`)."""
    left_out = register[SOURCE]["except"]
    unknown = sorted(set(left_out) - {rule.get("id") for rule in rules})
    if unknown:
        raise ValueError(f"Betterleaks {VERSION} has no rule {unknown[0]}")
    written = []
    for rule in rules:
        if rule.get("skipReport") or rule.get("id") in left_out:
            continue
        entry = convert(rule)
        if isinstance(entry, dict):
            written.append(entry)
    return written


def configuration(register: dict, taken: list[dict]) -> dict:
    """Secretlint's configuration for `register`, with `taken`, the entries of its Betterleaks rules."""
    patterns = [*taken, *register["patterns"]]
    written = [{"id": rule_id} for rule_id in register["secretlint"]]
    if patterns:
        written.append({"id": PATTERN_RULE, "options": {"patterns": patterns}})
    return {SOURCE: {"version": VERSION, "url": URL, "sha256": SHA256, "rules": len(taken)}, "rules": written}


def build(toml: Path | None = None) -> Path:
    """Write `CONFIG` from the register and Betterleaks's catalogue."""
    register = load()
    CONFIG.write_text(json.dumps(configuration(register, entries(register, catalogue(toml)["rules"])), indent=4) + "\n",
                      encoding="utf-8")
    return CONFIG


def _strings(value: object, ascii_only: bool = False) -> bool:
    """Whether `value` is a non-empty list of non-empty strings (ASCII ones with `ascii_only`)."""
    return (isinstance(value, list) and bool(value)
            and all(isinstance(item, str) and item and (item.isascii() or not ascii_only) for item in value))


def _written_rules(written: dict, left_out: dict) -> list[dict] | None:
    """The Betterleaks entries of the pattern rule in `written` (its first ones, `betterleaks.rules` of them) with only
    `name`, `patterns` and `keywords`, as written; None when `written` has no such entries, or one that is left out or
    that Secretlint refuses to load (no pattern, keywords that are not a list of non-empty ASCII strings)."""
    try:
        count = written[SOURCE]["rules"]
        if not count:
            return []
        [rule] = [rule for rule in written["rules"] if isinstance(rule, dict) and rule.get("id") == PATTERN_RULE]
        found = rule["options"]["patterns"][:count]
        taken = [{key: entry[key] for key in ("name", "patterns", "keywords") if key in entry} for entry in found]
    except (KeyError, TypeError, ValueError):
        return None
    prefix = f"{SOURCE}:"
    if len(taken) != count or not all(
            isinstance(entry.get("name"), str) and entry["name"].startswith(prefix)
            and entry["name"][len(prefix):] not in left_out and _strings(entry.get("patterns"))
            and ("keywords" not in entry or _strings(entry["keywords"], ascii_only=True)) for entry in taken):
        return None
    return taken


def check() -> list[str]:
    """Where `CONFIG` is not what `build` writes from the register, without the network: all of it (rules, their
    order and keys, Daodan's own patterns, the catalogue it was written from) but which Betterleaks rules it holds and
    their expressions and keywords, which only the catalogue gives (`test_the_real_secretlint_compiles_every_rule_convert_writes`
    compares those). An empty list when it holds."""
    try:
        register = load()
        written = json.loads(CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        return [f"{PATH.name} or {CONFIG.name}: {error}"]
    problems = []
    for key, kind in (("secretlint", str), ("patterns", dict)):
        value = register.get(key)
        if not isinstance(value, list) or not all(isinstance(item, kind) and item for item in value):
            problems.append(f"{PATH.name}: `{key}` must be a list of {kind.__name__}")
    left_out = register.get(SOURCE, {}).get("except") if isinstance(register.get(SOURCE), dict) else None
    if not isinstance(left_out, dict) or not all(isinstance(reason, str) and reason for reason in left_out.values()):
        problems.append(f"{PATH.name}: `{SOURCE}` must hold `except`, each rule id with the harm that keeps it out")
    if problems:
        return problems
    if not register["secretlint"]:
        problems.append(f"{PATH.name}: `secretlint` names no rule")
    taken = _written_rules(written, left_out) if isinstance(written, dict) else None
    if taken is None or configuration(register, taken) != written:
        problems.append(f"{CONFIG.name} is not what `daodan secrets build` writes from {PATH.name} and Betterleaks "
                        f"{VERSION}: run it")
    return problems
