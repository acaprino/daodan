"""Use the task runners' own listings inside the pre-map's container.

The listings determine the names and invocations. Source readers supply the
unexpanded recipe and line when the listing leaves them out. Only paths in the
snapshot are citable. Keep neither environment values nor raw tool output here.
"""
from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass
import json
import posixpath

from daodan.core.premap import command_nodes


JUST = ("https://github.com/casey/just/releases/download/1.59.0/just-1.59.0-x86_64-unknown-linux-musl.tar.gz",
        "409044617b6f06517c1035e55ca38c8c856ff8b650e41bc2aa1ef82d5903a23e", "just.tar.gz")
TASK = ("https://github.com/go-task/task/releases/download/v3.55.0/task_linux_amd64.tar.gz",
        "82ed42072d958476ee5da1619366bcc6bff06cc567eb1403e83be3b03a21dd03", "task.tar.gz")


@dataclass(frozen=True)
class Listed:
    name: str
    source: str
    short_name: str | None = None
    line: int | None = None
    needs: list[str] | None = None
    params: list[str] | None = None


def _just(document: dict) -> Iterator[Listed]:
    # Just's JSON dump is a tree of modules with their own source. Imports are flattened into a module,
    # and the dump omits the imported recipe's original location.
    recipes = document["recipes"]
    prefix = f"{document['module_path']}::" if document["module_path"] else ""
    for recipe in recipes.values():
        yield Listed(recipe["namepath"], document["source"], recipe["name"],
                     needs=[prefix + dep if dep in recipes else dep
                            for one in recipe["dependencies"] for dep in [one["recipe"]]],
                     params=[one["name"] for one in recipe["parameters"]])
    for module in document["modules"].values():
        yield from _just(module)


def _mise(document: list) -> Iterator[Listed]:
    for task in document:
        if not task.get("global"):
            yield Listed(task["name"], task["source"], needs=command_nodes._texts(task.get("depends")))


def _task(document: dict) -> Iterator[Listed]:
    for task in document["tasks"]:
        location = task["location"]
        yield Listed(task["task"], location["taskfile"], line=location["line"])


def _in_project(cwd: str, source: str) -> str:
    from daodan.core.container import WORKDIR

    absolute = posixpath.normpath(posixpath.join(WORKDIR, cwd, source))
    return absolute.removeprefix(WORKDIR + "/") if absolute.startswith(WORKDIR + "/") else ""


def _file(cwd: str, name: str) -> str:
    return posixpath.normpath(posixpath.join(cwd, name))


def _mise_environment() -> dict[str, str]:
    from daodan.core.container import WORKDIR

    return {"MISE_TRUSTED_CONFIG_PATHS": WORKDIR, "MISE_YES": "1"}


@dataclass(frozen=True)
class Source:
    __name__ = __name__
    NAME: str
    VERSION: str
    files: tuple[str, ...]
    listing: tuple[str, ...]
    decode: Callable[[object], Iterator[Listed]]
    declared: Callable
    option: str | None = None
    subcommand: tuple[str, ...] = ()
    environment: Callable[[], dict[str, str]] | None = None
    RANK = "model"
    COMMAND_NODES = True

    def commands(self, context) -> list[dict]:
        folders = {posixpath.dirname(file) or "." for file in context.inventory.files
                   if posixpath.basename(file) in self.files}
        commands = []
        for folder in sorted(folders):
            held = [name for name in self.files if _file(folder, name) in context.inventory.headers]
            for name in held if self.option else held[:1]:
                argv = [self.NAME, *([self.option, name] if self.option else []), *self.listing]
                commands.append({"tool": self.NAME, "cwd": folder, "argv": argv, "phase": "execute",
                                 **({"env": self.environment()} if self.environment else {})})
        return commands

    def _entry(self, inventory, command: dict) -> str:
        cwd = command["cwd"]
        if self.option:
            return _file(cwd, command["argv"][2])
        return next(_file(cwd, name) for name in self.files if _file(cwd, name) in inventory.headers)

    def _nodes(self, inventory, entry: str, output: str) -> tuple[list[dict], list[dict]]:
        cwd = posixpath.dirname(entry) or "."
        peers = sum(_file(cwd, name) in inventory.headers for name in self.files)
        call = [self.NAME, *([self.option, posixpath.basename(entry)] if self.option and peers > 1 else []),
                *self.subcommand]
        nodes, gaps, parsed = [], [], {}
        for item in self.decode(json.loads(output)):
            file = _in_project(cwd, item.source)
            if self.NAME == "mise" and file and cwd != "." and not file.startswith(cwd + "/"):
                continue  # Mise also lists parent's tasks, recorded at their own invocation folder.
            if file not in inventory.headers:
                gaps.append({"kind": "command_origin_missing", "path": entry,
                             "detail": f"{self.NAME}: origin of {item.name!r} is outside the inventory"})
                continue
            if file not in parsed:
                body = inventory.text(file)
                try:
                    declared, _, _ = self.declared(file, body, "npm")
                except (ValueError, LookupError, ImportError, RecursionError):
                    declared = []
                parsed[file] = (len(body.splitlines()), declared)
            count, declared = parsed[file]
            source = next((node for node in declared if (node["line"] == item.line if item.line is not None
                          else node["name"] == (item.short_name or item.name))), None)
            line = item.line if isinstance(item.line, int) and 0 < item.line <= count else (
                source["line"] if source else None)
            if line is None:
                gaps.append({"kind": "command_origin_missing", "path": file,
                             "detail": f"{self.NAME}: no declaration line for {item.name!r}"})
            node = command_nodes.tool_node(entry, file, line, item.name, [*call, item.name],
                                           declared=source, needs=item.needs)
            if source is None and item.params is not None:
                node["params"] = item.params
            nodes.append(node)
        return nodes, gaps

    def read(self, context, commands: list[dict], results: list[dict]) -> dict:
        files, gaps = [], []
        for command, result in zip(commands, results):
            entry = self._entry(context.inventory, command)
            if result["returncode"] != 0:
                gaps.append({"kind": "model_failed", "path": entry,
                             "detail": f"{self.NAME} listing exited with status {result['returncode']}"})
                continue
            try:
                nodes, missing = self._nodes(context.inventory, entry, result["stdout"] or "")
            except (ValueError, KeyError, TypeError, AttributeError, OSError, RecursionError):
                gaps.append({"kind": "model_failed", "path": entry,
                             "detail": f"{self.NAME} listing or its source files could not be read"})
                continue
            files.append({"path": entry, "nodes": nodes, "partial": bool(missing)})
            gaps.extend(missing)
        return {"facts": {"command_files": files}, "gaps": gaps}


just = Source("just", "1.59.0", command_nodes.JUSTFILES,
              ("--dump", "--dump-format", "json"), _just, command_nodes._just, "--justfile")
mise = Source("mise", "2026.11.8", command_nodes.MISEFILES,
              ("tasks", "ls", "--json", "--hidden"), _mise, command_nodes._mise, subcommand=("run",),
              environment=_mise_environment)
task = Source("task", "3.55.0", command_nodes.TASKFILES,
              ("--list-all", "--json"), _task, command_nodes._taskfile, "--taskfile")
SOURCES = (just, mise, task)
