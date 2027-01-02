"""Procfile and Procfile.dev static process reader (`Foreman`, `Honcho`, `Overmind`, Heroku).

Official format specification: Heroku Dev Center Procfile format (`https://devcenter.heroku.com/articles/procfile`),
`<process type>: <command>`, where `<process type>` is an ASCII identifier of letters, digits and underscores
(`[A-Za-z0-9_]+`) and `<command>` is a POSIX shell command line. The same format and `Procfile.dev` convention are read
by Foreman (`ddollar/foreman`, `lib/foreman/procfile.rb`), Honcho (`nickstenning/honcho`, `honcho/procfile.py`) and
Overmind (`DarthSim/overmind`, `procfile.go`).

Evaluated official CLIs: `foreman check` and `honcho check` only print valid process-type names without command bodies,
ports or line numbers, and `overmind` exposes no static parser; no tree-sitter grammar exists for the outer
`<process_type>: <command>` key-value line. The outer header is split on the first `:` and validated directly, while
the `<command>` right-hand side is parsed exclusively from its Bash syntax tree (`daodan.core.premap.shell`).

Only `web` declares the served HTTP application (`starts`, with `mode` `"dev"` for `Procfile.dev` and `"start"` for
`Procfile`). Lifecycle hooks (`release`) and companion processes (`worker`, `webpack`, `js`, `css`, `Sidekiq`, `Celery`
and any other non-`web` process type) never enter `starts`; every declared process type enters `command_nodes` with its
exact declaration line. The value of a credential that a command sets is left to the person (`_private`).
"""
from __future__ import annotations

from dataclasses import dataclass
import posixpath
from pathlib import PurePosixPath
import shlex

from daodan.core.analysis_services import FactContext, FactResult
from daodan.core.languages import _treesitter
from daodan.core.paths import inside, is_template_path
from daodan.core.premap import shell

NAME, VERSION, RANK = "procfile", "daodan/premap/v4", "reader"
PROCFILES = ("Procfile", "Procfile.dev")
PROJECT_FILES = {"foreman-procfile": PROCFILES}
REMEDY = "Write each Procfile entry as `<process_type>: <command>` with valid POSIX shell quoting."

_PORT_FLAGS = frozenset({"-p", "--port", "-port", "--http-port"})
_PORT_PREFIXES = ("--port=", "-port=", "-p=", "--http-port=")
_BIND_FLAGS = frozenset({"-b", "--bind", "--http", "--http-socket", "--socket", "--listen"})
_BIND_PREFIXES = ("--bind=", "-b=", "--http=", "--http-socket=", "--socket=", "--listen=")
_RUN_WRAPPERS = frozenset({"uv", "poetry", "pipenv", "pdm"})
_RUN_VALUED = frozenset({  # the options of `uv run` that take the next word
    "--python", "-p", "--with", "--with-editable", "--with-requirements", "--group", "--no-group", "--only-group",
    "--extra", "--package", "--env-file", "--directory", "--project", "--index",
})
_EXEC_WRAPPERS = frozenset({"npx", "bunx"})
_SHELL_NODE_TYPES = frozenset({
    "simple_expansion",
    "expansion",
    "command_substitution",
    "process_substitution",
    "arithmetic_expansion",
    "brace_expression",
    "extglob_pattern",
    "ansii_c_string",
})
_NESTED_SCOPES = frozenset({"command_substitution", "process_substitution", "function_definition"})


@dataclass(frozen=True)
class ProcessEntry:
    """One parsed `<process_type>: <command>` declaration from a Procfile."""

    line: int
    name: str
    command_text: str
    runner: str
    argv: list[str]
    port: int | None
    opens: tuple[str, ...]


def _valid_process_type(name: str) -> bool:
    """Official Procfile process type identifier (`[A-Za-z0-9_]+`, Heroku / Foreman / Honcho / Overmind)."""
    return bool(name) and name.isascii() and all(ch.isalnum() or ch == "_" for ch in name)


def _port_number(raw: str) -> int | None:
    if not raw or len(raw) > 9 or not raw.isascii() or not raw.isdecimal():  # Python refuses to convert 5000 digits
        return None
    port = int(raw)
    return port if 0 < port < 65536 else None


def _host_port(value: str, *, allow_bare: bool = False) -> int | None:
    if allow_bare and (bare := _port_number(value)) is not None:
        return bare
    if ":" not in value or value.startswith(("unix:", "fd:", "file:")):
        return None
    host, _, tail = value.rpartition(":")
    if ":" in host and not (host.startswith("[") and host.endswith("]")):
        return None
    return _port_number(tail)


def _is_env_assignment(token: str) -> tuple[str, str] | None:
    key, sep, val = token.partition("=")
    if sep and key.isascii() and key.isidentifier():
        return key, val
    return None


def _strip_exec_builtin(words: list[str], env_vars: dict[str, str]) -> list[str]:
    """Strip a leading POSIX `exec` builtin (`exec [-c] [-l] [-a name] [--] command ...`)."""
    if not words or words[0] != "exec":
        return words
    idx = 1
    while idx < len(words) and words[idx].startswith("-"):
        opt = words[idx]
        if opt == "--":
            idx += 1
            break
        if opt == "-c":
            env_vars.clear()
            idx += 1
        elif opt == "-l":
            idx += 1
        elif opt == "-a" and idx + 1 < len(words):
            idx += 2
        else:
            return words
    return words[idx:] if idx < len(words) else words


def _unwrap_env_commands(words: list[str], env_vars: dict[str, str]) -> list[str]:
    """Unwrap leading `env` / `cross-env` wrappers, tracking literal environment overrides."""
    cur = words
    while cur and PurePosixPath(cur[0]).name in ("env", "cross-env"):
        prog = PurePosixPath(cur[0]).name
        idx = 1
        while idx < len(cur):
            token = cur[idx]
            if token == "--":
                idx += 1
                break
            if prog == "env" and token in ("-i", "--ignore-environment"):
                env_vars.clear()
                idx += 1
            elif prog == "env" and token in ("-u", "--unset") and idx + 1 < len(cur):
                env_vars.pop(cur[idx + 1], None)
                idx += 2
            elif prog == "env" and token.startswith("--unset="):
                env_vars.pop(token.partition("=")[2], None)
                idx += 1
            elif prog == "env" and token in ("-C", "--chdir") and idx + 1 < len(cur):
                idx += 2
            elif prog == "env" and token.startswith("-"):
                idx += 1
            elif (pair := _is_env_assignment(token)) is not None:
                env_vars[pair[0]] = pair[1]
                idx += 1
            else:
                break
        while idx < len(cur) and (pair := _is_env_assignment(cur[idx])) is not None:
            env_vars[pair[0]] = pair[1]
            idx += 1
        if idx >= len(cur):
            break
        cur = cur[idx:]
    return cur


def _unwrap_server_words(words: list[str]) -> list[str]:
    """Unwrap package-manager `exec`/`run` prefixes so the inner server flags can be inspected."""
    cur = words
    while len(cur) >= 2:
        prog = PurePosixPath(cur[0]).name
        if prog in ("bundle", "bundler") and cur[1] == "exec" and len(cur) >= 3:
            cur = cur[2:]
        elif prog in _RUN_WRAPPERS and cur[1] == "run":
            idx = 2
            while idx < len(cur) and cur[idx].startswith("-"):
                opt = cur[idx]
                if opt == "--":
                    idx += 1
                    break
                idx += 2 if opt in _RUN_VALUED else 1
            if idx >= len(cur):
                break
            cur = cur[idx:]
        elif prog in _EXEC_WRAPPERS:
            idx = 1
            while idx < len(cur) and cur[idx] in ("--no", "--yes", "-y", "--"):
                idx += 1
                if cur[idx - 1] == "--":
                    break
            if idx >= len(cur):
                break
            cur = cur[idx:]
        elif prog in ("pnpm", "yarn") and cur[1] in ("exec", "dlx") and len(cur) >= 3:
            cur = cur[2:]
        elif prog == "bun" and cur[1] == "x" and len(cur) >= 3:
            cur = cur[2:]
        else:
            break
    return cur


def _plain_exec_words(words: list[str]) -> list[str] | None:
    """Unwrap plain `exec [--] command ...` for direct argv; return None when `exec` carries flags (`-a`, `-c`, `-l`)."""
    if not words or words[0] != "exec":
        return words
    if len(words) > 2 and words[1] == "--":
        return words[2:]
    if len(words) > 1 and not words[1].startswith("-"):
        return words[1:]
    return None


def _host_port_or_env(target: str, env_vars: dict[str, str]) -> tuple[bool, int | None]:
    if (bound := _host_port(target)) is not None:
        return True, bound
    if target.endswith((":$PORT", ":${PORT}")):
        return True, _port_number(env_vars.get("PORT", ""))
    if "$" in target or "`" in target:
        return True, None
    return False, None


def _port_from_value(raw: str, env_vars: dict[str, str]) -> int | None:
    """Resolve an explicit port flag value; only bare `$PORT` / `${PORT}` falls back to literal `PORT=N`."""
    if (port := _port_number(raw)) is not None:
        return port
    if raw in ("$PORT", "${PORT}"):
        return _port_number(env_vars.get("PORT", ""))
    return None


def _command_port(env_vars: dict[str, str], server_words: list[str]) -> int | None:
    """Extract a literal TCP port from a parsed command vector and its literal environment assignments."""
    if not server_words:
        return _port_number(env_vars.get("PORT", ""))
    prog = PurePosixPath(server_words[0]).name
    for idx, word in enumerate(server_words[1:], start=1):
        if word in _PORT_FLAGS and idx + 1 < len(server_words):
            return _port_from_value(server_words[idx + 1], env_vars)
        if word.startswith(_PORT_PREFIXES):
            return _port_from_value(word.partition("=")[2], env_vars)
        if len(word) > 2 and word.startswith("-p") and (attached := _port_number(word[2:])) is not None:
            return attached
        if word in _BIND_FLAGS and idx + 1 < len(server_words):
            decided, bound = _host_port_or_env(server_words[idx + 1], env_vars)
            if decided:
                return bound
        if word.startswith(_BIND_PREFIXES):
            decided, bound = _host_port_or_env(word.partition("=")[2], env_vars)
            if decided:
                return bound
        if prog == "php" and word == "-S" and idx + 1 < len(server_words):
            return _host_port(server_words[idx + 1])
    if "runserver" in server_words[1:]:
        pos = server_words.index("runserver", 1)
        for arg in server_words[pos + 1:]:
            if not arg.startswith("-"):
                return _host_port(arg, allow_bare=True)
    return _port_number(env_vars.get("PORT", ""))


def _collect_opens(root, source: bytes) -> tuple[str, ...]:
    """Collect unresolved shell variable names or command-substitution markers from a Bash syntax tree."""
    found: list[str] = []
    for node in _treesitter.nodes_of_types("bash", root, ("simple_expansion", "expansion", "command_substitution")):
        if node.type == "command_substitution":
            marker = "$(…)"
        else:
            var_node = next(
                (ch for ch in node.children if ch.type in ("variable_name", "special_variable_name")),
                None,
            )
            marker = _treesitter.node_text(var_node, source) if var_node is not None else "${…}"
        if marker and marker not in found:
            found.append(marker)
    return tuple(found)


def _has_unquoted_glob(raw: str) -> bool:
    """True when an unquoted word carries shell tilde or filename globbing (excluding bracketed IPv6 host literals)."""
    if raw.startswith("~") or "*" in raw or "?" in raw:
        return True
    i = 0
    while (at := raw.find("[", i)) >= 0:
        end = raw.find("]", at + 1)
        if end < 0:
            break
        inner = raw[at + 1:end]
        if not (":" in inner and inner and all(ch in "0123456789abcdefABCDEF:." for ch in inner)):
            return True
        i = end + 1
    return False


def _is_plain_single_command(root, cmd_node, source: bytes) -> bool:
    """True when `root` is a single simple command without pipes, lists, redirections, globs or expansions."""
    statements = [ch for ch in root.named_children if ch.type != "comment"]
    if len(statements) != 1 or statements[0] != cmd_node or any(ch.type == "&" for ch in root.children):
        return False
    if any("redirect" in ch.type for ch in cmd_node.children):
        return False
    for node in _treesitter.descendants(cmd_node):
        if node.type in _SHELL_NODE_TYPES:
            return False
        if node.type == "word":
            parent = node.parent
            quoted = False
            while parent is not None and parent != cmd_node:
                if parent.type in ("string", "raw_string"):
                    quoted = True
                    break
                parent = parent.parent
            if not quoted and _has_unquoted_glob(_treesitter.node_text(node, source)):
                return False
    return True


def _is_top_level_command(node) -> bool:
    parent = node.parent
    while parent is not None:
        if parent.type in _NESTED_SCOPES:
            return False
        parent = parent.parent
    return True


def _valid_argv(words: list[str]) -> bool:
    return bool(words) and all(word.strip() and all(ord(ch) >= 32 for ch in word) for word in words)


def _exported_env(command_text: str) -> dict[str, str]:
    exported: dict[str, str] = {}
    for var_name, value, certain in shell.exports(command_text):
        if value is None or not certain:
            exported.pop(var_name, None)
        else:
            exported[var_name] = value
    return exported


def _direct_argv(root, last_node, last_assigned: dict[str, str], last_words: list[str], source: bytes) -> list[str] | None:
    if not _is_plain_single_command(root, last_node, source):
        return None
    direct_words = _plain_exec_words(last_words)
    if direct_words is None:
        return None
    candidate = (
        ["env", *(f"{k}={v}" for k, v in last_assigned.items()), *direct_words]
        if last_assigned
        else list(direct_words)
    )
    return candidate if _valid_argv(candidate) else None


def _analyze_command(
    command_text: str, *, depth: int = 0, serves=None, env: dict[str, str] | None = None,
    place: tuple[str | None, str] = (None, ""),
) -> tuple[str, tuple[str, list[str], int | None, tuple[str, ...]] | str]:
    """Inspect one Procfile `<command>` via tree-sitter Bash (`daodan.core.premap.shell`). A process type's command is
    the last one of its line. With `serves` (`premap.devcontainer`) it is the first that function accepts, by its
    words, its variables, its folder and how it is left in the background (`shell.place`, from the outer command's
    `place`), and `"idle"` where it accepts none. `env` holds the literal variables set around the command."""
    if any(ord(ch) < 32 and ch not in "\t\n" for ch in command_text):
        return "error", "command contains a control character"
    try:
        sites = shell.command_sites(command_text, strict=True)
    except ValueError as error:
        return "error", f"Bash {error}"
    if sites is None:
        return "unavailable", "the bash grammar is not available"
    top_sites = [(node, data) for node, data in sites if _is_top_level_command(node)]
    if not top_sites:
        return "error", "command declares no executable program"

    source = command_text.encode("utf-8")
    root = sites[0][0]
    while root.parent is not None:
        root = root.parent
    opens = _collect_opens(root, source)
    exported = {**(env or {}), **_exported_env(command_text)}
    for node, (assigned, words, _line, _whole) in top_sites if serves else top_sites[-1:]:
        env_vars = {**exported, **assigned}
        stripped_exec = _strip_exec_builtin(words, env_vars)
        launcher_words = _unwrap_env_commands(stripped_exec, env_vars)
        if launcher_words[:1] == ["nohup"] and len(launcher_words) > 1:
            launcher_words = launcher_words[1:]
        here = place
        if serves:
            folder, left = shell.place(node, source, place[0])
            here = (folder, "inner" if "inner" in (left, place[1]) or (left and depth) else left or place[1])
        if (
            depth < 2
            and len(launcher_words) == 3
            and PurePosixPath(launcher_words[0]).name in ("sh", "bash")
            and launcher_words[1] == "-c"
            and launcher_words[2].strip()
        ):
            inner_status, inner_payload = _analyze_command(
                launcher_words[2].strip(), depth=depth + 1, serves=serves, env=env, place=here)
            if inner_status == "ok" and isinstance(inner_payload, tuple):
                inner_runner, _inner_argv, inner_port, inner_opens = inner_payload
                merged = tuple(dict.fromkeys((*opens, *inner_opens)))
                return "ok", (inner_runner, ["sh", "-c", command_text.replace("\t", " ")], inner_port, merged)
        if serves and not serves(launcher_words, env_vars, *here):
            continue

        runner = PurePosixPath((launcher_words or stripped_exec or words)[0]).name or "sh"
        port = _command_port(env_vars, _unwrap_server_words(launcher_words))
        if len(top_sites) == 1 and (direct := _direct_argv(root, node, assigned, words, source)) is not None:
            return "ok", (runner, direct, port, opens)
        return "ok", (runner, ["sh", "-c", command_text.replace("\t", " ")], port, opens)
    return "idle", "no command of it serves an application"


def _literal(node, source: bytes) -> str:
    """What a text itself says of a word: without its quotes, `$X`, `${X}` and `$(...)`, which only the shell knows."""
    if node.type in ("simple_expansion", *_NESTED_SCOPES) or node.type == "expansion" and node.named_child_count == 1:
        return ""
    if node.children:
        return "".join(_literal(child, source) for child in node.children)
    return _treesitter.node_text(node, source).strip("'\"")


def _private(script: str) -> str:
    """`script` with the variable itself as the value of each one it gives a credential: `API_KEY="$API_KEY" gunicorn
    shop:app`. The person gives the value, as they do for one that a manifest writes in clear (`profiles`), and the
    command takes it. Read: an assignment, a word of that form (`env NAME=value`) and the script of a nested shell
    (`bash -lc '...'`)."""
    from daodan.core import secret_mask  # its container runner imports this source

    loaded = _treesitter.get_parser("bash")
    if loaded is None:  # `_analyze_command` says so
        return script
    source, end, parts = script.encode("utf-8"), 0, []
    for node in _treesitter.nodes_of_types("bash", loaded[0].parse(source).root_node,
                                           ("variable_assignment", "concatenation", "word", "string", "raw_string")):
        if node.start_byte < end:  # inside one already written
            continue
        before, kept = node.prev_named_sibling, None
        option = "" if before is None else _treesitter.node_text(before, source)
        name, _, value = _literal(node, source).partition("=")
        name = name.removesuffix("+")
        if option.startswith("-") and not option.startswith("--") and "c" in option:
            if (said := _private(inner := shell._word(node, source))) != inner:
                kept = shlex.quote(said)
        elif name.isascii() and name.isidentifier() and secret_mask.credential(name, value):
            kept = f'{name}="${name}"'
        if kept:
            parts += [source[end:node.start_byte], kept.encode("utf-8")]
            end = node.end_byte
    return b"".join([*parts, source[end:]]).decode("utf-8")


def parse(text: str) -> tuple[list[ProcessEntry], list[tuple[int, str]], bool]:
    """Parse a Procfile text into `(entries, line_errors, grammar_unavailable)`.

    Blank lines and `#` comment lines are ignored. Duplicate process types keep the last declaration (matching Honcho's
    ordered mapping and `command_nodes` node-ID uniqueness) while reporting the overridden line in `line_errors`.
    """
    text = text.removeprefix("\ufeff")
    by_name: dict[str, ProcessEntry] = {}
    errors: list[tuple[int, str]] = []
    for line_no, raw_line in enumerate(text.split("\n"), start=1):
        line = raw_line.removesuffix("\r")
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        raw_name, sep, raw_cmd = line.partition(":")
        name = raw_name.strip()
        command_text = raw_cmd.strip()
        if not sep:
            errors.append((line_no, "missing ':' separator between process type and command"))
            continue
        if not _valid_process_type(name):
            errors.append((line_no, "invalid process type (expected [A-Za-z0-9_]+)"))  # its text may be a value
            continue
        if not command_text:
            errors.append((line_no, f"process type {name!r} declares an empty command"))
            continue
        status, payload = _analyze_command(command_text)
        if status == "ok" and (private := _private(command_text)) != command_text:
            command_text = private
            status, payload = _analyze_command(command_text)
        if status == "unavailable":
            return [], [], True
        if status != "ok" or not isinstance(payload, tuple):
            errors.append((line_no, f"{payload} in process type {name!r}"))
            continue
        runner, argv, port, opens = payload
        if prev := by_name.pop(name, None):
            errors.append((line_no, f"duplicate process type {name!r} overrides line {prev.line}"))
        by_name[name] = ProcessEntry(
            line=line_no,
            name=name,
            command_text=command_text,
            runner=runner,
            argv=argv,
            port=port,
            opens=opens,
        )
    return list(by_name.values()), errors, False


def nodes_of(file: str, text: str) -> tuple[list[dict], list[str]]:
    """Build `command_nodes` entries and gaps for every declared process in `file` (`Procfile` / `Procfile.dev`)."""
    from daodan.core.premap import command_nodes

    entries, errors, unavailable = parse(text)
    if unavailable:
        return [], ["the bash grammar is not available"]
    nodes = [
        command_nodes._node(
            file,
            entry.line,
            entry.name,
            entry.argv,
            [(entry.line, entry.command_text)],
            opens=entry.opens,
        )
        for entry in entries
    ]
    gaps = [f"line {line_no}: {message}" for line_no, message in errors]
    return nodes, gaps


def _is_vendored(rel: str, context: FactContext) -> bool:
    if "vendor" in PurePosixPath(rel).parts[:-1]:
        return True
    store = getattr(context, "store", None)
    excluded = store.get("excluded") if hasattr(store, "get") else ()
    return any(
        inside(rel, item["path"])
        for item in (excluded or ())
        if isinstance(item, dict) and item.get("why") == "vendored" and isinstance(item.get("path"), str)
    )


def run(context: FactContext) -> FactResult | None:
    """Emit `starts` entries for `web` processes in `Procfile` (`mode='start'`) and `Procfile.dev` (`mode='dev'`)."""
    procfiles = sorted(
        rel for rel in context.inventory.headers
        if posixpath.basename(rel) in PROCFILES and not is_template_path(rel) and not _is_vendored(rel, context)
    )
    if not procfiles:
        return None
    starts: list[dict] = []
    gaps: list[dict] = []
    for rel in procfiles:
        body = context.inventory.text(rel)
        entries, errors, unavailable = parse(body)
        if unavailable:
            gaps.append({
                "kind": "shell_grammar_unavailable",
                "path": rel,
                "cause": "the bundled Bash grammar is unavailable",
                "detail": f"Cannot parse shell commands in {rel}.",
                "remedy": "Restore the bundled Bash grammar and scan again.",
            })
            continue
        for line_no, message in errors:
            gaps.append({
                "kind": "manifest_partial",
                "path": rel,
                "cause": message,
                "detail": f"{rel}:{line_no}: {message}.",
                "remedy": REMEDY,
            })
        root = posixpath.dirname(rel) or "."
        mode = "dev" if posixpath.basename(rel) == "Procfile.dev" else "start"
        for entry in entries:
            if entry.name != "web":
                continue
            starts.append({
                "root": root,
                "mode": mode,
                "runner": entry.runner,
                "argv": entry.argv,
                "declared_in": f"{rel}:{entry.line}",
                "port": entry.port,
                "needs_build": False,
            })
    facts = {"starts": sorted(starts, key=lambda item: (item["root"], item["declared_in"]))} if starts else {}
    return {"facts": facts, **({"gaps": gaps} if gaps else {})}
