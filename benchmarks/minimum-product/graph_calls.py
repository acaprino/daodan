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
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "tests")]

from calls import labelled_site  # noqa: E402
from inventory import git, pinned_checkout, put  # noqa: E402
from daodan.core import code_graph, edge_store, edge_view, engine_pass, flows, node_model, semantic_store, snapshot  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402
from test_codebase_map_edge_view import end, write_answers  # noqa: E402

RECORDED = HERE / "results" / "native-edited.jsonl"


def place(location):
    path, line = location.rsplit(":", 1)
    return path, int(line)


def declared(store, call):
    """The declarations a labelled call can name, by location. Go keeps the receiver in the name."""
    return {f"{path}:{line}": (identity, name) for identity, path, name, line in
            store.connection.execute("SELECT id,file,name,l0 FROM sem_declarations WHERE kind IN ('function','method')")
            if name.rpartition(".")[2] == call["call"]}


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
                       "generators": edge_view.generators(edge)} for edge in edges],
            "open": [{"reason": gap["reason"], "status": node_model.step_status(gap), "candidates": gap.get("candidates", []),
                      "generators": edge_view.generators(gap)} for gap in links["undecided"]
                     if gap["site"] == site and gap["reason"].startswith(f"call to {call['call']}:")]}, nodes, ref, links


def simulated_run(manifest, call, ref, chosen):
    """One destination of a site as a run would record it. A control of the graph, never an observation."""
    with code_graph.Snapshot(manifest) as snap:
        target, _ = declared(snap.store, call)[chosen]
        row = {"reference_id": ref["id"], "file": ref["file"], "language": call["language"], "kind": "call",
               "caller": ref["caller"], "l0": ref["span"][0], "c0": ref["span"][1], "verdict": "project-callable",
               "symbol": target, "target_id": target, "resolver": "simulated", "confidence": edge_store.OBSERVED,
               "payload": {"chain": []}}
        code_graph.write_observed(snap, edge_store.default_edge_store(manifest), call["language"], [row],
                                  {"resolver": "simulated"})


def measure(record, directory):
    case, commit = record["case"], record["commit"]
    checkout = pinned_checkout(directory, case, commit)
    files = {place(location)[0] for call in record["calls"] for location in
             (f"{call['file']}:1", *call["candidates"], *([call["target"]] if call["target"] else []))}
    with tempfile.TemporaryDirectory() as work:
        root = Path(work) / "source"
        for path in sorted(files):
            put(root, path, b"\n" * (path in record["edits"]) + git(checkout, "show", f"{commit}:{path}"))
        manifest = Path(work) / "run" / "manifest.sqlite"
        manifest.parent.mkdir()
        snapshot.read_project(root, manifest)
        for call in record["calls"]:
            row = {key: call[key] for key in ("case", "commit", "language", "scenario", "file", "line", "call")}
            replay(manifest, call)
            graph, nodes, ref, _ = in_the_graph(manifest, call)
            kept = {node for item in graph["open"] for node in item["candidates"]}
            row["static"] = {key: call.get(key) for key in ("target", "candidates", "resolver", "confidence", "implementation_gap")}
            row.update(observation=None, graph=graph,
                       lost=[c for c in call["candidates"] if nodes.get(c) not in kept]
                       + [t for t in [call["target"]] if t and nodes.get(t) not in {e["to"] for e in graph["edges"]}],
                       unsupported=[e["to"] for e in graph["edges"] if e["to"] != nodes.get(call["target"])])
            if call["candidates"]:
                chosen, *others = call["candidates"]
                simulated_run(manifest, call, ref, chosen)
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
    parser.add_argument("--whole", action="store_true", help="the links of each whole checkout, from source alone")
    parser.add_argument("--case", action="append", help="only this case; repeat it for several")
    args = parser.parse_args()
    args.checkouts.mkdir(exist_ok=True, parents=True)
    # The saved answers stand for an analyzer that is not in this environment.
    with patch.object(engine_pass, "superseded_languages", lambda *a, **k: set()):
        for record in map(json.loads, RECORDED.read_bytes().splitlines()):
            if args.case is None or record["case"] in args.case:
                for result in (whole if args.whole else measure)(record, args.checkouts):
                    print(json.dumps(result), flush=True)
