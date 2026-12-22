"""Compute a review roster from measured signals, so the model never chooses its own rigor.

The first live run of the task cycle (2026-10-19) dispatched seven reviewers, a
security auditor and a Git-history pass among them, for a change inside one
function: 40 minutes and 30.90 USD. The method said "proportionate to risk"
and the model, reading it, did everything. This helper turns that sentence into
data: it reads a diff and, when available, the Codebase Map's impact packet,
decides the rigor and the roster, and writes them so the protocol can refuse a
dispatch the roster does not contain.

Two shapes, four kinds:

- ``light``: the review before each commit, and of a decision record or a plan
  inside the cycle. Project tools, then one reviewer: the generalist for code,
  the premise auditor's claim check for a plan, a specification or a document.
- ``branch``: the review before a merge. The rigor is ``quick``, ``standard`` or
  ``deep``. The model reads the request and passes it (``--rigor``); this helper
  matches no words. ``deep`` is also forced by a changed public interface, a
  sensitive path, a changed manifest or many callers, and nothing lowers it. A plan,
  a specification or a document gets its kind's fixed set.

Beside the roster, ``support`` names the roles the procedure itself dispatches:
the verification lenses. The protocol accepts a delivery bound to a review only
from roster and support.

Signals come from three sources, all mechanical: ``git diff --numstat`` and the
unified diff of the candidate, the impact packet of ``snapshot.py edit-impact``
when a map exists, and path patterns. A missing map is recorded as a gap and
never raises or lowers the rigor by itself.

The optional dependency comparison reads two local maps. Thresholds live in one place at the top and are tuned
on probes; every change to them is recorded with the probe that motivated it.

Usage:

    python review_roster.py compute --shape light|branch [--kind changeset|plan|spec|doc]
        --diff DIFF.patch [--numstat NUMSTAT.txt] [--impact IMPACT.json] [--context CONTEXT.json]
        [--technologies TECHNOLOGIES.json --files FILES.json] [--dependency-maps BASE CANDIDATE] [--passive-map CANDIDATE] [--deeper]
        [--id REVIEW_ID --stage STAGE] --out ROSTER.json
    python review_roster.py check --roster PREPARED-REVIEW.json --dispatch DISPATCH.json
"""

from __future__ import annotations

import argparse
import functools
import json
import re
import sqlite3
import sys
from pathlib import Path

from daodan.core import review_dependencies, review_diff
from daodan.core.paths import inside
from daodan.core.review_diff import interface_changes as interface_changes
from daodan.core.review_diff import numstat_from_diff, read_numstat

SCHEMA = "daodan/review-roster/v1"
PREPARED_SCHEMA = "daodan/prepared-review/v1"

# Risk floor. This many one-hop callers of a changed symbol force the deep rigor.
# Size alone (files, modules) never raises it: the request does, as the model read it.
DEEP_CALLERS = 20
RIGOR = ("quick", "standard", "deep")

SENSITIVE_PATH = re.compile(
    r"(^|/)(auth|authn|authz|authentication|authorization|oauth|session|login|"
    r"payment|payments|billing|checkout|stripe|"
    r"persistence|repository|repositories|db|database|migrations?|schema|"
    r"concurrency|lock|locks|worker|workers|queue|queues|"
    r"crypto|cryptography|secret|secrets|security)(/|\.|$)",
    re.IGNORECASE,
)
# Lockfiles and shared version tables that need no independent build unit.
LOCKS = frozenset({
    "uv.lock", "poetry.lock", "pnpm-lock.yaml", "yarn.lock", "bun.lockb", "bun.lock",
    "Cargo.lock", "go.sum", "go.work.sum", "Gemfile.lock", "composer.lock", "packages.lock.json",
    "Pipfile", "Pipfile.lock", "pubspec.lock", "Package.resolved", "mix.lock", "deno.lock",
    "Directory.Packages.props", "gradle.lockfile", "Manifest.toml",
})


def is_manifest(path: str) -> bool:
    from daodan.core import build_units
    from daodan.core.premap import jvm_files, npm_lock, requirements

    file = Path(path)
    return (file.name in LOCKS or file.name in build_units.READERS
            or file.name in build_units.MODEL_MANIFESTS or file.suffix.lower() in build_units.MODEL_MANIFESTS
            or file.suffix.lower() in build_units.SUFFIX_READERS or path.endswith(jvm_files.CATALOG)
            or requirements.is_requirements(path) or bool(npm_lock.effective_locks((path,))))


CONTRACT_NAME = re.compile(
    r"(^|/)([^/]*openapi[^/]*\.(ya?ml|json)|[^/]*swagger[^/]*\.(ya?ml|json)|[^/]*\.proto|"
    r"[^/]*\.graphql|[^/]*schema[^/]*\.(json|ya?ml|graphql)|[^/]*asyncapi[^/]*\.(ya?ml|json))$",
    re.IGNORECASE,
)
TEST_PATH = re.compile(
    r"(^|/)(tests?|spec|specs|__tests__)(/|$)|(^|/)(test_[^/]+|[^/]+_test|[^/]+\.(test|spec))\.[a-z]+$",
    re.IGNORECASE,
)
DOC_PATH = re.compile(r"\.(md|rst|txt|adoc)$", re.IGNORECASE)
LANGUAGE_BY_SUFFIX = {
    ".py": "python", ".pyi": "python",
    ".ts": "typescript", ".tsx": "typescript", ".mts": "typescript", ".cts": "typescript",
    ".js": "javascript", ".jsx": "javascript", ".mjs": "javascript", ".cjs": "javascript",
    ".rs": "rust", ".go": "go", ".java": "java", ".kt": "kotlin", ".sql": "sql",
    ".css": "stylesheet", ".scss": "stylesheet", ".less": "stylesheet",
}
# A JSX file is React code as well as its language.
FRAMEWORK_BY_SUFFIX = {".tsx": "react", ".jsx": "react"}
# Presentation/view suffixes (excluding stylesheets) and UI technologies that
# activate backend->state->UI coherence review without adding regex calls.
UI_VIEW_SUFFIXES = {".html", ".htm", ".xhtml", ".jsx", ".tsx", ".vue", ".svelte"}
UI_TECHNOLOGIES = {"react", "tauri"}

KINDS = ("changeset", "plan", "spec", "doc")

# Roles by rigor. The light shape has one reviewer by decision of 2026-10-19.
LIGHT_ROSTER = {"changeset": ["senior-review:code-auditor"]}
LIGHT_ROSTER.update({kind: ["senior-review:premise-auditor"] for kind in ("plan", "spec", "doc")})
STANDARD_ROSTER = ["senior-review:code-auditor"]
# The generalist keeps these boundary checks as its floor.
# Preparation may exclude a family only with candidate/scope-bound source evidence.
CODE_FLOOR = [f"senior-review:{name}" for name in (
    "input-validation-auditor", "resource-lifecycle-auditor", "algorithmic-cost-auditor",
    "security-auditor", "data-integrity-auditor", "chicken-egg-detector",
    "temporal-resilience-auditor", "distributed-flow-auditor", "api-contract-auditor",
    "logic-integrity-auditor",
)]
DEEP_ROSTER = STANDARD_ROSTER + [
    "senior-review:logic-integrity-auditor",
    "senior-review:premise-auditor",
    "senior-review:security-auditor",
    "senior-review:data-integrity-auditor",
    "senior-review:cleanup-auditor",
    "senior-review:boundary-auditor",
    "senior-review:testing-auditor",
    "senior-review:prior-art-auditor",
]
# The fixed set of a plan, a specification or a document under a branch review.
KIND_ROSTER = {
    "plan": ["senior-review:premise-auditor",
             "senior-review:chicken-egg-detector"],
    "spec": ["senior-review:premise-auditor", "senior-review:logic-integrity-auditor"],
    "doc": ["senior-review:premise-auditor"],
}
# Roles the procedure dispatches beside the reviewers: premise-auditor for
# standalone/document claim checks; jobs, the adversarial verifier and the
# critic run on the plugin's isolated worker; a discovery job that carries `map_run`
# runs on the worker that may also query that map run.
# Context comes from the complete map's tools in Phase 1, not from a dispatched role.
SUPPORT = ["senior-review:premise-auditor", "senior-review:isolated-worker", "senior-review:isolated-worker-map"]
# Signal-activated specialists, added at any branch rigor when the signal is present.
LANGUAGE_ROLE = {
    "typescript": "senior-review:typescript-auditor",
    "react": "senior-review:react-auditor",
    "python": "senior-review:python-auditor",
    "rust": "senior-review:rust-auditor",
}
# Registry ids the map recognizes in the build unit of a reviewed file (`snapshot.py technologies`).
TECHNOLOGY_ROLE = {
    "react": "senior-review:react-auditor",
    "tauri": "senior-review:tauri-auditor",
    "stripe": "senior-review:stripe-auditor",
}
# A declared library is not yet a use: its specialist joins only when a changed production file or a one-hop
# neighbour of the bound map imports one of these modules (`snapshot.py files`), in a language whose imports keep
# the package as written. Short of that proof the declaration still adds it (the 3 cases of https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/stack-reviewers).
TECHNOLOGY_IMPORTS = {"stripe": ("stripe", "@stripe")}
IMPORT_LANGUAGES = {"python", "javascript", "typescript"}
# Boundary names are repository paths, never regular expressions over source.
BOUNDARIES = {
    "build-release": r"(^|/)(\.github/workflows/|\.gitlab-ci\.ya?ml$|Jenkinsfile$|azure-pipelines\.ya?ml$|\.circleci/)",
    "deployment-boundary": r"(^|/)(k8s|kubernetes|helm|deploy(?:ment)?|infra(?:structure)?)(/|\.)|\.tf$|(^|/)Dockerfile(\.|$)",
    "memory-safety": r"\.(c|cc|cpp|cxx|h|hh|hpp|hxx|m|mm|zig)$|(^|/)(ffi|unsafe|native|bindings)(/|\.)",
    "client-context": r"(^|/)(post[-_]?message|client[-_]?context|window[-_]?message|webview|cross[-_]?origin)(/|\.)",
    "http-framing": r"(^|/)(http[12]?[-_]?(parser|codec|framing|proxy)|http[12]?/(parser|codec|framing)|reverse[-_]?proxy)(/|\.)",
    "identity-transition": r"(^|/)(oauth2?|oidc|saml|webauthn|mfa|passkeys?|password[-_]?reset|account[-_]?linking)(/|\.)",
    "local-ipc": r"(^|/)(ipc|named[-_]?pipes?|unix[-_]?sockets?|dbus|local[-_]?ipc)(/|\.)",
    "message-authority": r"(^|/)(queues?|kafka|rabbitmq|pubsub|consumers?|message[-_]?handlers?|sqs)(/|\.)",
    "agent-harness": r"(^|/)(agent[-_]?(harness|runner|loop|hooks?)|\.?mcp|mcp[-_]?servers?|tool[-_]?(approvals?|permissions?)|permission[-_]?rules?)(/|\.)",
    "execution-containment": r"(^|/)(sandbox(es|ing)?|seccomp|jails?|wasm[-_]?host|plugin[-_]?host|code[-_]?(runner|exec(utor)?)|untrusted[-_]?code)(/|\.)",
    "control-parity": r"(^|/)(middlewares?|guards?|interceptors?|policies|access[-_]?control)(/|\.)",
    "secure-default": r"(^|/)(defaults?|fallbacks?|first[-_]?run|setup[-_]?wizard|security[-_]?(config|settings))(/|\.)",
    "value-abuse": r"(^|/)(checkout|coupons?|promo[-_]?codes?|refunds?|entitlements?|payouts?|referrals?)(/|\.)",
}
SIGNAL_ROLE = {
    **{name: f"senior-review:{name}-auditor" for name in BOUNDARIES},
    "accessibility": "senior-review:accessibility-auditor",
    "performance": "senior-review:performance-auditor",
    "operability": "senior-review:operability-auditor",
    "timers": "senior-review:temporal-resilience-auditor",
    "resources": "senior-review:resource-lifecycle-auditor",
    "ui": "senior-review:ui-race-auditor",
    "ui_coherence": "senior-review:ui-coherence-auditor",
    "ui_layering": "senior-review:ui-layering-auditor",
    "startup": "senior-review:chicken-egg-detector",
    "distributed": "senior-review:distributed-flow-auditor",
    "contract": "senior-review:api-contract-auditor",
    "manifest": "senior-review:dependency-auditor",
    "irreversible": "senior-review:irreversible-action-auditor",
    "storage": "senior-review:storage-durability-auditor",
    "persistence": "senior-review:data-integrity-auditor",
    "trust": "senior-review:security-auditor",
    "tauri": "senior-review:tauri-auditor",
    "stripe": "senior-review:stripe-auditor",
    "workspace": "senior-review:workspace-hygiene-auditor",
    "testing": "senior-review:testing-auditor",
}
# A trust word in prose is a specification touching a boundary; in code it is
# everywhere, and code reaches the security auditor through sensitive paths.
PROSE_ONLY_SIGNALS = {"trust"}
VERIFICATION = {"quick": "critical", "standard": "critical-high", "deep": "all-above-floor"}

CHANGED_LINE = re.compile(r"^[+-](?![+-]{2})")
HUNK = re.compile(r"^@@ .* @@\s*(.*)$")
SIGNAL_PATTERNS = {
    "accessibility": re.compile(
        r"\b(?:aria-[a-z-]+|tab[Ii]ndex|accessibilityLabel|accessibilityRole|"
        r"screen.?reader|focusTrap|preventDefault|onKeyDown|onKeyUp)\b|"
        r"\b(?:document\.(?:querySelector|createElement|getElementById)|event\.key|"
        r"addEventListener\(['\"](?:key|focus))|<\s*(?:button|input|select|textarea|dialog|form)\b",
        re.IGNORECASE,
    ),
    "performance": re.compile(
        r"\b(?:SELECT\s+.+\s+FROM|CREATE\s+(?:UNIQUE\s+)?INDEX|EXPLAIN\s+(?:ANALYZE|SELECT))\b|"
        r"\b(?:select_related|prefetch_related|joinedload|selectinload|executemany|bulk_create|"
        r"bulkWrite|findMany|sorted|lru_cache|re\.compile)\s*\(|\.sort\s*\(|"
        r"\b(?:rate_limit|rateLimit|cache_ttl|cacheTTL|page_size|pageSize|pool_size|"
        r"max_connections|memory_limit|cpu_limit|requests_per_second)\b|Cache-Control",
        re.IGNORECASE,
    ),
    "operability": re.compile(
        r"\b(?:logger|logging|log)\.(?:debug|info|warning|warn|error|exception|critical|fatal)\b|"
        r"\b(?:opentelemetry|prometheus|healthcheck|readinessProbe|livenessProbe|startupProbe|"
        r"featureFlag|feature_flag|pg_dump|pg_restore|mysqldump|restore_backup|create_backup|"
        r"sentry_sdk|graceful_shutdown|terminationGracePeriodSeconds|maxUnavailable|rollingUpdate)\b|"
        r"\b(?:helm\s+rollback|kubectl\s+rollout|Sentry\.init)\b",
        re.IGNORECASE,
    ),
    "timers": re.compile(r"\b(setTimeout|setInterval|time\.sleep|asyncio\.sleep|retry|backoff|cron|schedule|threading\.Timer)\b"),
    "resources": re.compile(r"\b(open\(|socket\.|subprocess\.|Popen|connect\(|ThreadPool|ProcessPool|acquire\(|release\(|close\(\))"),
    "ui": re.compile(r"\b(useEffect|useLayoutEffect|requestAnimationFrame|scrollTo|focus\(\)|ResizeObserver|IntersectionObserver)\b"),
    # Layers, placement and room given to another element, as CSS, inline styles, utility classes and DOM calls write them.
    # A diff's lines are fragments no parser of these languages reads whole.
    # shortcut: room taken from a bare token (`padding: var(--x)`) reads like any spacing; its producer is what matches.
    "ui_layering": re.compile(
        r"\bz-?index\b|(?<![\w-])-?z-(?:\d+|\[|\()|\bposition['\"]?[ \t]*:[ \t]*['\"]?(?:fixed|sticky|absolute)\b|"
        r"\b(?:fixed|sticky|absolute)[ \t]+(?:[\w:-]+[ \t]+)?-?(?:inset|top|bottom|left|right|start|end)-(?:[xy]-)?(?:\d|\[|\(|px\b|full\b|auto\b)|"
        r"\bisolation['\"]?[ \t]*:[ \t]*['\"]?isolate\b|\bcreatePortal\b|\bshowModal[ \t]*\(|\bshowPopover[ \t]*\(|\bstartViewTransition\b|"
        r"\boverflow-?anchor\b|\bscrollbar-?gutter\b|"
        r"(?<![\w-])(?:[mp][trblxyse]?|(?:max-|min-)?h|bottom|top)-\[[^\]\s]*(?:calc|max|min)\([^\]\s]*var\(|"
        r"\b(?:padding|margin|inset|top|bottom|(?:max-|min-)?height)[\w-]*[ \t]*:[^;{}\r\n]*\b(?:calc|max|min)\([^;{}\r\n]*var\(|"
        r"\.style\.(?:(?:set|remove)Property[ \t]*\([ \t]*['\"](?:--|padding|margin|inset|top|bottom|(?:max-|min-)?height|transform)|"
        r"(?:padding|margin|inset|top|bottom|(?:max|min)?height|overflow|transform|position)\w*[ \t]*=(?!=))", re.IGNORECASE),
    "startup": re.compile(r"\b(__main__|bootstrap|on_startup|lifespan|init_app|configure\(|register\()"),
    "distributed": re.compile(r"\b(requests\.|httpx\.|fetch\(|grpc|kafka|rabbit|celery|sqs|pubsub|publish\(|consume\()"),
    "irreversible": re.compile(r"\b(?:Remove-Item|rm -r|rm -f|rmdir|del |unlink|rmtree|os\.remove|os\.unlink|fs\.rm|"
                               r"unlinkSync|DROP (?:TABLE|DATABASE|INDEX)|TRUNCATE|DELETE FROM|purge|"
                               r"push --force|--force-with-lease|-Force\b|--force\b|\.delete\(|deleteMany|destroy\()"),
    "storage": re.compile(r"\b(?:fsync|fdatasync|os\.(?:replace|rename|link|WriteFile|Create)|rename(?:Sync)?\(|"
                          r"writeFile(?:Sync)?|createWriteStream|NamedTemporaryFile|mkstemp|shutil\.move|"
                          r"flock|lockf|fcntl\.|O_CREAT|O_APPEND|File::create|std::fs::write)\b"),
    "persistence": re.compile(r"\b(SELECT|INSERT INTO|DELETE FROM|CREATE TABLE|ALTER TABLE|transaction|"
                              r"rollback|bulk_create|session\.add|migrations?)\b"),
    "trust": re.compile(r"\b(authentication|authorization|credentials?|passwords?|tokens?|permissions?|"
                        r"encrypt\w*|trust boundary)\b", re.IGNORECASE),
    "tauri": re.compile(r"tauri::|#\[tauri|@tauri-apps/|\btauri\.conf\.json\b|\bwithGlobalTauri\b|"
                        r"\b(?:register_uri_scheme_protocol|dangerousRemoteDomainIpcAccess|"
                        r"dangerousDisableAssetCspModification|assetProtocol|externalBin)\b"),
    # Stripe's API as code writes it, never the word: a CSS class or a sentence names no payment.
    "stripe": re.compile(r"\bstripe\.\w+\s*[.(]|\bStripe\(|\bimport stripe\b|['\"]stripe['\"]|@stripe/|"
                         r"[Ss]tripe-[Ss]ignature|\bconstruct(?:_e|E)vent\b"),
    # Conflict markers; the bare `=======` line alone is also a setext underline.
    "workspace": re.compile(r"^(?:<<<<<<< |>>>>>>> )", re.MULTILINE),
}

# A changed presentation or deployment file is evidence even when its diff has
# no framework-specific API. Tests and documents do not activate these by path.
SIGNAL_PATHS = {
    **{name: re.compile(pattern, re.IGNORECASE) for name, pattern in BOUNDARIES.items()},
    "accessibility": re.compile(r"\.(?:html?|xhtml|jsx|tsx|vue|svelte|css|scss|less)(?:\.j2)?$", re.IGNORECASE),
    "performance": re.compile(r"\.sql$|(?:^|/)(?:queries|cache|caching|pagination|rate[-_]?limit)(?:/|\.|$)", re.IGNORECASE),
    "operability": re.compile(
        r"(?:^|/)(?:\.github/workflows|deploy(?:ment)?|infra(?:structure)?|k8s|kubernetes|helm|"
        r"migrations?|backup|restore)(?:/|\.|$)|(?:^|/)(?:Dockerfile(?:\.[^/]+)?|"
        r"(?:docker-)?compose[^/]*\.ya?ml)$|\.(?:tf|tfvars)$", re.IGNORECASE),
    "tauri": re.compile(r"(?:^|/)src-tauri/|(?:^|/)tauri(?:\.[^/]+)?\.conf\.json$|(?:^|/)capabilities/[^/]+\.json$"),
    "workspace": re.compile(
        r"(?:^|/)\.git(?:ignore|attributes|modules)$|(?:^|/)(?:dist|build|out|target|__pycache__|coverage|"
        r"node_modules|\.cache|\.pytest_cache|\.mypy_cache|\.idea|\.vscode)/|"
        r"(?:^|/)(?:\.DS_Store|Thumbs\.db|desktop\.ini)$|\.(?:pyc|orig|rej|swp|swo|log|tmp|bak)$|~$", re.IGNORECASE),
}


@functools.lru_cache(maxsize=16384)
def classify_path(path: str) -> str:
    if is_manifest(path):
        return "manifest"
    if CONTRACT_NAME.search(path):
        return "contract"
    if TEST_PATH.search(path):
        return "test"
    if DOC_PATH.search(path):
        return "doc"
    return "production"


def touched_symbols(diff: str) -> list[str]:
    names = set()
    for line in diff.splitlines():
        match = HUNK.match(line)
        if match:
            context = match.group(1)
            found = re.search(r"(?:def|class|function|fn|func)\s+([A-Za-z_]\w*)", context)
            if found:
                names.add(found.group(1))
    return sorted(names)


def content_signals(diff: str) -> dict[str, bool]:
    changed = "\n".join(line[1:] for line in diff.splitlines() if CHANGED_LINE.match(line))
    return {name: bool(pattern.search(changed)) for name, pattern in SIGNAL_PATTERNS.items()}


def evidence_gaps(value, label: str, diagnostics: list[str] | None = None) -> list[str]:
    """Retain producer uncertainty, including positive totals beyond listed rows."""
    gaps = []
    if isinstance(value, dict):
        total, listed = value.get("total"), value.get("listed", value.get("items"))
        if type(total) is int and isinstance(listed, list) and total > len(listed):
            gaps.append(f"{label}: {total - len(listed)} omitted of {total}")
        for key in ("gaps", "source_gaps"):
            count, rows = value.get(key[:-1] + "_count"), value.get(key, [])
            if key in value and type(count) is int and isinstance(rows, list) and count > len(rows):
                gaps.append(f"{label}.{key}: {count - len(rows)} omitted of {count}")
        for key, item in value.items():
            path = f"{label}.{key}"
            if diagnostics is not None and (
                    (key == "l4" and label.startswith("edit-impact.targets["))
                    or (label == "stale-callers" and key in {"unavailable_edge_kinds", "engine_callee_drift", "edge_views"})):
                diagnostics.extend(evidence_gaps({key: item}, label))
                continue
            if item and (key in {"error", "errors", "gaps", "source_gaps", "unknown_targets", "incompatible",
                                  "unavailable_edge_kinds", "blind_spots", "unbound_names"}
                         or key.startswith(("omitted", "truncated")) or key.endswith("_omitted")
                         or key == "exceeded"):
                if key != "blind_spots" or item.get("total") or item.get("unbound_names"):
                    gaps.append(f"{path}: {json.dumps(item, sort_keys=True)}")
            if key in {"fresh", "complete"} and item is False:
                gaps.append(f"{path}: false")
            if key in {"status", "freshness"} and item not in {
                    "parsed", "file-level", "available", "fresh", "complete", "completed_empty",
                    "resolved", "ok", "ast", "RED", "GREEN", "untracked"}:
                gaps.append(f"{path}: {item}")
            if key == "applicability" and item not in {True, False, "yes", "no"}:
                gaps.append(f"{path}: {item}")
            if key not in {"source", "text", "blocks"} or (key == "source" and isinstance(item, dict)):
                gaps.extend(evidence_gaps(item, path, diagnostics))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            gaps.extend(evidence_gaps(item, f"{label}[{index}]", diagnostics))
    return list(dict.fromkeys(gaps))


def in_scope(path: str, paths: list[str]) -> bool:
    return any(inside(path, item) for item in paths)


def impact_signals(impact: dict | None, context: dict | None = None,
                   paths: list[str] | None = None) -> dict:
    """Use snapshot-bound stale-callers deltas; edit-impact history is context."""
    context = context or {}
    paths = paths or []
    delta = context.get("stale_callers") or {}
    # L4 editing advice and engine diagnostics are separate from the
    # lexical neighbours. Report their gaps without invalidating complete lists.
    diagnostics = []
    gaps = evidence_gaps(impact, "edit-impact", diagnostics) + evidence_gaps(delta, "stale-callers", diagnostics)
    valid_impact = isinstance(impact, dict) and impact.get("schema") == "daodan/edit-impact/v2"
    if not impact:
        gaps.insert(0, "no Codebase Map impact packet: callers and digest changes unknown")
    elif not valid_impact:
        gaps.append("edit-impact schema is unsupported or legacy; snapshot binding unknown")
    bound = (delta.get("schema") == "daodan/stale-callers/v1"
             and review_dependencies.comparable(delta.get("base"), delta.get("candidate"), context))
    if not bound:
        gaps.append("stale-callers schema or base/candidate snapshot binding unavailable or mismatched")
    targets = impact.get("targets", []) if valid_impact else []
    by_id = {row.get("symbol_id"): row for row in targets}
    candidate = context.get("candidate") or {}
    located = valid_impact and all(impact.get(key) == candidate.get(key) and candidate.get(key)
                                  for key in ("root", "target"))
    changed, bound_targets = [], []
    hashes = ("body_hash", "interface_hash", "effects_hash")
    for row in delta.get("changed", []) if bound else ():
        symbol = row.get("symbol_id")
        if not symbol or not in_scope(row.get("file", symbol.split("::")[0]), paths):
            continue
        before, after, kind = row.get("old"), row.get("new"), row.get("change_kind")
        sides = [side for side in (before, after) if side is not None]
        valid = bool(sides) and all(isinstance(side, dict) and all(side.get(key) for key in hashes)
                                    for side in sides)
        if before and after:
            expected = next((name for key, name in zip(hashes[1:] + hashes[:1],
                             ("interface_changed", "effects_changed", "body_only"))
                             if before.get(key) != after.get(key)), None)
        else:
            expected = "added" if before is None else "removed"
        target = by_id.get(symbol)
        if target is not None:
            valid = valid and located and after is not None and all(target.get(key) == after[key] for key in hashes)
        if not valid or kind != expected:
            gaps.append(f"stale-callers digest binding or change_kind mismatched: {symbol}")
            continue
        changed.append(row)
        if target is not None:
            bound_targets.append(target)
    unbound = [row.get("symbol_id", "?") for row in targets if row not in bound_targets]
    if unbound:
        gaps.append("edit-impact targets lack candidate delta digest binding: " + ", ".join(unbound))
    read_paths = {row.get("file") for row in bound_targets if row.get("file")}
    for target in bound_targets:
        for key in ("callers", "callees", "second_hop"):
            if key == "second_hop" and key not in target:
                continue
            group = target.get(key) or {}
            listed = group.get("listed") or []
            if (not isinstance(group.get("listed"), list) or type(group.get("total")) is not int
                    or group["total"] != len(listed) or not all(row.get("file") for row in listed)):
                gaps.append(f"{target['symbol_id']}: incomplete {key}")
            read_paths.update(row["file"] for row in listed if row.get("file"))
    if bound:
        # GREEN is an editing boundary, not an exclusion from validation reads.
        for key in ("edit_impact", "validation_impact", "do_not_touch"):
            read_paths.update(row["file"] for row in delta.get(key, {}).get("listed", []) if row.get("file"))
    incomplete = bool(gaps) or len(changed) != len(bound_targets)
    gaps.extend(diagnostics)
    return {
        "available": bool(bound_targets),
        # Partial inventories cannot support absence-based suppression.
        "incomplete_neighbours": incomplete,
        "max_callers": max(((row.get("callers") or {}).get("total", 0) for row in bound_targets), default=0),
        "interface_changed": sorted(row["symbol_id"] for row in changed if row["change_kind"] == "interface_changed"),
        "effects_changed": sorted(row["symbol_id"] for row in changed if row["change_kind"] == "effects_changed"),
        "changed": changed, "read_scope": sorted(read_paths), "gaps": list(dict.fromkeys(gaps)),
        "graph": {
            "freshness_basis": {"impact": (impact or {}).get("freshness_basis"), "delta": delta.get("freshness_basis")},
            "history": {row["symbol_id"]: row.get("recent_changes", []) for row in targets if row.get("symbol_id")},
            "targets": targets, "delta": delta,
            # Copies of the accepted rows only; target rows carry no parser fingerprint, the candidate does.
            "bound_targets": [{**{key: target.get(key) for key in ("symbol_id", "file", "start", "end", *hashes)},
                               "parser_fingerprint": candidate.get("parser_fingerprint")}
                              for target in bound_targets],
        },
    }


def specialist_obligations(roster: list[str], context: dict, scope_id: str,
                           map_signals: dict, gaps: list[str]) -> list[dict]:
    """Expand the existing catalog only; keep one obligation per member/scope."""
    entries = {row["id"]: row for row in context.get("catalog", {}).get("entries", [])}
    obligations: dict[tuple[str, str], dict] = {}

    def excluded(identity, scope):
        if identity in {"senior-review:code-auditor", "senior-review:local-correctness-auditor",
                        "senior-review:local-concurrency-auditor", "senior-review:premise-auditor"}:
            return False
        decisions = [row for row in context.get("applicability", [])
                     if isinstance(row, dict) and row.get("specialist_id") == identity
                     and row.get("scope_id") == scope]
        return len(decisions) == 1 and bool(context.get("candidate")) and all(
            row.get("status") == "not-applicable" and row.get("candidate") == context["candidate"]
            and isinstance(row.get("evidence"), list) and row["evidence"]
            and all(isinstance(item, dict) and item.get("path") and item.get("reason")
                    for item in row["evidence"]) for row in decisions)

    def add(identity, scope, evidence, trail=(), *, allow_exclusion=False):
        if (not isinstance(identity, str) or not identity or not isinstance(scope, str) or not scope
                or not isinstance(evidence, list) or not evidence
                or any(not isinstance(item, (str, dict)) or not item for item in evidence)):
            raise ValueError("specialist obligations require specialist_id, scope_id and evidence")
        if identity in trail:
            raise ValueError("cyclic specialist composition: " + identity)
        entry = entries.get(identity)
        if entry is not None and allow_exclusion and excluded(identity, scope):
            map_signals.setdefault("excluded", set()).add(identity)
            return
        if entry is not None and "members" in entry:
            if not entry["members"]:
                raise ValueError("empty specialist composition: " + identity)
            for member in entry["members"]:
                add(member, scope, evidence, (*trail, identity), allow_exclusion=allow_exclusion)
            if entry.get("kind") != "method-binding":
                return
        if entries and entry is None:
            gaps.append("specialist absent from supplied catalog: " + identity)
        key = identity, scope
        record = obligations.setdefault(key, {"specialist_id": identity, "scope_id": scope, "evidence": []})
        for item in evidence:
            if item not in record["evidence"]:
                record["evidence"].append(item)

    methods = {row.get("dimension"): row["id"] for row in entries.values()
               if row.get("kind") == "method-binding"}
    # Light must retain its folded roles even before a catalog is supplied.
    for role in roster:
        identity = methods.get(role.partition("#")[2], role) if "#" in role else role
        # Missing catalog metadata is not permission to shrink the required set.
        # Keep the unresolved identity so composition fails before dispatch.
        add(identity, scope_id, [{"source": "computed-roster", "role": role}], allow_exclusion=True)
    if entries:
        code = entries.get("senior-review:code-auditor", {})
        if "senior-review:code-auditor" in roster and code.get("members"):
            for identity in CODE_FLOOR:
                if identity not in entries:
                    gaps.append("canonical code floor missing from specialist catalog: " + identity)
                add(identity, scope_id, [{"source": "code-review-floor",
                                          "reason": "no evidenced candidate/scope exclusion"}], allow_exclusion=True)
    else:
        gaps.append("specialist catalog unavailable; existing roster floor remains required")
    if alerts := map_signals.get("passive"):
        add(SIGNAL_ROLE["trust"], scope_id, [{"source": "passive-alert", "path": path}
            for path in sorted({item["handler"].partition("::")[0] for item in alerts})])
    for role, evidence in map_signals.get("boundary_roles", {}).items():
        add(role, scope_id, [evidence], allow_exclusion=True)
    for role, evidence in map_signals.get("dependency_roles", {}).items():
        add(role, scope_id, [evidence], allow_exclusion=True)
    for item in context.get("required_specialists", []):
        add(item.get("specialist_id"), item.get("scope_id"), item.get("evidence"))
    for key in ("requirements", "sources", "configurations"):
        for item in context.get(key, []):
            for identity in item.get("specialist_ids", []):
                add(identity, item.get("scope_id", scope_id), [{"source": key, **item}])
    for row in map_signals["changed"]:
        if row["change_kind"] in {"interface_changed", "effects_changed"}:
            add("senior-review:api-contract-auditor", scope_id, [{
                "source": "stale-callers.changed", "symbol_id": row["symbol_id"],
                "change_kind": row["change_kind"], "old": row["old"], "new": row["new"],
                "reason": "changed callable contract requires validation at its callers",
            }])
    return list(obligations.values())


def technologies_bound(technologies: dict | None, context: dict) -> bool:
    """Check root and target and reject any conflicting locator fields shared with `edit-impact`."""
    candidate = context.get("candidate") or {}
    return (isinstance(technologies, dict)
            and all(candidate.get(k) and technologies.get(k) == candidate[k] for k in ("root", "target"))
            and all(technologies[k] == candidate[k] for k in ("manifest", "repo_revision", "created_at", "parser_fingerprint")
                    if k in technologies and k in candidate))


def unit_technologies(technologies: dict | None, paths: list[str]) -> list[str]:
    index = review_dependencies.unit_index(technologies)
    return sorted({tech for path in paths for unit in review_dependencies.owners(index, path)
                   for tech in unit.get("technologies", [])})


def path_languages(path: str) -> set[str]:
    suffix = Path(path).suffix.lower()
    return {lang for lang in (LANGUAGE_BY_SUFFIX.get(suffix), FRAMEWORK_BY_SUFFIX.get(suffix),
                              "typescript" if Path(path).match("tsconfig*.json") else None) if lang}


def is_view(path: str) -> bool:
    return Path(path[:-3] if path.lower().endswith(".j2") else path).suffix.lower() in UI_VIEW_SUFFIXES


def dependency_signals(manifests, context, maps, stack, mapped, diff):
    """Reuse the path and technology rules. Keep one witness per obligation and every path in grounding."""
    rows = []
    compared = None
    uncertain = set(manifests)
    if maps:
        compared, rows, gaps, uncertain = review_dependencies.impact(
            maps, context, set(manifests), diff, lambda path: classify_path(path) == "production", TECHNOLOGY_IMPORTS,
            sizes=mapped.setdefault("context_sizes", {}))
        mapped["gaps"].extend(gaps)
    else:
        mapped["gaps"].append("dependency impact: no base/candidate maps, production consumers unknown")
    if compared is not None:
        stack = compared
        mapped["graph"]["dependency_impact"] = rows
        mapped["read_scope"] = sorted(set(mapped["read_scope"]) | {row["file"] for row in rows})
    # Weak leads can coexist with proven consumers. Keep them out of the verified graph.
    if uncertain:
        mapped["graph"]["dependency_uncertain"] = sorted(uncertain)
        mapped["read_scope"] = sorted(set(mapped["read_scope"]) | uncertain)
    via = {row["file"]: (row["via"],) for row in rows if "via" in row}
    roles = mapped["dependency_roles"] = {
        SIGNAL_ROLE["manifest"]: {"source": "dependency-manifest", "path": manifests[0]}}
    locations = {}
    index = review_dependencies.unit_index(stack)
    declared, languages, signals = set(), set(), set()
    for row in [*rows, *({"file": p} for p in sorted(uncertain))]:
        path = row["file"]
        units = review_dependencies.owners(index, path)
        tech = {name for unit in units for name in unit.get("technologies", [])}
        langs, active = set(), set()
        if "seed" not in row:
            if not units:
                mapped["gaps"].append(f"{path}: no bound build unit for dependency review")
            evidence = {"source": "dependency-unit", "path": path}
            if path not in manifests:
                langs = path_languages(path)
                active = {name for name, pattern in SIGNAL_PATHS.items() if pattern.search(path)}
                if is_view(path):
                    active.add("ui_coherence")
                locations.setdefault(SIGNAL_ROLE["manifest"], set()).add(path)
        else:
            langs = path_languages(path)
            active = {name for name, pattern in SIGNAL_PATHS.items() if pattern.search(path)}
            evidence = {"source": "dependency-impact", "path": path, "seed": row["seed"], "depth": row["depth"]}
            if "via" in row:
                evidence["via"] = row["via"]
            locations.setdefault(SIGNAL_ROLE["manifest"], set()).add(row["seed"])
            # A library in the same unit alone says nothing about another package's consumers.
            tech = {name for name in tech if name not in TECHNOLOGY_IMPORTS or name in row.get("used", ())}
            if is_view(path) or "tauri" in active:
                active.add("ui_coherence")
        if tech & UI_TECHNOLOGIES:
            active.add("ui_coherence")
        declared.update(tech)
        languages.update(langs)
        signals.update(active)
        for table, names in ((LANGUAGE_ROLE, langs), (TECHNOLOGY_ROLE, tech), (SIGNAL_ROLE, active)):
            for name in sorted(names & table.keys()):
                role = table[name]
                roles.setdefault(role, {**evidence, "signal": name})
                if path not in manifests:
                    locations.setdefault(role, set()).add(path)
    from daodan.core.graph_algorithms import reachable
    for role, paths in locations.items():
        roles[role]["context_paths"] = sorted(reachable(paths, lambda p: via.get(p, ())))
    return stack, declared, languages, signals


def unused_technologies(declared: list[str], paths: list[str], map_signals: dict, files: dict | None,
                        technologies: dict | None) -> tuple[list[dict], list[str]]:
    """The declared ids of TECHNOLOGY_IMPORTS that no file of the change imports, and a gap for each kept on doubt."""
    suppressed, gaps = [], []
    for technology in declared:
        names = TECHNOLOGY_IMPORTS.get(technology)
        if names is None:
            continue
        keep = f"{technology}: %s; its specialist stays from the unit manifest"
        if (not isinstance(files, dict) or files.get("schema") != "codebase-map/files/v1"
                or not isinstance(files.get("files"), list) or not technologies or not files.get("manifest")
                or files["manifest"] != technologies.get("manifest")):
            gaps.append(keep % "no file inventory of the candidate snapshot")
            continue
        if not map_signals["available"]:
            gaps.append(keep % "no bound impact packet, one-hop neighbours unknown")
            continue
        if map_signals["incomplete_neighbours"] or evidence_gaps(
                {k: v for k, v in files.items() if k != "files"}, "files"):
            gaps.append(keep % "impact, neighbour list or inventory incomplete")
            continue
        rows = {row["path"]: row for row in files.get("files") or () if isinstance(row, dict)
                and isinstance(row.get("path"), str) and not row.get("imports_incomplete")
                and isinstance(row.get("imports"), list)
                and all(isinstance(name, str) for name in row["imports"])}
        checked = sorted(set(paths) | {path for path in map_signals["read_scope"] if classify_path(path) == "production"})
        unknown = [path for path in checked if (rows.get(path) or {}).get("language") not in IMPORT_LANGUAGES
                   or rows[path].get("status") != "parsed"]
        if any(review_dependencies.imports_any(rows[path].get("imports", []), names)
               for path in checked if path not in unknown):
            continue
        if unknown:
            gaps.append(keep % f"imports unknown for {', '.join(unknown[:5])}")
            continue
        suppressed.append({"technology": technology, "role": TECHNOLOGY_ROLE[technology], "checked": checked,
                           "reason": "no changed file nor one-hop neighbour of the bound map imports it"})
    return suppressed, gaps


def signal_roles(signals: dict, kind: str, roster: list[str]) -> list[str]:
    added = []
    for language in signals["languages"] if kind == "changeset" else ():
        role = LANGUAGE_ROLE.get(language)
        if role and role not in roster + added:
            added.append(role)
    unused = {row["technology"] for row in signals.get("suppressed", [])}
    for technology in signals["technologies"] if kind == "changeset" else ():
        role = TECHNOLOGY_ROLE.get(technology)
        if role and technology not in unused and role not in roster + added:
            added.append(role)
    for name, present in signals["content"].items():
        if present and (kind != "changeset" or name not in PROSE_ONLY_SIGNALS) and SIGNAL_ROLE[name] not in roster + added:
            added.append(SIGNAL_ROLE[name])
    for name in ("contract", "manifest"):
        if signals[name] and SIGNAL_ROLE[name] not in roster + added:
            added.append(SIGNAL_ROLE[name])
    return added


def passive_signals(manifest, context, paths, mapped):
    """Reuse the map's sanitised passive observations, without starting a scanner."""
    from daodan.core import confinement, passive, snapshot

    try:
        manifest = Path(manifest).absolute()
        confinement.reject_link_chain(manifest)
        with snapshot.open_snapshot(manifest, expected_format="sqlite") as store:
            if not review_dependencies.snapshot_matches(snapshot._snapshot_info(store), context.get("candidate")):
                raise ValueError("candidate snapshot binding mismatched")
        if gate := snapshot.query_gate(manifest, verify_sources=True):
            raise ValueError(gate["reason"])
        alerts, gaps = passive.held(manifest, set())
        mapped["gaps"].extend(gaps)
        mapped["passive"] = [alert for alert in alerts if alert["alert"].get("exact") is True
                             and alert["handler"].partition("::")[0] in paths]
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError, AttributeError) as error:
        mapped["gaps"].append(f"passive observations unavailable: {error}")


def compute(shape: str, diff: str, numstat: list[dict] | None, impact: dict | None, deeper: bool,
            kind: str = "changeset", review_id: str | None = None, stage: str | None = None,
            *, context: dict | None = None, rigor: str | None = None, technologies: dict | None = None,
            files: dict | None = None, dependency_maps: tuple[Path, Path] | None = None,
            passive_map: Path | None = None) -> dict:
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {', '.join(KINDS)}")
    if rigor is not None and rigor not in RIGOR:
        raise ValueError(f"rigor must be one of {', '.join(RIGOR)}")
    context = context or {}
    basis = context.get("review_basis", "changeset" if kind == "changeset" else "claims")
    if basis not in {"changeset", "content", "claims"}:
        raise ValueError("review_basis must be changeset, content or claims")
    scope_id = context.get("scope_id") or review_id or "candidate"
    interfaces = set() if basis == "changeset" else None
    rows = review_diff.reconcile_counts(numstat_from_diff(diff, interfaces=interfaces), numstat)
    if basis == "changeset":
        known = {row["path"] for row in rows}
        rows += [{"path": item["path"], "added": len(item.get("text", "").splitlines()),
                  "removed": 0, "status": "untracked"}
                 for item in context.get("sources", [])
                 if item.get("status") == "untracked" and item.get("path") and item["path"] not in known]
    if basis == "content":
        paths = set(context.get("conclusion_paths", []))
        for key in ("inventory", "sources", "configurations"):
            paths.update(item["path"] for item in context.get(key, []) if item.get("path"))
        rows = [{"path": path, "added": 0, "removed": 0} for path in sorted(paths)]
    conclusion_paths = sorted(set(context.get("conclusion_paths", [])) | {row["path"] for row in rows}
                              | {row["old_path"] for row in rows if row.get("old_path")})
    kinds = {row["path"]: classify_path(row["path"]) for row in rows}
    production = [p for p, k in kinds.items() if k == "production"]
    modules = sorted({Path(p).parts[0] if len(Path(p).parts) > 1 else "." for p in production})
    languages = sorted({lang for path in production for lang in path_languages(path)})
    lines = sum((row["added"] or 0) + (row["removed"] or 0) for row in rows)
    map_signals = impact_signals(impact, context, conclusion_paths if basis == "changeset" else [])
    bound = technologies_bound(technologies, context)
    if bound:
        try:
            review_dependencies.checked_stack(technologies)
        except ValueError as error:
            map_signals["gaps"].append(f"technologies unavailable: {error}")
            technologies, bound = None, False
        if technologies and technologies.get("gaps"):
            map_signals["gaps"].append("candidate technologies report incomplete evidence")
            map_signals["incomplete_neighbours"] = True
    content = content_signals(diff) if basis != "content" else {name: False for name in SIGNAL_PATTERNS}
    content["testing"] = False
    content["ui_coherence"] = False
    text = "\n".join(item.get("text", "") for key in ("requirements", "sources", "configurations")
                     for item in context.get(key, []))
    for name, pattern in SIGNAL_PATTERNS.items():
        content[name] = content[name] or bool(pattern.search(text))
    changed_paths = [row["path"] for row in rows if row["path"] in production
                     and (basis == "content" or row.get("old_path") or row.get("status") == "untracked"
                          or row["added"] or row["removed"] or row["added"] is None)]
    changed_paths += [row["old_path"] for row in rows if row.get("old_path") and classify_path(row["old_path"]) == "production"]
    all_paths = [row["path"] for row in rows] + [row["old_path"] for row in rows if row.get("old_path")]
    manifests = sorted(path for path in set(all_paths) if classify_path(path) == "manifest")
    for name, pattern in SIGNAL_PATHS.items():
        paths = changed_paths
        if name in ("tauri", "workspace"):
            paths = all_paths
        elif name in ("deployment-boundary", "operability"):
            paths = changed_paths + [path for path in manifests if not TEST_PATH.search(path)]
        witness = next((path for path in paths if pattern.search(path)), None)
        content[name] = content.get(name, False) or witness is not None
        if witness and name in BOUNDARIES and kind == "changeset":
            map_signals.setdefault("boundary_roles", {})[SIGNAL_ROLE[name]] = {
                "source": "boundary-path", "path": witness}
    content["testing"] = any(kind == "test" for kind in kinds.values())
    stack = technologies if bound else None
    affected_tech = set()
    if manifests and kind == basis == "changeset":
        stack, affected_tech, affected_languages, active = dependency_signals(
            manifests, context, dependency_maps, stack, map_signals, diff)
        languages = sorted(set(languages) | affected_languages)
        content.update(dict.fromkeys(active, True))
    if passive_map is not None and kind == basis == "changeset":
        passive_signals(passive_map, context, set(conclusion_paths) | set(map_signals["read_scope"]), map_signals)
    declared = unit_technologies(stack, production)
    suppressed, usage_gaps = unused_technologies([t for t in declared if t not in affected_tech],
                                                 changed_paths, map_signals, files, stack)
    declared = sorted(set(declared) | affected_tech)
    content["ui_coherence"] = (content["ui_coherence"] or content["ui"] or content["tauri"]
                               or any(map(is_view, changed_paths)) or bool(UI_TECHNOLOGIES.intersection(declared)))
    signals = {
        "files": len(rows),
        "production_files": len(production),
        "lines": lines,
        "modules": modules,
        "languages": languages,
        "technologies": declared,
        "suppressed": suppressed,
        "symbols": touched_symbols(diff) if basis == "changeset" else [],
        "interface_changed": sorted((interfaces or set()) | set(map_signals["interface_changed"])),
        "effects_changed": map_signals["effects_changed"],
        "max_callers": map_signals["max_callers"],
        "sensitive_paths": sorted(p for p in set(production + changed_paths) if SENSITIVE_PATH.search(p)),
        "manifest": manifests,
        "contract": sorted(p for p, k in kinds.items() if k == "contract"),
        "content": content,
        "applicability": {name: "yes" if present else "unknown" for name, present in content.items()},
        "map_available": map_signals["available"],
    }
    gaps = map_signals["gaps"] + evidence_gaps({key: context.get(key, []) for key in
                                               ("inventory", "sources", "configurations", "requirements")}, "context")
    if technologies is not None and not bound:
        gaps.append("technologies record is not of the candidate snapshot (root, target): unit technologies unknown")
    gaps += usage_gaps
    if basis == "content" and not context.get("inventory"):
        gaps.append("content inventory unavailable or empty; explicit target paths remain in scope")
    if not all(content.values()):
        gaps.append("unmatched content signals have unknown applicability; preparation must ground skip decisions")

    reasons: list[str] = []
    advice: list[str] = []
    level = rigor or "standard"
    if deeper and level != "deep":
        level = RIGOR[RIGOR.index(level) + 1]
        reasons.append("caller asked for one rigor more")
    if shape == "light":
        roster = list(LIGHT_ROSTER[kind])
        if signals["interface_changed"] or signals["sensitive_paths"] or signals["manifest"] or signals["contract"]:
            advice.append("strong signals: run review-branch before merging")
        if level == "deep":
            level = "standard"
            advice.append("a deep review is review-branch; the light review has one reviewer")
    elif kind != "changeset":
        reasons.append(f"fixed set of a {kind}")
        roster = list(KIND_ROSTER[kind])
        roster += signal_roles(signals, kind, roster)
    else:
        floor: list[str] = []
        if signals["interface_changed"]:
            floor.append(f"public interface changed: {', '.join(signals['interface_changed'])}")
        if signals["sensitive_paths"]:
            floor.append(f"sensitive paths: {', '.join(signals['sensitive_paths'])}")
        if signals["manifest"] or signals["contract"]:
            floor.append(f"manifest or contract changed: {', '.join(signals['manifest'] + signals['contract'])}")
        if signals["max_callers"] >= DEEP_CALLERS:
            floor.append(f"{signals['max_callers']} callers of a changed symbol")
        if floor and level != "deep":
            if rigor == "quick":
                reasons.append("risk signals override the requested quick rigor")
            level = "deep"
        reasons += floor
        roster = list(DEEP_ROSTER if level == "deep" else STANDARD_ROSTER)
        roster += signal_roles(signals, kind, roster)
    if shape == "branch" and map_signals.get("passive") and SIGNAL_ROLE["trust"] not in roster:
        roster.append(SIGNAL_ROLE["trust"])
    obligation_roles = list(roster)
    if shape == "light" and kind == "changeset":
        # The one discovery job retains applicable domain checks beside the
        # generalist. This never widens the dispatch count or rigor.
        obligation_roles += signal_roles(signals, kind, obligation_roles)
        if signals["sensitive_paths"] and "senior-review:security-auditor" not in obligation_roles:
            obligation_roles.append("senior-review:security-auditor")
    required = specialist_obligations(obligation_roles, context, scope_id, map_signals, gaps)
    if excluded := map_signals.get("excluded"):
        roster = [role for role in roster if role not in excluded]
    if not reasons:
        reasons.append("no raising signal")
    review = {} if review_id is None else {"id": review_id, "stage": stage or shape}
    return {
        **review,
        "schema": SCHEMA,
        "shape": shape,
        "kind": kind,
        "review_basis": basis,
        "rigor": level,
        "reasons": reasons,
        "roster": roster,
        "support": list(SUPPORT),
        "verification": VERIFICATION[level],
        "critic": level == "deep" and shape == "branch",
        "signals": signals,
        "required_specialists": required,
        "jobs": [],
        "grounding": {
            "scope_id": scope_id, "conclusion_paths": conclusion_paths,
            **{side: context[side] for side in ("base", "candidate") if context.get(side)},
            "changes": rows if basis == "changeset" else [],
            "context_sizes": map_signals.get("context_sizes", {}),
            **({"passive": map_signals["passive"]} if map_signals.get("passive") else {}),
            "excluded_specialists": sorted(map_signals.get("excluded", ())),
            "read_scope": sorted(set(conclusion_paths) | set(context.get("read_scope", [])) | set(map_signals["read_scope"])),
            "requirements": context.get("requirements", []), "graph": map_signals["graph"],
            "applicability": context.get("applicability", []),
        },
        "gaps": list(dict.fromkeys(gaps)),
        "advice": advice,
    }


def check(roster: dict, dispatch: dict) -> list[str]:
    """Check the exact discovery wave of a prepared plan. A raw roster is only an allow-list."""
    if not isinstance(roster, dict) or roster.get("schema") not in (SCHEMA, PREPARED_SCHEMA):
        return ["unsupported roster schema"]
    if not isinstance(dispatch, dict):
        return ["dispatch must be an object"]
    problems = []
    requested = dispatch.get("roles", [])
    if not isinstance(requested, list) or not all(isinstance(role, str) for role in requested):
        return ["dispatch.roles must list identities"]
    support = set(roster.get("support", []))
    if type(dispatch.get("critic", False)) is not bool:
        problems.append("dispatch.critic must be a boolean")
    elif dispatch.get("critic") and not roster.get("critic"):
        problems.append("the completeness critic is not in this rigor")
    if roster["schema"] == SCHEMA:
        if "jobs" in dispatch:
            problems.append("bind the roster before checking discovery jobs")
        allowed = set(roster.get("roster", [])) | support
    else:
        def index(source, label):
            items = source.get("jobs")
            if not isinstance(items, list) or not items:
                problems.append(f"{label}.jobs must list the complete discovery wave")
                return {}
            indexed = {}
            for job in items:
                key = job.get("job_id") if isinstance(job, dict) else None
                if not isinstance(key, str) or not key or key in indexed:
                    problems.append(f"{label}: missing or duplicate job ID {key!r}")
                else:
                    indexed[key] = job
            return indexed

        expected, actual = index(roster, "prepared"), index(dispatch, "dispatch")
        allowed = support | {job["role"] for job in expected.values()}
        for key in sorted(expected.keys() | actual.keys()):
            if key not in actual:
                problems.append(f"missing job: {key}")
            elif key not in expected:
                problems.append(f"unexpected job: {key}")
            elif expected[key].get("status") != "bound" or expected[key].get("unbound"):
                problems.append(f"unbound job: {key}")
            elif json.dumps(actual[key], sort_keys=True) != json.dumps(expected[key], sort_keys=True):
                problems.append(f"job differs from the prepared assignment: {key}")
        if "roles" in dispatch and any(job["role"] not in requested for job in expected.values()):
            problems.append("dispatch role summary omits jobs")
        if requested and len(requested) != len(set(requested)):
            problems.append("duplicate roles in dispatch summary")
        if roster.get("critic") and not dispatch.get("critic"):
            problems.append("missing completeness critic")
    if extra := sorted(set(requested) - allowed):
        problems.append("roles outside the computed roster: " + ", ".join(extra))
    return problems


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    compute_parser = sub.add_parser("compute")
    compute_parser.add_argument("--shape", choices=("light", "branch"), required=True)
    compute_parser.add_argument("--kind", choices=KINDS, default="changeset")
    compute_parser.add_argument("--id", dest="review_id", help="the review's id in the run's reviews list")
    compute_parser.add_argument("--stage", help="record, plan, wave-<n>, candidate or standalone")
    compute_parser.add_argument("--diff", required=True, help="unified diff of the candidate")
    compute_parser.add_argument("--numstat", help="git diff --numstat output; derived from the diff when absent")
    compute_parser.add_argument("--impact", help="snapshot.py edit-impact JSON for the changed symbols")
    compute_parser.add_argument("--technologies", help="snapshot.py technologies JSON of the candidate's map run")
    compute_parser.add_argument("--files", help="snapshot.py files JSON of the same snapshot: imports per file")
    compute_parser.add_argument("--dependency-maps", type=Path, nargs=2, metavar=("BASE", "CANDIDATE"),
                                help="SQLite snapshot manifests for dependency changes, in base then candidate order")
    compute_parser.add_argument("--passive-map", type=Path, help="candidate SQLite map with passive handler observations")
    compute_parser.add_argument("--context", help="prepared review basis, scope, snapshot locators and evidence JSON")
    compute_parser.add_argument("--rigor", choices=RIGOR, help="how much scrutiny the request asks for, as the model read it; default standard")
    compute_parser.add_argument("--deeper", action="store_true", help="the caller asked for one rigor more")
    compute_parser.add_argument("--out", required=True)
    check_parser = sub.add_parser("check")
    check_parser.add_argument("--roster", required=True)
    check_parser.add_argument("--dispatch", required=True, help="prepared jobs and critic, or roles for raw preflight only")
    args = parser.parse_args(argv)

    try:
        return execute(args)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(json.dumps({"error": f"invalid review input: {error}"}), file=sys.stderr)
        return 2


def execute(args) -> int:
    if args.command == "compute":
        diff = Path(args.diff).read_text(encoding="utf-8", errors="replace")
        numstat = read_numstat(Path(args.numstat).read_text(encoding="utf-8")) if args.numstat else None
        impact = json.loads(Path(args.impact).read_text(encoding="utf-8")) if args.impact else None
        context = json.loads(Path(args.context).read_text(encoding="utf-8")) if args.context else None
        result = compute(args.shape, diff, numstat, impact, args.deeper, args.kind, args.review_id, args.stage,
                         context=context, rigor=args.rigor, dependency_maps=args.dependency_maps,
                         passive_map=args.passive_map,
                         technologies=json.loads(Path(args.technologies).read_text(encoding="utf-8")) if args.technologies else None,
                         files=json.loads(Path(args.files).read_text(encoding="utf-8")) if args.files else None)
        Path(args.out).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps({"rigor": result["rigor"], "roster": result["roster"], "reasons": result["reasons"], "gaps": result["gaps"]}))
        return 0
    roster = json.loads(Path(args.roster).read_text(encoding="utf-8"))
    dispatch = json.loads(Path(args.dispatch).read_text(encoding="utf-8"))
    problems = check(roster, dispatch)
    print(json.dumps({"conforms": not problems, "problems": problems,
                      "dispatch_checked": isinstance(roster, dict) and roster.get("schema") == PREPARED_SCHEMA}))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
