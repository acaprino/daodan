#!/usr/bin/env python3
"""Write the project file (`.daodan`) of every real case that has its references.

    python tests/references/project_files.py [--strict] [--from-cache DIR | --from-existing] [CASE ...]

`--from-existing` writes each file again from the files and folders its own nodes name and its commit date: after a
change of the format's schema, which refuses the files written before it, with no checkout and no tree cache.

The file is written from `source.json`, `system.json`, `graph.json` and `commands.json` (`case-brief.md`) with Daodan's own
writer of the format (`daodan/core/project_file.py`), never by an analysis of Daodan; the JSON files stay the source, and a
file is never edited by hand. `analyses.daodan_version` says `reference`, and `config_json` that it is a reference written
by reading the source and not yet confirmed by the owner.

Aligned with `docs/specs/project-file.md` («Project file») and `docs/architecture/steps/08-assemble-graph.md`:
- Reference registers are read-only technical records. A declaration is never a stated command or a choice.
- No `simbolo` nodes are created outside flow endpoints: symbol citations (`path::Symbol`) attach to their `file` node and
  keep `symbol` in `evidence`.
- Unconfirmed drafts use node status `dedotto` (`incompleto` for unseen) and edge grade `dichiarato` (never `confermato`).
- Identity keys follow `project_rows.py` (`file:<path>` with `identity.path`, `directory:<path>`, `group:technologies`,
  `technology:<id>`, `external:<registry>`, `module:<unit_key>`, `store:<name>`) and `variants.name` is `predefinita`.
- Only `service-registry.json` entries with category `framework` or `tool` become `technology:<id>` nodes under
  `group:technologies`; catalog libraries and non-catalog packages stay on each module's attributes (`technologies`,
  `libraries`) for the module stack, never as graph nodes, and `service` entries stay external nodes (never frameworks
  or libraries).
- Files under `root == "."` outside nested submodules get `member` edges to their root module so `app_view.view()` leaves
  zero files unassigned.
- Store `reads` edges point from the store to the reader (matching `legge` in flows).

The object ids are the same at every writing (a UUID from the case and the key); the project's and the revision's are new.
"""
from __future__ import annotations

import argparse
import functools
import json
import posixpath
import sqlite3
import subprocess
import sys
import uuid
from collections import Counter
from collections.abc import Iterable
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]), str(HERE.parents[1] / "daodan/core")]
import module_taxonomy  # noqa: E402
import node_model  # noqa: E402
import project_file  # noqa: E402
import project_rows  # noqa: E402
import real_references  # noqa: E402
import service_registry  # noqa: E402
import system_map  # noqa: E402
from daodan.core import tree_scope  # noqa: E402

POSITION = {"internal": "interno", "external": "esterno", "unseen": "non visto"}
NAMESPACE = uuid.UUID("6f1d2b0e-8c43-5a0f-9d55-0f6a1d7c2b11")
PROVENANCE = "reference"
FILE_SPECIES = ("servizio o API",)  # an external the references give no species for
GRAPH_TECH_CATEGORIES = ("framework", "tool")  # matches visual.TECHNOLOGY_CATEGORIES; libraries stay on module stacks
TECH_ALIASES: dict[str, str] = {
    "github-actions": "github.actions",
    "tailwindcss": "tailwind",
    "junit4": "junit",
    "junit5": "junit",
}
_CATEGORY_RANK = {"framework": 0, "service": 1, "tool": 2, "library": 3}
_LANG_SUFFIXES: dict[str, tuple[str, ...]] = {
    "kotlin": ("kotlin",),
    "java": ("java", "kotlin", "groovy", "scala"),
    "go": ("go",),
    "rust": ("rust",),
    "rs": ("rust",),
    "dotnet": ("csharp", "fsharp", "vb", "c#"),
    "python": ("python",),
    "php": ("php",),
    "ruby": ("ruby",),
    "swift": ("swift",),
    "cpp": ("cpp", "c++", "c"),
    "js": ("javascript", "typescript", "tsx", "jsx"),
    "ts": ("typescript", "tsx", "javascript"),
}


def _tech_category(entry: dict) -> str:
    return entry.get("category") or ("service" if entry.get("kind") == "service" else "tool")


@functools.lru_cache(maxsize=1)
def _registry_lookup() -> tuple[dict[str, dict], dict[str, dict], dict[str, list[dict]]]:
    """Catalog entries by exact id, casefolded id, and casefolded display name."""
    entries = sorted(service_registry.load()["entries"],
                     key=lambda e: (_CATEGORY_RANK.get(_tech_category(e), 4), e["id"]))
    by_id = {e["id"]: e for e in entries}
    by_id_cf = {e["id"].casefold(): e for e in entries}
    by_name: dict[str, list[dict]] = {}
    for entry in entries:
        by_name.setdefault(entry["name"].casefold(), []).append(entry)
    return by_id, by_id_cf, by_name


def _lang_compatible(entry_id: str, languages: set[str]) -> bool:
    """Reject a bare-name match onto a language-suffixed id (e.g. `metro-kotlin`, `wiremock-java`) when the module's
    languages do not include that ecosystem."""
    if not languages:
        return True
    _, _, suffix = entry_id.casefold().rpartition("-")
    if suffix in _LANG_SUFFIXES:
        return bool(languages & set(_LANG_SUFFIXES[suffix]))
    return True


def _resolve_tech(raw: str, languages: tuple[str, ...] = ()) -> dict | None:
    by_id, by_id_cf, by_name = _registry_lookup()
    canonical = TECH_ALIASES.get(raw.casefold(), raw)
    if (exact := by_id.get(canonical) or by_id_cf.get(canonical.casefold())) is not None:
        return exact
    langs = {lang.casefold() for lang in languages if isinstance(lang, str)}
    candidates = [e for e in by_name.get(canonical.casefold(), ()) if _lang_compatible(e["id"], langs)]
    return candidates[0] if len(candidates) == 1 else None


def _as_list(value) -> list:
    return value if isinstance(value, list) else [] if value is None else [value]


class Rows:
    """The rows of one case, each object once, named by its key."""

    def __init__(self, *, confirmed: bool = False):
        self.rows: dict[str, dict] = {}
        self.confirmed = confirmed
        self.default_status = "confermato" if confirmed else "dedotto"
        self.default_grade = "confirmed" if confirmed else "dichiarato"

    def add(self, key: str, kind: str, fields: dict, evidence=(), **more) -> str:
        ev = self.evidence(evidence)
        existing = self.rows.get(key)
        if existing is None:
            self.rows[key] = {"key": key, "kind": kind, "provenance": PROVENANCE, "fields": fields,
                              "evidence": ev, **more}
        elif ev:
            seen = {(item.get("locator"), item.get("start_line"), item.get("symbol")) for item in existing["evidence"]}
            for item in ev:
                sig = (item.get("locator"), item.get("start_line"), item.get("symbol"))
                if sig not in seen:
                    seen.add(sig)
                    existing["evidence"].append(item)
        return key

    @staticmethod
    def evidence(places) -> list[dict]:
        """Source evidence of places (`path`, `path:line`, `path::Symbol`), each once; what is not a place is left out."""
        out = {}
        for place in places:
            parsed = real_references.parse_place(place)
            if parsed is not None:
                rel, line, symbol = parsed
                out[rel, line, symbol] = {
                    "kind": "source",
                    "locator": rel,
                    **({"start_line": line} if line else {}),
                    **({"symbol": symbol} if symbol else {}),
                }
        return list(out.values())

    def node(self, key: str, name: str, species: str, *, parent=None, position="interno", status=None, catalog=None,
             attributes=None, identity=None, evidence=()) -> str:
        ident = {"producer": PROVENANCE, "key": key, **(identity or {})}
        return self.add(key, "node", {
            "parent_id": parent, "name": name, "species": species, "position": position,
            "status": status or self.default_status,
            "abstraction": "concreto" if node_model.concrete(species) else "astratto", "catalog_id": catalog,
            "attributes": {"identity": ident, **(attributes or {})}}, evidence)

    def edge(self, source: str, target: str, kind: str, *, at=(), attributes=None, grade=None, tag="") -> str:
        key = f"edge:{kind}:{source}->{target}:{tag}"
        return self.add(key, "edge", {"source_id": source, "target_id": target, "kind": kind,
                                      "grade": grade or self.default_grade, "profile": None,
                                      "attributes": {"identity": {"producer": PROVENANCE, "key": key}, **(attributes or {})}}, at)

    def folder(self, path: str) -> str | None:
        """The node of a folder of the project and of those that hold it; None for the root."""
        if path in ("", "."):
            return None
        return self.node(f"directory:{path}", posixpath.basename(path), "cartella", parent=self.folder(posixpath.dirname(path)))

    def place(self, place: str, folders: frozenset = frozenset()) -> str | None:
        """The node of a cited place: its file or folder (no `simbolo` node outside flow endpoints); None if no place."""
        parsed = real_references.parse_place(place)
        if parsed is None:
            return None
        path = parsed[0].rstrip("/")
        if not path or path == ".":
            return None
        if path in folders:
            return self.folder(path)
        return self.node(f"file:{path}", posixpath.basename(path), "file", parent=self.folder(posixpath.dirname(path)),
                         identity={"path": path}, evidence=[path])


def _succession(arrows: list[dict], where: str) -> list[dict]:
    """What the reference declares about what follows each step, by the step's order; empty when it declares nothing."""
    if not any("next" in arrow for arrow in arrows):
        return []
    order = {arrow["id"]: index for index, arrow in enumerate(arrows) if "id" in arrow}
    if missing := {item["to"] for arrow in arrows for item in arrow.get("next", ())} - set(order):
        raise ValueError(f"{where}: next names no step: {sorted(missing)}")
    return [{"step": index, **({"next": [{**item, "to": order[item["to"]]} for item in arrow["next"]]} if "next" in arrow else {})}
            for index, arrow in enumerate(arrows)]


def _condition(follower: dict) -> str | None:
    """A transition's condition as the table holds it; None is a step that always follows."""
    if follower.get("else"):
        return "else"
    return follower["when"] or f"unknown: {follower['gap']}" if "when" in follower else None


def _system(rows: Rows, system: dict, stores: dict, folders: frozenset, *, strict: bool = False) -> dict[str, str]:
    """The nodes and flows of the system map; returns `system_map.key(name) -> node_key`."""
    reg_counts = Counter(node["registry"] for node in system["nodes"]
                         if node.get("position") == "external" and node.get("registry"))
    keys: dict[str, str] = {}
    for node in system["nodes"]:
        nkey = system_map.key(node["name"])
        reg = node.get("registry")
        if node.get("position") == "external" and reg and reg_counts[reg] == 1:
            keys[nkey] = f"external:{reg}"
        else:
            keys[nkey] = f"node:{node['name']}"

    def resolve_node(name: object, where: str) -> str | None:
        if not isinstance(name, str) or not name.strip():
            return None
        found = keys.get(system_map.key(name))
        if found is None and strict:
            raise ValueError(f"{where}: unknown system node {name!r}")
        return found

    for node in system["nodes"]:
        nkey = system_map.key(node["name"])
        position = POSITION[node.get("position", "internal")]
        parent = resolve_node(node.get("inside"), f"system node {node['name']!r} inside") if node.get("inside") else None
        rest = {key: value for key, value in node.items() if key not in ("name", "type", "position", "inside", "proof", "registry")}
        rows.node(keys[nkey], node["name"], node["type"], parent=parent, position=position,
                  status="incompleto" if position == "non visto" else rows.default_status, catalog=node.get("registry"),
                  attributes=rest, evidence=[proof["at"] for proof in node.get("proof", [])])
    for node in system["nodes"]:
        here = keys[system_map.key(node["name"])]
        for other in _as_list(node.get("on")):
            target_on = resolve_node(other, f"system node {node['name']!r} on")
            if target_on is not None:
                rows.edge(here, target_on, "on")
        for member in _as_list(node.get("members")):
            if member.startswith("store:"):
                store_name = member.removeprefix("store:")
                if store_name in stores:
                    rows.edge(f"store:{store_name}", here, "member")
                elif strict:
                    raise ValueError(f"system node {node['name']!r}: member {member!r} missing from graph.stores")
            elif member == ".":
                continue
            elif (target := rows.place(member, folders)) is not None:
                rows.edge(target, here, "member", at=[member] if "::" in member else ())
            elif strict:
                raise ValueError(f"system node {node['name']!r}: invalid member place {member!r}")

    for flow in system["flows"]:
        ref = f"flow:{flow['name']}"
        # The envelope selects the first entry. Keep every typed endpoint on the flow.
        rest = {key: value for key, value in flow.items() if key not in ("name", "arrows")}
        if flow.get("entries"):
            rest["entry_kind"] = flow["entries"][0].get("kind")
        # `stessa informazione` stays an edge of the map, never the verb of a step.
        arrows = [arrow for arrow in flow["arrows"] if arrow["kind"] != "stessa informazione"]
        if succession := _succession(arrows, ref):
            rest["succession"] = succession
        rows.add(ref, "flow", {"name": flow["name"], "feature_id": None, "attributes": {"identity": {"producer": PROVENANCE,
                                                                                                  "key": ref}, **rest}})
        endpoints = []
        for role, field in (("entry", "entries"), ("outcome", "effects")):
            for end in flow.get(field, []):
                ep_key = resolve_node(end.get("node"), f"flow {flow['name']!r} {field}")
                if ep_key is not None:
                    endpoints.append({
                        "role": role,
                        "node_id": ep_key,
                        "description": " | ".join(str(end[key]) for key in ("kind", "what") if end.get(key)),
                    })
        rows.add(f"{ref}#variant", "variant", {"flow_id": ref, "name": "predefinita", "profile": None, "condition": None},
                 endpoints=endpoints)
        edges = [rows.edge(keys[system_map.key(arrow["from"])], keys[system_map.key(arrow["to"])], arrow["kind"],
                           at=[arrow["cite"]], attributes={"data": arrow["data"], "has": arrow["has"],
                                                           **({"condition": arrow["when"]} if arrow.get("when") else {})},
                           tag=":".join(filter(None, (arrow["cite"], arrow["data"], arrow.get("when"))))) for arrow in flow["arrows"]]
        walked = [(arrow, edge) for arrow, edge in zip(flow["arrows"], edges) if arrow["kind"] != "stessa informazione"]
        starts = [keys[system_map.key(arrow["from"])] for arrow in arrows]
        ends = [keys[system_map.key(arrow["to"])] for arrow in arrows]
        for order, (arrow, edge) in enumerate(walked):
            rows.add(f"{ref}#step:{order}", "step", {"variant_id": f"{ref}#variant", "display_order": order,
                                                     "label": arrow["data"]}, edges=[edge], transitions=[])

        connected: set[int] = set()

        def link(prev_idx: int, next_idx: int) -> None:
            connected.update((prev_idx, next_idx))
            entry = {"to_step_id": f"{ref}#step:{next_idx}"}
            trans = rows.rows[f"{ref}#step:{prev_idx}"]["transitions"]
            if entry not in trans:
                trans.append(entry)

        for item in succession:
            connected.update(follower["to"] for follower in item.get("next", ()))
            rows.rows[f"{ref}#step:{item['step']}"]["transitions"] = [
                {"to_step_id": f"{ref}#step:{follower['to']}", "condition": _condition(follower)}
                for follower in item.get("next", ())]
        for order, arrow in enumerate(() if succession else arrows):
            start, end = starts[order], ends[order]
            if arrow["kind"] == "legge":
                # A read may itself feed another read (storage -> cache -> reader). Independent inputs
                # to that cache all contribute since the last write.
                fed = False
                for i in range(order - 1, -1, -1):
                    if ends[i] == start and arrows[i]["kind"] in ("legge", "scrive"):
                        link(i, order)
                        fed = True
                        if arrows[i]["kind"] == "scrive":
                            break
                if fed:
                    continue
                if not any(starts[j] == end for j in range(order + 1, len(arrows))):
                    # Terminal read (e.g. read-only query): attach to latest control step that reached the reader.
                    prev_reader = next((i for i in range(order - 1, -1, -1)
                                        if ends[i] == end and arrows[i]["kind"] != "legge"), None)
                    if prev_reader is not None:
                        link(prev_reader, order)
                continue
            prev_ctl = next((i for i in range(order - 1, -1, -1) if ends[i] == start and arrows[i]["kind"] != "legge"), None)
            # Inputs read before the request reached the consumer also feed its first emission.
            feeders = [i for i in range(order) if ends[i] == start and arrows[i]["kind"] == "legge"
                       and (i not in connected or prev_ctl is None or i > prev_ctl)]
            preds = ([prev_ctl] if prev_ctl is not None else []) + feeders
            if not preds:
                # Sequential emission from the same actor/node when no prior step ended there (e.g. multi-step entry).
                prev_same = next((i for i in range(order - 1, -1, -1)
                                  if starts[i] == start and arrows[i]["kind"] != "legge"), None)
                if prev_same is not None:
                    preds = [prev_same]
            for prev in preds:
                link(prev, order)

        # A map can describe several independent activities (e.g. multiple writers to a single store).
        # Preserve these as separate starts of the walk. Never manufacture causality from display order.
        # The declared functional entries above remain the only ones in the flow attributes.
        declared = {ep["node_id"] for ep in endpoints if ep["role"] == "entry"}
        for order, arrow in enumerate(arrows):
            if len(arrows) == 1 or order in connected or starts[order] in declared or (succession and ends[order] in declared):
                continue
            endpoints.append({"role": "entry", "node_id": starts[order],
                              "description": "Independent step, trigger unknown"})
            declared.add(starts[order])
            rows.add(f"gap:{ref}:trigger:{order}", "gap", {
                "subject_id": ref, "description": f"Trigger of {arrow['data']}",
                "cause": "The map cites this activity without a causal link to the other steps.",
                "remedy": "Verify the trigger or separate the activity into its own flow."}, [arrow["cite"]])
    return keys


# Known extensionless root build/script files accepted as `used_by` file places when no repo file tree is passed.
KNOWN_BARE_FILES = frozenset({
    "BUILD", "Containerfile", "Dockerfile", "Gemfile", "Jenkinsfile", "Justfile",
    "Makefile", "Procfile", "Rakefile", "Tiltfile", "Vagrantfile", "WORKSPACE",
    "gradlew", "mvnw",
})


def _looks_like_file_place(parsed: tuple[str, int | None, str | None], folders: frozenset) -> bool:
    rel, line, sym = parsed
    rel_clean = rel.rstrip("/")
    if rel_clean in ("", "."):
        return False
    return (
        "/" in rel_clean
        or "." in rel_clean
        or line is not None
        or sym is not None
        or rel_clean in folders
        or rel_clean in KNOWN_BARE_FILES
    )


def _assign_root_files(rows: Rows, module_entries: list[tuple[str, str, dict]]) -> None:
    """Assign `file:<path>` nodes whose deepest owning module has `root == "."` via `member` edges."""
    root_modules = [(key, mod) for root, key, mod in module_entries if root == "."]
    if not root_modules:
        return
    # Prefer product `module` over `support` when multiple modules share root `.`.
    root_modules_ordered = sorted(
        root_modules,
        key=lambda pair: (0 if pair[1].get("category") == "module" else 1 if pair[1].get("category") is None else 2),
    )
    by_manifest = {mod["manifest"]: key for key, mod in root_modules_ordered if isinstance(mod.get("manifest"), str)}
    default_root_key = root_modules_ordered[0][0]
    sub_roots = sorted({root for root, _, _ in module_entries if root != "."}, key=len, reverse=True)

    for row in list(rows.rows.values()):
        if row["kind"] != "node" or row["fields"]["species"] != "file":
            continue
        path = (row["fields"]["attributes"].get("identity") or {}).get("path")
        if not isinstance(path, str) or not path:
            continue
        if any(path == sub or path.startswith(sub + "/") for sub in sub_roots):
            continue
        owner_key = by_manifest.get(path, default_root_key)
        rows.edge(row["key"], owner_key, "member")


def _graph(
    rows: Rows,
    graph: dict,
    system: dict,
    keys: dict[str, str],
    folders: frozenset,
    *,
    files: frozenset = frozenset(),
    strict: bool = False,
) -> list[tuple[str, str, dict]]:
    """The modules, technologies, externals, stores and files of the graph, and their edges."""
    all_modules = graph["modules"]
    if strict:
        dups = module_taxonomy.duplicate_unit_identities(all_modules)
        if dups:
            raise ValueError("; ".join(dups))

    _, ref_to_key, _, ambiguous = real_references._unit_lookup(all_modules)
    by_unit_key: dict[str, str] = {}
    module_entries: list[tuple[str, str, dict]] = []

    for module in all_modules:
        raw_name = module.get("name")
        norm_root = module_taxonomy.norm_root(module.get("root"))
        display_name = raw_name or norm_root
        ukey = module_taxonomy.unit_key(raw_name, norm_root, module.get("tool"), all_units=all_modules)
        key = f"module:{ukey}"
        reg_ids: list[str] = []
        libraries = list(module.get("libraries") or ())
        graph_techs: list[dict] = []
        seen_reg: set[str] = set()
        langs = tuple(module.get("languages") or ())
        for technology in module.get("technologies") or ():
            entry = _resolve_tech(technology, langs) if isinstance(technology, str) else None
            if entry is not None:
                ident = entry["id"]
                if ident not in seen_reg:
                    seen_reg.add(ident)
                    reg_ids.append(ident)
                    if _tech_category(entry) in GRAPH_TECH_CATEGORIES:
                        graph_techs.append(entry)
            elif isinstance(technology, str) and technology and technology not in libraries:
                libraries.append(technology)
        rest = {k: value for k, value in module.items() if k not in ("name", "technologies", "libraries")}
        for field in ("category", "kind"):
            if field in rest:
                rest[f"module_{field}"] = rest.pop(field)
        if reg_ids:
            rest["technologies"] = reg_ids
        if libraries:
            rest["libraries"] = libraries
        manifest = [module["manifest"]] if module.get("manifest") else []
        node_key = rows.node(key, display_name, "modulo", attributes=rest, evidence=manifest)
        by_unit_key[ukey] = node_key
        module_entries.append((norm_root, node_key, module))

        for entry in graph_techs:
            group = rows.node("group:technologies", "Tecnologie", "gruppo")
            node = rows.node(f"technology:{entry['id']}", entry["name"], "tecnologia", parent=group, position="esterno",
                             catalog=entry["id"], evidence=manifest)
            rows.edge(node_key, node, "uses", at=manifest)
        root_dir = rows.folder(norm_root)
        if root_dir is not None:
            rows.edge(root_dir, node_key, "member")
        if module.get("manifest"):
            root_prefix = norm_root.rstrip("/") + "/"
            if root_dir is None or not module["manifest"].startswith(root_prefix):
                if (manifest_node := rows.place(module["manifest"], folders)) is not None:
                    rows.edge(manifest_node, node_key, "member")

    def resolve_module(ref: object, where: str, *, allow_missing: bool = False) -> str | None:
        if not isinstance(ref, str) or not ref.strip():
            if strict and not allow_missing:
                raise ValueError(f"{where}: missing module reference {ref!r}")
            return None
        if ref in by_unit_key:
            return by_unit_key[ref]
        resolved_key = real_references._lookup_ref(ref, ref_to_key)
        if resolved_key is not None:
            return by_unit_key[resolved_key]
        if real_references._is_ambiguous(ref, ambiguous):
            if strict:
                raise ValueError(f"{where}: ambiguous module reference {ref!r}; disambiguate with unit_key")
            return None
        if strict and not allow_missing:
            raise ValueError(f"{where}: unknown module reference {ref!r}")
        return None

    by_id, _, _ = _registry_lookup()
    sys_ext_nodes = [node for node in system["nodes"] if node.get("position", "internal") != "internal"]
    sys_reg_counts = Counter(node["registry"] for node in sys_ext_nodes if node.get("registry"))
    graph_reg_counts = Counter(ext["registry"] for ext in graph["externals"] if ext.get("registry"))
    by_registry = {node["registry"]: keys[system_map.key(node["name"])]
                   for node in sys_ext_nodes if node.get("registry") and sys_reg_counts[node["registry"]] == 1}
    by_sys_name = {system_map.key(node["name"]): keys[system_map.key(node["name"])]
                   for node in sys_ext_nodes}
    externals: dict[str, str] = {}
    for external in graph["externals"]:
        reg = external.get("registry")
        if reg and reg in by_id and _tech_category(by_id[reg]) in ("framework", "library"):
            if strict:
                raise ValueError(
                    f"external {reg!r} has registry category {_tech_category(by_id[reg])!r}; "
                    f"frameworks and libraries cannot be externals"
                )
            continue
        label = external.get("name") or reg
        species = external["type"] if external["type"] in node_model.SPECIES else FILE_SPECIES[0]
        reg_match = by_registry.get(reg) if (reg and (graph_reg_counts[reg] == 1 or not external.get("name"))) else None
        use_label = bool(reg and label and (sys_reg_counts[reg] > 0 or graph_reg_counts[reg] > 1))
        fallback_id = label if use_label else (reg or label)
        key = by_sys_name.get(system_map.key(str(label))) or reg_match or rows.node(
            f"external:{fallback_id}", label, species, position="esterno",
            catalog=reg,
            attributes={k: value for k, value in external.items() if k not in ("registry", "name")},
            evidence=_as_list(external.get("declared_in")))
        # The functional map and the technical graph may cite different declarations of one service.
        service = rows.rows[key]["fields"]
        if reg and not service["catalog_id"]:
            service["catalog_id"] = reg
        rows.add(key, "node", service, _as_list(external.get("declared_in")))
        aliases = [external.get("name"), label]
        if reg and graph_reg_counts[reg] == 1 and sys_reg_counts[reg] <= 1:
            aliases.append(reg)
        for alias in aliases:
            if alias:
                externals[str(alias).casefold()] = key
                externals[system_map.key(str(alias))] = key
        for user in external.get("used_by", []):
            if user not in by_unit_key and real_references._is_ambiguous(user, ambiguous):
                if strict:
                    raise ValueError(f"external {label!r} used_by: ambiguous module reference {user!r}")
                continue
            source = resolve_module(user, f"external {label!r} used_by", allow_missing=True)
            if source is None:
                parsed_user = real_references.parse_place(user)
                in_tree = (
                    parsed_user is not None
                    and (
                        (parsed_user[0].rstrip("/") in files or parsed_user[0].rstrip("/") in folders)
                        if files
                        else _looks_like_file_place(parsed_user, folders)
                    )
                )
                if in_tree:
                    source = rows.place(user, folders)
                if source is None:
                    if strict:
                        raise ValueError(f"external {label!r} used_by: unresolved reference {user!r}")
                    if not in_tree:
                        source = rows.place(user, folders)
            if source is not None:
                rows.edge(source, key, "uses", at=[user] if "::" in str(user) else _as_list(external.get("declared_in")))

    for name, store in graph["stores"].items():
        rest = {k: value for k, value in store.items() if k not in ("reads", "writes")}
        node = rows.node(f"store:{name}", name, "store", attributes=rest, evidence=_as_list(store.get("declared_in")))
        for place in _as_list(store.get("writes")):
            if (source := rows.place(place, folders)) is not None:
                rows.edge(source, node, "writes", at=[place])
            elif strict:
                raise ValueError(f"store {name!r} writes: invalid place {place!r}")
        for place in _as_list(store.get("reads")):
            if (reader := rows.place(place, folders)) is not None:
                rows.edge(node, reader, "reads", at=[place])
            elif strict:
                raise ValueError(f"store {name!r} reads: invalid place {place!r}")

    for idx, edge in enumerate(graph["module_edges"]):
        source = resolve_module(edge.get("from"), f"module_edges[{idx}].from")
        target = resolve_module(edge.get("to"), f"module_edges[{idx}].to")
        if source and target:
            if strict and source == target:
                raise ValueError(f"module_edges[{idx}]: self-loop on module {source!r}")
            rows.edge(source, target, edge["kind"], at=_as_list(edge.get("at")), tag=str(edge.get("at", "")), attributes={
                k: value for k, value in edge.items() if k not in ("from", "to", "kind", "at")})

    for number, route in enumerate(graph["routes"]):
        target_place = route.get("handler") or route.get("static") or route.get("at") or route.get("declared_in")
        target = rows.place(target_place, folders) if target_place else None
        if target is None and route.get("module"):
            target = resolve_module(route["module"], f"routes[{number}].module", allow_missing=True)
        if target is None and route.get("bundle"):
            root_mod = next((k for r, k, m in module_entries if r == "." and m.get("category") == "module"), None)
            target = root_mod or (module_entries[0][1] if len(module_entries) == 1 else None)
        is_declared_unmatched = bool(route.get("unjoined") or route.get("provided_by"))
        if target is None and not is_declared_unmatched and strict:
            raise ValueError(f"routes[{number}] ({route.get('method')} {route.get('path')}): no valid handler or static target")
        raw_callers = _as_list(route.get("caller"))
        callers = []
        for caller in raw_callers:
            source = rows.place(caller, folders)
            if source is not None:
                callers.append((caller, source))
            elif strict:
                raise ValueError(f"routes[{number}] caller: invalid place {caller!r}")
        if target and callers:
            for caller, source in callers:
                at_places = [caller, target_place] if target_place else [caller]
                rows.edge(source, target, "route", tag=f"{route.get('method', '')} {route.get('path', '')}:{number}",
                          at=at_places,
                          attributes={k: value for k, value in route.items() if k not in ("caller", "handler")})
        elif target:
            # Callerless route (server-rendered / external entry): retain on the target node rather than dropping silently.
            target_attrs = rows.rows[target]["fields"]["attributes"]
            target_attrs.setdefault("routes", []).append(
                {k: value for k, value in route.items() if k not in ("caller", "handler") and value is not None}
            )
        elif callers and is_declared_unmatched:
            # Explicitly unjoined client call or multi-service dependency-provided endpoint: preserve on caller node.
            for _, source in callers:
                src_attrs = rows.rows[source]["fields"]["attributes"]
                src_attrs.setdefault("routes", []).append(
                    {k: value for k, value in route.items() if k not in ("caller", "handler") and value is not None}
                )

    for number, call in enumerate(graph["external_calls"]):
        raw_targets = _as_list(call.get("to"))
        raw_callers = _as_list(call.get("caller"))
        if strict and (not raw_targets or not raw_callers):
            raise ValueError(f"external_calls[{number}]: missing 'to' or 'caller'")
        for target_name in raw_targets:
            t_str = str(target_name).strip() if target_name is not None else ""
            if not t_str or ", " in t_str:
                if strict:
                    raise ValueError(f"external_calls[{number}]: invalid external target {target_name!r}")
                continue
            target = (externals.get(t_str.casefold())
                      or externals.get(system_map.key(t_str))
                      or by_sys_name.get(system_map.key(t_str)))
            if target is None:
                if strict:
                    raise ValueError(f"external_calls[{number}]: unknown external target {t_str!r}")
                continue
            for caller in raw_callers:
                source = rows.place(caller, folders)
                if source is None and strict:
                    raise ValueError(f"external_calls[{number}]: invalid caller place {caller!r}")
                if source and target:
                    rows.edge(source, target, "calls", tag=str(number), at=[caller], attributes={
                        k: value for k, value in call.items() if k not in ("caller", "to")})

    return module_entries


def _reference_data(value):
    """Keep declarations and locations. Omit pasted lines, literal settings and account names at every depth."""
    if isinstance(value, list):
        return [_reference_data(item) for item in value]
    if not isinstance(value, dict):
        return value
    return {key: sorted(item) if key == "env" and isinstance(item, dict) else _reference_data(item)
            for key, item in value.items() if key not in {"has", "value", "default", "user", "password", "secrets"}}


def _registers(rows: Rows, system: dict, graph: dict, commands: dict, modules: list) -> None:
    """One stable record per register, including empty ones. Preserve alternatives and their source order."""
    from daodan.core import secret_mask

    stack = []
    for _, key, _ in modules:
        attrs = rows.rows[key]["fields"]["attributes"]
        stack.append({"unit": key.removeprefix("module:"),
                      **{k: attrs[k] for k in ("manifest", "languages", "tool", "toolchains", "technologies", "libraries")
                         if k in attrs}})
    registers = {
        "technologies": stack, "externals": graph.get("externals", []),
        "entry_points": graph.get("entry_points", {}), "config": graph.get("config", []),
        "areas": system.get("areas", []), "packages": system.get("packages", []),
        **{name: commands.get(name, []) for name in ("commands", "environment", "logins", "gaps")},
    }
    # The same offline scanner used for data entering the App. Fail closed if it cannot check a register.
    checked = secret_mask.tool_result({"registers": _reference_data(registers)})
    if "registers" not in checked:
        raise ValueError("could not mask the reference registers")
    for name, items in checked["registers"].items():
        key = f"reference:{name}"
        payload = {"identity": {"producer": PROVENANCE, "key": key}, "section": name, "items": items}
        places = (real_references.COMMAND_PLACES if name in ("commands", "environment", "logins", "gaps")
                  else {"at", "declared_in", "manifest"})
        rows.add(key, "record", {"kind": "reference", "payload": payload},
                 real_references._places(items, places=places))


def rows_of(
    source: dict,
    system: dict,
    graph: dict,
    commands: dict,
    folders: frozenset = frozenset(),
    *,
    files: frozenset = frozenset(),
    confirmed: bool = False,
    strict: bool = False,
) -> list[dict]:
    """The rows of one case, with keys (`project_rows.assign` gives the ids). `folders` are the project's folders:
    a cited place among them is a folder, any other a file. With `strict=True`, any unresolved or ambiguous reference
    raises `ValueError` instead of dropping silently."""
    rows = Rows(confirmed=confirmed)
    keys = _system(rows, system, graph["stores"], folders, strict=strict)
    module_entries = _graph(rows, graph, system, keys, folders, files=files, strict=strict)
    _assign_root_files(rows, module_entries)
    _registers(rows, system, graph, commands, module_entries)
    for name, gaps in (("system", system["gaps"]), ("graph", graph["gaps"]), ("commands", commands.get("gaps", []))):
        for number, gap in enumerate(gaps):
            gap = gap if isinstance(gap, dict) else {"what": str(gap)}
            description = gap.get("what") or json.dumps(gap, ensure_ascii=False)
            rows.add(f"gap:{name}:{number}", "gap", {"subject_id": None, "description": f"{name}: {description}",
                                                     "cause": str(gap.get("why") or gap.get("class") or "not established"),
                                                     "remedy": None})
    return list(rows.rows.values())


def _title_of(case: str, system: dict, *, strict: bool = False) -> str:
    if isinstance(system.get("title"), str) and system["title"].strip():
        return system["title"].strip()
    roots = [n["name"] for n in system["nodes"] if not n.get("inside") and n.get("position", "internal") == "internal"]
    if strict and len(roots) != 1:
        raise ValueError(f"{case}: expected 1 internal root node in system.json (or explicit title), found {roots!r}")
    return roots[0] if roots else case


def write_from_tree(
    case: str,
    blobs: Iterable[str],
    committed_at: str,
    path: Path | None = None,
    *,
    trees: Iterable[str] | None = None,
    strict: bool = False,
) -> Path:
    """Write `<case>.daodan` deterministically from a pre-fetched file tree (no local checkout, no project code run)."""
    folder = real_references.FIXTURES / case
    read = lambda name: json.loads((folder / name).read_text(encoding="utf-8")) if (folder / name).is_file() else {}
    source, system, graph, commands = read("source.json"), read("system.json"), read("graph.json"), read("commands.json")
    file_set = frozenset(f for f in blobs if f)
    if trees is not None:
        folders = frozenset(t for t in trees if t)
    else:
        folder_set: set[str] = set()
        for file in file_set:
            parent = posixpath.dirname(file)
            while parent and parent not in folder_set:
                folder_set.add(parent)
                parent = posixpath.dirname(parent)
        folders = frozenset(folder_set)
    committed = datetime.fromisoformat(committed_at.replace("Z", "+00:00")).astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    rows = rows_of(source, system, graph, commands, folders, files=file_set, strict=strict)
    ids = {row["key"]: str(uuid.uuid5(NAMESPACE, f"{case}:{row['key']}")) for row in rows}
    title = _title_of(case, system, strict=strict)
    out = path or folder / f"{case}.daodan"
    out.unlink(missing_ok=True)
    project_file.create(out, name=title, author="reference", rows=project_rows.assign(rows, ids), source={
        "repository_uri": source["repo"], "git_commit": source["commit"], "git_committed_at": committed}, analysis={
        "daodan_version": "reference",
        "config": {"reference": True, "state": "draft, not confirmed by the owner",
                   "written": "by reading the source at this commit, without running it and without an analysis of Daodan",
                   "made": system.get("made"), "case": case, "from": ["source.json", "system.json", "graph.json",
                                                                         "commands.json"]}})
    return out


def existing_tree(path: Path) -> tuple[list[str], list[str], str]:
    """(files, folders, commit date) the project file at `path` keeps: the paths of its active `file:` and
    `directory:` nodes, the list `verify_corpus` compares with. Read with SQLite alone, read-only, so that a file of
    an earlier schema, which `project_file.open_project` refuses, still gives them."""
    with closing(sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)) as db:
        keys = [key for (key,) in db.execute(
            "SELECT json_extract(n.attributes_json, '$.identity.key') FROM nodes AS n JOIN versions AS v USING (version_id)"
            " WHERE v.until_rev IS NULL") if isinstance(key, str)]
        (when,) = db.execute("SELECT s.git_committed_at FROM project AS p JOIN revisions AS r ON r.rev = p.head_rev"
                             " JOIN analyses AS a USING (analysis_id) JOIN source_snapshots AS s USING (source_id)").fetchone()
    if not when:
        raise ValueError(f"{path.name}: no commit date to write it again from")
    return (sorted(key.removeprefix("file:") for key in keys if key.startswith("file:")),
            sorted(key.removeprefix("directory:") for key in keys if key.startswith("directory:")), when)


def _git_bin() -> str:
    git = tree_scope.git_executable()
    if git is None:
        raise RuntimeError("git executable not found on PATH")
    return git


def write(case: str, checkout: Path, path: Path | None = None, *, strict: bool = False) -> Path:
    """Write the project file of a case from its references and its checkout (read for its folders and commit date)."""
    git = _git_bin()
    tracked = subprocess.run([git, *tree_scope.GIT_OPTIONS, "-C", str(checkout), "ls-files", "-z"],
                             capture_output=True, check=True).stdout
    blobs = [f for f in tracked.decode("utf-8", "replace").split("\0") if f]
    when = subprocess.run([git, *tree_scope.GIT_OPTIONS, "-C", str(checkout), "log", "-1", "--format=%cI"],
                          capture_output=True, check=True, text=True).stdout.strip()
    return write_from_tree(case, blobs, when, path=path, strict=strict)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Write `.daodan` project files for reference cases.")
    parser.add_argument("cases", nargs="*")
    parser.add_argument("--strict", action="store_true", help="Fail on any unresolved or ambiguous reference.")
    parser.add_argument("--from-cache", type=Path, help="Read cached GitHub tree JSONs (<dir>/<case>.json).")
    parser.add_argument("--from-existing", action="store_true",
                        help="Read the files and folders from the case's own .daodan (after a schema change).")
    args = parser.parse_args(argv)
    if args.from_cache and args.from_existing:
        parser.error("--from-cache and --from-existing exclude each other")
    cases = args.cases or [case for case in real_references.cases() if real_references._commands(case)]
    checkouts = HERE.parents[2] / "daodan-cases"
    for case in cases:
        if args.from_existing:
            existing = real_references.FIXTURES / case / f"{case}.daodan"
            if not existing.is_file():
                print(f"{case}: no {existing.name} to read")
                continue
            blobs, trees, when = existing_tree(existing)
            path = write_from_tree(case, blobs, when, trees=trees, strict=args.strict)
            print(f"{case}: {path.name} {path.stat().st_size // 1024} KB")
            continue
        if args.from_cache:
            cached = json.loads((args.from_cache / f"{case}.json").read_text(encoding="utf-8"))
            source = json.loads((real_references.FIXTURES / case / "source.json").read_text(encoding="utf-8"))
            if cached.get("commit") != source.get("commit"):
                raise ValueError(
                    f"{case}: cache commit {cached.get('commit')!r} != source.json commit {source.get('commit')!r}"
                )
            path = write_from_tree(case, cached["blobs"], cached["committed_at"], trees=cached.get("trees"), strict=args.strict)
            print(f"{case}: {path.name} {path.stat().st_size // 1024} KB")
            continue
        commit = json.loads((real_references.FIXTURES / case / "source.json").read_text(encoding="utf-8"))["commit"][:8]
        checkout = next((root for name in (f"{case}-{commit}-git", f"{case}-{commit}")
                         if (root := checkouts / name).is_dir()),
                        None)
        if checkout is None:
            print(f"{case}: no checkout in {checkouts}")
            continue
        path = write(case, checkout, strict=args.strict)
        print(f"{case}: {path.name} {path.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
