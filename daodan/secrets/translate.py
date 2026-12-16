"""An RE2 expression of a secret rule, written as the JavaScript expression whose whole match is the secret.

Secretlint's pattern rule masks the whole match of a JavaScript expression (flags `ug`); Betterleaks reads RE2 and
keeps the secret in a group inside a wider match (`key = "` secret `"`). `javascript(expression, group)` writes the
second as the first: what stands before the group becomes a lookbehind and what stands after it a lookahead, so the
match is the secret alone and the mask covers nothing else. Before a lookbehind that ends in any characters stands
a lookahead for the secret itself, for the time alone (`_between`). The pinned Secretlint (Bun, JavaScriptCore) reads
lookbehinds of any length and scoped flags (`(?i:…)`), measured with the executable itself.

How: Python's own parser of expressions (`re._parser`, the one `re.compile` uses) reads the expression into a tree;
`_narrowed` moves the context into the lookarounds on that tree, and `_written` writes the tree in JavaScript's
syntax with RE2's meaning: `\\s`, `\\d` and `\\w` as RE2's ASCII sets (JavaScript's `\\s` also takes the vertical tab
and the Unicode spaces), `.` as `[^\\n]` (JavaScript's does not take `\\r`, U+2028 or U+2029 either), `^` and `$` as the
ends of the text, or of a line under `m`. Before parsing, `_normalized` rewrites the few RE2 constructs Python's
parser does not read, token by token with Python's tokenizer: a flag group that does not lead (`a(?i)b`, which holds
to the end of its group, over each alternative), `\\z`, `\\x{…}`, `(?<name>`, a POSIX class. A catalogue written
for Rust's `regex` (Kingfisher's, compiled without Unicode, so with RE2's ASCII classes) also leads with `(?x)`, which
RE2 does not read: Python's parser reads it as Rust does, but for a space inside a class, which Rust ignores and
`_normalized` takes away, and its comments are taken away before the tokens are read. A catalogue written for Go's
`regexp2` with RE2's syntax and `Multiline` (`dialect="regexp2"`, Titus's: `pkg/matcher/regexp2.go`) reads the same,
but for a space inside a class under `x`, which `regexp2` keeps as a member, and `^` and `$`, which match at lines
(`m`). `taking_part` says which groups take part in every match: Titus takes the secret by its place among the
groups that matched, which is one group only when the same groups always match.

The secret is the group the rule names (`secretGroup`), else, as Betterleaks takes it (`detect/detect.go`), the first
group, and in an alternation the first group of each alternative; an alternative without a group is its own secret.

`re2(expression, dialect)` writes the same tree back in RE2's own syntax, its groups and their names kept, for
Daodan's own engine (`engine.py`), which runs a rule as its catalogue wrote it: Rust's `x` and regexp2's `Multiline`,
which RE2 does not read, written out; a repetition over RE2's 1000 written open (it matches more, never less); a
lookaround refused.

`keywords(expression)` gives the words Secretlint's pattern rule looks for before it runs an entry (`keywords`,
ASCII, any case): the required literals of the expression, strings every match holds. Secretlint finds them itself
in an entry without keywords, but in 14.1.0 not in an expression with a scoped flag (`(?-i:…)`: its
`helper/extract-keywords.ts` reads none), which is how Kingfisher writes a secret under `i`: 27 of its rules ran on
every file, and its 76 took five times the time of Secretlint's own rules on a project. `_required` is that same
algorithm on Python's tree, and goes when Secretlint reads those groups (`docs/upstream-gaps.md`).

A rule's `path` is an expression too, and Secretlint's pattern rule reads globs (`filePathGlobs`, picomatch):
`globs` writes the one shape a glob can say, how a path ends, each ending as `**/*ending` with a letter as `[tT]`
under `i`; any other path is refused.

Refused, with the reason (`Refused`): a group inside a repetition or an assertion; a secret that can be empty (the
next group would be Betterleaks's); `\\p`, `\\Q`, `\\C`, the flag `U`, a negated POSIX class, `{,n}` (a literal in RE2, a
repetition in Python), `x` anywhere but in the flags that lead, and whatever Python's parser refuses. Read otherwise in the two engines, and left so: with
`i` and `u`, JavaScript's `\\b` counts U+017F and U+212A as word characters; a consuming match hides the text it
consumed from the next match, a lookahead does not; Rust's ASCII `\\s` also takes the vertical tab, RE2's and the
one written here do not. `benchmarks/secret-detection` measures them on the corpus, against Betterleaks and
Kingfisher with the same expressions.

Evaluated: Go's `regexp/syntax`, RE2's own parser in Betterleaks's language (a compiled helper for a development
tool, and it writes RE2, not JavaScript); tree-sitter's `regex` grammar (JavaScript's dialect, and its loader is
`daodan.core`'s, which this package does not import); `regress` and other ECMAScript engines for Python (a new
dependency; the pinned Secretlint says what compiles). `re._parser` is a private module of the standard library:
`tests/test_secrets_module.py` pins what this module writes from it, so a Python that reads otherwise fails there.
"""
from __future__ import annotations

import functools
import re
from re import _constants as sre  # noqa: PLC2701
from re import _parser as parser  # noqa: PLC2701
import warnings

# RE2's POSIX classes (https://github.com/google/re2/wiki/Syntax), as the members of a class.
POSIX = {"alnum": "0-9A-Za-z", "alpha": "A-Za-z", "ascii": "\\x00-\\x7f", "blank": "\\t ", "cntrl": "\\x00-\\x1f\\x7f",
         "digit": "0-9", "graph": "!-~", "lower": "a-z", "print": " -~", "punct": "!-/:-@\\[-`{-~",
         "space": "\\t\\n\\v\\f\\r ", "upper": "A-Z", "word": "0-9A-Za-z_", "xdigit": "0-9A-Fa-f"}
FLAG_LETTERS = frozenset("imsxU-")
UNREAD = ("\\p", "\\P", "\\Q", "\\C")  # RE2 escapes Python's parser reads otherwise or not at all
# RE2's Perl classes are ASCII: the members, and whether the class is the negated one.
CATEGORIES = {
    sre.CATEGORY_DIGIT: ("0-9", False), sre.CATEGORY_NOT_DIGIT: ("0-9", True),
    sre.CATEGORY_SPACE: ("\\t\\n\\f\\r ", False), sre.CATEGORY_NOT_SPACE: ("\\t\\n\\f\\r ", True),
    sre.CATEGORY_WORD: ("0-9A-Za-z_", False), sre.CATEGORY_NOT_WORD: ("0-9A-Za-z_", True),
}
SYNTAX = frozenset("^$\\.*+?()[]{}|/")  # escaped outside a class under the flag `u`
CLASS_SYNTAX = frozenset("\\]^-[/")
NAMED = {"\n": "\\n", "\r": "\\r", "\t": "\\t"}
REPEATS = (sre.MAX_REPEAT, sre.MIN_REPEAT)
FOLDED = {"s": "\u017f", "k": "\u212a"}  # the letters outside ASCII that RE2 folds to an ASCII one under `i`
RE2_REPEAT = 1000  # the largest count RE2 reads in a repetition
LOOKED = 1000  # the longest secret that gets a lookahead before its lookbehind
MIN_KEYWORD = 3  # a shorter keyword is in most files: `MIN_KEYWORD_LENGTH` of Secretlint's `extract-keywords.ts`
# The dialects of the catalogues' expressions: `re2`, RE2's syntax (Betterleaks's) and Rust's `regex` (Kingfisher's),
# which reads `x` as RE2 would; `regexp2`, regexp2's in its RE2 mode with `Multiline` (Titus's).
DIALECTS = ("re2", "regexp2")
LOOKS = {(sre.ASSERT, 1): "(?=", (sre.ASSERT, -1): "(?<=", (sre.ASSERT_NOT, 1): "(?!", (sre.ASSERT_NOT, -1): "(?<!"}


class Refused(ValueError):
    """Why an expression is not written."""


def _normalized(expression: str, dialect: str = "re2") -> str:
    """`expression` with the RE2 constructs Python's parser does not read written as Python reads them."""
    if dialect not in DIALECTS:
        raise ValueError(f"no dialect {dialect!r}")
    source = parser.Tokenizer(expression)
    out: list[str] = []
    scoped: list[list[str]] = [[]]  # for each open group, the flag groups opened in it: closed at its end
    in_class, leads, verbose = False, True, False
    while (token := source.get()) is not None:
        if verbose and token.isspace() and in_class and dialect == "re2":  # Rust ignores it there too; Python and
            continue  # regexp2 keep it
        if verbose and token == "#" and not in_class:
            while source.next not in (None, "\n"):
                source.get()
        elif in_class:
            if token == "[" and source.next == ":":
                source.get()
                name = source.getuntil(":", "POSIX class")
                if source.get() != "]" or name not in POSIX:
                    raise Refused(f"the POSIX class `[:{name}:]`")
                out.append(POSIX[name])
            else:
                in_class = token != "]"
                out.append(_escape(token, source))
        elif token == "[":
            in_class = True
            out.append(token)
            if source.next == "^":
                out.append(source.get())
            if source.next == "]":  # a leading `]` is a member, in RE2 as in Python
                out.append("\\" + source.get())
        elif token == "(" and source.next == "?":
            source.get()
            if source.next == "#":  # a comment, `(?#…)`: to its first `)`, as Python and regexp2 read it
                source.getuntil(")", "comment")
                continue
            letters = ""
            while source.next is not None and source.next in FLAG_LETTERS:
                letters += source.get()
            if "U" in letters:
                raise Refused("the flag `U`, which swaps greedy and lazy")
            if "x" in letters:
                if not leads or "-" in letters or source.next != ")":
                    raise Refused("the flag `x` anywhere but in the flags that lead")
                verbose = True
            if letters and source.next == ")":
                source.get()
                if leads and "-" not in letters:
                    out.append(f"(?{letters})")  # it leads: for the whole expression, in RE2 as in Python
                else:
                    out.append(f"(?{letters}:")
                    scoped[-1].append(letters)
                continue
            if source.next == "<":
                source.get()
                out.append("(?<" if source.next in ("=", "!") else "(?P<")
            else:
                out.append("(?" + letters)
            scoped.append([])
        elif token == "(":
            out.append(token)
            scoped.append([])
        elif token == ")":
            out.append(")" * len(scoped.pop()) + ")")
            if not scoped:
                raise Refused("a `)` that closes nothing")
        elif token == "|":
            out.append(")" * len(scoped[-1]) + "|" + "".join(f"(?{letters}:" for letters in scoped[-1]))
        elif token == "{" and source.next == ",":
            raise Refused("`{,n}`, a literal in RE2 and a repetition in Python")
        else:
            out.append(_escape(token, source))
        leads = False
    return "".join(out) + ")" * len(scoped[-1])


def _escape(token: str, source) -> str:
    if token == "\\z":
        return "\\Z"
    if token == "\\x" and source.next == "{":
        source.get()
        return f"\\U{int(source.getuntil('}', 'character'), 16):08x}"
    if token[:2] in UNREAD:
        raise Refused(f"`{token}`, which Python's parser does not read as RE2")
    return token


def _groups(items) -> set[int]:
    """The capturing groups anywhere in `items` (a pre-order walk of Python's tree)."""
    found: set[int] = set()
    for op, value in items:
        if op is sre.SUBPATTERN:
            if value[0] is not None:
                found.add(value[0])
            found |= _groups(value[3])
        elif op is sre.BRANCH:
            for branch in value[1]:
                found |= _groups(branch)
        elif op in REPEATS or op is sre.POSSESSIVE_REPEAT:
            found |= _groups(value[2])
        elif op in (sre.ASSERT, sre.ASSERT_NOT):
            found |= _groups(value[1])
        elif op is sre.ATOMIC_GROUP:
            found |= _groups(value)
    return found


def _look(items: list, direction: int) -> list:
    """`items` as a lookbehind (-1) or a lookahead (1); as they are when each is already zero-width."""
    if all(op is sre.AT for op, _value in items):
        return items
    return [(sre.ASSERT, (direction, items))]


def _ends_loose(items: list) -> bool:
    """Whether `items` end in any characters, up to a count (`key.{0,24}?`): a repetition from zero of what is not
    one class or one literal, read through the groups that only hold flags; or in an alternation with such an
    alternative."""
    while items and items[-1][0] is sre.SUBPATTERN:
        items = list(items[-1][1][3])
    if items and items[-1][0] is sre.BRANCH:
        return any(_ends_loose(list(branch)) for branch in items[-1][1][1])
    if not items or items[-1][0] not in REPEATS or items[-1][1][0]:
        return False
    body = list(items[-1][1][2])
    return len(body) != 1 or body[0][0] not in (sre.IN, sre.LITERAL)


def _between(left: list, secret: list, right: list, longest: int) -> list:
    """`secret` with `left` behind it and `right` ahead of it. JavaScriptCore tries a leading lookbehind at every
    character of a text, from its end backwards: one that ends in a class or a literal fails at once nearly
    everywhere, one that ends in any characters (`_ends_loose`) is tried through each time. Only that one gets a
    lookahead for the secret before it, which changes no match and leaves the lookbehind to the places where a
    secret can start (`azure-storage-account-key` on a 3 MB bundle: 0.53 s without it, 0.09 s with it; before the
    other lookbehinds it costs more than it saves). And only for a secret of at most `LOOKED` characters
    (`longest`): one without an end is read to its end at every character of a long run, such as the megabytes of
    base64 inside a bundle."""
    behind = _look(left, -1)
    first = _look(secret, 1) if _ends_loose(left) and longest <= LOOKED else []
    return first + behind + secret + _look(right, 1)


def _scoped(items: list, scopes: tuple) -> list:
    """`items` under the flags of the groups they stood in (`scopes`, outermost first)."""
    for add, delete in reversed(scopes):
        if items:
            items = [(sre.SUBPATTERN, (None, add, delete, items))]
    return items


def _narrowed(items: list, before: list, after: list, group: int | None, scopes: tuple = ()) -> list:
    """`items` as a tree whose match is the secret: `group`, or the first group when None. What stands before it
    joins `before` in one lookbehind, what stands after it joins `after` in one lookahead, each part under the flags
    of the groups it stood in."""
    holders = [index for index, item in enumerate(items)
               if (found := _groups([item])) and (group is None or group in found)]
    if not holders:
        raise Refused("no such group")
    op, value = items[holders[0]]
    left = before + _scoped(items[:holders[0]], scopes)
    right = _scoped(items[holders[0] + 1:], scopes) + after
    if op is sre.SUBPATTERN:
        number, add, delete, inner = value
        inside = (*scopes, (add, delete)) if add or delete else scopes
        if number is None or group not in (None, number):
            return _narrowed(list(inner), left, right, group, inside)
        if inner.getwidth()[0] == 0:
            raise Refused("a secret that can be empty")
        return _between(left, _scoped(list(inner), inside), right, inner.getwidth()[1])
    if op is sre.BRANCH:
        branches = []
        for branch in value[1]:
            found = _groups(branch)
            if found and (group is None or group in found):
                branches.append(_narrowed(list(branch), left, right, group, scopes))
            elif group is None:  # an alternative without a group: Betterleaks's secret is its whole match
                branches.append(_between(left, _scoped(list(branch), scopes), right, branch.getwidth()[1]))
        return [(sre.BRANCH, (None, branches))]
    raise Refused("a group inside a repetition or an assertion")


def _char(code: int, in_class: bool = False) -> str:
    char = chr(code)
    if char in (CLASS_SYNTAX if in_class else SYNTAX):
        return "\\" + char
    if char in NAMED:
        return NAMED[char]
    return char if 0x20 <= code < 0x7f else f"\\u{{{code:x}}}"


def _class(members) -> str:
    negate, parts, negated = False, [], []
    for op, value in members:
        if op is sre.NEGATE:
            negate = True
        elif op is sre.LITERAL:
            parts.append(_char(value, True))
        elif op is sre.RANGE:
            parts.append(f"{_char(value[0], True)}-{_char(value[1], True)}")
        elif op is sre.CATEGORY and value in CATEGORIES:
            (negated if CATEGORIES[value][1] else parts).append(CATEGORIES[value][0])
        else:
            raise Refused(f"`{value}` in a class")
    if not negated:
        return f"[{'^' if negate else ''}{''.join(parts)}]"
    if negate or len(negated) > 1:
        raise Refused("a negated class inside a class with another negation")
    return f"(?:[^{negated[0]}]|[{''.join(parts)}])" if parts else f"[^{negated[0]}]"


def _count(low: int, high: int) -> str:
    if high == sre.MAXREPEAT:
        return {0: "*", 1: "+"}.get(low, f"{{{low},}}")
    if (low, high) == (0, 1):
        return "?"
    return f"{{{low}}}" if low == high else f"{{{low},{high}}}"


def _written(items, dotall: bool, multiline: bool, fold: bool, groups: dict[int, str] | None = None) -> str:
    """`items` in JavaScript's syntax, with RE2's meaning (a pre-order walk of Python's tree); with `groups`, the names
    of its groups by number, in RE2's own syntax, its groups kept. `dotall`, `multiline` and `fold` (the flag `i`)
    are the flags in force where `items` stand: a group writes only the one it changes."""
    out = []
    again = functools.partial(_written, groups=groups)
    for op, value in items:
        if op is sre.LITERAL:
            out.append(_char(value))
        elif op is sre.NOT_LITERAL:
            out.append(f"[^{_char(value, True)}]")
        elif op is sre.ANY:
            out.append("[\\s\\S]" if dotall else "[^\\n]")
        elif op is sre.IN:
            out.append(_class(value))
        elif op is sre.BRANCH:
            out.append("(?:" + "|".join(again(branch, dotall, multiline, fold) for branch in value[1]) + ")")
        elif op is sre.SUBPATTERN:
            _number, add, delete, inner = value
            inside = [(now or bool(add & flag)) and not delete & flag
                      for now, flag in ((dotall, re.DOTALL), (multiline, re.MULTILINE), (fold, re.IGNORECASE))]
            body = again(inner, *inside)
            flag = "" if inside[2] == fold else "i" if inside[2] else "-i"
            if groups is not None and _number is not None:
                opened = f"(?P<{groups[_number]}>" if _number in groups else "("
                out.append(opened + (f"(?{flag}:{body})" if flag else body) + ")")
            elif not flag and len(inner) == 1 and inner[0][0] is sre.SUBPATTERN:
                out.append(body)  # a group around one group, and no flag of its own to write
            else:
                out.append(f"(?{flag}:{body})")
        elif op in REPEATS:
            low, high, inner = value
            body = again(inner, dotall, multiline, fold)
            if len(inner) != 1 or inner[0][0] in (*REPEATS, sre.AT, sre.ASSERT, sre.ASSERT_NOT):
                body = f"(?:{body})"
            if groups is not None and high != sre.MAXREPEAT and high > RE2_REPEAT:
                high = sre.MAXREPEAT  # RE2 counts to 1000: an open end matches more, never less
            out.append(body + _count(low, high) + ("?" if op is sre.MIN_REPEAT else ""))
        elif op is sre.AT and value in (sre.AT_BEGINNING, sre.AT_BEGINNING_STRING):
            line = multiline and value is sre.AT_BEGINNING
            out.append(("(?m:^)" if line else "\\A") if groups is not None else "(?<![^\\n])" if line else "^")
        elif op is sre.AT and value in (sre.AT_END, sre.AT_END_STRING):
            line = multiline and value is sre.AT_END
            out.append(("(?m:$)" if line else "\\z") if groups is not None else "(?![^\\n])" if line else "$")
        elif op is sre.AT and value in (sre.AT_BOUNDARY, sre.AT_NON_BOUNDARY):
            out.append("\\b" if value is sre.AT_BOUNDARY else "\\B")
        elif op in (sre.ASSERT, sre.ASSERT_NOT) and groups is not None:
            raise Refused("a lookaround, which RE2 does not read")
        elif op in (sre.ASSERT, sre.ASSERT_NOT):
            inner = value[1]
            if len(inner) == 1 and inner[0][0] is sre.BRANCH:  # its alternatives need no group of their own
                body = "|".join(again(branch, dotall, multiline, fold) for branch in inner[0][1][1])
            else:
                body = again(inner, dotall, multiline, fold)
            out.append(LOOKS[op, value[0]] + body + ")")
        else:
            raise Refused(f"`{str(op).lower()}`")
    return "".join(out)


def _endings(items, fold: bool) -> list[str]:
    """Every text `items` match, as glob text: a finite language of file-name characters, else `Refused`."""
    texts = [""]
    for op, value in items:
        if op is sre.LITERAL and (char := chr(value)).isascii() and (char.isalnum() or char in "._-"):
            pair = f"[{char.lower()}{char.upper()}{FOLDED.get(char.lower(), '')}]" if fold and char.isalpha() else char
            parts = [pair]
        elif op is sre.SUBPATTERN and not value[1] and not value[2]:
            parts = _endings(value[3], fold)
        elif op is sre.BRANCH:
            parts = [text for branch in value[1] for text in _endings(branch, fold)]
        elif op is sre.MAX_REPEAT and value[1] <= 1:  # `a?`
            parts = [""] * (value[0] == 0) + _endings(value[2], fold)
        else:
            raise Refused("a path that is not a finite set of file-name endings")
        texts = [text + part for text in texts for part in parts]
        if len(texts) > 32:
            raise Refused("a path with more than 32 endings")
    return texts


def globs(expression: str) -> list[str]:
    """The globs of Secretlint's `filePathGlobs` for the paths the RE2 `expression` of a rule's `path` finds: only
    an expression that says how a path ends (`(?i)\\.(?:tf|hcl)$`), each ending as one glob. Raises `Refused`."""
    try:
        tree = parser.parse(_normalized(expression))
    except re.error as error:
        raise Refused(f"not a path Python's parser reads: {error}") from None
    items = list(tree)
    if not items or items[-1] != (sre.AT, sre.AT_END) or tree.state.flags & (re.MULTILINE | re.DOTALL):
        raise Refused("a path that does not say how a path ends")
    return [f"**/*{ending}" for ending in _endings(items[:-1], bool(tree.state.flags & re.IGNORECASE))]


def _parsed(expression: str, dialect: str = "re2"):
    """Python's tree of `expression`, written in `dialect`. Raises `Refused`."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error")  # a set Python will read otherwise (`[[`, `--`, `&&`) is refused too
            return parser.parse(_normalized(expression, dialect))
    except (re.error, FutureWarning, RecursionError) as error:
        raise Refused(f"not an expression Python's parser reads: {error}") from None


def names(expression: str, dialect: str = "re2") -> dict[str, int]:
    """The named groups of `expression`, each with its number (Python's, left to right). Raises `Refused`."""
    return dict(_parsed(expression, dialect).state.groupdict)


def _taking(items) -> tuple[set[int], int]:
    """The groups that take part in every match of `items`, and the most that take part in one."""
    always, most = set(), 0
    for op, value in items:
        if op is sre.SUBPATTERN:
            inner, count = _taking(value[3])
            if value[0] is not None:
                inner, count = inner | {value[0]}, count + 1
        elif op is sre.BRANCH:
            taken = [_taking(branch) for branch in value[1]]
            inner, count = set.intersection(*(found for found, _count in taken)), max(count for _found, count in taken)
        elif op in REPEATS or op is sre.POSSESSIVE_REPEAT:
            inner, count = _taking(value[2])
            inner = inner if value[0] else set()
        elif op is sre.ASSERT:  # a negative one holds no group when it holds
            inner, count = _taking(value[1])
        else:
            continue
        always |= inner
        most += count
    return always, most


def taking_part(expression: str, dialect: str = "re2") -> tuple[frozenset[int], int]:
    """The groups of `expression` that take part in every match, and the most groups that take part in one: a
    scanner that takes the secret by its place among the groups that matched (Titus) takes the same group in every
    match only when these say so. Raises `Refused`."""
    always, most = _taking(_parsed(expression, dialect))
    return frozenset(always), most


def _best(sets: list[list[str]]) -> list[str]:
    """Of `sets`, the one whose shortest keyword is the longest; none when that is shorter than `MIN_KEYWORD`."""
    best = max(sets, key=lambda words: min(map(len, words)), default=[])
    return best if best and min(map(len, best)) >= MIN_KEYWORD else []


def _required(items) -> list[list[str]]:
    """The keyword sets of `items`: every match holds at least one keyword of each set (required literals, as
    `parseSequence` of Secretlint's `extract-keywords.ts`, on a pre-order walk of Python's tree). A run of ASCII
    literals is a set of one; an alternation is the union of the best set of each alternative, when each has one;
    what is repeated at least once counts once, without what stands beside it."""
    sets, run = [], ""
    for op, value in [*items, (None, None)]:
        if op is sre.LITERAL and value < 0x80:
            run += chr(value).lower()
            continue
        if run:
            sets.append([run])
            run = ""
        if op is sre.SUBPATTERN:
            sets += _required(value[3])
        elif op in REPEATS and value[0]:
            sets += _required(value[2])
        elif op is sre.BRANCH:
            best = [_best(_required(branch)) for branch in value[1]]
            if all(best):
                sets.append(sorted({word for words in best for word in words}))
    return sets


def keywords(expression: str, dialect: str = "re2") -> list[str]:
    """Words of which every match of `expression` holds one, in lower case; none when it requires no word of
    `MIN_KEYWORD` letters. Raises `Refused`."""
    return _best(_required(_parsed(expression, dialect)))


def javascript(expression: str, group: int | None = None, dialect: str = "re2") -> tuple[str, str]:
    """The body and the flags of the JavaScript expression whose match is the secret of `expression`, written in
    `dialect`: `group` when the rule names one (`secretGroup`), else its first group, else its whole match. Raises
    `Refused`."""
    tree = _parsed(expression, dialect)
    flags = tree.state.flags | (re.MULTILINE if dialect == "regexp2" else 0)
    items = list(tree)
    if group or _groups(items):
        items = _narrowed(items, [], [], group or None)
    fold = bool(flags & re.IGNORECASE)
    return _written(items, bool(flags & re.DOTALL), bool(flags & re.MULTILINE), fold), "i" if fold else ""


def re2(expression: str, dialect: str = "re2") -> str:
    """`expression`, written in `dialect`, in RE2's own syntax with its groups and their names kept: Rust's `x` and
    regexp2's `Multiline` written out, which RE2 does not read. Raises `Refused`."""
    tree = _parsed(expression, dialect)
    flags = tree.state.flags | (re.MULTILINE if dialect == "regexp2" else 0)
    groups = {number: name for name, number in tree.state.groupdict.items()}
    fold, dotall = bool(flags & re.IGNORECASE), bool(flags & re.DOTALL)
    return ("(?i)" if fold else "") + _written(list(tree), dotall, bool(flags & re.MULTILINE), fold, groups)
