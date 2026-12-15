"""Daodan's secret rules: what the pinned Secretlint looks for, joined from Secretlint, Betterleaks and Daodan's own.

The register `data/secret-rules.json` (schema `daodan/secret-rules/v2`, kept by hand) says which:
- `secretlint`: the ids of Secretlint's built-in presets and rules, as its configuration names them;
- `betterleaks`: every rule of Betterleaks's catalogue (`config/betterleaks.toml` at `VERSION`, MIT) that `convert`
  writes, but those under `except`, each with the measured harm that keeps it out (the owner's decision of
  15 December 2026: every rule enters, since a project can be any project; a rule stays out only for a harm measured
  in `benchmarks/secret-detection`, never because the corpus holds none of its secrets). A rule Betterleaks never
  reports alone (`skipReport`) is a part of another rule, reported only within some lines of it, which the pattern
  rule cannot say: most are no secret (a client id, a domain, a user name) and are not taken; those that are one
  (the secret beside an Exoscale key id), named under `components` by what the catalogue says of them, are taken as
  rules of their own, wherever they stand;
- `patterns`: Daodan's own, as entries of the options of Secretlint's `@secretlint/secretlint-rule-pattern`.
`build` reads the catalogue at `VERSION`, checked by `SHA256` and read as data (nothing of Betterleaks is installed or
run), writes each rule with `convert`, and writes `daodan/data/secretlintrc.json` (`CONFIG`), the configuration
`daodan.core.secret_mask` hands to Secretlint, with the catalogue it was written from under `betterleaks` (Secretlint
ignores a key it does not know): one engine runs all three, and one mask covers what they find.

`convert`: Secretlint's pattern rule reads a JavaScript expression and masks its whole match; Betterleaks reads RE2 and
keeps the secret in a group. `translate.javascript` writes each expression as the JavaScript one whose match is the
secret, the context before and after it as a lookbehind and a lookahead, with RE2's meaning of `\\s`, `.`, `^` and
`$`; a rule it refuses stays out with its reason. The rule's `keywords` go with the entry: the pattern rule, like
Betterleaks, runs an entry only where one of them is (Secretlint 14.1.0 reads them per file, Betterleaks per fragment
of up to 125 kB, and Secretlint's documentation says per match). Secretlint folds only ASCII letters, Betterleaks
also the Unicode letters that fold to one (`internal/ahocorasick`): a keyword written with U+212A in a file is found
by Betterleaks alone. Secretlint compiles every expression with the flags `ug` (`DEFAULT_FLAGS` of
`@textlint/regexp-string-matcher`): whether each rule `convert` writes compiles there is told by the pinned
Secretlint itself, in the measure and in `test_the_real_secretlint_compiles_every_rule_convert_writes`, and one it
refuses is under `except`. A rule's `path` (the files it reads: `.tf`, `nuget.config`) goes with the entry as
`filePathGlobs`, written by `translate.globs`. Not written: a rule's `filter` (entropy, placeholders and paths, as
Expr programs the pattern rule cannot run), the catalogue's `prefilter` and `filter`, a rule's `components` and
`validate` (a request that carries the secret to its provider): a filter only takes findings away, so without it a
rule masks more, never less; the measure counts what that costs, and a rule that masks code without its filter is
under `except`.

Evaluated: running Betterleaks beside Secretlint (a second engine and a second mask for each text; rejected, one
engine masks); writing only the rules whose match is already the secret (163 of 421: the first version; the owner
chose the translator on 15 December 2026, see `translate`); committing the catalogue (it holds Google's sample keys,
which secret scanners report); gitleaks 8.30.1, the catalogue Betterleaks continues (its author declared it feature
complete, with security fixes only).

    daodan secrets build [--toml FILE]     # FILE: betterleaks.toml already fetched, checked by SHA256; else downloaded
    daodan secrets check
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import tempfile
import tomllib

from . import translate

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


def load(path: Path | None = None) -> dict:
    """The register, refused when its schema is not `SCHEMA`."""
    target = PATH if path is None else path
    data = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("schema") != SCHEMA:
        raise ValueError(f"{target.name}: schema is not {SCHEMA}")
    return data


def convert(rule: dict) -> dict | str:
    """The entry of Secretlint's pattern rule for one rule of Betterleaks's catalogue, or why it has none."""
    expression = rule.get("regex")
    if not isinstance(expression, str) or not expression:
        return "no expression: a rule on file paths"
    try:
        body, flags = translate.javascript(expression, rule.get("secretGroup"))
        paths = translate.globs(rule["path"]) if rule.get("path") else []
    except translate.Refused as reason:
        return str(reason)
    entry = {"name": f"{SOURCE}:{rule['id']}", "patterns": [f"/{body}/{flags}"]}
    if paths:  # the rule reads only these files
        entry["filePathGlobs"] = paths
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
    out and those Betterleaks never reports alone (`skipReport`) that the register does not name as `components`."""
    left_out, components = register[SOURCE]["except"], set(register[SOURCE].get("components", ()))
    unknown = sorted(set(left_out) - {rule.get("id") for rule in rules})
    if unknown:
        raise ValueError(f"Betterleaks {VERSION} has no rule {unknown[0]}")
    alone = sorted(components - {rule.get("id") for rule in rules if rule.get("skipReport")})
    if alone:
        raise ValueError(f"Betterleaks {VERSION} has no rule {alone[0]} that it reports only beside another")
    written = []
    for rule in rules:
        if rule.get("id") in left_out or (rule.get("skipReport") and rule.get("id") not in components):
            continue
        entry = convert(rule)
        if isinstance(entry, dict):
            written.append(entry)
    return written


def configuration(register: dict, taken: list[dict]) -> dict:
    """Secretlint's configuration for `register`, with `taken`, the entries of its Betterleaks rules, and their
    sha256 as written (`entries`), by which `check` tells an entry changed after `build`."""
    patterns = [*taken, *register["patterns"]]
    written = [{"id": rule_id} for rule_id in register["secretlint"]]
    if patterns:
        written.append({"id": PATTERN_RULE, "options": {"patterns": patterns}})
    entries_sha256 = hashlib.sha256(json.dumps(taken, sort_keys=True).encode("utf-8")).hexdigest()
    return {SOURCE: {"version": VERSION, "url": URL, "sha256": SHA256, "rules": len(taken), "entries": entries_sha256},
            "rules": written}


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
    `name`, `patterns`, `filePathGlobs` and `keywords`, as written; None when `written` has no such entries, or one
    that is left out or that Secretlint refuses to load (no pattern, globs or keywords that are not a list of
    non-empty strings, ASCII for the keywords)."""
    try:
        count = written[SOURCE]["rules"]
        if not count:
            return []
        [rule] = [rule for rule in written["rules"] if isinstance(rule, dict) and rule.get("id") == PATTERN_RULE]
        found = rule["options"]["patterns"][:count]
        taken = [{key: entry[key] for key in ("name", "patterns", "filePathGlobs", "keywords") if key in entry}
                 for entry in found]
    except (KeyError, TypeError, ValueError):
        return None
    prefix = f"{SOURCE}:"
    if len(taken) != count or not all(
            isinstance(entry.get("name"), str) and entry["name"].startswith(prefix)
            and entry["name"][len(prefix):] not in left_out and _strings(entry.get("patterns"))
            and ("filePathGlobs" not in entry or _strings(entry["filePathGlobs"]))
            and ("keywords" not in entry or _strings(entry["keywords"], ascii_only=True)) for entry in taken):
        return None
    return taken


def check() -> list[str]:
    """Where `CONFIG` is not what `build` writes from the register, without the network: all of it (rules, their
    order and keys, Daodan's own patterns, the catalogue it was written from, the Betterleaks entries as `build`
    left them, by their sha256) but whether those entries are what `convert` writes today from the catalogue, which
    only the catalogue gives: after a change of `translate` or a new catalogue,
    `test_the_real_secretlint_compiles_every_rule_convert_writes` compares them. An empty list when it holds."""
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
    elif "components" in register[SOURCE] and not _strings(register[SOURCE]["components"]):
        problems.append(f"{PATH.name}: `{SOURCE}.components` must be a list of rule ids")
    if problems:
        return problems
    if not register["secretlint"]:
        problems.append(f"{PATH.name}: `secretlint` names no rule")
    taken = _written_rules(written, left_out) if isinstance(written, dict) else None
    if taken is None or configuration(register, taken) != written:
        problems.append(f"{CONFIG.name} is not what `daodan secrets build` writes from {PATH.name} and Betterleaks "
                        f"{VERSION}: run it")
    return problems
