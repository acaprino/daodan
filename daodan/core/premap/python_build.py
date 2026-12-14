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
`entry_points=` of `setup()`, read by `importlib.metadata`'s own parser of `entry_points.txt`, the file the build
backend writes from them: the first file that names a program, in this order, declares it. An `options.entry_points`
that points to a file, or a computed `entry_points=`, is a `manifest_partial` gap, so a missing start is never a silence.

A start no file puts on a surface is on the `desktop` one when its module, or a package the import runs first, reaches
through the project's imports (`code_graph.file_dependencies`, the snapshot's) a file that imports a toolkit the
registry puts on that surface (`stack_recognition.surface_imports`, the stack-analyser's signs): `reaches` holds the
chain of files, the toolkit, the import and its line. An import inside a function counts as one at the top.
Evaluated and not used: `modulefinder`, a second import resolver beside the snapshot's; the metadata a build backend
or pip prepares in the container (`build --metadata`, `pip install --report`), which runs `setup.py` and holds no
entry points before the install; `importlib.metadata.entry_points()` after the container's editable install, which
comes after the plan that chooses the starts. No version rule: the format of `entry_points.txt` is stable and
`EntryPoints.select` is in every Python Daodan supports. No process, so no CPU or memory of its own; the programs it
finds are no dependency, so the dependency check does not change.
"""
from __future__ import annotations

import configparser
from importlib import metadata
from pathlib import PurePosixPath

from daodan.core import build_units, code_graph, graph_algorithms, python_manifests
from daodan.core.premap.origins import origin, requirement

NAME, VERSION, RANK = "python-build", "daodan/premap/v12", "reader"
GROUPS = {"console_scripts": "scripts", "gui_scripts": "gui-scripts"}  # setuptools' groups -> PEP 621's tables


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
    points = _Declared(declared).entry_points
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


def _entry_points_unread(rel: str, why: str) -> dict:
    return {"kind": "manifest_partial", "path": rel, "cause": "entry points not read",
            "detail": f"The entry points {rel} declares are not read ({why}): their programs are no start and no entry.",
            "remedy": "Declare the programs literally, or in pyproject.toml ([project.scripts], [project.gui-scripts])."}


def _reaches(store, unit: dict, target, deps: dict, signs: dict) -> dict | None:
    """The nearest file importing a toolkit of `signs` that the module of `target` (`module:attr`) reaches through
    `deps`, by breadth-first search: its chain from the module, its toolkit, import and line; None if none."""
    from daodan.core.entry_points.flow_entries import _python_paths  # flow_entries imports this reader
    if not isinstance(target, str):  # Poetry's table form names no module of its own
        return None
    if not (match := metadata.EntryPoint.pattern.match(target)):  # not `module:attr`
        return None
    parts = match["module"].split(".")
    # importing a.b runs a/__init__.py first (the language reference, 5.4.2)
    starts = [path for count in range(1, len(parts) + 1) for path in _python_paths(unit, parts[:count])
              if store.has_file(path)]
    found = graph_algorithms.breadth_first_search(starts, lambda file: sorted(deps.get(file, ())))
    hit = next((file for file in found if file in signs), None)  # in the order of discovery: the nearest first
    if hit is None:
        return None
    chain = [hit]
    while (parent := found[chain[-1]][1]) is not None:
        chain.append(parent)
    return {"chain": chain[::-1], **signs[hit][0]}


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


def _surfaces(context, units: dict, starts: list[dict]) -> None:
    """Put on the `desktop` surface each start without one whose module reaches a desktop toolkit (`_reaches`)."""
    from daodan.core import stack_recognition  # it imports the container, which imports the pre-map
    open_ = [start for start in starts if "surface" not in start]
    signs = stack_recognition.surface_imports(context.stack, "desktop") if open_ else {}
    if not signs or context.store.format != "sqlite":  # a JSON snapshot has no import graph
        return
    deps = code_graph.file_dependencies(context.store.connection)
    for start in open_:
        unit = units.get(start["root"])  # a folder whose configuration failed to read later has no unit
        target = unit and unit["config"]["entry_points"].get("scripts", {}).get(start["runner"])
        if target and (reach := _reaches(context.store, unit, target, deps, signs)):
            start.update(surface="desktop", reaches=reach)


def run(context):
    inventory, roots, registries = context.inventory, {}, {}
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
    _surfaces(context, {unit["root"]: unit for unit in units}, starts)
    starts.sort(key=lambda entry: (entry["root"], entry["declared_in"]))
    facts = {key: items for key, items in (("units", units), ("starts", starts), ("packages", packages)) if items}
    return {"facts": facts, "gaps": gaps} if facts or gaps else None
