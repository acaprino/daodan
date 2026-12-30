"""The surface of a Python launcher: where a start no file puts on a surface shows its interface.

A start of the pre-map's `python-build` (a program of `[project.scripts]`, `[tool.poetry.scripts]` or setup.cfg and
setup()'s `console_scripts`) is on the surface of the nearest interface toolkit that starting its program
(`module:attr`) runs code of: a toolkit the registry puts on a surface (`service_registry.surfaces`: `desktop` for
Qt or tkinter, `tui` for Textual, `webview` for pywebview), by the stack-analyser's signs of this inventory
(`stack_recognition.imports`). Of a toolkit's several surfaces, and of several toolkits at the same distance, the
first one Daodan runs (`dynamic.app.ACTIVE`) is taken. A web framework has no surface in the registry: `web` is where
a start with none runs (`dynamic.app.surface`), so this finds no start of a web server, it only keeps a window or a
terminal interface from being waited for on a port. What a start runs is walked on `link_calls`' graph of Python (scip-python, which resolves each name with
Pyright in the project's environment), from two kinds of node:
- a file, for what importing it runs: the rows outside every definition (`code_graph.build`'s edge from the module
  node, the row's `from`; a call or read with no `caller`). The start imports the module's packages' `__init__.py`,
  then its file (the language reference, 5.2.1), and so does every import followed;
- a function, method or class, for what calling it runs: the rows it holds (`caller`, or the definition around an
  import's line). The start calls `attr`; a call the graph resolves leads to the function called, whose file was
  imported too, and a class called (`attr` too) to its `__init__`. An import of a project name leads to the file of
  the module that defines it.
A node uses a toolkit when it imports, calls or reads an external symbol of the toolkit's module. So an import
inside a function counts only when the start reaches that function, and a function only imported, read or passed
(`register(handler)`) is not called. Not followed, so a start they alone lead to stays as it was: a call the graph
leaves a hole or uncertain (`getattr`, a callback registered elsewhere, an untyped receiver), a class body, a
decorator's effect, an import of a module outside the start's unit (another unit's `src` layout). An import under `if TYPE_CHECKING:` or `if __name__ == "__main__":`
counts as run, so the surface found there can be wrong. `reaches` holds the chain from the start (a file, or
`file::function`), the toolkit, the import and its line (the node's own, where the file imports the toolkit twice): a surface found, never one a file states, so `ui.json`'s
targets for its folder still hold over it (`dynamic.app.stated`). The walk is `graph_algorithms.breadth_first_search`;
`flows.trace` walks the links' symbols, which hold no file's import and no external use. A start whose walk reaches a
toolkit that only an extra of its unit installs (the toolkit's distribution, scip-python's package of the symbol, among
the pre-map's `extras`) names that extra (`extras`), so that its environment installs it (`preparation.python`); so
does a start whose surface a file states.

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

PROJECT_FILES = {"python": "*.py"}


def _module(symbol: str | None, *, imported: bool = True) -> str | None:
    """The module a SCIP symbol of scip-python names (`` `a.b`/__init__: ``), None for any other symbol; with
    `imported` false, the module any symbol is in (`` `a.b`/Name# ``)."""
    from daodan.core import code_graph
    parts = code_graph.split_symbol(symbol or "")
    items = code_graph.descriptors(parts[4]) if parts else []
    if imported:
        return items[0][0] if [suffix for _name, suffix in items] == ["namespace", "meta"] else None
    return items[0][0] if items and items[0][1] == "namespace" else None


def _declared(store, files: set[str]) -> dict[str, list[tuple]]:
    """The functions, methods and classes the snapshot declares in `files`, by file: `(id, qualified name, first
    line, last line, kind, owner)`, `owner` the id of the class or function that holds it."""
    from daodan.core import semantic_store
    found: dict[str, list[tuple]] = {}
    with semantic_store.semantic_reader(store) as db:
        for ident, file, name, kind, first, last, blob in db.execute(
                "SELECT id,file,name,kind,l0,l1,payload FROM sem_declarations WHERE kind IN ('function','method','class')"):
            if file in files:
                payload = semantic_store._unpack(blob) or {}
                owner = f"{file}::{str(payload.get('scope') or '').removeprefix('scope-')}"
                found.setdefault(file, []).append(
                    (ident, payload.get("qualified_name") or name, first, last or first, kind, owner))
    return found


def _runs(manifest, store) -> tuple[dict[str, dict[str, set]], dict[str, list[tuple]], dict[str, str]] | None:
    """What each holder of Python code runs, from `link_calls`' graph of this snapshot, `_declared` and the `__init__`
    of each class; None without that graph. A holder is a file (what importing it runs: the code outside every definition) or the id of a function,
    method or class (what calling it runs). Each holds `project`, the project modules it imports; `external`, the
    modules of the external symbols it imports, calls or reads, each to its distribution (scip-python's package); `calls`, the ids of the project functions it calls
    (a `call` row; an import or a read is no call), with the `__init__` of a class it calls (the language reference,
    3.3.1). An uncertain end is not followed."""
    from daodan.core import code_graph, edge_store
    edges, binding, _why = edge_store.read_edge_store(edge_store.default_edge_store(manifest), store)
    if edges is None or "python" not in ((binding or {}).get("languages") or {}):
        return None
    edges = [edge for edge in edges if edge.get("language") == "python"]
    declared = _declared(store, {edge["file"] for edge in edges})
    inits = {owner: ident for rows in declared.values() for ident, name, _f, _l, kind, owner in rows
             if kind != "class" and name.rpartition(".")[2] == "__init__"}

    def holder(edge: dict) -> str | None:
        """The definition `edge` is written in, the file when in none; None for an import in a definition the
        snapshot does not declare."""
        if edge.get("reference_id") is not None:
            return edge.get("caller") or edge["file"]
        if (edge.get("payload") or {}).get("from") == edge["file"]:
            return edge["file"]
        inside = [row for row in declared.get(edge["file"], ()) if row[2] <= (edge.get("l0") or 0) <= row[3]]
        return min(inside, key=lambda row: row[3] - row[2])[0] if inside else None  # the innermost

    found: dict[str, dict[str, set]] = {}
    for edge in edges:
        at = holder(edge)
        if at is None or edge.get("confidence") == "uncertain":
            continue
        held = found.setdefault(at, {"project": set(), "external": {}, "calls": set()})
        if edge["verdict"] == "external":
            module, parts = _module(edge.get("symbol"), imported=False), code_graph.split_symbol(edge.get("symbol") or "")
            if module:
                held["external"].setdefault(module, parts[2] if parts else None)
        elif edge["verdict"] == "project-callable" and edge.get("target_id") and edge.get("kind") == "call":
            held["calls"] |= {edge["target_id"], inits.get(edge["target_id"])} - {None}
        elif _module(edge.get("symbol")):
            held["project"].add(_module(edge.get("symbol")))
        elif edge.get("kind") == "unknown" and edge["verdict"] in ("project-callable", "project-value"):
            # an import of a name (`from a.b import f`) runs the module that defines it
            held["project"] |= {_module(edge.get("symbol"), imported=False)} - {None}
    return found, declared, inits


def _files(store, unit: dict, name: str) -> list[str]:
    """The files importing module `name` runs: each of its packages' `__init__.py`, then its own."""
    from daodan.core.entry_points.flow_entries import _python_paths
    parts = name.split(".")
    if not all(part.isidentifier() for part in parts):
        return []
    return [path for count in range(1, len(parts) + 1) for path in _python_paths(unit, parts[:count])
            if store.has_file(path)]


def _toolkit(found, imported: dict[str, str | None]) -> list[dict]:
    """The signs of `found` whose toolkit is one of the modules `imported`, by name (`a` for `a.b`, `a.b` for `a`),
    each once, with the distribution of the first module that matches (`package`)."""
    hits = []
    for one in found:
        packages = [package for name, package in sorted(imported.items()) if name == one.get("import")
                    or name.startswith(f"{one.get('import')}.") or str(one.get("import")).startswith(f"{name}.")]
        hits += [{**one, "package": packages[0]}] if packages else []
    return hits


def _reaches(store, unit: dict, target, runs: dict, declared: dict, inits: dict, signs: dict) -> dict | None:
    """The nearest use of a toolkit of `signs` that starting `target` (`module:attr`) runs, by breadth-first search
    over `runs`: from the files importing the module runs and from the function `attr` (a class's `__init__` too),
    through the files a holder imports and the functions it calls, whose file was imported too. Of the uses at the
    nearest distance, the surface Daodan runs first (`app.ACTIVE`). Its chain from the start (a file, or
    `file::function`), toolkit, import and line; None if none. With no one function `attr` in the module's file
    (a callable object, a name bound by an import) only what importing the module runs is followed."""
    from daodan.core.dynamic.app import ACTIVE
    match = metadata.EntryPoint.pattern.match(target) if isinstance(target, str) else None
    if match is None:  # Poetry's table form names no module
        return None
    names = {ident: (file, name) for file, rows in declared.items() for ident, name, *_rest in rows}
    starts = _files(store, unit, match["module"])
    entry = [ident for ident, name, *_rest in declared.get(starts[-1], ()) if name == match["attr"]] if starts else []
    entry = [*entry, *({inits[entry[0]]} - {None} if entry[0] in inits else ())] if len(entry) == 1 else []
    found = graph_algorithms.breadth_first_search(starts + entry, lambda node: sorted(
        {path for name in (runs.get(node) or {}).get("project", ()) for path in _files(store, unit, name)}
        | {step for one in (runs.get(node) or {}).get("calls", ()) if one in names for step in (names[one][0], one)}))
    spans = {ident: (first, last) for rows in declared.values() for ident, _n, first, last, *_rest in rows}

    def own(node: str, file: str, line: int) -> bool:
        """Whether `node` holds line `line` of `file`: in its definition, or, for a file, outside every one."""
        if node in spans:
            return spans[node][0] <= line <= spans[node][1]
        return not any(spans[row[0]][0] <= line <= spans[row[0]][1] for row in declared.get(file, ()))

    hits = []
    for order, (node, (depth, _parent)) in enumerate(found.items()):  # in the order of discovery: the nearest first
        if hits and depth > hits[0][0]:
            break
        file = names[node][0] if node in names else node
        for sign in _toolkit(signs.get(file, ()), (runs.get(node) or {}).get("external", {})):
            hits.append((depth, (*ACTIVE, sign["surface"]).index(sign["surface"]),
                         not own(node, file, sign.get("line") or 0), order, node, sign))
    if not hits:
        return None
    *_rest, node, sign = min(hits, key=lambda hit: hit[:4])
    chain = [node]
    while (parent := found[chain[-1]][1]) is not None:
        chain.append(parent)
    return {"chain": ["::".join(names[one]) if one in names else one for one in chain[::-1]], **sign}


def _on(held: list[str]) -> str:
    """The surface a start shows a toolkit of surfaces `held` on: the first Daodan runs (`app.ACTIVE`), else the first."""
    from daodan.core.dynamic.app import ACTIVE
    return min(held, key=lambda one: (*ACTIVE, one).index(one))


def surfaces(manifest, record: dict) -> dict:
    """`record` with each of its pre-map's Python starts that `_reaches` an interface toolkit on that toolkit's
    surface (`_on`), unless a file states one, and with the extras of its unit that install that toolkit."""
    from packaging.utils import canonicalize_name
    from daodan.core import service_registry, stack_recognition
    from daodan.core.dynamic.app import ACTIVE
    from daodan.core.snapshot_store import inventory_digest, open_snapshot
    units = {unit["root"]: unit for unit in record.get("units", ()) if unit.get("kind") == "python-project"}

    def program(start: dict):
        """The target of the entry point `start` runs, when the pre-map read it from a manifest's scripts."""
        config = (units.get(start.get("root")) or {}).get("config") or {}
        name = start.get("runner")
        if (config.get("declared_in") or {}).get(name) != start.get("declared_in"):
            return None
        held = config.get("entry_points") or {}
        return (held.get("scripts") or {}).get(name) or (held.get("gui-scripts") or {}).get(name)

    if not any(program(start) for start in record.get("starts", ())):
        return record
    known = service_registry.surfaces()
    with open_snapshot(manifest) as store:
        # each file's signs with their surface, the first Daodan runs first: `_reaches` takes the first that matches
        signs = {file: sorted(({**sign, "surface": _on(known[sign["tech"]])} for sign in found),
                              key=lambda sign: (*ACTIVE, sign["surface"]).index(sign["surface"]))
                 for file, found in stack_recognition.imports(manifest, inventory_digest(store)).items()}
        graph = _runs(manifest, store) if signs else None
        if not graph or not graph[0]:
            return record
        starts = []
        for start in record["starts"]:
            target = program(start)
            unit = units.get(start.get("root"))
            reach = dict(target and unit and _reaches(store, unit, target, *graph, signs) or {})
            package = canonicalize_name(reach.pop("package", None) or "")
            extras = sorted(extra for extra, held in ((unit.get("config") or {}).get("extras") or {}).items()
                            if package in held) if package and unit else []
            if reach and not start.get("surface"):
                start = {**start, "surface": reach.pop("surface"), "reaches": reach}
            starts.append({**start, "extras": extras} if extras else start)
    return {**record, "starts": starts}
