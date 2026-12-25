"""D08.2. Put the 20 labelled calls through the graph: each recorded W2 answer beside the links Daodan keeps of it.
Read the pinned files from Git and replay the saved answers. Never launch an analyzer or a project."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]), str(HERE.parents[1] / "tests")]

from calls import labelled_site  # noqa: E402
from _meter import git, pinned_checkout, put  # noqa: E402
from edited_calls import shifted  # noqa: E402
from daodan.core import code_graph, edge_store, edge_view, engine_pass, flows, node_model, semantic_store, snapshot  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402
from edge_view_helpers import end, write_answers  # noqa: E402

RECORDED = HERE / "results" / "native-edited.jsonl"
OBSERVATIONS = RECORDED.with_name("observed-calls.jsonl")


def place(location):
    path, line = location.rsplit(":", 1)
    return path, int(line)


def declared(store, call):
    """The declarations a labelled call can name, by location. Handles Go (`T.M`) and C++ (`T::M`) qualifiers."""
    callee = call["call"]
    return {
        f"{path}:{line}": (identity, name)
        for identity, path, name, line in
        store.connection.execute("SELECT id,file,name,l0 FROM sem_declarations WHERE kind IN ('function','method')")
        if name == callee or name.endswith("." + callee) or name.endswith("::" + callee)
    }


def replay(manifest, call):
    """Write one saved answer as an analyzer's. The record keeps locations: a set with no target gives several ends,
    none chosen."""
    with code_graph.Snapshot(manifest) as snap:
        names = {location: name for location, (_, name) in declared(snap.store, call).items()}
        [first] = [span[0] for _, rel, kind, _, _, span, parts, _ in snap.references(call["language"])
                   if kind == "call" and labelled_site(call, rel, span, parts)]
    chain = ("implementation",) if call["target"] else ()
    ends = [(call["target"], ())] if call["target"] else []
    write_answers(manifest, edge_store.default_edge_store(manifest), {(call["file"], first, call["call"]): [
        end(place(location)[0], names[location], place(location)[1], *how)
        for location, how in (*ends, *((candidate, chain) for candidate in call["candidates"]))]},
        "w2-recorded", (call["language"],))


def in_the_graph(manifest, call):
    """The links and the open destination the graph keeps at one site, and what they are read from."""
    links = flows.link_facts(manifest, [])
    with open_snapshot(manifest) as store, semantic_store.semantic_reader(store) as db:
        view = edge_view.load_edge_view(store)
        [ref] = [ref for ref in view["references"] if ref["kind"] == "call"
                 and labelled_site(call, ref["file"], ref["span"], ref["parts"])]
        node = flows.Facts(store, db, view).node
        nodes = {location: node(identity) for location, (identity, _) in declared(store, call).items()}
    site = f"{ref['file']}:{ref['span'][0]}"
    edges = [edge for edge in links["edges"] if edge["site"] == site and edge["to"] in nodes.values()]
    return {"edges": [{"to": edge["to"], "origin": edge["origin"], "status": node_model.step_status(edge),
                       "generators": edge_view.generators(edge), **({"conflict": True} if edge.get("conflict") else {})}
                      for edge in edges],
            "open": [{"reason": gap["reason"], "status": node_model.step_status(gap), "candidates": gap.get("candidates", []),
                      "generators": edge_view.generators(gap)} for gap in links["undecided"]
                     if gap["site"] == site and gap["reason"].startswith(f"call to {call['call']}:")]}, nodes, ref, links


def write_run(manifest, call, ref, traces):
    """Keep all observed destinations of one reference together. An external event creates no project edge."""
    with code_graph.Snapshot(manifest) as snap:
        names = declared(snap.store, call)
        position = snap.callee(ref["file"], ref["span"], ref["parts"])
        rows = {}
        for trace in traces:
            if "line" in trace and position != (trace["line"], trace["column"]):
                raise ValueError("event does not identify this callee")
            for chosen in trace["targets"]:
                target, _ = names[chosen]
                rows[target] = {"reference_id": ref["id"], "file": ref["file"], "language": call["language"],
                                "kind": "call", "caller": ref["caller"], "l0": ref["span"][0], "c0": ref["span"][1],
                                "verdict": "project-callable", "symbol": target, "target_id": target,
                                "resolver": trace["observer"], "confidence": edge_store.OBSERVED, "payload": {"chain": []}}
        if rows:
            code_graph.write_observed(snap, edge_store.default_edge_store(manifest), call["language"], list(rows.values()),
                                      {"resolver": traces[0]["observer"]})
        return {identity: location for location, (identity, _) in names.items()}


def recorded_site(panel, call):
    if panel["case"] != call["case"] or panel["commit"] != call["commit"]:
        raise ValueError("wrong project or commit")
    [site] = [row for row in panel["calls"] if row["scenario"] == call["scenario"]]
    if any(site[k] != call[k] for k in ("language", "file", "line", "call")):
        raise ValueError("recorded site has moved")
    if panel["state"] != "ran" and site["traces"]:
        raise ValueError("observations without a run")
    for trace in site["traces"]:
        if trace["events"] <= 0 or trace["line"] != int(call["line"]) or trace["column"] < 0:
            raise ValueError("missing event or position")
    return site


def measure(record, directory, panel=None):
    case, commit = record["case"], record["commit"]
    checkout = pinned_checkout(directory, case, commit)
    calls = shifted(record["calls"], -1) if panel else record["calls"]
    files = {place(location)[0] for call in calls for location in
             (f"{call['file']}:1", *call["candidates"], *([call["target"]] if call["target"] else []))}
    sites = {}
    if panel:
        if set(record["edits"]) != {call["file"] for call in calls}:
            raise ValueError("unexpected set of edited files")
        sites = {call["scenario"]: recorded_site(panel, call) for call in calls}
        files.update(place(target)[0] for site in sites.values() for trace in site["traces"]
                     for target in trace["targets"])
    with tempfile.TemporaryDirectory() as work:
        root = Path(work) / "source"
        for path in sorted(files):
            original = git(checkout, "show", f"{commit}:{path}")
            edited = b"\n" + original if path in record["edits"] else original
            if panel and path in record["edits"] and hashlib.sha256(edited).hexdigest() != record["edits"][path]:
                raise ValueError(f"{case}: unexpected edit to {path}")
            put(root, path, original if panel else edited)
        manifest = Path(work) / "run" / "manifest.sqlite"
        manifest.parent.mkdir()
        snapshot.read_project(root, manifest)
        for call in calls:
            row = {key: call[key] for key in ("case", "commit", "language", "scenario", "file", "line", "call")}
            replay(manifest, call)
            graph, nodes, ref, _ = in_the_graph(manifest, call)
            kept = {node for item in graph["open"] for node in item["candidates"]}
            row["static"] = {key: call.get(key) for key in ("target", "candidates", "resolver", "confidence", "implementation_gap")}
            row.update(observation=None, graph=graph,
                       lost=[c for c in call["candidates"] if nodes.get(c) not in kept]
                       + [t for t in [call["target"]] if t and nodes.get(t) not in {e["to"] for e in graph["edges"]}],
                       unsupported=[e["to"] for e in graph["edges"] if e["to"] != nodes.get(call["target"])])
            if panel:
                site = sites[call["scenario"]]
                by_id = write_run(manifest, call, ref, site["traces"])
                after, _, new_ref, _ = in_the_graph(manifest, call)
                kept = sorted({by_id[end["target_id"]] for end in new_ref.get("observations", [])})
                row["observation"] = {"run": panel["run"], "result": site["result"], "locations": kept,
                                      "edges": [e for e in after["edges"] if "run" in e["generators"]],
                                      "static_kept": [e for e in after["edges"] if "analysis" in e["generators"]]
                                      == graph["edges"],
                                      "open_unchanged": after["open"] == graph["open"]}
            elif call["candidates"]:
                chosen, *others = call["candidates"]
                write_run(manifest, call, ref, [{"targets": [chosen], "observer": "simulated"}])
                after, _, _, links = in_the_graph(manifest, call)
                caller = next(edge["from"] for edge in links["edges"] if edge["origin"] == "osservato")
                reached = set(flows.trace(links, caller, "from")["nodes"]) - {caller, nodes[chosen]}
                row["simulated"] = {"chosen": chosen, "added": [e for e in after["edges"] if e not in graph["edges"]],
                                    "open_unchanged": after["open"] == graph["open"],
                                    "entered": [c for c in others if nodes[c] in reached]}
            yield row


def whole(record, directory):
    """The links of a whole pinned checkout from its source alone. Two revisions of Daodan can be compared on them."""
    case, commit = record["case"], record["commit"]
    with tempfile.TemporaryDirectory() as work:
        manifest = Path(work) / "manifest.sqlite"
        snapshot.read_project(pinned_checkout(directory, case, commit), manifest)
        links = flows.link_facts(manifest, [])
    kept = {key: links[key] for key in ("edges", "entries", "gaps", "routes", "stores", "external")}
    yield {"case": case, "commit": commit, "edges": len(links["edges"]), "open": len(links["undecided"]),
           "sha256": hashlib.sha256(json.dumps(kept, sort_keys=True).encode()).hexdigest()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkouts", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--whole", action="store_true", help="the links of each whole checkout, from source alone")
    mode.add_argument("--observed", action="store_true", help="compare the W3 traces at the original revision")
    parser.add_argument("--case", action="append", help="only this case; repeat it for several")
    args = parser.parse_args()
    args.checkouts.mkdir(exist_ok=True, parents=True)
    panels = {row["case"]: row for row in map(json.loads, OBSERVATIONS.read_bytes().splitlines())} if args.observed else {}
    # The saved answers stand for an analyzer that is not in this environment.
    with patch.object(engine_pass, "superseded_languages", lambda *a, **k: set()):
        for record in map(json.loads, RECORDED.read_bytes().splitlines()):
            if args.case is None or record["case"] in args.case:
                rows = whole(record, args.checkouts) if args.whole else measure(
                    record, args.checkouts, panels[record["case"]] if args.observed else None)
                for result in rows:
                    print(json.dumps(result), flush=True)
