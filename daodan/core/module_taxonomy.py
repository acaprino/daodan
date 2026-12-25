"""Canonical definition of modules, non-modules (support units), types, surfaces, edge kinds, and unit identity.

Single source of truth for `daodan/core/delegated_tasks/runnable.py`, `commands.py`, `visual.py`, `project_rows.py`,
`app_view.py`, and `tests/references/`. See `docs/architecture/steps/04-find-modules.md`.

Standard library only (plus `SURFACES` from `registry_build`); zero regular expressions.
"""
from __future__ import annotations

from collections import Counter
import posixpath
from collections.abc import Mapping, Sequence

from daodan.core.registry_build import SURFACES

CATEGORIES: tuple[str, ...] = ("module", "support")
MODULE_KINDS: tuple[str, ...] = ("app", "service", "worker", "cli", "library", "plugin")
SUPPORT_KINDS: tuple[str, ...] = ("workspace", "config", "tooling", "test", "benchmark", "example", "docs")
ALL_KINDS: tuple[str, ...] = (*MODULE_KINDS, *SUPPORT_KINDS)
RUNNABLE_KINDS: frozenset[str] = frozenset({"app", "service", "worker", "cli"})

MODULE_EDGE_KINDS: tuple[str, ...] = (
    "dependency",
    "dev-dependency",
    "build-dependency",
    "workspace-member",
    "project-reference",
    "http",
    "rpc",
    "ipc",
    "message",
    "database",
    "shared-storage",
    "assets",
    "codegen",
    "embeds",
    "launches",
    "tests",
    "config",
    "docs",
)

_MODULE_KIND_SET = frozenset(MODULE_KINDS)
_SUPPORT_KIND_SET = frozenset(SUPPORT_KINDS)
_SURFACE_SET = frozenset(SURFACES)

# Ecosystem family normalization aligned with `build_units._family` plus common package-manager aliases.
_ECOSYSTEM_FAMILY: dict[str, str] = {
    "npm": "npm",
    "pnpm": "npm",
    "yarn": "npm",
    "bun": "npm",
    "lerna": "npm",
    "nx": "npm",
    "angular": "npm",
    "turbo": "npm",
    "python": "python",
    "pip": "python",
    "poetry": "python",
    "uv": "python",
    "hatch": "python",
    "setuptools": "python",
    "pdm": "python",
    "flit": "python",
    "pipenv": "python",
    "bundler": "bundler",
    "rubygems": "bundler",
    "gem": "bundler",
    "pub": "pub",
    "melos": "pub",
    "flutter": "pub",
    "cabal": "cabal",
    "stack": "cabal",
    "dotnet": "dotnet",
    "msbuild": "dotnet",
    "xcode": "xcode",
    "xcodebuild": "xcode",
}


def norm_root(root: object) -> str:
    """Normalize a module root to POSIX form (`'.'` for the repository root)."""
    if not isinstance(root, str) or not root.strip():
        return "."
    cleaned = posixpath.normpath(root.strip().replace("\\", "/"))
    return "." if cleaned in ("", ".") else cleaned


def _clean_text(value: object) -> str | None:
    return value.strip() if isinstance(value, str) and value.strip() else None


def ecosystem_family(tool: str | None) -> str | None:
    """Return the canonical ecosystem family for a build tool name, or None when absent."""
    cleaned = _clean_text(tool)
    if cleaned is None:
        return None
    lowered = cleaned.casefold()
    return _ECOSYSTEM_FAMILY.get(lowered, lowered)


def same_ecosystem(tool_a: str | None, tool_b: str | None) -> bool:
    """True when both tools belong to the same build ecosystem family."""
    fam_a, fam_b = ecosystem_family(tool_a), ecosystem_family(tool_b)
    return fam_a is not None and fam_a == fam_b


def expected_runnable(category: str, kind: str) -> bool:
    """Whether a unit of `(category, kind)` starts and can be watched at runtime."""
    return category == "module" and kind in RUNNABLE_KINDS


def from_legacy_type(legacy_type: object) -> dict[str, object] | None:
    """Convert a legacy scalar `type` (runnable v8) to `{category, kind, surfaces, runnable}`.

    Returns None for removed (`engine`) or unknown values so callers resolve them explicitly.
    """
    if not isinstance(legacy_type, str):
        return None
    if legacy_type in _SURFACE_SET:
        return {"category": "module", "kind": "app", "surfaces": [legacy_type], "runnable": True}
    if legacy_type in _MODULE_KIND_SET and legacy_type != "app":
        return {
            "category": "module",
            "kind": legacy_type,
            "surfaces": [],
            "runnable": expected_runnable("module", legacy_type),
        }
    if legacy_type in _SUPPORT_KIND_SET:
        return {"category": "support", "kind": legacy_type, "surfaces": [], "runnable": False}
    return None


def validate_module_classification(record: Mapping[str, object]) -> list[str]:
    """Validate `{category, kind, surfaces, runnable}` against the canonical module taxonomy.

    Returns a list of error strings; empty list means valid.
    """
    errors: list[str] = []
    category = record.get("category")
    kind = record.get("kind")
    surfaces = record.get("surfaces")
    runnable = record.get("runnable")

    cat_ok = isinstance(category, str) and category in CATEGORIES
    if not cat_ok:
        errors.append(f"invalid category {category!r}; expected one of {CATEGORIES}")

    kind_ok = False
    if category == "module":
        kind_ok = isinstance(kind, str) and kind in _MODULE_KIND_SET
        if not kind_ok:
            errors.append(f"invalid module kind {kind!r}; expected one of {MODULE_KINDS}")
    elif category == "support":
        kind_ok = isinstance(kind, str) and kind in _SUPPORT_KIND_SET
        if not kind_ok:
            errors.append(f"invalid support kind {kind!r}; expected one of {SUPPORT_KINDS}")
    elif not (isinstance(kind, str) and kind in ALL_KINDS):
        errors.append(f"invalid kind {kind!r}; expected one of {ALL_KINDS}")

    if not isinstance(surfaces, (list, tuple)):
        errors.append(f"surfaces must be a list of valid surfaces, got {type(surfaces).__name__}")
        valid_surfaces: list[str] = []
    else:
        seen_s: set[str] = set()
        valid_surfaces = []
        for item in surfaces:
            if not isinstance(item, str) or item not in _SURFACE_SET:
                errors.append(f"invalid surface {item!r}; expected one of {SURFACES}")
            elif item in seen_s:
                errors.append(f"duplicate surface {item!r}")
            else:
                seen_s.add(item)
                valid_surfaces.append(item)

        if category == "module" and kind == "app":
            if not valid_surfaces:
                errors.append("category 'module' with kind 'app' requires at least one surface")
        elif cat_ok and kind_ok and valid_surfaces:
            errors.append(f"category {category!r} with kind {kind!r} must have empty surfaces, got {valid_surfaces}")

    if not isinstance(runnable, bool):
        errors.append(f"runnable must be bool, got {type(runnable).__name__}")
    elif cat_ok and kind_ok:
        want = expected_runnable(category, kind)  # type: ignore[arg-type]
        if runnable is not want:
            errors.append(f"({category!r}, {kind!r}) requires runnable={want}, got {runnable}")

    return errors


def _unit_key_index(
    all_units: Sequence[Mapping[str, object]],
) -> tuple[Counter[str], Counter[tuple[str, str]], Counter[str], set[str]]:
    name_or_unnamed_root: Counter[str] = Counter()
    name_root_counts: Counter[tuple[str, str]] = Counter()
    root_counts: Counter[str] = Counter()
    named_set: set[str] = set()
    for item in all_units:
        peer_name = _clean_text(item.get("name"))
        peer_root = norm_root(item.get("root"))
        root_counts[peer_root] += 1
        if peer_name is not None:
            name_or_unnamed_root[peer_name] += 1
            name_root_counts[(peer_name, peer_root)] += 1
            named_set.add(peer_name)
        else:
            name_or_unnamed_root[peer_root] += 1
    return name_or_unnamed_root, name_root_counts, root_counts, named_set


def _unit_key_from_index(
    name: str | None,
    root: str,
    tool: str | None,
    index: tuple[Counter[str], Counter[tuple[str, str]], Counter[str], set[str]],
) -> str:
    clean_name = _clean_text(name)
    clean_root = norm_root(root)
    clean_tool = _clean_text(tool)
    name_or_unnamed_root, name_root_counts, root_counts, named_set = index

    if clean_name is not None:
        if name_or_unnamed_root[clean_name] <= 1:
            return clean_name
        if name_root_counts[(clean_name, clean_root)] <= 1:
            return f"{clean_name}@{clean_root}"
        return f"{clean_name}@{clean_root}@{clean_tool}" if clean_tool else f"{clean_name}@{clean_root}"

    if root_counts[clean_root] <= 1 and clean_root not in named_set:
        return clean_root
    return f"{clean_root}@{clean_tool}" if clean_tool else clean_root


def unit_key(
    name: str | None,
    root: str,
    tool: str | None,
    *,
    all_units: Sequence[Mapping[str, object]],
) -> str:
    """Compute a globally unique, deterministic identifier for a build unit within a project.

    - A unique `name` returns `name`.
    - Duplicate `name` across folders returns `f"{name}@{root}"`.
    - Duplicate `(name, root)` across ecosystems returns `f"{name}@{root}@{tool}"`.
    - Unnamed units (`name is None`) return `root` when unique at that root, else `f"{root}@{tool}"`.
    """
    return _unit_key_from_index(name, root, tool, _unit_key_index(all_units))


def duplicate_unit_identities(units: Sequence[Mapping[str, object]]) -> list[str]:
    """Detect same-root same-ecosystem duplicates (including unnamed overlays) and unit_key collisions."""
    errors: list[str] = []
    seen_eco: dict[tuple[str, str, str | None], int] = {}
    seen_root_eco: dict[tuple[str, str], list[tuple[int, str | None]]] = {}
    seen_keys: dict[str, int] = {}
    index = _unit_key_index(units)

    for idx, item in enumerate(units):
        name = _clean_text(item.get("name"))
        root = norm_root(item.get("root"))
        tool = _clean_text(item.get("tool"))
        fam = ecosystem_family(tool)

        if fam is not None:
            sig = (root, fam, name)
            peers = seen_root_eco.setdefault((root, fam), [])
            if sig in seen_eco:
                errors.append(
                    f"duplicate same-ecosystem unit at root={root!r} ecosystem={fam!r} name={name!r} "
                    f"(entries {seen_eco[sig]} and {idx}; merge manifests of the same ecosystem)"
                )
            elif name is None and peers:
                errors.append(
                    f"duplicate same-ecosystem unnamed overlay at root={root!r} ecosystem={fam!r} "
                    f"(entries {peers[0][0]} and {idx}; merge manifests of the same ecosystem)"
                )
            elif name is not None and any(peer_name is None for _, peer_name in peers):
                first_unnamed = next(peer_idx for peer_idx, peer_name in peers if peer_name is None)
                errors.append(
                    f"duplicate same-ecosystem unnamed overlay at root={root!r} ecosystem={fam!r} "
                    f"(entries {first_unnamed} and {idx}; merge manifests of the same ecosystem)"
                )
            else:
                seen_eco[sig] = idx
            peers.append((idx, name))

        key = _unit_key_from_index(name, root, tool, index)
        if key in seen_keys:
            errors.append(f"unit_key collision {key!r} (entries {seen_keys[key]} and {idx})")
        else:
            seen_keys[key] = idx

    return errors
