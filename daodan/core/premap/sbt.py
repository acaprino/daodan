"""Source: sbt's own loaded build, each project's `thisProject` as `show` prints it, at each top sbt build.

`commands` describes, for Daodan's container, in each folder holding a `build.sbt` or a `project/build.properties`
that no other one holds, with the sbt launcher Daodan carries: `sbt projects`, which lists every project the build
loads (by a `lazy val`, by code, by a plugin's `extraProjects`) under the URI of its build (a `ProjectRef` to another
folder loads that build beside this one), then `sbt "show {<uri>}<id>/thisProject"` for each one, which prints its
id, base folder and classpath dependencies; both outputs on stdout. sbt compiles the build
definition (build.sbt, `project/*.scala`, its plugins) and loads it; it reaches the registries (sbt itself, Scala,
the build's plugins). `read` turns each project into an `sbt-project` unit named by its id, rooted at its base
folder, with the folder's build.sbt as manifest when it holds one, and the projects of the build it depends on as
edges; the build is an `sbt` workspace whose members are its projects' folders other than its root. A project's
`compile`, `test` and `run` are its command nodes, named `{<folder>}<id>/<task>` for a project of another build. A
build that did not load is a `model_failed` gap. sbt stops at the first `show` that fails: the projects it showed
before stay units, and the ones `sbt projects` listed that it did not show are a `model_partial` gap.
"""
from __future__ import annotations

import posixpath
import re
from urllib.parse import urlsplit

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core.premap import command_nodes
from daodan.core.paths import outermost

NAME, VERSION, RANK = "sbt", "1.13.1", "model"  # the launcher; the build's `sbt.version` is what loads it
CACHE_KEYS = ("sbt-project-names-v2", "sbt-partial-show-v1", "sbt-build-uri-v2")
COMMAND_NODES = True
MODEL_FACETS = ("units", "workspace", "builds", "tests")
DOWNLOAD = (("https://github.com/sbt/sbt/releases/download/v1.13.1/sbt-1.13.1.tgz",
             "4a20e36c1642b6d5be34ef641d2ed6c8c0d464e6145283730d5566716e4083be"),)  # what the runner carries
MARKS = ("build.sbt", "project/build.properties")
PROJECT_FILES = {"sbt": (*MARKS, "*.sbt", r"/(?:^|/)project/[^/]*\.scala$/")}
CLI = ("sbt", "-batch", "-no-colors")
SBT = "sbt -batch -no-colors -Dsbt.server.forcestart=false -Dsbt.supershell=false"
# `projects` lists each build's ids under its `In <uri>` header; sbt resolves a bare id in the root build only, so each
# is shown with the URI of the build that lists it (`show {<uri>}<id>/thisProject`).
SCRIPT = (f'{SBT} projects > /tmp/sbt-projects.txt; r=$?; cat /tmp/sbt-projects.txt; [ $r -eq 0 ] || exit $r;'
          r""" set --; for i in $(awk '/^\[info\] In /{u=$3} /^\[info\] \t[ *]*[^ ]*$/{print "{" u "}" $NF}'"""
          f' /tmp/sbt-projects.txt); do set -- "$@" "show $i/thisProject"; done; exec {SBT} "$@"')
# sbt prints its loaded projects and classpath references as plain console text.
PROJECT = re.compile(r"Project\(id ([^,]+), base: ([^,)]+)(.*)\)")
DEPENDENCY = re.compile(r"ResolvedClasspathDependency\(ProjectRef\([^,]+,([^)]+)\)")


def _top(rel: str) -> str:
    for mark in MARKS:
        if rel == mark or rel.endswith("/" + mark):
            folder = rel[: -len(mark)].rstrip("/")
            return folder or "."
    return ""


def commands(context: FactContext) -> list[NativeCommand] | None:
    folders = sorted({f for f in map(_top, context.inventory.files) if f}, key=lambda f: (f.count("/"), f))
    return [{"tool": "sbt", "argv": ["sh", "-c", SCRIPT], "cwd": top,
             "env": {"SBT_OPTS": "-Xmx1g", "JAVA_OPTS": "-Xmx1g"}, "phase": "prepare"}
            for top in outermost(folders)] or None


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    units, workspaces, builds, tests, listings, gaps = [], [], [], [], [], []
    headers = getattr(getattr(context, "inventory", None), "headers", {})
    for command, result in zip(commands, results):
        root = result.get("root") or "/"
        found, listed, uris = {}, [], {}
        selected = display = build = None
        for line in (result["stdout"] or "").splitlines():
            # `projects` lists each project id under its build's URI, the selected one with a star. The load message
            # gives its display name.
            if line.startswith("[info] set current project to "):
                display = line.removeprefix("[info] set current project to ").rpartition(" (in build ")[0]
            if line.startswith("[info] In "):
                build = line.removeprefix("[info] In ")
            row = line.removeprefix("[info] \t").lstrip(" *") if line.startswith("[info] \t") else ""
            if row and " " not in row:  # a row of `projects`, as SCRIPT's awk reads it
                listed.append(row)
                uris[row] = build
                selected = row if "* " in line else selected
            match = PROJECT.search(line)
            if match:
                base = posixpath.relpath(posixpath.normpath(match.group(2)), root)
                if not base.startswith(".."):
                    dependencies = match.group(3).split("dependencies: List(", 1)
                    found[match.group(1)] = (base, DEPENDENCY.findall(dependencies[1]) if len(dependencies) > 1 else [])
        said = quoted(result["stderr"] or result["stdout"])[-300:]
        if not found:
            gaps.append({"kind": "model_failed", "path": command["cwd"], "detail": f"sbt: {said}"})
            continue
        if result["returncode"] != 0:
            unseen = ", ".join(name for name in listed if name not in found)
            gaps.append({"kind": "model_partial", "path": command["cwd"],
                         "detail": f"sbt showed no thisProject of {unseen}: {said}" if unseen else f"sbt: {said}"})
        top = posixpath.normpath(command["cwd"])
        top_manifest = next((posixpath.join(top, m).removeprefix("./") for m in MARKS
                             if posixpath.join(top, m).removeprefix("./") in headers),
                            posixpath.join(top, "build.sbt").removeprefix("./"))
        nodes, here = [], posixpath.normpath(posixpath.join(root, top))
        current = urlsplit(uris.get(selected) or "").path or here  # the URI of the build the selected project is in
        for name, (base, needs) in found.items():
            manifest = posixpath.join(base, "build.sbt").removeprefix("./")
            units.append({"name": name, "kind": "sbt-project", "root": base,
                          **({"display_name": display} if selected == name and display else {}),
                          "manifest": manifest if manifest in headers else None,
                          "depends_on": sorted(set(needs) & set(found) - {name})})
            # a project of another build is named with that build's folder, as sbt resolves `{<uri>}` from the current
            # one; both stay encoded, as sbt's key parser reads only URI characters (`lib%20dir`, never `lib dir`)
            folder = posixpath.relpath(urlsplit(uris.get(name) or "").path or current, current)
            prefix = "" if base == top else f"{name}/" if folder == "." else f"{{{folder}}}{name}/"
            for task in ("compile", "test", "run"):
                label = task if base == top and len(found) == 1 else f"{name}:{task}"
                nodes.append({**command_nodes.tool_node(top_manifest, top_manifest, None, label, [*CLI, f"{prefix}{task}"]),
                              "root": top})
        if nodes and top_manifest in headers:
            listings.append({"path": top_manifest, "nodes": nodes, "partial": True})
        builds.append({"root": top, "runner": NAME, "argv": [*CLI, "compile"], "declared_in": top_manifest})
        tests.append({"root": top, "runner": NAME, "argv": [*CLI, "test"], "declared_in": top_manifest, "args": []})
        members = sorted({base for base, _ in found.values() if base != top})
        if members:
            workspaces.append({"tool": "sbt", "root": top, "members": members})
    facts = {key: value for key, value in (("units", units), ("workspace", workspaces), ("builds", builds),
                                           ("tests", tests), ("command_files", listings)) if value}
    return {"facts": facts, "gaps": gaps}
