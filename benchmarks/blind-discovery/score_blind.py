"""Score a blind whole-system map against a hand-written reference (`examples/<case>/system.json`).

Uses the exact matching rules of Daodan's blind discovery benchmark:
- Internal node: matched when Jaccard similarity over expanded snapshot files/symbols/stores is >= 0.5.
- External node with registry id: matched strictly by `registry`.
- External without registry id or unseen node: matched by `position` and evidence files (or `type` if none).
- Flow (shape): matched when >= 2/3 of reference nodes are present and >= 1/2 of proposed nodes match.
- Flow (directed): matched when a standing directed path on proved/declared fresh arrows connects a matched
  entry to a matched effect covering >= 2/3 of reference nodes.
- Flow (structure only): all nodes and all directed pairs recovered, without assuming any missing return.
Names never count.
"""
from __future__ import annotations

import json
import os
import sys
import unicodedata
from collections import Counter, defaultdict
from collections.abc import Callable
from pathlib import Path
from typing import Any

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from daodan.core.graph_algorithms import reachable


def _key(name: str | None) -> str:
    text = unicodedata.normalize("NFKC", str(name or "")).casefold()
    return " ".join(text.split())


def _files(node: dict[str, Any]) -> set[str]:
    return (
        set(node.get("files") or [])
        | {e.split("#")[0].split(":")[0] for e in node.get("evidence") or []}
        | {m for m in node.get("members") or [] if m.startswith("store:")}
    )


def _jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


def _share(part: float, total: int) -> float:
    return round(part / total, 3) if total else 0.0


def _count(found: int, of: int) -> dict[str, int]:
    return {"found": found, "of": of}


def _likeness(proposed: dict[str, Any], reference: dict[str, Any]) -> float:
    position = reference.get("position", "internal")
    if position == "internal":
        share = _jaccard(_files(proposed), _files(reference))
        return share if share >= 0.5 else 0.0
    if proposed.get("position", "internal") != position:
        return 0.0
    wanted = _files(reference)
    if not wanted:
        return 1.0 if proposed.get("type") == reference.get("type") else 0.0
    return len(wanted & _files(proposed)) / len(wanted)


def _arrows(proposed: dict[str, Any]) -> dict[str, Any]:
    states = [a.get("status") for f in proposed.get("flows", ()) for a in f.get("arrows", ())]
    counts = Counter(states)
    proved = counts.get("proved", 0)
    declared = counts.get("declared", 0)
    refused = int(proposed.get("refused_arrows") or 0) + counts.get("refused", 0)
    total = proved + declared
    return {
        "proved": proved,
        "declared": declared,
        "proved_share": _share(proved, total),
        "refused": refused,
        "total": len(states),
    }


def _units(expected: dict[str, Any], files: list[str]) -> tuple[Callable[[dict[str, Any]], set[str]], dict[str, set[str]]]:
    snapshot = set(files)
    folders: dict[str, set[str]] = defaultdict(set)
    for path in files:
        parts = path.split("/")
        for k in range(len(parts)):
            folders["/".join(parts[:k])].add(path)
    holders: dict[str, set[str]] = defaultdict(set)
    known: dict[str, set[str]] = defaultdict(set)  # the symbols the reference names, by file
    for node in expected["nodes"]:
        for member in node.get("members") or []:
            if "::" in member:
                path, _, symbol = member.partition("::")
                holders[path].add(_key(node["name"]))
                known[path].add(symbol)
    split = {path for path, nodes in holders.items() if len(nodes) > 1}
    lasts = Counter(
        m.rsplit("/", 1)[-1]
        for m in {m for n in expected["nodes"] for m in n.get("members") or [] if m.startswith("store:")}
    )

    def one(member: str) -> set[str]:
        if member.startswith("store:"):
            last = member.rsplit("/", 1)[-1]
            return {"store:" + last if lasts[last] == 1 else member}
        path, _, symbol = member.partition("::")
        path = path.strip().removeprefix("./").strip("/")
        # Daodan names a nested function after the ones that hold it (`create_app.login`), a reference may write `login`.
        parts = symbol.split(".")
        symbol = next((s for i in range(len(parts)) if (s := ".".join(parts[i:])) in known[path]), symbol)
        if path in snapshot:
            return {f"{path}::{symbol}" if symbol and path in split else path}
        return set(folders.get("" if path == "." else path, ()))

    def units(node: dict[str, Any]) -> set[str]:
        members = node.get("members") or []
        if node.get("files"):
            named = {m.partition("::")[0] for m in members if "::" in m}
            members = [f for f in node["files"] if not (f in split and f in named)] + [
                m for m in members if "::" in m or m.startswith("store:")
            ]
        return {u for m in members if not m.startswith("module:") for u in one(m)}

    return units, folders


def _alike(proposed: dict[str, Any], reference: dict[str, Any], have: set[str], want: set[str]) -> float:
    if reference.get("registry") or proposed.get("registry"):
        return 1.0 if proposed.get("registry") == reference.get("registry") else 0.0
    if reference.get("position", "internal") == "internal" and not 0.5 <= len(have) / max(len(want), 1) <= 2:
        return 0.0
    return _likeness(
        {"files": have, "position": proposed.get("position", "internal"), "type": proposed.get("type")},
        {"files": want, "position": reference.get("position", "internal"), "type": reference.get("type")},
    )


def _assign(pairs: list[tuple[float, int, int]]) -> dict[int, int]:
    match: dict[int, int] = {}
    taken: set[int] = set()
    for _, first, second in sorted(pairs, key=lambda p: (-p[0], p[1], p[2])):
        if first not in match and second not in taken:
            match[first] = second
            taken.add(second)
    return match


def _node_match(
    proposed: list[dict[str, Any]],
    expected: list[dict[str, Any]],
    units: Callable[[dict[str, Any]], set[str]],
) -> dict[int, int]:
    have, want = [units(n) for n in proposed], [units(n) for n in expected]
    sharing: dict[str, set[int]] = defaultdict(set)
    for j, found in enumerate(have):
        for unit in found:
            sharing[unit].add(j)
    pairs: list[tuple[float, int, int]] = []
    for i, node in enumerate(expected):
        candidates = {j for u in want[i] for j in sharing[u]} if node.get("position", "internal") == "internal" else range(len(proposed))
        for j in candidates:
            like = _alike(proposed[j], node, have[j], want[i])
            if like > 0:
                pairs.append((like, i, j))
    return _assign(pairs)


def _tree(nodes: list[dict[str, Any]]) -> tuple[list[int], list[int | None], list[int]]:
    index = {_key(n["name"]): i for i, n in enumerate(nodes)}
    depths: list[int] = []
    parents: list[int | None] = []
    lifts: list[int] = []
    for i, _node in enumerate(nodes):
        chain = [i]
        while (up := index.get(_key(nodes[chain[-1]].get("inside")))) is not None and len(chain) <= 20:
            chain.append(up)
        depths.append(len(chain) - 1)
        parents.append(chain[1] if len(chain) > 1 else None)
        lifts.append(chain[-2] if len(chain) > 1 else i)
    return depths, parents, lifts


def _single_folder(found: set[str], folders: dict[str, set[str]]) -> bool:
    if not found or any("::" in u or u.startswith("store:") for u in found):
        return False
    common = os.path.commonprefix([u.split("/")[:-1] for u in found])
    return found == folders.get("/".join(common))


def _standing(flow: dict[str, Any]) -> set[tuple[str, str]]:
    members = {_key(name) for name in flow.get("nodes", ())}
    return {
        (source, target)
        for arrow in flow.get("arrows", ())
        if arrow.get("status") in ("proved", "declared") and arrow.get("fresh") is not False
        and (source := _key(arrow.get("from"))) in members and (target := _key(arrow.get("to"))) in members
    }


def _flow_paths(
    arrows: set[tuple[str, str]], entries: set[str], effects: set[str],
) -> tuple[set[str], set[str], set[str]]:
    forward: dict[str, set[str]] = defaultdict(set)
    backward: dict[str, set[str]] = defaultdict(set)
    for source, target in arrows:
        forward[source].add(target)
        backward[target].add(source)
    # Start one hop out. An entry which is its own effect needs a real cycle.
    downstream = reachable((v for entry in entries for v in forward[entry]), forward.__getitem__)
    upstream = reachable((v for effect in effects for v in backward[effect]), backward.__getitem__)
    starts, finishes = entries & upstream, effects & downstream
    return downstream & upstream | starts | finishes, starts, finishes


def _flow_scores(
    proposed: dict[str, Any],
    expected: dict[str, Any],
    match: dict[int, int],
    lifts: list[int],
) -> dict[str, Any]:
    index = {_key(n["name"]): i for i, n in enumerate(expected["nodes"])}
    names = {i: _key(proposed["nodes"][j]["name"]) for i, j in match.items()}
    back = {name: i for i, name in names.items()}
    mapped = {name: names[i] for name, i in index.items() if i in names}
    held = [{mapped[_key(n)] for n in f["nodes"] if _key(n) in mapped} for f in expected["flows"]]
    holds = [{_key(n) for n in f.get("nodes", ())} for f in proposed.get("flows", ())]
    pairs = [
        (len(h & mine) / len(flow["nodes"]), i, j)
        for i, (flow, h) in enumerate(zip(expected["flows"], held))
        for j, mine in enumerate(holds)
        if flow.get("nodes") and len(h & mine) * 3 >= len(flow["nodes"]) * 2 and len(h & mine) * 2 >= len(mine) > 0
    ]
    shape = _assign(pairs)
    standing = [_standing(f) for f in proposed.get("flows", ())]
    writes = [{_key(a["to"]) for a in f.get("arrows", ()) if a.get("kind") == "scrive"}
              for f in expected["flows"]]
    directed = set()
    proved_writes = set()
    paths: dict[tuple[int, int], dict[str, set[str]]] = {}
    candidates: list[tuple[float, int, int]] = []
    for _, i, j in pairs:
        flow = expected["flows"][i]
        endpoints = [
            {mapped[_key(item["node"])] for item in flow.get(field, ()) if _key(item["node"]) in mapped}
            for field in ("entries", "effects")
        ]
        arrows = standing[j]
        connected, starts, finishes = _flow_paths(arrows, *endpoints)
        matched = len(held[i] & connected)
        if starts and finishes and matched * 3 >= len(flow["nodes"]) * 2:
            directed.add((i, j))
            targets = finishes & {mapped[n] for n in writes[i] if n in mapped}
            if any(a.get("status") == "proved" and a.get("fresh") is not False
                   and "scrive" in a.get("asserts", ()) and a.get("via")
                   and _key(a["from"]) in connected and _key(a["to"]) in targets
                   for a in proposed["flows"][j].get("arrows", ())):
                proved_writes.add((i, j))
        # A reference may omit returns or include off-path inputs. Require its entire directed
        # structure in that case. Never add those branches to the reached entries or effects.
        complete = (len(held[i] & holds[j]) == len(flow["nodes"]) and flow.get("arrows")
                    and all((mapped.get(_key(a["from"])), mapped.get(_key(a["to"]))) in arrows
                            for a in flow["arrows"]))
        if not complete and (i, j) not in directed:
            continue
        candidates.append((1.0 if complete else matched / len(flow["nodes"]), i, j))
        paths[i, j] = {"entries": starts, "effects": finishes}
    found = _assign(candidates)
    structure_only = [expected["flows"][i]["name"] for i in sorted(found) if (i, found[i]) not in directed]
    with_write = {i for i, targets in enumerate(writes) if targets}
    by_type: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    ends = {"entries": [0, 0], "effects": [0, 0]}
    for i, flow in enumerate(expected["flows"]):
        for kind in flow.get("types") or []:
            by_type[kind][0] += int(i in found and kind in proposed["flows"][found[i]].get("types", ()))
            by_type[kind][1] += 1
        for end, count in ends.items():
            for item in flow.get(end) or []:
                at = mapped.get(_key(item.get("node")))
                count[0] += int(i in found and at in paths[i, found[i]][end])
                count[1] += 1
    raised = [{lifts[back[n]] for n in mine if n in back} for mine in holds]
    best = [
        max(
            (_jaccard({lifts[index[_key(n)]] for n in f["nodes"] if _key(n) in index}, r) for r in raised),
            default=0.0,
        )
        for f in expected["flows"]
    ]
    correct_types = sum(
        len(set(expected["flows"][i].get("types", ())) & set(proposed["flows"][j].get("types", ())))
        for i, j in found.items()
    )
    proposed_types = sum(len(set(flow.get("types", ()))) for flow in proposed.get("flows", ()))
    return {
        "flows": {
            "found": len(found),
            "of": len(expected["flows"]),
            "found_names": [expected["flows"][i]["name"] for i in sorted(found)],
            "structure_only": structure_only,
            "with_write": _count(len(with_write & found.keys()), len(with_write)),
            "without_write": _count(len(found.keys() - with_write), len(writes) - len(with_write)),
            "proved_store_writes": [expected["flows"][i]["name"] for i in sorted(found)
                                    if (i, found[i]) in proved_writes],
            "missing": [f["name"] for i, f in enumerate(expected["flows"]) if i not in found],
            "by_type": {k: _count(*v) for k, v in sorted(by_type.items())},
        },
        "flows_by_nodes": _count(len(shape), len(expected["flows"])),
        "flows_by_path": _count(len(found) - len(structure_only), len(expected["flows"])),
        "flow_type_precision": {**_count(correct_types, proposed_types), "share": _share(correct_types, proposed_types)},
        "flows_depth_1": {"share": _share(sum(best), len(best)) if best else 0.0, "of": len(best)},
        **{end: _count(*count) for end, count in ends.items()},
    }


def _reached(
    mine: list[dict[str, Any]],
    nodes: list[dict[str, Any]],
    match: dict[int, int],
    units: Callable[[dict[str, Any]], set[str]],
    depths: list[int],
    parents: list[int | None],
    counted: list[int],
) -> dict[str, int]:
    want = [units(n) for n in nodes]
    inner = [i for i, n in enumerate(nodes) if n.get("position", "internal") == "internal"]
    named = {
        _key(name): i
        for i in sorted(set(range(len(nodes))) - set(inner), reverse=True)
        for name in (nodes[i]["name"], nodes[i].get("registry"))
        if name
    }
    pointed: set[int | None] = set(match)
    for j, node in enumerate(mine):
        if j in match.values():
            continue
        if node.get("position", "internal") != "internal":
            pointed.add(named.get(_key(node["name"])))
            continue
        have = units(node)
        holders = [i for i in inner if len(have & want[i]) * 2 > len(have)]
        if holders:
            pointed.add(max(holders, key=lambda i: (depths[i], -len(want[i]), -i)))
    above: set[int] = set()
    for i in pointed - {None}:
        cur = i
        while cur is not None and cur not in above:
            above.add(cur)
            cur = parents[cur]
    top = [i for i in counted if depths[i] <= 1]
    return _count(sum(i in above for i in top), len(top))


def score_system(proposed: dict[str, Any], expected: dict[str, Any], files: list[str]) -> dict[str, Any]:
    """Score a blind `system_map.load` dict against `examples/<case>/system.json` over snapshot `files`."""
    units, folders = _units(expected, files)
    nodes, mine = expected["nodes"], proposed.get("nodes", [])
    match = _node_match(mine, nodes, units)
    depths, parents, lifts = _tree(nodes)
    apart = [i for i, n in enumerate(nodes) if n.get("position", "internal") != "internal" and not n.get("registry")]
    counted = [i for i in range(len(nodes)) if i not in set(apart)]
    by_depth: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    by_type: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for i in counted:
        depth_bucket = "0-1" if depths[i] <= 1 else "2" if depths[i] == 2 else "3+"
        for bucket in (by_depth[depth_bucket], by_type[nodes[i]["type"]]):
            bucket[0] += int(i in match)
            bucket[1] += 1
    same = sum(mine[j].get("type") == nodes[i].get("type") for i, j in match.items())
    with_parent = [i for i, p in enumerate(parents) if p is not None]
    both = [i for i in with_parent if i in match and parents[i] in match]
    kept = sum(_key(mine[match[i]].get("inside")) == _key(mine[match[parents[i]]]["name"]) for i in both)
    services = [(nodes[i], mine[j]) for i, j in match.items() if nodes[i].get("family")]
    return {
        "nodes": {
            "found": sum(i in match for i in counted),
            "of": len(counted),
            "by_depth": {k: _count(*by_depth[k]) for k in ("0-1", "2", "3+")},
            "by_type": {k: _count(*v) for k, v in sorted(by_type.items())},
            "missing": [nodes[i]["name"] for i in counted if i not in match],
        },
        "apart": _count(sum(i in match for i in apart), len(apart)),
        "precision": {"found": len(match), "of": len(mine), "share": _share(len(match), len(mine))},
        "single_folder": _share(sum(_single_folder(units(n), folders) for n in mine), len(mine)),
        "type": {"same": same, "of": len(match), "share": _share(same, len(match))},
        "inside": {"kept": kept, "of_found": len(both), "of": len(with_parent), "share": _share(kept, len(both))},
        "services": {
            "of": len(services),
            "family": sum(m.get("family") == n["family"] for n, m in services),
            **{field: sum(bool(m.get(field)) for _, m in services) for field in ("role", "mode")},
        },
        **_flow_scores(proposed, expected, match, lifts),
        "arrows": _arrows(proposed),
        "reach": _reached(mine, nodes, match, units, depths, parents, counted),
    }


def score_run(run: dict, expected: dict) -> dict:
    """Re-score the recorded sessions together, with the same snapshot and independent edge judgements."""
    if run["source"]["commit"] != expected["commit"] or not run.get("files"):
        raise ValueError("the reference needs the same source commit and the captured file list")
    results = {}
    for session in run["models"]:
        profile = session["model"]
        if profile in results:
            raise ValueError(f"duplicate profile: {profile}")
        if any(not session.get(step) or session[step].get("timed_out")
               or (session[step].get("last_answer") or {}).get("state", "done") != "done"
               or session[step].get("state") not in allowed
               for step, allowed in (("links", {"done"}), ("mapped", {"done", "incomplete"}))):
            results[profile] = {"gap": "missing or interrupted session"}
            continue
        score = score_system(session["map"], expected, run["files"])
        score["map_state"] = session["mapped"]["state"]
        score["model_edges"] = None
        if session.get("model_edges") is not None:
            totals = {"correct": 0, "wrong": 0, "pending": 0}
            for edge in session["model_edges"]:
                verdict = edge.get("verdict")
                citation = edge.get("citation")
                judged = verdict in ("correct", "wrong") and isinstance(citation, str) and citation.strip()
                totals[verdict if judged else "pending"] += 1
            score["model_edges"] = totals
        results[profile] = score
    return results


def compare(first: tuple[dict, dict], second: tuple[dict, dict]) -> dict:
    """Pool flow counts by profile. Each project must independently meet the decision rule."""
    projects = {}
    for run, reference in (first, second):
        case = reference["case"]
        if case in projects:
            raise ValueError(f"duplicate project: {case}")
        projects[case] = score_run(run, reference)
    results = {}
    for profile in sorted(set().union(*projects.values())):
        missing = [case for case, scores in projects.items() if "flows" not in scores.get(profile, {})]
        if missing:
            results[profile] = {"gap": missing, "recommendation": "pending"}
            continue
        scores = [project[profile] for project in projects.values()]
        flows = [s["flows"] for s in scores]

        def total(rows):
            return _count(sum(row["found"] for row in rows), sum(row["of"] for row in rows))

        recommendation = "pending"
        if all(s["model_edges"] is not None and not s["model_edges"]["pending"] for s in scores):
            meets = all(s["nodes"]["found"] * 2 >= s["nodes"]["of"]
                        and s["precision"]["found"] * 3 >= 2 * s["precision"]["of"]
                        and s["flows"]["proved_store_writes"] and not s["model_edges"]["wrong"] for s in scores)
            recommendation = "profile" if meets else "on_demand"
        results[profile] = {
            "flows": {**total(flows), "with_write": total([f["with_write"] for f in flows]),
                      "without_write": total([f["without_write"] for f in flows])},
            "map_states": {case: project[profile]["map_state"] for case, project in projects.items()},
            "recommendation": recommendation,
        }
    return results


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) == 5 and args[0] == "--compare":
        one, ref_one, two, ref_two = (json.loads(Path(arg).read_text(encoding="utf-8")) for arg in args[1:])
        print(json.dumps(compare((one, ref_one), (two, ref_two)), indent=2, ensure_ascii=False))
        return 0
    if len(args) != 3:
        sys.stderr.write("Usage: python score_blind.py MAP.json EXPECTED_SYSTEM.json FILES.txt\n"
                         "       python score_blind.py --run RESULT.json EXPECTED_SYSTEM.json\n"
                         "       python score_blind.py --compare RUN1.json REF1.json RUN2.json REF2.json\n")
        return 2
    if args[0] == "--run":
        run, expected = (json.loads(Path(arg).read_text(encoding="utf-8")) for arg in args[1:])
        print(json.dumps(score_run(run, expected), indent=2, ensure_ascii=False))
        return 0
    proposed = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    expected = json.loads(Path(args[1]).read_text(encoding="utf-8"))
    files = [line.strip().replace("\\", "/") for line in Path(args[2]).read_text(encoding="utf-8").splitlines() if line.strip()]
    sys.stdout.write(json.dumps(score_system(proposed, expected, files), indent=2, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
