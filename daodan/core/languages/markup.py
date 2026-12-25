"""
Style blocks of markup: the rules of every `<style>` element in HTML, template
languages, Astro, Vue and Svelte files.

A rule written in a page's `<style>` styles the screen as one in a `.css` file
does, so it is a symbol with its exact span. Each block is read by the
stylesheet adapter in its own dialect (`lang="scss"`, `"sass"`, `"less"`,
`"postcss"`; plain CSS otherwise), with everything outside it blanked so lines
stay those of the file. A block in a dialect the product has no reader for
(Stylus) is named in the notes, never skipped silently. Nothing else of the
markup is read here: class attributes are usages, not symbols.
"""

from __future__ import annotations

from collections import Counter

from . import _treesitter
from .base import LanguageAdapter, ParseResult
from .comments import CommentToken

__all__ = ["adapter", "form_submissions", "style_blocks", "style_symbols"]

_LANGUAGE_NAME = "markup"
_DIALECTS = {"css": "css", "postcss": "css", "pcss": "css", "scss": "scss", "sass": "sass", "less": "less"}
_UNREAD = {"stylus": "no Stylus reader in the product", "styl": "no Stylus reader in the product"}


def _tag_attrs(start_tag, raw: bytes) -> dict[str, str]:
    """Read HTML/SFC `start_tag` attributes from the tree-sitter AST into lowercase keys."""
    attrs: dict[str, str] = {}
    if start_tag is None:
        return attrs
    for child in start_tag.children:
        if child.type != "attribute":
            continue
        name_node = next((c for c in child.children if c.type == "attribute_name"), None)
        if name_node is None:
            continue
        key = raw[name_node.start_byte:name_node.end_byte].decode("utf-8", errors="replace").strip().lower()
        val_node = next(
            (c for c in child.children if c.type in ("quoted_attribute_value", "attribute_value")),
            None,
        )
        if val_node is None:
            attrs[key] = ""
        else:
            inner = next((c for c in val_node.children if c.type == "attribute_value"), val_node)
            val = raw[inner.start_byte:inner.end_byte].decode("utf-8", errors="replace").strip()
            if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
                val = val[1:-1]
            attrs[key] = val
    return attrs


def _iter_elements(root, element_type: str):
    """Yield every node of `element_type` in document order without recursion depth limits."""
    for node in _treesitter.descendants(root, descend=lambda node: node.type != element_type):
        if node.type == element_type:
            yield node


def _markup_parser(language: str | None = None):
    candidates = (language, "html") if language and language != "html" else ("html",)
    for name in candidates:
        pair = _treesitter.get_parser(name)
        if pair is not None:
            return pair[0]
    return None


def _tag_name(tag_node, raw: bytes) -> str:
    name_node = next((child for child in tag_node.children if child.type == "tag_name"), None)
    if name_node is None:
        return ""
    return raw[name_node.start_byte:name_node.end_byte].decode("utf-8", errors="replace").strip().lower()


def form_submissions(content: str, language: str | None = None) -> list[tuple[int, str, str]]:
    """Return `(line, action, method)` for WHATWG HTML5 `<form action>` and submit `<button|input formaction>` tags."""
    parser = _markup_parser(language)
    if parser is None:
        return []
    raw = content.encode("utf-8")
    tree = parser.parse(raw)
    found: list[tuple[int, str, str]] = []
    # Explicit stack `(node, enclosing_form_method)` avoids Python recursion limits on deeply nested HTML.
    stack: list[tuple[object, str]] = [(tree.root_node, "get")]
    while stack:
        node, form_method = stack.pop()
        next_method = form_method
        if node.type == "element":
            open_tag = next((child for child in node.children if child.type in ("start_tag", "self_closing_tag")), None)
            if open_tag is not None:
                tag = _tag_name(open_tag, raw)
                attrs = _tag_attrs(open_tag, raw)
                line = open_tag.start_point[0] + 1
                if tag == "form":
                    next_method = (attrs.get("method") or "get").strip()
                    if "action" in attrs and attrs["action"].strip():
                        found.append((line, attrs["action"].strip(), next_method))
                elif tag == "button" and "formaction" in attrs and attrs["formaction"].strip():
                    btn_type = (attrs.get("type") or "submit").strip().lower()
                    if btn_type == "submit":
                        method = (attrs.get("formmethod") or form_method or "get").strip()
                        found.append((line, attrs["formaction"].strip(), method))
                elif tag == "input" and "formaction" in attrs and attrs["formaction"].strip():
                    inp_type = (attrs.get("type") or "text").strip().lower()
                    if inp_type in ("submit", "image"):
                        method = (attrs.get("formmethod") or form_method or "get").strip()
                        found.append((line, attrs["formaction"].strip(), method))
        elif node.type == "self_closing_tag":
            tag = _tag_name(node, raw)
            attrs = _tag_attrs(node, raw)
            line = node.start_point[0] + 1
            if tag == "input" and "formaction" in attrs and attrs["formaction"].strip():
                inp_type = (attrs.get("type") or "text").strip().lower()
                if inp_type in ("submit", "image"):
                    method = (attrs.get("formmethod") or form_method or "get").strip()
                    found.append((line, attrs["formaction"].strip(), method))
        children = getattr(node, "children", ())
        for child in reversed(children):
            if child.type not in ("style_element", "script_element"):
                stack.append((child, next_method))
    return found


def style_blocks(content: str, language: str | None = None,
                 *, tree=None, raw: bytes | None = None) -> list[tuple[str | None, int, str, str]]:
    """(dialect or None, first line, the file blanked outside the block, lang) for every `<style>` element."""
    if raw is None:
        raw = content.encode("utf-8")
    if tree is None:
        parser = _markup_parser(language)
        if parser is None:
            return []
        tree = parser.parse(raw)
    blocks = []
    for element in _iter_elements(tree.root_node, "style_element"):
        start_tag = next((c for c in element.children if c.type == "start_tag"), None)
        attrs = _tag_attrs(start_tag, raw)
        raw_lang = (attrs.get("lang") or attrs.get("type") or "").split(";", 1)[0].strip().lower()
        if raw_lang.startswith("text/"):
            raw_lang = raw_lang[5:]
        name = raw_lang or "css"
        body = next((c for c in element.children if c.type == "raw_text"), None)
        if body is None:
            masked = ""
        else:
            prefix = bytes(b if b in (0x0A, 0x0D) else 0x20 for b in raw[:body.start_byte])
            masked = (prefix + raw[body.start_byte:body.end_byte]).decode("utf-8", errors="replace")
        blocks.append((_DIALECTS.get(name, "css" if name not in _UNREAD else None),
                       raw.count(b"\n", 0, element.start_byte) + 1, masked, name))
    return blocks


def style_symbols(content: str, result: ParseResult, language: str | None = None,
                  *, tree=None, raw: bytes | None = None) -> None:
    """Add the rules, variables and mixins of the file's style blocks to a parse result, with their notes."""
    from .stylesheet import adapter as sheets

    dialects = []
    for dialect, line, masked, name in style_blocks(content, language=language, tree=tree, raw=raw):
        if dialect is None:
            result.notes.append(f"style block at line {line} not read: {_UNREAD[name]}")
            continue
        block = sheets.parse(masked, f"style.{dialect}")
        result.classes.extend(block.classes)
        result.functions.extend(block.functions)
        result.constants.extend(name for name in block.constants if name not in result.constants)
        result.exported_symbols.extend(name for name in block.exported_symbols if name not in result.exported_symbols)
        if dialect not in dialects:
            dialects.append(dialect)
    if dialects:
        result.notes.append(f"style blocks: stylesheet ({', '.join(dialects)})")
    # A rule repeated across blocks keeps one symbol per occurrence, as in one sheet.
    seen: Counter[str] = Counter()
    names = {info.name for info in result.classes}
    for info in sorted(result.classes, key=lambda item: item.line_number):
        raw = info.name
        seen[raw] += 1
        if seen[raw] > 1:
            number = seen[raw]
            while f"{raw} ({number})" in names:
                number += 1
            info.name = f"{raw} ({number})"
            names.add(info.name)


class _MarkupAdapter(LanguageAdapter):
    language = _LANGUAGE_NAME

    def parse_source(self, content: str, file_path: str) -> ParseResult:
        result = ParseResult(file_path=file_path, language=self.language, notes=["parser=markup (style blocks)"])
        style_symbols(content, result)
        return result

    def strip_comments_and_blanks(self, content: str, file_path: str | None = None) -> None:
        """Unknown: the product reads the style blocks and no tree of the whole file (no HTML grammar is wired)."""
        return None

    def extract_comments(self, content: str, file_path: str | None = None) -> list[CommentToken]:
        from .stylesheet import adapter as sheets

        found: list[CommentToken] = []
        for dialect, _, masked, _ in style_blocks(content):
            if dialect is not None:
                found += sheets.extract_comments(masked, f"style.{dialect}")
        return found


adapter = _MarkupAdapter()
