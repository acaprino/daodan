"""The Python launchers that open a window: the desktop surface of a start no file puts on a surface.

A start of the pre-map's `python-build` (a program of `[project.scripts]`, `[tool.poetry.scripts]` or setup.cfg and
setup()'s `console_scripts`) is on the `desktop` surface when the module of its program (`module:attr`), or a package
its import runs first, reaches through the snapshot's imports (`code_graph.file_dependencies`) a file that imports a
toolkit the registry puts on that surface (`stack_recognition.imports`, the stack-analyser's signs of this inventory).
`reaches` holds the chain of files from the module, the toolkit, the import and its line: a surface found, never one a
file states, so `ui.json`'s no-UI verdict still holds over it (`dynamic.app.plan`). An import inside a function counts
as one at the top, so a command whose package imports a toolkit only for an option is on the desktop too.

It reads the files read (`snapshot.read_project`): on a store that holds only its inventory, or with no stack record of
this inventory, every start stays as the pre-map wrote it. It runs nothing of the project. Evaluated and not used:
`modulefinder`, a second import resolver beside the snapshot's; `python -X importtime` or the call recorder, which run
the program (they say what a start did, at the dynamic step). No process, so no CPU or memory of its own; a launcher is
no dependency, so the dependency check does not change.
"""
from __future__ import annotations

from importlib import metadata

from daodan.core import code_graph, graph_algorithms


def _reaches(store, unit: dict, target, deps: dict, signs: dict) -> dict | None:
    """The nearest file of `signs` the module of `target` (`module:attr`) reaches through `deps`, by breadth-first
    search: its chain from the module, toolkit, import and line; None if none."""
    from daodan.core.entry_points.flow_entries import _python_paths
    match = metadata.EntryPoint.pattern.match(target) if isinstance(target, str) else None
    parts = match["module"].split(".") if match else []  # Poetry's table form names no module
    if not parts or not all(part.isidentifier() for part in parts):
        return None
    # importing a.b runs a/__init__.py first (the language reference, 5.4.2)
    starts = [path for count in range(1, len(parts) + 1) for path in _python_paths(unit, parts[:count])
              if store.has_file(path)]
    found = graph_algorithms.breadth_first_search(starts, lambda file: sorted(deps.get(file, ())))
    hit = next((file for file in found if file in signs), None)  # in the order of discovery: the nearest first
    if hit is None:
        return None
    chain = [hit]
    while (parent := found[chain[-1]][1]) is not None:
        chain.append(parent)
    return {"chain": chain[::-1], **signs[hit][0]}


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
        if store.format != "sqlite" or store.metadata.get("reading") == "not-started":  # no import graph yet
            return record
        signs = stack_recognition.imports(manifest, inventory_digest(store), "desktop")
        if not signs:
            return record
        deps = code_graph.file_dependencies(store.connection)
        starts = []
        for start in record["starts"]:
            target = program(start)
            reach = target and _reaches(store, units[start["root"]], target, deps, signs)
            starts.append({**start, "surface": "desktop", "reaches": reach} if reach else start)
    return {**record, "starts": starts}
