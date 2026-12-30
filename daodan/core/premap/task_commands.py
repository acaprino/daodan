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

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import preparation
from daodan.core.paths import inside
from daodan.core.premap import command_nodes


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
    # and the dump omits the imported recipe's original location: `Source._declaring` finds it.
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
    for task in document.get("tasks") or ():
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
    imports: Callable[[str, str], list[str]] | None = None  # the files a file imports, the listing's flattened ones
    RANK = "model"
    COMMAND_NODES = True

    def commands(self, context: FactContext) -> list[NativeCommand] | None:
        folders = {command_nodes.folder(file) for file in context.inventory.files
                   if command_nodes.named(self.files, file)}
        commands = []
        for folder in sorted(folders):
            held = [name for name in self.files if _file(folder, name) in context.inventory.headers]
            for name in held if self.option else held[:1]:
                argv = [self.NAME, *([self.option, name] if self.option else []), *self.listing]
                commands.append({"tool": self.NAME, "cwd": folder, "argv": argv, "phase": "execute",
                                 **({"env": self.environment()} if self.environment else {})})
        return commands or None

    def _entry(self, inventory, command: dict) -> str:
        cwd = command["cwd"]
        if self.option:
            return _file(cwd, command["argv"][2])
        return next(_file(cwd, name) for name in self.files if _file(cwd, name) in inventory.headers)

    def _parsed(self, inventory, parsed: dict, file: str) -> tuple[int, list[dict], list[str]]:
        """A file's line count, its nodes as the static reader declares them and the files it imports, read once."""
        if file not in parsed:
            body = inventory.text(file)
            try:
                declared, _, _ = self.declared(file, body, "npm")
                imports = self.imports(file, body) if self.imports else []
            except (ValueError, LookupError, ImportError, RecursionError):
                declared, imports = [], []
            parsed[file] = (len(body.splitlines()), declared, imports)
        return parsed[file]

    def _declaring(self, inventory, parsed: dict, file: str, name: str) -> str:
        """The first file, in breadth-first order of the imports from `file` (`graph_algorithms`), that the static
        reader finds `name` declared in; `file` where none of those the snapshot holds does."""
        from daodan.core import graph_algorithms
        reached = graph_algorithms.breadth_first_search(
            [file], lambda one: [rel for rel in self._parsed(inventory, parsed, one)[2] if rel in inventory.headers])
        return next((one for one in reached if any(node["name"] == name for node in
                                                   self._parsed(inventory, parsed, one)[1])), file)

    def _nodes(self, inventory, entry: str, output: str) -> tuple[list[dict], list[dict]]:
        cwd = command_nodes.folder(entry)
        peers = sum(_file(cwd, name) in inventory.headers for name in self.files)
        call = [self.NAME, *([self.option, posixpath.basename(entry)] if self.option and peers > 1 else []),
                *self.subcommand]
        nodes, gaps, parsed = [], [], {}
        for item in self.decode(json.loads(output)):
            file = _in_project(cwd, item.source)
            if self.NAME == "mise" and file and not inside(file, cwd):
                continue  # Mise also lists parent's tasks, recorded at their own invocation folder.
            if file not in inventory.headers:
                gaps.append({"kind": "command_origin_missing", "path": entry,
                             "detail": f"{self.NAME}: origin of {item.name!r} is outside the inventory"})
                continue
            if item.line is None and self.imports:  # a recipe its file imports: cited where it is declared
                file = self._declaring(inventory, parsed, file, item.short_name or item.name)
            count, declared, _ = self._parsed(inventory, parsed, file)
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

    def _split(self, inventory, entry: str, nodes: list[dict]) -> dict[str, list[dict]]:
        """A folder's one listing as one listing per file of it that declares tasks: mise lists every configuration
        of a folder at once (`commands`), each of which the static reader reads as its own file. A task of another
        file (an included task file) stays with `entry`."""
        if self.option:
            return {entry: nodes}
        cwd = command_nodes.folder(entry)
        own = {_file(cwd, name) for name in self.files} & set(inventory.headers)
        split = {entry: []}
        for node in nodes:
            path = node["file"] if node["file"] in own else entry
            split.setdefault(path, []).append({**node, "id": f"{path}:{node['name']}"})
        return split

    def read(self, context: FactContext, commands: list[NativeCommand],
             results: list[CommandResult]) -> FactResult | None:
        files, gaps = [], []
        for command, result in zip(commands, results):
            entry = self._entry(context.inventory, command)
            if result["returncode"] != 0:
                said = quoted(result.get("stderr"))[-300:]
                detail = f"{self.NAME} listing exited with status {result['returncode']}" + (f": {said}" if said else "")
                gaps.append({"kind": "model_failed", "path": entry, "detail": detail})
                continue
            try:
                nodes, missing = self._nodes(context.inventory, entry, result["stdout"] or "")
            except (ValueError, KeyError, TypeError, AttributeError, OSError, RecursionError):
                gaps.append({"kind": "model_failed", "path": entry,
                             "detail": f"{self.NAME} listing or its source files could not be read"})
                continue
            files += [{"path": path, "nodes": held, "partial": bool(missing)}
                      for path, held in self._split(context.inventory, entry, nodes).items()]
            gaps.extend(missing)
        return {"facts": {"command_files": files}, "gaps": gaps}


just = Source("just", preparation.NEEDS["just"]["version"], command_nodes.JUSTFILES,
              ("--dump", "--dump-format", "json"), _just, command_nodes._just, "--justfile",
              imports=command_nodes.just_imports)
mise = Source("mise", preparation.NEEDS["mise"]["version"], command_nodes.MISEFILES,
              ("tasks", "ls", "--json", "--hidden"), _mise, command_nodes._mise, subcommand=("run",),
              environment=_mise_environment)
task = Source("task", preparation.NEEDS["task"]["version"], command_nodes.TASKFILES,
              ("--list-all", "--json"), _task, command_nodes._taskfile, "--taskfile")
SOURCES = (just, mise, task)
# With the files the listings name: Just takes `foo.just` or `foo/mod.just` for a module `foo` (just.systems/man,
# "Modules"), and mise each file under its task folders, at any depth (mise.jdx.dev/tasks/task-discovery.html).
PROJECT_FILES = {
    "just": (*command_nodes.JUSTFILES, "*.just"),
    "mise": (*command_nodes.MISEFILES, ".mise-tasks/", ".mise/tasks/", ".config/mise/tasks/",
             r"/(?:^|/)\.?mise[-/]tasks/.+$/"),
    "task": command_nodes.TASKFILES,
}
