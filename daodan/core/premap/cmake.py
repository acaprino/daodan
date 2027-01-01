"""Source: CMake's own model of the build, the file API's codemodel-v2, after a configure of each top CMake folder.

`commands` describes, for the execution of Daodan's container, a configure into a build folder outside the
copy, with a codemodel-v2 query: of each CMakeLists.txt that no other one's folder holds, of each one below them
that calls `project()` (a project of its own, which the top may never add), and, where a CMakePresets.json sits
beside it, of each configure preset CMake lists in the same command (`LISTED`: `cmake --list-presets=configure`, which
reads the files `include` names and leaves out a hidden preset and one whose `condition` is false); presets CMake
cannot read are a `manifest_unreadable` gap with its error. Configuring runs the project's CMake scripts. The
command prints the reply files, each after a record separator line naming it. `read` turns each target CMake
reports, interface libraries included (not `UTILITY` or imported ones), into a `cmake-target` unit named by the
target: its folder, the CMakeLists.txt of that folder, the folders of its sources, the targets it links as
edges, its type, sources, include folders, compile definitions and the presets that define it; a folder an
outer configure reached keeps that configure's targets. Each project in the File API has a `cmake-project`
unit. Each configure owns its subdirectories at all depths in one workspace. `cmake_minimum_required`
is a toolchain. A configure that failed is a `model_failed` gap. A CMakeLists.txt no configure reached is
`model_partial`.

What a configure needs comes first, as the CI of such a project does it, in the preparation with the registries
open (`preparation.NEEDS`): where a top folder declares vcpkg (vcpkg.json) `vcpkg install` in manifest mode with
the baseline it names, else where it declares Conan (conanfile.txt, conanfile.py) `conan install`, its conan.lock
honoured, building only what has no binary; each writes an initial cache (`-C`) naming its toolchain file, which
every configure of that folder reads. Both declared: the one a preset's `CMAKE_TOOLCHAIN_FILE` names, else vcpkg,
with a `choice` gap. Each Conan profile the project keeps (a file with a `[settings]` section in a `profiles`
folder) is one more install (`-pr:h`, at the build type it states) and one more configure, with the compilers it
names brought like a preset's; its targets carry `config.conan_profiles`, its gaps the `profile`. An install
that fails is a `restore_failed` gap naming the manager and its error, and the configures run without it. The
toolchain file a preset of CMakePresets.json names whose `CMAKE_<LANG>_COMPILER` is in `preparation.COMPILERS` brings
that compiler onto the path; any other, and one a preset of an included file names, stays the configure's gap, which
names it.
"""
from __future__ import annotations

import ast
import configparser
import hashlib
import json
import posixpath
import re
import shlex
from pathlib import PurePosixPath

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import graph_algorithms, manifest_syntax, preparation
from daodan.core.preparation import system_packages
from daodan.core.languages import _treesitter
from daodan.core.premap import command_nodes, desktop_entries, linked_windows, meson
from daodan.core.paths import inside, outermost
from daodan.core.test_runners import CLANG_RUNNER

NAME, VERSION, RANK = "cmake", "4.4.5", "model"
CACHE_KEYS = ("cmake-file-api-projects-v6", "linked-windows-v1", "configure-packages-v2")
COMMAND_NODES = True  # its codemodel (2.11) lists interface libraries too
DOWNLOAD = (("https://github.com/Kitware/CMake/releases/download/v4.4.5/cmake-4.4.5-linux-x86_64.tar.gz",
             "ed85135c5a5135b45e50423cb406dea04ca3338da0b8ef3c9ede963559680be0"),
            meson.DOWNLOAD[1])  # what the runner carries: CMake, and Ninja, the generator a preset may name
FILE = "CMakeLists.txt"
LINKS = ("dependencies", "linkLibraries", "compileDependencies")  # a target's edges to the others
FALSE = {"", "0", "OFF", "NO", "FALSE", "N", "IGNORE", "NOTFOUND"}  # CMake's false constants (`if()`)
CTEST = "ctest.json"  # the name of CTest's listing (`ctest --show-only=json-v1`) in the output
SEPARATOR = "\x1e"  # starts the line naming each reply file in the command's output
PREP = preparation.STATE + "/prep"  # per top folder, what its preparation wrote: `init.cmake`
SCRIPT = ('b=$(mktemp -d) && q="$b/.cmake/api/v1" && mkdir -p "$q/query" && : > "$q/query/codemodel-v2" && : > "$q/query/cache-v2"'
          ' && : > "$q/query/configureLog-v1"'  # where a configure that fails leaves its log (`configure_packages.events`)
          f' && i="{PREP}/$2/init.cmake" && if [ -f "$i" ]; then set -- "$1" -C "$i"; else set -- "$1"; fi'
          ' && p="$1" && shift && cmake "$@" -S . -B "$b" ${p:+--preset "$p"} >&2 && cd "$q/reply"'
          ' && for f in *.json; do printf "\\036%s\\n" "$f"; cat "$f"; done'
          f' && printf "\\036{CTEST}\\n" && {{ ctest --test-dir "$b" --show-only=json-v1 2>/dev/null || echo null; }}')
# $1: the preset or empty, $2: key; CTest's own listing of the tests the configure registered last
GROUP = "\x1d"  # starts the answer of each preset in `LISTED`'s output
LISTED = ('e=$(mktemp) && o=$(mktemp) && l=$(cmake --list-presets=configure) && printf "%s\\n" "$l"'
          # CMake lists the presets as text only, each name in quotes at the start of its line
          ' | sed -n \'s/^  "\\([^"]*\\)".*/\\1/p\' | { k=0; while IFS= read -r p; do'
          f' sh -c {shlex.quote(SCRIPT)} cmake "$p" "$1" >"$o" 2>"$e" </dev/null; s=$?;'
          ' printf "\\035%s\\n%s\\n" "$p" "$s"; if [ "$s" = 0 ]; then cat "$o"; else cat "$e";'
          ' [ "$s" != 137 ] || k=137; fi; done; exit "$k"; }')
# $1: key; each preset CMake lists, configured by `SCRIPT`: a `GROUP` line naming it, its status, then its answer, or
# its diagnostics where it failed; a configure the run's memory limit killed (137) is the command's status, the one
# `premap._killed` reads
VCPKG = (f'vcpkg install --x-manifest-root=. --x-install-root="{PREP}/$1/vcpkg_installed" --triplet=x64-linux'
         ' >&2 && printf \'%s\\n\''
         ' "set(CMAKE_TOOLCHAIN_FILE \\"$VCPKG_ROOT/scripts/buildsystems/vcpkg.cmake\\" CACHE FILEPATH \\"\\")"'
         ' "set(VCPKG_MANIFEST_INSTALL OFF CACHE BOOL \\"\\")"'
         ' "set(VCPKG_TARGET_TRIPLET x64-linux CACHE STRING \\"\\")"'
         f' "set(VCPKG_INSTALLED_DIR \\"{PREP}/$1/vcpkg_installed\\" CACHE PATH \\"\\")" > "{PREP}/$1/init.cmake"')
LOCK = '$([ -f conan.lock ] && echo --lockfile=conan.lock)'  # a conan.lock beside the conanfile is honoured


def conan(consumer: str = "Release") -> str:
    """Conan's install of a top folder, and the initial cache naming its toolchain. The dependencies are Release,
    the type ConanCenter has binaries of (a Debug one is built from sources on hosts the preparation does not open);
    the project itself is `consumer` (`&:`, Conan's pattern for it): the pre-map's and the index's Release, the dynamic
    step's Debug (`indexers.clang.restores`). CMakeDeps writes the dependencies' files for the consumer's type, on
    their Release binaries."""
    return (f'conan profile detect --force >&2 && conan install . {LOCK}'
            f' --output-folder="{PREP}/$1/conan" --build=missing -s build_type=Release'
            + (f' -s "&:build_type={consumer}"' if consumer != "Release" else "")
            + ' -c tools.cmake.cmaketoolchain:user_presets="" >&2'  # nothing written into the project
            f' && t=$(find "{PREP}/$1/conan" -name conan_toolchain.cmake | head -n 1) && [ -n "$t" ]'
            ' && printf \'%s\n\' "set(CMAKE_TOOLCHAIN_FILE \\"$t\\" CACHE FILEPATH \\"\\")"'
            f' "set(CMAKE_BUILD_TYPE {consumer} CACHE STRING \\"\\")" > "{PREP}/$1/init.cmake"')


CONAN = conan("Release")
CONAN_PROFILE = (  # $2: the profile, from the top folder; the build type is the one the profile states
    'conan profile detect --force >&2 && bt=$(conan profile show -pr:h "$2" -pr:b default --format=json'
    ' | python3 -c "import json,sys; print(json.load(sys.stdin)[\'host\'][\'settings\'].get(\'build_type\','
    ' \'Release\'))") && conan install . $([ -f conan.lock ] && echo --lockfile=conan.lock) -pr:h "$2" -pr:b default'
    f' --output-folder="{PREP}/$1/conan" --build=missing -c tools.cmake.cmaketoolchain:user_presets="" >&2'
    f' && t=$(find "{PREP}/$1/conan" -name conan_toolchain.cmake | head -n 1) && [ -n "$t" ]'
    ' && printf \'%s\\n\' "set(CMAKE_TOOLCHAIN_FILE \\"$t\\" CACHE FILEPATH \\"\\")"'
    f' "set(CMAKE_BUILD_TYPE $bt CACHE STRING \\"\\")" > "{PREP}/$1/init.cmake"')
MANAGERS = (("vcpkg", ("vcpkg.json",), VCPKG), ("conan", ("conanfile.txt", "conanfile.py"), CONAN))
# What each manager resolved, printed after its install in the pre-map's preparation, each answer after a line naming
# it (`SEPARATOR`): vcpkg's installed tree (`vcpkg list`, then `x-package-info --x-installed`, which names each
# package's dependencies), Conan's graph at the install's settings (`conan graph info`). `_graph` reads them.
INSTALLED = f'--x-json --x-manifest-root=. --x-install-root="{PREP}/$1/vcpkg_installed"'
GRAPHS = {
    "vcpkg": (f'l=$(vcpkg list {INSTALLED}) && printf "\\036vcpkg-list\\n%s\\n" "$l"'
              f' && printf "\\036vcpkg-info\\n" && vcpkg x-package-info --x-installed {INSTALLED} $(printf "%s" "$l"'
              ' | python3 -c "import json,sys; print(\' \'.join(json.load(sys.stdin)))")'),
    "conan": (f'printf "\\036conan-graph\\n" && conan graph info . {LOCK} -s build_type=Release --format=json'
              ' 2>/dev/null'),
}
PROFILES = "profiles"  # the folder Conan's documentation keeps a project's profiles in
PRESETS = "CMakePresets.json"
# A `.cmake` file is a module CMake includes or a toolchain file a preset names. A Conan profile has any name.
PROJECT_FILES = {
    "cmake": (FILE, PRESETS, "CMakeUserPresets.json", "*.cmake"),
    None: (*(name for _, names, _ in MANAGERS for name in names), "vcpkg-configuration.json", "conan.lock",
           f"{PROFILES}/"),
}
STANDARDS = {"C": "c", "CXX": "c++"}  # a compile group's language, as a toolchain


def _folder(rel: str) -> str:
    return PurePosixPath(rel).parent.as_posix() if "/" in rel else "."


# Restore and configure emit unstructured diagnostics on stderr.
CMAKE_ERROR = re.compile(r"CMake Error")
RESTORE_ERROR = re.compile(r"(?mi)^error:")  # vcpkg's and Conan's error lines


def _error(stderr: str | None, first=CMAKE_ERROR) -> str:
    """The tool's first error, from its error line on, whitespace folded; else the output's tail."""
    text = quoted(stderr)
    found = first.search(text)
    return " ".join((text[found.start():] if found else text[-300:]).split())[:600]


def _preset_data(context, top: str) -> dict:
    """The presets file beside `top`'s CMakeLists.txt, as the needs and the restore are planned from it before CMake
    answers (`LISTED`); {} for none, and for one that is no JSON, or no object whose `configurePresets` is a list of
    presets with a name, which CMake refuses too."""
    rel = posixpath.join(top, PRESETS).removeprefix("./")
    if rel not in context.inventory.headers:
        return {}
    try:
        data = json.loads(context.inventory.text(rel))
    except ValueError:
        return {}
    # shortcut: the object, its list and each preset's name are checked, not the other fields CMake's schema types
    # (`inherits`, `toolchainFile`, `cacheVariables`), until a project writes one of another type.
    presets = data.get("configurePresets", []) if isinstance(data, dict) else None
    if isinstance(presets, list) and all(isinstance(p, dict) and isinstance(p.get("name"), str) for p in presets):
        return data
    return {}


def _key(top: str) -> str:
    """Keep distinct source and profile paths separate in the shared build and cache directories."""
    return "root" if top == "." else hashlib.sha256(top.encode()).hexdigest()


def build_folder(top: str) -> str:
    """The build folder of a top CMake folder in the dynamic step, outside the copy: where its executables are."""
    return f"{preparation.STATE}/build/cmake-{_key(top)}"


def _options_off(files: dict) -> list[str]:
    """The options the project declares that its configure left off, as CMake's cache-v2 reply lists them: a
    `BOOL` entry neither CMake's own (`CMAKE_`) nor advanced, false as CMake reads a boolean."""
    index = next((files[n] for n in sorted(files) if n.startswith("index-")), None) or {}
    entry = next((o for o in index.get("objects", []) if o.get("kind") == "cache"), None)
    cache = files.get(entry["jsonFile"]) if entry else None
    return sorted(item["name"] for item in (cache or {}).get("entries", ())
                  if item.get("type") == "BOOL" and not item["name"].startswith("CMAKE_")
                  and str(item.get("value", "")).upper() in FALSE
                  and not any(p.get("name") == "ADVANCED" and p.get("value") not in ("0", "") for p in
                              item.get("properties", ())))


def _site(graph: dict, index, top: str, rel) -> tuple[str | None, int | None]:
    """The file and line of a backtrace node of the File API's or CTest's `backtraceGraph`: the call that declares, the
    innermost in a file of the project. Qt's `qt_add_executable` calls `add_executable` in a file of Qt's own."""
    while index is not None and graph.get("nodes"):
        node = graph["nodes"][index]
        if where := rel(graph["files"][node["file"]], top):
            return where, node.get("line")
        index = node.get("parent")
    return None, None


def _declared(top: str, files: dict, configuration: dict, folders: list, reached: dict, rel) -> tuple[dict, list]:
    """What the project's own configure of `top` declares to run: each executable target (`EXECUTABLE`) a command node
    `cmake --build build --target <name>` at its `add_executable`, and a start, its artifact in `build_folder`, but one
    CTest names as a test's program (it names none it has not seen built: then every executable is a start); each test CTest registers (`ctest --show-only=json-v1`) a node `ctest --test-dir build -R
    ^<name>$` at its `add_test`; and the top's `tests` entry, with the number CTest registers (`count`), or a
    `no_tests` gap where it registers none. `{starts, builds, tests, command_files}`, gaps."""
    entry = posixpath.join(top, FILE).removeprefix("./")
    listed = files.get(CTEST) or {}
    tested = [test for test in listed.get("tests") or () if test.get("name")]
    # CTest gives a test's program (`command`) only once it exists: after a configure alone, none of the targets
    programs = {test["command"][0] for test in tested if test.get("command")}
    nodes, starts, pending, folders_built, gaps = [], [], [], set(), []
    for ref in configuration["targets"]:
        if ref["jsonFile"] not in files:
            continue
        target = files[ref["jsonFile"]]
        folder = folders[ref["directoryIndex"]]
        if target["type"] != "EXECUTABLE" or reached.get(folder) != top or not target.get("artifacts"):
            continue
        where, line = _site(target.get("backtraceGraph") or {}, target.get("backtrace"), top, rel)
        site = where or entry
        nodes.append(command_nodes.tool_node(entry, site, line, target["name"],
                                             ["cmake", "--build", "build", "--target", target["name"]]))
        artifact = target["artifacts"][0]["path"]
        if any(program == artifact or program.endswith("/" + artifact) for program in programs):
            continue  # a test's program: CTest runs it
        fragments = [one["fragment"] for one in (target.get("link") or {}).get("commandFragments") or ()
                     if one["role"] == "libraries"]
        pending.append((folder, site, target["name"], line, artifact, linked_windows.surface(
            [word for fragment in fragments for word in shlex.split(fragment)], site)))
        folders_built.add(folder)
    site_counts: dict[str, int] = {}
    for _, site, *_ in pending:
        site_counts[site] = site_counts.get(site, 0) + 1
    for folder, site, target_name, line, artifact, window in pending:
        declared_in = f"{site}#{target_name}" if site_counts[site] > 1 else site
        starts.append({"root": folder, "mode": "run", "runner": NAME, "declared_in": declared_in,
                       **({"line": line} if line else {}), "port": None, "needs_build": True,
                       "argv": [posixpath.join(build_folder(top), artifact)], **window})
    graph = listed.get("backtraceGraph") or {}
    for test in tested:
        where, line = _site(graph, test.get("backtrace"), top, rel)
        # CTest -R expects a regular expression. Quote its test identifier literally.
        nodes.append(command_nodes.tool_node(entry, where or entry, line, f"test:{test['name']}",
                                             ["ctest", "--test-dir", "build", "-R", f"^{re.escape(test['name'])}$"]))
    if listed and not tested:
        off = _options_off(files)
        gaps.append({"kind": "no_tests", "path": entry, "detail": f"{entry}: CTest registers no test as the "
                     "project's own configure gives it (`ctest --show-only=json-v1`): no ctest to run"
                     + (f"; the options it declares off: {', '.join(off)}" if off else "")})
    facts = {"starts": starts,
             "builds": [{"root": folder, "runner": NAME, "argv": ["cmake", "--build", build_folder(top)],
                         "declared_in": entry} for folder in sorted(folders_built)],
             "tests": [{"root": top, "runner": CLANG_RUNNER, "declared_in": entry, "count": len(tested)}] if listed
             else [],
             "command_files": [{"path": entry, "nodes": nodes, "partial": False}] if nodes else []}
    return facts, gaps


def _preset_field(presets: dict, name: str, field: str):
    """A configure preset's field, its `inherits` followed: the first that sets it wins."""
    def inherited(current):
        inherits = presets.get(current, {}).get("inherits") or []
        return [inherits] if isinstance(inherits, str) else list(inherits)

    return next((value for current in graph_algorithms.breadth_first_search([name], inherited)
                 if (value := presets.get(current, {}).get(field))), None)


def _calls(text: str, command: str):
    """Calls needed to plan a configure before the File API is available. Leave definitions
    unexpanded and return None for an argument whose evaluation needs CMake."""
    root, said, picked = manifest_syntax.tree("cmake", text)

    def literal(argument):
        value = argument.named_children[0]
        if picked(value, ["variable_ref", "escape_sequence"]):
            return None
        if value.type == "bracket_argument":
            return said(value.named_children[1])
        return said(value)[1:-1] if value.type == "quoted_argument" else said(value)

    for node in _treesitter.descendants(root, named=True, descend=lambda n: n.type not in (
            "macro_def", "function_def", "normal_command")):
        if node.type == "normal_command" and said(node.named_children[0]).casefold() == command:
            yield [literal(arg) for arg in picked(node, ["argument"])]


def _unread(path: str, detail: str) -> dict:
    return {"kind": "model_partial", "path": path, "detail": detail,
            "remedy": "Check the syntax and declare the toolchain explicitly before configuring in the container."}


def _compilers(context, top: str, gaps: list) -> list[str]:
    """The needs that bring the compilers the toolchain files of `top`'s presets set, whichever of them CMake lists."""
    presets = {p["name"]: p for p in _preset_data(context, top).get("configurePresets", [])}
    files = {posixpath.normpath(posixpath.join(top, file.replace("${sourceDir}", ".").lstrip("/")))
             for name in presets for file in [_preset_field(presets, name, "toolchainFile")]
             if isinstance(file, str) and file}
    found = set()
    for rel in sorted(files & set(context.inventory.headers)):
        try:
            for args in _calls(context.inventory.text(rel), "set"):
                if len(args) < 2 or args[0] not in ("CMAKE_C_COMPILER", "CMAKE_CXX_COMPILER"):
                    continue
                if args[1] is None:
                    gaps.append(_unread(rel, f"{args[0]} requires evaluation by CMake"))
                else:
                    found.add(posixpath.basename(args[1]))
        except ValueError as error:
            gaps.append(_unread(rel, f"Could not read the CMake toolchain: {error}"))
    return sorted({preparation.COMPILERS[c] for c in found if c in preparation.COMPILERS})


def _manager(context, top: str) -> tuple[str | None, str | None]:
    """The dependency manager the folder declares, and the `choice` it took when it declares two."""
    declared = [m for m in MANAGERS if any(posixpath.join(top, f).removeprefix("./") in context.inventory.headers
                                           for f in m[1])]
    if len(declared) < 2:
        return (declared[0] if declared else None), None
    named = {str(cv.get("CMAKE_TOOLCHAIN_FILE", ""))
             for p in _preset_data(context, top).get("configurePresets", [])
             for cv in [p.get("cacheVariables")] if isinstance(cv, dict)}
    chosen = next((m for m in declared if any(m[0] in value for value in named)), declared[0])
    return chosen, f"{' and '.join(m[0] for m in declared)} declared: {chosen[0]} prepares the configure"


def _profiles(context, top: str, gaps: list):
    """Conan evaluates includes and templates in the container. Compiler preparation comes
    first and can use only the literal entries in [buildenv] and [conf]."""
    for rel in sorted(context.inventory.files):
        if not inside(rel, top) or PurePosixPath(rel).parent.name != PROFILES:
            continue
        data = configparser.ConfigParser(delimiters=("=",), interpolation=None, allow_no_value=True, strict=False)
        data.optionxform = str
        named = set()
        text = context.inventory.text(rel)
        try:
            # Profile directives such as include(default) can precede the INI sections.
            data.read_string("[preamble]\n" + text)
            if not data.has_section("settings"):
                continue
            for key in ("CC", "CXX"):
                if value := data.get("buildenv", key, fallback=None):
                    named.add(posixpath.basename(value))
            raw = data.get("conf", "tools.build:compiler_executables", fallback=None)
            if raw:
                values = ast.literal_eval(raw)
                if not isinstance(values, dict):
                    raise ValueError
                for key in ("c", "cpp"):
                    if key in values:
                        if not isinstance(values[key], str):
                            raise ValueError
                        named.add(posixpath.basename(values[key]))
        except (configparser.Error, ValueError, SyntaxError, RecursionError):
            if not data.has_section("settings"):
                continue
            gaps.append(_unread(rel, "Conan must evaluate the profile before its compilers are known"))
        needs = sorted({preparation.COMPILERS[c] for c in named if c in preparation.COMPILERS})
        yield posixpath.relpath(rel, top), needs


def commands(context: FactContext) -> list[NativeCommand] | None:
    lists = sorted({_folder(rel) for rel in context.inventory.files if PurePosixPath(rel).name == FILE},
                   key=lambda f: (f.count("/"), f))
    tops = outermost(lists)
    out, gaps = [], []
    for folder in lists:
        if folder in tops:
            continue
        rel = posixpath.join(folder, FILE).removeprefix("./")
        try:
            if next(_calls(context.inventory.text(rel), "project"), None) is not None:
                tops.append(folder)
        except ValueError as error:
            gaps.append({"kind": "model_partial", "path": rel,
                         "detail": f"Could not identify nested CMake projects: {error}",
                         "remedy": "Check CMake syntax and grammar availability before rerunning the scan."})
    opened = desktop_entries.programs(context.inventory)
    for top in tops:
        manager, choice = _manager(context, top)
        if manager:  # its resolution printed after it, whose failure leaves the restore its own (`_graph`)
            out.append({"tool": "cmake", "argv": ["sh", "-c", f'mkdir -p "{PREP}/$1" && {manager[2]}'
                                                              f' && {{ {GRAPHS[manager[0]]} || true; }}', "prepare",
                                                  _key(top)],
                        "cwd": top, "env": {}, "phase": "prepare", "needs": [manager[0]], "graph": manager[0],
                        **({"choice": choice} if choice else {})})
        out.append({"tool": "cmake", "argv": ["sh", "-c", SCRIPT, "cmake", "", _key(top)], "cwd": top, "env": {},
                    "phase": "execute", **desktop_entries.opens(opened, top)})
        if posixpath.join(top, PRESETS).removeprefix("./") in context.inventory.headers:
            needs = _compilers(context, top, gaps)
            out.append({"tool": "cmake", "argv": ["sh", "-c", LISTED, "presets", _key(top)], "cwd": top, "env": {},
                        "phase": "execute", **({"needs": needs} if needs else {})})
        for profile, needs in (_profiles(context, top, gaps) if manager and manager[0] == "conan" else []):
            key = f"{_key(top)}--{_key(profile)}"
            out.append({"tool": "cmake", "argv": ["sh", "-c", f'mkdir -p "{PREP}/$1" && {CONAN_PROFILE}', "prepare",
                                                  key, profile],
                        "cwd": top, "env": {}, "phase": "prepare", "needs": ["conan", *needs]})
            out.append({"tool": "cmake", "argv": ["sh", "-c", SCRIPT, "cmake", "", key], "cwd": top, "env": {},
                        "phase": "execute", "profile": profile, **({"needs": needs} if needs else {})})
    if gaps and out:
        out[0]["gaps"] = gaps
    return out or None


def replies(stdout: str) -> dict[str, dict]:
    """The reply files the command printed, by name."""
    out = {}
    for record in stdout.split(SEPARATOR)[1:]:
        name, _, text = record.partition("\n")
        try:
            out[name.strip()] = json.loads(text)
        except ValueError:
            continue
    return out


def kept(before: str, after: str) -> str:
    """The answer `after` of `LISTED`, on an image with more packages than `before`'s, with the answer `before` of each
    preset that configured there and does not any more: one that finds a toolkit can ask for what the image lacks."""
    def status(group: str) -> str:
        return group.split("\n", 2)[1]

    first = {group.partition("\n")[0]: group for group in before.split(GROUP)[1:] if status(group) == "0"}
    head, *groups = after.split(GROUP)
    return GROUP.join([head, *(group if status(group) == "0" else first.get(group.partition("\n")[0], group)
                               for group in groups)])


def _listed(command: NativeCommand, result: CommandResult, gaps: list) -> list[tuple]:
    """The command and its result; for `LISTED`, the configure of each preset CMake listed as a command and result of
    its own, and presets CMake cannot read the gap of the presets file."""
    if command["argv"][3] != "presets":
        return [(command, result)]
    groups = (result["stdout"] or "").split(GROUP)[1:]
    if result["returncode"] and not groups:  # a run that ends without a status is `premap._killed`'s
        gaps.append({"kind": "manifest_unreadable", "path": posixpath.join(command["cwd"], PRESETS).removeprefix("./"),
                     "detail": "cmake --list-presets=configure: "
                               + (_error(result["stderr"]) or f"exit {result['returncode']}"),
                     "remedy": "Fix the presets file: none of its configure presets is configured."})
    out = []
    for group in groups:
        preset, status, said = group.split("\n", 2)
        out.append(({**command, "argv": ["sh", "-c", SCRIPT, "cmake", preset, command["argv"][4]]},
                    {**result, "returncode": int(status), "stdout": said if status == "0" else "",
                     "stderr": "" if status == "0" else said}))
    return out


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    root = next((r["root"] for r in results if r.get("root")), "/")
    units: dict[tuple, dict] = {}
    projects, children = {}, {}
    toolchains, reached, version, graphs = [], {}, None, []  # reached: folder -> its first configure
    gaps = [gap for command in commands for gap in command.get("gaps", ())]
    declared: dict[str, list] = {}  # what the projects' own configures declare to run (`_declared`)

    def rel(path: str, base: str) -> str | None:
        full = posixpath.normpath(path if posixpath.isabs(path) else posixpath.join(root, base, path))
        value = posixpath.relpath(full, root)
        return None if value == ".." or value.startswith("../") else "." if value == "." else value

    for command, result in [pair for answer in zip(commands, results) for pair in _listed(*answer, gaps)]:
        if command["argv"][3] == "prepare":
            if command.get("choice"):
                gaps.append({"kind": "choice", "path": command["cwd"], "detail": command["choice"]})
            if result["returncode"] != 0:
                gaps.append({"kind": "restore_failed", "path": command["cwd"], "manager": command["needs"][0],
                             **({"profile": command["argv"][5]} if len(command["argv"]) > 5 else {}),
                             "detail": _error(result["stderr"], RESTORE_ERROR) or f"exit {result['returncode']}"})
            elif command.get("graph"):
                graph, gap = _graph(context, command["cwd"], command["graph"], result["stdout"] or "")
                graphs += [graph] if graph else []
                gaps += [gap] if gap else []
            continue
        top, preset, profile = command["cwd"], command["argv"][4], command.get("profile")
        variant = {"preset": preset} if preset else {"profile": profile} if profile else {}
        files = replies(result["stdout"]) if result["returncode"] == 0 else {}
        index = next((files[n] for n in sorted(files) if n.startswith("index-")), None)
        entry = next((o for o in (index or {}).get("objects", []) if o.get("kind") == "codemodel"), None)
        if entry is None or entry.get("jsonFile") not in files:
            gaps.append({"kind": "model_failed", "path": top, **variant, **system_packages.installed(result),
                         "detail": f"cmake configure: {_error(result['stderr'])}",
                         "remedy": "Check the CMake diagnostics and rerun configure in the container."})
            continue
        version = version or index.get("cmake", {}).get("version", {}).get("string")
        configuration = files[entry["jsonFile"]]["configurations"][0]
        directories = configuration["directories"]
        folders = [rel(d["source"], top) for d in directories]
        for folder, directory in zip(folders, directories):
            if folder is None:
                continue
            reached.setdefault(folder, top)
            for child in directory.get("childIndexes", ()):
                # The indexer needs the configure root, even for targets several directories below it.
                member = folders[child]
                if member is not None and member != top and reached.get(member, top) == top:
                    children.setdefault(top, set()).add(member)
            minimum = (directory.get("minimumCMakeVersion") or {}).get("string")
            toolchain = {"tool": "cmake", "version": minimum,
                         "declared_in": posixpath.join(folder, FILE).removeprefix("./") + f"#{preparation.cmake.MINIMUM}"}
            if minimum and directory["source"] == "." and toolchain not in toolchains:
                toolchains.append(toolchain)
        for project in configuration.get("projects") or [{}]:
            # File API codemodel-v2 guarantees the first directory is the top of this project.
            indexes = project.get("directoryIndexes")
            if not indexes or not project.get("name") or not 0 <= indexes[0] < len(folders):
                gaps.append({"kind": "model_partial", "path": top,
                             "detail": "CMake returned a project without its name or top directory",
                             "remedy": "Check the project() call and regenerate the File API replies."})
                continue
            folder = folders[indexes[0]]
            if reached.get(folder) == top:
                projects.setdefault(folder, {"name": project["name"], "kind": "cmake-project", "root": folder,
                                             "manifest": posixpath.join(folder, FILE).removeprefix("./")})
        refs = [r for r in configuration["targets"] + configuration.get("abstractTargets", [])
                if r["jsonFile"] in files and files[r["jsonFile"]]["type"] != "UTILITY"
                and not files[r["jsonFile"]].get("imported")]
        names = {r["id"]: r["name"] for r in refs}
        for ref in refs:
            target, folder = files[ref["jsonFile"]], folders[ref["directoryIndex"]]
            if reached.get(folder) != top:  # an outer configure holds this folder
                continue
            sources = sorted({p for s in target.get("sources", []) if not s.get("isGenerated")
                              for p in [rel(s["path"], top)] if p})
            groups = target.get("compileGroups", [])
            config = {"type": target["type"], "sources": sources}
            includes = sorted({p for g in groups for i in g.get("includes", []) for p in [rel(i["path"], top)] if p})
            defines = sorted({d["define"] for g in groups for d in g.get("defines", [])})
            graph = target.get("backtraceGraph") or {}
            for group in groups:  # the language standard CMake applies, where the target that gets it is defined
                standard, tool = (group.get("languageStandard") or {}), STANDARDS.get(group.get("language"))
                node = graph["nodes"][standard["backtraces"][0]] if standard.get("backtraces") else None
                if tool and standard.get("standard") and node is not None:
                    where = rel(graph["files"][node["file"]], top)
                    if where is not None:
                        toolchain = {"tool": tool, "version": standard["standard"], "line": node.get("line"),
                                     "declared_in": f"{where}#{group['language']}_STANDARD"}
                        if toolchain not in toolchains:
                            toolchains.append(toolchain)
            if includes:
                config["include_dirs"] = includes
            if defines:
                config["build_tags"] = defines
            unit = units.setdefault((folder, target["name"]), {
                "name": target["name"], "kind": "cmake-target", "root": folder,
                "manifest": posixpath.join(folder, FILE).removeprefix("./"),
                "source_roots": sorted({_folder(s) for s in sources}),
                "depends_on": sorted({names[to] for key in LINKS for to in (d.get("id") for d in target.get(key, []))
                                      if to in names and to != ref["id"]}),  # a plain library (`-lm`) has no `id`
                "config": config})
            if preset:
                unit["config"].setdefault("presets", []).append(preset)
            if profile:
                unit["config"].setdefault("conan_profiles", []).append(profile)
        if not variant:
            found, said = _declared(top, files, configuration, folders, reached, rel)
            gaps += said
            if result.get("packages"):
                found |= system_packages.lacked(top, result["packages"], posixpath.join(top, FILE).removeprefix("./"),
                                                "CMake", found)
            for facet, items in found.items():
                declared.setdefault(facet, []).extend(items)
    failed = {g["path"] for g in gaps}
    if reached:
        for rel_path in sorted(rel for rel in context.inventory.files if PurePosixPath(rel).name == FILE):
            if _folder(rel_path) not in reached and _folder(rel_path) not in failed and rel_path not in failed:
                gaps.append({"kind": "model_partial", "path": rel_path,
                             "detail": "no configure reached this CMakeLists.txt: its targets are unknown",
                             "remedy": "Check add_subdirectory and the selected configure options."})
    facts = {"units": [*projects.values(), *units.values()], "toolchains": toolchains} if (
        projects or units or toolchains) else {}
    if children:
        facts["workspace"] = [{"tool": NAME, "root": folder, "members": sorted(members),
                               "manifest": posixpath.join(folder, FILE).removeprefix("./")}
                              for folder, members in sorted(children.items())]
    facts.update({facet: items for facet, items in declared.items() if items})
    if graphs:
        facts["package_graphs"] = graphs
    return {"facts": facts, "gaps": gaps, **({"version": version} if version else {})}


def _answers(stdout: str) -> dict[str, object]:
    """The JSON answers a resolution printed (`GRAPHS`), by name; one that is no JSON is left out."""
    out = {}
    for record in stdout.split(SEPARATOR)[1:]:
        name, _, text = record.partition("\n")
        try:
            out[name.strip()] = json.loads(text)
        except ValueError:
            continue
    return out


def _graph(context, top: str, manager: str, stdout: str) -> tuple[dict | None, dict | None]:
    """The `package_graphs` entry of what `manager` resolved for `top` (`_vcpkg`, `_conan`), or the gap saying it
    printed none: the project's node (its manifest, the name it declares), a node per package, an edge from each to
    what it depends on."""
    answers = _answers(stdout)
    try:
        graph = (_vcpkg if manager == "vcpkg" else _conan)(context, top, answers)
    except (KeyError, TypeError, ValueError, AttributeError):
        graph = None
    if graph is None:
        return None, {"kind": "model_partial", "path": top,
                      "detail": f"{manager} installed the dependencies but printed no resolution Daodan reads"}
    return graph, None


def _vcpkg(context, top: str, answers: dict) -> dict | None:
    from daodan.core.premap import vcpkg
    listed, info = answers.get("vcpkg-list"), (answers.get("vcpkg-info") or {}).get("results")
    if not isinstance(listed, dict) or not isinstance(info, dict):
        return None
    manifest = posixpath.join(top, vcpkg.FILE).removeprefix("./")
    data = json.loads(context.inventory.text(manifest))
    direct = {name for name, _ in vcpkg.declared(context.inventory.text(manifest))}
    specs = sorted(listed)
    at = {spec: index for index, spec in enumerate(specs, start=1)}

    def node(spec: str) -> dict:
        item, more = listed[spec], info.get(spec) or {}
        port = item.get("port_version") or 0
        version = item.get("version")
        return {"name": item.get("package_name") or spec.partition(":")[0],
                "version": f"{version}#{port}" if version and port else version,
                "dependencies": [{"to": at[dep]} for dep in sorted(set(more.get("dependencies") or ())) if dep in at]}

    version = next((str(data[key]) for key in vcpkg.VERSIONS if data.get(key)), None)
    nodes = [{"name": data.get("name") or posixpath.basename(context.root.joinpath(top).resolve().as_posix()),
              "version": version, "manifest": manifest,
              "dependencies": [{"to": at[spec]} for spec in specs if listed[spec].get("package_name") in direct]}]
    return {"ecosystem": vcpkg.ECOSYSTEM, "path": manifest, "nodes": nodes + [node(spec) for spec in specs]}


def _conan(context, top: str, answers: dict) -> dict | None:
    found = ((answers.get("conan-graph") or {}).get("graph") or {}).get("nodes")
    if not isinstance(found, dict) or "0" not in found:
        return None
    manifest = next((rel for name in ("conanfile.py", "conanfile.txt")
                     for rel in [posixpath.join(top, name).removeprefix("./")] if rel in context.inventory.headers), None)
    ids = ["0", *sorted((key for key in found if key != "0"), key=int)]
    at = {key: index for index, key in enumerate(ids)}

    def named(key: str) -> dict:
        item = found[key]
        name, _, rest = str(item.get("ref") or "").partition("/")
        held = item.get("dependencies") or {}  # Conan 2 names every requirement, the transitive ones `direct: false`
        direct = [dep for dep in held if not isinstance(held, dict) or (held[dep] or {}).get("direct", True)]
        return {"name": item.get("name") or name, "version": item.get("version") or rest.partition("#")[0] or None,
                "dependencies": [{"to": at[dep]} for dep in sorted(direct, key=int) if dep in at and dep != key],
                **({"context": item["context"]} if item.get("context") not in (None, "host") else {})}

    nodes = [named(key) for key in ids]
    nodes[0].update({"manifest": manifest, "name": found["0"].get("name") or posixpath.basename(  # ref `conanfile`
        context.root.joinpath(top).resolve().as_posix())})
    nodes[0].pop("context", None)
    return {"ecosystem": "conan", "path": manifest, "nodes": nodes}
