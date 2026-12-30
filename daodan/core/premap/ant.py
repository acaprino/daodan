"""Use Ant's Project model in Daodan's container to get callable targets and their locations.

The Java helper configures each default build.xml with Ant's ProjectHelper. The
configuration evaluates top-level tasks, including imports, but requests no target.
The model has no shell recipes: dependencies, locations and the names of each target's own tasks come from Ant
itself. The first target in declaration order that runs one of Ant's JUnit tasks (`TESTS`: `junit`, `junitlauncher`)
is the folder's `tests` entry (one per folder and runner, `premap.IDENTITY`): `ant <target>` in the build file's folder,
runner `ant`, a command the JVM observer runs as written (`dynamic.scripted`). Declaration order is the build file's
own targets by line, then those of the files it imports by path and line: the order the build is written in, not the
model's, which lists the targets by name (`ant -projecthelp`'s order), where `coverage` comes before `test`.
"""
from __future__ import annotations

from functools import cache
import posixpath
import xml.etree.ElementTree as ET

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import preparation
from daodan.core.premap import command_nodes, task_commands

NAME, VERSION, RANK = "ant", preparation.ANT_VERSION, "model"
CACHE_KEYS = ("ant-tests-declaration-order-v1",)
COMMAND_NODES = True
MODEL_FACETS = ("units",)
MANIFEST, WRAPPER = "build.xml", "AntModel.java"
# A target of an imported build file is a node only where the snapshot holds that file, which has any name and is XML.
PROJECT_FILES = {"ant": (MANIFEST, "*.xml")}
TESTS = ("junit", "junitlauncher")  # Ant's own tasks that run JUnit tests (ant.apache.org/manual/Tasks/)


def commands(context: FactContext) -> list[NativeCommand] | None:
    home = preparation.ANT_HOME
    argv = ["java", f"-Dant.home={home}", f"-Dant.library.dir={home}/lib", "--class-path", f"{home}/lib/*",
            f"{preparation.IN}/{WRAPPER}", MANIFEST]
    return [{"tool": NAME, "cwd": posixpath.dirname(file) or ".", "argv": argv, "phase": "execute"}
            for file in sorted(context.inventory.files) if posixpath.basename(file) == MANIFEST] or None


def _nodes(inventory, cwd: str, entry: str, root: ET.Element) -> tuple[list[dict], list[dict], list[dict]]:
    @cache
    def line_count(file: str) -> int:
        try:
            return len(inventory.text(file).splitlines())
        except (OSError, ValueError):
            return 0

    nodes, gaps, junit = [], [], []
    for target in root.findall("target"):
        name = target.findtext("name")
        if not name or name.startswith("-"):
            raise ValueError("invalid callable target in Ant model")
        file = task_commands._in_project(cwd, target.findtext("file", ""))
        if file not in inventory.headers:
            gaps.append({"kind": "command_origin_missing", "path": entry,
                         "detail": f"ant: origin of {name!r} is outside the inventory"})
            continue
        line = int(target.attrib["line"])
        if not 0 < line <= line_count(file):
            gaps.append({"kind": "command_origin_missing", "path": file,
                         "detail": f"ant: no declaration line for {name!r}"})
            continue
        needs = [dependency.text for dependency in target.findall("needs") if dependency.text]
        nodes.append(command_nodes.tool_node(entry, file, line, name, [NAME, name], needs=needs))
        if any(task.text in TESTS for task in target.findall("task")):
            junit.append((file != entry, file, line, name))
    tests = [{"root": cwd, "runner": NAME, "argv": [NAME, name], "declared_in": file, "line": line}
             for _, file, line, name in sorted(junit)[:1]]  # one per folder, the first in declaration order
    return nodes, gaps, tests


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    units, files, gaps, tests = [], [], [], []
    for command, result in zip(commands, results):
        cwd = command["cwd"]
        entry = posixpath.normpath(posixpath.join(cwd, MANIFEST))
        if result["returncode"] != 0:
            message = next((line.strip()[:300] for line in quoted(result.get("stderr")).splitlines()
                            if line.strip() and not line.startswith("Picked up JAVA_TOOL_OPTIONS:")), "")
            detail = f"ant listing exited with status {result['returncode']}"
            gaps.append({"kind": "model_failed", "path": entry,
                         "detail": f"{detail}: {message}" if message else detail})
            continue
        try:
            model = ET.fromstring(result["stdout"] or "")
            if model.tag != "targets":
                raise ValueError("unexpected Ant model document")
            nodes, missing, found = _nodes(context.inventory, cwd, entry, model)
        except (ET.ParseError, KeyError, ValueError):
            gaps.append({"kind": "model_failed", "path": entry,
                         "detail": "ant listing could not be read"})
            continue
        name = model.findtext("project")
        units.append({"kind": "ant-project", "root": cwd, "manifest": entry, **({"name": name} if name else {})})
        files.append({"path": entry, "nodes": nodes, "partial": bool(missing)})
        gaps.extend(missing)
        tests += found
    return {"facts": {"units": units, "command_files": files, **({"tests": tests} if tests else {})}, "gaps": gaps}
