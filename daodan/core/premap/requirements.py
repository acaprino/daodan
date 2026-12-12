"""Source: pip's requirements files, read with pip's own parser (`pip-requirements-parser`), never run.

A requirements file is a `.txt` or `.in` whose name holds `requirements`, or one in a `requirements/` folder
(it belongs to the folder above). A folder whose only Python manifest is a requirements file is a
`python-project` unit, without a name, its manifest `requirements.in`, else `requirements.txt`, else the first
by name; a requirements file beside a `pyproject.toml` or below a Python unit adds to that unit and makes no
other. `-r` includes belong to the including file's unit, `-c` constraints to none; `-e` and bare local paths
(from the unit's folder, where pip runs) are edges to the unit at that path, and one outside the copy or absolute
is `local_dependency_refused` (`preparation.refusal`); the origins of `--index-url`,
`--extra-index-url`, `--find-links` and of the URL a requirement names (`name @ URL`, a VCS URL, `-e URL`) are
registries. A file pip-compile wrote (its header names the `.in` it compiled) goes with
that `.in`. Every requirements file of a unit is in its `config.requirements`. Its named requirements are package signs.
"""
from __future__ import annotations

import configparser
import posixpath
from pathlib import Path, PurePosixPath
import re
import tempfile
import tomllib

from daodan.core.build_units import normalize_pypi_name
from daodan.core import graph_algorithms, preparation, python_manifests
from daodan.core.premap.origins import origin

NAME, VERSION, RANK = "requirements", "daodan/premap/v6", "reader"
# pip-compile's header names the `.in` it compiled: a comment, text without grammar.
COMPILED = re.compile(r"^#\s+pip-compile\b.*?\s(\S+\.in)\s*$")
PREFERRED = ("requirements.in", "requirements.txt")
INDEXES = ("index_url", "extra_index_urls", "find_links")  # pip's option names (`dest`) for where packages come from


def read(text: str):
    """A requirements file as pip reads it, with pip's own parser (`pip-requirements-parser`: pip's `req_file.py`
    and `constructors.py` as a library): its requirements, its option lines (`-r`, `-c`, the indexes), its invalid
    lines; nested files are not followed. The parser reads a path: the text goes to a temporary file with a UTF-8
    BOM, which pip decodes before any locale."""
    from pip_requirements_parser import RequirementsFile
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "requirements.txt"
        path.write_text(text, encoding="utf-8-sig")
        return RequirementsFile.from_file(str(path))


def wheel_requirements(parsed) -> list[str]:
    """Registry requirements for the indexer. Pip keeps markers separately from the PEP 508 requirement.

    A wheel URL can have a name and a version too. Exclude every link and leave pip options in the file.
    """
    return sorted({str(req.req) + req.dumps_marker() for req in parsed
                   if req.req is not None and req.link is None and not req.is_editable and not req.is_constraint})


def local_path(link) -> str | None:
    """The path pip's `link` names (a folder, an archive): as written, or a `file:` URL's; None for another URL."""
    from pip_requirements_parser import is_url
    if link is None:
        return None
    if not is_url(link.url):
        return link.url
    return link.path if link.scheme == "file" else None


def local_requirements(rel: str, text: str) -> list[tuple[str, str]]:
    """The local dependencies a Python manifest declares, `(entry, path as written)`: in a requirements file
    (pip's parser) each `-e PATH`, bare path or `file:` URL; in `pyproject.toml` (`tomllib`) each `path` source of
    `[tool.uv.sources]` and of Poetry's dependency tables, and each PEP 508 `name @ file:...` of its lists."""
    if PurePosixPath(rel).name != "pyproject.toml":
        return [(req.line or "", path) for req in read(text).requirements
                for path in [local_path(req.link)] if path is not None]
    from pip_requirements_parser import build_install_req
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError:
        return []
    found = []
    for _where, key, entry in _sources(data):
        if isinstance(entry.get("path"), str):
            found.append((key, entry["path"]))
    for item in _lists(data):
        try:
            req = build_install_req(item.strip())
        except Exception:  # pip's refusal of a string that is no requirement
            continue
        path = local_path(req.link) if req.req is None or req.req.url else None
        if path is not None:
            found.append((req.name or item, path))
    return found


def _lists(data: dict) -> list[str]:
    """PEP 508 declaration strings shared with unit, registry and test discovery."""
    return [item for _where, items in python_manifests.lists(data) for item in _strings(items)]


def _sources(data: dict) -> list[tuple[str, str, dict]]:
    """`(table, name, entry)` of each source table of a `pyproject.toml`: `[tool.uv.sources]` (an entry or a list
    of them) and Poetry's dependency tables."""
    tool = _table(data.get("tool"))
    tables = [("tool.uv.sources", _table(_table(tool.get("uv")).get("sources"))),
              *python_manifests.poetry_tables(data)]
    return [(where, key, entry) for where, table in tables for key, value in table.items()
            for entry in (value if isinstance(value, list) else [value]) if isinstance(entry, dict)]


def vcs(text: str) -> tuple[str, str] | None:
    """`(name, URL)` of one requirement that names a VCS URL, as pip reads it: PEP 508 `name @ git+URL` (parsed by
    `packaging`) or pip's `git+URL#egg=name`; the URL without its `git+`; None for any other requirement."""
    from pip_requirements_parser import build_install_req
    try:
        req = build_install_req(str(text).strip())
    except Exception:  # pip's own refusal of a line that is no requirement: InstallationError, InvalidRequirement
        return None
    if req.link is None or not req.link.is_vcs:
        return None
    return req.name or "", req.link.url.split("+", 1)[1]


def _strings(value) -> list[str]:
    if isinstance(value, str):
        return [value]
    return [item for item in value if isinstance(item, str)] if isinstance(value, list) else []


def _table(value) -> dict:
    return value if isinstance(value, dict) else {}


def vcs_requirements(rel: str, text: str) -> list[tuple[str, str]]:
    """The VCS requirements a Python manifest declares, `(name, URL)`: a requirements file read by pip's parser;
    in `pyproject.toml` (`tomllib`) the PEP 508 lists (`[project]` dependencies and extras, `[dependency-groups]`,
    `[build-system]`, uv's `dev-dependencies`) and the `git` sources of `[tool.uv.sources]` and of Poetry's
    dependency tables; in `setup.cfg` (`configparser`) the requirement options of `[options]` and
    `[options.extras_require]`; in `setup.py` the literal requirements passed to `setup()`; any other
    file is a requirements file."""
    name = PurePosixPath(rel).name
    found: list = []
    if name == "pyproject.toml":
        try:
            data = tomllib.loads(text)
        except tomllib.TOMLDecodeError:
            return []
        found += [vcs(item) for item in _lists(data)]
        found += [(key, entry["git"]) for _where, key, entry in _sources(data) if isinstance(entry.get("git"), str)]
    elif name == "setup.cfg":
        try:
            parser, groups = python_manifests.setup_cfg(text)
        except configparser.Error:
            return []
        found += [vcs(item) for _where, items in groups for item in items]
        found += [vcs(line) for key in ("setup_requires", "tests_require", "dependency_links")
                  for line in parser.get("options", key, fallback="").splitlines() if line.strip()]
    elif name == "setup.py":
        try:
            values = python_manifests.setup_keywords(text)
        except ValueError:
            return []
        groups = [values.get(key) for key in ("install_requires", "setup_requires", "tests_require", "dependency_links")]
        groups.extend(_table(values.get("extras_require")).values())
        found += [vcs(item) for group in groups for item in _strings(group)]
    else:  # a requirements file
        found += [(req.name or "", req.link.url.split("+", 1)[1]) for req in read(text).requirements
                  if req.link is not None and req.link.is_vcs]
    return [item for item in found if item]


def _parent(rel: str) -> str:
    return PurePosixPath(rel).parent.as_posix() if "/" in rel else "."


def _join(folder: str, name: str) -> str:
    value = posixpath.normpath(name if folder == "." else f"{folder}/{name}")
    return "." if value in ("", ".") else value


def _inside(rel: str, root: str) -> bool:
    return root == "." or rel == root or rel.startswith(root + "/")


def is_requirements(rel: str) -> bool:
    path = PurePosixPath(rel)
    return path.suffix in (".txt", ".in") and ("requirements" in path.name or path.parent.name == "requirements")


def _home(rel: str) -> str:
    """The folder a requirements file speaks for: its own, or the one above a `requirements/` folder."""
    folder = _parent(rel)
    return _parent(folder) if PurePosixPath(folder).name == "requirements" else folder


def _parse(text: str) -> dict:
    found = read(text)
    out = {"includes": [], "constraints": [], "origins": set(), "paths": [], "requirements": found.requirements,
           "invalid": [item.line_number for item in found.invalid_lines]}
    first = min((item.line_number for item in [*found.options, *found.requirements, *found.invalid_lines]),
                default=None)
    out["compiled"] = next((match[1] for comment in found.comments
                            if (first is None or comment.line_number < first)
                            and (match := COMPILED.fullmatch(comment.line))), None)
    for line in found.options:
        out["includes"] += line.options.get("requirements") or []
        out["constraints"] += line.options.get("constraints") or []
        out["origins"] |= {origin(url) for key in INDEXES for url in _strings(line.options.get(key))}
    for req in found.requirements:
        path = local_path(req.link)
        if path is not None:  # `-e PATH`, a bare path, a `file:` URL: an edge to the unit there
            out["paths"].append(path)
        elif req.link is not None:  # `name @ URL`, a VCS URL, `-e URL`, an archive's URL
            out["origins"].add(origin(req.link.url))
    out["origins"].discard(None)
    return out


def _in_files(context) -> dict[str, str]:
    """The `.in` requirements files of the folders the snapshot holds: the snapshot does not inventory `.in`, so
    they are read from disk, in those folders only (the map's perimeter)."""
    from daodan.core import confinement
    found = {}
    for folder in sorted(context.inventory.directories):
        base = context.root / folder if folder != "." else context.root
        try:
            names = sorted(p.name for p in base.iterdir() if p.is_file())
        except OSError:
            continue
        for name in names:
            rel = name if folder == "." else f"{folder}/{name}"
            if rel.endswith(".in") and is_requirements(rel):
                confinement.reject_link_chain(base / name)
                found[rel] = (base / name).read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    return found


def run(context):
    inventory = context.inventory
    disk = _in_files(context)
    files = sorted({rel for rel in inventory.files if is_requirements(rel)} | set(disk))
    if not files:
        return None
    text = lambda rel: disk[rel] if rel in disk else inventory.text(rel)  # noqa: E731
    from daodan.core.premap.module_graph import references
    ref = references(context.graph)
    known = {m["members"][0]["path"] for m in context.graph["modules"]
             if m["provenance"] == "build" and "python" in m["ecosystems"]}
    python = sorted(known | {_parent(rel) for rel in python_manifests.uv_manifests(inventory)},
                    key=lambda r: (-len(r), r == ".", r))
    roots = {m["members"][0]["path"]: ref[m["id"]] for m in context.graph["modules"] if m["provenance"] == "build"}
    parsed = {rel: _parse(text(rel)) for rel in files}
    compiled = {rel: _join(_parent(rel), parsed[rel]["compiled"]) for rel in files if parsed[rel]["compiled"]}
    included = {_join(_parent(rel), name) for rel in files for name in parsed[rel]["includes"]}
    for target in sorted(included & set(inventory.files) - set(files)):
        files.append(target)
        parsed[target] = _parse(text(target))
    files.sort()
    constraints = {_join(_parent(rel), name) for rel in files for name in parsed[rel]["constraints"]}
    # Each file's unit folder: a file no other includes speaks for its own folder; an included one goes with
    # the first file that includes it.
    home = {}
    for rel, (_, includer) in graph_algorithms.breadth_first_search(
            [rel for rel in files if rel not in included and rel not in constraints], lambda rel: [
                target for name in parsed[rel]["includes"] if (target := _join(_parent(rel), name)) in parsed]).items():
        home[rel] = _home(rel) if includer is None else home[includer]  # a parent comes before its children
    for rel in files:
        if rel not in home and rel not in constraints:
            home[rel] = _home(rel)
    for rel, source in compiled.items():  # a lock goes with the `.in` it compiles, even when used as a constraint
        if source in home:
            home[rel] = home[source]
    units, by_folder = [], {}
    gaps = [{"kind": "manifest_unreadable", "path": rel, "cause": "invalid pip input",
             "detail": f"pip rejected line {number}.", "remedy": "Correct the requirement or its pip options."}
            for rel in files for number in parsed[rel]["invalid"]]
    for rel, folder in sorted(home.items()):
        by_folder.setdefault(folder, []).append(rel)
    for folder, members in sorted(by_folder.items()):
        owner = next((root for root in python if _inside(folder, root)), None)
        wheels = {rel: wheel_requirements(parsed[rel]["requirements"]) for rel in members if rel.endswith(".txt")}
        unit = {"root": owner or folder, "kind": "python-project",
                "config": {"requirements": sorted(members), "wheel_requirements": wheels}}
        if owner is None:
            names = [m for m in members if m not in compiled]
            unit["manifest"] = next((_join(folder, p) for p in PREFERRED if _join(folder, p) in names), sorted(names)[0]
                                    if names else sorted(members)[0])
            unit["name"] = None
        origins, depends = set(), set()
        for rel in members:
            if rel in compiled:
                continue
            facts = parsed[rel]
            origins |= facts["origins"]
            for path in facts["paths"]:  # pip reads a local path from where it runs: the unit's folder
                target = _join(folder, path)
                if target in roots:
                    depends.add(roots[target])
                else:  # one outside the copy or absolute is the preparation's refusal (`preparation.refusal`)
                    gaps.append(preparation.refusal(rel, path, folder, path) or {
                        "kind": "dependency_unresolved", "path": rel, "cause": "missing local project",
                        "detail": f"{path}: no build unit at {target}",
                        "remedy": "Check the local requirement's path and its package manifest."})
        if origins:
            unit["registries"] = sorted(origins)
        if depends:
            unit["depends_on"] = sorted(depends)
        units.append(unit)
    packages: list[dict] = []
    seen_pkgs: set[tuple[str, str]] = set()
    for rel in files:
        if rel in constraints:
            continue
        for req in parsed[rel]["requirements"]:
            # a named requirement, bare or `name @ URL`; not an editable, a path, or a URL named by its `#egg=`
            if not req.name or req.is_editable or (req.link is not None and not req.req.url):
                continue
            norm = normalize_pypi_name(req.name)
            version = str(req.specifier) if req.specifier else None
            if (norm, rel) not in seen_pkgs:
                seen_pkgs.add((norm, rel))
                packages.append({"ecosystem": "pypi", "name": norm, "declared_in": f"{rel}#L{req.line_number}",
                                 **({"version": version} if version else {})})
    return {"facts": {"units": units, **({"packages": packages} if packages else {})}, "gaps": gaps}
