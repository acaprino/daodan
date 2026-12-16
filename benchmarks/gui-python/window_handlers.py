"""In the corpus VM, measure the static graph before the presses and join their calls afterwards."""
from collections import Counter
from pathlib import Path

from daodan.core import code_graph, edge_view, entries, flows, semantic_store, stack_recognition
from daodan.core.languages import _treesitter
from daodan.core.script_discovery import launchers
from daodan.core.snapshot_store import inventory_digest, open_snapshot


def presses(folder: Path, manifest: Path | None = None) -> list[dict]:
    """Every tried press on window:/, with the two ends of each call joined by the product, never by the driver."""
    from daodan.core.dynamic import app, runner
    found = []
    for path in sorted(folder.rglob("explore-*.json")):
        pages = (runner.checked_json(path, app.EXPLORATION) or {}).get("pages", ())
        windows = [page for page in pages if page.get("url") == "window:/"]
        if manifest and windows:
            app._join_control_calls(manifest, windows, "", "python")
        for page in windows:
            for one in page.get("controls") or ():
                if one.get("state") in ("pressed", "failed"):
                    ids = {edge[end] for edge in one.get("joined", ()) for end in ("caller", "callee")}
                    found.append({**{key: one[key] for key in ("role", "name", "state", "action", "reason") if key in one},
                                  "recorded": bool(one.get("server_sites")),
                                  **({"joined": sorted(ids)} if ids else {})})
    return found


def toolkit(ref: dict, signs: list[dict]) -> str | None:
    symbols = ref.get("external_symbols") or ()
    if len(symbols) != 1 or not ref["resolver"].startswith("scip-python@") or edge_view.uncertainty(ref):
        return None
    module = launchers._module(symbols[0], imported=False)
    hits = {sign["tech"] for sign in launchers._toolkit(signs, {module: None})} if module else set()
    return next(iter(hits)) if len(hits) == 1 else None


def target(facts: flows.Facts, file: str, node) -> str | None:
    """Only SCIP's read of the entire argument, including a method's receiver."""
    span = [*entries._at(node), node.end_point[0] + 1, node.end_point[1]]
    for read in facts.reads.get((file, *span[:2]), ()):
        if read["span"] != span or read.get("confidence") != "confirmed" or edge_view.uncertainty(read):
            continue
        if not any(origin.startswith("scip-python@") for origin in read["provenance"]):
            continue
        declaration = facts.declarations.get(read["target_id"])
        if declaration and declaration["kind"] in ("function", "method") and declaration["name"] != "(lambda)":
            return read["target_id"]
    return None


def partial(facts: flows.Facts, file: str, node) -> bool:
    for call in facts.calls_at.get((file, *entries._at(node)), ()):
        for symbol in call.get("external_symbols", ()):
            parts = code_graph.split_symbol(symbol)
            if parts and [name for name, _ in code_graph.descriptors(parts[4])][:2] == ["functools", "partial"]:
                return True
    return False


def measure(manifest: Path) -> dict:
    with open_snapshot(manifest) as store, semantic_store.semantic_reader(store) as db:
        view = edge_view.load_edge_view(store)
        if not view["profile"]["engine_available"]:
            return {"gap": view["gaps"] or ["missing graph"]}
        facts = flows.Facts(store, db, view)
        signs = stack_recognition.imports(manifest, inventory_digest(store), "desktop")
        known = list({(sign["tech"], sign["import"]): sign for group in signs.values() for sign in group}.values())
        sites, doubt = [], Counter()
        calls = 0
        for file, refs in facts.uses.items():
            selected = [(ref, tech) for ref in refs if (tech := toolkit(ref, known))]
            if not selected:
                continue
            tree = facts.tree(file)
            if isinstance(tree, str):
                raise ValueError(f"{file}: {tree or 'source changed'}")
            decorators = {entries._at(node.named_children[0]) for node in
                          _treesitter.nodes_of_types("python", tree.root, ("decorator",)) if node.named_children}
            for ref, tech in selected:
                line, column = ref["span"][:2]
                if (line, column) in decorators:
                    doubt["decorator"] += 1
                if ref["kind"] != "call":
                    continue
                calls += 1
                args = entries._arguments(entries._call(tree.root, ref["span"]), tree.source)
                possible = False
                for index, (keyword, node) in enumerate(args):
                    if node.type == "lambda":
                        doubt["lambda"] += 1
                    elif node.type == "call" and partial(facts, file, node):
                        doubt["partial"] += 1
                    elif ident := target(facts, file, node):
                        sites.append({"tech": tech, "id": ident, "symbol": facts.node(ident),
                                      "site": f"{file}:{line}", "column": column,
                                      "argument": keyword or index, "callee": ref["external_symbols"][0]})
                    else:
                        continue
                    possible = True
                if possible and any(key is None and node.type == "string" for key, node in args):
                    doubt["string"] += 1
        return {"calls": calls, "sites": sites, "doubt": dict(doubt),
                "toolkits": sorted({sign["tech"] for sign in known})}
