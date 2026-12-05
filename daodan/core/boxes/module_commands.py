"""Commands box v5, measured separately from the v4 pipeline box."""
from __future__ import annotations

import contextlib
import json
import posixpath
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath

from daodan.core import boxes
from daodan.core.boxes import commands, module_graph

GRAPH_CHARS = 6000
COMMAND_FIELDS = ("root", "argv", "declared_in", "runner", "mode", "port", "surface", "needs_build")


def _schema() -> dict:
    fields = commands.OUTPUT["properties"]
    command = fields["commands"]["items"]["properties"]
    prerequisite = commands._object(**{field: command[field] for field in ("root", "argv", "source", "declared_in",
                                                                           "has", "rests_on", "why")})
    item = commands._object(**command, premap_id=commands._null({"type": "string"}),
                            build=commands._null(prerequisite), prepare=commands._null(prerequisite))
    return commands._object(commands={"type": "array", "items": item}, gaps=fields["gaps"])


OUTPUT = _schema()
SYSTEM = (
    "Find the start and test commands for UNIT. A CLI is a runnable module: use its help or version when available. "
    "Give one development start per interface (surface, or null for a process with no interface), and a test "
    "command if the module has tests. Prefer commands that run the project from this checkout. Parent folders may "
    "declare commands that run the same module. A shared invocation belongs to this unit too if it runs it. "
    "GRAPH lists entry paths, files reachable through imports, files in PageRank order (file and unimported, "
    "the latter with no incoming import from the module), and dependencies to and from other modules. "
    "FOUND shows the build tool facts. Use status confirmed with its premap_id if the start or test runs as "
    "written, corrected with that premap_id if it needs different words or a different root, added with no id "
    "if it is missing. Where a start needs an explicit build or code generation first, put that command in "
    "build. Where a start or test needs an explicit setup command, use prepare. Omit dependency installation "
    "and standalone builds. Use argv words, root relative to the project, no shell operators. "
    "Give each command, including a prerequisite, its evidence: source project or ci, declared_in as path:line "
    "and has as a quote from that line, or copy a matching FOUND location. For a tool convention cite the "
    "manifest line that establishes it. Only on the LAST call may you use source proposal, with declared_in null "
    "and auditable path:line evidence in rests_on and a reason. A command inferred from source needs confirmation "
    "before execution. Never invent a flag, file, script or port. Give missing start or test gaps on the LAST call. "
    "Where earlier calls gave another command, include a replacement only if it is better for the same interface."
)
PICK = ("Choose the files that show how UNIT starts and runs its tests, within {read} characters. Prefer "
        "declarations, documentation, scripts and CI. GRAPH can point to source files that establish an entry "
        "point or a missing command. FILES lists each available path and size. Read only the most useful files.")


def premap_id(kind: str, index: int) -> str:
    return f"{kind}:{index}"


def _found(record: dict) -> dict:
    return {premap_id(kind, index): {**{field: entry[field] for field in COMMAND_FIELDS if field in entry},
                                    "kind": kind}
            for kind in (*commands.ASKED, "builds") for index, entry in enumerate(record.get(kind) or ())
            if isinstance(entry, dict)}


def _parents(root: str) -> set[str]:
    path = PurePosixPath(root)
    return {path.as_posix(), *(parent.as_posix() for parent in path.parents)}


@contextlib.contextmanager
def prepared(manifest: Path, *, graph=None, premap_record=None, units=None):
    """Gather facts and open the snapshot evidence for the selected units. None selects all units for run B."""
    from daodan.core.entry_points import flow_entries
    from daodan.core.snapshot_store import open_snapshot

    manifest = Path(manifest).resolve()
    graph = commands._graph(manifest) if graph is None else graph
    record = commands._premap(manifest) if premap_record is None else premap_record
    names = commands._units(graph)
    selected = set(names.values() if units is None else units)
    modules = {}
    for one in commands._physical(graph):
        name = names[one["id"]]
        if name in selected and name not in modules:
            module = commands._module(one)
            tools = sorted({f"{tool['tool']}@{tool['version']}" if tool.get("version") else tool["tool"]
                            for tool in one.get("toolchains") or () if isinstance(tool.get("tool"), str)})
            modules[name] = {**module, "tools": tools}
    if not modules:
        yield {"modules": {}, "evidence_partial": None}, None
        return
    rows, _ = flow_entries.evidence(manifest)
    entries = commands.entries(manifest, graph, rows=rows)
    with open_snapshot(manifest) as store:
        semantic = module_graph.available(store.connection)
        graphs = module_graph.collect(store.connection if semantic else None, graph, names, rows)
    found = _found(record)
    with commands._read(manifest, graph, include_source=True) as (project, evidence, _marks, why):
        sizes = {path: size for files in evidence.values() for path, size in files.items()}
        direct = {}
        for path, size in sizes.items():
            direct.setdefault(posixpath.dirname(path) or ".", {})[path] = size
        inputs = {}
        for name, module in modules.items():
            roots = _parents(module["root"])
            # Use a parent's direct files, and the files at a pre-map command's cited location, including CI.
            files = {path: size for ancestor in roots for path, size in direct.get(ancestor, {}).items()}
            files.update(evidence.get(name, {}))
            files.update({path: sizes[path] for path in graphs[name]["ranked"] if path in sizes})
            candidates = {key: fact for key, fact in found.items() if posixpath.normpath(fact.get("root") or ".") in roots}
            for fact in candidates.values():
                place = fact.get("declared_in") or ""
                file = place.partition("#")[0]
                stem, _, line = file.rpartition(":")
                file = stem if line.isdecimal() else file
                if file in sizes:
                    files[file] = sizes[file]
            inputs[name] = {"module": module, "entries": entries.get(name, []), "graph": graphs[name],
                            "found": candidates, "files": files}
        if not semantic:
            missing = "the snapshot has no import graph or PageRank"
            why = f"{why}. {missing}" if why else missing
        yield {"modules": inputs, "evidence_partial": why}, project


def _header(name: str, unit: dict) -> str:
    compact = lambda value: json.dumps(value, ensure_ascii=False, separators=(",", ":"))  # noqa: E731
    lines = [f"UNIT: {name}", compact(unit["module"]), *(f"ENTRY: {entry}" for entry in unit["entries"])]
    facts = [f"FOUND {key}: {compact(fact)}" for key, fact in unit["found"].items()]
    room = commands.PIECE // 2 - sum(len(line) + 1 for line in lines)
    excerpt = module_graph.excerpt(unit["graph"], min(GRAPH_CHARS, max(0, room - 50)))
    fact_room, omitted = room - len(excerpt) - 50, False
    for line in facts:
        if len(line) + 1 <= fact_room:
            lines.append(line)
            fact_room -= len(line) + 1
        else:
            omitted = True
    if omitted:
        lines.append("… further FOUND commands omitted")
    return "\n".join([*lines, "GRAPH:", excerpt])


def asked(given: dict, ask, project: commands.Project | None) -> dict | None:
    if project is None:
        return {"commands": [], "gaps": []}
    answered = []

    def read(item):
        name, unit = item

        def counted(system, schema, prompt):
            if schema == commands.PICKED:
                return ask(PICK.format(read=commands.READ), schema, prompt)
            answer = ask(system, schema, prompt)
            answered.append(answer is not None)
            if answer is not None and not prompt.endswith("\nLAST"):
                return {"commands": [one for one in answer["commands"] if one["source"] != "proposal"
                                     and all(not one[field] or one[field]["source"] != "proposal"
                                             for field in ("build", "prepare"))], "gaps": []}
            return answer

        return [{field: [{**row, "unit": name} for row in answer[field]] for field in ("commands", "gaps")}
                for answer in commands._read_unit(unit["files"], _header(name, unit), counted, project.text,
                                                  system=SYSTEM, schema=OUTPUT, facts_only=True)]

    with ThreadPoolExecutor(commands.WORKERS) as pool:
        answers = [answer for unit in pool.map(read, sorted(given["modules"].items())) for answer in unit]
    if answered and not any(answered):
        return None
    return {field: [row for answer in answers for row in answer[field]] for field in ("commands", "gaps")}


def _identity(one: dict) -> tuple:
    return (one["kind"], commands._folder(one.get("root") or "."), tuple(one.get("argv") or ()))


def _trusted(candidates: dict, one: dict, kind: str) -> bool:
    key = _identity({**one, "kind": kind})
    return bool(one.get("declared_in")) and any(
        _identity(fact) == key and fact.get("declared_in") == one["declared_in"] for fact in candidates.values())


def _problem(given: dict, grounds, one: dict) -> str | None:
    candidates = given["modules"][one["unit"]]["found"]
    why = grounds.command(one, trusted=_trusted(candidates, one, one["kind"]))
    if why:
        return why
    premap = candidates.get(one["premap_id"])
    if one["status"] == "added":
        if one["premap_id"] is not None:
            return "added commands have no pre-map id"
    elif not premap or premap["kind"] != one["kind"]:
        return "confirmed and corrected commands cite a pre-map command of the same kind for this module"
    elif (one["status"] == "confirmed") != (_identity(one) == _identity(premap)):
        return "confirmed commands keep the pre-map invocation and corrected commands change it"
    for field in ("build", "prepare"):
        if part := one[field]:
            if field == "build" and one["kind"] != "starts":
                return "only a start can have a build"
            if why := grounds.command({**part, "port": None}, trusted=_trusted(candidates, part, field + "s")):
                return f"{field}: {why}"
    return None


def check(given: dict, output: dict, project: commands.Project | None) -> tuple[dict, list[dict]]:
    grounds = commands._Grounds({}, project, exact_manifests=True)
    gaps = []
    if given.get("evidence_partial"):
        gaps.append(boxes.gap("box_evidence_partial", str(given["evidence_partial"])[:boxes.GAP_TEXT]))
    chosen = {}
    for one in output["commands"]:
        if why := _problem(given, grounds, one):
            gaps.append(boxes.gap("box_commands_dropped", f"{one['unit']}: {why}"[:boxes.GAP_TEXT]))
            continue
        surface = one["surface"] if one["kind"] == "starts" else None
        chosen[one["unit"], one["kind"], surface] = {**one, "surface": surface}

    joined, conflicts = {}, set()
    for one in chosen.values():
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
        for field in ("build", "prepare"):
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


BOX = boxes.Box(commands.NAME, 5, OUTPUT, asked, check)
