"""Modules of a snapshot: build units from tool models and static declarations, modules declared by
the project, modules proposed by a model. All verified against the snapshot.

Four provenances, one record:

- `build`: what the build system declares. Workspaces, packages, crates,
  Maven and Gradle modules, Go modules, .NET projects, Composer, Gems,
  pubspec, Swift, Mix, Deno, Nx, Angular, Lerna, CMake, Cabal and Stack, sbt,
  Terraform, Zig, Julia, dune, buf and Visual Studio C++ projects. `named`
  says whether a declaration or tool names the unit. Status `confirmed`.
- `virtual`: the source tree outside build units.
- `declared`: `codebase-modules.json` at the project root, written by the
  project: name, responsibility and members (`path::Symbol`, files,
  directories). `confirmed` when every member resolves.
- `proposed`: the proposals ledger beside the manifest, written from a model's
  answer. Every member is verified; the module stays `inferred`.

Edges: declared dependencies between build units, resolved imports and calls
between members. Markdown is never interpreted here: a model reads it and
proposes. The graph uses the snapshot, ledger, declared file and pre-map supplied by the caller.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import tempfile

SCRIPT_DIR = Path(__file__).resolve().parent

from daodan.core.snapshot_store import inventory_digest, logical_digest, open_snapshot  # noqa: E402
from daodan.core.module_inventory import (EMPTY_DIRECTORY, StaleSource, _Inventory, _digest, _join,  # noqa: E402,F401
                              _json, _plain, _posix, slug)
from daodan.core.build_units import ECOSYSTEMS, READERS, SUFFIX_READERS  # noqa: E402,F401
from daodan.core.paths import inside  # noqa: E402
from daodan.core.module_records import (DECLARED_FILE, DECLARED_SCHEMA, LEDGER_FILE, LEDGER_SCHEMA, LOCATIONS,  # noqa: E402,F401
                            MAX_MEMBERS, MAX_MODULES, MODULE_KINDS, ledger_name, load_ledger, resolve_evidence,
                            resolve_members, validate_module, validate_modules, write_ledger)
from daodan.core.module_derive import (MAX_EDGE_EVIDENCE, NATURES, PHYSICAL, PROVENANCES, SCHEMA, STATUSES, status_counts,  # noqa: E402,F401
                           derive, enrich_with_premap, premap_digest, complete_edges)

GRAPH_FILE = "modules.json"
UNIT_RESOLUTION = "unit-resolution.35"
VIEW_FILE = "modules.md"
MAX_BRIEF_SYMBOLS = 2000


# ----------------------------------------------------------- lifecycle

def graph_name(manifest: Path) -> Path:
    return Path(manifest).with_name(GRAPH_FILE)


def load_graph(path: Path) -> dict:
    _plain(path)
    try:
        graph = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ValueError(f"not a readable module graph: {error}") from error
    if not isinstance(graph, dict) or graph.get("schema") != SCHEMA or not isinstance(graph.get("modules"), list):
        raise ValueError("not a module graph of this schema")
    return graph


def _inputs_digest(manifest: Path, store, digest=None) -> str:
    return _digest([UNIT_RESOLUTION, digest or inventory_digest(store), store["root"], _digest(load_ledger(manifest))])


def _edges_stamp(manifest: Path) -> list:
    """The edge store's files as `flows._links_stamp` stamps them: `calls` read the analyzers' and the observed edges
    through the effective references (`module_derive._call_edges`), so they are of the store they were derived with."""
    from daodan.core.edge_store import default_edge_store
    from daodan.core.premap import path as premap_path
    from daodan.core.store_graph import source_stamp
    edges = default_edge_store(manifest)
    stamp = []
    # A new resolution can invalidate the answers before the next stage writes any edges.
    for path in (edges, edges.with_name(edges.name + "-wal"), premap_path(manifest)):
        try:
            stamp.append(list(source_stamp(path)))
        except FileNotFoundError:
            stamp.append(None)
    return stamp


def graph_state(manifest: Path, *, record=None) -> dict:
    """fresh, stale, missing or corrupt, without touching the graph; `structure_only` on a fresh graph whose `imports`
    and `calls` are not written, or are of another reading or another state of the edge store."""
    manifest = Path(manifest).resolve()
    graph_path = graph_name(manifest)
    _plain(manifest)
    if not manifest.is_file():
        raise ValueError(f"manifest does not exist: {manifest}")
    report = {"graph": str(graph_path), "manifest": str(manifest)}
    if not graph_path.exists():
        return {**report, "state": "missing", "reason": "no module graph beside the manifest"}
    try:
        graph = load_graph(graph_path)
    except ValueError as error:
        return {**report, "state": "corrupt", "reason": str(error)}
    with open_snapshot(manifest) as store:
        try:
            current = _inputs_digest(manifest, store)
        except ValueError as error:
            return {**report, "state": "stale", "reason": f"proposals ledger unreadable: {error}", "modules": len(graph["modules"])}
        reading = logical_digest(store) if graph.get("inputs_digest") == current and not graph.get("structure_only") else None
    stamp = _edges_stamp(manifest)
    if record is None and stamp[-1] is not None:
        record = _premap_record(manifest)
    in_memory = record is None and stamp[-1] is None and graph.get("premap_in_memory")
    if not in_memory and graph.get("premap_digest") != premap_digest(record or {}):
        return {**report, "state": "stale", "reason": "the pre-map changed since the structure was written"}
    if graph.get("inputs_digest") == current:
        # The structure binds to the inventory; `imports` and `calls` read the symbols, so to the reading as well, and
        # `calls` the edge store: one a stage or a run wrote since has edges the graph does not hold.
        edges_current = (not graph.get("structure_only")
                         and graph["binding"].get("logical_digest") == reading
                         and graph.get("edges_stamp") == stamp)
        return {**report, "state": "fresh", "modules": len(graph["modules"]), **({} if edges_current else {"structure_only": True})}
    return {**report, "state": "stale", "reason": "snapshot or proposals changed since the graph was derived",
            "modules": len(graph["modules"])}


def _changes(graph: dict, previous: dict | None) -> dict:
    before = {m["id"]: m for m in (previous or {}).get("modules", [])} if isinstance(previous, dict) else {}
    now = {m["id"]: m for m in graph["modules"]}
    return {"added": sorted(set(now) - set(before)), "removed": sorted(set(before) - set(now)),
            "changed": sorted(i for i in now if i in before and before[i].get("members_digest") != now[i]["members_digest"]),
            "unchanged": sorted(i for i in now if i in before and before[i].get("members_digest") == now[i]["members_digest"])}


def _publish(graph: dict, manifest: Path) -> None:
    graph_path, view_path = graph_name(manifest), Path(manifest).with_name(VIEW_FILE)
    for path, data in ((graph_path, _json(graph).encode("utf-8")), (view_path, render(graph).encode("utf-8"))):
        descriptor, name = tempfile.mkstemp(prefix=".modules-", dir=path.parent)
        try:
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(data)
            os.replace(name, path)
        except BaseException:
            Path(name).unlink(missing_ok=True)
            raise


def write_graph(manifest: Path, *, edges: bool = True, record=None, inventory=None) -> dict:
    """Derive and publish `modules.json` and `modules.md` beside the manifest; with `edges=False` the structure only
    (no symbol read, no `imports` and `calls`), marked `structure_only`. The pre-map beside the manifest, when it is
    this snapshot's, adds its model units as `sync_with_premap` does."""
    manifest = Path(manifest).resolve()
    graph_path, view_path = graph_name(manifest), Path(manifest).with_name(VIEW_FILE)
    _plain(graph_path)
    _plain(view_path)
    previous = None
    if graph_path.exists():
        try:
            previous = load_graph(graph_path)
        except ValueError:
            previous = None
    stamp = _edges_stamp(manifest)
    if record is None:
        if previous and previous.get("premap_digest") and not previous.get("premap_in_memory"):
            # A resumed assembly must not erase the build units when their model becomes unavailable.
            from daodan.core import premap
            record = premap.load_record(manifest)
        else:
            record = _premap_record(manifest)
    with open_snapshot(manifest) as store:
        digest = inventory_digest(store)
        before = _inputs_digest(manifest, store, digest)
        if inventory is not None and inventory.digest != digest:
            raise ValueError("snapshot changed before module derivation; retry")
        binding = (record or {}).get("binding")
        if binding and (binding.get("inventory_digest") != digest or binding.get("root") != store["root"]):
            raise ValueError("the supplied pre-map belongs to another inventory; refresh it and retry")
        inventory = inventory or _Inventory(store)
        ledger = load_ledger(manifest)
        graph = derive(store, ledger=ledger, edges=edges and record is None, inventory=inventory)
        graph["inputs_digest"] = before
        if edges and record is None:
            graph["edges_stamp"] = stamp
        else:
            graph["structure_only"] = True
        if record is not None:  # the units only a build tool's model states are modules `derive` alone does not give
            graph = enrich_with_premap(store, graph, record, inventory=inventory)
            if stamp[-1] is None:  # no persisted record to reload when completing this graph's edges
                graph["premap_in_memory"] = True
        if edges and record is not None:  # complete edges in memory so modules.json and modules.md publish once
            _apply_completion(graph, store, ledger, logical_digest(store), stamp, inventory=inventory)
        if _inputs_digest(manifest, store) != before or stamp[-1] != _edges_stamp(manifest)[-1]:
            raise ValueError("snapshot or ledger changed during derivation; retry")
    graph["changes"] = _changes(graph, previous)
    _publish(graph, manifest)
    return graph


def _premap_record(manifest: Path) -> dict | None:
    """The pre-map beside the manifest when it is this snapshot's; None without one, so the graph is `derive`'s alone."""
    from daodan.core import premap  # imports this module
    try:
        return premap.load_record(manifest)
    except (OSError, ValueError, KeyError):
        return None


def _ensured(manifest: Path, before: dict, edges: bool, **inputs) -> dict:
    try:
        graph = write_graph(manifest, edges=edges, **inputs)
    except (OSError, ValueError) as error:
        return {**before, "state": "failed", "action": "none", "reason": str(error)}
    return {**graph_state(manifest, record=inputs.get("record")), "action": "rebuilt" if before["state"] != "stale" else "refreshed",
            "changes": graph["changes"]}


def ensure_structure(manifest: Path, *, record=None, inventory=None) -> dict:
    """What `scan` writes: the graph without `imports` and `calls` (no symbol is read), marked `structure_only`.
    A fresh graph, whole or not, stays as it is."""
    before = graph_state(manifest, record=record)
    if before["state"] == "fresh":
        return {**before, "action": "none"}
    return _ensured(manifest, before, edges=False, record=record, inventory=inventory)


def _apply_completion(graph: dict, store, ledger: list[dict], reading: str, stamp: list, *, inventory=None) -> None:
    """Apply `complete_edges` in place, keeping physical scopes and pre-map enrichment intact."""
    whole = complete_edges(store, graph, ledger, inventory=inventory)
    ids = {m["id"] for m in graph["modules"]}
    whole_modules = {m["id"]: m for m in whole["modules"]}
    for module in graph["modules"]:  # what the symbols decide: a declared or proposed module's members and their results
        if module["provenance"] not in PHYSICAL and module["id"] in whole_modules:
            module.update({k: whole_modules[module["id"]][k]
                           for k in ("members", "gaps", "status", "conflicts", "coverage", "members_digest")})
    graph["coverage"]["statuses"] = status_counts(graph["modules"])
    # `imports` and `calls` are this write's alone: one an earlier completion held and this one does not is dropped
    edge_map = {e["id"]: e for e in graph["edges"] if e["kind"] not in ("imports", "calls")}
    for edge in whole["edges"]:
        if edge["kind"] in ("imports", "calls", "uses") and edge["source"] in ids and edge["target"] in ids:
            edge_map[edge["id"]] = edge
    graph["edges"] = [edge_map[k] for k in sorted(edge_map)]
    graph["coverage"]["edges"] = {k: sum(1 for e in graph["edges"] if e["kind"] == k)
                                  for k in ("declares", "contains", "imports", "calls", "uses")}
    graph["gaps"] = [*graph["gaps"], *(g for g in whole["gaps"] if g not in graph["gaps"])]
    graph.pop("structure_only", None)
    graph["edges_stamp"] = stamp
    graph["binding"] = {**graph["binding"], "logical_digest": reading}  # the reading `imports` and `calls` come from


def _complete(manifest: Path, before: dict) -> dict:
    """The second write of a structure-only graph: `imports` and `calls` as a whole derivation gives them, among the
    modules the graph has (the pre-map's enrichment kept), with the coverage of the edges and no marker."""
    graph_path = graph_name(manifest)
    try:
        _plain(graph_path)
        graph = load_graph(graph_path)
        with open_snapshot(manifest) as store:
            digest, reading, stamp = _inputs_digest(manifest, store), logical_digest(store), _edges_stamp(manifest)
            _apply_completion(graph, store, load_ledger(manifest), reading, stamp)
            if _inputs_digest(manifest, store) != digest or graph.get("inputs_digest") != digest:
                raise ValueError("snapshot or ledger changed during derivation; retry")
        _publish(graph, manifest)
    except (OSError, ValueError) as error:
        return {**before, "state": "failed", "action": "none", "reason": str(error)}
    return {**graph_state(manifest), "action": "completed"}


def ensure_graph(manifest: Path, *, check: bool = False, require_premap: bool = False) -> dict:
    """Complete the graph. Pipeline assembly needs Step 4's current model even on a cache hit.

    Standalone readers can also work with an in-memory model or a caller-selected subset of sources.
    """
    record = None
    if require_premap:
        from daodan.core import premap
        record = premap.current(manifest)
    before = graph_state(manifest, record=record)
    if before["state"] == "fresh" and before.get("structure_only") and not check:
        return _complete(manifest, before)
    if before["state"] == "fresh" or check:
        return {**before, "action": "none" if before["state"] == "fresh" else "reported"}
    return _ensured(manifest, before, edges=True, record=record)


def sync_with_premap(manifest: Path, premap_record: dict) -> dict:
    """Align the module graph with the supplied model, including callers with an in-memory pre-map."""
    ensured = ensure_structure(manifest, record=premap_record)
    if ensured["state"] != "fresh":
        raise ValueError(f"module graph is {ensured['state']}: {ensured.get('reason', '')}")
    return load_graph(Path(ensured["graph"]))

# ---------------------------------------------------------------- query

def _match(module: dict, key: str) -> str | None:
    names = [module["name"], *module["aliases"]]
    if key == module["id"] or any(slug(n) == key for n in names):
        return "exact" if key == module["id"] or slug(module["name"]) == key else "alias"
    if any(key == slug(p) or slug(PurePosixPath(p).name) == key for p in module["paths"]):
        return "path"
    if any(key in slug(n) for n in names):
        return "partial"
    return None


def owners_of(graph: dict, rel: str) -> list[str]:
    """The most specific physical scopes holding a file, including colocated units."""
    best, depth = [], -2
    for module in graph["modules"]:
        if module["provenance"] not in PHYSICAL or any(inside(rel, p) for p in module["excluded"]):
            continue
        for path in module["paths"]:
            candidate_depth = -1 if path == "." else len(path)
            if inside(rel, path) and candidate_depth > depth:
                best, depth = [module["id"]], candidate_depth
            elif inside(rel, path) and candidate_depth == depth:
                best.append(module["id"])
    return best


def query(graph: dict, name: str, *, state: str = "unverified", limit: int = 10) -> dict:
    """Candidates for a name or alias with paths, files, members, relations as read scope, gaps."""
    if not isinstance(name, str) or not name.strip() or len(name) > 1000:
        raise ValueError("query name must be text of at most 1000 characters")
    if type(limit) is not int or not 1 <= limit <= 100:
        raise ValueError("limit must be an integer from 1 through 100")
    key = slug(name) or _posix(name)
    order = {"exact": 0, "alias": 1, "path": 2, "partial": 3}
    by_id = {m["id"]: m for m in graph["modules"]}
    matched = sorted(((order[kind], STATUSES.index(m["status"]), m["id"], kind, m)
                      for m in graph["modules"] if (kind := _match(m, key))), key=lambda i: i[:3])
    candidates = []
    for _, _, _, kind, module in matched[:limit]:
        relations, scope = [], []
        for item in graph["edges"]:
            if module["id"] not in (item["source"], item["target"]):
                continue
            outgoing = item["source"] == module["id"]
            other = item["target"] if outgoing else item["source"]
            relations.append({"kind": item["kind"], "direction": "outgoing" if outgoing else "incoming", "module": other,
                              "status": item["status"], "evidence": item["evidence"][:5], "evidence_total": item["evidence_total"]})
            if other in by_id:
                scope.append({"module": other, "name": by_id[other]["name"], "relation": item["kind"],
                              "direction": relations[-1]["direction"], "status": by_id[other]["status"],
                              "paths": by_id[other]["paths"], "excluded": by_id[other]["excluded"]})
        if module["provenance"] not in PHYSICAL:
            # The physical units whose directories hold the member files: read scope, not target.
            for owner in sorted({owner for rel in module["files"] for owner in owners_of(graph, rel)}):
                scope.append({"module": owner, "name": by_id[owner]["name"], "relation": "owned_by", "direction": "outgoing",
                              "status": by_id[owner]["status"], "paths": by_id[owner]["paths"], "excluded": by_id[owner]["excluded"]})
        candidates.append({**{k: module[k] for k in ("id", "name", "aliases", "provenance", "kind", "location", "description",
                                                      "responsibility", "status", "paths", "excluded", "files", "members",
                                                      "manifests", "evidence", "conflicts", "gaps", "coverage")},
                           "nature": module.get("nature"),
                           "languages": module.get("languages", {}),
                           "toolchains": module.get("toolchains", []),
                           "match": kind, "relations": relations,
                           "read_scope": sorted(scope, key=lambda r: (r["module"], r["relation"], r["direction"]))})
    direct = [c for c in candidates if c["match"] in ("exact", "alias")]
    if not candidates:
        status, reason = "unknown", "no module, alias or path matches the name"
    elif len(direct) == 1 and direct[0]["status"] == "confirmed" and not direct[0]["conflicts"] and state == "fresh":
        status, reason = "resolved", "one confirmed module matches the name"
    elif len(direct) == 1 and direct[0]["conflicts"]:
        status, reason = "needs_clarification", "the matching module shares members with another module"
    elif len(direct) == 1:
        status = "incomplete"
        reason = f"the matching module is {direct[0]['status']}" if state == "fresh" else f"the module graph is {state}"
    elif len(direct) > 1:
        status, reason = "needs_clarification", "several modules match the name"
    else:
        status, reason = "needs_clarification", "only partial or path matches exist"
    gaps = [] if state == "fresh" else [{"kind": f"graph_{state}", "detail": "rebuild the module graph",
                                         "repair": f"{Path(__file__).name} build <manifest>"}]
    if len(matched) > limit:
        gaps.append({"kind": "limit", "detail": f"{len(matched) - limit} further candidates omitted"})
    return {"schema": "daodan/module-query/v1", "query": name, "status": status, "reason": reason,
            "candidates": candidates, "total_matches": len(matched), "gaps": gaps, "graph_state": state,
            "binding": graph.get("binding")}


def query_manifest(manifest: Path, name: str, *, limit: int = 10) -> dict:
    state = graph_state(manifest)
    if state["state"] in ("missing", "corrupt"):
        return {"schema": "daodan/module-query/v1", "query": name, "status": "unknown", "reason": state["reason"],
                "candidates": [], "total_matches": 0, "graph_state": state["state"], "binding": None,
                "gaps": [{"kind": f"graph_{state['state']}", "detail": state["reason"],
                          "repair": f"{Path(__file__).name} build {manifest}"}]}
    return query(load_graph(Path(state["graph"])), name, state=state["state"], limit=limit)


# ------------------------------------------------------------ proposals

def propose(manifest: Path, value: object, *, replace: bool = False) -> dict:
    """Validate proposals, record them beside the manifest, rebuild; report each against the snapshot."""
    manifest = Path(manifest).resolve()
    records = validate_modules(value, source="proposals")
    write_ledger(manifest, records, replace=replace)
    graph = write_graph(manifest)
    names = {slug(r["name"]) for r in records}
    keys = ("id", "name", "kind", "nature", "location", "status", "provenance", "paths", "files", "languages",
            "toolchains", "coverage", "gaps", "conflicts")
    return {"schema": LEDGER_SCHEMA, "manifest": str(manifest), "accepted": len(records),
            "modules": [{k: m.get(k) for k in keys} for m in graph["modules"] if slug(m["name"]) in names],
            "graph": graph_state(manifest), "changes": graph["changes"]}


def brief(manifest: Path, *, symbol_limit: int = MAX_BRIEF_SYMBOLS) -> dict:
    """What a model needs before proposing: modules so far, symbols per file, member format, rule."""
    manifest = Path(manifest).resolve()
    if type(symbol_limit) is not int or not 0 <= symbol_limit <= 20_000:
        raise ValueError("symbol_limit must be an integer from 0 through 20000")
    state = graph_state(manifest)
    if state["state"] in ("missing", "corrupt"):
        return {"schema": "daodan/modules-brief/v1", "graph_state": state["state"], "reason": state["reason"],
                "repair": f"{Path(__file__).name} build {manifest}", "modules": [], "symbols": {}}
    graph = load_graph(Path(state["graph"]))
    by_file: dict[str, list[tuple[int, str]]] = {}
    with open_snapshot(manifest) as store:
        for record in store.iter_symbols():
            if record["name"].count(".") <= 1:
                by_file.setdefault(record["path"], []).append((record.get("start") or 0, record["name"]))
    symbols, kept = {}, 0
    total = sum(len(v) for v in by_file.values())
    for path in sorted(by_file):
        names = [n for _, n in sorted(by_file[path])]
        if kept + len(names) > symbol_limit:
            break
        symbols[path] = names
        kept += len(names)
    keys = ("id", "name", "provenance", "nature", "kind", "location", "responsibility", "status", "paths",
            "excluded", "languages", "toolchains", "coverage", "gaps")
    return {"schema": "daodan/modules-brief/v1", "graph_state": state["state"],
            "modules": [{k: m.get(k) for k in keys} | {"members": [x["id"] for x in m["members"]]} for m in graph["modules"]],
            "symbols": symbols, "symbols_omitted": total - kept,
            **({"symbols_hint": "files past the limit are omitted whole; list them with codebase_map_outline(path=...)"}
               if total > kept else {}),
            "member_format": "path::Symbol for a snapshot symbol, a file path, or a directory path; evidence as path or path#heading",
            "declared_file": DECLARED_FILE,
            "rule": (
                "Propose responsibility modules from an already inventoried snapshot: components, macro-features and "
                "other parts of the system, also when they cut across directories and build units. Do not recreate "
                "build units: manifests already define them. Group by responsibility, not by directory or folder name. "
                "For each candidate, identify the design decision, protocol, feature or domain state it hides and what "
                "could change independently. Include a member only when imports, calls, routes, naming or project "
                "documents connect it to the others, and cite the supporting paths in evidence: at least one, or the "
                "module stays incomplete. In responsibility, use one plain sentence, then "
                "name the incoming contract (symbols used from outside) and exclusions with reasons. When a member "
                "is shared by two modules, list it in the members of both instead of forcing one owner. Do not propose "
                "physical nodes from this brief: it contains no deployment evidence. Return records with exactly the fields "
                "name, kind, location, responsibility, members, evidence. kind is required: component (a part with its "
                "own boundary, a node of the map) or feature (a macro-feature across components, a highlight on the "
                "map, not a node). location is internal (default) or external (a service, database or device outside "
                "the repository: a component with no members, its evidence are the files that bind to it, each giving "
                "a uses edge from the module owning that file). List "
                "unassigned files and reasons separately from the proposal array. A proposal becomes an inferred module "
                f"after every member is verified; only the project's {DECLARED_FILE} confirms a module")}


# ----------------------------------------------------------------- view

def _text(value) -> str:
    return re.sub(r"([\\`*_{}\[\]|])", r"\\\1", str(value).replace("\n", " "))


def _code(value) -> str:
    return "`" + str(value).replace("`", "'") + "`"


def render(graph: dict) -> str:
    c = graph["coverage"]
    lines = ["# Modules", "", f"Snapshot digest {_code(graph['binding']['logical_digest'])}. Files: {c['files']}. "
             + "Modules: " + "; ".join(f"{p}: {c['modules'][p]}" for p in PROVENANCES) + ". "
             + "Statuses: " + "; ".join(f"{s}: {c['statuses'][s]}" for s in STATUSES) + ". "
             + "Edges: " + "; ".join(f"{k}: {v}" for k, v in c["edges"].items()) + ".", "",
             "| Id | Name | Provenance | Kind | Status | Paths | Files | Gaps |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for m in graph["modules"]:
        lines.append("| " + " | ".join([_code(m["id"]), _text(m["name"]), m["provenance"], m["kind"], m["status"],
                                        ", ".join(_code(p) for p in m["paths"]) or "none", str(m["coverage"]["files"]),
                                        str(len(m["gaps"]) + len(m["conflicts"]))]) + " |")
    for m in graph["modules"]:
        lines.extend(["", f"## {_code(m['id'])}", "", f"- Name: {_text(m['name'])}"
                      + (f"; aliases: {', '.join(_text(a) for a in m['aliases'])}" if m["aliases"] else "")
                      + f"; {m['provenance']}, {m['kind']}, {m['location']}, {m['status']}"])
        if m["description"] or m["responsibility"]:
            lines.append(f"- {_text(m['description'] or m['responsibility'])}")
        lines.append(f"- Paths: {', '.join(_code(p) for p in m['paths']) or 'none'}"
                     + (f"; excluded: {', '.join(_code(p) for p in m['excluded'])}" if m["excluded"] else "")
                     + f"; {m['coverage']['files']} files")
        if m["provenance"] not in PHYSICAL:
            lines.append("- Members: " + (", ".join(_code(x["id"]) + ("" if x["resolved"] else " (unresolved)") for x in m["members"]) or "none"))
        if m["evidence"]:
            lines.append("- Evidence: " + ", ".join(_code(e["path"] + (f":{e['line']}" if e.get("line") else "")) for e in m["evidence"]))
        for item in m["conflicts"]:
            lines.append(f"- Conflict: {_code(item['member'])} also in {', '.join(_code(o) for o in item['others'])}")
        for item in m["gaps"]:
            lines.append(f"- Gap {item['kind']}: {_text(item['detail'])}")
        related = [e for e in graph["edges"] if m["id"] in (e["source"], e["target"])]
        for e in related:
            lines.append(f"- {e['kind']} ({e['status']}): {_code(e['source'])} -> {_code(e['target'])}, evidence {e['evidence_total']}")
    lines.extend(["", "## Gaps", ""])
    lines.extend(f"- {g['kind']}: {_text(g.get('path', ''))} {_text(g['detail'])}" for g in graph["gaps"]) if graph["gaps"] else lines.append("- none")
    if "changes" in graph:
        lines.extend(["", "## Changes", ""] + [f"- {k}: {', '.join(_code(i) for i in v) or 'none'}" for k, v in graph["changes"].items()])
    lines.extend(["", "## Notes", ""] + [f"- {_text(n)}" for n in graph["notes"]])
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ CLI

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Modules of a Codebase Map snapshot: build units, declared and proposed modules.")
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build", help="derive modules.json and modules.md beside the manifest")
    build.add_argument("manifest", type=Path)
    build.add_argument("--check", action="store_true", help="report the graph state and write nothing")
    build.add_argument("--force", action="store_true", help="rebuild even when fresh")
    ask = sub.add_parser("query", help="candidates for a module name, alias or path")
    ask.add_argument("manifest", type=Path)
    ask.add_argument("name")
    ask.add_argument("--limit", type=int, default=10)
    info = sub.add_parser("brief", help="what a model needs before proposing modules")
    info.add_argument("manifest", type=Path)
    info.add_argument("--symbol-limit", type=int, default=MAX_BRIEF_SYMBOLS)
    prop = sub.add_parser("propose", help="validate and record a model's proposals, then rebuild")
    prop.add_argument("manifest", type=Path)
    prop.add_argument("proposals", help="JSON file (a list or {\"modules\": [...]}), or - for stdin")
    prop.add_argument("--replace", action="store_true", help="drop earlier proposals first")
    args = parser.parse_args(argv)
    try:
        if args.command == "build":
            if args.force:
                graph = write_graph(args.manifest)
                result = {**graph_state(args.manifest), "action": "rebuilt", "changes": graph["changes"]}
            else:
                result = ensure_graph(args.manifest, check=args.check)
            code = 0 if result["state"] == "fresh" else 1
        elif args.command == "query":
            result, code = query_manifest(args.manifest, args.name, limit=args.limit), 0
        elif args.command == "brief":
            result, code = brief(args.manifest, symbol_limit=args.symbol_limit), 0
        else:
            text = sys.stdin.read() if args.proposals == "-" else Path(args.proposals).read_text(encoding="utf-8")
            result, code = propose(args.manifest, json.loads(text), replace=args.replace), 0
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
        return code
    except (OSError, ValueError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
