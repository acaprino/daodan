"""The language of a file: its extension, then the rules of that extension in their order, then the extension's own
language, the declared fallback.

Three fixed steps over three registers, all data (`daodan/formats/data/`): `file-formats.json` (the extensions Daodan
reads and their language), `linguist-catalog.json` (what Linguist calls each, the initial base this module started from)
and `language-rules.toml` (the rules a literal comparison can ask). A rule that a literal comparison cannot ask is a
class in `rules/`. Rules answer in Linguist's names; the register joins a name to Daodan's language, and a name it
joins to none is a file the snapshot does not read (`language` None).

A rule outside its schema does not load, and the error names its field. `problems()` says what the samples of the
rules and the catalogue disagree on.
"""
from __future__ import annotations

from dataclasses import dataclass
import functools
import json
from pathlib import Path, PurePath
import re
import tomllib

from . import register
from .rules import CLASSES

RULES_PATH = register.DATA_DIR / "language-rules.toml"
CATALOGUE_PATH = register.DATA_DIR / "linguist-catalog.json"
TESTS = ("starts-with", "contains")
FIELDS = {"id": str, "extensions": list, "language": str, "test": str, "texts": list, "why": str, "source": str,
          "yes": list, "no": list}
OPTIONAL = {"ignore-case": bool}
# The characters of a text a rule reads (`text[:MAX_CHARS]` cuts characters, not bytes; `source_files.MAX_PARSE_BYTES`
# counts bytes: a test holds the two numbers equal). Above it the snapshot parses no file, so no rule reads its text,
# and a rule costs in line with this bound.
MAX_CHARS = 2_000_000
EXTENSION = "extension"  # `decided_by` when no rule answered
# Linguist's name to Daodan's language; a name absent here is not read.
LANGUAGE_OF = {name: language for language, names in register.LINGUIST_NAMES.items() for name in names}


@dataclass(frozen=True)
class Detection:
    language: str | None  # Daodan's language; None for a file the snapshot does not read
    decided_by: str  # `EXTENSION`, or the id of the rule that answered


def _is_ident(ch: str) -> bool:
    return ch.isalnum() or ch == "_"


def _contains_token(text: str, token: str) -> bool:
    """Substring match, requiring identifier boundaries for single-identifier tokens."""
    if not all(_is_ident(ch) for ch in token):
        return token in text
    start = 0
    length = len(token)
    end_limit = len(text)
    while True:
        idx = text.find(token, start)
        if idx < 0:
            return False
        before_ok = idx == 0 or not _is_ident(text[idx - 1])
        after_pos = idx + length
        after_ok = after_pos == end_limit or not _is_ident(text[after_pos])
        if before_ok and after_ok:
            return True
        start = idx + 1


class LiteralRule:
    """A rule of `language-rules.toml`: one comparison on literal words."""

    def __init__(self, card: dict):
        name = card.get("id") if isinstance(card.get("id"), str) else "a rule without an id"
        for field in card:
            if field not in FIELDS and field not in OPTIONAL:
                raise ValueError(f"{name}: unknown field `{field}`")
        for field, kind in FIELDS.items():
            if not isinstance(card.get(field), kind) or not card[field]:
                raise ValueError(f"{name}: `{field}` is missing, empty or not a {kind.__name__}")
        for field, kind in OPTIONAL.items():
            if field in card and not isinstance(card[field], kind):
                raise ValueError(f"{name}: `{field}` is not a {kind.__name__}")
        for field in ("extensions", "texts", "yes", "no"):
            if not all(isinstance(item, str) and item for item in card[field]):
                raise ValueError(f"{name}: `{field}` holds something that is not a text")
        if card["test"] not in TESTS:
            raise ValueError(f"{name}: `test` is not one of {', '.join(TESTS)}")
        unknown = [extension for extension in card["extensions"] if extension not in register.SOURCES]
        if unknown:
            raise ValueError(f"{name}: `extensions` names {', '.join(unknown)}, which file-formats.json does not read")
        self.id, self.extensions, self.why, self.source = name, tuple(card["extensions"]), card["why"], card["source"]
        self.languages = (card["language"],)
        self.yes, self.no = tuple((text, card["language"]) for text in card["yes"]), tuple(card["no"])
        self._starts, self._fold = card["test"] == "starts-with", card.get("ignore-case", False)
        self._texts = tuple(text.lower() if self._fold else text for text in card["texts"])

    def decide(self, text: str) -> str | None:
        if self._fold:
            text = text.lower()
        found = text.lstrip().startswith(self._texts) if self._starts else any(_contains_token(text, word) for word in self._texts)
        return self.languages[0] if found else None


def load(cards: list[dict], classes=CLASSES) -> dict[str, tuple]:
    """The rules of each extension, in their order: the cards, then the classes. Two rules with one id are refused."""
    rules = [LiteralRule(card) for card in cards] + list(classes)
    ids = [rule.id for rule in rules]
    for name in ids:
        if ids.count(name) > 1:
            raise ValueError(f"{name}: two rules have this id")
    by_extension: dict[str, list] = {}
    for rule in rules:
        for extension in rule.extensions:
            by_extension.setdefault(extension, []).append(rule)
    return {extension: tuple(found) for extension, found in by_extension.items()}


with RULES_PATH.open("rb") as _handle:
    RULES = load(tomllib.load(_handle).get("rule", []))


@functools.cache
def _catalogue() -> dict:
    """Lazy-loaded `linguist-catalog.json`, so `build` can regenerate it even if missing or corrupt."""
    with CATALOGUE_PATH.open(encoding="utf-8") as handle:
        return json.load(handle)


def clear_catalogue_cache() -> None:
    """Drop the cached `linguist-catalog.json` contents after rebuilding the file."""
    _single_names.cache_clear()
    linguist_expressions.cache_clear()
    _catalogue.cache_clear()


@functools.cache
def linguist_expressions() -> dict[str, re.Pattern]:
    """Linguist's expressions of each list of paths (`vendor`, `documentation`), joined as Linguist joins them
    (`Regexp.union`). A path is text with no grammar, so an expression is allowed on it (`AGENTS.md`); `catalog.check`
    proves each compiles with `re`. An expression that holds for a dot directory the perimeter enters
    (`register.READ_DOT_DIRECTORIES`) is left out: Linguist's `(^|/)\\.github/` keeps CI configuration out of its
    language statistics, and that configuration is the project's own, the stack tool's evidence."""
    return {table: re.compile("|".join(expression for expression in _catalogue()[table]
                                       if not any(re.search(expression, name + "/")
                                                  for name in register.READ_DOT_DIRECTORIES)))
            for table in ("vendor", "documentation")}


@functools.cache
def _single_names(table: str) -> dict[str, str]:
    return {key.casefold(): names[0] for key, names in _catalogue()[table].items() if len(names) == 1}


def unambiguous_formats(path: PurePath) -> tuple[str, ...]:
    """Single matches among accepted formats, by suffix then file name, ignoring case.

    `linguist_name` also covers unread files and stops at the first matching table.
    """
    return tuple(name for table, key in (("extensions", path.suffix), ("filenames", path.name))
                 if (name := _single_names(table).get(key.casefold())))


def linguist_name(path: Path) -> list[str]:
    """What Linguist calls the file at `path`, from its catalogue alone: the file name, else the suffix. A suffix
    several languages list answers all of them, in Linguist's order: choosing one takes Linguist's heuristics, which
    are not applied here. An empty list is a name Linguist does not list."""
    catalogue = _catalogue()
    for table in ("filenames", "unread_filenames"):
        if catalogue[table].get(path.name):
            return list(catalogue[table][path.name])
    for table in ("extensions", "unread_extensions"):
        if catalogue[table].get(path.suffix.lower()):
            return list(catalogue[table][path.suffix.lower()])
    return []


def linguist_files(name: str) -> tuple[list[str], list[str]]:
    """The file names and the extensions Linguist gives the language `name`, from its catalogue alone."""
    catalogue = _catalogue()
    return ([file for table in ("filenames", "unread_filenames") for file, names in catalogue[table].items()
             if name in names],
            [suffix for table in ("extensions", "unread_extensions") for suffix, names in catalogue[table].items()
             if name in names])


def linguist_type(name: str) -> str:
    """The type Linguist gives a language (programming, data, markup, prose); `Unknown` for a name it does not give."""
    return _catalogue()["types"].get(name) or "Unknown"


def detect(path: Path, text: str | None = None, rules: dict[str, tuple] | None = None) -> Detection:
    """The language of the file at `path` whose text is `text`; without the text, its extension's."""
    suffix = path.suffix.lower()
    if text is not None:
        for rule in (RULES if rules is None else rules).get(suffix, ()):
            name = rule.decide(text[:MAX_CHARS])
            if name is not None:
                return Detection(LANGUAGE_OF.get(name), rule.id)
    return Detection(register.SOURCES.get(suffix), EXTENSION)


def detect_language(path: Path, content: str | None = None) -> str | None:
    """The canonical language identifier of `path` (disambiguated on `content` when given), or None if unsupported."""
    return detect(path, content).language


def problems(rules: dict[str, tuple] | None = None, catalogue: dict | None = None) -> list[str]:
    """What breaks the rules' own cards, one line each: a rule with no sample of one outcome, a sample another rule
    of the same extension answers first or otherwise, a `no` sample the rule answers, and, given the catalogue's
    `extensions`, a language Linguist does not list for the extension."""
    rules = RULES if rules is None else rules
    found = []
    for rule in {rule.id: rule for group in rules.values() for rule in group}.values():
        if not rule.yes or not rule.no:
            found.append(f"{rule.id}: needs a sample of each outcome, `yes` and `no`")
        if hasattr(rule, "parser_available") and not rule.parser_available():
            found.append(f"{rule.id}: no C/C++ parser bound; run `daodan formats check` or bind `header.PARSER`")
            continue
        for text in rule.no:
            if rule.decide(text) is not None:
                found.append(f"{rule.id}: answers a `no` sample: {text[:40]!r}")
        for extension in rule.extensions:
            for text, name in rule.yes:
                got = detect(Path("sample" + extension), text, rules)
                if got != Detection(LANGUAGE_OF.get(name), rule.id):
                    found.append(f"{rule.id}: on {extension} a `yes` sample is decided by {got.decided_by} "
                                 f"as {got.language}: {text[:40]!r}")
            listed = (catalogue or {}).get(extension) or []
            for name in rule.languages:
                if listed and name not in listed:
                    found.append(f"{rule.id}: Linguist does not list {name} for {extension} ({', '.join(listed)})")
    return found
