"""An RE2 expression of a secret rule, as one catalogue wrote it, written in the syntax Daodan's engine reads.

The catalogues write their rules for three engines: Betterleaks for Go's RE2, Kingfisher for Rust's `regex` (compiled
without Unicode, so with RE2's ASCII classes, and leading with `(?x)`, which RE2 does not read), Titus for Go's
`regexp2` in its RE2 mode, always with `Multiline` (`dialect="regexp2"`, `pkg/matcher/regexp2.go`). `re2(expression,
dialect)` writes each in RE2's own syntax, for `daodan.secrets.engine` (`google-re2`), with its groups and their
names kept, so the secret is the group its tool takes: `x` and `Multiline` written out, a count over RE2's 1000
written open (it matches more, never less), a lookaround refused.

How: Python's own parser of expressions (`re._parser`, the one `re.compile` uses) reads the expression into a tree,
and `_written` writes the tree back. Before parsing, `_normalized` rewrites the few RE2 constructs Python's parser does
not read, token by token with Python's tokenizer: a flag group that does not lead (`a(?i)b`, which holds to the end of
its group, over each alternative), `\\z`, `\\x{…}`, `(?<name>`, a POSIX class; under `x`, the comments, and a space
inside a class, which Rust ignores and `regexp2` keeps as a member. `\\s`, `\\d` and `\\w` are written as RE2's ASCII
sets: Rust's ASCII `\\s` also takes the vertical tab, RE2's does not.

`keywords(expression)` gives the words every match holds (the required literals, in lower case), which the engine
looks for in one pass before it runs a rule: Betterleaks's rules bring their own, Kingfisher's and Titus's none.
`names(expression)` gives its named groups, by which Kingfisher takes its secret.

Refused, with the reason (`Refused`): a lookaround; `\\p`, `\\Q`, `\\C`, the flag `U`, a negated POSIX class, `{,n}` (a
literal in RE2, a repetition in Python), `x` anywhere but in the flags that lead, a class with two negations, and
whatever Python's parser refuses. RE2 itself refuses the rest (`engine.Refused`): a repetition whose counts, nested,
pass 1000.

Evaluated: Go's `regexp/syntax`, RE2's own parser in Betterleaks's language (a compiled helper for a development
tool); tree-sitter's `regex` grammar (JavaScript's dialect, and its loader is `daodan.core`'s, which this package does
not import); handing each expression to RE2 as written (it reads neither Rust's `x` nor regexp2's `Multiline`).
`re._parser` is a private module of the standard library: `tests/test_secrets_module.py` pins what this module writes
from it, so a Python that reads otherwise fails there.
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
SYNTAX = frozenset("^$\\.*+?()[]{}|")  # escaped outside a class
CLASS_SYNTAX = frozenset("\\]^-[")
NAMED = {"\n": "\\n", "\r": "\\r", "\t": "\\t"}
REPEATS = (sre.MAX_REPEAT, sre.MIN_REPEAT)
RE2_REPEAT = 1000  # the largest count RE2 reads in a repetition
MIN_KEYWORD = 3  # a shorter keyword is in most texts: `MIN_KEYWORD_LENGTH` of Secretlint's `extract-keywords.ts`
# The dialects of the catalogues' expressions: `re2`, RE2's syntax (Betterleaks's) and Rust's `regex` (Kingfisher's),
# which reads `x` as RE2 would; `regexp2`, regexp2's in its RE2 mode with `Multiline` (Titus's).
DIALECTS = ("re2", "regexp2")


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


def _char(code: int, in_class: bool = False) -> str:
    char = chr(code)
    if char in (CLASS_SYNTAX if in_class else SYNTAX):
        return "\\" + char
    if char in NAMED:
        return NAMED[char]
    return char if 0x20 <= code < 0x7f else f"\\x{{{code:x}}}"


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


def _written(items, dotall: bool, multiline: bool, fold: bool, groups: dict[int, str]) -> str:
    """`items` in RE2's syntax (a pre-order walk of Python's tree), its groups kept, with their names (`groups`, by
    number). `dotall`, `multiline` and `fold` (the flag `i`) are the flags in force where `items` stand: a group
    writes only the one it changes."""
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
            if _number is not None:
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
            if high != sre.MAXREPEAT and high > RE2_REPEAT:
                high = sre.MAXREPEAT  # RE2 counts to 1000: an open end matches more, never less
            out.append(body + _count(low, high) + ("?" if op is sre.MIN_REPEAT else ""))
        elif op is sre.AT and value in (sre.AT_BEGINNING, sre.AT_BEGINNING_STRING):
            line = multiline and value is sre.AT_BEGINNING
            out.append("(?m:^)" if line else "\\A")
        elif op is sre.AT and value in (sre.AT_END, sre.AT_END_STRING):
            line = multiline and value is sre.AT_END
            out.append("(?m:$)" if line else "\\z")
        elif op is sre.AT and value in (sre.AT_BOUNDARY, sre.AT_NON_BOUNDARY):
            out.append("\\b" if value is sre.AT_BOUNDARY else "\\B")
        elif op in (sre.ASSERT, sre.ASSERT_NOT):
            raise Refused("a lookaround, which RE2 does not read")
        else:
            raise Refused(f"`{str(op).lower()}`")
    return "".join(out)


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


def re2(expression: str, dialect: str = "re2") -> str:
    """`expression`, written in `dialect`, in RE2's own syntax with its groups and their names kept: Rust's `x` and
    regexp2's `Multiline` written out, which RE2 does not read. Raises `Refused`."""
    tree = _parsed(expression, dialect)
    flags = tree.state.flags | (re.MULTILINE if dialect == "regexp2" else 0)
    groups = {number: name for name, number in tree.state.groupdict.items()}
    fold, dotall = bool(flags & re.IGNORECASE), bool(flags & re.DOTALL)
    return ("(?i)" if fold else "") + _written(list(tree), dotall, bool(flags & re.MULTILINE), fold, groups)
