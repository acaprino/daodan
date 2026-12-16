"""Daodan's secret rules, run by Daodan's own engine (`engine`): Secretlint's built-in rules and those of Betterleaks,
Kingfisher and Titus.

The register `data/secret-rules.json` (schema `daodan/secret-rules/v2`, kept by hand) says which:
- `secretlint`: Secretlint's built-in presets and rules, by the ids its configuration names them with; their
  expressions are read from Secretlint's source, and what their `report` checks is ported (`daodan.secrets.secretlint`);
- `betterleaks`, `kingfisher` and `titus`: every rule of each catalogue that `engine_rule` writes, but those
  under `except`, each with the measured harm that keeps it out (the owner's decision of 15 December 2026: every rule
  enters, since a project can be any project; a rule stays out only for a harm measured in
  `benchmarks/secret-detection`, never because the corpus holds none of its secrets). A rule a catalogue never
  reports alone (Betterleaks's `skipReport`, Kingfisher's and Titus's `visible: false`) is a part of another rule,
  reported or used only beside it: most are no secret (a client id, a domain, a user name) and are not taken; those
  that are one (the secret beside an Exoscale key id), named under `components` by what the catalogue says of them,
  are taken as rules of their own, wherever they stand. Titus reports, unless asked, only the rules of its `default`
  ruleset that are not `noisy`: the others are not taken either;
- `patterns`: Daodan's own, for a format no catalogue reads (LaunchDarkly's SDK keys: the catalogues find one only
  after the word `launchdarkly`), each in Betterleaks's keys (`id`, `regex`, `keywords`, `secretGroup`) with `source`,
  the provider's page that gives the format; written as the source `daodan`, at the register's schema.
- placeholders: what Betterleaks's catalogue filter (its `filter`, run on every rule's secret) calls one, which the
  engine drops whichever rule found it (`_placeholders`; the owner's decision of 16 December 2026, «Solo i segnaposto»:
  of the catalogues' filters only this one, which no secret passes; a rule's own, an entropy or what a value must
  hold, would let a secret through).
`build` reads each source at its version (`SOURCES`: Secretlint's npm package `@secretlint/core`, MIT; Betterleaks's
`config/betterleaks.toml`, MIT; Kingfisher's own `kingfisher.yml` and the `veles.yml` it adapted from OSV-SCALIBR,
Apache-2.0; Titus's `pkg/rule/rules/*.yml`, in its Go module as the module proxy keeps it, Apache-2.0), each file
checked by its sha256 and read as data (nothing of any of these tools is installed or run), and writes
`daodan/data/secret-patterns.json` (`RULES`), the engine's rules, with what each source's were written from under its
name.

`engine_rule`: the catalogues read RE2 (Kingfisher: Rust's `regex` without Unicode, the same classes; Titus: regexp2
in its RE2 mode, always `Multiline`, the dialect `regexp2` of `translate`, `DIALECTS`) and keep the secret in a group.
The engine runs the expression as RE2 reads it (`translate.re2`), with the secret as the rule's tool takes it
(`take`: Betterleaks's `secretGroup`, else its first group that matched; Kingfisher's group, as `_kingfisher` reads
it; Titus's `secret_group`, else its `SecretCapture`), only where one of its `keywords` is (the rule's own, else those
`translate.keywords` finds in its expression: Kingfisher's and Titus's rules bring none), and only on the files its
`path` finds; a rule RE2 does not read is refused with its reason. Secretlint's rules are JavaScript, written for RE2
by `translate.javascript`. Not written: a rule's filter (Betterleaks's `filter`, entropy, placeholders and paths as
Expr programs; Kingfisher's and Titus's `min_entropy` and `pattern_requirements`), Betterleaks's `prefilter` and
`filter` of the catalogue, a rule's `components`, `depends_on_rule`, `validate` and `validation` (a request that
carries the secret to its provider): a filter only takes findings away, so without it a rule masks more, never less;
the measure counts what that costs, and a rule that masks code without its filter is under `except`.

Evaluated: running Secretlint, Betterleaks, Kingfisher or Titus as programs (a process and a mask for each text, and
Secretlint's JavaScript engine; Secretlint's executable masked until 16 December 2026, the owner's decision);
Secretlint's own pattern rule for the catalogues' rules, which masks the whole match of a JavaScript expression (each
rule's context written as a lookbehind: 5.13 times the time of Secretlint's own rules on the corpus); committing a
catalogue (Betterleaks's holds Google's sample keys, which secret scanners report); gitleaks 8.30.1, the catalogue
Betterleaks continues (its author declared it feature complete, with security fixes only); Kingfisher's
`betterleaks.yml`, its copy of Betterleaks's catalogue (Daodan takes Betterleaks's own); Titus's 321 files pinned one
by one (its module is one file, and the proxy never changes it).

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

from . import engine, secretlint, translate

DATA_DIR = Path(__file__).resolve().parent / "data"
PATH = DATA_DIR / "secret-rules.json"
SCHEMA = "daodan/secret-rules/v2"
RULES = Path(__file__).resolve().parents[1] / "data" / "secret-patterns.json"
BETTERLEAKS = "https://raw.githubusercontent.com/betterleaks/betterleaks/v1.10.1/config"
KINGFISHER = "https://raw.githubusercontent.com/mongodb/kingfisher/v2.22.0/crates/kingfisher-rules/generated/rules"
# Titus's rules are 321 files: its module as the Go module proxy keeps it, which never changes for a version.
TITUS = "https://proxy.golang.org/github.com/praetorian-inc/titus/@v/v1.3.1.zip"
# The catalogues, in the order their rules are written: each at one version, read from files checked by their sha256.
SOURCES = {
    "secretlint": {"version": secretlint.VERSION, "files": {secretlint.URL: secretlint.SHA256}},
    "betterleaks": {"version": "1.10.1", "files": {
        f"{BETTERLEAKS}/betterleaks.toml": "3489c5044d3a6e5abfd17a381e9de188b6f4fdee49f7f44bae89e2f8932464fa"}},
    "kingfisher": {"version": "2.22.0", "files": {
        f"{KINGFISHER}/kingfisher.yml": "3a2c68046495770d67f43b3a5bba64d4bf585026cd5498717ad835e62c0a5c04",
        f"{KINGFISHER}/veles.yml": "60402de361c9512b392122e5cef9f2f7eba8eaa1fcf93e39369e33c361737ad2"}},
    "titus": {"version": "1.3.1", "files": {
        TITUS: "9994c3762ca6e1167200ee6d537e6898e16cb4d294df35ca582abb0c10d88a40"}},
    "daodan": {"version": SCHEMA, "files": {}},  # the register's own `patterns`
}
DIALECTS = {"titus": "regexp2", "secretlint": "javascript"}  # `translate`'s dialect of each catalogue's expressions, `re2` when not named
MAX_BYTES = 8 * 1024 * 1024  # upper bound on a downloaded catalogue file (4.6 MB for Titus 1.3.1's module)


def load(path: Path | None = None) -> dict:
    """The register, refused when its schema is not `SCHEMA`."""
    target = PATH if path is None else path
    data = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("schema") != SCHEMA:
        raise ValueError(f"{target.name}: schema is not {SCHEMA}")
    return data


def engine_rule(rule: dict, source: str = "betterleaks") -> dict | str:
    """The rule of Daodan's engine (`engine.Rule`'s fields) for one rule of `source`'s catalogue, in Betterleaks's keys
    and `take` (the secret as the tool takes it, where a group does not say it), or why the engine cannot run it: the
    expression and the path as RE2 reads them (`translate.re2`), the secret's group, the keywords."""
    expression, dialect = rule.get("regex"), DIALECTS.get(source, "re2")
    if not isinstance(expression, str) or not expression:
        return "no expression: a rule on file paths"
    try:
        if source == "secretlint":
            written = secretlint.engine_rule(rule)
            engine.Engine(rules_of([written]))
            return written
        written = {"name": f"{source}:{rule['id']}", "expression": translate.re2(expression, dialect),
                   "take": rule.get("take") or rule.get("secretGroup") or "first",
                   "keywords": list(rule.get("keywords") or translate.keywords(expression, dialect))}
        if rule.get("path"):
            written["path"] = translate.re2(rule["path"], dialect)
        engine.Engine(rules_of([written]))  # RE2 compiles it
    except (translate.Refused, engine.Refused) as reason:
        return str(reason)
    return written


def _betterleaks(files: list[bytes]) -> list[dict]:
    return tomllib.loads(files[0].decode("utf-8"))["rules"]


def _kingfisher(files: list[bytes]) -> list[dict]:
    """Kingfisher's rules in Betterleaks's keys. A rule it does not show (`visible: false`) is a part of another, as
    one Betterleaks never reports alone. The secret is the group `betterleaks_secret_group` names (0: the first, as
    in Betterleaks), else as Kingfisher chooses it (`find_secret_capture` of `kingfisher-scanner`): the group named
    `TOKEN`, else the first named one (Kingfisher: the first that matched), else the first."""
    import yaml
    read = []
    for text in files:
        for rule in yaml.safe_load(text.decode("utf-8"))["rules"]:
            group = rule.get("betterleaks_secret_group")
            if group is None:
                try:
                    named = translate.names(rule["pattern"])
                except translate.Refused:  # `engine_rule` says why
                    named = {}
                group = next((number for name, number in named.items() if name.upper() == "TOKEN"),
                             min(named.values(), default=None))
            read.append({"id": rule["id"], "regex": rule["pattern"], "secretGroup": group, "path": rule.get("path"),
                         "skipReport": rule.get("visible") is False})
    return read


def _titus(files: list[bytes]) -> list[dict]:
    """Titus's built-in rules (`pkg/rule/rules/*.yml` of its module) in Betterleaks's keys. Titus reports, unless asked
    otherwise, the rules of its `default` ruleset (not those of hashes and of assets) that are not `noisy`, and of
    those the ones it shows (`visible: false`: a part of another rule): only those are reported here. The secret is
    the group `secret_group` names, else as `SecretCapture` takes it in each match (`take: titus`)."""
    import io
    import yaml
    import zipfile
    with zipfile.ZipFile(io.BytesIO(files[0])) as module:
        folder = next(name for name in module.namelist() if name.endswith("/pkg/rule/embed.go")).rsplit("/", 1)[0]
        listed = yaml.safe_load(module.read(f"{folder}/rulesets/default.yml"))["rulesets"][0]["include_rule_ids"]
        texts = [module.read(name) for name in sorted(module.namelist())
                 if name.startswith(f"{folder}/rules/") and name.endswith(".yml")]
    read = []
    for text in texts:
        for rule in yaml.safe_load(text.decode("utf-8"))["rules"]:
            read.append({"id": rule["id"], "regex": rule["pattern"], "take": rule.get("secret_group") or "titus",
                         "skipReport": rule.get("visible") is False or bool(rule.get("noisy")) or rule["id"] not in listed})
    return read


def _placeholders(catalogue: bytes) -> dict[str, list[str]]:
    """The placeholders of Betterleaks's catalogue filter, `matchesAny(finding["secret"], [...]) ||
    containsAny(finding["secret"], [...])`: the expressions and the words. The filter is an Expr program; these calls,
    lists and strings are written as JavaScript writes them, so tree-sitter's JavaScript grammar reads it (Expr has
    a reader only in Go, `expr-lang/expr`). A filter of another form is refused: what it says must be read again."""
    from tree_sitter_language_pack import get_parser
    text = tomllib.loads(catalogue.decode("utf-8")).get("filter", "")
    tree = get_parser("javascript").parse(text.encode("utf-8"))
    refused = ValueError("Betterleaks's catalogue filter is no longer `matchesAny(finding[\"secret\"], [...]) || "
                         "containsAny(finding[\"secret\"], [...])`: read it again before `build`")
    statements = tree.root_node.named_children
    if tree.root_node.has_error or len(statements) != 1 or statements[0].type != "expression_statement":
        raise refused
    either = statements[0].named_children[0]
    while either.type == "parenthesized_expression":
        either = either.named_children[0]
    if either.type != "binary_expression" or either.child_by_field_name("operator").type != "||":
        raise refused
    read = {}
    for call, key in zip((either.child_by_field_name("left"), either.child_by_field_name("right")), ("matches", "contains")):
        arguments = call.child_by_field_name("arguments").named_children if call.type == "call_expression" else []
        if (call.child_by_field_name("function").text.decode() if call.type == "call_expression" else "") != {
                "matches": "matchesAny", "contains": "containsAny"}[key] or len(arguments) != 2 \
                or arguments[0].text != b'finding["secret"]' or arguments[1].type != "array":
            raise refused
        values = []
        for item in arguments[1].named_children:
            raw = item.text.decode("utf-8")[1:-1]  # an Expr string: `…` raw, "…" without an escape
            if item.type not in ("template_string", "string") or (item.type == "string" and "\\" in raw) \
                    or any(child.type == "template_substitution" for child in item.named_children):
                raise refused
            values.append(raw)
        read[key] = values
    return read


def _secretlint(files: list[bytes]) -> list[dict]:
    """The patterns of the Secretlint rules the register names (`secretlint.read`)."""
    return secretlint.read(load()["secretlint"], files[0])


READERS = {"secretlint": _secretlint, "betterleaks": _betterleaks, "kingfisher": _kingfisher, "titus": _titus,
           "daodan": lambda files: load()["patterns"]}


def files(source: str, fetched: Iterable[Path] = ()) -> list[bytes]:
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
            read.append(have[sha256])
    return read


def catalogue(source: str, fetched: Iterable[Path] = ()) -> list[dict]:
    """The rules of `source`'s catalogue at its version, in Betterleaks's keys."""
    return READERS[source](files(source, fetched))


def entries(register: dict, source: str, rules: list[dict]) -> list[dict]:
    """The engine's rules of the `rules` of `source`'s catalogue, in its order: each one `engine_rule` writes, but
    those the register leaves out and those the catalogue never reports alone (`skipReport`) that the register does
    not name as `components`."""
    block = register.get(source) if isinstance(register.get(source), dict) else {}  # Secretlint's: the ids it takes
    left_out, components = block.get("except", {}), set(block.get("components", ()))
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
        entry = engine_rule(rule, source)
        if isinstance(entry, dict):
            written.append(entry)
    return written


def _sha256(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode("utf-8")).hexdigest()


def engine_rules(taken: dict[str, list[dict]], placeholders: dict[str, list[str]]) -> dict:
    """The engine's file: `taken`, the rules of each catalogue, and under each catalogue's name what they were
    written from and their sha256 as written (`entries`), by which `check` tells a rule changed after `build`; and
    the `placeholders` (`_placeholders`), with theirs."""
    blocks = {source: {**pinned, "rules": len(taken[source]), "entries": _sha256(taken[source])}
              for source, pinned in SOURCES.items()}
    found = {key: placeholders[key] for key in ("matches", "contains")}
    return {**blocks, "placeholders": {**found, "entries": _sha256(found)},
            "rules": [rule for source in SOURCES for rule in taken[source]]}


def rules_of(written: Iterable[dict]) -> list[engine.Rule]:
    """The engine's rules of `written`, as `engine_rule` writes them."""
    return [engine.Rule(**{**rule, "keywords": tuple(rule["keywords"])}) for rule in written]


def rules(path: Path | None = None) -> list[engine.Rule]:
    """The engine's rules as `build` wrote them (`RULES`)."""
    return rules_of(json.loads((RULES if path is None else path).read_text(encoding="utf-8"))["rules"])


def scanner(path: Path | None = None) -> engine.Engine:
    """Daodan's engine as `build` wrote it (`RULES`): its rules and its placeholders."""
    written = json.loads((RULES if path is None else path).read_text(encoding="utf-8"))
    found = written["placeholders"]
    return engine.Engine(rules_of(written["rules"]), engine.Placeholders(tuple(found["matches"]), tuple(found["contains"])))


def build(fetched: Iterable[Path] = ()) -> Path:
    """Write `RULES` from the register and the sources; `fetched`: source files already here, each of which must be
    one of `SOURCES` by its sha256."""
    fetched = list(fetched)
    pinned = {sha256 for source in SOURCES.values() for sha256 in source["files"].values()}
    for path in fetched:
        if hashlib.sha256(path.read_bytes()).hexdigest() not in pinned:
            raise ValueError(f"{path}: not a catalogue file of {PATH.name}'s sources (sha256 differs)")
    register = load()
    taken = {source: entries(register, source, catalogue(source, fetched)) for source in SOURCES}
    found = _placeholders(files("betterleaks", fetched)[0])
    RULES.write_text(json.dumps(engine_rules(taken, found), indent=1) + "\n", encoding="utf-8")
    return RULES


def _strings(value: object, empty: bool = False) -> bool:
    """Whether `value` is a list of non-empty strings, and not an empty one unless `empty`."""
    return (isinstance(value, list) and (empty or bool(value))
            and all(isinstance(item, str) and item for item in value))


RULE_KEYS = {"name", "expression", "take", "keywords", "path", "behind", "line", "check"}


def _written_rules(written: dict, register: dict) -> dict[str, list[dict]] | None:
    """The rules of each catalogue in `written` (`rules` of each, catalogue by catalogue); None when `written` has
    no such rules, or one that is left out or the engine cannot load (a key it does not know, no expression, a
    secret that is no group, keywords that are not strings)."""
    try:
        counts = {source: written[source]["rules"] for source in SOURCES}
        found = written["rules"]
        if not isinstance(found, list) or len(found) != sum(counts.values()):
            return None
        taken, start = {}, 0
        for source, count in counts.items():
            taken[source], start = found[start:start + count], start + count
    except (KeyError, TypeError):
        return None
    for source, rules_of in taken.items():
        prefix = f"{source}:"
        left_out = register[source].get("except", {}) if isinstance(register.get(source), dict) else {}
        if not all(isinstance(rule, dict) and set(rule) <= RULE_KEYS and {"name", "expression", "take", "keywords"} <= set(rule)
                   and isinstance(rule["name"], str) and rule["name"].startswith(prefix)
                   and rule["name"][len(prefix):] not in left_out
                   and isinstance(rule["expression"], str) and rule["expression"]
                   and (isinstance(rule["take"], str) or type(rule["take"]) is int)
                   and _strings(rule["keywords"], empty=True)
                   and ("path" not in rule or isinstance(rule["path"], str) and rule["path"])
                   and ("behind" not in rule or type(rule["behind"]) is int and rule["behind"] >= 0)
                   and ("line" not in rule or rule["line"] is True)
                   and ("check" not in rule or isinstance(rule["check"], str) and rule["check"])
                   for rule in rules_of):
            return None
    return taken


def check() -> list[str]:
    """Where `RULES` is not what `build` writes from the register, without the network: all of it (rules, their order
    and keys, the sources its rules were written from, those rules as `build` left them, by their sha256, and that
    the engine loads them) but whether they are what `engine_rule` writes today from the sources, which only the
    sources give. An empty list when it holds."""
    try:
        register = load()
        written = json.loads(RULES.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        return [f"{PATH.name} or {RULES.name}: {error}"]
    problems = []
    for key, kind in (("secretlint", str), ("patterns", dict)):
        value = register.get(key)
        if not isinstance(value, list) or not all(isinstance(item, kind) and item for item in value):
            problems.append(f"{PATH.name}: `{key}` must be a list of {kind.__name__}")
    for pattern in register["patterns"]:
        if not (all(isinstance(pattern.get(key), str) and pattern[key] for key in ("id", "regex", "source"))
                and _strings(pattern.get("keywords"))):
            problems.append(f"{PATH.name}: each of `patterns` must hold `id`, `regex`, `keywords` and `source`")
    for source in (name for name in SOURCES if name not in ("secretlint", "daodan")):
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
    found = written.get("placeholders") if isinstance(written, dict) else None
    if not (isinstance(found, dict) and all(_strings(found.get(key), empty=True) for key in ("matches", "contains"))):
        found = None
    if taken is None or found is None or engine_rules(taken, found) != written:
        problems.append(f"{RULES.name} is not what `daodan secrets build` writes from {PATH.name} and its "
                        f"catalogues: run it")
    else:
        try:
            scanner(RULES)
        except (engine.Refused, TypeError) as error:
            problems.append(f"{RULES.name}: the engine does not load it: {error}")
    return problems
