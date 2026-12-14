"""The Python launchers that open a window: the desktop surface of a start no file puts on a surface.

A start of the pre-map's `python-build` (a program of `[project.scripts]`, `[tool.poetry.scripts]` or setup.cfg and
setup()'s `console_scripts`) is on the `desktop` surface when the module of its program (`module:attr`), or a package
its import runs first, reaches a file that imports a toolkit the registry puts on that surface (`stack_recognition.imports`,
the stack-analyser's signs of this inventory) through what importing a file runs. That is read from `link_calls`' graph
of Python (scip-python, which resolves each import with Pyright in the project's environment): an import runs when the
module is imported if its occurrence has no enclosing definition (`code_graph.build`'s edge from the module node,
the row's `from`), never inside a function, a method or a class body; the module it names leads to its file, and to its
packages' `__init__.py`, which the import runs first (the language reference, 5.2.1). An import under
`if TYPE_CHECKING:` or `if __name__ == "__main__":` counts as run, so the surface found there can be wrong. `reaches`
holds the chain of files from the module, the toolkit, the import and its line: a surface found, never one a file
states, so `ui.json`'s targets for its folder still hold over it (`dynamic.app.stated`).

With no edge store of this snapshot holding Python (`link_calls` did not run, as without a container), or no stack
record of this inventory, every start stays as the pre-map wrote it. It runs nothing of the project. Evaluated and not
used: the snapshot's own import resolution (`sem_modules`), a second resolver beside Pyright's that misses `sys.path`
and takes an attribute `from pkg import name` for a submodule; `modulefinder`, another; `python -X importtime` or the
call recorder, which run the program (they say what a start did, at the dynamic step). No process, so no CPU or memory
of its own; a launcher is no dependency, so the dependency check does not change.
"""
from __future__ import annotations

from importlib import metadata

from daodan.core import graph_algorithms


def _module(symbol: str | None) -> str | None:
    """The module a SCIP symbol of scip-python names (`` `a.b`/__init__: ``), None for any other symbol."""
    from daodan.core import code_graph
    parts = code_graph.split_symbol(symbol or "")
    items = code_graph.descriptors(parts[4]) if parts else []
    return items[0][0] if [suffix for _name, suffix in items] == ["namespace", "meta"] else None


def _at_import(manifest, store) -> dict[str, dict[str, set]] | None:
    """What importing each Python file runs: the modules its imports outside a definition name, by file, as
    `{"project": names, "external": names}`; None without `link_calls`' Python graph of this snapshot."""
    from daodan.core import edge_store
    edges, binding, _why = edge_store.read_edge_store(edge_store.default_edge_store(manifest), store)
    if edges is None or "python" not in ((binding or {}).get("languages") or {}):
        return None
    found: dict[str, dict[str, set]] = {}
    for edge in edges:
        name = _module(edge.get("symbol")) if edge.get("language") == "python" else None
        if name is None or (edge.get("payload") or {}).get("from") != edge["file"]:
            continue
        held = found.setdefault(edge["file"], {"project": set(), "external": set()})
        held["external" if edge["verdict"] == "external" else "project"].add(name)
    return found


def _files(store, unit: dict, name: str) -> list[str]:
    """The files importing module `name` runs: each of its packages' `__init__.py`, then its own."""
    from daodan.core.entry_points.flow_entries import _python_paths
    parts = name.split(".")
    if not all(part.isidentifier() for part in parts):
        return []
    return [path for count in range(1, len(parts) + 1) for path in _python_paths(unit, parts[:count])
            if store.has_file(path)]


def _toolkit(found, imported: set[str]) -> list[dict]:
    """The signs of `found` whose toolkit is one of the modules `imported`, by name (`a` for `a.b`, `a.b` for `a`)."""
    return [one for one in found if any(name == one.get("import") or name.startswith(f"{one.get('import')}.")
                                        or str(one.get("import")).startswith(f"{name}.") for name in imported)]


def _reaches(store, unit: dict, target, runs: dict, signs: dict) -> dict | None:
    """The nearest file holding a toolkit of `signs` that the module of `target` (`module:attr`) imports, itself or
    through the files it imports, at import (`runs`), by breadth-first search: its chain from the module, toolkit,
    import and line; None if none."""
    match = metadata.EntryPoint.pattern.match(target) if isinstance(target, str) else None
    if match is None:  # Poetry's table form names no module
        return None
    found = graph_algorithms.breadth_first_search(_files(store, unit, match["module"]), lambda file: sorted({
        path for name in (runs.get(file) or {}).get("project", ()) for path in _files(store, unit, name)}))
    for file in found:  # in the order of discovery: the nearest first
        hit = _toolkit(signs.get(file, ()), (runs.get(file) or {}).get("external", set()))
        if hit:
            chain = [file]
            while (parent := found[chain[-1]][1]) is not None:
                chain.append(parent)
            return {"chain": chain[::-1], **hit[0]}
    return None


def desktop(manifest, record: dict) -> dict:
    """`record` with each of its pre-map's Python starts that `_reaches` a desktop toolkit on the `desktop` surface."""
    from daodan.core import stack_recognition
    from daodan.core.snapshot_store import inventory_digest, open_snapshot
    units = {unit["root"]: unit for unit in record.get("units", ()) if unit.get("kind") == "python-project"}

    def program(start: dict):
        """The target of the entry point `start` runs, when the pre-map read it from a manifest's scripts."""
        config = (units.get(start.get("root")) or {}).get("config") or {}
        name = start.get("runner")
        if start.get("surface") or (config.get("declared_in") or {}).get(name) != start.get("declared_in"):
            return None
        return (config.get("entry_points") or {}).get("scripts", {}).get(name)

    if not any(program(start) for start in record.get("starts", ())):
        return record
    with open_snapshot(manifest) as store:
        signs = stack_recognition.imports(manifest, inventory_digest(store), "desktop")
        runs = _at_import(manifest, store) if signs else None
        if not runs:
            return record
        starts = []
        for start in record["starts"]:
            target = program(start)
            reach = target and _reaches(store, units[start["root"]], target, runs, signs)
            starts.append({**start, "surface": "desktop", "reaches": reach} if reach else start)
    return {**record, "starts": starts}
