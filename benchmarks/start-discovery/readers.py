"""Translate supported declarations to located candidates, using existing parsers."""

from __future__ import annotations

import json
import posixpath
import tomllib
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass, field
from functools import cached_property
from importlib.metadata import EntryPoint
from pathlib import PurePosixPath

import yaml
from docker.utils.ports import PORT_SPEC
from honcho.environ import parse_procfile
from tree_sitter import Node
from wcmatch import glob
from yaml.nodes import MappingNode, ScalarNode, SequenceNode

from daodan.core.languages._treesitter import descendants
from model import Candidate, Gap, Hit, Module, Place, Project, folder, inside, port_number, relative
from trees import SyntaxUnavailable, line, parse, shell_executable, text


COMPOSE_NAMES = ("compose.yaml", "compose.yml", "docker-compose.yaml", "docker-compose.yml")
MAKE_NAMES = ("GNUmakefile", "makefile", "Makefile")
WINDOWS_LAUNCHERS = {".bat", ".cmd", ".ps1"}
YAML_EXTENSIONS = {".yml", ".yaml"}
MANAGERS = {"npm", "yarn", "pnpm", "bun"}
LOCKS = {"package-lock.json": "npm", "npm-shrinkwrap.json": "npm", "yarn.lock": "yarn",
         "pnpm-lock.yaml": "pnpm", "bun.lock": "bun", "bun.lockb": "bun"}


@dataclass
class Snapshot:
    project: Project
    facts: tuple[Module, ...]
    files: frozenset[str] = field(init=False)
    dirs: frozenset[str] = field(init=False)
    gaps: set[Gap] = field(default_factory=set, init=False)
    texts: dict[str, str] = field(default_factory=dict, init=False)

    def __post_init__(self):
        self.files = frozenset(path for path in self.project.files() if relative(".", path) == path and path != ".")
        self.dirs = frozenset(str(parent) for path in self.files for parent in PurePosixPath(path).parents)

    def read(self, path: str) -> str:
        if path not in self.files:
            raise FileNotFoundError(path)
        if path not in self.texts:
            self.texts[path] = self.project.read_text(path)
        return self.texts[path]

    def gap(self, code: str, why: str, path: str, at: int = 1, module: str | None = None):
        self.gaps.add(Gap(code, why, path, at, module))


def json_members(node: Node) -> dict[str, tuple[Node, Node]]:
    if node.type != "object":
        return {}
    return {json.loads(text(pair.child_by_field_name("key"))): (pair, pair.child_by_field_name("value"))
            for pair in node.named_children if pair.type == "pair"}


def one_object(root: Node) -> Node:
    objects = [node for node in root.named_children if node.type != "comment"]
    if len(objects) != 1 or objects[0].type != "object":
        raise SyntaxUnavailable("Expected one JSON object")
    return objects[0]


def yaml_fields(node: yaml.Node | None) -> dict[str, tuple[ScalarNode, yaml.Node]]:
    if not isinstance(node, MappingNode):
        return {}
    if any(not isinstance(key, ScalarNode) or key.tag == "tag:yaml.org,2002:merge" for key, _ in node.value):
        raise SyntaxUnavailable("YAML merges or non-scalar keys require resolution")
    fields = {key.value: (key, value) for key, value in node.value}
    if len(fields) != len(node.value):
        raise SyntaxUnavailable("Duplicate YAML key")
    return fields


def field_node(fields: dict, key: str):
    return fields.get(key, (None, None))[1]


def scalar(node: yaml.Node | None) -> str | None:
    return node.value if isinstance(node, ScalarNode) else None


def yaml_line(node: yaml.Node) -> int:
    return node.start_mark.line + 1


@dataclass
class Package:
    directory: str
    document: dict
    root: Node

    @cached_property
    def scripts(self) -> dict[str, tuple[str, int]]:
        pair = json_members(self.root).get("scripts")
        positions = json_members(pair[1]) if pair else {}
        values = self.document.get("scripts")
        if not isinstance(values, dict):
            return {}
        return {key: (value, line(positions[key][0])) for key, value in values.items()
                if key in positions and isinstance(value, str) and value.strip() and key and not key.startswith("-")}

    @property
    def patterns(self) -> tuple[str, ...]:
        items = self.document.get("workspaces")
        if isinstance(items, dict):
            items = items.get("packages")
        return tuple(p for p in items if isinstance(p, str)) if isinstance(items, list) else ()


class Sources:
    def __init__(self, snapshot: Snapshot):
        self.snapshot = snapshot
        self.items: list[Candidate] = []
        self.packages: dict[str, Package] = {}
        self.scripts: dict[tuple[str, str], Candidate] = {}
        self.services: dict[tuple[str, str], Candidate] = {}
        self.automatic_services: dict[str, list[str]] = defaultdict(list)
        self.service_dependencies: dict[Candidate, tuple[str, ...]] = {}
        self.recipes: dict[tuple[str, str], list[Candidate]] = defaultdict(list)
        self.entry_commands: dict[tuple[str, str], Candidate] = {}
        self.launchers: dict[tuple[str, str], Candidate | None] = {}
        self.contexts: set[str] = set()

    def collect(self) -> None:
        for path in sorted(self.snapshot.files):
            try:
                self.read_file(path)
            except (OSError, ValueError, yaml.YAMLError, RecursionError, AssertionError) as error:
                self.snapshot.gap("source_unreadable", str(error).splitlines()[0] or type(error).__name__, path)
        self.collect_scripts()

    def read_file(self, path: str) -> None:
        name, suffix = PurePosixPath(path).name, PurePosixPath(path).suffix
        if name == "package.json":
            body = self.snapshot.read(path)
            self.packages[folder(path)] = Package(folder(path), json.loads(body), one_object(parse("json", body)))
            self.contexts.add(folder(path))
        elif name == "pyproject.toml":
            self.python(path)
        elif name in COMPOSE_NAMES:
            self.compose(path)
        elif name in MAKE_NAMES:
            self.make(path)
        elif name == "Procfile":
            self.procfile(path)
        elif name in {"Taskfile.yaml", "Taskfile.yml", "taskfile.yaml", "taskfile.yml"}:
            self.taskfile(path)
        elif name == "Dockerfile" or name == "Containerfile":
            self.dockerfile(path)
        elif path.endswith(".vscode/launch.json") and (path.startswith(".vscode/") or "/.vscode/" in path):
            self.launch_config(path)
        elif path.startswith(".github/workflows/") and suffix in YAML_EXTENSIONS:
            self.workflow(path)
        elif name.lower() == "justfile" or name == ".gitlab-ci.yml":
            self.snapshot.gap("reader_unavailable", "This declaration format needs a separate static reader", path)
        elif suffix == ".sh":
            item = self.launcher(path, folder(path), publish=True)
            if item is not None:
                self.items.append(item)
        elif suffix.lower() in WINDOWS_LAUNCHERS:
            self.snapshot.gap("platform_required", "Launcher requires a Windows shell and a supported reader", path)

    def manager(self, cwd: str) -> str:
        directory = PurePosixPath(cwd)
        for parent in (directory, *directory.parents):
            here = str(parent)
            package = self.packages.get(here)
            spec = package.document.get("packageManager") if package else None
            if isinstance(spec, str) and spec.partition("@")[0] in MANAGERS:
                return spec.partition("@")[0]
            supported = {runner for file, runner in LOCKS.items() if relative(here, file) in self.snapshot.files}
            if len(supported) == 1:
                return next(iter(supported))
            if len(supported) > 1:
                raise SyntaxUnavailable("Conflicting package manager lockfiles")
        return "npm"

    def collect_scripts(self):
        for cwd, package in self.packages.items():
            path = relative(cwd, "package.json")
            try:
                manager = self.manager(cwd)
            except SyntaxUnavailable as error:
                self.snapshot.gap("package_manager_unknown", str(error), path)
                continue
            for name, (body, at) in package.scripts.items():
                argv = ("yarn", name) if manager == "yarn" else (manager, "run", name)
                item = Candidate(cwd, argv, Place("declared", path, at), body)
                self.items.append(item)
                self.scripts[cwd, name] = item

    def workspaces(self, cwd: str) -> dict[str, Package]:
        directory = PurePosixPath(cwd)
        for parent in (directory, *directory.parents):
            root = self.packages.get(str(parent))
            if root is None or not root.patterns:
                continue
            return {path: package for path, package in self.packages.items()
                    if path != str(parent) and inside(str(parent), path)
                    and glob.globmatch(posix_relative(path, str(parent)), root.patterns, flags=GLOB_FLAGS)}
        return {}

    def workspace(self, cwd: str, name: str) -> str | None:
        selector = relative(cwd, name)
        matches = [path for path, package in self.workspaces(cwd).items()
                   if path == selector or package.document.get("name") == name]
        return matches[0] if len(matches) == 1 else None

    def launcher(self, path: str, cwd: str, *, publish=False, explicit_shell: str | None = None) -> Candidate | None:
        if PurePosixPath(path).suffix.lower() in WINDOWS_LAUNCHERS:
            return None
        cache_key = (path, cwd)
        if cache_key not in self.launchers:
            try:
                body = self.snapshot.read(path)
                shell = (explicit_shell,) if explicit_shell else shell_executable(body)
                if shell is None and path.endswith(".sh"):
                    shell = ("sh",)
                argv = (*shell, posix_relative(path, cwd)) if shell else ()
                self.launchers[cache_key] = Candidate(cwd, argv, Place("launcher", path, 1), body,
                                                      publish=publish) if argv else None
            except (OSError, SyntaxUnavailable, UnicodeError) as error:
                self.snapshot.gap("launcher_unreadable", str(error), path)
                self.launchers[cache_key] = None
        return self.launchers[cache_key]

    def python(self, path: str) -> None:
        body, cwd = self.snapshot.read(path), folder(path)
        project = tomllib.loads(body).get("project", {})
        if not isinstance(project, dict):
            return
        positions = dict(toml_pairs(parse("toml", body)))
        self.contexts.add(cwd)
        for group, surface in (("scripts", "cli"), ("gui-scripts", "desktop")):
            declarations = project.get(group)
            if not isinstance(declarations, dict):
                continue
            for name, value in declarations.items():
                position = positions.get(("project", group, name))
                if not isinstance(value, str) or position is None:
                    self.snapshot.gap("entry_point_unresolved", "Missing literal Python entry point or its line", path)
                    continue
                try:
                    entry = EntryPoint(name=name, value=value, group=group)
                    if not entry.module or not entry.attr or "/" in name or name.startswith("-"):
                        raise ValueError("Invalid console entry point")
                except (ValueError, AttributeError):
                    self.snapshot.gap("entry_point_unresolved", "Invalid Python entry point", path, position)
                    continue
                item = Candidate(cwd, (name,), Place("declared", path, position),
                                 hit=Hit("start", cwd, surface=surface))
                self.items.append(item)
                self.entry_commands[cwd, name] = item

    def compose(self, path: str) -> None:
        document = yaml_fields(yaml.compose(self.snapshot.read(path), Loader=yaml.SafeLoader))
        if "include" in document:
            self.snapshot.gap("compose_model_required", "Compose includes need a resolved model", path)
            return
        cwd = folder(path)
        services = yaml_fields(field_node(document, "services"))
        for name, (key, raw) in services.items():
            if not name or name.startswith("-") or "$" in name:
                self.snapshot.gap("compose_model_required", "Compose service name is unresolved or invalid", path, yaml_line(key))
                continue
            service = yaml_fields(raw)
            build = field_node(service, "build")
            build_fields = yaml_fields(build)
            context = scalar(build) or scalar(field_node(build_fields, "context"))
            local = relative(cwd, context or ".") if build is not None and (context is None or "$" not in context) else None
            if local not in self.snapshot.dirs:
                local = None
            if "extends" in service or (local is None and build is not None) or "additional_contexts" in build_fields:
                self.snapshot.gap("compose_model_required", "Compose build or extends needs a resolved model",
                                  path, yaml_line(key))
                continue
            if build is None and not scalar(field_node(service, "image")):
                continue
            if local is not None:
                self.contexts.add(local)
            item = Candidate(cwd, ("docker", "compose", "-f", PurePosixPath(path).name, "up", name),
                             Place("declared", path, yaml_line(key)),
                             hit=Hit("start", local, published_port(field_node(service, "ports")), exact_folder=True))
            self.items.append(item)
            self.services[path, name] = item
            if "profiles" not in service:
                self.automatic_services[path].append(name)
            dependencies = field_node(service, "depends_on")
            if isinstance(dependencies, SequenceNode):
                self.service_dependencies[item] = tuple(s.value for s in dependencies.value if isinstance(s, ScalarNode))
            elif isinstance(dependencies, MappingNode):
                self.service_dependencies[item] = tuple(yaml_fields(dependencies))

    def make(self, path: str) -> None:
        root = parse("make", self.snapshot.read(path))
        cwd = folder(path)
        for rule in (item for item in root.named_children if item.type == "rule"):
            targets = next((node for node in rule.named_children if node.type == "targets"), None)
            recipe = next((node for node in rule.named_children if node.type == "recipe"), None)
            if targets is None or recipe is None:
                continue
            commands = [node for node in descendants(recipe, named=True) if node.type == "shell_text"]
            if not commands or any(node.named_children for node in commands):
                self.snapshot.gap("make_expansion_required", "Recipe uses Make expressions", path, line(rule))
                continue
            for target in targets.named_children:
                if target.type != "word" or "%" in text(target) or text(target).startswith((".", "-")):
                    continue
                for command in commands:
                    item = Candidate(cwd, ("make", "-f", PurePosixPath(path).name, text(target)),
                                     Place("declared", path, line(command)), text(command))
                    self.items.append(item)
                    self.recipes[path, text(target)].append(item)

    def procfile(self, path: str) -> None:
        body, cwd = self.snapshot.read(path), folder(path)
        # Honcho is the Procfile reader. Its model omits locations, so ask the
        # same reader about individual records rather than adding a grammar.
        processes = parse_procfile(body).processes
        if not processes:
            return
        for at, record in enumerate(body.splitlines(), 1):
            for name, command in parse_procfile(record).processes.items():
                if processes.get(name) == command:
                    self.items.append(Candidate(cwd, ("sh", "-c", command), Place("declared", path, at),
                                                hit=Hit("start", cwd)))

    def taskfile(self, path: str) -> None:
        document = yaml_fields(yaml.compose(self.snapshot.read(path), Loader=yaml.SafeLoader))
        cwd = folder(path)
        for name, (key, raw) in yaml_fields(field_node(document, "tasks")).items():
            task = yaml_fields(raw)
            commands = field_node(task, "cmds")
            if not isinstance(commands, SequenceNode):
                continue
            location = relative(cwd, scalar(field_node(task, "dir")) or ".")
            for command in commands.value:
                source = scalar(command)
                if not source or "{{" in source or location not in self.snapshot.dirs:
                    self.snapshot.gap("task_context_required", "Task needs templates, dependencies or a directory",
                                      path, yaml_line(key))
                    continue
                item = Candidate(cwd, ("task", "--taskfile", PurePosixPath(path).name, name),
                                 Place("declared", path, yaml_line(command)), source, body_cwd=location)
                self.items.append(item)
                self.recipes[path, name].append(item)

    def dockerfile(self, path: str) -> None:
        root = parse("containerfile", self.snapshot.read(path))
        for node in descendants(root, named=True):
            if node.type in {"cmd_instruction", "entrypoint_instruction"}:
                self.snapshot.gap("image_required", "An image or a Compose service is needed to launch this instruction",
                                  path, line(node))

    def launch_config(self, path: str) -> None:
        root = one_object(parse("json", self.snapshot.read(path)))
        cwd = str(PurePosixPath(path).parent.parent)
        config = json_members(root).get("configurations")
        if config is None:
            return
        for node in config[1].named_children:
            fields = json_members(node)
            request = json_value(fields, "request")
            if request != "launch":
                continue
            program = json_value(fields, "program")
            runtime = json_value(fields, "runtimeExecutable")
            args = json_value(fields, "args") or []
            options = set(fields) & {"env", "envFile", "runtimeArgs", "preLaunchTask", "module", "cwd"}
            if isinstance(program, str):
                program = program.removeprefix("${workspaceFolder}/")
            target = relative(cwd, program) if isinstance(program, str) and "$" not in program else None
            if options or target not in self.snapshot.files or not isinstance(args, list) or not all(
                    isinstance(arg, str) and "$" not in arg for arg in args):
                self.snapshot.gap("launch_context_required", "Launch configuration needs its debugger context",
                                  path, line(node))
                continue
            if json_value(fields, "type") == "node" and runtime in (None, "node"):
                self.items.append(Candidate(cwd, ("node", program, *args), Place("declared", path, line(node)),
                                            hit=Hit("start", folder(target))))
            else:
                self.snapshot.gap("launch_context_required", "No isolated launcher for this debugger type", path,
                                  line(node))

    def workflow(self, path: str) -> None:
        doc = yaml_fields(yaml.compose(self.snapshot.read(path), Loader=yaml.SafeLoader))
        for _, job in yaml_fields(field_node(doc, "jobs")).values():
            fields = yaml_fields(job)
            steps = field_node(fields, "steps")
            if not isinstance(steps, SequenceNode):
                continue
            defaults = run_defaults(doc) | run_defaults(fields)
            for raw in steps.value:
                step = yaml_fields(raw)
                code = field_node(step, "run")
                if not isinstance(code, ScalarNode):
                    continue
                shell = scalar(field_node(step, "shell")) or defaults.get("shell")
                host = scalar(field_node(fields, "runs-on")) or ""
                shell = shell or ("bash" if host.startswith("ubuntu-") or host.startswith("macos-") else None)
                cwd = relative(".", scalar(field_node(step, "working-directory"))
                               or defaults.get("working-directory", "."))
                if shell not in {"bash", "sh"} or cwd not in self.snapshot.dirs or "${{" in code.value:
                    self.snapshot.gap("workflow_context_required", "Workflow step needs its shell or CI context",
                                      path, yaml_line(code))
                    continue
                self.items.append(Candidate(cwd, (shell, "-c", code.value), Place("declared", path, yaml_line(code)),
                                            code.value))


GLOB_FLAGS = glob.GLOBSTAR | glob.BRACE | glob.EXTGLOB | glob.FORCEUNIX


def posix_relative(path: str, cwd: str) -> str:
    return posixpath.relpath(path, cwd)


def json_value(fields: dict, key: str):
    pair = fields.get(key)
    return json.loads(text(pair[1])) if pair else None


def run_defaults(fields: dict) -> dict[str, str]:
    run = yaml_fields(field_node(yaml_fields(field_node(fields, "defaults")), "run"))
    return {key: value.value for key, (_, value) in run.items() if isinstance(value, ScalarNode)}


def published_port(ports: yaml.Node | None) -> int | None:
    if not isinstance(ports, SequenceNode):
        return None
    numbers = {number for item in ports.value if (number := published_mapping(item)) is not None}
    return next(iter(numbers)) if len(numbers) == 1 else None


def published_mapping(item: yaml.Node) -> int | None:
    if isinstance(item, MappingNode):
        fields = yaml_fields(item)
        protocol = scalar(field_node(fields, "protocol")) or "tcp"
        return port_number(scalar(field_node(fields, "published"))) if protocol == "tcp" else None
    if isinstance(item, ScalarNode):
        # Docker's own pattern parses host bindings. split_port() expands
        # ranges, which is unnecessary when we only want a fixed TCP port.
        match = PORT_SPEC.fullmatch(item.value)
        if match and match["proto"] in (None, "/tcp") and not (match["ext_end"] or match["int_end"]):
            return port_number(match["ext"])
    return None


def toml_key(node: Node) -> tuple[str, ...]:
    return tuple(next(iter(tomllib.loads(text(part) + " = 0")))
                 for part in descendants(node, named=True) if part.type in {"bare_key", "quoted_key"})


def toml_pairs(node: Node, prefix: tuple[str, ...] = ()) -> Iterator[tuple[tuple[str, ...], int]]:
    for child in node.named_children:
        parts = [part for part in child.named_children if part.type != "comment"]
        if child.type == "table":
            yield from toml_pairs(child, toml_key(parts[0]))
        elif child.type == "pair":
            key, value = parts
            name = prefix + toml_key(key)
            if value.type == "inline_table":
                yield from toml_pairs(value, name)
            else:
                yield name, line(child)
