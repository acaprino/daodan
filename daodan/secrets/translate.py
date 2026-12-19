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

Two constructs are written in other terms, where the written expression finds what the catalogue's engine finds.
regexp2 lets a group name stand twice, one group for both: each repeat is renamed (`repeated` names them) when they
stand in different alternatives of one alternation, outside any repetition, and no other name stands beside them, so
at most one takes part in a match and Titus's `SecretCapture` and the engine take the same group. A negated class
inside a negated class, or beside another (`[^\\S\\n]`), is written as its members: RE2's classes are ASCII, so what
they leave out is a finite set.

Refused, with the reason (`Refused`): a lookaround; `\\p`, `\\Q`, `\\C`, the flag `U`, a negated POSIX class, `{,n}` (a
literal in RE2, a repetition in Python), `x` anywhere but in the flags that lead, a repeated group name otherwise, a
class with two negations in JavaScript's dialect (its `\\s` is Unicode's), and whatever Python's parser refuses. RE2
itself refuses the rest (`engine.Refused`): a repetition whose counts, nested, pass 1000.

Evaluated: Go's `regexp/syntax`, RE2's own parser in Betterleaks's language (a compiled helper for a development
tool); tree-sitter's `regex` grammar (JavaScript's dialect, and its loader is `daodan.core`'s, which this package does
not import); handing each expression to RE2 as written (it reads neither Rust's `x` nor regexp2's `Multiline`).
`re._parser` is a private module of the standard library: `tests/test_secrets_module.py` pins what this module writes
from it, so a Python that reads otherwise fails there.
"""
from __future__ import annotations

import functools
import itertools
import re
import unicodedata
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
# which reads `x` as RE2 would; `regexp2`, regexp2's in its RE2 mode with `Multiline` (Titus's); `javascript`, a
# regular expression literal of JavaScript, `/source/flags` (Secretlint's).
DIALECTS = ("re2", "regexp2", "javascript")
# A Unicode property of JavaScript's `u` (`\p{L}`), which Python's parser does not read, stands in the tree as a
# character of a private plane, which `_char` writes back as the property: the code of each, by its escape.
PROPERTIES = {f"\\{sign}{{{name}}}": 0xF0000 + index
              for index, (sign, name) in enumerate((sign, name) for name in ("L", "N") for sign in "pP")}
PROPERTY_ESCAPES = {code: escape for escape, code in PROPERTIES.items()}
# JavaScript's `\s` (ECMA-262, WhiteSpace and LineTerminator) and `.` without `s` (all but the line terminators).
JS_SPACE = "\\t\\n\\v\\f\\r \\x{a0}\\x{1680}\\x{2000}-\\x{200a}\\x{2028}\\x{2029}\\x{202f}\\x{205f}\\x{3000}\\x{feff}"
JS_ANY = "[^\\n\\r\\x{2028}\\x{2029}]"
JS_FLAGS = {"i": re.IGNORECASE, "m": re.MULTILINE, "s": re.DOTALL, "g": 0, "d": 0, "u": 0}
SECRET = "secret"  # the group a JavaScript expression's match is written in, its lookarounds outside it (`re2`)


class Refused(ValueError):
    """Why an expression is not written."""


def _normalized(expression: str, dialect: str = "re2", renamed: dict[str, str] | None = None) -> str:
    """`expression` with the RE2 constructs Python's parser does not read written as Python reads them. A group name
    regexp2 reads again is written with a name of its own, in `renamed` with the name it repeats (`_exclusive`)."""
    if dialect not in DIALECTS:
        raise ValueError(f"no dialect {dialect!r}")
    source = parser.Tokenizer(expression)
    out: list[str] = []
    names: set[str] = set()
    renamed = {} if renamed is None else renamed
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
                out.append(_escape(token, source, dialect))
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
            if source.next == "<" or not letters and source.next == "P":
                opened = source.get()
                if opened == "<" and source.next in ("=", "!"):
                    out.append("(?<")
                elif opened == "P" and not source.match("<"):
                    out.append("(?P")  # `(?P=name)`, `(?P>name)`: Python's parser reads or refuses them
                else:
                    name = source.getuntil(">", "group name")
                    if dialect == "regexp2" and name in names:  # one group for both, in regexp2 alone
                        number = 2
                        while f"{name}_{number}" in names:
                            number += 1
                        renamed[f"{name}_{number}"], name = name, f"{name}_{number}"
                    names.add(name)
                    out.append(f"(?P<{name}>")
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
            out.append(_escape(token, source, dialect))
        leads = False
    return "".join(out) + ")" * len(scoped[-1])


def _escape(token: str, source, dialect: str = "re2") -> str:
    if dialect == "javascript" and token in ("\\p", "\\P") and source.next == "{":
        source.get()
        escape = f"{token}{{{source.getuntil('}', 'property')}}}"
        if escape not in PROPERTIES:
            raise Refused(f"the property `{escape}`")
        return f"\\U{PROPERTIES[escape]:08x}"
    if token == "\\z":
        return "\\Z"
    if token == "\\x" and source.next == "{":
        source.get()
        return f"\\U{int(source.getuntil('}', 'character'), 16):08x}"
    if token[:2] in UNREAD:
        raise Refused(f"`{token}`, which Python's parser does not read as RE2")
    return token


def _char(code: int, in_class: bool = False) -> str:
    if code in PROPERTY_ESCAPES:
        return PROPERTY_ESCAPES[code]
    char = chr(code)
    if char in (CLASS_SYNTAX if in_class else SYNTAX):
        return "\\" + char
    if char in NAMED:
        return NAMED[char]
    return char if 0x20 <= code < 0x7f else f"\\x{{{code:x}}}"


def _class(members, js: bool = False, invert: bool = False, fold: bool = False) -> str:
    """The class of `members`, the complement of it with `invert`; JavaScript's `\\s` with `js`. A negated class inside a
    negated one, or beside another, is written as its members (`_left`)."""
    negate, parts, negated = invert, [], []
    for op, value in members:
        if op is sre.NEGATE:
            negate = not invert
        elif op is sre.LITERAL:
            parts.append(_char(value, True))
        elif op is sre.RANGE:
            parts.append(f"{_char(value[0], True)}-{_char(value[1], True)}")
        elif op is sre.CATEGORY and value in CATEGORIES:
            set_, negative = CATEGORIES[value]
            (negated if negative else parts).append(JS_SPACE if js and set_ == CATEGORIES[sre.CATEGORY_SPACE][0] else set_)
        else:
            raise Refused(f"`{value}` in a class")
    if not negated:
        return f"[{'^' if negate else ''}{''.join(parts)}]"
    if not negate and len(negated) == 1:
        return f"(?:[^{negated[0]}]|[{''.join(parts)}])" if parts else f"[^{negated[0]}]"
    if js:  # JavaScript's `\\s` is Unicode's: what it leaves out is no finite set
        raise Refused("a negated class inside a class with another negation")
    left = _left([member for member in members if member[0] is not sre.NEGATE], fold)
    return f"[{'' if negate else '^'}{left}]"


def _left(members, fold: bool) -> str:
    """The ASCII characters none of `members` matches, as the members of a class: what RE2's negated classes, which
    are ASCII, all leave out, but the other members, in both cases under `fold`. A member beyond ASCII under `fold` is
    refused, since RE2 folds `K` and `S` with characters beyond it."""
    if fold and any(op is sre.LITERAL and value >= 0x80 or op is sre.RANGE and value[1] >= 0x80
                    for op, value in members):
        raise Refused("a class with negations and a member beyond ASCII under the flag `i`")
    codes = [code for code in range(0x80)
             if not any(_member((sre.IN, members), char) for char in {chr(code), chr(code).swapcase() if fold else ""}
                        if char)]
    if not codes:
        raise Refused("a class whose negations leave no member")
    out, start = [], 0
    while start < len(codes):  # a run of three or more as a range
        end = start
        while end + 1 < len(codes) and codes[end + 1] == codes[end] + 1:
            end += 1
        out += ([f"{_char(codes[start], True)}-{_char(codes[end], True)}"] if end - start >= 2
                else [_char(code, True) for code in codes[start:end + 1]])
        start = end + 1
    return "".join(out)


def _count(low: int, high: int) -> str:
    if high == sre.MAXREPEAT:
        return {0: "*", 1: "+"}.get(low, f"{{{low},}}")
    if (low, high) == (0, 1):
        return "?"
    return f"{{{low}}}" if low == high else f"{{{low},{high}}}"


def _written(items, dotall: bool, multiline: bool, fold: bool, groups: dict[int, str], js: bool = False) -> str:
    """`items` in RE2's syntax (a pre-order walk of Python's tree), its groups kept, with their names (`groups`, by
    number). `dotall`, `multiline` and `fold` (the flag `i`) are the flags in force where `items` stand: a group
    writes only the one it changes."""
    out = []
    again = functools.partial(_written, groups=groups, js=js)
    for op, value in items:
        if op is sre.LITERAL:
            out.append(_char(value))
        elif op is sre.NOT_LITERAL:
            out.append(f"[^{_char(value, True)}]")
        elif op is sre.ANY:
            out.append("[\\s\\S]" if dotall else JS_ANY if js else "[^\\n]")
        elif op is sre.IN:
            out.append(_class(value, js, fold=fold))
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


def _literal(expression: str) -> tuple[str, int]:
    """The source and the flags of a JavaScript regular expression literal, `/source/flags`. Raises `Refused`."""
    source, slash, letters = expression.rpartition("/")
    if not expression.startswith("/") or not slash or len(source) < 2:
        raise Refused("not a regular expression literal, `/source/flags`")
    if set(letters) - set(JS_FLAGS) or len(set(letters)) < len(letters):
        raise Refused(f"the flags `{letters}`")
    if "u" not in letters and "\\p" in source.replace("\\\\", ""):
        raise Refused("`\\p` without the flag `u`, a letter p")
    flags = 0
    for letter in letters:
        flags |= JS_FLAGS[letter]
    return source[1:], flags


def _parsed(expression: str, dialect: str = "re2", renamed: dict[str, str] | None = None):
    """Python's tree of `expression`, written in `dialect`, and in `renamed` the group names it writes again under a
    name of their own (regexp2's). Raises `Refused`."""
    flags = 0
    if dialect == "javascript":
        expression, flags = _literal(expression)
    renamed = {} if renamed is None else renamed
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error")  # a set Python will read otherwise (`[[`, `--`, `&&`) is refused too
            tree = parser.parse(_normalized(expression, dialect, renamed), flags)
    except (re.error, FutureWarning, RecursionError) as error:
        raise Refused(f"not an expression Python's parser reads: {error}") from None
    if renamed:
        _exclusive(tree, renamed)
    return tree


def _places(items, path: tuple = ()):
    """Each numbered group of `items` with what it stands in, outermost first: an alternative of an alternation (the
    alternation and the alternative's index), else `None` (a repetition, a lookaround)."""
    for op, value in items:
        if op is sre.SUBPATTERN:
            if value[0] is not None:
                yield value[0], path
            yield from _places(value[3], path)
        elif op is sre.BRANCH:
            for index, branch in enumerate(value[1]):
                yield from _places(branch, (*path, (id(value), index)))
        elif op in (*REPEATS, sre.ASSERT, sre.ASSERT_NOT):
            yield from _places(value[-1], (*path, None))


def _exclusive(tree, renamed: dict[str, str]) -> None:
    """Refuses a group name written more than once (`renamed`) unless its groups stand in different alternatives of
    one alternation, outside any repetition, and no other name stands beside it: then at most one of them takes part
    in a match, as regexp2's one group of that name would, and the only named one."""
    places = dict(_places(list(tree)))
    groups: dict[str, list[int]] = {}
    for name, number in tree.state.groupdict.items():
        groups.setdefault(renamed.get(name, name), []).append(number)
    if len(groups) > 1:
        raise Refused("a group name written twice beside another named group")
    (numbers,) = groups.values()
    for first, second in itertools.combinations(numbers, 2):
        one, other = places.get(first, (None,)), places.get(second, (None,))
        apart = next(((step, then) for step, then in zip(one, other) if step != then), None)
        if None in one + other or apart is None or apart[0][0] != apart[1][0]:  # not two alternatives of one
            raise Refused("a group name written twice where both groups can take part in a match")


def repeated(expression: str, dialect: str = "re2") -> set[str]:
    """The group names `expression` writes more than once (regexp2 reads them as one group). Raises `Refused`."""
    renamed: dict[str, str] = {}
    _parsed(expression, dialect, renamed)
    return set(renamed.values())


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


def _member(item, char: str) -> bool:
    """Whether one character of a tree, a literal or a class, matches `char` (case as written)."""
    op, value = item
    if op is sre.LITERAL:
        return chr(value) == char
    if op is not sre.IN:
        raise Refused(f"`{str(op).lower()}` in a lookahead")
    found, negate = False, False
    for member, data in value:
        if member is sre.NEGATE:
            negate = True
        elif member is sre.LITERAL:
            found |= chr(data) == char if data not in PROPERTY_ESCAPES else _property(data, char)
        elif member is sre.RANGE:
            found |= data[0] <= ord(char) <= data[1]
        elif member is sre.CATEGORY and data in CATEGORIES:
            found |= bool(re.fullmatch(f"[{CATEGORIES[data][0]}]", char)) != CATEGORIES[data][1]
        else:
            raise Refused(f"`{data}` in a lookahead")
    return found != negate


def _property(code: int, char: str) -> bool:
    sign, name = PROPERTY_ESCAPES[code][1], PROPERTY_ESCAPES[code][3]
    return unicodedata.category(char).startswith(name) == (sign == "p")


def _not_ahead(alternatives: list, fold: bool, js: bool) -> str:
    """What a negative lookahead of `alternatives`, each a run of single characters, lets follow: the end, a
    character none of them starts with, or such a first character and what the rest of those alternatives let
    follow. Each alternative longer than one character starts with a literal that no shorter one matches."""
    if any(not run for run in alternatives):
        raise Refused("a negative lookahead that never matches")
    singles = [run[0] for run in alternatives if len(run) == 1]
    longer: dict[str, list] = {}
    for run in alternatives:
        if len(run) > 1:
            if run[0][0] is not sre.LITERAL or any(_member(item, chr(run[0][1])) for item in singles):
                raise Refused("a negative lookahead whose longer alternatives start other than with a literal")
            longer.setdefault(chr(run[0][1]), []).append(run[1:])
    members = []
    for op, value in singles:
        if op is sre.LITERAL:
            members.append((op, value))
        elif op is sre.IN and all(member is not sre.NEGATE for member, _data in value):
            members += value
        else:
            raise Refused(f"`{str(op).lower()}` in a negative lookahead")
    members += [(sre.LITERAL, ord(char)) for char in longer]
    out = ["\\z", _class(members, js, invert=True)]
    out += [_char(ord(char)) + _not_ahead(rests, fold, js) for char, rests in longer.items()]
    return "(?:" + "|".join(out) + ")"


def _edge(item, behind: bool, flags: tuple, groups: dict[int, str], js: bool) -> tuple[str, int]:
    """A lookaround at an edge of a JavaScript expression, written as what it matches outside the secret, and how
    many characters it takes before the secret (a lookbehind)."""
    op, (direction, items) = item
    if op is sre.ASSERT:
        written = _written(items, *flags, groups, js)
        width = parser.SubPattern(parser.State(), items).getwidth()
        if behind and width[0] != width[1]:
            raise Refused("a lookbehind of variable width")
        return f"(?:{written})", width[0] if behind else 0
    if behind:
        if len(items) != 1 or items[0][0] not in (sre.LITERAL, sre.IN):
            raise Refused("a negative lookbehind of more than one character")
        single = [items[0]] if items[0][0] is sre.LITERAL else items[0][1]
        return f"(?:\\A|{_class(single, js, invert=True)})", 1
    alternatives = items[0][1][1] if len(items) == 1 and items[0][0] is sre.BRANCH else [items]
    flat = []
    for run in alternatives:
        if any(op is sre.IN and len(value) == 1 and value[0][0] is sre.IN for op, value in run):
            raise Refused("a nested class in a lookahead")
        flat.append(list(run))
    return _not_ahead(flat, flags[2], js), 0


def javascript(expression: str) -> tuple[str, int]:
    """A JavaScript regular expression literal (`/source/flags`) in RE2's syntax, its match in the group `secret`,
    and how many characters before the secret it takes (`Rule.behind`). RE2 reads no lookaround, so one at an edge,
    a lookbehind before everything or a lookahead after it, is written as what it matches outside the secret (a
    negative lookbehind of one character `[^…]` or the start, a negative lookahead its complement or the end); the
    engine then looks for the next match from the secret's end, stepping back over what the lookbehind takes, as
    JavaScript does with `g`. Raises `Refused`."""
    tree = _parsed(expression, "javascript")
    flags = tree.state.flags
    groups = {number: name for name, number in tree.state.groupdict.items()}
    if SECRET in tree.state.groupdict:
        raise Refused(f"a group named `{SECRET}`")
    fold, dotall, multiline = bool(flags & re.IGNORECASE), bool(flags & re.DOTALL), bool(flags & re.MULTILINE)
    items, before, after, behind = list(tree), "", "", 0
    edges = (dotall, multiline, fold)
    if items and items[0][0] in (sre.ASSERT, sre.ASSERT_NOT) and items[0][1][0] < 0:
        before, behind = _edge(items.pop(0), True, edges, groups, True)
    elif items and items[0][0] is sre.BRANCH and all(
            len(branch) == 1 and branch[0][0] in (sre.ASSERT, sre.ASSERT_NOT) and branch[0][1][0] < 0
            for branch in items[0][1][1]):  # one of several lookbehinds: `(?:(?<!…)|(?<=…))`
        written = [_edge(branch[0], True, edges, groups, True) for branch in items.pop(0)[1][1]]
        before = "(?:" + "|".join(text[3:-1] for text, _width in written) + ")"
        behind = max(width for _text, width in written)
    if items and items[-1][0] in (sre.ASSERT, sre.ASSERT_NOT) and items[-1][1][0] > 0:
        after, _width = _edge(items.pop(), False, edges, groups, True)
    body = _written(items, dotall, multiline, fold, groups, js=True)
    return ("(?i)" if fold else "") + before + f"(?P<{SECRET}>{body})" + after, behind


def re2(expression: str, dialect: str = "re2") -> str:
    """`expression`, written in `dialect`, in RE2's own syntax with its groups and their names kept: Rust's `x` and
    regexp2's `Multiline` written out, which RE2 does not read. Raises `Refused`."""
    tree = _parsed(expression, dialect)
    flags = tree.state.flags | (re.MULTILINE if dialect == "regexp2" else 0)
    groups = {number: name for name, number in tree.state.groupdict.items()}
    fold, dotall = bool(flags & re.IGNORECASE), bool(flags & re.DOTALL)
    return ("(?i)" if fold else "") + _written(list(tree), dotall, bool(flags & re.MULTILINE), fold, groups)
