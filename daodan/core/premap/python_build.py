"""Source: the package folders a Python build configuration declares, read from the file, never run.

`pyproject.toml`: `tool.setuptools.package-dir` and `tool.setuptools.packages.find.where`, hatch's wheel
`packages`, poetry's `packages[].from`, `tool.pdm.build.package-dir`, `tool.uv.build-backend.module-root`;
`setup.cfg`: `options.package_dir`; `setup.py`: a literal `package_dir` passed to `setup()`. General roots become
`source_roots`; named setuptools mappings stay attached to their package.
A configuration that declares none states nothing: the build backend's default (`src` when it
holds the package, else the root) is the backend's rule, and Pyright's, not a fact of the file. The unit's
`registries` are the origins of what the configuration says its dependencies come from: the URLs its requirements
name (`project.dependencies`, its extras, `dependency-groups`, `install_requires` and extras in setup.cfg and setup.py), uv's
indexes (`tool.uv.index`, `index-url`, `extra-index-url`, `find-links`) and Poetry's (`tool.poetry.source`), the git
and URL sources of either. Each script of `[project.scripts]` (PEP 621, read with `tomllib`), and of Poetry's
`[tool.poetry.scripts]` that PEP 621 does not name, is a start of its folder,
the script by its name: the program the project's install puts in its environment, which the exploration restores
(`dynamic.app`); one of `[project.gui-scripts]` too, on the `desktop` surface. No port, no build first.
The entry points of a `setup.cfg` (`[options.entry_points]`, `options.entry_points`) or of a `setup()` call
(`entry_points=`) are not read: a `manifest_partial` gap names them, so a missing start is never a silence.
"""
from __future__ import annotations

import configparser
from pathlib import PurePosixPath

from daodan.core import build_units, python_manifests
from daodan.core.premap.origins import origin, requirement

NAME, VERSION, RANK = "python-build", "daodan/premap/v11", "reader"


def _join(root: str, folder: str) -> str:
    folder = folder.strip().strip("/").removeprefix("./") or "."
    return folder if root == "." else root if folder == "." else f"{root}/{folder}"


def _pyproject(data: dict) -> tuple[list[str], dict]:
    tool = data.get("tool") if isinstance(data.get("tool"), dict) else {}
    found = []
    setuptools = tool.get("setuptools") if isinstance(tool.get("setuptools"), dict) else {}
    package_dir = setuptools.get("package-dir", {})
    if not isinstance(package_dir, dict) or not all(isinstance(value, str) for value in package_dir.values()):
        raise ValueError("tool.setuptools.package-dir must map package names to directories")
    if "" in package_dir:
        found.append(package_dir[""])
    find = (setuptools.get("packages") or {}).get("find") if isinstance(setuptools.get("packages"), dict) else None
    if isinstance(find, dict) and isinstance(find.get("where"), list):
        found += [w for w in find["where"] if isinstance(w, str)]
    table = python_manifests.table
    wheel = table(table(table(tool.get("hatch")).get("build")).get("targets")).get("wheel")
    if isinstance(wheel, dict) and isinstance(wheel.get("packages"), list):
        found += [PurePosixPath(p).parent.as_posix() for p in wheel["packages"] if isinstance(p, str)]
    poetry = tool.get("poetry") if isinstance(tool.get("poetry"), dict) else {}
    found += [p.get("from", ".") for p in _tables(poetry.get("packages")) if isinstance(p.get("from", "."), str)]
    pdm = table(table(tool.get("pdm")).get("build"))
    if isinstance(pdm.get("package-dir"), str):
        found.append(pdm["package-dir"])
    backend = table(table(tool.get("uv")).get("build-backend"))
    if isinstance(backend.get("module-root"), str):
        found.append(backend["module-root"])
    return found, package_dir


def _entry_points_unread(rel: str) -> dict:
    return {"kind": "manifest_partial", "path": rel, "cause": "entry points not read",
            "detail": f"The entry points {rel} declares are not read: their programs are no start and no entry.",
            "remedy": "Declare the programs in pyproject.toml ([project.scripts], [project.gui-scripts])."}


def _strings(value) -> list[str]:
    """The strings of a TOML value: itself, a list's, or those of a table's values."""
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [s for v in value.values() for s in _strings(v)]
    return [v for v in value if isinstance(v, str)] if isinstance(value, list) else []


def _tables(value) -> list[dict]:
    return [t for t in (value if isinstance(value, list) else [value]) if isinstance(t, dict)]


def _origins(data: dict) -> set:
    tool = data.get("tool") if isinstance(data.get("tool"), dict) else {}
    uv = tool.get("uv") if isinstance(tool.get("uv"), dict) else {}
    poetry = tool.get("poetry") if isinstance(tool.get("poetry"), dict) else {}
    found = {requirement(s) for _where, items in python_manifests.lists(data) for s in _strings(items)}
    found |= {origin(url) for key in ("index-url", "extra-index-url", "find-links") for url in _strings(uv.get(key))}
    found |= {origin(t.get("url")) for t in [*_tables(uv.get("index")), *_tables(poetry.get("source"))]}
    found |= {origin(t.get("git") or t.get("url")) for _, _, t in python_manifests.sources(data)}
    return found - {None}


def run(context):
    inventory, roots, registries = context.inventory, {}, {}
    configs, gaps, starts, packages = {}, [], [], []
    locked = python_manifests.uv_manifests(inventory)

    def declarations(rel, parsed):
        declared, unread, _ = parsed
        packages.extend(declared)
        gaps.extend({"path": rel, **gap} for gap in unread)

    for rel in inventory.files:
        name = PurePosixPath(rel).name
        if name not in ("pyproject.toml", "setup.cfg", "setup.py"):
            continue
        root = PurePosixPath(rel).parent.as_posix() if "/" in rel else "."
        config = configs.setdefault(root, {})
        try:
            text = inventory.text(rel)
            if name == "pyproject.toml":
                data = python_manifests.document(inventory, rel, text)
                if rel in locked:
                    declarations(rel, build_units.python_dependencies(data, inventory, rel))
                found, mapping = _pyproject(data)
                origins = _origins(data)
                if mapping:
                    config["package_dir"] = mapping
                project, commands = data.get("project") or {}, {}
                if isinstance(project, dict):
                    commands = {key: dict(project[key]) for key in ("scripts", "gui-scripts")
                                if isinstance(project.get(key), dict) and project[key]}
                    if commands:
                        config["entry_points"] = commands
                    starts += [{"root": root, "mode": "run", "runner": script, "argv": [script],
                                "declared_in": f"{rel}#project.{key}.{script}", "port": None, "needs_build": False,
                                **({"surface": "desktop"} if key == "gui-scripts" else {})}
                               for key, scripts in commands.items() for script in sorted(scripts)]
                tool = python_manifests.table(data.get("tool"))
                poetry = python_manifests.table(tool.get("poetry")).get("scripts")
                poetry = {name: target for name, target in (poetry if isinstance(poetry, dict) else {}).items()
                          if isinstance(target, (str, dict)) and name not in commands.get("scripts", {})}
                if poetry:  # Poetry's own table: the programs its install puts in the environment, as PEP 621's
                    config.setdefault("entry_points", {}).setdefault("scripts", {}).update(poetry)
                    starts += [{"root": root, "mode": "run", "runner": script, "argv": [script],
                                "declared_in": f"{rel}#tool.poetry.scripts.{script}", "port": None,
                                "needs_build": False} for script in sorted(poetry)]
            elif name == "setup.cfg":
                parser, groups = python_manifests.document(inventory, rel, text)
                if parser.has_section("options.entry_points") or parser.has_option("options", "entry_points"):
                    gaps.append(_entry_points_unread(rel))
                if _join(root, "pyproject.toml") in locked:
                    declarations(rel, build_units._python_requirements(groups, inventory, rel))
                value = parser.get("options", "package_dir", fallback="")
                chunks = value.splitlines() if "\n" in value else value.split(",")
                mapping = {}
                for item in filter(str.strip, chunks):
                    key, path = item.split("=", 1)
                    mapping[key.strip()] = path.strip()
                if mapping:
                    config.setdefault("package_dir", mapping)
                found = [mapping[""]] if "" in mapping else []
                origins = {requirement(line) for _where, items in groups for line in items} - {None}
            else:
                values = python_manifests.document(inventory, rel, text)
                groups = list(python_manifests.setup_groups(values))
                if "entry_points" in values:
                    gaps.append(_entry_points_unread(rel))
                if _join(root, "pyproject.toml") in locked:
                    declarations(rel, build_units._python_requirements(groups, inventory, rel))
                origins = {requirement(s) for _, items in groups for s in _strings(items)} - {None}
                mapping = values.get("package_dir", {})
                if not isinstance(mapping, dict) or not all(isinstance(k, str) and isinstance(v, str)
                                                            for k, v in mapping.items()):
                    gaps.append({"kind": "not_executed", "path": rel, "cause": "computed package_dir",
                                 "detail": "setup() computes its package_dir.",
                                 "remedy": "Use a literal mapping or declare tool.setuptools.package-dir "
                                           "in pyproject.toml."})
                    mapping = {}
                if mapping:
                    config.setdefault("package_dir", mapping)
                found = [mapping[""]] if "" in mapping else []
        except (ValueError, configparser.Error) as error:
            gaps.append({"kind": "manifest_unreadable", "path": rel, "cause": type(error).__name__,
                         "detail": str(error), "remedy": "Check the build configuration syntax and package paths."})
            continue
        roots.setdefault(root, set()).update(_join(root, f) for f in found)
        registries.setdefault(root, set()).update(origins)
    units = [{"root": root, "kind": "python-project", **({"source_roots": sorted(found)} if found else {}),
              **({"config": configs[root]} if configs[root] else {}),
              **({"registries": sorted(registries[root])} if registries[root] else {})}
             for root, found in sorted(roots.items()) if found or registries[root] or configs[root]]
    starts.sort(key=lambda entry: (entry["root"], entry["declared_in"]))
    facts = {key: items for key, items in (("units", units), ("starts", starts), ("packages", packages)) if items}
    return {"facts": facts, "gaps": gaps} if facts or gaps else None
