"""Source: an Autotools build, `configure.ac` and `Makefile.am`, read as files, never run.

The outermost `configure.ac` (or `configure.in`) of a folder is an `autotools-project` unit, named as `AC_INIT`
names it, its manifest that file; one below it is configured by its configure (`AC_CONFIG_SUBDIRS`) and makes no
unit. Its sources are the files the `Makefile.am` of its folders list in a `_SOURCES` variable, conditional ones
included: which of them a build compiles is the configure's to say, and the C and C++ analyzer runs it
(`indexers/clang_run.py`, `autotools`). The snapshot keeps no `configure.ac`: it is read from disk, in the folders
the snapshot holds.
"""
from __future__ import annotations

import posixpath
import re
from pathlib import PurePosixPath

from daodan.core import preparation
from daodan.core.premap import command_nodes
from daodan.core.premap.origins import disk_text

NAME, VERSION, RANK = "autotools", "daodan/premap/v1", "reader"
CONFIGURES = ("configure.ac", "configure.in")
INIT = re.compile(r"AC_INIT\(\s*\[?([^],)]+)")
SOURCES = re.compile(r"^\s*\w+_SOURCES\s*\+?=(.*)$", re.M)  # once its continuation lines are joined
ASSIGNED = re.compile(r"^\s*(\w+)\s*=(.*)$", re.M)
STANDARD_GOALS = ("all", "check", "install", "clean")
PROBE_SCRIPT = (
    'echo "===DAODAN-INIT===" && autoconf --trace=\'AC_INIT:$1|$2\' 2>/dev/null || true; '
    'echo "===DAODAN-SUBDIRS===" && autoconf --trace=\'AC_CONFIG_SUBDIRS:$1\' 2>/dev/null || true; '
    'echo "===DAODAN-CONFIGURE==="; '
    'autoreconf -fi >&2 && b=$(mktemp -d) && src="$PWD" && (cd "$b" && "$src/configure" >&2) '
    '&& echo "===DAODAN-MAKE===" '
    '&& make -C "$b" -pnk 2>/dev/null | grep -E "^(all|check|install|clean|bin_PROGRAMS)[[:space:]]*[:=]"'
)


def _key(folder: str) -> str:
    return "root" if folder in ("", ".") else folder.replace("/", "__")


def build_folder(top: str) -> str:
    """The out-of-tree VPATH build folder of an Autotools project in Step 7."""
    return f"{preparation.STATE}/build/autotools-{_key(top)}"


def _folder(rel: str) -> str:
    return PurePosixPath(rel).parent.as_posix() if "/" in rel else "."


def _inside(rel: str, folder: str) -> bool:
    return folder == "." or rel == folder or rel.startswith(folder + "/")


def configures(context) -> dict[str, str]:
    """Each folder of the snapshot holding a `configure.ac` (or `configure.in`): the file's path."""
    found = {}
    for folder in sorted(context.inventory.directories):
        for name in CONFIGURES:
            rel = name if folder == "." else f"{folder}/{name}"
            if folder not in found and disk_text(context, rel) is not None:
                found[folder] = rel
    return found


def run(context):
    found = configures(context)
    tops = [f for f in sorted(found) if not any(o != f and _inside(f, o) for o in found)]
    files = set(context.inventory.files)
    units = []
    for top in tops:
        text = disk_text(context, found[top]) or ""
        named = INIT.search(text)
        sources = set()
        for rel in sorted(files):
            if PurePosixPath(rel).name == "Makefile.am" and _inside(_folder(rel), top):
                text = context.inventory.text(rel).replace("\\\n", " ")
                variables = dict(ASSIGNED.findall(text))  # a variable a `_SOURCES` names (`${iowin32_src}`)
                for value in SOURCES.findall(text):
                    words = value.split()
                    for word in [w for word in words for w in (
                            variables.get(word.strip("${}()"), "").split() if word.startswith("$") else [word])]:
                        path = posixpath.normpath(posixpath.join(_folder(rel), word))
                        if path in files:
                            sources.add(path)
        units.append({"name": named.group(1).strip() if named else None, "kind": "autotools-project", "root": top,
                      "manifest": found[top], "source_roots": sorted({_folder(s) for s in sources}),
                      "config": {"sources": sorted(sources)}})
    return {"facts": {"units": units}} if units else None


class _Model:
    """Container-backed Autotools model: `autoconf --trace`, `autoreconf -fi`, VPATH `configure` and `make -pnk`."""

    NAME = "autotools-model"
    VERSION = "daodan/premap/v1"
    RANK = "model"
    COMMAND_NODES = True
    MODEL_FACETS = ("units", "starts", "builds", "tests")

    @staticmethod
    def commands(context):
        found = configures(context)
        tops = [f for f in sorted(found) if not any(o != f and _inside(f, o) for o in found)]
        if not tops:
            return None
        return [{"tool": _Model.NAME, "argv": ["sh", "-c", PROBE_SCRIPT], "cwd": top, "env": {}, "phase": "execute"}
                for top in tops]

    @staticmethod
    def read(context, commands, results):
        found = configures(context)
        units, starts, builds, tests, listings, gaps = [], [], [], [], [], []
        for query, answer in zip(commands, results):
            top = query["cwd"]
            manifest = found.get(top) or posixpath.join(top, "configure.ac").removeprefix("./")
            if answer["returncode"] != 0:
                said = (answer["stderr"] or answer["stdout"] or "").strip()[-400:]
                gaps.append({"kind": "model_failed", "path": manifest,
                             "detail": f"autotools configure/make model failed (status {answer['returncode']}): {said}"})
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
            goals: set[str] = set()
            bins: list[str] = []
            for line in sections.get("MAKE", ()):
                if line.startswith("bin_PROGRAMS"):
                    _, _, rhs = line.partition("=")
                    for token in rhs.split():
                        clean = token.replace("$(EXEEXT)", "").strip()
                        if clean and not clean.startswith("$") and clean not in bins:
                            bins.append(clean)
                else:
                    goal = line.split(":", 1)[0].strip()
                    if goal in STANDARD_GOALS:
                        goals.add(goal)
            unit = {"name": name or None, "kind": "autotools-project", "root": top, "manifest": manifest,
                    "config": {"subdirs": subdirs} if subdirs else {}}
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
                builds.append({"root": top, "runner": NAME, "argv": ["make", "-C", bdir, "-j2", "all"],
                               "declared_in": manifest})
            for program in bins:
                starts.append({"root": top, "mode": "run", "runner": NAME, "declared_in": manifest,
                               "port": None, "needs_build": True, "argv": [posixpath.join(bdir, program)]})
            if "check" in goals:
                tests.append({"root": top, "runner": "make", "argv": ["make", "check"],
                              "declared_in": f"{manifest}#check", "args": []})
        facts = {k: v for k, v in (("units", units), ("starts", starts), ("builds", builds),
                                   ("tests", tests), ("command_files", listings)) if v}
        return {"facts": facts, "gaps": gaps}


MODEL = _Model()
