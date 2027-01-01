"""The delegated task `runnable`: which modules of the project start and can be watched, of what type, and what each does.

The judgement by which the commands `commands` gathers for every module are to be selected
(`benchmarks/box-context/starts-and-tests.md`, «Component»); only the planner applies it (`module_commands.ensure`). Daodan
knows the modules (the static graph); the model judges each on the facts Daodan already has and the names of the commands its
files declare (`commands`: the command nodes of `premap.command_nodes`, read and never run; the owner's rule,
5 December 2026: a library with a declared command line is not judged from its stack alone). Input (`INPUT`,
`given`): `modules`, one row for each module a file can belong to, under the unit the task
`commands` gives it (`commands.unit`): the graph's id, folder, manifest, kind, the description its manifest states
(`says`), its languages and source files, its tools; the frameworks and the surfaces of its technologies
(`technologies`, `dynamic.app.surfaces`); the processes that start it (`commands.entries`) and the images the
pre-map plans of it (`_images`); the starts the pre-map found in its folder (`commands.declared`: one whose words a
text does not hold is its first word and `…`); the names of its command nodes; the project's modules it depends on and
that depend on it.

The calls (`asked`): the rows a JSON line each, as many a call as `commands.PIECE` characters hold (one call for most
projects). Output (`OUTPUT`): `modules`, each `unit` with `category` (`module` or `support`, null if undecidable),
`kind` (one of `module_taxonomy.MODULE_KINDS` for a product module or `module_taxonomy.SUPPORT_KINDS` for a support unit,
null where none fits), `surfaces` (subset of `module_taxonomy.SURFACES`, non-empty only for `module`/`app`), `runnable`
(bool) and `description` (a sentence, null where the rows do not say). See
`docs/architecture/steps/04-find-modules.md`.

The code decides nothing (the owner's rule, 5 December 2026): it gathers what it can state for certain, and whether
a module runs is the model's word alone. `check` only keeps the answer in shape: the graph's id on each, one for no
module of the project and a second one for the same module dropped, contradictions against `module_taxonomy` flagged as
`box_module_inconsistent` without overwriting the model's words, and modules left without an answer told. Where there
is no judgement the module stays in the step after this one (`units`): every module where the record did not run,
each module the model did not answer, and each one whose `runnable: false` has no complete classification that agrees
with it. `registry` is the modules with all that is known of each: the row and the model's words, joined by id as they
are read; the file kept is the task's record (`FILE`, `ensure`), fresh while the rows are (`state`).
"""
from __future__ import annotations

import hashlib
import json
import os
import posixpath
from pathlib import Path

from daodan.core import delegated_tasks
from daodan.core.delegated_tasks import commands
from daodan.core.module_taxonomy import (
    ALL_KINDS,
    CATEGORIES,
    SURFACES,
    validate_module_classification,
)

NAME, VERSION = "runnable", 10
INPUT = "daodan/box/runnable-input/v1"
FILE = "runnable-box.json"
SAID = ("category", "kind", "surfaces", "runnable", "description")  # the model's words on a module
LANGUAGES = 3  # the languages of a row, the ones with most files


def _schema() -> dict:
    text = {"type": "string"}
    surface = {"type": "string", "enum": list(SURFACES)}
    module = commands._object(
        unit=text,
        category=commands._null({"type": "string", "enum": list(CATEGORIES)}),
        kind=commands._null({"type": "string", "enum": list(ALL_KINDS)}),
        surfaces={"type": "array", "items": surface},
        runnable={"type": "boolean"},
        description=commands._null(text),
    )
    return commands._object(modules={"type": "array", "items": module})


OUTPUT = _schema()

SYSTEM = (
    "You classify each build unit of a software project and say whether it starts and can be watched while it runs. "
    "You see MODULES, a JSON line each: unit (its name), root (its folder), manifest, kind, says (what its manifest "
    "states of it), languages, files (its source files), tools, frameworks, surfaces (the interfaces its technologies "
    "give), entries (the processes that start it: binaries, scripts, services), starts (the start commands its build "
    "tool declares), commands (the names its own files declare: scripts, targets, tasks, console commands, services), "
    "uses and used_by (the project's modules it depends on and that depend on it).\n"
    "- Answer every unit once, its name as written.\n"
    "- category: \"module\" for code/artifacts in the product and its runtime or link flows; \"support\" for a build "
    "unit outside product flows (never runnable, surfaces []). Null only if undecidable.\n"
    "- kind for category \"module\": app (user-facing UI program with >=1 target surface; infer target surfaces from "
    "manifest/description even when input surfaces is empty), service (headless API/backend/daemon/proxy), worker "
    "(background job/queue/helper), cli (command-line tool or package exposing a user-facing product CLI in "
    "entries/starts, even if also imported as a library), library (imported/linked code with no user-facing product "
    "CLI; internal migration/maintenance scripts alone do not make it a CLI), plugin (extension loaded by a host, "
    "e.g. browser/IDE/Tauri plugin). Never use \"engine\": classify as service or worker.\n"
    "- kind for category \"support\": workspace (root/container with no product code or own start; a root holding "
    "product code or its own process is a module), config (configuration/deploy/packaging alone), tooling (repo dev "
    "helpers, lint/build plugins, backend asset bundlers), test, benchmark, example (demo/sample beside the product), "
    "docs (documentation site even with a dev preview server). Null where none fits.\n"
    "- surfaces: non-empty list from [web, webview, desktop, tui, android, ios, windows] ONLY for module/app (list "
    "every target surface of a multi-platform app); [] for all other kinds and all support.\n"
    "- runnable: true iff category is \"module\" and kind is app, service, worker or cli; false for library, plugin "
    "and all support. In doubt on whether a product module starts, true.\n"
    "- description: one sentence on what the unit does, from these lines alone; null where they do not say.")


def _nodes(manifest: Path, graph: dict, record: dict) -> tuple[list[dict], dict, list[str]]:
    """The project's command nodes, their variables and what of them was not read, as the command discovery task reads
    them (`module_commands._nodes`: nothing runs); none where the snapshot cannot be read."""
    from daodan.core.delegated_tasks import module_commands
    from daodan.core.snapshot_store import open_snapshot
    try:
        with commands._read(manifest, graph) as (project, *_), open_snapshot(manifest) as store:
            return module_commands._nodes(project, manifest, store, record)
    except (OSError, ValueError):
        return [], {}, []


def _images(record: dict, nodes: list[dict], graph: dict) -> dict[str, list[str]]:
    """The image plans of the pre-map (`mode` image: no argv, so no `starts`) as entries of the module each builds:
    a Compose service's is the owner of its command node's resolved Dockerfile (`ownership_file`), a lone
    Dockerfile's that file's. One line each, as `commands.entries` gives one: its place, what it is and its name."""
    from daodan.core.modules import owners_of
    from daodan.core.premap.command_nodes import entry_file, ownership_file
    built = {(entry_file(node), node["name"]): ownership_file(node) for node in nodes}
    names, found = commands._units(graph), {}
    for plan in record.get("starts") or () if graph.get("modules") else ():
        image = plan.get("image") if isinstance(plan, dict) and plan.get("mode") == "image" else None
        if not isinstance(image, dict):
            continue
        service = image.get("compose_service")
        compose = posixpath.normpath(posixpath.join(str(plan.get("root") or "."), str(image.get("compose_file") or "")))
        owner = built.get((compose, service)) if service else image.get("dockerfile") or plan.get("declared_in")
        if not owner:
            continue
        words = (plan.get("declared_in"), "service" if service else "image", service)
        for module in owners_of(graph, str(owner)):
            found.setdefault(names.get(module, ""), {})[" ".join(str(word) for word in words if word)] = None
    return {unit: list(lines) for unit, lines in found.items()}


def _rows(manifest: Path, graph: dict, premap_record: dict, nodes: list[dict] | None = None,
          entry_rows: list[dict] | None = None) -> list[dict]:
    """A row for each module a file can belong to (see the module), a unit once. `nodes` are the project's command
    nodes and `entry_rows` its entries (`flow_entries.evidence`) where the caller holds them, else read here."""
    from daodan.core import technologies
    from daodan.core.dynamic import app
    from daodan.core.modules import owners_of
    from daodan.core.premap.command_nodes import ownership_file
    found, names = commands._physical(graph), commands._units(graph)
    stack = {one["id"]: one for one in technologies.recorded(manifest).get("modules") or () if isinstance(one, dict)}
    # the stack record holds the modules of others too, with no folder: only the project's own have a surface here
    held = app.surfaces([stack[one["id"]] for one in found if one["id"] in stack], shown=True)
    nodes = _nodes(manifest, graph, premap_record)[0] if nodes is None else nodes
    started, images = commands.entries(manifest, graph, rows=entry_rows), _images(premap_record, nodes, graph)
    started = {unit: [*started.get(unit, []), *images.get(unit, [])][:commands.ENTRY_ITEMS]
               for unit in started.keys() | images.keys()}
    starts: dict[str, list[str]] = {}
    for entry in commands.declared(premap_record).get("starts", ()):
        words = " ".join(map(str, entry.get("argv") or ()))
        if words:  # image plans have no argv and are not shell start commands
            starts.setdefault(posixpath.normpath(str(entry.get("root") or ".")), []).append(
                f"{words} …" if entry.get("partial") else words)
    declared: dict[str, dict] = {}  # the names of the command nodes a unit's files hold, in file order
    for node in nodes:
        for owner in owners_of(graph, ownership_file(node)):
            declared.setdefault(names.get(owner), {})[node["name"]] = None
    by_id = {one["id"]: one for one in found}
    inner = {one.get("name") for one in found}
    declared_edges: dict[str, set[str]] = {}
    for edge in graph.get("edges") or ():
        if edge.get("kind") == "declares" and edge.get("source") in by_id and edge.get("target") in by_id:
            target_name = by_id[edge["target"]].get("name")
            if target_name and target_name != by_id[edge["source"]].get("name"):
                declared_edges.setdefault(edge["source"], set()).add(target_name)
    uses = {
        one["id"]: sorted(
            (((set(one.get("dependencies") or ()) - set(one.get("external") or ())) & inner)
             | declared_edges.get(one["id"], set()))
            - {one.get("name")}
        )
        for one in found
    }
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
            "commands": list(declared.get(unit, ()))[:commands.LIST_ITEMS],
            "uses": uses[one["id"]][:commands.LIST_ITEMS],
            "used_by": sorted(other.get("name") for other in found
                              if one.get("name") in uses[other["id"]])[:commands.LIST_ITEMS],
        })
    return rows


def given(manifest: Path, *, graph=None, premap_record=None, nodes=None, entry_rows=None) -> dict:
    """The task's input from the records beside `manifest` (the static graph, the stack, the entries and the pre-map)
    and the project's command files (`_rows`: `nodes` and `entry_rows` where the caller holds them); nothing of the
    project is run."""
    manifest = Path(manifest)
    graph = commands._graph(manifest) if graph is None else graph
    record = premap_record if premap_record is not None else commands._premap(manifest)
    return {"schema": INPUT, "modules": _rows(manifest, graph, record, nodes, entry_rows)}


def line(row: dict) -> str:
    """A row as the model reads it: a JSON line of what it says, the graph's id and what is empty left out."""
    said = {key: value for key, value in row.items() if key != "id" and value not in (None, "", [], 0)}
    return json.dumps(said, ensure_ascii=False, separators=(",", ":")) + "\n"


def asked(given: dict, ask, project=None) -> dict | None:
    """The task's answer from its calls (see the module): None where calls were made and none was answered."""
    texts = commands._packed([line(row) for row in given.get("modules") or ()], commands.PIECE)
    answers = [ask(SYSTEM, OUTPUT, f"MODULES:\n{text}") for text in texts]
    if answers and all(answer is None for answer in answers):
        return None
    return {"modules": [one for answer in answers if answer for one in answer["modules"]]}


def check(given: dict, output: dict, project=None) -> tuple[dict, list[dict]]:
    """`output` with the graph's id on each answer; one for no module of the project, or a second one for a module,
    is dropped with its gap, and the modules left without one are told. What the model says of a module stands."""
    ids = {row["unit"]: row["id"] for row in given.get("modules") or ()}
    kept, gaps, seen = [], [], set()
    for index, one in enumerate(output["modules"]):
        why = ("is no module of the project" if one["unit"] not in ids else
               "is answered twice: the first answer stays" if one["unit"] in seen else None)
        if why:
            gaps.append(delegated_tasks.gap("box_modules_dropped", f"modules[{index}] ({one['unit'][:80]!r}) {why}"))
            continue
        seen.add(one["unit"])
        kept.append({"id": ids[one["unit"]], **one})
        if one.get("category") is not None or one.get("kind") is not None or one.get("surfaces") \
                or one["runnable"] is False:
            issues = validate_module_classification(one)
            if issues:
                gaps.append(delegated_tasks.gap(
                    "box_module_inconsistent",
                    f"modules[{index}] ({one['unit'][:80]!r}): {'; '.join(issues)}"[:delegated_tasks.GAP_TEXT]))
    unanswered = [unit for unit in ids if unit not in seen]
    gaps += [delegated_tasks.gap("box_modules_unanswered", detail) for detail in delegated_tasks.named(
        f"{len(unanswered)} modules have no answer and stay in: ", unanswered)]
    return {"modules": kept}, gaps


_ROW = {"type": "object", "required": ["unit", "id"],
        "properties": {"id": {"type": "string"}, "unit": {"type": "string"}}}
INPUT_SCHEMA = commands._object(schema={"const": INPUT}, modules={"type": "array", "items": _ROW})
TASK = delegated_tasks.Task(NAME, VERSION, OUTPUT, asked, check, input_schema=INPUT_SCHEMA)
BOX = TASK  # former Python API


def project(root: Path) -> None:
    """The task reads no file of the project: an answer is checked against the input alone."""
    return None


def _said(record: dict | None) -> dict:
    """The model's words on each module, by the graph's id: none where the record did not run."""
    if not isinstance(record, dict) or record.get("state") != "ran":
        return {}
    return {one["id"]: one for one in (record.get("output") or {}).get("modules") or ()}


def units(given: dict, record: dict | None) -> list[str]:
    """The units to keep when the selection is applied: every module but the ones the model said do not run, with a
    classification that agrees (`validate_module_classification`, whose issues `check` tells). What is not known stays
    in: a record that did not run, a module with no answer, a `false` its own classification contradicts or leaves
    open. The module at the project's root may be out: the commands written in the folders above a module are for the
    step after this one to read."""
    said = _said(record)
    return [row["unit"] for row in given.get("modules") or ()
            if (verdict := said.get(row["id"], {})).get("runnable") is not False
            or validate_module_classification(verdict)]


def registry(given: dict, record: dict | None) -> list[dict]:
    """The modules with all that is known of each: its row (preserving manifest `kind` and stack `surfaces`) plus
    the model's classification (`module_category`, `module_kind`, `module_surfaces`, `runnable`, `description`),
    None where it said nothing."""
    said = _said(record)
    out = []
    for row in given.get("modules") or ():
        verdict = said.get(row["id"], {})
        out.append({
            **row,
            "module_category": verdict.get("category"),
            "module_kind": verdict.get("kind"),
            "module_surfaces": verdict.get("surfaces"),
            "runnable": verdict.get("runnable"),
            "description": verdict.get("description"),
        })
    return out


def path(manifest: Path) -> Path:
    """The task's record beside `manifest`."""
    return Path(manifest).with_name(FILE)


def recorded(manifest: Path) -> dict:
    return delegated_tasks.recorded(path(manifest), TASK)


def _sources(given: dict) -> str:
    """The digest of what the task reads: its whole input."""
    return hashlib.sha256(json.dumps(given, sort_keys=True).encode("utf-8")).hexdigest()


def state(manifest: Path, *, graph=None, premap_record=None, environment=os.environ) -> str:
    """`fresh`, `stale` or `missing` for the record beside `manifest` (`delegated_tasks.state`)."""
    manifest = Path(manifest).resolve()
    try:
        sources = _sources(given(manifest, graph=graph, premap_record=premap_record))
    except (OSError, ValueError):
        return "stale"
    return delegated_tasks.state(TASK, path(manifest), sources, environment)


def ensure(manifest: Path, *, graph=None, premap_record=None, environment=os.environ, engine=None, read=None) -> dict:
    """The record beside `manifest` (`delegated_tasks.ensure`); `read` is the task's input (`given`) where the caller
    holds it."""
    manifest = Path(manifest).resolve()
    read = given(manifest, graph=graph, premap_record=premap_record) if read is None else read
    return delegated_tasks.ensure(TASK, path(manifest), _sources(read), lambda: read, None, environment=environment, engine=engine)
