"""Source: Docker Compose's own reading of the compose files a CI step starts (`docker compose config`).

Where the pre-map's `compose` facet names a step that runs `docker compose up` (`premap/mercury_ci.py` reads it from
the workflows, and from the npm test scripts with `scripts`; `started` follows the shell scripts they run),
`commands` describes one
`docker-compose <the step's options> config --format json <its services>`
where the step runs it, in the execution of Daodan's container, behind the run's proxy and with no engine: Compose
itself finds the files that step's `up` finds, merges them, interpolates the variables the step sets and the project's `.env`, and keeps the
services `up` starts with those they depend on. A tracked `.env` holds there each value's name, not the value
(`compose_env.placeholder`): a fact keeps `${NAME}` where Compose put one and, in `dotenv`, the file each name is read
from, which the container that starts the service reads again. `read` states each service as a `services` fact:
`declared_in` `<step>.services.<name>`, `host` localhost (the job's later steps reach what they publish on its runner),
`environment` as `env`, `ports` as `published:target`, `healthcheck`, `command` and `entrypoint` as Compose gives
them, `depends_on` as `after` (each name with the condition `up` waits for), the bind mounts as `binds` (relative
to the project where they lie inside it), `build` where Compose builds the image, `ignored` the keys it sets that no
option here applies, and the job's `job_env`. A Compose that does not read the files is a
`model_failed` gap naming the step, a variable it does not find a `model_partial` one.

For project files, a second official query lists service names without resolving the environment.
It supplies partial command nodes when the full model fails and inherits the declarations' source
and dependencies. Its result has no runtime configuration.

Each resolved stack gives module units linked by Compose dependencies, each with what Compose says it runs (`_program`).
`read` also states each service's image as a `packages` fact, at
the line of the file that declares it: the image with its variables and defaults filled, a value of a tracked `.env`
read as its variable (and none where the name is one).

`invocations` and `options` read a step's script from its syntax tree (`premap/shell.py`): a `docker compose`
or `docker-compose` command whose subcommand is `up`, from the variables it sets on, past `sudo` and the other
programs that run the next word (`WRAPPERS`); one behind words those do not read (`sudo -E`, `env X=1`, Docker's
global options) is a `compose_not_read` gap. `started` reads them in a script and in the shell scripts of the
checkout it runs (a word that names one: `.sh`, or a shell's `#!`), three levels deep, each once and from its
caller's folder: one that changes folder and runs Compose is a `compose_not_read` gap.
"""
from __future__ import annotations

import functools
import json
from pathlib import PurePosixPath
import posixpath
import re
import shlex

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import confinement
from daodan.core import graph_algorithms, source_files
from daodan.core.paths import in_dev_container, is_template_path
from daodan.core.build_units import _table
from daodan.core.module_inventory import StaleSource
from daodan.core.premap import make, npm_lock, shell


def is_compose_file(name: str) -> bool:
    stem, _, ext = name.rpartition(".")
    return ext in ("yml", "yaml") and (
        stem in ("compose", "docker-compose")
        or stem.startswith(("compose.", "compose-", "compose_", "docker-compose.", "docker-compose-", "docker-compose_")))


def mapping(node) -> dict:
    """The pairs of a YAML mapping node, `{key: (key node, value node)}`, with the mappings it merges (`<<`)."""
    import yaml

    # PyYAML resolves aliases to their original nodes. Walk merged mappings once each: flatten_mapping
    # copies all nested pairs and can expand exponentially on repeated merges. Local keys win over merged
    # keys; the first mapping in a merge sequence wins over later ones (YAML 1.1 merge key).
    answer, pending, visited = {}, [node], set()
    while pending:
        current = pending.pop()
        if not isinstance(current, yaml.MappingNode) or current.tag == "!reset" or id(current) in visited:
            continue
        visited.add(id(current))
        held, inherited = {}, []
        for key, value in current.value:
            if key.tag == "tag:yaml.org,2002:merge":
                inherited.extend(value.value if isinstance(value, yaml.SequenceNode) else [value])
            elif isinstance(key, yaml.ScalarNode):
                held[key.value] = (key, value)
        for key, pair in held.items():
            answer.setdefault(key, pair)
        pending.extend(reversed(inherited))
    return answer


def file_services(path: str, text: str) -> tuple[list[dict], list[dict]]:
    """Names and literal options in this Compose file. Compose itself resolves the runtime model in the container."""
    try:
        import yaml
    except ImportError:
        return [], [{"kind": "source_unavailable", "path": path,
                     "detail": "Compose declarations require PyYAML", "remedy": "install PyYAML>=6"}]
    try:
        # Compose YAML is data. Inspect nodes (also for declaration lines) without constructing user-tagged values.
        document = yaml.compose(text, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
    except (yaml.YAMLError, RecursionError) as error:
        mark = getattr(error, "problem_mark", None)
        where = f" on line {mark.line + 1}" if mark else ""
        return [], [{"kind": "compose_not_read", "path": path, "detail": f"invalid Compose YAML{where}"}]

    from daodan.core.premap.module_graph import is_image  # module_graph reads Compose files with this module
    services = mapping(document).get("services")
    found, gaps = [], []
    for name, service in (mapping(services[1]).values() if services else ()):
        if not isinstance(service, yaml.MappingNode) or service.tag == "!reset":
            continue
        item = {"name": name.value, "declared_in": f"{path}#L{name.start_mark.line + 1}"}
        options = mapping(service)
        for key, value in options.values():
            if (key.value == "image" and isinstance(value, yaml.ScalarNode)
                    and value.tag in ("tag:yaml.org,2002:str", "!override") and value.value):
                line = value.start_mark.line + 1
                if is_image(value.value):
                    item["image"], item["image_line"] = value.value, line
                else:
                    gaps.append({"kind": "model_partial", "path": path,
                                 "detail": f"Line {line}: the image of the service {name.value} is not a valid reference.",
                                 "remedy": "Write a valid image reference, without a user or a password."})
            if key.value == "profiles" and isinstance(value, yaml.SequenceNode) and value.tag != "!reset":
                item["profiles"] = [profile.value for profile in value.value if isinstance(profile, yaml.ScalarNode)]
            if key.value == "env_file" and value.tag != "!reset":
                item["env_files"] = _env_files(yaml, value)
        if "image" in item:
            if "build" in options and options["build"][1].tag != "!reset":
                item["has_build"] = True
            if "pull_policy" in options:
                policy = options["pull_policy"][1]
                if isinstance(policy, yaml.ScalarNode) and policy.tag != "!reset":
                    item["pull_policy"] = policy.value
        found.append(item)
    return found, gaps


def _env_files(yaml, node) -> list[str]:
    """The files a service's `env_file` names that Compose requires: a path, a list of paths and of mappings with a
    `path` (`required: false` aside: Compose reads it only where it is); none Compose interpolates (`$`)."""
    found = []
    for item in node.value if isinstance(node, yaml.SequenceNode) else [node]:
        held = mapping(item) if isinstance(item, yaml.MappingNode) else {}
        path = held.get("path", (None, None))[1] if held else item
        required = held.get("required", (None, None))[1] if held else None
        if isinstance(required, yaml.ScalarNode) and required.value.lower() == "false":
            continue
        if isinstance(path, yaml.ScalarNode) and path.value and "$" not in path.value:
            found.append(path.value)
    return found


def env_examples(context) -> tuple[list[dict], list[dict]]:
    """For each environment file a Compose file of the project requires (`env_file`) that the project does not hold,
    so that the copy in the container lacks it and `config` fails, the one example the project publishes beside it
    and the secret check clears, as the command that copies it there before Compose reads
    the files: what the project's README asks of a person who starts it. The project's environment files are those
    the snapshot lists, by their names (`secrets.is_env_file`): no program starts on the host. Measured on
    four projects before this rule (`benchmarks/box-context/compose_env.py`): with the copy Compose reads three. None
    where two examples are beside it: which one is the project's choice. Beside the commands, a `model_partial` gap
    for each one the secret check withholds, with its cause, which names the example and never its text: Compose
    then reads no copy of it."""
    from daodan import secrets
    from daodan.core import secret_mask
    from daodan.core.container import Gap

    inventory = getattr(context, "inventory", None)
    read_text = getattr(inventory, "text", None)
    store = getattr(context, "store", None)
    if not callable(read_text) or store is None:
        return [], []
    held = secrets.filter_env_paths(getattr(inventory, "files", None) or ())
    present = {rel for rel, _ in held}
    examples = [rel for rel, example in held if example]
    pairs: dict[str, tuple[str, str]] = {}
    withheld: dict[str, dict] = {}
    for rel in sorted(getattr(inventory, "files", None) or ()):
        if _unmodelled(rel) or not is_compose_file(posixpath.basename(rel)):
            continue
        for service in file_services(rel, read_text(rel))[0]:
            for name in service.get("env_files") or ():
                path = posixpath.normpath(posixpath.join(posixpath.dirname(rel), name))
                if (path in present or path in pairs or path in withheld or posixpath.isabs(path)
                        or path.split("/")[0] == ".."):
                    continue
                beside = [one for one in examples if posixpath.dirname(one) == posixpath.dirname(path)]
                if len(beside) != 1:
                    continue
                try:
                    secret_mask.read_env(context.root, beside[0])
                except Gap as gap:
                    withheld[path] = {"kind": "model_partial", "path": rel, "remedy": gap.remedy, "detail": (
                        f"{rel}: {path} is not in the project, and Compose reads no copy of the example beside it: "
                        f"{gap.cause}")}
                except (OSError, ValueError):
                    continue
                else:
                    pairs[path] = (rel, beside[0])
    return [{"tool": NAME, "argv": ["cp", example, path], "cwd": ".", "env": {}, "phase": "execute",
             "declared_in": rel} for path, (rel, example) in sorted(pairs.items())], list(withheld.values())


def _prepared(commands: list[dict], results: list[dict]) -> tuple[list[dict], list[dict], list[dict]]:
    """The commands of `compose` and their results without the copies of `env_examples`, and a `model_partial` gap
    for each copy made: the model reads the example's values."""
    gaps = [{"kind": "model_partial", "path": command["declared_in"],
             "detail": f"{command['declared_in']}: {command['argv'][2]} is not in the project: Compose reads the "
                       f"example {command['argv'][1]} beside it, which the project publishes, in its place"}
            for command, result in zip(commands, results) if command["argv"][0] == "cp" and result["returncode"] == 0]
    kept = [(command, result) for command, result in zip(commands, results) if command["argv"][0] != "cp"]
    return [command for command, _ in kept], [result for _, result in kept], gaps


NAME, VERSION, RANK = "compose", "5.6.1", "model"
CACHE_KEYS = ("compose-command-files-v7", "image-pull-policy-v1", "image-references-v1", "service-programs-v1")
COMPOSE_FILES = ("compose.yaml", "compose.yml", "docker-compose.yaml", "docker-compose.yml")  # Compose's order
COMMAND_NODES = True
SERVICE_NAMES = ("--services", "--no-interpolate", "--no-normalize", "--no-consistency", "--no-env-resolution")
COMMAND_MANIFESTS = COMPOSE_FILES
MODEL_FACETS = ("packages", "services", "starts", "profiles", "units")
# The override Compose merges by itself into the file it picks when none is named, the first of these beside it.
OVERRIDE_FILES = ("compose.override.yml", "compose.override.yaml", "docker-compose.override.yml",
                  "docker-compose.override.yaml")
# The names `is_compose_file` takes, written as Stack Analyzer's rule writes them so the register holds one expression,
# with the shell scripts and the Makefiles a step starts Compose through.
PROJECT_FILES = {"docker-compose": r"/^(?:docker-)?compose(?:[._-].+)?\.ya?ml$/", "bash": "*.sh",
                 "make": make.MAKEFILES}
# Docker Compose's static binary (Apache-2.0), checked by the sha256 its release publishes
DOWNLOAD = ("https://github.com/docker/compose/releases/download/v5.6.1/docker-compose-linux-x86_64",
            "47737f4236e6d3ccea7291995203f8f018058783b4c3a9469119811a0b5db8c0")
WRAPPERS = {"sudo", "exec", "time", "command", "nohup"}  # programs that run the next word as a program
# Evaluated: Compose's own flag set (cobra and pflag, `cmd/compose` of docker/compose at the release `DOWNLOAD` pins),
# which answers only as `--help` text for people, in the container, while these words are read on the host from the
# scripts that run Compose. Read both sets again when `DOWNLOAD` moves.
VALUED = {"-f", "--file", "-p", "--project-name", "--project-directory", "--env-file", "--profile", "--parallel",
          "--ansi", "--progress"}  # Compose's global options that take a value
UP_VALUED = {"--attach", "--exit-code-from", "--no-attach", "--pull", "--scale", "-t", "--timeout", "--wait-timeout"}
USED = {"image", "environment", "ports", "healthcheck", "command", "entrypoint", "volumes", "build", "depends_on"}
INERT = {"networks", "restart", "container_name", "labels", "logging", "profiles", "pull_policy",
         "deploy", "expose", "stop_grace_period", "stop_signal", "hostname", "domainname"}  # nothing the tests reach
# Compose prints unstructured diagnostics on stderr: its warning for a variable it interpolates blank, with its name
UNSET = re.compile(r'The \\?"(\w+)\\?" variable is not set')
MOVES = {"cd", "pushd"}  # the commands that change folder
DEPTH = 3  # the shell scripts a script runs, and the Makefiles a recipe's make runs, followed this deep
MAKE = {"make", "gmake"}  # programs that run a Makefile's targets
MAKE_VALUED = {"-I", "--include-dir", "-j", "--jobs", "-l", "--load-average", "-o", "--old-file", "-W", "--what-if",
               "--new-file", "--assume-new", "--assume-old", "--eval"}  # make's options that take the next word
# An opaque identifier generated by `compose_env.placeholder` for the file and name of a tracked .env value.
PLACEHOLDER = re.compile(r"(?:\./)?daodan-dotenv-((?:[0-9a-f]{2})+)-((?:[0-9a-f]{2})+)")


def _assignment(word: str) -> bool:
    """An argv element after a wrapper or make. Bash already supplies the command's own assignments."""
    name, separator, _ = word.partition("=")
    return bool(separator) and name.isascii() and name.isidentifier()


def is_command(words: list[str]) -> bool:
    return words[:2] == ["docker", "compose"] or words[:1] == ["docker-compose"]


def programs(words: list[str]) -> tuple[int, ...]:
    """Where the program a simple command runs may stand among its words: past `WRAPPERS` and `env`, the options and
    variables after one, and the one value after its last option (`sudo -u root make`), which no word says is one.
    None of them where `command` has `-v` or `-V` among its options (`command -pv docker`): it looks the program up
    and runs nothing."""
    at, wrapper = 0, None
    while at < len(words) and (words[at] in (*WRAPPERS, "env") or at and (words[at].startswith("-")
                                                                        or _assignment(words[at]))):
        if words[at] in (*WRAPPERS, "env"):
            wrapper = words[at]
        elif wrapper == "command" and words[at].startswith("-") and {"v", "V"} & set(words[at][1:]):
            return ()
        at += 1
    return (at, at + 1) if at and words[at - 1].startswith("-") else (at,)


def _started(words: list[str]) -> list[str] | None:
    """A simple command's words from Docker Compose's own on (`docker compose …`, `docker-compose …`), where they
    start it: as their program (`programs`); or past Docker's own global options (`docker --context x compose`). None
    for any other command, `command -v docker-compose` among them."""
    starts = programs(words)
    if starts and words[starts[0]:starts[0] + 1] == ["docker"]:
        rest = words[starts[0] + 1:]
        if rest[:1] == ["compose"] or rest[:1] and rest[0].startswith("-") and "compose" in rest[1:]:
            return ["docker", *rest[rest.index("compose"):]]
        return None
    for start in starts:
        if is_command(words[start:]):
            return words[start:]
    return None


def runs(words: list[str]) -> bool:
    """Whether a simple command's words, from its program on, start Docker Compose (`_started`)."""
    return _started(words) is not None


def mentions(script: str) -> bool:
    """Only command nodes count. A comment or a quoted argument cannot start Compose."""
    return any(runs(words) for _, words in shell.commands(script) or ())


def _split(argv: list[str]) -> tuple[dict, list[str], str | None, list[str]]:
    """The variables a Compose command sets, its global options, its subcommand and what follows it."""
    env, i = {}, 0
    while i < len(argv) and _assignment(argv[i]):
        key, _, value = argv[i].partition("=")
        env[key], i = value, i + 1
    i += 2 if argv[i:i + 1] == ["docker"] else 1
    options = []
    while i < len(argv) and argv[i].startswith("-"):
        options += argv[i:i + 2] if argv[i] in VALUED else argv[i:i + 1]
        i += 2 if argv[i] in VALUED else 1
    return env, options, argv[i] if i < len(argv) else None, argv[i + 1:]


def simple_commands(script: str) -> list[list[str]]:
    """Each simple command of a shell `script` as its words, from the program on (past the variables it sets and
    `WRAPPERS`)."""
    return [words for _, words in assigned(script)]


def _wrapped(words: list[str]) -> int:
    """Where the program a command runs is among its words: past `WRAPPERS` and the variables set after one."""
    start = 0
    while start < len(words) and (words[start] in WRAPPERS or start and _assignment(words[start])):
        start += 1
    return start


def assigned(script: str) -> list[tuple[dict, list[str]]]:
    """Each simple command of a shell `script` (`shell.commands`) as the variables it sets for its program
    (`NAME=value` before it, or after a wrapper) and its words from the program on; none with no bash grammar."""
    found = []
    for sets, words in shell.commands(script) or ():
        start = _wrapped(words)
        sets = {**sets, **dict(word.split("=", 1) for word in words[:start] if _assignment(word))}
        found += [(sets, words[start:])] if words[start:] else []
    return found


def followed(text: str, cwd: str, read) -> dict:
    """The shell scripts of the checkout a shell `text` run from `cwd` runs (`_runs`), and those they run, `DEPTH`
    deep, each once (`graph_algorithms.breadth_first_search`): `{script: (depth, the script that runs it first)}`."""
    return graph_algorithms.breadth_first_search(_runs(text, cwd, read), lambda rel: _runs(read(rel), cwd, read),
                                                 limit=DEPTH - 1)


def invocations(script: str) -> tuple[list[list[str]], list[str]]:
    """The `up` commands of Docker Compose in a shell `script`, each as its words from the variables it sets on,
    and the lines that run one in a way its words do not say (a variable, a substitution, an open quote)."""
    return _invocations(shell.written(script) or ())


def _invocations(written) -> tuple[list[list[str]], list[str]]:
    found, unread = [], []

    def computed(word: str) -> bool:
        return "$" in word or "`" in word
    for sets, words, line, whole in written:
        start = next((n for n, word in enumerate(words) if word not in WRAPPERS), len(words))
        at = next((n for n in range(start, len(words)) if not _assignment(words[n])), len(words))
        if is_command(words[at:]):
            argv = [f"{name}={value}" for name, value in sets.items()] + words[start:]
            subcommand = _split(argv)[2]
            if not whole or any(map(computed, argv)) and (subcommand in (None, "up") or computed(subcommand)):
                unread += [] if line in unread else [line]
            elif subcommand == "up":
                found.append(argv)
        elif (started := _started(words)) and ((sub := _split(started)[2]) in (None, "up") or computed(sub)):
            unread += [] if line in unread else [line]  # Compose's `up`, behind words `options` does not read
    return found, unread


def options(argv: list[str]) -> tuple[list[str], list[str], bool, dict]:
    """A `docker compose up` command's words (`invocations`) as Compose reads them: its global options, the
    services `up` names, whether it starts them without those they depend on (`--no-deps`), the variables it
    sets."""
    env, given, _, rest = _split(argv)
    services, no_deps, i = [], False, 0
    while i < len(rest):
        no_deps = no_deps or rest[i] == "--no-deps"
        if not rest[i].startswith("-"):
            services.append(rest[i])
        i += 2 if rest[i] in UP_VALUED else 1
    return given, services, no_deps, env


def _first_file(given: list[str], env: dict) -> str | None:
    """The first Compose file a command's global options (`options`) name, in the forms pflag reads for Compose
    (`-f x`, `-fx`, `-f=x`, `--file x`, `--file=x`), else the first of `COMPOSE_FILE` in its environment, split on
    `COMPOSE_PATH_SEPARATOR` (`:` on Linux), as compose-go's `cli.WithConfigFileEnv` does; None for neither."""
    # compose-go's `cli.ProjectOptions.ConfigPaths` is the official answer, but this source runs only Compose's
    # binary, whose `config` prints no file it read, and the helper that links compose-go is another tool's run.
    # shortcut: a COMPOSE_FILE that the project's .env sets is not read, upgrade when a measured project needs it.
    for at, word in enumerate(given):
        if word in ("-f", "--file"):
            return given[at + 1] if at + 1 < len(given) else None
        if word.startswith("--file="):
            return word.removeprefix("--file=")
        if word.startswith("-f"):
            return word[2:].removeprefix("=")
    files = env.get("COMPOSE_FILE")
    return files.split(env.get("COMPOSE_PATH_SEPARATOR") or ":")[0] if files else None


def not_read(path: str, line: str) -> dict:
    return {"kind": "compose_not_read", "path": path,
            "detail": f"{path} runs `{line}`, which Daodan does not read: the services it starts do not start beside "
                      "the tests"}


def _shell_script(body: str) -> bool:
    """The interpreter on a shebang, including the argument to env or env -S."""
    if not body.startswith("#!"):
        return False
    try:
        words = shell.argv(body.partition("\n")[0][2:])
    except ValueError:
        return False
    if words and posixpath.basename(words[0]) == "env":
        words = words[2:] if words[1:2] == ["-S"] else words[1:]
    return bool(words) and posixpath.basename(words[0]) in {"sh", "bash", "dash", "ash", "ksh", "zsh"}


def _runs(text: str, cwd: str, read) -> list[str]:
    """The shell scripts of the checkout a shell `text` run from `cwd` names (a word with a `/` or `.sh` that is
    such a file: `.sh`, or a shell's `#!`), each relative to the project."""
    found = []
    for word in (word for _, words in shell.commands(text) or () for word in words):
        if ("/" not in word and not word.endswith(".sh")) or set("$`=*") & set(word) or word.startswith("-"):
            continue
        rel = posixpath.normpath(posixpath.join(cwd, word))
        body = read(rel) if rel not in found and not rel.startswith(("/", "..")) else None
        if body is not None and (rel.endswith(".sh") or _shell_script(body)):
            found.append(rel)
    return found


def _made(words: list[str], cwd: str, read, gaps: list[dict], depth: int = 0) -> tuple[str, str, int, str, str] | None:
    """Where a `make` command's `words` run from `cwd` reach Docker Compose, read from the Makefiles' text: the
    target called, the Makefile and target whose recipe line runs it, that line's number and text; None where they
    reach none, and where the Makefile is not there."""
    folder, given, targets, i = cwd, None, [], 1
    while i < len(words):
        word = words[i]
        if word[:2] == "-C" and len(word) > 2:
            folder, i = posixpath.normpath(posixpath.join(folder, word[2:])), i + 1
        elif word.startswith("--directory="):
            folder, i = posixpath.normpath(posixpath.join(folder, word.partition("=")[2])), i + 1
        elif word in ("-C", "--directory"):
            value = words[i + 1] if i + 1 < len(words) else ""
            folder, i = posixpath.normpath(posixpath.join(folder, value)), i + 2
        elif word[:2] == "-f" and len(word) > 2:
            given, i = word[2:], i + 1
        elif word.startswith(("--file=", "--makefile=")):
            given, i = word.partition("=")[2], i + 1
        elif word in ("-f", "--file", "--makefile"):
            given, i = (words[i + 1] if i + 1 < len(words) else ""), i + 2
        elif word.startswith("-"):
            i += 2 if word in MAKE_VALUED else 1
        else:
            targets += [] if _assignment(word) else [word]
            i += 1
    names = [posixpath.normpath(posixpath.join(folder, given))] if given else [
        posixpath.join(folder, name) if folder != "." else name for name in make.MAKEFILES]
    makefile = next((rel for rel in names
                     if not rel.startswith("/") and rel != ".." and not rel.startswith("../")
                     and read(rel) is not None), None)
    if makefile is None:
        return None
    from daodan.core.premap import command_nodes

    recipes = {}
    try:
        nodes, _, errors = command_nodes._make(makefile, read(makefile), "", recipes=recipes)
    except LookupError as error:
        gaps.append({"kind": "source_unavailable", "path": makefile, "detail": str(error),
                     "remedy": "Install the tree-sitter Make grammar to inspect CI recipes."})
        return None
    rules = {node["name"]: node for node in nodes}
    for called in targets or list(rules)[:1]:
        reached = graph_algorithms.breadth_first_search([called], lambda name: rules.get(name, {}).get("needs", ()))
        for target in reached:
            for number, line in rules.get(target, {}).get("runs", ()):
                for inner in simple_commands(recipes[number]):
                    if is_command(inner):
                        return called, makefile, number, line, target
                    if depth < DEPTH and posixpath.basename(inner[0]) in MAKE and (hit := _made(
                            inner, posixpath.dirname(makefile) or ".", read, gaps, depth + 1)):
                        return called, hit[1], hit[2], hit[3], hit[4]
                    if "${MAKE_EXPRESSION}" in inner[0]:
                        errors.append(f"line {number} computes the program in the recipe for {target}")
    if errors:
        gaps.append({"kind": "compose_not_read", "path": makefile,
                     "detail": f"Cannot determine whether {shlex.join(words)} starts Compose. {errors[0]}",
                     "remedy": "Name the Compose command directly in the CI step."})
    return None


def makes(path: str, text: str, cwd: str, read) -> list[dict]:
    """A `compose_not_read` gap for each `make` command of a shell `text` written at `path`, run from `cwd`, whose
    target reaches Docker Compose (`_made`): what make runs Daodan does not read."""
    gaps = []
    for words in simple_commands(text):
        if posixpath.basename(words[0]) in MAKE and (hit := _made(words, cwd, read, gaps)):
            called, makefile, number, line, target = hit
            gaps.append({"kind": "compose_not_read", "path": f"{makefile}#{target}", "detail": (
                f"{path} runs `{shlex.join(words)}`, whose target {called} reaches {target} in {makefile}, which runs "
                f"Docker Compose through make ({makefile}:{number} `{line}`): Daodan does not read it, and the "
                "services it starts do not start beside the tests"),
                "remedy": "Name the Compose command directly in the CI step."})
    return gaps


def started(path: str, text: str, cwd: str, read) -> tuple[list[tuple[str, list[str]]], list[dict]]:
    """The `docker compose up` commands (`invocations`) a shell `text` written at `path` runs from `cwd`, each with
    the path it is written at: `text`'s, and the shell scripts' of the checkout it runs (`_runs`, `DEPTH` deep, each
    once), which run from the same folder; `read(rel)` is a file's text or None. A gap for a line Daodan does not read,
    and for a script that changes folder and runs Compose, or runs a script that does; a script reached past no change
    of folder is read where its caller runs, whatever other way reaches it."""
    written = shell.written(text)
    if written is None:
        return [], [{"kind": "source_unavailable", "path": path, "detail": "the Bash grammar is not available",
                     "remedy": "Install the tree-sitter Bash grammar to inspect CI commands."}]
    body = functools.cache(lambda rel: text if rel == path else read(rel))
    runs = functools.cache(lambda rel: _runs(body(rel), cwd, read))
    moves = functools.cache(lambda rel: rel != path and any(words[0] in MOVES for words in simple_commands(body(rel))))

    @functools.cache
    def said(rel: str) -> tuple[list[tuple[str, list[str]]], list[dict]]:
        words, unread = _invocations(written if rel == path else shell.written(body(rel)) or ())
        gaps = [not_read(rel, line) for line in unread] + makes(rel, body(rel), cwd, read)
        return [(rel, argv) for argv in words], gaps

    # the scripts reached past no change of folder (`breadth_first_search`, not past a script that changes it)
    clear = {path: (0, None), **graph_algorithms.breadth_first_search(
        runs(path), lambda rel: () if moves(rel) else runs(rel), limit=DEPTH - 1)}
    found, gaps = [], []
    for rel, (depth, _) in clear.items():
        if not moves(rel):
            more, told = said(rel)
            found, gaps = found + more, gaps + told
        elif any(any(said(one)) for one in graph_algorithms.breadth_first_search([rel], runs, limit=DEPTH - 1 - depth)):
            gaps.append({"kind": "compose_not_read", "path": rel,
                         "detail": f"{rel} changes folder and runs Docker Compose, or a script that does, in a folder "
                                   "Daodan does not follow: the services it starts do not start beside the tests"})
    return found, gaps


def facts(found: list[tuple[str, list[str]]], cwd: str, **more) -> list[dict]:
    """The `compose` entries of the commands `started` finds: `declared_in` the path each is written at, numbered
    after the first of a path."""
    counted: dict[str, int] = {}
    entries = []
    for path, argv in found:
        number = counted[path] = counted.get(path, -1) + 1
        entries.append({"declared_in": path if number == 0 else f"{path}.{number}", "cwd": cwd, "argv": argv,
                        **({"source_path": path} if number and "#" not in path else {}),
                        **{key: value for key, value in more.items() if value}})
    return entries


class Reader:
    """A checkout file's text by its path: the snapshot's, else the file on disk the snapshot leaves out (a script
    with no suffix), links not followed; None for no file."""
    def __init__(self, context):
        self.context = context

    def scripts(self, rel: str) -> dict:
        documents, _ = npm_lock.package_documents(self.context)
        return _table(documents.get(posixpath.dirname(rel) or ".", {}).get("scripts"))

    def wireit(self, rel: str) -> dict:
        documents, _ = npm_lock.package_documents(self.context)
        return _table(documents.get(posixpath.dirname(rel) or ".", {}).get("wireit"))

    def __call__(self, rel: str) -> str | None:
        context = self.context
        try:
            path = confinement.safe_subpath(context.root, rel)
            key = path.relative_to(context.root).as_posix()
            if key in context.inventory.headers:
                return context.inventory.text(key)
            source = confinement.read_source(context.root, path, source_files.MAX_FILE_BYTES)
            return source[1].decode("utf-8", errors="replace") if source else None
        except StaleSource:
            raise
        except (OSError, ValueError):
            return None


def scripts(context) -> tuple[list[dict], list[dict]]:
    """The npm test scripts that run `docker compose up` (`invocations`), as the `compose` facet states them: the
    script each `tests` entry names (`<package.json>#scripts.<name>`) and its `pre` script, which npm runs first,
    in the package's folder; a gap for one that runs Compose in a way its words do not say."""
    found, gaps, seen = [], [], set()
    read = Reader(context)
    for entry in (getattr(context, "stated", None) or {}).get("tests") or ():
        rel, _, name = str(entry.get("declared_in") or "").partition("#scripts.")
        if not name or posixpath.basename(rel) != "package.json" or (rel, name) in seen:
            continue
        seen.add((rel, name))
        declared = read.scripts(rel)
        for script in (f"pre{name}", name):
            text = declared.get(script)
            if isinstance(text, str):
                more, said = started(f"{rel}#scripts.{script}", text, entry["root"], read)
                found, gaps = found + facts(more, entry["root"]), gaps + said
    return found, gaps


def _unmodelled(rel: str) -> bool:
    """A Compose file Compose is not asked about: an unrendered template, or one of a `.devcontainer` folder. That is
    often a layer over the application's file, invalid alone, and it runs the developer's workspace. The readers of its
    text (`module_graph.external_packages`, `command_nodes`) still state its images and services."""
    return is_template_path(rel) or in_dev_container(rel)


def _primary_files(context) -> list[str]:
    """One primary Compose file per folder in `context.inventory.files`, in Compose's own filename order."""
    files = getattr(getattr(context, "inventory", None), "files", None) or ()
    chosen: dict[str, str] = {}
    for rel in files:
        if _unmodelled(rel):
            continue
        folder, name = posixpath.dirname(rel), posixpath.basename(rel)
        if name in COMPOSE_FILES and (folder not in chosen or COMPOSE_FILES.index(name)
                                      < COMPOSE_FILES.index(posixpath.basename(chosen[folder]))):
            chosen[folder] = rel
    return sorted(chosen.values())


def _overrides(context) -> dict[str, str]:
    """Each primary Compose file (`_primary_files`) with the override beside it that `docker compose up` merges
    into it: `-f <file>` alone turns that merge off, so the command names both, in Compose's order."""
    files = set(getattr(getattr(context, "inventory", None), "files", None) or ())
    found = {}
    for rel in _primary_files(context):
        beside = [posixpath.join(posixpath.dirname(rel), name) for name in OVERRIDE_FILES]
        if override := next((path for path in beside if path in files), None):
            found[rel] = override
    return found


def _secondaries(context) -> dict[str, str | None]:
    """Each Compose file that is neither a folder's primary (`_primary_files`) nor an override (`OVERRIDE_FILES`),
    with its folder's primary (or None for a standalone non-default Compose file). Whether a file beside a primary is
    a file of its own or a layer over the primary Compose says (`_layer`)."""
    files = getattr(getattr(context, "inventory", None), "files", None) or ()
    primaries = {posixpath.dirname(rel): rel for rel in _primary_files(context)}
    return {rel: primaries.get(posixpath.dirname(rel)) for rel in sorted(files)
            if not _unmodelled(rel) and is_compose_file(name := posixpath.basename(rel))
            and name not in COMPOSE_FILES and name not in OVERRIDE_FILES}


def _secondary_commands(context) -> list[dict]:
    """`config` runs for each secondary file (`_secondaries`): alone, and (where a primary sits beside it) after its
    primary, in Compose's order of `-f` files. `read` keeps the first Compose accepts (`_layer`)."""
    out = []
    for rel, primary in _secondaries(context).items():
        forms = [["-f", posixpath.basename(rel)]]
        if primary is not None:
            forms.append(["-f", posixpath.basename(primary), "-f", posixpath.basename(rel)])
        for given in forms:
            out.append({"tool": NAME, "argv": ["docker-compose", *given, "config", "--format", "json"],
                        "cwd": posixpath.dirname(rel) or ".", "env": {}, "phase": "execute"})
    return out


def _profile_commands(context) -> list[dict]:
    """One `docker-compose -f <file> --profile <p> config --format json` per profile declared in Compose files; a
    primary file with its override (`_overrides`), which is never read alone; a secondary file (`_secondaries`) in
    the forms of `_secondary_commands`, of which `read` keeps the one `_layer` keeps for the file."""
    files = getattr(getattr(context, "inventory", None), "files", None) or ()
    read_text = getattr(getattr(context, "inventory", None), "text", None)
    if not files or not callable(read_text):
        return []
    overrides, secondaries = _overrides(context), _secondaries(context)
    out: list[dict] = []
    for rel in sorted(files):
        name = posixpath.basename(rel)
        if _unmodelled(rel) or not is_compose_file(name) or rel in overrides.values():
            continue
        merged = [rel, *([overrides[rel]] if rel in overrides else [])]
        services = [svc for path in merged for svc in file_services(path, read_text(path))[0]]
        profiles = sorted({p for svc in services for p in (svc.get("profiles") or ()) if p})
        cwd = posixpath.dirname(rel) or "."
        forms = [merged, *([[secondaries[rel], rel]] if secondaries.get(rel) else [])]
        for prof in profiles:
            for form in forms:
                given = [word for path in form for word in ("-f", posixpath.basename(path))]
                out.append({"tool": NAME, "argv": ["docker-compose", *given, "--profile", prof, "config", "--format",
                                                   "json"], "cwd": cwd, "env": {}, "phase": "execute"})
    return out


def commands(context: FactContext) -> list[NativeCommand] | None:
    steps = (getattr(context, "stated", None) or {}).get("compose") or []
    ci_cmds = [{"tool": NAME, "argv": ["docker-compose", *given, "config", "--format", "json", *services],
                "cwd": step["cwd"], "env": {**{key: str(value) for key, value in (step.get("env") or {}).items()}, **env},
                "phase": "execute"}
               for step in steps for given, services, _, env in [options(step["argv"])]]
    overrides = _overrides(context)
    project_cmds = [{"tool": NAME, "argv": ["docker-compose", "-f", posixpath.basename(rel),
                                            *(("-f", posixpath.basename(overrides[rel])) if rel in overrides else ()),
                                            "config", "--format", "json"],
                     "cwd": posixpath.dirname(rel) or ".", "env": {}, "phase": "execute"}
                    for rel in _primary_files(context)]
    profile_cmds = _profile_commands(context)
    names = [{**command, "argv": [*command["argv"][:-2], *SERVICE_NAMES]} for command in project_cmds]
    queries = [*ci_cmds, *project_cmds, *profile_cmds, *names, *_secondary_commands(context)]
    return [*(env_examples(context)[0] if queries else ()), *queries] or None


def _relative(path: str, root: str) -> str:
    """`path` relative to the project's copy at `root` where it lies inside it, else as Compose gives it."""
    inside = root and (path == root or path.startswith(root.rstrip("/") + "/"))
    return posixpath.relpath(path, root) if inside else path


def _named(value, files: dict):
    """`value` with `${NAME}` where Compose gave a tracked .env file's placeholder (`PLACEHOLDER`), each name's
    file in `files`."""
    if isinstance(value, str):
        def name(found) -> str:
            file, named = (bytes.fromhex(part).decode("utf-8", "replace") for part in found.groups())
            files.setdefault(named, file)
            return "${" + named + "}"
        return PLACEHOLDER.sub(name, value)
    if isinstance(value, list):
        return [_named(item, files) for item in value]
    return {key: _named(item, files) for key, item in value.items()} if isinstance(value, dict) else value


def _resolved(result: CommandResult) -> dict:
    """The services Compose gives in the JSON of a `config`, where it repeats an `image` Docker refuses (`is_image`): the
    service keeps the rest."""
    from daodan.core.premap.module_graph import is_image
    services = (json.loads(result["stdout"]) or {}).get("services") or {}
    for service in services.values():
        if service and isinstance(image := service.get("image"), str) and not is_image(_named(image, {})):
            del service["image"]
    return services


def _service(compose_rel: str | None, name: str, service: dict, root: str, job_env, *, step=None) -> dict:
    path = step["declared_in"] if step else compose_rel
    files: dict[str, str] = {}
    service = _named(service, files)
    ports = [(f"{port['published']}:{port['target']}" if port.get("published") else str(port["target"]))
             + ("" if port.get("protocol", "tcp") == "tcp" else f"/{port['protocol']}")
             for port in service.get("ports") or ()]
    binds = [f"{_relative(item['source'], root)}:{item['target']}" + (":ro" if item.get("read_only") else "")
             for item in service.get("volumes") or () if item.get("type") == "bind"]
    env = {key: value for key, value in (service.get("environment") or {}).items() if value is not None}
    ignored = sorted(key for key, value in service.items() if key not in USED | INERT and value not in (None, [], {}))
    build = service.get("build")
    folder = posixpath.dirname(compose_rel) if compose_rel else step["cwd"]
    dependencies = service.get("depends_on") or {}
    after = {other: (how or {}).get("condition", "service_started") for other, how in dependencies.items()}
    optional = [other for other, how in dependencies.items() if (how or {}).get("required") is False]
    return {"name": name, "image": service.get("image") or "", "declared_in": f"{path}.services.{name}",
            "host": "localhost", **({"env": env} if env else {}), **({"ports": ports} if ports else {}),
            **{key: service[key] for key in ("healthcheck", "command", "entrypoint", "pull_policy") if service.get(key)},
            **({"binds": binds} if binds else {}), **({"after": after} if after else {}),
            **({"optional_after": optional} if optional else {}),
            **({"build": _build_spec(compose_rel, folder, name, build, root, files)} if isinstance(build, dict) else {}),
            **({"ignored": ignored} if ignored else {}), **({"job_env": job_env} if job_env else {}),
            **({"dotenv": files} if files else {})}


def _tcp_port(ports) -> int | None:
    """First TCP container port declared in Compose `ports` (`config --format json`), or None."""
    for item in ports or ():
        if isinstance(item, dict):
            if str(item.get("protocol") or "tcp").lower() != "tcp":
                continue
            target = item.get("target")
            if isinstance(target, int) and 1 <= target <= 65535:
                return target
            if isinstance(target, str) and target.isdigit() and 1 <= int(target) <= 65535:
                return int(target)
        elif isinstance(item, str):
            head, _, proto = item.partition("/")
            if proto and proto.lower() != "tcp":
                continue
            tail = head.rsplit(":", 1)[-1]
            if tail.isdigit() and 1 <= int(tail) <= 65535:
                return int(tail)
    return None


def _build_spec(compose_rel: str | None, folder: str, name: str, build: dict, root: str, files: dict) -> dict:
    """One BuildKit input for both an app and a dependency, relative to the project copy."""
    from daodan.core import container

    ctx_raw = str(build.get("context") or ".")
    df_raw = str(build.get("dockerfile") or "Dockerfile")
    if container.remote_context(ctx_raw):
        ctx_rel = ctx_raw.strip()
        df_rel = df_raw
    else:
        inside = bool(root and (ctx_raw == root or ctx_raw.startswith(root.rstrip("/") + "/")))
        ctx_rel = _relative(ctx_raw, root)
        if not inside and not posixpath.isabs(ctx_rel) and folder:
            ctx_rel = posixpath.normpath(posixpath.join(folder, ctx_rel))
        else:
            ctx_rel = posixpath.normpath(ctx_rel)
        df_rel = posixpath.normpath(_relative(df_raw, root)) if posixpath.isabs(df_raw) else posixpath.normpath(
            posixpath.join(ctx_rel, df_raw))
    return {"compose_service": name, **({"compose_file": compose_rel} if compose_rel else {}),
            "dockerfile": df_rel, "context": ctx_rel,
            "args": {key: str(val) for key, val in (build.get("args") or {}).items() if val is not None},
            **({"target": str(build["target"])} if build.get("target") else {}),
            **({"dotenv": files} if files else {})}


def _hidden(services: dict, env: dict) -> dict:
    """The `services` Compose resolved with a CI step's `env`, each value that the secret check hides in the workflow back to
    its name: the check knows it there by that name, which an image, an address or a command does not say."""
    from daodan.core import secret_mask
    said = json.dumps(services)
    for name, value in env.items():
        line = f"{name}: {value}\n"
        try:
            hidden = secret_mask.mask_prompt(line, "env.yaml") != line
        except ValueError:  # with no check no question goes out either
            break
        if hidden:
            said = said.replace(json.dumps(str(value).replace("$", "$$"))[1:-1], f"${{{name}}}")  # Compose doubles each `$`
    return json.loads(said)


def _program(compose_rel: str, name: str, service: dict, root: str) -> dict:
    """What a service runs, for its unit: the `image`, the `build` (`context` and `dockerfile` from the project's root; no
    `dockerfile` where the Compose file holds its text), the `entrypoint` and the `command`, each where Compose gives it."""
    said = _named({key: service[key] for key in ("image", "build", "entrypoint", "command") if service.get(key)}, {})
    build = said.pop("build", None)
    if not isinstance(build, dict):
        return said
    spec = _build_spec(compose_rel, posixpath.dirname(compose_rel), name, build, root, {})
    return {**said, "build": {"context": spec["context"],
                              **({} if build.get("dockerfile_inline") else {"dockerfile": spec["dockerfile"]})}}


def _build_start(compose_rel: str, folder: str, name: str, service: dict, all_services: dict, root: str) -> dict | None:
    """Compose's app and its transitive dependencies. Each service carries only its own build and direct edges."""
    from daodan.core import container

    if not isinstance(service.get("build"), dict):
        return None
    app = _service(compose_rel, name, service, root, None)
    ctx_rel = app["build"]["context"]
    start_root = ctx_rel if (ctx_rel and not container.outside(ctx_rel) and "${" not in ctx_rel) else (folder or ".")
    deps = graph_algorithms.breadth_first_search(app.get("after") or (), lambda other: (
        all_services.get(other, {}).get("depends_on") or ()) if other != name else ())
    siblings = []
    for other in deps:
        if other == name or other not in all_services:
            continue
        fact = _service(compose_rel, other, all_services[other], root, None)
        fact["host"] = other
        fact["aliases"] = [other]
        if not fact.get("healthcheck"):
            fact["wait"] = "ports"
        siblings.append(fact)
    runtime = ("env", "command", "entrypoint", "binds", "after", "optional_after", "healthcheck")
    image = {**app["build"], **{key: app[key] for key in runtime if key in app},
             **({"services": siblings} if siblings else {})}
    return {"root": start_root, "mode": "image", "runner": "docker", "argv": None,
            "declared_in": f"{compose_rel}#services.{name}", "port": _tcp_port(service.get("ports")),
            "needs_build": False, "image": image}


def _profile_fact(compose_rel: str, prof: str, services: dict) -> dict:
    """One `profiles` fact from `docker-compose -f <file> --profile <p> config --format json`."""
    images: dict[str, str] = {}
    env_by_service: dict[str, dict[str, str]] = {}
    only_in_profile: list[str] = []
    for name, raw in sorted(services.items()):
        if not isinstance(raw, dict):
            continue
        cleaned = _named(raw, {})
        if cleaned.get("image"):
            images[name] = str(cleaned["image"])
        if prof in (cleaned.get("profiles") or ()):
            only_in_profile.append(name)
        raw_env = cleaned.get("environment")
        if isinstance(raw_env, dict):
            env_map = {str(k): str(v) for k, v in sorted(raw_env.items()) if v is not None}
            if env_map:
                env_by_service[name] = env_map
    return {
        "profile": prof,
        "declared_in": compose_rel,
        "tool": NAME,
        "units": sorted(services.keys()),
        "config": {
            **({"images": images} if images else {}),
            **({"only_in_profile": only_in_profile} if only_in_profile else {}),
            **({"env": env_by_service} if env_by_service else {}),
        },
    }


def _command_listing(context, entry: str, argv: list[str], services: dict, *, names_only=False) -> tuple[dict | None, list[dict]]:
    """Use Compose's resolved service names and dependencies, keeping the declaration lines from the YAML. A
    secondary file (`entry` no primary) is run with the `-f` words of `argv`; layered over its primary, its listing
    holds the services it adds, and a service it only changes stays the primary's node."""
    from daodan.core.premap import command_nodes

    text = getattr(getattr(context, "inventory", None), "text", None)
    if not callable(text):
        return None, []
    folder = posixpath.dirname(entry)
    # The project-level config commands use one or more pairs of `-f FILE`, followed by `config`.
    files = [posixpath.join(folder, name) for name in argv[2:argv.index("config"):2]]
    given = [] if posixpath.basename(entry) in COMPOSE_FILES else argv[1:argv.index("config")]
    declared, build_sites, partial, missing, before = {}, {}, False, [], set()
    for path in files:
        try:
            nodes, _, gaps = command_nodes.read(path, text(path))
        except (OSError, ValueError):
            missing.append({"kind": "command_origin_missing", "path": path, "detail": "Compose file is not readable"})
            continue
        partial = partial or bool(gaps)
        before |= {node["name"] for node in nodes} if given and path != entry else set()
        for node in nodes:
            name = node["name"]
            declared[name] = node
            for line, said in node["runs"]:
                if said.startswith("build: "):
                    build_sites[name] = [path, line]
    nodes = []
    for name, service in sorted(services.items()):
        origin = declared.get(name)
        if origin is None:
            missing.append({"kind": "command_origin_missing", "path": entry,
                            "detail": f"Compose service {name!r} has no declaration in the selected files"})
            continue
        if name in before:  # a service of the primary: its node is the primary's
            continue
        # With a primary filename Compose uses the same primary and override by default from this working folder.
        node = command_nodes.tool_node(entry, origin["file"], origin["line"], name,
                                       ["docker", "compose", *given, "up", name], declared=origin,
                                       needs=None if names_only else list(service.get("depends_on") or ()))
        nodes.append({**node, "build_site": build_sites[name]} if name in build_sites else node)
    return {"path": entry, "nodes": nodes,
            "partial": names_only or partial or bool(missing) or declared.keys() != services.keys()}, missing


def _layer(context, commands: list[dict], results: list[dict]) -> tuple[list[dict], list[dict], dict[str, list[str]]]:
    """The listing of each secondary file from its two `config` runs (`_secondary_commands`): alone where Compose
    accepts it alone, a file of its own; else after its primary, where Compose accepts that, a layer; else a gap with
    Compose's words of the layered run. Beside them, the `-f` words of the run kept for each file."""
    listings, gaps, runs, kept = [], [], {}, {}
    for command, result in zip(commands, results):
        files = command["argv"][2:command["argv"].index("config"):2]
        rel = posixpath.normpath(posixpath.join(command.get("cwd") or ".", files[-1]))
        runs.setdefault(rel, []).append((command["argv"], result))
    for rel, tried in sorted(runs.items()):
        argv, result = next(((argv, result) for argv, result in tried if result["returncode"] == 0), tried[-1])
        kept[rel] = argv[1:argv.index("config")]
        if result["returncode"] != 0:
            said = _named(quoted(result.get("stderr")), {})
            gaps.append({"kind": "model_failed", "path": rel, "detail": f"{rel}: docker compose config: {said[-400:]}"})
            continue
        services = _resolved(result)
        listing, missing = _command_listing(context, rel, argv, services)
        listings += [listing] if listing is not None else []
        gaps += missing
    return listings, gaps, kept


def _image_lines(context, files: list[str]) -> dict[str, str]:
    """Where the Compose files Compose merges, in its order, declare each service's image (`file_services`): the
    last file that writes it, else the first that declares the service. It is the `declared_in` of the image the
    host reads there, so the two are one package."""
    inventory, lines = getattr(context, "inventory", None), {}
    for rel in files if inventory else ():
        try:
            declared, _ = file_services(rel, inventory.text(rel) or "")
        except (KeyError, OSError, ValueError):
            continue
        for service in declared:
            if service.get("image_line"):
                lines[service["name"]] = f"{rel}#L{service['image_line']}"
            else:
                lines.setdefault(service["name"], service["declared_in"])
    return lines


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    from daodan.core.premap.module_graph import declared_image  # module_graph reads Compose files with this module
    steps = (getattr(context, "stated", None) or {}).get("compose") or []
    commands, results, gaps = _prepared(commands, results)
    gaps += env_examples(context)[1]  # the examples the secret check withholds: why Compose finds no file there
    facts, starts, image_builds, profile_facts, command_files, seen_starts = [], [], [], [], [], set()
    packages: dict[tuple[str, str], dict] = {}
    units = {}
    primaries = {PurePosixPath(rel).parent: rel for rel in _primary_files(context)}

    def remember(manifest, services, root, listing=None):
        """One unit per service per stack, retaining primary declaration sites across CI and profile queries."""
        sites = {node["name"]: node for node in (listing or {}).get("nodes", ())}
        for name, service in sorted(services.items()):
            site = sites.get(name)
            if site or (manifest, name) not in units:
                units[manifest, name] = {
                    "kind": "compose-service", "root": posixpath.dirname(manifest) or ".", "name": name,
                    "manifest": manifest, "depends_on": sorted(service.get("depends_on") or ()),
                    **_program(manifest, name, service, root),
                    **({"origin": {"path": site["file"], "line": site["line"]}} if site else {})}

    for step, result in zip(steps, results[:len(steps)]):
        path, said = step["declared_in"], _named(quoted(result.get("stderr")), {})
        if result["returncode"] != 0:
            gaps.append({"kind": "model_failed", "path": path,
                         "detail": f"{path}: docker compose config in {step['cwd']}: {said[-400:]}"})
            continue
        unset = [line for line in said.splitlines() if UNSET.search(line)]
        if unset:
            gaps.append({"kind": "model_partial", "path": path,
                         "detail": f"{path}: docker compose config: {' | '.join(unset)[-400:]}"})
        given, named, no_deps, env = options(step["argv"])
        env = {**(step.get("env") or {}), **env}  # the environment `commands` runs it with
        first = _first_file(given, env)
        cwd = PurePosixPath(step["cwd"])
        if first:
            candidate = posixpath.normpath(posixpath.join(step["cwd"], first))
            compose_rel = None if (posixpath.isabs(first) or candidate.startswith("/")
                                   or candidate == ".." or candidate.startswith("../")) else candidate
        else:
            compose_rel = next((primaries[p] for p in (cwd, *cwd.parents) if p in primaries), None)
        services = _resolved(result)
        if compose_rel:
            remember(compose_rel, _hidden(services, env), result.get("root") or "")
        for name, service in sorted(services.items()):
            if not (no_deps and named and name not in named):
                fact = _service(compose_rel, name, service, result.get("root") or "", step.get("job_env"), step=step)
                if no_deps and named:
                    fact.pop("after", None)
                    fact.pop("optional_after", None)
                facts.append({**fact, "source_path": step["source_path"]} if step.get("source_path") else fact)
    resolved = set()
    expected_secondary = _secondary_commands(context)
    secondary = len(expected_secondary)
    ending = (len(commands) - secondary
              if secondary and len(commands) >= len(steps) + secondary
              and commands[-secondary:] == expected_secondary
              else len(commands))
    listings, missing, layered = _layer(context, commands[ending:], results[ending:])
    command_files += listings
    gaps += missing
    for command, result in zip(commands[len(steps):ending], results[len(steps):ending]):
        cwd = command.get("cwd") or "."
        argv = command["argv"]
        raw_file = argv[2]
        compose_rel = posixpath.normpath(posixpath.join(cwd, raw_file))
        if posixpath.isabs(raw_file) or compose_rel.startswith("/") or compose_rel == ".." or compose_rel.startswith("../"):
            continue
        folder = posixpath.dirname(compose_rel)
        if "--services" in argv:
            if compose_rel not in resolved and result["returncode"] == 0:
                names = {name: {} for name in result["stdout"].splitlines() if name}
                listing, missing = _command_listing(context, compose_rel, argv, names, names_only=True)
                if listing is not None:
                    command_files.append(listing)
                gaps.extend(missing)
            continue
        said = _named(quoted(result.get("stderr")), {})
        prof = argv[argv.index("--profile") + 1] if "--profile" in argv else None
        # a secondary file's profile is the file's (its last `-f`), read with the `-f` words `_layer` keeps for it
        own = posixpath.normpath(posixpath.join(cwd, argv[argv.index("--profile") - 1])) if prof else None
        if own in layered and argv[1:argv.index("--profile")] != layered[own]:
            continue
        owner = own if own in layered else compose_rel
        if result["returncode"] != 0:
            label_p = f" (--profile {prof})" if prof else ""
            gaps.append({"kind": "model_failed", "path": owner,
                         "detail": f"{owner}: docker compose config{label_p}: {said[-400:]}"})
            continue
        services = _resolved(result)
        if prof is not None:
            # the services of a run are its first file's stack, as a CI step's are: a layer's join its primary's
            remember(compose_rel, services, result.get("root") or "")
            profile_facts.append(_profile_fact(owner, prof, services))
            continue
        resolved.add(compose_rel)
        listing, missing = _command_listing(context, compose_rel, argv, services)
        if listing is not None:
            command_files.append(listing)
        gaps.extend(missing)
        declared = _image_lines(context, [posixpath.normpath(posixpath.join(cwd, name))
                                          for name in argv[2:argv.index("config"):2]])
        remember(compose_rel, services, result.get("root") or "", listing)
        for name, service in sorted(services.items()):
            # the image as Compose resolved it; a value of an env file is a placeholder, read as its variable
            image = declared_image(_named(service["image"], {})) if isinstance(service.get("image"), str) else ""
            if image:  # one per file, as the host reads it (`module_graph._declared_packages`)
                where = declared.get(name, compose_rel)
                packages.setdefault((image, where.partition("#")[0]),
                                    {"ecosystem": "docker", "name": image, "declared_in": where})
            entry = None if in_dev_container(compose_rel) else _build_start(
                compose_rel, folder, name, service, services, result.get("root") or "")
            if entry is not None:
                key = (entry["root"], entry["declared_in"])
                if key not in seen_starts:
                    seen_starts.add(key)
                    starts.append(entry)
                    named = _named(service.get("image") or "", {})
                    if named and "${" not in named:  # the name its build gives the image: a manifest can run it
                        image_builds.append({"image": named, "declared_in": entry["declared_in"], **{
                            field: entry["image"][field] for field in ("context", "dockerfile", "target")
                            if entry["image"].get(field)}})
    out_facts = {
        **({"units": list(units.values())} if units else {}),
        **({"packages": list(packages.values())} if packages else {}),
        **({"services": facts} if facts else {}),
        **({"starts": starts} if starts else {}),
        **({"image_builds": image_builds} if image_builds else {}),
        **({"profiles": profile_facts} if profile_facts else {}),
        **({"command_files": command_files} if command_files else {}),
    }
    return {"facts": out_facts, **({"gaps": gaps} if gaps else {})}
