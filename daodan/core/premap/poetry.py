"""Source: Poetry's own resolution of a project, from its `poetry.lock`, never locking again.

`commands` describes, for Daodan's container, in each folder holding a `poetry.lock` beside a `pyproject.toml`:
`poetry show --format json --all --why` (every locked package, its version and the locked packages that require it)
and `poetry show --format json --all --top-level` (those the project requires itself, every group). Poetry reads the
lock and writes nothing in the project: `POETRY_VIRTUALENVS_CREATE=false` creates no environment (Poetry's own stands
in; its installed packages are not read). `read` gives one `package_graphs` entry per folder (`ecosystem` `pypi`, the
path its `poetry.lock`): the project's node (its `pyproject.toml` as `manifest`, its name and version as declared),
a node per locked package, an edge from each to what it requires. `poetry show` does not say where a package comes
from: the lock's `source` table does, for each package PyPI does not give (`package_origins`). A lock that is a link is
not read on the host: a `model_partial` gap. A command that fails is a `model_failed` gap.
"""
from __future__ import annotations

import json
import posixpath
from pathlib import PurePosixPath
import tomllib

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import confinement, preparation
from daodan.core.build_units import normalize_pypi_name as canonicalize_name
from daodan.core.premap.origins import PYPI, disk_text, registries, source, stated, whole

NAME, VERSION, RANK = "poetry", preparation.POETRY_VERSION, "model"
CACHE_KEYS = ("poetry-package-origins-v3",)
ENV = {"POETRY_VIRTUALENVS_CREATE": "false", "POETRY_NO_INTERACTION": "1", "NO_COLOR": "1"}
SHOW = ["poetry", "show", "--format", "json", "--all"]
WHY, TOP = "--why", "--top-level"  # the last word of each command: its answer's key


def commands(context: FactContext) -> list[NativeCommand] | None:
    folders = sorted({PurePosixPath(rel).parent.as_posix() if "/" in rel else "." for rel in context.inventory.files
                      if PurePosixPath(rel).name == "pyproject.toml"}, key=lambda f: (f.count("/"), f))
    return [{"tool": NAME, "argv": [*SHOW, last], "cwd": folder, "env": ENV, "phase": "execute", "needs": [NAME]}
            for folder in folders if (context.root / folder / "poetry.lock").is_file() for last in (WHY, TOP)] or None


def _listed(answer: dict) -> list[dict]:
    """The packages a `poetry show --format json` printed: its last line, the JSON list."""
    lines = (answer.get("stdout") or "").strip().splitlines()
    found = json.loads(lines[-1]) if lines else []
    return [item for item in found if isinstance(item, dict) and item.get("name")]


def _declared(context, manifest: str) -> tuple[str, str | None]:
    """The project's name and version as its pyproject.toml declares them (`[project]`, else `[tool.poetry]`)."""
    data = tomllib.loads(context.inventory.text(manifest) or "")
    for table in (data.get("project") or {}, (data.get("tool") or {}).get("poetry") or {}):
        if table.get("name"):
            return str(table["name"]), (str(table["version"]) if table.get("version") else None)
    return posixpath.basename(posixpath.dirname(manifest)) or ".", None


def _origins(text: str) -> list:
    """The packages of a lock that a source other than PyPI gives: an index, a repository, an archive or a path."""
    return whole("pypi", [(canonicalize_name(p["name"]), source(p["source"].get("url")))
                          for p in tomllib.loads(text).get("package", ()) if p.get("source")], PYPI)


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    answers = {(c["cwd"], c["argv"][-1]): r for c, r in zip(commands, results)}
    graphs, gaps, units, statements = [], [], [], []
    for folder in sorted({c["cwd"] for c in commands}, key=lambda f: (f.count("/"), f)):
        failed = [f"poetry show {last}: {quoted(answers[(folder, last)]['stderr'])[-300:]}"
                  for last in (WHY, TOP) if answers[(folder, last)]["returncode"] != 0]
        if failed:
            gaps.append({"kind": "model_failed", "path": folder, "detail": "; ".join(failed)})
            continue
        try:
            locked, top = _listed(answers[(folder, WHY)]), _listed(answers[(folder, TOP)])
        except ValueError as error:
            gaps.append({"kind": "model_failed", "path": folder, "detail": f"poetry show printed no JSON: {error}"})
            continue
        manifest = posixpath.join(folder, "pyproject.toml").removeprefix("./")
        name, version = _declared(context, manifest)
        locked = sorted(locked, key=lambda item: (canonicalize_name(item["name"]), str(item.get("version"))))
        indices: dict[str, list[int]] = {}
        for index, item in enumerate(locked, start=1):
            indices.setdefault(canonicalize_name(item["name"]), []).append(index)
        nodes = [{"name": name, "version": version, "manifest": manifest, "dependencies": [
            {"to": to} for to in sorted({to for item in top for to in indices.get(canonicalize_name(item["name"]), ())})]}]
        nodes += [{"name": item["name"], "version": str(item.get("version")), "dependencies": []} for item in locked]
        for index, item in enumerate(locked, start=1):
            for parent in item.get("required_by") or ():
                for at in indices.get(canonicalize_name(parent), ()):
                    nodes[at]["dependencies"].append({"to": index})
        for node in nodes:
            node["dependencies"] = [{"to": to} for to in sorted({edge["to"] for edge in node["dependencies"]})]
        graphs.append({"ecosystem": "pypi", "path": posixpath.join(folder, "poetry.lock").removeprefix("./"),
                       "nodes": nodes})
        try:
            pairs = _origins(disk_text(context, graphs[-1]["path"]))
            units.append({"root": folder, "kind": "python-project", **registries(pairs)})
            statements += stated("pypi", folder, pairs)
        except confinement.ConfinementError:
            gaps.append({"kind": "model_partial", "path": graphs[-1]["path"], "cause": "poetry.lock is a link",
                         "detail": "The packages that do not come from PyPI are not known.",
                         "remedy": "Keep the lockfile itself in the project, not a link, and scan again."})
    return {"facts": {key: rows for key, rows in (("package_graphs", graphs), ("units", units),
                                              ("package_origins", statements)) if rows}, "gaps": gaps}
