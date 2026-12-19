"""Daodan's Python engine for the canonical secret catalog.

The catalog supplies an RE2 expression, capture policy, optional path and checks, and prefilter keywords for
each variant. All variants of the same credential share its name. Duplicate intervals of one identity collapse.

How: the keywords of every rule go in one Aho-Corasick automaton, which finds in one pass over the lower-cased text
which rules can match (`Engine.findings`); each of those runs over the UTF-8 bytes of the text, and the secret's
offsets in bytes become offsets in characters for the mask. A rule without keywords runs on every text. A secret that
matches Daodan's placeholder policy is ignored across all variants.

Encoded secrets: a secret written in base64 (a Kubernetes Secret's `data`, a `.dockerconfigjson`, a key block passed
as one line) is no secret to a rule, and as plain to a reader as the text it encodes. The engine that masks
(`decode=True`, the runtime catalogue) decodes each run of base64 or base64url that is UTF-8 text without control
characters, finds the secrets of that text with the same rules, at most `DECODE_DEPTH` times nested, and reports each
under its rule at the base64 characters that encode it: the groups of four that hold its bytes. As gitleaks
(`--max-decode-depth`, 5 by default in 8.30.1), Betterleaks, Kingfisher and TruffleHog do, which report a decoded
secret at its encoded place. A run is found by an expression (base64 has no grammar) and decoded by Python's `binascii`;
gitleaks's decoder is Go code that Python cannot call. Not decoded: a run broken across lines (MIME's 76 columns),
percent-encoding and hex. Of the 4.3 million runs of the 80 projects of the benchmark, 300 are text: the expression
leaves out a run whose first digit cannot begin text (`_runs`), and a length one more than a multiple of four is no
base64, before any run is decoded (rule 38 of `benchmarks/secret-detection/README.md`).

Memory and time: RE2 matches in time linear in the text, and each expression keeps the memory RE2's options give it
(`MEMORY`); a rule that needs more falls back to RE2's slower matcher, never to backtracking. Beside a text the engine
holds its UTF-8 bytes, and its lower case in bytes while a rule of lines runs; the keywords are looked for a piece of
the text at a time (`PIECE`), as CPython lowers a text outside ASCII and pyahocorasick reads one in four bytes a
character.

Evaluated: Python's `re` (it backtracks, and the catalogues are written for RE2); `re2.Set`, every rule in one pass
(measured on 16 December 2026: 17.9 s on a 3 MB bundle, against 4.2 s rule by rule); keywords checked rule by rule
in Python (44.7 s of 59 on one project, against one automaton pass); Hyperscan as Kingfisher uses it (no wheel for
Windows).
"""
from __future__ import annotations

import binascii
import functools
from collections.abc import Iterable
from dataclasses import dataclass, field

import ahocorasick
import re2

from . import checks

MEMORY = 64 << 20  # bytes each expression may use for its automata before RE2 falls back to its slower matcher
DECODE_DEPTH = 2  # base64 inside base64: a `.dockerconfigjson` holds an `auth` in base64 of its own
PIECE = 1 << 20  # characters of a text the keyword automaton reads at a time (`Engine._candidates`)
BASE64_RUN = rb"[A-Za-z0-9+/_\-]{16,}={0,2}"  # gitleaks's run (`detect/codec/encodings.go`): 12 bytes or more
DIGITS = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"  # RFC 4648's, each at its value
TAKES = ("first", "participating")  # a tool's choice of the secret among the groups that matched (`Rule.take`)


class Refused(ValueError):
    """Why a rule does not run."""


@dataclass(frozen=True)
class Rule:
    """One rule as its catalogue writes it. `take` is the group that holds the secret, by number or name; or `first`,
    the first group that matched with some text (Betterleaks's `captureSpan`), else the whole match; or `participating`, as
    Titus's `SecretCapture` takes it (`_participating_secret`). `path` is an RE2 expression on the text's file name.

    A rule written from JavaScript (`translate.javascript`, Secretlint's) has `behind`, how many characters before the
    secret its lookbehind takes: the next match is looked for from the secret's end, stepped back by those, as
    JavaScript's `g` looks from the end of the match it gives (the secret); without it, from the match's end, as Go's
    and Rust's `FindAll` do. `line`: it runs on each line that holds one of its keywords, alone, as Secretlint's
    patterns of scope `line`. `check`: a check of `daodan.secrets.checks` that a match must pass, by name.
    `prefer_over` identifies a less specific rule for the very same interval, when both report it."""

    name: str
    expression: str
    take: int | str = "first"
    keywords: tuple[str, ...] = ()
    path: str | None = None
    behind: int | None = None
    line: bool = False
    check: str | None = None
    prefer_over: str | None = None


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
    resume: object | None = None  # `Rule.behind`'s pattern after the first match: see `_compiled`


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
    if rule.behind is not None and take in TAKES:
        raise Refused(f"{rule.name}: resumed matches need an explicit group")
    if rule.line and not rule.keywords:  # its keywords choose its lines: without them it never runs
        raise Refused(f"{rule.name}: a rule of lines needs keywords")
    if take is None or isinstance(take, int) and not 0 <= take <= pattern.groups:
        raise Refused(f"{rule.name}: no group {rule.take}")
    if rule.check == "configured_literal" and (path is None or (pattern.groups, take) not in ((1, 1), (3, 2))):
        raise Refused(f"{rule.name}: configured literals need a file scope and a single value with optional quote groups")
    if rule.check == "mnemonic" and (path is None or (pattern.groups, take) != (3, 2)):
        raise Refused(f"{rule.name}: mnemonic needs a file scope and a value between quote groups")
    # After a match JavaScript looks again from `lastIndex`, and its lookbehind there reads the character before it.
    # The lookbehind is written `(?:\A|[^…])` (`translate._edge`): searched from offset 0, RE2 takes `\A` and a
    # secret already found, never the character it should read. Past the first match the text's start is no context.
    if rule.behind is not None:
        resume_expr = rule.expression.replace("\\A|", "", 1)
        resume = pattern if resume_expr == rule.expression else re2.compile(resume_expr.encode("utf-8"), options)
    else:
        resume = None
    return _Compiled(rule, pattern, path, take, names, resume)


def _participating_secret(match, names: dict[int, str]) -> tuple[int, int]:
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
    if take == "participating":
        return _participating_secret(match, compiled.names)
    if take == "first":
        for number in range(1, match.re.groups + 1):
            start, end = match.span(number)
            if end > start:
                return start, end
        return match.span()
    return match.span(take)


def _step(data: bytes, offset: int, characters: int) -> int:
    """`offset` moved by `characters` UTF-8 characters, back when negative, within `data`."""
    while characters < 0 and offset > 0:
        offset -= 1
        if data[offset] & 0xC0 != 0x80:
            characters += 1
    while characters > 0 and offset < len(data):
        offset += 1
        while offset < len(data) and data[offset] & 0xC0 == 0x80:
            offset += 1
        characters -= 1
    return offset


def _matches(compiled: _Compiled, data: bytes, first=None):
    """Each match of `compiled` in `data` with its secret's span, as the rule's own engine walks the text. `first`: its
    first match, already searched from the text's start."""
    behind = compiled.rule.behind
    if behind is None:
        # Go's and Rust's `FindAll` look again from the match's end. A rule that reads the character after its secret
        # (`(?:['"\s;]|\z)`) would then take the separator of two adjacent secrets, and the second secret, which needs
        # it before itself, would be lost: the search goes on from the secret's end. RE2 reads the text before the
        # offset as context, so `\A` and `\b` keep their meaning there.
        last, match = 0, first
        while last <= len(data):
            if match is None:
                match = compiled.pattern.search(data, last)
                if match is None:
                    return
            start, end = _secret(compiled, match)
            yield match, (start, end)
            nxt = end if end > start else max(match.end(), _step(data, match.start(), 1))
            if nxt <= last:
                return
            last, match = nxt, None
        return
    last, pattern = 0, compiled.pattern  # JavaScript's `lastIndex`
    while last <= len(data):
        match = pattern.search(data, _step(data, last, -behind))
        while match is not None and match.start(compiled.take) < last:  # a secret before `lastIndex`: further on
            nxt = _step(data, match.start(), 1)
            if nxt <= match.start():
                return
            match = pattern.search(data, nxt)
        if match is None:
            return
        start, end = match.span(compiled.take)
        yield match, (start, end)
        last, pattern = (end if end > start else _step(data, end, 1)), compiled.resume
        if end == len(data) and start == end:
            return


def _windows(compiled: _Compiled, data: bytes, lowered: bytes):
    """Where `compiled` runs: the whole text, or each line that holds one of its keywords (`Rule.line`)."""
    if not compiled.rule.line:
        yield 0, data
        return
    starts = set()
    for keyword in compiled.rule.keywords:
        word = keyword.lower().encode("utf-8")
        found = lowered.find(word)
        while found >= 0:
            starts.add(data.rfind(b"\n", 0, found) + 1)
            # One scan per matching line. A repeated keyword in a long bundle needs no further reverse search.
            end = lowered.find(b"\n", found)
            if end < 0:
                break
            found = lowered.find(word, end + 1)
    for start in sorted(starts):
        end = data.find(b"\n", start)
        yield start, data[start:len(data) if end < 0 else end + 1]


def _passes(check, match: checks.Match) -> bool:
    """Whether a match passes its rule's check. A check that cannot decide (Python's `json` refuses a value nested
    deeper than its recursion limit, which JavaScript's `JSON.parse` reads) keeps the match: it is masked."""
    try:
        return bool(check(match))
    except Exception:  # noqa: BLE001 - any failure of a check keeps the secret masked, never lets it out
        return True


def spans_of(compiled: _Compiled, data: bytes, lowered: bytes | None, name: str) -> list[tuple[int, int]]:
    """The secrets one rule finds in `data` (the text's UTF-8 bytes; `lowered`, them in ASCII lower case, which only a
    rule of lines reads), which comes under the file name `name`: their spans in bytes, each passed by the rule's
    check."""
    first = None
    if not compiled.rule.line and compiled.rule.behind is None:
        first = compiled.pattern.search(data)  # most rules find nothing in a text: then nothing more is set up
        if first is None:
            return []
    check, spans = checks.CHECKS.get(compiled.rule.check), []
    for offset, window in _windows(compiled, data, lowered):
        for match, (start, end) in _matches(compiled, window, first):
            # A class that lets base64 wrap over lines (`jwt-base64`'s `[…\r\n]{40,}`) takes the line break after the
            # secret too: the mask keeps line breaks, so the secret is said to end before them.
            while end > start and window[end - 1] in b"\r\n":
                end -= 1
            if end > start and (check is None or _passes(check, checks.Match(match, start, end, name))):
                spans.append((offset + start, offset + end))
    return spans


def _characters(data: bytes, offsets: set[int]) -> dict[int, int]:
    """Each byte offset of `offsets`, a character boundary of `data`, as an offset in characters."""
    if data.isascii():  # one byte, one character: no copy of the text before each offset (benchmark rule 39)
        return {offset: offset for offset in offsets}
    found, characters, last = {}, 0, 0
    for offset in sorted(offsets):
        characters += len(data[last:offset].decode("utf-8", "surrogatepass"))
        found[offset], last = characters, offset
    return found


def _begins_text(value: int) -> bool:
    """Whether a run of base64 whose first digit has `value` can be text (`_decoded_runs`): the first byte it encodes,
    `value` times four plus two bits of the next digit, is a tab, a line break, printable ASCII or a lead byte of
    UTF-8. So no run that starts with `A`, `B`, `E` to `H`, `g` to `v`, `+`, `/`, `-` or `_` is."""
    return any(byte in b"\t\n\r" or 0x20 <= byte < 0x7f or 0xc2 <= byte <= 0xf4
               for byte in range(value << 2, (value + 1) << 2))


RUN_DIGITS = frozenset(DIGITS + b"-_")  # base64url writes 62 and 63 as `-` and `_`
STANDARD = bytes.maketrans(b"-_", b"+/")
CONTROLS = bytes(range(0x20)).translate(None, b"\t\n\r") + b"\x7f"  # ASCII: never a byte of a longer UTF-8 character


@functools.cache
def _runs():
    """Each run of `BASE64_RUN` whose first digit can begin text, with the character before it (RE2 has no
    lookbehind) unless it starts the text. Read as Latin-1, a byte a character: the run is ASCII, the rest any byte."""
    values = {**{digit: value for value, digit in enumerate(DIGITS)}, ord("-"): 62, ord("_"): 63}
    first = "".join(f"\\x{digit:02x}" for digit in sorted(values) if _begins_text(values[digit]))
    options = re2.Options()
    options.log_errors, options.max_mem, options.encoding = False, MEMORY, re2.Options.Encoding.LATIN1
    return re2.compile(rf"(?:\A|[^A-Za-z0-9+/_\-])[{first}][A-Za-z0-9+/_\-]{{15,}}".encode("ascii"), options)


# A run of UTF-16 or UTF-32 text read as UTF-8: each character with one or three NULs after it (little endian) or
# before it (big endian). A regular expression, as the layout of an encoding has no grammar. The NUL-terminated strings
# of a binary are no such run, so they are never glued into one value.
WIDE_RUN = r"(?:[^\x00]\x00{1,3}){8,}|(?:\x00{1,3}[^\x00]){8,}"


@functools.cache
def _wide():
    options = re2.Options()
    options.log_errors, options.max_mem = False, MEMORY
    return re2.compile(WIDE_RUN, options)


def wide_runs(text: str) -> list[tuple[int, int]]:
    """The UTF-16 and UTF-32 runs of `text`, as `(start, end)` in characters (`secret_mask` scans each again without
    its NULs, as TruffleHog's UTF-16 decoder does)."""
    return [(run.start(), run.end()) for run in _wide().finditer(text)] if "\x00" in text else []


def _decoded_runs(data: bytes):
    """Each run of base64 or of base64url in `data` whose bytes are UTF-8 text without control characters other than
    tab and line breaks (binary is no text, as gitleaks keeps only a printable decoded value): `(start, end, text)`,
    its offsets in bytes, `end` after the run's padding. The runs that cannot be text are left out first (`_runs`)."""
    for match in _runs().finditer(data):
        start, end = match.span()
        start += data[start] not in RUN_DIGITS  # the character before the run, which the expression reads
        if (end - start) % 4 == 1:  # no base64: four digits write three bytes, and one digit alone writes none
            continue
        body = data[start:end].translate(STANDARD)  # base64url's `-` and `_` read as `+` and `/`
        try:  # `base64.b64decode(…, validate=True)` is this call, after its checks of the argument
            raw = binascii.a2b_base64(body + b"=" * (-len(body) % 4), strict_mode=True)
        except binascii.Error:
            continue
        if len(raw.translate(None, CONTROLS)) < len(raw):
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue
        padding = data[end:end + 2]  # `BASE64_RUN`'s `={0,2}`
        yield start, end + len(padding) - len(padding.lstrip(b"=")), text


@dataclass(frozen=True)
class Placeholders:
    """Daodan's reviewed policy. Expressions match complete values. Literal fragments ignore case."""
    matches: tuple[str, ...] = ()
    contains: tuple[str, ...] = ()

    def compiled(self):
        """The test of a value, or None when there is nothing to test."""
        options = re2.Options()
        options.log_errors, options.max_mem = False, MEMORY
        joined = re2.compile("|".join(f"(?:{expression})" for expression in self.matches), options) if self.matches else None
        contains = tuple(term.lower() for term in self.contains)
        if joined is None and not contains:
            return None
        return lambda value: (joined is not None and joined.fullmatch(value) is not None) or any(
            term in value.lower() for term in contains)


class Engine:
    """The rules, compiled once; `findings` runs those a text can match."""

    def __init__(self, rules: Iterable[Rule], placeholders: Placeholders = Placeholders(), *,
                 decode: bool = False) -> None:
        self.decode = decode
        try:
            self._placeholder = placeholders.compiled()
        except re2.error as error:
            raise Refused(f"placeholders: RE2 does not read them: {error}") from error
        self.rules = [_compiled(rule) for rule in rules]
        # A winner cannot itself be displaced. This also rejects self-references and cycles.
        names = {c.rule.name for c in self.rules}
        winners = {c.rule.name for c in self.rules if c.rule.prefer_over is not None}
        for item in self.rules:
            target = item.rule.prefer_over
            if target is not None and (not isinstance(target, str) or target not in names or target in winners):
                raise Refused(f"{item.rule.name}: invalid attribution target {target}")
        for compiled in self.rules:
            if compiled.rule.check is not None and compiled.rule.check not in checks.CHECKS:
                raise Refused(f"{compiled.rule.name}: no check {compiled.rule.check}")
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
        self._longest = max(map(len, by_keyword), default=1)

    def _candidates(self, text: str, name: str) -> list[_Compiled]:
        indexes = set(self._always)
        if self._keywords.kind == ahocorasick.AHOCORASICK:
            # `PIECE` characters at a time, and a keyword more, so each keyword of the text is whole in one piece:
            # `str.lower` reserves three UCS-4 characters for each character outside ASCII, and pyahocorasick copies
            # what it reads in UCS-4. A text with `Σ` is lowered whole: CPython lowers it by the characters around it.
            whole = text.lower() if "\u03a3" in text else None
            source = text if whole is None else whole
            for at in range(0, len(source), PIECE):
                piece = source[at:at + PIECE + self._longest - 1]
                for _end, found in self._keywords.iter(piece.lower() if whole is None else piece):
                    indexes.update(found)
        return [self.rules[index] for index in sorted(indexes)
                if self.rules[index].path is None or (name and self.rules[index].path.search(name))]

    def by_name(self, name: str) -> bool:
        """Whether a rule that reads only some files reads one called `name`."""
        return any(compiled.path is not None and compiled.path.search(name) for compiled in self.rules)

    def findings(self, text: str, name: str = "", *, _depth: int = 0) -> list[Finding]:
        """The secrets of `text`, which comes under the file name `name`, in the order of the rules and of the text;
        with `decode`, then those of its base64 (see the module)."""
        candidates = self._candidates(text, name)  # before the UTF-8 copy: its pieces in lower case are gone by then
        data = text.encode("utf-8", "surrogatepass")
        # ASCII only, so its offsets are the text's; only a rule of lines reads it (`_windows`)
        lowered = data.lower() if any(compiled.rule.line for compiled in candidates) else None
        spans, displaced = {}, set()
        for compiled in candidates:
            for start, end in spans_of(compiled, data, lowered, name):
                spans[compiled.rule.name, start, end] = None
                if compiled.rule.prefer_over:
                    displaced.add((compiled.rule.prefer_over, start, end))
        for key in displaced:
            spans.pop(key, None)
        if self._placeholder is not None:
            spans = {span: None for span in spans
                     if not self._placeholder(data[span[1]:span[2]].decode("utf-8", "surrogatepass"))}
        if self.decode and _depth < DECODE_DEPTH:
            for start, end, decoded in _decoded_runs(data):
                for found in self.findings(decoded, name, _depth=_depth + 1):
                    first = len(decoded[:found.start].encode("utf-8")) // 3 * 4
                    last = -(-len(decoded[:found.end].encode("utf-8")) // 3) * 4
                    spans.setdefault((found.rule, start + first, min(end, start + last)), None)
        characters = _characters(data, {offset for _rule, start, end in spans for offset in (start, end)})
        return [Finding(rule, characters[start], characters[end]) for rule, start, end in spans]
