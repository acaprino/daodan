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
that is not the script's JSON is a `model_failed` gap with the script's words.

shortcut: a workspace on Yarn's Plug'n'Play has no `node_modules/.bin`, so `npx --no ng` finds no CLI there (the
exploration's `app_not_started` gap carries the log); a `serve` target's `configurations` are not read. Upgrade when a
project needs it.
"""
from __future__ import annotations

import json
import posixpath
from pathlib import PurePosixPath

NAME, VERSION, RANK = "angular-workspace", "daodan/premap/v1", "model"
SCRIPT = "daodan-angular-workspace"  # what `container_runner.TOOLS` installs: `angular_workspace.mjs` run by its Node
FILES = ("angular.json", ".angular.json")  # the workspace files the Angular CLI looks for, in its order
CLI = ("npx", "--no", "ng")


def _folder(rel: str) -> str:
    return PurePosixPath(rel).parent.as_posix() if "/" in rel else "."


def commands(context):
    folders = sorted({_folder(rel) for rel in context.inventory.files if PurePosixPath(rel).name in FILES})
    return [{"tool": NAME, "argv": [SCRIPT], "cwd": folder, "env": {}, "phase": "execute"} for folder in folders] or None


def read(context, commands, results):
    starts, builds, gaps = [], [], []
    for command, result in zip(commands, results):
        folder = command["cwd"]
        file = next(rel for name in FILES for rel in [name if folder == "." else f"{folder}/{name}"]
                    if rel in context.inventory.headers)
        try:
            projects = json.loads(result["stdout"])["projects"] if result["returncode"] == 0 else None
        except (ValueError, KeyError, TypeError):
            projects = None
        if not isinstance(projects, list):
            said = (result["stderr"] or result["stdout"] or "").strip()[-400:]
            gaps.append({"kind": "model_failed", "path": file,
                         "detail": f"{SCRIPT} exited with {result['returncode']}: {said}"})
            continue
        for project in projects:
            name, targets = project["name"], project.get("targets") or {}
            root = posixpath.normpath(posixpath.join(folder, project.get("root") or "."))
            where = f"{file}#projects.{name}.targets"
            if "serve" in targets:
                starts.append({"root": root, "mode": "dev", "runner": CLI[0], "argv": [*CLI, "serve", "--project", name],
                               "declared_in": f"{where}.serve", "port": targets["serve"].get("port"),
                               "needs_build": False})
            if "build" in targets:
                builds.append({"root": root, "runner": CLI[0], "argv": [*CLI, "build", "--project", name],
                               "declared_in": f"{where}.build"})
    facts = {key: value for key, value in (("starts", starts), ("builds", builds)) if value}
    return {"facts": facts, "gaps": gaps}
