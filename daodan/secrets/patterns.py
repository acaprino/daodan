"""Development-only intake of pinned catalogs and Daodan's own patterns.

Readers extract data without installing scanners or sending credentials to validators. Each adapter translates
a candidate into RE2 plus capture, keyword, path and check constraints. The register assigns stable identities,
owns masking decisions and records measured exclusions. See README.md for updates and benchmark policy.
"""
from __future__ import annotations

from collections.abc import Iterable
import hashlib
import json
from pathlib import Path
import re
import tempfile
import tomllib

from . import ENV_PATTERNS, catalog, engine, secretlint, translate
from .catalog import RULES, scanner as scanner, strings as _strings

DATA_DIR = Path(__file__).resolve().parent / "data"
PATH = DATA_DIR / "secret-rules.json"
SCHEMA = "daodan/secret-rules/v3"
GITLEAKS = "https://raw.githubusercontent.com/gitleaks/gitleaks/v8.30.1/config/gitleaks.toml"
BETTERLEAKS = "https://raw.githubusercontent.com/betterleaks/betterleaks/v2.0.3/config"
KINGFISHER = "https://raw.githubusercontent.com/mongodb/kingfisher/v2.22.0/crates/kingfisher-rules/generated/rules"
# Titus's rules are 321 files: its module as the Go module proxy keeps it, which never changes for a version.
TITUS = "https://proxy.golang.org/github.com/praetorian-inc/titus/@v/v1.3.1.zip"
# security-utilities' git tags stop at v1.4.22: a release is a branch (`release/v1.21.0`) and a NuGet package
# (`Microsoft.Security.Utilities.Core`) whose `.nuspec` names the commit, read at that commit.
SECURITY_UTILITIES = ("https://raw.githubusercontent.com/microsoft/security-utilities/"
                      "a164cb750ba9ef7e63760e9aae46c6acda3054f1/GeneratedRegexPatterns")
# The catalogues, in the order their rules are written: each at one version, read from files checked by their sha256.
SOURCES = {
    "secretlint": {"version": secretlint.VERSION, "files": {secretlint.URL: secretlint.SHA256}},
    "betterleaks": {"version": "2.0.3", "files": {
        f"{BETTERLEAKS}/betterleaks.toml": "6c675adc3afd513c5a2b613d3ad6a20784a823809a2c0bc750d2c05d03c3d6de"}},
    "gitleaks": {"version": "8.30.1", "files": {
        GITLEAKS: "e163e53b9e7e8a8511e77271e2b323ed057759542a6d988258afe3a1fa329caf"}},
    "kingfisher": {"version": "2.22.0", "files": {
        f"{KINGFISHER}/kingfisher.yml": "3a2c68046495770d67f43b3a5bba64d4bf585026cd5498717ad835e62c0a5c04",
        f"{KINGFISHER}/veles.yml": "60402de361c9512b392122e5cef9f2f7eba8eaa1fcf93e39369e33c361737ad2"}},
    "titus": {"version": "1.3.1", "files": {
        TITUS: "9994c3762ca6e1167200ee6d537e6898e16cb4d294df35ca582abb0c10d88a40"}},
    "security-utilities": {"version": "1.21.0", "files": {
        f"{SECURITY_UTILITIES}/PreciselyClassifiedSecurityKeys.json":
            "ae989f4fecb8b1fddcea153178d0ef73f4b41bfcbc0d06f7235bac4cc1987f35"}},
    "daodan": {"version": SCHEMA, "files": {}},  # the register's own `patterns`
}
DIALECTS = {"titus": "regexp2", "secretlint": "javascript"}  # `translate`'s dialect of each catalogue's expressions, `re2` when not named
MAX_BYTES = 8 * 1024 * 1024  # upper bound on a downloaded catalogue file (4.6 MB for Titus 1.3.1's module)
# The workflow that rebuilds the catalog from the pinned catalogues on each pull request into `develop` and compares it
# with the committed one: what `check` cannot rewrite offline, the variants read from a catalogue file.
WORKFLOW = ".github/workflows/secret-catalog.yml"
# The keys of a rule that each reader takes, then those it knowingly leaves to the tool (descriptions, scores,
# validators, entropy and other filters, which have no authority over masking: README.md). Any other key is a schema
# change that can move the secret: Betterleaks 2.0 writes `valueGroup` where 1.x wrote `secretGroup`, and a reader that
# skipped it would mask the key name of `sonar-api-token`. `build` stops until the reader is reviewed.
RULE_KEYS = {
    "betterleaks": ({"id", "regex", "keywords", "valueGroup", "path", "skipReport"},
                    {"description", "confidence", "specificity", "filter", "validate", "components", "analyze",
                     "revoke", "tags"}),
    "gitleaks": ({"id", "regex", "keywords", "secretGroup", "path"}, {"description", "entropy", "allowlists"}),
    "kingfisher": ({"id", "pattern", "path", "visible", "betterleaks_secret_group"},
                   {"name", "confidence", "examples", "negative_examples", "references", "min_entropy",
                    "pattern_requirements", "validation", "depends_on_rule", "revocation", "betterleaks_filter",
                    "specificity"}),
    "titus": ({"id", "pattern", "secret_group", "visible", "noisy"},
              {"name", "base_score", "examples", "negative_examples", "references", "categories", "min_entropy",
               "confidence", "pattern_requirements", "validation", "description", "depends_on_rule", "validator"}),
    "security-utilities": ({"Id", "Name", "Pattern", "Signatures", "DetectionMetadata"},
                           {"Label", "CreatedVersion", "LastUpdatedVersion"}),
}
# The flags of security-utilities' `DetectionMetadata` (`src/Microsoft.Security.Utilities.Core/DetectionMetadata.cs`),
# as .NET writes a combination of them. A pattern is read when they hold `FixedSignature`, alone or within
# `Identifiable` (`FixedSignature | EmbeddedChecksum | HighEntropy | HighConfidence`): the owner's choice, rule 30 of
# the benchmark. Another name is a change of the enum: `build` stops until the reader is reviewed.
FLAGS = {"None", "ObsoleteFormat", "HighEntropy", "FixedSignature", "EmbeddedChecksum", "Identifiable",
         "RequiresRotation", "Unclassified", "LowConfidence", "MediumConfidence", "HighConfidence"}
FIXED_SIGNATURE = {"FixedSignature", "Identifiable"}

# Betterleaks's and Gitleaks's generator closes a token with `secretSuffix` (Betterleaks 2.0's
# `internal/rulebuilder/regex.go`, Gitleaks's `cmd/generate/config/utils/generate.go`): a quote, a space, `;` (and `)`
# since Betterleaks 2.0), an escaped line break or the end. A unique token (`uniqueTokenRegex`, Gitleaks's
# `generateUniqueTokenRegex`: `\b(` and the secret before the suffix) followed by `<` (XML, a plist), `&` (a query), `,`,
# `)` (in Gitleaks), `]`, `}`, `>`, `:` (a URL's user, `curl -u`), `[`, `{`, `#` or `@` is then lost: rules 26 and 41
# of the benchmark widen its suffix by those characters (`|` and `(` stay out: Vault's `s.` token then reads minified
# code). The name-bound form keeps it, since its value has no prefix of its own (rule 25). `docs/upstream-gaps.md`
# keeps the row; a pin whose generator writes another suffix fails `test_every_generated_token_ends_at_markup`.
UNIQUE_TOKEN = ("\\b(", "(?i)\\b(")  # how the generator's template starts
SUFFIXES = {"betterleaks": (r"""(?:\\?['"\x60]|[\s;)]|\\[nr]|$)""", r"""(?:\\?['"\x60]|[\s;<>&,)\]}:\[{#@]|\\[nr]|$)"""),
            "gitleaks": (r"""(?:[\x60'"\s;]|\\[nr]|$)""", r"""(?:[\x60'"\s;<>&,)\]}:\[{#@]|\\[nr]|$)""")}


def _reviewed_keys(source: str, rules: list[dict]) -> list[dict]:
    """`rules`, refused when one holds a key `RULE_KEYS` does not list for `source`."""
    taken, left = RULE_KEYS[source]
    for rule in rules:
        unknown = sorted(set(rule) - taken - left)
        if unknown:
            raise ValueError(f"{source}: rule {rule.get('id', rule.get('Id'))} has `{unknown[0]}`, which the reader "
                             "does not know: review the catalogue's schema and `RULE_KEYS` before `build`")
    return rules


def load(path: Path | None = None) -> dict:
    """The register, refused when its schema is not `SCHEMA`."""
    target = PATH if path is None else path
    data = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("schema") != SCHEMA:
        raise ValueError(f"{target.name}: schema is not {SCHEMA}")
    return data


# The YAML forms of a named setting (rule 47 of the benchmark), each a variant `<id>#<form>` of its `dotenv` pattern:
# `yaml` is a map entry (`KEY: value`: Compose's `environment`, GitHub Actions's `env`, GitLab CI's `variables`) or an
# entry whose `value:` is on the next line (Kubernetes's `EnvVar`, `- name: KEY`; GitLab CI's `KEY:`), `yaml-item`
# Compose's list item (`- KEY=value`). Any YAML file: Kubernetes, Compose (`-f`) and CI files take any name. These
# expressions read YAML, a text with a grammar: an exception to AGENTS.md's rule on regular expressions, open for the
# owner's decision (fix-all review, 18 December 2026). PyYAML's composer, already a dependency, gives the range of each
# scalar's node (from its anchor, tag or block indicator on) and reads the forms they miss (a scalar on the next line
# or over several lines, flow collections, block scalars, anchors and tags); so does tree-sitter's YAML grammar, which
# Daodan reads source with. The engine reads every catalogue as RE2 rules over a text, decoded base64 too, and masks
# ranges of it, so either would be a second reader whose ranges go to the masker. Until the owner chooses, the forms
# are rules, as the environment file's is, and what they miss (a block scalar, JSON, TOML) is a known gap with tests
# (`test_a_named_setting_outside_its_read_forms_is_a_known_gap`).
FORMS = ("yaml", "yaml-item")
YAML = r"(?i)\.ya?ml\z"


def _dotenv_rule(rule: dict) -> dict:
    """Turn exact setting names and a value shape into an ordinary, path-scoped catalog variant.

    The masker needs original text ranges, including quotes and comments around the literal. A dotenv
    reader returns decoded values. Use the same filename globs as classification, restricted to literal
    segments and stars, so a change in glob syntax needs review before publishing the next catalog.
    `dotenv` is `True` for an environment file, or one of `FORMS`; every form keeps the three groups (the quotes
    and the value) that `configured_literal` and `mnemonic` read.
    """
    if any("?" in glob or "[" in glob for glob in ENV_PATTERNS):
        raise ValueError("review the dotenv path patterns")
    paths = "|".join(re.escape(glob).replace(r"\*", r"[^/\\]*") for glob in ENV_PATTERNS)
    names = rule.get("keywords")
    if (not _strings(names) or len(set(names)) != len(names)
            or any(not key.isidentifier() or not key.isascii() for key in names)):
        raise ValueError("dotenv keywords must be literal setting names")
    if rule.get("secretGroup") != 2 or not rule.get("regex"):
        raise ValueError("dotenv rules require a value expression and secretGroup 2")
    keys = "|".join(names)
    value = rf"""(["']?)({rule["regex"]})(["']?)[ \t]*(?:#[^\r\n]*)?\r?$"""
    key = rf"""["']?(?:{keys})["']?"""
    forms = {True: (rf"(?m)^[ \t]*(?:export[ \t]+)?(?:{keys})[ \t]*=[ \t]*" + value,
                    rf"(?i)(?:^|[/\\])(?:{paths})\z"),
             "yaml": (rf"(?m)^[ \t]*(?:-[ \t]+)?(?:{key}[ \t]*:[ \t]+|(?:name:[ \t]*{key}|{key}[ \t]*:)"
                      rf"[ \t]*(?:#[^\r\n]*)?\r?\n[ \t]*value:[ \t]+)" + value, YAML),
             "yaml-item": (rf"""(?m)^[ \t]*-[ \t]+(["']?)(?:{keys})=({rule["regex"]})(["']?)[ \t]*(?:#[^\r\n]*)?\r?$""",
                           YAML)}
    form = rule.get("dotenv")
    if form is not True and form not in FORMS:
        raise ValueError("unsupported dotenv form")
    expression, path = forms[form]
    check = rule.get("check", "configured_literal")
    if check not in ("configured_literal", "mnemonic"):
        raise ValueError("unsupported dotenv check")
    return {**rule, "regex": expression, "path": path, "check": check}


def engine_rule(rule: dict, source: str = "betterleaks") -> dict | str:
    """The rule of Daodan's engine (`engine.Rule`'s fields) for one rule of `source`'s catalogue, in Betterleaks's keys
    and `take` (the secret as the tool takes it, where a group does not say it), or why the engine cannot run it: the
    expression and the path as RE2 reads them (`translate.re2`), the secret's group, the keywords."""
    if source == "daodan" and rule.get("dotenv"):
        rule = _dotenv_rule(rule)
    expression, dialect = rule.get("regex"), DIALECTS.get(source, "re2")
    if not isinstance(expression, str) or not expression:
        return "no expression: a rule on file paths"
    suffix, wider = SUFFIXES.get(source, (None, None))
    if suffix and expression.endswith(suffix) and expression.startswith(UNIQUE_TOKEN):
        expression = expression[:-len(suffix)] + wider
    try:
        if source == "secretlint":
            written = secretlint.engine_rule(rule)
            engine.Engine(rules_of([written]))
            return written
        take = rule.get("take") or rule.get("secretGroup") or "first"
        if source == "daodan" and "secretGroup" in rule:
            take = rule["secretGroup"]  # Daodan's group 0 means the whole match.
        # the engine takes the first group of a name; regexp2 reads a name that stands twice as one group
        if isinstance(take, str) and take not in engine.TAKES and take in translate.repeated(expression, dialect):
            return f"the secret taken by the group name `{take}`, which stands more than once"
        written = {"name": f"{source}:{rule['id']}", "expression": translate.re2(expression, dialect),
                   "take": take,
                   "keywords": list(rule.get("keywords") or translate.keywords(expression, dialect))}
        if rule.get("path"):
            written["path"] = translate.re2(rule["path"], dialect)
        if source == "daodan" and "check" in rule:
            written["check"] = rule["check"]
        engine.Engine(rules_of([written]))  # RE2 compiles it
    except (translate.Refused, engine.Refused) as reason:
        return str(reason)
    return written


def _betterleaks(files: list[bytes]) -> list[dict]:
    """Betterleaks's rules, the secret as its scanner takes a match's value: `valueGroup` (`config/rule.go`), the group
    it names when above 0, which leaves no value when it does not take part; else the first group that matched with
    some text, else the whole match (`captureSpan` in `scan/spans.go`: `take: "first"`)."""
    rules = _reviewed_keys("betterleaks", tomllib.loads(files[0].decode("utf-8"))["rules"])
    return [{**rule, "take": rule["valueGroup"]} if rule.get("valueGroup") else rule for rule in rules]


def _gitleaks(files: list[bytes]) -> list[dict]:
    return _reviewed_keys("gitleaks", tomllib.loads(files[0].decode("utf-8"))["rules"])


def _kingfisher(files: list[bytes]) -> list[dict]:
    """Kingfisher's rules in Betterleaks's keys. A rule it does not show (`visible: false`) is a part of another, as
    one Betterleaks never reports alone. The secret is the group `betterleaks_secret_group` names (0: the first, as
    in Betterleaks), else as Kingfisher chooses it (`find_secret_capture` of `kingfisher-scanner`): the group named
    `TOKEN`, else the first named one (Kingfisher: the first that matched), else the first."""
    import yaml
    read = []
    for text in files:
        for rule in _reviewed_keys("kingfisher", yaml.safe_load(text.decode("utf-8"))["rules"]):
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
    the group `secret_group` names, else as `SecretCapture` takes it in each match (`take: participating`)."""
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
        for rule in _reviewed_keys("titus", yaml.safe_load(text.decode("utf-8"))["rules"]):
            read.append({"id": rule["id"], "regex": rule["pattern"], "take": rule.get("secret_group") or "participating",
                         "skipReport": rule.get("visible") is False or bool(rule.get("noisy")) or rule["id"] not in listed})
    return read


def _security_utilities(files: list[bytes]) -> list[dict]:
    """Microsoft security-utilities' patterns (`PreciselyClassifiedSecurityKeys.json`, which its command
    `ExportDetectionsCommand` writes) in Betterleaks's keys, each under its `Id` and `Name`: one `Id` names two
    patterns. The secret is the group `refine`, else the whole match (`RegexPattern.GetDetections`,
    `CachedDotNetRegex`); the keywords are its `Signatures`, of which one must occur before the pattern runs (there in
    their case). A pattern whose flags lack `FixedSignature` is reported with them, never taken."""
    read = []
    for rule in _reviewed_keys("security-utilities", json.loads(files[0])):
        flags = {flag.strip() for flag in rule["DetectionMetadata"].split(",")}
        if flags - FLAGS:
            raise ValueError(f"security-utilities: {rule['Id']} has the flag `{sorted(flags - FLAGS)[0]}`, which the "
                             "reader does not know: review `DetectionMetadata.cs` and `FLAGS` before `build`")
        try:
            named = translate.names(rule["Pattern"])
        except translate.Refused:  # `engine_rule` says why
            named = {}
        left = not flags & FIXED_SIGNATURE and f"no fixed signature: {rule['DetectionMetadata']}"
        read.append({"id": f"{rule['Id']}.{rule['Name']}", "regex": rule["Pattern"],
                     "take": "refine" if "refine" in named else 0, "skipReport": left,
                     "keywords": list(dict.fromkeys(literal.lower() for literal in rule.get("Signatures") or ()))})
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


def _daodan(files: list[bytes]) -> list[dict]:
    """The register's own `patterns`, each named setting (`dotenv`) followed by its YAML forms (`FORMS`), `<id>#<form>`:
    the register gives each its identity and overrides, as it does the pattern's."""
    read = []
    for pattern in load()["patterns"]:
        read.append(pattern)
        if pattern.get("dotenv") is True:
            read.extend({**pattern, "id": f"{pattern['id']}#{form}", "dotenv": form} for form in FORMS)
    return read


READERS = {"secretlint": _secretlint, "gitleaks": _gitleaks, "betterleaks": _betterleaks, "kingfisher": _kingfisher, "titus": _titus,
           "security-utilities": _security_utilities, "daodan": _daodan}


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


def entries(register: dict, source: str, rules: list[dict], *, report: dict | None = None) -> list[dict]:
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
    # Gitleaks is the predecessor of Betterleaks. Its divergent variants need a separate comparison before adoption.
    reviewed = {ref for refs in register.get("identities", {}).values() for ref in refs}
    for rule in rules:
        ref = f"{source}:{rule['id']}"
        if rule["id"] in left_out:
            reason = "excluded"
        elif rule.get("skipReport") and rule["id"] not in components:  # the reader's reason, when it gives one
            reason = (rule["skipReport"] if isinstance(rule["skipReport"], str)
                      else "component or outside the default set")
        else:
            entry = engine_rule(rule, source)
            if not isinstance(entry, dict):
                reason = "unsupported: " + entry
            elif source == "gitleaks" and ref not in reviewed:
                reason = "pending comparison"
            else:
                written.append(entry)
                continue
        if report is not None:
            report[ref] = reason
    return written


def rules_of(written: Iterable[dict]) -> list[engine.Rule]:
    """The engine's rules of `written`, as `engine_rule` writes them."""
    return [engine.Rule(**{**rule, "keywords": tuple(rule["keywords"])}) for rule in written]


def _validate(register: dict) -> None:
    for key, kind in (("secretlint", str), ("patterns", dict)):
        value = register.get(key)
        if not isinstance(value, list) or not all(isinstance(item, kind) and item for item in value):
            raise ValueError(f"{PATH.name}: `{key}` must be a list of {kind.__name__}")
    for pattern in register["patterns"]:
        if not (all(isinstance(pattern.get(key), str) and pattern[key] for key in ("id", "regex", "source"))
                and _strings(pattern.get("keywords"))):
            raise ValueError(f"{PATH.name}: each of `patterns` must hold `id`, `regex`, `keywords` and `source`")
    for source in (name for name in SOURCES if name not in ("secretlint", "daodan")):
        left_out = register[source].get("except") if isinstance(register.get(source), dict) else None
        if not isinstance(left_out, dict) or not all(isinstance(why, str) and why for why in left_out.values()):
            raise ValueError(f"{PATH.name}: `{source}` must hold `except`, each rule id with the harm that keeps it out")
        elif "components" in register[source] and not _strings(register[source]["components"]):
            raise ValueError(f"{PATH.name}: `{source}.components` must be a list of rule ids")
        both = sorted(set(register[source].get("components", ())) & set(left_out))
        if both:  # a part is taken (`components`) or left out with its harm (`except`), never both
            raise ValueError(f"{PATH.name}: `{source}` names {both[0]} both under `components` and under `except`")
    if not isinstance(register["identities"], dict) or not register["identities"]:
        raise ValueError("the catalog needs identities")
    if not register["secretlint"]:
        raise ValueError("secretlint names no rule")
    origins = set()
    for name, refs in register["identities"].items():
        if not _strings(refs) or not name or ":" in name:
            raise ValueError(f"invalid identity {name}")
        for ref in refs:
            if ref in origins:
                raise ValueError(f"duplicate assignment: {ref}")
            origins.add(ref)
    for ref, override in register["overrides"].items():
        if (ref not in origins or not isinstance(override, dict) or not override
                or set(override) - {"take", "path", "behind", "prefer_over"}):
            raise ValueError(f"invalid override: {ref}")
        if "prefer_over" in override and (not isinstance(override["prefer_over"], str)
                                          or override["prefer_over"] not in register["identities"]):
            raise ValueError(f"unknown attribution target: {ref}")


def engine_rules(taken: dict[str, list[dict]], register: dict) -> dict:
    """One identity per secret. Only variants with identical execution semantics share a matcher."""
    _validate(register)
    candidates = {}
    for source, entries_of_source in taken.items():
        rows = secretlint.variants(entries_of_source) if source == "secretlint" else entries_of_source
        for row in rows:
            fields = dict(row)
            ref = fields.pop("name")
            if not ref.startswith(source + ":") or ref in candidates:
                raise ValueError(f"invalid or repeated candidate: {ref}")
            fields.update(register["overrides"].get(ref, {}))
            candidates[ref] = fields
    rules = {}
    for name, refs in sorted(register["identities"].items()):
        variants = {}
        for ref in refs:
            if ref not in candidates:
                raise ValueError(f"{name}: missing candidate {ref}")
            fields = candidates.pop(ref)
            variant = variants.setdefault(catalog.digest(fields), {"from": [], **fields})
            variant["from"].append(ref)
        rules[name] = list(variants.values())
    if candidates:
        raise ValueError("assign an identity or review an exclusion: " + ", ".join(sorted(candidates)))
    data = {"schema": catalog.SCHEMA, "sources": SOURCES, "register": catalog.digest(register),
            "placeholders": register["placeholders"], "rules": rules}
    return {**data, "sha256": catalog.digest(data)}


def rules(path: Path | None = None, *, by_origin: bool = False) -> list[engine.Rule]:
    return catalog.rules(catalog.read(RULES if path is None else path), by_origin=by_origin)


def _verify(data: dict, register: dict) -> None:
    expected = register["identities"]
    actual = {name: sorted(ref for variant in variants for ref in variant["from"])
              for name, variants in data["rules"].items()}
    if (data["register"] != catalog.digest(register) or data["sources"] != SOURCES
            or data["placeholders"] != register["placeholders"] or not actual
            or actual != {name: sorted(refs) for name, refs in expected.items()}):
        raise ValueError("source pins, register or identities differ")
    # What the register writes by itself is written again here, offline: Daodan's own variants, read as `build` reads
    # them (`READERS`, with each named setting's YAML forms), and every override. A variant read from a pinned
    # catalogue needs its file: `build` rewrites it, and the catalog workflow compares.
    variants = {ref: variant for rows in data["rules"].values() for variant in rows for ref in variant["from"]}
    for entry in entries(register, "daodan", READERS["daodan"]([])):
        ref = entry.pop("name")
        if {key: value for key, value in variants[ref].items() if key != "from"} != {
                **entry, **register["overrides"].get(ref, {})}:
            raise ValueError(f"{ref} is not the variant the register writes")
    for ref, override in register["overrides"].items():
        if any(variants[ref].get(key) != value for key, value in override.items()):
            raise ValueError(f"{ref} does not hold its override")
    catalog.compile_catalog(data)


def _changes(previous: dict, current: dict) -> dict:
    """IDs only. Include a provenance-only change so that reviewers see a retired upstream rule too."""
    return {"added": sorted(current.keys() - previous.keys()),
            "removed": sorted(previous.keys() - current.keys()),
            "changed": sorted(name for name in previous.keys() & current.keys() if previous[name] != current[name])}


def build(fetched: Iterable[Path] = (), *, report: Path | None = None) -> Path:
    """Validate the complete candidate set before replacing the shipped catalog."""
    fetched = list(fetched)
    if report and report.resolve() in {RULES.resolve(), PATH.resolve()}:
        raise ValueError("choose a separate file for the intake report")
    pinned = {sha256 for source in SOURCES.values() for sha256 in source["files"].values()}
    for path in fetched:
        if hashlib.sha256(path.read_bytes()).hexdigest() not in pinned:
            raise ValueError(f"{path}: not a catalogue file of {PATH.name}'s sources (sha256 differs)")
    register = load()
    _validate(register)
    skipped = {}
    taken = {}
    for source in SOURCES:
        raw = files(source, fetched)
        taken[source] = entries(register, source, READERS[source](raw), report=skipped)
        if source == "betterleaks" and report:
            upstream = _placeholders(raw[0])
    data = engine_rules(taken, register)
    _verify(data, register)
    if report:
        try:
            previous = catalog.read(RULES)["rules"]
        except (OSError, ValueError):  # First build or recovery from a damaged catalog.
            previous = None
        intake = {"skipped": skipped, "upstream_placeholders": upstream,
                  "changes": _changes(previous, data["rules"]) if isinstance(previous, dict) else None}
        report.write_text(json.dumps(intake, indent=1) + "\n", encoding="utf-8")
    # A build killed here leaves its folder: the prefix is in `.gitignore`, so it is never committed or packaged.
    with tempfile.TemporaryDirectory(dir=RULES.parent, prefix=".secret-patterns-") as temp:
        path = Path(temp) / RULES.name
        path.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
        path.replace(RULES)
    return RULES


def check() -> list[str]:
    """Offline integrity, policy and mapping checks; Daodan's own variants and the overrides are written again from the
    register. The variants read from the pinned catalogues need their files: `WORKFLOW` rebuilds and compares them."""
    try:
        register = load()
        _validate(register)
        _verify(catalog.read(RULES), register)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        return [f"{RULES.name} is not what `daodan secrets build` writes from {PATH.name} and its catalogues: {error}"]
    return []
