"""Daodan's own engine for the secret rules (`daodan.secrets.engine`): it runs each rule as its catalogue wrote it.

The rules of Betterleaks, Kingfisher and Titus are data: an RE2 expression, the group that holds the secret, the
keywords a text must hold for the rule to run, and the paths it reads. The owner's decision of 16 December 2026:
Daodan runs them in an engine of its own, as `daodan.formats` reads Linguist's catalogue with Daodan's code, rather than
in Secretlint's pattern rule, which masks the whole match of a JavaScript expression and so needed each rule's context
written as a lookbehind (slow in JavaScriptCore). Here a rule runs in RE2 itself, the engine Betterleaks compiles its
rules with: the match is the rule's own, and the secret is the group its tool takes (`Rule.take`).

How: the keywords of every rule go in one Aho-Corasick automaton, which finds in one pass over the lower-cased text
which rules can match (`Engine.findings`); each of those runs over the UTF-8 bytes of the text, and the secret's
offsets in bytes become offsets in characters for the mask. A rule without keywords runs on every text.

Memory and time: RE2 matches in time linear in the text, and each expression keeps the memory RE2's options give it
(`MEMORY`); a rule that needs more falls back to RE2's slower matcher, never to backtracking.

Evaluated: Python's `re` (it backtracks, and the catalogues are written for RE2); `re2.Set`, every rule in one pass
(measured on 16 December 2026: 17.9 s on a 3 MB bundle, against 4.2 s rule by rule); keywords checked rule by rule
in Python (44.7 s of 59 on one project, against one automaton pass); Hyperscan as Kingfisher uses it (no wheel for
Windows).
"""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field

import ahocorasick
import re2

MEMORY = 64 << 20  # bytes each expression may use for its automata before RE2 falls back to its slower matcher
TAKES = ("first", "titus")  # a tool's choice of the secret among the groups that matched (`Rule.take`)


class Refused(ValueError):
    """Why a rule does not run."""


@dataclass(frozen=True)
class Rule:
    """One rule as its catalogue writes it. `take` is the group that holds the secret, by number or name; or `first`,
    the first group that matched with some text (Betterleaks's `detect.go`), else the whole match; or `titus`, as
    Titus's `SecretCapture` takes it (`_titus_secret`). `path` is an RE2 expression on the text's file name."""

    name: str
    expression: str
    take: int | str = "first"
    keywords: tuple[str, ...] = ()
    path: str | None = None


@dataclass(frozen=True)
class Finding:
    """The secret one rule found: its offsets in characters, end excluded."""

    rule: str
    start: int
    end: int


@dataclass(frozen=True)
class _Compiled:
    rule: Rule
    pattern: object
    path: object | None
    take: int | str
    names: dict[int, str] = field(default_factory=dict)


def _compiled(rule: Rule) -> _Compiled:
    options = re2.Options()
    options.log_errors, options.max_mem = False, MEMORY
    try:
        pattern = re2.compile(rule.expression.encode("utf-8"), options)
        path = re2.compile(rule.path, options) if rule.path else None
    except re2.error as error:
        raise Refused(f"{rule.name}: RE2 does not read it: {error}") from None
    names = {number: name.decode("utf-8") for name, number in pattern.groupindex.items()}  # bytes, as the pattern
    take = rule.take
    if isinstance(take, str) and take not in TAKES:
        take = next((number for number, name in names.items() if name == take), None)
    if take is None or isinstance(take, int) and not 0 <= take <= pattern.groups:
        raise Refused(f"{rule.name}: no group {rule.take}")
    return _Compiled(rule, pattern, path, take, names)


def _titus_secret(match, names: dict[int, str]) -> tuple[int, int]:
    """The span of the secret as Titus's `SecretCapture` (`pkg/matcher/postfilter.go`) takes it, of the groups that
    took part in the match: the one named `token` in any case, else the only named one, else the second, else the
    first, else the whole match."""
    taking = [number for number in range(1, match.re.groups + 1) if match.start(number) >= 0]
    named = [number for number in taking if number in names]
    token = [number for number in named if names[number].lower() == "token"]
    chosen = token or (named if len(named) == 1 else taking[1:2] or taking[:1])
    return match.span(chosen[0]) if chosen else match.span()


def _secret(compiled: _Compiled, match) -> tuple[int, int]:
    take = compiled.take
    if take == "titus":
        return _titus_secret(match, compiled.names)
    if take == "first":
        for number in range(1, match.re.groups + 1):
            start, end = match.span(number)
            if end > start:
                return start, end
        return match.span()
    return match.span(take)


def _characters(data: bytes, offsets: set[int]) -> dict[int, int]:
    """Each byte offset of `offsets`, a character boundary of `data`, as an offset in characters."""
    found, characters, last = {}, 0, 0
    for offset in sorted(offsets):
        characters += len(data[last:offset].decode("utf-8", "surrogatepass"))
        found[offset], last = characters, offset
    return found


class Engine:
    """The rules, compiled once; `findings` runs those a text can match."""

    def __init__(self, rules: Iterable[Rule]) -> None:
        self.rules = [_compiled(rule) for rule in rules]
        self._always = [index for index, compiled in enumerate(self.rules) if not compiled.rule.keywords]
        self._keywords = ahocorasick.Automaton()
        by_keyword: dict[str, list[int]] = {}
        for index, compiled in enumerate(self.rules):
            for keyword in compiled.rule.keywords:
                by_keyword.setdefault(keyword.lower(), []).append(index)
        for keyword, indexes in by_keyword.items():
            self._keywords.add_word(keyword, tuple(indexes))
        if by_keyword:
            self._keywords.make_automaton()

    def _candidates(self, text: str, name: str) -> list[_Compiled]:
        indexes = set(self._always)
        if self._keywords.kind == ahocorasick.AHOCORASICK:
            for _end, found in self._keywords.iter(text.lower()):
                indexes.update(found)
        return [self.rules[index] for index in sorted(indexes)
                if self.rules[index].path is None or (name and self.rules[index].path.search(name))]

    def by_name(self, name: str) -> bool:
        """Whether a rule that reads only some files reads one called `name`."""
        return any(compiled.path is not None and compiled.path.search(name) for compiled in self.rules)

    def findings(self, text: str, name: str = "") -> list[Finding]:
        """The secrets of `text`, which comes under the file name `name`, in the order of the rules and of the text."""
        data = text.encode("utf-8", "surrogatepass")
        spans = []
        for compiled in self._candidates(text, name):
            for match in compiled.pattern.finditer(data):
                start, end = _secret(compiled, match)
                if end > start:
                    spans.append((compiled.rule.name, start, end))
        characters = _characters(data, {offset for _rule, start, end in spans for offset in (start, end)})
        return [Finding(rule, characters[start], characters[end]) for rule, start, end in spans]
