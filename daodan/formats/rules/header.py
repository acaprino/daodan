"""`.h`: Objective-C, C++ or C, read from the syntax tree (route R3dx of `https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/header-language`).

In order: Objective-C by its directives; C++ when its grammar finds a declaration C lacks outside a `__cplusplus` block;
else the grammar that errs less, C on a tie. The text read is bounded by a count, never a clock: `detection.MAX_CHARS`
characters of it (not bytes: the cut is `text[:MAX_CHARS]`), cut before a comment that never closes (the grammars are quadratic on `/* /* /*`). A header whose first C++
declaration lies further reads as C, the suffix's answer, as it does with no grammar. (`https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/header-language`
measures the bound: `results/product.json`.)

Tool: the tree-sitter grammars of C and C++, injected through `PARSER` (Daodan's sha256-pinned bundle loader) or loaded
from already-installed per-grammar packages (`tree_sitter_c` / `tree_sitter_cpp`) outside the current working directory.
Unverified `tree_sitter_language_pack` downloads are never invoked here. The few expressions left read text with no
tree: comments and strings, and the directives of Objective-C, which the pack's Objective-C grammar takes C and C++
headers for.
"""
from __future__ import annotations

from collections import deque
from collections.abc import Callable
import importlib.machinery
import importlib.util
from pathlib import Path
import re
import sys
import threading
from typing import Any


# Optional parser provider `(language: str) -> (Parser, Any) | None`. `daodan.core.languages` binds its sha256-pinned
# loader here; standalone callers fall back only to installed non-CWD `tree_sitter_c` / `tree_sitter_cpp` packages.
PARSER: Callable[[str], Any] | None = None

# The only expressions left, on text with no tree to read: comments and strings, and the directives of Objective-C,
# which the pack's Objective-C grammar takes C and C++ headers for (R2o and R3 of the benchmark lose 525 symbols to it).
# No pattern has a way back (possessive `*+`, a comment never closed runs to the end), so each costs in line with the text.
_C_NOISE_RE = re.compile(
    r'//[^\n]*|/\*.*?(?:\*/|\Z)|(?<![A-Za-z0-9_])(?:u8|[LuU])?R"([^\s()\\]{0,16}+)\(.*?(?:\)\1"|\Z)'
    r'|(?<!\\)"(?:\\.|[^"\\\n])*+"|(?<!\\)\'(?:\\.|[^\'\\\n])*+\'',
    re.DOTALL,
)
_OBJC_HEADER_RE = re.compile(r"^[ \t]*@(?:interface|implementation|protocol|class|property|end)\b", re.MULTILINE)

# What C cannot declare: the nodes of the C++ grammar that C has not, at the level of a declaration, and three that need a look
# at the node (a class with a body, an `enum class`, a struct with a method). Found by walking the tree, not by a query: a query
# over a root with thousands of children of error is quadratic in their number, the walk is not.
_CPP_DECLARATIONS = frozenset({
    "namespace_definition", "namespace_alias_definition", "template_declaration", "template_instantiation", "access_specifier",
    "using_declaration", "alias_declaration", "base_class_clause", "friend_declaration", "concept_definition"})
_BLOCK_HEAD = {"preproc_if": "condition", "preproc_ifdef": "name"}  # where an `#if` block says what it is for
_STANDALONE_MODULES = {"c": "tree_sitter_c", "cpp": "tree_sitter_cpp"}
_LOAD_ERRORS = (ImportError, AttributeError, TypeError, ValueError, LookupError, OSError)
_LANG_LOCK = threading.Lock()
_LANGUAGES: dict[str, Any] = {}
_LOCAL = threading.local()


def _method(member) -> bool:
    """A function a struct defines, or a method it declares (a function pointer field has a parenthesized declarator)."""
    return member.type == "function_definition" or member.type == "field_declaration" and any(
        d.type == "function_declarator" and any(n.type == "field_identifier" for n in d.children_by_field_name("declarator"))
        for d in member.children_by_field_name("declarator"))


def _cpp_declaration(node) -> bool:
    kind = node.type
    if kind == "struct_specifier":
        body = node.child_by_field_name("body")
        return body is not None and any(_method(member) for member in body.children)
    return (kind in _CPP_DECLARATIONS or kind == "class_specifier" and node.child_by_field_name("body") is not None
            or kind == "enum_specifier" and any(child.type == "class" for child in node.children))


def _cpp_declared(root) -> bool:
    """Whether the tree has a declaration only C++ makes, outside the `#if` blocks whose head names `__cplusplus` (where a
    C header keeps its C++ for a C++ compiler): one walk, which leaves those blocks out and stops at the first one found."""
    cursor = root.walk()
    while True:
        node = cursor.node
        if _cpp_declaration(node):
            return True
        field = _BLOCK_HEAD.get(node.type)
        head = node.child_by_field_name(field) if field else None
        if not (head is not None and (b"__cplusplus" in head.text or b"__OBJC__" in head.text)) and cursor.goto_first_child():
            continue
        while not cursor.goto_next_sibling():
            if not cursor.goto_parent():
                return False


def _has_objc_token(cond: str) -> bool:
    """Whether a preprocessor condition names the `__OBJC__` identifier."""
    start = 0
    while True:
        idx = cond.find("__OBJC__", start)
        if idx < 0:
            return False
        before_ok = idx == 0 or not (cond[idx - 1].isalnum() or cond[idx - 1] == "_")
        after = idx + 8
        after_ok = after == len(cond) or not (cond[after].isalnum() or cond[after] == "_")
        if before_ok and after_ok:
            return True
        start = idx + 1


def _objc_guard_lines(stripped: str) -> set[int]:
    """0-based indices of body lines inside `#ifdef __OBJC__` / `#if defined(__OBJC__)` blocks (and the `#else` of
    `#ifndef __OBJC__`), keeping preprocessor directives so `#if`/`#else`/`#endif` nesting stays balanced."""
    if "__OBJC__" not in stripped:
        return set()
    skipped: set[int] = set()
    stack: list[str] = []
    for idx, line in enumerate(stripped.splitlines()):
        s = line.lstrip(" \t")
        if s.startswith("#"):
            rest = s[1:].lstrip(" \t")
            end = 0
            while end < len(rest) and rest[end].isalpha():
                end += 1
            directive = rest[:end]
            cond = rest[end:]
            if directive == "ifdef":
                stack.append("objc_skip" if _has_objc_token(cond) else "other")
            elif directive == "ifndef":
                stack.append("objc_else" if _has_objc_token(cond) else "other")
            elif directive == "if":
                if _has_objc_token(cond):
                    negated = cond.lstrip().startswith("!") and "&&" not in cond and "||" not in cond
                    stack.append("objc_else" if negated else "objc_skip")
                else:
                    stack.append("other")
            elif directive == "elif" and stack:
                if _has_objc_token(cond):
                    negated = cond.lstrip().startswith("!") and "&&" not in cond and "||" not in cond
                    stack[-1] = "objc_else" if negated else "objc_skip"
                else:
                    stack[-1] = "other"
            elif directive == "else" and stack:
                if stack[-1] == "objc_skip":
                    stack[-1] = "other"
                elif stack[-1] == "objc_else":
                    stack[-1] = "objc_skip"
            elif directive == "endif" and stack:
                stack.pop()
        elif "objc_skip" in stack:
            skipped.add(idx)
    return skipped


def _drop_lines(text: str, skipped: set[int]) -> str:
    if not skipped:
        return text
    return "".join(line for idx, line in enumerate(text.splitlines(keepends=True)) if idx not in skipped)


def _head(content: str) -> str:
    """The text the grammars read, without the comment that runs to its end (`/*` with no `*/`: the grammars read the
    rest of the text again at each one, and `detect` can cut a comment open at its bound)."""
    if "/*" not in content:
        return content
    last = deque(_C_NOISE_RE.finditer(content), maxlen=1)
    return content[:last[0].start()] if last and last[0].end() == len(content) and last[0].group().startswith("/*") else content


def _safe_search_paths() -> list[str]:
    """`sys.path` entries without `""` or the current working directory (never load project-owned code on the host)."""
    try:
        cwd = Path.cwd().resolve()
    except OSError:
        cwd = None
    safe: list[str] = []
    for entry in sys.path:
        if not entry:
            continue
        try:
            if cwd is not None and Path(entry).resolve() == cwd:
                continue
        except OSError:
            continue
        safe.append(entry)
    return safe


def _safe_tree_sitter():
    """Load `tree_sitter` from already-loaded modules or non-CWD `sys.path` entries only."""
    existing = sys.modules.get("tree_sitter")
    if existing is not None:
        return existing
    spec = importlib.machinery.PathFinder.find_spec("tree_sitter", _safe_search_paths())
    if spec is None or spec.loader is None:
        return None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["tree_sitter"] = mod
    try:
        spec.loader.exec_module(mod)
    except BaseException:
        sys.modules.pop("tree_sitter", None)
        raise
    return mod


def _standalone_language(language: str):
    """Load and cache an immutable `tree_sitter.Language` for `c` or `cpp` from an installed non-CWD package."""
    if language in _LANGUAGES:
        return _LANGUAGES[language]
    with _LANG_LOCK:
        if language in _LANGUAGES:
            return _LANGUAGES[language]
        module_name = _STANDALONE_MODULES.get(language)
        if module_name is None:
            _LANGUAGES[language] = None
            return None
        try:
            spec = importlib.machinery.PathFinder.find_spec(module_name, _safe_search_paths())
            ts = _safe_tree_sitter() if spec is not None and spec.loader is not None else None
            if spec is None or spec.loader is None or ts is None:
                _LANGUAGES[language] = None
                return None
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            lang = ts.Language(mod.language())
        except _LOAD_ERRORS:
            _LANGUAGES[language] = None
            return None
        _LANGUAGES[language] = lang
        return lang


def _standalone_parser(language: str):
    """Per-thread cached `(Parser, Language)` for standalone use when `PARSER` is unbound."""
    parsers = getattr(_LOCAL, "parsers", None)
    if parsers is None:
        parsers = {}
        _LOCAL.parsers = parsers
    if language in parsers:
        return parsers[language]
    lang = _standalone_language(language)
    if lang is None:
        parsers[language] = None
        return None
    try:
        ts = _safe_tree_sitter()
        pair = (ts.Parser(lang), lang) if ts is not None else None
    except _LOAD_ERRORS:
        pair = None
    parsers[language] = pair
    return pair


def _parse(language: str, source: bytes):
    loaded = PARSER(language) if PARSER is not None else _standalone_parser(language)
    return loaded[0].parse(source).root_node if loaded else None


def _errors(root) -> int:
    """The ERROR and MISSING nodes of a tree, found where `has_error` says one lies below: a query for them is quadratic on a
    tree that is a flat run of errors (a text of `{`), this is not."""
    count, stack = 0, [root]
    while stack:
        node = stack.pop()
        count += node.type == "ERROR" or node.is_missing
        stack.extend(child for child in node.children if child.has_error)
    return count


class HeaderLanguage:
    """`.h`: C++ or Objective-C by Linguist's name; None for C, which the extension already answers."""
    id = "h.syntax-tree"
    extensions = (".h",)
    languages = ("C++", "Objective-C")
    why = ("A header is C, C++ or Objective-C and its suffix cannot say which: the directives of Objective-C, then a "
           "declaration only C++ has, then the grammar that errs less, C on a tie.")
    source = "Daodan, `languages/header.py` before T1.A.1 (route R3dx of `benchmarks/header-language`)."
    yes = (("namespace a { int x; }\n", "C++"), ("@interface X\n@end\n", "Objective-C"))
    no = ("int a;\n", "struct S { int a; int (*cb)(int); };\n", "")

    def parser_available(self) -> bool:
        return _parse("cpp", b"int a;") is not None and _parse("c", b"int a;") is not None

    def decide(self, text: str) -> str | None:
        stripped = _C_NOISE_RE.sub(lambda m: "\n" * m.group(0).count("\n") or " ", text)
        objc_lines = _objc_guard_lines(stripped)
        if _OBJC_HEADER_RE.search(_drop_lines(stripped, objc_lines)):
            return "Objective-C"
        source = _drop_lines(_head(text), objc_lines).encode("utf-8", "replace")
        cpp = _parse("cpp", source)
        if cpp is None:
            return None
        if _cpp_declared(cpp):
            return "C++"
        c = _parse("c", source)
        if c is None or not c.has_error:  # no error to count in C: C++ cannot have fewer, and a tie is C
            return None
        return "C++" if _errors(cpp) < _errors(c) else None
