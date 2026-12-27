#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# ///
"""A Codebase Map run as `daodan/visual@1`: what the explorer draws, with nothing inferred here.

Reads only public APIs: the run snapshot (`snapshot_store`), the module graph (`modules`),
outlines and file imports (`source_reader`), card freshness (`semantic_store`), the stack
step's technologies (`technologies`: the list, and on each build unit its ids) and, when
the run has link rules, its flows (`flows`). States keep the producers' values:
`provenance`, `status` and card `freshness` are distinct fields, never promoted.
A relation's status is the one asked, never more certain than the weaker of its two nodes, and
every relation says who generated it (`generators`); both are set in `_finish_relations`, and
`incoherent_relations` checks the finished map.

Every node carries `location` (`internal`, `external`) and, when known, `node_type`
from the closed list of the flow model: an external module is a service or API, a service
the stack recognises the type of its registry entry, a route handler a service or API, the
symbol that binds a user action a screen, a store the type its link rule names. A node of
unknown type has none. Every node carries its `species` and whether it is `concrete` (`node_model`); its natures are
derived from those, never written. A framework, a library or a tool the stack recognises is a node of its own
(`technology:<id>`) under the abstract group «Tecnologie» (`group:technologies`), used by each module that declares
it. An external service and an item of `technologies` whose registry entry has a
logo carry the entry's id in `mark`; the others have none.

    python visual.py envelope RUN_DIR [--out FILE]
    python visual.py export RUN_DIR        # publishes .daodan/map/views/<run>/<digest>/visual.json
    python visual.py serve EXPORT_DIR      # http://127.0.0.1:<port>/, read-only

The MCP server serves the same page live (`codebase_map_ui`): `live_routes` answers with the
project's runs, a run's events and a run's envelope built at each request. Every server of the page
answers `/api/mark?id=ID` with the logo of a registry entry (`mark_files`).
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import posixpath
import shutil
import socket
import sys
import tempfile
import time
import traceback
from collections import defaultdict
from datetime import datetime, timezone
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path, PurePosixPath
from urllib.parse import parse_qsl, urlsplit, urlunsplit

SCRIPT_DIR = Path(__file__).resolve().parent

from daodan.core import card_store  # noqa: E402
from daodan.core import confinement  # noqa: E402
from daodan.core import edge_view, flow_evidence  # noqa: E402
from daodan.core import modules  # noqa: E402
from daodan.core import node_model  # noqa: E402
from daodan.core.paths import inside  # noqa: E402
from daodan.core import secret_mask  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core import semantic_store  # noqa: E402
from daodan.core import source_reader  # noqa: E402
from daodan.core.snapshot_store import logical_digest, open_snapshot, resolve_run_snapshot  # noqa: E402

SCHEMA = "daodan/visual@1"
LIMIT = 1000  # the readers' maximum per list: larger inputs are split, never cut in silence
TECHNOLOGY_CATEGORIES = ("framework", "tool")  # the registry's categories that are nodes under TECHNOLOGIES; libraries stay in module stacks
TECHNOLOGIES = "group:technologies"


def sanitize_address(text: str) -> str:
    """Keep the endpoint of a URL and let the secret check read the displayed text."""
    parts = urlsplit(text) if isinstance(text, str) else None
    if parts and parts.scheme and parts.netloc:
        host = parts.hostname or ""
        if ":" in host and not host.startswith("["):
            host = f"[{host}]"
        try:
            port = parts.port
        except ValueError:
            netloc = parts.netloc.rsplit("@", 1)[-1]
        else:
            netloc = f"{host}:{port}" if port else host
        text = urlunsplit((parts.scheme, netloc, parts.path, "", ""))
    return secret_mask.tool_result({"address": text}).get("address", "")


def _chunks(items: list, size: int = LIMIT):
    for start in range(0, len(items), size):
        yield items[start:start + size]


def _module_ref(module: dict) -> str:
    kind = "external" if module.get("location") == "external" else (
        "virtual" if module.get("provenance") == "virtual" else (
            "build" if module.get("provenance") == "build" else module.get("kind", "component")
        )
    )
    return f"{kind}:{module['id']}"


def _collector(entities: dict, relations: dict):
    """`entity` and `relation`, which add to `entities` and `relations` by ref, a second time merging the fields."""
    def entity(ref: str, kind: str, name: str, **fields) -> dict:
        found = entities.setdefault(ref, {"ref": ref, "type": kind, "name": name, "technical": ref.split(":", 1)[1],
                                          "description": "", "evidence": [], "gaps": []})
        found.update({key: value for key, value in fields.items() if value is not None})
        return found

    def relation(kind: str, source: str, target: str, status: str = "confirmed", *, named: str = "", **fields) -> None:
        """`named` sets apart parallel relations of one kind between the same two ends (two controls of a screen)."""
        ref = f"{kind}:{source}->{target}" + (f" {named}" if named else "")
        found = relations.setdefault(ref, {"ref": ref, "kind": kind, "source": source, "target": target,
                                           "status": status, "evidence": []})
        found.update(fields)

    return entity, relation


def _finish_relations(entities: dict, relations: dict) -> None:
    """Every relation of the map, whoever added it, gets here who generated it (`edge_view.generators`, from its own
    facts, unless its producer said it) and its status: the one asked, or its weaker node's where that is weaker
    (`node_model.relation_status`). Here and not where a relation is added: a node's status can come after."""
    for found in relations.values():
        found.pop("_confirmed_targets", None)
        found.setdefault("generators", edge_view.generators(found))
        found["status"] = node_model.relation_status(
            found.get("status"), *(entities[end].get("status") for end in (found["source"], found["target"]) if end in entities))


def incoherent_relations(envelope: dict) -> list[dict]:
    """The gaps (`incoherent_relation`) of the relations of a finished envelope that name a node the map does not
    have, or are more certain than the weaker of their two nodes (`node_model.STATUSES`). Nothing is mended here: a
    producer that gives such a relation is wrong, and the map says it."""
    statuses = {item["ref"]: item.get("status") for item in envelope["entities"]}
    gaps = []
    for found in envelope["relations"]:
        ends = (found["source"], found["target"])
        status = found.get("status") or "confirmed"
        if missing := [end for end in ends if end not in statuses]:
            cause = f"it names no node of the map: {', '.join(missing)}"
        elif node_model.relation_status(status, *(statuses[end] for end in ends)) != status:
            weaker = min(ends, key=lambda end: node_model.certainty(statuses[end]))
            cause = f"it is {status}, more certain than its node {weaker} ({statuses[weaker]})"
        else:
            continue
        gaps.append({"kind": "incoherent_relation", "refs": [end for end in ends if end in statuses],
                     "relation": found["ref"], "reason": f"incoherent_relation: {found['ref']}: {cause}",
                     "remedy": "run the analysis again; if the gap stays, what produced the relation is wrong"})
    return gaps


def _call(relations: dict, source: str, target: str, call: dict) -> None:
    """A resolved call from `source` to `target`, counted, with its site among the 20 a relation keeps."""
    status = call.get("confidence") or "confirmed"
    conflict = bool(call.get("conflict"))
    site_key = (call["file"], call["span"][0], call.get("target_id"))
    if status == edge_view.OBSERVED and not conflict and call.get("target_id"):
        confirmed = relations.get(f"calls:{source}->{target}")
        if confirmed is not None and site_key in confirmed.get("_confirmed_targets", ()):
            grades = list(dict.fromkeys([*(confirmed.get("grades") or ["confirmed"]), edge_view.OBSERVED]))
            confirmed["grades"] = grades
            return
    ref = f"calls:{source}->{target}" + (f" {status}" if status == edge_view.OBSERVED else "")
    if conflict:
        ref += " conflict"
    found = relations.setdefault(ref, {"ref": ref, "kind": "calls", "source": source, "target": target,
                                       "status": status, "evidence": [], **({"conflict": True} if conflict else {})})
    if status == "confirmed" and not conflict and call.get("target_id"):
        found.setdefault("_confirmed_targets", set()).add(site_key)
    found["counts"] = {"calls": found.get("counts", {}).get("calls", 0) + 1}
    evidence = {"path": call["file"], "line": call["span"][0]}
    if conflict or status == edge_view.OBSERVED:
        evidence.update({key: call[key] for key in ("resolver", "conflict") if key in call})
    found["evidence"] = [*found["evidence"], evidence][:20]


def _symbols(store, paths: list[str], cards_path: Path, entity, relation, gaps: list) -> None:
    """The symbols of `paths` from their outlines, with the card freshness the semantic store records and the card's
    purpose."""
    freshness, purpose = {}, {}
    if store.format == "sqlite":
        for chunk in _chunks(paths):
            meta = semantic_store.query_meta_code(store, cards_path=cards_path, paths=chunk,
                                                  include_history=False, limit=LIMIT * 20)
            for row in meta.get("symbols", []):
                freshness[(row["file"], row["name"])] = row["freshness"]
                purpose[(row["file"], row["name"])] = (row.get("card") or {}).get("purpose")
    for path in paths:
        outline = source_reader.outline_manifest(store, path, None, LIMIT)
        if outline.get("truncated"):
            gaps.append({"refs": [f"file:{path}"], "reason": f"symbols truncated at {LIMIT}"})
        for item in outline.get("items", []):
            if not item.get("symbol"):
                continue
            ref = f"symbol:{path}::{item['symbol']}"
            entity(ref, "symbol", item["symbol"], path=path, location="internal",
                   lines=[item.get("start"), item.get("end")], freshness=freshness.get((path, item["symbol"])),
                   description=purpose.get((path, item["symbol"])))
            relation("defines", f"file:{path}", ref)


def _derived(manifest: Path) -> tuple[dict, dict]:
    """The module graph and the stack the envelope is built on, written first when they are not fresh."""
    from daodan.core import technologies
    built = modules.ensure_graph(manifest)
    if built.get("state") == "failed":
        raise ValueError(f"module graph not available: {built.get('reason')}")
    return modules.load_graph(Path(built["graph"])), technologies.ensure(manifest)


def settle(run_dir: Path) -> None:
    """Write what `build_envelope` derives, so that an `inputs_stamp` taken next is the one the envelope is built on."""
    run_dir = Path(run_dir)
    _derived(resolve_run_snapshot(run_dir, json.loads((run_dir / "state.json").read_text(encoding="utf-8"))))


def build_envelope(run_dir: Path, *, symbols: bool = True) -> dict:
    """The run's envelope; without `symbols`, no file's outline or cards are read and its symbols are only the ends
    of its flows (the app's graph reads a file's symbols when the file is opened: `file_symbols`)."""
    from daodan.core import store_graph, technologies
    run_dir = Path(run_dir)
    state = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    manifest = resolve_run_snapshot(run_dir, state)
    graph, stack = _derived(manifest)
    cards_path = card_store.default_cards_path(manifest)

    entities: dict[str, dict] = {}
    relations: dict[str, dict] = {}
    memberships: list[dict] = []
    gaps: list[dict] = []
    entity, relation = _collector(entities, relations)

    # Modules: components, features, external modules and build units, with their own states.
    from daodan.core.delegated_tasks import runnable as runnable_task
    runnable_rec = runnable_task.recorded(manifest)
    if runnable_rec.get("state") == "missing" and runnable_task.path(manifest).exists():
        gaps.append({"refs": [], "reason": f"{runnable_task.FILE}: unreadable or incompatible version"})
    classified = ({one["id"]: one for one in (runnable_rec.get("output") or {}).get("modules") or ()
                   if isinstance(one, dict) and one.get("id")}
                  if runnable_rec.get("state") == "ran" else {})
    # Who judged: the task, and its version and the model where the record says them. Nothing is deduced.
    judged_by = {"origin": "model", "producer": runnable_task.NAME,
                 **({"version": str(runnable_rec["version"])} if type(runnable_rec.get("version")) in (int, str) else {}),
                 **({"model": runnable_rec["model"]} if isinstance(runnable_rec.get("model"), str) and runnable_rec["model"] else {})}
    by_id = {module["id"]: _module_ref(module) for module in graph.get("modules", [])}
    # Name the input that produced the module. Neither a toolchain it uses nor runnable's model wrote its name.
    module_sources = {
        "declared": {"producer": modules.DECLARED_FILE},
        "proposed": {"producer": modules.LEDGER_FILE},
        "build": {"producer": "module_derive"},
    }
    for module in graph.get("modules", []):
        ref = by_id[module["id"]]
        external = module.get("location") == "external"
        kind = ref.split(":", 1)[0]
        verdict = classified.get(module["id"])
        classification = {}
        own_desc = module.get("responsibility") or module.get("description") or ""
        ai_desc = ""
        if verdict is not None:
            if verdict.get("category") is not None:
                classification["module_category"] = verdict["category"]
            if verdict.get("kind") is not None:
                classification["module_kind"] = verdict["kind"]
            if isinstance(verdict.get("surfaces"), list):
                classification["surfaces"] = list(verdict["surfaces"])
            if isinstance(verdict.get("runnable"), bool):
                classification["runnable"] = verdict["runnable"]
            if not own_desc and isinstance(verdict.get("description"), str) and verdict["description"].strip():
                ai_desc = verdict["description"].strip()
            prov_keys = [*classification, *(["description"] if ai_desc else [])]
            if prov_keys:
                # The module can be declared or built even when the model supplied its classification or description.
                classification["field_provenance"] = {key: dict(judged_by) for key in prov_keys}
        entity(ref, kind, module["name"], description=own_desc or ai_desc,
               provenance=module.get("provenance"), status=module.get("status"),
               version_producer=module_sources.get(module.get("provenance")),
               concrete=node_model.concrete(node_model.ENVELOPE_SPECIES[kind], module.get("nature")),
               languages=module.get("languages"), toolchains=module.get("toolchains"),
               location="external" if external else "internal",
               evidence=[{"path": item.get("path"), "line": item.get("line")} for item in module.get("evidence", [])],
               gaps=list(module.get("gaps", [])), **classification)
        if external and not any(item.get("resolved") for item in module.get("evidence", [])):
            gaps.append({"refs": [ref], "reason": "external module without resolved evidence"})
        for conflict in module.get("conflicts", []):
            if conflict.get("kind") == "shared_member":
                gaps.append({"refs": [ref] + [by_id.get(other, f"component:{other}") for other in conflict.get("others", [])],
                             "reason": f"shared_member: {conflict.get('member')}"})
    for gap in graph.get("gaps", []):
        gaps.append({"refs": [by_id[item] for item in gap.get("modules", []) if item in by_id],
                     **flow_evidence.gap(gap, "module")})
    for edge in graph.get("edges", []):
        if edge.get("source") in by_id and edge.get("target") in by_id:
            relation(edge["kind"], by_id[edge["source"]], by_id[edge["target"]], edge.get("status", "confirmed"),
                     counts={edge["kind"]: edge.get("evidence_total", len(edge.get("evidence", [])))},
                     evidence=[{"path": site.get("path"), "line": site.get("line")} for site in edge.get("evidence", [])[:20]])

    for unit in stack.get("modules", stack["units"]):
        if unit["id"] in by_id:
            target_entity = entities[by_id[unit["id"]]]
            if unit["technologies"]:
                target_entity["technologies"] = unit["technologies"]
            for field in ("frameworks", "libraries", "resolved_libraries", "installed_libraries", "services", "tools"):
                if unit.get(field) is not None:
                    target_entity[field] = unit[field]

    with open_snapshot(manifest) as store:
        root, target = store["root"], store["target"]
        snapshot_digest = logical_digest(store)
        headers = dict(store.iter_file_headers_only())  # one pass, without the symbols a file's entry carries
        paths = sorted(headers)
        # Directories and files: the physical hierarchy.
        for path in paths:
            file_ref = f"file:{path}"
            entity(file_ref, "file", PurePosixPath(path).name, path=path, location="internal",
                   lines=headers[path].get("lines"))
            parent, child = PurePosixPath(path).parent, file_ref
            while str(parent) not in ("", "."):
                directory = f"directory:{parent.as_posix()}"
                seen = directory in entities
                if not seen:
                    entity(directory, "directory", parent.name, path=parent.as_posix(), location="internal")
                relation("contains", directory, child)
                memberships.append({"member": child, "group": directory, "view": "physical"})
                if seen:
                    break
                child, parent = directory, parent.parent
        if symbols:
            _symbols(store, paths, cards_path, entity, relation, gaps)
        for kind, source_file, target_file, call in store_graph.project_relations(store):
            source, target = f"file:{source_file}", f"file:{target_file}"
            if source in entities and target in entities:
                if call is None:
                    relation(kind, source, target)
                else:
                    _call(relations, source, target, call)

    # Services the stack recognises (one it only saw mentioned is no module's, nor a node): external modules the
    # registry proposes, with type, site and mark, linked only to declaring files.
    from daodan.core import service_registry
    marked = service_registry.marked()
    registry = {"producer": "technologies", "version": str(technologies.MATCHER_VERSION)}
    for item in stack["technologies"]:
        if item["category"] != "service":
            continue
        ref = f"external:{item['id']}"
        proposed = {} if ref in entities else {  # a module the project declares keeps its own states and evidence
            "provenance": "registry", "version_producer": registry, "status": "inferred",
            "evidence": [{"path": s["path"], "line": s["line"]} for s in technologies.sites(item["signs"]) if s["strength"] == "declared" and s["path"]][:20]}
        entity(ref, "external", item["name"], location="external", node_type=item["type"], site=item["site"],
               mark=item["id"] if item["id"] in marked else None, **proposed)
        for sign in technologies.sites(item["signs"]):
            source = f"file:{sign['path']}"
            if source in entities and sign["strength"] == "declared":
                key = f"uses:{source}->{ref}"
                used = relations.setdefault(key, {"ref": key, "kind": "uses", "source": source, "target": ref, "counts": {"uses": 0},
                                                  "status": "confirmed", "evidence": []})
                used["counts"]["uses"] += 1
                used["evidence"] = [*used["evidence"], {"path": sign["path"], "line": sign["line"]}][:20]

    # Frameworks and tools the stack recognises (a mention or a library is none): a node each, with its entry's type and
    # mark, under the abstract group «Tecnologie»; each module uses those it declares, at the declaring site (a
    # framework or tool with a central version at the site of the module's use of it: its `libraries` row).
    built = {item["id"]: item for item in stack["technologies"] if item["category"] in TECHNOLOGY_CATEGORIES}
    for ident, item in built.items():
        ref = f"technology:{ident}"
        entity(ref, "technology", item["name"], location="external", node_type=item["type"], provenance="registry",
               status="inferred", version_producer=registry, mark=ident if ident in marked else None,
               evidence=[{"path": s["path"], "line": s["line"]} for s in technologies.sites(item["signs"])
                         if technologies.module_declaration(s)][:20])
        memberships.append({"member": ref, "group": TECHNOLOGIES, "view": "logical"})
    if built:
        entity(TECHNOLOGIES, "group", "Tecnologie", location="internal",
               description="Framework, librerie e strumenti dello stack")
    for unit in stack.get("modules", stack["units"]):
        if unit["id"] not in by_id:
            continue
        used = {ident: site for ident, site in (unit.get("technology_evidence") or {}).items() if ident in built}
        for library in unit.get("libraries") or ():
            if library.get("id") in built:
                used.setdefault(library["id"], {"path": library["path"], "line": library.get("line")})
        for ident, site in used.items():
            relation("uses", by_id[unit["id"]], f"technology:{ident}", counts={"uses": 1},
                     evidence=[{"path": site["path"], "line": site.get("line")}])

    # Consolidate verified Step 4 `stack_review` proposals (`origin: "model"`, `status: "inferred"`):
    # - `support` and `challenge` record per-module technology scope/review metadata;
    # - `suggest` on a cataloged framework, tool or service adds an inferred node and `uses` edge with cited sites.
    from daodan.core.delegated_tasks import stack_review as stack_review_task
    stack_rev = stack_review_task.recorded(manifest)
    if stack_rev and stack_rev.get("state") == "ran":
        review_by = {
            "origin": "model",
            "producer": stack_review_task.NAME,
            **({"version": str(stack_rev["version"])} if type(stack_rev.get("version")) in (int, str) else {}),
            **({"model": stack_rev["model"]} if isinstance(stack_rev.get("model"), str) and stack_rev["model"] else {}),
        }
        reg_by_id = {entry["id"]: entry for entry in service_registry.load()["entries"]}
        has_tech_group = bool(built)
        for prop in (stack_rev.get("output") or {}).get("proposals") or ():
            if not isinstance(prop, dict):
                continue
            mod_id, cand, decision = prop.get("module"), prop.get("candidate"), prop.get("decision")
            if mod_id not in by_id or not isinstance(cand, str):
                continue
            mod_ent = entities[by_id[mod_id]]
            cited_ev = [{"path": s["path"], "line": s.get("line")}
                        for s in prop.get("cited") or () if isinstance(s, dict) and s.get("path")][:20]
            if decision in ("support", "challenge"):
                revs = mod_ent.setdefault("technology_reviews", {})
                revs[cand] = {"decision": decision, "scope": prop.get("scope") or "unknown", "provenance": "model"}
                fp = mod_ent.setdefault("field_provenance", {})
                fp.setdefault("technology_reviews", dict(review_by))
            elif decision == "suggest" and not prop.get("component") and cand in reg_by_id:
                reg_item = reg_by_id[cand]
                cat = reg_item.get("category")
                if cat == "service":
                    sref = f"external:{cand}"
                    if sref not in entities:
                        entity(sref, "external", reg_item["name"], location="external", node_type=reg_item.get("type"),
                               site=reg_item.get("site"), mark=cand if cand in marked else None,
                               provenance="model", version_producer=review_by, status="inferred",
                               generators=["model"], evidence=cited_ev)
                    relation("uses", by_id[mod_id], sref, "inferred", generators=["model"],
                             counts={"uses": max(1, len(cited_ev))}, evidence=cited_ev)
                elif cat in TECHNOLOGY_CATEGORIES:
                    tref = f"technology:{cand}"
                    if tref not in entities:
                        entity(tref, "technology", reg_item["name"], location="external", node_type=reg_item.get("type"),
                               provenance="model", status="inferred", version_producer=review_by,
                               generators=["model"], mark=cand if cand in marked else None, evidence=cited_ev)
                        memberships.append({"member": tref, "group": TECHNOLOGIES, "view": "logical"})
                        if not has_tech_group:
                            entity(TECHNOLOGIES, "group", "Tecnologie", location="internal",
                                   description="Framework, librerie e strumenti dello stack")
                            has_tech_group = True
                    relation("uses", by_id[mod_id], tref, "inferred", generators=["model"],
                             counts={"uses": max(1, len(cited_ev))}, evidence=cited_ev)

    # Memberships: a file belongs to every logical module that holds it; build and virtual units are physical groups.
    for module in graph.get("modules", []):
        ref = by_id[module["id"]]
        view = "physical" if module.get("provenance") in ("build", "virtual") else "logical"
        for path in module.get("files", []):
            if f"file:{path}" in entities:
                memberships.append({"member": f"file:{path}", "group": ref, "view": view})

    reports = []
    envelope_flows, linked = _flows(manifest, entities, by_id, graph, gaps, entity, reports)
    relations.update((item["ref"], item) for item in linked if item["source"] in entities and item["target"] in entities)
    _ui_nodes(manifest, entities, memberships, graph, by_id, envelope_flows, entity, relation, snapshot_digest, gaps)
    _finish_relations(entities, relations)
    for found in entities.values():
        if "address" in found:
            found["address"] = sanitize_address(found["address"])
        found["species"] = node_model.species_of(found)
        found.setdefault("concrete", node_model.concrete(found["species"]))
    from daodan.core import profile_flows
    declared_profiles = profile_flows.summary(manifest, graph.get("modules", []), by_id)
    envelope = {
        "schema": SCHEMA,
        "meta": {"project_root": root, "run_id": run_dir.name, "target": target,
                 "git": (graph.get("binding") or {}).get("git"), "snapshot_digest": snapshot_digest,
                 "modules_digest": graph.get("inputs_digest"),
                 "cards_digest": _cards_digest(cards_path, root),
                 "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
        "entities": sorted(entities.values(), key=lambda item: item["ref"]),
        "relations": sorted(relations.values(), key=lambda item: item["ref"]),
        "memberships": sorted(memberships, key=lambda item: (item["view"], item["group"], item["member"])),
        "gaps": gaps,
        "flows": envelope_flows,
        **({"passive": reports} if reports else {}),
        **({"profiles": declared_profiles} if declared_profiles else {}),
        "technologies": [{"id": item["id"], "name": item["name"], "type": item["type"] or "altro",
                          "category": item["category"], **({"mark": item["id"]} if item["id"] in marked else {}),
                          "paths": sorted({sign["path"] for sign in item["signs"]
                                           if sign["strength"] == "declared" and sign["path"]}),
                          # the declared sites by which a module's stack holds it, as `technologies.ensure` matches them
                          "evidence": [{"path": sign["path"], "line": sign["line"]} for sign in technologies.sites(item["signs"])
                                       if technologies.module_declaration(sign)]}
                         for item in stack["technologies"]],
    }
    gaps += incoherent_relations(envelope)  # none from the relations finished above: it guards what is added after them
    return envelope


def file_symbols(run_dir: Path, path: str) -> dict:
    """The symbols of the file `path` of the run, as the envelope has them (outline, card freshness and purpose), and
    the resolved calls that start or end in the file, each with its site and the declaration it reaches, with the first
    line of every declaration the reader gave: the app's graph puts each end on a symbol by its lines
    (`app_view`). Only this file's symbols are read."""
    run_dir = Path(run_dir)
    manifest = resolve_run_snapshot(run_dir, json.loads((run_dir / "state.json").read_text(encoding="utf-8")))
    entities: dict[str, dict] = {}
    gaps: list[dict] = []
    entity, relation = _collector(entities, {})
    with open_snapshot(manifest) as store:
        _symbols(store, [path], card_store.default_cards_path(manifest), entity, relation, gaps)
        packet = source_reader.graph_packet(store, [path], 1, LIMIT)
    if "calls" in packet.get("truncated", []):
        gaps.append({"refs": [f"file:{path}"], "reason": f"calls of the file reached the reader limit of {LIMIT}"})
    return {"entities": list(entities.values()), "gaps": gaps,
            "calls": [{"id": call["id"], "file": call["file"], "line": call["span"][0], **end}
                      for call in packet.get("calls", []) for end in edge_view.call_ends(call)],
            "declarations": {item["id"]: item["span"][0] for item in packet.get("declarations", [])}}


@lru_cache(maxsize=32)
def _index_languages(manifest, snapshot_stamp):
    from daodan.core import flows
    return tuple(flows._links_languages(manifest))


def inputs_stamp(run_dir: Path) -> tuple:
    """The live graph depends on the same evidence and reader versions as its persisted links."""
    from daodan.core import flows
    from daodan.core.delegated_tasks import runnable as runnable_task, stack_review as stack_review_task
    from daodan.core.store_graph import source_stamp
    from daodan.core import technologies
    from daodan.core import ui_context
    run_dir = Path(run_dir)
    manifest = run_dir / "snapshot" / "manifest.sqlite"
    inputs = flows._links_stamp(manifest)
    stable = all(s is None or s[-1] for s in inputs)
    languages = ()
    if inputs[0] and inputs[2]:
        languages = _index_languages(manifest, tuple(inputs[:3])) if stable else flows._links_languages(manifest)
    stamp = [flows._links_key([], inputs, languages)]
    read = [run_dir / "state.json", manifest.with_suffix(".json"), technologies.path(manifest),
            ui_context.path(manifest), manifest.with_name("flow-rules.json"),
            manifest.with_name("system-map.json"), manifest.with_name("flow-cards.json"),
            runnable_task.path(manifest), stack_review_task.path(manifest),
            card_store.default_cards_path(manifest)]
    for path in read:
        for item in (path, path.with_name(path.name + "-wal")):  # a SQLite store writes its log first
            try:
                identity = source_stamp(item)
            except FileNotFoundError:
                stamp.append((str(item), None))
            else:
                stamp.append((str(item), identity))
                stable = stable and bool(identity[-1])
    if not stable:
        stamp.append(object())  # no filesystem change clock: the next query must recheck its inputs
    return tuple(stamp)


def _cards_digest(cards_path: Path, root: str) -> str | None:
    """Digest of the card store's rows for this project, or None without a store."""
    if not Path(cards_path).is_file():
        return None
    rows = card_store.digests(cards_path, root)
    return hashlib.sha256(json.dumps(rows, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def _site(site: str) -> dict:
    path, _, line = site.rpartition(":")
    return {"path": path, "line": int(line)} if line.isdigit() else {"path": site, "line": None}


def _link_status(edge: dict) -> tuple[str, str]:
    if edge_view.uncertainty(edge):
        return "uncertain", edge.get("origin") or "dedotto"
    if edge.get("confidence") == edge_view.OBSERVED or edge.get("origin") == "osservato":
        return edge_view.OBSERVED, edge.get("origin") or "osservato"
    if edge.get("confidence") == "declared" or edge.get("origin") == "dichiarato":
        return "declared", edge.get("origin") or "dichiarato"
    return "confirmed", edge.get("origin") or "dedotto"


def _link_relations(links: dict) -> list[dict]:
    """The deduced links between two files, one relation per kind, files, key, profile and certainty: a route call
    `calls` the file whose route it reaches (`uncertain` when several do), a reader `reads` the file that writes
    the store key it reads. Evidence: the asking sites, then the offering ones, plus any profile config site.
    A single side is no relation. A relation's `generators` are those of the links it sums (`edge_view.generators`)."""
    found: dict[tuple, dict] = {}

    def add(kind, link_type, key, status, asking, offering, *link_items, origin="dedotto", grades=None, observed=None,
            profile=None, profile_site=None, condition=None):
        source, target = _site(asking)["path"], _site(offering[0])["path"]
        if source == target:
            return
        suffix = f" {status}" if status in ("uncertain", edge_view.OBSERVED, "declared") else ""
        prof_suffix = f" @{profile}" if profile else ""
        ref = f"{kind}:file:{source}->file:{target} {link_type} {key}{suffix}{prof_suffix}"
        item = found.setdefault(ref, {"ref": ref, "kind": kind, "source": f"file:{source}", "target": f"file:{target}",
                                      "status": status, "origin": origin, "link_type": link_type, "key": key,
                                      "counts": {kind: 0}, "asking": [], "offering": [], "profile_sites": [],
                                      "generators": [], "_seen": False,
                                      **({"profile": profile} if profile else {}),
                                      **({"condition": condition} if condition else {})})
        if item["_seen"] and item.get("condition") != condition:
            item.pop("condition", None)
        item["_seen"] = True
        if grades:
            item["grades"] = list(dict.fromkeys([*(item.get("grades") or ()), *grades]))
        if observed and "observed" not in item:
            item["observed"] = observed
        if profile_site and "profile_site" not in item:
            item["profile_site"] = profile_site
        if profile_site and profile_site not in item["profile_sites"]:
            item["profile_sites"].append(profile_site)
        made = {name for link in link_items for name in edge_view.generators(link)} | set(item["generators"])
        item["generators"] = [name for name in edge_view.GENERATORS if name in made]
        item["counts"][kind] += 1
        item["asking"] += [asking] if asking not in item["asking"] else []
        item["offering"] += [site for site in offering if site not in item["offering"]]

    for edge in links["edges"]:
        if edge.get("route") and edge.get("offered"):
            status, origin = _link_status(edge)
            add("calls", "rest", " ".join(edge["route"]), status, edge["site"], [edge["offered"]], edge,
                origin=origin, grades=edge.get("grades"), observed=edge.get("observed"),
                profile=edge.get("profile"), profile_site=edge.get("profile_site"),
                condition=edge.get("condition"))
    for gap in links["gaps"]:
        by_file = defaultdict(list)
        for site in gap.get("offered", []):
            by_file[_site(site)["path"]].append(site)
        for sites in by_file.values():
            add("calls", "rest", " ".join(gap["key"]), "uncertain", gap["site"], sites, gap)
    writers = defaultdict(list)
    for edge in links["edges"]:
        if edge["type"] == "scrive":
            writers[edge["to"]].append(edge)
    for edge in links["edges"]:
        if edge["type"] == "legge":
            read_status, _ = _link_status(edge)
            by_file: dict[tuple, list[tuple[dict, str | None, str | None]]] = defaultdict(list)
            for write in writers.get(edge["from"], []):
                if edge.get("profile") and write.get("profile") and edge["profile"] != write["profile"]:
                    continue
                prof = edge.get("profile") or write.get("profile")
                write_status, _ = _link_status(write)
                status = min(read_status, write_status, key=node_model.certainty)
                conds = sorted({c for c in (write.get("condition"), edge.get("condition")) if c})
                pair_cond = " && ".join(conds) if conds else None
                psite = edge.get("profile_site") or write.get("profile_site")
                by_file[_site(write["site"])["path"], status, prof].append((write, pair_cond, psite))
            for (_, status, prof), write_entries in by_file.items():
                writes = [entry[0] for entry in write_entries]
                pair_conds = {entry[1] for entry in write_entries}
                shared_cond = next(iter(pair_conds)) if len(pair_conds) == 1 and None not in pair_conds else None
                psite = next((entry[2] for entry in write_entries if entry[2]), None)
                add("reads", "store", edge["from"][len("store:"):], status, edge["site"],
                    [write["site"] for write in writes], edge, *writes,
                    profile=prof, profile_site=psite, condition=shared_cond)
    out = []
    for item in found.values():  # both sides (and any profile config site) in the 20 sites a relation keeps
        item.pop("_seen", None)
        asking = item.pop("asking")[:10]
        offering = item.pop("offering")[:10]
        config_sites = item.pop("profile_sites")
        sites = list(dict.fromkeys([*asking, *offering, *config_sites]))[:20]
        out.append({**item, "evidence": [_site(site) for site in sites]})
    return out


def _flows(manifest: Path, entities: dict, by_id: dict, graph: dict, gaps: list, entity, reports=None) -> tuple[list[dict], list[dict]]:
    """The run's flows, one per entry point, and its links as relations: the static ones (entry points bound to their
    definitions, direct calls, HTTP calls to the declared routes, uses of the services) without a model, and what the
    link rules recorded beside its snapshot add."""
    from daodan.core import flow_paths
    from daodan.core import flows
    from daodan.core import profile_flows
    rules_path = Path(manifest).with_name("flow-rules.json")
    try:
        links = flows.cached_links(Path(manifest), flows.load_rules(rules_path) if rules_path.is_file() else [])
    except (OSError, ValueError, KeyError) as error:
        gaps.append({"refs": [], "reason": f"the static links could not be computed: {error}"})
        return [], []
    # One restored environment belongs to the outer Python run. Its packages need no call site.
    environment = links.get("environments", {}).get("python")
    if environment:
        from daodan.core import technologies
        for module in graph.get("modules", []):
            target = entities[by_id[module["id"]]]
            installed = technologies.python_installed(module, environment, target)
            if installed:
                target["installed_libraries"] = [*target.get("installed_libraries", ()), *installed]
    names = {module["name"]: by_id[module["id"]] for module in graph.get("modules", []) if module["id"] in by_id}
    store_types = links.get("store_types", {})

    def ref(node: str) -> str:
        if node.startswith("store:"):
            name = node[len("store:"):]
            entity(node, "store", name, location="internal", node_type=store_types.get(name.split("/", 1)[0]))
            return node
        if node.startswith("module:"):
            name = node[len("module:"):]
            if name in names:
                return names[name]
            for prefix in ("external:", "technology:"):
                if f"{prefix}{name}" in entities:
                    return f"{prefix}{name}"
            return node
        found = f"symbol:{node}"
        if found not in entities:
            path, name = node.split("::", 1)
            entity(found, "symbol", name.split(".")[-1], path=path, location="internal")
        return found

    def step_row(edge: dict) -> dict:
        return {"source": ref(edge["from"]), "target": ref(edge["to"]), "type": edge["type"],
                "origin": edge["origin"], "generators": edge_view.generators(edge), "site": edge["site"],
                **{key: edge[key] for key in ("route", "confidence", "handler_confidence", "resolver", "conflict", "grades", "observed",
                                              "profile", "profile_site", "condition")
                   if key in edge}}

    if reports is not None:
        reports.extend(links.get("passive", ()))
    for name in links["stores"]:
        ref(f"store:{name}")  # a store is a node of the map even when no flow reaches it
    flow_cards_path = Path(manifest).with_name("flow-cards.json")
    stored_flow_cards: dict[str, dict] = {}
    file_hashes: dict[str, str | None] = {}
    if flow_cards_path.is_file():
        try:
            raw_fc = json.loads(flow_cards_path.read_text(encoding="utf-8"))
            if isinstance(raw_fc, dict) and isinstance(raw_fc.get("cards"), dict):
                stored_flow_cards = raw_fc["cards"]
                with open_snapshot(manifest) as fc_store:
                    file_hashes = {rel: hdr.get("hash") for rel, hdr in fc_store.iter_file_headers_only()}
        except (OSError, ValueError):
            stored_flow_cards = {}
    out = []
    trace_adj = flows.trace_index(links)
    profile_adj: dict[str, tuple[dict, dict]] = {}
    for entry in links["entries"]:
        if entry.get("passive"):
            evidence = entities[ref(entry["symbol"])].setdefault("evidence", [])
            evidence.extend({key: proof[key] for key in ("kind", "record_key", "locator")} for proof in entry["passive"])
        # A known handler can write on other paths even when the binding of this control is unproved.
        if reason := edge_view.uncertainty(entry):
            flow = {"nodes": [entry["symbol"]], "edges": [], "complete": False,
                    "gaps": [{**entry, "reason": reason, "kind": "unproved_entry",
                              "remedy": "Verify which function handles the event at this site."}]}
            variants: list[dict] = []
        else:
            flow = flows.trace(links, entry["symbol"], "from", index=trace_adj)
            flow_profiles = sorted({edge["profile"] for edge in flow["edges"] if edge.get("profile")})
            variants = []
            for prof in flow_profiles:
                padj = profile_adj.get(prof)
                if padj is None:
                    padj = profile_adj[prof] = flows.trace_index(links, profile=prof)
                pflow = flows.trace(links, entry["symbol"], "from", profile=prof, index=padj)
                psteps = [step_row(edge) for edge in pflow["edges"]]
                conditions = list(dict.fromkeys(
                    edge["condition"] for edge in pflow["edges"] if edge.get("profile") == prof and edge.get("condition")
                ))
                variants.append({
                    "name": prof,
                    "profile": prof,
                    "condition": "; ".join(conditions) if conditions else None,
                    "complete": pflow["complete"],
                    "nodes": sorted({ref(node) for node in pflow["nodes"]}),
                    "steps": psteps,
                    "gaps": flow_evidence.trace_gaps(pflow),
                })
        if variants:
            # Keep only steps reachable along profile-compatible paths (`map-model.md`, «Following a flow across
            # groups»): never cross from one profile's branch onto another profile's outgoing edge.
            steps = []
            seen_keys: set[tuple] = set()
            nodes_set: set[str] = {ref(entry["symbol"])}
            for variant in variants:
                nodes_set.update(variant["nodes"])
                for st in variant["steps"]:
                    skey = (st["source"], st["target"], st["type"], st["site"], st.get("profile"))
                    if skey not in seen_keys:
                        seen_keys.add(skey)
                        steps.append(st)
            flow_nodes = sorted(nodes_set)
        else:
            steps = [step_row(edge) for edge in flow["edges"]]
            flow_nodes = sorted({ref(node) for node in flow["nodes"]})
        divs = profile_flows.divergences(steps) if variants else []
        # A rule classifies the entry. Each step retains its own independent evidence and generators.
        source = entry.get("source")
        origin = {"modello": "model", "registro": "registry", "regola": "rule"}.get(source, source)
        card_meta: dict[str, object] = {}
        kept_fc = stored_flow_cards.get(f"from:{entry['symbol']}")
        if isinstance(kept_fc, dict) and not edge_view.uncertainty(entry):
            ev_hash = hashlib.sha256(json.dumps(flow, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            fc_files = kept_fc.get("files") if isinstance(kept_fc.get("files"), dict) else {}
            fc_fresh = kept_fc.get("evidence") == ev_hash and all(
                file_hashes.get(rel) == digest for rel, digest in fc_files.items()
            )
            if fc_fresh and isinstance(kept_fc.get("name"), str) and kept_fc["name"].strip():
                card_meta = {
                    "name": kept_fc["name"].strip(),
                    "description": str(kept_fc.get("text") or ""),
                    "card_type": kept_fc.get("type"),
                }
        prov = {
            **({"entry_kind": {"origin": origin, "producer": "entries"}} if origin else {}),
            **({"name": {"origin": "model", "producer": "flow_cards"},
                "description": {"origin": "model", "producer": "flow_cards"}} if card_meta else {}),
        }
        out.append({"ref": f"flow:{flow_paths.entry_id(entry)}", "entry": ref(entry["symbol"]), "entry_kind": entry["kind"],
                    **({"field_provenance": prov} if prov else {}),
                    **card_meta,
                    **{k: entry[k] for k in ("site", "column", "label", "event", "shape") if k in entry},
                    "complete": flow["complete"], "nodes": flow_nodes, "steps": steps,
                    **({"variants": variants} if variants else {}),
                    **({"divergences": divs} if divs else {}),
                    "gaps": flow_evidence.trace_gaps(flow)})
    for gap in links["gaps"]:
        count = f" × {gap['count']}" if gap.get("reason") == "alert_without_entry" else ""
        gaps.append({**flow_evidence.gap(gap, "link"), "refs": [ref(gap["symbol"])] if gap.get("symbol") else [],
                     "reason": f"flow: {gap['reason']}{count} ({gap['site']})", "cause": gap.get("cause") or gap["reason"]})
    for gap in links.get("source_gaps", ()):
        gaps.append({"refs": [], **flow_evidence.gap(gap, "entry_source")})
    return out, _link_relations(links)


_SURFACE_DEVICE: dict[str, tuple[str, str]] = {
    "web": ("dispositivo:browser", "Browser"),
    "webview": ("dispositivo:desktop", "Desktop"),
    "desktop": ("dispositivo:desktop", "Desktop"),
    "tui": ("dispositivo:terminale", "Terminale"),
    "android": ("dispositivo:android", "Android"),
    "ios": ("dispositivo:ios", "iOS"),
    "windows": ("dispositivo:windows", "Windows"),
}


def _under_root(rel: str, root: str) -> bool:
    clean = posixpath.normpath(rel.replace("\\", "/").lstrip("/") or ".")
    return inside(clean, root)


def _page_keys(apps: list[dict]) -> dict[str, str] | None:
    """Check all observed paths once, before they become screen names and references."""
    from daodan.core import observed_entries
    paths = {}
    for app in apps:
        for page in app.get("pages") or ():
            url = str(page.get("url") or "/")
            paths[url] = urlsplit(url).path or "/"
            for control in observed_entries._walk(page.get("controls") or []):
                landed = control.get("navigated")
                if isinstance(landed, str) and landed:
                    paths[landed] = urlsplit(landed).path or "/"
    if not paths:
        return {}
    checked = secret_mask.tool_result({"paths": list(paths.values())})
    if "paths" not in checked:
        return None
    return {url: f"route:{path}" for url, path in zip(paths, checked["paths"], strict=True)}


def _module_for_root(graph: dict, by_id: dict, root: str) -> str | None:
    """Resolve the backing module entity ref for UI target folder `root`, preferring build/physical units."""
    internal = [
        m for m in graph.get("modules", [])
        if m.get("id") in by_id and m.get("location", "internal") != "external"
    ]
    for provenance_check in (lambda m: m.get("provenance") in modules.PHYSICAL, lambda _m: True):
        for mod in internal:
            if not provenance_check(mod):
                continue
            members = [item.get("path") for item in mod.get("members") or () if isinstance(item, dict) and item.get("path")]
            manifests = [posixpath.dirname(p) or "." for p in mod.get("manifests") or () if isinstance(p, str)]
            candidates = {posixpath.normpath(p or ".") for p in (*members, *manifests)}
            if root in candidates:
                return by_id[mod["id"]]
    for mod in internal:
        if any(_under_root(path, root) for path in mod.get("files") or ()):
            return by_id[mod["id"]]
    return None


def _folder(root: object) -> str:
    return posixpath.normpath(str(root or "."))


def _collect_screens(
    root: str,
    entities: dict,
    envelope_flows: list[dict],
    framework_pages: list[dict],
    observed_apps: list[dict],
    page_keys: dict[str, str],
) -> dict[str, dict]:
    """Group the static routes and UI flows under `root` and the pages of `observed_apps` into screen entries (never
    `controllo` nodes). A pressed control whose press navigated to another page of the app is a move of its screen to that page's (`moves`:
    the target's key and the control); a page reached only that way (the exploration's cap) is a screen all the same."""
    screens: dict[str, dict] = {}

    def bucket(key: str, name: str, status: str) -> dict:
        screen = screens.setdefault(key, {"name": name, "status": status, "evidence": [], "flows": set(),
                                          "handlers": set(), "moves": [], "generators": []})
        for generator in edge_view.generators({"status": status}):
            if generator not in screen["generators"]:
                screen["generators"].append(generator)
        return screen

    def add_evidence(scr: dict, item: dict) -> None:
        if item.get("path") and item not in scr["evidence"]:
            scr["evidence"].append(item)

    for row in framework_pages:
        site = _site(str(row.get("site") or ""))
        if not row.get("page") or not site["path"] or not _under_root(site["path"], root):
            continue
        page_path = str(row.get("path") or site["path"])
        scr = bucket(f"route:{page_path}", page_path, "confirmed")
        add_evidence(scr, site)
        handler = f"symbol:{row['handler']}" if row.get("handler") else None
        if handler and handler in entities:
            scr["handlers"].add(handler)

    from daodan.core import observed_entries
    moves = []
    for obs in observed_apps:
        for page in obs.get("pages") or ():
            key = page_keys[str(page.get("url") or "/")]
            page_path = key.removeprefix("route:")
            scr = bucket(key, str(page.get("title") or page_path), "observed")
            code = page.get("status")
            if isinstance(code, int) and 400 <= code <= 599:
                # Multiple visits can share a route. Keep a failure visible even after a successful retry.
                scr["http_error"] = max(code, scr.get("http_error", 0))
            for control in observed_entries._walk(page.get("controls") or []):
                handler_id = control.get("handler_id")
                if isinstance(handler_id, str) and handler_id:
                    sym_ref = handler_id if handler_id.startswith("symbol:") else f"symbol:{handler_id}"
                    if sym_ref in entities:
                        scr["handlers"].add(sym_ref)
                # `navigated` is a page of the app's origin (`explore.cjs`); `left_the_app` has none: no screen
                landed = control.get("navigated")
                if isinstance(landed, str) and landed and (there := page_keys[landed]) != key:
                    moves.append((scr, there, control))
    for scr, there, control in moves:  # after the pages, so a page the browser opened keeps its own title
        bucket(there, there.removeprefix("route:"), "observed")
        scr["moves"].append((there, control))

    for flow in envelope_flows:
        entry_ref = flow.get("entry") or ""
        entry_ent = entities.get(entry_ref, {})
        site = _site(str(flow.get("site") or ""))
        rel_path = site["path"] or entry_ent.get("path") or ""
        is_ui = (
            flow.get("entry_kind") == "controllo dell'interfaccia"
            or entry_ent.get("node_type") == "schermata"
            or any(step.get("type") == "attiva" for step in flow.get("steps") or ())
        )
        if not is_ui or not rel_path or not _under_root(rel_path, root):
            continue
        scr = bucket(f"file:{rel_path}", PurePosixPath(rel_path).stem or rel_path, "confirmed")
        add_evidence(scr, site if site["path"] else {"path": rel_path, "line": None})
        scr["flows"].add(flow["ref"])
        if entry_ref in entities:
            scr["handlers"].add(entry_ref)

    for ent in list(entities.values()):
        if ent.get("type") == "symbol" and ent.get("node_type") == "schermata" and ent.get("path") and _under_root(ent["path"], root):
            scr = bucket(f"file:{ent['path']}", ent.get("name") or PurePosixPath(ent["path"]).stem, "confirmed")
            add_evidence(scr, {"path": ent["path"], "line": (ent.get("lines") or [None])[0]})
            scr["handlers"].add(ent["ref"])

    return screens


def _ui_nodes(
    manifest: Path,
    entities: dict,
    memberships: list,
    graph: dict,
    by_id: dict,
    envelope_flows: list[dict],
    entity,
    relation,
    digest: str,
    gaps: list | None = None,
) -> None:
    """Materialize deterministic `dispositivo`, `applicazione`, and `schermata` nodes from cached `ui.json`; the
    observed controls are those of the snapshot of `digest` (`observed_entries.apps`). A folder the browser explored on
    that snapshot and no target of a `ui.json` that ran covers (its own folder, or the one its command runs in) is an
    application all the same, with no device (the exploration does not record its surface). A press that navigated is an
    `attiva` relation, `observed`, from its screen to the page's, one per control name and event (`docs/concepts/map-model.md`, «The `attiva` edge»). What exists only
    because a target names it (its device, the module it uses, a screen with no page behind it) is `inferred` and says
    who gave the target (`generators`): the UI model, or the run that explored the folder."""
    from daodan.core import entry_points, observed_entries, ui_context
    ui_record = ui_context.recorded(manifest)
    observed_apps = observed_entries.apps(manifest, digest)
    page_keys = _page_keys(observed_apps)
    if page_keys is None:
        if gaps is not None:
            gaps.append({"refs": [], "reason": secret_mask.UNAVAILABLE})
        observed_apps, page_keys = [], {}
    if ui_record.get("state") == "ran":
        targets = [t for t in ui_record.get("targets") or ()
                   if isinstance(t, dict) and t.get("surface") and t.get("kind") and t.get("technology")]
    else:
        targets = []
    roots = {_folder(target.get("root")) for target in targets}

    def folders(target: dict) -> set[str]:
        """The folders whose pages are the target's: its own, and its command's where no target has that one."""
        root = _folder(target.get("root"))
        return {root} | ({_folder((target.get("command") or {}).get("cwd") or root)} - roots)

    covered = {folder for target in targets for folder in folders(target)}
    targets += [{"root": one.get("root")} for one in observed_apps if _folder(one.get("root")) not in covered]
    observed = {"producer": "observed_entries"}
    proposed = {"producer": ui_context.PROPOSED_BY}
    model = ui_record.get("model")
    if isinstance(model, str) and model:
        proposed["model"] = model
    if not targets:
        return
    try:
        framework_pages = entry_points.read_record(manifest).get("framework_entries") or []
    except (OSError, ValueError, KeyError, TypeError):
        framework_pages = []

    ordered = sorted(targets, key=lambda t: (_folder(t.get("root")), *(
        str(t.get(field) or "") for field in ("surface", "kind", "technology", "name"))))
    for target in ordered:
        root = _folder(target.get("root"))
        who, source = (["model"], proposed) if target.get("surface") else (["run"], observed)
        surface, ui_kind, tech = (str(target[field]) if target.get(field) else None
                                  for field in ("surface", "kind", "technology"))
        mod_ref = _module_for_root(graph, by_id, root)
        base_slug = modules.slug("-".join([root if root != "." else "root", *filter(None, (surface, ui_kind, tech))])) or "ui"
        app_ref = f"applicazione:{base_slug}"
        suffix = 2
        while app_ref in entities:
            app_ref = f"applicazione:{base_slug}-{suffix}"
            suffix += 1
        app_name = str(target.get("name") or (PurePosixPath(root).name if root != "." else
                                              f"{tech} ({surface})" if tech else
                                              entities[mod_ref]["name"] if mod_ref else "applicazione"))
        entity(app_ref, "applicazione", app_name, location="internal", node_type="applicazione",
               provenance="ui", generators=who, version_producer=source, status="inferred",
               surface=surface, ui_kind=ui_kind, technology=tech, root=root)
        if surface:
            dev_ref, dev_name = _SURFACE_DEVICE.get(surface, (f"dispositivo:{modules.slug(surface)}", surface))
            entity(dev_ref, "dispositivo", dev_name, location="external", node_type="dispositivo",
                   provenance="ui", generators=who, version_producer=source, status="inferred")
            memberships.append({"member": app_ref, "group": dev_ref, "view": "logical"})
            relation("contains", dev_ref, app_ref, "inferred", generators=who)
            relation("on", app_ref, dev_ref, "inferred", generators=who)
        if mod_ref:
            relation("uses", app_ref, mod_ref, "inferred", generators=who)

        explored = [one for one in observed_apps if _folder(one.get("root")) in folders(target)]
        screens = _collect_screens(root, entities, envelope_flows, framework_pages, explored, page_keys)
        # Only the fallback screen comes from the target. Real screens have their own route or browser evidence.
        fallback = not screens
        if fallback:
            screens["main"] = {"name": f"{app_name} (principale)", "status": "inferred", "generators": who,
                               "evidence": [], "flows": set(), "handlers": set(), "moves": []}
        app_key = app_ref.split(":", 1)[1]
        refs = {}
        for scr_key, scr in sorted(screens.items()):
            scr_slug = modules.slug(scr_key) or "main"
            scr_ref = refs[scr_key] = f"schermata:{app_key}/{scr_slug}"
            scr_n = 2
            while scr_ref in entities:
                scr_ref = refs[scr_key] = f"schermata:{app_key}/{scr_slug}-{scr_n}"
                scr_n += 1
            screen_source = source if fallback else (observed if scr["generators"] == ["run"] else {"producer": "visual"})
            # a page the browser opened is there: `observed` is the grade of its relations, no state of a node
            entity(scr_ref, "schermata", scr["name"], location="internal", node_type="schermata",
                   http_error=scr.get("http_error"),
                   provenance="ui", version_producer=screen_source, generators=scr["generators"],
                   status="confirmed" if scr["status"] == "observed" else scr["status"], root=root,
                   evidence=scr["evidence"][:20], flows=sorted(scr["flows"]) if scr["flows"] else None)
            memberships.append({"member": scr_ref, "group": app_ref, "view": "logical"})
            relation("contains", app_ref, scr_ref, scr["status"], generators=scr["generators"])
            for handler_ref in sorted(scr["handlers"]):
                if handler_ref in entities:
                    relation("triggers", scr_ref, handler_ref, scr["status"])
        for scr_key, scr in sorted(screens.items()):
            for there, control in scr["moves"]:
                name, event = str(control.get("name") or ""), "click"  # the press `explore.cjs` makes
                relation("attiva", refs[scr_key], refs[there], "observed", named=f"{event}:{name}",
                         control_name=name, control_role=control.get("role"), event=event,
                         **({"opened_by": control["opened_by"]} if control.get("opened_by") else {}))


def validate_envelope(envelope: dict) -> None:
    """Every reference a relation, a membership or a flow makes names an entity, or ValueError."""
    known = {item["ref"] for item in envelope["entities"]}
    used = [(item["ref"], end) for item in envelope["relations"] for end in (item["source"], item["target"])]
    used += [(f"membership of {item['member']}", end) for item in envelope["memberships"] for end in (item["member"], item["group"])]
    for flow in envelope["flows"]:
        used += [(flow["ref"], end) for end in flow["nodes"]]
        used += [(flow["ref"], end) for step in flow["steps"] for end in (step["source"], step["target"])]
        for variant in flow.get("variants") or ():
            used += [(flow["ref"], end) for end in variant["nodes"]]
            used += [(flow["ref"], end) for step in variant["steps"] for end in (step["source"], step["target"])]
    for owner, end in used:
        if end not in known:
            raise ValueError(f"{owner} names an unknown entity: {end}")


def export(run_dir: Path, store_root: Path) -> Path:
    """Publish the run's envelope once per input digest; an existing export is never rewritten.

    The file is written in a directory beside the destination and moved in place only
    when valid; a snapshot written by another parser identity, or a card store that
    changes while the envelope is built, publishes nothing.
    """
    run_dir, store_root = Path(run_dir).resolve(), Path(store_root).resolve()
    state = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    manifest = resolve_run_snapshot(run_dir, state)
    with open_snapshot(manifest) as store:
        root = store["root"]
        if store.get("parser_fingerprint") != snapshot.parser_fingerprint():
            raise ValueError(f"the snapshot of run {run_dir.name} was written by another parser identity; "
                             "refresh the run before exporting it")
    cards_path = card_store.default_cards_path(manifest)
    before = _cards_digest(cards_path, root)
    envelope = build_envelope(run_dir)
    validate_envelope(envelope)
    if _cards_digest(cards_path, root) != before:
        raise ValueError("the card store changed while the export was built; export again")
    stable = {**envelope, "meta": {key: value for key, value in envelope["meta"].items() if key != "created_at"}}
    digest = hashlib.sha256(json.dumps(stable, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
                            .encode("utf-8")).hexdigest()[:16]
    views = store_root / "views" / run_dir.name
    destination = views / digest
    if destination.is_dir():
        return destination
    views.mkdir(parents=True, exist_ok=True)
    confinement.reject_link_chain(views)
    partial = Path(tempfile.mkdtemp(prefix=f".{digest}.", dir=views))
    try:
        (partial / "visual.json").write_text(json.dumps(envelope, ensure_ascii=False, separators=(",", ":")),
                                             encoding="utf-8")
        os.replace(partial, destination)
    except BaseException:
        shutil.rmtree(partial, ignore_errors=True)
        raise
    return destination


_TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
          ".mjs": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".json": "application/json",
          ".svg": "image/svg+xml", ".png": "image/png", ".ico": "image/x-icon", ".woff2": "font/woff2", ".txt": "text/plain; charset=utf-8"}
# `http://ipc.localhost` is where a page in Daodan's window speaks to the window (Tauri); no server answers there.
_POLICY = ("default-src 'self'; connect-src 'self' http://ipc.localhost; img-src 'self' data:; "
           "style-src 'self' 'unsafe-inline'; worker-src 'self' blob:")


class _Server(ThreadingHTTPServer):
    # On Windows SO_REUSEADDR lets a second server bind a port in use and take part of its connections.
    allow_reuse_address = sys.platform != "win32"
    linger = 5  # seconds a connection keeps reading after its answer, waiting for the client to close

    def shutdown_request(self, request):
        """Close in stages (RFC 9112, 9.6): a refused POST is answered before its body is read, and a close with
        bytes unread resets the connection, which can erase the answer before the client reads it. So the write
        side closes first, then what the client still sends is read and dropped until it closes, at most
        `linger` seconds."""
        deadline = time.monotonic() + self.linger
        try:
            request.shutdown(socket.SHUT_WR)
            while (left := deadline - time.monotonic()) > 0:
                request.settimeout(left)
                if not request.recv(65536):
                    break
        except OSError:  # the client reset, or still sends at the deadline: the connection closes all the same
            pass
        self.close_request(request)


def live_routes(service, cache=None) -> dict:
    """The JSON routes of a live explorer over one MapService; a refused request raises ValueError."""
    from daodan.core import app_view, view_cache
    views = cache if cache is not None else view_cache.ViewCache()

    def run_dir(query: dict) -> Path:
        return service.root / "runs" / service.status(query["run"])["run_id"]

    def envelope(query: dict) -> dict:
        return build_envelope(run_dir(query))

    def view_route(query: dict) -> dict:
        shown, groups, natures, mode, profile = view_cache.view_params(query)
        return views.for_run(
            run_dir(query), ("view", shown, groups, natures, mode, profile),
            lambda env, symbols_of: app_view.view(
                env, groups, shown, symbols_of, None if natures is None else list(natures), mode, profile=profile))

    def flow_route(query: dict) -> dict:
        groups, natures, mode, profile = view_cache.flow_params(query)
        ref = query.get("id")
        if ref is None or ref == "":
            return views.for_run(
                run_dir(query), ("flows", profile),
                lambda env, _symbols_of: app_view.flows_list(env, profile=profile))
        return views.for_run(
            run_dir(query), ("flow", ref, groups, natures, mode, profile),
            lambda env, symbols_of: app_view.flow(
                env, ref, groups, symbols_of, profile=profile,
                natures=None if natures is None else list(natures), mode=mode))

    def symbols_route(query: dict) -> dict:
        file = query.get("file")
        return views.for_run(
            run_dir(query), ("symbols", file),
            lambda env, symbols_of: app_view.symbols(env, file, symbols_of))

    return {"/api/runs": lambda query: service.runs(),
            "/api/events": lambda query: service.events(
                query["run"], after=int(query.get("after", 0)),
                limit=int(query.get("limit", 100)),
                pipeline_after=int(query.get("pipeline_after", 0)),
            ),
            "/api/modules": lambda query: service.modules(query["run"], query=query.get("query")),
            "/api/stack": lambda query: service.stack(query["run"], module=query.get("module")),
            "/api/pulse": lambda query: service.live_pulse(
                after=int(query.get("after", 0)), limit=int(query.get("limit", 100))
            ),
            "/api/requests": lambda query: service.ui_requests(),
            "/api/findings": lambda query: service.ui_findings(),
            "/api/view": view_route,
            "/api/flow": flow_route,
            "/api/symbols": symbols_route,
            "/data/visual.json": envelope}


def export_routes(export_dir: Path) -> dict:
    """View and flow routes over one static `visual.json` export, for `visual.py serve`."""
    from daodan.core import app_view, view_cache
    envelope_path = Path(export_dir).resolve() / "visual.json"
    loaded: list[dict] = []

    def envelope() -> dict:
        if not loaded:
            loaded.append(json.loads(envelope_path.read_text(encoding="utf-8")))
        return loaded[0]

    def symbols_of(path: str) -> dict:
        env = envelope()
        return {"entities": [e for e in env.get("entities", []) if e.get("type") == "symbol" and e.get("path") == path],
                "declarations": {}, "calls": [], "gaps": []}

    def view_route(query: dict) -> dict:
        shown, groups, natures, mode, profile = view_cache.view_params(query)
        return app_view.view(
            envelope(), groups, shown, symbols_of, None if natures is None else list(natures), mode, profile=profile)

    def flow_route(query: dict) -> dict:
        groups, natures, mode, profile = view_cache.flow_params(query)
        ref = query.get("id")
        if ref is None or ref == "":
            return app_view.flows_list(envelope(), profile=profile)
        return app_view.flow(
            envelope(), ref, groups, symbols_of, profile=profile,
            natures=None if natures is None else list(natures), mode=mode)

    return {"/api/view": view_route, "/api/flow": flow_route}


def live_stream(service):
    """Generator of SSE frames `(event_name, payload_dict)` for `/api/stream`."""
    def frames(query: dict, should_stop):
        run_id = query.get("run")
        after = int(query.get("after", 0))
        pipeline_after = int(query.get("pipeline_after", 0))
        pulse_after = int(query.get("pulse_after", 0))
        once = query.get("once") == "1"
        max_seconds = min(float(query.get("max_seconds", 15)), 60.0)
        deadline = time.monotonic() + max_seconds

        def poll():
            nonlocal after, pipeline_after, pulse_after
            payload: dict = {}
            pulse = service.live_pulse(after=pulse_after, limit=100)
            if pulse["events"]:
                pulse_after = pulse["next_cursor"]
                payload["pulse"] = pulse
            if run_id:
                ev = service.events(run_id, after=after, limit=100, pipeline_after=pipeline_after)
                if ev["next_cursor"] != after or ev["pipeline"]["next_cursor"] != pipeline_after:
                    after = ev["next_cursor"]
                    pipeline_after = ev["pipeline"]["next_cursor"]
                    payload["run_events"] = ev
            return payload

        initial = {"pulse": service.live_pulse(after=pulse_after, limit=100)}
        pulse_after = initial["pulse"]["next_cursor"]
        if run_id:
            ev = service.events(run_id, after=after, limit=100, pipeline_after=pipeline_after)
            after, pipeline_after = ev["next_cursor"], ev["pipeline"]["next_cursor"]
            initial["run_events"] = ev
        yield "snapshot", initial
        if once:
            return
        while not should_stop() and time.monotonic() < deadline:
            time.sleep(0.15)
            if should_stop():
                break
            delta = poll()
            if delta:
                yield "update", delta

    return {"/api/stream": frames}


def live_actions(service) -> dict:
    """What the page may ask: a request for the host session, and a run, which runs no project command (`run_commands`
    `none`)."""
    return {"/api/requests": lambda body: service.ui_request(body.get("kind"), body.get("scope"), body.get("text", "")),
            "/api/runs": lambda body: service.create_run(body["target"], body["run_id"], run_commands="none")}


def mark_files(marks) -> dict:
    """The image the map's page asks of every server: the mark of the registry entry `id` (`service_registry.Marks`);
    any other id, or none, is 404."""
    return {"/api/mark": lambda query: marks.file(query.get("id"))}


MAX_UPLOAD = 64 * 1024 * 1024  # 64 MiB: `.daodan` project file sent from the GUI


def make_server(export_dir: Path | None, assets_dir: Path, port: int = 0, routes: dict | None = None,
                actions: dict | None = None, token: str | None = None,
                stream: dict | None = None, mounts: dict | None = None, files: dict | None = None,
                uploads: dict | None = None) -> ThreadingHTTPServer:
    """A server on 127.0.0.1, read-only without `actions`: the viewer's files listed at start, and the export's envelope.

    `mounts` maps a name to a further folder of files, served under `/<name>/` by the same rules as the assets.

    `routes` maps an exact path to a function of the query that returns JSON, in place of
    an export: a ValueError, a missing parameter or an unreadable file answers 400; a project
    another helper holds (`confinement.ProjectBusy`) answers 503, busy now, as an action does;
    an unexpected error logs its traceback to stderr and answers 500 JSON.
    `files` maps an exact path to a function of the query that returns the file to serve, or None
    for none (404); the token may come in the query, as for the stream: an image sends no header.
    `actions` maps an exact path to a function of a POSTed JSON object of at most 16 KiB;
    a POST from another origin, or one that is not JSON, is refused before it is read.
    `uploads` maps an exact path to a function `(bytes, query)` of a POSTed `application/octet-stream` body of at most
    `MAX_UPLOAD`, with the same origin and token checks.
    With `token`, every route and action also needs the `X-Daodan-Token` header: another
    local user who finds the port cannot read the project or queue requests.

    Paths are matched exactly against the list, so no request reaches a file outside it,
    a directory is never listed and a link in the assets is never served. A request whose
    Host is not this server is refused, and no response allows other origins.
    """
    assets_dir = Path(assets_dir).resolve()
    allowed: dict[str, Path] = {}
    folders = [("", assets_dir), *((f"/{name}", Path(folder).resolve()) for name, folder in (mounts or {}).items())]
    for prefix, folder in folders:
        for path in sorted(folder.rglob("*")) if folder.is_dir() else []:
            relative = path.relative_to(folder)
            if path.is_file() and not any((folder / Path(*relative.parts[:index])).is_symlink()
                                          for index in range(1, len(relative.parts) + 1)):
                allowed[f"{prefix}/{relative.as_posix()}"] = path
        if f"{prefix}/index.html" in allowed:
            allowed[f"{prefix}/"] = allowed[f"{prefix}/index.html"]
    if export_dir is not None:
        allowed["/data/visual.json"] = Path(export_dir).resolve() / "visual.json"
    routes, actions, stream, files, uploads = routes or {}, actions or {}, stream or {}, files or {}, uploads or {}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802 - the stdlib names the method
            port = self.server.server_address[1]
            if self.headers.get("Host") not in (f"127.0.0.1:{port}", f"localhost:{port}"):
                return self._send(421, b"misdirected request", "text/plain; charset=utf-8")
            address = urlsplit(self.path)
            query = dict(parse_qsl(address.query))
            if address.path in stream:
                if not self._authorized(query.get("token")):
                    return self._json(403, {"error": "refused"})
                return self._sse(stream[address.path], query)
            if address.path in routes:
                if not self._authorized():
                    return self._json(403, {"error": "refused"})
                return self._call(lambda: routes[address.path](query))
            if address.path in files:
                if not self._authorized(query.get("token")):
                    return self._json(403, {"error": "refused"})
                try:
                    found = files[address.path](query)
                    body = None if found is None else found.read_bytes()
                except (ValueError, KeyError, TypeError, OSError) as error:
                    return self._json(400, {"error": str(error)})
                except Exception as error:
                    return self._fail(error)
                if body is None:
                    return self._send(404, b"not found", "text/plain; charset=utf-8")
                return self._send(200, body, _TYPES.get(found.suffix.lower(), "application/octet-stream"))
            if address.path == "/data/visual.json" and not self._authorized():
                return self._json(403, {"error": "refused"})
            target = allowed.get(address.path)
            if target is None or not target.is_file():
                return self._send(404, b"not found", "text/plain; charset=utf-8")
            return self._send(200, target.read_bytes(), _TYPES.get(target.suffix.lower(), "application/octet-stream"))

        def do_POST(self):  # noqa: N802 - the stdlib names the method
            port = self.server.server_address[1]
            origins = (f"http://127.0.0.1:{port}", f"http://localhost:{port}")
            address = urlsplit(self.path)
            if self.headers.get("Host") not in (origin[7:] for origin in origins):
                return self._send(421, b"misdirected request", "text/plain; charset=utf-8")
            length = self.headers.get("Content-Length") or ""
            length = int(length) if length.isascii() and length.isdigit() else 0
            if address.path in uploads:
                if (self.headers.get("Origin") not in origins
                        or self.headers.get("Content-Type") != "application/octet-stream" or not self._authorized()):
                    return self._json(403, {"error": "refused"})
                if not 0 < length <= MAX_UPLOAD:
                    return self._json(400, {"error": "il file è vuoto o supera il limite di 64 MB"})

                def take():
                    if len(data := self.rfile.read(length)) != length:  # the connection closed first
                        raise ValueError("il file non è arrivato intero")
                    return uploads[address.path](data, dict(parse_qsl(address.query)))

                return self._call(take)
            action = actions.get(address.path)
            if (action is None or self.headers.get("Origin") not in origins or not 0 < length <= 16384
                    or self.headers.get("Content-Type") != "application/json" or not self._authorized()):
                return self._json(403, {"error": "refused"})

            def run_action():
                body = json.loads(self.rfile.read(length))
                if not isinstance(body, dict):
                    raise ValueError("the body is not a JSON object")
                return action(body)

            return self._call(run_action)

        def _call(self, fn) -> None:
            try:
                result = fn()
            except confinement.ProjectBusy as error:
                return self._json(503, {"error": str(error)})
            except (ValueError, KeyError, TypeError, OSError) as error:
                return self._json(400, {"error": str(error)})
            except Exception as error:
                return self._fail(error)
            try:
                body = json.dumps(result, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            except Exception as error:
                return self._fail(error)
            self._send(200, body, "application/json")

        def _log_error(self, error: Exception) -> None:
            if sys.stderr is not None:
                try:
                    traceback.print_exc(file=sys.stderr)
                except Exception:
                    try:
                        sys.stderr.write(f"{type(error).__name__}: {error}\n")
                    except Exception:
                        pass  # stderr unavailable: still answer the client

        def _fail(self, error: Exception) -> None:
            self._log_error(error)
            self._json(500, {"error": f"errore interno del server ({type(error).__name__})"})

        def _authorized(self, query_token: str | None = None) -> bool:
            given = self.headers.get("X-Daodan-Token") or query_token or ""
            return token is None or hmac.compare_digest(given, token)

        def _sse_failure(self, message: str) -> None:
            try:
                frame = (
                    f"event: failure\n"
                    f"data: {json.dumps({'error': message}, ensure_ascii=False, separators=(',', ':'))}\n\n"
                ).encode("utf-8")
                self.wfile.write(frame)
                self.wfile.flush()
            except OSError:
                pass

        def _sse(self, producer, query: dict) -> None:
            try:
                iterator = iter(producer(query, lambda: bool(getattr(self.server, "_BaseServer__shutdown_request", False))))
                first_event, first_data = next(iterator)
            except StopIteration:
                first_event, first_data = None, None
            except confinement.ProjectBusy as error:
                return self._json(503, {"error": str(error)})
            except (ValueError, KeyError, TypeError, OSError) as error:
                return self._json(400, {"error": str(error)})
            except Exception as error:
                return self._fail(error)
            first_frame: bytes | None = None
            if first_event is not None:
                try:
                    first_frame = (
                        f"event: {first_event}\n"
                        f"data: {json.dumps(first_data, ensure_ascii=False, separators=(',', ':'))}\n\n"
                    ).encode("utf-8")
                except Exception as error:
                    return self._fail(error)
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Connection", "close")
            self.end_headers()
            try:
                if first_frame is not None:
                    try:
                        self.wfile.write(first_frame)
                        self.wfile.flush()
                    except OSError:
                        return
                while True:
                    try:
                        event_name, payload = next(iterator)
                    except StopIteration:
                        break
                    except (confinement.ProjectBusy, ValueError, KeyError, TypeError, OSError) as error:
                        self._log_error(error)
                        self._sse_failure(str(error))
                        break
                    except Exception as error:
                        self._log_error(error)
                        self._sse_failure(f"errore interno del server ({type(error).__name__})")
                        break
                    try:
                        frame = (
                            f"event: {event_name}\n"
                            f"data: {json.dumps(payload, ensure_ascii=False, separators=(',', ':'))}\n\n"
                        ).encode("utf-8")
                    except Exception as error:
                        self._log_error(error)
                        self._sse_failure(f"errore interno del server ({type(error).__name__})")
                        break
                    try:
                        self.wfile.write(frame)
                        self.wfile.flush()
                    except OSError:
                        break
            finally:
                self.close_connection = True

        def _json(self, code: int, value) -> None:
            self._send(code, json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8"), "application/json")

        def _send(self, code: int, body: bytes, kind: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Content-Security-Policy", _POLICY)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):  # quiet: the terminal shows only the address
            return

    return _Server(("127.0.0.1", port), Handler)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    envelope_parser = sub.add_parser("envelope", help="print or write the envelope of a run")
    envelope_parser.add_argument("run_dir", type=Path)
    envelope_parser.add_argument("--out", type=Path)
    export_parser = sub.add_parser("export", help="publish the envelope under views/ of the analysis store")
    export_parser.add_argument("run_dir", type=Path)
    serve_parser = sub.add_parser("serve", help="serve an export and the viewer on 127.0.0.1")
    serve_parser.add_argument("export_dir", type=Path)
    serve_parser.add_argument("--assets", type=Path, default=SCRIPT_DIR.parent / "assets" / "viewer")
    serve_parser.add_argument("--port", type=int, default=0)
    args = parser.parse_args(argv)
    if args.command == "envelope":
        text = json.dumps(build_envelope(args.run_dir.resolve()), ensure_ascii=False, separators=(",", ":"))
        if args.out:
            args.out.write_text(text, encoding="utf-8")
        else:
            print(text)
        return 0
    if args.command == "export":
        run_dir = args.run_dir.resolve()
        print(export(run_dir, run_dir.parent.parent))
        return 0
    from daodan.core import service_registry
    marks = service_registry.Marks()
    server = make_server(args.export_dir, args.assets, args.port,
                         routes=export_routes(args.export_dir), files=mark_files(marks))
    print(f"http://127.0.0.1:{server.server_address[1]}/", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        marks.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
