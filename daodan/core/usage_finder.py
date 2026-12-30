"""Find usages from the snapshot's references and imports.

Only a parser supplies the kind of usage. A literal search, standalone or on a
file without semantic data, reports text matches with lexical precision.
"""
from __future__ import annotations

import functools
import ntpath
import os
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

__all__ = [
    "UsageLocation",
    "UsageResult",
    "find_usages_with_grep",
    "find_importing_modules",
    "find_all_usages",
    "find_all_usages_batch",
    "is_excluded",
    "SOURCE_EXTENSIONS",
    "MARKUP_EXTENSIONS",
    "SEARCH_EXTENSIONS",
]

# Constants
MAX_FILE_SIZE_BYTES: int = 10 * 1024 * 1024
SUBPROCESS_TIMEOUT_SECONDS: int = 30

# Single source of truth for the languages package; no longer maintained
# separately here. Re-exported so callers that imported it from this module
# keep working.
from daodan.core.languages import SUPPORTED_EXTENSIONS as _SUPPORTED_EXTENSIONS_MAP
from daodan.core.tree_scope import Perimeter, program

SOURCE_EXTENSIONS: tuple[str, ...] = tuple(_SUPPORTED_EXTENSIONS_MAP.keys())

# Where a symbol is used without being imported: markup applies a CSS class
# (`class="dark-ambient-glow"`), so a usage search reads these too. They are not
# source files: nothing parses them, and analyze_file refuses them.
MARKUP_EXTENSIONS: tuple[str, ...] = (".vue", ".svelte", ".html", ".htm")
SEARCH_EXTENSIONS: tuple[str, ...] = SOURCE_EXTENSIONS + MARKUP_EXTENSIONS

ROOT_MANIFESTS = {"python": ("pyproject.toml",), "npm": ("package.json",), "maven": ("pom.xml",),
                  "gradle": ("build.gradle", "build.gradle.kts")}  # the nearest folder with one is the project
PROJECT_FILES = {**ROOT_MANIFESTS, None: tuple(f"*{suffix}" for suffix in SEARCH_EXTENSIONS)}

DEFAULT_EXCLUDES = (
    "__pycache__",
    ".venv", "venv", ".tox",
    ".git",
    "node_modules",
    ".mypy_cache",
    ".pytest_cache",
    "target", "build", "dist", "out",
    "*.pyc", "*.class",
)


def is_excluded(path: Path, patterns: tuple[str, ...] | list[str]) -> bool:
    """
    Match exclude patterns against whole path segments, not substrings.

    A bare pattern ("out", "build") excludes a path only when it is one of the
    directory or file names, so `src/checkout.py`, `app/layout.ts`, and
    `docs/about/` survive. A leading-`*` pattern ("*.pyc") matches the file
    name's suffix.
    """
    parts = path.parts
    for pattern in patterns:
        if pattern.startswith("*"):
            if path.name.endswith(pattern[1:]):
                return True
        elif pattern in parts:
            return True
    return False


def validate_symbol(symbol: str) -> str:
    """
    Accept identifiers that are valid across the supported languages.

    Python/Java/JS/TS identifiers are `[A-Za-z_][A-Za-z0-9_]*` with optional
    dotted qualifiers; SQL allows dotted (schema.table) and quoted names but
    we restrict here to unquoted identifiers for safety. A hyphen is accepted
    after the first character, because a CSS class name (`dark-ambient-glow`)
    is the symbol a stylesheet exports; a leading hyphen stays refused, since
    grep would read it as an option.
    """
    if not re.fullmatch(r"[A-Za-z_$][A-Za-z0-9_.$-]*", symbol):
        raise ValueError(
            f"Invalid symbol name: {symbol!r}. Must be a valid identifier."
        )
    return symbol


@dataclass
class UsageLocation:
    file_path: str
    line_number: int
    line_content: str
    usage_type: str = "reference"
    precision: str = "lexical-candidate"
    column: int | None = None
    end_line: int | None = None
    end_column: int | None = None
    span: list[int] | None = None
    caller: str | None = None
    target_id: str | None = None
    reason: str | None = None


@dataclass
class UsageResult:
    symbol: str
    source_file: str
    usages: list[UsageLocation]
    importing_modules: list[str]
    resolved_count: int = 0
    ast_candidate_count: int = 0
    lexical_candidate_count: int = 0
    precision: str = "lexical"
    coverage: dict = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)
    total_count: int = 0
    truncated: bool = False
    limit: int | None = None


def _searchable_files(search_path: Path, excludes: list[str]) -> list[Path]:
    """Select files before any backend reads source, including its fallbacks."""
    from daodan.core.snapshot import iter_files

    base = search_path.resolve() if search_path.is_dir() else search_path.resolve().parent
    return [path for path in iter_files(search_path)
            if path.suffix.lower() in SEARCH_EXTENSIONS
            and path.resolve().is_relative_to(base) and not is_excluded(path, excludes)]


def _search_output(tool: str, symbols: list[str], files: list[Path]) -> str | None:
    """Search bounded file arguments in batches below Windows' argv limit, with the `tool` (`rg` or `grep`) a
    folder of the PATH holds: never its name alone, which Windows looks for in the working directory, the analyzed
    project, first. None without it."""
    found = program(tool)
    if found is None:
        return None
    outputs = []
    batches: list[list[str]] = [[]]
    length = 0
    for path in files:
        value = str(path)
        if length + len(value) > 16000 and batches[-1]:
            batches.append([])
            length = 0
        batches[-1].append(value)
        length += len(value) + 3
    for batch in batches:
        if not batch:
            continue
        command = [found, "-n", "--with-filename", "-F"] if tool == "rg" else [found, "-nH", "-F"]
        for symbol in symbols:
            command += ["-e", symbol]
        command += ["--", *batch]
        try:
            result = subprocess.run(command, capture_output=True, text=True,
                                    timeout=SUBPROCESS_TIMEOUT_SECONDS)
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return None
        if result.returncode not in (0, 1):
            return None
        outputs.append(result.stdout)
    return "\n".join(outputs)


def find_usages_with_grep(
    symbol: str,
    search_paths: list[Path],
    exclude_patterns: list[str] | None = None,
) -> list[UsageLocation]:
    """
    Find usages of a symbol using ripgrep, falling back to grep, then to a
    pure-Python search.
    """
    symbol = validate_symbol(symbol)
    excludes = list(exclude_patterns or DEFAULT_EXCLUDES)
    usages: list[UsageLocation] = []

    for search_path in search_paths:
        if not search_path.exists():
            continue
        # Select the perimeter before a backend reads bytes. Filtering only
        # its output would still let it read ignored or hidden source files.
        perimeter = Perimeter(search_path)
        usages.extend(
            usage for usage in _search_one_path(symbol, search_path, excludes)
            if perimeter.covers(Path(usage.file_path))
        )

    return usages


def _search_one_path(symbol: str, search_path: Path, excludes: list[str]) -> list[UsageLocation]:
    """One search path, through the first backend that answers."""
    found: list[UsageLocation] = []

    files = _searchable_files(search_path, excludes)
    for tool in ("rg", "grep"):
        output = _search_output(tool, [symbol], files)
        if output is not None:
            _absorb_grep_lines(output, found)
            return found

    for path in files:
        try:
            if path.stat().st_size <= MAX_FILE_SIZE_BYTES:
                text = path.read_text(encoding="utf-8", errors="ignore")
                found.extend(_text_matches(path, text.splitlines(), symbol))
        except OSError:
            continue
    return found


def _split_grep_line(line: str) -> tuple[str, str, str] | None:
    """
    Split one `path:line:content` record from grep/ripgrep output.

    A Windows absolute path starts with its own colon (`C:\\src\\a.py`), so the
    drive prefix is held back before splitting; otherwise every absolute-path
    search parses the drive letter as the file name and the rest as a line
    number, and silently yields zero results.
    """
    drive, line = ntpath.splitdrive(line)
    parts = line.split(":", 2)
    if len(parts) < 3:
        return None
    return drive + parts[0], parts[1], parts[2]


def _absorb_grep_lines(stdout: str, sink: list[UsageLocation]) -> None:
    if not stdout:
        return
    for line in stdout.strip().split("\n"):
        if not line:
            continue
        parsed = _split_grep_line(line.rstrip("\r"))
        if parsed is None:
            continue
        file_path, line_no, raw_content = parsed
        try:
            line_num = int(line_no)
        except ValueError:
            continue
        sink.append(UsageLocation(file_path, line_num, raw_content.strip()))


def _text_matches(path: Path, lines: list[str], symbol: str, reason: str | None = None):
    """Literal matches have no evidence of a particular syntactic role."""
    for number, line in enumerate(lines, 1):
        if symbol in line:
            yield UsageLocation(str(path), number, line.strip(), reason=reason)


def find_importing_modules(symbol: str, source_module: str, search_paths: list[Path]) -> list[str]:
    """Look up the written module, resolving local exports in the same graph as batch queries."""
    from daodan.core.store_consumers import _module_targets, temporary_snapshot

    importing = {}
    for search_path in search_paths:
        if not search_path.exists():
            continue
        with temporary_snapshot(search_path) as store:
            root = Path(store["root"])
            base = search_path.resolve().parent
            exports = {}
            for rel, entry in store.iter_file_headers_only():
                path = root / rel
                if source_module not in entry.get("imports", ()):
                    continue
                targets = _module_targets(store.connection, rel).get(source_module, ())
                if targets:
                    for target in targets:
                        if target not in exports:
                            exports[target] = _exported_names([symbol], store.iter_records("exports", path=target))
                    importers = [(rel, {source_module: targets})]
                    matched = any(pair for target in targets
                                  for pair in _importing_symbols(store, target, exports[target], importers))
                else:
                    # External modules have no local export table. Only use the declared source names.
                    matched = any(_bound_symbols(b, {symbol: {symbol}}, path.suffix.lower())
                                  for b in entry.get("import_bindings", ()) if b["module"] == source_module)
                if matched:
                    importing[path.relative_to(base).as_posix()] = None
    return list(importing)


@functools.lru_cache(maxsize=4096)
def _resolved(path_str: str) -> str:
    """Resolved, case-normalized path string. Cached: called per usage hit."""
    try:
        resolved = Path(path_str).resolve()
    except OSError:
        resolved = Path(path_str).absolute()
    return os.path.normcase(str(resolved))


def _is_same_file(candidate: str, source_file: Path) -> bool:
    return _resolved(candidate) == _resolved(str(source_file))


def _project_root(source_file: Path) -> Path:
    markers = (*(name for names in ROOT_MANIFESTS.values() for name in names), ".git")
    return next((folder for folder in source_file.parents[:-1] if any((folder / name).exists() for name in markers)),
                source_file.parent)


def find_all_usages(
    symbol: str,
    source_file: Path,
    project_root: Path | None = None,
) -> UsageResult:
    """Find all usages of a symbol from a source file in the project."""
    symbol = validate_symbol(symbol)
    return find_all_usages_batch([symbol], source_file, project_root)[symbol]


def _exported_names(symbols, exports):
    names = {symbol: set() for symbol in symbols}
    for exported in exports:
        if not exported.get("module") and exported.get("local") in names:
            names[exported["local"]].add(exported["exported"])
    return {symbol: public or {symbol} for symbol, public in names.items()}


def _import_matches(path, imported, exported_names, lines=()):
    start, column, end, end_column = imported["span"]
    content = lines[start - 1].strip() if start <= len(lines) else ""
    for symbol, names in exported_names.items():
        if (imported["mode"] == "namespace"
                or (imported["mode"] == "named" and imported["imported"] in names)
                or (imported["mode"] == "default" and "default" in names)):
            yield symbol, UsageLocation(str(path), start, content, "import", "ast-candidate",
                                        column, end, end_column, imported["span"], reason="import-binding-not-call")


def _bound_symbols(binding, exported_names, suffix, default_export=None):
    """Match exported names. A default import's local alias is not an exported name."""
    names = list(binding.get("names", ()))
    alias = binding.get("default_import")
    if alias in names:
        names.remove(alias)
    if binding.get("wildcard", "*" in names) or (not binding.get("from") and suffix != ".rs"):
        return exported_names.keys()
    if alias:
        names.append("default")
    return [symbol for symbol, exported in exported_names.items()
            if not exported.isdisjoint(names) or (symbol == default_export and "default" in names)]


def _importing_symbols(manifest, source_key, exported_names, importers):
    """Match bindings against resolved module targets, one importer's header at a time."""
    from daodan.core.snapshot import _python_module_candidates
    from daodan.core.snapshot_store import file_headers

    files = file_headers(manifest)
    root = Path(manifest["root"])
    source = (root / source_key).resolve()
    target = root / (manifest.get("target") or ".")
    default_export = files[source_key].get("default_export")
    for rel, modules in importers:
        suffix = Path(rel).suffix.lower()
        for binding in files[rel].get("import_bindings", ()):
            module = binding["module"]
            if source_key not in modules.get(module, ()):
                continue
            matched = _bound_symbols(binding, exported_names, suffix, default_export)
            if suffix == ".py" and binding.get("from"):
                # A module imported from its package exposes its own exports.
                candidates = _python_module_candidates(module, (root / rel).parent, target)
                if any(source == Path(candidate.rstrip("/") + "/" + name + ending).resolve()
                       for candidate in candidates for name in binding["names"] if name != "*"
                       for ending in (".py", "/__init__.py")):
                    matched = exported_names.keys()
            for symbol in matched:
                if suffix in (".java", ".rs") and binding.get("from") and symbol in binding["names"]:
                    qualified = module + ("." if suffix == ".java" else "::") + symbol
                    if qualified in modules and source_key not in modules[qualified]:
                        continue
                yield symbol, rel


def find_all_usages_batch(
    symbols: list[str],
    source_file: Path,
    project_root: Path | None = None,
    *, manifest: dict | None = None, source_observations: dict | None = None,
    semantic_index: dict | None = None, limit: int | None = None,
) -> dict[str, UsageResult]:
    """
    Inspect every AST reference, including renamed calls absent from text search.
    Unsupported files retain explicitly lexical candidates from verified cached
    reads. Static bindings, unresolved AST candidates and lexical matches have
    separate counts. None of these claims runtime execution.
    """
    if limit is not None and (type(limit) is not int or limit < 1):
        raise ValueError("limit must be a positive integer or None")
    valid_symbols: list[str] = []
    seen_sym: set[str] = set()
    for sym in symbols:
        try:
            validated = validate_symbol(sym)
        except ValueError:
            continue
        if validated not in seen_sym:
            seen_sym.add(validated)
            valid_symbols.append(validated)

    if not valid_symbols:
        return {}

    from contextlib import ExitStack
    from daodan.core.snapshot_store import SnapshotStore
    from daodan.core.store_consumers import temporary_snapshot, consumer_reader, find_usages
    if manifest is None or isinstance(manifest, SnapshotStore):
        with ExitStack() as stack:
            fresh = manifest is None
            if fresh:
                project_root = project_root or _project_root(source_file)
                manifest = stack.enter_context(temporary_snapshot(project_root))
            db = stack.enter_context(consumer_reader(manifest, fresh=fresh, observations=source_observations))
            return find_usages(manifest, db, valid_symbols, source_file, Path(manifest["root"]),
                               limit=limit, observations=source_observations)
    from daodan.core.semantic_index import _index_reusable, build_semantic_index
    from daodan.core.semantic_store import READ

    # A prebuilt index is reusable within the same observed-source operation.
    # Without observations, validate live bytes once rather than trusting an
    # arbitrarily old in-memory index and its cached text.
    if not _index_reusable(semantic_index, manifest, source_observations):
        semantic_index = build_semantic_index(manifest,
                                              source_observations=source_observations)
    root = Path(manifest["root"])
    source_key = next((rel for rel in manifest["files"] if _is_same_file(str(root / rel), source_file)), None)
    text = semantic_index.get("_source_text", {})
    coverage = semantic_index["coverage"]
    lines = {rel: content.splitlines() for rel, content in text.items()}
    searched = {rel for rel in text if Path(rel).suffix.lower() in SEARCH_EXTENSIONS
                and not _is_same_file(str(root / rel), source_file)}
    by_symbol: dict[str, list[UsageLocation]] = {s: [] for s in valid_symbols}
    declarations = semantic_index["declarations"]
    target_ids = {symbol: {identity for identity, item in declarations.items()
                          if item["file"] == source_key and item["name"] == symbol
                          and item["kind"] in {"function", "class"}}
                  for symbol in valid_symbols}
    exports = manifest["files"][source_key]["semantic"]["exports"] if coverage.get(source_key, {}).get("status") in READ else ()
    exported_names = _exported_names(valid_symbols, exports)
    for reference in semantic_index["references"]:
        rel = reference["file"]
        if rel not in searched:
            continue
        for symbol in valid_symbols:
            resolved = reference["target_id"] in target_ids[symbol]
            if reference["resolution"] == "resolved" and not resolved:
                continue
            candidate = (not reference.get("known_unrelated") and reference["resolution"] != "resolved"
                         and ((source_key in reference.get("candidate_files", [])
                               and (reference.get("imported_name") in {symbol, "default"}
                                    or (reference["parts"] and reference["parts"][-1] == symbol)))
                              or any(source_key in item["files"]
                                     and (item["imported"] in {symbol, "default"}
                                          or (reference["parts"] and reference["parts"][-1] == symbol))
                                     for item in reference.get("candidate_bindings", []))
                              or (not reference.get("candidate_files") and reference["parts"]
                                  and reference["parts"][-1] == symbol)))
            if not resolved and not candidate:
                continue
            start_line, column, end_line, end_column = reference["span"]
            content = lines[rel][start_line - 1].strip() if start_line <= len(lines[rel]) else ""
            by_symbol[symbol].append(UsageLocation(
                file_path=str(root / rel), line_number=start_line, line_content=content,
                usage_type="call" if reference["kind"] == "call" else "reference",
                precision="resolved-static" if resolved else "ast-candidate", column=column,
                end_line=end_line, end_column=end_column, span=reference["span"], caller=reference["caller"],
                target_id=reference["target_id"], reason=reference["reason"]))
    for rel in sorted(searched):
        if coverage[rel]["status"] in READ:
            modules = semantic_index["_import_graph"].get(rel, {})
            for imported in manifest["files"][rel]["semantic"]["imports"]:
                if source_key not in modules.get(imported["module"], []):
                    continue
                for symbol, location in _import_matches(root / rel, imported, exported_names, lines[rel]):
                    by_symbol[symbol].append(location)
            continue
        for symbol in valid_symbols:
            by_symbol[symbol].extend(_text_matches(root / rel, lines[rel], symbol, coverage[rel].get("reason")))

    importing = {symbol: [] for symbol in valid_symbols}
    if source_key is not None:
        graph = semantic_index["_import_graph"]
        importers = ((rel, graph[rel]) for rel in sorted(searched)
                     if coverage[rel]["verified_source"] and rel in graph
                     and any(source_key in targets for targets in graph[rel].values()))
        for symbol, rel in _importing_symbols(manifest, source_key, exported_names, importers):
            if not importing[symbol] or importing[symbol][-1] != rel:
                importing[symbol].append(rel)

    ast_files = sum(coverage[rel]["status"] in READ for rel in searched)
    lexical_files = len(searched) - ast_files
    precision = "ast-and-lexical" if ast_files and lexical_files else "ast" if ast_files else "lexical"

    results = {
        sym: UsageResult(
            symbol=sym,
            source_file=str(source_file),
            usages=sorted(by_symbol[sym], key=lambda usage: (usage.file_path, usage.line_number, usage.column or 0)),
            importing_modules=importing[sym],
            resolved_count=sum(u.precision == "resolved-static" for u in by_symbol[sym]),
            ast_candidate_count=sum(u.precision == "ast-candidate" for u in by_symbol[sym]),
            lexical_candidate_count=sum(u.precision == "lexical-candidate" for u in by_symbol[sym]),
            precision=precision, coverage=coverage,
            notes=["Resolved static bindings, unresolved AST candidates and lexical matches are separate evidence.",
                   *semantic_index["notes"]],
        )
        for sym in valid_symbols
    }
    for result in results.values():
        result.total_count = len(result.usages)
        result.limit = limit
        result.truncated = limit is not None and result.total_count > limit
        if limit is not None:
            result.usages = result.usages[:limit]
    return results


if __name__ == "__main__":
    import json
    import sys

    if len(sys.argv) < 2:
        print("Usage: python usage_finder.py <symbol> [source_file]")
        sys.exit(1)

    symbol = sys.argv[1]
    source_file = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(".")
    project_root = Path(".")
    result = find_all_usages_batch([symbol], source_file, project_root, limit=20)[validate_symbol(symbol)]

    output = {
        "symbol": result.symbol,
        "source_file": result.source_file,
        "usage_count": result.total_count,
        "limit": result.limit,
        "truncated": result.truncated,
        "usage_count_meaning": "Total includes candidates; see the separate precision counts.",
        "precision": result.precision,
        "resolved_count": result.resolved_count,
        "ast_candidate_count": result.ast_candidate_count,
        "lexical_candidate_count": result.lexical_candidate_count,
        "usages": [
            {
                "file": u.file_path,
                "line": u.line_number,
                "type": u.usage_type,
                "content": u.line_content[:100],
                "precision": u.precision,
                "span": u.span,
                "caller": u.caller,
                "target_id": u.target_id,
                "reason": u.reason,
            }
            for u in result.usages[:20]
        ],
        "importing_modules": result.importing_modules[:20],
        "importing_modules_total": len(result.importing_modules),
        "truncated_sections": (["usages"] if result.truncated else [])
                              + (["importing_modules"] if len(result.importing_modules) > 20 else []),
        "coverage": {status: sum(item["status"] == status for item in result.coverage.values())
                     for status in sorted({item["status"] for item in result.coverage.values()})},
        "notes": result.notes,
    }
    print(json.dumps(output, separators=(",", ":")))
