"""
File Classification Module.

Classifies source files based on:
- Lines of code (computed by the language adapter from its syntax tree, so
  comment/docstring syntax is respected per language; unknown without a tree)
- Number of dependencies (the imports of the file's parse; unknown without one)
- Critical patterns (security, authentication, sensitive data) - keyword
  patterns are language-agnostic
- Complexity indicators (state machines, async patterns, concurrency
  primitives) - extended with multi-language keywords

Supported languages: Python, Java, JavaScript, TypeScript, SQL, PL/SQL, Rust, CSS
(incl. SCSS and LESS).

Known limitation: the critical and complexity patterns are matched against raw
file content, so hits inside comments and string literals count the same as
hits in code. A file that only *documents* authentication still classifies as
CRITICAL. This is deliberate. The classification decides how much scrutiny a
file gets, where over-flagging is cheap and under-flagging is not, and
per-language lexing to strip comments and strings would cost far more than the
false positives are worth.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from daodan.core.languages import detect_language, get_adapter
from daodan.core.languages.base import ParseResult

__all__ = [
    "Classification",
    "ClassificationResult",
    "classify_file",
    "classify_from_content",
    "classify_directory",
    "compute_fan_in",
    "shown",
]

# Classification thresholds (tunable). The dependency threshold used to be 5,
# which is fewer imports than an ordinary module carries: it flagged a third of
# a small stdlib tool as high-complexity on import count alone. A file earns
# the label for what it does, not for how many names it pulls in.
HIGH_LOC_THRESHOLD: int = 300
HIGH_DEPS_THRESHOLD: int = 12
HIGH_COMPLEXITY_PATTERN_THRESHOLD: int = 3
UTILITY_LOC_MAX: int = 100
UTILITY_DEPS_MAX: int = 3
CRITICAL_PATTERN_MIN: int = 3


class Classification(Enum):
    CRITICAL = "critical"
    HIGH_COMPLEXITY = "high-complexity"
    STANDARD = "standard"
    UTILITY = "utility"


@dataclass
class ClassificationResult:
    classification: Classification
    lines_of_code: int | None  # None: unknown, no tree of the whole file
    num_dependencies: int | None  # None: unknown, the file has no parse
    critical_patterns_found: list[str]
    complexity_indicators: list[str]
    verification_required: bool
    reasoning: str
    language: str | None = None
    imported_by_count: int = 0


# Critical patterns (security, authentication, sensitive data). These are
# keyword-based and language-agnostic.
#
# The second element marks a pattern as "primary": strong enough on its own to
# classify the file as CRITICAL, where non-primary patterns only do so once
# CRITICAL_PATTERN_MIN of them match together. Both lists are derived from this
# one spec because classify_from_content tests membership by comparing the
# regex strings, so a second hand-written copy of a primary pattern would stop
# matching the moment either copy was edited.
_CRITICAL_PATTERN_SPEC: tuple[tuple[str, bool], ...] = (
    # auth, authentication, authorize, authenticate. The negative lookahead
    # keeps "author" out: with a bare \bauth, every module with an author
    # line or an "authored_by" field classified as security-critical, which
    # made the triage flag most of a build tool.
    (r"\bauth(?!or)", True),
    (r"\btoken\b", False),
    (r"\bjwt\b", False),
    (r"\bsecret\b", True),
    (r"\bcredential", True),
    (r"\bpassword\b", False),
    (r"\bpermission", False),
    (r"\baccess.?control", False),
    (r"\bencrypt", True),
    (r"\bdecrypt", False),
    (r"\bprivate.?key", False),
    (r"\bapi.?key", False),
    (r"\bsession\b", False),
    (r"\boauth", False),
    (r"\bsecurity", False),
    # SQL injection / sensitive SQL
    (r"\bsql.?injection\b", False),
    (r"\bgrant\s+(?:all|select|insert|update|delete|execute)\b", True),
    (r"\brevoke\s+(?:all|select|insert|update|delete|execute)\b", True),
    (r"\bcreate\s+user\b", True),
    (r"\balter\s+user\b", True),
    (r"\bidentified\s+by\b", True),
)

CRITICAL_PATTERNS: list[str] = [pattern for pattern, _ in _CRITICAL_PATTERN_SPEC]

PRIMARY_CRITICAL_PATTERNS: frozenset[str] = frozenset(
    pattern for pattern, is_primary in _CRITICAL_PATTERN_SPEC if is_primary
)

# Complexity indicators. Common across languages, plus per-language extras.
COMPLEXITY_PATTERNS_BASE: list[str] = [
    r"\basync\b",
    r"\bawait\b",
    r"\bstate\b.*\bmachine\b",
    r"\bfsm\b",
    r"\btransition\b",
    r"\bcircuit.?breaker\b",
    r"\bretry\b",
    r"\bbackoff\b",
    r"\block\b",
    r"\bsemaphore\b",
    r"\bmutex\b",
    r"\bthread\b",
    r"\bqueue\b",
    r"\bcallback\b",
    r"\bevent.?loop\b",
    r"\bprocess\b",
]

# Per-language complexity additions.
COMPLEXITY_PATTERNS_PER_LANG: dict[str, list[str]] = {
    "python": [
        r"\basync\s+def\b",
        r"\basyncio\b",
        r"\bcoroutine\b",
        r"\bthreading\.",
        r"\bmultiprocessing\.",
    ],
    "java": [
        r"\bsynchronized\b",
        r"\bvolatile\b",
        r"\bExecutorService\b",
        r"\bCompletableFuture\b",
        r"\bAtomicReference\b",
        r"\bReentrantLock\b",
        r"\bForkJoinPool\b",
        r"\bThreadLocal\b",
    ],
    "javascript": [
        r"\bPromise\.(?:all|race|allSettled|any)\b",
        r"\bWorker\b",
        r"\bworker_threads\b",
        r"\bMutationObserver\b",
        r"\bAbortController\b",
    ],
    "typescript": [
        r"\bPromise\.(?:all|race|allSettled|any)\b",
        r"\bWorker\b",
        r"\bworker_threads\b",
        r"\bAbortController\b",
        r"\bdiscriminated\s+union\b",
    ],
    "sql": [
        r"\bMERGE\s+INTO\b",
        r"\bWINDOW\s+\w+\s+AS\b",
        r"\bRECURSIVE\b",
        r"\bWITH\s+\w+\s+AS\s+\(",  # CTE
        r"\bOVER\s*\(",
        r"\bSAVEPOINT\b",
        r"\bTRANSACTION\b",
        r"\bDEADLOCK\b",
    ],
    "plsql": [
        r"\bPRAGMA\s+AUTONOMOUS\b",
        r"\bPRAGMA\s+SERIALLY_REUSABLE\b",
        r"\bDBMS_SCHEDULER\b",
        r"\bDBMS_JOB\b",
        r"\bDBMS_LOCK\b",
        r"\bDBMS_PIPE\b",
        r"\bFORALL\b",
        r"\bBULK\s+COLLECT\b",
        r"\bAUTHID\s+CURRENT_USER\b",
    ],
    "rust": [
        r"\basync\s+fn\b",
        r"\bawait\b",
        r"\bunsafe\b",
        r"\bArc<",
        r"\bMutex<",
        r"\bRwLock<",
        r"\bRefCell<",
        r"\bCell<",
        r"\btokio::spawn\b",
        r"\bstd::thread::spawn\b",
        r"\bmpsc::channel\b",
        r"\boneshot::channel\b",
        r"\bbroadcast::channel\b",
        r"\bBox<dyn\s+Future",
        r"\bPin<",
        r"\bSend\s*\+\s*Sync\b",
    ],
    "go": [
        r"\bgo\s+(?:func\b|\w+\()",
        r"\bchan\b",
        r"\bselect\s*\{",
        r"\bsync\.(?:Mutex|RWMutex|WaitGroup|Once|Pool|Map)\b",
        r"\bsync/atomic\b",
        r"\bcontext\.With(?:Cancel|Timeout|Deadline)\b",
        r"\berrgroup\.",
    ],
    "kotlin": [
        r"\bsuspend\s+fun\b",
        r"\bCoroutineScope\b",
        r"\bDispatchers\.",
        r"\bMutex\b",
        r"\bStateFlow\b",
        r"\bSharedFlow\b",
    ],
    "csharp": [
        r"\basync\s+Task\b",
        r"\bawait\b",
        r"\bSemaphoreSlim\b",
        r"\block\s*\(",
        r"\bInterlocked\.",
        r"\bCancellationToken\b",
    ],
    "vue": [
        r"\bPromise\.(?:all|race|allSettled|any)\b",
        r"\bwatchEffect\b",
        r"\bonMounted\b",
    ],
    "svelte": [
        r"\bPromise\.(?:all|race|allSettled|any)\b",
        r"\bonMount\b",
    ],
}
# An Astro file's script is TypeScript (`languages/sfc.py`).
COMPLEXITY_PATTERNS_PER_LANG["astro"] = COMPLEXITY_PATTERNS_PER_LANG["typescript"]


def shown(count: int | None) -> str:
    """A count as text: `unknown` for None."""
    return "unknown" if count is None else str(count)


def find_patterns(content: str, patterns: list[str]) -> list[str]:
    """Return the regex patterns that match in the content."""
    found: list[str] = []
    for pat in patterns:
        if re.search(pat, content, re.IGNORECASE):
            found.append(pat)
    return found


def _complexity_patterns_for(language: str | None) -> list[str]:
    base = list(COMPLEXITY_PATTERNS_BASE)
    if language and language in COMPLEXITY_PATTERNS_PER_LANG:
        base.extend(COMPLEXITY_PATTERNS_PER_LANG[language])
    return base


def classify_file(
    file_path: Path,
    fan_in: int = 0,
    *,
    imported_by_count: int | None = None,
    parse_result: ParseResult | None = None,
) -> ClassificationResult:
    """Classify a source file (Python/Java/JS/TS/SQL/PL-SQL)."""
    content = file_path.read_text(encoding="utf-8")
    return classify_from_content(
        content, str(file_path), fan_in=fan_in,
        imported_by_count=imported_by_count, parse_result=parse_result,
    )


def compute_fan_in(
    target_dir: Path, perimeter=None, *, manifest=None, parse_results=None, graph=None,
) -> dict[str, int]:
    """Count distinct importing files in the target's resolved internal graph.

    Paths are relative to the manifest root. A supplied manifest avoids a second
    inventory; parse_results binds already-read source to its existing parse.
    """
    from daodan.core.snapshot import module_targets
    from daodan.core.snapshot_store import SnapshotStore
    from contextlib import ExitStack
    from daodan.core.store_consumers import temporary_snapshot, consumer_reader, fan_in as store_fan_in

    if manifest is None or isinstance(manifest, SnapshotStore):
        with ExitStack() as stack:
            fresh = manifest is None
            if fresh:
                manifest = stack.enter_context(temporary_snapshot(Path(target_dir), parse_results=parse_results))
            db = stack.enter_context(consumer_reader(manifest, fresh=fresh))
            return store_fan_in(manifest, db, perimeter)
    root = Path(manifest["root"])
    allowed = {
        rel for rel in manifest["files"]
        if perimeter is None or perimeter.covers(root / rel)
    }
    counts = {rel: 0 for rel in sorted(allowed)}
    targets_by_file = module_targets(manifest) if graph is None else graph
    for importer, targets in targets_by_file.items():
        if importer not in allowed:
            continue
        for target in set(targets):
            if target in allowed and target != importer:
                counts[target] += 1
    return counts


def classify_directory(target_dir: Path, perimeter=None) -> dict[str, ClassificationResult]:
    """Classify source files using one shared internal dependency graph."""
    from daodan.core.store_consumers import temporary_snapshot, consumer_reader, fan_in as store_fan_in
    from types import SimpleNamespace

    with temporary_snapshot(Path(target_dir)) as manifest, consumer_reader(manifest, fresh=True) as db:
        counts = store_fan_in(manifest, db, perimeter)
        root = Path(manifest["root"])
        results = {}
        for rel, entry in manifest.iter_files(semantic=False):
            if rel in counts and entry.get("language") is not None:
                results[rel] = classify_file(root / rel, imported_by_count=counts[rel],
                                            parse_result=SimpleNamespace(imports=entry.get("imports", [])))
        return results


HIGH_FAN_IN_THRESHOLD: int = 8
CRITICAL_FAN_IN_THRESHOLD: int = 15


def classify_from_content(
    content: str,
    file_name: str = "",
    fan_in: int = 0,
    *,
    imported_by_count: int | None = None,
    parse_result: ParseResult | None = None,
) -> ClassificationResult:
    """
    Classify based on a content string. The file name's extension is used to
    pick a language adapter; falls back to a Python-like accounting if the
    extension isn't recognized.
    """
    fan_in = max(0, imported_by_count if imported_by_count is not None else fan_in)
    language = detect_language(Path(file_name), content) if file_name else None
    if language is not None:
        adapter = get_adapter(language)
        # Which only the file name gives: the stylesheet's `//` by dialect, TypeScript's JSX.
        path_argument = (file_name,) if language in ("css", "typescript") else ()
        counted_loc = adapter.strip_comments_and_blanks(content, *path_argument)
        counted_deps = len(parse_result.imports) if parse_result is not None else None
    else:
        # Generic fallback: count non-empty lines, no import detection.
        counted_loc = sum(1 for line in content.splitlines() if line.strip())
        counted_deps = 0
    # An unknown count is 0 in the thresholds below, and the reasoning says so.
    loc, num_deps = counted_loc or 0, counted_deps or 0

    critical_found = find_patterns(content, CRITICAL_PATTERNS)
    complexity_found = find_patterns(content, _complexity_patterns_for(language))

    reasoning: list[str] = []

    if critical_found:
        has_primary = any(p in PRIMARY_CRITICAL_PATTERNS for p in critical_found)
        if len(critical_found) >= CRITICAL_PATTERN_MIN or has_primary:
            classification = Classification.CRITICAL
            reasoning.append(f"Critical patterns found: {len(critical_found)} matches")
        else:
            classification = Classification.HIGH_COMPLEXITY
            reasoning.append(f"Some critical patterns: {len(critical_found)}")
        if fan_in >= HIGH_FAN_IN_THRESHOLD:
            reasoning.append(f"High fan-in: {fan_in} importers")
    elif fan_in >= CRITICAL_FAN_IN_THRESHOLD:
        classification = Classification.CRITICAL
        reasoning.append(f"Architectural hub (fan-in: {fan_in} importers)")
    elif (
        loc > HIGH_LOC_THRESHOLD
        or num_deps > HIGH_DEPS_THRESHOLD
        or len(complexity_found) >= HIGH_COMPLEXITY_PATTERN_THRESHOLD
        or fan_in >= HIGH_FAN_IN_THRESHOLD
    ):
        classification = Classification.HIGH_COMPLEXITY
        if loc > HIGH_LOC_THRESHOLD:
            reasoning.append(f"High LOC: {loc}")
        if num_deps > HIGH_DEPS_THRESHOLD:
            reasoning.append(f"Many dependencies: {num_deps}")
        if len(complexity_found) >= HIGH_COMPLEXITY_PATTERN_THRESHOLD:
            reasoning.append(f"Complexity patterns: {len(complexity_found)}")
        if fan_in >= HIGH_FAN_IN_THRESHOLD:
            reasoning.append(f"High fan-in: {fan_in} importers")
    elif (None not in (counted_loc, counted_deps) and loc < UTILITY_LOC_MAX and num_deps <= UTILITY_DEPS_MAX
          and not complexity_found and fan_in <= UTILITY_DEPS_MAX):  # a size nobody counted is no small file
        classification = Classification.UTILITY
        reasoning.append("Small file with few dependencies")
    else:
        classification = Classification.STANDARD
        reasoning.append("Standard business logic")

    if counted_loc is None:
        reasoning.append("Lines of code unknown (no tree of the whole file): counted as 0")
    if counted_deps is None:
        reasoning.append("Dependencies unknown (the file has no parse): counted as 0")

    verification_required = classification in (
        Classification.CRITICAL,
        Classification.HIGH_COMPLEXITY,
    )

    return ClassificationResult(
        classification=classification,
        lines_of_code=counted_loc,
        num_dependencies=counted_deps,
        critical_patterns_found=critical_found,
        complexity_indicators=complexity_found,
        verification_required=verification_required,
        reasoning="; ".join(reasoning),
        language=language,
        imported_by_count=fan_in,
    )


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python classifier.py <file_path>")
        sys.exit(1)

    target = Path(sys.argv[1])
    if not target.exists():
        print(f"File not found: {target}")
        sys.exit(2)

    result = classify_file(target)
    print(f"File: {target}")
    print(f"Language: {result.language or 'unknown'}")
    print(f"Classification: {result.classification.value}")
    print(f"LOC: {shown(result.lines_of_code)}")
    print(f"Dependencies: {shown(result.num_dependencies)}")
    print(f"Critical patterns: {len(result.critical_patterns_found)}")
    print(f"Complexity indicators: {len(result.complexity_indicators)}")
    print(f"Verification required: {result.verification_required}")
    print(f"Reasoning: {result.reasoning}")
