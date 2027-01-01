"""Source: the package folders a Python build configuration declares, read from the file, never run.

`pyproject.toml`: `tool.setuptools.package-dir` and `tool.setuptools.packages.find.where`, hatch's wheel
`packages`, poetry's `packages[].from`, `tool.pdm.build.package-dir`, `tool.uv.build-backend.module-root`;
`setup.cfg`: `options.package_dir`; `setup.py`: a literal `package_dir` passed to `setup()`. General roots become
`source_roots`; named setuptools mappings stay attached to their package.
A configuration that declares none states nothing: the build backend's default (`src` when it
holds the package, else the root) is the backend's rule, and Pyright's, not a fact of the file. The unit's
`registries` are the origins of what the configuration says its dependencies come from: the URLs its requirements
name (`project.dependencies`, its extras, `dependency-groups`, `install_requires` and extras in setup.cfg and setup.py), uv's
indexes (`tool.uv.index`, `index-url`, `extra-index-url`, `find-links`), Poetry's (`tool.poetry.source`) and PDM's
(`tool.pdm.source`), the git and URL sources of the first two. The `package_origins` of the folder say which package each
one gives: an index marked `explicit`, or `supplemental` in Poetry, gives only the packages that name it, any other may give
every package, and a `uv.lock` or a `poetry.lock` says where each of its own comes from. Each script of
`[project.scripts]` (PEP 621, read with `tomllib`), and of Poetry's
`[tool.poetry.scripts]` that PEP 621 does not name, is a start of its folder,
the script by its name: the program the project's install puts in its environment, which the exploration restores
(`dynamic.app`); one of `[project.gui-scripts]` too, on the `desktop` surface. No port, no build first.
So are the `console_scripts` and `gui_scripts` of a `setup.cfg`'s `[options.entry_points]` (its values split as
setuptools splits them) and of a literal `entry_points=` of `setup()`, read by `importlib.metadata`'s own parser of
`entry_points.txt`, the file setuptools writes from them, where setuptools reads them (`_setup_programs`): with no build
backend or setuptools' own; `setup()`'s, when it gives any, in place of `setup.cfg`'s; none beside a `[project]` that
declares its own. An `options.entry_points` that points to a file, or a computed `entry_points=`, is a
`manifest_partial` gap, so a missing start is never a silence. Evaluated and
not used: setuptools' own `prepare_metadata_for_build_wheel` (PEP 517), which writes `entry_points.txt` without an
install and would read a computed `entry_points=` too, but runs `setup.py`, so only in the container with the backend
installed from the network: the upgrade when computed entry points are measured on several projects. `pip install
--report` and `build`'s metadata hold no entry points. Where setuptools 61 to 68 and 69 onward differ, the programs are
a gap, not a version rule: the pre-map reads files before any install, so it has no resolved setuptools version
(`build-system.requires` is a range), and the difference is no parameter of the tool. A setup.cfg or setup.py whose
requirements setuptools reads beside the folder's `pyproject.toml` (`_setup_requirements`, by field) is in the unit's
`setup_requirements`, with those requirements alone in its `wheel_requirements`, so that the environment of step 5
installs them (`premap.python_runs`); where setuptools' versions differ, a `manifest_partial` gap, as for programs.
The unit's `extras` name, for each extra of `[project.optional-dependencies]` or of the `extras_require` setuptools
reads, the distributions it adds (`packaging`'s names, canonical), so that a start that needs one installs it
(`script_discovery.launchers`). Poetry's `[tool.poetry.extras]` is not read. Which of these starts opens a window is `script_discovery.launchers`'s.
"""
from __future__ import annotations

import configparser
from importlib import metadata
from pathlib import PurePosixPath
import posixpath

from packaging.requirements import InvalidRequirement, Requirement
from packaging.utils import canonicalize_name

from daodan.core.analysis_services import FactContext, FactResult

from daodan.core import build_units, confinement, python_manifests
from daodan.core.premap import poetry, uv
from daodan.core.premap.origins import EVERY, LOCAL, PYPI, disk_text, registries, requirement, source, stated

NAME, VERSION, RANK = "python-build", "daodan/premap/v21", "reader"  # v21: a lockfile without its pyproject.toml
PROJECT_FILES = {"python": "pyproject.toml", "setuptools": ("setup.cfg", "setup.py"), "hatch": "hatch.toml",
                 "pipenv": "Pipfile", "uv": "uv.lock", "poetry": "poetry.lock"}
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
    folder = folder.strip().strip("/") or "."
    value = posixpath.normpath(folder if root == "." else f"{root}/{folder}")
    return "." if value in ("", ".") else value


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


# the fields of `[project]` that setup.cfg's and setup()'s requirement keys fill (setuptools' `_PREVIOUSLY_DEFINED`)
REQUIREMENT_FIELDS = {"install_requires": "dependencies", "extras_require": "optional-dependencies"}


def _setup_requirements(data: dict | None) -> tuple[set[str], set[str]]:
    """The keys of setup.cfg and setup() (`REQUIREMENT_FIELDS`) whose requirements setuptools reads beside this
    `pyproject.toml`, and those its versions read differently. With no build backend or setuptools' own: every key with
    no `[project]`; beside one, a key whose field `project.dynamic` names with no `tool.setuptools.dynamic` file to read
    it from. A field `[project]` declares replaces the key in every version from 61 (`_apply_project_table`); one it
    neither declares nor names in `dynamic`, 69 onward empty (`_handle_missing_dynamic`) where 61 to 68 only warn
    (`_WouldIgnoreField`), as for `_setup_programs`."""
    data = data or {}
    table = python_manifests.table
    backend = table(data.get("build-system")).get("build-backend")
    if backend is not None and backend not in SETUPTOOLS:
        return set(), set()
    project = table(data.get("project"))
    if not project:
        return set(REQUIREMENT_FIELDS), set()
    dynamic = project.get("dynamic") if isinstance(project.get("dynamic"), list) else []
    files = table(table(table(data.get("tool")).get("setuptools")).get("dynamic"))
    read = {key for key, field in REQUIREMENT_FIELDS.items()
            if field not in project and field in dynamic and not files.get(field)}
    return read, {key for key, field in REQUIREMENT_FIELDS.items() if field not in project and field not in dynamic}


def _setup_programs(data: dict | None, programs: dict) -> tuple[dict, str | None]:
    """The programs (`_entry_points`) of setup.cfg or setup() that setuptools installs beside this `pyproject.toml`,
    and why none where its versions differ. setuptools' `_apply_pyprojecttoml` replaces them whole with `[project]`'s
    own entry points (`_unify_entry_points`, from 61); from 69 `_handle_missing_dynamic` also empties them unless
    `project.dynamic` names every table they fill, where 61 to 68 only warn (`_WouldIgnoreField`)."""
    data = data or {}
    table = python_manifests.table
    backend = table(data.get("build-system")).get("build-backend")
    if backend is not None and backend not in SETUPTOOLS:
        return {}, None
    project = table(data.get("project"))
    if not project:  # no (or an empty) `[project]`: setuptools reads setup.cfg and setup() alone
        return programs, None
    dynamic = project.get("dynamic") if isinstance(project.get("dynamic"), list) else []
    own = [key for key in ("scripts", "gui-scripts", "entry-points") if key in project]
    if any(table(project[key]) for key in own) or (table(table(table(data.get("tool")).get("setuptools")).get(
            "dynamic")).get("entry-points") and {"scripts", "gui-scripts", "entry-points"} & set(dynamic)):
        return {}, None  # [project]'s own, or those of the file `tool.setuptools.dynamic` names (`_obtain_entry_points`)
    if own and programs:  # an empty table: 61 to 68 skip it (`if ... and value`), 69 onward replace with it
        return {}, (f"beside an empty [project.{own[0]}], setuptools 69 and later ignore them, while 61 to 68 install "
                    "them")
    missing = sorted(set(programs) - set(dynamic))
    if missing:
        return {}, (f"beside [project], setuptools 69 and later ignore them unless project.dynamic lists "
                    f"{', '.join(missing)}, while 61 to 68 install them")
    return programs, None


def _distributions(lines) -> list[str]:
    """The canonical distribution names of the requirement `lines` (PEP 508, `packaging`), those it parses."""
    names = set()
    for line in lines if isinstance(lines, list) else ():
        try:
            names.add(canonicalize_name(Requirement(line).name))
        except (InvalidRequirement, TypeError):
            continue
    return sorted(names)


def _setup_list(value: str) -> list[str]:
    """A list value of setup.cfg as setuptools splits it: by line, else by comma. Its own `setupcfg._parse_list` is not
    imported: setuptools is no dependency of Daodan on the host."""
    return [chunk.strip() for chunk in (value.splitlines() if "\n" in value else value.split(",")) if chunk.strip()]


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


def _indexes(data: dict) -> list[dict]:
    tool = python_manifests.table(data.get("tool"))
    return [*_tables(python_manifests.table(tool.get("uv")).get("index")),
            *_tables(python_manifests.table(tool.get("poetry")).get("source")),
            *_tables(python_manifests.table(tool.get("pdm")).get("source"))]


def _origins(data: dict, above: list[dict]) -> list[tuple[str | None, str | None]]:
    """`above`: the pyproject.toml of the folders above, the nearest last. A workspace member names their indexes."""
    uv, indexes = python_manifests.table(python_manifests.table(data.get("tool")).get("uv")), _indexes(data)
    named = {"pypi": PYPI}  # Poetry knows it by its name, in any case
    named.update((str(t.get("name")).lower(), t["url"]) for held in (*above, data) for t in _indexes(held) if t.get("url"))
    found = [pair for _where, items in python_manifests.lists(data) for s in _strings(items) if (pair := requirement(s))]
    # Poetry asks a supplemental source only for what no other source has.
    found += [(None if t.get("explicit") is True or t.get("priority") in ("explicit", "supplemental") else EVERY,
               source(t.get("url"))) for t in indexes]
    found += [(EVERY, source(url)) for key in ("index-url", "extra-index-url", "find-links")
              for url in _strings(uv.get(key))]
    found += [(canonicalize_name(name), LOCAL if t.get("path") or t.get("workspace") else source(
        t.get("git") or t.get("url") or named.get(str(t.get("index") or t.get("source")).lower())))
        for _, name, t in python_manifests.sources(data)]
    return found


def run(context: FactContext) -> FactResult | None:
    inventory, roots, pairs = context.inventory, {}, {}  # pairs: root -> each package and its origin (`origins.stated`)
    projects, setup_points = {}, {}  # root -> its pyproject.toml; root -> (file, where, programs) of setup.cfg or setup()
    setup_files = {}  # root -> (file, its requirement groups) of each setup.cfg and setup.py that declares some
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
        if name not in ("pyproject.toml", "hatch.toml", "Pipfile", "setup.cfg", "setup.py"):
            continue
        root = PurePosixPath(rel).parent.as_posix() if "/" in rel else "."
        if name in ("hatch.toml", "Pipfile"):
            if _join(root, "pyproject.toml") not in locked:
                continue
            try:
                data = python_manifests.document(inventory, rel, inventory.text(rel))
                parsed = (
                    build_units.hatch_toml_dependencies(data, inventory, rel)
                    if name == "hatch.toml"
                    else build_units.pipfile_dependencies(data, inventory, rel)[:3]
                )
                declarations(rel, parsed)
            except ValueError as error:
                gaps.append({"kind": "manifest_unreadable", "path": rel, "cause": type(error).__name__,
                             "detail": build_units.parse_error(error),
                             "remedy": "Check the manifest syntax and dependency entries."})
            continue
        config = configs.setdefault(root, {})
        try:
            text = inventory.text(rel)
            if name == "pyproject.toml":
                data = python_manifests.document(inventory, rel, text)
                if rel in locked:
                    declarations(rel, build_units.python_dependencies(data, inventory, rel))
                found, mapping = _pyproject(data)
                origins = []
                if mapping:
                    config["package_dir"] = mapping
                project = python_manifests.table(data.get("project"))
                projects[root] = data
                extras = project.get("optional-dependencies")
                for extra, lines in (extras if isinstance(extras, dict) else {}).items():
                    config.setdefault("extras", {})[canonicalize_name(extra)] = _distributions(lines)
                setuptools = python_manifests.table(python_manifests.table(data.get("tool")).get("setuptools"))
                if python_manifests.table(setuptools.get("dynamic")).get("entry-points"):
                    gaps.append(_entry_points_unread(rel, "a file tool.setuptools.dynamic.entry-points points to"))
                for table in ("scripts", "gui-scripts"):
                    if isinstance(project.get(table), dict):
                        declare(root, rel, f"project.{table}", table, project[table])
                tool = python_manifests.table(data.get("tool"))
                scripts = python_manifests.table(tool.get("poetry")).get("scripts")
                # Poetry's own table: the programs its install puts in the environment, as PEP 621's
                declare(root, rel, "tool.poetry.scripts", "scripts", {
                    name: target for name, target in python_manifests.table(scripts).items()
                    if isinstance(target, (str, dict))})
            elif name == "setup.cfg":
                parser, groups = python_manifests.document(inventory, rel, text)
                if parser.has_section("options.entry_points"):
                    setup_points[root] = (rel, "options.entry_points", _entry_points({
                        group: _setup_list(value) for group, value in parser.items("options.entry_points")}))
                if parser.has_option("options", "entry_points"):
                    gaps.append(_entry_points_unread(rel, "a file it points to"))
                if _join(root, "pyproject.toml") in locked:
                    declarations(rel, build_units._python_requirements(groups, inventory, rel))
                mapping = {}
                for item in _setup_list(parser.get("options", "package_dir", fallback="")):
                    key, path = item.split("=", 1)
                    mapping[key.strip()] = path.strip()
                if mapping:
                    config.setdefault("package_dir", mapping)
                found = [mapping[""]] if "" in mapping else []
                origins = [pair for _where, items in groups for line in items if (pair := requirement(line))]
                if any(items for _where, items in groups):
                    setup_files.setdefault(root, []).append((rel, groups))
            else:
                values = python_manifests.document(inventory, rel, text)
                if values is None:
                    continue
                groups = list(python_manifests.setup_groups(values))
                if "entry_points" in values:
                    if values["entry_points"]:  # setup()'s, any group, in place of setup.cfg's: even unreadable
                        setup_points[root] = (rel, "setup.entry_points", {})
                    declared = _entry_points(values["entry_points"])
                    if declared is None:
                        setup_points[root] = (rel, "setup.entry_points", {})
                        gaps.append(_entry_points_unread(rel, "computed by setup.py"))
                    elif declared:
                        setup_points[root] = (rel, "setup.entry_points", declared)
                if _join(root, "pyproject.toml") in locked:
                    declarations(rel, build_units._python_requirements(groups, inventory, rel))
                origins = [pair for _, items in groups for s in _strings(items) if (pair := requirement(s))]
                if any(_strings(items) for _, items in groups):
                    setup_files.setdefault(root, []).append((rel, groups))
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
                         "detail": build_units.parse_error(error),
                         "remedy": "Check the build configuration syntax and package paths."})
            continue
        roots.setdefault(root, set()).update(_join(root, f) for f in found)
        pairs.setdefault(root, []).extend(origins)
    for root, data in projects.items():
        above = [projects[folder] for path in PurePosixPath(root).parents if (folder := path.as_posix()) in projects]
        pairs[root].extend(_origins(data, above[::-1]))
    for name, tool in (("uv.lock", uv), ("poetry.lock", poetry)):
        # The snapshot can lack the lockfile of a project, and hold one whose pyproject.toml it lacks or cannot read.
        for root in sorted({*projects, *(str(path.parent) for path in map(PurePosixPath, inventory.headers) if path.name == name)}):
            lock = _join(root, name)
            try:
                if (text := disk_text(context, lock)) is not None:
                    pairs.setdefault(root, []).extend(tool.origins(text))
            except confinement.ConfinementError:
                gaps.append({"kind": "manifest_unreadable", "path": lock, "cause": f"{name} is a link",
                             "detail": "The packages that do not come from PyPI are not known.",
                             "remedy": "Keep the lockfile itself in the project, not a link, and scan again."})
            except OSError as error:  # its text names the file's absolute path on this machine
                gaps.append({"kind": "manifest_unreadable", "path": lock, "cause": type(error).__name__,
                             "detail": "The packages that do not come from PyPI are not known.",
                             "remedy": f"Make {name} readable and scan again."})
            except (ValueError, RecursionError) as error:
                gaps.append({"kind": "manifest_unreadable", "path": lock, "cause": type(error).__name__,
                             "detail": build_units.parse_error(error), "remedy": f"Refresh {name} with {tool.NAME} lock."})
    for root, files in setup_files.items():
        read, differ = _setup_requirements(projects.get(root))
        for rel, groups in sorted(files):
            keyed = [(where.split(".")[1], items) for where, items in groups if _strings(items)]
            lines = sorted({item for key, items in keyed if key in read and isinstance(items, list)
                            for item in items if (req := python_manifests.requirement(item)) and not req.url})
            if any(key in read for key, _items in keyed):
                configs[root].setdefault("setup_requirements", []).append(rel)
                configs[root].setdefault("wheel_requirements", {})[rel] = lines
            for parts, items in ((where.split(".", 2), items) for where, items in groups if "extras_require" in read):
                if len(parts) == 3 and parts[1] == "extras_require":
                    extra_name = parts[2].partition(":")[0].strip()  # strip setuptools `:marker` suffixes
                    if not extra_name:
                        continue
                    extra_key = canonicalize_name(extra_name)
                    extras_map = configs[root].setdefault("extras", {})
                    extras_map[extra_key] = sorted({*extras_map.get(extra_key, ()), *_distributions(items)})
            if split := sorted({key for key, _items in keyed if key in differ}):
                fields = ", ".join(REQUIREMENT_FIELDS[key] for key in split)
                gaps.append({"kind": "manifest_partial", "path": rel, "cause": "requirements not read",
                             "detail": f"The {', '.join(split)} {rel} declares are not installed for the analysis: "
                                       f"beside [project], setuptools 69 and later ignore them unless project.dynamic "
                                       f"lists {fields}, while 61 to 68 install them.",
                             "remedy": f"List {fields} in project.dynamic, or declare them in [project]."})
    for root, (rel, where, programs) in sorted(setup_points.items()):
        kept, why = _setup_programs(projects.get(root), programs)
        if why:
            gaps.append(_entry_points_unread(rel, why))
        for table, found in kept.items():
            declare(root, rel, f"{where}.{table}", table, found)
    units = [{"root": root, "kind": "python-project", **({"source_roots": sorted(found)} if found else {}),
              **({"config": configs[root]} if configs[root] else {}),
              **hosts}
             for root, found in sorted(roots.items())
             if (hosts := registries(pairs[root])) or found or configs[root]]
    starts.sort(key=lambda entry: (entry["root"], entry["declared_in"]))
    origins = [row for root, said in sorted(pairs.items()) for row in stated("pypi", root, said)]
    facts = {key: items for key, items in (("units", units), ("starts", starts), ("packages", packages),
                                           ("package_origins", origins)) if items}
    return {"facts": facts, "gaps": gaps} if facts or gaps else None
