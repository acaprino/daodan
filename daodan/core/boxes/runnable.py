"""The black box `runnable`: which modules of the project start and can be watched, of what type, and what each does.

The first of the two steps that give the dynamic step its commands (`benchmarks/box-context/README.md`, section 5):
which modules, then their commands (`commands`). Daodan knows the
modules (the static graph); the model judges each on the facts Daodan already has, nothing of the project read or
run. Input (`INPUT`, `given`): `modules`, one row for each module a file can belong to, under the unit the box
`commands` gives it (`commands.unit`): the graph's id, folder, manifest, kind, the description its manifest states
(`says`), its languages and source files, its tools; the frameworks and the surfaces of its technologies
(`technologies`, `dynamic.app.surfaces`); the processes that start it (`commands.entries`); the starts the pre-map
found in its folder; the project's modules it depends on and that depend on it.

The calls (`asked`): the rows a JSON line each, as many a call as `commands.PIECE` characters hold (one call for most
projects). Output (`OUTPUT`): `modules`, each `unit` with `runnable`, `type` (an interface of `registry_build.SURFACES`
or one of `KINDS`, null where none fits) and `description` (a sentence, null where the rows do not say). `check`
gives each answer the graph's id, drops one for no module of the project and a second one for the same module, and
says which modules have none.

A wrong `false` takes a module away from the step after this one, so a module goes out only on what Daodan can
check: its row has no sign of a start (`SIGNS`: a start the pre-map found in its folder, a process that starts it, a
surface) and the type said is one that does not start (`OUT`). Any other `false` is refused with its gap and the
module stays in (`check`). What is not known stays in too (`units`): every module where the record did not run, and
each module the model did not answer. `registry` is the modules with all
that is known of each: the row and the model's words, joined by id as they are read; the file kept is the box's
record (`FILE`, `ensure`), fresh while the rows are (`state`).
"""
from __future__ import annotations

import hashlib
import json
import os
import posixpath
from pathlib import Path

from daodan.core import boxes
from daodan.core.boxes import commands
from daodan.core.registry_build import SURFACES

NAME, VERSION = "runnable", 2
INPUT = "daodan/box/runnable-input/v1"
FILE = "runnable-box.json"
OUT = ("library", "plugin", "docs")  # the types of a module that does not start
KINDS = ("service", "engine", "worker", "cli", *OUT)  # what a module is, where no interface
SIGNS = ("starts", "entries", "surfaces")  # what Daodan has of a module that starts: a `false` on one is refused
TYPES = (*SURFACES, *KINDS)
SAID = ("runnable", "type", "description")  # the model's words on a module
LANGUAGES = 3  # the languages of a row, the ones with most files


def _schema() -> dict:
    text = {"type": "string"}
    module = commands._object(
        unit=text, runnable={"type": "boolean"}, type=commands._null({"type": "string", "enum": list(TYPES)}),
        description=commands._null(text))
    return commands._object(modules={"type": "array", "items": module})


OUTPUT = _schema()

SYSTEM = (
    "You say, for each module of a software project, whether it starts and can be watched while it runs. You see "
    "MODULES, a JSON line each: unit (its name), root (its folder), manifest, kind, says (what its manifest states "
    "of it), languages, files (its source files), tools, frameworks, surfaces (the interfaces its technologies "
    "give), entries (the processes that start it: binaries, scripts, services), starts (the start commands its "
    "build tool declares), uses and used_by (the project's modules it depends on and that depend on it).\n"
    "- Answer every unit once, its name as written.\n"
    "- runnable true: a service, a backend, an API, an interface (web, webview, desktop, tui, android, ios, "
    "windows), an engine, a worker, a command line. runnable false only for a library, a plugin of a tool or "
    "documentation whose line has no starts, no entries and no surfaces. In doubt, true.\n"
    "- type: the interface it serves, or service, engine, worker or cli; library, plugin or docs for one that does "
    "not start; null where none fits.\n"
    "- description: one sentence on what the module does, from these lines alone; null where they do not say.")


def _rows(manifest: Path, graph: dict, premap_record: dict) -> list[dict]:
    """A row for each module a file can belong to (see the module), a unit once."""
    from daodan.core import technologies
    from daodan.core.dynamic import app
    found, names = commands._physical(graph), commands._units(graph)
    stack = {one["id"]: one for one in technologies.recorded(manifest).get("modules") or () if isinstance(one, dict)}
    # the stack record holds the modules of others too, with no folder: only the project's own have a surface here
    held = app.surfaces([stack[one["id"]] for one in found if one["id"] in stack])
    started = commands.entries(manifest, graph)
    starts: dict[str, list[str]] = {}
    for entry in commands.declared(premap_record).get("starts", ()):
        words = " ".join(map(str, entry.get("argv") or ()))
        starts.setdefault(posixpath.normpath(str(entry.get("root") or ".")), []).append(words)
    inner = {one.get("name") for one in found}
    uses = {one["id"]: sorted((set(one.get("dependencies") or ()) & inner) - {one.get("name")}) for one in found}
    rows, seen = [], set()
    for one in found:
        unit = names[one["id"]]
        if unit in seen:
            continue  # two modules with one name and folder hold the same files: one unit (`commands.unit`)
        seen.add(unit)
        module = commands._module(one)
        root, languages = posixpath.normpath(module["root"]), one.get("languages") or {}
        rows.append({
            "id": one["id"], "unit": unit, "root": module["root"], "manifest": module["manifest"],
            "kind": one.get("kind"), "says": str(one.get("description") or "")[:commands.TEXT_CHARS] or None,
            "languages": sorted(languages, key=lambda name: (-languages[name], name))[:LANGUAGES],
            "files": (one.get("coverage") or {}).get("source_files") or 0, "tools": module["tools"],
            "frameworks": sorted(name for name in stack.get(one["id"], {}).get("frameworks") or ()
                                 if isinstance(name, str))[:commands.LIST_ITEMS],
            "surfaces": held.get(root, []), "entries": started.get(unit, []),
            "starts": starts.get(root, [])[:commands.LIST_ITEMS],
            "uses": uses[one["id"]][:commands.LIST_ITEMS],
            "used_by": sorted(other.get("name") for other in found
                              if one.get("name") in uses[other["id"]])[:commands.LIST_ITEMS],
        })
    return rows


def given(manifest: Path, *, graph=None, premap_record=None) -> dict:
    """The box's input from the records beside `manifest` (the static graph, the stack, the entries and the pre-map);
    nothing of the project is read or run."""
    manifest = Path(manifest)
    graph = commands._graph(manifest) if graph is None else graph
    record = premap_record if premap_record is not None else commands._premap(manifest)
    return {"schema": INPUT, "modules": _rows(manifest, graph, record)}


def line(row: dict) -> str:
    """A row as the model reads it: a JSON line of what it says, the graph's id and what is empty left out."""
    said = {key: value for key, value in row.items() if key != "id" and value not in (None, "", [], 0)}
    return json.dumps(said, ensure_ascii=False, separators=(",", ":")) + "\n"


def asked(given: dict, ask, project=None) -> dict | None:
    """The box's answer from its calls (see the module): None where calls were made and none was answered."""
    texts = commands._packed([line(row) for row in given.get("modules") or ()], commands.PIECE)
    answers = [ask(SYSTEM, OUTPUT, f"MODULES:\n{text}") for text in texts]
    if answers and all(answer is None for answer in answers):
        return None
    return {"modules": [one for answer in answers if answer for one in answer["modules"]]}


def _refused(row: dict, one: dict) -> str | None:
    """Why the model's `false` on the module of `row` does not stand, None where it does or the answer is `true`."""
    if one["runnable"]:
        return None
    # shortcut: any entry counts, a CI trigger too, read the entry's shape if one keeps a library in
    held = [sign for sign in SIGNS if row.get(sign)]
    if held:
        return f"Daodan has {', '.join(held)} of it"
    return None if one["type"] in OUT else f"type {one['type']!r} is none of {', '.join(OUT)}"


def check(given: dict, output: dict, project=None) -> tuple[dict, list[dict]]:
    """`output` with the graph's id on each answer; one for no module of the project, or a second one for a module,
    is dropped with its gap; a `false` Daodan cannot check is refused and the module runs (`_refused`); the modules
    left without an answer are told."""
    rows = {row["unit"]: row for row in given.get("modules") or ()}
    kept, gaps, seen = [], [], set()
    for index, one in enumerate(output["modules"]):
        why = ("is no module of the project" if one["unit"] not in rows else
               "is answered twice: the first answer stays" if one["unit"] in seen else None)
        if why:
            gaps.append(boxes.gap("box_modules_dropped", f"modules[{index}] ({one['unit'][:80]!r}) {why}"))
            continue
        seen.add(one["unit"])
        refused = _refused(rows[one["unit"]], one)
        if refused:
            gaps.append(boxes.gap("box_exclusion_refused", f"{one['unit'][:80]!r} stays in: {refused}"))
        kept.append({"id": rows[one["unit"]]["id"], **one, "runnable": one["runnable"] or bool(refused)})
    unanswered = [unit for unit in rows if unit not in seen]
    if unanswered:
        gaps.append(boxes.gap(
            "box_modules_unanswered",
            f"{len(unanswered)} modules have no answer and stay in: {', '.join(unanswered)}"[:boxes.GAP_TEXT]))
    return {"modules": kept}, gaps


BOX = boxes.Box(NAME, VERSION, OUTPUT, asked, check)


def project(root: Path) -> None:
    """The box reads no file of the project: an answer is checked against the input alone."""
    return None


def _said(record: dict | None) -> dict:
    """The model's words on each module, by the graph's id: none where the record did not run."""
    if not isinstance(record, dict) or record.get("state") != "ran":
        return {}
    return {one["id"]: one for one in (record.get("output") or {}).get("modules") or ()}


def units(given: dict, record: dict | None) -> list[str]:
    """The units the steps after this one work on: every module but the ones the model said do not run. What is not
    known stays in: a record that did not run, a module with no answer. The module at the project's root may be
    out: the commands written in the folders above a module are for the step after this one to read."""
    said = _said(record)
    return [row["unit"] for row in given.get("modules") or () if said.get(row["id"], {}).get("runnable") is not False]


def registry(given: dict, record: dict | None) -> list[dict]:
    """The modules with all that is known of each: its row and the model's words (`SAID`), None where it said
    nothing."""
    said = _said(record)
    return [{**row, **{field: said.get(row["id"], {}).get(field) for field in SAID}}
            for row in given.get("modules") or ()]


def path(manifest: Path) -> Path:
    """The box's record beside `manifest`."""
    return Path(manifest).with_name(FILE)


def recorded(manifest: Path) -> dict:
    return boxes.recorded(path(manifest), BOX)


def _sources(given: dict) -> str:
    """The digest of what the box reads: its whole input."""
    return hashlib.sha256(json.dumps(given, sort_keys=True).encode("utf-8")).hexdigest()


def state(manifest: Path, *, graph=None, premap_record=None, environment=os.environ) -> str:
    """`fresh`, `stale` or `missing` for the record beside `manifest` (`boxes.state`)."""
    manifest = Path(manifest).resolve()
    try:
        sources = _sources(given(manifest, graph=graph, premap_record=premap_record))
    except (OSError, ValueError):
        return "stale"
    return boxes.state(BOX, path(manifest), sources, environment)


def ensure(manifest: Path, *, graph=None, premap_record=None, environment=os.environ, engine=None) -> dict:
    """The record beside `manifest` (`boxes.ensure`)."""
    manifest = Path(manifest).resolve()
    read = given(manifest, graph=graph, premap_record=premap_record)
    return boxes.ensure(BOX, path(manifest), _sources(read), lambda: read, None, environment=environment, engine=engine)
