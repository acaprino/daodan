"""Static readers and CI command expanders for Python script runners: Hatch, PDM, Taskipy and Pipenv.

Official specifications:
- Hatch: https://hatch.pypa.io/latest/config/environment/overview/ (`[tool.hatch.envs.<env>.scripts]`, `extra-scripts`,
  `env-vars`, `template`, `detached`, `default-args`, `[[tool.hatch.envs.<env>.matrix]]` in `pyproject.toml`, and
  top-level `[envs.<env>.*]` in `hatch.toml`) and CLI (`hatch run`, `hatch env run`, `hatch test`).
- PDM: https://pdm-project.org/en/latest/usage/scripts/ (`[tool.pdm.scripts]`: string, argv list, `{cmd}`, `{shell}`,
  `{call}`, `{composite}`, shared `_` table, `env`, `env_file`, `working_dir`, `pre_<name>` / `post_<name>`).
- Taskipy: https://github.com/taskipy/taskipy (`[tool.taskipy.tasks]`, `[tool.taskipy.variables]`,
  `[tool.taskipy.settings]` with `use_vars`, `cwd`, `runner`, and `pre_<name>` / `post_<name>`).
- Pipenv: https://pipenv.pypa.io/en/latest/scripts.html (`Pipfile` `[scripts]`).

Evaluated official CLIs: `hatch env show`, `pdm run --list`, `task --list` and `pipenv scripts` require importing the
tool and loading or creating a Python environment, and omit declaration line numbers (and command bodies in `task --list`).
Reading the declarative TOML tables statically with `tomllib` and the `toml` tree-sitter grammar extracts command nodes
and unwraps CI steps on the host without executing project code.
"""
from __future__ import annotations

from collections.abc import Callable
import json
from pathlib import PurePosixPath
import posixpath
import shlex
import tomllib

HATCHFILES = ("hatch.toml",)
PIPFILES = ("Pipfile",)
# A Taskfile (`command_nodes.TASKFILES`, which imports this module) says that `task` is not Taskipy's.
PROJECT_FILES = {"python": "pyproject.toml", "hatch": HATCHFILES, "pipenv": PIPFILES,
                 "task": ("taskfile.yml", "taskfile.yaml", "taskfile.dist.yml", "taskfile.dist.yaml")}
DEPTH = 8
MAX_VAR_LEN = 8192

HATCH_GLOBAL_VALUED = frozenset({"-e", "--env", "-p", "--project", "--data-dir", "--cache-dir", "--config"})
HATCH_ENV_RUN_VALUED = frozenset({"-e", "--env", "-i", "--include", "-x", "--exclude", "-f", "--filter"})
HATCH_TEST_VALUED = frozenset({"-p", "--python", "-i", "--include", "-x", "--exclude", "--retries", "--retry-delay"})
PDM_GLOBAL_VALUED = frozenset({"-p", "--project", "-c", "--config"})
PDM_RUN_VALUED = frozenset({"-p", "--project", "-c", "--config", "--venv", "-k", "--skip"})
PIPENV_VALUED = frozenset({"--python", "--pypi-mirror"})
HELP_STOP = frozenset({"-h", "--help", "-V", "--version"})
TASKIPY_STOP = HELP_STOP | frozenset({"-l", "--list"})


def _str_env(raw: object) -> dict[str, str]:
    if not isinstance(raw, dict):
        return {}
    out: dict[str, str] = {}
    for key, value in raw.items():
        if isinstance(key, str) and isinstance(value, (str, int, float, bool)):
            out[key] = json.dumps(value) if isinstance(value, bool) else str(value)
    return out


def _split_words(text: str) -> list[str]:
    from daodan.core.premap import shell

    stripped = text.strip()
    if not stripped:
        return []
    try:
        return shell.argv(f"_ {stripped}")[1:]
    except ValueError:
        return stripped.split()


def _single_command_words(text: str) -> list[str] | None:
    """Words of `text` only when the bash grammar parses it as one simple command without operators or assignments."""
    from daodan.core.premap import shell

    stripped = text.strip()
    if not stripped:
        return None
    try:
        parsed = shell.written(stripped, strict=True, single=True)
    except ValueError:
        return None
    if not parsed or len(parsed) != 1:
        return None
    assigned, words, _, whole = parsed[0]
    return words if whole and not assigned and words else None


def _has_dynamic_char(text: str | None) -> bool:
    return bool(text) and ("$" in text or "`" in text)


def _walk_folders(start_dir: str) -> list[str] | None:
    cur = posixpath.normpath(start_dir or ".")
    if cur.startswith(("/", "..")):
        return None
    chain = [cur]
    while cur not in (".", ""):
        cur = posixpath.dirname(cur) or "."
        chain.append(cur)
    return chain


def _join_rel(base: str, child: str | None) -> str | None:
    target = posixpath.normpath(posixpath.join(base or ".", child)) if child else posixpath.normpath(base or ".")
    return None if target.startswith(("/", "..")) else target


def _replace_braces(text: str, resolver: Callable[[str], str | None]) -> tuple[str, bool]:
    """Substitute non-shell `{placeholder}` spans using `resolver` without regular expressions.

    Preserves `${...}` / `${{...}}` shell and CI expressions untouched and unescapes Python `str.format` `{{literal}}`
    double braces without passing `literal` to `resolver`.
    """
    out: list[str] = []
    changed = False
    i, n = 0, len(text)
    while i < n:
        start = text.find("{", i)
        if start == -1:
            out.append(text[i:])
            break
        if start > 0 and text[start - 1] == "$":
            if start + 1 < n and text[start + 1] == "{":
                close_expr = text.find("}}", start + 2)
                stop = close_expr + 2 if close_expr != -1 else start + 2
                out.append(text[i:stop])
                i = stop
            else:
                out.append(text[i:start + 1])
                i = start + 1
            continue
        if start + 1 < n and text[start + 1] == "{":
            close2 = text.find("}}", start + 2)
            if close2 != -1 and "{" not in text[start + 2:close2] and "}" not in text[start + 2:close2]:
                out.append(text[i:start])
                out.append("{")
                out.append(text[start + 2:close2])
                out.append("}")
                changed = True
                i = close2 + 2
                continue
        out.append(text[i:start])
        end = text.find("}", start + 1)
        if end == -1:
            out.append(text[start:])
            break
        nxt = text.find("{", start + 1, end)
        if nxt != -1:
            out.append(text[start:nxt])
            i = nxt
            continue
        inner = text[start + 1:end]
        replaced = resolver(inner)
        if replaced is not None:
            out.append(replaced)
            changed = True
        else:
            out.append(text[start:end + 1])
        i = end + 1
    return "".join(out), changed


def _has_args_placeholder(text: str) -> bool:
    found = False

    def probe(inner: str) -> str | None:
        nonlocal found
        if inner == "args" or inner.startswith("args:"):
            found = True
        return None

    _replace_braces(text, probe)
    return found


def _has_unresolved_brace(text: str) -> bool:
    found = False

    def probe(_inner: str) -> str | None:
        nonlocal found
        found = True
        return None

    _replace_braces(text, probe)
    return found


def _opens_of(runs: list[tuple[int | None, str]], extra: tuple[str, ...] = (), *, braces: bool = True) -> list[str]:
    opens = list(extra)
    if any("${" in line for _, line in runs):
        opens.append("${…}")
    if braces and any(_has_unresolved_brace(line) for _, line in runs):
        opens.append("{…}")
    return opens


def _allocate_node_names(
    raw_names: list[str],
    prefix: str,
    existing: set[str] | frozenset[str],
) -> tuple[dict[str, str], set[str]]:
    taken = set(existing)
    mapping: dict[str, str] = {}
    for raw in raw_names:
        cand = raw
        while cand in taken:
            cand = f"{prefix}:{cand}"
        taken.add(cand)
        mapping[raw] = cand
    return mapping, taken


def _format_cmd_string(
    cmd: str,
    call_args: list[str],
    *,
    default_args: list[str] = (),
    env: dict[str, str] | None = None,
    matrix_vars: dict[str, str] | None = None,
    hatch_fields: bool = False,
    append_args: bool = True,
) -> str:
    saw_args = False

    def resolve(inner: str) -> str | None:
        nonlocal saw_args
        if inner == "args" or inner.startswith("args:"):
            saw_args = True
            fallback = inner[5:] if inner.startswith("args:") else ""
            chosen = call_args if call_args else list(default_args)
            return shlex.join(chosen) if chosen else fallback
        if hatch_fields:
            if inner.startswith("env:"):
                var_name, has_def, def_val = inner[4:].partition(":")
                if env and var_name in env:
                    return env[var_name]
                return def_val if has_def else None
            if inner.startswith("matrix:"):
                axis, has_def, def_val = inner[7:].partition(":")
                if matrix_vars and axis in matrix_vars:
                    return matrix_vars[axis]
                return def_val if has_def else None
            if inner == "verbosity":
                return ""
        return None

    rendered, _ = _replace_braces(cmd, resolve)
    rendered = rendered.strip()
    if not saw_args and append_args and call_args:
        rendered = f"{rendered} {shlex.join(call_args)}".strip()
    return rendered


def _format_arg_tokens(
    items: list[str],
    call_args: list[str],
    *,
    default_args: list[str] = (),
    env: dict[str, str] | None = None,
    matrix_vars: dict[str, str] | None = None,
    hatch_fields: bool = False,
    append_args: bool = True,
) -> list[str]:
    out: list[str] = []
    saw_args = False
    chosen_args = call_args if call_args else list(default_args)
    for item in items:
        if item == "{args}" or (item.startswith("{args:") and item.endswith("}") and "{" not in item[1:]):
            saw_args = True
            fallback = item[6:-1] if item.startswith("{args:") else ""
            if chosen_args:
                out.extend(chosen_args)
            elif fallback:
                out.extend(_split_words(fallback))
            continue
        if _has_args_placeholder(item):
            saw_args = True
        rendered = _format_cmd_string(
            item,
            call_args,
            default_args=default_args,
            env=env,
            matrix_vars=matrix_vars,
            hatch_fields=hatch_fields,
            append_args=False,
        )
        out.append(rendered)
    if not saw_args and append_args and call_args:
        out.extend(call_args)
    return out


def _format_cmd_argv(items: list[str], call_args: list[str]) -> str:
    return shlex.join(_format_arg_tokens(items, call_args))


def _unwrap_outer_runners(words: list[str], keep: frozenset[str]) -> tuple[list[str], bool]:
    """Peel leading `env`/`sudo` (`npm_tests._program`) and outer Python env-runners not in `keep`."""
    from daodan.core.premap import npm_tests, python_tests

    cur = npm_tests._program(list(words))
    wrapped = False
    while cur:
        prog = PurePosixPath(cur[0]).name
        if prog in keep or prog not in python_tests.ENV_RUN_VALUED:
            break
        nxt = python_tests._unwrap_env_run(cur)
        if nxt == cur:
            break
        cur = npm_tests._program(nxt)
        wrapped = True
    return cur, wrapped


def _python_module_tail(words: list[str], modules: tuple[str, ...]) -> list[str] | None:
    from daodan.core.premap import python_tests

    if not words or not python_tests._is_python_program(PurePosixPath(words[0]).name):
        return None
    i = 1
    while i < len(words) and words[i].startswith("-"):
        flag = words[i]
        if flag == "-m":
            return words[i + 2:] if i + 1 < len(words) and words[i + 1] in modules else None
        if flag in ("-W", "-X", "--check-hash-based-pycs"):
            i += 2
        elif flag.startswith(("-W", "-X", "--check-hash-based-pycs=")) or flag in python_tests.PYTHON_BOOL_FLAGS:
            i += 1
        else:
            return None
    return None


def _load_toml(
    file: str,
    text: str,
    parsed: tuple[dict, dict, list[str]] | None,
    *,
    need_lines: bool = True,
) -> tuple[dict, dict, list[str]]:
    from daodan.core.premap import command_nodes

    if parsed is not None:
        return parsed
    if not need_lines:
        return tomllib.loads(text), {}, []
    return command_nodes._toml(text)


# ---------------------------------------------------------------------------
# Hatch (`pyproject.toml` `[tool.hatch.envs.*]` and `hatch.toml` `[envs.*]`)
# ---------------------------------------------------------------------------

def _hatch_raw_scripts(
    env_name: str,
    raw_env: dict,
    lines: dict[tuple, int],
    env_prefix: tuple[str, ...],
) -> dict[str, dict]:
    out: dict[str, dict] = {}
    base_line = lines.get(env_prefix) or 1
    for table_key in ("scripts", "extra-scripts"):
        tbl = raw_env.get(table_key)
        if not isinstance(tbl, dict):
            continue
        tbl_line = lines.get((*env_prefix, table_key)) or base_line
        for name, val in tbl.items():
            if not isinstance(name, str) or not name or name.startswith("_"):
                continue
            cmd_list = (
                [val]
                if isinstance(val, str)
                else [x for x in val if isinstance(x, str)]
                if isinstance(val, list)
                else []
            )
            if not cmd_list:
                continue
            line = lines.get((*env_prefix, table_key, name)) or tbl_line
            out[name] = {"name": name, "line": line, "commands": cmd_list, "defined_in": env_name}
    return out


def _hatch_matrix(raw_matrix: object) -> list[dict[str, list[str]]]:
    if not isinstance(raw_matrix, list):
        return []
    out: list[dict[str, list[str]]] = []
    for entry in raw_matrix:
        if not isinstance(entry, dict):
            continue
        row = {
            key: [str(item) for item in val if isinstance(item, (str, int, float)) and not isinstance(item, bool)]
            for key, val in entry.items()
            if isinstance(key, str) and isinstance(val, list)
        }
        if row:
            out.append(row)
    return out


def _extract_hatch_raw_envs(
    file: str,
    text: str,
    parsed: tuple[dict, dict, list[str]] | None = None,
    *,
    need_lines: bool = True,
) -> tuple[dict[str, dict], list[str]]:
    data, lines, gaps = _load_toml(file, text, parsed, need_lines=need_lines)
    standalone = PurePosixPath(file).name in HATCHFILES
    tool_hatch = (data.get("tool") or {}).get("hatch") if isinstance(data.get("tool"), dict) else None
    if isinstance(tool_hatch, dict):
        hatch_table, prefix = tool_hatch, ("tool", "hatch")
    elif standalone and isinstance(data, dict):
        hatch_table, prefix = data, ()
    else:
        return {}, list(gaps)

    envs_raw = hatch_table.get("envs")
    if not isinstance(envs_raw, dict):
        return {}, list(gaps)

    own_by_env: dict[str, dict] = {}
    for env_name, raw_env in envs_raw.items():
        if not isinstance(env_name, str) or not isinstance(raw_env, dict):
            continue
        env_prefix = (*prefix, "envs", env_name)
        detached = raw_env.get("detached") if isinstance(raw_env.get("detached"), bool) else None
        explicit_tpl = raw_env.get("template") if isinstance(raw_env.get("template"), str) else None
        raw_da = raw_env.get("default-args")
        default_args = [s for s in raw_da if isinstance(s, str)] if isinstance(raw_da, list) else None
        own_by_env[env_name] = {
            "explicit_tpl": explicit_tpl,
            "detached": detached,
            "own_env": _str_env(raw_env.get("env-vars")),
            "own_scripts": _hatch_raw_scripts(env_name, raw_env, lines, env_prefix),
            "own_default_args": default_args,
            "own_matrix": _hatch_matrix(raw_env.get("matrix")) if "matrix" in raw_env else None,
        }
    return own_by_env, list(gaps)


def _resolve_hatch_envs(own_by_env: dict[str, dict]) -> dict[str, dict]:
    resolved: dict[str, dict] = {}

    def parent_of(name: str, raw: dict) -> str | None:
        explicit_tpl = raw["explicit_tpl"]
        detached = bool(raw["detached"] is True)
        if explicit_tpl:
            return None if explicit_tpl == name else explicit_tpl
        if detached or name == "default":
            return None
        return "default"

    def resolve_env(name: str, trail: frozenset[str]) -> dict:
        if name in resolved:
            return resolved[name]
        raw = own_by_env.get(name)
        if raw is None or name in trail:
            return {"env": {}, "scripts": {}, "own_scripts": {}, "default_args": [], "matrix": [], "detached": False}
        parent_name = parent_of(name, raw)
        base = (
            resolve_env(parent_name, trail | {name})
            if parent_name and parent_name not in trail
            else {"env": {}, "scripts": {}, "default_args": [], "matrix": []}
        )
        merged = {
            "name": name,
            "detached": bool(raw["detached"] is True),
            "env": {**base["env"], **raw["own_env"]},
            "own_scripts": raw["own_scripts"],
            "scripts": {**base["scripts"], **raw["own_scripts"]},
            "default_args": raw["own_default_args"] if raw["own_default_args"] is not None else list(base["default_args"]),
            "matrix": raw["own_matrix"] if raw["own_matrix"] is not None else list(base["matrix"]),
        }
        if not trail:
            resolved[name] = merged
        return merged

    for env_name in own_by_env:
        resolved[env_name] = resolve_env(env_name, frozenset())
    return resolved


def parse_hatch(
    file: str,
    text: str,
    parsed: tuple[dict, dict, list[str]] | None = None,
    *,
    need_lines: bool = True,
) -> tuple[dict[str, dict], list[str]]:
    """Parse Hatch environments with `template` / `default` inheritance, `detached`, `env-vars`, `scripts` and `matrix`."""
    own_by_env, gaps = _extract_hatch_raw_envs(file, text, parsed, need_lines=need_lines)
    return _resolve_hatch_envs(own_by_env), gaps


def _hatch_strip_ignore(cmd: str) -> str:
    return cmd[1:].lstrip() if cmd.startswith("-") else cmd.strip()


def _hatch_raw_node_key(env_name: str, script_name: str) -> tuple[str, list[str]]:
    if env_name == "default":
        return script_name, ["hatch", "run", script_name]
    if env_name == "hatch-test" and script_name == "run":
        return "hatch-test:run", ["hatch", "test"]
    return f"{env_name}:{script_name}", ["hatch", "run", f"{env_name}:{script_name}"]


def _hatch_matrix_singletons(matrix: list[dict[str, list[str]]], selectors: dict[str, str]) -> dict[str, str]:
    if not matrix:
        return {}
    compatible: list[dict[str, list[str]]] = []
    for row in matrix:
        matches = True
        for axis, sel_val in selectors.items():
            if axis in ("py", "python"):
                row_vals = row.get("py") if "py" in row else row.get("python")
                if row_vals is not None and sel_val not in row_vals:
                    matches = False
                    break
            elif axis in row and sel_val not in row[axis]:
                matches = False
                break
        if matches:
            compatible.append(row)
    if not compatible:
        return {}
    distinct: dict[str, set[str]] = {}
    for row in compatible:
        for axis, vals in row.items():
            if vals:
                distinct.setdefault(axis, set()).update(vals)
    singletons = {axis: next(iter(vals)) for axis, vals in distinct.items() if len(vals) == 1}
    if "python" in singletons:
        singletons.setdefault("py", singletons["python"])
    if "py" in singletons:
        singletons.setdefault("python", singletons["py"])
    return singletons


def hatch_nodes(
    file: str,
    text: str,
    existing_names: set[str] | frozenset[str] = frozenset(),
    parsed: tuple[dict, dict, list[str]] | None = None,
) -> tuple[list[dict], list[str]]:
    """Build `command_nodes` entries for scripts declared in Hatch environments of `file`."""
    from daodan.core.premap import command_nodes

    envs, gaps = parse_hatch(file, text, parsed)
    entries: list[tuple[str, str, dict, str, list[str]]] = []
    for env_name, env in envs.items():
        for script_name, spec in env["own_scripts"].items():
            raw_name, call = _hatch_raw_node_key(env_name, script_name)
            entries.append((env_name, script_name, spec, raw_name, call))

    name_map, _ = _allocate_node_names([item[3] for item in entries], "hatch", existing_names)
    nodes: list[dict] = []
    for env_name, script_name, spec, raw_name, call in entries:
        all_scripts = envs[env_name]["scripts"]
        runs = [(spec["line"], line_text) for line_text in spec["commands"]]
        needs: list[str] = []
        for raw_cmd in spec["commands"]:
            words = _single_command_words(_hatch_strip_ignore(raw_cmd))
            if words and words[0] in all_scripts and words[0] != script_name:
                owner_env = all_scripts[words[0]].get("defined_in") or env_name
                dep_raw, _ = _hatch_raw_node_key(owner_env, words[0])
                if dep_raw in name_map:
                    needs.append(name_map[dep_raw])
        params = ["args"] if any(_has_args_placeholder(c) for c in spec["commands"]) else []
        nodes.append(command_nodes._node(
            file, spec["line"], name_map[raw_name], call, runs,
            needs=needs, opens=_opens_of(runs), params=params,
        ))
    return nodes, gaps


def hatch_invocation(words: list[str]) -> tuple[str, str, list[str], dict[str, str]] | None:
    """Parse `hatch run`, `hatch env run` or `hatch test` (including inside `uv run` / `poetry run` / `python -m hatch`)
    into `(env_name, script_name, call_args, selectors)`, or `None`."""
    cur, _ = _unwrap_outer_runners(words, frozenset({"hatch"}))
    if not cur:
        return None
    prog = PurePosixPath(cur[0]).name
    if prog == "hatch":
        rest = cur[1:]
    else:
        tail = _python_module_tail(cur, ("hatch",))
        if tail is None:
            return None
        rest = tail

    selected_env: str | None = None
    selectors: dict[str, str] = {}
    i = 0
    while i < len(rest) and rest[i].startswith("-"):
        opt = rest[i]
        if opt in HELP_STOP:
            return None
        if opt in ("-e", "--env"):
            if i + 1 >= len(rest):
                return None
            selected_env = rest[i + 1]
            i += 2
        elif opt.startswith(("--env=", "-e=")):
            selected_env = opt.partition("=")[2]
            i += 1
        elif "=" not in opt and opt in HATCH_GLOBAL_VALUED:
            if i + 1 >= len(rest) or _has_dynamic_char(rest[i + 1]):
                return None
            i += 2
        elif opt.startswith(("--project=", "--data-dir=", "--cache-dir=", "--config=")):
            if _has_dynamic_char(opt.partition("=")[2]):
                return None
            i += 1
        else:
            i += 1

    if i >= len(rest) or _has_dynamic_char(selected_env):
        return None
    sub = rest[i]
    if sub == "run":
        i += 1
        while i < len(rest):
            tok = rest[i]
            if tok in HELP_STOP:
                return None
            if tok == "--":
                i += 1
                break
            if tok.startswith("+") and "=" in tok:
                k, _, v = tok[1:].partition("=")
                if _has_dynamic_char(v):
                    return None
                selectors[k] = v
                if k == "py":
                    selectors.setdefault("python", v)
                elif k == "python":
                    selectors.setdefault("py", v)
                i += 1
            elif tok.startswith("-") and not tok.startswith("--") and "=" in tok:
                i += 1
            elif tok.startswith("-"):
                return None
            else:
                break
        if i >= len(rest) or not rest[i] or _has_dynamic_char(rest[i]):
            return None
        target, call_args = rest[i], rest[i + 1:]
    elif sub == "env" and rest[i + 1:i + 2] == ["run"]:
        i += 2
        while i < len(rest) and rest[i].startswith("-"):
            opt = rest[i]
            if opt in HELP_STOP:
                return None
            if opt == "--":
                i += 1
                break
            if opt in ("-e", "--env"):
                if i + 1 >= len(rest):
                    return None
                selected_env = rest[i + 1]
                i += 2
            elif opt.startswith(("--env=", "-e=")):
                selected_env = opt.partition("=")[2]
                i += 1
            elif opt in ("-i", "--include"):
                if i + 1 >= len(rest) or _has_dynamic_char(rest[i + 1]):
                    return None
                k, _, v = rest[i + 1].partition("=")
                if k:
                    selectors[k] = v
                i += 2
            elif "=" not in opt and opt in HATCH_ENV_RUN_VALUED:
                if i + 1 >= len(rest) or _has_dynamic_char(rest[i + 1]):
                    return None
                i += 2
            else:
                i += 1
        if i >= len(rest) or not rest[i] or _has_dynamic_char(selected_env) or _has_dynamic_char(rest[i]):
            return None
        target, call_args = rest[i], rest[i + 1:]
    elif sub == "test":
        i += 1
        cover = False
        while i < len(rest) and rest[i].startswith("-"):
            opt = rest[i]
            if opt in HELP_STOP:
                return None
            if opt == "--":
                i += 1
                break
            if opt in ("-c", "--cover"):
                cover = True
                i += 1
            elif opt in ("-p", "--python"):
                if i + 1 >= len(rest) or _has_dynamic_char(rest[i + 1]):
                    return None
                selectors["py"] = selectors["python"] = rest[i + 1]
                i += 2
            elif opt.startswith(("--python=", "-p=")):
                val = opt.partition("=")[2]
                if _has_dynamic_char(val):
                    return None
                selectors["py"] = selectors["python"] = val
                i += 1
            elif "=" not in opt and opt in HATCH_TEST_VALUED:
                if i + 1 >= len(rest) or _has_dynamic_char(rest[i + 1]):
                    return None
                i += 2
            else:
                i += 1
        return "hatch-test", ("cov" if cover else "run"), rest[i:], selectors
    else:
        return None

    if ":" in target:
        env_name, _, script_name = target.partition(":")
        env_name = env_name or selected_env or "default"
    else:
        env_name, script_name = selected_env or "default", target
    if not script_name or _has_dynamic_char(env_name) or _has_dynamic_char(script_name):
        return None
    return env_name, script_name, call_args, selectors


def _locate_hatch(start_dir: str, read) -> tuple[str, dict[str, dict], bool] | None:
    chain = _walk_folders(start_dir)
    if chain is None:
        return None
    for folder in chain:
        merged_raw: dict[str, dict] = {}
        saw_hatch_project = False
        # Read `pyproject.toml` first and overlay `hatch.toml` before inheritance resolution so `[envs.lint]` in
        # `hatch.toml` still inherits `[tool.hatch.envs.default]` declared in `pyproject.toml`.
        for candidate in ("pyproject.toml", "hatch.toml"):
            rel = candidate if folder == "." else f"{folder}/{candidate}"
            body = read(rel)
            if body is None:
                continue
            saw_hatch_project = True
            try:
                raw_envs, _ = _extract_hatch_raw_envs(rel, body, need_lines=False)
            except (ValueError, LookupError):
                continue
            for env_name, raw_env in raw_envs.items():
                if env_name not in merged_raw:
                    merged_raw[env_name] = dict(raw_env)
                else:
                    prev = merged_raw[env_name]
                    merged_raw[env_name] = {
                        "explicit_tpl": raw_env["explicit_tpl"] or prev["explicit_tpl"],
                        "detached": raw_env["detached"] if raw_env["detached"] is not None else prev["detached"],
                        "own_env": {**prev["own_env"], **raw_env["own_env"]},
                        "own_scripts": {**prev["own_scripts"], **raw_env["own_scripts"]},
                        "own_default_args": (
                            raw_env["own_default_args"]
                            if raw_env["own_default_args"] is not None
                            else prev["own_default_args"]
                        ),
                        "own_matrix": raw_env["own_matrix"] if raw_env["own_matrix"] is not None else prev["own_matrix"],
                    }
        if saw_hatch_project:
            return folder, _resolve_hatch_envs(merged_raw), True
    return None


def _expand_hatch(words: list[str], cwd: str, read) -> list[tuple[str, dict[str, str], str]]:
    parsed = hatch_invocation(words)
    if parsed is None:
        return []
    env_name, root_script, extra_args, selectors = parsed
    located = _locate_hatch(cwd, read)
    if located is None:
        return []
    folder, envs, saw_hatch_project = located
    env = envs.get(env_name)
    if env is None and env_name == "hatch-test" and saw_hatch_project:
        base_default = envs.get("default") or {"env": {}, "scripts": {}, "default_args": [], "matrix": []}
        env = {
            "name": "hatch-test",
            "env": dict(base_default["env"]),
            "scripts": dict(base_default["scripts"]),
            "default_args": list(base_default["default_args"]),
            "matrix": [],
        }
    if env is None:
        return []

    scripts = dict(env["scripts"])
    if env_name == "hatch-test":
        scripts.setdefault(
            "run",
            {"name": "run", "line": 1, "commands": ["pytest{env:HATCH_TEST_ARGS:} {args}"], "defined_in": "hatch-test"},
        )
        scripts.setdefault(
            "run-cov",
            {
                "name": "run-cov",
                "line": 1,
                "commands": ["coverage run -m pytest{env:HATCH_TEST_ARGS:} {args}"],
                "defined_in": "hatch-test",
            },
        )
        scripts.setdefault(
            "cov-combine",
            {"name": "cov-combine", "line": 1, "commands": ["coverage combine"], "defined_in": "hatch-test"},
        )
        scripts.setdefault(
            "cov",
            {
                "name": "cov",
                "line": 1,
                "commands": ["run-cov", "cov-combine", "coverage report"],
                "defined_in": "hatch-test",
            },
        )
    if root_script not in scripts:
        return []

    matrix_vars = {**_hatch_matrix_singletons(env["matrix"], selectors), **selectors}
    raw_env_vars = dict(env["env"])
    env_vars: dict[str, str] = {}
    for k, v in raw_env_vars.items():
        formatted_v = _format_cmd_string(
            v, [], env=raw_env_vars, matrix_vars=matrix_vars, hatch_fields=True, append_args=False
        )
        if not _has_unresolved_brace(formatted_v):
            env_vars[k] = formatted_v

    emitted: list[tuple[str, dict[str, str], str]] = []
    visiting: set[str] = set()
    default_args = list(env["default_args"])

    def walk(name: str, call_args: list[str], depth: int) -> None:
        if depth > DEPTH or name in visiting:
            return
        spec = scripts.get(name)
        if not spec:
            return
        visiting.add(name)
        try:
            commands = spec["commands"]
            any_args = any(_has_args_placeholder(c) for c in commands)
            for raw_cmd in commands:
                stripped = _hatch_strip_ignore(raw_cmd)
                tokens = _single_command_words(stripped)
                if tokens and tokens[0] in scripts and tokens[0] != name:
                    forwarded = _format_arg_tokens(
                        tokens[1:],
                        call_args,
                        default_args=default_args,
                        env=env_vars,
                        matrix_vars=matrix_vars,
                        hatch_fields=True,
                        append_args=not any_args,
                    )
                    walk(tokens[0], forwarded, depth + 1)
                else:
                    rendered = _format_cmd_string(
                        stripped,
                        call_args,
                        default_args=default_args,
                        env=env_vars,
                        matrix_vars=matrix_vars,
                        hatch_fields=True,
                        append_args=not any_args,
                    )
                    if rendered:
                        emitted.append((folder, dict(env_vars), rendered))
        finally:
            visiting.discard(name)

    walk(root_script, extra_args, 0)
    return emitted


# ---------------------------------------------------------------------------
# PDM (`pyproject.toml` `[tool.pdm.scripts]`)
# ---------------------------------------------------------------------------

def _pdm_env_file(raw: object) -> str | None:
    if isinstance(raw, str) and raw.strip():
        return raw.strip()
    if isinstance(raw, dict):
        for key in ("override", "default"):
            val = raw.get(key)
            if isinstance(val, str) and val.strip():
                return val.strip()
    return None


def parse_pdm(
    file: str,
    text: str,
    parsed: tuple[dict, dict, list[str]] | None = None,
    *,
    need_lines: bool = True,
) -> tuple[dict[str, dict], list[tuple[int | None, str]], list[str]]:
    """Parse `[tool.pdm.scripts]` from `pyproject.toml`, returning `(scripts, env_files, gaps)`."""
    data, lines, gaps = _load_toml(file, text, parsed, need_lines=need_lines)
    if PurePosixPath(file).name != "pyproject.toml":
        return {}, [], list(gaps)
    tool_pdm = (data.get("tool") or {}).get("pdm") if isinstance(data.get("tool"), dict) else None
    scripts_tbl = tool_pdm.get("scripts") if isinstance(tool_pdm, dict) else None
    if not isinstance(scripts_tbl, dict):
        return {}, [], list(gaps)

    prefix = ("tool", "pdm", "scripts")
    base_line = lines.get(prefix) or 1
    shared = scripts_tbl.get("_") if isinstance(scripts_tbl.get("_"), dict) else {}
    shared_env = _str_env(shared.get("env"))
    shared_cwd = shared["working_dir"] if isinstance(shared.get("working_dir"), str) else None
    shared_ef = _pdm_env_file(shared.get("env_file"))
    env_files: list[tuple[int | None, str]] = []
    if shared_ef:
        ef_line = lines.get((*prefix, "_", "env_file")) or lines.get((*prefix, "_")) or base_line
        env_files.append((ef_line, shared_ef))

    declared_names = {k for k in scripts_tbl if isinstance(k, str) and k and k != "_"}
    scripts: dict[str, dict] = {}
    for name, spec in scripts_tbl.items():
        if not isinstance(name, str) or not name or name == "_":
            continue
        s_prefix = (*prefix, name)
        line = lines.get(s_prefix) or base_line
        env = dict(shared_env)
        cwd = shared_cwd
        has_ef = bool(shared_ef)
        runs: list[tuple[int | None, str]] = []
        actions: list[tuple[str, str | list[str]]] = []
        refs: list[str] = []

        if isinstance(spec, str):
            runs, actions = [(line, spec)], [("cmd", spec)]
        elif isinstance(spec, list) and all(isinstance(x, str) for x in spec) and spec:
            runs, actions = [(line, " ".join(spec))], [("argv", list(spec))]
        elif isinstance(spec, dict):
            env.update(_str_env(spec.get("env")))
            if isinstance(spec.get("working_dir"), str):
                cwd = spec["working_dir"]
            own_ef = _pdm_env_file(spec.get("env_file"))
            if own_ef:
                has_ef = True
                ef_line = lines.get((*s_prefix, "env_file")) or line
                env_files.append((ef_line, own_ef))
            if isinstance(spec.get("cmd"), str):
                c_line = lines.get((*s_prefix, "cmd"), line)
                runs, actions = [(c_line, spec["cmd"])], [("cmd", spec["cmd"])]
            elif isinstance(spec.get("cmd"), list):
                argv = [x for x in spec["cmd"] if isinstance(x, str)]
                if argv:
                    c_line = lines.get((*s_prefix, "cmd"), line)
                    runs, actions = [(c_line, " ".join(argv))], [("argv", argv)]
            elif isinstance(spec.get("shell"), str):
                c_line = lines.get((*s_prefix, "shell"), line)
                runs, actions = [(c_line, spec["shell"])], [("cmd", spec["shell"])]
            elif isinstance(spec.get("call"), str):
                c_line = lines.get((*s_prefix, "call"), line)
                runs, actions = [(c_line, f"call: {spec['call']}")], []
            elif isinstance(spec.get("composite"), list):
                c_line = lines.get((*s_prefix, "composite"), line)
                for item in spec["composite"]:
                    if not isinstance(item, str) or not item.strip():
                        continue
                    runs.append((c_line, item))
                    words = _single_command_words(item)
                    if words and words[0] in declared_names:
                        actions.append(("ref", words))
                        if not words[0].startswith("_"):
                            refs.append(words[0])
                    else:
                        actions.append(("cmd", item))
        else:
            continue

        is_hook = name.startswith(("pre_", "post_"))
        pre_hook = f"pre_{name}" if not is_hook and f"pre_{name}" in declared_names else None
        post_hook = f"post_{name}" if not is_hook and f"post_{name}" in declared_names else None
        needs = [
            *([pre_hook] if pre_hook and not pre_hook.startswith("_") else ()),
            *refs,
            *([post_hook] if post_hook and not post_hook.startswith("_") else ()),
        ]
        params = ["args"] if any(_has_args_placeholder(text_line) for _, text_line in runs) else []
        opens = _opens_of(runs, ("env_file",) if has_ef else ())
        scripts[name] = {
            "name": name,
            "private": name.startswith("_"),
            "line": line,
            "runs": runs,
            "actions": actions,
            "pre": pre_hook,
            "post": post_hook,
            "needs": needs,
            "params": params,
            "cwd": cwd,
            "env": env,
            "opens": opens,
        }
    return scripts, env_files, list(gaps)


def pdm_nodes(
    file: str,
    text: str,
    existing_names: set[str] | frozenset[str] = frozenset(),
    parsed: tuple[dict, dict, list[str]] | None = None,
) -> tuple[list[dict], list[str]]:
    """Build `command_nodes` entries and `env_file` static gaps for `[tool.pdm.scripts]`."""
    from daodan.core.premap import command_nodes

    scripts, env_files, gaps = parse_pdm(file, text, parsed)
    public_names = [name for name, spec in scripts.items() if not spec["private"]]
    name_map, _ = _allocate_node_names(public_names, "pdm", existing_names)
    nodes: list[dict] = []
    for name in public_names:
        spec = scripts[name]
        more = {"dir": spec["cwd"]} if spec["cwd"] else {}
        mapped_needs = [name_map.get(dep, dep) for dep in spec["needs"]]
        nodes.append(command_nodes._node(
            file, spec["line"], name_map[name], ["pdm", "run", name], spec["runs"],
            needs=mapped_needs, opens=spec["opens"], params=spec["params"], **more,
        ))
    for ef_line, ef_path in env_files:
        gaps.append(f"line {ef_line}: `env_file = {ef_path!r}` is not read in static file node")
    return nodes, gaps


def pdm_invocation(words: list[str]) -> tuple[str | None, str, list[str], frozenset[str]] | None:
    """Parse `pdm [global_opts] run [run_opts] <script> [args...]` into `(project_dir, script, args, skipped)`."""
    cur, _ = _unwrap_outer_runners(words, frozenset({"pdm"}))
    if not cur:
        return None
    prog = PurePosixPath(cur[0]).name
    if prog == "pdm":
        rest = cur[1:]
    else:
        tail = _python_module_tail(cur, ("pdm",))
        if tail is None:
            return None
        rest = tail

    directory: str | None = None
    i = 0
    while i < len(rest) and rest[i].startswith("-"):
        opt = rest[i]
        if opt in HELP_STOP or opt in ("-g", "--global"):
            return None
        if opt in ("-p", "--project"):
            if i + 1 >= len(rest):
                return None
            directory = rest[i + 1]
            i += 2
        elif opt.startswith(("--project=", "-p=")):
            directory = opt.partition("=")[2]
            i += 1
        elif "=" not in opt and opt in PDM_GLOBAL_VALUED:
            if i + 1 >= len(rest) or _has_dynamic_char(rest[i + 1]):
                return None
            i += 2
        else:
            i += 1
    if i >= len(rest) or rest[i] != "run":
        return None
    i += 1
    skipped: set[str] = set()
    while i < len(rest) and rest[i].startswith("-"):
        opt = rest[i]
        if opt in HELP_STOP or opt in ("-g", "--global", "-l", "--list", "-j", "--json"):
            return None
        if opt == "--":
            i += 1
            break
        if opt in ("-p", "--project"):
            if i + 1 >= len(rest):
                return None
            directory = rest[i + 1]
            i += 2
        elif opt.startswith(("--project=", "-p=")):
            directory = opt.partition("=")[2]
            i += 1
        elif opt in ("-k", "--skip"):
            if i + 1 >= len(rest):
                return None
            skipped.update(part.strip() for part in rest[i + 1].split(",") if part.strip())
            i += 2
        elif opt.startswith(("--skip=", "-k=")):
            skipped.update(part.strip() for part in opt.partition("=")[2].split(",") if part.strip())
            i += 1
        elif "=" not in opt and opt in PDM_RUN_VALUED:
            if i + 1 >= len(rest) or _has_dynamic_char(rest[i + 1]):
                return None
            i += 2
        else:
            i += 1
    if i >= len(rest) or not rest[i] or _has_dynamic_char(directory) or _has_dynamic_char(rest[i]):
        return None
    return directory, rest[i], rest[i + 1:], frozenset(skipped)


def _expand_pdm(words: list[str], cwd: str, read) -> list[tuple[str, dict[str, str], str]]:
    parsed = pdm_invocation(words)
    if parsed is None:
        return []
    dir_override, root_script, extra_args, skipped = parsed
    base_cwd = _join_rel(cwd, dir_override)
    chain = _walk_folders(base_cwd) if base_cwd is not None else None
    if chain is None:
        return []

    located: tuple[str, dict[str, dict]] | None = None
    for folder in chain:
        rel = "pyproject.toml" if folder == "." else f"{folder}/pyproject.toml"
        body = read(rel)
        if body is None:
            continue
        try:
            scripts, _, _ = parse_pdm(rel, body, need_lines=False)
        except (ValueError, LookupError):
            return []
        located = (folder, scripts)
        break
    if located is None:
        return []
    project_dir, scripts = located
    if root_script not in scripts:
        return []

    emitted: list[tuple[str, dict[str, str], str]] = []
    visiting: set[str] = set()

    def walk(name: str, call_args: list[str], inherited_env: dict[str, str], depth: int) -> None:
        if depth > DEPTH or name in visiting or name in skipped:
            return
        spec = scripts.get(name)
        if not spec:
            return
        visiting.add(name)
        try:
            pre = spec["pre"]
            if pre and ":pre" not in skipped and ":all" not in skipped and pre not in skipped:
                walk(pre, [], inherited_env, depth + 1)
            eff_env = {**inherited_env, **spec["env"]}
            eff_dir = _join_rel(project_dir, spec["cwd"])
            if eff_dir is not None:
                actions = spec["actions"]
                for kind, payload in actions:
                    if kind == "cmd" and isinstance(payload, str):
                        rendered = _format_cmd_string(payload, call_args, append_args=len(actions) == 1)
                        if rendered:
                            emitted.append((eff_dir, dict(eff_env), rendered))
                    elif kind == "argv" and isinstance(payload, list):
                        rendered = _format_cmd_argv(payload, call_args)
                        if rendered:
                            emitted.append((eff_dir, dict(eff_env), rendered))
                    elif kind == "ref" and isinstance(payload, list) and payload:
                        ref_target = payload[0]
                        ref_args = _format_arg_tokens(payload[1:], call_args, append_args=len(actions) == 1)
                        walk(ref_target, ref_args, eff_env, depth + 1)
            post = spec["post"]
            if post and ":post" not in skipped and ":all" not in skipped and post not in skipped:
                walk(post, [], inherited_env, depth + 1)
        finally:
            visiting.discard(name)

    walk(root_script, extra_args, {}, 0)
    return emitted


# ---------------------------------------------------------------------------
# Taskipy (`pyproject.toml` `[tool.taskipy.*]`)
# ---------------------------------------------------------------------------

def _resolve_taskipy_variables(raw_vars: object) -> dict[str, str]:
    if not isinstance(raw_vars, dict):
        return {}
    raw_values: dict[str, str] = {}
    recursive_keys: set[str] = set()
    for key, entry in raw_vars.items():
        if not isinstance(key, str):
            continue
        if isinstance(entry, (str, int, float, bool)):
            raw_values[key] = json.dumps(entry) if isinstance(entry, bool) else str(entry)
        elif isinstance(entry, dict) and isinstance(entry.get("var"), (str, int, float, bool)):
            val = entry["var"]
            raw_values[key] = json.dumps(val) if isinstance(val, bool) else str(val)
            if entry.get("recursive") is True:
                recursive_keys.add(key)

    memo: dict[str, str] = {}

    def resolve_var(key: str, visiting: frozenset[str], depth: int) -> str | None:
        if key not in raw_values:
            return None
        if key in memo:
            return memo[key]
        raw_val = raw_values[key]
        if key not in recursive_keys or depth > DEPTH:
            return raw_val
        if key in visiting:
            return None
        next_visiting = visiting | {key}
        aborted = False

        def sub(inner: str) -> str | None:
            nonlocal aborted
            if aborted or inner in next_visiting:
                return None
            val = resolve_var(inner, next_visiting, depth + 1)
            if val is not None and len(val) > MAX_VAR_LEN:
                aborted = True
                return None
            return val

        expanded, _ = _replace_braces(raw_val, sub)
        if aborted or len(expanded) > MAX_VAR_LEN:
            result = raw_val
        else:
            result = expanded
        if not visiting:
            memo[key] = result
        return result

    return {key: resolve_var(key, frozenset(), 0) or raw_values[key] for key in raw_values}


def parse_taskipy(
    file: str,
    text: str,
    parsed: tuple[dict, dict, list[str]] | None = None,
    *,
    need_lines: bool = True,
) -> tuple[dict[str, dict], dict, list[str]]:
    """Parse `[tool.taskipy.tasks]`, `[tool.taskipy.variables]` and `[tool.taskipy.settings]` from `pyproject.toml`."""
    data, lines, gaps = _load_toml(file, text, parsed, need_lines=need_lines)
    if PurePosixPath(file).name != "pyproject.toml":
        return {}, {}, list(gaps)
    tool_taskipy = (data.get("tool") or {}).get("taskipy") if isinstance(data.get("tool"), dict) else None
    if not isinstance(tool_taskipy, dict):
        return {}, {}, list(gaps)
    tasks_tbl = tool_taskipy.get("tasks")
    if not isinstance(tasks_tbl, dict) or not tasks_tbl:
        return {}, {}, list(gaps)

    raw_settings = tool_taskipy.get("settings") if isinstance(tool_taskipy.get("settings"), dict) else {}
    default_use_vars = bool(raw_settings.get("use_vars") is True)
    default_cwd = raw_settings["cwd"] if isinstance(raw_settings.get("cwd"), str) else None
    runner_prefix = raw_settings["runner"].strip() if isinstance(raw_settings.get("runner"), str) else ""
    variables = _resolve_taskipy_variables(tool_taskipy.get("variables"))

    prefix = ("tool", "taskipy", "tasks")
    base_line = lines.get(prefix) or 1
    declared_names = {k for k in tasks_tbl if isinstance(k, str) and k}
    tasks: dict[str, dict] = {}
    for name, spec in tasks_tbl.items():
        if not isinstance(name, str) or not name:
            continue
        t_prefix = (*prefix, name)
        line = lines.get(t_prefix) or base_line
        cwd = default_cwd
        use_vars = default_use_vars
        env: dict[str, str] = {}
        if isinstance(spec, str):
            raw_cmd = spec
        elif isinstance(spec, dict) and isinstance(spec.get("cmd"), str):
            raw_cmd = spec["cmd"]
            line = lines.get((*t_prefix, "cmd"), line)
            if isinstance(spec.get("cwd"), str):
                cwd = spec["cwd"]
            if isinstance(spec.get("use_vars"), bool):
                use_vars = spec["use_vars"]
            env = _str_env(spec.get("env"))
        else:
            continue

        resolved_cmd = _replace_braces(raw_cmd, lambda var: variables.get(var))[0] if use_vars else raw_cmd
        is_hook = name.startswith(("pre_", "post_"))
        pre_hook = f"pre_{name}" if not is_hook and f"pre_{name}" in declared_names else None
        post_hook = f"post_{name}" if not is_hook and f"post_{name}" in declared_names else None
        needs = [hook for hook in (pre_hook, post_hook) if hook]
        tasks[name] = {
            "name": name,
            "line": line,
            "raw_cmd": raw_cmd,
            "cmd": resolved_cmd,
            "cwd": cwd,
            "env": env,
            "pre": pre_hook,
            "post": post_hook,
            "needs": needs,
            "opens": _opens_of([(line, resolved_cmd)]),
        }
    settings = {"runner": runner_prefix, "cwd": default_cwd, "use_vars": default_use_vars}
    return tasks, settings, list(gaps)


def taskipy_nodes(
    file: str,
    text: str,
    existing_names: set[str] | frozenset[str] = frozenset(),
    parsed: tuple[dict, dict, list[str]] | None = None,
) -> tuple[list[dict], list[str]]:
    """Build `command_nodes` entries for `[tool.taskipy.tasks]`."""
    from daodan.core.premap import command_nodes

    tasks, _, gaps = parse_taskipy(file, text, parsed)
    task_names = list(tasks)
    name_map, _ = _allocate_node_names(task_names, "taskipy", existing_names)
    nodes: list[dict] = []
    for name in task_names:
        task = tasks[name]
        more = {"dir": task["cwd"]} if task["cwd"] else {}
        mapped_needs = [name_map.get(dep, dep) for dep in task["needs"]]
        nodes.append(command_nodes._node(
            file, task["line"], name_map[name], ["task", name], [(task["line"], task["raw_cmd"])],
            needs=mapped_needs, opens=task["opens"], **more,
        ))
    return nodes, gaps


def taskipy_invocation(words: list[str]) -> tuple[str, list[str], bool] | None:
    """Parse `task <name> [args...]` (also inside `uv/poetry/pdm/pipenv run`) or `python -m taskipy.cli <name> [args...]`
    into `(task_name, call_args, explicit_taskipy_module)`."""
    cur, _ = _unwrap_outer_runners(words, frozenset())
    if not cur:
        return None
    prog = PurePosixPath(cur[0]).name
    explicit_module = False
    if prog in ("task", "taskipy"):
        rest = cur[1:]
        explicit_module = prog == "taskipy"
    else:
        tail = _python_module_tail(cur, ("taskipy", "taskipy.cli"))
        if tail is None:
            return None
        rest = tail
        explicit_module = True

    if not rest or rest[0] in TASKIPY_STOP or rest[0].startswith("-"):
        return None
    if _has_dynamic_char(rest[0]):
        return None
    return rest[0], rest[1:], explicit_module


def _locate_taskipy(start_dir: str, read, *, explicit_module: bool) -> tuple[str, dict[str, dict], dict] | None:
    """Find `[tool.taskipy.tasks]` at the nearest `pyproject.toml` at or above `start_dir`.

    When `explicit_module` is `False` (the `task` binary name shared with Go Task), yield to Go Task whenever a
    reached folder declares a `Taskfile.*` without declaring `[tool.taskipy.tasks]` in that same folder.
    """
    from daodan.core.premap import command_nodes

    chain = _walk_folders(start_dir)
    if chain is None:
        return None
    for folder in chain:
        rel = "pyproject.toml" if folder == "." else f"{folder}/pyproject.toml"
        body = read(rel)
        if body is not None:
            try:
                tasks, settings, _ = parse_taskipy(rel, body, need_lines=False)
            except (ValueError, LookupError):
                return None
            return (folder, tasks, settings) if tasks else None
        if not explicit_module:
            has_go_taskfile = any(
                read(tf if folder == "." else f"{folder}/{tf}") is not None
                for tf in command_nodes.TASKFILES
            )
            if has_go_taskfile:
                return None
    return None


def _expand_taskipy(words: list[str], cwd: str, read) -> list[tuple[str, dict[str, str], str]]:
    parsed = taskipy_invocation(words)
    if parsed is None:
        return []
    root_task, extra_args, explicit_module = parsed
    located = _locate_taskipy(cwd, read, explicit_module=explicit_module)
    if located is None:
        return []
    project_dir, tasks, settings = located
    if root_task not in tasks:
        return []

    runner_prefix: str = settings.get("runner") or ""
    emitted: list[tuple[str, dict[str, str], str]] = []
    visiting: set[str] = set()

    def walk(name: str, call_args: list[str], inherited_env: dict[str, str], depth: int) -> None:
        if depth > DEPTH or name in visiting:
            return
        task = tasks.get(name)
        if not task:
            return
        visiting.add(name)
        try:
            if task["pre"]:
                walk(task["pre"], [], inherited_env, depth + 1)
            eff_env = {**inherited_env, **task["env"]}
            eff_dir = _join_rel(project_dir, task["cwd"])
            if eff_dir is not None:
                cmd_line = f"{task['cmd']} {shlex.join(call_args)}".strip() if call_args else task["cmd"].strip()
                single_words = _single_command_words(cmd_line)
                nested = taskipy_invocation(single_words) if single_words is not None else None
                if nested is not None and nested[0] in tasks:
                    walk(nested[0], nested[1], eff_env, depth + 1)
                elif cmd_line:
                    full_cmd = f"{runner_prefix} {cmd_line}".strip() if runner_prefix else cmd_line
                    emitted.append((eff_dir, dict(eff_env), full_cmd))
            if task["post"]:
                walk(task["post"], [], inherited_env, depth + 1)
        finally:
            visiting.discard(name)

    walk(root_task, extra_args, {}, 0)
    return emitted


# ---------------------------------------------------------------------------
# Pipenv (`Pipfile` `[scripts]`)
# ---------------------------------------------------------------------------

def parse_pipenv(
    file: str,
    text: str,
    parsed: tuple[dict, dict, list[str]] | None = None,
    *,
    need_lines: bool = True,
) -> tuple[dict[str, dict], list[str]]:
    """Parse `[scripts]` from `Pipfile`."""
    data, lines, gaps = _load_toml(file, text, parsed, need_lines=need_lines)
    if PurePosixPath(file).name not in PIPFILES:
        return {}, list(gaps)
    scripts_tbl = data.get("scripts")
    if not isinstance(scripts_tbl, dict):
        return {}, list(gaps)

    base_line = lines.get(("scripts",)) or 1
    scripts: dict[str, dict] = {}
    for name, spec in scripts_tbl.items():
        if not isinstance(name, str) or not name:
            continue
        s_prefix = ("scripts", name)
        line = lines.get(s_prefix) or base_line
        runs: list[tuple[int | None, str]] = []
        actions: list[tuple[str, str | list[str]]] = []
        if isinstance(spec, str):
            runs, actions = [(line, spec)], [("cmd", spec)]
        elif isinstance(spec, list) and all(isinstance(x, str) for x in spec) and spec:
            runs, actions = [(line, " ".join(spec))], [("argv", list(spec))]
        elif isinstance(spec, dict):
            if isinstance(spec.get("cmd"), str):
                c_line = lines.get((*s_prefix, "cmd"), line)
                runs, actions = [(c_line, spec["cmd"])], [("cmd", spec["cmd"])]
            elif isinstance(spec.get("cmd"), list):
                argv = [x for x in spec["cmd"] if isinstance(x, str)]
                if argv:
                    c_line = lines.get((*s_prefix, "cmd"), line)
                    runs, actions = [(c_line, " ".join(argv))], [("argv", argv)]
            elif isinstance(spec.get("call"), str):
                c_line = lines.get((*s_prefix, "call"), line)
                runs, actions = [(c_line, f"call: {spec['call']}")], []
        else:
            continue
        scripts[name] = {
            "name": name,
            "line": line,
            "runs": runs,
            "actions": actions,
            "opens": _opens_of(runs, braces=False),
        }
    return scripts, list(gaps)


def pipenv_nodes(
    file: str,
    text: str,
    parsed: tuple[dict, dict, list[str]] | None = None,
) -> tuple[list[dict], list[str]]:
    """Build `command_nodes` entries for `Pipfile` `[scripts]`."""
    from daodan.core.premap import command_nodes

    scripts, gaps = parse_pipenv(file, text, parsed)
    nodes = [
        command_nodes._node(file, spec["line"], name, ["pipenv", "run", name], spec["runs"], opens=spec["opens"])
        for name, spec in scripts.items()
    ]
    return nodes, gaps


def pipenv_invocation(words: list[str]) -> tuple[str, list[str]] | None:
    """Parse `pipenv [opts] run <script> [args...]` into `(script_name, extra_args)`, or `None`."""
    cur, _ = _unwrap_outer_runners(words, frozenset({"pipenv"}))
    if not cur:
        return None
    prog = PurePosixPath(cur[0]).name
    if prog == "pipenv":
        rest = cur[1:]
    else:
        tail = _python_module_tail(cur, ("pipenv",))
        if tail is None:
            return None
        rest = tail

    i = 0
    while i < len(rest) and rest[i].startswith("-"):
        opt = rest[i]
        if opt in HELP_STOP or opt in ("--where", "--venv", "--py", "--envs", "--rm", "--man", "--support"):
            return None
        if "=" not in opt and opt in PIPENV_VALUED:
            if i + 1 >= len(rest) or _has_dynamic_char(rest[i + 1]):
                return None
            i += 2
        else:
            i += 1
    if i >= len(rest) or rest[i] != "run":
        return None
    i += 1
    if i < len(rest) and rest[i] == "--":
        i += 1
    if i >= len(rest) or not rest[i] or rest[i].startswith("-") or _has_dynamic_char(rest[i]):
        return None
    return rest[i], rest[i + 1:]


def _expand_pipenv(words: list[str], cwd: str, read) -> list[tuple[str, dict[str, str], str]]:
    parsed = pipenv_invocation(words)
    if parsed is None:
        return []
    script_name, extra_args = parsed
    chain = _walk_folders(cwd)
    if chain is None:
        return []

    located: tuple[str, dict[str, dict]] | None = None
    for folder in chain:
        rel = "Pipfile" if folder == "." else f"{folder}/Pipfile"
        body = read(rel)
        if body is None:
            continue
        try:
            scripts, _ = parse_pipenv(rel, body, need_lines=False)
        except (ValueError, LookupError):
            return []
        located = (folder, scripts)
        break
    if located is None:
        return []
    project_dir, scripts = located
    spec = scripts.get(script_name)
    if spec is None or not spec["actions"]:
        return []

    emitted: list[tuple[str, dict[str, str], str]] = []
    for kind, payload in spec["actions"]:
        if kind == "cmd" and isinstance(payload, str):
            cmd_line = f"{payload} {shlex.join(extra_args)}".strip() if extra_args else payload.strip()
            if cmd_line:
                emitted.append((project_dir, {}, cmd_line))
        elif kind == "argv" and isinstance(payload, list):
            cmd_line = shlex.join([*payload, *extra_args])
            if cmd_line:
                emitted.append((project_dir, {}, cmd_line))
    return emitted


# ---------------------------------------------------------------------------
# Unified static shell-command listing and CI expansion
# ---------------------------------------------------------------------------

def declared_shell_commands(file: str, text: str) -> list[str]:
    """Return formatted shell command strings declared in Hatch, PDM, Taskipy or Pipenv tables of `file`
    (never Python `{call = \"mod:fn\"}` entries), for static `unittest` discovery in `python_tests`."""
    base = PurePosixPath(file).name
    if base not in ("pyproject.toml", *HATCHFILES, *PIPFILES):
        return []
    parsed = _load_toml(file, text, None, need_lines=False)
    commands: list[str] = []
    if base in ("pyproject.toml", *HATCHFILES):
        envs, _ = parse_hatch(file, text, parsed, need_lines=False)
        for env in envs.values():
            all_scripts = env["scripts"]
            singletons = _hatch_matrix_singletons(env["matrix"], {})
            for script_name, spec in env["own_scripts"].items():
                for raw_cmd in spec["commands"]:
                    stripped = _hatch_strip_ignore(raw_cmd)
                    tokens = _single_command_words(stripped)
                    if not (tokens and tokens[0] in all_scripts and tokens[0] != script_name):
                        formatted = _format_cmd_string(
                            stripped,
                            [],
                            default_args=env["default_args"],
                            env=env["env"],
                            matrix_vars=singletons,
                            hatch_fields=True,
                            append_args=False,
                        )
                        if formatted:
                            commands.append(formatted)
    if base == "pyproject.toml":
        pdm_scripts, _, _ = parse_pdm(file, text, parsed, need_lines=False)
        for spec in pdm_scripts.values():
            for kind, payload in spec["actions"]:
                if kind == "cmd" and isinstance(payload, str):
                    formatted = _format_cmd_string(payload, [], append_args=False)
                    if formatted:
                        commands.append(formatted)
                elif kind == "argv" and isinstance(payload, list):
                    formatted = _format_cmd_argv(payload, [])
                    if formatted:
                        commands.append(formatted)
        taskipy_tasks, settings, _ = parse_taskipy(file, text, parsed, need_lines=False)
        runner_prefix = settings.get("runner") or ""
        for task in taskipy_tasks.values():
            cmd_line = task["cmd"].strip()
            if cmd_line:
                commands.append(f"{runner_prefix} {cmd_line}".strip() if runner_prefix else cmd_line)
    if base in PIPFILES:
        pipenv_scripts, _ = parse_pipenv(file, text, parsed, need_lines=False)
        for spec in pipenv_scripts.values():
            for kind, payload in spec["actions"]:
                if kind == "cmd" and isinstance(payload, str):
                    commands.append(payload)
                elif kind == "argv" and isinstance(payload, list):
                    commands.append(shlex.join(payload))
    return commands


def has_invocation(words: list[str]) -> bool:
    """Whether `words` syntactically invokes Hatch, PDM, Taskipy or Pipenv script execution."""
    return (
        pdm_invocation(words) is not None
        or pipenv_invocation(words) is not None
        or hatch_invocation(words) is not None
        or taskipy_invocation(words) is not None
    )


def expand(words: list[str], cwd: str, read) -> list[tuple[str, dict[str, str], str]]:
    """Expand a Hatch, PDM, Taskipy or Pipenv CLI invocation in `cwd` into `[(effective_cwd, env_vars, shell_cmd)]`.

    Check `pdm run` and `pipenv run` for project-declared scripts before peeling them as outer virtualenv wrappers
    around `hatch` or `task`, matching runtime precedence.
    """
    for expander in (_expand_pdm, _expand_pipenv, _expand_hatch, _expand_taskipy):
        result = expander(words, cwd, read)
        if result:
            return result
    return []
