#!/usr/bin/env python3
"""Check the graph references written by hand for real projects (`graph.json` of a fixture in `examples/`).

    python tests/references/real_references.py                 # the shape of every graph reference, no checkout needed
    python tests/references/real_references.py CASE CHECKOUT   # also every path, symbol and line it cites, in a checkout of the case
                                              # at the commit its `source.json` names
    python tests/references/real_references.py registry        # write docs/real-cases/COMMANDS.md from every `commands.json`

A real case that measures the whole of Daodan is one folder, `examples/CASE/`:
`source.json` (repository and commit), `expected.json` (the pre-map: `project-model/SCHEMA.md`), `system.json` (the
system map with its flows, checked by `reference.py`) and `graph.json`. The graph (`daodan/real-graph-expected/v1`)
is what the eight steps should give below the map: modules, technologies, entry points, the routes with their
callers, the calls to externals, the stores and the gaps. A module is a unit the build tool declares, as `find_modules`
gives it; it carries what the box `runnable` says of it (`runnable`, `type`, `description`: the label of its case). Its type
says whether it is an active module of the software, one with code and a role in the flows (an interface or one of
`runnable.KINDS`), or a support unit outside them (`runnable.SUPPORT`, never runnable): the owner's rule, 7 December
2026. In a checkout a cited `path` exists, a `path:line` is a line of that file, the name after `path::` is written in that file, and a route's `at` line holds its path (or its
`literal`, where the framework takes the path from the file's place). Nothing here runs the project's code.

Where the case has `commands.json` (`commands-brief.md`: what tests, starts, builds, prepares or debugs each module
and interface), its shape is checked with the graph's, and in a checkout every line it cites holds its `has`. A
reference is the answer of an ideal Daodan, so it follows the boxes' own criteria (the owner's rule, 7 December 2026); a
command counts for a module when it is its own (`unit`) or names it among its `targets`:
- an active module that runs has a start and a test, or a gap of its own that says why (`commands.LABELLED_GAPS`);
- an active module that does not run (a library, a plugin) has a command that builds or tests it
  (`MODULE_KINDS`), or a gap of its own that says why;
- a support unit needs no command: zero is its normal state, and what it declares is kept.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from daodan.core import registry_build, service_registry, system_map  # noqa: E402
from daodan.core.boxes.commands import (ASKED, GAP_CLASSES, KINDS as COMMAND_KINDS,  # noqa: E402 - the box answers in them
                                        LABELLED_GAPS, SOURCES as COMMAND_GRADES, TEST_SCOPES)
from daodan.core.module_taxonomy import (MODULE_EDGE_KINDS, MODULE_KINDS as MODULE_TYPES,  # noqa: E402
                                         SUPPORT_KINDS as SUPPORT, SURFACES, duplicate_unit_identities,
                                         norm_root, unit_key, validate_module_classification)
from reference import Project  # noqa: E402

TYPES = (*SURFACES, *(k for k in MODULE_TYPES if k != "app"), "engine", *SUPPORT)
TECH_ALIASES = {"github-actions": "github.actions", "tailwindcss": "tailwind", "junit4": "junit", "junit5": "junit"}

FIXTURES = HERE.parents[1] / "examples"
GRAPH_SCHEMA = "daodan/real-graph-expected/v1"
GRAPH_FIELDS = {"schema", "case", "modules", "module_edges", "externals", "entry_points", "routes", "external_calls",
                "stores", "config", "gaps"}
# A cited place, on text that has no grammar (a reference's own strings): `path`, `path:line` or `path::Symbol`.
PLACE = re.compile(r"(?P<path>[^:\s]+?)(?::(?P<line>\d+)|::(?P<symbol>\S+))?")


def parse_place(place: object) -> tuple[str, int | None, str | None] | None:
    """Parse `path`, `path:line`, or `path::Symbol`, allowing internal spaces in paths and `::` in symbols.

    Returns `(path, line, symbol)` or None when malformed (empty, URL, wildcard, non-positive line, or bad `:`).
    """
    if not isinstance(place, str) or not place or place != place.strip():
        return None
    if any(ch in place for ch in ("\r", "\n", "\t", "*")) or "://" in place:
        return None
    if "::" in place:
        path, _, symbol = place.partition("::")
        if not path or not symbol or ":" in path or any(ch.isspace() for ch in symbol):
            return None
        return path, None, symbol
    if ":" in place:
        path, _, line_str = place.rpartition(":")
        if not path or ":" in path or not line_str.isdigit():
            return None
        line = int(line_str)
        return (path, line, None) if line >= 1 else None
    return place, None, None
# The fields of a graph whose strings are places; the others are words (a method, a label, a sentence).
PLACES = {"manifest", "root", "declared_in", "at", "caller", "handler", "middleware", "used_by", "template", "in",
          "rendered_by", "symbol", "static", "reads", "writes"}
# A support unit: a build unit outside the flows, never runnable. `config`: configuration alone, or a manifest with no
# code; `workspace`: a root or an orchestrator of the others with no product code of its own; `test`: a suite that
# exercises other units; `benchmark`; `example`: an example, demo, playground or sample of the delivered modules.
NOT_STARTED = ("library", "plugin", *SUPPORT)  # legacy types of a unit that does not start (removed in Task 10 cutover)
MODULE_KINDS = ("builds", "tests", "starts")  # what an active module that does not run needs one of
COMMANDS_SCHEMA = "daodan/real-commands-expected/v1"
COMMANDS_FIELDS = {"schema", "case", "commit", "made", "commands", "environment", "logins", "gaps"}
USED_FOR = ("tests", "starts", "builds", "prepares", "debug", "release")
SET_IN_WHERE = ("ci", "compose", "dockerfile", "deployment", "template", "env file", "script", "docs")
SET_IN_HOW = ("literal", "secret", "variable", "reference", "empty")
# Variables supplied by the container builder, the CI runner or the operating system, not by a person running the project.
PLATFORM_ENV = frozenset({"TARGETARCH", "TARGETOS", "TARGETPLATFORM", "TARGETVARIANT", "BUILDPLATFORM", "BUILDARCH",
                          "BUILDOS", "BUILDVARIANT", "CI", "PWD", "PATH", "HOME", "USER", "TARGET_TEMP_DIR"})
PLATFORM_PREFIXES = ("GITHUB_", "RUNNER_")
COMMAND_PLACES = {"declared_in", "port_in", "at", "rests_on", "configured_in", "evidence", "read_in", "default_in", "also_in",
                  "inside", "checked_at", "documented_in"}
LOGIN_METHODS = ("form", "external provider", "token", "basic", "api key", "certificate")
ACCOUNTS = ("seed", "fixture", "registration", "external", "none")


def cases() -> list[str]:
    """The real cases whose graph reference is written."""
    return sorted(folder.name for folder in FIXTURES.iterdir() if folder.is_dir() and (folder / "graph.json").is_file())


def _load(case: str) -> dict:
    return json.loads((FIXTURES / case / "graph.json").read_text(encoding="utf-8"))


def shape(case: str) -> list[str]:
    """What is wrong in the graph reference of a case without reading its code."""
    graph, problems = _load(case), []
    if graph.get("schema") != GRAPH_SCHEMA or graph.get("case") != case or set(graph) != GRAPH_FIELDS:
        problems.append(f"{case}: schema {GRAPH_SCHEMA}, its case and the fields {', '.join(sorted(GRAPH_FIELDS))}")
    known = system_map._registry_names()
    problems += [f"{case}: {e['registry']} is not an id of the service registry"
                 for e in graph.get("externals", []) if e.get("registry") and e["registry"] not in known]
    modules = graph.get("modules", [])
    _, accepted, _ = _unit_index(modules)
    names = accepted | {m["name"] or m["root"] for m in modules}  # a module without a name is named by its root
    for m in modules:
        label = m.get("name") or m.get("root")
        if "category" in m:
            if not m.get("description"):
                problems.append(f"{case}: module {label}: missing description")
            problems += [f"{case}: module {label}: {err}" for err in validate_module_classification(m)]
        elif not (isinstance(m.get("runnable"), bool) and m.get("description")
                  and m.get("type") in TYPES and (m["type"] in NOT_STARTED) != m["runnable"]):
            problems.append(
                f"{case}: module {label}: runnable (true or false), a description, and a type among "
                f"{', '.join(TYPES)} ({', '.join(NOT_STARTED)} only for one that does not start)"
            )
    problems += [f"{case}: {entry.get('module')} is not a module" for entries in graph.get("entry_points", {}).values()
                 for entry in entries if entry.get("module") is not None and entry["module"] not in names]
    return problems


def _places(value, field: str | None = None, places=PLACES):
    """The strings of a reference that are places: those under a field of `places`, at any depth below it."""
    if isinstance(value, dict):
        for key, item in value.items():
            yield from _places(item, key if key in places else field if key in ("writes", "reads") else None, places)
    elif isinstance(value, list):
        for item in value:
            yield from _places(item, field, places)
    elif isinstance(value, str) and field:
        yield value


def _place_problem(place: str, checkout: Path) -> str | None:
    parsed = parse_place(place)
    if parsed is None:
        return f"{place}: not a path, a path:line or a path::Symbol"
    rel, line, symbol = parsed
    target = checkout / rel
    if not target.exists():
        return f"{place}: {rel} is not in the checkout"
    if line or symbol:
        if not target.is_file():
            return f"{place}: {rel} is not a file"
        lines = target.read_text(encoding="utf-8", errors="replace").splitlines()
        if line and not (0 < line <= len(lines) and lines[line - 1].strip()):
            return f"{place}: no such line, or an empty one"
        if symbol and not any(symbol.rsplit(".", 1)[-1].rsplit("::", 1)[-1] in text for text in lines):
            return f"{place}: {symbol} is not written in the file"
    return None


def cited(case: str, checkout: Path) -> list[str]:
    """What the graph reference of a case cites that a checkout of the case does not hold."""
    graph = _load(case)
    problems = [f"{case}: {p}" for p in (_place_problem(place, checkout) for place in _places(graph)) if p]
    for route in graph["entry_points"].get("route", []):
        path = route["path"].split("*")[0].rstrip("/") or "/"
        parsed = parse_place(route["at"])
        if parsed and parsed[1] and (checkout / parsed[0]).is_file():
            rel, line_no, _ = parsed
            lines = (checkout / rel).read_text(encoding="utf-8", errors="replace").splitlines()
            if line_no <= len(lines) and route.get("literal", path) not in lines[line_no - 1]:
                problems.append(f"{case}: route {route['path']}: line {route['at']} does not hold {route.get('literal', path)}")
    return problems


def _commands(case: str) -> dict | None:
    path = FIXTURES / case / "commands.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def _system(case: str) -> dict:
    return json.loads((FIXTURES / case / "system.json").read_text(encoding="utf-8"))


def _command_problems(one: dict, units: set, interfaces: set) -> list[str]:
    """What is wrong in one command of `commands.json`, without reading the project."""
    problems, source, argv = [], one.get("source"), one.get("argv")
    if one.get("kind") not in COMMAND_KINDS:
        problems.append(f"kind is one of {', '.join(COMMAND_KINDS)}")
    if source not in COMMAND_GRADES or one.get("grade") != COMMAND_GRADES[source]:
        problems.append("source is ci, project, convention (dichiarato) or proposal (proposto)")
    if not (isinstance(argv, list) and all(isinstance(word, str) and word for word in argv) and (argv or one.get("launcher"))):
        problems.append("argv is the command's words, empty only beside a launcher")
    if (one.get("unit") not in units) if not one.get("whole_system") else one.get("unit") is not None:
        problems.append(f"unit {one.get('unit')!r} is a module of the graph, or null with whole_system")
    if one.get("interface") is not None and one["interface"] not in interfaces:
        problems.append(f"interface {one['interface']!r} is not a node of system.json")
    if source == "proposal" and not (one.get("rests_on") and one.get("why") and "declared_in" not in one):
        problems.append("a proposal has rests_on and why, and no declared_in")
    if source in COMMAND_GRADES and source != "proposal" and not (one.get("declared_in") and one.get("has")):
        problems.append("a declared command has declared_in and has")
    if one.get("kind") == "tests" and not one.get("runner"):
        problems.append("tests name their runner")
    if one.get("kind") == "tests" and "scope" in one and one["scope"] not in TEST_SCOPES:
        problems.append(f"test scope is one of {', '.join(TEST_SCOPES)}")
    if "surface" in one and one["surface"] not in registry_build.SURFACES:
        problems.append(f"surface is one of {', '.join(registry_build.SURFACES)}")
    if one.get("in_daodan") != "not measured" or not one.get("what"):
        problems.append('what, and in_daodan "not measured"')
    return problems


def _unit_index(modules: list[dict]) -> tuple[dict[str, dict], set[str], set[str]]:
    """Return `(by_unit_key, unique_aliases, ambiguous_names)` for a case's modules."""
    by_key: dict[str, dict] = {}
    name_counts: dict[str, int] = {}
    root_counts: dict[str, int] = {}
    for mod in modules:
        name = mod.get("name")
        root = norm_root(mod.get("root"))
        if isinstance(name, str) and name.strip():
            name_counts[name] = name_counts.get(name, 0) + 1
        root_counts[root] = root_counts.get(root, 0) + 1
    ambiguous = {n for n, c in name_counts.items() if c > 1} | {r for r, c in root_counts.items() if c > 1}
    accepted: set[str] = set()
    for mod in modules:
        ukey = unit_key(mod.get("name"), mod.get("root"), mod.get("tool"), all_units=modules)
        by_key[ukey] = mod
        accepted.add(ukey)
        name = mod.get("name")
        root = norm_root(mod.get("root"))
        if isinstance(name, str) and name.strip() and name_counts[name] == 1:
            accepted.add(name)
        if root_counts[root] == 1:
            accepted.add(root)
    return by_key, accepted, ambiguous


def _resolve_unit_key(ref: object, modules: list[dict]) -> str | None:
    """Resolve an unambiguous module reference (`unit_key`, unique `name`, or unique `root`) to its `unit_key`."""
    if not isinstance(ref, str) or not ref.strip():
        return None
    name_counts: dict[str, int] = {}
    root_counts: dict[str, int] = {}
    for mod in modules:
        name = mod.get("name")
        root = norm_root(mod.get("root"))
        if isinstance(name, str) and name.strip():
            name_counts[name] = name_counts.get(name, 0) + 1
        root_counts[root] = root_counts.get(root, 0) + 1
    for mod in modules:
        ukey = unit_key(mod.get("name"), mod.get("root"), mod.get("tool"), all_units=modules)
        if ref == ukey:
            return ukey
    for mod in modules:
        name = mod.get("name")
        if isinstance(name, str) and name == ref and name_counts.get(name) == 1:
            return unit_key(name, mod.get("root"), mod.get("tool"), all_units=modules)
    norm = norm_root(ref)
    for mod in modules:
        root = norm_root(mod.get("root"))
        if (ref == root or (norm == root and ("/" in ref or ref == "."))) and root_counts.get(root) == 1:
            return unit_key(mod.get("name"), mod.get("root"), mod.get("tool"), all_units=modules)
    return None


def strict_shape(case: str, graph: dict | None = None) -> list[str]:
    """Canonical protocol validation for `graph.json` (taxonomy, identity, edge kinds, externals, aliases)."""
    graph = _load(case) if graph is None else graph
    problems: list[str] = []
    if graph.get("schema") != GRAPH_SCHEMA or graph.get("case") != case or set(graph) != GRAPH_FIELDS:
        problems.append(f"{case}: schema {GRAPH_SCHEMA}, its case and the fields {', '.join(sorted(GRAPH_FIELDS))}")
    reg_entries = {e["id"]: e for e in service_registry.load()["entries"]}
    modules = graph.get("modules", [])
    problems += [f"{case}: {err}" for err in duplicate_unit_identities(modules)]

    for m in modules:
        label = m.get("name") or m.get("root")
        if not m.get("description"):
            problems.append(f"{case}: module {label}: missing description")
        if not isinstance(m.get("manifest"), str) or not m["manifest"].strip():
            problems.append(f"{case}: module {label}: manifest is required (never null)")
        problems += [f"{case}: module {label}: {err}" for err in validate_module_classification(m)]
        for tech in m.get("technologies") or ():
            if isinstance(tech, str) and tech.casefold() in TECH_ALIASES:
                problems.append(f"{case}: module {label}: technology alias {tech!r} must use {TECH_ALIASES[tech.casefold()]!r}")

    for idx, edge in enumerate(graph.get("module_edges", [])):
        if edge.get("kind") not in MODULE_EDGE_KINDS:
            problems.append(f"{case}: module_edges[{idx}]: kind {edge.get('kind')!r} not in MODULE_EDGE_KINDS")
        for side in ("from", "to"):
            if _resolve_unit_key(edge.get(side), modules) is None:
                problems.append(f"{case}: module_edges[{idx}].{side}: unresolved or ambiguous module {edge.get(side)!r}")

    for ext in graph.get("externals", []):
        reg = ext.get("registry")
        if reg:
            if reg not in reg_entries:
                problems.append(f"{case}: {reg} is not an id of the service registry")
            else:
                cat = reg_entries[reg].get("category") or ("service" if reg_entries[reg].get("kind") == "service" else "tool")
                if cat in ("framework", "library"):
                    problems.append(f"{case}: external {reg!r} has registry category {cat!r} (not a service)")

    for entries in graph.get("entry_points", {}).values():
        for entry in entries:
            mod_ref = entry.get("module")
            if mod_ref is not None and _resolve_unit_key(mod_ref, modules) is None:
                problems.append(f"{case}: entry_point module {mod_ref!r} is unresolved or ambiguous")
    return problems


def strict_commands_shape(case: str, *, graph: dict | None = None, commands: dict | None = None, system: dict | None = None) -> list[str]:
    """Canonical protocol validation for `commands.json` (unambiguous unit keys, no support starts)."""
    commands = _commands(case) if commands is None else commands
    if commands is None:
        return []
    graph = _load(case) if graph is None else graph
    system = _system(case) if system is None else system
    modules = graph.get("modules", [])
    by_key, accepted, ambiguous = _unit_index(modules)
    problems: list[str] = []
    if commands.get("schema") != COMMANDS_SCHEMA or commands.get("case") != case or set(commands) != COMMANDS_FIELDS:
        problems.append(f"{case}: commands: schema {COMMANDS_SCHEMA}, its case and the fields {', '.join(sorted(COMMANDS_FIELDS))}")
    interfaces = {node["name"] for node in system["nodes"]}
    for index, one in enumerate(commands.get("commands", [])):
        where = f"{case}: command {index} ({one.get('kind')} of {one.get('unit')})"
        problems += [f"{where}: {problem}" for problem in _command_problems(one, accepted, interfaces)]
        unit_ref = one.get("unit")
        if not one.get("whole_system") and isinstance(unit_ref, str):
            resolved = _resolve_unit_key(unit_ref, modules)
            if resolved is None:
                if unit_ref in ambiguous:
                    problems.append(f"{where}: ambiguous unit {unit_ref!r}; use unit_key")
            else:
                mod = by_key[resolved]
                if one.get("kind") == "starts" and mod.get("kind") == "workspace":
                    problems.append(f"{where}: workspace unit cannot own a 'starts' command; use whole_system or targets")
        for tgt in one.get("targets") or ():
            if _resolve_unit_key(tgt, modules) is None:
                problems.append(f"{where}: target {tgt!r} is unresolved or ambiguous")
    for gap in commands.get("gaps", []):
        unit_ref = gap.get("unit")
        if unit_ref is not None and _resolve_unit_key(unit_ref, modules) is None:
            problems.append(f"{case}: gap unit {unit_ref!r} is unresolved or ambiguous")
    for env in commands.get("environment", []):
        for u in env.get("units") or ():
            if _resolve_unit_key(u, modules) is None:
                problems.append(f"{case}: env {env.get('name')!r} unit {u!r} is unresolved or ambiguous")
    acted = {(one.get("kind"), _resolve_unit_key(u, modules))
             for one in commands.get("commands", [])
             for u in (one.get("unit"), *(one.get("targets") or ())) if u}
    told = {(LABELLED_GAPS.get(gap.get("class")), _resolve_unit_key(gap.get("unit"), modules))
            for gap in commands.get("gaps", []) if gap.get("unit")}
    gapped = {_resolve_unit_key(gap.get("unit"), modules) for gap in commands.get("gaps", []) if gap.get("unit")}
    runs = sorted(ukey for ukey, mod in by_key.items() if mod.get("runnable"))
    passive = sorted(ukey for ukey, mod in by_key.items()
                     if not mod.get("runnable") and mod.get("category") != "support" and mod.get("type") not in SUPPORT)
    problems += [f"{case}: module {ukey}: it runs, with no {kind} command and no gap of its own that says why"
                 for ukey in runs for kind in ASKED if (kind, ukey) not in acted | told]
    problems += [f"{case}: module {ukey}: no command builds or tests it, and no gap of its own that says why"
                 for ukey in passive if not any((kind, ukey) in acted for kind in MODULE_KINDS) and ukey not in gapped]
    return problems


def commands_shape(case: str) -> list[str]:
    """What is wrong in the commands reference of a case without reading its code; nothing where it has none."""
    commands = _commands(case)
    if commands is None:
        return []
    problems = []
    if commands.get("schema") != COMMANDS_SCHEMA or commands.get("case") != case or set(commands) != COMMANDS_FIELDS:
        problems.append(f"{case}: commands: schema {COMMANDS_SCHEMA}, its case and the fields {', '.join(sorted(COMMANDS_FIELDS))}")
    raw_modules = _load(case)["modules"]
    by_key, accepted, _ = _unit_index(raw_modules)
    units = accepted | {module["name"] or module["root"] for module in raw_modules}
    interfaces = {node["name"] for node in _system(case)["nodes"]}
    for index, one in enumerate(commands.get("commands", [])):
        where = f"{case}: command {index} ({one.get('kind')} of {one.get('unit')})"
        problems += [f"{where}: {problem}" for problem in _command_problems(one, units, interfaces)]
    # Match both raw names (legacy) and unit_keys (canonical) during migration
    acted = set()
    for one in commands.get("commands", []):
        for u in (one.get("unit"), *(one.get("targets") or ())):
            if u:
                acted.add((one.get("kind"), u))
                if (resolved := _resolve_unit_key(u, raw_modules)) is not None:
                    acted.add((one.get("kind"), resolved))
    told, gapped = set(), set()
    for gap in commands.get("gaps", []):
        u = gap.get("unit")
        if u:
            told.add((LABELLED_GAPS.get(gap.get("class")), u))
            gapped.add(u)
            if (resolved := _resolve_unit_key(u, raw_modules)) is not None:
                told.add((LABELLED_GAPS.get(gap.get("class")), resolved))
                gapped.add(resolved)
    runs = sorted(ukey for ukey, module in by_key.items() if module.get("runnable"))
    passive = sorted(ukey for ukey, module in by_key.items()
                     if not module.get("runnable") and module.get("category") != "support"
                     and module.get("type") not in SUPPORT)
    def _has_acted(kind: str, ukey: str, mod: dict) -> bool:
        raw = mod.get("name") or mod.get("root")
        return (kind, ukey) in acted or (kind, raw) in acted
    def _has_told(kind: str, ukey: str, mod: dict) -> bool:
        raw = mod.get("name") or mod.get("root")
        return (kind, ukey) in told or (kind, raw) in told
    def _has_gap(ukey: str, mod: dict) -> bool:
        raw = mod.get("name") or mod.get("root")
        return ukey in gapped or raw in gapped
    problems += [f"{case}: module {by_key[ukey].get('name') or by_key[ukey].get('root')}: it runs, with no {kind} command and no gap of its own that says why"
                 for ukey in runs for kind in ASKED if not (_has_acted(kind, ukey, by_key[ukey]) or _has_told(kind, ukey, by_key[ukey]))]
    problems += [f"{case}: module {by_key[ukey].get('name') or by_key[ukey].get('root')}: no command builds or tests it, and no gap of its own that says why"
                 for ukey in passive if not any(_has_acted(kind, ukey, by_key[ukey]) for kind in MODULE_KINDS) and not _has_gap(ukey, by_key[ukey])]
    names = [one.get("name") for one in commands.get("environment", [])]
    problems += [f"{case}: variable {one.get('name')}: one entry per name, with secret, required, read_in, a default_in "
                 f"(a place or null), its units among the modules and what"
                 for one in commands.get("environment", [])
                 if not (one.get("name") and names.count(one["name"]) == 1 and isinstance(one.get("secret"), bool)
                         and isinstance(one.get("required"), bool) and one.get("read_in") and "default_in" in one
                         and one.get("what") and set(one.get("units", ["?"])) <= units)]
    problems += [f"{case}: variable {one.get('name')}: used_for among {', '.join(USED_FOR)} and set_in where/how from commands-brief.md"
                 for one in commands.get("environment", [])
                 if not (set(one.get("used_for", [])) <= set(USED_FOR)
                         and all(isinstance(s, dict) and s.get("where") in SET_IN_WHERE and s.get("how") in SET_IN_HOW
                                 for s in one.get("set_in", [])))]
    declared = set(names)
    problems += [f"{case}: command {index}: needs the variable {need['name']}, which environment does not list"
                 for index, one in enumerate(commands.get("commands", []))
                 for need in (one.get("needs") or {}).get("env", []) if need.get("name") not in declared]
    for index, one in enumerate(commands.get("logins", [])):
        account = one.get("account") or {}
        if not (one.get("method") in LOGIN_METHODS and account.get("from") in ACCOUNTS and one.get("at") and one.get("has")
                and one.get("what") and (one.get("unit") in units or one.get("unit") is None and one.get("external") in interfaces)
                and (one.get("interface") is None or one["interface"] in interfaces)
                and set(account.get("env") or []) <= declared):
            problems.append(f"{case}: login {index}: method one of {', '.join(LOGIN_METHODS)}; account.from one of "
                            f"{', '.join(ACCOUNTS)}, its env among the variables; at, has, what; unit and interface that exist")
    problems += [f"{case}: gap {index}: what, why and a class of commands-brief.md, not {gap.get('class')!r}"
                 for index, gap in enumerate(commands.get("gaps", []))
                 if not (gap.get("class") in GAP_CLASSES and gap.get("what") and gap.get("why"))]
    return problems


def commands_cited(case: str, checkout: Path) -> list[str]:
    """What the commands reference of a case cites that a checkout does not hold: a place, or the text of a line."""
    commands = _commands(case)
    if commands is None:
        return []
    project = Project(checkout)
    problems = [f"{case}: {p}" for p in (_place_problem(place, checkout) for place in _places(commands, None, COMMAND_PLACES)) if p]
    for index, one in enumerate(commands["commands"]):
        if one.get("declared_in"):
            problems += project.cited(one["declared_in"], one.get("has"), f"{case}: command {index}")
    for index, one in enumerate(commands.get("logins", [])):
        problems += project.cited(one.get("at", ""), one.get("has"), f"{case}: login {index}")
    return problems


REGISTRY = HERE.parents[1] / "docs/real-cases/COMMANDS.md"
REGISTRY_KINDS = {"tests": "Tests", "starts": "Starts", "builds": "Builds", "prepares": "Prepares", "debug": "Debug"}


def _table(head: list[str], rows: list[list]) -> list[str]:
    """A Markdown table; a cell's `|` is escaped and an empty table is one sentence."""
    if not rows:
        return ["None.", ""]
    line = lambda cells: "| " + " | ".join(str(cell).replace("|", "\\|").replace("\n", " ") for cell in cells) + " |"
    return [line(head), line(["---"] * len(head)), *map(line, rows), ""]


def _platform_env(name: str) -> bool:
    """Whether a variable is supplied by the container builder, the CI runner or the operating system."""
    return name in PLATFORM_ENV or name.startswith(PLATFORM_PREFIXES)


def registry() -> str:
    """The register of the corpus, from every `commands.json`: per case what the project declares to test, start,
    build, prepare and debug, what is proposed where it declares nothing, the variables, the logins and the gaps."""
    found = {case: commands for case in cases() if (commands := _commands(case))}
    code = lambda text: f"`{text}`" if text else ""
    places = lambda value: ", ".join(map(code, value)) if isinstance(value, list) else code(value)
    said = lambda one: code(" ".join(one["argv"]) or one.get("launcher", {}).get("type", ""))
    unit = lambda one: "whole system" if one.get("whole_system") else one.get("unit") or ""
    each = lambda field: [(case, one) for case, commands in found.items() for one in commands.get(field, [])]
    declared = [(case, one) for case, one in each("commands") if one["source"] != "proposal"]
    proposed = [(case, one) for case, one in each("commands") if one["source"] == "proposal"]
    # A person must give it locally: required for local work (not release-only, not supplied by the builder/CI/OS),
    # no default, and no file of the project writes a value for it.
    unset = lambda one: (
        one["required"] and not one["default_in"]
        and not _platform_env(one["name"])
        and set(one.get("used_for") or ()) != {"release"}
        and not any(given["how"] == "literal" or given["where"] == "env file" for given in one.get("set_in", []))
    )
    count = lambda case, pairs, kind=None: sum(1 for c, one in pairs if c == case and kind in (None, one["kind"]))
    lines = ["# Register of the commands of the corpus", "",
             "Written by `python ../system-map/real_references.py registry` from the `commands.json` of the real cases "
             "([`commands-brief.md`](../system-map/commands-brief.md)): never edited by hand.", "",
             "These are references written by reading the source, not outputs of Daodan: no command was run "
             "(`in_daodan` is «not measured» everywhere). Of a secret there is the name and the line, never the value.", "",
             f"{len(found)} cases, {len(declared)} declared commands, {len(proposed)} proposed, "
             f"{len(each('environment'))} variables, {len(each('logins'))} logins.", "", "## Per case", ""]
    lines += _table(["Case", *(f"{name} declared" for name in REGISTRY_KINDS.values()), "Proposed", "Variables", "Secret",
                     "Required locally with no value in the project", "Logins", "Gaps"],
                    [[case, *(count(case, declared, kind) for kind in REGISTRY_KINDS), count(case, proposed),
                      len(commands.get("environment", [])), sum(one["secret"] for one in commands.get("environment", [])),
                      sum(map(unset, commands.get("environment", []))),
                      len(commands.get("logins", [])), len(commands.get("gaps", []))] for case, commands in found.items()])
    lines += ["## Commands the projects declare", ""]
    lines += _table(["Case", "Module", "Kind", "Source", "Command", "Where"],
                    [[case, unit(one), REGISTRY_KINDS[one["kind"]], one["source"] + (", documentation" if one.get("from_docs") else ""),
                      said(one), code(one["declared_in"])] for case, one in declared])
    lines += ["## Commands proposed where a project declares none", ""]
    lines += _table(["Case", "Module", "Kind", "Command", "Rests on", "Why"],
                    [[case, unit(one), REGISTRY_KINDS[one["kind"]], said(one), ", ".join(map(code, one["rests_on"])), one["why"]]
                     for case, one in proposed])
    lines += ["## Environment variables and credentials", ""]
    lines += _table(["Case", "Variable", "Secret", "Required", "Used for", "Default", "Modules", "Read in", "Set by"],
                    [[case, code(one["name"]), "yes" if one["secret"] else "no",
                      "yes" if one["required"] else one.get("feature", "no"), ", ".join(one.get("used_for", [])),
                      places(one["default_in"]), ", ".join(one.get("units", [])), places(one["read_in"]),
                      ", ".join(f"{given['where']} ({given['how']})" for given in one.get("set_in", []))]
                     for case, one in each("environment")])
    lines += ["## Logins", ""]
    lines += _table(["Case", "Interface", "Method", "Account", "Variables of the account", "Where", "Needed for"],
                    [[case, one.get("interface") or "", one["method"], one["account"]["from"],
                      ", ".join(map(code, one["account"].get("env", []))), code(one["at"]), "; ".join(one.get("needed_for", []))]
                     for case, one in each("logins")])
    lines += ["## Gaps", ""]
    lines += _table(["Case", "Class", "Module", "What"],
                    [[case, code(one["class"]), one.get("unit") or "", one["what"]] for case, one in each("gaps")])
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    if argv == ["registry"]:
        REGISTRY.write_bytes(registry().encode("utf-8"))
        print(REGISTRY)
        return 0
    if argv:
        problems = shape(argv[0]) + commands_shape(argv[0]) + cited(argv[0], Path(argv[1])) + commands_cited(argv[0], Path(argv[1]))
    else:
        problems = [p for case in cases() for p in shape(case) + commands_shape(case)]
    print("\n".join(problems) or "ok")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
