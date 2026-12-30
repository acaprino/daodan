"""Source: Turborepo's own resolved task graph, `turbo run <tasks...> --dry=json`, run in Daodan's container.

Reads root `turbo.json` / `turbo.jsonc` files (skipping package-level configs that extend `//`) using tree-sitter JSON,
runs `./node_modules/.bin/turbo run <tasks...> --dry=json` once per workspace root (on the packages restored by
`container_runner.TOOLS["turbo"]`), and the dry run of the command of each stated root script whose only command is a
Turborepo run (as npm-tests reads it, with no `pre` or `post` script), `--dry=json` before the `--` of the arguments
it passes to the tasks, and emits:
- `command_files` on the root `turbo.json`/`turbo.jsonc` (with declaration lines from `command_nodes._turbo`) and on
  each workspace member's `package.json` (`npx --no turbo run <taskId>`, with `needs` from `dependencies`),
- `builds` for runnable `build` tasks,
- `starts` for persistent `dev`/`start`/`serve` tasks whose command starts a process (`npm_start._is_start`),
- `tests` for non-persistent runnable `test` tasks (`runner="turbo-run"`, run via `npx --no turbo run <taskId>`) that
  depend on other tasks (`^build`), or whose package's `test` script no earlier source states (npm-tests reads it: a
  task with no dependency runs once, through it),
- a `tests_run_elsewhere` gap for each stated command whose suites those runs run: a package's `test` script its
  `turbo-run` runs, and a root script whose only command is a Turborepo run, where Turborepo's answer to that command
  lists only `test` tasks the dry run lists, each with a run of its own, and the tasks they depend on, and gives them
  no arguments (`cliArguments`). Step 7 does not run it again unless it starts Playwright or Bun
  (`dynamic/javascript.PREPARED`). A root script that runs anything beside them, or whose tasks Turborepo gives
  arguments, runs as written: their own runs do not get those arguments.
"""
from __future__ import annotations

import json
import posixpath
import shlex
from pathlib import PurePosixPath

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import graph_algorithms
from daodan.core.premap import command_nodes, npm_lock, npm_start, npm_tests, shell

NAME, VERSION, RANK = "turbo", "daodan/premap/v6", "model"
COMMAND_NODES = True
CONFIGS = command_nodes.TURBOFILES
PACKAGE = "package.json"
PROJECT_FILES = {"turborepo": CONFIGS, "npm": PACKAGE}
COMMAND_MANIFESTS = CONFIGS
MODEL_FACETS = ("starts", "builds", "tests")
CLI = ("npx", "--no", "turbo")
ENV = {"TURBO_TELEMETRY_DISABLED": "1", "npm_config_offline": "true"}


def _root_tasks(text: str) -> tuple[bool, list[str], dict[str, int]]:
    """Return `(is_root_config, task_names, {task_name: line})` from a `turbo.json`/`turbo.jsonc` text."""
    try:
        root, said, _ = command_nodes._tree("json", text)
    except LookupError:
        return False, [], {}
    top = next((part for part in root.named_children if part.type == "object"), None)
    if top is None:
        return False, [], {}
    fields = {key: value for key, value, _ in command_nodes._pairs(top, said)}
    if "//" in command_nodes.json_strings(fields.get("extends"), said):
        return False, [], {}
    section = fields.get("tasks") or fields.get("pipeline")
    lines = {name: line for name, _, line in command_nodes._pairs(section, said)}
    return True, list(lines), lines


def _config_files(context) -> list[tuple[str, str, list[str], dict[str, int]]]:
    """Root Turborepo config files `(folder, rel, task_names, task_lines)` ordered shallowest first."""
    found: dict[str, tuple[str, list[str], dict[str, int]]] = {}
    for rel in sorted(context.inventory.files, key=lambda p: (p.count("/"), p)):
        if PurePosixPath(rel).name not in CONFIGS:
            continue
        folder = posixpath.dirname(rel) or "."
        if folder in found:
            continue  # turbo.json takes precedence over turbo.jsonc in the same folder
        is_root, tasks, lines = _root_tasks(context.inventory.text(rel) or "")
        if is_root and tasks:
            found[folder] = (rel, tasks, lines)
    return [(folder, rel, tasks, lines) for folder, (rel, tasks, lines) in found.items()]


def _dry(folder: str, words: list[str]) -> NativeCommand:
    """Turborepo's dry run of `turbo <words>`, `--dry=json` before `--`: Turborepo passes what follows to the tasks."""
    at = words.index("--") if "--" in words else len(words)
    return {"tool": NAME, "argv": ["./node_modules/.bin/turbo", *words[:at], "--dry=json", *words[at:]], "cwd": folder,
            "env": ENV, "phase": "execute"}


def commands(context: FactContext) -> list[NativeCommand] | None:
    configs = _config_files(context)
    if not configs:
        return None
    return [*(_dry(folder, ["run", *tasks]) for folder, _rel, tasks, _lines in configs),
            *(query for _, query in _scripted(context, {folder for folder, *_ in configs}))]


def _task_root(workspace: str, directory: str | None) -> str | None:
    raw = (directory or "").strip().replace("\\", "/")
    if raw in ("", "."):
        return workspace
    if raw.startswith("/"):
        return None
    rel = posixpath.normpath(posixpath.join(workspace, raw))
    return None if rel == ".." or rel.startswith("../") else rel


def _only_turbo(context: FactContext, test: dict) -> list[str] | None:
    """The words after `turbo` where `npm run` of the script the entry declares runs one command, a Turborepo run, as
    npm-tests reads it: the script is one step, and no `pre` or `post` script runs with it."""
    name = test["declared_in"].partition("#scripts.")[2]
    scripts = (npm_lock.manifests(context).get(test["root"]) or {}).get("scripts") or {}
    if f"pre{name}" in scripts or f"post{name}" in scripts or not isinstance(scripts.get(name), str):
        return None
    steps = shell.package_script(scripts[name], test["declared_in"], []) or []
    hits = npm_tests._runners(steps, {}) if len(steps) == 1 else []
    return hits[0][2][1:] if [hit[1] for hit in hits] == ["turbo"] else None


def _scripted(context: FactContext, folders: set[str]) -> list[tuple[dict, NativeCommand]]:
    """Each stated script of a workspace root in `folders` whose only command is a Turborepo run (`_only_turbo`), with
    Turborepo's dry run of that command: its answer lists the tasks the script runs."""
    return [(test, _dry(root, words)) for test in context.stated.get("tests", ())
            if test.get("runner") == "turbo" and not test.get("argv")
            and (root := posixpath.normpath(test["root"])) in folders and (words := _only_turbo(context, test))]


def _needs(item: dict) -> list[str]:
    """The task ids a dry run's task depends on."""
    return [task_id for task_id in item.get("dependencies") or () if isinstance(task_id, str)]


def _tasks(answer: CommandResult) -> tuple[list[dict], dict[str, list[str]]] | None:
    """The tasks a dry run lists that run a command (a package without the script is `<NONEXISTENT>`), and the task ids
    each task it lists depends on, `<NONEXISTENT>` ones included: Turborepo runs what they depend on. None where
    Turborepo gives no answer."""
    try:
        document = json.loads(answer["stdout"]) if answer["returncode"] == 0 else None
    except ValueError:
        return None
    if not isinstance(document, dict) or not isinstance(document.get("tasks"), list):
        return None
    listed = [item for item in document["tasks"]
              if isinstance(item, dict) and isinstance(item.get("taskId"), str) and item["taskId"]]
    return ([item for item in listed
             if isinstance(item.get("command"), str) and item["command"].strip() and item["command"] != "<NONEXISTENT>"
             and isinstance(item.get("task"), str) and item["task"]],
            {item["taskId"]: _needs(item) for item in listed})


def _said(answer: CommandResult) -> str:
    """The end of what a dry run that gave no answer printed."""
    return quoted(answer["stderr"] or answer["stdout"])[-400:]


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    by_folder = {folder: (rel, tasks, lines) for folder, rel, tasks, lines in _config_files(context)}
    stated = {test.get("declared_in"): test for test in context.stated.get("tests", ())}
    listings: dict[str, dict] = {}
    listed: dict[str, set[str]] = {}  # each workspace's test tasks, each with a run of its own
    starts, builds, tests, gaps = [], [], [], []
    for query, answer in zip(commands[:len(by_folder)], results):
        workspace = query["cwd"]
        marker, declared_tasks, root_lines = by_folder.get(
            workspace, (posixpath.normpath(posixpath.join(workspace, "turbo.json")), [], {}))
        parsed = _tasks(answer)
        if parsed is None:
            gaps.append({"kind": "model_failed", "path": marker,
                         "detail": f"turbo run --dry=json failed (status {answer['returncode']}): {_said(answer)}"})
            continue
        items, needs = parsed

        if marker in context.inventory.headers:
            try:
                static_nodes, _, _ = command_nodes.read(marker, context.inventory.text(marker) or "")
                root_partial = False
            except (ValueError, LookupError):
                static_nodes, root_partial = [], True
                gaps.append({"kind": "model_partial", "path": marker,
                             "detail": "Static Turborepo command lines unavailable."})
            by_name = {node["name"]: node for node in static_nodes}
            root_listing = listings.setdefault(marker, {"path": marker, "nodes": [], "partial": False})
            if root_partial:
                root_listing["partial"] = True
            for name in declared_tasks:
                declared = by_name.get(name)
                node = command_nodes.tool_node(marker, marker, root_lines.get(name), name, [*CLI, "run", name],
                                               declared=declared)
                root_listing["nodes"].append({**node, "root": workspace})

        pkg_lines_cache: dict[str, dict] = {}
        seen_builds: set[tuple[str, str]] = set()
        seen_starts: set[tuple[str, str]] = set()
        seen_tests: set[tuple[str, str]] = set()
        ran = listed.setdefault(workspace, set())

        for item in items:
            cmd, task_id, task_name = item["command"], item["taskId"], item["task"]
            root = _task_root(workspace, item.get("directory"))
            if root is None:
                continue
            pkg_rel = posixpath.normpath(posixpath.join(root, PACKAGE))
            deps = needs[task_id]
            if pkg_rel in context.inventory.headers:
                if pkg_rel not in pkg_lines_cache:
                    try:
                        pkg_lines_cache[pkg_rel] = command_nodes.json_lines(context.inventory.text(pkg_rel) or "{}")
                    except (ValueError, LookupError):
                        pkg_lines_cache[pkg_rel] = {}
                        gaps.append({"kind": "model_partial", "path": pkg_rel,
                                     "detail": "JSON declaration lines unavailable for Turborepo package scripts."})
                line = pkg_lines_cache[pkg_rel].get(("scripts", task_name))
                listing = listings.setdefault(pkg_rel, {"path": pkg_rel, "nodes": [], "partial": False})
                if line is None:
                    listing["partial"] = True
                node = command_nodes.tool_node(pkg_rel, pkg_rel, line, f"turbo:{task_id}", [*CLI, "run", task_id],
                                               needs=deps or None)
                listing["nodes"].append({**node, "root": workspace})

            resolved = item.get("resolvedTaskDefinition")
            persistent = bool(resolved.get("persistent")) if isinstance(resolved, dict) else False
            declared_in = f"{marker}#tasks.{task_id}"

            if task_name == "build" and not persistent and (root, declared_in) not in seen_builds:
                seen_builds.add((root, declared_in))
                builds.append({"root": root, "runner": CLI[0], "argv": [*CLI, "run", task_id],
                               "declared_in": declared_in})
            elif persistent and task_name in ("dev", "start", "serve") and (root, declared_in) not in seen_starts:
                parsed = npm_start._commands(cmd, declared_in, gaps)
                if parsed is not None and any(npm_start._is_start(n, args) for _, n, args in parsed):
                    seen_starts.add((root, declared_in))
                    starts.append({"root": root, "mode": "dev" if task_name in ("dev", "serve") else "start",
                                   "runner": CLI[0], "argv": [*CLI, "run", task_id], "declared_in": declared_in,
                                   "port": npm_start._port(parsed), "needs_build": False})
            elif task_name == "test" and not persistent and (root, declared_in) not in seen_tests:
                seen_tests.add((root, declared_in))
                ran.add(task_id)
                script = f"{pkg_rel}#scripts.test"
                if script in stated and not deps:
                    continue  # it runs only the package's script, which npm-tests states
                # Runner `"turbo-run"` stays outside `JAVASCRIPT_RUNNERS` so `dynamic.scripted()` runs the full
                # `npx --no turbo run <taskId>` command (including `^build` dependencies) under V8 recording.
                tests.append({"root": root, "runner": "turbo-run", "argv": [*CLI, "run", task_id],
                              "declared_in": declared_in, "args": []})
                if script in stated:
                    gaps.append({"kind": "tests_run_elsewhere", "path": script,
                                 "detail": f"{script}: Turborepo runs it as {task_id} with `npx --no turbo run "
                                           f"{task_id}`, after the tasks it depends on ({', '.join(deps)}); step 7 "
                                           "does not run the script again unless it starts Playwright or Bun"})

    # a root script that runs only test tasks with a run of their own, and what they depend on, would repeat them; one
    # that runs more, or gives them arguments their own runs do not get, keeps its run, or what it runs would run nowhere
    for (test, query), answer in zip(_scripted(context, set(by_folder)), results[len(by_folder):]):
        parsed = _tasks(answer)
        if parsed is None:
            gaps.append({"kind": "model_failed", "path": test["declared_in"],
                         "detail": f"turbo {shlex.join(query['argv'][1:])} failed (status {answer['returncode']}): "
                                   f"{_said(answer)}; the script runs as written"})
            continue
        items, deps = parsed
        runs = {item["taskId"] for item in items}
        own = sorted(listed.get(query["cwd"], set()) & runs)
        if (own and not any(item.get("cliArguments") for item in items)
                and runs <= graph_algorithms.reachable(own, lambda task_id: deps.get(task_id, ()))):
            words = shlex.join(word for word in query["argv"][1:] if word != "--dry=json")
            gaps.append({"kind": "tests_run_elsewhere", "path": test["declared_in"],
                         "detail": f"{test['declared_in']} runs `turbo {words}`, whose tasks "
                                   f"Turborepo lists as {', '.join(own)} and those they depend on: each runs on its "
                                   "own, through its package's `test` script, or `turbo run <taskId>` where it depends "
                                   "on other tasks, and the script does not run them again"})

    facts = {k: v for k, v in (("starts", starts), ("builds", builds), ("tests", tests),
                               ("command_files", list(listings.values()))) if v}
    return {"facts": facts, "gaps": gaps}
