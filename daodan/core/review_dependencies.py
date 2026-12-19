"""Join changed package facts to candidate consumers. Only caller-supplied map paths are opened."""
from __future__ import annotations

from collections import defaultdict
from contextlib import ExitStack
from pathlib import Path
import sqlite3

from daodan.core.paths import holders


def snapshot_matches(actual, expected) -> bool:
    """Compare the producer's snapshot locators, not an assertion about the bytes of a packet."""
    fields = ("root", "target", "created_at", "parser_fingerprint")
    return (isinstance(actual, dict) and isinstance(expected, dict)
            and all(expected.get(key) and actual.get(key) == expected[key] for key in fields)
            and actual.get("repo_revision") == expected.get("repo_revision"))


def comparable(base, candidate, context: dict) -> bool:
    return (snapshot_matches(base, context.get("base")) and snapshot_matches(candidate, context.get("candidate"))
            and all(base[key] == candidate[key] for key in ("root", "target", "parser_fingerprint")))


def unit_index(stack: dict | None) -> dict:
    by_root = defaultdict(list)
    for unit in (stack or {}).get("units", []):
        for root in unit.get("paths", []):
            by_root[root.rstrip("/") or "."].append(unit)
    return by_root


def owners(index: dict, path: str) -> list:
    """Only the deepest build root can supply a declaration to this file."""
    root = max((key for key in holders(path) if key in index), key=lambda k: (k != ".", len(k)), default=None)
    return index.get(root, [])


def _packages(stack, manifests, ranges):
    """Sets of requests and pins per unit and import name. A moving source line changes neither."""
    from daodan.core import versions

    packages, touched = defaultdict(set), set()
    for unit in stack["units"]:
        roots = tuple(sorted(unit["paths"]))
        for field in ("libraries", "resolved_libraries"):
            for lib in unit.get(field, ()):
                site = lib.get("path")
                if site not in manifests:
                    continue
                eco, key, marker, target = versions.library_key(lib)
                local, name = key if eco == "npm" else (key, key)
                identity = (site, roots, eco, name, local)
                packages[identity].add((field, lib.get("version"), lib.get("group"), target, marker,
                                        lib.get("optional"), lib.get("direct")))
                # An archive or path request may carry no version. Its recorded declaration line
                # is still evidence of contact with the diff, never a guess at a release.
                line = lib.get("line")
                if not lib.get("version") and line and any(r["start"] <= line <= r["end"] for r in ranges[site]):
                    touched.add(identity)
    return packages, touched


def _changes(before, after, manifests, diff, gaps):
    from daodan.core.symbols_at import parse_unified_diff

    removed, added = defaultdict(list), defaultdict(list)
    try:
        for section in parse_unified_diff(diff):
            for hunk in section["hunks"]:
                removed[section["old_path"]].extend(hunk["removed_ranges"])
                added[section["new_path"]].extend(hunk["added_ranges"])
    except ValueError as error:
        gaps.append(f"dependency declaration lines unavailable: {error}")
    old, left = _packages(before, manifests, removed)
    new, right = _packages(after, manifests, added)
    changes = left | right | {key for key in old.keys() | new.keys() if old.get(key) != new.get(key)}
    for path in sorted(manifests - {key[0] for key in changes}):
        gaps.append(f"{path}: no comparable package change recorded, check build settings and lock coverage")
    return sorted(changes)


def imports_any(modules, names):
    return any(module == name or module.startswith((name + ".", name + "/"))
               for module in modules for name in names)


def _consumers(changes, after, store, db, references, production, technology_imports, gaps):
    from daodan.core import dependency_graph, ecosystems
    from daodan.core.source_reader import _relative

    # A native index can identify a package even when its import name differs. For
    # lexical evidence use only unplaced modules of the two literal import families.
    native, lexical = defaultdict(set), defaultdict(set)
    for site, roots, eco, name, local in changes:
        native[roots, eco, name].add((site, eco, name))
        if eco in {"npm", "pypi"}:
            lexical[roots, eco, ecosystems.key(eco, local)].add((site, eco, name))

    units = unit_index(after)
    direct, used = defaultdict(set), defaultdict(set)
    reverse = defaultdict(list)
    placed = set(db.execute("SELECT file,module FROM sem_modules"))
    eligible = {_relative(path) for path, in db.execute("SELECT file FROM sem_coverage WHERE verified=1")
                if production(path)}
    for source, target in db.execute("SELECT source,target FROM sem_edges"):
        if source in eligible and target in eligible:
            reverse[target].append(source)
    for row in references:
        path = row["path"]
        if path not in eligible or not row.get("manager") or not row.get("package"):
            continue
        eco = ecosystems.canonical(row["manager"])
        for unit in owners(units, path):
            key = tuple(sorted(unit["paths"])), eco, ecosystems.key(eco, row["package"])
            if key in native:
                direct[path].update(native[key])
    for path, header in store.iter_file_headers_only():
        if path not in eligible or header.get("status") != "parsed":
            continue
        language = header.get("language")
        if language not in {"javascript", "typescript", "python"}:
            continue
        modules = [module for module in header.get("imports", ())
                   if (path, module) not in placed and not module.startswith((".", "/"))]
        for tech, names in technology_imports.items():
            if imports_any(modules, names):
                used[path].add(tech)
        local_roots = [tuple(sorted(unit["paths"])) for unit in owners(units, path)]
        for module in modules:
            if language == "python":
                eco, local = "pypi", ecosystems.key("pypi", module.partition(".")[0])
            else:
                eco, local = "npm", "/".join(module.split("/")[:2]) if module.startswith("@") else module.partition("/")[0]
            for roots in local_roots:
                key = roots, eco, local
                if key in lexical:
                    direct[path].update(lexical[key])

    found = {item for items in direct.values() for item in items}
    for site, eco, name in sorted({(s, e, n) for s, _, e, n, _ in changes} - found):
        gaps.append(f"{site}: no mapped production import for {eco}:{name}, check loaders and build use")
    seeds = [{"file": path, "seed": path, "depth": 0, "packages": [
        {"manifest": site, "ecosystem": eco, "name": name} for site, eco, name in sorted(direct[path])]}
        for path in sorted(direct)]
    rows = seeds + dependency_graph.bfs_importers(reverse, direct)
    for row in rows:
        if row["file"] in used:
            row["used"] = sorted(used[row["file"]])
    return rows


def impact(maps, context, manifests, diff, production, technology_imports):
    """Read two complete runs. An older base need not match today's source tree."""
    from daodan.core import confinement, engine_pass, premap, semantic_store, snapshot, technologies

    try:
        base, candidate = (Path(path).absolute() for path in maps)
        for manifest in (base, candidate):
            confinement.reject_link_chain(manifest)
        with ExitStack() as opened:
            stores = [opened.enter_context(snapshot.open_snapshot(path, expected_format="sqlite"))
                      for path in (base, candidate)]
            if base.samefile(candidate) or not comparable(*(snapshot._snapshot_info(store) for store in stores), context):
                raise ValueError("base or candidate snapshot binding mismatched")
            if gate := snapshot.query_gate(candidate):
                raise ValueError(gate["reason"])
            stacks, gaps = [], []
            for side, manifest in (("base", base), ("candidate", candidate)):
                if premap.state(manifest)["state"] != "fresh":
                    raise ValueError(f"{side} pre-map unavailable or stale")
                stack = technologies.fresh(manifest, facts=premap.load_record(manifest))
                if not stack:
                    raise ValueError(f"{side} technologies unavailable or stale")
                if stack.get("gaps"):
                    gaps.append(f"dependency impact: {side} technologies report {len(stack['gaps'])} gaps")
                stacks.append(stack)
            changes = _changes(*stacks, manifests, diff, gaps)
            if not changes:
                return stacks[1], [], gaps
            _, references, partial = engine_pass.indexed_dependencies(candidate)
            db = opened.enter_context(semantic_store.semantic_reader(stores[1]))
            rows = _consumers(changes, stacks[1], stores[1], db, references, production, technology_imports, gaps)
            if partial:
                gaps.append("dependency impact: partial external reference index")
            return stacks[1], rows, gaps
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError) as error:
        return None, [], [f"dependency impact unavailable: {error}"]
