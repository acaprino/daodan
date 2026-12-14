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
So are the `console_scripts` and `gui_scripts` of a `setup.cfg`'s `[options.entry_points]` and of a literal
`entry_points=` of `setup()`, read by `importlib.metadata`'s own parser of `entry_points.txt`, the file setuptools writes
from them, where setuptools reads them: with no build backend or setuptools' own, and, beside a `[project]` table, only
for a table `project.dynamic` names (setuptools' rule for `pyproject.toml`). An `options.entry_points` that points to a
file, or a computed `entry_points=`, is a `manifest_partial` gap, so a missing start is never a silence. Evaluated and
not used: setuptools' own `prepare_metadata_for_build_wheel` (PEP 517), which writes `entry_points.txt` without an
install and would read a computed `entry_points=` too, but runs `setup.py`, so only in the container with the backend
installed from the network: the upgrade when computed entry points are measured on several projects. `pip install
--report` and `build`'s metadata hold no entry points. No version rule: the `dynamic` rule holds from setuptools 61,
the first that reads `[project]`. Which of these starts opens a window is `script_discovery.launchers`'s.
"""
from __future__ import annotations

import configparser
from importlib import metadata
from pathlib import PurePosixPath

from daodan.core import build_units, python_manifests
from daodan.core.premap.origins import origin, requirement

NAME, VERSION, RANK = "python-build", "daodan/premap/v12", "reader"
GROUPS = {"console_scripts": "scripts", "gui_scripts": "gui-scripts"}  # setuptools' groups -> PEP 621's tables
SETUPTOOLS = ("setuptools.build_meta", "setuptools.build_meta:__legacy__")


class _Declared(metadata.Distribution):
    """The `entry_points.txt` a build backend would write, so that `importlib.metadata` parses it."""

    def __init__(self, text: str):
        self._text = text

    def read_text(self, filename):
        return self._text if filename == "entry_points.txt" else None

    def locate_file(self, path):
        raise FileNotFoundError(path)


def _entry_points(declared) -> dict[str, dict[str, str]] | None:
    """The programs `declared` names, by PEP 621's table: `declared` is the text of an `entry_points.txt` or a mapping
    of setuptools' groups to their `name = module:attr` lines (a text or a list); None when it is neither (computed)."""
    if isinstance(declared, dict) and all(isinstance(lines, str) or (isinstance(lines, (list, tuple)) and all(
            isinstance(line, str) for line in lines)) for lines in declared.values()):
        declared = "".join(f"[{group}]\n{lines if isinstance(lines, str) else chr(10).join(lines)}\n"
                           for group, lines in declared.items() if group in GROUPS)
    if not isinstance(declared, str):
        return None
    try:
        points = _Declared(declared).entry_points
    except TypeError as error:  # a line without `=`: the file's own gap, never the reader's failure
        raise ValueError(f"entry points: {error}") from error
    found = {GROUPS[group]: {point.name: point.value for point in points.select(group=group)} for group in GROUPS}
    return {table: programs for table, programs in found.items() if programs}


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


def _setup_tables(data: dict) -> set[str]:
    """The tables setuptools takes from setup.cfg and setup() beside this `pyproject.toml`: none under another build
    backend; beside a `[project]` table, only those its `dynamic` names; otherwise both."""
    backend = python_manifests.table(data.get("build-system")).get("build-backend")
    if backend is not None and backend not in SETUPTOOLS:
        return set()
    if "project" not in data:
        return set(GROUPS.values())
    dynamic = python_manifests.table(data["project"]).get("dynamic")
    return {table for table in GROUPS.values() if isinstance(dynamic, list) and table in dynamic}


def _entry_points_unread(rel: str, why: str) -> dict:
    return {"kind": "manifest_partial", "path": rel, "cause": "entry points not read",
            "detail": f"The entry points {rel} declares are not read ({why}): their programs are no start and no entry.",
            "remedy": "Declare the programs literally, or in pyproject.toml ([project.scripts], [project.gui-scripts])."}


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
    setup_tables = {}  # root -> the tables setuptools takes from setup.cfg and setup() there (`_setup_tables`)
    configs, gaps, starts, packages = {}, [], [], []
    locked = python_manifests.uv_manifests(inventory)

    def declarations(rel, parsed):
        declared, unread, _ = parsed
        packages.extend(declared)
        gaps.extend({"path": rel, **gap} for gap in unread)

    def declare(root, rel, where, table, programs):
        """Each program of `programs` (name -> target) a start of `root`, unless an earlier file declared its name."""
        config = configs[root]
        named = {name for held in config.get("entry_points", {}).values() for name in held}
        fresh = {name: target for name, target in programs.items() if name not in named}
        if not fresh:
            return
        config.setdefault("entry_points", {}).setdefault(table, {}).update(fresh)
        for name in sorted(fresh):
            config.setdefault("declared_in", {})[name] = f"{rel}#{where}.{name}"
            starts.append({"root": root, "mode": "run", "runner": name, "argv": [name],
                           "declared_in": f"{rel}#{where}.{name}", "port": None, "needs_build": False,
                           **({"surface": "desktop"} if table == "gui-scripts" else {})})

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
                project = python_manifests.table(data.get("project"))
                setup_tables[root] = _setup_tables(data)
                for table in ("scripts", "gui-scripts"):
                    if isinstance(project.get(table), dict):
                        declare(root, rel, f"project.{table}", table, project[table])
                tool = python_manifests.table(data.get("tool"))
                poetry = python_manifests.table(tool.get("poetry")).get("scripts")
                # Poetry's own table: the programs its install puts in the environment, as PEP 621's
                declare(root, rel, "tool.poetry.scripts", "scripts", {
                    name: target for name, target in (poetry if isinstance(poetry, dict) else {}).items()
                    if isinstance(target, (str, dict))})
            elif name == "setup.cfg":
                parser, groups = python_manifests.document(inventory, rel, text)
                if parser.has_section("options.entry_points"):
                    for table, programs in _entry_points(dict(parser.items("options.entry_points"))).items():
                        if table in setup_tables.get(root, GROUPS.values()):
                            declare(root, rel, f"options.entry_points.{table}", table, programs)
                if parser.has_option("options", "entry_points"):
                    gaps.append(_entry_points_unread(rel, "a file it points to"))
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
                    declared = _entry_points(values["entry_points"])
                    if declared is None:
                        gaps.append(_entry_points_unread(rel, "computed by setup.py"))
                    for table, programs in (declared or {}).items():
                        if table in setup_tables.get(root, GROUPS.values()):
                            declare(root, rel, f"setup.entry_points.{table}", table, programs)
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
