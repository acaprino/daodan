"""The identity of the parsers a snapshot was read with: the fingerprint of the
structural helpers and parser packages, and the effective backend of each file."""
from __future__ import annotations

import hashlib
from importlib import metadata
import json
import os
import sys
from pathlib import Path

from daodan import secrets
from daodan.core.languages import SUPPORTED_EXTENSIONS
from daodan.formats import detection as format_detection, register as format_register

SCRIPT_DIR = Path(__file__).resolve().parent


# Parser packages whose installed versions enter the parser fingerprint; the
# call-resolution pass runs with exactly these versions (`resolve_edges.py`).
PARSER_PACKAGES = ("tree-sitter", "tree-sitter-language-pack", "tree-sitter-java",
                   "tree-sitter-javascript", "tree-sitter-typescript", "tree-sitter-rust",
                   "tree-sitter-go", "tree-sitter-c", "tree-sitter-cpp", "tree-sitter-c-sharp",
                   "tree-sitter-kotlin", "sqlglot")


# The languages read without tree-sitter. `stylesheet` gives no syntax tree: its files are `lexical` once read.
BACKENDS = {"python": "stdlib-ast", "css": "stylesheet", "markup": "stylesheet", "sql": "regex", "plsql": "regex"}


def parser_fingerprint() -> str:
    """Identity of the structural helpers and installed parser versions.

    Compute once per snapshot or read batch. Start a fresh process after updating
    helper code; this fingerprint does not reload already imported Python modules.
    Grammar availability is checked separately by parser_profile.
    """
    digest = hashlib.sha256()
    helpers = [SCRIPT_DIR / name for name in
               ("snapshot.py", "source_files.py", "parser_identity.py", "symbol_records.py", "symbols_at.py",
                "import_resolution.py", "change_set.py", "run_store.py", "ast_parser.py", "tree_scope.py",
                "source_reader.py", "file_inventory.py",
                "semantic_index.py", "dependency_graph.py", "graph_algorithms.py", "snapshot_store.py", "json_snapshot.py",
                "semantic_store.py", "resolution.py", "store_graph.py", "store_graph_metrics.py",
                "store_consumers.py")]
    helpers += sorted((SCRIPT_DIR / "languages").rglob("*.py"))
    # Which files are read, and as what (`daodan.formats`), and which are secrets/env (`daodan.secrets`).
    formats_dir = SCRIPT_DIR.parent / "formats"
    secrets_dir = SCRIPT_DIR.parent / "secrets"
    helpers += [formats_dir / "__init__.py", formats_dir / "register.py", formats_dir / "detection.py",
                *sorted((formats_dir / "rules").rglob("*.py")),
                format_register.PATH, format_detection.RULES_PATH,
                secrets_dir / "__init__.py", secrets.PATH]
    for helper in helpers:
        if helper.is_file():
            try:
                rel = Path(os.path.relpath(helper, SCRIPT_DIR)).as_posix()
            except ValueError:  # Windows: monkeypatched file on another drive (e.g. %TEMP% on C:, repo on D:)
                rel = helper.resolve().as_posix()
            digest.update(rel.encode("utf-8") + b"\0")
            digest.update(helper.read_bytes())
            digest.update(b"\0")
    # Which files are collected. Who asks for one, and for which technology, changes nothing of a snapshot.
    digest.update("\0".join(sorted(format_register.CRITERIA)).encode("utf-8"))
    versions = {}
    for package in PARSER_PACKAGES:
        try:
            versions[package] = metadata.version(package)
        except metadata.PackageNotFoundError:
            versions[package] = None
    # Only the stdlib `ast` grammar varies with Python, and only by minor
    # version. A patch release or a separate runtime environment of the same
    # minor (the MCP server's) parses identically.
    digest.update(json.dumps({"python": list(sys.version_info[:2]), "packages": versions},
                             sort_keys=True).encode("utf-8"))
    return digest.hexdigest()


def grammar_gaps(profiles) -> dict[str, str]:
    """The grammars that were not available for these parser profiles, with the reason: a snapshot's
    declared parsing gaps."""
    return dict(sorted((profile["grammar"], profile["reason"]) for profile in profiles
                       if isinstance(profile, dict) and profile.get("backend") == "unavailable"))


def _versions(language) -> dict:
    """A grammar's ABI and semantic version, as the pack states them."""
    found = {}
    for attribute in ("abi_version", "semantic_version"):
        value = getattr(language, attribute, None)
        if value is not None:
            found[attribute] = list(value) if isinstance(value, tuple) else value
    return found


def _grammar_status(name: str) -> dict:
    """Grammar availability and version for an auxiliary tree-sitter grammar."""
    from daodan.core.languages._treesitter import get_parser, load_failure
    loaded = get_parser(name)
    return {"grammar": name, **(_versions(loaded[1]) if loaded else {
        "reason": load_failure(name) or "no tree-sitter grammar installed"})}


_UNSET = object()


def parser_profile(path: Path, language: str | None = _UNSET) -> dict:
    """Effective backend for this file, without reading its source bytes.

    An explicit `language=None` (e.g. disambiguated Objective-C `.h`, Qt XML `.ts`, or an unplanned file) is respected
    as `file-level` rather than overwritten by suffix lookup."""
    if language is _UNSET:
        language = SUPPORTED_EXTENSIONS.get(path.suffix.lower())
    if language in {"java", "javascript", "typescript", "rust", "go", "kotlin", "csharp", "vue", "svelte", "astro", "c", "cpp"}:
        from daodan.core.languages._treesitter import get_parser
        grammar = "tsx" if path.suffix.lower() == ".tsx" else ("typescript" if language in {"vue", "svelte", "astro"} else language)
        loaded = get_parser(grammar)
        if not loaded:
            # A declared gap, never a weaker reading: the reason is part of the profile, so the file is read
            # again once its grammar is there.
            from daodan.core.languages._treesitter import load_failure
            return {"language": language, "backend": "unavailable", "grammar": grammar,
                    "reason": load_failure(grammar) or "no tree-sitter grammar installed"}
        profile = {"language": language, "backend": "tree-sitter", "grammar": grammar, **_versions(loaded[1])}
        if language in {"vue", "svelte", "astro"}:  # the SFC's markup/template and JS script grammars (`languages/sfc.py`)
            profile["template"] = _grammar_status(language)
            profile["javascript"] = _grammar_status("javascript")
            profile["html"] = _grammar_status("html")
        return profile
    if language == "markup":
        return {"language": language, "backend": BACKENDS[language], "html": _grammar_status("html")}
    return {"language": language, "backend": BACKENDS.get(language, "file-level")}
