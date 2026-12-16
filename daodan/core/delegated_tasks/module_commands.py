"""Command discovery v7, measured separately from the pipeline task: one call per unit on a text Daodan builds
(`prepared`), an answer that names a node, and its folder, words and place taken from the node (`check`). v7 is v6
with the project's CI (F1 of `docs/plans/avvio-guidato-dal-modello.md`): every job and step, with Daodan's verdict.

The text has three levels (the owner's rule, 5 December 2026). Prose and environment whole (`_around`): the README
files of the root, then the CI files and their verdicts (`_ci`), the same for every unit of a project (a prefix an
engine that caches pays once), then the README files of each folder above the unit and of the unit's own and the
example environment files of those folders; the other prose files of those folders are a list of paths and sizes
(`PROSE`). Build tool files as a graph of command nodes, those of the unit's own files with every line, and sources
as a map (`module_graph.text`). An answer may ask for more (`read`: a listed prose or CI file, a command file, the
lines of a source file of the skeleton or of one that imports a desktop toolkit): then, and only then, the unit has
one second call with them (`_requested`), whose answer replaces the first."""
from __future__ import annotations

import contextlib
import hashlib
import json
import posixpath
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath

from daodan.core import delegated_tasks
from daodan.core.delegated_tasks import commands, module_graph
from daodan.core.premap.command_nodes import entry_file, ownership_file
from daodan.formats import detection

COMMAND_FIELDS = ("root", "argv", "declared_in", "runner", "mode", "port", "surface", "needs_build")
ROW_ONLY = ("id", "unit", "entries", "starts", "commands")  # of a `runnable` row, not in a unit's META line
PARTS = ("build", "prepare")  # what a command may need first, each grounded like a command
CALL_CHARS = 60_000  # the safety limit of a call's text: what does not fit is left out and told as a gap
SOURCE_LINES = 200  # the lines of a source file the requests of a call are given
UNREAD = "values withheld"
CI_CHARS = commands.READ  # the CI files given whole, the same for every unit: past it a file is listed and may be asked
VERDICTS = {True: "yes", False: "no", None: "?"}  # Daodan's verdict on a CI job or step (`ci_jobs`)
SYSTEM_UNIT = {"id": "", "paths": ["."]}  # the unit "", what no module holds (`commands.entries`), as a module

_MADE = "gap: how the record was made (schema, digests, binding, sources, approvals), no evidence"
_GAPS = "gap: a record's gaps are not in the text; the command readers' give the task's box_evidence_partial"
_NOT = "gap: not in the text: "
_PART = "gap: in part: "  # a section holds some of it, and says what it leaves
# Where each field of the records of steps 3 to 6 reaches a unit's text: the section that holds it (`SECTIONS`), or a
# gap with why it does not. `record field`, and `record list[].field` for a field of each item of a list. A field a
# record adds has no place until this table gives it one (`tests/test_module_evidence.py`).
SECTIONS = ("README", "CI", "ENV", "PROSE", "UNIT", "ENTRY", "FOUND", "NODES", "VARS", "SKELETON", "MANIFESTS")
EVIDENCE = {
    # step 3, `stack_recognition`
    "stack.json found": "UNIT",  # its technologies, through `technologies.json`, and its desktop toolkit imports
    "stack.json tools": "gap: it chooses the pre-map's readers, whose facts are FOUND and NODES",
    "stack.json gaps": _GAPS,
    **dict.fromkeys(("stack.json schema", "stack.json inputs_digest", "stack.json inventory_digest", "stack.json ran",
                     "stack.json checkers"), _MADE),
    # step 4, `premap`: the facets of `premap.IDENTITY`
    "premap.json excluded": _NOT + "the paths the snapshot leaves out",
    "premap.json node_installations": _NOT + "the installed Node trees, which a start reads in the container",
    "premap.json node_declarations": _NOT + "the Node dependencies the lockfiles hold",
    "premap.json units": "UNIT",  # through the module graph: kind, manifest, folder
    "premap.json workspace": _NOT + "the workspace a unit belongs to; its manifest's commands are NODES",
    "premap.json toolchains": "UNIT",  # `tools`, through the module graph's toolchains
    "premap.json tests": "FOUND",
    "premap.json prepares": "FOUND",
    "premap.json starts": "FOUND",
    "premap.json builds": "FOUND",
    "premap.json command_files": "NODES",
    "premap.json targets": _NOT + "the platform targets an app may wait for",
    "premap.json services": _PART + "CI has the step that starts them, not what Compose resolves of them",
    "premap.json configured_services": _NOT + "the services Compose declares; Compose's commands are NODES",
    "premap.json workflow_triggers": "CI",
    "premap.json compose": "CI",
    "premap.json ci_builds": "CI",
    **dict.fromkeys(("premap.json ci_jobs", "premap.json ci_steps"),
                    _PART + "CI has each job's verdicts while the CI's room holds them; past it a count, and a gap "
                            "names the jobs"),
    "premap.json docker_builds": _NOT + "a Dockerfile's stages; MANIFESTS lists the Dockerfile, which may be asked",
    "premap.json profiles": _NOT + "the deployment profiles",
    "premap.json packages": _PART + "UNIT's libraries, through technologies.json: the first 20, and no Docker image",
    "premap.json package_graphs": _NOT + "the resolved dependency graphs",
    "premap.json gaps": _GAPS,
    "premap.json superseded": _GAPS,
    **dict.fromkeys(("premap.json schema", "premap.json binding", "premap.json egress", "premap.json inputs_digest",
                     "premap.json sources"), _MADE),
    # step 4, `module_derive`: the module graph
    "modules.json modules[].name": "UNIT",
    "modules.json modules[].id": "UNIT",  # its unit's name stands for it
    "modules.json modules[].kind": "UNIT",
    "modules.json modules[].paths": _PART + "UNIT has the first, its root",
    "modules.json modules[].manifests": "UNIT",  # the first; the others are NODES or MANIFESTS
    "modules.json modules[].description": "UNIT",
    "modules.json modules[].languages": "UNIT",
    "modules.json modules[].coverage": "UNIT",  # `files`
    "modules.json modules[].toolchains": "UNIT",
    "modules.json modules[].dependencies": "UNIT",  # `uses` and `used_by`, among the project's modules
    "modules.json modules[].evidence": "UNIT",  # its first two lines, as written
    "modules.json modules[].files": _PART + "SKELETON has what its entry files declare, 1500 characters at most; "
                                            "MANIFESTS and NODES its build files",
    "modules.json modules[].members": _NOT + "the members of a workspace, which are units of their own",
    "modules.json modules[].external": _NOT + "the packages outside the project it uses",
    "modules.json modules[].ecosystems": _NOT + "its package ecosystems; its toolchains are UNIT",
    "modules.json modules[].responsibility": _NOT + "what it is for, as the graph words it; UNIT has its description",
    **dict.fromkeys(("modules.json modules[].aliases", "modules.json modules[].conflicts",
                     "modules.json modules[].excluded", "modules.json modules[].location",
                     "modules.json modules[].named", "modules.json modules[].nature",
                     "modules.json modules[].provenance", "modules.json modules[].registered_by",
                     "modules.json modules[].status", "modules.json modules[].members_digest",
                     "modules.json modules[].gaps"), _NOT + "how the graph knows the module, no command"),
    "modules.json modules": "UNIT",
    "modules.json edges": _NOT + "the edges between modules; UNIT's uses and used_by are their dependencies",
    "modules.json gaps": _GAPS,
    **dict.fromkeys(("modules.json schema", "modules.json binding", "modules.json changes", "modules.json coverage",
                     "modules.json edges_stamp", "modules.json inputs_digest", "modules.json notes",
                     "modules.json premap_digest"), _MADE),
    # step 4, `technologies`
    "technologies.json modules[].technologies": "UNIT",  # and the surfaces they give
    "technologies.json modules[].libraries": "UNIT",
    "technologies.json modules[].frameworks": "UNIT",
    "technologies.json modules[].resolved_libraries": _NOT + "the resolved packages and their versions",
    "technologies.json modules[].services": _NOT + "the external services it uses",
    "technologies.json modules[].configured_services": _NOT + "the services Compose and the CI declare for it",
    "technologies.json modules[].tools": _NOT + "the tools the stack names; the graph's toolchains are UNIT",
    "technologies.json modules[].technology_evidence": _NOT + "the signs of each technology",
    **dict.fromkeys(("technologies.json modules[].id", "technologies.json modules[].name",
                     "technologies.json modules[].kind", "technologies.json modules[].paths",
                     "technologies.json modules[].languages", "technologies.json modules[].toolchains"),
                    "UNIT"),  # the module graph's, the same
    **dict.fromkeys(("technologies.json modules[].aliases", "technologies.json modules[].nature",
                     "technologies.json modules[].provenance"), _NOT + "how the graph knows the module, no command"),
    "technologies.json modules": "UNIT",
    "technologies.json technologies": "UNIT",
    "technologies.json units": _NOT + "the technologies of each build unit; UNIT gives its module's",
    "technologies.json configured_services": _NOT + "the services Compose and the CI declare",
    "technologies.json mentioned": _NOT + "the technologies only prose mentions; the README files are given whole",
    "technologies.json gaps": _GAPS,
    **dict.fromkeys(("technologies.json schema", "technologies.json checkers", "technologies.json inputs_digest",
                     "technologies.json manifest", "technologies.json root", "technologies.json stack_digest",
                     "technologies.json target"), _MADE),
    # step 6, `entry_points`: the facets of `entry_points.IDENTITY`
    "entry-points.json noir_entries": _NOT + "the HTTP routes Noir finds: a route is no start (`commands.entries`)",
    "entry-points.json framework_entries": _PART + "ENTRY has the entries that start something; a route is no start",
    "entry-points.json gaps": _GAPS,
    **dict.fromkeys(("entry-points.json schema", "entry-points.json binding", "entry-points.json bound",
                     "entry-points.json egress", "entry-points.json inputs_digest", "entry-points.json sources"),
                    _MADE),
    # step 5, `engine-edges.sqlite` (`edge_store`)
    "engine-edges edges": _NOT + "the calls between symbols; SKELETON gives what the entry files declare",
    "engine-edges holes": _NOT + "the calls the analyzers did not resolve",
    "engine-edges externals": _NOT + "the calls into packages outside the project",
    "engine-edges meta": _MADE,
}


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
    line = commands._null({"type": "integer"})
    asked = commands._object(path=text, **{"from": line, "to": line})
    return commands._object(commands={"type": "array", "items": item}, gaps=fields["gaps"],
                            read={"type": "array", "items": asked})


OUTPUT = _schema()
SYSTEM = (
    "You give, for one module of a software project, how it starts in development and how its tests run. You have "
    "no tools. The text opens with files given whole, each under `=== path ===`, each line after its number: the "
    "README files of the root; the project's CI files, then CI: each job (`file#jobs.<id>`, or `file#<id>` of "
    "GitLab) with Daodan's verdict on it (yes: it runs on Daodan's Ubuntu, no: on another system, ?: Daodan cannot "
    "tell, by a condition, a container, a runner or tags it does not resolve) and after `steps` its steps' in order, "
    "and a CI file not shown with its size; the README files "
    "of the folders above the module and of the module, then their example environment files (ENV names one not "
    "read). PROSE lists the other documents there, path and size, not shown. Then UNIT, a "
    "JSON line of what is known of the module, manifest lines (`path:line| text`), ENTRY (the processes that start "
    "it), FOUND (what the build tool readers found: `id | words | root | place`), NODES, VARS, SKELETON (what its "
    "entry files declare, each after its line) and MANIFESTS (its build files with no NODES, path and size, not "
    "shown).\n"
    "NODES are the commands the project's files declare. A `==` header gives a file, how its nodes run, their "
    "folder and provenance (a static node resolves nothing: VARS holds the definitions as written); `in UNIT` marks "
    "the module's own file. A node is `name(params) @line`, then `needs` (nodes it runs first), `[starts:N]` (the "
    "FOUND command it is), `*` (it names the module or runs a node that does), its description, the lines it runs "
    "(all in the module's own file) and `+N` for the others; `call:` gives its invocation where the header does "
    "not; `also:` lists more nodes by name.\n"
    "- Give one development start per interface the module serves (surface; null where it has none of its own: an "
    "API or backend, even one another module's page calls, a worker, a command line started with its help or "
    "version) and one test command (runner its test tool). A node of a parent folder that runs this module is its "
    "command; a parent's test of the whole project is the test of a module with none of its own.\n"
    "- Answer with node: `<file>:<name>` as written, or a FOUND id; args the words for what the node leaves open (a "
    "parameter, a service). Root, argv, declared_in and has come from the node: leave them null, argv empty.\n"
    "- premap_id: the FOUND id this command confirms or replaces, else null.\n"
    "- build: the command a start needs first (needs_build, a build node, an image built before `up`), a node "
    "where one is; prepare: a setup command a start or test needs. No dependency install, no standalone build.\n"
    "- With no node: a command a README line writes has source project, its root, argv as the line writes it, "
    "declared_in that path:line and has its text; a tool's own command has source convention, declared_in the "
    "manifest line that makes it apply and has its text; else source proposal, declared_in null, rests_on the "
    "path:line places it is built from, and why.\n"
    "- read: empty, unless a start or test cannot be settled from this text. Then the lines to read, each a path "
    "with from and to (null for the whole file): a PROSE, CI or MANIFESTS file, a NODES file (a node cut or by name), "
    "or a SKELETON file from an entry's line (200 lines a file at most). You are asked once more with them under "
    "READ and your commands as SO FAR: that answer replaces this one; its read is not followed.\n"
    "- Never invent a flag, file, script or port. A module that does not start or has no tests: a gap with kind "
    "and why."
)


def premap_id(kind: str, index: int) -> str:
    return f"{kind}:{index}"


def _found(record: dict) -> dict:
    """The pre-map's commands by id; a test, which has a runner and its arguments, gets their words as argv. An image
    plan with no argv is internal to the container runner and stays out without shifting later pre-map ids."""
    return {premap_id(kind, index): {
        **{field: entry[field] for field in COMMAND_FIELDS if field in entry}, "kind": kind,
        "argv": entry.get("argv") or [*str(entry.get("runner") or "").split(), *(entry.get("args") or ())]}
            for kind in (*commands.ASKED, "builds") for index, entry in enumerate(record.get(kind) or ())
            if isinstance(entry, dict)
            and not (kind == "starts" and entry.get("mode") == "image" and not entry.get("argv"))}


def _parents(root: str) -> set[str]:
    path = PurePosixPath(root)
    return {path.as_posix(), *(parent.as_posix() for parent in path.parents)}


def _nodes(project: commands.Project, manifest: Path, store, record=None) -> tuple[list[dict], dict, list[str]]:
    """Prefer the pre-map's native listings. Fill absent or partial listings with static evidence."""
    from daodan.core import premap
    from daodan.core.premap import command_nodes, compose, dockerfile, npm_lock, npm_start
    from daodan.core.snapshot_store import inventory_digest

    context = premap.Context(manifest, store)
    record = commands._premap(manifest) if record is None else record
    if record.get("binding"):
        record = command_nodes.bound(record, (inventory_digest(store), store["root"]))
    native = command_nodes.listings(record, project.text)
    managers = npm_start.named(npm_lock.manifests(context))
    nodes, variables, gaps = [], {}, []
    sources = {source.NAME for source in premap.SOURCES if getattr(source, "COMMAND_NODES", False)}
    for gap in record.get("gaps") or ():
        source = (gap.get("source") or "").partition("@")[0]
        if source == dockerfile.NAME and not compose.is_compose_file(gap.get("path") or ""):
            continue  # Standalone Dockerfile parsing has no command listing.
        if source in sources and gap.get("kind") in {
                "model_not_run", "model_failed", "model_partial", "source_failed", "source_unavailable",
                "command_origin_missing"}:
            path = gap.get("path") or gap["source"]
            gaps.append(f"{path}: {gap['detail']}")
    for rel in sorted(project.files):
        listing = native.get(rel)
        if listing and listing["lost"]:
            gaps.append(f"{rel}: some listed commands cite a file that has changed or cannot be read")
        observed = listing["nodes"] if listing else []
        if command_nodes.reader(rel) is None:
            nodes += observed
            continue
        text = project.text(rel)
        if text is None:
            gaps.append(f"{rel}: not readable")
            continue
        runner = (npm_start.runner(posixpath.dirname(rel) or ".", context.inventory, managers)
                  if posixpath.basename(rel) == "package.json" else "npm")
        found, variables[rel], unread = command_nodes.read(rel, text, npm=runner)
        if listing is None or listing["partial"] or listing["lost"]:
            kept = {node["id"] for node in observed}
            nodes += [one for one in found if one["id"] not in kept]
            gaps += [f"{rel}: {gap}" for gap in unread]
        nodes += observed
    return nodes, variables, gaps


def _readme(rel: str) -> bool:
    """A file name has no grammar: a README is the file whose name starts with the word, in any case."""
    return posixpath.basename(rel).lower().startswith("readme")


def _prose(rel: str) -> bool:
    """Whether the file is prose: a name Linguist's catalogue gives the type `prose` (`formats.detection`: Markdown,
    reStructuredText, AsciiDoc, plain text), or a README with no suffix, which no catalogue lists. The snapshot
    cannot say: it gives such a file no language (`files.header` language null, as every file it does not parse)."""
    path = PurePosixPath(rel)
    return any(detection.linguist_type(name) == "prose" for name in detection.linguist_name(path)) or (
        not path.suffix and _readme(rel))


def _environment(root: Path) -> tuple[dict[str, list[tuple[str, str | None]]], str | None]:
    """Scan tracked environment files in full. Only a verified example contributes text to a prompt."""
    from daodan import secrets
    from daodan.core import container, secret_mask, source_files

    found: dict[str, list] = {}
    tracked, why = source_files.git_tracked(root)
    missing = [f"environment files not found: {why}"] if why else []
    for rel, example in secrets.filter_env_paths(tracked):
        body = None
        try:
            data, _ = secret_mask.read_env(root, rel)
            if example:
                body = data.decode("utf-8-sig")
        except container.Gap as gap:
            missing.append(gap.cause)
        except (OSError, ValueError):
            continue  # never follow links, even from a tracked example
        found.setdefault(posixpath.dirname(rel) or ".", []).append((rel, body))
    return found, ". ".join(missing) or None


def _around(folders: list[str], documents: dict, environment: dict, sizes: dict, text, room: int) -> dict:
    """What a unit reads before its graph, `folders` from the project's root down to its own: `text`, the README
    files whole, then the example environment files whole, each line after its number, while `room` characters hold
    them, and `PROSE`, the other prose files by path and size (no list of names says which matter: the model
    asks); `prefix`, the characters of the root's README files, which the call's limit alone bounds, whatever the
    unit, so that they are the same for every unit; `whole`, the files given whole; `left`, those that did not fit;
    `more`, the prose files past the list's `FACT_ITEMS`; `listed`, the files an answer may ask for."""
    blocks, whole, left, listed, prefix = [], [], [], {}, 0
    files = [(rel, True) for folder in folders for rel in documents.get(folder, ()) if _readme(rel)]
    files += [(rel, body) for folder in folders for rel, body in environment.get(folder, ())]
    for rel, body in files:
        document = body is True
        first = document and (posixpath.dirname(rel) or ".") == folders[0]
        body = text(rel) if document else body
        if document and body is None:
            continue
        block = f"=== {rel} ===\n{commands._numbered(body)}" if body is not None else f"ENV: {rel} {UNREAD}\n"
        if len(block) > (CALL_CHARS - prefix if first else room):  # the root's: whatever the unit, so the same
            left.append(rel)
            listed.update({rel: sizes.get(rel, len(block))} if document else {})  # a README may still be asked
            continue
        room -= len(block)
        blocks.append(block)
        whole += [rel] if body is not None else []
        prefix += len(block) if first else 0
    others = [rel for folder in folders for rel in documents.get(folder, ()) if not _readme(rel)]
    listed.update({rel: sizes.get(rel, 0) for rel in others[:commands.FACT_ITEMS]})
    more = others[commands.FACT_ITEMS:]  # a count in the text, and a gap that names them
    index = [f" {rel} {size}\n" for rel, size in listed.items()] + ([f" +{len(more)}\n"] if more else [])
    return {"text": "".join([*blocks, *(["PROSE:\n", *index] if index else [])]), "prefix": prefix, "whole": whole,
            "left": left, "more": more, "listed": listed}


def _ci(record: dict, files, text, sizes: dict, room: int = CI_CHARS) -> dict:
    """The CI files whole, each line after its number, then `CI`: Daodan's verdict on each job and its steps
    (`ci_jobs`: GitHub's evaluator in the container, a GitLab job's conditions), each file not given whole by path
    and size and one with no verdict; all of it within `room` characters, the lines past it a count (`+N`). The same
    for every unit: no rule says which jobs serve which module, the model reads them. The files are those Renovate
    reads (`renovate.ci_file`) and those the jobs cite; `listed` those an answer may ask for, `left` the files and
    jobs past the room and `unread` the files the snapshot cannot read, which gaps name."""
    from daodan.core.premap import renovate

    jobs = [job for job in record.get("ci_jobs") or () if isinstance(job, dict) and job.get("declared_in")]
    judged = {job["declared_in"].partition("#")[0] for job in jobs}
    blocks, lines, whole, left, unread, listed = [], [], [], [], [], {}
    room -= len("CI:\n +99999\n")  # the list's header, and the count of its lines past the room
    bounded = room >= 0  # else not even the count fits: the CI gives nothing, and every name is left
    for rel in sorted({*judged, *filter(renovate.ci_file, files)}):
        body = text(rel)
        block = None if body is None else f"=== {rel} ===\n{commands._numbered(body)}"
        if block is not None and len(block) <= room:
            room -= len(block)
            blocks.append(block)
            whole.append(rel)
        elif body is None:
            unread.append(rel)
            lines.append((rel, f" {rel} not readable"))
        else:
            left.append(rel)
            listed[rel] = sizes.get(rel, len(body))
            lines.append((rel, f" {rel} {listed[rel]}"))
        lines += [] if rel in judged else [(rel, f" {rel} no verdict")]
    lines += [(job["declared_in"], f" {job['declared_in']} {VERDICTS.get(job.get('ubuntu'), '?')}"
               + (" steps " + " ".join(VERDICTS.get(step, "?") for step in job["steps"]) if job.get("steps") else ""))
              for job in jobs]
    said = []
    for _, line in lines:
        if len(line) + 1 > room:
            break
        room -= len(line) + 1
        said.append(line)
    past = [name for name, _ in lines[len(said):] if name not in (*left, *unread)]
    left += list(dict.fromkeys(past))
    said += [f" +{len(lines) - len(said)}"] if bounded and len(said) < len(lines) else []
    return {"text": "".join([*blocks, *(["CI:\n", *(line + "\n" for line in said)] if said else [])]),
            "whole": whole, "left": left, "unread": unread, "listed": listed}


def _manifests(files: dict[str, int], known: set[str], shown: set[str]) -> dict[str, int]:
    """The unit's build files (`files`, path and size) that no shown node comes from: a manifest of a module of the
    graph (`known`) or a file the snapshot records as a build file by its name (`source_files.is_build_file`); the
    text lists the first `FACT_ITEMS`. A format with no command reader (`deps.edn`, `build.zig`) is read only where an
    answer asks."""
    from daodan.core import source_files

    found = [rel for rel in sorted(files) if rel not in shown
             and (rel in known or source_files.is_build_file(posixpath.basename(rel)))]
    return {rel: files[rel] for rel in found}


def _meta(row: dict, tools: list[str], stack: dict, gui=()) -> str:
    """A unit's facts as one JSON line: the runnable step's row, its tools with their versions, the stack step's
    technologies and libraries (`name version`) and the desktop toolkit imports of its files (`gui`); what is empty
    left out."""
    libraries = [" ".join(filter(None, (one.get("name"), one.get("version")))) for one in stack.get("libraries") or ()
                 if isinstance(one, dict)]
    more = len(libraries) - commands.LIST_ITEMS
    said = {**{key: value for key, value in row.items() if key not in ROW_ONLY},
            "tools": tools, "technologies": (stack.get("technologies") or [])[:commands.LIST_ITEMS],
            "libraries": [*libraries[:commands.LIST_ITEMS], *([f"+{more}"] if more > 0 else [])],
            "gui_imports": list(gui)}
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
    """Each selected unit's text (`_around` with `_ci` after the root's README files, then `module_graph.text`), what
    its answer may cite and what it may ask to read, from the records beside `manifest`, the project's command files,
    its CI and its prose; None selects all units, the system unit "" (`SYSTEM_UNIT`) among them where it holds a file,
    an entry or a pre-map command whose folder no module holds. Nothing of the project runs. The evidence is computed
    here, from what steps 3 to 6 hold (`EVIDENCE`), and has no record of its own: `digest`, the hash of a unit's text
    and of the files it may ask for (`_digest`), is what a record made from it is keyed by. The text is the project's
    data: The secret check masks it before any call, and a call whose text cannot be masked is not sent
    (`delegated_tasks.run`). The root's README files and the CI come first, the same for every unit and within the
    call's `CALL_CHARS`."""
    from daodan.core import technologies
    from daodan.core.delegated_tasks import runnable
    from daodan.core.entry_points import flow_entries
    from daodan.core.modules import owners_of
    from daodan.core.snapshot_store import open_snapshot

    manifest = Path(manifest).resolve()
    graph = commands._graph(manifest) if graph is None else graph
    graph = {**graph, "modules": graph.get("modules") or []}  # `owners_of` reads it: a graph not loaded has none
    record = commands._premap(manifest) if premap_record is None else premap_record
    names = commands._units(graph)
    selected = set(names.values() if units is None else units)
    modules = {}
    for one in commands._physical(graph):
        if names[one["id"]] in selected:
            modules.setdefault(names[one["id"]], one)
    if not modules and units is not None and "" not in selected:
        yield {"modules": {}, "evidence_partial": None}, None
        return
    stack = {one["id"]: one for one in technologies.recorded(manifest).get("modules") or () if isinstance(one, dict)}
    entry_rows, _ = flow_entries.evidence(manifest)
    entries = commands.entries(manifest, graph, rows=entry_rows)
    found = _found(record)
    # the system unit's FOUND: the facts whose folder no module holds, as `commands.entries` places a file
    loose = {key: fact for key, fact in found.items()
             if not owners_of(graph, posixpath.normpath(fact.get("root") or "."))}
    gui = commands._gui(manifest, record)
    with commands._read(manifest, graph, include_source=True) as (project, index, _marks, why), \
            open_snapshot(manifest) as store:
        if "" in selected or units is None and (index.get("") or entries.get("") or loose):
            modules[""] = SYSTEM_UNIT
        names = {**names, "": ""}  # `SYSTEM_UNIT`'s id
        sizes = {rel: size for held in index.values() for rel, size in held.items()}
        documents: dict[str, list[str]] = {}
        for rel in sorted(filter(_prose, project.files)):
            documents.setdefault(posixpath.dirname(rel) or ".", []).append(rel)
        environment, untracked = _environment(Path(store["root"]))
        unnamed = [rel for held in environment.values() for rel, body in held if body is None]
        # the root's README files and the CI, the same head of every unit, within the call: what they take is no room
        # of its own nodes
        head = _around(["."], documents, {}, sizes, project.text, 0)["prefix"]
        ci_room = min(CI_CHARS, CALL_CHARS - head)
        ci = _ci(record, project.files, project.text, sizes, ci_room)
        head += len(ci["text"])
        semantic = module_graph.available(store.connection)
        graphs = module_graph.collect(store.connection if semantic else None, graph, names, entry_rows)
        nodes, variables, unread = _nodes(project, manifest, store, record)
        rows = {row["unit"]: row for row in runnable._rows(manifest, graph, record, nodes)}
        # the modules, as the per-unit task's header names them for the whole system
        rows[""] = {"root": ".", "modules": [f"{one['name']} @{one['root']}" for one in commands._modules(graph)]}
        linked = module_graph.links(nodes)
        known = {rel for module in graph.get("modules") or () for rel in module.get("manifests") or ()}
        inputs = {}
        for name, one in modules.items():
            module = commands._module(one)
            tools = sorted({f"{tool['tool']}@{tool['version']}" if tool.get("version") else tool["tool"]
                            for tool in one.get("toolchains") or () if isinstance(tool.get("tool"), str)})
            roots = _parents(module["root"])
            candidates = loose if name == "" else {key: fact for key, fact in found.items()
                                                   if posixpath.normpath(fact.get("root") or ".") in roots}
            pool = module_graph.subgraph(nodes, linked, one, graph, names)
            declared = module_graph.skeleton(store, graphs[name])
            facts = list(candidates.items())
            signs = commands.gui_signs(gui, index.get(name, {}))
            text, citable, shown = module_graph.text(
                name or commands.WHOLE,
                _meta(rows[name], tools, stack.get(one["id"], {}), signs[:commands.HEAD_ITEMS]),
                _evidence(one, project.text), entries.get(name, []), dict(facts[:commands.HEAD_ITEMS]), pool,
                variables, declared, CALL_CHARS - head)
            from_nodes = {path for node in pool["nodes"]
                          for path in (node["file"], entry_file(node), ownership_file(node))}
            files = _manifests(index.get(name, {}), known, from_nodes)
            built = dict(list(files.items())[:commands.FACT_ITEMS])
            text += "".join(["\nMANIFESTS:", *(f"\n {rel} {size}" for rel, size in built.items())]) if built else ""
            cut = [node["id"] for node in pool["nodes"] if node["id"] in pool["own"] and node["id"] not in shown]
            folder = PurePosixPath(posixpath.normpath(module["root"]))
            above = [parent.as_posix() for parent in (*reversed(folder.parents), folder)]
            around = _around(above, documents, environment, sizes, project.text,
                             CALL_CHARS - len(text) - len(ci["text"]))
            # what an answer may ask: a listed file or a command file in any lines, a file of the skeleton or one
            # that imports a desktop toolkit in few
            readable = {**{line: False for line in declared if line in project.files},
                        **{sign["path"]: False for sign in signs[:commands.HEAD_ITEMS]},
                        **{node["file"]: True for node in pool["nodes"]}, **{rel: True for rel in around["listed"]},
                        **{rel: True for rel in built}, **{rel: True for rel in ci["listed"]}}
            shared = around["prefix"] + len(ci["text"])  # the root's README files, then the CI
            whole = around["text"][:around["prefix"]] + ci["text"] + around["text"][around["prefix"]:] + text
            # what the text does not give, a gap names with why: by file, node or FOUND id
            left = {f"past the {CALL_CHARS} characters of a call": [*around["left"], *cut],
                    f"past the {ci_room} characters the CI is given": ci["left"], "not readable": ci["unread"],
                    f"past the {commands.HEAD_ITEMS} facts of FOUND": [key for key, _ in facts[commands.HEAD_ITEMS:]],
                    f"past the {commands.HEAD_ITEMS} desktop toolkit imports": [
                        sign["path"] + (f":{sign['line']}" if sign["line"] else "")
                        for sign in signs[commands.HEAD_ITEMS:]],
                    f"past the {commands.FACT_ITEMS} files of a list": [*around["more"],
                                                                         *list(files)[commands.FACT_ITEMS:]]}
            inputs[name] = {"module": {**module, "tools": tools}, "found": candidates,
                            "text": whole, "nodes": citable, "shown": shown, "readable": readable,
                            "before": len(around["text"]) + len(ci["text"]), "prefix": shared,
                            "whole": [*around["whole"], *ci["whole"]],
                            "left": {why: names for why, names in left.items() if names},
                            "digest": _digest(whole, readable, project.text)}
        missing = [*(["the snapshot has no import graph or PageRank"] if not semantic else []),
                   *(["command files not read whole: " + "; ".join(unread)] if unread else []),
                   *([f"{', '.join(unnamed)} {UNREAD}, their variable names not known"] if unnamed else []),
                   *([untracked] if untracked else [])]
        yield {"modules": inputs, "evidence_partial": ". ".join(filter(None, [why, *missing])) or None}, project


def _digest(whole: str, readable, text) -> str:
    """The hash of a unit's text and of each file an answer may ask to read, which the text may give by path and
    size alone: an edit that keeps a file's size changes it too."""
    digest = hashlib.sha256(whole.encode())
    for rel in sorted(readable):
        digest.update(f"\0{rel}\0{text(rel)}".encode())
    return digest.hexdigest()


def _named(head: str, names: list[str]) -> list[str]:
    """`head` and `names` in as many details of a gap's `GAP_TEXT` characters as they take, each name whole in one."""
    details, said = [], []
    for item in names:
        if said and len(head) + len(", ".join([*said, item])) > delegated_tasks.GAP_TEXT:
            details.append(head + ", ".join(said))
            said = []
        said.append(item)
    return [detail[:delegated_tasks.GAP_TEXT] for detail in [*details, *([head + ", ".join(said)] if said else [])]]


def _requested(unit: dict, requests: list[dict], text) -> tuple[str, list[str]]:
    """The lines an answer asked to read (`read`), each file under its path and each line after its own number, and
    what was not given, and why: a path the unit's text does not offer (`readable`), lines the file has not or the
    call gave already, those of a source file past the `SOURCE_LINES` a call gives of it, what the call's
    `CALL_CHARS` characters do not hold."""
    room, blocks, notes, given = CALL_CHARS - len(unit["text"]) - commands.FOUND_CHARS, [], [], {}
    for one in requests:
        path, whole = one["path"], unit["readable"].get(one["path"])
        body = None if whole is None else text(path)
        if body is None:
            notes.append(f"{path!r} is no file this module's text offers to read")
            continue
        lines, seen = body.splitlines(keepends=True), given.setdefault(path, set())
        first, last = max(one["from"] or 1, 1), min(one["to"] or len(lines), len(lines))
        asked = [number for number in range(first, last + 1) if number not in seen]
        if not whole and len(asked) > SOURCE_LINES - len(seen):
            asked = asked[:SOURCE_LINES - len(seen)]
            notes.append(f"{path}: a source file is read {SOURCE_LINES} lines a call, " +
                         (f"to line {asked[-1]}" if asked else f"not lines {first} to {last}"))
        elif not asked:
            notes.append(f"{path}: no lines {one['from']} to {one['to']}"
                         + (" but those given already" if seen else ""))
        if not asked:
            continue
        seen.update(asked)
        block = f"=== {path} ===\n" + "".join(commands._numbered(lines[number - 1], number) for number in asked)
        if len(block) > room:
            cut = room > len(path) + 9  # the room holds the file's head line
            notes.append(f"{path}: over the {CALL_CHARS} characters of a call, {'cut' if cut else 'left out'}")
            block = commands._pieces(block, room)[0] if cut else ""
        room -= len(block)
        blocks.append(block)
    return "".join(blocks), notes


def _unit(unit: dict, ask, text) -> tuple[dict | None, list[str]]:
    """A unit's answer and what it asked to read and was not given. One call; a second one, on the same text with
    the lines asked (`READ`) and the first answer's commands (`SO FAR`), only where the first asks to read
    something the unit may: its answer replaces the first, and what it asks is not followed."""
    answer = ask(SYSTEM, OUTPUT, unit["text"])
    if not answer or not answer["read"]:
        return answer, []
    more, notes = _requested(unit, answer["read"], text)
    if not more:
        return answer, notes
    found = " | ".join(f"{one['kind']} {one['node'] or ' '.join(one['argv'])}" for one in answer["commands"])
    again = ask(SYSTEM, OUTPUT, f"{unit['text']}\nREAD:\n{more}SO FAR: {found[:commands.FOUND_CHARS] or '-'}")
    return again or answer, notes


def asked(given: dict, ask, project: commands.Project | None) -> dict | None:
    """A unit's calls (`_unit`), `WORKERS` units side by side: None where calls were made and none was answered.
    `unread` is what the answers asked to read and were not given."""
    units = sorted(given["modules"].items())
    if project is None:
        return {"commands": [], "gaps": []}
    with ThreadPoolExecutor(commands.WORKERS) as pool:
        answers = list(pool.map(lambda item: _unit(item[1], ask, project.text), units))
    if units and all(answer is None for answer, _ in answers):
        return None
    return {**{field: [{**row, "unit": name} for (name, _), (answer, _notes) in zip(units, answers) if answer
                       for row in answer[field]] for field in ("commands", "gaps")},
            "unread": [f"{name or commands.WHOLE}: {note}" for (name, _), (_answer, notes) in zip(units, answers)
                       for note in notes]}


def repeated(given: dict) -> int:
    """The characters of the units' texts that repeat a text already sent: the root's README files and the CI
    (`prefix`), the same at the head of every unit of the project, but once."""
    sizes = [unit["prefix"] for unit in given["modules"].values()]
    return sum(sizes) - max(sizes, default=0)


def _identity(one: dict) -> tuple:
    return (one["kind"], commands._folder(one.get("root") or "."), tuple(one.get("argv") or ()))


def _trusted(candidates: dict, one: dict, kind: str) -> bool:
    key = _identity({**one, "kind": kind})
    return bool(one.get("declared_in")) and any(
        _identity(fact) == key and fact.get("declared_in") == one["declared_in"] for fact in candidates.values())


def _part_failed(nodes: dict, facts: dict, grounds, part: dict, kind: str) -> tuple[dict, str | None]:
    """`part` (a command, a build or a prepare) with its folder, words and place, and why it does not hold. One that
    names a node takes them from the node, whatever the answer wrote there or of its grounds (`has`, `rests_on`,
    `why`: emptied); with no node it is a cited line or a proposal (`_Grounds.command`), and one cited from a prose
    file has its words in the lines it cites."""
    if part["node"] is not None:
        node = nodes.get(part["node"])
        if node is None:
            return part, f"{part['node']!r} is no node of this module's text"
        part = {**part, "root": node["root"], "argv": [*node["call"], *part["args"]], "source": "project",
                "declared_in": node["declared_in"], "has": None, "rests_on": [], "why": None}
    trusted = part["node"] is not None or _trusted(facts, part, kind)
    if why := grounds.command({"port": None, **part}, trusted=trusted):
        return part, why
    if not trusted and part["source"] == "project" and _prose(grounds.lines(part["declared_in"])[0]) and (
            not grounds.cited(part["declared_in"], " ".join(part["argv"]))):
        return part, f"{part['declared_in']!r} does not write {' '.join(part['argv'])!r}"
    return part, None


def _settled(unit: dict, grounds, one: dict) -> tuple[dict, str | None, str | None]:
    """`one` as it is kept, why it is not, and why its prepare is not. The command and each part hold as
    `_part_failed` says. A build that does not hold drops the command, which needs it; a prepare that does not hold
    drops itself alone, and the command stays without it. The status is derived from the pre-map fact of its kind it
    cites, else the one its node is: none is `added`, the same invocation `confirmed`, another `corrected`."""
    nodes, facts = unit["nodes"], unit["found"]
    kept, unprepared = {key: value for key, value in one.items() if key not in ("node", "args")}, None
    for field in (None, *PARTS):
        part = one if field is None else one[field]
        if part is None:
            continue
        label = f"{field}: " if field else ""
        if field == "build" and one["kind"] != "starts":
            return one, "only a start can have a build", None
        part, why = _part_failed(nodes, facts, grounds, part, field + "s" if field else one["kind"])
        if why and field == "prepare":
            kept, unprepared = {**kept, "prepare": None}, label + why
            continue
        if why:
            return one, label + why, None
        said = {key: value for key, value in part.items() if key not in ("node", "args")}
        kept = {**kept, **said} if field is None else {**kept, field: said}
    cited = one["premap_id"], nodes.get(one["node"], {}).get("premap")  # the answer's, else its node's own
    key = next((key for key in cited if key in facts and facts[key]["kind"] == one["kind"]), None)
    status = "added" if key is None else "confirmed" if _identity(kept) == _identity(facts[key]) else "corrected"
    return {**kept, "premap_id": key, "status": status}, None, unprepared


def check(given: dict, output: dict, project: commands.Project | None) -> tuple[dict, list[dict]]:
    """`output` with each command settled (`_settled`) or dropped with its gap (a prepare that does not hold is
    dropped alone, with its gap); for a unit, kind and surface the
    best stays (node-backed, then cited, then proposal; the first given of a tie); the same invocation is one
    command of all its modules, a different build or prepare among them a gap. What a unit's text left out (`left`:
    a README, a CI file or job, the lines of a node of its own files, a FOUND fact, a prose or build file past its
    list), each name in a gap with why (`_named`), and what an answer asked to read and was not given (`unread`) are
    gaps too."""
    grounds = commands._Grounds({}, project, exact_manifests=True)
    gaps = []
    if given.get("evidence_partial"):
        gaps.append(delegated_tasks.gap("box_evidence_partial", str(given["evidence_partial"])[:delegated_tasks.GAP_TEXT]))
    for name, unit in sorted(given["modules"].items()):
        said = name or commands.WHOLE
        gaps += [delegated_tasks.gap("box_evidence_partial", detail) for why, names in (unit.get("left") or {}).items()
                 for detail in _named(f"{said}: not in its text, {why}: ", names)]
        if len(unit["text"]) > CALL_CHARS:  # what a text keeps whatever its room: UNIT, ENTRY, FOUND and the lists
            detail = f"{said}: its text is {len(unit['text'])} characters, over the {CALL_CHARS} of a call"
            gaps.append(delegated_tasks.gap("box_evidence_partial", detail))
    gaps += [delegated_tasks.gap("box_read_dropped", note[:delegated_tasks.GAP_TEXT]) for note in output.get("unread", ())]
    chosen = {}
    for one in output["commands"]:
        rank = 0 if one["node"] is not None else 2 if one["source"] == "proposal" else 1
        one, why, unprepared = _settled(given["modules"][one["unit"]], grounds, one)
        said = one["unit"] or commands.WHOLE
        if why:
            gaps.append(delegated_tasks.gap("box_commands_dropped", f"{said}: {why}"[:delegated_tasks.GAP_TEXT]))
            continue
        if unprepared:
            detail = f"{said}: {unprepared}; the {one['kind']} command stays without it"
            gaps.append(delegated_tasks.gap("box_commands_dropped", detail[:delegated_tasks.GAP_TEXT]))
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
        gaps.append(delegated_tasks.gap("box_prerequisite_conflict", detail[:delegated_tasks.GAP_TEXT]))
    gaps_by_unit = {(gap["unit"], gap["kind"], gap["why"]): gap for gap in output["gaps"]}
    return {"commands": list(joined.values()), "gaps": list(gaps_by_unit.values())}, gaps


TASK = delegated_tasks.Task(commands.NAME, 6, OUTPUT, asked, check)
BOX = TASK  # former Python API
