"""The reader reports orphan Makefile.am files. Only Autotools in the container declares units.

Autoconf traces AC_INIT and AC_CONFIG_SUBDIRS. The configured Makefiles supply the goals, programs
and sources that Automake lists for the build and its distribution.
"""
from __future__ import annotations

import hashlib
import posixpath
from pathlib import Path, PurePosixPath

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import preparation
from daodan.core.premap import command_nodes
from daodan.core.paths import inside, outermost
from daodan.formats import register

NAME, VERSION, RANK = "autotools", "daodan/premap/v3", "reader"
CONFIGURES = ("configure.ac", "configure.in")
# Autoconf's inputs, `aclocal`'s macro files and the suffixes Automake compiles or lists as headers (`register_language`
# in its own script): `_sources` keeps only the files the snapshot holds.
PROJECT_FILES = {
    "autotools": (*CONFIGURES, "Makefile.am", "*.m4"), "c": register.sources("c"),
    "cplusplus": (*register.sources("cpp"), "*.c++", "*.h++"), "objectivec": ("*.m", "*.mm"),
    "java": register.sources("java"),
    None: ("*.inc", "*.upc", "*.vala", "*.y", "*.y++", "*.yy", "*.yxx", "*.ypp", "*.l", "*.l++", "*.ll", "*.lxx",
           "*.lpp", "*.s", "*.sx", "*.f", "*.for", "*.f90", "*.f95", "*.f03", "*.f08", "*.r"),
}
STANDARD_GOALS = ("all", "check", "install", "clean")
# grep filters only GNU Make's unstructured database output, for the standard goals. The extra goals expand
# Automake's lists in each folder after Make has read its generated Makefile, including variables and configuration
# choices: the sources, and the programs, which are built in that folder of the build tree.
PROBE_SCRIPT = (
    'echo "===DAODAN-INIT===" && autoconf --trace=\'AC_INIT:$1|$2\' 2>/dev/null || true; '
    'echo "===DAODAN-SUBDIRS===" && autoconf --trace=\'AC_CONFIG_SUBDIRS:$1\' 2>/dev/null || true; '
    'echo "===DAODAN-CONFIGURE==="; '
    'autoreconf -fi >&2 && b=$(mktemp -d) && src="$PWD" && (cd "$b" && "$src/configure" >&2) '
    '&& echo "===DAODAN-MAKE===" '
    '&& make -C "$b" -pnk > "$b/.daodan-make.db" 2>/dev/null '
    '&& { grep -E "^(all|check|install|clean)[[:space:]]*:" "$b/.daodan-make.db" || true; }'
    ' && echo "===DAODAN-SOURCES===" && for dir in "$@"; do '
    'if files=$(make -C "$b/$dir" -sn --no-print-directory -f Makefile '
    "--eval='__daodan_sources:;$(info $(SOURCES) $(DIST_SOURCES))' __daodan_sources); then "
    'printf "%s\\t%s\\n" "$dir" "$files"; fi; done'
    ' && echo "===DAODAN-PROGRAMS===" && for dir in "$@"; do '
    'if programs=$(make -C "$b/$dir" -sn --no-print-directory -f Makefile '
    "--eval='__daodan_programs:;$(info $(bin_PROGRAMS))' __daodan_programs); then "
    'printf "%s\\t%s\\n" "$dir" "$programs"; fi; done'
)


def _key(folder: str) -> str:
    return "root" if folder in ("", ".") else hashlib.sha256(folder.encode()).hexdigest()


def build_folder(top: str) -> str:
    """The out-of-tree VPATH build folder of an Autotools project in Step 7."""
    return f"{preparation.STATE}/build/autotools-{_key(top)}"


def _folder(rel: str) -> str:
    return PurePosixPath(rel).parent.as_posix() if "/" in rel else "."


def configures(context) -> dict[str, str]:
    """Each folder of the snapshot holding a `configure.ac` (or `configure.in`): the file's path. It is looked for on
    disk, as the preparation looks (`make.own_configure`): the snapshot leaves out a linked one. It is never read."""
    found = {}
    for folder in sorted(context.inventory.directories):
        for name in CONFIGURES:
            rel = name if folder == "." else f"{folder}/{name}"
            if folder not in found and (Path(context.root) / rel).is_file():
                found[folder] = rel
    return found


def run(context: FactContext) -> FactResult | None:
    found = configures(context)
    gaps = [{"kind": "not_executed", "path": rel,
             "detail": "Makefile.am has no enclosing configure.ac or configure.in",
             "remedy": "Include the Autoconf input in the snapshot and run Autotools in the container."}
            for rel in sorted(context.inventory.files) if PurePosixPath(rel).name == "Makefile.am"
            and not any(inside(_folder(rel), folder) for folder in found)]
    return {"facts": {}, "gaps": gaps} if gaps else None


def _sources(context, top, directories, lines, gaps):
    """Match Make's expanded lists to the snapshot relative to each Makefile.am."""
    sources = set()
    files = set(context.inventory.files)
    reported = dict(line.split("\t", 1) for line in lines if "\t" in line)
    for directory in directories:
        folder = posixpath.normpath(posixpath.join(top, directory))
        if directory not in reported:
            gaps.append({"kind": "model_partial", "path": posixpath.normpath(posixpath.join(folder, "Makefile.am")),
                         "detail": "GNU Make did not report sources from the configured Makefile",
                         "remedy": "Check the configure options and rerun Autotools in the container."})
            continue
        for word in reported[directory].split():
            path = posixpath.normpath(posixpath.join(folder, word))
            if path in files:
                sources.add(path)
    return sorted(sources)


class _Model:
    """Container-backed Autotools model: `autoconf --trace`, `autoreconf -fi`, VPATH `configure` and `make -pnk`."""

    NAME = "autotools-model"
    VERSION = "daodan/premap/v4"
    RANK = "model"
    COMMAND_NODES = True
    MODEL_FACETS = ("units", "starts", "builds", "tests")

    @staticmethod
    def commands(context: FactContext) -> list[NativeCommand] | None:
        found = configures(context)
        tops = outermost(sorted(found))
        if not tops:
            return None
        folders = sorted({_folder(rel) for rel in context.inventory.files if PurePosixPath(rel).name == "Makefile.am"})
        return [{"tool": _Model.NAME, "argv": ["sh", "-c", PROBE_SCRIPT, NAME,
                                                *(posixpath.relpath(f, top) for f in folders if inside(f, top))],
                 "cwd": top, "env": {}, "phase": "execute"} for top in tops]

    @staticmethod
    def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
        found = configures(context)
        units, starts, builds, tests, listings, gaps = [], [], [], [], [], []
        for query, answer in zip(commands, results):
            top = query["cwd"]
            manifest = found.get(top) or posixpath.join(top, "configure.ac").removeprefix("./")
            if answer["returncode"] != 0:
                said = quoted(answer["stderr"] or answer["stdout"])[-400:]
                gaps.append({"kind": "model_failed", "path": manifest,
                             "detail": f"autotools configure/make model failed (status {answer['returncode']}): {said}",
                             "remedy": "Resolve the configure or Make error and rerun Autotools in the container."})
                continue
            sections: dict[str, list[str]] = {}
            current = None
            for line in (answer["stdout"] or "").splitlines():
                if line.startswith("===DAODAN-") and line.endswith("==="):
                    current = line[len("===DAODAN-"):-len("===")]
                    sections.setdefault(current, [])
                elif current is not None:
                    sections[current].append(line)
            init_line = next((line.strip() for line in sections.get("INIT", ()) if line.strip()), "")
            name = init_line.split("|", 1)[0].strip() if init_line else None
            subdirs = sorted({word for line in sections.get("SUBDIRS", ()) for word in line.split() if word})
            goals = {line.split(":", 1)[0].strip() for line in sections.get("MAKE", ())} & set(STANDARD_GOALS)
            bins = list(dict.fromkeys(posixpath.normpath(posixpath.join(folder, program))
                                      for line in sections.get("PROGRAMS", ()) if "\t" in line
                                      for folder, programs in [line.split("\t", 1)] for program in programs.split()))
            if not name:
                gaps.append({"kind": "model_partial", "path": manifest,
                             "detail": "Autoconf did not trace a project name from AC_INIT",
                             "remedy": "Check AC_INIT and rerun Autotools in the container."})
            sources = _sources(context, top, query["argv"][4:], sections.get("SOURCES", ()), gaps)
            unit = {"name": name or None, "kind": "autotools-project", "root": top, "manifest": manifest,
                    "source_roots": sorted({_folder(s) for s in sources}),
                    "config": {"sources": sources, **({"subdirs": subdirs} if subdirs else {})}}
            units.append(unit)
            anchor = posixpath.join(top, "Makefile.am").removeprefix("./")
            if anchor not in context.inventory.headers:
                anchor = manifest
            nodes = [command_nodes.tool_node(anchor, anchor, None, goal, ["make", goal])
                     for goal in STANDARD_GOALS if goal in goals]
            if nodes:
                listings.append({"path": anchor, "nodes": [{**n, "root": top} for n in nodes], "partial": True})
            bdir = build_folder(top)
            if "all" in goals or bins:
                builds.append({"root": top, "runner": NAME, "argv": ["make", "-C", bdir, "all"],
                               "declared_in": manifest})
            for program in bins:
                starts.append({"root": top, "mode": "run", "runner": NAME, "declared_in": f"{manifest}#{program}",
                               "port": None, "needs_build": True, "argv": [posixpath.join(bdir, program)]})
            if "check" in goals:
                tests.append({"root": top, "runner": "make", "argv": ["make", "check"],
                              "declared_in": f"{manifest}#check", "args": []})
        facts = {k: v for k, v in (("units", units), ("starts", starts), ("builds", builds),
                                   ("tests", tests), ("command_files", listings)) if v}
        return {"facts": facts, "gaps": gaps}


MODEL = _Model()
