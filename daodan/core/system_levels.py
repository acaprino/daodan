#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# ///
"""Levels of a flow of the system map: one flow, seen at one or more natures of its nodes (`node_model.NATURES`:
persone, logico, dati, codice, fisico).

A node is shown at its natures (`node_model.natures`, from its species and position). An arrow between two
shown nodes contracts a path whose middle nodes are hidden: it stays declared when a step is declared and
keeps the proof of every step. A path enters and leaves an entity on the same
representation; when it does not, or a step is refused, it is a gap, never an arrow.
At `fisico` a node is put on what it runs on; at `codice` a node becomes the
files of its members that the flow's links touch, never single symbols. An external node whose registry entry has a
logo carries the entry's id in `mark`, as in the envelope (`visual.build_envelope`).
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

SCRIPT_DIR = Path(__file__).resolve().parent

from daodan.core import graph_algorithms, node_model  # noqa: E402
from daodan.core import service_registry  # noqa: E402
from daodan.core import system_map  # noqa: E402
from daodan.core.node_model import NATURES  # noqa: E402

RENAMED = {"funzioni": "logico", "infrastruttura": "fisico"}  # old names, refused with their new names (`T2.D.2`)


def natures_asked(levels) -> list[str]:
    """The natures a request names, in the order of NATURES; an old name (`RENAMED`) is refused, naming its new one."""
    if not isinstance(levels, list) or not levels or not all(isinstance(level, str) for level in levels):
        raise ValueError(f"levels are a list of one or more of {', '.join(NATURES)}")
    for level in levels:
        if level in RENAMED:
            raise ValueError(f"{level!r} ora si chiama {RENAMED[level]!r}: levels are one or more of {', '.join(NATURES)}")
    unknown = [level for level in levels if level not in NATURES]
    if unknown:
        raise ValueError(f"no level {unknown[0]!r}: levels are one or more of {', '.join(NATURES)}")
    asked = set(levels)
    return [nature for nature in NATURES if nature in asked]


def _natures(node: dict) -> list[str]:
    return node_model.natures(node_model.species_of(node), node["position"])


def _find(records: list[dict], name: str, what: str) -> dict:
    found = system_map.find(records, name)
    if found is None:
        raise ValueError(f"no {what} is called {name}")
    return found


def _item(node: dict) -> dict:
    """A node's members as `system_map._owns` reads them."""
    symbols = {tuple(m.split("::", 1)) for m in node["members"] if "::" in m and not m.startswith("store:")}
    others = {m for m in node["members"] if m.startswith("store:")}
    others |= {"module:" + system_map.modules.slug(m[7:]) for m in node["members"] if m.startswith("module:")}
    whole = set(node["files"]) - ({p for p, _ in symbols} - set(node["members"]))
    return {"whole": whole, "symbols": symbols, "others": others}


GRADES = ("declared", "proved")  # an arrow's grade: the weakest of its steps', weakest first


class _State(NamedTuple):
    node: str
    status: str
    via: tuple = ()
    profile: str | None = None
    conflict: bool = False
    back: str | None = None


def _cycles(hidden, leaving, incoming):
    """Tarjan on hidden vertices. Suppress detours that must repeat an entry or exit."""
    def targets(n):
        return (e["to"] for e in leaving[n])

    trees, rest = {}, set()
    for group in graph_algorithms.strongly_connected_components(hidden, targets):
        if len(group) < 2:
            continue
        inside = set(group)
        entries = [n for n in group if incoming[n] - inside]
        exits = [n for n in group if any(t not in inside for t in targets(n))]
        # A strongly connected component over an undirected tree has both directions of
        # each link. Remembering the previous vertex suffices to exclude every detour.
        if sum(len(incoming[n] & inside) for n in group) == 2 * (len(group) - 1) and all(
                t in incoming[n] for n in group for t in targets(n) if t in inside):
            trees.update(dict.fromkeys(group, group[0]))
            continue
        entry = entries[0] if len(entries) == 1 else None
        exit_node = exits[0] if len(exits) == 1 else None
        for n in group:
            leaving[n] = [e for e in leaving[n] if e["to"] not in inside or
                          (n != exit_node and e["to"] != entry)]
        rest.update(group)
    # A ring with a single entrance or exit is now a DAG.
    hard = {n for group in graph_algorithms.strongly_connected_components(rest, targets) if len(group) > 1 for n in group}
    return trees, hard


def _contract(visible: set[str], steps: list[dict], entities: set[str],
              grades: tuple = GRADES) -> tuple[list[dict], list[dict]]:
    """Collect all supported proofs up to the next visible vertex, separately by grade and profile."""
    if len(visible) < 2 or not steps:
        return [], []
    incoming = defaultdict(set)
    for edge in steps:
        if edge["from"] != edge["to"]:
            incoming[edge["to"]].add(edge["from"])
    live = graph_algorithms.reachable(visible, lambda n: incoming[n])
    leaving = defaultdict(list)
    for edge in steps:
        if edge["to"] in live and edge["from"] != edge["to"]:
            leaving[edge["from"]].append(edge)
    cycles = _cycles(live - visible, leaving, incoming)
    ranks = {grade: i for i, grade in enumerate(grades)}
    arrows, gaps = [], []
    for start in sorted(visible & leaving.keys()):
        found, missing = _project(start, visible, leaving, entities, ranks, cycles)
        arrows.extend(found)
        gaps.extend(missing)

    def order(row):
        return (row["from"], row["to"], row.get("status", ""), row.get("profile", ""),
                row.get("conflict", False), row.get("reason", ""))

    return sorted(arrows, key=order), sorted(gaps, key=order)


def _project(start, visible, leaving, entities, ranks, cycles):
    """BFS on a product graph. Prefixes with the same labels share their continuations.

    NetworkX and rustworkx all_simple_paths enumerate every combination of branches.
    We need one simple witness per contributing transition, regardless of path multiplicity.
    """
    trees, hard = cycles
    parents, children = defaultdict(list), defaultdict(list)
    origin = _State(start, "")

    def advance(state):
        if state.node in visible and state != origin:
            return
        for edge in leaving[state.node]:
            node = edge["to"]
            if node == start or node == state.back:
                continue
            profile = edge.get("profile") or state.profile
            if state.profile and state.profile != profile:
                continue
            problems = ()
            if edge["status"] == "refused":
                problems = (f"step {state.node} -> {node} is refused",)
            if state.via and edge["via"] and set(state.via).isdisjoint(edge["via"]):
                problems += (f"{state.node}: {', '.join(state.via)} is written and "
                             f"{', '.join(edge['via'])} is read, and no link joins the two",)
            status = edge["status"]
            if problems or state.status == "refused":
                status = "refused"
            elif state != origin and ranks.get(state.status, -1) <= ranks.get(status, -1):
                status = state.status
            via = tuple(edge["via"]) if node in entities and node not in visible else ()
            back = state.node if node in trees and trees[node] == trees.get(state.node) else None
            target = _State(node, status, via, profile, state.conflict or bool(edge.get("conflict")), back)
            parents[target].append((state, edge, problems))
            children[state].append(target)
            yield target

    states = graph_algorithms.breadth_first_search([origin], advance)
    arrows, gaps = [], []
    for end in states:
        if end == origin or end.node not in visible:
            continue
        cone = graph_algorithms.breadth_first_search([end], lambda s: (p for p, _, _ in parents[s]))
        cyclic = any(s.node in hard for s in cone)
        evidence, reported = {}, set()
        for target in cone:
            for prev, edge, problems in parents[target]:
                if end.status == "refused":
                    if not problems or reported.issuperset(problems):
                        continue
                elif not cyclic:
                    # Several labels may reach the same edge at different depths.
                    depth = states[prev][0]
                    if id(edge) not in evidence or depth < evidence[id(edge)][0]:
                        evidence[id(edge)] = (depth, edge)
                    continue
                elif id(edge) in evidence:
                    continue
                path = _witness(prev, target, states, cone, parents, children)
                if path is None:
                    continue
                left, right = path
                parts = [*_parts(left, parents), (prev, edge, problems), *_parts(right, parents)]
                if problems:
                    reasons = dict.fromkeys(reason for _, _, causes in parts for reason in causes)
                    reported.update(reasons)
                    gaps.append({"from": start, "to": end.node, "reason": "; ".join(reasons),
                                 "through": _through([e for _, e, _ in parts], end.node)})
                    continue
                # The same witness certifies every transition along the path.
                for depth, (_, part, _) in enumerate(parts):
                    if id(part) not in evidence or depth < evidence[id(part)][0]:
                        evidence[id(part)] = (depth, part)
        if evidence:
            ordered = sorted(evidence.values(), key=lambda item: item[0])
            arrows.append(_arrow(start, end, [edge for _, edge in ordered]))
    return arrows, gaps


def _chain(state, tree):
    path = []
    while state is not None:
        path.append(state)
        state = tree[state][1]
    return path


def _parts(path, parents):
    for a, b in zip(path, path[1:]):
        yield next(t for t in parents[b] if t[0] == a)


def _repetition(left, right):
    seen = {}
    for side, part in enumerate((left, right)):
        for state in part:
            if state.node in seen:
                return seen[state.node], (side, state)
            seen[state.node] = (side, state)
    return None


def _witness(prev, target, states, cone, parents, children):
    """Conflict-based search (Sharon et al.). Join a prefix and suffix at the required edge.

    A repeated physical vertex invalidates a walk. Every simple solution excludes at least one
    of the two occurrences, so branch on those exclusions and rerun BFS only where constrained.
    """
    start = next(iter(states))
    end = next(iter(cone))
    pending = [(frozenset(), frozenset())]
    tried = set()
    while pending:
        before, after = pending.pop()
        if (before, after) in tried:
            continue
        tried.add((before, after))
        prefix = (graph_algorithms.breadth_first_search([start], lambda s: (
            t for t in children[s] if t in cone and t not in before and t.node not in before)) if before else states)
        if prev not in prefix:
            continue
        suffix = (graph_algorithms.breadth_first_search([end], lambda s: (
            p for p, _, _ in parents[s] if p not in after and p.node not in after)) if after else cone)
        if target not in suffix:
            continue
        left, right = _chain(prev, prefix), _chain(target, suffix)
        repeated = _repetition(left, right)
        if not repeated:
            return left[::-1], right
        # Across halves the whole vertex must be absent on one side.
        # Within a half only the two conflicting labels are exclusive.
        across = repeated[0][0] != repeated[1][0]
        for half, item in repeated:
            ban = item.node if across else item
            if half == 0 and ban not in (start, prev, start.node, prev.node):
                pending.append((before | {ban}, after))
            if half == 1 and ban not in (target, end, target.node, end.node):
                pending.append((before, after | {ban}))
    return None


def _through(edges, end):
    return list(dict.fromkeys([e["to"] for e in edges if e["to"] != end] + [n for e in edges for n in e["through"]]))


def _arrow(start, end, edges):
    asserted = {kind for e in edges for kind in e["asserts"]}
    return {"from": start, "to": end.node, "status": end.status,
            **({"profile": end.profile} if end.profile else {}),
            **({"conflict": True} if end.conflict else {}),
            "data": "; ".join(dict.fromkeys(e["data"] for e in edges if e["data"])),
            "asserts": [kind for kind in system_map.ARROW_KINDS if kind in asserted],
            "via": sorted({v for e in edges for v in e["via"]}),
            "proof": list({tuple(p.items()): p for e in edges for p in e["proof"]}.values()),
            "through": _through(edges, end.node)}


def _step(arrow: dict) -> dict:
    return {"from": arrow["from"], "to": arrow["to"], "data": arrow["data"], "status": arrow["status"],
            "asserts": arrow.get("asserts", []), "via": arrow.get("via", []), "proof": arrow.get("proof", []),
            "through": []}


def _code_steps(flow: dict, nodes: dict, links: dict) -> tuple[list[dict], dict[str, list[str]]]:
    """Steps between files: the proof of the flow's arrows and the links inside each of its nodes."""
    items = {n: _item(nodes[n]) for n in flow["nodes"] if nodes[n]["position"] == "internal"}
    edges = [(p, a["data"]) for a in flow["arrows"] for p in a.get("proof", [])
             if a["status"] != "refused" or system_map.uncertainty(p)]
    edges += [(e, "") for e in links["edges"]
              if any(system_map._owns(i, e["from"]) and system_map._owns(i, e["to"]) for i in items.values())]
    owners = defaultdict(set)

    def place(endpoint):
        if endpoint.startswith(("store:", "module:")):
            return endpoint
        path = endpoint.split("::", 1)[0]
        holding = [n for n, i in items.items() if system_map._owns(i, endpoint)]
        owners[path].update(holding)
        return path if holding else None

    steps = []
    for edge, data in edges:
        first, second = place(edge["from"]), place(edge["to"])
        if first and second and first != second:
            via = [e[6:] for e in (edge["from"], edge["to"]) if e.startswith("store:")]
            weak = system_map.uncertainty(edge)
            steps.append({"from": first, "to": second, "data": data, "status": "refused" if weak else "proved",
                          "asserts": [] if weak else [edge["type"]],
                          "via": via, "proof": [system_map._proof(edge)], "through": []})
    touched = {s[end] for s in steps for end in ("from", "to") if not s[end].startswith(("store:", "module:"))}
    return steps, {path: sorted(owners[path]) for path in sorted(touched)}


def view(system: dict, flow: str, levels: list[str], links: dict | None = None) -> dict:
    """A flow of `system_map.load` at one or more levels, by flow id or current name."""
    chosen = natures_asked(levels)
    if "codice" in chosen and links is None:
        raise ValueError("the codice level needs the links of the snapshot")
    record = _find(system["flows"], flow, "flow")
    nodes = {n["name"]: n for n in system["nodes"]}
    pool = list(dict.fromkeys(record["nodes"] + ([o for n in record["nodes"] for o in nodes[n]["on"]]
                                                 if "fisico" in chosen else [])))
    shown = {n: next((lv for lv in chosen if lv in _natures(nodes[n])), None) for n in pool}
    visible = {n for n, level in shown.items() if level}
    steps = [_step(a) for a in record["arrows"]]
    if "fisico" in chosen:  # a hidden node is put on what it runs on
        for name in pool:
            if name in visible or not nodes[name]["on"]:
                continue
            moved = []
            for step in steps:
                ends = [list(nodes[name]["on"]) if step[e] == name else [step[e]] for e in ("from", "to")]
                if step["from"] != name and step["to"] != name:
                    moved.append(step)
                    continue
                for first in ends[0]:
                    for second in ends[1]:
                        moved.append({**step, "from": first, "to": second, "through": step["through"] + [name],
                                      "status": "refused" if step["status"] == "refused" else "declared"})
            steps = [s for s in moved if s["from"] != s["to"]]
    entities = {n for n in pool if nodes[n]["type"] == "entità"}
    arrows, gaps = _contract(visible, steps, entities)
    logos = service_registry.marked()
    out_nodes = [{"name": n, "type": nodes[n]["type"], "level": shown[n], "position": nodes[n]["position"],
                  "also": _also(nodes[n], shown[n], system["nodes"]),
                  **({"mark": nodes[n]["registry"]} if nodes[n].get("registry") in logos else {})}
                 for n in pool if shown[n]]
    if "codice" in chosen:
        code_steps, files = _code_steps(record, nodes, links)
        code_arrows, code_gaps = _contract(set(files), code_steps, set())
        arrows, gaps = arrows + code_arrows, gaps + code_gaps
        out_nodes += [{"name": path, "type": "file", "level": "codice", "position": "internal",
                       "also": _grouped(nodes[o] for o in owners)} for path, owners in files.items()]
    out_nodes.sort(key=lambda n: (NATURES.index(n["level"]), system_map.key(n["name"])))
    return {"flow": record["name"], "flow_status": record["status"], "fresh": record["fresh"],
            **{k: record[k] for k in ("reachability", "entries", "effects") if k in record},
            **({"reason": record["reason"]} if "reason" in record else {}),
            "levels": chosen, "nodes": out_nodes, "arrows": arrows, "gaps": gaps,
            "absent": [level for level in chosen if not any(n["level"] == level for n in out_nodes)]}


def _grouped(found) -> dict[str, list[str]]:
    out = defaultdict(list)
    for node in found:
        out[_natures(node)[0]].append(node["name"])
    return {level: sorted(names, key=system_map.key) for level, names in sorted(out.items(), key=lambda i: NATURES.index(i[0]))}


def _also(node: dict, level: str, every: list[dict]) -> dict[str, list[str]]:
    """The same node at the other levels: its files, what it runs on, what runs on it."""
    out = defaultdict(set)
    for other in _natures(node)[1:]:
        out[other].add(node["name"])
    if node["position"] == "internal" and level != "codice":
        out["codice"].update(node["files"])
    by_name = {n["name"]: n for n in every}
    for name in node["on"]:
        out[_natures(by_name[name])[0]].add(name)
    for other in every:
        if node["name"] in other["on"]:
            out[_natures(other)[0]].add(other["name"])
    out.pop(level, None)
    return {lv: sorted(out[lv], key=system_map.key) for lv in NATURES if out.get(lv)}


def inside(system: dict, name: str, links: dict | None = None) -> dict:
    """A node opened: an entity's representations with who writes and reads them, a node's files and links."""
    node = _find(system["nodes"], name, "node")
    out = {"node": node["name"], "detail": "none", "members": [], "relations": [], "gaps": []}
    if node["position"] != "internal":
        return out
    out["detail"] = "available"
    stores = (links or {}).get("stores", {})
    if node["type"] == "entità":
        keys = [m[6:] for m in node["members"] if m.startswith("store:")]
        out["members"] = [{"id": f"store:{k}", "kind": "store", "writes": stores.get(k, {}).get("writes", []),
                           "reads": stores.get(k, {}).get("reads", [])} for k in keys]
        edges = (links or {}).get("edges", [])
        for first in keys:
            for second in keys:
                both = set(stores.get(first, {}).get("reads", [])) & set(stores.get(second, {}).get("writes", []))
                if first == second or not both:
                    continue
                proof = [{k: e[k] for k in ("from", "to", "type", "site")} for e in edges
                         if (e["from"] == f"store:{first}" and e["to"] in both)
                         or (e["to"] == f"store:{second}" and e["from"] in both and e["type"] == "scrive")]
                out["relations"].append({"from": f"store:{first}", "to": f"store:{second}", "status": "proved",
                                         "asserts": ["trasferisce"], "proof": proof})
        joined = {frozenset((r["from"], r["to"])) for r in out["relations"]}
        out["gaps"] = [{"from": f"store:{a}", "to": f"store:{b}",
                        "reason": f"no link joins {a} and {b}: who writes one does not read the other"}
                       for i, a in enumerate(keys) for b in keys[i + 1:] if frozenset((f"store:{a}", f"store:{b}")) not in joined]
        return out
    for path in node["files"]:
        def keys_of(kind, path=path):
            return sorted(k for k, v in stores.items() if any(s.split("::", 1)[0] == path for s in v[kind]))
        out["members"].append({"id": path, "kind": "file", "writes": keys_of("writes"), "reads": keys_of("reads")})
    for flow in system["flows"]:
        for arrow in flow["arrows"]:
            if node["name"] not in (arrow["from"], arrow["to"]):
                continue
            target = out["gaps"] if arrow["status"] == "refused" else out["relations"]
            target.append({"flow": flow["name"], **{k: arrow[k] for k in ("from", "to", "status") if k in arrow},
                           **{k: arrow[k] for k in ("proof", "cite", "reason") if k in arrow}})
    return out
