"""
Optional tree-sitter loader.

Returns a (parser, language) pair or None if tree-sitter or the requested
grammar is unavailable. The adapter reports the file unread and the snapshot
records a gap (`snapshot.parser_profile`).

We prefer `tree-sitter-language-pack`, pinned to `PACK_VERSION`: Daodan puts
the release's bundle into its own cache, verified by sha256, and configures
the pack on it, so the pack never downloads. Per-grammar packages
(`tree-sitter-python`, `tree-sitter-java`, etc.) are used when the pack is
not installed or gives no grammar.

## Caching and Thread-safety

`get_parser` caches `(parser, language)` **per thread** via `threading.local()`,
and `load_failure` is likewise thread-local. Immutable Language handles are
shared across threads. Tree-sitter's C `Parser` instances
are not safe for concurrent `parser.parse(src)` calls across threads, so giving
each worker thread its own cached parser instance makes `ThreadPoolExecutor`
over many files safe without locking.

**Both success and failure are cached** for the thread lifetime. If you install
tree-sitter mid-process (e.g. from a REPL) or swap `sys.modules` in a test, call
`get_parser.cache_clear()` to invalidate every thread's cache and clear recorded
load failures so the next `get_parser(language)` re-probes the install state.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import sys
import tempfile
import threading
from pathlib import Path
from typing import Any, Callable, Iterable, NamedTuple

from .base import CallType, ExternalCallInfo

__all__ = [
    "CallNames",
    "check_syntax_errors",
    "extract_ast_calls",
    "get_parser",
    "get_query",
    "get_tags_query",
    "load_failure",
    "mask_comments",
    "node_text",
    "query_captures",
    "query_tags",
    "scan_ast_external_calls",
]


# Aliases used by tree-sitter-language-pack.
_LANG_PACK_ALIASES = {
    "python": "python",
    "java": "java",
    "javascript": "javascript",
    "typescript": "typescript",
    "tsx": "tsx",
    "sql": "sql",
    "rust": "rust",
    "go": "go",
    "csharp": "csharp",
    "c_sharp": "csharp",
    "kotlin": "kotlin",
    "c": "c",
    "cpp": "cpp",
    "swift": "swift",
    "elixir": "elixir",
    "php": "php",
    "vue": "vue",  # the templates of single-file components (`languages/sfc.py`)
    "svelte": "svelte",
    "astro": "astro",  # single-file components (`languages/sfc.py`, `languages/markup.py`)
    "html": "html",  # `<script>` / `<style>` extraction (`languages/markup.py`, `languages/sfc.py`)
    "css": "css",  # stylesheets (`languages/stylesheet.py`)
    "scss": "scss",
    "less": "less",
    "angular": "angular",  # the markup the entry readers read (`daodan/data/entry-queries.json`)
    "bash": "bash",  # the scripts of a manifest (`premap/npm_start.py`)
    "make": "make",  # the command files a project runs by (`premap/command_nodes.py`), these five
    "just": "just",
    "json": "json",
    "toml": "toml",
    "ini": "ini",
    "xml": "xml",  # Ant's `build.xml` (`premap/command_nodes.py`)
}

# Per-grammar package names for the fallback strategy.
_GRAMMAR_MODULES = {
    "python": "tree_sitter_python",
    "java": "tree_sitter_java",
    "javascript": "tree_sitter_javascript",
    "typescript": "tree_sitter_typescript",
    "tsx": "tree_sitter_typescript",
    "sql": "tree_sitter_sql",
    "rust": "tree_sitter_rust",
    "go": "tree_sitter_go",
    "csharp": "tree_sitter_c_sharp",
    "kotlin": "tree_sitter_kotlin",
    "c": "tree_sitter_c",
    "cpp": "tree_sitter_cpp",
}

# TypeError is included because a version mismatch between `tree-sitter` and a
# grammar package surfaces as one (e.g. `Language(capsule)` rejecting an
# incompatible capsule). Report that grammar as unavailable so other languages can still be read.
_LOAD_ERRORS = (ImportError, AttributeError, TypeError, ValueError, LookupError)

# The pinned tree-sitter-language-pack release. The pack loads a grammar from the directory it is configured
# with, extracting it from the platform's bundle when the manifest sits beside it, and never verifies a bundle
# already in place: these sha256 are the only guard. The release's own manifest (`parsers.json`) and bundles.
PACK_VERSION = "1.13.5"
_PACK_RELEASE = f"https://github.com/xberg-io/tree-sitter-language-pack/releases/download/v{PACK_VERSION}"
PACK_MANIFEST = ("689db000f889084cc0e7052f031b277029fe893ab7846e51057822a3af997735", 25002)
PACK_BUNDLES = {
    "linux-aarch64": ("e47812e12009562b11e1362e503196ccb44c6f4f71ff794a611637e2e4d0897a", 18250861),
    "linux-x86_64": ("d1b4c48c8f1eef894a2eaa31762da404a7eba62e15bc75a9cd3bde4af64db88a", 18698076),
    "macos-arm64": ("74a576dbfd70bee0bfcdff7d2e0741b1078093500d6b3c36c52563ae81a7732a", 20918709),
    "macos-x86_64": ("1086d3a23659dae7d43d774f7836e88e3e526ba1d0f4fa0ea9bcf2cc3e6e32a2", 18285977),
    "windows-aarch64": ("1f7a4fa32d6a70da746a8595efed0b7c51e54050f2eac0d15edec76d1de9b3ff", 17671296),
    "windows-x86_64": ("fb0042c7f4b9ec9383647f7b4e1eee97236e484b0950732c33faffc007c3716e", 18063968),
}


def manifest_url() -> str:
    return f"{_PACK_RELEASE}/parsers.json"


def bundle_url(platform: str) -> str:
    return f"{_PACK_RELEASE}/parsers-{platform}.tar.zst"


def pack_platform(system: str = sys.platform, machine: str | None = None) -> str:
    """This process's platform in the pack's names: `windows-x86_64`, `macos-arm64` and so on.

    From `sys.platform` and the process's architecture (`PROCESSOR_ARCHITECTURE` on Windows, `os.uname`
    elsewhere), the one whose libraries the process loads. Never from `platform`: it asks Windows through WMI
    and, when WMI fails, runs `ver` through the shell.
    """
    if machine is None:
        machine = os.environ.get("PROCESSOR_ARCHITECTURE", "") if system == "win32" else os.uname().machine
    name = {"win32": "windows", "linux": "linux", "darwin": "macos"}.get(system, system)
    arm = machine.lower() in ("arm64", "aarch64")
    return f"{name}-{('arm64' if name == 'macos' else 'aarch64') if arm else 'x86_64'}"


def _daodan_home() -> Path:
    """Where Daodan keeps the pinned release: manifest.json, bundles/ and the libs/ the pack extracts into."""
    from daodan.core.embedding_worker import shared_cache_dir

    return shared_cache_dir() / "grammars" / "tree-sitter-language-pack" / f"v{PACK_VERSION}"


_USER_PACK_HOME: list[Path | None] = []


def _user_pack_home() -> Path | None:
    """The pack's own cache of this release, read before Daodan configures the pack: copies come from it."""
    if not _USER_PACK_HOME:
        try:
            import tree_sitter_language_pack as pack  # type: ignore

            _USER_PACK_HOME.append(Path(pack.cache_dir()).parent)
        except Exception:
            _USER_PACK_HOME.append(None)
    return _USER_PACK_HOME[0]


def _fetch(url: str, target: Path, *, sha256: str) -> Path:
    from daodan.core.resolve_edges import download

    return download(url, target, sha256=sha256)


def _matches(path: Path, digest: str, size: int) -> bool:
    try:
        if not path.is_file() or path.stat().st_size != size:
            return False
        sha = hashlib.sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                sha.update(chunk)
    except OSError:
        return False
    return sha.hexdigest() == digest


def _settle(target: Path, digest: str, size: int, write: Callable[[Path], Any]) -> bool:
    """Whether `target` holds its pinned file once `write(path)` has written it under a name of this process's own
    beside it, renamed into place if it matches: another process sees the whole file or none (the pack's own
    writes do the same), and nothing it may read is removed. The name of its own goes, whatever happens."""
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, name = tempfile.mkstemp(dir=target.parent, prefix=f".{target.name}.", suffix=".tmp")
    os.close(handle)
    private = Path(name)
    try:
        write(private)
        if not _matches(private, digest, size):
            return False
        try:
            os.replace(private, target)
        except OSError:  # Windows: a process that placed it holds it open
            return _matches(target, digest, size)
        return True
    finally:
        private.unlink(missing_ok=True)


def place_grammars(home: Path, platform: str, user_home: Path | None, fetch) -> str | None:
    """Put the pinned manifest and the platform's bundle into `home`, each verified by its sha256.

    A file already there is verified and kept, or replaced. A missing one is copied from `user_home`, the pack's
    own cache, which is only read, else fetched through `fetch(url, target, sha256=)`; a copy or a download that
    does not match its pin never takes the file's place. Several processes may place at once (`_settle`).
    Returns why the release is not in place, or None.
    """
    if platform not in PACK_BUNDLES:
        return f"no pinned grammar bundle for platform {platform}"
    digest, size = PACK_BUNDLES[platform]
    bundle = f"{platform}-{digest}.tar.zst"
    wanted = [("manifest.json", manifest_url(), *PACK_MANIFEST), (f"bundles/{bundle}", bundle_url(platform), digest, size)]
    (home / "libs").mkdir(parents=True, exist_ok=True)
    for rel, url, digest, size in wanted:
        target = home / rel
        if _matches(target, digest, size):
            continue
        source = user_home / rel if user_home is not None else None
        if source is not None and source.is_file() and _settle(
                target, digest, size, lambda private: shutil.copyfile(source, private)):
            continue
        try:
            placed = _settle(target, digest, size, lambda private: fetch(url, private, sha256=digest))
        except (OSError, ValueError) as error:
            return f"download failed: {error}"
        if not placed:
            return f"download failed: checksum mismatch for {url}"
    return None


_PLACED: list[str | None] = []


def _ensure_grammars(pack: Any) -> str | None:
    """Once per process: the pinned release in Daodan's cache and the pack configured on it, or why not."""
    if not _PLACED:
        version = getattr(pack, "__version__", None)
        if version != PACK_VERSION:
            reason = f"tree-sitter-language-pack {version} is installed, Daodan reads with {PACK_VERSION}"
        else:
            user_home, home = _user_pack_home(), _daodan_home()
            reason = place_grammars(home, pack_platform(), user_home, _fetch)
            if reason is None:
                try:
                    pack.configure(pack.PackConfig(cache_dir=str(home / "libs")))
                except Exception as exc:
                    reason = f"{type(exc).__name__}: {exc}"
        _PLACED.append(reason)
    return _PLACED[0]


_LOCAL = threading.local()
_CACHE_EPOCH = 0
_EPOCH_LOCK = threading.Lock()
_GRAMMARS: dict[str, tuple[Any, str | None]] = {}


def _thread_state() -> tuple[dict[str, tuple[Any, Any] | None], dict[str, str], dict[tuple[str, str], Any]]:
    """Return the calling thread's (parser_cache, load_failures, query_cache) dictionaries."""
    epoch = _CACHE_EPOCH
    if getattr(_LOCAL, "epoch", -1) != epoch:
        _LOCAL.epoch = epoch
        _LOCAL.parsers = {}
        _LOCAL.failures = {}
        _LOCAL.queries = {}
    return _LOCAL.parsers, _LOCAL.failures, _LOCAL.queries


def load_failure(language: str) -> str | None:
    """The reason an installed grammar pack gave no parser for `language`, if any."""
    _, failures, _ = _thread_state()
    return failures.get(language)


def _load_parser_uncached(language: str, failures: dict[str, str]) -> tuple[Any, Any] | None:
    failures.pop(language, None)
    pack_name = _LANG_PACK_ALIASES.get(language)
    if pack_name is None:
        return None

    # Strategy 1: tree-sitter-language-pack (preferred), on the pinned release
    # Daodan placed in its own cache (`_ensure_grammars`).
    #
    # Only `get_parser` is used. The pack's `get_language` returns a plain
    # capsule rather than a `tree_sitter.Language` on newer releases (the
    # package dropped its tree-sitter dependency), so building our own
    # `Parser(get_language(...))` would break there. The parser the pack hands
    # back already carries its language.
    try:
        import tree_sitter_language_pack as _pack  # type: ignore
    except ImportError:
        pass
    else:
        reason = _ensure_grammars(_pack)
        if reason is not None:
            failures[language] = reason
        else:
            try:
                parser = _pack.get_parser(pack_name)
            except Exception as exc:
                # Installed but unusable: a grammar missing from the bundle,
                # or a library that does not load. The reason is kept for the
                # result's notes and the snapshot's declared gap.
                failures[language] = f"{type(exc).__name__}: {exc}"
            else:
                return parser, getattr(parser, "language", None)

    # Strategy 2: individual tree-sitter-<lang> package + tree-sitter core
    # (the >= 0.23 API, where Language() takes the grammar capsule and Parser()
    # takes the Language).
    try:
        from tree_sitter import Language, Parser  # type: ignore

        import_name = _GRAMMAR_MODULES.get(pack_name)
        if import_name is None:
            return None
        mod = __import__(import_name)
        # tree-sitter-typescript exposes both language_typescript and language_tsx.
        if pack_name == "typescript":
            lang_capsule = mod.language_typescript()
        elif pack_name == "tsx":
            lang_capsule = mod.language_tsx()
        else:
            lang_capsule = mod.language()
        lang_obj = Language(lang_capsule)
        parser = Parser(lang_obj)
        failures.pop(language, None)
        return parser, lang_obj
    except _LOAD_ERRORS:
        return None


def get_parser(language: str) -> tuple[Any, Any] | None:
    """
    Return (parser, language_obj) for the requested language, or None if
    tree-sitter is not installed or the grammar is unavailable.

    The immutable `language_obj` is shared across threads; mutable parsers are
    separate. An unavailable grammar returns None and the adapter reports the file unread.

    Result is cached per thread. Call `get_parser.cache_clear()` after a
    mid-process install to re-probe across all threads.
    """
    parsers, failures, _ = _thread_state()
    if language in parsers:
        return parsers[language]
    # Language handles are immutable. Load one under the same lock used by
    # invalidation, then give each thread its own mutable Parser instance.
    loaded = None
    with _EPOCH_LOCK:
        if language not in _GRAMMARS:
            loaded = _load_parser_uncached(language, failures)
            _GRAMMARS[language] = (
                loaded[1] if loaded else None,
                failures.get(language),
            )
        lang_obj, failure = _GRAMMARS[language]
        if failure is not None:
            failures[language] = failure
    result = loaded if loaded is not None and loaded[1] is not None else None
    if result is None and lang_obj is not None:
        try:
            from tree_sitter import Parser  # type: ignore

            try:
                parser = Parser(lang_obj)
            except TypeError:
                parser = Parser()
                parser.set_language(lang_obj)
            result = parser, lang_obj
        except _LOAD_ERRORS as exc:
            failures[language] = f"{type(exc).__name__}: {exc}"
    parsers[language] = result
    return result


def _cache_clear() -> None:
    global _CACHE_EPOCH
    with _EPOCH_LOCK:
        _CACHE_EPOCH += 1
        _GRAMMARS.clear()
        _PLACED.clear()


get_parser.cache_clear = _cache_clear  # type: ignore[attr-defined]


def get_query(language: str, sexp: str) -> Any | None:
    """
    Compile and cache a tree-sitter S-expression `Query` per thread.

    Returns None when tree-sitter or the grammar's `Language` object is
    unavailable or when the query syntax is rejected by the grammar ABI.
    """
    _, _, queries = _thread_state()
    key = (language, sexp)
    if key in queries:
        return queries[key]
    pair = get_parser(language)
    if pair is None or pair[1] is None:
        queries[key] = None
        return None
    lang_obj = pair[1]
    query_obj = None
    try:
        from tree_sitter import Query  # type: ignore

        query_obj = Query(lang_obj, sexp)
    except Exception:
        try:
            if hasattr(lang_obj, "query"):
                query_obj = lang_obj.query(sexp)
        except Exception:
            query_obj = None
    queries[key] = query_obj
    return query_obj


def query_captures(language: str, sexp: str, root: Any) -> dict[str, list[Any]]:
    """
    Execute a compiled S-expression query against `root` and return `{capture_name: [nodes]}`.

    Supports both `tree-sitter >= 0.23` (`QueryCursor(query).captures(root)`)
    and `0.21-0.22` (`query.captures(root)`), returning `{}` if unavailable.
    """
    if root is None:
        return {}
    query = get_query(language, sexp)
    if query is None:
        return {}
    try:
        try:
            from tree_sitter import QueryCursor  # type: ignore

            raw = QueryCursor(query).captures(root)
        except ImportError:
            raw = query.captures(root)
        if isinstance(raw, dict):
            return {k: list(v) for k, v in raw.items()}
        out: dict[str, list[Any]] = {}
        for item in raw:
            if isinstance(item, tuple) and len(item) == 2:
                first, second = item
                if isinstance(second, str):
                    out.setdefault(second, []).append(first)
                elif isinstance(first, str):
                    out.setdefault(first, []).append(second)
        return out
    except Exception:
        return {}


def get_tags_query(language: str) -> str | None:
    """Return the bundled tree-sitter tags.scm query from tree-sitter-language-pack when available."""
    pack_name = _LANG_PACK_ALIASES.get(language, language)
    try:
        from tree_sitter_language_pack import get_tags_query as _pack_tags_query  # type: ignore

        return _pack_tags_query(pack_name)
    except Exception:
        return None


def query_tags(language: str, root: Any) -> dict[str, list[Any]]:
    """Run the official tree-sitter tags.scm query for `language` against `root`."""
    sexp = get_tags_query(language)
    return query_captures(language, sexp, root) if sexp else {}


_CALL_NODE_TYPES = frozenset({
    "call_expression",
    "method_invocation",
    "invocation_expression",
    "new_expression",
    "object_creation_expression",
    "explicit_constructor_invocation",
    "macro_invocation",
})
_CALL_SIBLING_BOUNDARIES = frozenset({
    "function_declaration",
    "function_definition",
    "function_item",
    "method_declaration",
    "method_definition",
    "arrow_function",
    "function_expression",
    "closure_expression",
    "lambda_expression",
    "func_literal",
    "generator_function_declaration",
    "generator_function",
    "function",
    "class",
    "class_declaration",
    "abstract_class_declaration",
    "interface_declaration",
    "enum_declaration",
    "record_declaration",
    "annotation_type_declaration",
    "macro_definition",
    "type_annotation",
    "type_arguments",
})

_CALL_QUERIES = {
    "javascript": "[(call_expression) (new_expression)] @call",
    "typescript": "[(call_expression) (new_expression)] @call",
    "tsx": "[(call_expression) (new_expression)] @call",
    "java": "[(method_invocation) (object_creation_expression) (explicit_constructor_invocation)] @call",
    "rust": "[(call_expression) (macro_invocation)] @call",
    "go": "(call_expression) @call",
    "kotlin": "(call_expression) @call",
    "csharp": "[(invocation_expression) (object_creation_expression)] @call",
    "c": "(call_expression) @call",
    "cpp": "[(call_expression) (new_expression)] @call",
}


_TARGET_NAMES = frozenset({
    "identifier", "simple_identifier", "field_identifier", "property_identifier", "type_identifier",
    "namespace_identifier", "private_property_identifier", "this", "super", "base", "self", "crate",
    "this_expression", "super_expression", "predefined_type", "constructor", "import",
})


def _target_fields(node: Any) -> tuple[Any, str, Any]:
    """The grammar's operands and separator, or a single operand with an optional suffix."""
    kind = node.type
    field = node.child_by_field_name
    if kind == "macro_invocation":
        return field("macro"), "", None
    if kind in ("new_expression", "object_creation_expression", "explicit_constructor_invocation"):
        return field("constructor") or field("type"), "", None
    if kind == "method_invocation":
        return field("object"), ".", field("name")
    if kind in _CALL_NODE_TYPES:
        target = (field("function") or field("expression") or field("name")
                  or next((c for c in node.named_children if not c.is_extra), None))
        return target, "", None
    if kind in ("navigation_expression", "scoped_type_identifier", "conditional_access_expression"):
        named = [c for c in node.named_children if not c.is_extra and c.type != "annotation"]
        if len(named) >= 2:
            return named[0], "?." if kind == "conditional_access_expression" else ".", named[-1]
    if kind in ("member_expression", "member_access_expression", "field_expression", "selector_expression",
                "scoped_identifier", "qualified_name", "qualified_identifier", "field_access", "alias_qualified_name"):
        owner = (field("object") or field("expression") or field("value") or field("operand") or field("path")
                 or field("scope") or field("qualifier") or field("argument") or field("alias"))
        member = field("property") or field("field") or field("name")
        sep = "::" if kind in ("scoped_identifier", "qualified_identifier", "alias_qualified_name") else "."
        return owner, sep, member
    if kind in ("parenthesized_expression", "non_null_expression", "generic_function", "generic_type",
                "generic_name", "template_function", "template_method", "navigation_suffix", "member_binding_expression",
                "try_expression"):
        inner = next((c for c in node.named_children
                      if not c.is_extra and c.type not in ("type_arguments", "type_argument_list")), None)
        return inner, "?" if kind == "try_expression" else "", None
    if kind in ("subscript_expression", "index_expression"):
        return field("object") or field("value"), "[]", None
    return None, "", None


def _call_targets(nodes: list[Any], source_bytes: bytes):
    """Read targets bottom up, retaining the source order of calls in the result.

    Only the grammar's target fields participate. A nested call becomes one receiver, so its
    arguments never enter the name and a chain never uses the Python call stack.
    """
    targets = {}
    for node in reversed(nodes):
        fields = {}
        wanted = {node}
        parts = {}
        for item in descendants(node, descend=wanted.__contains__):
            if item not in wanted:
                continue
            if item in targets:
                name = _call_name(item, targets[item])
                parts[item] = (name + "()",) if name else ()
                wanted.remove(item)
            elif item.type in _TARGET_NAMES:
                parts[item] = (node_text(item, source_bytes),)
                wanted.remove(item)
            else:
                fields[item] = _target_fields(item)
                left, _, right = fields[item]
                if left is not None:
                    wanted.add(left)
                if right is not None:
                    wanted.add(right)

        for item, (left, op, right) in reversed(fields.items()):
            head, tail = parts.pop(left, ()), parts.pop(right, ())
            if right is not None:
                if head and tail:
                    parts[item] = (*head, op, *tail)
                else:
                    parts[item] = tail if left is None or item.type == "method_invocation" else ()
            elif head and op:
                parts[item] = ("".join(head) + op,)
            else:
                parts[item] = head
        targets[node] = parts[node]
    for node in nodes:
        yield node, targets[node]


def _call_name(node: Any, parts: tuple[str, ...]) -> str:
    name = "".join(parts)
    return name + "!" if name and node.type == "macro_invocation" else name


def _ast_call_nodes(body_node: Any, language: str | None, *, owned: bool = True) -> list[Any]:
    """Find call nodes, pruning nested callable/type bodies for an owned scope."""
    if body_node is None:
        return []
    query = _CALL_QUERIES.get(language or "")
    captures = query_captures(language, query, body_node).get("call", []) if query else []
    if captures:
        calls = []
        for node in captures:
            parent = node.parent if node != body_node else None
            while owned and parent is not None and parent != body_node:
                if parent.type in _CALL_SIBLING_BOUNDARIES:
                    break
                parent = parent.parent
            else:
                calls.append(node)
        return sorted(calls, key=lambda n: (n.start_byte, -n.end_byte))

    def descend(node):
        return node == body_node or (node.type != "macro_definition" and
                                     (not owned or node.type not in _CALL_SIBLING_BOUNDARIES))

    return [node for node in descendants(body_node, descend=descend) if node.type in _CALL_NODE_TYPES]


def extract_ast_calls(
    body_node: Any,
    source_bytes: bytes,
    language: str | None = None,
) -> list[str]:
    """
    Collect distinct outgoing function/method call names inside `body_node`
    in source order, using tree-sitter S-expression queries when available and
    a fast AST walk fallback that does not descend into nested function literals.
    """
    if body_node is None:
        return []
    seen: list[str] = []
    seen_set: set[str] = set()

    for node, parts in _call_targets(_ast_call_nodes(body_node, language), source_bytes):
        callee = _call_name(node, parts)
        if callee and callee not in seen_set:
            seen_set.add(callee)
            seen.append(callee)
    return seen


class CallNames(NamedTuple):
    """Known API names by role. A name suggests a category without proving which library provides it."""
    names: tuple[str, ...] = ()
    receivers: tuple[str, ...] = ()
    methods: tuple[str, ...] = ()
    constructors: tuple[str, ...] = ()


_API_LABELS = {"database": "db-api", "network": "net-api", "filesystem": "fs-api",
               "messaging": "msg-api", "ipc": "ipc-api"}


def scan_ast_external_calls(
    root: Any,
    source_bytes: bytes,
    content: str,
    language: str,
    categories: dict[CallType, CallNames],
) -> list[ExternalCallInfo]:
    """Classify the same qualified names as extract_ast_calls. Source lines supply display context only."""
    lines = content.split("\n")
    calls = []
    seen = set()
    for node, parts in _call_targets(_ast_call_nodes(root, language, owned=False), source_bytes):
        if not parts:
            continue
        # Only the last name is called. A receiver must be explicitly listed, either
        # as the immediate owner (Files) or as a namespace prefix (std::fs).
        name = parts[-1]
        owner = parts[-3] if len(parts) >= 3 else None
        method = name if owner and parts[-2] in (".", "?.") else None
        qualified = f"{owner}.{name}" if method else "".join(parts[-3:])
        receiver = "".join(parts[:-2])
        constructor = node.type in ("new_expression", "object_creation_expression")
        line_number = node.start_point[0] + 1
        for kind, api in categories.items():
            key = kind, line_number
            if key in seen:
                continue
            if (name in api.names or qualified in api.names or method in api.methods
                    or (constructor and name in api.constructors) or owner in api.receivers
                    or any(receiver == r or receiver.startswith((r + ".", r + "::")) for r in api.receivers)):
                seen.add(key)
                calls.append(ExternalCallInfo(kind, _API_LABELS[kind], line_number,
                                              lines[line_number - 1].strip()[:100]))
    return calls


def check_syntax_errors(root: Any) -> str | None:
    """Return a `syntax error: line <N>` note if the tree-sitter AST contains errors."""
    if root is None or not getattr(root, "has_error", False):
        return None
    stack = [root]
    first_line: int | None = None
    while stack:
        node = stack.pop()
        flagged = [child for child in (getattr(node, "children", None) or ()) if getattr(child, "has_error", False)]
        # an ERROR node, a missing token, or the node that has the error when none of its children does (a grammar may
        # flag a body and show no ERROR node: the line is that node's, not the file's first)
        is_err = getattr(node, "type", "") == "ERROR" or getattr(node, "is_missing", False) or (
            getattr(node, "has_error", False) and not flagged)
        if is_err:
            line = getattr(node, "start_point", (0, 0))[0] + 1
            if first_line is None or line < first_line:
                first_line = line
        if getattr(node, "has_error", False):
            children = getattr(node, "children", None) or ()
            for ch in reversed(children):
                stack.append(ch)
    if first_line is None:
        first_line = getattr(root, "start_point", (0, 0))[0] + 1
    return f"syntax error: line {first_line}"


_COMMENT_NODE_TYPES = frozenset({"comment", "line_comment", "block_comment"})


def mask_comments(root: Any, source_bytes: bytes, fallback_text: str) -> str:
    """Replace comment node byte spans with spaces (preserving newlines) for line-preserving regex scans."""
    if root is None:
        return fallback_text
    spans: list[tuple[int, int]] = []
    stack = [root]
    while stack:
        node = stack.pop()
        if getattr(node, "type", "") in _COMMENT_NODE_TYPES:
            start_b = getattr(node, "start_byte", 0)
            end_b = getattr(node, "end_byte", 0)
            if 0 <= start_b < end_b <= len(source_bytes):
                spans.append((start_b, end_b))
            continue
        children = getattr(node, "children", None) or ()
        for ch in reversed(children):
            stack.append(ch)
    if not spans:
        return fallback_text
    buf = bytearray(source_bytes)
    for start_b, end_b in spans:
        for idx in range(start_b, end_b):
            if buf[idx] not in (10, 13):  # preserve \n and \r so line numbers stay identical
                buf[idx] = 32
    return buf.decode("utf-8", errors="replace")


def descendants(root: Any, *, named: bool = False, mirrored: bool = False,
                descend: Callable[[Any], bool] | None = None):
    """Yield `root` and every node under it: a depth-first, pre-order walk of a syntax tree.

    The nodes come in document order, or right to left with `mirrored` (a parent still
    before its children). `named` walks only named children. A node for which
    `descend(node)` is false is yielded and the walk does not go below it.

    tree-sitter's own TreeCursor was measured on 160,000 nodes: the same order, 0.022 s
    against 0.029 s. It is not used because it has no walk limited to named children
    or pruned at a node without the same bookkeeping written here by hand.
    """
    stack = [root]
    while stack:
        node = stack.pop()
        yield node
        if descend is None or descend(node):
            children = node.named_children if named else node.children
            stack.extend(children if mirrored else reversed(children))


def nodes_of_types(language: str, root: Any, types: Iterable[str]) -> list[Any]:
    """The nodes at or under `root` whose type is one of `types`, by a tree-sitter query.

    The query is tree-sitter's own way to pick nodes by type; `benchmarks/tree-walk` measured
    it against `descendants`: the same nodes, in a quarter of the time or less. `language`
    is the grammar that parsed `root`. A type the grammar does not have is left out, since
    a query that names one does not compile.

    The nodes come by position: by start, the longer first, so a node comes before the
    nodes inside it. Two picked nodes that span the very same bytes (a node and its only
    child) come in no promised order, because the query gives its captures in an order of
    its own and their positions cannot tell those two apart: a caller that picks types
    which can nest that way and needs parent before child uses `descendants`.
    """
    pair = get_parser(language)
    grammar = pair[1] if pair is not None else None
    wanted = sorted({kind for kind in types if grammar is not None and grammar.id_for_node_kind(kind, True) is not None})
    if grammar is not None and not wanted:
        return []
    query = get_query(language, "[" + " ".join(f"({kind})" for kind in wanted) + "] @node") if wanted else None
    if query is None:  # no query could be compiled: the walk gives the same nodes
        kinds = frozenset(types)
        found = [node for node in descendants(root) if node.type in kinds]
    else:
        from tree_sitter import QueryCursor

        found = QueryCursor(query).captures(root).get("node", [])
    return sorted(found, key=lambda node: (node.start_byte, -node.end_byte))


def node_text(node: Any, source_bytes: bytes) -> str:
    """
    Return the source text covered by a tree-sitter node.

    Returns "" when the node carries out-of-range or missing byte offsets
    (seen on ERROR/MISSING nodes in a partially parsed tree). Callers treat an
    empty name as "nothing extractable here" and skip the node, so an empty
    string is the intended degradation rather than a swallowed bug.
    """
    try:
        return source_bytes[node.start_byte : node.end_byte].decode("utf-8", errors="replace")
    except (AttributeError, TypeError, ValueError):
        return ""
