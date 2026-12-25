"""Count reference flows with off-path reads. References give directions, never proof of a link."""
import json
from pathlib import Path

from daodan.core.graph_algorithms import reachable


def read_sources(flow):
    entries, effects = ({row["node"] for row in flow[field]} for field in ("entries", "effects"))
    if entries & effects:
        return set()
    forward = {node: set() for node in flow["nodes"]}
    backward = {node: set() for node in flow["nodes"]}
    for edge in flow["arrows"]:
        forward[edge["from"]].add(edge["to"])
        backward[edge["to"]].add(edge["from"])
    paths = reachable(entries, forward.__getitem__) & reachable(effects, backward.__getitem__)
    outside = forward.keys() - paths
    if not outside or outside & (entries | effects):
        return set()
    if any(backward[node] or not forward[node] for node in outside):
        return set()
    if any(e["kind"] != "legge" for e in flow["arrows"] if e["from"] in outside):
        return set()
    connected = reachable([next(iter(entries))], lambda n: (forward[n] | backward[n]) & paths)
    return outside if connected == paths else set()


def measure():
    cases, with_store = [], []
    for path in sorted((Path(__file__).resolve().parents[2] / "examples").glob("*/system.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        stores = {n["name"] for n in data["nodes"] if any(m.startswith("store:") for m in n.get("members", []))}
        for flow in data["flows"]:
            sources = read_sources(flow)
            if sources:
                cases.append(data["case"])
                if sources <= stores:
                    with_store.append(data["case"])
    for label, rows in (("Reads", cases), ("All sources name stores", with_store)):
        print(f"{label}: {len(rows)} flows in {len(set(rows))} projects")


if __name__ == "__main__":
    measure()
