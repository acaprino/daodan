"""Poe the Poet (`poethepoet`) static task reader and CI command expander.

Official format specification: https://poethepoet.natn.io/guides/config_file.html and `guides/task_types/`.
Poe reads `[tool.poe.tasks]` from `pyproject.toml` and `[tool.poe.tasks]` or `[tasks]` from standalone
`poe_tasks.toml`, `poe_tasks.yaml` and `poe_tasks.json` (`poethepoet/config/config.py`, `DEFAULT_CONFIG_FILENAMES`).

Evaluated official CLI: `poe --help` prints human help prose without `--json`, task command bodies or declaration line
numbers, and loading Poe imports the Python environment. Reading the declarative tables statically via `tomllib` + the
`toml` tree-sitter grammar, alias-guarded `yaml.compose`, and `json` + the `json` tree-sitter grammar extracts tasks on
the host without executing project code.
"""
from __future__ import annotations

import json
import posixpath
import shlex
from pathlib import PurePosixPath

from daodan.core import graph_algorithms
from daodan.core.premap import compose, shell

POEFILES = ("poe_tasks.toml", "poe_tasks.yaml", "poe_tasks.json")
PROJECT_FILES = {"python": "pyproject.toml", "poethepoet": POEFILES}
POE_PROGRAMS = ("poe", "poethepoet")
# Poe global CLI options taking a value before the task name (`poethepoet/app.py`, `guides/cli.html`).
POE_VALUED = frozenset({"-C", "--directory", "--root", "-e", "--executor"})
POE_STOP = frozenset({"-h", "--help", "--version"})
DEPTH = 8


def _str_env(raw: object) -> dict[str, str]:
    if not isinstance(raw, dict):
        return {}
    out: dict[str, str] = {}
    for key, value in raw.items():
        if isinstance(key, str) and isinstance(value, (str, int, float, bool)):
            out[key] = json.dumps(value) if isinstance(value, bool) else str(value)
    return out


def _params(args_spec: object) -> list[str]:
    if isinstance(args_spec, dict):
        return [str(key) for key in args_spec if isinstance(key, str)]
    if isinstance(args_spec, list):
        out: list[str] = []
        for item in args_spec:
            if isinstance(item, str):
                out.append(item)
            elif isinstance(item, dict) and isinstance(item.get("name"), str):
                out.append(item["name"])
        return out
    return []


def _ref_target(text: str) -> tuple[str | None, list[str]]:
    stripped = text.strip()
    if not stripped:
        return None, []
    try:
        words = shell.argv(f"_ {stripped}")[1:]
    except ValueError:
        words = stripped.split()
    return (words[0], words[1:]) if words else (None, [])


def _step_entry(
    step: object,
    line: int | None,
    default_item: str,
) -> tuple[list[tuple[int | None, str]], list[tuple[str, str | list[str], dict[str, str], str | None]]]:
    """Return `(runs_lines, actions)` for one task or sequence item.

    Each action is `(kind, payload, step_env, step_cwd)` where `kind` is `"cmd"` or `"ref"`.
    """
    if isinstance(step, str):
        if default_item in ("cmd", "shell"):
            return [(line, step)], [("cmd", step, {}, None)]
        target, extra = _ref_target(step)
        return [(line, f"ref: {step}")], ([("ref", [target, *extra], {}, None)] if target else [])
    if not isinstance(step, dict):
        return [], []
    step_env = _str_env(step.get("env"))
    step_cwd = step["cwd"] if isinstance(step.get("cwd"), str) else None
    for key in ("cmd", "shell"):
        if isinstance(step.get(key), str):
            return [(line, step[key])], [("cmd", step[key], step_env, step_cwd)]
    if isinstance(step.get("ref"), str):
        target, extra = _ref_target(step["ref"])
        return [(line, f"ref: {step['ref']}")], ([("ref", [target, *extra], step_env, step_cwd)] if target else [])
    for key in ("script", "expr"):
        if isinstance(step.get(key), str):
            return [(line, f"{key}: {step[key]}")], []
    return [], []


def _load_raw(file: str, text: str) -> tuple[dict, dict[tuple, int], list[str]]:
    from daodan.core.premap import command_nodes

    if file.endswith(".toml"):
        return command_nodes._toml(text)
    if file.endswith(".json"):
        root, _, _ = command_nodes._tree("json", text)
        return json.loads(text), command_nodes.json_lines(text), command_nodes._errors(root)
    yaml, document = command_nodes._yaml(text)
    if document is None:
        return {}, {}, []
    lines: dict[tuple, int] = {}

    def walk(node, prefix: tuple) -> None:
        if isinstance(node, yaml.MappingNode):
            for key, (key_node, val_node) in compose.mapping(node).items():
                at = (*prefix, key)
                lines.setdefault(at, command_nodes._line_of(key_node))
                walk(val_node, at)

    walk(document, ())
    data = command_nodes._plain(yaml, document, set())
    return (data if isinstance(data, dict) else {}), lines, []


def parse_config(file: str, text: str) -> tuple[dict[str, dict], list[tuple[int | None, str, str | None]], list[str]]:
    """Parse Poe tasks and `include` entries from `pyproject.toml` or `poe_tasks.{toml,yaml,json}`."""
    data, lines, gaps = _load_raw(file, text)
    standalone = PurePosixPath(file).name in POEFILES
    tool_poe = ((data.get("tool") or {}).get("poe") if isinstance(data.get("tool"), dict) else None)
    if isinstance(tool_poe, dict):
        poe_table, prefix = tool_poe, ("tool", "poe")
    elif standalone and isinstance(data, dict):
        poe_table, prefix = data, ()
    else:
        return {}, [], gaps

    tasks_table = poe_table.get("tasks") if isinstance(poe_table.get("tasks"), dict) else {}
    global_env = _str_env(poe_table.get("env"))
    array_default = str(poe_table.get("default_array_item_task_type") or "ref")

    includes: list[tuple[int | None, str, str | None]] = []
    raw_inc = poe_table.get("include")
    inc_line = lines.get((*prefix, "include")) or lines.get(prefix) or 1
    for item in (raw_inc if isinstance(raw_inc, list) else [raw_inc] if raw_inc is not None else ()):
        if isinstance(item, str) and item.strip():
            includes.append((inc_line, item.strip(), None))
        elif isinstance(item, dict) and isinstance(item.get("path"), str) and item["path"].strip():
            inc_cwd = item.get("cwd") if isinstance(item.get("cwd"), str) else None
            includes.append((inc_line, item["path"].strip(), inc_cwd))

    tasks: dict[str, dict] = {}
    for name, spec in tasks_table.items():
        if not isinstance(name, str) or not name or name.startswith("_"):
            continue
        t_prefix = (*prefix, "tasks", name)
        line = lines.get(t_prefix) or lines.get((*prefix, "tasks")) or 1
        runs: list[tuple[int | None, str]] = []
        actions: list[tuple[str, str | list[str], dict[str, str], str | None]] = []
        deps: list[str] = []
        params: list[str] = []
        cwd: str | None = None
        env = dict(global_env)

        if isinstance(spec, str):
            runs, actions = [(line, spec)], [("cmd", spec, {}, None)]
        elif isinstance(spec, list):
            for item in spec:
                r_part, a_part = _step_entry(item, line, array_default)
                runs.extend(r_part)
                actions.extend(a_part)
        elif isinstance(spec, dict):
            cwd = spec["cwd"] if isinstance(spec.get("cwd"), str) else None
            env.update(_str_env(spec.get("env")))
            params = _params(spec.get("args"))
            for dep in (spec["deps"] if isinstance(spec.get("deps"), list) else ()):
                if isinstance(dep, str):
                    target, _ = _ref_target(dep)
                    if target:
                        deps.append(target)
            seq = spec.get("sequence")
            if isinstance(seq, list):
                seq_default = str(spec.get("default_item_type") or "ref")
                seq_line = lines.get((*t_prefix, "sequence"), line)
                for item in seq:
                    r_part, a_part = _step_entry(item, seq_line, seq_default)
                    runs.extend(r_part)
                    actions.extend(a_part)
            else:
                step_line = next((lines[(*t_prefix, k)] for k in ("cmd", "shell", "ref", "script", "expr")
                                  if (*t_prefix, k) in lines), line)
                r_part, a_part = _step_entry(spec, step_line, "cmd")
                runs.extend(r_part)
                actions.extend(a_part)
        else:
            continue

        ref_names = [act[1][0] for act in actions if act[0] == "ref" and isinstance(act[1], list) and act[1]]
        opens = ["${…}"] if any("${" in text_line for _, text_line in runs) else []
        tasks[name] = {
            "name": name, "line": line, "runs": runs, "actions": actions,
            "deps": deps, "needs": [*deps, *ref_names], "params": params,
            "cwd": cwd, "env": env, "opens": opens,
        }
    return tasks, includes, gaps


def nodes_of(file: str, text: str, existing_names: set[str] = frozenset()) -> tuple[list[dict], list[str]]:
    """Build `command_nodes` entries and gaps for Poe tasks in `file`."""
    from daodan.core.premap import command_nodes

    tasks, includes, gaps = parse_config(file, text)
    nodes: list[dict] = []
    for name, task in tasks.items():
        node_name = f"poe:{name}" if name in existing_names else name
        more = {"dir": task["cwd"]} if task["cwd"] else {}
        nodes.append(command_nodes._node(
            file, task["line"], node_name, ["poe", name], task["runs"],
            needs=task["needs"], opens=task["opens"], params=task["params"], **more,
        ))
    for inc_line, inc_path, _ in includes:
        gaps.append(f"line {inc_line}: `include = {inc_path!r}` is not read in static file node")
    return nodes, gaps


def invocation(words: list[str]) -> tuple[str | None, str, list[str]] | None:
    """If `words` invokes Poe (`poe`, `poethepoet`, `uv run poe`, `poetry run poe`, `python -m poethepoet`),
    return `(directory_override, task_name, task_args)`, else `None`."""
    from daodan.core.premap import npm_tests, python_tests

    unwrapped = python_tests._unwrap_env_run(npm_tests._program(list(words)))
    if not unwrapped:
        return None
    program = PurePosixPath(unwrapped[0]).name
    if program in POE_PROGRAMS:
        rest = unwrapped[1:]
    elif python_tests._is_python_program(program):
        i = 1
        while i < len(unwrapped) and unwrapped[i].startswith("-"):
            flag = unwrapped[i]
            if flag == "-m" and unwrapped[i + 1:i + 2] in (["poethepoet"], ["poe"]):
                rest = unwrapped[i + 2:]
                break
            if flag in ("-W", "-X", "--check-hash-based-pycs"):
                i += 2
            elif flag.startswith(("-W", "-X", "--check-hash-based-pycs=")) or flag in python_tests.PYTHON_BOOL_FLAGS:
                i += 1
            else:
                return None
        else:
            return None
    else:
        return None

    directory: str | None = None
    i = 0
    while i < len(rest) and rest[i].startswith("-"):
        opt = rest[i]
        if opt in POE_STOP:
            return None
        if opt == "--":
            i += 1
            break
        if opt in ("-C", "--directory", "--root"):
            if i + 1 >= len(rest):
                return None
            directory = rest[i + 1]
            i += 2
        elif opt.startswith(("--directory=", "--root=", "-C=")):
            directory = opt.partition("=")[2]
            i += 1
        elif "=" not in opt and opt in POE_VALUED:
            i += 2
        else:
            i += 1
    if i >= len(rest) or not rest[i] or rest[i].startswith("-"):
        return None
    if directory and ("$" in directory or "`" in directory):
        return None
    return directory, rest[i], rest[i + 1:]


def _project_tasks(start_dir: str, read) -> tuple[str, dict[str, dict]] | None:
    """Locate Poe tasks in `start_dir` or the nearest parent directory, merging relative `include` task files."""
    cur = posixpath.normpath(start_dir or ".")
    if cur.startswith(("/", "..")):
        return None
    chain = [cur]
    while cur not in (".", ""):
        cur = posixpath.dirname(cur) or "."
        chain.append(cur)

    for folder in chain:
        for candidate in ("pyproject.toml", *POEFILES):
            rel = candidate if folder == "." else f"{folder}/{candidate}"
            body = read(rel)
            if body is None:
                continue
            try:
                tasks, includes, _ = parse_config(rel, body)
            except (ValueError, LookupError):
                continue
            if not tasks and not includes:
                continue
            merged = {name: {**task, "base_dir": folder} for name, task in tasks.items()}
            for _, inc_path, inc_cwd in includes:
                inc_rel = posixpath.normpath(posixpath.join(folder, inc_path))
                if inc_rel.startswith(("/", "..")):
                    continue
                inc_body = read(inc_rel)
                if inc_body is None:
                    continue
                try:
                    inc_tasks, _, _ = parse_config(inc_rel, inc_body)
                except (ValueError, LookupError):
                    continue
                base = posixpath.normpath(posixpath.join(folder, inc_cwd)) if inc_cwd else folder
                if base.startswith(("/", "..")):
                    continue
                for t_name, t_spec in inc_tasks.items():
                    merged.setdefault(t_name, {**t_spec, "base_dir": base})
            if merged:
                return folder, merged
    return None


def expand(words: list[str], cwd: str, read) -> list[tuple[str, dict[str, str], str]]:
    """Expand a Poe CLI invocation in `cwd` into `[(effective_cwd, env_vars, shell_command_text)]` in execution order."""
    parsed = invocation(words)
    if parsed is None:
        return []
    dir_override, root_task, extra_args = parsed
    base_cwd = posixpath.normpath(posixpath.join(cwd or ".", dir_override)) if dir_override else posixpath.normpath(cwd or ".")
    if base_cwd.startswith(("/", "..")):
        return []
    located = _project_tasks(base_cwd, read)
    if located is None:
        return []
    _, tasks = located
    if root_task not in tasks:
        return []

    def neighbours(name: str) -> list[str]:
        task = tasks.get(name)
        if not task:
            return []
        refs = [act[1][0] for act in task["actions"] if act[0] == "ref" and isinstance(act[1], list) and act[1]]
        return [target for target in (*task["deps"], *refs) if target in tasks]

    reachable = set(graph_algorithms.breadth_first_search([root_task], neighbours, limit=DEPTH)) | {root_task}
    emitted: list[tuple[str, dict[str, str], str]] = []
    visiting: set[str] = set()

    def walk(name: str, call_args: list[str], inherited_env: dict[str, str], depth: int) -> None:
        if depth > DEPTH or name not in reachable or name in visiting:
            return
        task = tasks.get(name)
        if not task:
            return
        visiting.add(name)
        try:
            env = {**inherited_env, **task["env"]}
            for dep in task["deps"]:
                walk(dep, [], env, depth + 1)
            task_dir = posixpath.normpath(posixpath.join(task["base_dir"], task["cwd"])) if task["cwd"] else task["base_dir"]
            if task_dir.startswith(("/", "..")):
                return
            actions = task["actions"]
            for idx, (kind, payload, step_env, step_cwd) in enumerate(actions):
                eff_env = {**env, **step_env}
                eff_dir = posixpath.normpath(posixpath.join(task_dir, step_cwd)) if step_cwd else task_dir
                if eff_dir.startswith(("/", "..")):
                    continue
                if kind == "cmd" and isinstance(payload, str):
                    line = f"{payload} {shlex.join(call_args)}" if call_args and len(actions) == 1 and idx == 0 else payload
                    emitted.append((eff_dir, eff_env, line))
                elif kind == "ref" and isinstance(payload, list) and payload:
                    ref_args = [*payload[1:], *(call_args if len(actions) == 1 else ())]
                    walk(payload[0], ref_args, eff_env, depth + 1)
        finally:
            visiting.discard(name)

    walk(root_task, extra_args, {}, 0)
    return emitted
