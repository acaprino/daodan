"""Commands box v6, measured separately from the v4 pipeline box: one call per unit on a text Daodan builds
(`prepared`: the unit's facts, the command nodes of its files and of the folders above, `module_graph.text`), an
answer that names a node, and its folder, words and place taken from the node (`check`)."""
from __future__ import annotations

import contextlib
import json
import posixpath
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath

from daodan.core import boxes
from daodan.core.boxes import commands, module_graph

COMMAND_FIELDS = ("root", "argv", "declared_in", "runner", "mode", "port", "surface", "needs_build")
ROW_ONLY = ("id", "unit", "entries", "starts")  # of a `runnable` row, not in a unit's META line
PARTS = ("build", "prepare")  # what a command may need first, each grounded like a command


def _schema() -> dict:
    """A command names a node (`node`, with `args` for what the node leaves open) or, with none, gives its own words
    and place; its status is derived (`check`), never the model's."""
    fields = commands.OUTPUT["properties"]
    text, command = {"type": "string"}, fields["commands"]["items"]["properties"]
    own = {"node": commands._null(text), "args": command["argv"], "root": commands._null(text),
           **{field: command[field] for field in ("argv", "source", "declared_in", "has", "rests_on", "why")}}
    part = commands._null(commands._object(**own))
    item = commands._object(kind=command["kind"], **own, **{field: command[field] for field in ("surface", "port",
                            "runner")}, premap_id=commands._null(text), build=part, prepare=part)
    return commands._object(commands={"type": "array", "items": item}, gaps=fields["gaps"])


OUTPUT = _schema()
SYSTEM = (
    "You give, for one module of a software project, how it starts in development and how its tests run. The text "
    "is all there is: you have no tools and no other call. UNIT is the module, then a JSON line of what is known of "
    "it, manifest lines (`path:line| text`), ENTRY (the processes that start it), FOUND (commands the build tool "
    "readers found: `id | words | root | place`), NODES, VARS and SKELETON (what its entry files declare).\n"
    "NODES are the commands the project's files declare. A `==` header gives a file, how a node of it runs, the "
    "folder it runs in and its provenance (a static node resolves nothing: VARS holds the definitions, as "
    "written); `in UNIT` marks the module's own file. A node is `name(params) @line`, then `needs` (the nodes it "
    "runs first), `[starts:N]` (the FOUND command it is, with needs_build and port as the readers say), `*` (it "
    "names the module), then the lines it runs and `+N` for the others. `also:` lists more nodes by name only.\n"
    "- Give one development start per interface the module serves (surface; null for a process with none: an API, "
    "a worker, a command line, started with its help or version) and one test command (runner its test tool). A "
    "node of a parent folder that runs this module is this module's command.\n"
    "- Answer with node: `<file>:<name>` as the header and the node write them, or a FOUND id. args are the words "
    "to add for what the node leaves open (a parameter, a service). Root, argv, declared_in and has then come from "
    "the node: leave them null and argv empty.\n"
    "- premap_id: the FOUND id this command confirms or replaces, else null.\n"
    "- build: the command a start needs first (needs_build, a build node, an image built before `up`), a node "
    "where one is; prepare: a setup command a start or test needs. No dependency install, no standalone build.\n"
    "- With no node (node null): a tool's own command has source convention, its root and argv, declared_in the "
    "manifest line that makes it apply and has its text; otherwise source proposal, declared_in null, rests_on "
    "the path:line places of this text it is built from and why.\n"
    "- Never invent a flag, file, script or port. A module that does not start or has no tests: a gap with kind "
    "and why."
)


def premap_id(kind: str, index: int) -> str:
    return f"{kind}:{index}"


def _found(record: dict) -> dict:
    """The pre-map's commands by id; a test, which has a runner and its arguments, gets their words as argv."""
    return {premap_id(kind, index): {
        **{field: entry[field] for field in COMMAND_FIELDS if field in entry}, "kind": kind,
        "argv": entry.get("argv") or [*str(entry.get("runner") or "").split(), *(entry.get("args") or ())]}
            for kind in (*commands.ASKED, "builds") for index, entry in enumerate(record.get(kind) or ())
            if isinstance(entry, dict)}


def _parents(root: str) -> set[str]:
    path = PurePosixPath(root)
    return {path.as_posix(), *(parent.as_posix() for parent in path.parents)}


def _nodes(project: commands.Project, manifest: Path, store) -> tuple[list[dict], dict, list[str]]:
    """The command nodes of the files the box reads whose name is a command format's (`command_nodes.READERS`): the
    tools' own files, read by the program before anything is asked. With each file's variables, and what was not
    read. Nothing runs."""
    from daodan.core import premap
    from daodan.core.premap import command_nodes, npm_start

    context = premap.Context(manifest, store)
    managers = npm_start.named(npm_start._manifests(context))
    nodes, variables, gaps = [], {}, []
    for rel in sorted(project.files):
        if command_nodes.reader(rel) is None:
            continue
        text = project.text(rel)
        if text is None:
            gaps.append(f"{rel}: not readable")
            continue
        runner = npm_start.runner(posixpath.dirname(rel) or ".", context.inventory, managers)
        found, variables[rel], unread = command_nodes.read(rel, text, npm=runner)
        nodes += found
        gaps += [f"{rel}: {gap}" for gap in unread]
    return nodes, variables, gaps


def _meta(row: dict, tools: list[str], stack: dict) -> str:
    """A unit's facts as one JSON line: the runnable step's row, its tools with their versions, and the stack step's
    technologies and libraries (`name version`); what is empty left out."""
    libraries = [" ".join(filter(None, (one.get("name"), one.get("version")))) for one in stack.get("libraries") or ()
                 if isinstance(one, dict)]
    more = len(libraries) - commands.LIST_ITEMS
    said = {**{key: value for key, value in row.items() if key not in ROW_ONLY},
            "tools": tools, "technologies": (stack.get("technologies") or [])[:commands.LIST_ITEMS],
            "libraries": [*libraries[:commands.LIST_ITEMS], *([f"+{more}"] if more > 0 else [])]}
    return json.dumps({key: value for key, value in said.items() if value not in (None, "", [], 0)},
                      ensure_ascii=False, separators=(",", ":"))


def _evidence(one: dict, text) -> list[str]:
    """The first two lines the module graph cites for a module, as written: what a tool convention cites."""
    lines = []
    for cited in (one.get("evidence") or ())[:2]:
        if isinstance(cited, dict) and isinstance(cited.get("line"), int):
            body = (text(cited.get("path")) or "").splitlines()
            if 0 < cited["line"] <= len(body):
                said = body[cited["line"] - 1].strip()[:module_graph.LINE_CHARS]
                lines.append(f"{cited['path']}:{cited['line']}| {said}")
    return lines


@contextlib.contextmanager
def prepared(manifest: Path, *, graph=None, premap_record=None, units=None):
    """Each selected unit's text and what its answer may cite (`module_graph.text`), from the records beside
    `manifest` and the project's command files; None selects all units. Nothing of the project runs."""
    from daodan.core import technologies
    from daodan.core.boxes import runnable
    from daodan.core.entry_points import flow_entries
    from daodan.core.snapshot_store import open_snapshot

    manifest = Path(manifest).resolve()
    graph = commands._graph(manifest) if graph is None else graph
    record = commands._premap(manifest) if premap_record is None else premap_record
    names = commands._units(graph)
    selected = set(names.values() if units is None else units)
    modules = {}
    for one in commands._physical(graph):
        if names[one["id"]] in selected:
            modules.setdefault(names[one["id"]], one)
    if not modules:
        yield {"modules": {}, "evidence_partial": None}, None
        return
    stack = {one["id"]: one for one in technologies.recorded(manifest).get("modules") or () if isinstance(one, dict)}
    entry_rows, _ = flow_entries.evidence(manifest)
    entries = commands.entries(manifest, graph, rows=entry_rows)
    found = _found(record)
    with commands._read(manifest, graph, include_source=True) as (project, _evidence_index, _marks, why), \
            open_snapshot(manifest) as store:
        semantic = module_graph.available(store.connection)
        graphs = module_graph.collect(store.connection if semantic else None, graph, names, entry_rows)
        nodes, variables, unread = _nodes(project, manifest, store)
        rows = {row["unit"]: row for row in runnable._rows(manifest, graph, record)}
        linked = module_graph.links(nodes)
        inputs = {}
        for name, one in modules.items():
            module = commands._module(one)
            tools = sorted({f"{tool['tool']}@{tool['version']}" if tool.get("version") else tool["tool"]
                            for tool in one.get("toolchains") or () if isinstance(tool.get("tool"), str)})
            roots = _parents(module["root"])
            candidates = {key: fact for key, fact in found.items()
                          if posixpath.normpath(fact.get("root") or ".") in roots}
            text, citable, shown = module_graph.text(
                name, _meta(rows[name], tools, stack.get(one["id"], {})), _evidence(one, project.text),
                entries.get(name, []), dict(list(candidates.items())[:commands.HEAD_ITEMS]),
                module_graph.subgraph(nodes, linked, one, graph, names), variables,
                module_graph.skeleton(store, graphs[name]))
            inputs[name] = {"module": {**module, "tools": tools}, "found": candidates, "text": text,
                            "nodes": citable, "shown": shown}
        missing = [*(["the snapshot has no import graph or PageRank"] if not semantic else []),
                   *(["command files not read whole: " + "; ".join(unread)] if unread else [])]
        yield {"modules": inputs, "evidence_partial": ". ".join(filter(None, [why, *missing])) or None}, project


def asked(given: dict, ask, project: commands.Project | None) -> dict | None:
    """One call per unit, its text all the model reads: None where calls were made and none was answered."""
    units = sorted(given["modules"].items())
    if project is None:
        return {"commands": [], "gaps": []}
    with ThreadPoolExecutor(commands.WORKERS) as pool:
        answers = list(pool.map(lambda item: ask(SYSTEM, OUTPUT, item[1]["text"]), units))
    if units and all(answer is None for answer in answers):
        return None
    return {field: [{**row, "unit": name} for (name, _), answer in zip(units, answers) if answer
                    for row in answer[field]] for field in ("commands", "gaps")}


def _identity(one: dict) -> tuple:
    return (one["kind"], commands._folder(one.get("root") or "."), tuple(one.get("argv") or ()))


def _trusted(candidates: dict, one: dict, kind: str) -> bool:
    key = _identity({**one, "kind": kind})
    return bool(one.get("declared_in")) and any(
        _identity(fact) == key and fact.get("declared_in") == one["declared_in"] for fact in candidates.values())


def _settled(unit: dict, grounds, one: dict) -> tuple[dict, str | None]:
    """`one` as it is kept, and why it is not. A command or a part that names a node takes its folder, its words
    (the node's call, then `args`) and its place from the node, whatever the answer wrote there or of its grounds
    (`has`, `rests_on`, `why`: emptied); with no node it is a cited line or a proposal (`_Grounds.command`). The
    status is derived from the pre-map fact of its kind it cites, else the one its node is: none is `added`, the
    same invocation `confirmed`, another `corrected`."""
    nodes, facts = unit["nodes"], unit["found"]
    kept = {key: value for key, value in one.items() if key not in ("node", "args")}
    for field in (None, *PARTS):
        part = one if field is None else one[field]
        if part is None:
            continue
        label = f"{field}: " if field else ""
        if field == "build" and one["kind"] != "starts":
            return one, "only a start can have a build"
        if part["node"] is not None:
            node = nodes.get(part["node"])
            if node is None:
                return one, f"{label}{part['node']!r} is no node of this module's text"
            part = {**part, "root": node["root"], "argv": [*node["call"], *part["args"]], "source": "project",
                    "declared_in": node["declared_in"], "has": None, "rests_on": [], "why": None}
        kind = field + "s" if field else one["kind"]
        if why := grounds.command({"port": None, **part},
                                  trusted=part["node"] is not None or _trusted(facts, part, kind)):
            return one, label + why
        said = {key: value for key, value in part.items() if key not in ("node", "args")}
        kept = {**kept, **said} if field is None else {**kept, field: said}
    cited = one["premap_id"], nodes.get(one["node"], {}).get("premap")  # the answer's, else its node's own
    key = next((key for key in cited if key in facts and facts[key]["kind"] == one["kind"]), None)
    status = "added" if key is None else "confirmed" if _identity(kept) == _identity(facts[key]) else "corrected"
    return {**kept, "premap_id": key, "status": status}, None


def check(given: dict, output: dict, project: commands.Project | None) -> tuple[dict, list[dict]]:
    """`output` with each command settled (`_settled`) or dropped with its gap; for a unit, kind and surface the
    best stays (node-backed, then cited, then proposal; the first given of a tie); the same invocation is one
    command of all its modules, a different build or prepare among them a gap."""
    grounds = commands._Grounds({}, project, exact_manifests=True)
    gaps = []
    if given.get("evidence_partial"):
        gaps.append(boxes.gap("box_evidence_partial", str(given["evidence_partial"])[:boxes.GAP_TEXT]))
    chosen = {}
    for one in output["commands"]:
        rank = 0 if one["node"] is not None else 2 if one["source"] == "proposal" else 1
        one, why = _settled(given["modules"][one["unit"]], grounds, one)
        if why:
            gaps.append(boxes.gap("box_commands_dropped", f"{one['unit']}: {why}"[:boxes.GAP_TEXT]))
            continue
        surface = one["surface"] if one["kind"] == "starts" else None
        key = one["unit"], one["kind"], surface
        if key not in chosen or rank < chosen[key][0]:
            chosen[key] = rank, {**one, "surface": surface}

    joined, conflicts = {}, set()
    for _, one in chosen.values():
        key = _identity(one)
        if key not in joined:
            joined[key] = {**{field: value for field, value in one.items()
                              if field not in {"unit", "surface", "premap_id"}},
                           "root": key[1], "modules": {}, "premap": {}}
        kept = joined[key]
        if commands.STATUSES.index(one["status"]) < commands.STATUSES.index(kept["status"]):
            kept["status"] = one["status"]
        surfaces = kept["modules"].setdefault(one["unit"], [])
        if one["surface"] not in surfaces:
            surfaces.append(one["surface"])
        if one["premap_id"]:
            kept["premap"][one["premap_id"]] = one["status"]
        for field in PARTS:
            if part := one[field]:
                root = commands._folder(part["root"])
                held = kept[field]
                if held and (commands._folder(held["root"]), held["argv"]) != (root, part["argv"]):
                    conflicts.add((key, field))
                kept[field] = {**part, "root": root}
    for key, field in sorted(conflicts):
        joined[key][field] = None
        detail = f"{key[0]} {' '.join(key[2])}: different {field} commands"
        gaps.append(boxes.gap("box_prerequisite_conflict", detail[:boxes.GAP_TEXT]))
    gaps_by_unit = {(gap["unit"], gap["kind"], gap["why"]): gap for gap in output["gaps"]}
    return {"commands": list(joined.values()), "gaps": list(gaps_by_unit.values())}, gaps


BOX = boxes.Box(commands.NAME, 6, OUTPUT, asked, check)
