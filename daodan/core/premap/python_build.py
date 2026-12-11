"""Source: the package folders a Python build configuration declares, read from the file, never run.

`pyproject.toml`: `tool.setuptools.package-dir` and `tool.setuptools.packages.find.where`, hatch's wheel
`packages`, poetry's `packages[].from`, `tool.pdm.build.package-dir`, `tool.uv.build-backend.module-root`;
`setup.cfg`: `options.package_dir`; `setup.py`: a literal `package_dir={'': 'x'}`. General roots become
`source_roots`; named setuptools mappings from TOML and INI stay attached to their package.
A configuration that declares none states nothing: the build backend's default (`src` when it
holds the package, else the root) is the backend's rule, and Pyright's, not a fact of the file. The unit's
`registries` are the origins of what the configuration says its dependencies come from: the URLs its requirements
name (`project.dependencies`, its extras, `dependency-groups`, setup.cfg's `install_requires` and extras), uv's
indexes (`tool.uv.index`, `index-url`, `extra-index-url`, `find-links`) and Poetry's (`tool.poetry.source`), the git
and URL sources of either. Each script of `[project.scripts]` (PEP 621, read with `tomllib`), and of Poetry's
`[tool.poetry.scripts]` that PEP 621 does not name, is a start of its folder,
the script by its name: the program the project's install puts in its environment, which the exploration restores
(`dynamic.app`); one of `[project.gui-scripts]` too, on the `desktop` surface. No port, no build first.
A main.py that calls an imported desktop toolkit also gives a source-backed start proposal.
"""
from __future__ import annotations

import configparser
from pathlib import PurePosixPath
import re
import tomllib

from daodan.core.commands import GRADES
from daodan.core.premap import python_gui
from daodan.core.premap.origins import origin, requirement

NAME, VERSION, RANK = "python-build", "daodan/premap/v4", "reader"
SETUP_PY = re.compile(r"""package_dir\s*=\s*\{\s*['"]['"]\s*:\s*['"]([^'"]+)['"]""")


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
    wheel = (((tool.get("hatch") or {}).get("build") or {}).get("targets") or {}).get("wheel") or {}
    if isinstance(wheel, dict) and isinstance(wheel.get("packages"), list):
        found += [PurePosixPath(p).parent.as_posix() for p in wheel["packages"] if isinstance(p, str)]
    poetry = tool.get("poetry") if isinstance(tool.get("poetry"), dict) else {}
    found += [p.get("from", ".") for p in poetry.get("packages") or [] if isinstance(p, dict)]
    pdm = ((tool.get("pdm") or {}).get("build") or {}) if isinstance(tool.get("pdm"), dict) else {}
    if isinstance(pdm.get("package-dir"), str):
        found.append(pdm["package-dir"])
    backend = ((tool.get("uv") or {}).get("build-backend") or {}) if isinstance(tool.get("uv"), dict) else {}
    if isinstance(backend.get("module-root"), str):
        found.append(backend["module-root"])
    return found, package_dir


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
    project = data.get("project") if isinstance(data.get("project"), dict) else {}
    tool = data.get("tool") if isinstance(data.get("tool"), dict) else {}
    uv = tool.get("uv") if isinstance(tool.get("uv"), dict) else {}
    poetry = tool.get("poetry") if isinstance(tool.get("poetry"), dict) else {}
    found = {requirement(s) for s in [*_strings(project.get("dependencies")),
                                      *_strings(project.get("optional-dependencies")),
                                      *_strings(data.get("dependency-groups"))]}
    found |= {origin(url) for key in ("index-url", "extra-index-url", "find-links") for url in _strings(uv.get(key))}
    found |= {origin(t.get("url")) for t in [*_tables(uv.get("index")), *_tables(poetry.get("source"))]}
    groups = [g.get("dependencies") for g in (poetry["group"].values() if isinstance(poetry.get("group"), dict)
                                              else ()) if isinstance(g, dict)]
    found |= {origin(t.get("git") or t.get("url")) for tables in (uv.get("sources"), poetry.get("dependencies"),
                                                                  poetry.get("dev-dependencies"), *groups)
              if isinstance(tables, dict) for value in tables.values() for t in _tables(value)}
    return found - {None}


def run(context):
    inventory, roots, registries = context.inventory, {}, {}
    configs, gaps, starts = {}, [], []
    for rel in inventory.files:
        name = PurePosixPath(rel).name
        if name not in ("pyproject.toml", "setup.cfg", "setup.py"):
            continue
        root = PurePosixPath(rel).parent.as_posix() if "/" in rel else "."
        config = configs.setdefault(root, {})
        try:
            text = inventory.text(rel)
            if name == "pyproject.toml":
                data = tomllib.loads(text)
                found, mapping = _pyproject(data)
                origins = _origins(data)
                if mapping:
                    config["package_dir"] = mapping
                project, commands = data.get("project") or {}, {}
                if isinstance(project, dict):
                    commands = {key: project[key] for key in ("scripts", "gui-scripts")
                                if isinstance(project.get(key), dict) and project[key]}
                    if commands:
                        config["entry_points"] = commands
                    starts += [{"root": root, "mode": "run", "runner": script, "argv": [script],
                                "declared_in": f"{rel}#project.{key}.{script}", "port": None, "needs_build": False,
                                **({"surface": "desktop"} if key == "gui-scripts" else {})}
                               for key, scripts in commands.items() for script in sorted(scripts)]
                poetry = ((data.get("tool") or {}).get("poetry") or {}).get("scripts")
                poetry = {name: target for name, target in (poetry if isinstance(poetry, dict) else {}).items()
                          if isinstance(target, (str, dict)) and name not in commands.get("scripts", {})}
                if poetry:  # Poetry's own table: the programs its install puts in the environment, as PEP 621's
                    config.setdefault("entry_points", {}).setdefault("scripts", {}).update(poetry)
                    starts += [{"root": root, "mode": "run", "runner": script, "argv": [script],
                                "declared_in": f"{rel}#tool.poetry.scripts.{script}", "port": None,
                                "needs_build": False} for script in sorted(poetry)]
            elif name == "setup.cfg":
                parser = configparser.ConfigParser(interpolation=None)
                parser.read_string(text)
                value = parser.get("options", "package_dir", fallback="")
                chunks = value.splitlines() if "\n" in value else value.split(",")
                mapping = {}
                for item in filter(str.strip, chunks):
                    key, path = item.split("=", 1)
                    mapping[key.strip()] = path.strip()
                if mapping:
                    config.setdefault("package_dir", mapping)
                found = [mapping[""]] if "" in mapping else []
                extras = parser.items("options.extras_require") if parser.has_section("options.extras_require") else []
                origins = {requirement(line) for requires in [parser.get("options", "install_requires", fallback=""),
                                                              *(v for _key, v in extras)]
                           for line in requires.splitlines()} - {None}
            else:
                origins = set()
                found = SETUP_PY.findall(text)
        except (ValueError, configparser.Error) as error:
            gaps.append({"kind": "model_failed", "path": rel, "detail": str(error)})
            continue
        roots.setdefault(root, set()).update(_join(root, f) for f in found)
        registries.setdefault(root, set()).update(origins)
    units = [{"root": root, "kind": "python-project", **({"source_roots": sorted(found)} if found else {}),
              **({"config": configs[root]} if configs[root] else {}),
              **({"registries": sorted(registries[root])} if registries[root] else {})}
             for root, found in sorted(roots.items()) if found or registries[root] or configs[root]]
    desktop_roots = {start["root"] for start in starts if start.get("surface") == "desktop"}
    for path, modules in context.desktop_imports.items():
        root = PurePosixPath(path).parent.as_posix()
        if root in desktop_roots:
            continue
        try:
            line = python_gui.launch_line(inventory.text(path), modules)
        except (ValueError, SyntaxError, RecursionError) as error:
            gaps.append({"kind": "model_failed", "path": path, "detail": str(error)})
            continue
        if line is not None:
            starts.append({"root": root, "mode": "run", "runner": "python", "argv": ["python", "main.py"],
                           "surface": "desktop", "declared_in": f"{path}#L{line}", "port": None, "needs_build": False,
                           "grade": GRADES["assistant"], "proposed_by": NAME})
    starts.sort(key=lambda entry: (entry["root"], entry["declared_in"]))
    return {"facts": {"units": units, **({"starts": starts} if starts else {})}, "gaps": gaps} if units or starts or gaps else None
