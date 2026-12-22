"""Source: pip's requirements files, read with pip's own parser (`pip-requirements-parser`), never run.

A requirements file is a `.txt` or `.in` whose name holds `requirements`, or one in a `requirements/` folder
(it belongs to the folder above). A folder whose only Python manifest is a requirements file is a
`python-project` unit, without a name, its manifest `requirements.in`, else `requirements.txt`, else the first
by name; a requirements file beside a `pyproject.toml` or below a Python unit adds to that unit and makes no
other. `-r` includes, followed to the last as pip reads them, belong to the including file's unit (a `.in` is read
from disk, as the snapshot does not hold it; one not read, or a URL, is a `manifest_partial` gap), `-c` constraints to
none; `-e` and bare local paths
(from the unit's folder, where pip runs) are edges to the unit at that path, and one outside the copy or absolute
is `local_dependency_refused` (`preparation.refusal`); the origins of `--index-url`,
`--extra-index-url`, `--find-links` and of the URL a requirement names (`name @ URL`, a VCS URL, `-e URL`) are
registries. The `package_origins` are each requirements file's: pip reads a file with those it includes and constrains
in one run and takes any package from any index of the run, so an index holds for every file of the run it installs, and
a named URL is its package's. The folder of the unit has the named URLs alone, and a URL without a name says no package.
A file pip-compile wrote (its header names the `.in` it compiled) goes with that `.in`, and gives the indexes it was
compiled with. Every requirements file of a unit is in its `config.requirements`. Its named requirements are package signs.
"""
from __future__ import annotations

import configparser
import posixpath
from pathlib import Path, PurePosixPath
import re
import tempfile
import tomllib

from daodan.core.analysis_services import FactContext, FactResult

from daodan.core.build_units import normalize_pypi_name
from daodan.core import graph_algorithms, preparation, python_manifests
from daodan.core.python_manifests import is_requirements
from daodan.core.premap.origins import EVERY, LOCAL, disk_text, origin, registries, source, stated
from daodan.core.paths import inside

NAME, VERSION, RANK = "requirements", "daodan/premap/v11", "reader"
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
    for _where, key, entry in python_manifests.sources(data):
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
        found += [(key, entry["git"]) for _, key, entry in python_manifests.sources(data)
                  if isinstance(entry.get("git"), str)]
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
        groups = [items for _, items in python_manifests.setup_groups(values)]
        groups.extend(python_manifests.setup_lines(values.get(key))
                      for key in ("setup_requires", "tests_require", "dependency_links"))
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


def _home(rel: str) -> str:
    """The folder a requirements file speaks for: its own, or the one above a `requirements/` folder."""
    folder = _parent(rel)
    return _parent(folder) if PurePosixPath(folder).name == "requirements" else folder


def _parse(text: str) -> dict:
    found = read(text)
    out = {"includes": [], "constraints": [], "origins": [], "paths": [], "requirements": found.requirements,
           "invalid": [item.line_number for item in found.invalid_lines]}
    first = min((item.line_number for item in [*found.options, *found.requirements, *found.invalid_lines]),
                default=None)
    out["compiled"] = next((match[1] for comment in found.comments
                            if (first is None or comment.line_number < first)
                            and (match := COMPILED.fullmatch(comment.line))), None)
    for line in found.options:
        out["includes"] += line.options.get("requirements") or []
        out["constraints"] += line.options.get("constraints") or []
        out["origins"] += [(EVERY, source(url)) for key in INDEXES for url in _strings(line.options.get(key))]
    for req in found.requirements:
        path, name = local_path(req.link), req.name and normalize_pypi_name(req.name)
        if path is not None:  # `-e PATH`, a bare path, a `file:` URL: an edge to the unit there
            out["paths"].append(path)
            out["origins"].append((name, LOCAL))
        elif req.link is not None:  # `name @ URL`, a VCS URL, `-e URL`, an archive's URL
            out["origins"].append((name, source(req.link.url)))
    return out


def _read_in(context, rel: str, gaps: list[dict]) -> str | None:
    """A `.in` file's text, read from disk in a folder the snapshot holds (the snapshot does not inventory `.in`);
    None when there is no such file, or when it is a link or cannot be read, which is a gap of its own."""
    from daodan.core import confinement
    try:
        text = disk_text(context, rel)
    except (OSError, confinement.ConfinementError) as error:
        # the error names the file's absolute path on this machine: the gap names it from the project's root
        gaps.append({"kind": "manifest_unreadable", "path": rel, "cause": type(error).__name__,
                     "detail": f"{rel} is a link or cannot be read, so the requirements it lists are not in the map",
                     "remedy": "Keep the file itself in the project, not a link, readable, and scan again."})
        return None
    return None if text is None else text.replace("\r\n", "\n")


def _in_files(context, gaps: list[dict]) -> dict[str, str]:
    """The `.in` requirements files of the folders the snapshot holds (the map's perimeter), each read from disk;
    one that cannot be read is a gap, and the others are still read."""
    found = {}
    for folder in sorted(context.inventory.directories):
        base = context.root / folder if folder != "." else context.root
        try:
            names = sorted(p.name for p in base.iterdir() if p.is_file())
        except OSError:
            continue
        for name in names:
            rel = name if folder == "." else f"{folder}/{name}"
            if rel.endswith(".in") and is_requirements(rel) and (text := _read_in(context, rel, gaps)) is not None:
                found[rel] = text
    return found


def _unread(rel: str, name: str) -> dict:
    """The gap of an include (`-r`) not read: a URL is named by its origin, since its userinfo can hold a token."""
    from pip_requirements_parser import is_url
    said = (origin(name) or "a URL") if is_url(name) else name
    where = "a URL pip fetches" if is_url(name) else _join(_parent(rel), name)
    return {"kind": "manifest_partial", "path": rel, "cause": "include not read",
            "detail": f"-r {said}: {where} was not read, so the requirements pip reads there are not in the map.",
            "remedy": "Keep the included file in the project, readable and not a link, or correct the path."}


def run(context: FactContext) -> FactResult | None:
    inventory = context.inventory
    gaps = []
    disk = _in_files(context, gaps)
    files = sorted({rel for rel in inventory.files if is_requirements(rel)} | set(disk))
    if not files and not gaps:
        return None
    text = lambda rel: disk[rel] if rel in disk else inventory.text(rel)  # noqa: E731
    from daodan.core.premap.module_graph import references
    ref = references(context.graph)
    known = {m["members"][0]["path"] for m in context.graph["modules"]
             if m["provenance"] == "build" and "python" in m["ecosystems"]}
    python = sorted(known | {_parent(rel) for rel in python_manifests.uv_manifests(inventory)},
                    key=lambda r: (-len(r), r == ".", r))
    roots = {m["members"][0]["path"]: ref[m["id"]] for m in context.graph["modules"] if m["provenance"] == "build"}
    parsed, tried = {}, set()

    def includes(rel: str, *options) -> list[str]:
        """The files `rel` includes (`-r`) that the snapshot holds, or a `.in` beside them, each read once: pip reads
        their includes too, to the last. pip's parser can follow them (`include_nested`), but it opens each from disk,
        past the snapshot and the refusal of links, and merges their lines into one file. `options` adds the lists of
        other files (`constraints`)."""
        from pip_requirements_parser import is_url
        if rel not in parsed:
            parsed[rel] = _parse(text(rel))
        targets = [_join(_parent(rel), name) for option in ("includes", *options) for name in parsed[rel][option]
                   if not is_url(name)]
        for target in targets:  # a `.in` whose name the listing of `.in` files does not take (`-r base.in`)
            if target.endswith(".in") and not is_requirements(target) and target not in tried:
                tried.add(target)
                if (said := _read_in(context, target, gaps)) is not None:
                    disk[target] = said
        return [target for target in targets if target in inventory.headers or target in disk]
    files = sorted(graph_algorithms.reachable(files, includes))
    gaps += [_unread(rel, name) for rel in files for name in parsed[rel]["includes"]
             if _join(_parent(rel), name) not in parsed]
    compiled = {rel: _join(_parent(rel), parsed[rel]["compiled"]) for rel in files if parsed[rel]["compiled"]}
    included = {_join(_parent(rel), name) for rel in files for name in parsed[rel]["includes"]}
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

    def run_of(rel: str) -> list[str]:
        """What a pip run on `rel` reads beside it: its includes, its constraints, and the pair of a compiled file."""
        return [*includes(rel, "constraints"), *([compiled[rel]] if compiled.get(rel) in parsed else ()),
                *(lock for lock, source in compiled.items() if source == rel)]

    given = {rel: [] for rel in files}  # each file: the origins of every run that installs what it lists
    for rel in files:
        said = [pair for read in sorted(graph_algorithms.reachable([rel], run_of)) for pair in parsed[read]["origins"]]
        for target in graph_algorithms.reachable([rel], includes):
            given[target] += said
    units, by_folder, origins = [], {}, []
    gaps += [{"kind": "manifest_unreadable", "path": rel, "cause": "invalid pip input",
              "detail": f"pip rejected line {number}.", "remedy": "Correct the requirement or its pip options."}
             for rel in files for number in parsed[rel]["invalid"]]
    for rel, folder in sorted(home.items()):
        by_folder.setdefault(folder, []).append(rel)
    for folder, members in sorted(by_folder.items()):
        owner = next((root for root in python if inside(folder, root)), None)
        wheels = {rel: wheel_requirements(parsed[rel]["requirements"]) for rel in members if rel.endswith(".txt")}
        unit = {"root": owner or folder, "kind": "python-project",
                "config": {"requirements": sorted(members), "wheel_requirements": wheels}}
        if owner is None:
            names = [m for m in members if m not in compiled]
            unit["manifest"] = next((_join(folder, p) for p in PREFERRED if _join(folder, p) in names), sorted(names)[0]
                                    if names else sorted(members)[0])
            unit["name"] = None
        own = [pair for rel in sorted(graph_algorithms.reachable(members, run_of)) for pair in parsed[rel]["origins"]]
        depends = set()
        for rel in members:
            facts = parsed[rel]
            if rel in compiled:
                continue
            for path in facts["paths"]:  # pip reads a local path from where it runs: the unit's folder
                target = _join(folder, path)
                if target in roots:
                    depends.add(roots[target])
                else:  # one outside the copy or absolute is the preparation's refusal (`preparation.refusal`)
                    gaps.append(preparation.refusal(rel, path, folder, path) or {
                        "kind": "dependency_unresolved", "path": rel, "cause": "missing local project",
                        "detail": f"{path}: no build unit at {target}",
                        "remedy": "Check the local requirement's path and its package manifest."})
        unit.update(registries(own))
        origins += stated("pypi", folder if owner is None else owner, [pair for pair in own if pair[0] != EVERY])
        if depends:
            unit["depends_on"] = sorted(depends)
        units.append(unit)
    origins += [row for rel in files for row in stated("pypi", rel, given[rel])]
    packages: list[dict] = []
    seen_pkgs = set()
    for rel in files:
        if rel in constraints:
            continue
        for req in parsed[rel]["requirements"]:
            # a named requirement, bare or `name @ URL`; not an editable, a path, or a URL named by its `#egg=`
            if not req.name or req.is_editable or (req.link is not None and not req.req.url):
                continue
            norm = normalize_pypi_name(req.name)
            version = str(req.specifier) if req.specifier else None
            marker = req.dumps_marker().lstrip("; ")
            key = norm, rel, marker
            if key not in seen_pkgs:
                seen_pkgs.add(key)
                packages.append({"ecosystem": "pypi", "name": norm, "declared_in": f"{rel}#L{req.line_number}",
                                 **({"marker": marker} if marker else {}),
                                 **({"version": version} if version else {})})
    return {"facts": {"units": units, **({"packages": packages} if packages else {}),
                      **({"package_origins": origins} if origins else {})}, "gaps": gaps}
