"""Composer (`composer.json`) static scripts reader and CI command expander.

Official format specification: https://getcomposer.org/doc/articles/scripts.md (`Composer\\EventDispatcher\\EventDispatcher`,
`Composer\\Script\\ScriptEvents`, `Composer\\Installer\\PackageEvents`, `Composer\\Plugin\\PluginEvents`).

Evaluated official CLI: `composer run-script --list` prints human-oriented script names and descriptions without command
bodies or declaration line numbers, requires a PHP runtime, and loads project Composer plugins when configured. Reading
`composer.json` statically with `json` + the `json` tree-sitter grammar (`command_nodes._tree("json", text)`) and parsing
shell steps with `daodan.core.premap.shell` (tree-sitter `bash`) extracts callable scripts, exact line numbers, `@php`,
`@composer`, `@putenv` and `@<script>` chains, PHPUnit/Pest test suites, and dev/start servers on the host without
executing project code, while keeping installer and lifecycle event hooks strictly separate.
"""
from __future__ import annotations

import json
import posixpath
import shlex
from pathlib import PurePosixPath

from daodan.core import graph_algorithms, test_runners
from daodan.core.analysis_services import FactContext, FactResult
from daodan.core.build_units import _table
from daodan.core.paths import inside, is_template_path
from daodan.core.premap import npm_tests, shell

NAME, VERSION, RANK = "composer-scripts", "daodan/premap/v2", "reader"
PROJECT_FILES = {"phpcomposer": "composer.json"}
DEPTH = 8

# Complete closed set of Composer's official command, installer, solver and plugin event hooks
# (`https://getcomposer.org/doc/articles/scripts.md#event-names`).
LIFECYCLE_EVENTS = frozenset({
    "pre-install-cmd", "post-install-cmd",
    "pre-update-cmd", "post-update-cmd",
    "post-status-cmd",
    "pre-archive-cmd", "post-archive-cmd",
    "pre-autoload-dump", "post-autoload-dump",
    "post-root-package-install", "post-create-project-cmd",
    "pre-operations-exec",
    "init", "command",
    "pre-file-download", "post-file-download",
    "pre-command-run", "pre-pool-create",
    "pre-dependencies-solving", "post-dependencies-solving",
    "pre-package-install", "post-package-install",
    "pre-package-update", "post-package-update",
    "pre-package-uninstall", "post-package-uninstall",
})

START_SCRIPTS = ("dev", "serve", "start")
WATCH = {test_runners.PHPUNIT_RUNNER: {"--watch"}, test_runners.PEST_RUNNER: {"--watch"}}
PHPUNIT_BINARIES = frozenset({"phpunit", "phpunit.phar", "paratest", "simple-phpunit"})
PEST_BINARIES = frozenset({"pest"})
PHP_VALUED_FLAGS = frozenset({"-c", "--php-ini", "-d", "--define", "-z", "--zend-extension"})
PHP_INLINE_OR_INFO_FLAGS = frozenset({
    "-r", "--run", "-a", "--interactive", "-v", "--version", "-m", "--modules",
    "-i", "--info", "-l", "--syntax-check", "-h", "--help", "-?", "-B", "-R", "-F", "-E",
})
NOT_STARTS = frozenset({
    *PHPUNIT_BINARIES, *PEST_BINARIES,
    "phpstan", "psalm", "phan", "phpcs", "phpcbf", "php-cs-fixer", "pint", "rector",
    "mago", "phpmd", "phploc", "phpmetrics", "infection", "behat", "codecept", "dusk",
    "jest", "vitest", "mocha", "ava", "tap", "cypress", "pytest",
    "tsc", "vue-tsc", "svelte-check", "eslint", "stylelint", "prettier",
})
SHELL_UTILITIES = frozenset({
    "cd", "echo", "export", "set", "true", "false", ":",
    "mkdir", "cp", "mv", "rm", "chmod", "chown", "touch", "sleep",
})
ARTISAN_NON_STARTS = frozenset({
    "about", "clear-compiled", "down", "dusk", "env", "help", "inspire", "key:generate",
    "list", "migrate", "optimize", "package:discover", "storage:link", "test", "tinker",
    "up", "vendor:publish",
})
ONE_SHOT_PREFIXES = (
    "assets:", "cache:", "config:", "db:", "debug:", "doctrine:", "event:",
    "importmap:", "lint:", "make:", "migrate:", "optimize:", "route:",
    "sass:", "schema:", "stub:", "view:",
)

COMPOSER_PROGRAMS = frozenset({"composer", "composer.phar", "@composer"})
COMPOSER_VALUED = frozenset({"-d", "--working-dir", "--apcu-autoloader-prefix"})
COMPOSER_RUN_VALUED = frozenset({"--timeout"})
COMPOSER_STOP = frozenset({"-h", "--help", "-V", "--version", "-l", "--list"})
COMPOSER_BUILTINS = frozenset({
    "about", "archive", "audit", "browse", "bump", "cc", "check-platform-reqs",
    "clear-cache", "clearcache", "completion", "config", "create-project", "depends",
    "diagnose", "dump-autoload", "dumpautoload", "exec", "fund", "global", "help",
    "home", "i", "info", "init", "install", "licenses", "list", "optimize-autoloader",
    "outdated", "prohibits", "r", "reinstall", "remove", "require", "rm", "search",
    "self-update", "selfupdate", "show", "st", "status", "suggests", "u", "uninstall",
    "update", "upgrade", "validate", "why", "why-not",
})


def _is_php_ident(part: str) -> bool:
    return bool(part) and (part[0].isalpha() or part[0] == "_") and all(ch.isalnum() or ch == "_" for ch in part)


def is_php_callback(step: str) -> bool:
    """Whether `step` is a Composer PHP static method callback (`Vendor\\Package\\Class::method` or
    `Composer\\Config::disableProcessTimeout`), never a shell command (`EventDispatcher::isPhpScript`)."""
    text = step.strip()
    if not text or text.startswith("@") or any(ch.isspace() for ch in text):
        return False
    cls_part, sep, rest = text.partition("::")
    if not sep or "::" in rest:
        return False
    method = rest.removesuffix("()")
    if not _is_php_ident(method):
        return False
    segments = cls_part.lstrip("\\").split("\\")
    return bool(segments) and all(_is_php_ident(seg) for seg in segments)


def _is_php_program(program: str) -> bool:
    if program in ("php", "@php"):
        return True
    if not program.startswith("php"):
        return False
    rest = program.removeprefix("php").removeprefix("-")
    return bool(rest) and all(part.isdigit() for part in rest.split("."))


def _split_words(text: str) -> list[str]:
    stripped = text.strip()
    if not stripped:
        return []
    try:
        return shell.argv(f"_ {stripped}")[1:]
    except ValueError:
        return stripped.split()


def _valid_argv(words: list[str]) -> bool:
    return bool(words) and all(word.strip() and all(ord(ch) >= 32 for ch in word) for word in words)


def _classify_step(raw_step: str, script_names: set[str], plugin_names: set[str]) -> tuple | None:
    step = raw_step.strip()
    if not step:
        return None
    if is_php_callback(step):
        return ("php_callback", step)
    if step.startswith("@"):
        parts = step.split(None, 1)
        head = parts[0]
        tail = parts[1] if len(parts) > 1 else ""
        if head == "@putenv":
            assignment = tail.strip()
            if not assignment:
                return ("putenv", "", None)
            if "=" in assignment:
                key, _, val = assignment.partition("=")
                return ("putenv", key.strip(), val)
            return ("putenv", assignment, None)
        if head == "@php":
            return ("cmd", f"php {tail}" if tail else "php")
        if head == "@composer":
            return ("cmd", f"composer {tail}" if tail else "composer")
        target = head[1:]
        if target in plugin_names:
            return ("plugin", target)
        if target in script_names:
            return ("ref", target, _split_words(tail) if tail else [])
    return ("cmd", step)


def parse_scripts(file: str, text: str) -> tuple[dict[str, dict], list[str]]:
    """Parse `"scripts"` and `"scripts-descriptions"` from `composer.json` with tree-sitter `json` for exact lines."""
    from daodan.core.premap import command_nodes

    root, said, _ = command_nodes._tree("json", text)
    top = next((part for part in root.named_children if part.type == "object"), None)
    top_fields = {key: value for key, value, _ in command_nodes._pairs(top, said)}
    scripts_node = top_fields.get("scripts")
    desc_node = top_fields.get("scripts-descriptions")

    descriptions: dict[str, str] = {}
    for key, val_node, _ in command_nodes._pairs(desc_node, said):
        if val_node.type == "string":
            try:
                descriptions[key] = json.loads(said(val_node))
            except ValueError:
                continue

    raw_entries: dict[str, tuple[int, list[tuple[int, str]]]] = {}
    plugin_names: set[str] = set()
    for name, val_node, pair_line in command_nodes._pairs(scripts_node, said):
        if not name:
            continue
        if val_node.type == "string":
            try:
                raw_entries[name] = (pair_line, [(pair_line, json.loads(said(val_node)))])
                plugin_names.discard(name)
            except ValueError:
                continue
        elif val_node.type == "array":
            items: list[tuple[int, str]] = []
            for child in val_node.named_children:
                if child.type == "string":
                    try:
                        items.append((command_nodes._line(child), json.loads(said(child))))
                    except ValueError:
                        continue
            raw_entries[name] = (pair_line, items)
            plugin_names.discard(name)
        else:
            # Plugin-owned script maps such as Symfony Flex `"auto-scripts": {...}` are not callable shell scripts.
            raw_entries.pop(name, None)
            plugin_names.add(name)

    script_names = set(raw_entries)
    scripts: dict[str, dict] = {}
    for name, (pair_line, step_rows) in raw_entries.items():
        runs = [(at, raw) for at, raw in step_rows if raw.strip()]
        actions = [
            act for _, raw in step_rows
            if (act := _classify_step(raw, script_names, plugin_names)) is not None
        ]
        refs = [act[1] for act in actions if act[0] == "ref"]
        opens = ["${…}"] if any("${" in raw for _, raw in runs) else []
        desc = descriptions.get(name)
        scripts[name] = {
            "name": name,
            "line": pair_line,
            "runs": runs,
            "actions": actions,
            "needs": list(dict.fromkeys(refs)),
            "opens": opens,
            "lifecycle": name in LIFECYCLE_EVENTS,
            "description": desc.strip() if isinstance(desc, str) and desc.strip() else None,
        }
    return scripts, command_nodes._errors(root)


def nodes_of(file: str, text: str) -> tuple[list[dict], list[str]]:
    """Build `command_nodes` entries for user-callable Composer scripts, excluding installer/lifecycle event hooks."""
    from daodan.core.premap import command_nodes

    scripts, gaps = parse_scripts(file, text)
    nodes: list[dict] = []
    for name, spec in scripts.items():
        if spec["lifecycle"] or not spec["runs"] or not _valid_argv(["composer", "run-script", name]):
            continue
        more = {"description": spec["description"]} if spec["description"] else {}
        nodes.append(command_nodes._node(
            file, spec["line"], name, ["composer", "run-script", name], spec["runs"],
            needs=spec["needs"], opens=spec["opens"], **more,
        ))
    return nodes, gaps


def _normalize_program_words(words: list[str]) -> list[str]:
    out = list(words)
    if out and out[0] == "@php":
        out[0] = "php"
    elif out and out[0] == "@composer":
        out[0] = "composer"
    argv = list(npm_tests._program(out))
    if argv and argv[0] == "@php":
        argv[0] = "php"
    elif argv and argv[0] == "@composer":
        argv[0] = "composer"
    return argv


def _unwrap_php(words: list[str]) -> tuple[bool, list[str], list[str]]:
    """If `words` starts a PHP interpreter, return `(True, php_flags, remaining_script_and_args)`."""
    if not words or not _is_php_program(PurePosixPath(words[0]).name):
        return False, [], words
    php_flags: list[str] = []
    i = 1
    while i < len(words) and words[i].startswith("-"):
        flag = words[i]
        if flag == "--":
            i += 1
            break
        if flag in ("-f", "--file") and i + 1 < len(words):
            php_flags.append(flag)
            return True, php_flags, words[i + 1:]
        if flag.startswith("--file="):
            php_flags.append("--file")
            return True, php_flags, [flag.removeprefix("--file="), *words[i + 1:]]
        if flag in ("-S", "--server"):
            bind = words[i + 1] if i + 1 < len(words) else ""
            php_flags.extend([flag, bind] if bind else [flag])
            i += 2
            continue
        if flag.startswith(("-S", "--server=")) and flag != "-S":
            php_flags.append(flag)
            i += 1
            continue
        if flag in PHP_INLINE_OR_INFO_FLAGS or flag.startswith("--run="):
            php_flags.extend(words[i:])
            return True, php_flags, []
        if flag in PHP_VALUED_FLAGS:
            php_flags.extend(words[i:i + 2])
            i += 2
        elif flag.startswith(("-c", "-d", "-z")) and len(flag) > 2 and not flag.startswith("--"):
            php_flags.append(flag)
            i += 1
        else:
            php_flags.append(flag)
            i += 1
    return True, php_flags, words[i:]


def _php_has_builtin_server(php_flags: list[str]) -> bool:
    return any(f in ("-S", "--server") or f.startswith(("-S", "--server=")) for f in php_flags)


def _unwrap_composer_exec(words: list[str]) -> list[str]:
    """Unwrap `composer exec [options] [--] <binary> [args...]` to `[<binary>, args...]`, or return `words`."""
    if not words or PurePosixPath(words[0]).name not in COMPOSER_PROGRAMS:
        return words
    i = 1
    while i < len(words) and words[i].startswith("-"):
        opt = words[i]
        if opt in COMPOSER_STOP or opt.startswith("--version="):
            return []
        if opt == "--":
            i += 1
            break
        if "=" not in opt and opt in COMPOSER_VALUED:
            i += 2
        else:
            i += 1
    if i >= len(words) or words[i] != "exec":
        return words
    j = i + 1
    while j < len(words) and words[j].startswith("-"):
        opt = words[j]
        if opt in COMPOSER_STOP:
            return []
        if opt == "--":
            j += 1
            break
        if "=" not in opt and opt in COMPOSER_VALUED:
            j += 2
        else:
            j += 1
    return words[j:]


def _declares_pest(manifest: dict | None) -> bool:
    if not isinstance(manifest, dict):
        return False
    packages = {
        str(name).lower()
        for section in ("require", "require-dev")
        for name in _table(manifest.get(section))
    }
    return "pestphp/pest" in packages


def runner_of(words: list[str], manifest: dict | None = None) -> tuple[str, list[str], int] | None:
    """If `words` starts a PHPUnit or Pest test suite, return `(runner, normalized_argv, extra_arg_count)`."""
    argv = _normalize_program_words(words)
    if not argv:
        return None
    unwrapped = _unwrap_composer_exec(argv)
    if not unwrapped:
        return None
    is_php, php_flags, after_php = _unwrap_php(unwrapped)
    if is_php:
        if not after_php or _php_has_builtin_server(php_flags):
            return None
        unwrapped = _unwrap_composer_exec(after_php)
        if not unwrapped:
            return None
    prog = PurePosixPath(unwrapped[0]).name
    tail = unwrapped[1:]
    if prog in PHPUNIT_BINARIES:
        return test_runners.PHPUNIT_RUNNER, argv, len(tail)
    if prog in PEST_BINARIES:
        return test_runners.PEST_RUNNER, argv, len(tail)
    if prog == "artisan":
        sub_idx = next((idx for idx, word in enumerate(tail) if not word.startswith("-")), None)
        if sub_idx is not None and tail[sub_idx] == "test":
            chosen = test_runners.PEST_RUNNER if _declares_pest(manifest) else test_runners.PHPUNIT_RUNNER
            return chosen, argv, len(tail) - (sub_idx + 1)
    return None


def _endless(runner: str, words: list[str]) -> bool:
    flags = {word.partition("=")[0] for word in words if word.startswith("-") and not word.endswith("=false")}
    return bool(flags & WATCH.get(runner, set()))


def _is_start_cmd(words: list[str], manifest: dict | None = None) -> bool:
    """Whether `words` launches an application or development server rather than a test runner, linter or setup cmd."""
    argv = _normalize_program_words(words)
    if not argv or runner_of(argv, manifest) is not None:
        return False
    is_php, php_flags, after_php = _unwrap_php(argv)
    if is_php:
        if _php_has_builtin_server(php_flags):
            return True
        if not after_php:
            return False
        target_words = _unwrap_composer_exec(after_php)
    else:
        target_words = _unwrap_composer_exec(argv)
    if not target_words:
        return False
    prog = PurePosixPath(target_words[0]).name
    tail = target_words[1:]
    if prog in SHELL_UTILITIES or prog in NOT_STARTS or prog in COMPOSER_PROGRAMS:
        return False
    sub = next((word for word in tail if not word.startswith("-")), None)
    if prog == "artisan":
        return sub is not None and sub not in ARTISAN_NON_STARTS and not sub.startswith(ONE_SHOT_PREFIXES)
    if prog == "console":
        if sub is None or sub in ARTISAN_NON_STARTS or sub.startswith(ONE_SHOT_PREFIXES):
            return False
        return sub.startswith(("server:", "messenger:consume"))
    if prog == "symfony":
        if sub in ("serve", "server:start", "local:server:start"):
            return True
        if sub in ("console", "php"):
            return _is_start_cmd(tail[tail.index(sub):], manifest)
        return False
    if (prog == "node" and "--test" in tail) or sub == "test":
        return False
    return True


def _valid_port(text: str) -> int | None:
    if text.isdigit():
        value = int(text)
        if 1 <= value <= 65535:
            return value
    return None


def _port_of(commands: list[tuple[dict[str, str], list[str]]]) -> int | None:
    """Extract a literal port from `PORT=N`, `php -S host:PORT`, `--port=N`, `--port N` or `-p N`."""
    for env_map, raw_words in commands:
        if (env_port := _valid_port(env_map.get("PORT", ""))) is not None:
            return env_port
        argv = _normalize_program_words(raw_words)
        if not argv:
            continue
        is_php, php_flags, after_php = _unwrap_php(argv)
        for idx, flag in enumerate(php_flags):
            bind = ""
            if flag in ("-S", "--server") and idx + 1 < len(php_flags):
                bind = php_flags[idx + 1]
            elif flag.startswith("-S") and len(flag) > 2 and not flag.startswith("--"):
                bind = flag[2:]
            elif flag.startswith("--server="):
                bind = flag.removeprefix("--server=")
            if bind and "$" not in bind and "`" not in bind:
                host, sep, port_str = bind.rpartition(":")
                if sep and host and (found := _valid_port(port_str)) is not None:
                    return found
        scan_args = after_php if is_php else argv[1:]
        for idx, arg in enumerate(scan_args):
            if arg.startswith("--port=") and (found := _valid_port(arg[7:])) is not None:
                return found
            if arg in ("--port", "-p") and idx + 1 < len(scan_args) and (found := _valid_port(scan_args[idx + 1])) is not None:
                return found
    return None


def invocation(words: list[str]) -> tuple[str | None, str, list[str]] | None:
    """If `words` invokes a Composer script (`composer <script>`, `composer run <script>`,
    `composer run-script <script>`, `php composer.phar <script>`), return `(directory_override, script_name, args)`."""
    argv = _normalize_program_words(words)
    if not argv:
        return None
    is_php, php_flags, after_php = _unwrap_php(argv)
    if is_php:
        if not after_php or _php_has_builtin_server(php_flags):
            return None
        argv = after_php
    if PurePosixPath(argv[0]).name not in COMPOSER_PROGRAMS:
        return None

    rest = argv[1:]
    directory: str | None = None
    i = 0
    while i < len(rest) and rest[i].startswith("-"):
        opt = rest[i]
        if opt in COMPOSER_STOP or opt.startswith("--version="):
            return None
        if opt == "--":
            i += 1
            break
        if opt in ("-d", "--working-dir"):
            if i + 1 >= len(rest):
                return None
            directory = rest[i + 1]
            i += 2
        elif opt.startswith(("--working-dir=", "-d=")):
            directory = opt.partition("=")[2]
            i += 1
        elif opt.startswith("-d") and not opt.startswith("--") and len(opt) > 2:
            directory = opt[2:]
            i += 1
        elif "=" not in opt and opt in COMPOSER_VALUED:
            i += 2
        else:
            i += 1

    if i >= len(rest) or not rest[i] or rest[i].startswith("-"):
        return None
    sub = rest[i]
    tail = rest[i + 1:]

    if sub in ("run", "run-script"):
        j = 0
        while j < len(tail) and tail[j].startswith("-"):
            opt = tail[j]
            if opt in COMPOSER_STOP:
                return None
            if opt == "--":
                j += 1
                break
            if opt in ("-d", "--working-dir"):
                if j + 1 >= len(tail):
                    return None
                directory = tail[j + 1]
                j += 2
            elif opt.startswith(("--working-dir=", "-d=")):
                directory = opt.partition("=")[2]
                j += 1
            elif opt.startswith("-d") and not opt.startswith("--") and len(opt) > 2:
                directory = opt[2:]
                j += 1
            elif "=" not in opt and opt in (*COMPOSER_VALUED, *COMPOSER_RUN_VALUED):
                j += 2
            else:
                j += 1
        if j >= len(tail) or not tail[j] or tail[j].startswith("-"):
            return None
        script_name = tail[j]
        rem = tail[j + 1:]
    elif sub in COMPOSER_BUILTINS:
        return None
    else:
        script_name = sub
        rem = tail

    extra_args: list[str] = []
    k = 0
    while k < len(rem):
        opt = rem[k]
        if opt in COMPOSER_STOP:
            return None
        if opt == "--":
            extra_args.extend(rem[k + 1:])
            break
        if opt in ("-d", "--working-dir"):
            if k + 1 >= len(rem):
                return None
            directory = rem[k + 1]
            k += 2
        elif opt.startswith(("--working-dir=", "-d=")):
            directory = opt.partition("=")[2]
            k += 1
        elif opt.startswith("-d") and not opt.startswith("--") and len(opt) > 2:
            directory = opt[2:]
            k += 1
        elif opt.startswith("-"):
            k += 2 if ("=" not in opt and opt in (*COMPOSER_VALUED, *COMPOSER_RUN_VALUED)) else 1
        else:
            extra_args.append(opt)
            k += 1

    if directory and ("$" in directory or "`" in directory):
        return None
    return directory, script_name, extra_args


def _nearest_manifest(cwd: str, read) -> dict | None:
    cur = posixpath.normpath(cwd or ".")
    if cur.startswith(("/", "..")):
        return None
    chain = [cur]
    while cur not in (".", ""):
        cur = posixpath.dirname(cur) or "."
        chain.append(cur)
    for folder in chain:
        rel = "composer.json" if folder == "." else f"{folder}/composer.json"
        body = read(rel)
        if body is None:
            continue
        try:
            data = json.loads(body)
        except (ValueError, RecursionError):
            continue
        if isinstance(data, dict):
            return data
    return None


def ci_runner(words: list[str], cwd: str, read) -> str | None:
    """Identify a direct PHPUnit/Pest test command in CI (`./vendor/bin/phpunit`, `php artisan test`, `vendor/bin/pest`)."""
    hit = runner_of(words, _nearest_manifest(cwd, read))
    return hit[0] if hit is not None else None


def expand(words: list[str], cwd: str, read) -> list[tuple[str, dict[str, str], str]]:
    """Expand a Composer script CLI invocation in `cwd` into `[(effective_cwd, env_vars, shell_command_text)]`."""
    parsed = invocation(words)
    if parsed is None:
        return []
    dir_override, root_script, extra_args = parsed
    base_cwd = posixpath.normpath(posixpath.join(cwd or ".", dir_override)) if dir_override else posixpath.normpath(cwd or ".")
    if base_cwd.startswith(("/", "..")):
        return []
    rel = "composer.json" if base_cwd == "." else f"{base_cwd}/composer.json"
    body = read(rel)
    if body is None:
        return []
    try:
        manifest = json.loads(body)
    except (ValueError, RecursionError):
        return []
    if not isinstance(manifest, dict):
        return []
    scripts, _ = parse_scripts(rel, body)
    if root_script not in scripts or scripts[root_script]["lifecycle"]:
        return []

    def neighbours(name: str) -> list[str]:
        spec = scripts.get(name)
        if not spec or spec["lifecycle"]:
            return []
        out = [target for target in spec["needs"] if target in scripts and not scripts[target]["lifecycle"]]
        for act in spec["actions"]:
            if act[0] == "cmd":
                for _, cmd_words in shell.commands(act[1]) or ():
                    sub = invocation(cmd_words)
                    if sub is not None and sub[0] in (None, ".") and sub[1] in scripts and not scripts[sub[1]]["lifecycle"]:
                        out.append(sub[1])
        return out

    reachable = set(graph_algorithms.breadth_first_search([root_script], neighbours, limit=DEPTH)) | {root_script}
    emitted: list[tuple[str, dict[str, str], str]] = []
    visiting: set[str] = set()
    active_env: dict[str, str] = {}

    def walk(name: str, call_args: list[str], depth: int) -> None:
        if depth > DEPTH or name not in reachable or name in visiting:
            return
        spec = scripts.get(name)
        if not spec or spec["lifecycle"]:
            return
        visiting.add(name)
        try:
            exec_actions = [act for act in spec["actions"] if act[0] in ("ref", "cmd")]
            single = len(exec_actions) == 1
            for act in spec["actions"]:
                kind = act[0]
                if kind == "putenv":
                    _, key, val = act
                    if key:
                        if val is None:
                            active_env.pop(key, None)
                        else:
                            active_env[key] = val
                elif kind == "ref":
                    _, target, ref_extra = act
                    forwarded = [*ref_extra, *(call_args if single else ())]
                    walk(target, forwarded, depth + 1)
                elif kind == "cmd":
                    cmd_text = act[1]
                    simple = shell.commands(cmd_text) or []
                    has_sibling = any(
                        (sub := invocation(sub_words)) is not None
                        and sub[0] in (None, ".")
                        and sub[1] in scripts
                        and not scripts[sub[1]]["lifecycle"]
                        for _, sub_words in simple
                    )
                    if has_sibling:
                        sub_folder = "."
                        single_cmd = single and len(simple) == 1
                        for sub_env, sub_words in simple:
                            if sub_words[:1] == ["cd"]:
                                moved = shell.chdir(sub_words, sub_folder)
                                if moved is not None:
                                    sub_folder = moved
                                continue
                            words = [*sub_words, *call_args] if call_args and single_cmd else list(sub_words)
                            if sub_folder == ".":
                                sub = invocation(words)
                                if (sub is not None and sub[0] in (None, ".")
                                        and sub[1] in scripts and not scripts[sub[1]]["lifecycle"]):
                                    prev_env = dict(active_env)
                                    active_env.update(sub_env)
                                    try:
                                        walk(sub[1], sub[2], depth + 1)
                                    finally:
                                        active_env.clear()
                                        active_env.update(prev_env)
                                    continue
                            target_cwd = posixpath.normpath(posixpath.join(base_cwd, sub_folder))
                            if not target_cwd.startswith(("/", "..")):
                                emitted.append((target_cwd, {**active_env, **sub_env}, shlex.join(words)))
                        continue
                    line = f"{cmd_text} {shlex.join(call_args)}" if call_args and single else cmd_text
                    emitted.append((base_cwd, dict(active_env), line))
        finally:
            visiting.discard(name)

    walk(root_script, extra_args, 0)
    return emitted


def _resolved_steps(
    root_name: str,
    scripts: dict[str, dict],
    parsed_cmds: dict[tuple[str, int], list[tuple[dict, list[str]]]],
) -> list[tuple[str, dict[str, str], list[str]]]:
    """Expand callable script `root_name` into `[(relative_folder, env_map, words)]` with cycle protection."""
    out: list[tuple[str, dict[str, str], list[str]]] = []
    visiting: set[str] = set()
    active_env: dict[str, str] = {}

    def walk(name: str, call_args: list[str], depth: int) -> None:
        if depth > DEPTH or name in visiting:
            return
        spec = scripts.get(name)
        if not spec or spec["lifecycle"]:
            return
        visiting.add(name)
        try:
            exec_actions = [act for act in spec["actions"] if act[0] in ("ref", "cmd")]
            single_action = len(exec_actions) == 1
            for idx, act in enumerate(spec["actions"]):
                kind = act[0]
                if kind == "putenv":
                    _, key, val = act
                    if key:
                        if val is None:
                            active_env.pop(key, None)
                        else:
                            active_env[key] = val
                elif kind == "ref":
                    _, target, ref_extra = act
                    walk(target, [*ref_extra, *(call_args if single_action else ())], depth + 1)
                elif kind == "cmd":
                    steps = parsed_cmds.get((name, idx))
                    if steps is None:
                        continue
                    folder = "."
                    single_cmd = single_action and len(steps) == 1
                    for assigned, raw_words in steps:
                        if raw_words[:1] == ["cd"]:
                            moved = shell.chdir(raw_words, folder)
                            if moved is not None:
                                folder = moved
                            continue
                        words = [*raw_words, *call_args] if call_args and single_cmd else list(raw_words)
                        if folder == ".":
                            sub = invocation(words)
                            if (sub is not None and sub[0] in (None, ".")
                                    and sub[1] in scripts and not scripts[sub[1]]["lifecycle"]):
                                prev_env = dict(active_env)
                                active_env.update(assigned)
                                try:
                                    walk(sub[1], sub[2], depth + 1)
                                finally:
                                    active_env.clear()
                                    active_env.update(prev_env)
                                continue
                        out.append((folder, {**active_env, **assigned}, words))
        finally:
            visiting.discard(name)

    walk(root_name, [], 0)
    return out


def _script_runners(
    steps: list[tuple[str, dict[str, str], list[str]]],
    manifest: dict,
) -> list[tuple[str, str, list[str], int]]:
    found: list[tuple[str, str, list[str], int]] = []
    for folder, _, words in steps:
        if hit := runner_of(words, manifest):
            runner, argv, arg_count = hit
            if _valid_argv(argv):
                found.append((folder, runner, argv, arg_count))
    return found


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
    inventory = context.inventory
    tests: list[dict] = []
    starts: list[dict] = []
    gaps: list[dict] = []

    for rel in inventory.files:
        if PurePosixPath(rel).name != "composer.json" or is_template_path(rel) or _is_vendored(rel, context):
            continue
        root = PurePosixPath(rel).parent.as_posix()
        text = inventory.text(rel)
        try:
            manifest = json.loads(text)
            if not isinstance(manifest, dict):
                raise ValueError("not an object")
        except (ValueError, RecursionError):
            gaps.append({
                "kind": "manifest_unreadable",
                "path": rel,
                "detail": f"Cannot read {rel} as a JSON object. Check the file syntax and refresh the snapshot.",
            })
            continue

        scripts, _ = parse_scripts(rel, text)
        if not scripts:
            continue

        parsed_cmds: dict[tuple[str, int], list[tuple[dict, list[str]]]] = {}
        for name, spec in scripts.items():
            if spec["lifecycle"]:
                continue
            for idx, act in enumerate(spec["actions"]):
                if act[0] == "cmd":
                    parsed = shell.package_script(act[1], f"{rel}#scripts.{name}", gaps)
                    if parsed is not None:
                        parsed_cmds[(name, idx)] = parsed

        expanded: dict[str, list[tuple[str, dict[str, str], list[str]]]] = {
            name: _resolved_steps(name, scripts, parsed_cmds)
            for name, spec in scripts.items()
            if not spec["lifecycle"]
        }

        # 1. Test suites (`tests` facet): `"test"` first, then other callable non-lifecycle scripts for uncovered `(folder, runner)`.
        declared_slots: list[tuple[str, str]] = []
        if "test" in expanded:
            seen_in_test: set[tuple[str, str]] = set()
            for where, runner, argv, _ in _script_runners(expanded["test"], manifest):
                if (where, runner) not in seen_in_test and not _endless(runner, argv):
                    seen_in_test.add((where, runner))
                    declared_slots.append((where, runner))
                    target_root = posixpath.normpath(posixpath.join(root, where))
                    tests.append({
                        "root": target_root,
                        "runner": runner,
                        "argv": argv,
                        "declared_in": f"{rel}#scripts.test",
                        "args": [],
                    })

        other_candidates: dict[tuple[str, str], dict[str, tuple[list[str], int]]] = {}
        for name in sorted(expanded):
            if name == "test":
                continue
            for where, runner, argv, arg_count in _script_runners(expanded[name], manifest):
                if (where, runner) not in declared_slots:
                    other_candidates.setdefault((where, runner), {}).setdefault(name, (argv, arg_count))

        for (where, runner), found in sorted(other_candidates.items()):
            plain = sorted(
                (count, name, argv)
                for name, (argv, count) in found.items()
                if not _endless(runner, argv)
            )
            target_root = posixpath.normpath(posixpath.join(root, where))
            if plain:
                _, best_name, best_argv = plain[0]
                tests.append({
                    "root": target_root,
                    "runner": runner,
                    "argv": best_argv,
                    "declared_in": f"{rel}#scripts.{best_name}",
                    "args": [],
                })
            else:
                names = sorted(found)
                shown = ", ".join(names[:6]) + (f" and {len(names) - 6} more" if len(names) > 6 else "")
                why = "its `test` script names no PHP test runner" if "test" in expanded else "the manifest declares no `test` script"
                gaps.append({
                    "kind": "tests_not_declared",
                    "path": rel,
                    "runner": runner,
                    "scripts": names,
                    "detail": (
                        f"{rel}: {shown} start{'s' if len(names) == 1 else ''} {runner} in {target_root} only in "
                        f"watch mode, a run that never ends, and {why}. Declare a script that runs the suite once."
                    ),
                })

        # 2. Dev and start servers (`starts` facet) from callable `dev`, `serve` and `start` scripts.
        for name in START_SCRIPTS:
            steps = expanded.get(name)
            if not steps or not _valid_argv(["composer", "run-script", name]):
                continue
            cmds = [(env_map, words) for _, env_map, words in steps]
            if not any(_is_start_cmd(words, manifest) for _, words in cmds):
                continue
            starts.append({
                "root": root,
                "mode": "dev" if name == "dev" else "start",
                "runner": "composer",
                "argv": ["composer", "run-script", name],
                "declared_in": f"{rel}#scripts.{name}",
                "port": _port_of(cmds),
                "needs_build": False,
            })

    if not tests and not starts and not gaps:
        return None
    facts = {
        key: sorted(items, key=lambda item: (item["root"], item["declared_in"]))
        for key, items in (("tests", tests), ("starts", starts))
        if items
    }
    return {"facts": facts, "gaps": gaps}
