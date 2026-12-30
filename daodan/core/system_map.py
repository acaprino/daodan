#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# ///
"""System map of a snapshot: named nodes, flows and areas, verified on the flow links.

A node is a named thing of the system at the level a person names it; its members
are files, symbols, store keys and modules. A node without code (an actor, a device,
an external service or project, a part outside the snapshot) has no members and
cites its evidence. A flow is a named process: its nodes and the arrows between
them, each with the data that passes. References between nodes are by name.

An arrow between two nodes with code is proved by a link from a member of the first
to a member of the second, or by a write and a read of the same store key; it asserts
only what those links say. An arrow with an end without code, or one that says
`stessa informazione` or `trasforma`, is declared: it names its kind and cites a
`path:line`. A `trasforma` arrow starts and ends on the same node.
"""
from __future__ import annotations

import functools
import json
import re
import unicodedata
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent

from daodan.core import flows  # noqa: E402
from daodan.core import graph_algorithms  # noqa: E402
from daodan.core.edge_view import uncertainty  # noqa: E402
from daodan.core import modules  # noqa: E402
from daodan.core.paths import inside  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402

SCHEMA = "daodan/system-map/v1"
NODE_TYPES = flows.NODE_TYPES + ("entità", "applicazione", "lavoro a orario")
POSITIONS = ("internal", "external", "unseen")
FLOW_TYPES = ("funzionale", "operativo", "tecnico", "dati", "hardware", "devops", "ui_ux")
AREAS = ("accesso e identità", "funzioni principali", "pagamenti e abbonamenti", "dati dell'utente",
         "integrazioni esterne", "comunicazioni", "amministrazione", "esercizio")
# The verbs of a flow's steps, and `stessa informazione`: one datum kept in two places, an arrow of the map that is
# never the verb of a step.
ARROW_KINDS = ("chiama", "attiva", "scrive", "legge", "usa", "trasferisce", "invia", "riceve", "ascolta", "trasforma",
               "stessa informazione")
# Given by the owner on 19 November 2026: a provider makes the program work, an integration platform is a system of
# others the program exchanges data with.
FAMILIES = ("provider", "piattaforma di integrazione")
NOT_SERVICES = ("attore", "dispositivo", "filesystem")  # external nodes that are not a system of others
_SERVICE_FIELDS = ("family", "role", "mode")
_MAP_FIELDS = {"schema", "nodes", "flows", "areas", "scope", "remove"}
_NODE_FIELDS = {"id", "name", "type", "position", "members", "evidence", "on", "inside", "where", "registry",
                *_SERVICE_FIELDS}
_FLOW_FIELDS = {"id", "name", "area", "types", "nodes", "entries", "effects", "arrows", "paths", "intent", "outcome"}
_ARROW_FIELDS = {"from", "to", "data", "kind", "cite"}
_AREA_FIELDS = {"name", "present"}


def key(name: str) -> str:
    """A name as compared: case and accents do not count."""
    plain = unicodedata.normalize("NFKD", str(name).strip())
    return "".join(c for c in plain if not unicodedata.combining(c)).casefold()


def _fields(record, allowed: set, where: str) -> dict:
    if not isinstance(record, dict):
        raise ValueError(f"{where} must be an object")
    unknown = sorted(set(record) - allowed)
    if unknown:
        raise ValueError(f"{where}: unknown field {', '.join(unknown)}")
    return record


def _text(record: dict, field: str, where: str, required: bool = True) -> str | None:
    value = record.get(field)
    if value is None and not required:
        return None
    if not isinstance(value, str) or not value.strip() or len(value) > 200:
        raise ValueError(f"{where}: {field} must be a short text")
    return value.strip()


def _texts(record: dict, field: str, where: str) -> list[str]:
    value = record.get(field, [])
    if not isinstance(value, list) or any(not isinstance(v, str) or not v.strip() for v in value):
        raise ValueError(f"{where}: {field} must be a list of texts")
    return list(dict.fromkeys(v.strip() for v in value))


def _node(record) -> dict:
    record = _fields(record, _NODE_FIELDS, "a node")
    name = _text(record, "name", "a node")
    where = f"node {name}"
    out = {"name": name}
    if "id" in record:
        out["id"] = _text(record, "id", where)
    out["type"] = record.get("type")
    if out["type"] not in NODE_TYPES:
        raise ValueError(f"{where}: type must be one of {', '.join(NODE_TYPES)}")
    out["position"] = record.get("position", "internal")
    if out["position"] not in POSITIONS:
        raise ValueError(f"{where}: position must be one of {', '.join(POSITIONS)}")
    for field in ("members", "evidence", "on"):
        out[field] = _texts(record, field, where)
    if "inside" in record:
        out["inside"] = _text(record, "inside", where)
    if out["position"] == "internal" and not out["members"]:
        raise ValueError(f"{where}: an internal node has members")
    if out["position"] != "internal" and out["members"]:
        raise ValueError(f"{where}: a node without code has no members; cite the files that bind to it as evidence")
    if out["position"] == "external" and not out["evidence"]:
        raise ValueError(f"{where}: an external node cites its evidence")
    if out["position"] == "unseen":
        out["where"] = _text(record, "where", where)
    elif "where" in record:
        raise ValueError(f"{where}: where belongs to an unseen node")
    return {**out, **_service(record, out, where)}


@functools.cache
def _registry_names() -> dict[str, str]:
    from daodan.core import service_registry
    return {entry["id"]: entry["name"] for entry in service_registry.load()["entries"]}


# The checks a machine makes on names without error; the other rules are in references/system-map.md, «Names».
EMPTY_WORDS = ("gestione", "elaborazione", "processo", "management", "handling", "processing")


def flow_name_problem(name: str) -> str | None:
    """Why a flow's name does not stand: its first word is an empty one, compared without case and accents."""
    first = re.match(r"\w*", name.strip()).group()
    if key(first) in EMPTY_WORDS:
        return f"the name must not begin with {first}, a word that says nothing: name the action and its object"
    return None


def registry_name_problem(name: str, registry: str | None) -> str | None:
    """Why an external node's name does not stand: it does not begin with the name of its registry entry."""
    proper = _registry_names().get(registry)
    if proper and not re.match(re.escape(key(proper)) + r"(\W|$)", key(name)):
        return f"the name must begin with {proper}, the name of registry entry {registry}"
    return None


def _service(record: dict, node: dict, where: str) -> dict:
    """An external node's registry id; a service of others also says its family, what it is for and how the program
    connects to it."""
    out, external = {}, node["position"] == "external"
    if "registry" in record:
        if not external:
            raise ValueError(f"{where}: only an external node has a registry id")
        out["registry"] = _text(record, "registry", where)
        if out["registry"] not in _registry_names():
            raise ValueError(f"{where}: registry {out['registry']} is not an id of the service registry")
    given = [field for field in _SERVICE_FIELDS if field in record]
    if given and (not external or node["type"] in NOT_SERVICES):
        raise ValueError(f"{where}: only an external service has {', '.join(given)}")
    for field in given:
        out[field] = _text(record, field, where)
    if out.get("family", FAMILIES[0]) not in FAMILIES:
        raise ValueError(f"{where}: family must be one of {', '.join(FAMILIES)}")
    return out


def _named(record: dict) -> list[str]:
    """The nodes a node names: those it runs on and the one it is inside."""
    return record["on"] + ([record["inside"]] if record.get("inside") else [])


def _arrow(record, where: str, names: set[str]) -> dict:
    record = _fields(record, _ARROW_FIELDS, f"{where}: an arrow")
    out = {}
    for end in ("from", "to"):
        out[end] = _text(record, end, f"{where}: an arrow")
        if key(out[end]) not in names:
            raise ValueError(f"{where}: arrow {end} {out[end]} is not a node of the flow")
    out["data"] = _text(record, "data", f"{where}: arrow {out['from']} -> {out['to']}")
    if "kind" in record:
        if record["kind"] not in ARROW_KINDS:
            raise ValueError(f"{where}: arrow kind must be one of {', '.join(ARROW_KINDS)}")
        out["kind"] = record["kind"]
    if out.get("kind") == "trasforma" and key(out["from"]) != key(out["to"]):
        raise ValueError(f"{where}: a trasforma arrow starts and ends on the same node")
    if "cite" in record:
        out["cite"] = _text(record, "cite", where)
    return out


def _flow(record, nodes: set[str], present: set[str] | None, scope: set[str] | None) -> dict:
    record = _fields(record, _FLOW_FIELDS, "a flow")
    name = _text(record, "name", "a flow")
    where = f"flow {name}"
    out = {"name": name}
    if "id" in record:
        out["id"] = _text(record, "id", where)
    out["area"] = _text(record, "area", where)
    if scope is not None and key(out["area"]) not in scope:
        raise ValueError(f"{where}: area {out['area']} is outside the scope")
    if present is not None and key(out["area"]) not in present:
        raise ValueError(f"{where}: area {out['area']} is not declared present")
    for field in ("intent", "outcome"):
        if field in record:
            out[field] = _text(record, field, where)
    out["types"] = _texts(record, "types", where)
    if not out["types"] or any(t not in FLOW_TYPES for t in out["types"]):
        raise ValueError(f"{where}: types are one or more of {', '.join(FLOW_TYPES)}")
    out["nodes"] = _texts(record, "nodes", where)
    missing = [n for n in out["nodes"] if key(n) not in nodes]
    if missing:
        raise ValueError(f"{where}: nodes {', '.join(missing)} are not in the map")
    arrows = record.get("arrows", [])
    if not isinstance(arrows, list):
        raise ValueError(f"{where}: arrows must be a list")
    flow_nodes = {key(n) for n in out["nodes"]}
    if ("entries" in record) != ("effects" in record):
        raise ValueError(f"{where}: declare entries and effects together")
    for field in ("entries", "effects"):
        if field in record:
            endpoints = _texts(record, field, where)
            if not endpoints or any(key(n) not in flow_nodes for n in endpoints):
                raise ValueError(f"{where}: {field} must name one or more nodes of the flow")
            out[field] = endpoints
    out["arrows"] = [_arrow(arrow, where, flow_nodes) for arrow in arrows]
    out["paths"] = _texts(record, "paths", where)
    return out


def validate(value: object, known: set[str] = frozenset()) -> dict:
    """The proposal in its normal form, or a ValueError that names the wrong field.

    `known` holds the keys of the nodes already in the map, which flows, `on` and `inside` may name.
    """
    value = _fields(value, _MAP_FIELDS, "the system map")
    if value.get("schema", SCHEMA) != SCHEMA:
        raise ValueError(f"schema must be {SCHEMA}")
    for field in ("nodes", "flows", "areas"):
        if not isinstance(value.get(field, []), list):
            raise ValueError(f"{field} must be a list")
    scope = None
    if value.get("scope") is not None:  # absent, null or an empty list: the whole system
        scope = _texts(value, "scope", "the system map") or None
    scope_keys = {key(a) for a in scope} if scope is not None else None
    areas, seen = [], {}
    for record in value.get("areas", []):
        record = _fields(record, _AREA_FIELDS, "an area")
        name = _text(record, "name", "an area")
        if scope_keys is not None and key(name) not in scope_keys:
            raise ValueError(f"area {name} is outside the scope")
        if not isinstance(record.get("present"), bool):
            raise ValueError(f"area {name}: present must be true or false")
        if key(name) in seen:
            raise ValueError(f"areas: {name} is declared twice")
        seen[key(name)] = record["present"]
        areas.append({"name": name, "present": record["present"]})
    if scope is None:
        missing = [area for area in AREAS if key(area) not in seen]
        if missing:
            raise ValueError(f"areas: declare {', '.join(missing)} present or absent")
    nodes, names = [], {}
    for record in value.get("nodes", []):
        record = _node(record)
        if key(record["name"]) in names:
            raise ValueError(f"node name {record['name']} repeats {names[key(record['name'])]}")
        names[key(record["name"])] = record["name"]
        nodes.append(record)
    for record in nodes:
        for field, values in (("on", record["on"]), ("inside", [record["inside"]] if "inside" in record else [])):
            missing = [n for n in values if key(n) not in names and key(n) not in known]
            if missing:
                raise ValueError(f"node {record['name']}: {field} names {', '.join(missing)}, not in the map")
    present = {name for name, flag in seen.items() if flag} | ((scope_keys or set()) - seen.keys())
    flow_list, flow_names = [], set()
    for record in value.get("flows", []):
        record = _flow(record, set(names) | set(known), present, scope_keys)
        if key(record["name"]) in flow_names:
            raise ValueError(f"flow name {record['name']} is repeated")
        flow_names.add(key(record["name"]))
        flow_list.append(record)
    remove = _texts(value, "remove", "the system map") if "remove" in value else []
    both = [name for name in remove if key(name) in flow_names]
    if both:
        raise ValueError(f"flow {', '.join(both)} is both proposed and removed")
    out = {"schema": SCHEMA, "nodes": nodes, "flows": flow_list, "areas": areas}
    if remove:
        out["remove"] = remove
    if scope is not None:
        out["scope"] = scope
    return out


# ---------------------------------------------------------------- verification
# Inside, nodes are keyed by an id and flows, arrows and `on` reference ids.

def _headers(manifest: Path) -> dict:
    with open_snapshot(manifest) as store:
        return dict(store.iter_file_headers_only())


def _module_files(manifest: Path) -> dict[str, list[str]]:
    """Files per module name; empty when the module graph does not build, so the member is refused."""
    try:
        graph = modules.load_graph(Path(modules.ensure_graph(manifest)["graph"]))
    except (OSError, ValueError):
        return {}
    return {modules.slug(m["name"]): m.get("files", []) for m in graph["modules"]}


def _on_problem(first: dict, second: dict, evidence: dict) -> str | None:
    """Between nodes where neither is external, `on` cites a resolved `path:line` in a file of an end with code."""
    if "external" in (first["record"]["position"], second["record"]["position"]):
        return None
    entries = first["record"]["evidence"] + second["record"]["evidence"]
    points = [evidence[e] for e in entries if evidence.get(e, {}).get("resolved") and evidence[e].get("line") is not None]
    if not points:
        return f"on {second['report']['name']}: cites no path:line in evidence"
    files = set(first["report"]["files"]) | set(second["report"]["files"])
    if files and not any(p["path"] in files for p in points):
        return f"on {second['report']['name']}: {points[0]['path']} is not a file of an end with code"
    return None


def _check_nodes(manifest: Path, links: dict, records: list[dict], headers: dict) -> dict[str, dict]:
    """Per node id: its report, its record and what it owns (whole files, symbols, other members)."""
    texts = sorted({m for r in records for m in r["members"] if not m.startswith(("store:", "module:"))})
    members = dict(zip(texts, modules.resolve_members(manifest, texts))) if texts else {}
    cited = sorted({e for r in records for e in r["evidence"]})
    evidence = dict(zip(cited, modules.resolve_evidence(manifest, cited))) if cited else {}
    module_files = None
    out = {}
    for record in records:
        problems, absent, whole, dirs, symbols, others = [], [], set(), set(), set(), set()
        for member in record["members"]:
            if member.startswith("store:"):
                if member[6:] in links["stores"]:
                    others.add(member)
                else:
                    absent.append(member)
            elif member.startswith("module:"):
                module_files = _module_files(manifest) if module_files is None else module_files
                found = module_files.get(modules.slug(member[7:]))
                others.add("module:" + modules.slug(member[7:]))
                if found is None:
                    problems.append(f"member {member}: the module graph has no module of that name")
                else:
                    whole.update(found)
            elif not (found := members[member])["resolved"]:
                problems.append(f"member {member}: {found['reason']}")
            elif found["kind"] == "directory":
                dirs.add(found["path"])
                whole.update(f for f in headers if inside(f, found["path"]))
            elif found["kind"] == "symbol":
                symbols.add((found["path"], found["symbol"]))
            else:
                whole.add(found["path"])
        problems += [f"evidence {e}: {evidence[e]['reason']}" for e in record["evidence"] if not evidence[e]["resolved"]]
        # A store key no rule reads yet refuses a node only when no other member holds it up; else the node does not
        # own the store, and the report says so.
        if absent and (problems or len(absent) == len(record["members"])):
            problems += [f"member {m}: the links have no store key {m[6:]}" for m in absent]
        report = {"name": record["name"], "status": "refused" if problems else "accepted",
                  "files": sorted(whole | {path for path, _ in symbols})}
        if problems:
            report["reason"] = "; ".join(problems)
        elif absent:
            report["unlinked"] = sorted(absent)
        out[record["id"]] = {"report": report, "record": record, "whole": whole, "dirs": dirs, "symbols": symbols,
                             "others": others, "resolved_evidence": evidence}
    inside_map = {ident: (item["record"]["inside"],) for ident, item in out.items() if item["record"].get("inside") in out}
    for ident, item in out.items():  # `inside` climbs towards the whole system, never back to the node
        parent = item["record"].get("inside")
        if parent in out and ident in _reachable([parent], inside_map):
            report = item["report"]
            report.update(status="refused", reason="; ".join(filter(None, (report.get("reason"),
                                                                           "inside goes round in a circle"))))
    for item in out.values():
        if item["report"]["status"] != "accepted":
            continue
        on_problems = [problem for target in item["record"]["on"]
                       if target in out and out[target]["report"]["status"] == "accepted"
                       and (problem := _on_problem(item, out[target], evidence))]
        if on_problems:
            item["report"].update(status="refused", reason="; ".join(on_problems))
    changed = True
    while changed:  # `on` and `inside` name accepted nodes only
        changed = False
        for item in out.values():
            refused = [out[i]["report"]["name"] for i in _named(item["record"])
                       if out[i]["report"]["status"] != "accepted"]
            if refused and item["report"]["status"] == "accepted":
                item["report"].update(status="refused",
                                      reason=f"on or inside names refused nodes: {', '.join(refused)}")
                changed = True
    for item in out.values():  # `unlinked` is said of an accepted node only
        if item["report"]["status"] != "accepted":
            item["report"].pop("unlinked", None)
    return out


def _owns_declared_store(item: dict, store_key: str, store_declarations: dict[str, list[str]]) -> bool:
    for decl in store_declarations.get(store_key, ()):
        path, _, sym = decl.partition("::")
        if path in item["whole"] or any(p == path and s.casefold() == sym.casefold() for p, s in item["symbols"]):
            return True
    return False


def _owns(item: dict, endpoint: str, store_declarations: dict[str, list[str]] | None = None) -> bool:
    if endpoint.startswith("store:"):
        if endpoint in item["others"]:
            return True
        if endpoint.startswith("store:memory/"):
            memory_key = endpoint.removeprefix("store:memory/")
            return any(memory_key == f"{p}/{s}" or memory_key.startswith(f"{p}/{s}.")
                       for p, s in item["symbols"])
        if endpoint.startswith("store:files/"):
            file_key = endpoint.removeprefix("store:files/")
            if file_key in item["whole"] or any(inside(file_key, d) for d in item.get("dirs", ())):
                return True
        if store_declarations and _owns_declared_store(item, endpoint[6:], store_declarations):
            return True
        return False
    if endpoint.startswith("module:"):
        return "module:" + modules.slug(endpoint[7:]) in item["others"]
    path, _, symbol = endpoint.partition("::")
    return path in item["whole"] or any(p == path and (symbol == s or symbol.startswith(s + "."))
                                        for p, s in item["symbols"])


def _beside(items: dict, endpoint: str) -> set[str]:
    """Nodes that hold another function of the endpoint's file, when no node holds the endpoint as a function."""
    path, found, symbol = endpoint.partition("::")
    if not found or endpoint.startswith(("store:", "module:")):
        return set()
    holders = {i for i, item in items.items() if any(p == path for p, _ in item["symbols"])}
    claimed = any(p == path and (symbol == s or symbol.startswith(s + "."))
                  for i in holders for p, s in items[i]["symbols"])
    return set() if claimed else holders


def _between(a: str, b: str, owners: dict, leaving: dict, readers: dict) -> tuple[list, list]:
    """Links from the first node to the second, and pairs of a write and a read of the same store key."""
    # A link between two members both nodes hold proves nothing between them.
    direct = [e for e in leaving.get(a, []) if b in owners[e["to"]]
              and not {a, b} <= owners[e["from"]] & owners[e["to"]]]
    pairs = [(w, r) for w in leaving.get(a, []) if w["type"] == "scrive"
             for r in readers.get(w["to"], []) if b in owners[r["to"]] and not {a, b} <= owners[w["from"]] & owners[r["to"]]]
    return direct, pairs


def _call_returns(callee: str, caller: str, owners: dict, leaving: dict) -> list[dict]:
    """Synchronous calls from `caller` into `callee`, which prove a `trasferisce` return arrow `callee -> caller`."""
    return [e for e in leaving.get(caller, []) if e["type"] == "chiama" and callee in owners[e["to"]]
            and not {callee, caller} <= owners[e["from"]] & owners[e["to"]]]


def _proof(edge: dict) -> dict:
    return {name: edge[name] for name in ("from", "to", "type", "site", "origin", "confidence", "handler_confidence", "resolver", "conflict")
            if name in edge}


def _check_arrow(arrow: dict, first: dict, second: dict, index: dict, headers: dict) -> dict:
    out = {"from": first["report"]["name"], "to": second["report"]["name"], "data": arrow["data"]}
    refused = [i["report"]["name"] for i in (first, second) if i["report"]["status"] != "accepted"]
    if refused:
        return {**out, "status": "refused", "reason": f"nodes refused: {', '.join(refused)}"}
    if first["record"]["position"] != "internal" or second["record"]["position"] != "internal" \
            or arrow.get("kind") in ("stessa informazione", "trasforma"):  # no link between two nodes proves them
        return {**out, **{k: arrow[k] for k in ("kind", "cite") if k in arrow},
                **_declared(arrow, first, second, headers)}
    a, b = first["record"]["id"], second["record"]["id"]
    direct, pairs = _between(a, b, index["owners"], index["leaving"], index["readers"])
    precise = bool(direct or pairs)
    if not precise:  # the most specific level that holds: the member, else the file of a function member
        direct, pairs = _between(a, b, index["near"], index["leaving_near"], index["readers"])
    returns = []
    if not direct and not pairs and arrow.get("kind") in (None, "trasferisce"):
        returns = _call_returns(a, b, index["owners"], index["leaving"])
        precise = bool(returns)
        if not precise:
            returns = _call_returns(a, b, index["near"], index["leaving_near"])
    if not direct and not pairs and not returns:
        return {**out, **{k: arrow[k] for k in ("kind", "cite") if k in arrow}, "status": "refused",
                "reason": f"no link from a member of {out['from']} to a member of {out['to']}, "
                          "nor a write and a read of the same store key"}
    weak = [e for e in direct if uncertainty(e)]
    weak += [e for pair in pairs for e in pair if uncertainty(e)]
    weak += [e for e in returns if uncertainty(e)]
    if weak:
        direct = [e for e in direct if not uncertainty(e)]
        pairs = [(w, r) for w, r in pairs if not uncertainty(w) and not uncertainty(r)]
        returns = [e for e in returns if not uncertainty(e)]
        if not direct and not pairs and not returns:
            return {**out, "status": "refused", "reason": "; ".join(dict.fromkeys(uncertainty(e) for e in weak)),
                    "proof": [_proof(e) for e in weak]}
    types = {e["type"] for e in direct} | ({"trasferisce"} if (pairs or returns) else set())
    via = {e["to"] for e in direct if e["type"] == "scrive"} | {e["from"] for e in direct if e["type"] == "legge"}
    via |= {w["to"] for w, _ in pairs}
    proof = [_proof(e) for e in direct] + [_proof(e) for pair in pairs for e in pair] + [_proof(e) for e in returns]
    return {**out, "status": "proved", "asserts": [k for k in ARROW_KINDS if k in types],
            "via": sorted(v[6:] for v in via), "proof": list({tuple(p.items()): p for p in proof}.values()),
            **({} if precise else {"precise": False})}


def _declared(arrow: dict, first: dict, second: dict, headers: dict) -> dict:
    """A declared arrow: its kind and a cited `path:line` that exists, in a file of an end with code."""
    if "kind" not in arrow:
        return {"status": "refused", "reason": "a declared arrow says its kind"}
    if "cite" not in arrow:
        return {"status": "refused", "reason": "a declared arrow cites path:line"}
    path, _, line = arrow["cite"].rpartition(":")
    lines = (headers.get(path) or {}).get("lines") or 0
    if not line.isdigit() or not 1 <= int(line) <= lines:
        return {"status": "refused", "reason": f"cite {arrow['cite']}: no such line in the snapshot"}
    files = set(first["report"]["files"]) | set(second["report"]["files"])
    if files and path not in files:
        return {"status": "refused", "reason": f"cite {arrow['cite']}: {path} is not a file of an end with code"}
    return {"status": "declared", "asserts": [arrow["kind"]], "via": [], "proof": [], "cite": arrow["cite"]}


def _reachable(starts, adjacent: dict) -> set:
    return graph_algorithms.reachable(starts, lambda node: adjacent.get(node, ()))


def _only_read_inputs(record: dict, arrows: list[dict], outside: set[str]) -> bool:
    """A store can supply a reader on the path without being reached from the entry."""
    entries, effects = set(record["entries"]), set(record["effects"])
    if entries & effects or outside & (entries | effects):
        return False
    sources = set()
    for raw, result in zip(record["arrows"], arrows):
        if raw["to"] in outside:
            return False
        if raw["from"] in outside:
            # Only the member-level link can establish this read. A proposed kind, a
            # neighbouring function or a write/read pair between two callers cannot.
            if (result["status"] != "proved" or result.get("precise") is False
                    or result["asserts"] != ["legge"] or not result["via"]):
                return False
            sources.add(raw["from"])
    return sources == outside


def _effect_store_proved(
    effect_id: str, record: dict, arrows: list[dict], items: dict, inputs: set[str],
    store_declarations: dict[str, list[str]] | None = None,
) -> bool:
    item = items[effect_id]
    if item["report"].get("unlinked"):
        return False
    node_rec = item["record"]
    proved_via = {v for raw, res in zip(record["arrows"], arrows)
                  if res["status"] == "proved" and raw["from"] not in inputs and effect_id in (raw["from"], raw["to"])
                  for v in res.get("via", ())}
    stores = {m[6:] for m in node_rec["members"] if m.startswith("store:")}
    stores |= {v for v in proved_via if v.startswith("memory/")
               and any(v == f"memory/{p}/{s}" or v.startswith(f"memory/{p}/{s}.") for p, s in item["symbols"])}
    stores |= {v for v in proved_via if v.startswith("files/")
               and (v[6:] in item["whole"] or any(inside(v[6:], d) for d in item.get("dirs", ())))}
    if store_declarations:
        stores |= {v for v in proved_via if _owns_declared_store(item, v, store_declarations)}
    if not stores:
        return not (node_rec["position"] == "internal" and node_rec["type"] in ("entità", "database"))
    return bool(stores & proved_via)


def _flow_verdict(
    record: dict, arrows: list[dict], items: dict, store_declarations: dict[str, list[str]] | None = None,
) -> dict:
    def named(ids):
        return sorted(items[i]["report"]["name"] for i in ids)

    endpoints = {k: named(record[k]) for k in ("entries", "effects") if k in record}
    out = {"name": record["name"], "arrows": arrows, **endpoints,
           "reachability": "unproved" if endpoints else "not_declared"}
    refused = [i for i in record["nodes"] if items[i]["report"]["status"] != "accepted"]
    if refused:
        return {**out, "status": "refused", "reason": f"nodes refused: {', '.join(named(refused))}"}
    if all(a["status"] == "refused" for a in arrows):
        return {**out, "status": "refused", "reason": "no arrow stands"}
    forward = {i: set() for i in record["nodes"]}
    backward = {i: set() for i in record["nodes"]}
    for arrow, result in zip(record["arrows"], arrows):
        if result["status"] != "refused":
            first, second = arrow["from"], arrow["to"]
            forward[first].add(second)
            backward[second].add(first)
    inputs = set()
    if endpoints:
        from_entries = _reachable(record["entries"], forward)
        to_effects = _reachable(record["effects"], backward)
        inputs = forward.keys() - (from_entries & to_effects)
        if inputs and not _only_read_inputs(record, arrows, inputs):
            return {**out, "status": "incomplete",
                    "reason": f"outside a directed path from an entry to an effect: {', '.join(named(inputs))}"}
    # Two independent paths can read the same store. Only their own arrows may connect them.
    joined = {i: (outs | backward[i]) - inputs for i, outs in forward.items() if i not in inputs}
    disconnected = joined.keys() - _reachable([next(iter(joined))], joined)
    if endpoints and not (inputs and disconnected):
        if all(_effect_store_proved(e, record, arrows, items, inputs, store_declarations) for e in record["effects"]):
            out["reachability"] = "verified"
    if disconnected:
        return {**out, "status": "incomplete",
                "reason": f"standing arrows leave disconnected nodes: {', '.join(named(disconnected))}"}
    if any(a["status"] == "refused" for a in arrows):
        return {**out, "status": "incomplete", "reason": "one or more arrows are refused"}
    return {**out, "status": "accepted"}


_OBSERVED_ENRICHMENT = ("confidence", "resolver", "grades", "observed")


def _standing_proof(saved, candidates):
    if uncertainty(saved):
        return None
    saved_base = {k: v for k, v in saved.items() if k not in _OBSERVED_ENRICHMENT}
    for edge in candidates:
        if edge == saved:
            return edge
        # Static store accesses and deduced/declared routes may gain runtime observation
        # fields (`confidence="observed"`, `grades`, `observed`, `resolver`) in later runs
        # without invalidating a previously accepted trace pin.
        if (saved.get("origin") in ("dedotto", "dichiarato")
                and (saved["type"] in ("scrive", "legge") or (saved["type"] == "chiama" and saved.get("route")))
                and edge.get("confidence") == "observed" and not uncertainty(edge)
                and saved_base == {k: v for k, v in edge.items() if k not in _OBSERVED_ENRICHMENT}):
            return edge
    return None


def _index_ownership(items: dict, endpoints: set[str], store_decls: dict[str, list[str]]) -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    """Build `owners` and `near` maps in O(|items| + |endpoints|) instead of O(|endpoints| * |items| * |symbols|)."""
    by_whole: dict[str, set[str]] = {}
    by_sym_file: dict[str, list[tuple[str, str]]] = {}
    by_other: dict[str, set[str]] = {}
    with_dirs: list[str] = []
    with_syms: list[str] = []
    for ident, item in items.items():
        for path in item["whole"]:
            by_whole.setdefault(path, set()).add(ident)
        if item["symbols"]:
            with_syms.append(ident)
            for path, sym in item["symbols"]:
                by_sym_file.setdefault(path, []).append((ident, sym))
        for other in item["others"]:
            by_other.setdefault(other, set()).add(ident)
        if item.get("dirs"):
            with_dirs.append(ident)

    owners: dict[str, set[str]] = {}
    near: dict[str, set[str]] = {}
    for end in endpoints:
        if end.startswith("store:"):
            found = set(by_other.get(end, ()))
            if end.startswith("store:memory/"):
                for ident in with_syms:
                    if _owns(items[ident], end, store_decls):
                        found.add(ident)
            elif end.startswith("store:files/"):
                file_key = end.removeprefix("store:files/")
                found.update(by_whole.get(file_key, ()))
                for ident in with_dirs:
                    if any(inside(file_key, d) for d in items[ident].get("dirs", ())):
                        found.add(ident)
            if store_decls and (decls := store_decls.get(end[6:])):
                for decl in decls:
                    path, _, sym = decl.partition("::")
                    found.update(by_whole.get(path, ()))
                    folded = sym.casefold()
                    for ident, s in by_sym_file.get(path, ()):
                        if s.casefold() == folded:
                            found.add(ident)
            owners[end] = found
            near[end] = found
        elif end.startswith("module:"):
            found = set(by_other.get("module:" + modules.slug(end[7:]), ()))
            owners[end] = found
            near[end] = found
        else:
            path, sep, symbol = end.partition("::")
            found = set(by_whole.get(path, ()))
            file_syms = by_sym_file.get(path, ())
            claimed = False
            for ident, s in file_syms:
                if symbol == s or symbol.startswith(s + "."):
                    found.add(ident)
                    claimed = True
            owners[end] = found
            near[end] = found if (not sep or claimed or not file_syms) else (found | {ident for ident, _ in file_syms})
    return owners, near


def _verify(manifest: Path, links: dict, nodes: list[dict], flow_records: list[dict], headers: dict):
    """Reports of nodes and flows referenced by id, and the node items they were checked with."""
    items = _check_nodes(manifest, links, nodes, headers)
    store_decls = links.get("store_declarations") or {}
    endpoints = {end for edge in links["edges"] for end in (edge["from"], edge["to"])}
    owners, near = _index_ownership(items, endpoints, store_decls)
    index = {"owners": owners, "near": near,
             "leaving": {}, "leaving_near": {}, "readers": {}}
    for edge in links["edges"]:
        for owner in owners[edge["from"]]:
            index["leaving"].setdefault(owner, []).append(edge)
        for owner in index["near"][edge["from"]]:
            index["leaving_near"].setdefault(owner, []).append(edge)
        if edge["type"] == "legge":
            index["readers"].setdefault(edge["from"], []).append(edge)
    pinned = {}
    if any("trace" in row for row in flow_records):
        for edge in links["edges"]:
            pinned.setdefault((edge["from"], edge["to"], edge["site"]), []).append(edge)
    out = []
    for record in flow_records:
        arrows = [_check_arrow(a, items[a["from"]], items[a["to"]], index, headers) for a in record["arrows"]]
        trace = record.get("trace")
        if trace:
            # A card certifies these particular directed calls/sites. A similar
            # link in the same file must never keep the path fresh after a change.
            for arrow, proof, proposed in zip(arrows, trace["steps"], record["arrows"]):
                path, _, line = proof["site"].rpartition(":")
                matches = pinned.get((proof["from"], proof["to"], proof["site"]), ())
                standing = _standing_proof(proof, matches)
                if (standing and line.isdigit() and 1 <= int(line) <= (headers.get(path) or {}).get("lines", 0)
                        and _owns(items[proposed["from"]], proof["from"], store_decls)
                        and _owns(items[proposed["to"]], proof["to"], store_decls)
                        and arrow["status"] == "proved"):
                    pinned_via = [v[6:] for v in ([standing["to"]] if standing["type"] == "scrive"
                                                  else [standing["from"]] if standing["type"] == "legge" else [])
                                  if v.startswith("store:")]
                    arrow.update(proof=[_proof(standing)], asserts=[standing["type"]], via=pinned_via)
                else:
                    arrow.update(status="refused", reason="the cited directed link no longer holds at this site",
                                 proof=[], asserts=[], via=[])
        result = _flow_verdict(record, arrows, items, store_decls)
        if "trace_review" in record and result["status"] != "refused":
            result.update(status="incomplete", reachability="unproved", reason="the path decision changed; review its event card")
        if trace and not any(b["entry"] in links["entries"] for b in trace_bindings(trace)):
            result.update(status="refused", reachability="unproved", reason="the classified entry no longer holds")
        out.append(result)
    return {"nodes": [items[n["id"]]["report"] for n in nodes], "flows": out}, items


def _by_key(value: dict) -> tuple[list[dict], list[dict]]:
    """A validated proposal with each name as its own id."""
    nodes = [{**n, "id": key(n["name"]), "on": [key(o) for o in n["on"]],
              **({"inside": key(n["inside"])} if "inside" in n else {})} for n in value["nodes"]]
    flow_records = [{**f, **{k: [key(n) for n in f[k]] for k in ("nodes", "entries", "effects") if k in f},
                     "arrows": [{**a, "from": key(a["from"]), "to": key(a["to"])} for a in f["arrows"]]}
                    for f in value["flows"]]
    return nodes, flow_records


def verify(manifest: Path, links: dict, value: dict) -> dict:
    """Accept or refuse each node, arrow and flow of a validated proposal, with the reason."""
    manifest = Path(manifest)
    return _verify(manifest, links, *_by_key(value), _headers(manifest))[0]


# ---------------------------------------------------------------- record

FILE = "system-map.json"
DECLARED_FILE = "codebase-system-map.json"
PROJECT_FILES = {None: DECLARED_FILE}
DECLARED_SCHEMA = "daodan/declared-system-map/v1"
_STORED = ("id", "name", "type", "position", "members", "evidence", "on", "inside", "where", "registry",
           *_SERVICE_FIELDS)


def _read_declared(manifest: Path, headers: dict, known: set[str]) -> tuple[dict, list[dict]]:
    """The project's confirmed records, read from the snapshot; a file that does not read is a gap."""
    empty = {"nodes": [], "flows": []}
    if DECLARED_FILE not in headers:
        return empty, []
    with open_snapshot(manifest) as store:
        lines = flows.Source(store).lines(DECLARED_FILE)
    try:
        if lines is None:
            raise ValueError("changed since the snapshot; refresh it")
        value = _fields(json.loads("\n".join(lines)), {"schema", "nodes", "flows"}, DECLARED_FILE)
        if value.get("schema") != DECLARED_SCHEMA:
            raise ValueError(f"schema must be {DECLARED_SCHEMA}")
        nodes = [_node(n) for n in value.get("nodes", [])]
        if any("id" not in n for n in nodes):
            raise ValueError("every declared node has its id")
        ids = known | {n["id"] for n in nodes}
        if unknown := sorted({o for n in nodes for o in _named(n)} - ids):
            raise ValueError(f"on or inside names unknown ids {', '.join(unknown)}")
        flow_records = [_flow(f, {key(i) for i in ids}, None, None) for f in value.get("flows", [])]
        if any("id" not in f for f in flow_records):
            raise ValueError("every declared flow has its id")
        for flow in flow_records:
            participants = set(flow["nodes"])
            references = {i for a in flow["arrows"] for i in (a["from"], a["to"])}
            references.update(flow.get("entries", []) + flow.get("effects", []))
            if participants - ids or references - participants:
                raise ValueError(f"flow {flow['name']}: participants and endpoints must use exact node ids")
        return {"nodes": nodes, "flows": flow_records}, []
    except ValueError as error:
        return empty, [{"path": DECLARED_FILE, "reason": str(error)}]


def _state(manifest: Path, headers: dict) -> dict:
    """The recorded map with the project's declared records over it."""
    path = manifest.with_name(FILE)
    stored = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {"nodes": [], "flows": [], "areas": []}
    if stored.get("schema", SCHEMA) != SCHEMA:
        raise ValueError(f"{FILE} is not a system map of this schema")
    nodes = {n["id"]: n for n in stored["nodes"]}
    flow_records = {f["id"]: f for f in stored["flows"]}
    declared, gaps = _read_declared(manifest, headers, set(nodes))
    for record in declared["nodes"]:
        nodes[record["id"]] = {**record, "digests": nodes.get(record["id"], {}).get("digests", {})}
    for record in declared["flows"]:
        before = {(a["from"], a["to"]): a for a in flow_records.get(record["id"], {}).get("arrows", [])}
        flow_records[record["id"]] = {**record, "arrows": [
            {**a, "digests": before.get((a["from"], a["to"]), {}).get("digests", {})} for a in record["arrows"]]}
    return {"nodes": nodes, "flows": flow_records, "areas": {key(a["name"]): a for a in stored.get("areas", [])},
            "refused_proposals": stored.get("refused_proposals", []),
            "declared": {r["id"] for r in declared["nodes"] + declared["flows"]}, "gaps": gaps, "exists": path.is_file()}


def _changed(digests: dict, headers: dict, paths=None) -> list[str]:
    return sorted(f for f, digest in digests.items()
                  if (paths is None or f in paths) and (headers.get(f) or {}).get("raw_hash") != digest)


def _site_file(site: str) -> str:
    path, _, line = site.rpartition(":")
    return path if line.isdigit() else site


LEFT_LISTED = 40  # past this many, a report lists what coverage leaves out by directory; the map keeps the names


def listed(files: list[str]) -> dict:
    """A list of files as a report gives it back: a long one is counted by directory, cut higher until the
    directories are few. A node that is a whole part resolves to every file of it, and an answer naming them one by
    one is too long to be read."""
    if len(files) <= LEFT_LISTED:
        return {"files": files}
    folders = [path.rsplit("/", 1)[0] if "/" in path else "." for path in files]
    depth = max(folder.count("/") + 1 for folder in folders)
    while True:
        by = {}
        for folder in folders:
            where = "/".join(folder.split("/")[:depth])
            by[where] = by.get(where, 0) + 1
        if len(by) <= LEFT_LISTED or depth == 1:
            return {"files_by_directory": dict(sorted(by.items()))}
        depth -= 1


def _reported(coverage: dict) -> dict:
    """Coverage as a report gives it back: a long remainder is counted by directory, never dropped."""
    out = {}
    for kind, part in coverage.items():
        if len(part["left"]) <= LEFT_LISTED:
            out[kind] = part
            continue
        by = {}
        for value in part["left"]:
            where = value.split("::", 1)[0].rsplit("/", 1)[0] if "::" in value or kind != "stores" else value.split("/", 1)[0]
            by[where] = by.get(where, 0) + 1
        out[kind] = {"in": part["in"], "of": part["of"], "left_by_directory": dict(sorted(by.items()))}
    return out


def _coverage(links: dict, items: dict, holders: list[str]) -> dict:
    owners = [items[i] for i in dict.fromkeys(holders)]

    def part(values, strip=0):
        owned = {v for v in values if any(_owns(o, v) for o in owners)}
        return {"in": len(owned), "of": len(values), "left": sorted(v[strip:] for v in set(values) - owned)}

    entries = sorted({e["symbol"] for e in links["entries"]})
    return {"entries": part(entries), "stores": part(sorted("store:" + k for k in links["stores"]), 6),
            "routes": part(sorted({e["symbol"] for e in links["entries"] if e["kind"] == "rotta"}))}


def _evaluate(manifest: Path, links: dict, state: dict, headers: dict) -> dict:
    """The map as `load` gives it: verified again, with freshness, correspondences and coverage."""
    nodes, flow_records, declared = state["nodes"], state["flows"], state["declared"]
    report, items = _verify(manifest, links, list(nodes.values()), list(flow_records.values()), headers)
    name = {i: n["name"] for i, n in nodes.items()}
    ok = {"accepted", "confirmed"}

    def status(ident, verified):
        if ident in declared:
            return "confirmed" if verified == "accepted" else "incomplete"
        return verified

    out_nodes = []
    for record, checked in zip(nodes.values(), report["nodes"]):
        state_of = status(record["id"], checked["status"])
        changed = _changed(record.get("digests", {}), headers)
        fresh = state_of in ok and (record["position"] == "internal" or not changed)
        out_nodes.append({**{k: record[k] for k in _STORED if k in record}, "on": [name[o] for o in record["on"]],
                          **({"inside": name[record["inside"]]} if record.get("inside") else {}),
                          "status": state_of, **{k: checked[k] for k in ("reason", "unlinked") if k in checked},
                          "files": checked["files"], "fresh": fresh, "changed_files": [] if fresh else changed})
    out_flows, holders = [], []
    for record, checked in zip(flow_records.values(), report["flows"]):
        arrows = []
        for arrow, result in zip(record["arrows"], checked["arrows"]):
            changed = _changed(arrow.get("digests", {}), headers)
            fresh = result["status"] == "proved" or (result["status"] == "declared" and not changed)
            arrows.append({**result, **({"kind": arrow["kind"]} if "kind" in arrow else {}),
                           "fresh": fresh, "changed_files": [] if fresh else changed})
        state_of = status(record["id"], checked["status"])
        if state_of in ok:
            holders += record["nodes"]
        changed = sorted({f for a in arrows for f in a["changed_files"]})
        out_flows.append({"id": record["id"], "name": record["name"], "area": record["area"], "types": record["types"],
                          "nodes": [name[i] for i in record["nodes"]], "arrows": arrows, "paths": record.get("paths", []),
                          **{k: checked[k] for k in ("reachability", "entries", "effects") if k in checked},
                          **{k: record[k] for k in ("trace", "trace_review", "intent", "outcome") if k in record},
                          "status": state_of, **({"reason": checked["reason"]} if "reason" in checked else {}),
                          "fresh": state_of in ok and all(a["fresh"] for a in arrows), "changed_files": changed})
    correspondences = []
    for record in nodes.values():
        for target in record["on"]:
            first, second = items[record["id"]], items[target]
            cited = {_site_file(e.split("#")[0]) for e in record["evidence"] + nodes[target]["evidence"]}
            changed = sorted(set(_changed(record.get("digests", {}), headers, cited))
                             | set(_changed(nodes[target].get("digests", {}), headers, cited)))
            problem = _on_problem(first, second, first["resolved_evidence"])
            standing = first["report"]["status"] == second["report"]["status"] == "accepted" and problem is None
            correspondences.append({"from": record["name"], "to": nodes[target]["name"],
                                    "status": "declared" if standing else "refused",
                                    **({"reason": problem} if problem else {}),
                                    "fresh": standing and not changed, "changed_files": changed})
    return {"schema": SCHEMA, "nodes": out_nodes, "flows": out_flows, "areas": list(state["areas"].values()),
            "refused_proposals": state["refused_proposals"],
            "correspondences": correspondences, "coverage": _coverage(links, items, holders), "gaps": state["gaps"]}


def _digests(paths, headers: dict) -> dict:
    return {f: headers[f]["raw_hash"] for f in sorted(paths) if f in headers}


def _assign(name: str, taken: set[str]) -> str:
    base = modules.slug(name) or "node"
    ident, number = base, 2
    while ident in taken:
        ident, number = f"{base}-{number}", number + 1
    taken.add(ident)
    return ident


def _nested(first: list[str], second: list[str]) -> bool:
    a, b = set(first), set(second)
    return bool(a and b) and (a <= b or b <= a)


def _dependencies(nodes: dict, roots) -> set[str]:
    """The nodes used directly, plus the nodes named by their on/inside references."""
    used = graph_algorithms.reachable(roots, lambda name: _named(nodes[name]))
    return used


def _named_trace_nodes(value, existing):
    """Reuse a map node that already names this exact endpoint, including its type and human name."""
    by_member = {}
    for node in existing.values():
        if node["position"] == "internal" and len(node["members"]) == 1:
            by_member.setdefault(node["members"][0], []).append(node["name"])
    aliases, new = {}, []
    for row in value["nodes"]:
        names = by_member.get(row["members"][0], [])
        if len(names) == 1:
            aliases[row["name"]] = names[0]
        elif len(names) > 1:
            raise ValueError(f"several map nodes name {row['name']}; the endpoint is ambiguous")
        else:
            new.append(row)
    flow = value["flows"][0]
    arrows = [{**arrow, **{k: aliases.get(arrow[k], arrow[k]) for k in ("from", "to")}} for arrow in flow["arrows"]]
    renamed = {k: [aliases.get(n, n) for n in flow[k]] for k in ("nodes", "entries", "effects")}
    return {**value, "nodes": new, "flows": [{**flow, **renamed, "arrows": arrows}]}


def trace_bindings(trace):
    """All controls which independently established this same path, including pre-multiple-binding maps."""
    return [{k: trace[k] for k in ("card_id", "entry")}, *trace.get("bindings", [])]


def _bind_trace(flow, trace, previous):
    if not previous:
        return trace
    from daodan.core.flow_paths import entry_id
    old = previous.get("trace") or previous.get("trace_review")
    if not old:
        raise ValueError("the name already identifies a different flow; choose a distinct name")
    event = entry_id(trace["entry"])
    previous_bindings = trace_bindings(old)
    if "trace" not in previous and any(entry_id(b["entry"]) == event for b in previous_bindings):
        # Editing the meaning reopens every control. This decision recertifies just the one it cites.
        return trace
    remaining = [b for b in previous_bindings if entry_id(b["entry"]) != event]
    if not remaining:
        return trace
    same = all(flow.get(k) == previous.get(k) for k in ("area", "types", "paths", "intent", "outcome"))
    same_data = [a["data"] for a in flow["arrows"]] == [a["data"] for a in previous["arrows"]]
    if not same or not same_data or old.get("steps") != trace["steps"]:
        raise ValueError("the name already identifies a different flow; choose a distinct name")
    # Preserve the original primary binding on retries and when another control cites the same exact chain.
    new = {k: trace[k] for k in ("card_id", "entry")}
    bindings = remaining + [new]
    if entry_id(old["entry"]) == event:
        bindings = [new, *remaining]
    return {**trace, **bindings[0], "bindings": bindings[1:]}


def record(manifest: Path, rules: list[dict], value: object, *, trace: dict | None = None, write_map=None) -> dict:
    """Validate and verify a proposal, merge it into the recorded map and write it beside the manifest."""
    manifest = Path(manifest).resolve()
    links = flows.cached_links(manifest, rules)
    headers = _headers(manifest)
    state = _state(manifest, headers)
    node_names = {key(n["name"]): i for i, n in state["nodes"].items()}
    if trace is not None:
        value = _named_trace_nodes(value, state["nodes"])
    proposal = validate(value, known=set(node_names) | set(state["nodes"]))
    flow_names = {key(f["name"]): i for i, f in state["flows"].items()}
    if trace is not None:
        flow = proposal["flows"][0]
        previous = state["flows"].get(flow_names.get(key(flow["name"])))
        flow["trace"] = _bind_trace(flow, trace, previous)
        for item in proposal["nodes"]:
            existing = state["nodes"].get(node_names.get(key(item["name"])))
            if existing and (existing["members"] != item["members"] or existing["type"] != item["type"]):
                raise ValueError(f"the name {item['name']} already identifies another map node")
    targets = set()
    for part, names in (("nodes", node_names), ("flows", flow_names)):
        for entry in proposal[part]:
            target = entry.get("id") or names.get(key(entry["name"]))
            if target is not None:
                if target in targets:
                    raise ValueError(f"the proposal names id {target} twice")
                targets.add(target)
    scope = {key(a) for a in proposal.get("scope", [])}
    outside = {i for i, f in state["flows"].items() if scope and key(f["area"]) not in scope}
    protected = _dependencies(state["nodes"], (n for i in outside for n in state["flows"][i]["nodes"]))
    if protected:
        # A part with no flow of its own belongs to the area that owns its nearest ancestor.
        scoped = _dependencies(state["nodes"], (n for i, f in state["flows"].items() if i not in outside for n in f["nodes"]))
        parents = {i: n["inside"] for i, n in state["nodes"].items() if n.get("inside")}
        owners = scoped | protected
        inside_unowned = {i: (p,) for i, p in parents.items() if i not in owners}
        for i in state["nodes"].keys() - owners:
            if _reachable([i], inside_unowned) & protected:
                protected.add(i)
        protected = _dependencies(state["nodes"], protected)
    taken = set(state["nodes"]) | set(state["flows"])
    ident, node_reports, candidate, resolve = _record_nodes(state, proposal, node_names, taken, protected)
    settled = _record_flows(manifest, links, headers, state, proposal, candidate, resolve, taken, flow_names, outside)
    if trace is not None:
        result = settled[0][key(proposal["flows"][0]["name"])]
        if result["status"] != "accepted":
            return {"flows": [result]}
    return _write(manifest, links, headers, state, proposal, (ident, node_reports, candidate), settled, write_map)


def _record_nodes(state: dict, proposal: dict, node_names: dict, taken: set[str], protected: set[str]):
    """Per proposed node the id it recalls or takes, the reports of those refused, the candidate map, the resolver.

    An id or a current name recalls a node; a new one must not repeat an existing one.
    """
    nodes, declared = state["nodes"], state["declared"]
    ident, node_reports, changes = {}, {}, {}
    fresh_nodes = []
    for p in proposal["nodes"]:
        target = p.get("id") or node_names.get(key(p["name"]))
        if "id" in p and p["id"] not in nodes:
            node_reports[key(p["name"])] = {"name": p["name"], "status": "refused", "reason": f"no node has id {p['id']}"}
            ident[key(p["name"])] = None
        elif target in declared:
            node_reports[key(p["name"])] = {"id": target, "name": p["name"], "status": "confirmed",
                                            "reason": f"confirmed by the project; rename it in {DECLARED_FILE}"}
            ident[key(p["name"])] = target
        elif problem := registry_name_problem(p["name"], p.get("registry")):
            node_reports[key(p["name"])] = {"name": p["name"], "status": "refused", "reason": problem}
            ident[key(p["name"])] = None
        elif target and node_names.get(key(p["name"]), target) != target:
            node_reports[key(p["name"])] = {"name": p["name"], "status": "refused",
                                            "reason": f"node {node_names[key(p['name'])]} already has this name"}
            ident[key(p["name"])] = None
        elif target in protected:
            # A scoped proposal may repeat a shared node verbatim, or just use its name.
            # Leave its stored evidence and its confirmation time alone in either case.
            comparable = {**p, "id": target, "on": [node_names.get(key(n), n) for n in p["on"]]}
            if "inside" in p:
                comparable["inside"] = node_names.get(key(p["inside"]), p["inside"])
            if comparable == {k: v for k, v in nodes[target].items() if k in _STORED}:
                ident[key(p["name"])] = target
            else:
                node_reports[key(p["name"])] = {"name": p["name"], "status": "refused",
                                                "reason": f"node {target} is used by a flow outside the scope"}
                ident[key(p["name"])] = None
        elif target:
            ident[key(p["name"])] = target
            changes[target] = p
        else:
            fresh_nodes.append(p)
    current = {i: {**n, **changes.get(i, {})} for i, n in nodes.items()}
    up = _parents(nodes, changes, fresh_nodes)
    for p in fresh_nodes:
        basis = "members" if p["position"] == "internal" else "evidence"
        # A part inside a node, or the node a part is inside, does not repeat it.
        twin = next((i for i, n in current.items() if n["type"] == p["type"] and _nested(n[basis], p[basis])
                     and key(n["name"]) not in _above(up, key(p["name"]))
                     and key(p["name"]) not in _above(up, key(n["name"]))), None)
        if twin:
            node_reports[key(p["name"])] = {"name": p["name"], "status": "refused",
                                            "reason": f"repeats node {twin}: the same {basis}, or nested ones"}
            ident[key(p["name"])] = None
        else:
            ident[key(p["name"])] = _assign(p["name"], taken)
            changes[ident[key(p["name"])]] = current[ident[key(p["name"])]] = p

    def resolve(reference: str) -> str | None:
        k = key(reference)
        return ident[k] if k in ident else node_names.get(k) or (reference if reference in nodes else None)

    candidate = dict(nodes)
    for i, p in changes.items():
        on = [resolve(o) for o in p["on"]]
        candidate[i] = {**{k: v for k, v in p.items() if k in _STORED}, "id": i, "on": [o for o in on if o]}
        parent = resolve(p["inside"]) if "inside" in p else None  # like `on`, a refused parent is dropped
        candidate[i].pop("inside", None)
        candidate[i].update({"inside": parent} if parent else {})
    return ident, node_reports, candidate, resolve


def _parents(nodes: dict, changes: dict, fresh: list[dict]) -> dict[str, str]:
    """Per node, by name key, the key of the node it is inside, over the map as the proposal would leave it."""
    stored = {i: n for i, n in nodes.items() if i not in changes}
    names = {i: key(n["name"]) for i, n in {**stored, **changes}.items()}
    known = set(names.values()) | {key(p["name"]) for p in fresh}
    up = {names[i]: names.get(n["inside"]) for i, n in stored.items() if n.get("inside")}
    for p in [*changes.values(), *fresh]:
        if p.get("inside"):
            up[key(p["name"])] = key(p["inside"]) if key(p["inside"]) in known else names.get(p["inside"])
    return up


def _above(up: dict[str, str], name: str) -> set[str]:
    """The keys of the nodes a node is inside, up to the top."""
    first = up.get(name)
    if first is None:
        return set()
    return _reachable([first], {k: (v,) for k, v in up.items() if v is not None})


def _record_flows(manifest: Path, links: dict, headers: dict, state: dict, proposal: dict, candidate: dict,
                  resolve, taken: set[str], flow_names: dict, outside: set[str]):
    """The proposal adds or changes the flows it names; a flow leaves only when `remove` names it.

    Gives the flow reports, the flows the map keeps, the nodes as the trial verified them and what `remove` left.
    """
    flow_records, declared = state["flows"], state["declared"]
    flow_reports, flow_changes, held = {}, {}, set()
    dropped, not_removed = set(), []
    for name in proposal.get("remove", []):
        target = name if name in flow_records else flow_names.get(key(name))
        if target is None:
            reason = "a node leaves the map when no flow uses it" if resolve(name) else "no flow has this id or name"
        elif target in declared:
            reason = f"confirmed by the project; remove it from {DECLARED_FILE}"
        elif target in outside:
            reason = f"flow {target} belongs to an area outside the scope"
        elif any(f.get("id") == target or flow_names.get(key(f["name"])) == target for f in proposal["flows"]):
            reason = "the proposal also changes it"
        else:
            dropped.add(target)
            continue
        not_removed.append({"name": name, "reason": reason})

    def refuse(f, target, reason):
        flow_reports[key(f["name"])] = {"name": f["name"], "status": "refused", "reason": reason}
        if target in flow_records:
            held.add(target)

    for f in proposal["flows"]:
        target = f.get("id") or flow_names.get(key(f["name"]))
        refs = [resolve(n) for n in f["nodes"]]
        # Older clients can revise an anchored flow without erasing its declared contract.
        endpoints = ({k: [resolve(n) for n in f[k]] for k in ("entries", "effects")} if "entries" in f else
                     {k: flow_records[target][k] for k in ("entries", "effects") if k in flow_records.get(target, {})})
        # Different, independently evidenced controls can share all the same implementation nodes.
        if "trace" in f:
            from daodan.core.flow_paths import entry_id
            binding_ids = {entry_id(b["entry"]) for b in trace_bindings(f["trace"])}
        else:
            binding_ids = set()
        twin = next((i for i, g in flow_records.items() if i != target and set(g["nodes"]) == set(refs)
                     and (not binding_ids or not g.get("trace")
                          or any(entry_id(b["entry"]) in binding_ids for b in trace_bindings(g["trace"])))), None)
        if "id" in f and f["id"] not in flow_records:
            refuse(f, None, f"no flow has id {f['id']}")
        elif target in declared:
            flow_reports[key(f["name"])] = {"id": target, "name": f["name"], "status": "confirmed",
                                            "reason": f"confirmed by the project; change it in {DECLARED_FILE}"}
        elif target in outside:
            refuse(f, target, f"flow {target} belongs to an area outside the scope")
        elif target and flow_names.get(key(f["name"]), target) != target:
            refuse(f, target, f"flow {flow_names[key(f['name'])]} already has this name")
        elif problem := flow_name_problem(f["name"]):
            refuse(f, target, problem)
        elif None in refs:
            refuse(f, target, f"nodes refused: {', '.join(n for n, r in zip(f['nodes'], refs) if r is None)}")
        elif any(i not in refs for bound in endpoints.values() for i in bound):
            refuse(f, target, "redeclare entries and effects when removing a previously declared endpoint")
        elif twin:
            refuse(f, target, f"repeats flow {twin}: the same nodes")
        else:
            i = target or _assign(f["name"], taken)
            arrows = [{**a, "from": resolve(a["from"]), "to": resolve(a["to"])} for a in f["arrows"]]
            updated = {**{k: f[k] for k in ("name", "area", "types", "paths", "trace", "intent", "outcome") if k in f},
                       **endpoints, "id": i, "nodes": refs, "arrows": arrows}
            old = flow_records.get(i, {})
            pin = old.get("trace") or old.get("trace_review")
            if pin and "trace" not in updated:
                for field in ("intent", "outcome"):
                    if field in old:
                        updated.setdefault(field, old[field])
                fields = ("nodes", "entries", "effects", "name", "area", "types", "paths", "intent", "outcome")
                same = all(updated.get(k) == old.get(k) for k in fields)
                same = same and arrows == [{k: v for k, v in a.items() if k != "digests"} for a in old["arrows"]]
                if same and "trace" in old:
                    updated["trace"] = pin
                else:
                    updated["trace_review"] = {k: pin[k] for k in ("card_id", "entry", "bindings") if k in pin}
            flow_changes[i] = updated
    kept_flows = {i: f for i, f in flow_records.items() if i not in dropped}
    trial, _ = _verify(manifest, links, list(candidate.values()),
                       list({**kept_flows, **flow_changes}.values()), headers)
    checked = dict(zip(candidate, trial["nodes"]))
    for (i, f), result in zip({**kept_flows, **flow_changes}.items(), trial["flows"]):
        if i not in flow_changes:
            continue
        flow_reports[key(f["name"])] = {"id": i, **result}
        if result["status"] == "refused":
            del flow_changes[i]
            if i in flow_records:
                held.add(i)
    final_flows = {**kept_flows, **{i: flow_records[i] for i in held}, **flow_changes}
    return flow_reports, final_flows, checked, not_removed


def _refused_proposals(state, proposal, reports, final_flows, not_removed):
    """Keep the latest all-arrow refusal separately from the admitted version of a flow."""
    scope = {key(a) for a in proposal.get("scope", [])}
    pending = {}
    dropped = state["flows"].keys() - final_flows.keys()
    remove = {key(n) for n in proposal.get("remove", [])}
    proposing = {key(f["name"]) for f in proposal["flows"]}
    for row in state["refused_proposals"]:
        area, name = key(row["area"]), key(row["name"])
        if row.get("id") in dropped:
            continue
        if "id" not in row and name in remove - proposing and (not scope or area in scope):
            not_removed[:] = [r for r in not_removed if key(r["name"]) != name]
            continue
        pending[area, name] = row
    for flow in proposal["flows"]:
        name = key(flow["name"])
        result = reports[name]
        all_refused = bool(result.get("arrows")) and result["status"] == "refused" and result.get("reason") == "no arrow stands"
        if result["status"] not in ("accepted", "incomplete") and not all_refused:
            continue
        ident = result.get("id")
        if ident in state["flows"]:
            pending = {k: row for k, row in pending.items() if row.get("id") != ident}
        item = key(flow["area"]), name
        pending.pop(item, None)
        if all_refused:
            pending[item] = {**{k: v for k, v in result.items() if k != "id"}, "area": flow["area"],
                             **({"id": ident} if ident in state["flows"] else {})}
    return [pending[k] for k in sorted(pending)]


def _write(manifest: Path, links: dict, headers: dict, state: dict, proposal: dict, node_part: tuple,
           flow_part: tuple, write_map=None) -> dict:
    """Keep the nodes the map still holds, write the map with its freshness and report what changed."""
    ident, node_reports, candidate = node_part
    flow_reports, final_flows, checked, not_removed = flow_part
    nodes, declared = state["nodes"], state["declared"]
    before = {**nodes, **state["flows"]}
    # A refused change leaves the node as it was; a new refused node is not recorded.
    final_nodes = {i: (n if checked[i]["status"] == "accepted" or i not in nodes else nodes[i])
                   for i, n in candidate.items() if checked[i]["status"] == "accepted" or i in nodes}
    # A node stays while a flow uses it, the project confirms it, it is inside a node or `on` or `inside` names it.
    used = {i for f in final_flows.values() for i in f["nodes"]} | (declared & set(final_nodes)) | {
        i for i, n in final_nodes.items() if n.get("inside")}
    used = _dependencies(final_nodes, used)
    final_nodes = {i: n for i, n in sorted(final_nodes.items()) if i in used}
    areas = {**state["areas"], **{key(a["name"]): a for a in proposal["areas"]}}
    final = {"nodes": final_nodes, "flows": dict(sorted(final_flows.items())), "areas": areas, "declared": declared,
             "gaps": state["gaps"], "refused_proposals": _refused_proposals(
                 state, proposal, flow_reports, final_flows, not_removed)}
    system = _evaluate(manifest, links, final, headers)

    # Only a proposed and accepted record (or a first declaration) gains a new
    # baseline. An unrelated write must not attest to evidence that has changed.
    for record_, checked_ in zip(final_nodes.values(), system["nodes"]):
        if record_ is nodes.get(record_["id"]) and record_.get("digests"):
            continue
        record_["digests"] = _digests(set(checked_["files"]) | {_site_file(e.split("#")[0]) for e in record_["evidence"]},
                                      headers)
    for checked_ in system["flows"]:
        record_ = final_flows[checked_["id"]]
        if "trace" in record_:
            record_["trace_verified"] = checked_["fresh"] and checked_["reachability"] == "verified"
        for arrow, result in zip(record_["arrows"], checked_["arrows"]):
            if record_ is state["flows"].get(record_["id"]) and arrow.get("digests"):
                continue
            files = {_site_file(p["site"]) for p in result.get("proof", [])} | (
                {_site_file(result["cite"])} if "cite" in result else set())
            arrow["digests"] = _digests(files, headers)

    def plain(r):
        return {k: v for k, v in r.items() if k != "digests"} | (
            {"arrows": [{k: v for k, v in a.items() if k != "digests"} for a in r["arrows"]]} if "arrows" in r else {})

    after = {**final_nodes, **final["flows"]}
    for p in proposal["nodes"]:
        if key(p["name"]) not in node_reports:
            node_reports[key(p["name"])] = {"id": ident[key(p["name"])], **checked[ident[key(p["name"])]]}
        report = node_reports[key(p["name"])]
        if report["status"] == "accepted" and report["id"] not in final_nodes:
            report.update(status="refused",
                          reason="no flow uses it, it is inside no node and no node names it in on or inside")
            report.pop("unlinked", None)
    proposed = {flow_reports[key(f["name"])].get("id") for f in proposal["flows"]}
    # Project-confirmed identities cannot be changed by a proposal. Surface a
    # failed verification of those stored records in this answer just as on load.
    for group, reports in (("nodes", node_reports), ("flows", flow_reports)):
        incomplete = {item["id"]: item for item in system[group] if item["status"] == "incomplete"}
        for reported in reports.values():
            if reported["status"] == "confirmed" and (current := incomplete.get(reported["id"])):
                reported.update(status="incomplete", reason=current["reason"])

    def short(report):
        return {**{k: v for k, v in report.items() if k != "files"}, **listed(report["files"])} if "files" in report else report

    answer = {"nodes": [short(node_reports[key(p["name"])]) for p in proposal["nodes"]],
              "flows": [flow_reports[key(f["name"])] for f in proposal["flows"]],
              "failing": [f["id"] for f in system["flows"] if f["id"] not in proposed and f["status"] not in
                          ("accepted", "confirmed")],
              "coverage": _reported(system["coverage"]), "not_removed": not_removed,
              "created": sorted(set(after) - set(before)), "removed": sorted(set(before) - set(after)),
              "updated": sorted(i for i in set(after) & set(before) if plain(after[i]) != plain(before[i])),
              "kept": sorted(i for i in set(after) & set(before) if plain(after[i]) == plain(before[i]))}
    payload = {
        "schema": SCHEMA, "nodes": list(final_nodes.values()), "flows": list(final["flows"].values()),
        "refused_proposals": final["refused_proposals"],
        "areas": sorted(areas.values(), key=lambda a: key(a["name"]))}
    if write_map is None:
        snapshot._write_json_atomic(manifest.with_name(FILE), payload)
    else:
        write_map(payload)
    return answer


def pending_work(system: dict) -> dict:
    """Return `needs_structure` and/or `needs_review` markers for a loaded map (`load()`)."""
    needs_review: dict = {}
    for part in ("nodes", "flows"):
        ids = sorted(item["id"] for item in system[part] if not item["fresh"])
        if ids:
            needs_review[part] = {"count": len(ids), "ids": ids[:LEFT_LISTED]}
    if refused := system.get("refused_proposals"):
        needs_review["refused_proposals"] = {"count": len(refused),
                                             "names": [r["name"] for r in refused[:LEFT_LISTED]]}
    # A saved event supplies its own symbol nodes. The whole-system
    # pass still owns the product and the parts that contain them.
    needs_structure = (any(flow.get("trace") for flow in system["flows"])
                       and not any(node["type"] == "altro" and "." in node["members"]
                                   and not node.get("inside") for node in system["nodes"]))
    return {**({"needs_structure": True} if needs_structure else {}),
            **({"needs_review": needs_review} if needs_review else {})}


def load(manifest: Path, rules: list[dict]) -> dict | None:
    """The recorded map with the declared one over it, verified again on the current snapshot."""
    manifest = Path(manifest).resolve()
    headers = _headers(manifest)
    state = _state(manifest, headers)
    if not state["exists"] and not state["declared"]:
        return None
    if not any("trace" in f or "trace_review" in f for f in state["flows"].values()):
        return _evaluate(manifest, flows.cached_links(manifest, rules), state, headers)
    from daodan.core import flow_paths
    links, cards, _ = flow_paths._deck(manifest, rules)
    system = _evaluate(manifest, links, state, headers)
    flow_paths.rebind(links, cards, system["flows"])
    return system


def find(records: list[dict], name: str) -> dict | None:
    """The record with this id or this current name."""
    return next((r for r in records if r["id"] == name or key(r["name"]) == key(name)), None)


def about(system: dict, name: str) -> dict:
    """An area, a flow or a node, by id or current name: its flows, nodes, member files and nodes without code."""
    k = key(name)
    flow, node = find(system["flows"], name), find(system["nodes"], name)
    by_name = {n["name"]: n for n in system["nodes"]}
    refused = system.get("refused_proposals", [])
    matching = [r for r in refused if key(r["name"]) == k or r.get("id") == name or
                (flow and r.get("id") == flow["id"])]
    if flow:
        kind, label, chosen = "flow", flow["name"], [flow]
    elif node:
        kind, label, chosen = "node", node["name"], [f for f in system["flows"] if node["name"] in f["nodes"]]
    elif any(key(f["area"]) == k for f in system["flows"]) or any(key(a["name"]) == k for a in system["areas"]):
        kind, chosen = "area", [f for f in system["flows"] if key(f["area"]) == k]
        label = next((a["name"] for a in system["areas"] if key(a["name"]) == k), name)
        matching = [r for r in refused if key(r["area"]) == k]
    elif matching:
        kind, label, chosen = "refused_flow", matching[0]["name"], []
    else:
        raise ValueError(f"no area, flow or node is called {name}")
    involved = [node] if kind == "node" else [by_name[n] for n in dict.fromkeys(n for f in chosen for n in f["nodes"])]

    def files(group):
        return sorted({path for n in group for path in n["files"]})

    return {"kind": kind, "name": label,
            **({"refused_proposals": matching} if matching else {}),
            "flows": [{"id": f["id"], "name": f["name"], "area": f["area"], "status": f["status"],
                       "fresh": f["fresh"],
                       **{k: f[k] for k in ("reachability", "entries", "effects", "intent", "outcome") if k in f},
                       **({"trace_id": pin["card_id"]} if (pin := f.get("trace") or f.get("trace_review")) and pin["card_id"] else {}),
                       **({"reason": f["reason"]} if "reason" in f else {}),
                       **({"refused_arrows": arrows} if (arrows := [a for a in f["arrows"] if a["status"] == "refused"]) else {}),
                       **listed(files(by_name[n] for n in f["nodes"]))} for f in chosen],
            "nodes": [{k_: n[k_] for k_ in ("id", "name", "type", "position", "status", "fresh", "unlinked") if k_ in n}
                      for n in involved],
            **listed(files(involved)),
            "externals": sorted((n["name"] for n in involved if n["position"] == "external"), key=key),
            "unseen": [{"name": n["name"], "where": n["where"]} for n in involved if n["position"] == "unseen"]}
