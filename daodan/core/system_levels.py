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

from collections import defaultdict, deque
from functools import cache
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
WITNESS_BUDGET = 512  # max CBS expansions of one witness; past it the pair gets an explicit projection gap
CBS_BEFORE_FLOW = 16  # CBS expansions before the dominator and flow pre-filter, which costs a graph per cone


class _State(NamedTuple):
    node: object
    status: str
    via: tuple = ()
    profile: str | None = None
    conflict: bool = False
    back: object = None


def _node_key(node: object) -> tuple[str, object]:
    """Type-safe deterministic sort key supporting mixed str and int vertices."""
    if isinstance(node, (str, int, float)):
        return (type(node).__qualname__, node)
    return (type(node).__qualname__, repr(node))


def _parallel_key(edge: dict) -> tuple:
    """Only parallel steps need their labels and evidence compared."""
    return (edge["status"], edge.get("profile") or "",
            bool(edge.get("conflict")), edge.get("condition") or "", edge.get("data") or "",
            repr((edge.get("via"), edge.get("through"), edge.get("asserts"), edge.get("cite"),
                  edge.get("reason"), edge.get("proof"), edge.get("_orig_ends"))))


def _cycles(hidden, leaving, incoming):
    """Tarjan on hidden vertices. Suppress detours that must repeat an entry or exit."""
    def targets(n):
        return (e["to"] for e in leaving[n])

    trees, rest = {}, set()
    for group in graph_algorithms.strongly_connected_components(hidden, targets):
        if len(group) < 2:
            continue
        inside = set(group)
        # A strongly connected component over an undirected tree has both directions of
        # each link. Remembering the previous vertex suffices to exclude every detour.
        if sum(len(incoming[n] & inside) for n in group) == 2 * (len(group) - 1) and all(
                t in incoming[n] for n in group for t in targets(n) if t in inside):
            trees.update(dict.fromkeys(group, group[0]))
            continue
        entries = [n for n in group if incoming[n] - inside]
        exits = [n for n in group if any(t not in inside for t in targets(n))]
        entry = entries[0] if len(entries) == 1 else None
        exit_node = exits[0] if len(exits) == 1 else None
        for n in group:
            leaving[n] = [e for e in leaving[n] if e["to"] not in inside or
                          (n != exit_node and e["to"] != entry)]
        rest.update(group)
    # A ring with a single entrance or exit is now a DAG.
    hard = {n for group in graph_algorithms.strongly_connected_components(rest, targets) if len(group) > 1 for n in group}
    return trees, hard


def _contract(visible: set, steps: list[dict], entities: set,
              grades: tuple = GRADES) -> tuple[list[dict], list[dict]]:
    """Collect all supported proofs up to the next visible vertex, separately by grade and profile."""
    if len(visible) < 2 or not steps:
        return [], []
    incoming = defaultdict(set)
    leaving = defaultdict(list)
    parallel = set()
    for edge in steps:
        src, dst = edge["from"], edge["to"]
        if src == dst:
            continue
        if src in incoming[dst]:
            parallel.add((src, dst))
        incoming[dst].add(src)
    live = graph_algorithms.reachable(visible, incoming.__getitem__)
    for edge in steps:
        if edge["to"] in live and edge["from"] != edge["to"]:
            leaving[edge["from"]].append(edge)
    cycles = _cycles(live - visible, leaving, incoming)

    def step_order(edge):
        labels = _parallel_key(edge) if parallel and (edge["from"], edge["to"]) in parallel else ()
        return _node_key(edge["to"]), labels

    for outgoing in leaving.values():
        if len(outgoing) > 1:
            outgoing.sort(key=step_order)
    ranks = {grade: i for i, grade in enumerate(grades)}
    arrows, gaps = [], []
    for start in sorted(visible & leaving.keys(), key=_node_key):
        found, missing = _project(start, visible, leaving, entities, ranks, cycles)
        arrows.extend(found)
        gaps.extend(missing)

    def order(row):
        return (_node_key(row["from"]), _node_key(row["to"]), row.get("status", ""), row.get("profile", ""),
                row.get("conflict", False))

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
                orig_from, orig_to = edge.get("_orig_ends") or (state.node, node)
                problems = (f"step {orig_from} -> {orig_to} is refused",)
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
            if hard:
                children[state].append(target)
            yield target

    states = graph_algorithms.breadth_first_search([origin], advance)
    refused_groups: dict[object, list[_State]] = defaultdict(list)
    arrows, gaps = [], []
    budget_gaps = set()

    def exhausted(node):
        if node not in budget_gaps:
            budget_gaps.add(node)
            gaps.append({"from": start, "to": node, "through": [],
                         "reason": f"cyclic path verification exceeded {WITNESS_BUDGET} expansions"})

    for end in states:
        if end == origin or end.node not in visible:
            continue
        if end.status == "refused":
            refused_groups[end.node].append(end)
            continue
        cone = graph_algorithms.breadth_first_search([end], lambda s: (p for p, _, _ in parents[s]))
        cyclic = any(s.node in hard for s in cone)
        evidence = {}
        checker = _lazy_checker(cone, children, origin, end) if cyclic else None
        for target in cone:
            for prev, edge, problems in parents[target]:
                if not cyclic:
                    depth = states[prev][0]
                    if id(edge) not in evidence or depth < evidence[id(edge)][0]:
                        evidence[id(edge)] = (depth, edge)
                    continue
                if id(edge) in evidence:
                    continue
                path, over_budget = _witness(prev, target, states, cone, parents, children, checker)
                if over_budget:
                    exhausted(end.node)
                if path is None:
                    continue
                left, right = path
                parts = [*_parts(left, parents), (prev, edge, problems), *_parts(right, parents)]
                for depth, (_, part, _) in enumerate(parts):
                    if id(part) not in evidence or depth < evidence[id(part)][0]:
                        evidence[id(part)] = (depth, part)
        if evidence:
            # Equal depths keep discovery order, fixed by the sorted outgoing edges.
            ordered = [edge for _, edge in sorted(evidence.values(), key=lambda item: item[0])]
            condition = _common_condition(ordered, end, states, parents, cone, cyclic, exhausted)
            arrows.append(_arrow(start, end, ordered, condition=condition))

    for end_node, ends in refused_groups.items():
        candidates = []
        isolated = set()
        for end in ends:
            cone = graph_algorithms.breadth_first_search([end], lambda s: (p for p, _, _ in parents[s]))
            # A shorter suffix can introduce a second refusal. Prefer a suffix with no further causes.
            clean = graph_algorithms.breadth_first_search([end], lambda s: (
                p for p, _, causes in parents[s] if not causes))
            cone.update(clean)
            checker = _lazy_checker(cone, children, origin, end)
            covered = set()
            for target in cone:
                for prev, edge, problems in parents[target]:
                    if not problems or isolated.issuperset(problems):
                        continue
                    if (prev.status == "refused" or target not in clean) and (prev, target, id(edge)) in covered:
                        continue
                    path, over_budget = _witness(prev, target, states, cone, parents, children, checker)
                    if over_budget:
                        exhausted(end_node)
                    if path is None:
                        continue
                    left, right = path
                    parts = [*_parts(left, parents), (prev, edge, problems), *_parts(right, parents)]
                    walk = [*left, *right]
                    covered.update((a, b, id(part)) for (a, b), (_, part, _) in zip(zip(walk, walk[1:]), parts))
                    reasons = tuple(dict.fromkeys(reason for _, _, causes in parts for reason in causes))
                    if len(reasons) == 1:
                        isolated.update(reasons)
                    through = _through([e for _, e, _ in parts], end_node)
                    candidates.append((reasons, through))
        candidates.sort(key=lambda item: (len(item[0]), len(item[1]), tuple(_node_key(x) for x in item[1]), item[0]))
        reported: set[str] = set()
        for reasons, through in candidates:
            if not reported.issuperset(reasons):
                reported.update(reasons)
                gaps.append({"from": start, "to": end_node, "reason": "; ".join(reasons), "through": through})
    return arrows, gaps


def _common_condition(edges, end, states, parents, cone, cyclic, exhausted):
    """All certified paths agree exactly when none can omit any contributing condition."""
    conditions = sorted({edge["condition"] for edge in edges if edge.get("condition")})
    if not conditions:
        return None
    origin = next(iter(states))
    if all(len(parents[s]) <= 1 for s in cone):
        return " && ".join(conditions)
    for condition in conditions:
        def predecessors(s):
            return (p for p, edge, _ in parents[s] if edge.get("condition") != condition)

        alternate = graph_algorithms.breadth_first_search([end], predecessors)
        if origin not in alternate:
            continue
        if not cyclic or not _repetition([], _chain(origin, alternate)):
            return None
        # A walk avoiding the condition may still revisit a physical vertex. Certify a
        # first step with the same witness search, restricted to the remaining edges.
        allowed = {s: [part for part in parents[s] if part[1].get("condition") != condition] for s in alternate}
        children = defaultdict(list)
        for target, parts in allowed.items():
            for prev, _, _ in parts:
                children[prev].append(target)
        checker = _lazy_checker(alternate, children, origin, end)
        for first in children[origin]:
            path, over_budget = _witness(origin, first, states, alternate, allowed, children, checker)
            if over_budget:
                exhausted(end.node)
            if path or over_budget:
                return None
    return " && ".join(conditions)


def _chain(state, tree):
    path = []
    while state is not None:
        path.append(state)
        state = tree[state][1]
    return path


def _parts(path, parents):
    for a, b in zip(path, path[1:]):
        matches = (part for part in parents[b] if part[0] == a)
        # Parallel transitions from an already refused state may add different causes.
        yield min(matches, key=lambda part: len(part[2])) if a.status == "refused" else next(matches)


def _repetition(left, right):
    seen = {}
    for side, part in enumerate((left, right)):
        for state in part:
            if state.node in seen:
                return seen[state.node], (side, state)
            seen[state.node] = (side, state)
    return None


def _lift_state_chain(phys_nodes: list, first: _State, last: _State, cone: dict, children: dict) -> list[_State] | None:
    """Lift a physical vertex-disjoint path onto valid `_State` transitions inside `cone`."""
    if len(phys_nodes) == 1:
        return [first] if first == last else None
    layers: list[dict[_State, _State | None]] = [{first: None}]
    for next_node in phys_nodes[1:]:
        nxt: dict[_State, _State | None] = {}
        for cur in layers[-1]:
            for child in children[cur]:
                if child.node == next_node and child in cone and child not in nxt:
                    nxt[child] = cur
        if not nxt:
            return None
        layers.append(nxt)
    if last not in layers[-1]:
        return None
    out = [last]
    cur: _State | None = last
    for layer in reversed(layers[1:]):
        cur = layer[cur]  # type: ignore[index]
        assert cur is not None
        out.append(cur)
    out.reverse()
    return out


def _lazy_checker(cone, children, start, end):
    """`graph_algorithms.disjoint_paths_checker` on the physical edges of a cone, built once, only if asked."""
    @cache
    def checker():
        return graph_algorithms.disjoint_paths_checker(
            ((s.node, t.node) for s in cone for t in children[s] if t in cone), start.node, end.node)
    return checker


def _witness(prev, target, states, cone, parents, children, checker):
    """Shortest-tree join, best-first conflict-based search (Sharon et al.), with a Menger pre-filter and a budget.

    1. The two BFS trees already give a simple witness in the common case.
    2. Otherwise CBS branches on the repeated node, fewest constraints first. After `CBS_BEFORE_FLOW`
       expansions `graph_algorithms.disjoint_paths_checker` (dominators, then a 2-unit flow) rules out a
       transition whose halves cannot be disjoint, or gives the two halves when the flow pairs them as asked.
    3. Past `WITNESS_BUDGET` expansions the search stops: `(None, True)`, and the caller records a gap.
    """
    start = next(iter(states))
    end = next(iter(cone))
    initial_left, initial_right = _chain(prev, states), _chain(target, cone)
    initial_conflict = _repetition(initial_left, initial_right)
    if not initial_conflict:
        return (initial_left[::-1], initial_right), False
    # Neither half can revisit either physical end of the required step, under any label.
    endpoints = frozenset((prev.node, target.node))
    pending = deque([(frozenset(), frozenset())])
    tried = set()
    while pending:
        before, after = pending.popleft()
        if (before, after) in tried:
            continue
        if len(tried) >= WITNESS_BUDGET:
            return None, True
        if len(tried) == CBS_BEFORE_FLOW:
            feasible, direct = checker()(prev.node, target.node)
            if not feasible:
                return None, False
            if direct is not None:
                left_states = _lift_state_chain(direct[0], start, prev, cone, children)
                right_states = _lift_state_chain(direct[1], target, end, cone, children) if left_states else None
                if left_states is not None and right_states is not None:
                    return (left_states, right_states), False
        tried.add((before, after))
        left, right = initial_left, initial_right
        if before:
            prefix = graph_algorithms.breadth_first_search([prev], lambda s: (
                p for p, _, _ in parents[s] if p.node not in before and p not in before
            ), goal=start)
            if start not in prefix:
                continue
            left = _chain(start, prefix)[::-1]
        if after:
            suffix = graph_algorithms.breadth_first_search([target], lambda s: (
                t for t in children[s] if t in cone and t.node not in after and t not in after
            ), goal=end)
            if end not in suffix:
                continue
            right = _chain(end, suffix)[::-1]
        repeated = _repetition(left, right) if before or after else initial_conflict
        if not repeated:
            return (left[::-1], right), False
        across = repeated[0][0] != repeated[1][0]
        for half, item in repeated:
            ban = item.node if across else item
            if half == 0 and ban not in (start, prev, start.node, prev.node):
                pending.append(((before or endpoints) | {ban}, after))
            if half == 1 and ban not in (target, end, target.node, end.node):
                pending.append((before, (after or endpoints) | {ban}))
    return None, False


def _through(edges, end):
    return list(dict.fromkeys([e["to"] for e in edges if e["to"] != end] + [n for e in edges for n in e["through"]]))


def _arrow(start, end, edges, *, condition: str | None = None):
    asserted = {kind for e in edges for kind in e["asserts"]}
    cites = list(dict.fromkeys(e["cite"] for e in edges if e.get("cite")))
    return {"from": start, "to": end.node, "status": end.status,
            **({"profile": end.profile} if end.profile else {}),
            **({"conflict": True} if end.conflict else {}),
            **({"condition": condition} if condition else {}),
            **({"cite": "; ".join(cites)} if cites else {}),
            "data": "; ".join(dict.fromkeys(e["data"] for e in edges if e["data"])),
            "asserts": [kind for kind in system_map.ARROW_KINDS if kind in asserted],
            "via": sorted({v for e in edges for v in e["via"]}),
            "proof": list({tuple(sorted(p.items())): p for e in edges for p in e["proof"]}.values()),
            "through": _through(edges, end.node)}


def _step(arrow: dict) -> dict:
    return {"from": arrow["from"], "to": arrow["to"], "data": arrow["data"], "status": arrow["status"],
            "asserts": arrow.get("asserts", []), "via": arrow.get("via", []), "proof": arrow.get("proof", []),
            "through": [],
            **({"cite": arrow["cite"]} if arrow.get("cite") else {}),
            **({"reason": arrow["reason"]} if arrow.get("reason") else {}),
            **({"profile": arrow["profile"]} if arrow.get("profile") else {}),
            **({"conflict": True} if arrow.get("conflict") else {}),
            **({"condition": arrow["condition"]} if arrow.get("condition") else {})}


def _code_steps(flow: dict, nodes: dict, links: dict) -> tuple[list[dict], dict[str, list[str]]]:
    """Steps between files: the proof of the flow's arrows and the links inside each of its nodes."""
    items = {n: _item(nodes[n]) for n in flow["nodes"] if nodes[n]["position"] == "internal"}
    store_decls = links.get("store_declarations") or {}
    endpoints = {end for e in links["edges"] for end in (e["from"], e["to"])}
    owners_map, _ = system_map._index_ownership(items, endpoints, store_decls)
    edges = [(p, a["data"], a.get("asserts") == ["trasferisce"] and p.get("type") == "chiama")
             for a in flow["arrows"] for p in a.get("proof", [])
             if a["status"] != "refused" or system_map.uncertainty(p)]
    edges += [(e, "", False) for e in links["edges"]
              if owners_map.get(e["from"]) and owners_map.get(e["to"])
              and (owners_map[e["from"]] & owners_map[e["to"]])]
    owners = defaultdict(set)

    def place(endpoint):
        if endpoint.startswith(("store:", "module:")):
            return endpoint
        path = endpoint.split("::", 1)[0]
        holding = sorted(owners_map[endpoint]) if endpoint in owners_map else [
            n for n, i in items.items() if system_map._owns(i, endpoint, store_decls)
        ]
        owners[path].update(holding)
        return path if holding else None

    steps = []
    for edge, data, returned in edges:
        first, second = place(edge["from"]), place(edge["to"])
        if returned:
            first, second = second, first
        if first and second and first != second:
            via = [e[6:] for e in (edge["from"], edge["to"]) if e.startswith("store:")]
            weak = system_map.uncertainty(edge)
            steps.append({"from": first, "to": second, "data": data, "status": "refused" if weak else "proved",
                          "asserts": [] if weak else (["trasferisce"] if returned else [edge["type"]]),
                          "via": via, "proof": [system_map._proof(edge)], "through": []})
    touched = {s[end] for s in steps for end in ("from", "to") if not s[end].startswith(("store:", "module:"))}
    return steps, {path: sorted(owners[path]) for path in sorted(touched)}


def _on_placements(pool: list[str], visible: set[str], nodes: dict[str, dict]) -> dict[str, list[tuple[str, list[str]]]]:
    """Transitive `on` resolution for hidden nodes: `[(host, [hidden_chain_to_host]), ...]`, order-independent."""
    placements: dict[str, list[tuple[str, list[str]]]] = {}
    for name in pool:
        if name in visible or not nodes[name]["on"]:
            continue
        bfs = graph_algorithms.breadth_first_search(
            [name], lambda cur: () if cur != name and cur in visible else nodes[cur]["on"]
        )
        targets = [cand for cand in bfs if cand != name and (cand in visible or not nodes[cand]["on"])]
        entries: list[tuple[str, list[str]]] = []
        for host in targets:
            chain: list[str] = []
            cur = bfs[host][1]
            while cur is not None:
                chain.append(cur)
                cur = bfs[cur][1]
            chain.reverse()
            entries.append((host, chain))
        if entries:
            placements[name] = entries
    return placements


def view(system: dict, flow: str, levels: list[str], links: dict | None = None) -> dict:
    """A flow of `system_map.load` at one or more levels, by flow id or current name."""
    chosen = natures_asked(levels)
    if "codice" in chosen and links is None:
        raise ValueError("the codice level needs the links of the snapshot")
    record = _find(system["flows"], flow, "flow")
    nodes = {n["name"]: n for n in system["nodes"]}
    if "fisico" in chosen:
        reached_on = graph_algorithms.reachable(record["nodes"], lambda n: nodes[n]["on"])
        pool = list(dict.fromkeys([*record["nodes"], *(n["name"] for n in system["nodes"] if n["name"] in reached_on)]))
    else:
        pool = list(dict.fromkeys(record["nodes"]))
    shown = {n: next((lv for lv in chosen if lv in _natures(nodes[n])), None) for n in pool}
    visible = {n for n, level in shown.items() if level}
    entities = {n for n in pool if nodes[n]["type"] == "entità"}
    steps = [_step(a) for a in record["arrows"]]
    pre_gaps: list[dict] = []
    if "fisico" in chosen:  # a hidden node is put on what it runs on (transitively, independent of node order)
        placements = _on_placements(pool, visible, nodes)
        for ent in sorted(entities - visible):
            if ent not in placements:
                continue
            writes = [s for s in steps if s["to"] == ent and s["via"]]
            reads = [s for s in steps if s["from"] == ent and s["via"]]
            for w in writes:
                for r in reads:
                    if set(w["via"]).isdisjoint(r["via"]):
                        reason = (f"{ent}: {', '.join(w['via'])} is written and "
                                  f"{', '.join(r['via'])} is read, and no link joins the two")
                        for host, chain in placements[ent]:
                            if host in visible:
                                pre_gaps.append({"from": host, "to": host, "reason": reason, "through": chain})
        moved: list[dict] = []
        for step in steps:
            src_opts = placements.get(step["from"], [(step["from"], [])])
            dst_opts = placements.get(step["to"], [(step["to"], [])])
            if step["from"] not in placements and step["to"] not in placements:
                moved.append(step)
                continue
            orig_ends = step.get("_orig_ends") or (step["from"], step["to"])
            for first, left_chain in src_opts:
                for second, right_chain in dst_opts:
                    through = list(dict.fromkeys([*step["through"], *left_chain, *right_chain]))
                    status = "refused" if step["status"] == "refused" else "declared"
                    if first == second:
                        if status == "refused" and first in visible:
                            pre_gaps.append({"from": first, "to": second,
                                             "reason": f"step {orig_ends[0]} -> {orig_ends[1]} is refused",
                                             "through": through})
                        continue
                    moved.append({**step, "from": first, "to": second, "through": through,
                                  "status": status, "_orig_ends": orig_ends})
        steps = moved
    arrows, gaps = _contract(visible, steps, entities)
    if pre_gaps:
        seen_gaps = {(g["from"], g["to"], g["reason"], tuple(g["through"])) for g in gaps}
        for pg in pre_gaps:
            gkey = (pg["from"], pg["to"], pg["reason"], tuple(pg["through"]))
            if gkey not in seen_gaps:
                seen_gaps.add(gkey)
                gaps.append(pg)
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
    writes_by_file: dict[str, set[str]] = defaultdict(set)
    reads_by_file: dict[str, set[str]] = defaultdict(set)
    for store_key, value in stores.items():
        for sym in value.get("writes", ()):
            writes_by_file[sym.split("::", 1)[0]].add(store_key)
        for sym in value.get("reads", ()):
            reads_by_file[sym.split("::", 1)[0]].add(store_key)
    for path in node["files"]:
        out["members"].append({
            "id": path,
            "kind": "file",
            "writes": sorted(writes_by_file.get(path, ())),
            "reads": sorted(reads_by_file.get(path, ())),
        })
    for flow in system["flows"]:
        for arrow in flow["arrows"]:
            if node["name"] not in (arrow["from"], arrow["to"]):
                continue
            target = out["gaps"] if arrow["status"] == "refused" else out["relations"]
            target.append({"flow": flow["name"], **{k: arrow[k] for k in ("from", "to", "status") if k in arrow},
                           **{k: arrow[k] for k in ("proof", "cite", "reason") if k in arrow}})
    return out
