"""Dev Container configurations (`devcontainer.json`), read as files.

Format: JSON with comments and trailing commas (https://containers.dev/implementors/json_reference/), at the three
places the specification gives: `.devcontainer/devcontainer.json`, `.devcontainer.json` and
`.devcontainer/<folder>/devcontainer.json`.

Evaluated official tool: `devcontainer read-configuration` of `@devcontainers/cli`. It asks for the workspace and the
Docker CLI, looks for a running container, downloads the Features to merge them, and gives values without their lines.
It stays off the host, where the specification itself runs `initializeCommand`: a configuration is project code. No
command of the file is run here either.

What each lifecycle command is:
- `initializeCommand` runs on the developer's machine: a command node that says so, never a start;
- `onCreateCommand`, `updateContentCommand` and `postCreateCommand` prepare the container once: command nodes, each
  after the one before it (`needs`), never a start. They are no `prepares`, whose contract is a literal installation
  of system packages (`preparation.system_packages`);
- `postStartCommand` and `postAttachCommand` run at each start and attach: a command node, and a `starts` entry
  (`mode` `dev`) for the command that serves the application (`_serving`).

A string is a shell's text (tree-sitter bash), a list is the program's arguments as they are, and an object names
commands that run in parallel, one node each.

`port` is the one the command states. `forwardPorts`, `appPort` and `portsAttributes` make no start. They give a start
its port only when the command states none, the file declares one port in all, it has one start and it runs in one
container: with a Compose file the port can be another service's (`_only_port`).

shortcut: a server behind a shell script, `make` or `node server.js` stays a node, as a launch script does
(`docs/adr/2026-12-18-take-programmatic-commands-from-four-sources.md`). A package script named `dev`, `serve` or
`start` is a start (`_script`). A server whose command holds an unresolved `${localEnv:…}`, or that a nested shell
or its own option (`symfony serve -d`) leaves in the background, is a gap. Read further when a tool states what a
program does.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import posixpath
from pathlib import PurePosixPath
import shlex

from daodan.core.analysis_services import FactContext, FactResult
from daodan.core.build_units import jsonc, parse_error
from daodan.core.paths import in_dev_container, inside, is_dev_container_config, is_template_path
from daodan.core.premap import composer_scripts, npm_lock, npm_start, npm_wrappers, procfile, shell

NAME, VERSION, RANK = "devcontainer", "daodan/premap/v5", "reader"
FILE, HIDDEN = "devcontainer.json", ".devcontainer.json"
# The three places of `is_dev_container_config`.
PROJECT_FILES = {"devcontainers": (HIDDEN, f".devcontainer/{FILE}",
                                   r"/(?:^|/)\.devcontainer/[^/]+/devcontainer\.json$/")}
FEATURE = "devcontainer-feature"  # the ecosystem of a Feature, an OCI artifact and no image (`core.ecosystems`)
SETUP = ("onCreateCommand", "updateContentCommand", "postCreateCommand")
RUNNING = ("postStartCommand", "postAttachCommand")
HOST = "initializeCommand"
ON_HOST = "Runs on the developer's machine before the container exists. Daodan never runs it."
# The variables the specification replaces in the text, before any shell reads it («Variables in devcontainer.json»).
SUBSTITUTIONS = frozenset({
    "localEnv", "env", "containerEnv", "localWorkspaceFolder", "containerWorkspaceFolder",
    "localWorkspaceFolderBasename", "containerWorkspaceFolderBasename", "devcontainerId",
})
CONTEXT = ("image", "build", "dockerFile", "context", "dockerComposeFile", "service", "runServices", "workspaceFolder",
           "workspaceMount", "features", "forwardPorts", "appPort", "portsAttributes", "containerEnv", "remoteEnv")
WORKSPACES = "/workspaces/"  # where the specification mounts the checkout, `/workspaces/<its name>`
REMEDY = ("Write each lifecycle command of devcontainer.json as a string, a list of strings or an object of them, "
          "with valid shell quoting.")

# Which programs serve an application, from their own documentation. No tool says it of a command without running it.
# A program that is in none of these tables serves nothing here.
SERVERS = frozenset({
    "gunicorn", "uvicorn", "hypercorn", "daphne", "granian", "uwsgi", "waitress-serve", "http.server",
    "puma", "unicorn", "rackup", "webpack-dev-server", "http-server", "live-server", "json-server", "serve",
})
SERVES_UNLESS = {"vite": {"build", "optimize"}, "parcel": {"build", "watch"}}  # they serve with no subcommand
SERVE_COMMANDS = {
    "next": {"dev", "start"}, "nuxt": {"dev", "start", "preview"}, "nuxi": {"dev", "start", "preview"},
    "astro": {"dev", "preview"}, "ng": {"serve"}, "vue-cli-service": {"serve"}, "react-scripts": {"start"},
    "react-router": {"dev"}, "remix": {"dev"}, "gatsby": {"develop", "serve"}, "webpack": {"serve"},
    "docusaurus": {"start", "serve"}, "nest": {"start"}, "wrangler": {"dev"},
    "manage.py": {"runserver"}, "django-admin": {"runserver"}, "flask": {"run"}, "fastapi": {"dev", "run"},
    "streamlit": {"run"}, "mkdocs": {"serve"}, "jupyter": {"lab", "notebook", "server"},
    "rails": {"server", "s"}, "jekyll": {"serve", "s"}, "hugo": {"server", "serve"}, "mix": {"phx.server"},
    "artisan": {"serve"}, "symfony": {"serve", "server:start", "local:server:start"},
}
# The options by which a server states its port or address, beside the usual ones (`procfile._command_port`).
PORT_OPTIONS = {
    "streamlit": {"--server.port"}, "mkdocs": {"-a", "--dev-addr"}, "serve": {"-l", "--listen"},
    "puma": {"-b", "--bind"}, "unicorn": {"-l", "--listen"}, "jekyll": {"-P"},
}
HTTP_SERVER_VALUED = frozenset({"-b", "--bind", "-d", "--directory", "-p", "--protocol"})  # of Python's `http.server`
DAEMONS = {  # the options by which a server leaves the terminal, so that its command ends at once
    "symfony": {"-d", "--daemon"}, "gunicorn": {"-D", "--daemon"}, "unicorn": {"-D", "--daemonize"},
    "rails": {"-d", "--daemon"}, "jekyll": {"-B", "--detach"}, "uwsgi": {"-d", "--daemonize"},
}
VALUED = frozenset({"--app", "-A", "--env-file", "-e", "--config", "-c"})  # options that stand before a subcommand
# Programs that only build or watch assets, whatever the name of the script that runs them.
ASSETS = frozenset({"webpack", "rollup", "esbuild", "tailwindcss", "postcss", "sass", "tsup", "vite", "parcel"})
MANAGERS = frozenset({"npm", "pnpm", "yarn", "bun"})
DEPTH = 4


@dataclass(frozen=True)
class Task:
    """One command of a lifecycle property: `name` the property's, with the parallel command's after a dot."""

    hook: str
    name: str
    line: int
    command: str | list[str]


def base(rel: str) -> str:
    """The folder a configuration is for: the one that holds `.devcontainer` or `.devcontainer.json`."""
    folder = PurePosixPath(rel).parent
    while in_dev_container(f"{folder}/{FILE}"):
        folder = folder.parent
    return folder.as_posix()


def parse(text: str) -> tuple[dict, dict[tuple[str, ...], int]]:
    """The configuration's values, and the line of each property and of each entry of an object property, by its key
    path. `ValueError` for a text that is no JSON with comments. The parser gives no line, the JavaScript grammar does:
    it reads what the format adds to JSON (`build_units.jsonc`)."""
    from daodan.core.premap import command_nodes

    text = text.removeprefix("\ufeff")
    data = jsonc(text)
    json.dumps(data, ensure_ascii=False).encode("utf-8")  # a lone surrogate (`\ud800`) is no text a record can hold
    root, said, _ = command_nodes._tree("javascript", f"({text}\n)")
    top = root
    while top is not None and top.type != "object":
        top = next((part for part in top.named_children if part.type != "comment"), None)
    lines: dict[tuple[str, ...], int] = {}
    for key, value, line in command_nodes._pairs(top, said):
        lines[(key,)] = line
        for inner, _, at in command_nodes._pairs(value, said):
            lines[(key, inner)] = at
    return data, lines


def _substitutions(text: str) -> tuple[str, list[str]]:
    """`text` with each variable of the specification as a plain word, and those variables as written. The official
    tool replaces them in the text by their `${` and `}`, and so does this: no grammar has them."""
    first, *rest = text.split("${")
    kept, found = [first], []
    for piece in rest:
        name, closed, after = piece.partition("}")
        if closed and name.partition(":")[0] in SUBSTITUTIONS:
            found.append(f"${{{name}}}")
            kept.append("_" + after)
        else:
            kept.append("${" + piece)
    return "".join(kept), list(dict.fromkeys(found))


def tasks(data: dict, lines: dict) -> tuple[list[Task], list[tuple[int, str]]]:
    """The lifecycle commands in the order the specification runs them, and `(line, cause)` of each that is none. The
    value of a credential that a command sets is left to the person, as in a Procfile (`procfile._private`)."""
    found, errors = [], []
    for hook in (HOST, *SETUP, *RUNNING):
        value = data.get(hook)
        named = value.items() if isinstance(value, dict) else [(None, value)]
        for key, command in named:
            line = lines.get((hook, key)) or lines.get((hook,)) or 1
            name = f"{hook}.{key}" if key else hook
            if command is None or command == [] or (isinstance(command, str) and not command.strip()):
                continue
            if isinstance(command, str) or (isinstance(command, list) and all(isinstance(word, str) for word in command)
                                            and command[0].strip()):
                given = said = command if isinstance(command, str) else shlex.join(command)
                for one in _substitutions(said)[1]:
                    if one.count(":") < 2:  # `${localEnv:NAME}` is no value, and a default after the name is one
                        given = given.replace(one, "")
                if procfile._private(given) != given:
                    # A list too is a shell's text then: no program reads `$NAME` in an argument.
                    command = procfile._private(said)
                found.append(Task(hook, name, line, command))
            else:
                errors.append((line, f"`{name}` is neither a string nor a list of strings"))
    return found, errors


def _context(data: dict, lines: dict) -> list[tuple[int, str]]:
    """What the container is made of, a line for each: an environment by its names alone, as Compose's."""
    said = []
    for key in CONTEXT:
        value = data.get(key)
        if not value:
            continue
        line = lines.get((key,), 1)
        if key in ("containerEnv", "remoteEnv") and isinstance(value, dict):
            said.append((line, f"{key}: {' '.join(value)}"))
        elif key == "features" and isinstance(value, dict):
            said += [(lines.get((key, name), line), f"{key}: {name} {json.dumps(options, ensure_ascii=False)}")
                     for name, options in value.items()]
        else:
            if key == "build" and isinstance(value, dict) and isinstance(value.get("args"), dict):
                value = {**value, "args": list(value["args"])}
            said.append((line, f"{key}: {value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)}"))
    return said


def nodes_of(file: str, text: str) -> tuple[list[dict], list[str]]:
    """The `command_nodes` of a configuration: the container the official tool brings up, then one node per lifecycle
    command, which needs those of the property before it. `initializeCommand` is outside that chain."""
    from daodan.core.premap import command_nodes

    data, lines = parse(text)
    found, errors = tasks(data, lines)
    gaps = [f"line {line}: {cause}" for line, cause in errors]
    nodes = []
    if made := _context(data, lines):
        beside = posixpath.relpath(file, base(file))
        profile = [] if beside in (HIDDEN, f".devcontainer/{FILE}") else ["--config", beside]
        nodes.append(command_nodes._node(
            file, made[0][0], "devcontainer", ["devcontainer", "up", "--workspace-folder", ".", *profile], made,
            # by name: the default of `${localEnv:TOKEN:<default>}` is a value, and this node has none
            opens=["${" + ":".join(one[2:-1].split(":")[:2]) + "}"
                   for one in _substitutions(json.dumps({key: data.get(key) for key in CONTEXT}))[1]]))
    before: list[str] = []
    root, folder = base(file), _workspace(base(file), data)
    folder = posixpath.relpath(folder, root) if folder != root and inside(folder, root) else None
    for hook in (HOST, *SETUP, *RUNNING):
        names = []
        for task in (task for task in found if task.hook == hook):
            if isinstance(task.command, list):
                call, said = task.command, shlex.join(task.command)
                opens = _substitutions(json.dumps(task.command))[1]
            else:
                said = task.command
                masked, opens = _substitutions(said)
                status, read = procfile._analyze_command(masked)
                if status != "ok":
                    gaps.append(f"line {task.line}: `{task.name}`: {read}")
                    continue
                call = ["sh", "-c", said] if opens else read[1]
                opens = [*opens, *read[3]]
            more = {"description": ON_HOST} if hook == HOST else {"dir": folder} if folder else {}
            nodes.append(command_nodes._node(file, task.line, task.name, call,
                                             [(task.line, row) for row in said.splitlines()],
                                             needs=() if hook == HOST else before, opens=opens, **more))
            names.append(task.name)
        if hook != HOST and names:
            before = names
    return nodes, gaps


def _workspace(held: str, data: dict) -> str:
    """The folder of the checkout a literal `workspaceFolder` names, for a configuration of the folder `held`: below
    the target of a `workspaceMount` whose source is `held` or a folder in it, else below `/workspaces/<name>`, where
    the tool mounts the whole Git checkout (`held` alone where `<name>` is its own). `held` for a path that is computed
    or outside the checkout."""
    target, mount = data.get("workspaceFolder"), data.get("workspaceMount")
    if not isinstance(target, str):
        return held
    own = posixpath.basename(held) if held != "." else "_"
    for name in ("${localWorkspaceFolderBasename}", "${containerWorkspaceFolderBasename}"):
        target = target.replace(name, own)
    if isinstance(mount, str):
        fields = dict(part.partition("=")[::2] for part in mount.split(","))
        source = fields.get("source", fields.get("src", ""))
        root = fields.get("target", fields.get("destination", fields.get("dst", "")))
        root = root.replace("${localWorkspaceFolderBasename}", own).rstrip("/")
        opened, _, below = source.partition("/")
        if opened != "${localWorkspaceFolder}":
            return held
        start = f"{held}/{below}"
    else:
        name = target.removeprefix(WORKSPACES).partition("/")[0]
        if not target.startswith(WORKSPACES) or not name:
            return held
        root, start = WORKSPACES + name, held if name == own else "."
    if not root or not inside(target, root) or "$" in target + start:
        return held
    folder = posixpath.normpath(f"{start}/{target[len(root):]}")
    return held if folder == ".." or folder.startswith("../") else folder


def _root(rel: str, data: dict, directories) -> str:
    """The folder the commands run in: `_workspace` where the snapshot holds it, else the configuration's folder."""
    folder = _workspace(base(rel), data)
    return folder if folder == "." or folder in directories else base(rel)


def _serves(name: str, arguments: list[str]) -> bool:
    if name in SERVERS:
        return True
    command = next((word for before, word in zip(["", *arguments], arguments)
                    if not word.startswith("-") and before not in VALUED), None)
    if name in SERVES_UNLESS:
        return command not in SERVES_UNLESS[name]
    return command in SERVE_COMMANDS.get(name, ())


def _program(words: list[str]) -> list[str]:
    """The program an interpreter runs, or `words`: `python -m flask run` is `flask run`, `php artisan serve` is
    `artisan serve`, and PHP's own server is `serve`."""
    name = PurePosixPath(words[0]).name
    if name.partition(".")[0] in ("python", "python3"):
        at = 1
        while at < len(words) and words[at].startswith("-") and words[at] != "-m":
            if words[at] == "-c":
                return []
            at += 2 if words[at] in ("-X", "-W") else 1
        return words[at + 1:] if words[at:at + 1] == ["-m"] else words[at:]
    if name == "symfony" and words[1:2] in (["console"], ["php"]):
        return _program(words[1:])
    is_php, flags, script = composer_scripts._unwrap_php(words)
    if is_php:
        return ["serve"] if composer_scripts._php_has_builtin_server(flags) else script
    return words


def _serving(words: list[str], folder: str | None, context: FactContext, depth: int = 0) -> list[tuple]:
    """The commands `(variables, program, arguments)` by which `words` serves an application, run in `folder` (None
    where a computed `cd` hides it); none where it serves nothing. A script of `package.json` or `composer.json` is
    followed to the commands it runs."""
    words = procfile._unwrap_server_words(words)
    words = _program(words) if words else words
    if not words or depth > DEPTH or {"--help", "--version"} & set(words[1:]):
        return []
    name, arguments = PurePosixPath(words[0]).name, list(words[1:])
    if name in MANAGERS:
        return _script(words, folder, context, depth)
    if name in composer_scripts.COMPOSER_PROGRAMS:
        def text(rel: str) -> str | None:
            return context.inventory.text(rel) if rel in context.inventory.headers else None

        return [one for cwd, _, said in (composer_scripts.expand(words, folder, text) if folder else ())
                for _, inner in shell.commands(said) or ()
                for one in _serving(inner, cwd, context, depth + 1)]
    if (parallel := npm_wrappers.parse_concurrently(words, ())) is not None:
        return [one for item in parallel if item["kind"] == "command"
                for _, inner in shell.commands(item["command"]) or ()
                for one in _serving(inner, folder, context, depth + 1)]
    return [({}, name, arguments)] if _serves(name, arguments) else []


def _elsewhere(words: list[str]) -> list[str] | None:
    """`words` without the package manager's selectors of other packages (`npm run dev -w web`, `pnpm --filter web dev`,
    `yarn workspace web dev`); None without one. npm reads its options after the script's name too."""
    tool, rest = PurePosixPath(words[0]).name, list(words[1:])
    if tool == "yarn" and rest[:1] == ["workspace"]:
        return [words[0], *rest[2:]]
    kept, found = [words[0]], False
    while rest and rest[0] != "--" and (tool == "npm" or kept[1:] in ([], ["run"])):
        word = rest.pop(0)
        if word in ("-r", "--recursive", "-ws", "--workspaces") or (tool == "pnpm" and word == "-w"):
            found = True
        elif word in npm_wrappers.PM_WORKSPACE_FLAGS:
            found = True
            rest[:1] = []
        elif word.startswith(npm_wrappers.PM_WORKSPACE_PREFIXES):
            found = True
        elif not word.startswith("-") or tool == "npm":
            kept.append(word)
    return [*kept, *rest] if found else None


def _script(words: list[str], folder: str | None, context: FactContext, depth: int) -> list[tuple]:
    """`_serving` of a script of `package.json`. One named `dev`, `serve` or `start` also starts a program these tables
    do not know (`nodemon server.js`), never a checker, a test runner or an asset builder."""
    names = composer_scripts.START_SCRIPTS  # not at import: that module and this one import each other
    selected = _elsewhere(words)
    manifest = npm_lock.manifests(context).get(folder) if folder and not selected else None
    scripts = names  # another package's, or of one the snapshot does not hold: only the script's name says it starts
    if manifest is not None:
        scripts = manifest["scripts"] if isinstance(manifest.get("scripts"), dict) else {}
    said = selected or words
    tool = PurePosixPath(said[0]).name
    if tool == "bun" and said[1:2] and said[1] in names:
        said = [said[0], "run", *said[1:]]  # `bun dev`
    target, rest = npm_wrappers.dispatched(said, scripts)
    if target not in scripts:  # yarn, pnpm and `bun run` start a dependency's program by its name
        program = [target, *rest] if target and tool in ("yarn", "bun") else said[1:] if (
            target is None and tool in ("yarn", "pnpm")) else []
        return _serving(program, None if selected else folder, context, depth + 1) if program else []
    if manifest is None:
        return [({}, words[0], words[1:])]
    wireit = manifest.get("wireit")
    rel = posixpath.normpath(posixpath.join(folder, "package.json"))
    wireit = wireit if isinstance(wireit, dict) else None
    commands = npm_start._expanded_commands(target, rel, scripts, wireit, []) or []
    if any(name in shell.FOLDER_CHANGERS for _, name, _ in commands):  # its commands run in another package's folder
        serving = [one for found in _servers(str(scripts[target]), folder, context, depth + 1) for one in found[2]]
    else:
        serving = [(assigned, *one[1:]) for assigned, name, arguments in commands
                   for one in _serving([name, *arguments], folder, context, depth + 1)]
    if serving or target not in names:
        return serving
    known = {*ASSETS, *SERVES_UNLESS, *SERVE_COMMANDS, *MANAGERS, *composer_scripts.SHELL_UTILITIES}
    return [one for one in commands if one[1] not in known and npm_start._is_start(one[1], one[2])]


def _number(value) -> int | None:
    """A port as the specification writes it: a number, or a text whose last part is one (`localhost:3000`,
    `8080:80`, Docker's `host:container`)."""
    if isinstance(value, str):
        return procfile._port_number(value.rpartition(":")[2])
    return value if type(value) is int and 0 < value < 65536 else None


def _only_port(data: dict) -> int | None:
    """The one port the file declares in `forwardPorts` and `appPort`, or in `portsAttributes` where it has neither.
    None with several, whose owner the file does not say (`[8000, 5432]`), and with a Compose file, whose services
    share the list. `<host>:<port>` names another container's port unless the host is this one."""
    forwarded, published, labelled = (data.get(key) for key in ("forwardPorts", "appPort", "portsAttributes"))
    if data.get("dockerComposeFile"):
        return None
    if forwarded or published:
        stated = [port for port in (forwarded if isinstance(forwarded, list) else ())
                  if not isinstance(port, str) or port.partition(":")[0] in ("localhost", "127.0.0.1", port)]
        stated += published if isinstance(published, list) else [published]
    else:
        stated = list(labelled) if isinstance(labelled, dict) else []
        if any(_number(key) is None for key in stated):  # a range or an expression can match any port
            return None
    ports = {port for port in map(_number, stated) if port is not None}
    return ports.pop() if len(ports) == 1 else None


def _literal_port(data: dict) -> str | None:
    """`PORT` as the container's commands see it: `remoteEnv` comes after `containerEnv`, and its null unsets."""
    value = None
    for key in ("containerEnv", "remoteEnv"):
        held = data.get(key)
        if isinstance(held, dict) and "PORT" in held:
            value = held["PORT"]
    return value if isinstance(value, str) and procfile._port_number(value) else None


def _own_port(name: str, arguments: list[str]) -> tuple[bool, int | None]:
    """Whether a server states its port in its own form (`PORT_OPTIONS`), and the port where it is literal."""
    for index, word in enumerate(arguments):
        option, joined, value = word.partition("=")
        if option in PORT_OPTIONS.get(name, ()):
            value = value if joined else "".join(arguments[index + 1:index + 2])
            return True, procfile._host_port(value.rpartition("://")[2], allow_bare=True)
    if name == "http.server":  # `python -m http.server --directory site 8000`
        for before, word in zip(["", *arguments], arguments):
            if not word.startswith("-") and before not in HTTP_SERVER_VALUED:
                return True, procfile._port_number(word)
    return False, None


def _servers(text: str, folder: str, context: FactContext, depth: int = 0) -> list[tuple[str, list[str], list[tuple]]]:
    """Each command of a shell text started in `folder` that serves an application: how it is left in the background
    (`shell.place`), its words with its own `PORT`, and `_serving` of it."""
    found: list[tuple] = []

    def look(words: list[str], variables: dict[str, str], where: str | None, background: str) -> bool:
        if serving := _serving(words, where, context, depth):
            found.append((background, [*words, variables.get("PORT", "")], serving))
        return False  # on to the next one

    procfile._analyze_command(text, serves=look, place=(folder, ""))
    return found


def _start(task: Task, root: str, port: str | None, context: FactContext):
    """`(entry, None, open port)` for a task that serves an application, `(None, (cause, remedy), …)` for one whose
    server Daodan cannot start as written, None for one that serves nothing. The third says that the command states a
    port only its shell or its program knows."""
    said = task.command if isinstance(task.command, str) else shlex.join(task.command)
    masked, opens = _substitutions(said)
    found = _servers(masked, root, context)
    if not found:
        return None
    if opens:
        return None, (f"`{task.name}` starts a server with {', '.join(opens)}, which only the Dev Container tool "
                      "replaces", "Write literal values in the command, or state the start to Daodan."), True
    background, said_words, serving = next((one for one in found if one[0] != "inner"), found[0])
    if background == "inner" or any(DAEMONS.get(name, set()) & set(arguments) for _, name, arguments in serving):
        return None, (f"`{task.name}` leaves its server in the background, and the command itself ends at once",
                      "Write the server as the command itself, in the foreground."), True

    def serves(words: list[str], _variables: dict[str, str], folder: str | None, left: str) -> bool:
        return left != "inner" and bool(_serving(words, folder, context))

    _, read = procfile._analyze_command(masked, serves=serves, place=(root, ""))
    runner, argv, stated, variables = read
    if isinstance(task.command, list):
        argv = list(task.command)
    elif background:  # its shell would end, and the server with it
        argv = [*argv[:-1], argv[-1].rstrip() + (" wait" if argv[-1].rstrip().endswith("&") else "\nwait")]
    if port and "PORT" in variables:
        _, (_, _, stated, _) = procfile._analyze_command(masked, serves=serves, env={"PORT": port}, place=(root, ""))
        argv = ["env", f"PORT={port}", *argv]
    unknown = any("$" in word or "`" in word for word in (
        *said_words, *(word for _, _, arguments in serving for word in arguments)))
    if stated is None and not unknown:
        own, stated = _own_port(*serving[0][1:])
        stated = stated or npm_start._port(serving)
        unknown = own and stated is None
    entry = {"root": root, "mode": "dev", "runner": runner, "argv": argv, "port": stated, "needs_build": False}
    return entry, None, unknown or len(found) > 1 or len(serving) > 1  # of two servers, whose is the declared port?


def build_args(context: FactContext) -> dict[str, dict[str, str]]:
    """The literal `build.args` with which the configurations build each Dockerfile of a `.devcontainer` folder."""
    found = {}
    for rel in sorted(context.inventory.files):
        if not is_dev_container_config(rel) or is_template_path(rel):
            continue
        try:
            data, _ = parse(context.inventory.text(rel))
        except (ValueError, LookupError, RecursionError):  # `run` states it
            continue
        build = data.get("build") if isinstance(data.get("build"), dict) else {}
        name, given = build.get("dockerfile") or data.get("dockerFile"), build.get("args")
        if isinstance(name, str) and isinstance(given, dict):
            path = posixpath.normpath(posixpath.join(posixpath.dirname(rel), name))
            if in_dev_container(path):
                found.setdefault(path, {key: value for key, value in given.items()
                                        if isinstance(value, str) and not _substitutions(value)[1]})
    return found


def _packages(rel: str, data: dict, lines: dict) -> list[dict]:
    """The base image and the published Features. A Feature of the project (`./…`) or of an archive's address is no
    dependency of a registry."""
    from daodan.core.premap.module_graph import declared_image

    image, features = data.get("image"), data.get("features")
    found = []
    if isinstance(image, str) and (name := declared_image(image)):
        found.append({"ecosystem": "docker", "name": name, "declared_in": f"{rel}#L{lines.get(('image',), 1)}"})
    for written in features if isinstance(features, dict) else ():
        if written.startswith((".", "/")) or "://" in written or "$" in written or "/" not in written:
            continue
        path, _, leaf = written.rpartition("/")
        named, _, digest = leaf.partition("@")
        named, _, tag = named.partition(":")
        found.append({"ecosystem": FEATURE, "name": f"{path}/{named}",
                      "declared_in": f"{rel}#L{lines.get(('features', written), 1)}",
                      **({"version": digest or tag} if digest or tag else {})})
    return found


def _runtimes(rel: str, data: dict) -> list[dict]:
    """The languages that the base image and the official Features install."""
    from daodan.core.premap.mercury_manifests import feature_toolchain, image_toolchain

    features = data.get("features")
    found = [image_toolchain(data.get("image"), rel), *(
        feature_toolchain(name, options, rel)
        for name, options in (features.items() if isinstance(features, dict) else ()))]
    return [tool for tool in found if tool]


def run(context: FactContext) -> FactResult | None:
    """The `starts`, `packages` and `toolchains` of every Dev Container configuration of the snapshot."""
    configs = sorted(rel for rel in context.inventory.headers
                     if is_dev_container_config(rel) and not is_template_path(rel) and not procfile._is_vendored(rel, context))
    if not configs:
        return None
    starts, packages, tools, gaps = [], [], [], []

    def partial(rel: str, line: int, cause: str, remedy: str = REMEDY) -> None:
        gaps.append({"kind": "manifest_partial", "path": rel, "cause": cause, "detail": f"{rel}:{line}: {cause}.",
                     "remedy": remedy})

    for rel in configs:
        text = context.inventory.text(rel)
        try:
            data, lines = parse(text)
        except (ValueError, LookupError, RecursionError) as error:
            gaps.append({"kind": "manifest_unreadable", "path": rel,
                         "detail": f"Cannot read {rel} as JSON with comments: {parse_error(error)}",
                         "remedy": "Correct the syntax of devcontainer.json and scan again."})
            continue
        packages += _packages(rel, data, lines)
        tools += _runtimes(rel, data)
        found, errors = tasks(data, lines)
        for line, cause in errors:
            partial(rel, line, cause)
        root, port = _root(rel, data, context.inventory.directories), _literal_port(data)
        own: dict[int, dict] = {}
        servers, free = 0, []
        for task in found:
            if isinstance(task.command, str):
                status, cause = procfile._analyze_command(_substitutions(task.command)[0])
                if status == "unavailable":
                    gaps.append({"kind": "shell_grammar_unavailable", "path": rel, "cause": cause,
                                 "detail": f"Cannot parse shell commands in {rel}.",
                                 "remedy": "Restore the bundled Bash grammar and scan again."})
                    break
                if status != "ok":
                    partial(rel, task.line, f"{cause} in `{task.name}`")
                    continue
            if task.hook not in RUNNING or (read := _start(task, root, port, context)) is None:
                continue
            servers += 1
            entry, refused, unknown = read
            if refused:
                partial(rel, task.line, *refused)
            elif task.line in own:
                partial(rel, task.line, f"`{task.name}` is a second server on the same line",
                        "Write each parallel command on its own line.")
            else:
                own[task.line] = {**entry, "declared_in": f"{rel}:{task.line}"}
                free += [] if unknown else [own[task.line]]
        if servers == 1 and free and free[0]["port"] is None:
            free[0]["port"] = _only_port(data)
        starts += own.values()
    starts.sort(key=lambda item: (item["root"], item["declared_in"]))
    facts = {key: value for key, value in (("starts", starts), ("packages", packages), ("toolchains", tools)) if value}
    return {"facts": facts, **({"gaps": gaps} if gaps else {})}
