"""The black box `commands`: how the project starts, tests, builds, prepares and debugs, in every environment it
declares, and a proposal where it declares none.

Input (`INPUT`, `given`): the static graph, no command run: the packet of `daodan.ui` (`ui_context.build_packet`:
stack, modules, their edges, paths and the trimmed manifests, orchestration files and docs), `entries`, where each
module's flows start (`find_entry_points` and the pre-map: one line an entry), and `declared`, the facts of the
pre-map (`FACTS`): the commands the build tools and the CI state, the services, the profiles and the toolchains, each
as words (a mapping gives its names, never its values). Each part has a budget: the model reads few tokens.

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

import hashlib
import json
import os
import posixpath
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from daodan.core import boxes

NAME, VERSION = "commands", 1
INPUT = "daodan/box/commands-input/v1"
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
DECLARED_CHARS = 8_000  # of the prompt's DECLARED, after the 20,000 of `daodan.ui`'s packet
ENTRY_ITEMS, ENTRY_CHARS = 8, 3_000  # the entries of a module, then a count of the others; the prompt's ENTRIES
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
    "You find every command of one software project: how each module, service, worker, interface and tool starts, "
    "tests, builds, prepares (installs, migrates, seeds, generates) and debugs, in every environment the project "
    "declares (development, production, test, a Compose, Spring or Rails profile, a variable such as NODE_ENV). You "
    "read a context Daodan wrote without running anything: STACK, MODULES, EDGES, PATHS, FILES, ENTRIES (where each "
    "module's flows start: path:line, what it is, its route or name) and DECLARED (what the build tools, the CI and "
    "the project's files already state).\n"
    "- A command the project writes has source ci, project or convention (the tool's own, as `cargo test`), "
    "declared_in the path:line that writes it, or a DECLARED entry's declared_in copied as it is, and has the text "
    "of that line that holds it.\n"
    "- Where the project declares no way to start, test, build, prepare or debug a module, an interface (web, "
    "webview, desktop, tui, android, ios, windows), a worker or the whole system, propose one: source proposal, "
    "declared_in null, rests_on the path:line places it is built from, why in one sentence. Never invent a script, "
    "a file, a flag, a port or a variable the context does not show.\n"
    "- One command per variant: another environment, profile, surface or port is another command, with profile and "
    "env set. argv is the command's words, no shell operators; root the folder it runs in; unit the MODULES name it "
    "belongs to, null for the whole system; before the commands that must run first.\n"
    "- environment lists the variables the commands read, never a value; gaps says what cannot be established.")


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


def entries(manifest: Path, graph=None) -> dict:
    """Where each module's flows start, as `find_entry_points` and the pre-map left them (`flow_entries.evidence`, whose
    gaps that step told): one line an entry, its place, what it is and its method and route or its name; the processes
    (a binary, a script, a service) before the routes, at most `ENTRY_ITEMS` a module and a count of the others. The
    module is the graph's that holds the file (`modules.owners_of`); "" where none does."""
    from daodan.core import modules
    from daodan.core.entry_points import flow_entries
    graph = _graph(Path(manifest)) if graph is None else graph
    names = {module["id"]: module.get("name") or module["id"] for module in graph.get("modules") or ()}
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


def given(manifest: Path, *, graph=None, tech_record=None, stack_record=None, premap_record=None) -> dict:
    """The box's input from the records beside `manifest` (the static graph); nothing of the project runs."""
    from daodan.core import ui_context
    graph = _graph(Path(manifest)) if graph is None else graph
    packet = ui_context.build_packet(manifest, graph=graph, tech_record=tech_record, stack_record=stack_record)
    record = premap_record if premap_record is not None else _premap(Path(manifest))
    return {"schema": INPUT, "context": packet.to_dict(), "entries": entries(manifest, graph), "declared": declared(record)}


def _section(title: str, lines, budget: int) -> list[str]:
    """`title` and the `lines` within `budget` characters, `[truncated]` where some are left; nothing without lines."""
    kept, used = [], 0
    for line in lines:
        if used + len(line) > budget:
            return [title, *kept, "[truncated]"]
        kept.append(line)
        used += len(line) + 1
    return [title, *kept] if kept else []


def prompt(given: dict) -> str:
    """The text the model reads: `daodan.ui`'s compact packet, then ENTRIES, a module a line, and DECLARED, a fact a
    line, each within its budget."""
    from daodan import ui
    text = ui.compact_prompt(ui.normalize_context(given.get("context") or {}))
    starts = (f"- {unit or '-'}: {' | '.join(found)}" for unit, found in (given.get("entries") or {}).items())
    facts = (f"- {fact}: {json.dumps(entry, ensure_ascii=False, separators=(',', ':'))}"
             for fact, items in (given.get("declared") or {}).items() for entry in items)
    return "\n".join([text, *_section("ENTRIES:", starts, ENTRY_CHARS), *_section("DECLARED:", facts, DECLARED_CHARS)])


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
        self.units = {module.get("name") for module in (given.get("context") or {}).get("modules") or ()}
        self.declared = {entry.get("declared_in") for entries in (given.get("declared") or {}).values()
                         for entry in entries if entry.get("declared_in")}

    def lines(self, place: str) -> tuple[str, int | None, list[str] | None]:
        rel, colon, line = place.rpartition(":")
        if not (colon and line.isdigit()):
            rel, line = place, ""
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
        return bool(lines and line and 0 < line <= len(lines)
                    and has.strip() in "\n".join(lines[max(0, line - 1 - NEAR):line + NEAR]))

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
        if one["kind"] == "tests" and not one["runner"]:
            return "tests name their runner"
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
        "box_places_unchecked", "no project was given: the places the answer cites are not checked",
        "give the project's folder")]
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


BOX = boxes.Box(NAME, VERSION, SYSTEM, OUTPUT, prompt, check)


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


def _sources(manifest: Path, graph, tech_record, stack_record, premap_record) -> str:
    """The digest of what `given` reads: the packet's sources (`ui_context.packet_digest`), the entries and the
    pre-map's facts."""
    from daodan.core import ui_context
    graph = _graph(manifest) if graph is None else graph
    packet = ui_context.packet_digest(manifest, graph=graph, tech_record=tech_record, stack_record=stack_record)
    facts = declared(premap_record if premap_record is not None else _premap(manifest))
    value = [packet, entries(manifest, graph), facts]
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode("utf-8")).hexdigest()


def state(manifest: Path, *, graph=None, tech_record=None, stack_record=None, premap_record=None,
          environment=os.environ) -> str:
    """`fresh`, `stale` or `missing` for the record beside `manifest` (`boxes.state`)."""
    manifest = Path(manifest).resolve()
    try:
        sources = _sources(manifest, graph, tech_record, stack_record, premap_record)
    except (OSError, ValueError):
        return "stale"
    return boxes.state(BOX, path(manifest), sources, environment)


def ensure(manifest: Path, *, graph=None, tech_record=None, stack_record=None, premap_record=None,
           environment=os.environ, engine=None) -> dict:
    """The record beside `manifest` (`boxes.ensure`), its answer checked against the snapshot's files."""
    from daodan.core.module_inventory import StaleSource, _Inventory
    from daodan.core.snapshot_store import open_snapshot
    manifest = Path(manifest).resolve()
    sources = _sources(manifest, graph, tech_record, stack_record, premap_record)
    with open_snapshot(manifest) as store:
        inventory = _Inventory(store)

        def text(rel: str) -> str | None:
            try:
                return inventory.text(rel)
            except (StaleSource, OSError, ValueError):
                return None
        checked = Project(frozenset(inventory.files), frozenset(inventory.directories), text)
        return boxes.ensure(BOX, path(manifest), sources,
                            lambda: given(manifest, graph=graph, tech_record=tech_record, stack_record=stack_record,
                                          premap_record=premap_record),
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
