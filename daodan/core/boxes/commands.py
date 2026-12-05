"""The black box `commands`: how the project starts, tests, builds, prepares and debugs, in every environment it
declares, and a proposal where it declares none.

Daodan builds the context and the model only finds the commands. Input (`INPUT`, `given`), from the static graph, no
command run: `modules` and `edges` (the packet of `daodan.ui`, `ui_context.build_packet`), `entries`, where each
module's flows start (`find_entry_points` and the pre-map: one line an entry), `declared`, the facts of the pre-map
(`FACTS`: the commands the build tools and the CI state, the services, the profiles and the toolchains, each as words:
a mapping gives its names, never its values) and `evidence`, the index of the files that may write a command, by
unit (a module of the graph, `unit`, "" the whole system for what no module holds): each a path and its size, no text. They
are the project's files no code analyzer reads (manifests, CI, containers, launch configurations, documents): the
snapshot's without a language, and the text files Git tracks that the snapshot does not record (a `justfile`, a
`build.zig`, a script without a suffix, `.devcontainer/`, `.vscode/`), `evidence_partial` saying why where Git does
not list them.

The calls (`asked`), a unit at a time and `WORKERS` units side by side, each of at most `PIECE` characters: a `pick`
call on the unit's header (`header`: its line of the graph, its edges, entries and declared facts) and the index of
its files, in which the model chooses what to read; then `read` calls on the files chosen, each line after its
number, as many files a call as it holds (a longer file in pieces), at most `READ` characters of files a unit. The
last call of a unit says so (`LAST`) with what the earlier ones found (`FOUND`): only there may the model propose.
The answers are joined, a command once. Measured in `benchmarks/box-context`.

Output (`OUTPUT`): the fields of the corpus' references (`examples/*/commands.json`, `daodan/real-commands-expected/v1`)
that say what to run, so a reference is the label of its case as it is (`label`): `commands`, one per variant (a
profile, a surface, a port is another command), each declared with the line that holds it (`declared_in`, `has`) or
proposed with the places it rests on (`rests_on`, `why`); `environment`, the variables they read, never a value;
`gaps`, what cannot be established. The schema is strict (every field present, `null` where it says nothing), so a
small model decodes to it; `check` drops what the project does not show, with its gap.

In the pipeline `run_and_observe` keeps the record beside the snapshot (`FILE`, `ensure`) before it runs anything, fresh
while its sources are (`state`); its starts, tests and builds are offered to the dynamic step as the assistant's,
`proposto`, never preselected (`merged`): no command of a model runs until the person confirms it.
"""
from __future__ import annotations

import concurrent.futures
import contextlib
import hashlib
import json
import os
import posixpath
import stat
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from daodan.core import boxes

NAME, VERSION = "commands", 3
INPUT = "daodan/box/commands-input/v2"
FILE = "commands-box.json"
PROPOSED_BY = "daodan.box.commands"
KINDS = ("tests", "starts", "builds", "prepares", "debug")  # `commands.KINDS`, then the two a person runs by hand
SOURCES = {"ci": "dichiarato", "project": "dichiarato", "convention": "dichiarato", "proposal": "proposto"}
TEST_SCOPES = ("unit", "integration", "ui")
NEEDS = ("services", "env", "tools", "files")
GAP_CLASSES = ("no_tests", "no_unit_tests", "no_ui_tests", "not_started", "no_debug", "no_start_outside_containers",
               "other_kind", "port_not_declared", "environment_file", "secret_in_source", "no_login", "no_test_account",
               "external_account_required", "outside_repository", "not_established")
FACTS = ("starts", "tests", "builds", "targets", "services", "configured_services", "compose", "ci_steps", "profiles",
         "toolchains")  # the pre-map's facts the model reads (`references/premap.md`)
FACT_ITEMS, LIST_ITEMS, TEXT_CHARS = 40, 20, 200  # entries of a fact, items of a list, characters of a text
ENTRY_ITEMS = 8  # the entries of a module, then a count of the others
PIECE = 24_000  # the characters of a call's text (`benchmarks/box-context`)
READ = 24_000  # the characters of the files of a unit the model may read
HEAD_ITEMS = 20  # the edges of a header, and its declared facts
FOUND_CHARS = 1_000  # of what a unit's earlier calls found, said to its last
WORKERS = 4  # the units asked side by side
NEAR = 3  # a cited text is looked for this many lines around its line, as the corpus' checker does


def _object(**properties) -> dict:
    return {"type": "object", "additionalProperties": False, "required": list(properties), "properties": properties}


def _null(schema: dict) -> dict:
    return {"anyOf": [schema, {"type": "null"}]}


def _schema() -> dict:
    from daodan.core.registry_build import SURFACES
    text, words = {"type": "string"}, {"type": "array", "items": {"type": "string"}}
    one_of = lambda values: {"type": "string", "enum": list(values)}  # noqa: E731
    command = _object(
        kind=one_of(KINDS), unit=_null(text), root=text, argv=words,
        launcher=_null(_object(tool=_null(text), type=_null(text), name=_null(text))),
        source=one_of(SOURCES), declared_in=_null(text), has=_null(text), rests_on=words, why=_null(text),
        profile=_null(text), env={"type": "array", "items": _object(name=text, value=text)},
        surface=_null(one_of(SURFACES)), port=_null({"type": "integer"}), runner=_null(text),
        scope=_null(one_of(TEST_SCOPES)),
        before={"type": "array", "items": _object(root=text, argv=words, declared_in=_null(text))},
        needs=_object(**{need: words for need in NEEDS}), what=text)
    variable = _object(name=text, secret={"type": "boolean"}, required={"type": "boolean"}, read_in=words,
                       default_in=_null(text), what=text)
    gap = _object(**{"class": one_of(GAP_CLASSES)}, unit=_null(text), what=text, why=text)
    return _object(commands={"type": "array", "items": command}, environment={"type": "array", "items": variable},
                   gaps={"type": "array", "items": gap})


OUTPUT = _schema()

SYSTEM = (
    "You find the commands of one software project: how each module, service, worker, interface and tool starts, "
    "tests, builds, prepares (installs, migrates, seeds, generates) and debugs, in every environment the project "
    "declares (development, production, test, a Compose, Spring or Rails profile, a variable such as NODE_ENV). You "
    "see one unit of the project, written by Daodan without running anything: UNIT (a module of its graph, or the "
    "whole system), its EDGE lines, its ENTRY lines (where its flows start: path:line, what it is, its route or "
    "name), its DECLARED facts (what the build tools and the CI already state), then files of the unit, or pieces "
    "of them, each under `=== path ===` and each line after its number.\n"
    "- A command these lines write has source ci or project, declared_in that path and the number of the line that "
    "writes it, or a DECLARED entry's declared_in copied as it is, and has the text of that line that holds it. A "
    "tool's own command (source convention, as `cargo test` where a Cargo.toml is) cites the line of the manifest "
    "that makes it apply, the same way.\n"
    "- Only where the text ends with LAST, you have read all you will of the unit: where neither these lines nor "
    "FOUND (what its earlier files write) show a way to start, test, build, prepare or debug the unit or one of its "
    "interfaces (web, webview, desktop, tui, android, ios, windows), propose one: source proposal, declared_in "
    "null, rests_on the path:line places it is built from, why in one sentence. Never invent a script, a file, a "
    "flag, a port or a variable these lines do not show.\n"
    "- One command per variant: another environment, profile, surface or port is another command, with profile and "
    "env set. argv is the command's words, no shell operators; root the folder it runs in; unit the UNIT as "
    "written, null for the whole system; runner the test tool of a tests command; before the commands that must run "
    "first.\n"
    "- Give every one: each target of a Makefile or of a task runner, each script of a manifest, each run step of a "
    "CI job, each command line a document shows is a command of its own, none left out for being like another.\n"
    "- environment lists the variables the commands read, never a value; gaps says what cannot be established.")
PICK = (
    "You help find every command of one software project: how it starts, tests, builds, prepares (installs, "
    "migrates, seeds, generates) and debugs, in every environment. You see one unit of the project (UNIT, a module "
    "of its graph, or the whole system) and FILES, the index of its files that may write such commands: each a "
    "path and its size in characters, no text. Choose the files to read, the most telling first: manifests, task "
    "runners, CI workflows, container and orchestration files, launch configurations, the documents that say how "
    "to run. You may read at most {read} characters in all.")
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
    """The facts of the pre-map `record` the model reads (`FACTS`), each a list of entries as words (`_words`)."""
    out = {}
    for fact in FACTS:
        entries = [_words(entry) for entry in (record.get(fact) or ())[:FACT_ITEMS] if isinstance(entry, dict)]
        if entries:
            out[fact] = entries
    return out


def _premap(manifest: Path) -> dict:
    from daodan.core import premap
    try:
        record = json.loads(premap.path(manifest).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return record if isinstance(record, dict) else {}


def _graph(manifest: Path) -> dict:
    from daodan.core import modules
    try:
        return modules.load_graph(modules.graph_name(manifest))
    except (OSError, ValueError):
        return {}


def unit(module: dict, modules) -> str:
    """A module's unit: its name, then ` @` and its folder where another of `modules` has the same name (two with the
    same name and folder hold the same files, and are one unit)."""
    twins = sum(one["name"] == module["name"] for one in modules)
    return module["name"] if twins == 1 else f"{module['name']} @{module['root']}"


def _units(graph: dict) -> dict:
    """The unit of each module a file can belong to (`modules.owners_of`), by the graph's id."""
    from daodan.core import modules
    found = [{"id": one["id"], "name": one.get("name") or one["id"], "root": (one.get("paths") or ["."])[0]}
             for one in graph.get("modules") or () if one.get("provenance") in modules.PHYSICAL]
    return {one["id"]: unit(one, found) for one in found}


def entries(manifest: Path, graph=None) -> dict:
    """Where each module's flows start, as `find_entry_points` and the pre-map left them (`flow_entries.evidence`, whose
    gaps that step told): one line an entry, its place, what it is and its method and route or its name; the processes
    (a binary, a script, a service) before the routes, at most `ENTRY_ITEMS` a module and a count of the others. The
    module is the graph's that holds the file (`modules.owners_of`); "" where none does."""
    from daodan.core import modules
    from daodan.core.entry_points import flow_entries
    graph = _graph(Path(manifest)) if graph is None else graph
    names = _units(graph)
    rows, _ = flow_entries.evidence(Path(manifest))
    lines: dict = {}
    for row in sorted(rows, key=lambda row: (bool(row.get("method")), str(row.get("site") or ""))):
        site = str(row.get("site") or "")
        file, _, line = site.rpartition(":")  # `path:line` or `path`: a text with no grammar
        owners = modules.owners_of(graph, file if line.isdecimal() else site) if graph.get("modules") else []
        words = (site, row.get("shape") or row.get("kind"), row.get("method"), row.get("path") or row.get("label"))
        lines.setdefault(names.get(owners[0], "") if owners else "", {})[
            " ".join(str(word)[:TEXT_CHARS] for word in words if word)] = None
    return {unit: [*list(found)[:ENTRY_ITEMS], *([f"+{len(found) - ENTRY_ITEMS}"] if len(found) > ENTRY_ITEMS else [])]
            for unit, found in sorted(lines.items())}


def _tracked(inventory) -> tuple[dict, str | None]:
    """The text files Git tracks that the snapshot does not record, each with its size, and why Git did not list
    them: a kind of file the snapshot does not read, a folder whose name starts with a dot. Never a file Daodan
    forbids (`source_files.is_forbidden`, `packet.is_secret_path`), one in a dependency folder, a link, one longer
    than the snapshot reads; binary files are told apart as Git does (`source_files.git_binary`)."""
    from daodan.core import source_files
    from daodan.core.tree_scope import DEPENDENCY_DIRS
    from daodan.ui import packet
    names, why = source_files.git_tracked(inventory.root)
    sizes = {}
    for rel in names:
        parts = rel.split("/")
        if rel in inventory.headers or DEPENDENCY_DIRS.intersection(parts) or packet.is_secret_path(rel):
            continue
        path = inventory.root.joinpath(*parts)
        try:
            status = os.lstat(path)
        except OSError:
            continue
        if stat.S_ISREG(status.st_mode) and 0 < status.st_size <= source_files.MAX_FILE_BYTES \
                and not source_files.is_forbidden(parts[-1], path):
            sizes[rel] = status.st_size
    binary, unknown = source_files.git_binary(inventory.root, sorted(sizes))
    return ({} if unknown else {rel: size for rel, size in sizes.items() if rel not in binary}), why or unknown


def _evidence(inventory, graph: dict) -> tuple[dict, dict, str | None]:
    """The index of the files that may write a command, by unit (`{unit: {path: size}}`); the mark of each (its hash
    in the snapshot, else its size), which is what a record's freshness reads; and why the files outside
    the snapshot are not in it, where Git does not list them."""
    from daodan.core import modules
    from daodan.ui import packet
    names = _units(graph)
    outside, why = _tracked(inventory)
    sizes = {rel: header.get("size") or 0 for rel, header in inventory.headers.items()
             if header.get("language") is None and not packet.is_secret_path(rel)}
    marks = {**{rel: inventory.hash(rel) for rel in sizes}, **{rel: f"{size}" for rel, size in outside.items()}}
    found: dict = {}
    for rel, size in sorted({**sizes, **outside}.items()):
        owners = modules.owners_of(graph, rel) if size and graph.get("modules") else []
        if size:
            found.setdefault(names.get(owners[0], "") if owners else "", {})[rel] = size
    return found, marks, why


@contextlib.contextmanager
def _read(manifest: Path, graph: dict):
    """The snapshot beside `manifest` as a `Project` (its files and the evidence outside it, each read where it
    stands, a link never followed), with `_evidence`."""
    from daodan.core import confinement, source_files
    from daodan.core.module_inventory import StaleSource, _Inventory
    from daodan.core.snapshot_store import open_snapshot
    with open_snapshot(manifest) as store:
        inventory = _Inventory(store)
        found, marks, why = _evidence(inventory, graph)
        outside = marks.keys() - inventory.headers.keys()

        def text(rel: str) -> str | None:
            try:
                if rel in outside:
                    confinement.reject_link_chain(inventory.root / rel)
                    return source_files.read_text(inventory.root / rel)
                return inventory.text(rel)
            except (StaleSource, OSError, ValueError):
                return None
        folders = {posixpath.dirname(rel) for rel in outside}
        folders = {"/".join(folder.split("/")[:depth]) for folder in folders if folder
                   for depth in range(1, folder.count("/") + 2)}
        yield (Project(frozenset(inventory.files) | outside, frozenset(inventory.directories) | folders, text),
               found, marks, why)


def given(manifest: Path, *, graph=None, tech_record=None, stack_record=None, premap_record=None, evidence=None) -> dict:
    """The box's input from the records beside `manifest` (the static graph); nothing of the project runs.
    `evidence` is `_evidence`'s index and why it is partial, read here where not given."""
    from daodan.core import ui_context
    manifest = Path(manifest)
    graph = _graph(manifest) if graph is None else graph
    packet = ui_context.build_packet(manifest, graph=graph, tech_record=tech_record, stack_record=stack_record).to_dict()
    record = premap_record if premap_record is not None else _premap(manifest)
    if evidence is None:
        with _read(manifest.resolve(), graph) as (_project, found, _marks, why):
            evidence = found, why
    return {"schema": INPUT, "modules": packet["modules"], "edges": packet["edges"], "entries": entries(manifest, graph),
            "declared": declared(record), "evidence": evidence[0], "evidence_partial": evidence[1]}


def header(given: dict, name: str) -> str:
    """The unit's part of the input, the head of each of its calls: its module, or the modules for the whole system,
    then its edges (the packet's name its modules), its entries and the facts declared in its folder."""
    modules = given.get("modules") or ()
    module = next((one for one in modules if unit(one, modules) == name), None)
    lines = [f"UNIT: {name or 'the whole system'}"]
    if module is None:
        lines += ["MODULES: " + ", ".join(f"{one['name']} @{one['root']}" for one in given.get("modules") or ())]
    else:
        lines += [" ".join(f"{key}={','.join(value) if isinstance(value, list) else value}"
                           for key, value in module.items() if value and key != "name")]
    lines += [f"EDGE: {edge['source']} -> {edge['target']} ({edge['kind']})" for edge in given.get("edges") or ()
              if module is None or module["name"] in (edge["source"], edge["target"])][:HEAD_ITEMS]
    lines += [f"ENTRY: {entry}" for entry in (given.get("entries") or {}).get(name, ())]
    lines += [f"DECLARED {fact}: {json.dumps(entry, ensure_ascii=False, separators=(',', ':'))}"
              for fact, found in (given.get("declared") or {}).items() for entry in found
              if module is None or entry.get("root") == module["root"]][:HEAD_ITEMS]
    return "\n".join(lines)


def _pieces(text: str, size: int) -> list[str]:
    """`text` in pieces of at most `size` characters, cut at line ends (a longer line is cut where it must be)."""
    out, piece = [], ""
    for line in text.splitlines(keepends=True):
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


def _unit(given: dict, name: str, ask, text) -> list[dict]:
    """The answers of the calls of one unit: the files chosen in its index, then read within `READ` characters. What
    a module's calls find is that module's: their unit is its, whatever the model wrote."""
    files, head = given["evidence"][name], header(given, name)
    room = max(PIECE - len(head) - FOUND_CHARS, PIECE // 2)  # a header never takes more than half a call
    chosen: list[str] = []
    for part in _pieces("".join(f"{rel} {size}\n" for rel, size in sorted(files.items())), room):
        picked = ask(PICK.format(read=READ), PICKED, f"{head}\nFILES:\n{part}")
        chosen += [rel for rel in (picked or {}).get("files", ()) if rel in files and rel not in chosen]
    blocks, left = [], READ
    for rel in chosen:
        body = text(rel)
        if body is None or len(body) > left:
            continue  # the model knows the sizes and the count: a file over what is left is not read
        left -= len(body)
        numbered = "".join(f"{number}| {line}" for number, line in enumerate(body.splitlines(keepends=True), 1))
        numbered += "" if numbered.endswith("\n") else "\n"
        blocks += [f"=== {rel} ===\n{part}" for part in _pieces(numbered, room - len(rel) - 9)]
    answers, texts = [], _packed(blocks, room)
    for index, part in enumerate(texts):
        found = " | ".join(f"{one['kind']} {' '.join(one['argv'])}" for answer in answers for one in answer["commands"])
        last = f"FOUND: {found[:FOUND_CHARS] or '-'}\nLAST" if index == len(texts) - 1 else ""
        output = ask(SYSTEM, OUTPUT, f"{head}\n{part}{last}")
        answers += [output] if output else []
    if name:
        answers = [{**answer, "commands": [{**one, "unit": name} for one in answer["commands"]],
                    "gaps": [{**one, "unit": name} for one in answer["gaps"]]} for answer in answers]
    return answers


def asked(given: dict, ask, project: Project | None) -> dict | None:
    """The box's answer from its calls (see the module): None where calls were made and none was answered. Without a
    project no file is read, and the answer is empty."""
    answered: list[bool] = []

    def counted(system: str, schema: dict, text: str) -> dict | None:
        output = ask(system, schema, text)
        answered.append(output is not None)
        return output
    text = project.text if project is not None else lambda rel: None
    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        answers = [answer for found in pool.map(lambda name: _unit(given, name, counted, text),
                                                sorted(given.get("evidence") or {})) for answer in found]
    if answered and not any(answered):
        return None
    joined, seen = {"commands": [], "environment": [], "gaps": []}, set()
    for answer in answers:
        for field, identity in (("commands", lambda one: [one["root"], one["argv"], one["profile"], one["launcher"]]),
                                ("environment", lambda one: one["name"]), ("gaps", lambda one: one)):
            for one in answer[field]:
                key = json.dumps([field, identity(one)], sort_keys=True)
                if key not in seen:
                    seen.add(key)
                    joined[field].append(one)
    return joined


@dataclass(frozen=True)
class Project:
    """The project an answer is checked against: its files, its folders and the text of a file (None where absent)."""
    files: frozenset
    folders: frozenset
    text: Callable[[str], str | None]


def project(root: Path) -> Project:
    """A project folder on disk, `.git` left out: what an answer to an input file is checked against."""
    root = Path(root).resolve()
    files = frozenset(path.relative_to(root).as_posix() for path in root.rglob("*")
                      if ".git" not in path.relative_to(root).parts and path.is_file())

    def text(rel: str) -> str | None:
        path = (root / rel).resolve()
        if rel not in files or not path.is_relative_to(root):
            return None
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
    """What an answer may cite: the project's files and lines, the pre-map's `declared_in`, the input's modules.
    Without a project the places are not checked (`check` says so)."""

    def __init__(self, given: dict, project: Project | None):
        self.project = project
        self.units = {unit(module, given.get("modules")) for module in given.get("modules") or ()}
        self.declared = {entry.get("declared_in") for entries in (given.get("declared") or {}).values()
                         for entry in entries if entry.get("declared_in")}

    def lines(self, place: str) -> tuple[str, int | None, list[str] | None]:
        """The file of a place, its line and the file's lines: `path:line`, `path`, or `path#part` as the pre-map
        writes a place inside a manifest (a text with no grammar: the file is what stands before the mark)."""
        rel, colon, line = place.rpartition(":")
        if not (colon and line.isdigit()):
            rel, line = place, ""
        if self.project and rel not in self.project.files:
            rel = rel.partition("#")[0]
        text = self.project.text(rel) if self.project and rel in self.project.files else None
        return rel, int(line) if line else None, None if text is None else text.splitlines()

    def place(self, place: str) -> bool:
        if self.project is None or place in self.declared:
            return True
        _rel, line, lines = self.lines(place)
        return lines is not None and (line is None or 0 < line <= len(lines))

    def cited(self, place: str | None, has: str | None) -> bool:
        if self.project is None or place in self.declared:
            return place is not None
        if not place or not has:
            return False
        _rel, line, lines = self.lines(place)
        if not lines or line is not None and not 0 < line <= len(lines):
            return False
        around = lines if line is None else lines[max(0, line - 1 - NEAR):line + NEAR]  # no line: the whole file
        return " ".join(has.split()) in " ".join(" ".join(around).split())  # runs of white space as one

    def folder(self, root: str | None) -> bool:
        return root is not None and (self.project is None or root in self.project.folders)

    def command(self, one: dict) -> str | None:
        """Why the project does not show `one`, None where it does."""
        words = [*one["argv"], *(word for step in one["before"] for word in step["argv"])]
        if not one["argv"] and not one["launcher"]:
            return "no argv and no launcher"
        if any(not word.strip() or any(ord(char) < 32 for char in word) for word in words):
            return "a word of argv is empty or holds a control character"
        if not self.folder(_folder(one["root"])):
            return f"root {one['root']!r} is not a folder of the project"
        if one["unit"] is not None and one["unit"] not in self.units:
            return f"unit {one['unit']!r} is not a module of the input"
        if one["port"] is not None and not 0 < one["port"] < 65536:
            return f"port {one['port']} is not one"
        if not one["what"].strip():
            return "what is empty"
        if one["source"] == "proposal":
            if one["declared_in"] is not None or not one["rests_on"] or not (one["why"] or "").strip():
                return "a proposal has no declared_in, rests on places of the project and says why"
            unseen = next((place for place in one["rests_on"] if not self.place(place)), None)
            if unseen is not None:
                return f"it rests on {unseen!r}, no place of the project"
        elif not self.cited(one["declared_in"], one["has"]):
            return f"{one['declared_in']!r} does not hold {one['has']!r}"
        step = next((step for step in one["before"] if not self.folder(_folder(step["root"]))
                     or (step["declared_in"] is not None and not self.place(step["declared_in"]))), None)
        return None if step is None else f"a command before it is not in the project: {' '.join(step['argv'])[:80]}"

    def variable(self, one: dict) -> str | None:
        from daodan.core import commands
        if not commands._env_name(one["name"]):
            return f"{one['name']!r} is not a variable's name"
        if not one["read_in"] or not one["what"].strip():
            return "a variable is read somewhere and says what it is"
        unseen = next((place for place in [*one["read_in"], *filter(None, [one["default_in"]])]
                       if not self.place(place)), None)
        return None if unseen is None else f"{unseen!r} is no place of the project"


def check(given: dict, output: dict, project: Project | None) -> tuple[dict, list[dict]]:
    """`output` with each command and variable the project does not show dropped, each with its gap; its roots as
    folders from the project's root."""
    grounds = _Grounds(given, project)
    gaps = [] if project is not None else [boxes.gap(
        "box_places_unchecked", "no project was given: no file was read and no place the answer cites is checked",
        "give the project's folder")]
    if given.get("evidence_partial"):
        gaps.append(boxes.gap("box_evidence_partial", str(given["evidence_partial"])[:boxes.GAP_TEXT]))
    kept = {"commands": [], "environment": []}
    for field, why_not in (("commands", grounds.command), ("environment", grounds.variable)):
        for index, one in enumerate(output[field]):
            why = why_not(one)
            if why is None:
                kept[field].append({**one, "root": _folder(one["root"])} if field == "commands" else one)
            else:
                said = one.get("name") or f"{one['kind']} {' '.join(one['argv'])}"
                detail = f"{field}[{index}] ({said[:80]}): {why}"[:boxes.GAP_TEXT]
                gaps.append(boxes.gap(f"box_{field}_dropped", detail))
    return {**output, **kept}, gaps


BOX = boxes.Box(NAME, VERSION, OUTPUT, asked, check)


def label(reference: dict) -> dict:
    """The answer the box should give for a real case (`examples/<case>/commands.json`): its commands, variables and
    gaps in the box's schema, as the reference writes them. A reference names no profile: each is null."""
    names = lambda items: [item["name"] if isinstance(item, dict) else item for item in items or ()]  # noqa: E731
    places = lambda value: [value] if isinstance(value, str) else list(value or ())  # noqa: E731
    said = lambda value: value if isinstance(value, str) else None  # noqa: E731

    def launcher(value) -> dict | None:
        """A reference writes a launcher as the tool's name or as the tool's own fields: the box keeps three."""
        value = {"tool": value} if isinstance(value, str) else value
        return {key: said(value.get(key)) for key in ("tool", "type", "name")} if value else None

    commands = [{
        "kind": one["kind"], "unit": one.get("unit"), "root": one["root"], "argv": one["argv"],
        "launcher": launcher(one.get("launcher")),
        "source": one["source"], "declared_in": one.get("declared_in"), "has": one.get("has"),
        "rests_on": one.get("rests_on") or [], "why": one.get("why"), "profile": None,
        "env": [{"name": name, "value": value} for name, value in (one.get("env") or {}).items()],
        "surface": one.get("surface"), "port": one.get("port"), "runner": one.get("runner"), "scope": one.get("scope"),
        "before": [{"root": step["root"], "argv": step["argv"], "declared_in": step.get("declared_in")}
                   for step in one.get("before") or ()],
        "needs": {need: names((one.get("needs") or {}).get(need)) for need in NEEDS}, "what": one["what"],
    } for one in reference["commands"]]
    environment = [{"name": one["name"], "secret": one["secret"], "required": one["required"],
                    "read_in": places(one["read_in"]), "default_in": (places(one["default_in"]) or [None])[0],
                    "what": one["what"]} for one in reference.get("environment") or ()]
    gaps = [{"class": one["class"], "unit": one.get("unit"), "what": one["what"], "why": one["why"]}
            for one in reference.get("gaps") or ()]
    return {"commands": commands, "environment": environment, "gaps": gaps}


def path(manifest: Path) -> Path:
    """The box's record beside `manifest`."""
    return Path(manifest).with_name(FILE)


def recorded(manifest: Path) -> dict:
    return boxes.recorded(path(manifest), BOX)


def _sources(manifest: Path, graph, tech_record, stack_record, premap_record, marks: dict) -> str:
    """The digest of what the box reads: the packet's sources (`ui_context.packet_digest`), the entries, the pre-map's
    facts and the mark of each file of the evidence."""
    from daodan.core import ui_context
    packet = ui_context.packet_digest(manifest, graph=graph, tech_record=tech_record, stack_record=stack_record)
    facts = declared(premap_record if premap_record is not None else _premap(manifest))
    value = [packet, entries(manifest, graph), facts, marks]
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode("utf-8")).hexdigest()


def state(manifest: Path, *, graph=None, tech_record=None, stack_record=None, premap_record=None,
          environment=os.environ) -> str:
    """`fresh`, `stale` or `missing` for the record beside `manifest` (`boxes.state`)."""
    manifest = Path(manifest).resolve()
    graph = _graph(manifest) if graph is None else graph
    try:
        with _read(manifest, graph) as (_project, _found, marks, _why):
            sources = _sources(manifest, graph, tech_record, stack_record, premap_record, marks)
    except (OSError, ValueError):
        return "stale"
    return boxes.state(BOX, path(manifest), sources, environment)


def ensure(manifest: Path, *, graph=None, tech_record=None, stack_record=None, premap_record=None,
           environment=os.environ, engine=None) -> dict:
    """The record beside `manifest` (`boxes.ensure`), its files read from the snapshot and its answer checked
    against them."""
    manifest = Path(manifest).resolve()
    graph = _graph(manifest) if graph is None else graph
    with _read(manifest, graph) as (checked, found, marks, why):
        sources = _sources(manifest, graph, tech_record, stack_record, premap_record, marks)
        return boxes.ensure(BOX, path(manifest), sources,
                            lambda: given(manifest, graph=graph, tech_record=tech_record, stack_record=stack_record,
                                          premap_record=premap_record, evidence=(found, why)),
                            checked, environment=environment, engine=engine)


def merged(record: dict, box_record: dict | None) -> dict:
    """The pre-map `record` with the box's starts, tests and builds after its own, in its form and `proposto`
    (`by` `assistant`, never preselected); one the record already holds in its folder, or a folder whose command of
    that kind the user set, is left out. The record itself is not changed."""
    from daodan.core import commands as kept
    if not isinstance(box_record, dict) or box_record.get("state") != "ran":
        return record
    out = dict(record)
    for index, one in enumerate((box_record.get("output") or {}).get("commands") or ()):
        kind = one.get("kind")
        if kind not in kept.KINDS or not one.get("argv"):
            continue
        there = list(out.get(kind) or ())
        if any(posixpath.normpath(entry.get("root") or ".") == one["root"]
               and (list(entry.get("argv") or ()) == one["argv"]
                    or entry.get("by") == "user" and entry.get("grade") != kept.GRADES["assistant"])
               for entry in there):
            continue
        entry = {"root": one["root"], "argv": list(one["argv"]), "declared_in": f"{FILE}#commands.{index}",
                 "by": "assistant", "grade": kept.GRADES["assistant"], "proposed_by": PROPOSED_BY}
        if kind == "tests":
            entry["runner"] = one.get("runner") or one["argv"][0]
        else:
            entry.update(mode="start" if kind == "starts" else "build", runner=one["argv"][0], port=one.get("port"),
                         needs_build=False)
            if kind == "starts" and one.get("surface"):
                entry["surface"] = one["surface"]
        out[kind] = [*there, entry]
    return out
