"""
Rust adapter, read from the Tree-sitter tree; a file whose grammar does not load is reported unread.

Covers: top-level `fn` declarations, `struct`/`enum`/`trait`/`impl`/`mod`/
`union`/`type` items, `use` declarations (with crate/super/self -> internal
heuristic), common external API calls (std::fs, tokio::*, reqwest, sqlx,
diesel, etc.), constants/statics, and async/unsafe complexity markers.

Methods defined inside `impl Foo {}` blocks are attached as
`ClassInfo.methods` on a synthetic `ClassInfo(name="Foo", kind="impl")`.
For trait impls (`impl TraitName for Foo {}`) the synthetic name is
`"TraitName for Foo"`.

Comment doc-block detection (`///`, `//!`, `/*!`) is handled by
`languages.comments.extract_rust_comments` -- not by this adapter.
"""

from __future__ import annotations

from pathlib import Path
import threading
from typing import Any

from daodan.core import graph_algorithms
from ._treesitter import (
    CallNames,
    check_syntax_errors,
    extract_ast_calls,
    get_parser,
    node_text,
    query_captures,
    scan_ast_external_calls,
)
from .base import (
    LanguageAdapter,
    ClassInfo,
    FunctionInfo,
    ImportInfo,
    ParameterInfo,
    ParseResult,
)
from .comments import CommentToken, extract_rust_comments, extract_tree_comments
from .reading import code_lines, unread
from .semantic import rust_attributes, rust_bindings, rust_command, rust_path, rust_semantics, rust_uses

__all__ = ["adapter"]

_LANGUAGE_NAME = "rust"


def _tauri_bridge(root, src: bytes, semantic, file_path: str) -> dict | None:
    """Read command attributes and the literal Rust paths fed to Tauri's invoke handler."""
    if b"command" not in src and b"generate_handler" not in src:
        return None

    def text(node):
        return node_text(node, src) if node is not None else ""

    def attributes(item):
        for head, attr in rust_attributes(item, text):
            yield head, attr.child_by_field_name("arguments")

    def gate(item):
        # Attributes belong to the next item in the Rust grammar, including outer modules.
        while item is not None:
            for head, args in attributes(item):
                if head == "test":
                    return "test"
                if head == "cfg" and args:
                    tokens = [n for n in args.named_children if not n.is_extra]
                    if len(tokens) == 1 and text(tokens[0]) == "test":
                        return "test"
                    if len(tokens) == 2 and text(tokens[0]) == "not" and [
                            text(n) for n in tokens[1].named_children if not n.is_extra] == ["test"]:
                        continue
                if (head == "cfg" or (head == "cfg_attr" and args
                        and any(text(n) in ("test", "cfg", "cfg_attr") for n in args.named_children[1:]))):
                    return "conditional"
            item = item.parent
        return None

    scopes = {}

    def bindings(scope):
        # A Rust use belongs to the whole block. A conditional or conflicting binding
        # prevents proving a target through a binding of the same name further out.
        if scope not in scopes:
            names = {}
            for item in scope.named_children:
                if item.type == "use_declaration":
                    condition = gate(item)
                    if condition == "test":
                        continue
                    for local, full, _, _ in rust_bindings(item, text):
                        if local and local != "_":
                            names[local] = None if condition or local in names else full
                elif item.type in ("struct_item", "enum_item", "type_item", "macro_definition", "mod_item",
                                   "function_item"):
                    condition = gate(item)
                    if condition == "test":
                        continue
                    name = text(item.child_by_field_name("name"))
                    local = scope == root and name not in names and not condition
                    names[name] = f"self::{name}" if local and item.type == "mod_item" else name if local else None
            scopes[scope] = names
        return scopes[scope]

    def resolve(path, at):
        """Expand the first segment in its lexical scope, including a renamed import."""
        if path.startswith("::"):
            return path[2:]
        first, sep, rest = path.partition("::")
        while at is not None:
            if at.type in ("block", "source_file"):
                names = bindings(at)
                if first in names:
                    base = names[first]
                    return base.lstrip(":") + sep + rest if base else None
                if "*" in names and first not in ("crate", "self", "super"):
                    return None
            at = at.parent
        return path

    def mobile_entry(item):
        for head, args in attributes(item):
            if resolve(head, item) == "tauri::mobile_entry_point":
                return True
            if head == "cfg_attr" and args is not None:
                tokens = [text(n) for n in args.children[1:-1] if not n.is_extra]
                if tokens == ["mobile", ",", "tauri", "::", "mobile_entry_point"]:
                    return True
        return False

    def startup_functions():
        # Use the language pass's existing declarations and calls. Across uncertain scopes there is no proof.
        if not semantic:
            return set()
        declarations, unique = {}, {}
        for decl in semantic["declarations"]:
            name = decl["name"]
            unique[name] = decl["id"] if name not in unique and decl["kind"] == "function" and decl["scope"] == "module" else None
            if decl["kind"] == "function":
                declarations[tuple(decl["span"][:2])] = decl["id"]
        for imported in semantic["imports"]:
            unique.pop(imported["local"], None)
        reachable = set()
        filename = Path(file_path).name
        for fn in root.named_children:
            if fn.type != "function_item" or gate(fn):
                continue
            if ((filename == "main.rs" and text(fn.child_by_field_name("name")) == "main")
                    or (filename == "lib.rs" and mobile_entry(fn))):
                identity = declarations.get((fn.start_point[0] + 1, fn.start_point[1]))
                if identity is not None:
                    reachable.add(identity)
        called = {}
        for ref in semantic["references"]:
            if ref["kind"] == "call" and not ref.get("reason") and len(ref["parts"]) == 1:
                target = unique.get(ref["parts"][0])
                if target:
                    # A deferred closure or a conditional block is not evidence that startup calls the helper.
                    line, col, end, col_end = ref["span"]
                    node = root.descendant_for_point_range((line - 1, col), (end - 1, col_end))
                    if runs_in(node) is not None and not gate(node):
                        called.setdefault(ref["caller"], set()).add(target)
        reachable = graph_algorithms.reachable(reachable, lambda identity: called.get(identity, ()))
        return {at for at, identity in declarations.items() if identity in reachable}

    def runs_in(node):
        while node is not None and node.type != "function_item":
            if node.type in ("closure_expression", "async_block", "if_expression", "match_expression",
                             "while_expression", "for_expression", "macro_definition"):
                return None
            node = node.parent
        return node

    builder_methods = {"setup", "manage", "plugin", "invoke_system", "on_window_event", "on_page_load",
                       "on_webview_event", "on_menu_event", "menu"}

    def builder(receiver):
        # These Tauri builder methods return Self. A similarly named method on an unknown value is no proof.
        while receiver is not None and receiver.type == "call_expression":
            fn = receiver.child_by_field_name("function")
            if fn is None:
                return False
            if fn.type == "scoped_identifier":
                path = fn.child_by_field_name("path")
                return (text(fn.child_by_field_name("name")) in ("default", "new")
                        and path is not None and resolve(rust_path(path, text), fn) == "tauri::Builder")
            if fn.type != "field_expression" or text(fn.child_by_field_name("field")) not in builder_methods:
                return False
            receiver = fn.child_by_field_name("value")
        return False

    def launched(call):
        # Follow the same receiver forwards. Dropping a configured builder never starts the app.
        while (method := call.parent) is not None and method.type == "field_expression":
            if method.child_by_field_name("value") != call:
                break
            call = method.parent
            if call is None or call.type != "call_expression" or call.child_by_field_name("function") != method:
                break
            name = text(method.child_by_field_name("field"))
            if name == "run":
                args = call.child_by_field_name("arguments")
                return args is not None and len([n for n in args.named_children if not n.is_extra]) == 1
            if name not in builder_methods:
                break
        return False

    commands, handlers = [], []
    for item in root.named_children:
        # A root command has the identity the import resolver can prove for this Rust module.
        if (item.type == "function_item" and any(resolve(head, item) == "tauri::command" for head, _ in attributes(item))
                and not gate(item)):
            commands.append(text(item.child_by_field_name("name")))
    starts = startup_functions() if b"generate_handler" in src else set()
    for macro in query_captures("rust", "(macro_invocation) @macro", root).get("macro", ()):
        path = macro.child_by_field_name("macro")
        if path is None or resolve(rust_path(path, text), macro) != "tauri::generate_handler":
            continue
        args = macro.parent
        if (args.type != "arguments" or args.parent.type != "call_expression"
                or [n for n in args.named_children if not n.is_extra] != [macro]):
            continue
        method = args.parent.child_by_field_name("function")
        if (method.type != "field_expression" or text(method.child_by_field_name("field")) != "invoke_handler"
                or not builder(method.child_by_field_name("value")) or gate(macro) or not launched(args.parent)):
            continue
        fn = runs_in(macro)
        if fn is None or (fn.start_point[0] + 1, fn.start_point[1]) not in starts:
            continue
        # Rust represents a macro's list as a token tree. Accept only comma-separated identifier paths.
        tree = next((n for n in macro.named_children if n.type == "token_tree"), None)
        if tree is None:
            continue
        nodes = []
        for token in tree.children[1:]:
            if token.type in ("line_comment", "block_comment"):
                continue
            if token.type not in (",", "]", ")", "}"):
                nodes.append(token)
                continue
            names = nodes[::2]
            if (len(nodes) % 2 and all(n.type in ("identifier", "crate", "self", "super") for n in names)
                    and all(n.type == "::" for n in nodes[1::2])):
                handler = resolve("::".join(text(n) for n in names), macro)
                if handler:
                    handlers.append(handler)
            nodes.clear()
    return {"commands": sorted(set(commands)), "handlers": sorted(set(handlers))} if commands or handlers else None


# Rust internal-vs-external import rule:
# `use crate::*`, `use super::*`, `use self::*` are internal to the current
# crate. Everything else (`std`, `core`, `alloc`, crates.io packages) is
# external from the project's perspective.
def _is_internal_use(path: str) -> bool:
    return path.partition("::")[0] in ("crate", "super", "self")


_APIS = {
    "database": CallNames(receivers=("sqlx", "diesel", "tokio_postgres", "tokio_mysql", "redis", "mongodb", "rusqlite",
                                     "sea_orm", "sqlite"),
                          methods=("execute", "query", "query_as", "query_one", "query_all", "fetch", "fetch_one",
                                   "fetch_all", "insert", "update", "delete")),
    "network": CallNames(receivers=("reqwest", "hyper", "isahc", "surf", "ureq", "actix_web", "axum", "warp",
                                    "rocket", "tonic", "std::net", "tokio::net")),
    "filesystem": CallNames(receivers=("std::fs", "tokio::fs", "std::path::Path", "std::path::PathBuf")),
    "messaging": CallNames(receivers=("crossbeam_channel", "lapin", "rdkafka", "nats", "async_channel",
                                      "tokio::sync::mpsc", "tokio::sync::broadcast", "tokio::sync::watch",
                                      "tokio::sync::oneshot", "crossbeam::channel")),
    "ipc": CallNames(receivers=("std::process", "tokio::process", "std::sync::mpsc", "std::thread")),
}


def _vis_from_modifier(raw: str | None) -> str | None:
    if raw is None:
        return None
    s = raw.strip()
    if not s:
        return None
    if s == "pub":
        return "public"
    if s.startswith("pub("):
        # pub(crate), pub(super), pub(in path::to), pub(self)
        return "protected"
    return None


# ---------------------------------------------------------------------------
# Tree-sitter path.
# ---------------------------------------------------------------------------


class _ThreadLocalErrorHolder:
    def __init__(self) -> None:
        self._local = threading.local()

    def __setitem__(self, key: str, value: str) -> None:
        d = getattr(self._local, "data", None)
        if d is None:
            d = {}
            self._local.data = d
        d[key] = value

    def pop(self, key: str, default: str | None = None) -> str | None:
        d = getattr(self._local, "data", None)
        if d is None:
            return default
        return d.pop(key, default)


_TS_ERROR_HOLDER = _ThreadLocalErrorHolder()


def _ts_parse(content: str, file_path: str) -> ParseResult | None:
    pair = get_parser("rust")
    if pair is None:
        return None
    parser, _lang = pair
    src = content.encode("utf-8")
    try:
        tree = parser.parse(src)
    except Exception as e:
        _TS_ERROR_HOLDER["last"] = f"{type(e).__name__}: {e}"
        return None

    def text(n: Any) -> str:
        return node_text(n, src)

    classes: list[ClassInfo] = []
    functions: list[FunctionInfo] = []
    imports: list[ImportInfo] = []
    constants: list[str] = []
    exported: list[str] = []

    def parse_vis(node: Any) -> str | None:
        for c in node.children:
            if c.type == "visibility_modifier":
                return _vis_from_modifier(text(c))
        return None

    def parse_params(params_node: Any) -> list[ParameterInfo]:
        out: list[ParameterInfo] = []
        if params_node is None:
            return out
        for child in params_node.children:
            if child.type == "parameter":
                name_node = child.child_by_field_name("pattern")
                ann_node = child.child_by_field_name("type")
                out.append(
                    ParameterInfo(
                        name=text(name_node) if name_node else "?",
                        annotation=text(ann_node) if ann_node else None,
                    )
                )
            elif child.type == "self_parameter":
                out.append(ParameterInfo(name=text(child)))
        return out

    def is_async(node: Any) -> bool:
        for c in node.children:
            if c.type == "function_modifiers":
                if "async" in text(c):
                    return True
        return False

    def parse_function(node: Any) -> FunctionInfo:
        name_node = node.child_by_field_name("name")
        params_node = node.child_by_field_name("parameters")
        ret_node = node.child_by_field_name("return_type")
        body = node.child_by_field_name("body")
        decos = [text(attr.parent).strip() for _, attr in rust_attributes(node, text)]
        decos.reverse()
        return FunctionInfo(
            name=text(name_node) if name_node else "?",
            parameters=parse_params(params_node),
            return_annotation=text(ret_node) if ret_node else None,
            is_async=is_async(node),
            visibility=parse_vis(node),
            line_number=node.start_point[0] + 1,
            end_line=node.end_point[0] + 1,
            calls_made=extract_ast_calls(body, src, _LANGUAGE_NAME),
            decorators=decos,
        )

    def parse_impl_name(node: Any) -> str:
        # `impl Trait for Type` or `impl Type` -- name = "Trait for Type" or "Type"
        type_node = node.child_by_field_name("type")
        trait_node = node.child_by_field_name("trait")
        if trait_node is not None and type_node is not None:
            return f"{text(trait_node)} for {text(type_node)}"
        if type_node is not None:
            return text(type_node)
        return "?"

    def parse_impl(node: Any) -> ClassInfo:
        name = parse_impl_name(node)
        trait_node = node.child_by_field_name("trait")
        methods: list[FunctionInfo] = []
        body = node.child_by_field_name("body")
        if body is not None:
            for child in body.children:
                if child.type == "function_item":
                    methods.append(parse_function(child))
        return ClassInfo(
            name=name,
            bases=[text(trait_node)] if trait_node is not None else [],
            methods=methods,
            kind="impl",
            line_number=node.start_point[0] + 1,
            end_line=node.end_point[0] + 1,
        )

    def parse_struct_like(node: Any, kind: str) -> ClassInfo:
        name_node = node.child_by_field_name("name")
        bases: list[str] = []
        # Field names go into class_variables for struct/union; enum variants for enum.
        class_vars: list[str] = []
        body = node.child_by_field_name("body")
        if body is not None:
            for child in body.children:
                if child.type in ("field_declaration", "named_field_declaration", "enum_variant"):
                    n = child.child_by_field_name("name") or (child.children[0] if child.children else None)
                    if n is not None:
                        class_vars.append(text(n))
        return ClassInfo(
            name=text(name_node) if name_node else "?",
            bases=bases,
            class_variables=class_vars,
            kind=kind,
            visibility=parse_vis(node),
            line_number=node.start_point[0] + 1,
            end_line=node.end_point[0] + 1,
        )

    def parse_trait(node: Any) -> ClassInfo:
        name_node = node.child_by_field_name("name")
        methods: list[FunctionInfo] = []
        body = node.child_by_field_name("body")
        if body is not None:
            for child in body.children:
                if child.type == "function_item":
                    methods.append(parse_function(child))
                elif child.type == "function_signature_item":
                    name_n = child.child_by_field_name("name")
                    params_n = child.child_by_field_name("parameters")
                    ret_n = child.child_by_field_name("return_type")
                    methods.append(
                        FunctionInfo(
                            name=text(name_n) if name_n else "?",
                            parameters=parse_params(params_n),
                            return_annotation=text(ret_n) if ret_n else None,
                            line_number=child.start_point[0] + 1,
                            end_line=child.end_point[0] + 1,
                        )
                    )
        return ClassInfo(
            name=text(name_node) if name_node else "?",
            methods=methods,
            kind="trait",
            visibility=parse_vis(node),
            line_number=node.start_point[0] + 1,
            end_line=node.end_point[0] + 1,
        )

    def parse_mod(node: Any) -> ClassInfo:
        name_node = node.child_by_field_name("name")
        return ClassInfo(
            name=text(name_node) if name_node else "?",
            kind="mod",
            visibility=parse_vis(node),
            line_number=node.start_point[0] + 1,
            end_line=node.end_point[0] + 1,
        )

    def parse_use(node: Any) -> None:
        groups: dict[str, list[str]] = {}
        for prefix, path, _, site in rust_uses(node, text):
            if prefix:
                groups.setdefault(prefix, []).append(path)
            else:
                name = "*" if site.type == "use_wildcard" else text(site)
                imports.append(ImportInfo(module=path, names=[name], is_internal=_is_internal_use(path)))
        for module, names in groups.items():
            imports.append(ImportInfo(module=module, names=names, is_from_import=True,
                                      is_internal=_is_internal_use(module)))

    def walk_items(container: Any, prefix: str = "") -> None:
        for child in container.children:
            t = child.type
            if t == "function_item":
                fn = parse_function(child)
                if prefix:
                    fn.name = f"{prefix}.{fn.name}"
                functions.append(fn)
                if fn.visibility == "public" or rust_command(child, text):
                    exported.append(fn.name)
            elif t == "struct_item":
                ci = parse_struct_like(child, "struct")
                if prefix:
                    ci.name = f"{prefix}.{ci.name}"
                classes.append(ci)
                if ci.visibility == "public":
                    exported.append(ci.name)
            elif t == "enum_item":
                ci = parse_struct_like(child, "enum")
                if prefix:
                    ci.name = f"{prefix}.{ci.name}"
                classes.append(ci)
                if ci.visibility == "public":
                    exported.append(ci.name)
            elif t == "union_item":
                ci = parse_struct_like(child, "union")
                if prefix:
                    ci.name = f"{prefix}.{ci.name}"
                classes.append(ci)
                if ci.visibility == "public":
                    exported.append(ci.name)
            elif t == "trait_item":
                ci = parse_trait(child)
                if prefix:
                    ci.name = f"{prefix}.{ci.name}"
                classes.append(ci)
                if ci.visibility == "public":
                    exported.append(ci.name)
            elif t == "impl_item":
                ci = parse_impl(child)
                if prefix:
                    ci.name = f"{prefix}.{ci.name}"
                classes.append(ci)
            elif t == "mod_item":
                ci = parse_mod(child)
                mod_name = f"{prefix}.{ci.name}" if prefix else ci.name
                ci.name = mod_name
                classes.append(ci)
                if ci.visibility == "public":
                    exported.append(ci.name)
                mod_body = child.child_by_field_name("body")
                if mod_body is not None:
                    walk_items(mod_body, prefix=mod_name)
            elif t == "type_item":
                name_node = child.child_by_field_name("name")
                tname = text(name_node) if name_node else "?"
                if prefix:
                    tname = f"{prefix}.{tname}"
                ci = ClassInfo(
                    name=tname,
                    kind="type-alias",
                    visibility=parse_vis(child),
                    line_number=child.start_point[0] + 1,
                    end_line=child.end_point[0] + 1,
                )
                classes.append(ci)
                if ci.visibility == "public":
                    exported.append(ci.name)
            elif t == "use_declaration":
                parse_use(child)
            elif t == "macro_definition":
                name_node = child.child_by_field_name("name")
                if name_node is not None:
                    name = text(name_node)
                    constants.append(f"{prefix}.{name}" if prefix else name)
            elif t in ("const_item", "static_item"):
                name_node = child.child_by_field_name("name")
                if name_node is not None:
                    name = text(name_node)
                    qual_name = f"{prefix}.{name}" if prefix else name
                    if name.isascii() and name == name.upper():
                        constants.append(qual_name)
                    if parse_vis(child) == "public":
                        exported.append(qual_name)

    # Walk top-level children and inline `mod { ... }` bodies.
    root = tree.root_node
    walk_items(root)

    notes = ["parser=tree-sitter"]
    syn_err = check_syntax_errors(root)
    if syn_err is not None:
        notes.append(syn_err)
    semantic = None
    try:  # a syntax error is read around (`semantic._around`)
        semantic = rust_semantics(root, src)
    except (RecursionError, ValueError, TypeError, AttributeError) as exc:
        notes.append(f"semantic unavailable: {type(exc).__name__}: {exc}")
    return ParseResult(
        file_path="",
        language=_LANGUAGE_NAME,
        classes=classes,
        functions=functions,
        imports=imports,
        constants=constants,
        external_calls=scan_ast_external_calls(root, src, content, _LANGUAGE_NAME, _APIS),
        exported_symbols=list(dict.fromkeys(exported)),
        notes=notes,
        semantic=semantic,
        tauri=_tauri_bridge(root, src, semantic, file_path),
    )


# ---------------------------------------------------------------------------


class _RustAdapter(LanguageAdapter):
    language = _LANGUAGE_NAME

    def parse_source(self, content: str, file_path: str) -> ParseResult:
        _TS_ERROR_HOLDER.pop("last", None)
        result = _ts_parse(content, file_path)
        if result is None:
            result = unread(_LANGUAGE_NAME, _LANGUAGE_NAME, _TS_ERROR_HOLDER.pop("last", None))
        result.file_path = file_path
        return result

    def strip_comments_and_blanks(self, content: str, file_path: str | None = None) -> int | None:
        return code_lines(content, _LANGUAGE_NAME)

    def extract_comments(self, content: str, file_path: str | None = None) -> list[CommentToken]:
        return extract_tree_comments("rust", content, extract_rust_comments)


adapter = _RustAdapter()
