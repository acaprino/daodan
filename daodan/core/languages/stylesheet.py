"""
Stylesheet adapter: CSS, SCSS and LESS.

A stylesheet has no classes and no functions, but it has the unit a claim about
a screen cites: the rule. Every applied rule becomes a symbol with an exact
span, named by the selector it applies as once nesting is flattened and
qualified by the at-rules around it, so `@media (max-width: 600px) { .a .b }`
is one symbol. An edit inside it marks stale the claims about it and about the
symbols enclosing it, as a class encloses its methods, never those about its
siblings. A name repeated in one file keeps one symbol per occurrence (`.a`, `.a (2)`).
Top-level at-rules and Sass or LESS variables are symbols too; mixins and Sass
functions are the stylesheet's functions.

This exists because of an incident, not for completeness. On 2026-09-14 the
global rule `.dark #root > div:first-child { position: relative }` overrode a
consent modal's `position: fixed` and locked users out of an app on mobile,
and the Codebase Map run that had the modal in its inventory had not recorded the
stylesheet at all, and 4.1.0 recorded stylesheets only as hashes. The modal's
`fixed` was written `@apply fixed`, like most of that stylesheet, so Tailwind's
layout utilities are expanded into the declarations they inline.

Primary parsing uses tree-sitter (`css`, `scss`, `less` from
`tree-sitter-language-pack`). Indented Sass (`.sass`) has no grammar in
`tree-sitter-language-pack 1.13.5`, so `_indented_to_scss` translates its
indentation into SCSS braces/semicolons line for line before parsing with
`tree-sitter-scss`. When a sheet contains dialect recovery edge cases that
trigger `has_error` in the tree-sitter grammar (plain CSS `//` browser-drop
semantics, HTML `<!--`/`-->` delimiters, custom-property `{...}` token blocks,
or SCSS `--prop: //url;` values) or when a grammar is unavailable,
`_parse_sheet_recovery` preserves exact CSS/SCSS/LESS semantics.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Callable, Iterator
from urllib.parse import urlsplit

from . import _treesitter
from .base import MAX_SYMBOL_LINE, LanguageAdapter, ClassInfo, FunctionInfo, ImportInfo, ParameterInfo, ParseResult
from .comments import CommentToken

__all__ = [
    "Declaration",
    "Node",
    "Sheet",
    "adapter",
    "blank_strings",
    "blank_urls",
    "dialect_for",
    "import_layer",
    "is_property_name",
    "iter_class_or_id",
    "iter_styled_blocks",
    "normalize_selector",
    "parse_sheet",
    "split_top_level",
    "strip_important",
    "utility_declarations",
]

_LANGUAGE_NAME = "css"

# At-rules whose body is a definition, not styles applied where they stand.
_DEFINITION_AT_RULES = frozenset({"mixin", "function"})
_BLOCK_NODE_TYPES = frozenset({"block", "keyframe_block_list"})
_WRAPPER_CLAUSE_TYPES = frozenset({"else_clause", "else_if_clause"})
_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")


def _is_comment_node(node_type: str) -> bool:
    return "comment" in node_type.lower()


def _is_word_char(ch: str) -> bool:
    return ch.isalnum() or ch == "_"


def _is_ident_char(ch: str) -> bool:
    return ch.isalnum() or ch in ("_", "-")


def _scan_ident(text: str, start: int) -> int:
    i = start
    n = len(text)
    while i < n and _is_ident_char(text[i]):
        i += 1
    return i


def _at_name(text: str) -> tuple[str, int] | None:
    if not text.startswith("@"):
        return None
    end = _scan_ident(text, 1)
    return (text[1:end], end) if end > 1 else None


def _definition_head(prelude: str) -> tuple[str, str] | None:
    at = _at_name(prelude)
    if at is None:
        return None
    i = at[1]
    n = len(prelude)
    if i >= n or not prelude[i].isspace():
        return None
    while i < n and prelude[i].isspace():
        i += 1
    end = _scan_ident(prelude, i)
    if end == i:
        return None
    name = prelude[i:end]
    rest = prelude[end:].lstrip()
    if rest.startswith("("):
        close = rest.rfind(")")
        if close >= 1:
            return name, rest[1:close]
    return name, ""


def _less_mixin_head(prelude: str) -> tuple[str, int] | None:
    if not prelude or prelude[0] not in (".", "#"):
        return None
    end = _scan_ident(prelude, 1)
    if end == 1:
        return None
    j = end
    n = len(prelude)
    while j < n and prelude[j].isspace():
        j += 1
    if j < n and prelude[j] == "(":
        return prelude[:end], j + 1
    return None


def _strip_less_guard(prelude: str) -> str:
    n = len(prelude)
    i = 0
    while i < n:
        if prelude[i].isspace():
            ws_start = i
            while i < n and prelude[i].isspace():
                i += 1
            if prelude.startswith("when", i) and i + 4 < n and prelude[i + 4].isspace():
                return prelude[:ws_start]
        else:
            i += 1
    return prelude


def _less_detached(prelude: str) -> str | None:
    at = _at_name(prelude)
    if at is None:
        return None
    return f"@{at[0]}" if prelude[at[1]:].strip() == ":" else None


def _less_variable(text: str) -> str | None:
    at = _at_name(text)
    if at is None:
        return None
    return f"@{at[0]}" if text[at[1]:].lstrip().startswith(":") else None


def _scss_variable(text: str) -> str | None:
    if not text.startswith("$"):
        return None
    end = _scan_ident(text, 1)
    if end > 1 and text[end:].lstrip().startswith(":"):
        return text[:end]
    return None


def _nested_property(prelude: str) -> tuple[str, str] | None:
    if not prelude or not ((prelude[0].isascii() and prelude[0].isalpha()) or prelude[0] == "-"):
        return None
    end = _scan_ident(prelude, 1)
    j = end
    n = len(prelude)
    while j < n and prelude[j].isspace():
        j += 1
    if j >= n or prelude[j] != ":":
        return None
    rest = prelude[j + 1:]
    if not rest:
        return prelude[:end], ""
    if rest[0].isspace():
        return prelude[:end], rest.lstrip()
    return None


def _is_custom_property_head(text: str) -> bool:
    s = text.lstrip()
    if not s.startswith("--"):
        return False
    end = _scan_ident(s, 2)
    return end > 2 and s[end:].lstrip().startswith(":")


def is_property_name(prop: str) -> bool:
    """Whether `prop` is a valid CSS custom or standard property name."""
    if not prop:
        return False
    if prop.startswith("--"):
        return len(prop) > 2 and all(_is_ident_char(ch) for ch in prop[2:])
    s = prop[1:] if prop.startswith("*") else prop
    if s.startswith("-"):
        s = s[1:]
    return bool(s) and s[0].isascii() and (s[0].isalpha() or s[0] == "_") and all(_is_ident_char(ch) for ch in s[1:])


def strip_important(value: str) -> tuple[str, bool]:
    """Strip a trailing `!important` flag (case-insensitive) and return `(cleaned, had_important)`."""
    trimmed = value.rstrip()
    if trimmed.lower().endswith("important"):
        before = trimmed[:-9].rstrip()
        if before.endswith("!"):
            return before[:-1].strip(), True
    return value, False


def blank_strings(text: str, *, preserve_newlines: bool = False, replacement: str = "") -> str:
    """Remove or blank single- and double-quoted strings, respecting backslash escapes."""
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in ("'", '"'):
            quote = ch
            j = i + 1
            while j < n:
                if text[j] == "\\" and j + 1 < n:
                    j += 2
                    continue
                if text[j] == quote:
                    j += 1
                    break
                j += 1
            if j <= n and j > i + 1 and text[j - 1] == quote:
                if preserve_newlines:
                    out.append("".join("\n" if c == "\n" else " " for c in text[i:j]))
                elif replacement:
                    out.append(replacement)
                i = j
                continue
        out.append(ch)
        i += 1
    return "".join(out)


def blank_urls(text: str, replacement: str = "") -> str:
    """Remove or blank case-insensitive `url(...)` spans."""
    out: list[str] = []
    i = 0
    n = len(text)
    lowered = text.lower()
    while i < n:
        if lowered.startswith("url(", i):
            close = text.find(")", i + 4)
            if close >= 0:
                if replacement:
                    out.append(replacement)
                i = close + 1
                continue
        out.append(text[i])
        i += 1
    return "".join(out)


def _consume_escape(text: str, start: int) -> int:
    """Return index just after a CSS escape starting at `text[start] == '\\\\'`, or `start` if none."""
    n = len(text)
    if start + 1 >= n or text[start] != "\\":
        return start
    j = start + 1
    hex_end = j
    while hex_end < n and hex_end - j < 6 and text[hex_end] in _HEX_DIGITS:
        hex_end += 1
    if hex_end > j:
        if hex_end < n and text[hex_end].isspace():
            return hex_end + 1
        return hex_end
    return start + 2


def iter_class_or_id(text: str) -> Iterator[tuple[int, int, str, str]]:
    """Yield `(start, end, prefix, ident)` for each unescaped `.class` or `#id` in `text`."""
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in (".", "#") and (i == 0 or text[i - 1] != "\\"):
            j = i + 1
            k = j
            if text.startswith("--", j):
                k = j + 2
            else:
                if k < n and text[k] == "-":
                    k += 1
                if k < n and text[k] == "\\":
                    esc_end = _consume_escape(text, k)
                    k = esc_end if esc_end > k else j
                elif k < n and (text[k].isalpha() or text[k] == "_"):
                    k += 1
                else:
                    k = j
            if k > j:
                while k < n:
                    if text[k] == "\\":
                        esc_end = _consume_escape(text, k)
                        if esc_end == k:
                            break
                        k = esc_end
                    elif _is_ident_char(text[k]):
                        k += 1
                    else:
                        break
                yield i, k, ch, text[j:k]
                i = k
                continue
        i += 1


def _strip_import_options(rest: str) -> str:
    s = rest.lstrip()
    if s.startswith("("):
        close = s.find(")")
        if close >= 0:
            return s[close + 1:]
    return rest


def _scan_import_targets(rest: str) -> tuple[list[str], str]:
    """Return `(targets, text_without_targets)` for `@import`/`@use`/`@forward` arguments."""
    targets: list[str] = []
    out: list[str] = []
    i = 0
    n = len(rest)
    lowered = rest.lower()
    while i < n:
        if lowered.startswith("url(", i):
            j = i + 4
            while j < n and rest[j].isspace():
                j += 1
            quote = ""
            if j < n and rest[j] in ("'", '"'):
                quote = rest[j]
                j += 1
            val_start = j
            while j < n and rest[j] not in ("'", '"', ")") and not rest[j].isspace():
                j += 1
            val = rest[val_start:j]
            ok = True
            if quote:
                if j < n and rest[j] == quote:
                    j += 1
                else:
                    ok = False
            if ok:
                while j < n and rest[j].isspace():
                    j += 1
                if j < n and rest[j] == ")":
                    targets.append(val)
                    out.append(" ")
                    i = j + 1
                    continue
        if rest[i] in ("'", '"'):
            quote = rest[i]
            close = rest.find(quote, i + 1)
            if close >= 0:
                targets.append(rest[i + 1:close])
                out.append(" ")
                i = close + 1
                continue
        out.append(rest[i])
        i += 1
    return targets, "".join(out)


def import_layer(rest: str) -> tuple[bool, str]:
    """Return `(has_layer, layer_name)` from `@import` arguments (with `layer` or `layer(name)`)."""
    _, without_targets = _scan_import_targets(rest)
    lowered = without_targets.lower()
    n = len(without_targets)
    i = 0
    while i < n:
        pos = lowered.find("layer", i)
        if pos < 0:
            break
        before_ok = pos == 0 or not _is_word_char(without_targets[pos - 1])
        after = pos + 5
        after_ok = after == n or not _is_ident_char(without_targets[after])
        if before_ok and after_ok:
            if after < n and without_targets[after] == "(":
                close = without_targets.find(")", after + 1)
                if close >= 0:
                    return True, without_targets[after + 1:close].strip()
            return True, ""
        i = pos + 5
    return False, ""


def dialect_for(file_path: str) -> str:
    """"css", "scss", "sass" or "less", from a file name."""
    lowered = str(file_path).lower()
    if lowered.endswith(".scss"):
        return "scss"
    if lowered.endswith(".sass"):
        return "sass"
    if lowered.endswith(".less"):
        return "less"
    return "css"


@dataclass
class Declaration:
    property: str  # lowercased, except a custom property, which is case-sensitive
    value: str  # whitespace collapsed, `!important` removed
    important: bool
    line: int
    # "@apply fixed" when a Tailwind utility produced the declaration.
    origin: str = ""
    # The Tailwind variant chain the utility sits under, such as "dark" or "md:hover".
    condition: str = ""


@dataclass
class Node:
    # "rule", "at-rule", "definition" (@mixin, @function, LESS mixin), "detached"
    # (a LESS detached ruleset), "keyframe" (a selector inside @keyframes) or
    # "property-block" (SCSS nested properties, `font: { family: x; }`).
    kind: str
    prelude: str
    line: int
    end_line: int = 0
    # At-rule name without "@", a definition's name, or a property block's prefix.
    name: str = ""
    # Flattened selectors this block's declarations apply to. A rule has its
    # own; an at-rule nested inside a rule inherits the rule's.
    selectors: list[str] = field(default_factory=list)
    # Preludes of the enclosing at-rules, outermost first. Excludes the node's own.
    context: list[str] = field(default_factory=list)
    # False inside a definition, a detached ruleset or @keyframes, and for a rule
    # or block a browser drops: nothing there styles an element where it stands.
    applied: bool = True
    # The cascade layer, dotted for nested layers, or None when unlayered.
    layer: str | None = None
    declarations: list[Declaration] = field(default_factory=list)
    children: list["Node"] = field(default_factory=list)
    parameters: str = ""


@dataclass
class Sheet:
    nodes: list[Node] = field(default_factory=list)
    imports: list[ImportInfo] = field(default_factory=list)
    # Custom properties anywhere, and top-level Sass or LESS variables.
    constants: list[str] = field(default_factory=list)
    # Top-level Sass or LESS variables and detached rulesets: (name, start, end).
    variables: list[tuple[str, int, int]] = field(default_factory=list)
    comments: list[CommentToken] = field(default_factory=list)
    code_lines: set[int] = field(default_factory=set)
    # Cascade layer names in order of first appearance, from statements, blocks
    # and `@import ... layer()`. Declaring `a.b` declares `a` first, as the cascade does.
    layers: list[str] = field(default_factory=list)
    # "v4" when the sheet imports tailwindcss (which declares theme, base,
    # components, utilities before anything else), "v3" for @tailwind directives.
    tailwind: str | None = None
    # True when an unlayered @import or @use other than Tailwind precedes the
    # first layer: the imported sheet may declare layers, so their order is not known here.
    imports_before_layers: bool = False
    _constant_names: set[str] = field(default_factory=set, repr=False)
    _anonymous_layers: int = field(default=0, repr=False)


def split_top_level(text: str, separator: str = ",") -> list[str]:
    """Split on a separator outside parentheses, brackets, braces, strings and escapes."""
    parts: list[str] = []
    current: list[str] = []
    depth = 0
    quote = ""
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text):
            current.append(text[i:i + 2])
            i += 2
            continue
        if quote:
            current.append(ch)
            if ch == quote:
                quote = ""
        elif ch in "\"'":
            quote = ch
            current.append(ch)
        elif ch in "([{":
            depth += 1
            current.append(ch)
        elif ch in ")]}":
            depth = max(0, depth - 1)
            current.append(ch)
        elif ch == separator and depth == 0:
            parts.append("".join(current).strip())
            current = []
        else:
            current.append(ch)
        i += 1
    parts.append("".join(current).strip())
    return [part for part in parts if part]


def normalize_selector(selector: str) -> str:
    """Collapse whitespace and put exactly one space around each combinator."""
    text = " ".join(selector.split())
    out: list[str] = []
    depth = 0
    quote = ""
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text):
            out.append(text[i:i + 2])
            i += 2
            continue
        if quote:
            out.append(ch)
            if ch == quote:
                quote = ""
        elif ch in "\"'":
            quote = ch
            out.append(ch)
        elif ch in "([{":
            depth += 1
            out.append(ch)
        elif ch in ")]}":
            depth = max(0, depth - 1)
            out.append(ch)
        elif depth == 0 and ch in ">+~":
            while out and out[-1] == " ":
                out.pop()
            out.append(f" {ch} ")
            i += 1
            while i < len(text) and text[i] == " ":
                i += 1
            continue
        else:
            out.append(ch)
        i += 1
    return "".join(out).strip()


def _has_parent_reference(selector: str) -> bool:
    return "&" in blank_strings(selector)


def _nest(child: str, parent: str, prefix: bool = True) -> str:
    """
    A nested selector resolved against one parent. An `&` inside a string is
    text, and `#{&}` interpolates the parent's text. Without an `&` the parent
    becomes the child's ancestor, except under @at-root (`prefix=False`), which
    removes that implicit ancestor and still resolves `&`, as Sass documents.
    """
    child = child.replace("#{&}", parent)
    out: list[str] = []
    found = False
    quote = ""
    i = 0
    while i < len(child):
        ch = child[i]
        if ch == "\\" and i + 1 < len(child):
            out.append(child[i:i + 2])
            i += 2
            continue
        if quote:
            out.append(ch)
            if ch == quote:
                quote = ""
        elif ch in "\"'":
            quote = ch
            out.append(ch)
        elif ch == "&":
            out.append(parent)
            found = True
        else:
            out.append(ch)
        i += 1
    if found or not prefix:
        return "".join(out)
    return f"{parent} {child}"


def _flatten(prelude: str, parents: list[str] | None, dialect: str, prefix: bool = True) -> list[str]:
    children = [normalize_selector(child) for child in split_top_level(prelude)]
    if not parents:
        return children
    if dialect == "css" and len(parents) > 1:
        return [_nest(child, f":is({', '.join(parents)})", prefix) for child in children]
    return [_nest(child, parent, prefix) for parent in parents for child in children]


def _at_root_query(prelude: str):
    """(whether parent selectors survive, which enclosing at-rules survive) for an @at-root."""
    rest = prelude[len("@at-root"):].strip()
    if not (rest.startswith("(") and rest.endswith(")") and ")" not in rest[1:-1]):
        return False, lambda name: True
    mode, sep, rhs = rest[1:-1].partition(":")
    mode = mode.strip().lower()
    if not sep or mode not in ("with", "without"):
        return False, lambda name: True
    names = {name.lower() for name in rhs.split()}
    if mode == "without":
        if "all" in names:
            return False, lambda name: False
        return "rule" not in names, lambda name: name not in names
    if "all" in names:
        return True, lambda name: True
    return "rule" in names, lambda name: name in names


def _context(stack: list[Node]) -> list[str]:
    kept: list[Node] = []
    for node in stack:
        if node.kind != "at-rule":
            continue
        if node.name == "at-root":
            _, keeps = _at_root_query(node.prelude)
            kept = [at_rule for at_rule in kept if keeps(at_rule.name)]
        else:
            kept.append(node)
    return [node.prelude for node in kept]


def _layer_of(stack: list[Node]) -> str | None:
    """The layer a new node sits in: the innermost @layer, unless an @at-root query dropped it."""
    layer = None
    for node in stack:
        if node.kind != "at-rule":
            continue
        if node.name == "at-root":
            _, keeps = _at_root_query(node.prelude)
            if not keeps("layer"):
                layer = None
        elif node.name == "layer":
            layer = node.layer
    return layer


def _parent_selectors(stack: list[Node]) -> list[str] | None:
    for node in reversed(stack):
        if node.kind == "at-rule" and node.name == "at-root":
            keeps_rule, _ = _at_root_query(node.prelude)
            if not keeps_rule:
                return None
            continue
        if node.kind == "rule":
            return node.selectors
    return None


def _nearest_rule_selectors(stack: list[Node]) -> list[str] | None:
    """What `&` refers to: the nearest rule's selectors, whatever @at-root sits between."""
    for node in reversed(stack):
        if node.kind == "rule":
            return node.selectors
    return None


def _owner(stack: list[Node]) -> Node | None:
    """The block a nested property block's declarations belong to."""
    for node in reversed(stack):
        if node.kind == "property-block":
            continue
        return node if node.kind in ("rule", "at-rule") else None
    return None


def _without_strings_and_brackets(selector: str) -> str:
    text = blank_strings(selector)
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        if text[i] == "[" and (i == 0 or text[i - 1] != "\\"):
            j = i + 1
            while j < n:
                if text[j] == "\\" and j + 1 < n:
                    j += 2
                    continue
                if text[j] == "]":
                    j += 1
                    break
                j += 1
            if j <= n and text[j - 1] == "]":
                i = j
                continue
        out.append(text[i])
        i += 1
    return "".join(out)


def _less_mixin(prelude: str) -> tuple[str, str] | None:
    """(name, parameters) for a LESS mixin definition, reading to the parenthesis that balances."""
    head = _less_mixin_head(prelude)
    if head is None:
        return None
    name, open_after = head
    depth = 0
    quote = ""
    for index in range(open_after - 1, len(prelude)):
        ch = prelude[index]
        if quote:
            if ch == quote:
                quote = ""
        elif ch in "\"'":
            quote = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                rest = prelude[index + 1:].strip()
                if rest and not rest.startswith("when") and rest != "!important":
                    return None
                return name, prelude[open_after:index]
    return None


def _register_layer(sheet: Sheet, full: str) -> None:
    """Record a layer and, before it, every ancestor its dotted name declares."""
    parts = full.split(".")
    for end in range(1, len(parts) + 1):
        name = ".".join(parts[:end])
        if name not in sheet.layers:
            sheet.layers.append(name)


def _anonymous_layer(sheet: Sheet) -> str:
    # Every anonymous layer is a distinct layer.
    sheet._anonymous_layers += 1
    return f"(anonymous layer {sheet._anonymous_layers})"


def _make_node(prelude: str, line: int, stack: list[Node], dialect: str, sheet: Sheet) -> Node:
    parent = stack[-1] if stack else None
    applied = parent.applied if parent else True
    layer = _layer_of(stack)
    context = _context(stack)
    at = _at_name(prelude)
    if at is not None:
        name, at_end = at[0].lower(), at[1]
        if name in _DEFINITION_AT_RULES:
            defn = _definition_head(prelude)
            return Node(
                "definition", prelude, line,
                name=defn[0] if defn else name,
                parameters=defn[1] if defn else "",
                context=context, applied=False, layer=layer,
            )
        if dialect == "less":
            detached = _less_detached(prelude)
            if detached:
                if parent is None:
                    _add_constant(sheet, detached)
                return Node("detached", prelude, line, name=detached, context=context,
                            applied=False, layer=layer)
        if name == "at-root":
            rest = prelude[at_end:].strip()
            if rest and not rest.startswith("("):
                parents = _nearest_rule_selectors(stack) if _has_parent_reference(rest) else None
                return Node("rule", prelude, line, name=name,
                            selectors=_flatten(rest, parents, dialect, prefix=False),
                            context=context, applied=applied, layer=layer)
        if name == "layer":
            segment = prelude[at_end:].strip() or _anonymous_layer(sheet)
            layer = f"{layer}.{segment}" if layer else segment
            _register_layer(sheet, layer)
        if dialect == "css" and "//" in blank_strings(prelude):
            applied = False  # an invalid prelude: the browser drops the whole block
        return Node("at-rule", prelude, line, name=name, selectors=list(_parent_selectors(stack) or []),
                    context=context, applied=applied and not name.endswith("keyframes"), layer=layer)
    if any(node.kind == "at-rule" and node.name.endswith("keyframes") for node in stack):
        return Node("keyframe", prelude, line, context=context, applied=False, layer=layer)
    nested = _nested_property(prelude) if dialect == "scss" else None
    owner = _owner(stack)
    if prelude.endswith(":") or (nested and owner is not None):
        base = prelude[:-1].strip() if prelude.endswith(":") else nested[0]
        prefix = f"{parent.name}-{base}" if parent is not None and parent.kind == "property-block" else base
        value = "" if prelude.endswith(":") else nested[1].strip()
        if owner is not None and value:
            cleaned, important = strip_important(value)
            owner.declarations.append(Declaration(prefix.lower(), cleaned, important, line))
        return Node("property-block", prelude, line, name=prefix.lower(), context=context,
                    applied=False, layer=layer)
    less_mixin = _less_mixin(prelude)
    if less_mixin:
        return Node("definition", prelude, line, name=less_mixin[0], parameters=less_mixin[1],
                    context=context, applied=False, layer=layer)
    selector_text = _strip_less_guard(prelude) if dialect == "less" else prelude
    if dialect == "css" and "//" in _without_strings_and_brackets(selector_text):
        applied = False  # an invalid selector: the browser drops the whole rule
    parents = _parent_selectors(stack)
    prefix = True
    if parents is None and _has_parent_reference(selector_text):
        # Under @at-root, `&` still names the parent; only the implicit ancestor goes.
        parents = _nearest_rule_selectors(stack)
        prefix = False
    return Node("rule", selector_text, line, selectors=_flatten(selector_text, parents, dialect, prefix),
                context=context, applied=applied, layer=layer)


# ---------------------------------------------------------------------------
# Tailwind `@apply`: the layout utilities, expanded into what they inline.
# ---------------------------------------------------------------------------

_TW_POSITION = frozenset({"static", "fixed", "absolute", "relative", "sticky"})
_TW_DISPLAY = {
    "block": "block", "inline-block": "inline-block", "inline": "inline", "flex": "flex",
    "inline-flex": "inline-flex", "grid": "grid", "inline-grid": "inline-grid", "contents": "contents",
    "hidden": "none", "table": "table", "flow-root": "flow-root", "list-item": "list-item",
}
_TW_KEYWORDS = {
    "full": "100%", "screen": "100vh", "dvh": "100dvh", "svh": "100svh", "lvh": "100lvh",
    "auto": "auto", "px": "1px", "0": "0", "min": "min-content", "max": "max-content",
    "fit": "fit-content", "none": "none",
}
_TW_OVERFLOW = frozenset({"auto", "hidden", "clip", "visible", "scroll"})
_TW_OVERSCROLL = frozenset({"auto", "contain", "none"})
_TW_FILTER_NAMES = (
    "blur", "brightness", "contrast", "drop-shadow", "grayscale", "hue-rotate", "invert", "saturate", "sepia",
)
_TW_BACKDROP_NAMES = (
    "blur", "brightness", "contrast", "grayscale", "hue-rotate", "invert", "opacity", "saturate", "sepia",
)
# Utilities whose names begin like a layout utility's but set something else.
_TW_NOT_LAYOUT = ("perspective-origin-", "inset-shadow-", "inset-ring-")


def _matches_tw_prefix(bare: str, names: tuple[str, ...]) -> bool:
    return any(bare == name or (bare.startswith(name + "-") and len(bare) > len(name) + 1) for name in names)


def _is_tw_transform(bare: str) -> bool:
    for prefix in ("translate-", "rotate-", "scale-", "skew-"):
        if bare.startswith(prefix):
            rest = bare[len(prefix):]
            if rest.startswith(("x-", "y-", "z-")):
                return len(rest) > 2
            return bool(rest)
    return False


def _tw_value(suffix: str, negative: bool = False) -> str:
    if suffix.startswith("[") and suffix.endswith("]"):
        value = suffix[1:-1].replace("_", " ")
    elif suffix.startswith("(") and suffix.endswith(")"):
        value = f"var({suffix[1:-1]})"  # Tailwind v4 shorthand: `h-(--x)` is `height: var(--x)`
    else:
        value = _TW_KEYWORDS.get(suffix, suffix)
    return f"-{value}" if negative and value not in ("auto", "none", "0") else value


def _utility_declarations(utility: str) -> list[tuple[str, str]]:
    """The layout declarations a Tailwind utility inlines, or [] for any other utility."""
    negative = utility.startswith("-")
    bare = utility[1:] if negative else utility
    if bare.startswith(_TW_NOT_LAYOUT):
        return []
    if bare in _TW_POSITION:
        return [("position", bare)]
    if bare in _TW_DISPLAY:
        return [("display", _TW_DISPLAY[bare])]
    if bare.startswith(("inset-x-", "inset-y-")) and len(bare) > 8:
        sides = ("left", "right") if bare[6] == "x" else ("top", "bottom")
        return [(side, _tw_value(bare[8:], negative)) for side in sides]
    if bare.startswith("inset-") and len(bare) > 6:
        return [("inset", _tw_value(bare[6:], negative))]
    for side in ("top", "right", "bottom", "left"):
        if bare.startswith(side + "-") and len(bare) > len(side) + 1:
            return [(side, _tw_value(bare[len(side) + 1:], negative))]
    if bare.startswith(("overflow-x-", "overflow-y-")) and bare[11:] in _TW_OVERFLOW:
        return [(f"overflow-{bare[9]}", bare[11:])]
    if bare.startswith("overflow-") and bare[9:] in _TW_OVERFLOW:
        return [("overflow", bare[9:])]
    if bare.startswith(("overscroll-x-", "overscroll-y-")) and bare[13:] in _TW_OVERSCROLL:
        return [(f"overscroll-behavior-{bare[11]}", bare[13:])]
    if bare.startswith("overscroll-") and bare[11:] in _TW_OVERSCROLL:
        return [("overscroll-behavior", bare[11:])]
    if bare.startswith("touch-") and len(bare) > 6:
        return [("touch-action", _tw_value(bare[6:]))]
    for prefix, prop in (("min-h-", "min-height"), ("max-h-", "max-height"), ("h-", "height")):
        if bare.startswith(prefix) and len(bare) > len(prefix):
            return [(prop, _tw_value(bare[len(prefix):]))]
    if bare in ("translate-none", "rotate-none", "scale-none"):
        return [(bare[:-5], "none")]
    if bare in ("transform", "transform-gpu", "transform-cpu"):
        return [("transform", "var(--tw-transform)")]
    if bare == "transform-none":
        return [("transform", "none")]
    if _is_tw_transform(bare):
        return [("transform", utility)]
    if bare == "filter":
        return [("filter", "var(--tw-filter)")]
    if bare == "filter-none":
        return [("filter", "none")]
    if _matches_tw_prefix(bare, _TW_FILTER_NAMES):
        return [("filter", utility)]
    if bare == "backdrop-filter":
        return [("backdrop-filter", "var(--tw-backdrop-filter)")]
    if bare in ("backdrop-filter-none", "backdrop-none"):
        return [("backdrop-filter", "none")]
    if bare.startswith("backdrop-") and _matches_tw_prefix(bare[9:], _TW_BACKDROP_NAMES):
        return [("backdrop-filter", utility)]
    for prefix, prop in (("will-change-", "will-change"), ("contain-", "contain"), ("perspective-", "perspective")):
        if bare.startswith(prefix) and len(bare) > len(prefix):
            return [(prop, _tw_value(bare[len(prefix):]))]
    return []


def _split_variant(token: str) -> tuple[str, str]:
    depth = 0
    last = -1
    for index, ch in enumerate(token):
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth = max(0, depth - 1)
        elif ch == ":" and depth == 0:
            last = index
    return (token[:last], token[last + 1:]) if last >= 0 else ("", token)


def utility_declarations(token: str) -> list[tuple[str, str, bool, str]]:
    """
    The layout declarations one Tailwind class inlines, as (property, value,
    important, variant chain). `!` counts in either position, and every other
    utility yields nothing.
    """
    important = False
    if token.startswith("!"):
        token, important = token[1:], True
    condition, utility = _split_variant(token)
    if utility.startswith("!"):
        utility, important = utility[1:], True
    if utility.endswith("!"):
        utility, important = utility[:-1], True
    return [(prop, value, important, condition) for prop, value in _utility_declarations(utility)]


def _apply(target: Node, rest: str, line: int) -> None:
    rest, all_important = strip_important(rest.strip())
    for token in rest.split():
        for prop, value, important, condition in utility_declarations(token):
            target.declarations.append(Declaration(
                prop, value, important or all_important, line, origin=f"@apply {token}", condition=condition,
            ))


def _import_info(spec: str) -> ImportInfo:
    spec = spec.strip()
    if not spec or bool(urlsplit(spec).scheme) or spec.startswith(("//", "~", "@")):
        return ImportInfo(module=spec, is_internal=False)
    # A stylesheet import is a URL relative to the importing file, and a Sass
    # load resolves against the importing file first, so a bare "variables"
    # means "./variables". Written that way, snapshot.py resolves it relatively.
    if not spec.startswith((".", "/")):
        spec = "./" + spec
    return ImportInfo(module=spec, is_internal=True)


def _import_specs(rest: str, name: str) -> list[str]:
    cleaned = _strip_import_options(rest)  # LESS: @import (reference) "x";
    specs, _ = _scan_import_targets(cleaned)
    # @use and @forward load one module; only @import takes a list.
    return specs if name == "import" else specs[:1]


def _add_constant(sheet: Sheet, name: str) -> None:
    if name not in sheet._constant_names:
        sheet._constant_names.add(name)
        sheet.constants.append(name)


def _add_variable(sheet: Sheet, name: str, start: int, end: int) -> None:
    _add_constant(sheet, name)
    sheet.variables.append((name, start, end))


def _statement(sheet: Sheet, text: str, start: int, end: int, stack: list[Node], dialect: str) -> None:
    parent = stack[-1] if stack else None
    at = _at_name(text)
    if at is not None:
        variable = _less_variable(text)
        if variable:
            if parent is None:
                _add_variable(sheet, variable, start, end)
            return
        name, at_end = at[0].lower(), at[1]
        if name in ("import", "use", "forward"):
            rest = text[at_end:]
            has_layer, layer_name = import_layer(rest) if name == "import" else (False, "")
            for spec in _import_specs(rest, name):
                if spec == "tailwindcss" or spec.startswith("tailwindcss/"):
                    sheet.tailwind = "v4"
                    sheet.imports.append(ImportInfo(module=spec, is_internal=False))
                    continue
                if not has_layer and not sheet.layers:
                    sheet.imports_before_layers = True
                sheet.imports.append(_import_info(spec))
            if has_layer:
                _register_layer(sheet, layer_name or _anonymous_layer(sheet))
        elif name == "tailwind":
            sheet.tailwind = sheet.tailwind or "v3"
        elif name == "apply" and parent is not None:
            target = parent if parent.kind != "property-block" else (_owner(stack) or parent)
            _apply(target, text[at_end:], start)
        elif name == "layer":
            for segment in split_top_level(text[at_end:]):
                full = f"{parent.layer}.{segment}" if parent is not None and parent.layer else segment
                _register_layer(sheet, full)
        return
    variable = _scss_variable(text)
    if variable:
        if parent is None:
            _add_variable(sheet, variable, start, end)
        return
    if parent is None or ":" not in text:
        return
    prop, value = text.split(":", 1)
    prop = prop.strip()
    if not is_property_name(prop):
        return
    value = value.strip()
    if dialect == "css" and not prop.startswith("--") and "//" in blank_urls(blank_strings(value)):
        return  # an invalid value: the browser drops the declaration
    value, important = strip_important(value)
    if prop.startswith("--"):
        _add_constant(sheet, prop)
    else:
        prop = prop.lower()
    target = parent
    if parent.kind == "property-block":
        prop = f"{parent.name}-{prop}"
        target = _owner(stack) or parent
    target.declarations.append(Declaration(prop, value, important, start))


def _dispatch_statement(
    sheet: Sheet,
    text: str,
    start: int,
    end: int,
    stack: list[Node],
    dialect: str,
    on_statement: Callable[[str, int, int, Node | None], None] | None,
) -> None:
    if on_statement is not None:
        on_statement(text, start, end, stack[-1] if stack else None)
    _statement(sheet, text, start, end, stack, dialect)


def _balanced_end(content: str, start: int) -> int:
    """The index just after the brace block that opens at `start`; strings and comments hold no braces."""
    depth = 0
    quote = ""
    j = start
    n = len(content)
    while j < n:
        ch = content[j]
        if ch == "\\":
            j += 2
            continue
        if quote:
            if ch == quote:
                quote = ""
        elif ch in "\"'":
            quote = ch
        elif content.startswith("/*", j):
            stop = content.find("*/", j + 2)
            j = n if stop < 0 else stop + 2
            continue
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1
    return n


def _trailing_comment(line: str) -> int:
    """Where a `//` comment starts on a line of indented Sass, outside strings, `url(...)` and `#{...}`; -1 if none."""
    quote = ""
    depth = 0
    i = 0
    while i < len(line):
        ch = line[i]
        if ch == "\\":
            i += 2
            continue
        if quote:
            if ch == quote:
                quote = ""
        elif ch in "\"'":
            quote = ch
        elif line.startswith("#{", i):
            depth += 1
            i += 2
            continue
        elif ch == "}" and depth:
            depth -= 1
        elif not depth and line[i:i + 4].lower() == "url(":
            end = line.find(")", i)
            i = len(line) if end < 0 else end + 1
            continue
        elif not depth and line.startswith("//", i):
            return i
        i += 1
    return -1


def _bracket_balance(code: str) -> int:
    """Open parentheses and brackets minus closed ones, outside strings."""
    cleaned = blank_strings(code)
    return cleaned.count("(") + cleaned.count("[") - cleaned.count(")") - cleaned.count("]")


def _indented_to_scss(content: str) -> str:
    """
    Indented Sass as SCSS, line for line: a line followed by deeper lines opens
    a block (`{` at its end), any other statement ends with `;`, and a block
    closes (`}`) at the end of its last line of code. `=name` is `@mixin name`
    and `+name` is `@include name`. A statement continues over the next lines
    while it ends with a comma or leaves a parenthesis open. A `//` comment runs
    over the deeper lines below it, and so does a `/*` comment left open.

    Kept because `tree-sitter-language-pack 1.13.5` ships `scss` but no indented
    `sass` grammar.
    """
    lines = content.split("\n")
    code = list(lines)
    tail = [""] * len(lines)
    suffix = [""] * len(lines)

    def indent(text: str) -> int:
        return len(text) - len(text.lstrip(" \t"))

    def is_comment(text: str) -> bool:
        return text.lstrip().startswith(("//", "/*"))

    for index, text in enumerate(lines):
        at = _trailing_comment(text) if not is_comment(text) else -1
        if at >= 0:
            code[index], tail[index] = text[:at].rstrip(), text[at:]
    blocks: list[int] = []
    last_code = -1
    comment: tuple[str, int, int] | None = None  # (kind, indent, its last line)
    i = 0
    while i < len(lines):
        text = lines[i]
        if not text.strip():
            i += 1
            continue
        level = indent(text)
        if comment is not None:
            if level > comment[1]:
                if comment[0] == "//":
                    code[i] = text[:level] + "//" + text[level:]
                comment = (comment[0], comment[1], i)
                i += 1
                continue
            if comment[0] == "/*":
                suffix[comment[2]] += " */"
            comment = None
        while blocks and blocks[-1] >= level:
            blocks.pop()
            suffix[last_code] += " }"
        stripped = text.strip()
        if stripped.startswith("//"):
            comment = ("//", level, i)
            i += 1
            continue
        if stripped.startswith("/*"):
            comment = ("/*", level, i) if "*/" not in stripped else None
            i += 1
            continue
        head = code[i][level:]
        if len(head) > 1 and head[0] == "=" and (head[1].isalpha() or head[1] in "_-"):
            code[i] = code[i][:level] + "@mixin " + head[1:]
        elif len(head) > 1 and head[0] == "+" and (head[1].isalpha() or head[1] in "_-"):
            code[i] = code[i][:level] + "@include " + head[1:]
        end = i
        balance = _bracket_balance(code[i])
        while end + 1 < len(lines) and (balance > 0 or code[end].rstrip().endswith(",")):
            end += 1
            balance += _bracket_balance(code[end])
        following = end + 1
        while following < len(lines) and (not lines[following].strip() or is_comment(lines[following])):
            following += 1
        if following < len(lines) and indent(lines[following]) > level:
            suffix[end] += " {"
            blocks.append(level)
        else:
            suffix[end] += ";"
        last_code = end
        i = end + 1
    if comment is not None and comment[0] == "/*":
        suffix[comment[2]] += " */"
    if last_code >= 0:
        suffix[last_code] += " }" * len(blocks)
    return "\n".join(f"{c}{s} {t}" if t else f"{c}{s}" for c, s, t in zip(code, suffix, tail))


def _record_ts_comment(node, raw: bytes, sheet: Sheet) -> None:
    line = node.start_point[0] + 1
    col = node.start_point[1]
    text_raw = raw[node.start_byte:node.end_byte].decode("utf-8", errors="replace")
    is_block = text_raw.startswith("/*")
    sheet.comments.append(_comment(text_raw, line, col, line in sheet.code_lines, block=is_block))


def _extract_ts_span(
    nodes: list,
    span_start: int,
    span_end: int,
    raw: bytes,
    sheet: Sheet,
    dialect: str,
) -> tuple[str, int, int] | None:
    """Extract normalized text, `(start_line, end_line)` from `nodes` while recording code lines and comments."""
    if not nodes or span_end <= span_start:
        return "", 0, 0
    slice_bytes = raw[span_start:span_end]
    first_row = nodes[0].start_point[0]
    last_row = nodes[-1].end_point[0]
    if first_row == last_row and b"/*" not in slice_bytes and b"//" not in slice_bytes:
        text = " ".join(slice_bytes.decode("utf-8", errors="replace").split())
        if text:
            line = first_row + 1
            sheet.code_lines.add(line)
            return text, line, line
        return "", 0, 0

    comments: list = []
    start_line = 0
    end_line = 0
    for node in nodes:
        for cur in _treesitter.descendants(node, descend=lambda item: not _is_comment_node(item.type)):
            if _is_comment_node(cur.type):
                if dialect == "css" and raw.startswith(b"//", cur.start_byte):
                    return None
                _record_ts_comment(cur, raw, sheet)
                comments.append(cur)
                continue
            if cur.children:
                continue
            seg = raw[cur.start_byte:cur.end_byte]
            if seg.strip():
                r0 = cur.start_point[0] + 1
                r1 = cur.end_point[0] + 1
                if not start_line:
                    start_line = r0
                end_line = r1
                sheet.code_lines.update(range(r0, r1 + 1))

    if not comments:
        text = " ".join(slice_bytes.decode("utf-8", errors="replace").split())
        return text, start_line, end_line
    parts: list[bytes] = []
    cursor = span_start
    for comment_node in comments:
        if comment_node.start_byte > cursor:
            parts.append(raw[cursor:comment_node.start_byte])
        parts.append(b" ")
        cursor = max(cursor, comment_node.end_byte)
    if cursor < span_end:
        parts.append(raw[cursor:span_end])
    text = " ".join(b"".join(parts).decode("utf-8", errors="replace").split())
    return text, start_line, end_line


def _parse_with_tree_sitter(
    content: str,
    dialect: str,
    on_statement: Callable[[str, int, int, Node | None], None] | None,
) -> Sheet | None:
    """Parse error-free CSS/SCSS/LESS via tree-sitter iteratively; None on grammar absence or error."""
    pair = _treesitter.get_parser(dialect)
    if pair is None:
        return None
    raw = content.encode("utf-8")
    tree = pair[0].parse(raw)
    root = tree.root_node
    if root.has_error:
        return None

    sheet = Sheet()
    node_stack: list[Node] = []

    def close(node: Node, end: int) -> None:
        node.end_line = end
        if node.kind == "detached" and not node_stack:
            sheet.variables.append((node.name, node.line, end))

    work: list[tuple] = [("visit", child) for child in reversed(root.children)]
    while work:
        tag = work.pop()
        if tag[0] == "close":
            _, css_node, end_line = tag
            sheet.code_lines.add(end_line)
            if node_stack and node_stack[-1] is css_node:
                node_stack.pop()
            close(css_node, end_line)
            continue

        ts_node = tag[1]
        ntype = ts_node.type
        if _is_comment_node(ntype):
            if dialect == "css" and raw.startswith(b"//", ts_node.start_byte):
                return None
            _record_ts_comment(ts_node, raw, sheet)
            continue
        if ntype in (";", "{", "}"):
            sheet.code_lines.add(ts_node.start_point[0] + 1)
            continue

        kids = ts_node.children
        blk_idx = -1
        for idx, child in enumerate(kids):
            if child.type in _BLOCK_NODE_TYPES:
                blk_idx = idx
                break

        if blk_idx >= 0:
            blk = kids[blk_idx]
            before = kids[:blk_idx]
            after = kids[blk_idx + 1:]
            extracted = _extract_ts_span(before, ts_node.start_byte, blk.start_byte, raw, sheet, dialect)
            if extracted is None:
                return None
            prelude, start_line, _ = extracted
            open_line = blk.start_point[0] + 1
            sheet.code_lines.add(open_line)
            css_node = _make_node(prelude, start_line or open_line, node_stack, dialect, sheet)
            (node_stack[-1].children if node_stack else sheet.nodes).append(css_node)
            node_stack.append(css_node)
            for child in reversed(after):
                work.append(("visit", child))
            work.append(("close", css_node, blk.end_point[0] + 1))
            blk_kids = blk.children
            for child in reversed(blk_kids):
                if child.type in ("{", "}"):
                    continue
                work.append(("visit", child))
            continue

        if ntype in _WRAPPER_CLAUSE_TYPES and kids:
            for child in reversed(kids):
                work.append(("visit", child))
            continue

        stmt_nodes = kids if kids else [ts_node]
        end_byte = ts_node.end_byte
        stmt_end_line = ts_node.end_point[0] + 1
        if kids and kids[-1].type == ";":
            semi = kids[-1]
            sheet.code_lines.add(semi.start_point[0] + 1)
            stmt_nodes = kids[:-1]
            end_byte = semi.start_byte
            stmt_end_line = semi.start_point[0] + 1
        extracted = _extract_ts_span(stmt_nodes, ts_node.start_byte, end_byte, raw, sheet, dialect)
        if extracted is None:
            return None
        text, start_line, inner_end = extracted
        if text:
            _dispatch_statement(
                sheet,
                text,
                start_line or (ts_node.start_point[0] + 1),
                max(inner_end, stmt_end_line),
                node_stack,
                dialect,
                on_statement,
            )

    return sheet


def _parse_sheet_recovery(
    content: str,
    dialect: str,
    on_statement: Callable[[str, int, int, Node | None], None] | None,
) -> Sheet:
    """Structural recovery tokenizer for stylesheets with dialect edge cases (`has_error`) or no grammar."""
    sheet = Sheet()
    stack: list[Node] = []
    buf: list[str] = []
    buf_line = 0
    # Open parentheses and brackets, innermost last: "url", "paren" or "bracket".
    frames: list[str] = []
    line = 1
    line_start = 0
    line_has_code = False
    line_comments = dialect != "css"
    i = 0
    n = len(content)

    def take(segment: str, index: int) -> None:
        nonlocal buf_line, line, line_start, line_has_code
        if segment.strip():
            if not buf_line:
                buf_line = line
            newlines = segment.count("\n")
            sheet.code_lines.update(range(line, line + newlines + 1))
            if newlines:
                line += newlines
                line_start = index + segment.rfind("\n") + 1
            line_has_code = True
        buf.append(segment)

    def pending() -> tuple[str, int]:
        nonlocal buf_line
        text = " ".join("".join(buf).split())
        start = buf_line or line
        buf.clear()
        buf_line = 0
        return text, start

    def end_statement() -> None:
        text, start = pending()
        if text:
            _dispatch_statement(sheet, text, start, line, stack, dialect, on_statement)

    def close(node: Node, end: int) -> None:
        node.end_line = end
        if node.kind == "detached" and not stack:
            sheet.variables.append((node.name, node.line, end))

    def close_frame(kinds: tuple[str, ...]) -> None:
        # Pop through to the nearest frame of a matching kind; a stray closer
        # with no such frame open changes nothing.
        for depth in range(len(frames) - 1, -1, -1):
            if frames[depth] in kinds:
                del frames[depth:]
                return

    while i < n:
        ch = content[i]
        if ch == "\n":
            line += 1
            i += 1
            line_start = i
            line_has_code = False
            if buf:
                buf.append(" ")
            continue
        if ch == "\\" and i + 1 < n:
            take(content[i:i + 2], i)
            i += 2
            continue
        in_url = bool(frames) and frames[-1] == "url"
        if not in_url and content.startswith("/*", i):
            stop = content.find("*/", i + 2)
            stop = n if stop < 0 else stop + 2
            raw = content[i:stop]
            sheet.comments.append(_comment(raw, line, i - line_start, line_has_code, block=True))
            if "\n" in raw:
                line += raw.count("\n")
                line_start = i + raw.rfind("\n") + 1
                line_has_code = False
            i = stop
            if buf:
                buf.append(" ")
            continue
        if (line_comments and not in_url and content.startswith("//", i)
                and not _is_custom_property_head("".join(buf))):
            stop = content.find("\n", i)
            stop = n if stop < 0 else stop
            sheet.comments.append(_comment(content[i:stop], line, i - line_start, line_has_code, block=False))
            i = stop
            continue
        if (content.startswith(("<!--", "-->"), i) and not stack and not frames
                and not "".join(buf).strip()):
            i += 4 if content.startswith("<!--", i) else 3
            continue
        if ch in "\"'":
            j = i + 1
            while j < n and content[j] != ch and content[j] != "\n":
                j += 2 if content[j] == "\\" else 1
            if j < n and content[j] == ch:
                j += 1
            j = min(j, n)
            take(content[i:j], i)
            i = j
            continue
        if ch in "#@" and content.startswith("{", i + 1):
            j = i + 2
            level = 1
            while j < n and level:
                if content[j] == "{":
                    level += 1
                elif content[j] == "}":
                    level -= 1
                j += 1
            take(content[i:j], i)
            i = j
            continue
        if ch == "(":
            frames.append("url" if content[max(0, i - 3):i].lower() == "url" else "paren")
        elif ch == "[":
            frames.append("bracket")
        elif ch == ")":
            close_frame(("paren", "url"))
        elif ch == "]":
            close_frame(("bracket",))
        elif not frames and ch == "{":
            if _is_custom_property_head("".join(buf)):
                j = _balanced_end(content, i)
                take(content[i:j], i)
                i = j
                continue
            sheet.code_lines.add(line)
            line_has_code = True
            prelude, start = pending()
            node = _make_node(prelude, start, stack, dialect, sheet)
            (stack[-1].children if stack else sheet.nodes).append(node)
            stack.append(node)
            i += 1
            continue
        elif not frames and ch == ";":
            sheet.code_lines.add(line)
            line_has_code = True
            end_statement()
            i += 1
            continue
        elif not frames and ch == "}":
            sheet.code_lines.add(line)
            line_has_code = True
            end_statement()
            if stack:
                close(stack.pop(), line)
            i += 1
            continue
        take(ch, i)
        i += 1

    end_statement()
    last = max(sheet.code_lines) if sheet.code_lines else line
    while stack:
        node = stack.pop()
        close(node, max(node.line, last))
    return sheet


def parse_sheet(
    content: str,
    dialect: str = "scss",
    *,
    on_statement: Callable[[str, int, int, Node | None], None] | None = None,
) -> Sheet:
    """Parse a stylesheet into its block tree, imports, constants, layers and comments."""
    if content.startswith("\ufeff"):
        content = content[1:]
    if dialect == "sass":
        content, dialect = _indented_to_scss(content), "scss"
    parsed = _parse_with_tree_sitter(content, dialect, on_statement)
    if parsed is not None:
        return parsed
    return _parse_sheet_recovery(content, dialect, on_statement)


def _comment(raw: str, line: int, column: int, inline: bool, block: bool) -> CommentToken:
    if not block:
        return CommentToken(line_number=line, column=column, text=raw[2:].strip(), raw_text=raw,
                            is_inline=inline, is_block=False)
    doc = raw.startswith("/**") and not raw.startswith("/**/")
    body = raw[3 if doc else 2:]
    if body.endswith("*/"):
        body = body[:-2]
    return CommentToken(line_number=line, column=column, text=body.strip(), raw_text=raw,
                        is_inline=inline, is_block=True, is_doc_block=doc)


def iter_styled_blocks(sheet: Sheet) -> Iterator[Node]:
    """Every block whose declarations style elements, in document order."""
    pending_nodes = list(reversed(sheet.nodes))
    while pending_nodes:
        node = pending_nodes.pop()
        if node.applied and node.selectors and node.kind in ("rule", "at-rule"):
            yield node
        pending_nodes.extend(reversed(node.children))


def _parameters(raw: str) -> list[ParameterInfo]:
    params = []
    for part in split_top_level(raw.replace(";", ",")):
        name, _, default = part.partition(":")
        if name.strip():
            params.append(ParameterInfo(name=name.strip(), default=default.strip() or None))
    return params


def _decode_escapes(name: str) -> str:
    out: list[str] = []
    i = 0
    n = len(name)
    while i < n:
        if name[i] == "\\" and i + 1 < n:
            j = i + 1
            hex_end = j
            while hex_end < n and hex_end - j < 6 and name[hex_end] in _HEX_DIGITS:
                hex_end += 1
            if hex_end > j:
                code = int(name[j:hex_end], 16)
                # CSS Syntax: zero, a surrogate or a value past the last code point is U+FFFD.
                out.append(chr(code) if 0 < code <= 0x10FFFF and not 0xD800 <= code <= 0xDFFF else "\ufffd")
                i = hex_end + 1 if hex_end < n and name[hex_end].isspace() else hex_end
                continue
            out.append(name[i + 1])
            i += 2
            continue
        out.append(name[i])
        i += 1
    return "".join(out)


class _StylesheetAdapter(LanguageAdapter):
    language = _LANGUAGE_NAME

    def file_level_reason(self, lines: list[str]) -> str | None:
        # In a minified sheet every rule would hash the whole line and change on every edit.
        if any(len(line) > MAX_SYMBOL_LINE for line in lines):
            return "minified stylesheet; precise rule selection disabled"
        return None

    def parse_source(self, content: str, file_path: str) -> ParseResult:
        dialect = dialect_for(file_path)
        sheet = parse_sheet(content, dialect)
        result = ParseResult(
            file_path=file_path,
            language=self.language,
            notes=[f"parser=stylesheet ({dialect})"],
        )
        entries: list[tuple[int, int, ClassInfo]] = []
        exported: dict[str, None] = {}

        def add(info: ClassInfo) -> None:
            entries.append((info.line_number, len(entries), info))

        for name, start, end in sorted(sheet.variables, key=lambda item: item[1]):
            add(ClassInfo(name=name, kind="variable", line_number=start, end_line=end))

        # Iterative, so a generated stylesheet nested a thousand levels deep does
        # not exhaust the interpreter's recursion limit.
        pending_nodes = [(node, True) for node in reversed(sheet.nodes)]
        while pending_nodes:
            node, top = pending_nodes.pop()
            if node.kind == "definition":
                result.functions.append(FunctionInfo(
                    name=node.name,
                    parameters=_parameters(node.parameters),
                    line_number=node.line,
                    end_line=node.end_line,
                ))
                continue
            if node.kind in ("keyframe", "property-block", "detached"):
                continue
            if node.kind == "at-rule" and top:
                add(ClassInfo(name=node.prelude, kind="at-rule", line_number=node.line, end_line=node.end_line))
            if node.kind == "rule" and node.applied:
                name = ", ".join(node.selectors)
                for prelude in reversed(node.context):
                    name = f"{prelude} {{ {name} }}"
                add(ClassInfo(name=name, kind="rule", line_number=node.line, end_line=node.end_line))
                for selector in node.selectors:
                    text = _without_strings_and_brackets(selector)
                    for _, end, _, ident in iter_class_or_id(text):
                        if text.startswith(("#{", "@{"), end):
                            continue  # an interpolated name: the prefix alone names nothing
                        exported.setdefault(_decode_escapes(ident))
            pending_nodes.extend((child, False) for child in reversed(node.children))

        ordered = [info for _, _, info in sorted(entries, key=lambda entry: entry[:2])]
        # A repeated name keeps its own span: snapshot.symbol_spans widens a
        # repeated name over everything between its occurrences. The suffix skips
        # any number whose name the file already uses, `@include columns (2)` included.
        raw_names = {info.name for info in ordered}
        seen: Counter[str] = Counter()
        assigned: set[str] = set()
        for info in ordered:
            raw = info.name
            seen[raw] += 1
            if seen[raw] > 1:
                number = seen[raw]
                while f"{raw} ({number})" in raw_names or f"{raw} ({number})" in assigned:
                    number += 1
                info.name = f"{raw} ({number})"
            assigned.add(info.name)
        result.classes = ordered
        result.imports = sheet.imports
        result.constants = sheet.constants
        result.exported_symbols = list(exported)
        return result

    # The two methods below serve callers that count lines and comments. With
    # no path they read plain CSS, where `//` is never a comment; a caller that
    # knows the file passes it, so SCSS and LESS comments are read as comments.

    def strip_comments_and_blanks(self, content: str, file_path: str | None = None) -> int:
        return len(parse_sheet(content, dialect_for(file_path) if file_path else "css").code_lines)

    def extract_comments(self, content: str, file_path: str | None = None) -> list[CommentToken]:
        return parse_sheet(content, dialect_for(file_path) if file_path else "css").comments


adapter = _StylesheetAdapter()
