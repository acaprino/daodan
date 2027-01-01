"""Source: how each project of an Angular workspace starts and builds, as the project's own `@angular-devkit/core` reads it.

`commands` describes, for Daodan's container, Daodan's script `angular_workspace.mjs` (run as `daodan-angular-workspace`,
`container_runner.TOOLS`) in each folder holding a workspace file the Angular CLI reads (`FILES`, in its order): it calls
`workspaces.readWorkspace` of the `@angular-devkit/core` the project installed (its `@angular/cli`'s), on the packages
the setup restores, in the execution, behind the run's proxy. `read` turns each project's `serve` and `build` targets,
the ones `ng serve` and `ng build` run, into a `starts` entry `{root, mode, runner, argv, declared_in, port,
needs_build}` (`mode` `dev`: the CLI's development server) and a `builds` entry `{root, runner, argv, declared_in}`:
`npx --no ng serve --project <name>` and `npx --no ng build --project <name>` in the project's root (the CLI finds the
workspace from there up), the CLI the project installed (`--no`: npx installs nothing); `declared_in` the workspace file
and the target in the CLI's model (`angular.json#projects.<name>.targets.serve`; the file writes it under `architect` or
`targets`), `port` the serve target's `options.port` where the workspace writes one, never the CLI's default. An answer
that is not the script's JSON is a `model_failed` gap with the script's words. Every target of every project is a command
node of the workspace file, `npx --no ng run <project>:<target>`, and each of its configurations one more
(`<project>:<target>:<configuration>`), at the line of its key (`command_nodes.json_lines`); a workspace with a
`test` target is one `tests` entry, `npx --no ng test --watch=false` in its folder, where its `package.json` is: the CLI
runs the target in every project that has it, once, without its watcher (runner `ng`: a command Daodan runs as
written, by the observer of that package, `dynamic.scripted`; `declared_in` the first project's target).

shortcut: a workspace on Yarn's Plug'n'Play has no `node_modules/.bin`, so `npx --no ng` finds no CLI there (the
exploration's `app_not_started` gap carries the log). Upgrade when a project needs it.
"""
from __future__ import annotations

import json
import posixpath
from pathlib import PurePosixPath

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core.premap import command_nodes

NAME, VERSION, RANK = "angular-workspace", "daodan/premap/v3", "model"
COMMAND_NODES = True
SCRIPT = "daodan-angular-workspace"  # what `container_runner.TOOLS` installs: `angular_workspace.mjs` run by its Node
FILES = ("angular.json", ".angular.json")  # the workspace files the Angular CLI looks for, in its order
COMMAND_MANIFESTS = FILES
PROJECT_FILES = {"angular": FILES}
MODEL_FACETS = ("units", "workspace", "starts", "builds", "tests")
CLI = ("npx", "--no", "ng")


def _folder(rel: str) -> str:
    return PurePosixPath(rel).parent.as_posix() if "/" in rel else "."


def commands(context: FactContext) -> list[NativeCommand] | None:
    folders = sorted({_folder(rel) for rel in context.inventory.files if PurePosixPath(rel).name in FILES})
    return [{"tool": NAME, "argv": [SCRIPT], "cwd": folder, "env": {}, "phase": "execute"} for folder in folders] or None


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    starts, builds, tests, listed, gaps, units, workspaces = [], [], [], [], [], [], []
    for command, result in zip(commands, results):
        folder = command["cwd"]
        file = next(rel for name in FILES for rel in [name if folder == "." else f"{folder}/{name}"]
                    if rel in context.inventory.headers)
        try:
            projects = json.loads(result["stdout"])["projects"] if result["returncode"] == 0 else None
        except (ValueError, KeyError, TypeError):
            projects = None
        if not isinstance(projects, list):
            said = quoted(result["stderr"] or result["stdout"])[:300]
            gaps.append({"kind": "model_failed", "path": file,
                         "detail": f"{SCRIPT} exited with {result['returncode']}: {said}. "
                                   "Check the Angular workspace and restore its CLI in the container."})
            continue
        members = set()
        try:
            lines, partial = command_nodes.json_lines(context.inventory.text(file) or "{}"), False
        except (ValueError, LookupError):
            lines, partial = {}, True
            gaps.append({"kind": "model_partial", "path": file,
                         "detail": "JSON declaration lines unavailable for Angular targets."})
        nodes, tested = [], None
        for project in projects:
            name, targets = project["name"], project.get("targets") or {}
            location = project.get("root") or "."
            if posixpath.isabs(location) or ".." in PurePosixPath(location).parts:
                gaps.append({"kind": "model_partial", "path": file,
                             "detail": f"{name} has no project-relative root. Check its Angular workspace entry."})
                continue
            root = posixpath.normpath(posixpath.join(folder, location))
            members.add(root)
            units.append({"root": root, "kind": "angular-project", "name": name, "manifest": file})
            where = f"{file}#projects.{name}.targets"
            for target, spec in targets.items():  # every target, by `ng run`, and each of its configurations
                key = next((("projects", name, held, target) for held in ("architect", "targets")
                            if ("projects", name, held, target) in lines), ("projects", name, "targets", target))
                nodes.append(command_nodes.tool_node(file, file, lines.get(key), f"{name}:{target}",
                                                     [*CLI, "run", f"{name}:{target}"]))
                nodes += [command_nodes.tool_node(file, file, lines.get((*key, "configurations", one)),
                                                  f"{name}:{target}:{one}", [*CLI, "run", f"{name}:{target}:{one}"])
                          for one in spec.get("configurations") or ()]
            tested = tested or (f"{where}.test" if "test" in targets else None)
            if "serve" in targets:
                starts.append({"root": root, "mode": "dev", "runner": CLI[0], "argv": [*CLI, "serve", "--project", name],
                               "declared_in": f"{where}.serve", "port": targets["serve"].get("port"),
                               "needs_build": False})
            if "build" in targets:
                builds.append({"root": root, "runner": CLI[0], "argv": [*CLI, "build", "--project", name],
                               "declared_in": f"{where}.build"})
        workspaces.append({"root": folder, "tool": "angular", "manifest": file, "members": sorted(members)})
        if tested:  # `ng test` with no project runs the target in each project that has it (the CLI's multiTarget)
            tests.append({"root": folder, "runner": "ng", "argv": [*CLI, "test", "--watch=false"], "declared_in": tested})
        if nodes:
            listed.append({"path": file, "nodes": nodes, "partial": partial})
    facts = {key: value for key, value in (("units", units), ("workspace", workspaces),
                                           ("starts", starts), ("builds", builds), ("tests", tests),
                                           ("command_files", listed)) if value}
    return {"facts": facts, "gaps": gaps}
