"""Daodan's secret rules: what the pinned Secretlint looks for, joined from Secretlint, gitleaks and Daodan's own.

The register `data/secret-rules.json` (schema `daodan/secret-rules/v1`, kept by hand) names them:
- `secretlint`: the ids of Secretlint's built-in presets and rules, as its configuration names them;
- `gitleaks`: the ids of rules of gitleaks's catalogue (`config/gitleaks.toml` at `VERSION`, MIT), each entered by the
  measure of `benchmarks/secret-detection` («gitleaks's rules in Secretlint's engine»);
- `patterns`: Daodan's own, as entries of the options of Secretlint's `@secretlint/secretlint-rule-pattern`.
`build` reads the catalogue at `VERSION`, checked by `SHA256` and read as data (nothing of gitleaks is installed or
run), writes each named rule with `convert`, and writes `daodan/data/secretlintrc.json` (`CONFIG`), the configuration
`daodan.core.secret_mask` hands to Secretlint: one engine runs all three, and one mask covers what they find. `check`
says, without the network, where the register and that file disagree.

`convert`: Secretlint's pattern rule reads a JavaScript expression and masks its whole match; gitleaks reads RE2 and
keeps the secret in a group. A rule is written only in two forms that both engines read the same way:
- a token rule made by gitleaks's `GenerateUniqueTokenRegex` (`cmd/generate/config/utils/generate.go`: `\\b(` token
  `)(?:[\\x60'"\\s;]|\\\\[nr]|$)`), written `\\b(?:` token `)(?=[\\x60'"\\s;]|\\\\[nr]|$)` so the match is the token alone;
- an expression without a capturing group, whose match is the secret.
A leading `(?i)` becomes the flag `i`. Any other rule is refused, with its reason. Python's own parser (`re`) tells a
capturing group and an expression that does not stand alone; the RE2 constructs JavaScript reads otherwise are
`DIALECT`. One difference stays: JavaScript's `\\s` also takes the Unicode spaces, so after a token Secretlint accepts a
no-break space where gitleaks does not. Dropped, since the pattern rule has no place for them: a rule's `entropy`,
`allowlists` and `path`, and the catalogue's global `[allowlist]`; the measure counts what that costs. `keywords` are
left to Secretlint, which finds them in the expression as it does for every pattern.

Evaluated: running gitleaks beside Secretlint (a second engine and a second mask for each text; rejected, one engine
masks); translating every RE2 expression to JavaScript (a hand-written translator of a regex dialect; rejected, the
two forms above need none).

    daodan secrets build [--toml FILE]     # FILE: gitleaks.toml already fetched, checked by SHA256; else downloaded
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
SCHEMA = "daodan/secret-rules/v1"
CONFIG = Path(__file__).resolve().parents[1] / "data" / "secretlintrc.json"
VERSION = "8.30.1"
URL = f"https://raw.githubusercontent.com/gitleaks/gitleaks/v{VERSION}/config/gitleaks.toml"
SHA256 = "e163e53b9e7e8a8511e77271e2b323ed057759542a6d988258afe3a1fa329caf"
MAX_BYTES = 1024 * 1024  # upper bound on the downloaded catalogue (98 KB at 8.30.1)
PATTERN_RULE = "@secretlint/secretlint-rule-pattern"
CASE_INSENSITIVE = "(?i)"
TOKEN_HEAD = "\\b("  # gitleaks's `secretPrefixUnique`
CLOSE = "[\\x60'\"\\s;]|\\\\[nr]|$"  # the alternatives of gitleaks's `secretSuffix`, `)(?:` CLOSE `)`
TOKEN_TAIL = f")(?:{CLOSE})"
# RE2 constructs (https://github.com/google/re2/wiki/Syntax) that JavaScript reads otherwise or not at all: POSIX and
# Unicode classes, `\z`, `\A`, `\C`, `\Q…\E`, `\x{…}`, named groups, and flag groups (a leading `(?i)` is taken first).
DIALECT = ("[[:", "\\p", "\\P", "\\z", "\\A", "\\C", "\\Q", "\\x{", "(?P", "(?<", "(?i", "(?m", "(?s", "(?U", "(?-")


def load(path: Path | None = None) -> dict:
    """The register, refused when its schema is not `SCHEMA`."""
    target = PATH if path is None else path
    data = json.loads(target.read_text(encoding="utf-8"))
    if data.get("schema") != SCHEMA:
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
    """The entry of Secretlint's pattern rule for one rule of gitleaks's catalogue, or why it has none."""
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
    return {"name": f"gitleaks:{rule['id']}", "patterns": [f"/{body}/{flags}"]}


def catalogue(toml: Path | None = None) -> dict:
    """gitleaks's catalogue at `VERSION`: `toml` when given, else downloaded; checked by `SHA256` either way."""
    with tempfile.TemporaryDirectory() as folder:
        if toml is None:
            from daodan.formats import catalog  # its HTTPS-only, size-capped, sha256-checked download
            toml = catalog._download(URL, Path(folder) / "gitleaks.toml", sha256=SHA256, max_bytes=MAX_BYTES)
        data = toml.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError(f"{toml}: not gitleaks {VERSION}'s config/gitleaks.toml (sha256 differs)")
    return tomllib.loads(data.decode("utf-8"))


def configuration(register: dict, rules: dict) -> dict:
    """Secretlint's configuration for `register`, with gitleaks's `rules` (the catalogue's `rules`, by id)."""
    patterns = []
    for rule_id in register["gitleaks"]:
        if rule_id not in rules:
            raise ValueError(f"gitleaks {VERSION} has no rule {rule_id}")
        entry = convert(rules[rule_id])
        if isinstance(entry, str):
            raise ValueError(f"gitleaks:{rule_id}: {entry}")
        patterns.append(entry)
    patterns.extend(register["patterns"])
    written = [{"id": rule_id} for rule_id in register["secretlint"]]
    if patterns:
        written.append({"id": PATTERN_RULE, "options": {"patterns": patterns}})
    return {"rules": written}


def build(toml: Path | None = None) -> Path:
    """Write `CONFIG` from the register and gitleaks's catalogue."""
    rules = {rule["id"]: rule for rule in catalogue(toml)["rules"]}
    CONFIG.write_text(json.dumps(configuration(load(), rules), indent=4) + "\n", encoding="utf-8")
    return CONFIG


def check() -> list[str]:
    """Where the register and `CONFIG` disagree, without the network; an empty list when they hold."""
    try:
        register = load()
        written = json.loads(CONFIG.read_text(encoding="utf-8"))["rules"]
    except (OSError, ValueError, KeyError, TypeError) as error:
        return [f"{PATH.name} or {CONFIG.name}: {error}"]
    problems = []
    for key, kind in (("secretlint", str), ("gitleaks", str), ("patterns", dict)):
        value = register.get(key)
        if not isinstance(value, list) or not all(isinstance(item, kind) and item for item in value):
            problems.append(f"{PATH.name}: `{key}` must be a list of {kind.__name__}")
    if problems:
        return problems
    if not register["secretlint"]:
        problems.append(f"{PATH.name}: `secretlint` names no rule")
    options = next((rule.get("options", {}) for rule in written if rule.get("id") == PATTERN_RULE), {})
    names = [entry.get("name") for entry in options.get("patterns", [])]
    expected = [f"gitleaks:{rule_id}" for rule_id in register["gitleaks"]] + [p.get("name") for p in register["patterns"]]
    ids = [rule.get("id") for rule in written]
    if ids != register["secretlint"] + ([PATTERN_RULE] if expected else []) or names != expected:
        problems.append(f"{CONFIG.name} is not what {PATH.name} names: run `daodan secrets build`")
    elif register["patterns"] and options["patterns"][-len(register["patterns"]):] != register["patterns"]:
        problems.append(f"{CONFIG.name}: Daodan's own patterns differ from {PATH.name}: run `daodan secrets build`")
    return problems
