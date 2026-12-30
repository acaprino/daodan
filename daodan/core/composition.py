"""Bind the computed roster into dispatchable jobs, so the roles stay small and the review is composed.

``review_roster.py`` computes the rigor and an automatic roster; team-review's Phase 1
replaces that roster with the reviewers it chose (``selection`` in the bindings). This
helper decides how those identities become isolated jobs. Each roster identity becomes one job; a composition from
``catalog.toml`` expands to its leaf roles, so a tailored reviewer is a list of
focused role files plus the shared conventions, never a merged body. The output
names files and SHA-256 digests only: role prose is never copied into the plan.

Commands:

- ``catalog``: the reviewer catalog derived from ``catalog.toml`` (``id``,
  ``kind``, ``members``), the entries ``review_roster.py`` reads from its
  ``--context``.
- ``bind``: ``ROSTER.json`` + ``BINDINGS.json`` -> ``PREPARED-REVIEW.json`` with
  ``jobs``, ``common`` and ``gaps``. An identity absent from the catalog or a
  missing role file leaves its job ``unbound`` and the exit status non-zero, so
  the dispatch step refuses an incomplete plan. A branch bind must state its
  ``selection``, so skipping the choice cannot silently select the generic composition.
  With ``coverage`` (branch review on content basis only), every file of the
  resolved perimeter (``grounding.conclusion_paths``) gets one cell per planned
  reviewer of the default scope, and each such job becomes one job per group of
  its open files under a byte budget, with ``paths`` and a single JSON result at
  ``output_path``. Stack reviewers (TypeScript, React, Python, Tauri, Stripe) skip only files
  that clearly lack their stack; a requested file absent from the inventory stays
  open without a job. ``coverage`` also needs ``map``: the ``changes.json`` the map's
  freshness gate wrote for the run ``coverage.files`` came from, or ``null`` to withhold
  the map. Each discovery group job then lists that run's code-review documents by path
  and digest (``map``); a stale or foreign run refuses to bind.
- ``estimate``: token-only cache-aware estimate (``input``, ``cache_creation``,
  ``cache_read``, ``output`` and ``verification_cap``, low-high range, model-agnostic)
  from a prepared review.
- ``account``: after the delivery barrier, each group job's result at
  ``output_path`` closes its cells. A cell is ``covered`` only when the result is
  bound to its job, delivered, complete for every member, lists the job's ``map``
  documents in ``read`` or ``partial`` while they still match their digests, and
  lists the file in ``read`` and not in ``partial``; every other assigned cell stays
  ``open`` with the reason. Exit 0 means the account succeeded, not that the review
  is complete.

Usage:

    python composition.py catalog [--plugin-root DIR] --out CATALOG.json
    python composition.py bind --roster ROSTER.json --bindings BINDINGS.json [--plugin-root DIR] --out PREPARED-REVIEW.json
    python composition.py estimate --prepared PREPARED-REVIEW.json [--plugin-root DIR]
    python composition.py account --prepared PREPARED-REVIEW.json --out COVERAGE.json
"""

from __future__ import annotations

import argparse
import fnmatch
import functools
import hashlib
import json
import math
import os
import sqlite3
import sys
import tomllib
from collections import Counter
from pathlib import Path

from daodan.core import confinement, passive, review_experience, review_roster
from daodan.core.run_store import _run_context, store_of

ROSTER_SCHEMA = review_roster.SCHEMA
SCHEMA = review_roster.PREPARED_SCHEMA
COVERAGE_SCHEMA = "daodan/review-coverage/v1"
TOKEN_ESTIMATE_SCHEMA = "daodan/token-estimate/v1"
FILES_SCHEMA = "codebase-map/files/v1"
PLUGIN = "senior-review"
COMMON = Path("reviewer-common.md")
# The map's own route for a code review (plugins/codebase-map/skills/map/references/phase-7.md:67);
# every depth writes both.
REVIEW_DOCUMENTS = ("02-interfaces.md", "05-risks.md")
DEFAULT_ROOT = Path(__file__).resolve().parents[1] / "review"  # the catalog, its roles and contracts
AUTOMATIC_SOURCES = {"computed-roster", "code-review-floor"}
# Source bytes per group job, calibrated by https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/whole-source-coverage. It
# sizes the groups; it neither bounds token cost nor sets the host's parallelism.
GROUP_BYTES = 120_000
# Token-only estimation constants (model-agnostic; never price USD).
BYTES_PER_TOKEN = 4
WORKER_BASE_TOKENS = 20_000  # measured isolated-worker initial context (18k-20k tokens)
FALLBACK_ROLE_BYTES = 1_500
UNKNOWN_CONTEXT_BYTES = 4096  # stated planning assumption when the inventory lacks a file size
VERIFICATION_CAP_RATIO = 0.25  # matches dynamic verification cost guard (25% of discovery)
WAVE_SIZE = 20
SCRIPT_LANGUAGES = {"javascript", "typescript", "vue", "svelte"}
TS_SUFFIXES = {".ts", ".tsx", ".mts", ".cts"}
PYTHON_SUFFIXES = {".py", ".pyi"}
RUST_SUFFIXES = {".rs"}
TSCONFIGS = ("tsconfig.json", "tsconfig.*.json", "jsconfig.json", "jsconfig.*.json")
CARGO_FILES = ("cargo.toml", "cargo.lock")
PYTHON_CONFIGS = {
    "python": ("pyproject.toml",), "setuptools": ("setup.py", "setup.cfg"), "pip": ("requirements*.txt",),
    "pipenv": ("pipfile",), "poetry": ("poetry.lock",), "uv": ("uv.lock",), "tox": ("tox.ini",),
    "mypy": ("mypy.ini",), "pytest": ("pytest.ini",), "ruff": ("ruff.toml",),
}
RUST_CONFIGS = ("rust-toolchain", "rust-toolchain.toml", "clippy.toml", ".clippy.toml")
STACK_CONFIGS = {
    "typescript": (*TSCONFIGS, "package.json"),
    "react": ("package.json",),
    "python": tuple(name for names in PYTHON_CONFIGS.values() for name in names),
    # Edition, rust-version and the release profile's overflow-checks and panic live here.
    "rust": (*CARGO_FILES, *RUST_CONFIGS),
}
PROJECT_FILES = {
    **PYTHON_CONFIGS, "npm": STACK_CONFIGS["react"], "cargo": CARGO_FILES,
    "typescript": (*TSCONFIGS, *(f"*{suffix}" for suffix in TS_SUFFIXES)),
    "python": (*PYTHON_CONFIGS["python"], *(f"*{suffix}" for suffix in PYTHON_SUFFIXES)),
    "rust": (*RUST_CONFIGS, *(f"*{suffix}" for suffix in RUST_SUFFIXES)),
}


def _is_stack_config(path: str, stack: str) -> bool:
    name = Path(path).name.lower()
    return any(fnmatch.fnmatchcase(name, pattern) for pattern in STACK_CONFIGS[stack])
REACT_PACKAGES = ("react", "react-dom")
MISSING = "missing from map inventory"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@functools.cache
def input_modes() -> tuple:
    """The closed `input_mode` enum of this provider's reviewer-binding contract, read once."""
    contract = DEFAULT_ROOT / "contracts/reviewer-binding.toml"
    try:
        return tuple(tomllib.loads(contract.read_text(encoding="utf-8"))["fields"]["input_mode"]["values"])
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise ValueError(f"cannot read the input_mode enum of {contract.name}: {error}") from error


def load_catalog(plugin_root: Path) -> dict:
    manifest = tomllib.loads((plugin_root / "catalog.toml").read_text(encoding="utf-8"))
    compositions = {f"{PLUGIN}:{name}": list(table["members"])
                    for name, table in manifest.get("reviewers", {}).get("compositions", {}).items()}
    entries = []
    for name in manifest["components"]["roles"]:
        identity = f"{PLUGIN}:{name}"
        if identity in compositions:
            entries.append({"id": identity, "kind": "composition", "members": compositions[identity]})
        else:
            # No `members` key: review_roster.py treats its presence as a composition.
            entries.append({"id": identity, "kind": "role", "file": (Path("roles") / f"{name}.md").as_posix()})
    return {"schema": "daodan/reviewer-catalog/v1", "plugin": PLUGIN, "entries": entries}


def leaf_roles(identity: str, entries: dict, trail: tuple = (), *, excluded=()) -> list[str]:
    """Expand a composition to its leaf roles in first-seen order; a cycle is an error."""
    if identity in excluded:
        return []
    if identity in trail:
        raise ValueError("cyclic composition: " + " -> ".join((*trail, identity)))
    entry = entries.get(identity)
    if entry is None or entry["kind"] == "role":
        return [identity]
    leaves: list[str] = []
    for member in entry["members"]:
        for leaf in leaf_roles(member, entries, (*trail, identity), excluded=excluded):
            if leaf not in leaves:
                leaves.append(leaf)
    return leaves


def apply_selection(roster: dict, selection) -> dict:
    """Make Phase 1's choice the roster; only obligations with a source of their own survive it."""
    branch = roster.get("shape") == "branch"
    if selection is None and branch:
        raise ValueError('bindings.selection is required for branch: the reviewers Phase 1 chose, '
                         'or "automatic" for a variant or document kind without that choice')
    if selection is None or selection == "automatic":
        return roster
    if not branch:
        raise ValueError("only a branch review takes a selection")
    if not isinstance(selection, list) or not selection or not all(isinstance(r, str) and r for r in selection):
        raise ValueError('bindings.selection must be a non-empty list of catalog identities or "automatic"')
    kept = [item for item in roster.get("required_specialists", [])
            if not all(isinstance(e, dict) and e.get("source") in AUTOMATIC_SOURCES for e in item.get("evidence", []))]
    return {**roster, "roster": list(selection), "required_specialists": kept,
            "selection": {"reviewers": list(selection),
                          "superseded": [r for r in roster.get("roster", []) if r not in selection]}}


def pack(rows: list[dict], budget: int, *, preserve_order: bool = False) -> list[list[dict]]:
    """Pack in path order, or in the order supplied by the flow. A larger file stands alone."""
    groups: list[list[dict]] = []
    size = 0
    if not preserve_order:
        rows = sorted(rows, key=lambda item: item["path"])
    for row in rows:
        if groups and size + row["size"] <= budget:
            groups[-1].append(row)
            size += row["size"]
        else:
            groups.append([row])
            size = row["size"]
    return groups


def source_matches(root: Path, path: str, digest: str) -> bool:
    """Check current source bytes, including files with unchanged size and mtime."""
    try:
        file = confinement.safe_subpath(root, path)
        data = confinement.read_source(root, file, file.stat().st_size)
        return data is not None and hashlib.sha256(data[1]).hexdigest() == digest
    except (OSError, ValueError):
        return False


def coverage_scope(roster: dict, coverage: dict, entries: dict) -> dict:
    """Validated coverage bindings and the facts the cells need, read once."""
    if not isinstance(coverage, dict):
        raise ValueError("coverage must be an object with files, root and budget")
    if roster.get("shape") != "branch" or roster.get("review_basis") != "content":
        raise ValueError("coverage applies only to a branch review on content basis")
    budget = coverage.get("budget", GROUP_BYTES)
    if isinstance(budget, bool) or not isinstance(budget, int) or budget <= 0:
        raise ValueError("coverage.budget must be a positive number of bytes")
    requested = roster.get("grounding", {}).get("conclusion_paths")
    if not isinstance(requested, list) or not all(isinstance(path, str) for path in requested):
        raise ValueError("coverage needs grounding.conclusion_paths: the resolved perimeter, never implied")
    try:
        files = Path(coverage["files"])
        payload = json.loads(files.read_text(encoding="utf-8"))
    except (KeyError, TypeError, OSError, ValueError) as error:
        raise ValueError(f"coverage.files must name the FILES.json of snapshot.py files: {error}") from None
    if not isinstance(payload, dict) or payload.get("schema") != FILES_SCHEMA:
        raise ValueError("coverage.files schema is not " + FILES_SCHEMA)
    inventory = {row["path"]: row for row in payload.get("files", [])}
    ordered = sorted(inventory)
    paths: set[str] = set()
    for entry in requested:
        # A directory entry selects its inventoried files; an entry selecting none stays as a missing path.
        under = [entry] if entry in inventory else [path for path in ordered if review_roster.in_scope(path, [entry])]
        paths.update(under or [entry])
    root = Path(coverage.get("root", ".")).resolve()
    for path in sorted(paths & inventory.keys()):
        if not source_matches(root, path, inventory[path].get("sha256")):
            raise ValueError(f"inventory file missing or changed: {path}; refresh the map")
    # Paths named by an obligation's evidence keep a stack reviewer's check; configuration sources keep everyone's.
    configured: list[str] = []
    obliged: dict[str, list[str]] = {}
    for item in roster.get("required_specialists", []):
        for evidence in item.get("evidence", []):
            if isinstance(evidence, dict) and isinstance(evidence.get("path"), str):
                obliged.setdefault(item.get("specialist_id"), []).append(evidence["path"])
                if evidence.get("source") == "configurations":
                    configured.append(evidence["path"])
    stacks = {**review_roster.LANGUAGE_ROLE, **review_roster.TECHNOLOGY_ROLE}
    supplied_units, flow_units = coverage.get("units", []), None
    if isinstance(supplied_units, str):
        # The file `daodan flows units` printed: its units, and the links they cut for the jobs that hold an end.
        flow_units = Path(supplied_units).resolve().as_posix()
        try:
            supplied_units = json.loads(Path(supplied_units).read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            raise ValueError(f"coverage.units must name the output of flows units: {error}") from None
        if not isinstance(supplied_units, dict):
            raise ValueError("coverage.units must name the output of flows units: not an object")
    units, cuts = bound_units(supplied_units)
    has_ts = any(
        row.get("language") == "typescript"
        or Path(path).suffix.lower() in TS_SUFFIXES
        or Path(path).name.lower().startswith("tsconfig")
        for path, row in inventory.items()
    )
    return {"files": files.resolve().as_posix(), "manifest": payload.get("manifest"), "root": root, "budget": budget,
            "inventory": inventory, "units": units, "cuts": cuts, "flow_units": flow_units,
            "paths": sorted(paths), "configured": configured, "obliged": obliged, "texts": {}, "has_ts": has_ts,
            "stack_of": {leaf: stack for stack, role in stacks.items() for leaf in leaf_roles(role, entries)}}


def bound_units(supplied) -> tuple[list[tuple[list[str], list[str]]], list[dict]]:
    """The units as files and context, and the links they cut: from what `flows units` prints (its `units` and
    `cuts`), or from a list of unit records or path lists, which carries no cut."""
    cuts: list[dict] = []
    if isinstance(supplied, dict):
        try:
            supplied, cuts = supplied["units"], supplied["cuts"]
        except KeyError as error:
            raise ValueError(f"coverage.units must name the output of flows units: {error}") from None
        if not isinstance(cuts, list) or not all(isinstance(cut, dict) and _cut_files(cut) for cut in cuts):
            raise ValueError("coverage.units cuts need an edge of two symbols, or a store's writer_file and reader_files")
    if not isinstance(supplied, list):
        raise ValueError("coverage.units must be a list, or the path of the output of flows units")
    units = []
    for unit in supplied:
        files_in_unit = unit.get("files") if isinstance(unit, dict) else unit
        context = unit.get("context", []) if isinstance(unit, dict) else []
        if not all(isinstance(items, list) and all(isinstance(path, str) for path in items)
                   for items in (files_in_unit, context)):
            raise ValueError("coverage.units entries need a path list or files and optional context lists")
        units.append((list(dict.fromkeys(files_in_unit)), context))
    return units, cuts


def flow_units(manifest: Path, perimeter: list[str], budget: int) -> dict:
    """What `daodan flows units <manifest> --perimeter ... --limit <budget>` prints, with the link rules recorded
    beside the snapshot: the perimeter's files in units that follow the map's flows, and the links the units cut.
    A run that cannot be queried is a ValueError with the reason."""
    from daodan.core import flows, snapshot  # the links' readers load only for a review that binds a map

    if gate := snapshot.query_gate(manifest):
        raise ValueError(f"run {gate.get('run_id')} cannot be queried: {gate.get('reason')}")
    rules = manifest.with_name("flow-rules.json")
    links = flows.cached_links(manifest, flows.load_rules(rules) if rules.is_file() else [])
    return flows.units(links, flows.file_sizes(manifest), perimeter, budget)


def _cut_files(cut: dict) -> list[str]:
    """The files a cut link of `flows.units` joins: the two ends of a flow's edge, or a store's writer and the readers
    apart from it. Empty when the record has neither form."""
    edge = cut.get("edge")
    if isinstance(edge, list) and len(edge) == 2 and all(isinstance(end, str) and "::" in end for end in edge):
        return [end.partition("::")[0] for end in edge]
    readers = cut.get("reader_files")
    if isinstance(cut.get("writer_file"), str) and isinstance(readers, list) and all(isinstance(f, str) for f in readers):
        return [cut["writer_file"], *readers]
    return []


def map_scope(value, cover: dict) -> dict:
    """The code-review documents of the map run ``coverage.files`` came from, by path and digest, once its freshness
    gate (``snapshot diff <run-folder> --out <dir> --verify``) wrote ``value``, its changes.json. A run not
    published, another run's change set and a ``full`` change set are refused: a stale map would read as current."""
    try:
        changes = json.loads(Path(value).read_text(encoding="utf-8"))
    except (TypeError, OSError, ValueError) as error:
        raise ValueError(f"bindings.map must name the changes.json of snapshot diff, or be null: {error}") from None
    manifest = cover["manifest"]
    if not isinstance(manifest, str) or store_of(Path(manifest)) is None:
        raise ValueError("bindings.map needs coverage.files listed from a map run's snapshot "
                         "(.daodan/map/runs/<run-id>/snapshot/); bind map null and state why")
    run_dir, _store, state = _run_context(Path(manifest).parent.parent)
    run_id = state["run_id"]
    if state.get("status") != "complete":
        raise ValueError(f"map run {run_id} is not complete; refresh the map, or bind map null and state why")
    if not isinstance(changes, dict) or changes.get("parent_run") != run_id:
        raise ValueError(f"bindings.map is not the change set of map run {run_id}, the run of coverage.files; "
                         f"run the freshness gate on {relative(run_dir.as_posix(), cover['root'].as_posix())}, "
                         "or bind map null and state why")
    recommendation = changes.get("recommendation")
    if recommendation not in ("none", "incremental"):
        reasons = "; ".join(str(reason) for reason in changes.get("reasons") or ()) or "no reason given"
        raise ValueError(f"map run {run_id} is not fresh ({recommendation}: {reasons}); "
                         "refresh the map, or bind map null and state why")
    claims = [claim for claim in changes.get("claims") or () if isinstance(claim, dict)]
    documents = []
    for name in REVIEW_DOCUMENTS:
        path = run_dir / name
        if not path.is_file():
            continue
        # Lines that cite code changed since the map: the worker does not use them.
        stale = sorted({claim["line"] for claim in claims
                        if claim.get("phase_file") == name and isinstance(claim.get("line"), int)})
        documents.append({"path": relative(path.as_posix(), cover["root"].as_posix()), "sha256": sha256(path),
                          "bytes": path.stat().st_size, **({"stale": stale} if stale else {})})
    if not documents:
        raise ValueError(f"map run {run_id} has none of {', '.join(REVIEW_DOCUMENTS)}; "
                         "refresh the map, or bind map null and state why")
    files = changes.get("files") if isinstance(changes.get("files"), dict) else {}
    return {"run_id": run_id, "changes": Path(value).resolve().as_posix(), "changes_sha256": sha256(Path(value)),
            "recommendation": recommendation, "documents": documents,
            "changed": {*(files.get("modified") or ()), *(files.get("removed") or ())}}


def _file_text(cover: dict, path: str) -> str:
    texts = cover["texts"]
    if path not in texts:
        texts[path] = (cover["root"] / path).read_text(encoding="utf-8", errors="replace")
    return texts[path]


def _imports_react(row: dict) -> bool:
    """Whether tree-sitter imports recorded in `snapshot.py files` reference React."""
    return any(
        isinstance(mod, str) and (mod in REACT_PACKAGES or mod.startswith(("react/", "react-dom/")))
        for mod in row.get("imports") or ()
    )


def _package_declares_react(cover: dict, path: str) -> bool:
    """Whether a package.json declares React in its dependency tables (parsed via stdlib json)."""
    try:
        manifest = json.loads(_file_text(cover, path))
    except ValueError:
        return False
    if not isinstance(manifest, dict):
        return False
    return any(
        isinstance(manifest.get(section), dict) and any(pkg in manifest[section] for pkg in REACT_PACKAGES)
        for section in ("dependencies", "devDependencies", "peerDependencies")
    )


def stack_skip(cover: dict, path: str, row: dict, stacks: set[str], keep: list[str]) -> str | None:
    """Why a stack-only reviewer skips the file, or None when the file keeps the check."""
    if review_roster.in_scope(path, keep):
        return None
    suffix = Path(path).suffix.lower()
    language = row.get("language")
    if "typescript" in stacks:
        if language == "typescript" or suffix in TS_SUFFIXES or _is_stack_config(path, "typescript"):
            return None
        if cover.get("has_ts") and language in SCRIPT_LANGUAGES:
            return None
    if "react" in stacks:
        if review_roster.FRAMEWORK_BY_SUFFIX.get(suffix) == "react":
            return None
        if language in SCRIPT_LANGUAGES and _imports_react(row):
            return None
        if _is_stack_config(path, "react") and _package_declares_react(cover, path):
            return None
    if "python" in stacks:
        if language == "python" or suffix in PYTHON_SUFFIXES or _is_stack_config(path, "python"):
            return None
    if "rust" in stacks:
        if language == "rust" or suffix in RUST_SUFFIXES or _is_stack_config(path, "rust"):
            return None
    for stack in stacks & review_roster.SIGNAL_PATTERNS.keys():  # a technology: its paths, or its API in the file
        if stack in review_roster.SIGNAL_PATHS and review_roster.SIGNAL_PATHS[stack].search(path):
            return None
        if review_roster.SIGNAL_PATTERNS[stack].search(_file_text(cover, path)):
            return None
    return f"no {', '.join(sorted(stacks))} sign in file"


def reviewer_cells(cover: dict, role: str, members: list[str]) -> list[dict]:
    """One cell per perimeter path for this reviewer: open, or not-applicable with its reason."""
    stack_of = cover["stack_of"]
    stacks = {stack_of[member] for member in members} if all(member in stack_of for member in members) else set()
    keep = cover["configured"] + [path for identity in (role, *members) for path in cover["obliged"].get(identity, [])]
    cells = []
    for path in cover["paths"]:
        row = cover["inventory"].get(path)
        cell = {"path": path, "reviewer": role, "sha256": row["sha256"] if row else None,
                "status": "open", "job_id": None, "note": "" if row else MISSING}
        reason = stack_skip(cover, path, row, stacks, keep) if row and stacks else None
        if reason:
            cell.update(status="not-applicable", note=reason)
        cells.append(cell)
    return cells


def coverage_groups(cover: dict, pending: dict):
    """Assign each open file once. Shared flow members remain readable from the other jobs, and so do the other ends
    of the links the units cut."""
    inventory, budget = cover["inventory"], cover["budget"]
    units = cover["units"]
    assigned = set()
    groups = []
    for members, _ in units:
        owned = [inventory[path] for path in members if path in pending and path not in assigned]
        groups.extend(pack(owned, budget, preserve_order=True))
        assigned.update(row["path"] for row in owned)
    groups.extend(pack([inventory[path] for path in pending if path not in assigned], budget))

    owner = {row["path"]: index for index, group in enumerate(groups) for row in group}
    occurrences = Counter(path for members, _ in units for path in members)
    allowed = set(cover["paths"]) & inventory.keys()
    contexts = [set() for _ in groups]
    for members, context in units:
        references = (set(context) | {p for p in members if occurrences[p] > 1}) & allowed
        for index in {owner[p] for p in members if p in owner}:
            contexts[index].update(references)
    for group, context in zip(groups, contexts):
        held = {row["path"] for row in group}
        # A cut link reaches the job that holds one of its ends and not all of them; the other ends are context.
        links, seen = [], set()
        for cut in cover["cuts"]:
            ends = set(_cut_files(cut))
            link = json.dumps({key: value for key, value in cut.items() if key != "entry"}, sort_keys=True)
            if held & ends and not held >= ends and link not in seen:  # one edge in several entries' flows is one link
                seen.add(link)
                links.append(cut)
        context.update(file for cut in links for file in _cut_files(cut) if file in allowed)
        yield group, sorted(context.difference(held)), links


def deduplicate_plan(plan: list[dict], stack_leaves: set[str]) -> list[dict]:
    """Assign each leaf specialist to at most one job per scope: full-scope before stack-only,
    then the most focused (fewest leaves) role, then original roster order. Drops subsumed jobs."""
    indexed = list(enumerate(plan))
    by_scope: dict[str, list[tuple[int, dict]]] = {}
    for item in indexed:
        by_scope.setdefault(item[1]["scope_id"], []).append(item)

    winners: dict[tuple[str, str], int] = {}
    for scope_id, group in by_scope.items():
        # Full-scope jobs outrank stack-only jobs so a stack filter never drops a shared leaf.
        ordered = sorted(
            group,
            key=lambda item: (
                bool(item[1]["members"]) and all(m in stack_leaves for m in item[1]["members"]),
                len(item[1]["members"]),
                item[0],
            ),
        )
        for index, job in ordered:
            for member in job["members"]:
                winners.setdefault((scope_id, member), index)

    deduped: list[dict] = []
    for index, job in indexed:
        scope_id = job["scope_id"]
        kept = [m for m in job["members"] if winners.get((scope_id, m)) == index]
        if kept or not job["members"]:
            deduped.append({**job, "members": kept})
    return deduped


def bind(roster: dict, bindings: dict, plugin_root: Path) -> dict:
    if roster.get("schema") != ROSTER_SCHEMA:
        raise ValueError("roster schema is not " + ROSTER_SCHEMA)
    roster = apply_selection(roster, bindings.get("selection"))
    grounding = roster.get("grounding", {})
    candidate = bindings.get("candidate")
    if candidate is None or (grounding.get("candidate") and grounding["candidate"] != candidate):
        raise ValueError("bindings.candidate must equal the roster's grounding candidate")
    if "knowledge_selection" not in bindings:
        raise ValueError("bindings.knowledge_selection is required; use \"\" for an explicit empty selection")
    output_dir = bindings.get("output_dir", "jobs")
    default_mode = bindings.get("input_mode", "independent")
    scopes = bindings.get("scopes", {})
    default_scope = grounding.get("scope_id") or roster.get("id") or "candidate"
    for mode in [default_mode, *(scope.get("input_mode", default_mode) for scope in scopes.values())]:
        if mode not in input_modes():
            raise ValueError(f"unsupported input_mode {mode!r}; expected one of {list(input_modes())}")

    catalog = load_catalog(plugin_root)
    entries = {row["id"]: row for row in catalog["entries"]}
    cover = coverage_scope(roster, bindings["coverage"], entries) if bindings.get("coverage") is not None else None
    if cover is not None and "map" not in bindings:
        raise ValueError("bindings.map is required with coverage: the changes.json of the map's freshness gate, "
                         "or null to withhold the map")
    if cover is None and bindings.get("map") is not None:
        raise ValueError("bindings.map needs coverage: only a coverage review binds the map to its jobs; "
                         "without coverage bind map null")
    review_map = map_scope(bindings["map"], cover) if cover is not None and bindings["map"] is not None else None
    map_tools = bindings.get("map_tools", review_map is not None)  # on with a bound map; false withholds them
    if not isinstance(map_tools, bool) or map_tools and review_map is None:
        raise ValueError("bindings.map_tools is true or false, and true needs a bound map: its queries answer on that run")
    by_flows = bindings.get("flow_units", review_map is not None)  # on with a bound map; false groups by path
    if not isinstance(by_flows, bool) or by_flows and review_map is None:
        raise ValueError("bindings.flow_units is true or false, and true needs a bound map: the units follow its flows")
    common_path = plugin_root / COMMON
    common = {"path": COMMON.as_posix(), "sha256": sha256(common_path)}
    gaps: list[str] = list(roster.get("gaps", []))
    if by_flows and not cover["units"]:  # units the caller bound stay as bound
        # The bind computes them: a step left to the coordinator can be skipped, and the review then groups by path.
        manifest = Path(cover["manifest"])
        try:
            cover["units"], cover["cuts"] = bound_units(
                flow_units(manifest, grounding["conclusion_paths"], cover["budget"]))
            cover["flow_units"] = manifest.resolve().as_posix()
        except (OSError, KeyError, ValueError, sqlite3.Error) as error:
            gaps.append(f"flow units withheld: {error}")
    jobs: list[dict] = []
    # Changeset jobs have no coverage groups. Pass the affected source locations
    # to the job that actually owns the leaf after selection and deduplication.
    consumer_paths: dict[tuple[str, str], set[str]] = {}
    admitted = set(grounding.get("read_scope", [])) - set(grounding.get("conclusion_paths", []))
    if roster.get("review_basis") == "changeset":
        for item in roster.get("required_specialists", []):
            for entry in item.get("evidence", []):
                if isinstance(entry, dict) and entry.get("source") in ("dependency-impact", "dependency-manifest", "dependency-unit"):
                    paths = admitted.intersection(entry.get("context_paths", []))
                    for leaf in leaf_roles(item["specialist_id"], entries):
                        consumer_paths.setdefault((item["scope_id"], leaf), set()).update(paths)

    passive_members = set(leaf_roles(review_roster.SIGNAL_ROLE["trust"], entries)) if grounding.get("passive") else set()

    def scope_of(scope_id: str) -> dict:
        scope = scopes.get(scope_id, {})
        return {"input_mode": scope.get("input_mode", default_mode),
                "permissions": scope.get("permissions", "read-only"),
                "output_dir": scope.get("output_dir", output_dir)}

    def sources(members: list[str]) -> tuple[dict, list[str], str]:
        source_bindings: dict[str, dict] = {}
        unbound: list[str] = []
        for member in members:
            entry = entries.get(member)
            path = plugin_root / entry["file"] if entry and entry.get("file") else None
            if path is None or not path.is_file():
                unbound.append(member)
                continue
            source_bindings[member] = {"path": entry["file"], "sha256": sha256(path)}
        digest = hashlib.sha256()
        for member in sorted(source_bindings):
            digest.update(f"{member}\n{source_bindings[member]['sha256']}\n".encode())
        digest.update(f"common\n{common['sha256']}\n".encode())
        return source_bindings, unbound, digest.hexdigest()

    def add_job(role: str, scope_id: str, members: list[str], group: list[dict] | None = None,
                context_paths: list[str] | None = None, cut_links: list[dict] | None = None) -> str:
        scope = scope_of(scope_id)
        source_bindings, unbound, body = sources(members)
        for member in unbound:
            gaps.append(f"specialist absent from catalog or role file missing: {member} (job for {role}, scope {scope_id})")
        job_id = f"job-{len(jobs) + 1:02d}"
        output = f"{scope['output_dir'].rstrip('/')}/{job_id}"
        job = {
            "job_id": job_id, "role": role, "specialist_ids": members, "scope_id": scope_id,
            "input_mode": scope["input_mode"], "permissions": scope["permissions"],
            "candidate": candidate, "knowledge_selection": bindings["knowledge_selection"],
            "source_bindings": source_bindings, "body_sha256": body, "output_path": f"{output}.md",
            "status": "unbound" if unbound else "bound", "unbound": unbound,
        }
        if group is None:
            locations = sorted({p for m in members for p in consumer_paths.get((scope_id, m), ())})
            if (scope_id == default_scope and scope["input_mode"] == "independent"
                    and passive_members.intersection(members)):
                job["passive"] = grounding["passive"]
                locations = sorted(set(locations) | (admitted & {
                    item["handler"].partition("::")[0] for item in job["passive"]}))
            if locations:
                job["context_paths"] = locations
        else:
            # A group job concludes on its paths and delivers one JSON reviewer-result.
            job.update(paths=[row["path"] for row in group], bytes=sum(row["size"] for row in group),
                       output_path=f"{output}.json")
            if context_paths:
                job["context_paths"] = context_paths
            if cut_links:
                job["cut_links"] = cut_links
            if job["bytes"] > cover["budget"]:
                job["over_budget_bytes"] = job["bytes"] - cover["budget"]
        if paths := job.get("context_paths"):
            sizes = grounding.get("context_sizes", {})
            rows = []
            unknown = 0
            for path in paths:
                size = cover["inventory"][path]["size"] if group is not None else sizes.get(path)
                if type(size) is not int or size < 0:
                    unknown += 1
                    size = UNKNOWN_CONTEXT_BYTES
                rows.append({"path": path, "size": size})
            budget = cover["budget"] if group is not None else GROUP_BYTES
            # Consecutive counts partition context_paths, without duplicating paths or splitting the job.
            batches = pack(rows, budget, preserve_order=True)
            job.update(context_bytes=sum(r["size"] for r in rows), context_unknown=unknown,
                       context_batches=[len(batch) for batch in batches])
            if any(row["size"] > budget for row in rows):
                gaps.append(f"{job_id}: individual context file exceeds {budget} bytes, disclose any partial read")
        jobs.append(job)
        return job_id

    # Plan first: one job per roster identity, then one per uncovered required
    # specialist. Light folds the required specialists into its single job.
    plan: list[dict] = []
    excluded = set(grounding.get("excluded_specialists", ()))
    for role in roster.get("roster", []):
        if role not in entries:
            gaps.append(f"roster identity absent from catalog: {role}")
        members = leaf_roles(role, entries, excluded=excluded)
        if members:
            plan.append({"role": role, "scope_id": default_scope, "members": members})

    def covered(identity: str, scope_id: str) -> bool:
        return any(job["scope_id"] == scope_id and identity in job["members"] for job in plan)

    for item in roster.get("required_specialists", []):
        identity, scope_id = item["specialist_id"], item.get("scope_id", default_scope)
        missing = [m for m in leaf_roles(identity, entries) if not covered(m, scope_id)]
        if not missing:
            continue
        if roster.get("shape") == "light" and plan and plan[0]["scope_id"] == scope_id:
            plan[0]["members"] += missing
        else:
            plan.append({"role": identity, "scope_id": scope_id, "members": missing})

    if roster.get("shape") == "light" and len(plan) != 1:
        raise ValueError(f"light requires exactly one discovery job, got {len(plan)}; use branch review")
    if len(plan) > 1:
        stacks = {**review_roster.LANGUAGE_ROLE, **review_roster.TECHNOLOGY_ROLE}
        stack_leaves = {leaf for role in stacks.values() for leaf in leaf_roles(role, entries)}
        plan = deduplicate_plan(plan, stack_leaves)
    cells: list[dict] = []
    reviewers: dict[str, str] = {}
    for job in plan:
        if cover is None or job["scope_id"] != default_scope:
            add_job(job["role"], job["scope_id"], job["members"])
            continue
        # The job becomes one job per group of its open, inventoried files; with none it has no job.
        own = reviewer_cells(cover, job["role"], job["members"])
        cells += own
        reviewers[job["role"]] = sources(job["members"])[2]
        pending = {cell["path"]: cell for cell in own if cell["status"] == "open" and cell["sha256"] is not None}
        for group, context_paths, cut_links in coverage_groups(cover, pending):
            job_id = add_job(job["role"], job["scope_id"], job["members"], group, context_paths, cut_links)
            for row in group:
                pending[row["path"]]["job_id"] = job_id
    if review_map is not None:
        # A passive alert goes to the reviewer whose files hold its handler, beside the map; the flow card is the map's.
        alerts, passive_gaps = passive.held(cover["manifest"], review_map.pop("changed"))
        gaps += passive_gaps
        discovery = {job_id for job_id, _members in review_experience.discovery_jobs({"jobs": jobs})}
        for job in jobs:
            if "paths" in job and job["job_id"] in discovery:
                job["map"] = review_map["documents"]
                if map_tools:  # the job runs on the worker that may query this run (`isolated-worker-map`)
                    job["map_run"] = review_map["run_id"]
                if own := [item for item in alerts if item["handler"].partition("::")[0] in job["paths"]]:
                    job["passive"] = own
    elif cover is not None:
        gaps.append("map withheld: no job carries the Codebase Map")
    result = {**roster, "schema": SCHEMA, "roster_schema": ROSTER_SCHEMA, "common": common,
              "catalog_sha256": sha256(plugin_root / "catalog.toml"), "jobs": jobs,
              "gaps": list(dict.fromkeys(gaps))}
    if cover is not None:
        result["coverage"] = {"schema": COVERAGE_SCHEMA, "files": cover["files"], "root": cover["root"].as_posix(),
                              "budget": cover["budget"], "reviewers": reviewers, "cells": cells}
        if cover["flow_units"]:
            result["coverage"]["flow_units"] = cover["flow_units"]
        result["map"] = review_map
    result["token_estimate"] = estimate_tokens(result, plugin_root)
    return result


def _bucket(input_tokens: int, cache_creation: int, cache_read: int, output_tokens: int) -> dict[str, int]:
    return {
        "input": input_tokens,
        "cache_creation": cache_creation,
        "cache_read": cache_read,
        "output": output_tokens,
        "total": input_tokens + cache_creation + cache_read + output_tokens,
    }


def _add_buckets(*buckets: dict[str, int]) -> dict[str, int]:
    return _bucket(
        sum(b["input"] for b in buckets),
        sum(b["cache_creation"] for b in buckets),
        sum(b["cache_read"] for b in buckets),
        sum(b["output"] for b in buckets),
    )


def _scale_bucket(bucket: dict[str, int], ratio: float) -> dict[str, int]:
    return _bucket(
        int(round(bucket["input"] * ratio)),
        int(round(bucket["cache_creation"] * ratio)),
        int(round(bucket["cache_read"] * ratio)),
        int(round(bucket["output"] * ratio)),
    )


def _file_bytes(root: Path, rel: str | None, fallback: int) -> int:
    if not rel:
        return fallback
    path = root / rel
    try:
        return path.stat().st_size if path.is_file() else fallback
    except OSError:
        return fallback


def estimate_tokens(prepared: dict, plugin_root: Path = DEFAULT_ROOT) -> dict:
    """Model-agnostic token estimate (`input`, `cache_creation`, `cache_read`, `output`), low-high range.

    Accounts for multi-turn KV cache re-reads per worker, coordinator turns, and the 25% dynamic
    verification cap. Never estimates currency or embeds model pricing tables.
    """
    plugin_root = Path(plugin_root)
    jobs = [job for job in (prepared.get("jobs") or []) if isinstance(job, dict)]
    common_rel = (prepared.get("common") or {}).get("path") if isinstance(prepared.get("common"), dict) else COMMON.as_posix()
    common_bytes = _file_bytes(plugin_root, common_rel, FALLBACK_ROLE_BYTES)
    has_bytes = any("bytes" in job for job in jobs)
    fallback_paths = len(((prepared.get("grounding") or {}).get("conclusion_paths")) or ())

    zero = _bucket(0, 0, 0, 0)
    disc_low, disc_high = zero, zero
    total_source_bytes = context_bytes = unknown_context = 0

    for job in jobs:
        source_bytes = max(0, int(job.get("bytes") or 0))
        total_source_bytes += source_bytes
        count = len(job.get("context_paths", ()))
        extra = job.get("context_bytes", count * UNKNOWN_CONTEXT_BYTES)
        context_bytes += extra
        unknown_context += job.get("context_unknown", count)
        source_tokens = (source_bytes + extra) // BYTES_PER_TOKEN
        n_files = len(job.get("paths") or ()) or max(1, fallback_paths)
        n_files += count
        bindings = job.get("source_bindings") if isinstance(job.get("source_bindings"), dict) else {}
        role_bytes = common_bytes + sum(
            _file_bytes(plugin_root, (row or {}).get("path"), FALLBACK_ROLE_BYTES)
            for row in bindings.values()
        )
        # The map documents are read whole before the job's paths, like the role files.
        map_bytes = sum(int((document or {}).get("bytes") or 0) for document in job.get("map") or ())
        initial = WORKER_BASE_TOKENS + ((role_bytes + map_bytes) // BYTES_PER_TOKEN)

        low_turns = 3 + math.ceil(n_files / 10)
        high_turns = 6 + math.ceil(n_files / 4)
        low_out = 1_500 + 60 * n_files
        high_out = 3_000 + 150 * n_files
        avg_ctx = initial + int(0.65 * source_tokens)

        disc_low = _add_buckets(
            disc_low,
            _bucket(low_turns * 50, initial + source_tokens + low_out, (low_turns - 1) * avg_ctx, low_out),
        )
        disc_high = _add_buckets(
            disc_high,
            _bucket(high_turns * 50, initial + source_tokens + high_out, (high_turns - 1) * avg_ctx, high_out),
        )

    ver_low = _scale_bucket(disc_low, VERIFICATION_CAP_RATIO)
    ver_high = _scale_bucket(disc_high, VERIFICATION_CAP_RATIO)

    if jobs:
        waves = max(1, math.ceil(len(jobs) / WAVE_SIZE))
        c_low_turns = 6 + 2 * waves
        c_high_turns = 10 + 4 * waves
        c_low_ctx = min(120_000, 35_000 + 800 * len(jobs))
        c_high_ctx = min(160_000, 55_000 + 1_200 * len(jobs))
        c_low_out = 2_000 + 150 * len(jobs)
        c_high_out = 4_000 + 300 * len(jobs)
        coord_low = _bucket(c_low_turns * 50, c_low_ctx + c_low_out, (c_low_turns - 1) * c_low_ctx, c_low_out)
        coord_high = _bucket(c_high_turns * 50, c_high_ctx + c_high_out, (c_high_turns - 1) * c_high_ctx, c_high_out)
    else:
        coord_low, coord_high = zero, zero

    return {
        "schema": TOKEN_ESTIMATE_SCHEMA,
        "unit": "tokens",
        "jobs": len(jobs),
        "source_bytes": total_source_bytes,
        "source_bytes_known": has_bytes and all("bytes" in job for job in jobs),
        "context_bytes": context_bytes,
        "context_unknown": unknown_context,
        "assumptions": {
            "worker_base_tokens": WORKER_BASE_TOKENS,
            "bytes_per_token": BYTES_PER_TOKEN,
            "unknown_context_bytes_per_file": UNKNOWN_CONTEXT_BYTES,
            "verification_cap_ratio": VERIFICATION_CAP_RATIO,
            "pricing": "omitted (model-agnostic; multiply each token bucket by your model's rates)",
        },
        "discovery": {"low": disc_low, "high": disc_high},
        "verification_cap": {"low": ver_low, "high": ver_high},
        "coordinator": {"low": coord_low, "high": coord_high},
        "total": {
            "low": _add_buckets(disc_low, ver_low, coord_low),
            "high": _add_buckets(disc_high, ver_high, coord_high),
        },
    }


def relative(path: str, root: str) -> str:
    """A reported path as a root-relative POSIX path; one outside the root stays absolute and matches nothing."""
    text = path.replace("\\", "/")
    base = root.replace("\\", "/").rstrip("/") + "/"
    if os.path.normcase(text).startswith(os.path.normcase(base)):
        text = text[len(base):]
    while text.startswith("./"):
        text = text[2:]
    return text


def delivery_problem(job: dict, result) -> str | None:
    """Why a group job's result cannot close its cells, or None when it can."""
    if result is None:
        return "no result file"
    if not isinstance(result, dict):
        return "invalid result: not a JSON object"
    ids = result.get("specialist_ids")
    bound = {"job_id": job["job_id"], "reviewer": job["role"], "scope_id": job["scope_id"],
             "candidate": job["candidate"], "body_sha256": job["body_sha256"]}
    if (any(result.get(key) != value for key, value in bound.items()) or not isinstance(ids, list)
            or sorted(ids, key=str) != sorted(job["specialist_ids"])):
        return "invalid result: bound to another job, reviewer, members, scope, candidate or body"
    read, partial = result.get("read"), result.get("partial")
    if (not isinstance(read, list) or not all(isinstance(path, str) for path in read)
            or not isinstance(partial, dict)
            or not all(isinstance(path, str) and isinstance(reason, str) for path, reason in partial.items())):
        return "invalid result: read must list paths and partial map paths to reasons"
    if result.get("status") != "delivered":
        return "failed result"
    rows = result.get("member_results")
    if (not isinstance(rows, list) or len(rows) != len(job["specialist_ids"])
            or any(not isinstance(row, dict) for row in rows)):
        return "invalid result: expected one row per specialist"
    for record in (result, *rows):
        if not isinstance(record.get("gaps"), list):
            return "invalid result: expected a gaps list"
        for gap in record["gaps"]:
            if isinstance(gap, str) or isinstance(gap, dict) and "impact" not in gap:
                continue  # historical reports tie incomplete checks to partial or member coverage
            if (not isinstance(gap, dict) or gap.get("impact") not in ("required", "advisory")
                    or not isinstance(gap.get("reason"), str) or not gap["reason"].strip()
                    or ("path" in gap and not isinstance(gap["path"], str))
                    or ("remedy" in gap and not isinstance(gap["remedy"], str))):
                return "invalid result: malformed gap"
    for member in job["specialist_ids"]:
        own = [row for row in rows if row.get("specialist_id") == member]
        if len(own) != 1 or own[0].get("status") != "delivered" or own[0].get("coverage") != "complete":
            return f"incomplete checks: {member}"
    return None


def account(prepared: dict, deliveries: dict, root: Path) -> dict:
    """Account for each delivery against current source bytes. Any drift reopens the cell."""
    coverage = prepared.get("coverage")
    if not isinstance(coverage, dict) or not isinstance(coverage.get("cells"), list):
        raise ValueError("the prepared review has no coverage; bind it with coverage")
    base = Path(root).as_posix()
    # A bound document that changed since the bind is not the one the workers were given.
    bound = {document["path"]: document["sha256"]
             for job in prepared.get("jobs", []) for document in job.get("map", ())}
    changed = {path for path, digest in bound.items()
               if not (Path(root) / path).is_file() or sha256(Path(root) / path) != digest}
    current = {}
    root = Path(root).resolve()
    for cell in coverage["cells"]:
        key = cell["path"], cell.get("sha256")
        if key[1] and key not in current:
            current[key] = source_matches(root, *key)
    stale = {path for (path, _), matches in current.items() if not matches}
    verdicts = {}
    for job in prepared.get("jobs", []):
        if "paths" not in job:
            continue
        result = deliveries.get(job["job_id"])
        problem = delivery_problem(job, result)
        read = set() if problem else {relative(path, base) for path in result["read"]}
        partial = {} if problem else {relative(path, base): reason for path, reason in result["partial"].items()}
        # A required check on shared evidence applies to the whole job. A named assigned file
        # only reopens that file, even when the member completed every other check.
        if problem is None:
            for record in (result, *result["member_results"]):
                for gap in record["gaps"]:
                    if not isinstance(gap, dict) or gap.get("impact") != "required":
                        continue
                    path = relative(gap.get("path", ""), base)
                    reason = " · ".join(filter(None, (gap["reason"], gap.get("remedy"))))
                    if path in job["paths"]:
                        partial[path] = " · ".join(dict.fromkeys(filter(None, (partial.get(path), reason))))
                    else:
                        problem = "required check open: " + reason
        moved = [document["path"] for document in job.get("map", ()) if document["path"] in changed]
        unread = [document["path"] for document in job.get("map", ())
                  if document["path"] not in read and document["path"] not in partial]
        if moved and problem is None:
            problem = "map changed: " + ", ".join(moved)
        if unread and problem is None:
            problem = "map not read: " + ", ".join(unread)
        context = job.get("context_paths", ())
        if problem is None and (drift := stale.intersection(context)):
            problem = "context changed or unavailable: refresh and rebind " + ", ".join(sorted(drift))
        if problem is None and (missing := set(context) - read - partial.keys()):
            problem = "context not read: " + ", ".join(sorted(missing))
        shared = [document["path"] for document in job.get("map", ())] + list(context)
        if problem is None and (parts := [f"{path}: {partial[path]}" for path in shared if path in partial]):
            problem = "partial context: " + ", ".join(parts)
        verdicts[job["job_id"]] = problem, read, partial
    summary = {reviewer: {"covered": 0, "open": 0, "not-applicable": 0} for reviewer in coverage.get("reviewers", {})}
    cells = []
    for cell in coverage["cells"]:
        cell = dict(cell)
        if not current.get((cell["path"], cell.get("sha256")), True):
            cell.update(status="open", note="source changed or unavailable: refresh and rebind")
        elif cell["status"] == "open" and cell.get("job_id") in verdicts:
            problem, read, partial = verdicts[cell["job_id"]]
            if problem:
                cell["note"] = problem
            elif cell["path"] in partial:
                cell["note"] = "partial: " + partial[cell["path"]]
            elif cell["path"] in read:
                cell.update(status="covered", note="")
            else:
                cell["note"] = "not read"
        cells.append(cell)
        summary.setdefault(cell["reviewer"], {"covered": 0, "open": 0, "not-applicable": 0})[cell["status"]] += 1
    return {"schema": COVERAGE_SCHEMA, "cells": cells, "summary": summary}


def load_result(path: Path):
    """A job's result as parsed JSON; None when the file is absent; the error text when it is not JSON."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except (OSError, ValueError) as error:
        return f"unreadable: {error}"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--plugin-root", type=Path, default=DEFAULT_ROOT, help="directory holding catalog.toml")
    sub = parser.add_subparsers(dest="command", required=True)
    catalog_parser = sub.add_parser("catalog")
    catalog_parser.add_argument("--out", required=True)
    bind_parser = sub.add_parser("bind")
    bind_parser.add_argument("--roster", required=True)
    bind_parser.add_argument("--bindings", required=True)
    bind_parser.add_argument("--out", required=True)
    estimate_parser = sub.add_parser("estimate")
    estimate_parser.add_argument("--prepared", required=True)
    account_parser = sub.add_parser("account")
    account_parser.add_argument("--prepared", required=True)
    account_parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)

    if args.command == "catalog":
        catalog = {**load_catalog(args.plugin_root), "root": Path(args.plugin_root).resolve().as_posix()}
        Path(args.out).write_text(json.dumps(catalog, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps({"entries": len(catalog["entries"])}))
        return 0
    if args.command == "estimate":
        try:
            prepared = json.loads(Path(args.prepared).read_text(encoding="utf-8"))
            report = estimate_tokens(prepared, args.plugin_root)
        except (OSError, KeyError, TypeError, ValueError) as error:
            print(json.dumps({"error": f"cannot estimate tokens: {error}"}), file=sys.stderr)
            return 2
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0
    if args.command == "account":
        try:
            prepared = json.loads(Path(args.prepared).read_text(encoding="utf-8"))
            root = Path(prepared["coverage"]["root"])
            # Result paths resolve against the prepared root, so the cwd never changes the count.
            deliveries = {job["job_id"]: load_result(root / job["output_path"])
                          for job in prepared.get("jobs", []) if "paths" in job}
            report = account(prepared, deliveries, root)
        except (OSError, KeyError, TypeError, ValueError) as error:
            print(json.dumps({"error": f"cannot account coverage: {error}"}), file=sys.stderr)
            return 2
        Path(args.out).write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
        unfinished = [cell for cell in report["cells"] if cell["status"] == "open"]
        print(json.dumps({"summary": report["summary"], "open_total": len(unfinished), "open": unfinished[:20]}))
        return 0
    try:
        roster = json.loads(Path(args.roster).read_text(encoding="utf-8"))
        bindings = json.loads(Path(args.bindings).read_text(encoding="utf-8"))
        prepared = bind(roster, bindings, args.plugin_root)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 2
    Path(args.out).write_text(json.dumps(prepared, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    unbound = [job["job_id"] for job in prepared["jobs"] if job["status"] == "unbound"]
    review_map = prepared.get("map")
    bound_map = None if review_map is None else {
        "jobs": sum("map" in job for job in prepared["jobs"]),
        "documents": [document["path"] for document in review_map["documents"]],
        "recommendation": review_map["recommendation"]}
    print(json.dumps({"jobs": len(prepared["jobs"]), "unbound": unbound, "gaps": prepared["gaps"], "map": bound_map,
                      "token_estimate": prepared["token_estimate"]["total"]}))
    return 1 if unbound else 0


if __name__ == "__main__":
    sys.exit(main())
