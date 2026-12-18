"""In the corpus VM, measure the static graph before the presses and join their calls afterwards."""
from collections import Counter
from pathlib import Path

from daodan.core import code_graph, edge_view, entries, flows, semantic_store
from daodan.core.entry_points import desktop
from daodan.core.languages import _treesitter
from daodan.core.snapshot_store import inventory_digest, open_snapshot


def review_sites(manifest: Path, sites: list[dict]) -> list:
    """Reopen recorded argument sites in order. A bound signal's SCIP connect symbol omits its receiver."""
    out = []
    with open_snapshot(manifest) as store, semantic_store.semantic_reader(store) as db:
        facts = flows.Facts(store, db)
        previous = None
        for site in sites:
            file, _, line = site["site"].rpartition(":")
            if file != previous:
                if not store.has_file(file):
                    raise ValueError(f"unlisted source: {file}")
                tree = facts.tree(file)
                if isinstance(tree, str):
                    raise ValueError(f"{file}: {tree or 'source changed'}")
                calls = {}
                for call in _treesitter.nodes_of_types("python", tree.root, ("call",)):
                    calls.setdefault(entries._at(call), []).append(call)
                previous = file
            matches = []
            candidates = calls.get((int(line), site["column"]), ())
            for call in candidates:
                function = call.child_by_field_name("function")
                if len(candidates) > 1:
                    # A chain can start two calls at one position. Require the exact indexed callee.
                    symbol = code_graph.split_symbol(site["callee"])
                    names = code_graph.descriptors(symbol[4]) if symbol else []
                    leaf = function.child_by_field_name("attribute") or function
                    if not names or entries._text(tree.source, leaf) != names[-1][0]:
                        continue
                literal = None
                for index, (keyword, node) in enumerate(entries._arguments(call, tree.source)):
                    if (keyword or index) == site["argument"]:
                        matches.append([entries._text(tree.source, function), entries._text(tree.source, node), literal])
                    if keyword is None and node.type == "string":
                        literal = entries._literal(node, tree.source, "python")
            if len(matches) != 1:
                raise ValueError(f"expected one argument at {site['site']}:{site['column']}, got {len(matches)}")
            out.append(matches[0])
    return out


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
        known = desktop.signs(manifest, inventory_digest(store))
        sites, doubt = [], Counter()
        calls = 0
        for file, refs in facts.uses.items():
            selected = [(ref, tech) for ref in refs if (tech := desktop.toolkit(ref, known))]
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
                    written = node.type == "lambda"  # still counted: the column of the earlier runs
                    doubt["lambda"] += written
                    if node.type == "call" and partial(facts, file, node):
                        doubt["partial"] += 1
                    elif ident := desktop.target(facts, file, node):
                        sites.append({"tech": tech, "id": ident, "symbol": ident if written else facts.node(ident),
                                      "site": f"{file}:{line}", "column": column,
                                      "argument": keyword or index, "callee": ref["external_symbols"][0]})
                    else:
                        continue
                    possible = True
                if possible and any(key is None and node.type == "string" for key, node in args):
                    doubt["string"] += 1
        return {"calls": calls, "sites": sites, "doubt": dict(doubt),
                "toolkits": sorted({sign["tech"] for sign in known})}
