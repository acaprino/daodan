"""Source: Meson's own model of the build, `meson introspect --targets --projectinfo --tests --buildsystem-files
--installed`, per top meson.build folder.

`commands` describes, for the execution of Daodan's container: `meson setup` into a build folder outside
the copy (wraps never downloaded, Ninja on the path but never run; it runs meson.build and probes the compilers) and the
introspection of that folder; beside it, `meson introspect meson.build`, which reads the build files without
configuring. `read` keeps the configured answer, else the source tree's one with a `model_partial` gap (what
the configure decides, dependencies and conditions, is then unknown). Each target is a `meson-target` unit:
the folder of the meson.build defining it, its sources' folders, the targets it links as edges, its type,
sources, include folders and `-D` definitions as the compiler gets them. An edge is a target whose output
file the linker of another one reads. A meson.build under the top folder that no configure read (Meson's own list of
the files it read, `--buildsystem-files`: a `subdir()` behind an option that is off) is a `model_partial` gap, as
CMake's unreached CMakeLists.txt is.

A start is each executable target, and each program that is no target: a script or a link the project installs among
the programs (`--installed`, `PROGRAMS`) that a desktop entry of the project opens (`desktop_entries.programs`). Python
and JavaScript programs are so. The entry only tells the program with a window from the other scripts installed there;
the start is the installed file, which the preparation installs before it runs (`preparation.meson`).

Beside the host configure, one per cross file under the top folder (an ini file with a `[host_machine]` section,
Meson's own definition): `meson setup --cross-file`, with the compilers its `[binaries]` name brought by the
preparation where `preparation.COMPILERS` knows them; its targets are units too, `config.cross_files` naming the
cross files that define them, and a cross configure that fails is a `model_failed` gap with its `cross_file`.
"""
from __future__ import annotations

import ast
import configparser
import hashlib
import json
import posixpath
from pathlib import PurePosixPath

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import preparation
from daodan.core.preparation import system_packages
from daodan.core.premap import command_nodes, desktop_entries, linked_windows
from daodan.core.paths import inside, outermost
from daodan.core.test_runners import MESON_RUNNER

NAME, VERSION, RANK = "meson", "1.12.1", "model"
CACHE_KEYS = ("meson-cross-files-v3", "meson-buildsystem-files-v1", "linked-windows-v1", "configure-packages-v2",
              "installed-programs-v1")
COMMAND_NODES = True
MODEL_FACETS = ("units", "starts", "builds", "tests")
DOWNLOAD = (  # what the runner carries: Meson, and Ninja, its backend, which the setup only finds
    ("https://files.pythonhosted.org/packages/py3/m/meson/meson-1.12.1-py3-none-any.whl",
     "930bc7542cbd9f57009e182fd014eba48cf1a0180a7b9006d2d32d8f168d8b02"),
    ("https://files.pythonhosted.org/packages/6e/53/ebfed7b689c338dd8ebeec9c0730c8d56821292f14e2536e5f3ef1a05744/"
     "ninja-1.13.2-py3-none-manylinux2014_x86_64.manylinux_2_17_x86_64.whl",
     "65a24341b5ac09fcadcc37082660be40a94174e51a937fabf6e2cae26225fa2c"))
FILE = "meson.build"
# a source tree's answer: the first two
SECTIONS = ["--targets", "--projectinfo", "--tests", "--buildsystem-files", "--installed"]
PROGRAMS = f"{preparation.meson.PREFIX}/bin"  # Meson's `bindir`
SETUP = (f'b=$(mktemp -d) && {preparation.meson.SETUP} "$b" >&2'
         ' && meson introspect "$b" ' + " ".join(SECTIONS))


def _key(folder: str) -> str:
    return "root" if folder in ("", ".") else hashlib.sha256(folder.encode()).hexdigest()


def build_folder(top: str) -> str:
    """The build folder of a top Meson folder in the dynamic step, outside the copy."""
    return f"{preparation.STATE}/build/meson-{_key(top)}"


CROSS = (f'b=$(mktemp -d) && {preparation.meson.SETUP} --cross-file "$1" "$b" >&2'
         ' && meson introspect "$b" ' + " ".join(SECTIONS))  # $1: the cross file, from the top folder
CROSS_SUFFIXES = (".txt", ".ini", ".cross", ".cfg")
# Meson fixes no name for a cross file: its `[host_machine]` section tells it.
PROJECT_FILES = {"meson": (FILE, "meson.options", "*.wrap", *(f"*{suffix}" for suffix in CROSS_SUFFIXES))}


def _cross_files(context, top: str):
    """Meson reads each machine file as INI before evaluating its expressions. Preparation precedes
    `meson setup`, so only literal compiler names and argument arrays can select a toolchain here."""
    for rel in sorted(context.inventory.files):
        if not rel.endswith(CROSS_SUFFIXES) or not inside(rel, top):
            continue
        data = configparser.ConfigParser(delimiters=("=",), interpolation=None, inline_comment_prefixes=("#",))
        data.optionxform = str
        needs, gaps = set(), []
        try:
            data.read_string(context.inventory.text(rel))
            if not data.has_section("host_machine"):
                continue
            binaries = data["binaries"] if data.has_section("binaries") else {}
            for key in ("c", "cpp"):
                if key not in binaries:
                    continue
                try:
                    value = ast.literal_eval(binaries[key])
                    executable = value[0] if isinstance(value, list) and value else value
                    if not isinstance(executable, str):
                        raise ValueError
                except (ValueError, SyntaxError, RecursionError):
                    gaps.append({"kind": "model_partial", "path": rel,
                                 "detail": f"Meson must evaluate [binaries] {key} before its compiler is known",
                                 "remedy": "Use a literal compiler or provide it in the container before setup."})
                    continue
                need = preparation.COMPILERS.get(posixpath.basename(executable))
                if need:
                    needs.add(need)
        except configparser.Error:
            if not data.has_section("host_machine"):
                continue  # An unrelated .txt, .cfg or .ini file.
            gaps.append({"kind": "model_partial", "path": rel,
                         "detail": "The Meson cross file could not be read as INI during preparation",
                         "remedy": "Check the machine file syntax and rerun setup in the container."})
        yield posixpath.relpath(rel, top), sorted(needs), gaps


def _folder(rel: str) -> str:
    return PurePosixPath(rel).parent.as_posix() if "/" in rel else "."


def commands(context: FactContext) -> list[NativeCommand] | None:
    builds = sorted({_folder(rel) for rel in context.inventory.files if PurePosixPath(rel).name == FILE},
                    key=lambda f: (f.count("/"), f))
    tops, opened = outermost(builds), desktop_entries.programs(context.inventory)
    return [command for top in tops for command in (
        {"tool": "meson", "argv": ["sh", "-c", SETUP], "cwd": top, "env": {}, "phase": "execute",
         **desktop_entries.opens(opened, top)},
        {"tool": "meson", "argv": ["meson", "introspect", FILE, *SECTIONS], "cwd": top, "env": {},
         "phase": "execute"},
        *({"tool": "meson", "argv": ["sh", "-c", CROSS, "meson", cross], "cwd": top, "env": {}, "phase": "execute",
           **({"needs": needs} if needs else {}), **({"gaps": gaps} if gaps else {})}
          for cross, needs, gaps in _cross_files(context, top)))] or None


def _units(targets: list[dict], top: str, rel) -> list[dict]:
    # Each output file under itself and every path it ends with: a linker parameter names one of them.
    outputs: dict[str, set[str]] = {}
    for target in targets:
        for file in target.get("filename", []):
            parts = file.split("/")
            for key in (file, *("/".join(parts[n:]) for n in range(1, len(parts)))):
                outputs.setdefault(key, set()).add(target["name"])
    units = []
    for target in targets:
        groups = [g for g in target.get("target_sources", []) if "sources" in g]
        sources = sorted({p for g in groups for s in g["sources"] for p in [rel(s, top)] if p})
        parameters = [p for g in groups for p in g.get("parameters", [])]
        linked = [p for g in target.get("target_sources", []) if "linker" in g for p in g.get("parameters", [])]
        manifest = rel(target["defined_in"], top) or posixpath.join(top, FILE).removeprefix("./")
        config = {"type": target["type"], "sources": sources}
        includes = sorted({p for i in parameters if i.startswith("-I") for p in [rel(i[2:], top)] if p})
        defines = sorted({d[2:] for d in parameters if d.startswith("-D")})
        if includes:
            config["include_dirs"] = includes
        if defines:
            config["build_tags"] = defines
        units.append({"name": target["name"], "kind": "meson-target", "root": _folder(manifest),
                      "manifest": manifest, "source_roots": sorted({_folder(s) for s in sources}),
                      "depends_on": sorted({name for p in linked for name in outputs.get(p, ())
                                            if name != target["name"]}),
                      "config": config})
    return units


def _declared(top: str, data: dict, rel, configured: bool, windows=()) -> tuple[dict, list]:
    """Build command nodes, starts, builds and tests from Meson's introspected targets, tests and installed files.
    `windows` are the programs a desktop entry opens, by name."""
    entry = posixpath.join(top, FILE).removeprefix("./")
    targets = data.get("targets") or []
    listed_tests = data.get("tests") if isinstance(data.get("tests"), list) else None
    test_ids = {dep for t in (listed_tests or ()) for dep in (t.get("depends") or ()) if isinstance(dep, str)}
    test_bins = {posixpath.basename(t["cmd"][0]) for t in (listed_tests or ()) if t.get("cmd")}
    nodes, starts, folders_built, gaps = [], [], set(), []
    for target in targets:
        if target.get("type") != "executable":
            continue
        manifest = rel(target["defined_in"], top) or posixpath.join(top, FILE).removeprefix("./") or entry
        folder = _folder(manifest)
        nodes.append(command_nodes.tool_node(entry, manifest, None, target["name"],
                                             ["meson", "compile", "-C", "build", target["name"]]))
        if target.get("id") in test_ids or target["name"] in test_bins:
            continue
        filenames = target.get("filename") or []
        binary = posixpath.basename(filenames[0]) if filenames else target["name"]
        sub = posixpath.relpath(folder, top) if top != "." and folder != top else ("" if folder == top else folder)
        artifact = posixpath.join(build_folder(top), sub, binary) if sub and sub != "." else posixpath.join(
            build_folder(top), binary)
        starts.append({"root": folder, "mode": "run", "runner": NAME, "declared_in": f"{manifest}#{target['name']}",
                       "port": None, "needs_build": True, "argv": [artifact],
                       **linked_windows.surface([word for group in target.get("target_sources") or ()
                                                 if "linker" in group for word in group.get("parameters") or ()],
                                                manifest)})
        folders_built.add(folder)
    built = {file for target in targets if target.get("type") == "executable" for file in target.get("filename") or ()}
    for source, installed in sorted((data.get("installed") or {}).items() if configured else ()):
        place, name = posixpath.split(installed)
        if source not in built and place == PROGRAMS and name in windows:
            starts.append({"root": top, "mode": "run", "runner": NAME, "declared_in": f"{entry}#{name}", "port": None,
                           "needs_build": True, "argv": [installed]})
            folders_built.add(top)
    for test in listed_tests or ():
        name = test.get("name")
        if name:
            nodes.append(command_nodes.tool_node(entry, entry, None, f"test:{name}",
                                                 ["meson", "test", "-C", "build", name]))
    tests = []
    if configured and listed_tests is not None:
        if listed_tests:
            tests.append({"root": top, "runner": MESON_RUNNER, "declared_in": entry, "count": len(listed_tests)})
        else:
            gaps.append({"kind": "no_tests", "path": entry,
                         "detail": f"{entry}: Meson registers no test (`meson introspect --tests`): no test to run"})
    facts = {
        "starts": starts,
        "builds": [{"root": folder, "runner": NAME, "argv": ["meson", "compile", "-C", build_folder(top)],
                    "declared_in": entry} for folder in sorted(folders_built)],
        "tests": tests,
        "command_files": [{"path": entry, "nodes": nodes, "partial": True}] if nodes else [],
    }
    return facts, gaps


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    root = next((r["root"] for r in results if r.get("root")), "/")
    by_folder: dict[str, dict] = {}
    for command, result in zip(commands, results):
        group = by_folder.setdefault(command["cwd"], {"cross": []})
        if command["argv"][:2] == ["meson", "introspect"]:
            group["plain"] = result
        elif len(command["argv"]) > 3:
            group["cross"].append((command["argv"][4], result))
        else:
            group["configured"] = result
    units, starts, builds, tests, listings, installs = {}, [], [], [], [], {}
    gaps = [gap for command in commands for gap in command.get("gaps", ())]
    windows = desktop_entries.programs(context.inventory)

    def rel(path: str, base: str) -> str | None:
        full = posixpath.normpath(path if posixpath.isabs(path) else posixpath.join(root, base, path))
        value = posixpath.relpath(full, root)
        return None if value == ".." or value.startswith("../") else value

    for top, group in by_folder.items():
        configured, plain = group["configured"], group["plain"]
        setup_ok = configured["returncode"] == 0
        chosen = configured if setup_ok else plain
        read_files = None  # the build files the host configure read, with those of the cross configures
        lacked = system_packages.installed(configured)
        if chosen["returncode"] != 0:
            gaps.append({"kind": "model_failed", "path": top, **lacked, "detail": "; ".join(
                f"{name}: {quoted(r['stderr'])[-300:]}" for name, r in (("meson setup", configured),
                                                                                 ("meson introspect", plain)))})
        else:
            if not setup_ok:
                gaps.append({"kind": "model_partial", "path": top, **lacked, "detail": "dependencies, conditions and links "
                             f"unknown: meson setup: {quoted(configured['stderr'])[-300:]}"})
            data = json.loads(chosen["stdout"])
            if setup_ok and data.get("buildsystem_files") is not None:
                read_files = {rel(file, top) for file in data["buildsystem_files"]}
            for unit in _units(data["targets"], top, rel):
                units[(unit["manifest"], unit["name"])] = unit
            declared, declared_gaps = _declared(top, data, rel, setup_ok, windows)
            starts += declared["starts"]
            builds += declared["builds"]
            tests += declared["tests"]
            listings += declared["command_files"]
            gaps += declared_gaps
            if setup_ok and lacked:
                place = posixpath.join(top, FILE).removeprefix("./")
                for facet, items in system_packages.lacked(top, lacked["installed"], place, "Meson", declared).items():
                    installs.setdefault(facet, []).extend(items)
        for cross, result in group["cross"]:
            path = posixpath.normpath(posixpath.join(top, cross))
            if result["returncode"] != 0:
                text = quoted(result["stderr"])
                start = max(text.find("ERROR"), 0)
                gaps.append({"kind": "model_failed", "path": top, "cross_file": path,
                             "detail": "meson setup --cross-file: " + " ".join(text[start:].split())[:400]})
                continue
            answer = json.loads(result["stdout"])
            if read_files is not None:
                read_files |= {rel(file, top) for file in answer.get("buildsystem_files") or ()}
            for unit in _units(answer["targets"], top, rel):
                kept = units.setdefault((unit["manifest"], unit["name"]), unit)
                kept["config"].setdefault("cross_files", []).append(path)
        gaps += [{"kind": "model_partial", "path": file, "detail": "no configure read this meson.build: its targets are "
                  "unknown", "remedy": "Check the subdir() that reads it and the build options that select it."}
                 for file in sorted(context.inventory.files) if read_files is not None
                 and PurePosixPath(file).name == FILE and inside(file, top) and file not in read_files]
    facts = {k: v for k, v in (("units", list(units.values())), ("starts", starts), ("builds", builds),
                               ("tests", tests), ("command_files", listings), *installs.items()) if v}
    return {"facts": facts, "gaps": gaps}
