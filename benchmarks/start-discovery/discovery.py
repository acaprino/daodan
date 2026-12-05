"""Static start discovery. The project is supplied through the two-method Project interface."""

from __future__ import annotations

import json
from collections import defaultdict, deque
from collections.abc import Iterable
from dataclasses import asdict, replace
from functools import cache
from getopt import GetoptError, gnu_getopt
from pathlib import Path, PurePosixPath

import networkx as nx
from wcmatch import glob

from model import Candidate, Gap, Hit, Module, Project, SOURCE_ORDER, folder, inside, port_number, relative
from readers import COMPOSE_NAMES, GLOB_FLAGS, MAKE_NAMES, Snapshot, Sources
from trees import Call, SyntaxUnavailable, shell_calls


RANK = {source: index for index, source in enumerate(SOURCE_ORDER)}


@cache
def dev_commands() -> tuple[tuple[str | None, ...], ...]:
    # Projection of all the upstream JSON dev.command values at the revision
    # documented in README. The same AST reader handles their shell grammar.
    data = json.loads(Path(__file__).with_name("framework-commands.json").read_text(encoding="utf-8-sig"))
    commands = []
    for command in data.values():
        try:
            calls, unresolved = shell_calls(command, ".")
        except SyntaxUnavailable:
            continue
        if len(calls) == 1 and not unresolved and None not in calls[0].words:
            commands.append(calls[0].words)
    return tuple(commands)


class Resolver:
    def __init__(self, sources: Sources, without: str | None = None):
        self.sources = sources
        self.without = without
        self.snapshot = sources.snapshot
        self.edges = nx.DiGraph()
        self.hits: dict[Candidate, set[Hit]] = defaultdict(set)
        self.pending = deque(sources.items)
        self.seen: set[Candidate] = set()

    def resolve(self) -> None:
        while self.pending:
            item = self.pending.popleft()
            if item in self.seen or item.place.source == self.without:
                continue
            self.seen.add(item)
            self.edges.add_node(item)
            if item.hit is not None:
                self.hits[item].add(item.hit)
            for service in self.sources.service_dependencies.get(item, ()):
                self.link(item, self.sources.services.get((item.place.file, service)))
            if item.script is not None:
                self.inspect(item)
        for group in nx.strongly_connected_components(self.edges):
            if len(group) > 1 or any(self.edges.has_edge(item, item) for item in group):
                for item in group:
                    self.unresolved(item, "script_cycle", "The declaration chain contains a cycle")

    def link(self, item: Candidate, target: Candidate | None) -> None:
        if target is None or target.place.source == self.without:
            self.unresolved(item, "reference_unresolved", "A command target is not uniquely available in the snapshot")
            return
        self.edges.add_edge(item, target)
        self.pending.append(target)

    def unresolved(self, item: Candidate, code: str, why: str) -> None:
        self.snapshot.gap(code, why, item.place.file, item.place.line, item.body_cwd or item.cwd)

    def inspect(self, item: Candidate) -> None:
        try:
            calls, opaque = shell_calls(item.script or "", item.body_cwd or item.cwd)
        except (SyntaxUnavailable, UnicodeError) as error:
            self.unresolved(item, "shell_unreadable", str(error))
            return
        if opaque:
            self.unresolved(item, "shell_context_required", "Shell control flow or a directory needs runtime values")
        for call in calls:
            try:
                self.call(item, call)
            except (ValueError, RecursionError) as error:
                self.unresolved(item, "reference_unresolved", str(error))

    def call(self, item: Candidate, call: Call) -> None:
        program, *args = call.words
        cwd = call.cwd
        if program in {"cross-env", "env", "exec"}:
            self.wrapped(item, call)
        elif program in {"yarn", "npm", "pnpm", "bun", "npm-run-all", "run-p", "run-s"}:
            self.package_call(item, call)
        elif program == "nodemon":
            self.monitor(item, call)
        elif program in {"sh", "bash"} or (program and program.startswith("/")
                                         and PurePosixPath(program).name in {"sh", "bash"}):
            self.shell(item, call)
        elif program in {"docker", "docker-compose"}:
            self.compose_call(item, call)
        elif program in {"make", "gmake", "task"}:
            self.task_call(item, call)
        elif program and "/" in program:
            path = relative(cwd, program)
            target = self.sources.launcher(path, cwd) if path in self.snapshot.files else None
            self.link(item, target)
        elif program and (cwd, program) in self.sources.entry_commands:
            self.link(item, self.sources.entry_commands[cwd, program])
        else:
            self.runtime(item, call)

    def wrapped(self, item: Candidate, call: Call) -> None:
        name, *args = call.words
        env = dict(call.env)
        if name != "exec":
            while args and args[0] is not None:
                key, sep, value = args[0].partition("=")
                if not sep or not key.isidentifier():
                    break
                env[key] = value
                args.pop(0)
        if args and args[0] and not args[0].startswith("-"):
            self.call(item, replace(call, words=tuple(args), env=tuple(env.items())))
        else:
            self.unresolved(item, "wrapper_context_required", "Wrapper executable or options are unresolved")

    def package_call(self, item: Candidate, call: Call) -> None:
        manager, *args = call.words
        cwd = call.cwd
        if not args:
            return
        if manager in {"npm-run-all", "run-p", "run-s"}:
            self.script_patterns(item, cwd, args)
            return
        if manager == "yarn" and args[0] == "workspace":
            target = self.sources.workspace(cwd, args[1]) if len(args) > 2 and args[1] else None
            if target:
                self.package_call(item, replace(call, cwd=target, words=(manager, *args[2:])))
            else:
                self.link(item, None)
            return
        if manager == "npm":
            self.npm_call(item, cwd, args)
            return
        if args[0] in {"run", "run-script"}:
            args.pop(0)
        if not args or args[0] is None or args[0].startswith("-"):
            self.unresolved(item, "package_context_required", "Nonliteral or unsupported package command")
            return
        program, *arguments = args
        if (target := self.sources.scripts.get((cwd, program))) is not None:
            self.link(item, target)
        elif manager == "yarn" and program in {"npm-run-all", "run-p", "run-s"}:
            self.script_patterns(item, cwd, arguments)
        elif manager == "yarn":
            self.runtime(item, replace(call, words=tuple(args)))

    def npm_call(self, item: Candidate, cwd: str, args: list[str | None]) -> None:
        control = args[:args.index("--")] if "--" in args else args
        if None in control:
            self.unresolved(item, "package_context_required", "npm command or workspace uses runtime values")
            return
        try:
            options, operands = gnu_getopt(control, "w:", ("workspace=", "workspaces", "if-present"))
        except GetoptError:
            self.unresolved(item, "package_context_required", "npm uses an unsupported command option")
            return
        if not operands or operands[0] not in {"run", "run-script", "start", "test", "restart"}:
            return
        if operands[0] in {"run", "run-script"}:
            operands.pop(0)
        if not operands:
            return
        selectors = [value for key, value in options if key in {"-w", "--workspace"}]
        flags = {key for key, _ in options}
        if selectors:
            folders = [self.sources.workspace(cwd, name) for name in selectors]
        elif "--workspaces" in flags:
            folders = list(self.sources.workspaces(cwd))
        else:
            folders = [cwd]
        for folder in folders:
            target = self.sources.scripts.get((folder, operands[0]))
            if target or "--if-present" not in flags:
                self.link(item, target)

    def script_patterns(self, item: Candidate, cwd: str, args: list[str | None]) -> None:
        # npm-run-all uses Minimatch with colon as the segment delimiter.
        # wcmatch supplies the glob engine for segment globs, with no negation.
        patterns = [p for p in args if p not in {"--parallel", "-p", "--serial", "-s", "--continue-on-error", "-c"}]
        if not patterns or any(p is None or p.startswith("-") or any(ch.isspace() for ch in p) for p in patterns):
            self.unresolved(item, "glob_context_required", "The task aggregator uses unresolved options or arguments")
            return
        package = self.sources.packages.get(cwd)
        swap = str.maketrans(":/", "/:")
        for pattern in patterns:
            matches = [name for name in package.scripts
                       if glob.globmatch(name.translate(swap), pattern.translate(swap), flags=GLOB_FLAGS)] if package else []
            if not matches:
                self.link(item, None)
            for name in matches:
                self.link(item, self.sources.scripts.get((cwd, name)))

    def shell(self, item: Candidate, call: Call) -> None:
        program = PurePosixPath(call.words[0]).name
        args = call.words[1:]
        if len(args) >= 2 and args[0] == "-c" and args[1] is not None:
            self.inline(item, call.cwd, args[1])
            return
        target = relative(call.cwd, args[0]) if args and args[0] and not args[0].startswith("-") else None
        self.link(item, self.sources.launcher(target, call.cwd, explicit_shell=program) if target in self.snapshot.files
                  else None)

    def inline(self, item: Candidate, cwd: str, script: str, *, monitored: bool = False) -> None:
        self.link(item, Candidate(cwd, (), item.place, script, publish=False,
                                  monitored=monitored or item.monitored))

    def monitor(self, item: Candidate, call: Call) -> None:
        args = call.words[1:]
        if "--exec" in args:
            index = args.index("--exec")
            if index + 1 < len(args) and args[index + 1] is not None:
                self.inline(item, call.cwd, args[index + 1], monitored=True)
            return
        self.runtime(item, replace(call, words=("node", *args)), monitored=True)

    def compose_call(self, item: Candidate, call: Call) -> None:
        program, *args = call.words
        if program == "docker":
            if not args or args.pop(0) != "compose":
                return
        file = None
        if len(args) >= 2 and args[0] in {"-f", "--file"} and args[1] is not None:
            file = relative(call.cwd, args[1])
            args = args[2:]
        if not args or args.pop(0) != "up":
            return
        if any(arg is None or (arg.startswith("-") and arg not in {"-d", "--detach"}) for arg in args):
            self.unresolved(item, "compose_model_required", "Compose options require a resolved model")
            return
        chosen = [arg for arg in args if arg not in {"-d", "--detach"}]
        if file is None:
            file = self.default_compose(call.cwd)
        if file is None:
            self.link(item, None)
            return
        chosen = chosen or self.sources.automatic_services.get(file, ())
        if not chosen:
            self.link(item, None)
        for service in chosen:
            self.link(item, self.sources.services.get((file, service)))

    def default_compose(self, cwd: str) -> str | None:
        path = PurePosixPath(cwd)
        for root in (path, *path.parents):
            directory = str(root)
            if any(relative(directory, name + extension) in self.snapshot.files
                   for name in ("compose.override", "docker-compose.override") for extension in (".yaml", ".yml")):
                return None
            for name in COMPOSE_NAMES:
                target = relative(directory, name)
                if target in self.snapshot.files:
                    return target
        return None

    def task_call(self, item: Candidate, call: Call) -> None:
        program, *args = call.words
        cwd = call.cwd
        file = None
        if len(args) >= 2 and args[0] in {"-f", "--file", "--taskfile"} and args[1] is not None:
            file = relative(cwd, args[1])
            args = args[2:]
        elif program != "task":
            file = next((path for name in MAKE_NAMES if (path := relative(cwd, name)) in self.snapshot.files), None)
        else:
            names = ("Taskfile.yaml", "Taskfile.yml", "taskfile.yaml", "taskfile.yml")
            file = next((path for name in names if (path := relative(cwd, name)) in self.snapshot.files), None)
        for name in args:
            if name is None or name.startswith("-"):
                continue
            matches = self.sources.recipes.get((file, name), ())
            for target in matches:
                self.link(item, target)

    def runtime(self, item: Candidate, call: Call, *, monitored: bool = False) -> None:
        program, *args = call.words
        cwd, port = call.cwd, literal_port(call)
        if program == "node" and args and args[0] == "--test":
            self.hits[item].add(Hit("test", cwd))
        elif program == "pytest" or (program == "python" and args[:2] in (["-m", "unittest"], ["-m", "pytest"])):
            self.hits[item].add(Hit("test", cwd))
        elif program == "electron" and args:
            self.electron(item, call, port)
        elif program in {"node", "python", "python3"} and args and args[0] and not args[0].startswith("-"):
            target = relative(cwd, args[0])
            if target in self.snapshot.files:
                self.hits[item].add(Hit("start", folder(target), port))
            elif target and PurePosixPath(target).suffix:
                self.unresolved(item, "entry_file_missing", "The declared interpreter entry file is missing or needs a build")
                if monitored or item.monitored:
                    self.hits[item].add(Hit("start", folder(target), port))
        elif any(matches_dev(call.words, signature) for signature in dev_commands()):
            self.hits[item].add(Hit("start", cwd, port))

    def electron(self, item: Candidate, call: Call, port: int | None):
        target = relative(call.cwd, call.words[1]) if call.words[1] else None
        package = self.sources.packages.get(target)
        main = package.document.get("main") if package else None
        if self.without != "declared" and isinstance(main, str) and main and relative(target, main) is not None:
            self.hits[item].add(Hit("start", target, port, "desktop"))
            if relative(target, main) not in self.snapshot.files:
                self.unresolved(item, "entry_file_missing", "Electron package main must be supplied or built")


def matches_dev(argv: tuple[str | None, ...], signature: tuple[str | None, ...]) -> bool:
    rest = argv[len(signature):]
    return argv[:len(signature)] == signature and (not rest or bool(rest[0] and rest[0].startswith("-"))) and not (
        {"--help", "-h", "--version", "-v"} & set(rest))


def literal_port(call: Call) -> int | None:
    numbers = {port_number(dict(call.env).get("PORT"))}
    for index, arg in enumerate(call.words[1:], 1):
        if arg == "--port" and index + 1 < len(call.words):
            numbers.add(port_number(call.words[index + 1]))
        elif arg and arg.startswith("--port="):
            numbers.add(port_number(arg.partition("=")[2]))
    numbers.discard(None)
    return next(iter(numbers)) if len(numbers) == 1 else None


def owners(hit: Hit, modules: tuple[str, ...]) -> set[str]:
    if hit.folder is None:
        return set()
    eligible = [path for path in modules if inside(path, hit.folder) and (not hit.exact_folder or path == hit.folder)]
    return {max(eligible, key=len)} if eligible else set()


def record(items: list[Candidate], resolver: Resolver, folders: tuple[str, ...]) -> dict | None:
    pair = items[0]
    reached = set(items)
    for item in items:
        reached.update(nx.descendants(resolver.edges, item))
    hits = {hit for entry in reached for hit in resolver.hits[entry]}
    if not hits:
        return None
    kind = "test" if any(hit.kind == "test" for hit in hits) else "start"
    selected = {hit for hit in hits if hit.kind == kind}
    modules = sorted({owner for hit in selected for owner in owners(hit, folders)})
    terminals = {item for item in reached if resolver.hits[item] & selected}
    supporting = set(terminals)
    for terminal in terminals:
        supporting.update(nx.ancestors(resolver.edges, terminal) & reached)
    key = lambda at: (RANK[at.source], at.file, at.line)
    origins = {item.place for item in items}
    origin = min(origins, key=key)
    locations = [origin, *sorted((origins | {item.place for item in supporting}) - {origin}, key=key)]
    rank = RANK[origin.source]
    row = {"cwd": pair.cwd, "argv": pair.argv, "kind": kind, "modules": modules,
           "status": "proposed" if rank >= RANK["entry_point"] else "candidate",
           "provenance": [asdict(place) for place in locations]}
    for field in ("port", "surface"):
        written = {value for hit in selected if (value := getattr(hit, field)) is not None}
        if len(written) == 1:
            row[field] = next(iter(written))
    return row


def discover(project: Project, modules: Iterable[Module] = (), *, without: str | None = None) -> bytes:
    snapshot = Snapshot(project, tuple(modules))
    sources = Sources(snapshot)
    sources.collect()
    resolver = Resolver(sources, without)
    resolver.resolve()
    folders = tuple(sorted(sources.contexts | {fact.folder for fact in snapshot.facts}))
    by_command: dict[tuple[str, tuple[str, ...]], list[Candidate]] = defaultdict(list)
    for item in resolver.seen:
        if item.publish:
            by_command[item.cwd, item.argv].append(item)
    commands = [row for items in by_command.values() if (row := record(items, resolver, folders)) is not None]
    commands.sort(key=lambda row: (RANK[row["provenance"][0]["source"]], row["cwd"], row["argv"]))
    covered = {module for row in commands if row["kind"] == "start" for module in row["modules"]}
    for fact in snapshot.facts:
        if not fact.runnable or fact.folder in covered:
            continue
        related = [gap for gap in snapshot.gaps if gap.file and inside(fact.folder, gap.file)]
        where = min(related, key=lambda gap: (gap.file, gap.line or 0, gap.code, gap.why), default=None)
        snapshot.gaps.add(Gap("no_start", where.why if where else "No supported static start evidence",
                              where.file if where else min(fact.manifests, default=None),
                              where.line if where else None, fact.folder))
    gaps = [{key: value for key, value in asdict(gap).items() if value is not None} for gap in snapshot.gaps]
    gaps.sort(key=canonical)
    return canonical({"commands": commands, "gaps": gaps}).encode() + b"\n"


def canonical(value: object) -> str:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
