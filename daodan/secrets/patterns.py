"""Daodan's secret rules: what the pinned Secretlint looks for, joined from Secretlint, Betterleaks, Kingfisher and
Daodan's own.

The register `data/secret-rules.json` (schema `daodan/secret-rules/v2`, kept by hand) says which:
- `secretlint`: the ids of Secretlint's built-in presets and rules, as its configuration names them;
- `betterleaks` and `kingfisher` (`SOURCES`): every rule of each catalogue that `convert` writes, but those under
  `except`, each with the measured harm that keeps it out (the owner's decision of 15 December 2026: every rule
  enters, since a project can be any project; a rule stays out only for a harm measured in
  `benchmarks/secret-detection`, never because the corpus holds none of its secrets). A rule a catalogue never
  reports alone (Betterleaks's `skipReport`, Kingfisher's `visible: false`) is a part of another rule, reported or
  used only beside it, which the pattern rule cannot say: most are no secret (a client id, a domain, a user name) and
  are not taken; those that are one (the secret beside an Exoscale key id), named under `components` by what the
  catalogue says of them, are taken as rules of their own, wherever they stand;
- `patterns`: Daodan's own, as entries of the options of Secretlint's `@secretlint/secretlint-rule-pattern`.
`build` reads each catalogue at its version (`SOURCES`: Betterleaks's `config/betterleaks.toml`, MIT; Kingfisher's
own `kingfisher.yml` and the `veles.yml` it adapted from OSV-SCALIBR, Apache-2.0), each file checked by its sha256
and read as data (nothing of either tool is installed or run), writes each rule with `convert`, and writes
`daodan/data/secretlintrc.json` (`CONFIG`), the configuration `daodan.core.secret_mask` hands to Secretlint, with
what each catalogue's entries were written from under its name (Secretlint ignores a key it does not know): one
engine runs them all, and one mask covers what they find.

`convert`: Secretlint's pattern rule reads a JavaScript expression and masks its whole match; the catalogues read
RE2 (Kingfisher: Rust's `regex` without Unicode, the same classes) and keep the secret in a group.
`translate.javascript` writes each expression as the JavaScript one whose match is the secret, the context before and
after it as a lookbehind and a lookahead, with RE2's meaning of `\\s`, `.`, `^` and `$`; a rule it refuses stays out
with its reason. An entry goes with `keywords`: the pattern rule, like Betterleaks, runs an entry only where one of
them is (Secretlint 14.1.0 reads them per file, Betterleaks per fragment of up to 125 kB, and Secretlint's
documentation says per match). They are the rule's own (Betterleaks's), else those `translate.keywords` finds in its
expression (Kingfisher's rules bring none). Secretlint folds only ASCII letters, Betterleaks also the Unicode
letters that fold to one (`internal/ahocorasick`): a keyword written with U+212A in a file is found by Betterleaks
alone. Secretlint compiles every expression with the flags `ug` (`DEFAULT_FLAGS` of
`@textlint/regexp-string-matcher`): whether each rule `convert` writes compiles there is told by the pinned
Secretlint itself, in the measure and in `test_the_real_secretlint_compiles_every_rule_convert_writes`, and one it
refuses is under `except`. A rule's `path` (the files it reads: `.tf`, `nuget.config`) goes with the entry as
`filePathGlobs`, written by `translate.globs`; a path that names a folder (Kingfisher's `.git/config`) is refused,
and the rule with it. Not written: a rule's filter (Betterleaks's `filter`, entropy, placeholders and paths as Expr
programs the pattern rule cannot run; Kingfisher's `min_entropy` and `pattern_requirements`), Betterleaks's
`prefilter` and `filter` of the catalogue, a rule's `components`, `depends_on_rule`, `validate` and `validation`
(a request that carries the secret to its provider): a filter only takes findings away, so without it a rule masks
more, never less; the measure counts what that costs, and a rule that masks code without its filter is under
`except`.

Evaluated: running Betterleaks or Kingfisher beside Secretlint (a second engine and a second mask for each text;
rejected, one engine masks); writing only the rules whose match is already the secret (163 of 421: the first
version; the owner chose the translator on 15 December 2026, see `translate`); committing a catalogue (Betterleaks's
holds Google's sample keys, which secret scanners report); gitleaks 8.30.1, the catalogue Betterleaks continues (its
author declared it feature complete, with security fixes only); Kingfisher's `betterleaks.yml`, its copy of
Betterleaks's catalogue (Daodan takes Betterleaks's own).

    daodan secrets build [--catalogue FILE ...]   # FILE: a catalogue file already fetched, checked by its sha256
    daodan secrets check
"""
from __future__ import annotations

from collections.abc import Iterable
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
BETTERLEAKS = "https://raw.githubusercontent.com/betterleaks/betterleaks/v1.10.1/config"
KINGFISHER = "https://raw.githubusercontent.com/mongodb/kingfisher/v2.22.0/crates/kingfisher-rules/generated/rules"
# The catalogues, in the order their rules are written: each at one version, read from files checked by their sha256.
SOURCES = {
    "betterleaks": {"version": "1.10.1", "files": {
        f"{BETTERLEAKS}/betterleaks.toml": "3489c5044d3a6e5abfd17a381e9de188b6f4fdee49f7f44bae89e2f8932464fa"}},
    "kingfisher": {"version": "2.22.0", "files": {
        f"{KINGFISHER}/kingfisher.yml": "3a2c68046495770d67f43b3a5bba64d4bf585026cd5498717ad835e62c0a5c04",
        f"{KINGFISHER}/veles.yml": "60402de361c9512b392122e5cef9f2f7eba8eaa1fcf93e39369e33c361737ad2"}},
}
MAX_BYTES = 1024 * 1024  # upper bound on a downloaded catalogue file (571 KB for Betterleaks 1.10.1's)
PATTERN_RULE = "@secretlint/secretlint-rule-pattern"


def load(path: Path | None = None) -> dict:
    """The register, refused when its schema is not `SCHEMA`."""
    target = PATH if path is None else path
    data = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("schema") != SCHEMA:
        raise ValueError(f"{target.name}: schema is not {SCHEMA}")
    return data


def convert(rule: dict, source: str = "betterleaks") -> dict | str:
    """The entry of Secretlint's pattern rule for one rule of `source`'s catalogue, in Betterleaks's keys (`id`,
    `regex`, `secretGroup`, `path`, `keywords`), or why it has none."""
    expression = rule.get("regex")
    if not isinstance(expression, str) or not expression:
        return "no expression: a rule on file paths"
    try:
        body, flags = translate.javascript(expression, rule.get("secretGroup"))
        paths = translate.globs(rule["path"]) if rule.get("path") else []
        keywords = list(rule.get("keywords") or translate.keywords(expression))
    except translate.Refused as reason:
        return str(reason)
    entry = {"name": f"{source}:{rule['id']}", "patterns": [f"/{body}/{flags}"]}
    if paths:  # the rule reads only these files
        entry["filePathGlobs"] = paths
    if keywords:  # the rule's own, else those its expression requires; without any Secretlint looks for some itself
        entry["keywords"] = keywords
    return entry


def _betterleaks(texts: list[str]) -> list[dict]:
    return tomllib.loads(texts[0])["rules"]


def _kingfisher(texts: list[str]) -> list[dict]:
    """Kingfisher's rules in Betterleaks's keys. A rule it does not show (`visible: false`) is a part of another, as
    one Betterleaks never reports alone. The secret is the group `betterleaks_secret_group` names (0: the first, as
    in Betterleaks), else as Kingfisher chooses it (`find_secret_capture` of `kingfisher-scanner`): the group named
    `TOKEN`, else the first named one (Kingfisher: the first that matched), else the first."""
    import yaml
    read = []
    for text in texts:
        for rule in yaml.safe_load(text)["rules"]:
            group = rule.get("betterleaks_secret_group")
            if group is None:
                try:
                    named = translate.names(rule["pattern"])
                except translate.Refused:  # `convert` says why
                    named = {}
                group = next((number for name, number in named.items() if name.upper() == "TOKEN"),
                             min(named.values(), default=None))
            read.append({"id": rule["id"], "regex": rule["pattern"], "secretGroup": group, "path": rule.get("path"),
                         "skipReport": rule.get("visible") is False})
    return read


READERS = {"betterleaks": _betterleaks, "kingfisher": _kingfisher}


def texts(source: str, fetched: Iterable[Path] = ()) -> list[str]:
    """The files of `source`'s catalogue at its version: each from `fetched` when one there has its sha256, else
    downloaded and checked by it."""
    have = {hashlib.sha256(data).hexdigest(): data for data in (path.read_bytes() for path in fetched)}
    read = []
    with tempfile.TemporaryDirectory() as folder:
        for url, sha256 in SOURCES[source]["files"].items():
            if sha256 not in have:
                from daodan.formats import catalog  # its HTTPS-only, size-capped, sha256-checked download
                target = catalog._download(url, Path(folder) / "catalogue", sha256=sha256, max_bytes=MAX_BYTES)
                have[sha256] = target.read_bytes()
            read.append(have[sha256].decode("utf-8"))
    return read


def catalogue(source: str, fetched: Iterable[Path] = ()) -> list[dict]:
    """The rules of `source`'s catalogue at its version, in Betterleaks's keys."""
    return READERS[source](texts(source, fetched))


def entries(register: dict, source: str, rules: list[dict]) -> list[dict]:
    """The entries of the `rules` of `source`'s catalogue, in its order: each one `convert` writes, but those the
    register leaves out and those the catalogue never reports alone (`skipReport`) that the register does not name
    as `components`."""
    left_out, components = register[source]["except"], set(register[source].get("components", ()))
    named = f"{source} {SOURCES[source]['version']}"
    unknown = sorted(set(left_out) - {rule.get("id") for rule in rules})
    if unknown:
        raise ValueError(f"{named} has no rule {unknown[0]}")
    alone = sorted(components - {rule.get("id") for rule in rules if rule.get("skipReport")})
    if alone:
        raise ValueError(f"{named} has no rule {alone[0]} that it reports only beside another")
    written = []
    for rule in rules:
        if rule.get("id") in left_out or (rule.get("skipReport") and rule.get("id") not in components):
            continue
        entry = convert(rule, source)
        if isinstance(entry, dict):
            written.append(entry)
    return written


def configuration(register: dict, taken: dict[str, list[dict]]) -> dict:
    """Secretlint's configuration for `register`, with `taken`, the entries of each catalogue's rules, and under each
    catalogue's name what they were written from and their sha256 as written (`entries`), by which `check` tells an
    entry changed after `build`."""
    patterns = [*(entry for source in SOURCES for entry in taken[source]), *register["patterns"]]
    written = [{"id": rule_id} for rule_id in register["secretlint"]]
    if patterns:
        written.append({"id": PATTERN_RULE, "options": {"patterns": patterns}})
    blocks = {source: {**pinned, "rules": len(taken[source]),
                       "entries": hashlib.sha256(json.dumps(taken[source], sort_keys=True).encode("utf-8")).hexdigest()}
              for source, pinned in SOURCES.items()}
    return {**blocks, "rules": written}


def build(fetched: Iterable[Path] = ()) -> Path:
    """Write `CONFIG` from the register and the catalogues; `fetched`: catalogue files already here, each of which
    must be one of `SOURCES` by its sha256."""
    fetched = list(fetched)
    pinned = {sha256 for source in SOURCES.values() for sha256 in source["files"].values()}
    for path in fetched:
        if hashlib.sha256(path.read_bytes()).hexdigest() not in pinned:
            raise ValueError(f"{path}: not a catalogue file of {PATH.name}'s sources (sha256 differs)")
    register = load()
    taken = {source: entries(register, source, catalogue(source, fetched)) for source in SOURCES}
    CONFIG.write_text(json.dumps(configuration(register, taken), indent=4) + "\n", encoding="utf-8")
    return CONFIG


def _strings(value: object, ascii_only: bool = False) -> bool:
    """Whether `value` is a non-empty list of non-empty strings (ASCII ones with `ascii_only`)."""
    return (isinstance(value, list) and bool(value)
            and all(isinstance(item, str) and item and (item.isascii() or not ascii_only) for item in value))


def _written_rules(written: dict, register: dict) -> dict[str, list[dict]] | None:
    """The entries of each catalogue in the pattern rule of `written` (its first ones, catalogue by catalogue,
    `rules` of each) with only `name`, `patterns`, `filePathGlobs` and `keywords`, as written; None when `written`
    has no such entries, or one that is left out or that Secretlint refuses to load (no pattern, globs or keywords
    that are not a list of non-empty strings, ASCII for the keywords)."""
    try:
        counts = {source: written[source]["rules"] for source in SOURCES}
        found = []
        if any(counts.values()):
            [rule] = [rule for rule in written["rules"] if isinstance(rule, dict) and rule.get("id") == PATTERN_RULE]
            found = rule["options"]["patterns"]
        taken, start = {}, 0
        for source, count in counts.items():
            taken[source] = [{key: entry[key] for key in ("name", "patterns", "filePathGlobs", "keywords")
                              if key in entry} for entry in found[start:start + count]]
            start += count
    except (KeyError, TypeError, ValueError):
        return None
    for source, count in counts.items():
        prefix, left_out = f"{source}:", register[source]["except"]
        if len(taken[source]) != count or not all(
                isinstance(entry.get("name"), str) and entry["name"].startswith(prefix)
                and entry["name"][len(prefix):] not in left_out and _strings(entry.get("patterns"))
                and ("filePathGlobs" not in entry or _strings(entry["filePathGlobs"]))
                and ("keywords" not in entry or _strings(entry["keywords"], ascii_only=True))
                for entry in taken[source]):
            return None
    return taken


def check() -> list[str]:
    """Where `CONFIG` is not what `build` writes from the register, without the network: all of it (rules, their
    order and keys, Daodan's own patterns, the catalogues it was written from, their entries as `build` left them,
    by their sha256) but whether those entries are what `convert` writes today from the catalogues, which only the
    catalogues give: after a change of `translate` or a new catalogue,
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
    for source in SOURCES:
        left_out = register[source].get("except") if isinstance(register.get(source), dict) else None
        if not isinstance(left_out, dict) or not all(isinstance(why, str) and why for why in left_out.values()):
            problems.append(f"{PATH.name}: `{source}` must hold `except`, each rule id with the harm that keeps it out")
        elif "components" in register[source] and not _strings(register[source]["components"]):
            problems.append(f"{PATH.name}: `{source}.components` must be a list of rule ids")
    if problems:
        return problems
    if not register["secretlint"]:
        problems.append(f"{PATH.name}: `secretlint` names no rule")
    taken = _written_rules(written, register) if isinstance(written, dict) else None
    if taken is None or configuration(register, taken) != written:
        problems.append(f"{CONFIG.name} is not what `daodan secrets build` writes from {PATH.name} and its "
                        f"catalogues: run it")
    return problems
