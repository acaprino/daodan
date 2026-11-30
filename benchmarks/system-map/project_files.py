#!/usr/bin/env python3
"""Write the project file (`.daodan`) of every real case that has its references.

    python project_files.py [CASE ...]     # fixtures/real-<case>/<case>.daodan; every case with commands.json without CASE

The file is written from `source.json`, `system.json`, `graph.json` and `commands.json` (`case-brief.md`) with Daodan's own
writer of the format (`daodan/core/project_file.py`), never by an analysis of Daodan; the JSON files stay the source, and a
file is never edited by hand. `analyses.daodan_version` says `reference`, and `config_json` that it is a reference written
by reading the source and not yet confirmed by the owner.

Aligned with `docs/specs/architettura.md` («File di progetto»):
- Nodes, edges, flows, variants, steps and gaps are stored; `technical_records` stays empty (reserved for `identity_match`),
  and `commands`, `environment`, `logins`, `entry_points`, `config`, `areas` and `packages` remain in the JSON references.
- No `simbolo` nodes are created outside flow endpoints: symbol citations (`path::Symbol`) attach to their `file` node and
  keep `symbol` in `evidence`.
- Unconfirmed drafts use node status `dedotto` (`incompleto` for unseen) and edge grade `dichiarato` (never `confermato`).
- Identity keys follow `project_rows.py` (`file:<path>` with `identity.path`, `directory:<path>`, `group:technologies`,
  `technology:<id>`, `external:<registry>`, `module:<name>`, `store:<name>`) and `variants.name` is `predefinita`.
- Only `service-registry.json` entries with category `framework` or `tool` become `technology:<id>` nodes under
  `group:technologies`; catalog libraries and non-catalog packages stay on each module's attributes (`technologies`,
  `libraries`) for the module stack, never as graph nodes, and `service` entries stay external nodes.
- Store `reads` edges point from the store to the reader (matching `legge` in flows). A transition joins a step to the latest
  earlier non-`legge` step that ends where it starts, plus any `legge` step feeding that same node after it.

The object ids are the same at every writing (a UUID from the case and the key); the project's and the revision's are new.
"""
from __future__ import annotations

import functools
import json
import posixpath
import subprocess
import sys
import uuid
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]), str(HERE.parents[1] / "daodan/core")]
import node_model  # noqa: E402
import project_file  # noqa: E402
import project_rows  # noqa: E402
import real_references  # noqa: E402
import service_registry  # noqa: E402

POSITION = {"internal": "interno", "external": "esterno", "unseen": "non visto"}
NAMESPACE = uuid.UUID("6f1d2b0e-8c43-5a0f-9d55-0f6a1d7c2b11")
PROVENANCE = "reference"
FILE_SPECIES = ("servizio o API",)  # an external the references give no species for
GRAPH_TECH_CATEGORIES = ("framework", "tool")  # matches visual.TECHNOLOGY_CATEGORIES; libraries stay on module stacks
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
    if (exact := by_id.get(raw) or by_id_cf.get(raw.casefold())) is not None:
        return exact
    langs = {lang.casefold() for lang in languages if isinstance(lang, str)}
    candidates = [e for e in by_name.get(raw.casefold(), ()) if _lang_compatible(e["id"], langs)]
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
        self.rows.setdefault(key, {"key": key, "kind": kind, "provenance": PROVENANCE, "fields": fields,
                                   "evidence": self.evidence(evidence), **more})
        return key

    @staticmethod
    def evidence(places) -> list[dict]:
        """Source evidence of places (`path`, `path:line`, `path::Symbol`), each once; what is not a place is left out."""
        out = {}
        for place in places:
            found = real_references.PLACE.fullmatch(place) if isinstance(place, str) else None
            if found:
                line = int(found["line"]) if found["line"] else None
                out[found["path"], line, found["symbol"]] = {"kind": "source", "locator": found["path"], **(
                    {"start_line": line} if line else {}), **({"symbol": found["symbol"]} if found["symbol"] else {})}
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
        found = real_references.PLACE.fullmatch(place) if isinstance(place, str) else None
        if not found:
            return None
        path = found["path"].rstrip("/")
        if path in folders:
            return self.folder(path)
        return self.node(f"file:{path}", posixpath.basename(path), "file", parent=self.folder(posixpath.dirname(path)),
                         identity={"path": path}, evidence=[path])


def _system(rows: Rows, system: dict, stores: dict, folders: frozenset) -> dict:
    """The nodes and flows of the system map; the key of each node by name."""
    reg_counts = Counter(node["registry"] for node in system["nodes"]
                         if node.get("position") == "external" and node.get("registry"))
    keys = {}
    for node in system["nodes"]:
        reg = node.get("registry")
        if node.get("position") == "external" and reg and reg_counts[reg] == 1:
            keys[node["name"]] = f"external:{reg}"
        else:
            keys[node["name"]] = f"node:{node['name']}"
    for node in system["nodes"]:
        position = POSITION[node.get("position", "internal")]
        rest = {key: value for key, value in node.items() if key not in ("name", "type", "position", "inside", "proof", "registry")}
        rows.node(keys[node["name"]], node["name"], node["type"], parent=keys.get(node.get("inside")), position=position,
                  status="incompleto" if position == "non visto" else rows.default_status, catalog=node.get("registry"),
                  attributes=rest, evidence=[proof["at"] for proof in node.get("proof", [])])
    for node in system["nodes"]:
        here = keys[node["name"]]
        for other in _as_list(node.get("on")):
            if other in keys:
                rows.edge(here, keys[other], "on")
        for member in _as_list(node.get("members")):
            if member.startswith("store:"):
                target = f"store:{member.removeprefix('store:')}"
                if member.removeprefix("store:") in stores:
                    rows.edge(target, here, "member")
            elif member != "." and (target := rows.place(member, folders)):
                rows.edge(target, here, "member", at=[member] if "::" in member else ())
    for flow in system["flows"]:
        ref = f"flow:{flow['name']}"
        rest = {key: value for key, value in flow.items() if key not in ("name", "arrows", "entries", "effects")}
        rows.add(ref, "flow", {"name": flow["name"], "feature_id": None, "attributes": {"identity": {"producer": PROVENANCE,
                                                                                                  "key": ref}, **rest}})
        endpoints = [{"role": role, "node_id": keys[end["node"]], "description": " | ".join(
            str(end[key]) for key in ("kind", "what") if end.get(key))} for role, field in (("entry", "entries"),
                                                                                         ("outcome", "effects"))
                     for end in flow.get(field, [])]
        rows.add(f"{ref}#variant", "variant", {"flow_id": ref, "name": "predefinita", "profile": None, "condition": None},
                 endpoints=endpoints)
        arrows = flow["arrows"]
        ends = [keys[arrow["to"]] for arrow in arrows]
        for order, arrow in enumerate(arrows):
            edge = rows.edge(keys[arrow["from"]], keys[arrow["to"]], arrow["kind"], at=[arrow["cite"]],
                             attributes={"data": arrow["data"], "has": arrow["has"]},
                             tag=f"{arrow['cite']}:{arrow['data']}")
            rows.add(f"{ref}#step:{order}", "step", {"variant_id": f"{ref}#variant", "display_order": order,
                                                     "label": arrow["data"]}, edges=[edge], transitions=[])
        for order, arrow in enumerate(arrows):
            start = keys[arrow["from"]]
            if arrow["kind"] == "legge":
                prev = next((i for i in range(order - 1, -1, -1) if ends[i] == start and arrows[i]["kind"] == "scrive"), None)
                if prev is not None:
                    rows.rows[f"{ref}#step:{prev}"]["transitions"].append({"to_step_id": f"{ref}#step:{order}"})
                continue
            prev_ctl = next((i for i in range(order - 1, -1, -1) if ends[i] == start and arrows[i]["kind"] != "legge"), None)
            since = prev_ctl + 1 if prev_ctl is not None else 0
            feeders = [i for i in range(since, order) if ends[i] == start and arrows[i]["kind"] == "legge"]
            preds = ([prev_ctl] if prev_ctl is not None else []) + feeders
            for prev in preds:
                rows.rows[f"{ref}#step:{prev}"]["transitions"].append({"to_step_id": f"{ref}#step:{order}"})
    return keys


def _graph(rows: Rows, graph: dict, system: dict, keys: dict, folders: frozenset) -> None:
    """The modules, technologies, externals, stores and files of the graph, and their edges."""
    modules = {}
    name_counts = Counter(module["name"] or module["root"] for module in graph["modules"])
    for module in graph["modules"]:
        name = module["name"] or module["root"]
        key = f"module:{name}" if name_counts[name] == 1 else f"module:{name}:{module['root']}"
        reg_ids: list[str] = []
        libraries: list[str] = []
        graph_techs: list[dict] = []
        seen_reg: set[str] = set()
        langs = tuple(module.get("languages") or ())
        for technology in module["technologies"]:
            entry = _resolve_tech(technology, langs) if isinstance(technology, str) else None
            if entry is not None:
                ident = entry["id"]
                if ident not in seen_reg:
                    seen_reg.add(ident)
                    reg_ids.append(ident)
                    if _tech_category(entry) in GRAPH_TECH_CATEGORIES:
                        graph_techs.append(entry)
            elif isinstance(technology, str) and technology:
                libraries.append(technology)
        rest = {k: value for k, value in module.items() if k not in ("name", "technologies", "libraries")}
        if reg_ids:
            rest["technologies"] = reg_ids
        if libraries:
            rest["libraries"] = libraries
        manifest = [module["manifest"]] if module.get("manifest") else []
        modules[name] = modules[module["root"]] = rows.node(key, name, "modulo", attributes=rest, evidence=manifest)
        for entry in graph_techs:
            group = rows.node("group:technologies", "Tecnologie", "gruppo")
            node = rows.node(f"technology:{entry['id']}", entry["name"], "tecnologia", parent=group, position="esterno",
                             catalog=entry["id"], evidence=manifest)
            rows.edge(modules[name], node, "uses", at=manifest)
        root = rows.folder(module["root"])
        if root is not None:
            rows.edge(root, modules[name], "member")
        if module.get("manifest"):
            root_prefix = module["root"].rstrip("/") + "/"
            if root is None or not module["manifest"].startswith(root_prefix):
                if (manifest_node := rows.place(module["manifest"], folders)) is not None:
                    rows.edge(manifest_node, modules[name], "member")
    by_registry = {node["registry"]: keys[node["name"]] for node in system["nodes"] if node.get("registry")}
    by_name = {node["name"].casefold(): keys[node["name"]] for node in system["nodes"]}
    externals = {}
    for external in graph["externals"]:
        label = external.get("name") or external.get("registry")
        species = external["type"] if external["type"] in node_model.SPECIES else FILE_SPECIES[0]
        key = by_registry.get(external.get("registry")) or by_name.get(str(label).casefold()) or rows.node(
            f"external:{external.get('registry') or label}", label, species, position="esterno",
            catalog=external.get("registry"),
            attributes={k: value for k, value in external.items() if k not in ("registry", "name")},
            evidence=_as_list(external.get("declared_in")))
        for alias in (external.get("registry"), external.get("name"), label):
            if alias:
                externals[str(alias).casefold()] = key
        for user in external.get("used_by", []):
            if (source := modules.get(user) or rows.place(user, folders)) is not None:
                rows.edge(source, key, "uses", at=[user] if "::" in str(user) else ())
    for name, store in graph["stores"].items():
        rest = {k: value for k, value in store.items() if k not in ("reads", "writes")}
        node = rows.node(f"store:{name}", name, "store", attributes=rest, evidence=_as_list(store.get("declared_in")))
        for place in _as_list(store.get("writes")):
            if (source := rows.place(place, folders)) is not None:
                rows.edge(source, node, "writes", at=[place])
        for place in _as_list(store.get("reads")):
            if (reader := rows.place(place, folders)) is not None:
                rows.edge(node, reader, "reads", at=[place])
    for edge in graph["module_edges"]:
        source, target = modules.get(edge["from"]), modules.get(edge["to"])
        if source and target:
            rows.edge(source, target, edge["kind"], at=_as_list(edge.get("at")), tag=str(edge.get("at", "")), attributes={
                k: value for k, value in edge.items() if k not in ("from", "to", "kind", "at")})
    for number, route in enumerate(graph["routes"]):
        target = rows.place(route["handler"], folders) if route.get("handler") else None
        callers = [(caller, source) for caller in _as_list(route.get("caller"))
                   if (source := rows.place(caller, folders)) is not None]
        for caller, source in callers if target else ():
            rows.edge(source, target, "route", tag=f"{route['method']} {route['path']}:{number}",
                      at=[caller, route["handler"]],
                      attributes={k: value for k, value in route.items() if k not in ("caller", "handler")})
    for number, call in enumerate(graph["external_calls"]):
        for target_name in _as_list(call.get("to")):
            target = externals.get(str(target_name).casefold()) or by_name.get(str(target_name).casefold())
            for caller in _as_list(call.get("caller")):
                source = rows.place(caller, folders)
                if source and target:
                    rows.edge(source, target, "calls", tag=str(number), at=[caller], attributes={
                        k: value for k, value in call.items() if k not in ("caller", "to")})


def rows_of(source: dict, system: dict, graph: dict, commands: dict, folders: frozenset = frozenset(),
            *, confirmed: bool = False) -> list[dict]:
    """The rows of one case, with keys (`project_rows.assign` gives the ids). `folders` are the project's folders, where
    the checkout is at hand: a cited place among them is a folder, any other a file."""
    rows = Rows(confirmed=confirmed)
    keys = _system(rows, system, graph["stores"], folders)
    _graph(rows, graph, system, keys, folders)
    for name, gaps in (("system", system["gaps"]), ("graph", graph["gaps"]), ("commands", commands.get("gaps", []))):
        for number, gap in enumerate(gaps):
            gap = gap if isinstance(gap, dict) else {"what": str(gap)}
            description = gap.get("what") or json.dumps(gap, ensure_ascii=False)
            rows.add(f"gap:{name}:{number}", "gap", {"subject_id": None, "description": f"{name}: {description}",
                                                     "cause": str(gap.get("why") or gap.get("class") or "not established"),
                                                     "remedy": None})
    return list(rows.rows.values())


def write(case: str, checkout: Path, path: Path | None = None) -> Path:
    """Write the project file of a case, in place of the one there, from its references and its checkout (read for its
    folders and its commit's date)."""
    folder = real_references.FIXTURES / f"real-{case}"
    read = lambda name: json.loads((folder / name).read_text(encoding="utf-8")) if (folder / name).is_file() else {}
    source, system, graph, commands = read("source.json"), read("system.json"), read("graph.json"), read("commands.json")
    tracked = subprocess.run(["git", "-C", str(checkout), "ls-files", "-z"], capture_output=True, check=True).stdout
    folders = frozenset(posixpath.join(*parts[:i]) for file in tracked.decode("utf-8", "replace").split("\0") if file
                        for parts in [file.split("/")] for i in range(1, len(parts)))
    when = subprocess.run(["git", "-C", str(checkout), "log", "-1", "--format=%cI"], capture_output=True, check=True,
                          text=True).stdout.strip()
    committed = datetime.fromisoformat(when).astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    rows = rows_of(source, system, graph, commands, folders)
    ids = {row["key"]: str(uuid.uuid5(NAMESPACE, f"{case}:{row['key']}")) for row in rows}
    title = next((n["name"] for n in system["nodes"] if not n.get("inside") and n.get("position", "internal") == "internal"), case)
    path = path or folder / f"{case}.daodan"
    path.unlink(missing_ok=True)
    project_file.create(path, name=title, author="reference", rows=project_rows.assign(rows, ids), source={
        "repository_uri": source["repo"], "git_commit": source["commit"], "git_committed_at": committed}, analysis={
        "daodan_version": "reference",
        "config": {"reference": True, "state": "draft, not confirmed by the owner",
                   "written": "by reading the source at this commit, without running it and without an analysis of Daodan",
                   "made": system.get("made"), "case": case, "from": ["source.json", "system.json", "graph.json",
                                                                         "commands.json"]}})
    return path


def main(argv: list[str]) -> int:
    cases = argv or [case for case in real_references.cases() if real_references._commands(case)]
    checkouts = HERE.parents[2] / "daodan-cases"
    for case in cases:
        commit = json.loads((real_references.FIXTURES / f"real-{case}/source.json").read_text(encoding="utf-8"))["commit"][:8]
        checkout = next((root for name in (f"{case}-{commit}-git", f"{case}-{commit}", f"{case.removeprefix('app-')}-{commit}")
                         if (root := checkouts / name).is_dir()),
                        None)
        if checkout is None:
            print(f"{case}: no checkout in {checkouts}")
            continue
        path = write(case, checkout)
        print(f"{case}: {path.name} {path.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
