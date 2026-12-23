"""Source: tox's own resolved configuration (`tox list` and `tox config`), run in Daodan's container.

`commands` describes, for each folder holding a tox configuration (`tox.toml`, `tox.ini`, `[tool.tox]` in
`pyproject.toml`, or `[tox:tox]` in `setup.cfg`), two offline read-only commands in Daodan's container:
`tox list --no-desc` (all default and extra environments, factor-expanded) and `tox config -e ALL -k ...`
(each environment's resolved `commands`, `deps`, `extras`, `dependency_groups`, `base_python`, `description`,
`package`, `skip_install`, with every factor condition and `{...}` substitution expanded by tox itself).
Neither creates virtual environments, installs packages, or runs project code.

`read` produces:
- `command_files` (`by: "tool"`): one `tox run -e <env>` command node per environment that declares commands,
  with declaration lines from `command_nodes._tox` when configured in `tox.ini`;
- `tests`: one runnable `tox` test entry per folder whose resolved environments run `pytest` or `unittest`
  on a Python version compatible with Daodan's recorder (`>= 3.12`), preferring `py313` -> `py312` -> `py3` -> `py`.
"""
from __future__ import annotations

import configparser
import string
import tomllib
from pathlib import PurePosixPath

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import build_units, preparation
from daodan.core.premap import command_nodes, python_tests

NAME, VERSION, RANK = "tox", preparation.tox.VERSION, "model"
# the second: a parse error said by its line, never its text (`build_units.parse_error`)
CACHE_KEYS = ("locked-uv-and-tox-models-v6", "tox-parse-errors-by-line-v1", "tox-django-runner-v1")
COMMAND_NODES = True
COMMAND_MANIFESTS = ("tox.ini", "tox.toml")
# tox 4 precedence order inside a folder (tox.wiki/en/latest/config.html)
CONFIG_NAMES = ("tox.toml", "tox.ini", "pyproject.toml", "setup.cfg")
CONFIG_KEYS = ("commands", "deps", "extras", "dependency_groups", "description", "package", "skip_install", "base_python")
ENV = {"NO_COLOR": "1", "TOX_WORK_DIR": "/tmp/daodan-tox-work"}


def _has_tox_config(rel: str, text: str) -> bool:
    name = PurePosixPath(rel).name
    if name in ("tox.toml", "tox.ini"):
        return True
    if name == "pyproject.toml":
        try:
            data = tomllib.loads(text)
        except ValueError:
            return False
        tool = data.get("tool")
        return isinstance(tool, dict) and "tox" in tool
    if name == "setup.cfg":
        parser = configparser.ConfigParser(interpolation=None, strict=False)
        try:
            parser.read_string(text)
        except configparser.Error:
            return False
        return parser.has_section("tox:tox")
    return False


def _config_files(inventory) -> dict[str, str]:
    """Map folder -> highest-precedence tox config file relative path in `inventory`."""
    by_folder: dict[str, dict[str, str]] = {}
    for rel in sorted(inventory.files):
        name = PurePosixPath(rel).name
        if name not in CONFIG_NAMES:
            continue
        text = inventory.text(rel) or ""
        if _has_tox_config(rel, text):
            folder = PurePosixPath(rel).parent.as_posix() if "/" in rel else "."
            by_folder.setdefault(folder, {})[name] = rel
    chosen: dict[str, str] = {}
    for folder, found in sorted(by_folder.items(), key=lambda item: (item[0].count("/"), item[0])):
        for name in CONFIG_NAMES:
            if name in found:
                chosen[folder] = found[name]
                break
    return chosen


def commands(context: FactContext) -> list[NativeCommand] | None:
    configs = _config_files(context.inventory)
    if not configs:
        return None
    specs = []
    for folder in configs:
        specs.append({"tool": NAME, "argv": ["tox", "list", "--no-desc"], "cwd": folder, "env": ENV,
                      "phase": "execute", "needs": [NAME]})
        specs.append({"tool": NAME, "argv": ["tox", "config", "-e", "ALL", "-k", *CONFIG_KEYS], "cwd": folder,
                      "env": ENV, "phase": "execute", "needs": [NAME]})
    return specs


def _env_lines(rel: str, text: str) -> dict[str, dict]:
    """Static `tox.ini` declaration metadata keyed by env name (empty for TOML/pyproject/setup.cfg)."""
    if PurePosixPath(rel).name != "tox.ini":
        return {}
    try:
        nodes, _, _ = command_nodes._tox(rel, text, "npm")
    except (ValueError, OSError):
        return {}
    return {node["name"]: node for node in nodes}


def _python(base_python: str) -> tuple[int, int] | None:
    """`(major, minor)` of the `base_python` tox resolved, which it takes from the environment name's factor (`py313`,
    `3.11`, `cpython-3.11`, `pypy-3.10`) or as set. The spec is read in the form virtualenv's
    `PythonSpec.from_string_spec` reads it, letters then the version, dotted or not (`python3.11`, `pypy3.10`, `3.11`,
    `cpython3.12-64`): that parser is in tox's environment in the container, not on the host. A spec without a minor
    (`py3`) gives None.
    shortcut: a path (`/usr/bin/python3.11`) gives None, its version known only once tox finds the interpreter; ask tox
    for it when a project names its Python by a path."""
    spec = next(iter(base_python.split()), "").lower().lstrip(string.ascii_lowercase)
    parts = spec[:len(spec) - len(spec.lstrip(string.digits + "."))].split(".")
    if 2 <= len(parts) <= 3 and all(p.isascii() and p.isdigit() for p in parts[:2]):
        return int(parts[0]), int(parts[1])
    if len(parts) == 1 and parts[0].isdigit() and int(parts[0]) > 9:
        return int(parts[0][0]), int(parts[0][1:])
    return None


def _env_rank(name: str, base_python: str) -> tuple[int, int, str] | None:
    """Preference tuple for picking a recorder-compatible (`>= 3.12`) test environment; None if explicitly `< 3.12`."""
    found = _python(base_python)
    if found is not None:
        if found < (3, 12):
            return None
        if found == (3, 13):
            return (0, 0, name)
        if found == (3, 12):
            return (0, 1, name)
        return (1, found[1], name)
    low = name.lower()
    if low in ("py3", "py", "test", "tests", "unit"):
        return (0, 2, name)
    return (2, 0, name)


def _deps_block(rel: str, section: str, cfg) -> dict | None:
    reqs = [line.strip() for line in cfg.get("deps", "").splitlines() if line.strip()]
    extras = [w for w in cfg.get("extras", "").replace(",", " ").split() if w]
    groups = [w for w in cfg.get("dependency_groups", "").replace(",", " ").split() if w]
    found = {k: v for k, v in (("requirements", reqs), ("extras", extras), ("groups", groups)) if v}
    return {"declared_in": f"{rel}#{section}", **found} if found else None


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    configs = _config_files(context.inventory)
    by_cwd: dict[str, dict[str, dict]] = {}
    for cmd, res in zip(commands, results):
        key = cmd["argv"][1] if len(cmd["argv"]) > 1 else ""
        by_cwd.setdefault(cmd["cwd"], {})[key] = res

    listings, tests, gaps = [], [], []
    for folder, rel in configs.items():
        answers = by_cwd.get(folder) or {}
        cfg_res = answers.get("config")
        if not cfg_res or cfg_res["returncode"] != 0:
            # its output holds what tox resolved, `set_env` values too: by its lines' count only, as below
            printed = len(((cfg_res or {}).get("stdout") or "").splitlines())
            said = quoted((cfg_res or {}).get("stderr"))[-400:] or f"no error output, {printed} lines of output"
            rc = (cfg_res or {}).get("returncode")
            gaps.append({"kind": "model_failed", "path": rel,
                         "cause": "tox config failed", "detail": f"tox config failed (status {rc}): {said}",
                         "remedy": "Check the tox configuration and diagnostics in the container."})
            continue
        parser = configparser.ConfigParser(interpolation=None, strict=False)
        try:
            parser.read_string(cfg_res["stdout"])
        except configparser.Error as exc:  # its lines hold what tox resolved, `set_env` values too: by line only
            gaps.append({"kind": "model_failed", "path": rel, "cause": "invalid tox output",
                         "detail": f"tox config output: {build_units.parse_error(exc)}",
                         "remedy": "Check the tox config output in the container."})
            continue

        list_res = answers.get("list")
        listed_order = ([line.strip() for line in list_res["stdout"].splitlines() if line.strip()]
                        if list_res and list_res["returncode"] == 0 else [])
        static_nodes = _env_lines(rel, context.inventory.text(rel) or "")
        env_sections = {sec[len("testenv:"):]: sec for sec in parser.sections() if sec.startswith("testenv:")}
        ordered_envs = [*dict.fromkeys([*(e for e in listed_order if e in env_sections), *sorted(env_sections)])]

        nodes = []
        test_candidates = []
        for env in ordered_envs:
            section = env_sections[env]
            cfg = parser[section]
            cmd_text = cfg.get("commands", "").strip()
            if not cmd_text:
                continue
            declared = static_nodes.get(env) or static_nodes.get("testenv")
            line = declared["line"] if declared else None
            runs = [[line, command_nodes._flat(item)] for item in cmd_text.splitlines() if item.strip()]
            node = command_nodes.tool_node(rel, rel, line, env, ["tox", "run", "-e", env], declared=declared)
            node["runs"] = runs
            node["open"] = []
            node["root"] = folder
            nodes.append(node)
            try:
                runners = {runner for words in python_tests.tox_commands(cmd_text)
                           if (runner := python_tests.runner(words)[0])}
            except ValueError as error:
                gaps.append({"kind": "model_failed", "path": rel,
                             "cause": "invalid tox command", "detail": f"{section}.commands: {error}",
                             "remedy": "Check the command quoting in the tox config."})
                continue
            rank = _env_rank(env, cfg.get("base_python", ""))
            if runners and rank is not None:
                test_candidates.append((rank, env, section, _deps_block(rel, section, cfg), runners))

        if nodes:
            listings.append({"path": rel, "nodes": nodes, "partial": any(n["line"] is None for n in nodes)})
        if test_candidates:
            test_candidates.sort(key=lambda item: item[0])
            _, best_env, best_section, deps, _ = test_candidates[0]
            entry = {"root": folder, "runner": NAME, "argv": ["tox", "run", "-e", best_env],
                     "declared_in": f"{rel}#{best_section}", "args": []}
            if deps:
                entry["deps"] = deps
            tests.append(entry)
            for direct in context.stated.get("tests", ()):
                if direct["root"] != folder:
                    continue
                runner = direct["runner"]
                deps = next((candidate[3] for candidate in test_candidates if runner in candidate[4]), None)
                if deps:
                    tests.append({"root": folder, "runner": runner, "deps": deps})

    facts = {k: v for k, v in (("command_files", listings), ("tests", tests)) if v}
    return {"facts": facts, "gaps": gaps}
