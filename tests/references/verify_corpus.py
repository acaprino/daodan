#!/usr/bin/env python3
"""Official 5-layer read-only verifier for the Daodan reference corpus (`examples/<case>/`).

    python tests/references/verify_corpus.py [--cases C1,C2 | --all] [--layers 1,2,3,4,5] [--cache DIR] [--json OUT]

Layers (see `docs/architecture/steps/08-assemble-graph.md`):
- L1: SQLite `.daodan` integrity (`project_file.open_project`, `check`, `to_envelope`, source metadata, sync vs generator).
- L2: Cross-file coherence (`strict_shape`, `strict_commands_shape`, zero silent drops via `project_files.rows_of(strict=True)`,
      `store:*` and `externals` parity, `species` vs `service-registry.json`, single root / `project.name`, `app_view.view()`).
- L3: Manifest completeness (every `manifest` is a blob, never a tree; `root` exists; root workspace manifests covered;
      no unresolved `TECH_ALIASES`; `expected.json` units aligned).
- L4: Source veracity against immutable GitHub commits (GraphQL batched blobs + automatic raw fallback when
      `len(text.encode("utf-8")) < byteSize` for blobs > 512 KB; zero empty/out-of-range lines, symbols, `has`, or route literals).
- L5: What the App answers of a flow (`app_view.flow` on the `.daodan`) against the facts read apart in the source
      (`flow_facts.py`), for the cases that have a sheet.

Strictly read-only: never executes any code of an analyzed project.
"""
from __future__ import annotations

import argparse
import json
import posixpath
import subprocess
import sys
import urllib.parse
import urllib.request
import uuid
from collections.abc import Sequence
from contextlib import closing
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]), str(HERE.parents[1] / "daodan/core")]
import app_view  # noqa: E402
import flow_facts  # noqa: E402
import module_taxonomy  # noqa: E402
import project_file  # noqa: E402
import project_files  # noqa: E402
import project_rows  # noqa: E402
import real_references  # noqa: E402
import reference  # noqa: E402
import service_registry  # noqa: E402

NEAR = reference.NEAR
APP_ID = 0x44414F44
NON_SERVICE_EXTERNAL_SPECIES = frozenset({"attore", "dispositivo", "filesystem"})
VALID_EXTERNAL_SPECIES = frozenset({
    "attore", "dispositivo", "filesystem",
    "servizio o API", "gateway", "database", "coda", "autenticazione", "applicazione", "altro",
})


_REGISTRY_ENTRIES: dict[str, dict] | None = None


def _registry_entries() -> dict[str, dict]:
    global _REGISTRY_ENTRIES
    if _REGISTRY_ENTRIES is None:
        _REGISTRY_ENTRIES = {e["id"]: e for e in service_registry.load()["entries"]}
    return _REGISTRY_ENTRIES


def _load_json(folder: Path, name: str) -> dict | None:
    path = folder / name
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def _case_files(case: str, fixtures: Path = real_references.FIXTURES) -> tuple[Path, dict, dict, dict, dict | None, dict | None]:
    folder = fixtures / case
    source = _load_json(folder, "source.json") or {}
    system = _load_json(folder, "system.json") or {}
    graph = _load_json(folder, "graph.json") or {}
    commands = _load_json(folder, "commands.json")
    expected = _load_json(folder, "expected.json")
    return folder, source, system, graph, commands, expected


@dataclass
class CaseBundle:
    """Per-case loaded JSON files and cached `.daodan` / `app_view` projections shared across L1–L5."""
    case: str
    folder: Path
    source: dict
    system: dict
    graph: dict
    commands: dict | None
    expected: dict | None
    daodan_path: Path
    _daodan_loaded: bool = False
    open_error: Exception | None = None
    check_error: Exception | None = None
    app_id: int | None = None
    user_ver: int | None = None
    head: int | None = None
    title: str | None = None
    src: dict = field(default_factory=dict)
    has_command_log: bool = False
    has_choice: bool = False
    env: dict | None = None
    db_state: dict | None = None
    _flows_cache: list[dict] | None = None
    _flows_by_ref: dict[str, dict] | None = None
    _rows_by_tree: dict[tuple[frozenset[str], frozenset[str]], list[dict]] = field(default_factory=dict)

    def ensure_daodan(self) -> None:
        if self._daodan_loaded:
            return
        self._daodan_loaded = True
        if not self.daodan_path.is_file():
            return
        try:
            with closing(project_file.open_project(self.daodan_path)) as db:
                self.app_id = db.execute("PRAGMA application_id").fetchone()[0]
                self.user_ver = db.execute("PRAGMA user_version").fetchone()[0]
                self.head = project_file.head(db)
                try:
                    project_file.check(db, self.head)
                except Exception as exc:
                    self.check_error = exc
                    return
                self.title = db.execute("SELECT name FROM project").fetchone()[0]
                self.src = project_file.source_of(db)
                self.has_command_log = bool(project_file.command_log(db))
                self.has_choice = project_file.choice_kept(db) is not None
                self.env = project_rows.to_envelope(db)
                self.db_state = project_file.state(db, self.head)
        except Exception as exc:
            self.open_error = exc

    def flows(self) -> list[dict]:
        if self._flows_cache is None:
            assert self.env is not None
            self._flows_cache = app_view.flows_all(self.env)
            self._flows_by_ref = {item["flow"]: item for item in self._flows_cache}
        return self._flows_cache

    def flow(self, ref: str) -> dict:
        if self._flows_by_ref is not None:
            if ref not in self._flows_by_ref:
                raise ValueError(f"the run has no flow {json.dumps(ref, ensure_ascii=False)}")
            return self._flows_by_ref[ref]
        assert self.env is not None
        return app_view.flow(self.env, ref)

    def strict_rows(self, sync_folders: frozenset[str], sync_blobs: frozenset[str]) -> list[dict]:
        key = (sync_folders, sync_blobs)
        if key not in self._rows_by_tree:
            self._rows_by_tree[key] = project_files.rows_of(
                self.source, self.system, self.graph, self.commands or {},
                sync_folders, files=sync_blobs, strict=True,
            )
        return self._rows_by_tree[key]


def load_case_bundle(case: str, fixtures: Path | None = None) -> CaseBundle:
    resolved = real_references.FIXTURES if fixtures is None else fixtures
    folder, source, system, graph, commands, expected = _case_files(case, resolved)
    return CaseBundle(
        case=case, folder=folder, source=source, system=system, graph=graph,
        commands=commands, expected=expected, daodan_path=folder / f"{case}.daodan",
    )


# ------------------------------------------------------------------ L1: SQLite & sync


def _load_tree_cache(cache_dir: Path | None, case: str, source: dict) -> tuple[frozenset[str], frozenset[str], str | None]:
    """Read `<cache_dir>/<case>.json` if present and verify its commit matches `source.json`."""
    if cache_dir is None:
        return frozenset(), frozenset(), None
    path = cache_dir / f"{case}.json"
    if not path.is_file():
        return frozenset(), frozenset(), None
    cached = json.loads(path.read_text(encoding="utf-8"))
    expected_commit = source.get("commit")
    cached_commit = cached.get("commit")
    if expected_commit and cached_commit != expected_commit:
        return frozenset(), frozenset(), (
            f"tree cache commit {cached_commit!r} != source.json commit {expected_commit!r}"
        )
    blobs = frozenset(cached.get("blobs") or ())
    if "trees" in cached:
        folders = frozenset(cached.get("trees") or ())
    else:
        folder_set: set[str] = set()
        for f in blobs:
            parent = posixpath.dirname(f)
            while parent and parent not in folder_set:
                folder_set.add(parent)
                parent = posixpath.dirname(parent)
        folders = frozenset(folder_set)
    return blobs, folders, None


def _comparable_row(row: dict) -> str:
    fields = {k: row["fields"].get(k, {} if k == "attributes" else None) for k in project_file.COLUMNS[row["kind"]]}
    endpoints = sorted(row.get("endpoints", ()), key=lambda ep: ep["role"])
    return project_file._content({**row, "fields": fields, "endpoints": endpoints})


def check_l1_sqlite(
    case: str,
    *,
    cache_dir: Path | None = None,
    blobs: frozenset[str] | None = None,
    folders: frozenset[str] | None = None,
    fixtures: Path = real_references.FIXTURES,
    bundle: CaseBundle | None = None,
) -> list[str]:
    """L1: `.daodan` opens cleanly, passes `project_file.check`, builds an envelope, and stays synced with references."""
    bundle = bundle or load_case_bundle(case, fixtures)
    source, daodan_path = bundle.source, bundle.daodan_path
    if not daodan_path.is_file():
        return [f"{case} [L1]: missing {daodan_path.name}"]
    errors: list[str] = []
    try:
        bundle.ensure_daodan()
        if bundle.open_error is not None:
            raise bundle.open_error
        if bundle.app_id != APP_ID:
            errors.append(f"{case} [L1]: application_id={bundle.app_id:#x}, expected {APP_ID:#x}")
        if bundle.user_ver != project_file.FORMAT_VERSION:
            errors.append(f"{case} [L1]: user_version={bundle.user_ver}, expected {project_file.FORMAT_VERSION}")
        if bundle.head != 1:
            errors.append(f"{case} [L1]: head_rev={bundle.head}, expected 1 for generated reference")
        if bundle.check_error is not None:
            raise bundle.check_error
        src = bundle.src
        if src.get("repository_uri") != source.get("repo"):
            errors.append(f"{case} [L1]: repository_uri {src.get('repository_uri')!r} != {source.get('repo')!r}")
        if src.get("git_commit") != source.get("commit"):
            errors.append(f"{case} [L1]: git_commit {src.get('git_commit')!r} != {source.get('commit')!r}")
        committed_at = src.get("git_committed_at") or ""
        if not committed_at.endswith("Z"):
            errors.append(f"{case} [L1]: git_committed_at {committed_at!r} is not UTC (Z)")
        if bundle.has_command_log or bundle.has_choice:
            errors.append(f"{case} [L1]: reference contains stated commands or an execution choice")
        env = bundle.env or {}
        if env.get("schema") != "daodan/visual@1":
            errors.append(f"{case} [L1]: unexpected envelope schema {env.get('schema')!r}")
        cache_err: str | None = None
        if blobs is None and folders is None:
            blobs, folders, cache_err = _load_tree_cache(cache_dir, case, source)
        if cache_err:
            errors.append(f"{case} [L1]: {cache_err}")
        else:
            actual_state = bundle.db_state or {}
            sync_blobs = blobs or frozenset()
            sync_folders = folders or frozenset()
            if not sync_blobs and not sync_folders:
                sync_folders = frozenset(
                    project_file.key_of(row).removeprefix("directory:")
                    for row in actual_state.values()
                    if row["kind"] == "node" and (project_file.key_of(row) or "").startswith("directory:")
                )
                sync_blobs = frozenset(
                    project_file.key_of(row).removeprefix("file:")
                    for row in actual_state.values()
                    if row["kind"] == "node" and (project_file.key_of(row) or "").startswith("file:")
                )
            expected_rows = bundle.strict_rows(sync_folders, sync_blobs)
            all_kinds = project_file.COLUMNS
            ids = {r["key"]: str(uuid.uuid5(project_files.NAMESPACE, f"{case}:{r['key']}")) for r in expected_rows}
            assigned = project_rows.assign(expected_rows, ids)
            id_to_key = {ids[r["key"]]: r["key"] for r in expected_rows if r["kind"] in all_kinds}
            assigned_by_id = {r["id"]: r for r in assigned if r["kind"] in all_kinds}
            expected_ids = set(assigned_by_id)
            actual_ids = {oid for oid, r in actual_state.items() if r["kind"] in all_kinds}
            missing_ids = sorted(expected_ids - actual_ids)
            extra_ids = sorted(actual_ids - expected_ids)
            if missing_ids or extra_ids:
                missing_sample = [id_to_key[oid] for oid in missing_ids[:3]]
                errors.append(
                    f"{case} [L1]: .daodan out of sync with generator "
                    f"(missing={len(missing_ids)} e.g. {missing_sample}, extra={len(extra_ids)})"
                )
            else:
                drifted_nodes: list[str] = []
                drifted_other: list[str] = []
                for oid, exp_row in assigned_by_id.items():
                    if _comparable_row(actual_state[oid]) != _comparable_row(exp_row):
                        key = id_to_key[oid]
                        if exp_row["kind"] == "node":
                            drifted_nodes.append(key)
                        else:
                            drifted_other.append(f"{exp_row['kind']}:{key}")
                if drifted_nodes:
                    errors.append(
                        f"{case} [L1]: .daodan node attributes out of sync with generator "
                        f"({len(drifted_nodes)} nodes e.g. {drifted_nodes[:3]})"
                    )
                if drifted_other:
                    errors.append(
                        f"{case} [L1]: .daodan rows out of sync with generator "
                        f"({len(drifted_other)} objects e.g. {drifted_other[:3]})"
                    )
    except Exception as exc:
        errors.append(f"{case} [L1]: failed to open/verify {daodan_path.name}: {exc}")
    return errors


# ------------------------------------------------------------------ L2: Cross-file coherence & views


BROKEN_FLOW_EDGE_REASONS = frozenset({
    "nessuna freccia nella vista tra questi estremi",
    "nessuna freccia del tipo del passo tra questi estremi",
    "nessuna freccia nella vista con la prova del passo",
    "più frecce parallele portano lo stesso sito",
})


def check_l2_coherence(
    case: str,
    *,
    cache_dir: Path | None = None,
    blobs: frozenset[str] | None = None,
    folders: frozenset[str] | None = None,
    fixtures: Path = real_references.FIXTURES,
    bundle: CaseBundle | None = None,
) -> list[str]:
    """L2: Strict taxonomy, zero silent drops, store/external/species parity, title, and `app_view` invariants."""
    bundle = bundle or load_case_bundle(case, fixtures)
    folder, source, system, graph, commands = bundle.folder, bundle.source, bundle.system, bundle.graph, bundle.commands
    errors: list[str] = []
    if not source or not system or not graph:
        return [f"{case} [L2]: missing source.json, system.json, or graph.json"]

    errors += [f"[L2] {e}" for e in real_references.strict_shape(case, graph)]
    if commands is not None:
        errors += [f"[L2] {e}" for e in real_references.strict_commands_shape(case, graph=graph, commands=commands, system=system)]

    # Single internal system root / title check
    try:
        expected_title = project_files._title_of(case, system, strict=True)
    except ValueError as exc:
        errors.append(f"{case} [L2]: {exc}")
        expected_title = None

    # Store parity: every store:* in system.json must exist in graph.json["stores"]
    stores = graph.get("stores") or {}
    for node in system.get("nodes", []):
        for member in project_files._as_list(node.get("members")):
            if isinstance(member, str) and member.startswith("store:"):
                sname = member.removeprefix("store:")
                if sname not in stores:
                    errors.append(f"{case} [L2]: system node {node['name']!r} cites {member!r} missing from graph.stores")

    # Externals: valid external species, no framework/library registry ids, sys_ext_regs <= graph_ext_regs,
    # and species agreement across system.json <-> graph.json for shared registry ids.
    reg_entries = _registry_entries()
    sys_ext_types: dict[str, set[str]] = {}
    for node in system.get("nodes", []):
        if node.get("position") != "external":
            continue
        ntype = node.get("type")
        if ntype not in VALID_EXTERNAL_SPECIES:
            errors.append(f"{case} [L2]: system external {node['name']!r} has invalid external species {ntype!r}")
        reg = node.get("registry")
        if reg and reg in reg_entries:
            entry = reg_entries[reg]
            cat = entry.get("category") or ("service" if entry.get("kind") == "service" else "tool")
            if cat in ("framework", "library"):
                errors.append(f"{case} [L2]: system external {node['name']!r} uses {cat} registry id {reg!r}")
            elif ntype not in NON_SERVICE_EXTERNAL_SPECIES and isinstance(ntype, str):
                sys_ext_types.setdefault(reg, set()).add(ntype)

    graph_ext_types: dict[str, set[str]] = {}
    for ext in graph.get("externals", []):
        etype = ext.get("type")
        if etype not in VALID_EXTERNAL_SPECIES:
            errors.append(
                f"{case} [L2]: graph external {ext.get('registry') or ext.get('name')!r} has invalid external species {etype!r}"
            )
        reg = ext.get("registry")
        if reg and reg in reg_entries and etype not in NON_SERVICE_EXTERNAL_SPECIES and isinstance(etype, str):
            graph_ext_types.setdefault(reg, set()).add(etype)

    only_sys = sorted(set(sys_ext_types) - set(graph_ext_types))
    if only_sys:
        errors.append(f"{case} [L2]: external registry ids in system.json missing from graph.json: {only_sys}")
    for reg in sorted(set(sys_ext_types) & set(graph_ext_types)):
        if not (graph_ext_types[reg] <= sys_ext_types[reg]):
            errors.append(
                f"{case} [L2]: external {reg!r} species disagree between system.json ({sorted(sys_ext_types[reg])!r}) "
                f"and graph.json ({sorted(graph_ext_types[reg])!r})"
            )

    # Zero silent drops in project_files.rows_of(strict=True)
    cache_err: str | None = None
    if blobs is None and folders is None:
        blobs, folders, cache_err = _load_tree_cache(cache_dir, case, source)
    if cache_err:
        errors.append(f"{case} [L2]: {cache_err}")
    sync_blobs = blobs or frozenset()
    sync_folders = folders or frozenset()
    try:
        bundle.strict_rows(sync_folders, sync_blobs)
    except ValueError as exc:
        errors.append(f"{case} [L2]: project_files strict drop/ambiguity: {exc}")

    # Opened .daodan checks (title, app_view unassigned, flow navigability, isolated steps)
    daodan_path = bundle.daodan_path
    if daodan_path.is_file():
        try:
            bundle.ensure_daodan()
            if bundle.open_error is not None:
                raise bundle.open_error
            if bundle.check_error is not None:
                raise bundle.check_error
            if expected_title and bundle.title != expected_title:
                errors.append(f"{case} [L2]: project.name {bundle.title!r} != expected {expected_title!r}")
            env = bundle.env or {}
            db_state = bundle.db_state or {}
            view = app_view.view(env)
            view_edge_ids = {e["id"] for e in view.get("edges", ())}
            _, entities, files_list, top_nodes, owner = app_view._top(env, include_ui=app_view._has_persone(env))
            app_view._lift_system_nodes(env, entities, top_nodes, owner)
            mod_roots = [module_taxonomy.norm_root(m.get("root")) for m in graph.get("modules", [])]
            has_root_dot = "." in mod_roots
            if has_root_dot and view["unassigned"]["count"] > 0:
                errors.append(
                    f"{case} [L2]: app_view has {view['unassigned']['count']} unassigned files despite root '.' module "
                    f"(areas={view['unassigned']['areas'][:3]})"
                )
            elif not has_root_dot and view["unassigned"]["count"] > 0:
                # Files inside any declared module root must still never be unassigned
                leaked = [
                    entities[ref]["path"] for ref in files_list
                    if ref not in owner and any(
                        entities[ref]["path"] == r or entities[ref]["path"].startswith(r + "/") for r in mod_roots
                    )
                ]
                if leaked:
                    errors.append(f"{case} [L2]: {len(leaked)} files inside module roots are unassigned: {leaked[:3]}")

            owned_members_by_group: set[str] = {
                item["group"] for item in env.get("memberships", ())
                if isinstance(item.get("group"), str) and item.get("member") in owner
            }

            def _expected_visible(ref: str) -> bool:
                ent = entities.get(ref)
                if not ent:
                    return False
                if ent.get("type") == "external" or ent.get("location") == "external":
                    return ent.get("node_type") not in app_view.NON_SERVICE_EXTERNALS
                return ref in top_nodes or ref in owner or ref in owned_members_by_group

            for fl_res in bundle.flows():
                fl_ref = fl_res["flow"]
                for step in fl_res.get("steps", ()):
                    edge_id = step.get("edge")
                    reason = step.get("edge_reason")
                    if edge_id is not None:
                        if edge_id not in view_edge_ids:
                            errors.append(
                                f"{case} [L2]: flow {fl_ref} step {step.get('n')}: edge {edge_id!r} not in view"
                            )
                    elif reason in BROKEN_FLOW_EDGE_REASONS:
                        errors.append(
                            f"{case} [L2]: flow {fl_ref} step {step.get('n')}: unnavigable step ({reason})"
                        )
                    elif reason == "estremo fuori dalla vista":
                        rel = step.get("relation") or {}
                        raw_src, raw_dst = rel.get("source"), rel.get("target")
                        if isinstance(raw_src, str) and isinstance(raw_dst, str) and _expected_visible(raw_src) and _expected_visible(raw_dst):
                            errors.append(
                                f"{case} [L2]: flow {fl_ref} step {step.get('n')}: expected-visible ends "
                                f"{raw_src!r} -> {raw_dst!r} reported out of view"
                            )

            # Check for spurious isolated steps in multi-step variants using SQLite step_transitions.
            steps_by_variant: dict[str, list[dict]] = {}
            for row in db_state.values():
                if row["kind"] == "step":
                    steps_by_variant.setdefault(row["fields"]["variant_id"], []).append(row)
            for var_id, var_steps in steps_by_variant.items():
                if len(var_steps) < 2:
                    continue
                variant_row = db_state.get(var_id)
                entry_nodes = {
                    ep["node_id"] for ep in (variant_row or {}).get("endpoints", ())
                    if ep.get("role") in ("entry", "ingresso")
                }
                step_ids = {s["id"] for s in var_steps}
                connected: set[str] = set()
                for s in var_steps:
                    for tr in s.get("transitions", ()):
                        to_id = tr.get("to_step_id")
                        if to_id in step_ids and to_id != s["id"]:
                            connected.add(s["id"])
                            connected.add(to_id)
                for s in var_steps:
                    if s["id"] not in connected:
                        src_ids = {
                            db_state[eid]["fields"]["source_id"]
                            for eid in s.get("edges", ()) if eid in db_state and db_state[eid]["kind"] == "edge"
                        }
                        if not (src_ids & entry_nodes):
                            errors.append(
                                f"{case} [L2]: variant {var_id!r} has isolated step {s['fields'].get('label')!r}"
                            )
        except Exception as exc:
            errors.append(f"{case} [L2]: app_view verification failed: {exc}")
    return errors


# ------------------------------------------------------------------ L3: Completeness & manifests


def check_l3_completeness(
    case: str,
    blobs: set[str],
    trees: set[str],
    *,
    fixtures: Path = real_references.FIXTURES,
    bundle: CaseBundle | None = None,
) -> list[str]:
    """L3: Every manifest is a real blob (never a tree), module roots exist, workspace roots and expected.json align."""
    bundle = bundle or load_case_bundle(case, fixtures)
    graph, expected = bundle.graph, bundle.expected
    if not graph:
        return [f"{case} [L3]: missing graph.json"]
    errors: list[str] = []
    modules = graph.get("modules", [])
    covered_roots: set[str] = set()
    covered_manifests: set[str] = set()

    for m in modules:
        label = m.get("name") or m.get("root")
        root = module_taxonomy.norm_root(m.get("root"))
        covered_roots.add(root)
        if root != "." and root not in trees:
            errors.append(f"{case} [L3]: module {label!r} root {root!r} is not a directory in repo tree")
        manifest = m.get("manifest")
        if not isinstance(manifest, str) or not manifest.strip():
            errors.append(f"{case} [L3]: module {label!r} has no manifest")
        else:
            mpath = manifest.strip().rstrip("/")
            covered_manifests.add(mpath)
            if mpath in trees:
                errors.append(f"{case} [L3]: module {label!r} manifest {mpath!r} is a directory (tree), not a file")
            elif mpath not in blobs:
                errors.append(f"{case} [L3]: module {label!r} manifest {mpath!r} does not exist in repo blobs")
        for tech in m.get("technologies") or ():
            if isinstance(tech, str) and tech.casefold() in real_references.TECH_ALIASES:
                errors.append(f"{case} [L3]: module {label!r} uses unresolved tech alias {tech!r}")

    # Root Cargo.toml / workspace manifests present in repo must be covered in graph.json (or declared as a gap)
    gap_text = " ".join(
        str(g.get("what", "")) + " " + str(g.get("why", ""))
        for g in graph.get("gaps", []) if isinstance(g, dict)
    )
    for root_manifest in ("Cargo.toml", "go.work", "pnpm-workspace.yaml", "package.json", "pyproject.toml", "composer.json", "pom.xml"):
        if root_manifest in blobs and root_manifest not in covered_manifests and "." not in covered_roots:
            if root_manifest not in gap_text:
                errors.append(f"{case} [L3]: root manifest {root_manifest!r} exists in repo but is uncovered in graph.modules")

    # expected.json units alignment
    if expected is None:
        errors.append(f"{case} [L3]: missing expected.json")
    elif "units" not in expected:
        errors.append(f"{case} [L3]: expected.json lacks 'units' field")
    else:
        exp_roots = {module_taxonomy.norm_root(u.get("root")) for u in expected.get("units", []) if isinstance(u, dict)}
        ws = expected.get("workspace")
        ws_list = ws if isinstance(ws, list) else ([ws] if isinstance(ws, dict) else [])
        ws_roots = {module_taxonomy.norm_root(w.get("root")) for w in ws_list if isinstance(w, dict) and w.get("root")}
        effective_exp_roots = exp_roots | (ws_roots & covered_roots)
        if effective_exp_roots != covered_roots:
            only_exp = sorted(effective_exp_roots - covered_roots)
            only_graph = sorted(covered_roots - effective_exp_roots)
            errors.append(
                f"{case} [L3]: expected.json unit roots disagree with graph.json "
                f"(only_expected={only_exp[:5]}, only_graph={only_graph[:5]})"
            )
    return errors


# ------------------------------------------------------------------ L4: Source veracity (GraphQL + raw >512 KB fallback)


class BlobFetcher(Protocol):
    def tree(self, repo: str, commit: str) -> tuple[set[str], set[str], str]:
        """Return `(blobs, trees, committed_at_iso)` for the immutable commit."""
        ...

    def blobs(self, repo: str, commit: str, paths: Sequence[str]) -> dict[str, tuple[str | None, int | None]]:
        """Batch-fetch blobs via GraphQL: returns `{path: (text_or_none, byte_size_or_none)}`."""
        ...

    def raw_blob(self, repo: str, commit: str, path: str) -> str:
        """Fetch full raw UTF-8 text of a single blob at `(repo, commit, path)` (fallback for >512 KB GraphQL truncation)."""
        ...


def _repo_owner_name(repo_url: str) -> tuple[str, str]:
    cleaned = repo_url.rstrip("/")
    if cleaned.endswith(".git"):
        cleaned = cleaned[:-4]
    parts = cleaned.split("/")
    return parts[-2], parts[-1]


class GitHubBlobFetcher:
    """Read-only GitHub REST/GraphQL fetcher with optional local tree cache and automatic raw >512 KB fallback."""

    def __init__(self, *, token: str | None = None, cache_dir: Path | None = None):
        self._token = token
        self.cache_dir = cache_dir

    def _auth_token(self) -> str:
        if self._token is None:
            self._token = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()
        return self._token

    def _request_json(self, url: str, body: dict | None = None) -> dict:
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "Authorization": f"Bearer {self._auth_token()}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "daodan-verify-corpus",
                **({"Content-Type": "application/json"} if data is not None else {}),
            },
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def tree(self, repo: str, commit: str, *, case: str | None = None) -> tuple[set[str], set[str], str]:
        if self.cache_dir is not None and case and (self.cache_dir / f"{case}.json").is_file():
            cached = json.loads((self.cache_dir / f"{case}.json").read_text(encoding="utf-8"))
            if cached.get("commit") == commit:
                return set(cached.get("blobs") or ()), set(cached.get("trees") or ()), cached.get("committed_at") or ""
        owner, name = _repo_owner_name(repo)
        commit_data = self._request_json(f"https://api.github.com/repos/{owner}/{name}/git/commits/{commit}")
        tree_sha = commit_data["tree"]["sha"]
        committed_at = commit_data["committer"]["date"]
        tree_data = self._request_json(f"https://api.github.com/repos/{owner}/{name}/git/trees/{tree_sha}?recursive=1")
        if tree_data.get("truncated"):
            raise RuntimeError(f"GitHub git tree truncated for {owner}/{name}@{commit}")
        blobs = {item["path"] for item in tree_data.get("tree", []) if item.get("type") == "blob"}
        trees = {item["path"] for item in tree_data.get("tree", []) if item.get("type") == "tree"}
        return blobs, trees, committed_at

    def blobs(self, repo: str, commit: str, paths: Sequence[str]) -> dict[str, tuple[str | None, int | None]]:
        owner, name = _repo_owner_name(repo)
        out: dict[str, tuple[str | None, int | None]] = {}
        chunk_size = 40
        for start in range(0, len(paths), chunk_size):
            batch = list(paths[start:start + chunk_size])
            fields = []
            for idx, path in enumerate(batch):
                expr = json.dumps(f"{commit}:{path}")
                fields.append(f"f{idx}: object(expression: {expr}) {{ ... on Blob {{ text byteSize }} }}")
            query = f'query {{ repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) {{ {" ".join(fields)} }} }}'
            resp = self._request_json("https://api.github.com/graphql", {"query": query})
            if resp.get("errors"):
                raise RuntimeError(f"GitHub GraphQL error for {owner}/{name}@{commit}: {resp['errors']}")
            repo_obj = (resp.get("data") or {}).get("repository") or {}
            for idx, path in enumerate(batch):
                obj = repo_obj.get(f"f{idx}")
                if isinstance(obj, dict):
                    out[path] = (obj.get("text"), obj.get("byteSize"))
                else:
                    out[path] = (None, None)
        return out

    def raw_blob(self, repo: str, commit: str, path: str) -> str:
        owner, name = _repo_owner_name(repo)
        encoded = "/".join(urllib.parse.quote(seg, safe="") for seg in path.split("/"))
        url = f"https://raw.githubusercontent.com/{owner}/{name}/{commit}/{encoded}"
        req = urllib.request.Request(
            url,
            headers={"Authorization": f"Bearer {self._auth_token()}", "User-Agent": "daodan-verify-corpus"},
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.read().decode("utf-8", errors="replace")


def _collect_veracity_checks(system: dict, graph: dict, commands: dict | None) -> tuple[list[tuple[str, str, str | None]], list[tuple[str, str, str]], list[tuple[str, str, str]]]:
    """Return `(place_citations, symbol_checks, route_literal_checks)` across system, graph, and commands."""
    # place_citations: (where, place_str, has_or_none)
    citations: list[tuple[str, str, str | None]] = []
    symbols: list[tuple[str, str, str]] = []
    routes: list[tuple[str, str, str]] = []

    for node in system.get("nodes", []):
        where = f"system node {node.get('name')}"
        for m in project_files._as_list(node.get("members")):
            if isinstance(m, str) and not m.startswith(("store:", "module:")) and m != ".":
                citations.append((f"{where} member", m, None))
        for ev in project_files._as_list(node.get("evidence")):
            if isinstance(ev, str):
                citations.append((f"{where} evidence", ev, None))
        for pr in node.get("proof", []):
            if isinstance(pr, dict) and pr.get("at"):
                citations.append((f"{where} proof", pr["at"], pr.get("has")))
    for fl in system.get("flows", []):
        for idx, arrow in enumerate(fl.get("arrows", [])):
            if arrow.get("cite"):
                citations.append((f"flow {fl.get('name')}[{idx}]", arrow["cite"], arrow.get("has")))
            for item in arrow.get("next", ()):
                citations.append((f"flow {fl.get('name')}[{idx}] -> {item.get('to')}", item.get("cite", ""), item.get("has")))

    graph_places_fields = real_references.PLACES - {"used_by"}
    for place in real_references._places(graph, None, graph_places_fields):
        citations.append(("graph", place, None))
    modules = graph.get("modules") or []
    for ext in graph.get("externals") or ():
        for user in project_files._as_list(ext.get("used_by")):
            if isinstance(user, str) and real_references._resolve_unit_key(user, modules) is None:
                citations.append((f"graph external {ext.get('registry') or ext.get('name')} used_by", user, None))
    for route in (graph.get("entry_points") or {}).get("route", []):
        if route.get("at"):
            lit = route.get("literal")
            if lit is None:
                lit = route["path"].split("*")[0].rstrip("/") or "/"
            routes.append((f"route {route.get('path')}", route["at"], lit))

    if commands:
        # Exclude `declared_in` and `at` on top-level commands/logins from the generic pass to avoid double-checking them.
        cmd_with_has: set[str] = set()
        for idx, cmd in enumerate(commands.get("commands", [])):
            if cmd.get("declared_in"):
                citations.append((f"command[{idx}]", cmd["declared_in"], cmd.get("has")))
                cmd_with_has.add(cmd["declared_in"])
        for idx, login in enumerate(commands.get("logins", [])):
            if login.get("at"):
                citations.append((f"login[{idx}]", login["at"], login.get("has")))
                cmd_with_has.add(login["at"])
        for place in real_references._places(commands, None, real_references.COMMAND_PLACES):
            if place not in cmd_with_has:
                citations.append(("commands", place, None))

    for where, place, _ in citations:
        parsed = real_references.parse_place(place)
        if parsed and parsed[2]:
            symbols.append((where, parsed[0], parsed[2]))
    return citations, symbols, routes


def check_l4_veracity(
    case: str,
    fetcher: BlobFetcher,
    *,
    fixtures: Path = real_references.FIXTURES,
    bundle: CaseBundle | None = None,
) -> list[str]:
    """L4: Verify every cited path, line (non-empty), `has` (±3 lines), symbol, and route literal against the repo commit."""
    bundle = bundle or load_case_bundle(case, fixtures)
    source, system, graph, commands = bundle.source, bundle.system, bundle.graph, bundle.commands
    repo, commit = source.get("repo") or "", source.get("commit") or ""
    if not repo or not commit:
        return [f"{case} [L4]: missing repo or commit in source.json"]

    errors: list[str] = []
    if isinstance(fetcher, GitHubBlobFetcher):
        blobs_set, trees_set, _ = fetcher.tree(repo, commit, case=case)
    else:
        blobs_set, trees_set, _ = fetcher.tree(repo, commit)

    citations, symbols, routes = _collect_veracity_checks(system, graph, commands)
    needed_files: set[str] = set()

    for where, place, _ in citations:
        parsed = real_references.parse_place(place)
        if parsed is None:
            errors.append(f"{case} [L4] {where}: malformed place {place!r}")
            continue
        rel, line, sym = parsed
        rel = rel.rstrip("/")
        if reference.SECRETS.search(rel) and not reference.TEMPLATES.search(rel):
            # In system.json (matching reference.py), all non-template secret paths are forbidden.
            # In graph/commands, committed .env* files (e.g. .env.test, .env.development) are allowed when present in the commit.
            if where.startswith(("system ", "flow ")) or ".env" not in rel or rel not in blobs_set:
                errors.append(f"{case} [L4] {where}: {rel!r} is a secret file")
        if rel in blobs_set:
            if line is not None or sym is not None:
                needed_files.add(rel)
        elif rel in trees_set or rel == ".":
            if line is not None or sym is not None:
                errors.append(f"{case} [L4] {where}: {place!r} cites a line/symbol inside directory {rel!r}")
        else:
            errors.append(f"{case} [L4] {where}: {rel!r} does not exist at commit {commit[:10]}")

    for where, at, _ in routes:
        parsed = real_references.parse_place(at)
        if parsed and parsed[0].rstrip("/") in blobs_set:
            needed_files.add(parsed[0].rstrip("/"))

    fetched = fetcher.blobs(repo, commit, sorted(needed_files)) if needed_files else {}
    lines_by_file: dict[str, list[str]] = {}
    for path in sorted(needed_files):
        text, byte_size = fetched.get(path, (None, None))
        # Review Focus #4: GraphQL silently truncates blobs > 512 KB (`len(text.encode()) < byteSize`); fall back to raw.
        if text is None or (byte_size is not None and len(text.encode("utf-8")) < byte_size):
            text = fetcher.raw_blob(repo, commit, path)
        lines_by_file[path] = text.splitlines()

    for where, place, has in citations:
        parsed = real_references.parse_place(place)
        if parsed is None:
            continue
        rel, line, _ = parsed
        rel = rel.rstrip("/")
        if line is None:
            if has:
                errors.append(f"{case} [L4] {where}: {place!r} requires a line number to verify has={has!r}")
            continue
        if rel not in lines_by_file:
            continue
        lines = lines_by_file[rel]
        if not (1 <= line <= len(lines)):
            errors.append(f"{case} [L4] {where}: {place!r} outside file ({len(lines)} lines)")
            continue
        if not lines[line - 1].strip():
            errors.append(f"{case} [L4] {where}: {place!r} points to an empty line")
        if has:
            window = "\n".join(lines[max(0, line - 1 - NEAR):line + NEAR])
            if has not in window:
                errors.append(f"{case} [L4] {where}: {has!r} not within ±{NEAR} lines of {place!r}")

    for where, rel, sym in symbols:
        rel = rel.rstrip("/")
        if rel not in lines_by_file:
            continue
        ident = sym.rsplit(".", 1)[-1].rsplit("::", 1)[-1]
        if ident and not any(ident in line for line in lines_by_file[rel]):
            errors.append(f"{case} [L4] {where}: symbol {sym!r} not written in {rel!r}")

    for where, at, lit in routes:
        parsed = real_references.parse_place(at)
        if parsed is None or parsed[1] is None:
            continue
        rel, line, _ = parsed
        rel = rel.rstrip("/")
        lines = lines_by_file.get(rel)
        if lines is not None and 1 <= line <= len(lines):
            if lit not in lines[line - 1]:
                errors.append(f"{case} [L4] {where}: line {at!r} does not hold {lit!r}")

    return errors


# ------------------------------------------------------------------ L5: The App's answer


def check_l5_answer(
    case: str,
    *,
    fixtures: Path = real_references.FIXTURES,
    bundle: CaseBundle | None = None,
) -> list[str]:
    """L5: the App tells the flow of the case's sheet of facts as the source does; no sheet, nothing to compare."""
    sheet = flow_facts.sheet_of(case)
    if sheet is None:
        return []
    bundle = bundle or load_case_bundle(case, fixtures)
    if sheet["commit"] != bundle.source.get("commit"):
        return [f"{case} [L5]: the sheet of facts is of another commit"]
    try:
        bundle.ensure_daodan()
        if bundle.open_error is not None:
            raise bundle.open_error
        if bundle.check_error is not None:
            raise bundle.check_error
        if bundle.env is None:
            raise ValueError(f"missing {bundle.daodan_path.name}")
        answer = bundle.flow(f"flow:{sheet['flow']}")
    except ValueError as error:
        return [f"{case} [L5]: {error}"]
    return [f"{case} [L5]: {problem}" for problem in flow_facts.problems(answer, sheet)]


# ------------------------------------------------------------------ CLI


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="5-layer read-only verifier for the Daodan reference corpus.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--all", action="store_true", help="Verify all cases in examples/.")
    group.add_argument("--cases", help="Comma-separated case names.")
    parser.add_argument("--layers", default="1,2,3", help="Comma-separated subset of 1,2,3,4,5 (default: 1,2,3).")
    parser.add_argument("--cache", type=Path, help="Directory of cached GitHub tree JSONs (<dir>/<case>.json).")
    parser.add_argument("--json", type=Path, dest="out_json", help="Write full report JSON to this path.")
    args = parser.parse_args(argv)

    layers = {int(part.strip()) for part in args.layers.split(",") if part.strip()}
    selected = real_references.cases() if args.all else [c.strip() for c in args.cases.split(",") if c.strip()]
    fetcher = GitHubBlobFetcher(cache_dir=args.cache) if (3 in layers or 4 in layers) else None

    report: dict[str, dict[str, list[str]]] = {}
    totals = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    for case in selected:
        case_errs: dict[str, list[str]] = {}
        bundle = load_case_bundle(case)
        tree_blobs: set[str] | None = None
        tree_folders: set[str] | None = None
        if fetcher is not None and (layers & {1, 2, 3}):
            tree_blobs, tree_folders, _ = fetcher.tree(
                bundle.source.get("repo", ""), bundle.source.get("commit", ""), case=case
            )
        frozen_blobs = frozenset(tree_blobs) if tree_blobs is not None else None
        frozen_folders = frozenset(tree_folders) if tree_folders is not None else None
        if 1 in layers:
            e1 = check_l1_sqlite(case, cache_dir=args.cache, blobs=frozen_blobs, folders=frozen_folders, bundle=bundle)
            totals[1] += len(e1)
            if e1:
                case_errs["L1"] = e1
        if 2 in layers:
            e2 = check_l2_coherence(case, cache_dir=args.cache, blobs=frozen_blobs, folders=frozen_folders, bundle=bundle)
            totals[2] += len(e2)
            if e2:
                case_errs["L2"] = e2
        if 3 in layers:
            assert tree_blobs is not None and tree_folders is not None
            e3 = check_l3_completeness(case, tree_blobs, tree_folders, bundle=bundle)
            totals[3] += len(e3)
            if e3:
                case_errs["L3"] = e3
        if 4 in layers:
            e4 = check_l4_veracity(case, fetcher, bundle=bundle)  # type: ignore[arg-type]
            totals[4] += len(e4)
            if e4:
                case_errs["L4"] = e4
        if 5 in layers:
            e5 = check_l5_answer(case, bundle=bundle)
            totals[5] += len(e5)
            if e5:
                case_errs["L5"] = e5
        if case_errs:
            report[case] = case_errs

    if args.out_json:
        args.out_json.write_text(
            json.dumps({"cases": len(selected), "layers": sorted(layers), "totals": totals, "errors": report},
                       ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    total_errors = sum(totals[layer] for layer in layers)
    summary = ", ".join(f"L{layer}={totals[layer]}" for layer in sorted(layers))
    print(f"Verified {len(selected)} cases ({summary}) -> total_errors={total_errors}")
    for case, per_layer in list(report.items())[:25]:
        for layer_name, errs in per_layer.items():
            for msg in errs[:5]:
                print(f"  {msg}")
    return 0 if total_errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
