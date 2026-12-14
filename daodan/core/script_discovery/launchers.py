"""The Python launchers that open a window: the desktop surface of a start no file puts on a surface.

A start of the pre-map's `python-build` (a program of `[project.scripts]`, `[tool.poetry.scripts]` or setup.cfg and
setup()'s `console_scripts`) is on the `desktop` surface when the module of its program (`module:attr`), or a package
its import runs first, reaches a file that imports a toolkit the registry puts on that surface (`stack_recognition.imports`,
the stack-analyser's signs of this inventory) through what importing a file runs: its imports at module scope (the
snapshot's `sem_bindings` and the files `sem_modules` resolves them to), never one inside a function, which runs only
when it is called. `reaches` holds the chain of files from the module, the toolkit, the import and its line: a surface
found, never one a file states, so `ui.json`'s no-UI verdict still holds over it (`dynamic.app.plan`). A module the
snapshot does not resolve (one reached through `sys.path` at run time) ends the chain.

It reads the files read (`snapshot.read_project`): on a store that holds only its inventory, or with no stack record of
this inventory, every start stays as the pre-map wrote it. It runs nothing of the project. Evaluated and not used:
`modulefinder`, a second import resolver beside the snapshot's; `python -X importtime` or the call recorder, which run
the program (they say what a start did, at the dynamic step). No process, so no CPU or memory of its own; a launcher is
no dependency, so the dependency check does not change.
"""
from __future__ import annotations

from importlib import metadata
from pathlib import PurePosixPath

from daodan.core import graph_algorithms


def _named(path: str) -> str:
    """The module name a file stands for: its stem, or its package's for an `__init__.py`."""
    path = PurePosixPath(path)
    return path.parent.name if path.name == "__init__.py" else path.stem


def _module_scope(connection) -> tuple[dict[str, set[str]], dict[str, set[int]]]:
    """What importing each file runs: the project files its imports at module scope resolve to (the module, or the
    submodule a `from ... import` names), and the lines of those imports."""
    from daodan.core.snapshot_store import _unpack
    scopes = dict(connection.execute("SELECT file, module_scope FROM sem_coverage"))
    resolved: dict[tuple[str, str], list[str]] = {}
    for file, module, target in connection.execute("SELECT file, module, target FROM sem_modules"):
        resolved.setdefault((file, module), []).append(target)
    deps: dict[str, set[str]] = {}
    lines: dict[str, set[int]] = {}
    for file, scope, blob in connection.execute("SELECT file, scope, payload FROM sem_bindings WHERE kind='import'"):
        binding = _unpack(blob) or {}
        if scope != scopes.get(file) or not binding.get("module"):
            continue
        lines.setdefault(file, set()).update(binding["span"][:1])
        names = {binding["module"].rsplit(".", 1)[-1], binding.get("imported")}
        deps.setdefault(file, set()).update(target for target in resolved.get((file, binding["module"]), ())
                                            if _named(target) in names)
    return deps, lines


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
        deps, lines = _module_scope(store.connection) if signs else ({}, {})
        signs = {file: [one for one in found if one.get("line") in lines.get(file, ())]
                 for file, found in signs.items()}  # a toolkit imported inside a function opens no window on import
        signs = {file: found for file, found in signs.items() if found}
        if not signs:
            return record
        starts = []
        for start in record["starts"]:
            target = program(start)
            reach = target and _reaches(store, units[start["root"]], target, deps, signs)
            starts.append({**start, "surface": "desktop", "reaches": reach} if reach else start)
    return {**record, "starts": starts}
