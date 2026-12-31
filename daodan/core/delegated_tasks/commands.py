"""The delegated task `commands`: how the dynamic step prepares, starts and tests each module.

Daodan knows the modules (the static graph) and finds what it can on its own: the pre-map reads each build tool's
configuration with the tool's own reader (`premap`: npm scripts, `[project.scripts]`, `cargo metadata`, `go list`,
MSBuild, Gradle, Maven, Compose, the CI) and states starts, tests and installations. The model confirms them, corrects
them, or builds the ones missing from the module's files. Input (`INPUT`, `given`), nothing of the project run:
`modules`, the modules of the graph a file can belong to (`modules.owners_of`), each a unit (`unit`: its name, its
folder where another has the same name), its folder, manifest and tools; `entries`, the processes that start each one
(`find_entry_points` and the pre-map: one line each, no route); `found`, the pre-map's commands as words
(`FOUND`), and `evidence`, the index of the files that may write a command, by unit ("" the whole system for what no
module holds): each a path and its size, no text. They are the project's files no code analyzer reads (manifests, CI,
containers, launch configurations, documents): the snapshot's without a language, and the text files Git tracks that
the snapshot does not record (`docker/redis.conf`, `.idea/shop.iml`). In units whose sources import
a desktop toolkit (`stack_recognition.imports`), `gui_imports` locates each import and the index includes the unit's
sources of that language. `evidence_partial` explains a missing Git listing.

The calls (`asked`), a unit at a time and `WORKERS` units side by side, each of at most `PIECE` characters, on the
unit's header (`header`: its module line, its entries and what the pre-map found): where its files fit in `READ`
bytes they are all read, else a `pick` call on the index chooses which; then `read` calls on them, each line after
its number, as many files a call as it holds (a longer file in pieces); a pick that names no file of the index reads
the index in its order. The last call of a unit says so (`LAST`) with what the earlier ones gave (`SO FAR`): only there
may the model propose. The answers are joined, each with its unit, and `check` keeps a command once, from the first
copy the project shows. Measured in `benchmarks/box-context`.

Output (`OUTPUT`): `commands`, starts, tests and required installations, each `confirmed`, `corrected` or `added`, declared with the line
that holds it (`declared_in`, `has`) or proposed with the places it rests on (`rests_on`, `why`), with the fields the
dynamic step reads (`root`, `argv`, `surface`, `port`, `runner`); `gaps`, a module that does not start or has no
tests, and why. The schema is strict (every field present, `null` where it says nothing), so a small model decodes to
it; `check` drops what the project does not show, with its gap. A reference of the corpus
(`examples/*/commands.json`, `daodan/real-commands-expected/v1`, whose words are `KINDS`, `SOURCES`, `GAP_CLASSES` and
`TEST_SCOPES`, with more kinds that `label` leaves out) is the label of its case through `label`.

In the pipeline `run_and_observe` keeps the record beside the snapshot (`FILE`, `ensure`) before it runs anything, fresh
while its sources are (`state`); its commands are offered to the dynamic step as the assistant's, `proposto`,
never preselected (`merged`): no command of a model runs until the person confirms it.
"""
from __future__ import annotations

import concurrent.futures
import contextlib
import hashlib
import io
import json
import os
import posixpath
import shlex
import stat
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from daodan import secrets
from daodan.core import delegated_tasks, secret_mask
from daodan.core.preparation import system_packages

NAME, VERSION = "commands", 11  # A recommendation can refer to an existing content-bound setup offer.
INPUT = "daodan/box/commands-input/v3"
FILE = "commands-box.json"
PROPOSED_BY = "daodan.box.commands"
ASKED = ("starts", "tests", "prepares")  # what the dynamic step runs of the task's answer (`merged`)
STATUSES = ("confirmed", "corrected", "added")  # of a command the pre-map found, or one it did not
KINDS = ("tests", "starts", "builds", "prepares", "debug")  # the corpus' references: `commands.KINDS`, and two more
SOURCES = {"ci": "dichiarato", "project": "dichiarato", "convention": "dichiarato", "proposal": "proposto"}
TEST_SCOPES = ("unit", "integration", "ui")
GAP_CLASSES = ("no_tests", "no_unit_tests", "no_ui_tests", "not_started", "no_debug", "no_start_outside_containers",
               "other_kind", "port_not_declared", "environment_file", "secret_in_source", "no_login", "no_test_account",
               "external_account_required", "outside_repository", "not_established")
LABELLED_GAPS = {"no_tests": "tests", "no_unit_tests": "tests", "no_ui_tests": "tests", "not_started": "starts",
                 "no_start_outside_containers": "starts"}  # the gaps of a reference the task's answer has
FOUND = ASKED  # the pre-map's facts the model reads (`references/premap.md`)
FACT_ITEMS, LIST_ITEMS, TEXT_CHARS = 40, 20, 200  # entries of a fact, items of a list, characters of a text
ENTRY_ITEMS = 8  # the entries of a module, then a count of the others
PIECE = 24_000  # the characters of a call's text (`benchmarks/box-context`)
READ = 24_000  # the bytes of the files of a unit the model may read, the index's unit
HEAD_ITEMS = 20  # the found commands of a header
FOUND_CHARS = 1_000  # of what a unit's earlier calls found, said to its last
WORKERS = 4  # the units asked side by side
NEAR = 3  # a cited text is looked for this many lines around its line, as the corpus' checker does
WHOLE = "the whole system"  # how a text names the unit "", what no module holds


def _object(**properties) -> dict:
    return {"type": "object", "additionalProperties": False, "required": list(properties), "properties": properties}


def _null(schema: dict) -> dict:
    return {"anyOf": [schema, {"type": "null"}]}


def _schema() -> dict:
    from daodan.core.registry_build import SURFACES
    text, words = {"type": "string"}, {"type": "array", "items": {"type": "string"}}
    one_of = lambda values: {"type": "string", "enum": list(values)}  # noqa: E731
    command = _object(
        kind=one_of(ASKED), status=one_of(STATUSES), root=text, argv=words, source=one_of(SOURCES),
        declared_in=_null(text), has=_null(text), rests_on=words, why=_null(text), surface=_null(one_of(SURFACES)),
        port=_null({"type": "integer"}), runner=_null(text))
    gap = _object(kind=one_of(ASKED), why=text)
    return _object(commands={"type": "array", "items": command}, gaps={"type": "array", "items": gap})


OUTPUT = _schema()

SYSTEM = (
    "You give, for one module of a software project, how Daodan prepares it, starts it live and runs its tests. You see UNIT (a "
    "module of the project's graph, or the whole system for files no module holds), its ENTRY lines (the processes "
    "that start it), its FOUND lines (the starts, tests and installations Daodan found, each with its place), "
    "its CALL lines (commands the project's own tool lists, with their working folder, source and optional text), "
    "then files of the unit, or pieces of them, each under `=== path ===` and each line after its number.\n"
    "- Check each FOUND command against the files: status confirmed if it prepares, starts or tests the unit as written, "
    "corrected with the right words if not. Add what FOUND lacks: status added.\n"
    "- starts: one per interface the unit serves (surface web, webview, desktop, tui, android, ios or windows; null "
    "for a process with none, as an API, a worker or a command line), the development start that runs from source, "
    "and port the TCP port it listens on where the files say it. tests: one command that runs the unit's tests, "
    "runner its test tool.\n"
    "- prepares: what to install before a test, build or start and how. Validate FOUND prepares. Complete "
    "partial findings only from cited files. Include required system executables, development libraries and data "
    "even when absent from the language manifest. "
    "Look at the matching Linux CI job, its setup and services, Dockerfiles and project instructions. For each "
    "installation give the module root, a package manager argv and why it is needed. The cwd of a FOUND install "
    "is its working directory. An optional install has no proven suite. Confirm only an exact FOUND root, argv "
    "and declared_in. For additions or corrections quote the literal shell command alone in has. Use apt-get install with "
    "literal Ubuntu package names for system requirements. Use uv pip install for pip packages. "
    "No sudo, new shell commands, repository changes or secrets. For a FOUND script_offer you may only cite "
    "its exact original command, root and site and explain the need. "
    "Cite the install with has. If only the need is documented, construct a proposal on LAST, cite the evidence "
    "in rests_on and explain the choice. Report an unresolved prerequisite as a prepares gap. "
    "Never copy an install from an unrelated job or platform.\n"
    "- A command these lines write has source ci or project, declared_in that path and the number of the line that "
    "writes it (or a FOUND place copied as it is). A tool's own command (source convention, as `cargo test` where a "
    "Cargo.toml is) has declared_in the manifest line that makes it apply. has is a piece of that line copied "
    "character for character as the file shows it after the line's number (for a manifest, as `[package]`): never a "
    "label, a field, a place or a reason; why, on any command, says the reason in one sentence. Copy a CALL's argv, "
    "root and declared_in exactly when using it. Only where the text ends with LAST (after SO FAR, what the unit's "
    "earlier calls gave) and nothing shows one: source proposal, declared_in null, rests_on the path:line places it "
    "is built from. Never invent a script, a file, a flag or a port.\n"
    "- argv is the command's words, no shell operators; root the folder it runs in.\n"
    "- A unit that does not start (a library, a plugin of a tool, or a support unit: workspace, config, tooling, test, "
    "benchmark, example, docs) or has no tests: a gap with kind and why, never a command without argv. Root scripts of a workspace that orchestrate "
    "other modules belong to the whole system (or target the started modules), never as a start of the workspace itself. "
    "Nothing else: no standalone build, lint or release, no second place of the same command, no other environment of the "
    "same interface.")
PICK = (
    "You help find how one module of a software project is prepared, starts and runs its tests. You see UNIT (a module of its "
    "graph, or the whole system), what Daodan already found, and FILES, the index of its files that may say so: each "
    "a path and its size in bytes, no text. Choose the files to read, the most telling for prerequisites, starts and tests: the manifest, task "
    "runners, CI workflows, container files, the documents that say how to run. You may read at most {read} "
    "bytes in all.")
PICKED = _object(files={"type": "array", "items": {"type": "string"}})


def _words(entry: dict) -> dict:
    """An entry of the pre-map as words: texts and numbers, lists of them, a mapping's names; nothing else."""
    kept = {}
    for key, value in entry.items():
        if isinstance(value, str):
            kept[key] = value[:TEXT_CHARS]
        elif isinstance(value, (bool, int, float)):
            kept[key] = value
        elif isinstance(value, dict) and value:
            kept[key] = sorted(map(str, value))[:LIST_ITEMS]
        elif isinstance(value, list) and value and all(isinstance(item, (str, int, float)) for item in value):
            kept[key] = [item[:TEXT_CHARS] if isinstance(item, str) else item for item in value[:LIST_ITEMS]]
    return kept


def declared(record: dict) -> dict:
    """The facts of the pre-map `record` the model reads (`FOUND`), each a list of entries as words (`_words`), a
    command's words (`argv`, a test's `args`) whole within `FOUND_CHARS`, else its first word and `partial`."""
    out = {}
    for fact in FOUND:
        counts: dict[str, int] = {}
        for entry in record.get(fact) or ():
            if not isinstance(entry, dict) or entry.get("proposed_by") == PROPOSED_BY:
                continue
            folder = posixpath.normpath(str(entry.get("root") or "."))
            if counts.get(folder, 0) >= FACT_ITEMS:
                continue
            counts[folder] = counts.get(folder, 0) + 1
            item = _words(entry)
            words = {field: entry[field] for field in ("argv", "args")
                     if isinstance(entry.get(field), list) and entry[field]}
            if len(json.dumps(words)) <= FOUND_CHARS:
                item.update(words)
            else:  # never present a shortened command as one that runs: its first word, `partial`
                item.pop("args", None)
                item.update({"argv": words["argv"][:1]} if "argv" in words else {}, partial=True)
            out.setdefault(fact, []).append(item)
    prepare_counts: dict[str, int] = {}
    for item in out.get("prepares") or ():
        folder = posixpath.normpath(str(item.get("root") or "."))
        prepare_counts[folder] = prepare_counts.get(folder, 0) + 1
    for gap in record.get("gaps") or ():
        if gap.get("cause") == "computed requirements":
            folder = posixpath.dirname(gap["path"]) or "."
            if prepare_counts.get(folder, 0) < FACT_ITEMS:
                prepare_counts[folder] = prepare_counts.get(folder, 0) + 1
                out.setdefault("prepares", []).append({
                    "root": folder, "path": gap["path"], "declared_in": gap["path"],
                    "partial": True, "cause": gap["detail"][:TEXT_CHARS],
                })
    return out


def _premap(manifest: Path) -> dict:
    from daodan.core import premap
    try:
        return premap.load_record(manifest)
    except (OSError, ValueError):
        return {}


def _graph(manifest: Path) -> dict:
    from daodan.core import modules
    try:
        return modules.load_graph(modules.graph_name(manifest))
    except (OSError, ValueError):
        return {}


def unit(module: dict, modules) -> str:
    """Canonical `unit_key` for a module: `name`, `name@root`, or `name@root@tool` on cross-ecosystem same-root folders."""
    from daodan.core.module_taxonomy import unit_key
    return unit_key(module.get("name"), module.get("root"), module.get("tool"), all_units=list(modules))


def _tool(one: dict) -> str | None:
    ecosystems = one.get("ecosystems") or ()
    return one.get("tool") or one.get("manager") or (ecosystems[0] if ecosystems else None)


def _units(graph: dict) -> dict:
    """The unit of each module a file can belong to (`modules.owners_of`), by the graph's id."""
    from daodan.core import modules
    found = [{"id": one["id"], "name": one.get("name") or one["id"],
              "root": (one.get("paths") or ["."])[0], "tool": _tool(one)}
             for one in graph.get("modules") or () if one.get("provenance") in modules.PHYSICAL]
    return {one["id"]: unit(one, found) for one in found}


def entries(manifest: Path, graph=None, *, rows=None) -> dict:
    """The processes that start each module, as `find_entry_points` and the pre-map left them (`flow_entries.evidence`,
    whose gaps that step told): one line each, its place, what it is and its name (a binary, a script, a service); a
    route is no start and is left out. At most `ENTRY_ITEMS` a module and a count of the others. The module is the
    graph's that holds the file (`modules.owners_of`); "" where none does."""
    from daodan.core import modules
    from daodan.core.entry_points import flow_entries
    graph = _graph(Path(manifest)) if graph is None else graph
    names = _units(graph)
    if rows is None:
        rows, _ = flow_entries.evidence(Path(manifest))
    lines: dict = {}
    for row in sorted((row for row in rows if not row.get("method")), key=lambda row: str(row.get("site") or "")):
        site = str(row.get("site") or "")
        file, _, line = site.rpartition(":")  # `path:line` or `path`: a text with no grammar
        owners = modules.owners_of(graph, file if line.isdecimal() else site) if graph.get("modules") else []
        words = (site, row.get("shape") or row.get("kind"), row.get("path") or row.get("label"))
        lines.setdefault(names.get(owners[0], "") if owners else "", {})[
            " ".join(str(word)[:TEXT_CHARS] for word in words if word)] = None
    return {unit: [*list(found)[:ENTRY_ITEMS], *([f"+{len(found) - ENTRY_ITEMS}"] if len(found) > ENTRY_ITEMS else [])]
            for unit, found in sorted(lines.items())}


def _physical(graph: dict) -> list[dict]:
    """The graph's modules a file can belong to (`modules.owners_of`), by name."""
    from daodan.core import modules
    found = [one for one in graph.get("modules") or () if one.get("provenance") in modules.PHYSICAL]
    return sorted(found, key=lambda one: (str(one.get("name") or ""), str(one["id"])))


def _module(one: dict) -> dict:
    """A module of the graph as the model reads it: its name, folder, first manifest and the tools of its toolchains."""
    tool = _tool(one)
    return {"name": one.get("name") or one["id"], "root": (one.get("paths") or ["."])[0],
            "manifest": (one.get("manifests") or [None])[0],
            "tools": sorted({t["tool"] for t in one.get("toolchains") or ()
                             if isinstance(t, dict) and isinstance(t.get("tool"), str)}),
            **({"tool": tool} if tool else {})}


def _modules(graph: dict) -> list[dict]:
    """The modules a file can belong to, each as `_module` gives it."""
    return [_module(one) for one in _physical(graph)]


def _tracked(inventory) -> tuple[dict, str | None]:
    """The text files Git tracks that the snapshot does not record, each with its size, and why Git did not list
    them: a kind of file the snapshot does not read, a folder whose name starts with a dot. Never one in a dependency
    folder the snapshot's perimeter leaves out (`tree_scope.Perimeter`), a link, one longer than the snapshot reads;
    binary files are told apart as Git does (`source_files.git_binary`)."""
    from daodan.core import source_files
    from daodan.core.tree_scope import DEPENDENCY_DIRS, Perimeter
    names, why = source_files.git_tracked(inventory.root)
    perimeter, sizes = None, {}
    for rel in names:
        parts = rel.split("/")
        if rel in inventory.headers:
            continue
        depth = max((at for at, part in enumerate(parts[:-1], 1) if part in DEPENDENCY_DIRS), default=0)
        if depth:
            perimeter = perimeter or Perimeter(inventory.root)
            if not perimeter.covers(inventory.root.joinpath(*parts[:depth], "probe")):
                continue
        path = inventory.root.joinpath(*parts)
        try:
            status = os.lstat(path)
        except OSError:
            continue
        if stat.S_ISREG(status.st_mode) and 0 < status.st_size <= source_files.MAX_FILE_BYTES:
            sizes[rel] = status.st_size
    binary, unknown = source_files.git_binary(inventory.root, sorted(sizes))
    return ({} if unknown else {rel: size for rel, size in sizes.items() if rel not in binary}), why or unknown


def _evidence(inventory, graph: dict, *, include_source=False, gui_imports=()) -> tuple[dict, dict, str | None]:
    """The index of the files that may write a command, by unit (`{unit: {path: size}}`); the mark of each (its hash
    in the snapshot, else its size), which is what a record's freshness reads; and why the files outside
    the snapshot are not in it, where Git does not list them. Of colocated units, a manifest goes to the unit that
    declares it; files shared by those units keep their first physical owner."""
    from daodan.core import modules
    from daodan.core.premap import mercury_ci_files
    names = _units(graph)
    manifests = {module["id"]: set(module.get("manifests") or ()) for module in graph.get("modules", ())}

    def owner(rel):
        owners = modules.owners_of(graph, rel) if graph.get("modules") else []
        return next((one for one in owners if rel in manifests[one]), owners[0] if owners else "")

    # A launcher may live in a different file from the toolkit import. Let the delegate choose among the unit's
    # sources of the import's language with the usual file index and read budget.
    gui = {(owner(rel), inventory.headers[rel].get("language")) for rel in gui_imports if rel in inventory.headers}
    languages = {language for _unit, language in gui}
    outside, why = _tracked(inventory)
    sizes = {rel: header.get("size") or 0 for rel, header in inventory.headers.items()
             if include_source or header.get("language") is None or mercury_ci_files.unread_ci_file(rel)
             or (header["language"] in languages and (owner(rel), header["language"]) in gui)}
    marks = {**{rel: inventory.hash(rel) for rel in sizes},
             **{rel: _mark_outside(inventory.root, rel, size) for rel, size in outside.items()}}
    found: dict = {}
    for rel, size in sorted({**sizes, **outside}.items()):
        if size:
            found.setdefault(names.get(owner(rel), ""), {})[rel] = size
    return found, marks, why


def _mark_outside(root: Path, rel: str, size: int) -> str:
    from daodan.core import confinement
    path = root / rel
    try:
        confinement.reject_link_chain(path)
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except (OSError, ValueError):
        return f"{size}"


@contextlib.contextmanager
def _read(manifest: Path, graph: dict, *, include_source=False, bind=False, gui_imports=()):
    """The snapshot beside `manifest` as a `Project` (its files and the evidence outside it, each read where it
    stands, a link never followed), with `_evidence`."""
    from daodan.core import confinement, source_files
    from daodan.core.module_inventory import StaleSource, _Inventory
    from daodan.core.snapshot_store import inventory_digest, open_snapshot
    with open_snapshot(manifest) as store:
        inventory = _Inventory(store)
        found, marks, why = _evidence(inventory, graph, include_source=include_source, gui_imports=gui_imports)
        outside = marks.keys() - inventory.headers.keys()

        def text(rel: str) -> str | None:
            try:
                if secrets.is_env_file(rel):
                    expected = None if rel in outside else inventory.hash(rel) or ""
                    return secret_mask.example_text(inventory.root, rel, expected)
                if rel in outside:
                    confinement.reject_link_chain(inventory.root / rel)
                    return source_files.read_text(inventory.root / rel)
                return inventory.text(rel)
            except (StaleSource, OSError, ValueError):
                return None
        folders = {posixpath.dirname(rel) for rel in outside}
        folders = {"/".join(folder.split("/")[:depth]) for folder in folders if folder
                   for depth in range(1, folder.count("/") + 2)}
        binding = (inventory_digest(store), store["root"]) if bind else None
        yield (Project(frozenset(inventory.files) | outside, frozenset(inventory.directories) | folders, text, binding),
               found, marks, why)


def _calls(record: dict, project: Project, evidence: dict) -> dict[str, list[dict]]:
    """The native invocations each unit can cite, assigned by the command's ownership file."""
    from daodan.core.premap import command_nodes

    listings = command_nodes.listings(command_nodes.bound(record, project.binding), project.text)
    anchors = {command_nodes.ownership_file(node) for listing in listings.values() for node in listing["nodes"]}
    owners = {file: name for name, files in evidence.items() for file in files if file in anchors}
    calls = {}
    for listing in listings.values():
        for node in listing["nodes"]:
            name = owners.get(command_nodes.ownership_file(node))
            if name is None:
                continue
            held = calls.setdefault(name, [])
            if len(held) >= HEAD_ITEMS:
                continue
            call = {"root": node["root"], "argv": node["call"], "declared_in": command_nodes.declaration(node),
                    **({"description": node["description"][:TEXT_CHARS]} if node.get("description") else {}),
                    **({"body": node["runs"][0][1][:TEXT_CHARS]} if node["runs"] else {})}
            if len(_call_text(call)) <= 2 * TEXT_CHARS:
                held.append(call)
    return {name: held for name, held in calls.items() if held}


def _call_text(call: dict) -> str:
    return json.dumps(call, ensure_ascii=False, separators=(",", ":"))


def given(manifest: Path, *, graph=None, premap_record=None, evidence=None, calls=None) -> dict:
    """The task's input from the records beside `manifest` (the static graph and the pre-map); nothing of the project
    runs. `evidence` is `_evidence`'s index and why it is partial, read here where not given."""
    manifest = Path(manifest)
    graph = _graph(manifest) if graph is None else graph
    record = premap_record if premap_record is not None else _premap(manifest)
    gui_imports = _gui(manifest, record)
    if evidence is None or calls is None and record.get("command_files"):
        with _read(manifest.resolve(), graph, bind=bool(record.get("command_files")), gui_imports=gui_imports) as (project, found, _marks, why):
            if evidence is None:
                evidence = found, why
            if calls is None:
                calls = _calls(record, project, evidence[0])
    return _input(manifest, graph, record, evidence, calls, gui_imports)


def _gui(manifest: Path, record: dict) -> dict:
    """The desktop toolkit imports the stack step read in the sources (`stack_recognition.imports`), while its record
    and the pre-map `record` are of the same inventory and that is the snapshot's (`premap.binding_matches`)."""
    from daodan.core import premap, stack_recognition
    binding = record.get("binding") or {}
    found = stack_recognition.imports(manifest, binding.get("inventory_digest"), "desktop")
    return found if found and premap.binding_matches(manifest, binding) else {}


def gui_signs(gui: dict, files) -> list[dict]:
    """The desktop toolkit imports (`_gui`) of `files`, each with its path."""
    return [{"path": rel, **sign} for rel in files for sign in gui.get(rel, ())]


def _input(manifest, graph, record, evidence, calls, gui_imports):
    modules, found = _modules(graph), declared(record)
    index = {name: dict(files) for name, files in evidence[0].items()}
    # A shared file can declare a command for a different module. Offer the same indexed evidence there too.
    sizes = {path: size for files in index.values() for path, size in files.items()}
    by_root = {}
    for module in modules:
        by_root.setdefault(module["root"], []).append(unit(module, modules))
    for group in found.values():
        for item in group:
            path = (item.get("declared_in") or "").partition("#")[0]
            if path in sizes:
                for name in by_root.get(item.get("root"), ()):
                    index.setdefault(name, {})[path] = sizes[path]
    return {"schema": INPUT, "modules": modules, "entries": entries(manifest, graph),
            "found": found, "evidence": index, "evidence_partial": evidence[1],
            **({"calls": calls} if calls else {}), **({"gui_imports": gui_imports} if gui_imports else {})}


def header(given: dict, name: str) -> str:
    """The unit's part of the input, the head of each of its calls: its module, or the modules for the whole system,
    then its entries and what the pre-map found in its folder (all of it for the whole system)."""
    modules = given.get("modules") or ()
    module = next((one for one in modules if unit(one, modules) == name), None)
    lines = [f"UNIT: {name or WHOLE}"]
    if module is None:
        lines += ["MODULES: " + ", ".join(f"{one['name']} @{one['root']}" for one in modules)]
    else:
        lines += [" ".join(f"{key}={','.join(value) if isinstance(value, list) else value}"
                           for key, value in module.items() if value and key != "name")]
    lines += [f"ENTRY: {entry}" for entry in (given.get("entries") or {}).get(name, ())]
    # Reserve room for every kind, even when the module declares dozens of starts.
    facts = [[f"FOUND {kind}: {json.dumps(entry, ensure_ascii=False, separators=(',', ':'))}"
              for entry in found if module is None or entry.get("root") == module["root"]]
             for kind, found in (given.get("found") or {}).items()]
    lines += ([group[0] for group in facts if group] + [line for group in facts for line in group[1:]])[:HEAD_ITEMS]
    lines += [f"CALL: {_call_text(call)}" for call in (given.get("calls") or {}).get(name, ())]
    imports = gui_signs(given.get("gui_imports") or {}, (given.get("evidence") or {}).get(name, ()))
    hints = [f"GUI_IMPORT: {_call_text(sign)}" for sign in imports[:HEAD_ITEMS]]
    if hints:
        lines.append("Mercury found Python desktop toolkit imports here. Use the source and other evidence "
                     "to identify the actual launcher. If no start is supported, report a gap.")
        lines.extend(hints)
    return "\n".join(lines)


def _pieces(text: str, size: int) -> list[str]:
    """`text` in pieces of at most `size` characters, cut at line ends, a '\\n' alone as in `_lines` (a longer line is
    cut where it must be)."""
    out, piece = [], ""
    for line in io.StringIO(text, newline="\n"):
        while len(line) > size:
            out, piece, line = [*out, *([piece] if piece else []), line[:size]], "", line[size:]
        if len(piece) + len(line) > size:
            out, piece = [*out, piece], ""
        piece += line
    return [*out, *([piece] if piece else [])]


def _packed(blocks: list[str], size: int) -> list[str]:
    """`blocks` joined in order into texts of at most `size` characters: as many files a call as it holds."""
    out, text = [], ""
    for block in blocks:
        if text and len(text) + len(block) > size:
            out, text = [*out, text], ""
        text += block
    return [*out, *([text] if text else [])]


def _lines(text: str) -> list[str]:
    """The lines of `text` as tree-sitter and the pre-map number them, each ended by '\\n' alone: `str.splitlines`
    also ends one at a form feed, a vertical tab or U+2028."""
    lines = text.split("\n")
    return lines[:-1] if lines[-1] == "" else lines


def _numbered(body: str) -> str:
    """`body` as the model reads a file's text: each line (`_lines`) after its number."""
    return "".join(f"{number}| {line}\n" for number, line in enumerate(_lines(body), 1))


def _safe(rel: str, body: str | None) -> str | None:
    """The whole text of the file `rel`, its secrets masked under its own path, before any of it is numbered, cut or
    quoted in a prompt: a rule can read a file for its name, and a cut or a line's number can hide a secret from the
    check of the whole prompt. Where the check cannot read it, the words that say so stand in its place."""
    try:
        return None if body is None else secret_mask.mask_prompt(body, rel)
    except ValueError:
        return secret_mask.UNAVAILABLE


def _read_unit(files, head, ask, text, *, system=SYSTEM, schema=OUTPUT, facts_only=False,
               unread: list[str] | None = None, unit_name: str = "") -> list[dict]:
    """Read the files of a unit, choosing from the index if they exceed the read budget."""
    available = PIECE - len(head) - FOUND_CHARS
    room = max(available - 32, 1) if facts_only else max(available, PIECE // 2)
    chosen: list[str] = sorted(files) if sum(files.values()) <= READ else []  # all of them where they fit: no choice
    for part in _pieces("".join(f"{rel} {size}\n" for rel, size in sorted(files.items())), room) if not chosen else ():
        picked = ask(PICK.format(read=READ), PICKED, f"{head}\nFILES:\n{part}")
        chosen += [rel for rel in (picked or {}).get("files", ()) if rel in files and rel not in chosen]
    chosen = chosen or sorted(files)  # a pick that names no file of the index: the index in its order, within READ
    blocks, left = [], READ
    for rel in chosen:
        if files[rel] > left:  # the model knows the sizes (bytes) and the count: a file over what is left is not read
            continue
        body = text(rel)
        if body is None or (size := len(body.encode("utf-8"))) > left:  # a file changed since the index
            continue
        left -= size
        blocks += [f"=== {rel} ===\n{part}" for part in _pieces(_numbered(_safe(rel, body)), room - len(rel) - 9)]
    if unread is not None and chosen and not blocks and not facts_only:
        unread.append(unit_name or WHOLE)
    answers, texts = [], _packed(blocks, room)
    if not texts and facts_only:
        texts = [""]
    for index, part in enumerate(texts):
        found = " | ".join(f"{one['kind']} {' '.join(one['argv'])}" for answer in answers for one in answer["commands"])
        last = f"SO FAR: {found[:FOUND_CHARS] or '-'}\nLAST" if index == len(texts) - 1 else ""
        output = ask(system, schema, f"{head}\n{part}{last}")
        answers += [output] if output else []
    return answers


def _unit(given: dict, name: str, ask, text, unread: list[str] | None = None) -> list[dict]:
    answers = _read_unit(given["evidence"][name], header(given, name), ask, text, unread=unread, unit_name=name)
    return [{field: [{**one, "unit": name or None} for one in answer[field]] for field in ("commands", "gaps")}
            for answer in answers]


def asked(given: dict, ask, project: Project | None, *, workers: int = WORKERS, stopped=lambda: False) -> dict | None:
    """The task's answer from its calls (see the module): None where calls were made and none was answered;
    `unanswered`, the units asked that no call answered. Without a project no file is read, and the answer is empty."""
    answered: list[bool] = []
    unread: list[str] | None = [] if project is not None else None

    def counted(system: str, schema: dict, text: str) -> dict | None:
        output = ask(system, schema, text)
        answered.append(output is not None)
        return output
    text = project.text if project is not None else lambda rel: None

    def read(name):
        return [] if stopped() else _unit(given, name, counted, text, unread=unread)

    names = sorted(given.get("evidence") or {})
    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        found = list(pool.map(read, names))
    if answered and not any(answered):
        return None
    answers = [answer for held in found for answer in held]
    # every unit's commands: `check` grounds each copy, then keeps a command once
    joined = {"commands": [one for answer in answers for one in answer["commands"]],
              "gaps": list({json.dumps(one, sort_keys=True): one for answer in answers for one in answer["gaps"]}.values())}
    if unread:
        joined["unread"] = sorted(set(unread))
    if unread is not None:  # the units asked and never answered; one with nothing read has its `unread` gap
        unanswered = [name or WHOLE for name, held in zip(names, found) if not held and (name or WHOLE) not in unread]
        joined.update({"unanswered": unanswered} if unanswered else {})
    return joined


@dataclass(frozen=True)
class Project:
    """The project an answer is checked against: its files, its folders and the text of a file (None where absent)."""
    files: frozenset
    folders: frozenset
    text: Callable[[str], str | None]
    binding: tuple | None = None


def project(root: Path) -> Project:
    """A project folder on disk, `.git` left out: what an answer to an input file is checked against."""
    root = Path(root).resolve()
    files = frozenset(path.relative_to(root).as_posix() for path in root.rglob("*")
                      if ".git" not in path.relative_to(root).parts and path.is_file())

    def text(rel: str) -> str | None:
        path = (root / rel).resolve()
        if rel not in files or not path.is_relative_to(root):
            return None
        if secrets.is_env_file(rel) or secrets.is_env_file(path.name):
            return secret_mask.example_text(root, rel)
        try:
            return path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return None
    folders = {"/".join(rel.split("/")[:depth]) for rel in files for depth in range(1, rel.count("/") + 1)}
    return Project(files, frozenset({".", *folders}), text)


def _folder(raw: str) -> str | None:
    """`raw` as a folder from the project's root, None where it is not one inside the project."""
    if not isinstance(raw, str) or not raw.strip() or raw.startswith(("/", "\\")) or raw[1:3] in (":/", ":\\"):
        return None
    rel = posixpath.normpath(raw.strip().replace("\\", "/"))
    return None if rel == ".." or rel.startswith("../") else rel


class _Grounds:
    """What an answer may cite: the project's files and lines, and the places of what the pre-map found whole (a
    `partial` fact's place holds words the model did not read: a command there quotes them). Without a project the
    places are not checked (`check` says so)."""

    def __init__(self, given: dict, project: Project | None, *, exact_manifests=False):
        self.project = project
        self.exact_manifests = exact_manifests
        self.declared = {entry.get("declared_in") for entries in (given.get("found") or {}).values()
                         for entry in entries if entry.get("declared_in") and not entry.get("partial")}

    def lines(self, place: str) -> tuple[str, int | None, list[str] | None]:
        """The file of a place, its line and the file's lines: `path:line`, `path`, or `path#part` as the pre-map
        writes a place inside a manifest (a text with no grammar: the file is what stands before the mark)."""
        rel, colon, line = place.rpartition(":")
        if not (colon and line.isdigit()):
            rel, line = place, ""
        if self.project and rel not in self.project.files:
            rel = rel.partition("#")[0]
        text = self.project.text(rel) if self.project and rel in self.project.files else None
        return rel, int(line) if line else None, None if text is None else _lines(text)

    def place(self, place: str) -> bool:
        if self.project is None or place in self.declared:
            return True
        _rel, line, lines = self.lines(place)
        return lines is not None and (line is None or 0 < line <= len(lines))

    def cited(self, place: str | None, has: str | None, *, require_text=False) -> bool:
        if self.project is None or (not require_text and place in self.declared):
            return place is not None
        if not place or not has or not has.strip():
            return False
        rel, line, lines = self.lines(place)
        if not lines or line is not None and not 0 < line <= len(lines):
            return False
        exact = self.exact_manifests and posixpath.basename(rel) == "package.json"
        if exact and line is None:
            return False
        distance = 0 if exact else NEAR
        around = lines if line is None else lines[max(0, line - 1 - distance):line + distance]
        return " ".join(has.split()) in " ".join(" ".join(around).split())  # runs of white space as one

    def folder(self, root: str | None) -> bool:
        return root is not None and (self.project is None or root in self.project.folders)

    def command(self, one: dict, *, trusted=False) -> str | None:
        """Why the project does not show `one`, None where it does."""
        if not one["argv"]:
            return "no argv"
        if any(not word.strip() or any(ord(char) < 32 for char in word) for word in one["argv"]):
            return "a word of argv is empty or holds a control character"
        if not self.folder(_folder(one["root"])):
            return f"root {one['root']!r} is not a folder of the project"
        if one["port"] is not None and not 0 < one["port"] < 65536:
            return f"port {one['port']} is not one"
        if one["source"] == "proposal":
            if one["declared_in"] is not None or not one["rests_on"] or not (one["why"] or "").strip():
                return "a proposal has no declared_in, rests on places of the project and says why"
            unseen = next((place for place in one["rests_on"] if not self.place(place)), None)
            return None if unseen is None else f"it rests on {unseen!r}, no place of the project"
        if trusted:
            return None
        if not self.cited(one["declared_in"], one["has"]):
            return f"{one['declared_in']!r} does not hold {one['has']!r}"
        if self.project is not None and one.get("kind") != "prepares" and one["declared_in"]:
            from daodan.core.delegated_tasks import module_commands
            if module_commands._prose(self.lines(one["declared_in"])[0]) and not self.cited(
                    one["declared_in"], " ".join(one["argv"]), require_text=True):
                return f"{one['declared_in']!r} does not write {' '.join(one['argv'])!r}"
        return None


def check(given: dict, output: dict, project: Project | None) -> tuple[dict, list[dict]]:
    """`output` with each command the project does not show dropped, each with its gap, and a command several copies
    give kept once, from the first that holds; its roots as folders from the project's root. The units no call answered
    (`unanswered`) are a gap."""
    grounds = _Grounds(given, project)
    gaps = [] if project is not None else [delegated_tasks.gap(
        "box_places_unchecked", "no project was given: no file was read and no place the answer cites is checked",
        "give the project's folder")]
    if given.get("evidence_partial"):
        gaps.append(delegated_tasks.gap("box_evidence_partial", str(given["evidence_partial"])[:delegated_tasks.GAP_TEXT]))
    for unit_name in output.get("unread") or ():
        gaps.append(delegated_tasks.gap("box_evidence_partial",
                                        f"{unit_name}: none of its chosen evidence files could be read"))
    gaps += [delegated_tasks.gap("box_modules_unanswered", detail)
             for detail in delegated_tasks.named("no answer: ", output.get("unanswered") or [])]
    calls = {(name, call["root"], tuple(call["argv"]), call["declared_in"])
             for name, group in (given.get("calls") or {}).items() for call in group}
    installs = {(item.get("root"), tuple(item.get("argv") or ()), item.get("declared_in")): item
                for item in (given.get("found") or {}).get("prepares", ()) if not item.get("partial")}
    shortened = {(posixpath.normpath(str(item.get("root") or ".")), tuple(_words_of(kind, item)),
                  item.get("declared_in"))
                 for kind, items in (given.get("found") or {}).items() for item in items if item.get("partial")}
    kept, seen = [], set()
    for index, one in enumerate(output["commands"]):
        place = one["declared_in"]
        trusted = (one.get("unit") or "", one["root"], tuple(one["argv"]), place) in calls and grounds.place(place)
        why = ("its words are a FOUND command's, shortened for the text (partial)"
               if (_folder(one["root"]), tuple(one["argv"]), place) in shortened
               else grounds.command(one, trusted=trusted))
        if why is None and one["kind"] == "prepares":
            match = installs.get((one["root"], tuple(one["argv"]), place))
            if match and match.get("optional") and match.get("script_offer"):
                if (project is None or one.get("has") != shlex.join(one["argv"]) or not (one.get("why") or "").strip()
                        or not grounds.cited(place, one["has"], require_text=True)):
                    why = "a documented setup needs its quoted command and a reason"
                else:
                    one = {**one, "script_offer": match["script_offer"]}
            elif system_packages.invocation(one["argv"]) is None:
                why = ("Daodan runs installations only in the forms it lists (APT and the package installers of "
                       "system_packages.INSTALLERS): this command is not one of them")
            elif project is None:
                why = "an installation needs checked project evidence"
            elif one.get("status") == "confirmed":
                if not match:
                    why = "the confirmed installation differs from the declared module, command or site"
            elif one["source"] != "proposal" and not trusted:
                quote = one.get("has")
                if not (one.get("why") or "").strip() or not grounds.cited(place, quote, require_text=True):
                    why = "a new or corrected installation needs a quoted command and a reason"
                elif not any(system_packages.invocation(words) == system_packages.invocation(one["argv"])
                             for _, words in system_packages.literal(quote)):
                    why = "the quoted command does not show this installation"
            if why is None and not one.get("script_offer") and system_packages.proposal(one) is None:
                why = "no supported installation with a project citation"
        if why is None:
            one = {**one, "root": _folder(one["root"])}
            # two sites of an installation can differ in evidence or working directory: both stay
            key = json.dumps(one if one["kind"] == "prepares" else [one["kind"], one["root"], one["argv"]],
                             sort_keys=True)
            if key not in seen:
                seen.add(key)
                kept.append(one)
        else:
            detail = f"commands[{index}] ({one['kind']} {' '.join(one['argv'])[:80]}): {why}"[:delegated_tasks.GAP_TEXT]
            gaps.append(delegated_tasks.gap("box_commands_dropped", detail))
    return {**{k: v for k, v in output.items() if k not in ("unread", "unanswered")}, "commands": kept}, gaps


_TEXT = {"type": "string"}
_MODULE = _object(name=_TEXT, root=_TEXT, manifest=_null(_TEXT), tool=_TEXT,
                  tools={"type": "array", "items": _TEXT})
_MODULE["required"] = ["name", "root"]
_FILES = {"type": "object", "additionalProperties": {"type": "integer", "minimum": 0}}
INPUT_SCHEMA = _object(
    schema={"const": INPUT}, modules={"type": "array", "items": _MODULE},
    entries={"type": "object"}, found={"type": "object"},
    evidence={"type": "object", "additionalProperties": _FILES}, evidence_partial=_null(_TEXT),
    calls={"type": "object"}, gui_imports={"type": "object"})
INPUT_SCHEMA["required"] = ["schema", "modules", "entries", "found", "evidence"]
TASK = delegated_tasks.Task(NAME, VERSION, OUTPUT, asked, check, input_schema=INPUT_SCHEMA, auxiliary={"pick": PICKED})
BOX = TASK  # former Python API


def label(reference: dict) -> dict:
    """The answer the task should give for a real case (`examples/<case>/commands.json`): its starts, tests, installs and
    gaps that say a unit does not start or has no tests (`LABELLED_GAPS`), in the task's schema, each `added`."""
    commands = [{
        "kind": one["kind"], "status": "added", "root": one["root"], "argv": one["argv"], "source": one["source"],
        "declared_in": one.get("declared_in"), "has": one.get("has"), "rests_on": one.get("rests_on") or [],
        "why": one.get("why") or (one.get("what") if one["kind"] == "prepares" and isinstance(one.get("what"), str) else None),
        "surface": one.get("surface"), "port": one.get("port"), "runner": one.get("runner"),
    } for one in reference["commands"] if one["kind"] in ASKED]
    gaps = [{"kind": LABELLED_GAPS[one["class"]], "why": one["why"]}
            for one in reference.get("gaps") or () if one["class"] in LABELLED_GAPS]
    return {"commands": commands, "gaps": gaps}


def path(manifest: Path) -> Path:
    """The task's record beside `manifest`."""
    return Path(manifest).with_name(FILE)


def recorded(manifest: Path) -> dict:
    return delegated_tasks.recorded(path(manifest), TASK)


def _sources(manifest: Path, graph, premap_record, marks: dict, calls=(), gui_imports=None) -> str:
    """The digest of what the task reads: the modules, the entries, what the pre-map found and the mark of each file of
    the evidence."""
    found = declared(premap_record if premap_record is not None else _premap(manifest))
    value = [_modules(graph), entries(manifest, graph), found, marks]
    if calls:
        value.append(calls)
    if gui_imports:
        value.append({"gui_imports": gui_imports})
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode("utf-8")).hexdigest()


def state(manifest: Path, *, graph=None, premap_record=None, environment=os.environ) -> str:
    """`fresh`, `stale` or `missing` for the record beside `manifest` (`delegated_tasks.state`)."""
    manifest = Path(manifest).resolve()
    if recorded(manifest)["state"] == "missing":
        return "missing"
    if delegated_tasks.raw_setting(NAME, environment) is None:
        return delegated_tasks.state(TASK, path(manifest), "", environment)  # a stub's, keyed as `ensure` keys it
    graph = _graph(manifest) if graph is None else graph
    record = _premap(manifest) if premap_record is None else premap_record
    try:
        gui_imports = _gui(manifest, record)
        with _read(manifest, graph, bind=bool(record.get("command_files")), gui_imports=gui_imports) as (project, found, marks, _why):
            sources = _sources(manifest, graph, record, marks, _calls(record, project, found), gui_imports)
    except (OSError, ValueError):
        return "stale"
    return delegated_tasks.state(TASK, path(manifest), sources, environment)


def ensure(manifest: Path, *, graph=None, premap_record=None, environment=os.environ, engine=None) -> dict:
    """The record beside `manifest` (`delegated_tasks.ensure`), its files read from the snapshot and its answer checked
    against them. With no engine and no setting the record is a stub, which reads no input: it is keyed on the setting
    alone, and the snapshot is not read."""
    manifest = Path(manifest).resolve()
    if engine is None and delegated_tasks.raw_setting(NAME, environment) is None:
        return delegated_tasks.ensure(TASK, path(manifest), "", lambda: {}, environment=environment)
    graph = _graph(manifest) if graph is None else graph
    record = _premap(manifest) if premap_record is None else premap_record
    gui_imports = _gui(manifest, record)
    with _read(manifest, graph, bind=bool(record.get("command_files")), gui_imports=gui_imports) as (checked, found, marks, why):
        calls = _calls(record, checked, found)
        sources = _sources(manifest, graph, record, marks, calls, gui_imports)
        return delegated_tasks.ensure(TASK, path(manifest), sources,
                            lambda: _input(manifest, graph, record, (found, why), calls, gui_imports),
                            checked, environment=environment, engine=engine)


def merged(record: dict, box_record: dict | None) -> dict:
    """The pre-map `record` with the task's starts, tests and installations after its own, in its form and `proposto` (`by`
    `assistant`, never preselected); one the record already holds in its folder, or a folder whose command of that
    kind the user set, is left out. The record itself is not changed."""
    if not isinstance(box_record, dict) or box_record.get("state") != "ran":
        return record
    out = dict(record)
    installs = {system_packages.key(item["root"], item["argv"], item.get("cwd"))
                for item in record.get("prepares") or ()}
    for one in (box_record.get("output") or {}).get("commands") or ():
        kind = one.get("kind")
        if kind not in ASKED or not one.get("argv"):
            continue
        if kind == "prepares":
            if one.get("script_offer"):
                # The reader owns the executable and its digest. Never generate a script step from model output.
                out["ci_steps"] = [
                    {**step, "cited": True, **_graded()} if step.get("optional") and step.get("declared_in") == one["script_offer"]
                    and step.get("cwd") == one["root"] and step.get("site") == one["declared_in"]
                    and step.get("run") == shlex.join(one["argv"]) else step
                    for step in out.get("ci_steps") or ()]
            elif one.get("status") != "confirmed":  # a confirmed one's declaration has its original cwd and suite binding
                _installation(out, installs, one)
        elif entry := _proposed(out.get(kind) or (), kind, one, _proposal_site(one)):
            out[kind] = [*(out.get(kind) or ()), entry]
    return out


def _proposal_site(one: dict) -> str:
    """A reordered answer or a reworded explanation cannot change the command a choice names."""
    fields = ("kind", "root", "argv", "runner", "port", "surface", "declared_in")
    _, digest = system_packages.content_identity(FILE, {key: one.get(key) for key in fields})
    return f"{FILE}#commands.{digest}"


def _graded() -> dict:
    """What an entry a model proposes carries (`merged`, `module_commands.merged`): the assistant's, `proposto`, which
    nothing preselects."""
    from daodan.core import commands as kept
    return {"by": "assistant", "grade": kept.GRADES["assistant"], "proposed_by": PROPOSED_BY}


def _installation(out: dict, installs: set, one: dict) -> None:
    """`out` with the installation `one` proposes (`system_packages.proposal`: its `root`, `argv`, `declared_in` or
    `rests_on`, and `why`), `proposto`: a `prepares` entry that cites its place and an optional CI step bound to its
    content (`system_packages.option`), unless `installs` holds its `system_packages.key`; then `installs` does."""
    step = system_packages.proposal(one)
    if step is None:
        return
    from daodan.core import commands as kept
    packages = system_packages.requested(one["argv"])
    if packages and set(packages) <= {
        pkg for entry in out.get("prepares") or ()
        if not entry.get("optional") and entry.get("grade") != kept.GRADES["assistant"]
        and (entry.get("cwd") or entry["root"]) == step["cwd"]
        for pkg in system_packages.requested(entry.get("argv") or []) or ()
    }:
        return
    key = system_packages.key(step["cwd"], one["argv"])
    if key in installs:
        return
    installs.add(key)
    if one.get("why"):
        step["name"] += f" · {one['why'][:TEXT_CHARS]}"
    command = {"root": step["cwd"], "argv": list(one["argv"]), "declared_in": system_packages.citation(step),
               "why": one.get("why"), **_graded()}
    out["prepares"] = [*(out.get("prepares") or ()), command]
    out["ci_steps"] = [*(out.get("ci_steps") or ()), {**step, **_graded()}]


def _words_of(kind: str, entry: dict) -> list[str]:
    if entry.get("argv"):
        return list(entry["argv"])
    return [*str(entry.get("runner") or "").split(), *(entry.get("args") or ())] if kind == "tests" else []


def _proposed(there, kind: str, one: dict, declared_in: str) -> dict | None:
    """The entry of `kind` (`starts`, `tests` or `builds`) that `one` (its folder `root`, `argv`, a test's `runner`, a
    start's `port` and `surface`) adds after the record's `there`, in their form, `proposto` and at `declared_in`; None
    where the user set the command of that kind of its folder, or `there` holds one of its folder with its words (a
    start: with each port or surface it states)."""
    same_root = [entry for entry in there if posixpath.normpath(entry.get("root") or ".") == one["root"]]
    if _set_by_person(same_root):
        return None
    same_command = [entry for entry in same_root if _words_of(kind, entry) == one["argv"]]
    # An alternative can supply a README port or surface that the native reader could not establish.
    # Keep its build prerequisites, and leave the original plan intact until the person selects it.
    details = {key: one[key] for key in ("port", "surface") if one.get(key) is not None}
    if same_command and (kind != "starts" or not details or any(
            all(entry.get(key) == value for key, value in details.items()) for entry in same_command)):
        return None
    # a surface `script_discovery.launchers` found (`reaches`) stays found, unless the proposal states its own
    original = {key: value for key, value in (same_command[0] if same_command else {}).items()
                if key != "reaches" or "surface" not in details}
    entry = {**original, "root": one["root"], "argv": list(one["argv"]), "declared_in": declared_in, **_graded()}
    if kind == "tests":
        entry["runner"] = one.get("runner") or one["argv"][0]
        return entry
    entry.setdefault("mode", "start" if kind == "starts" else "build")
    entry.setdefault("runner", one["argv"][0])
    if kind == "starts":
        entry.setdefault("needs_build", False)
        entry.setdefault("port", None)
        entry.update(details)
    return entry


def _set_by_person(entries) -> bool:
    """Whether the person set one of `entries`, the commands of one kind and folder: by `user`, and no proposal
    (`proposto`, as a file received from someone is until they approve it)."""
    from daodan.core import commands as kept
    return any(entry.get("by") == "user" and entry.get("grade") != kept.GRADES["assistant"] for entry in entries)
