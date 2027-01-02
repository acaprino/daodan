"""Source: pip's requirements files, read with pip's own parser (`pip-requirements-parser`), never run.

A requirements file is a `.txt` or `.in` whose name holds `requirements`, or one in a `requirements/` folder
(it belongs to the folder above). A folder whose only Python manifest is a requirements file is a
`python-project` unit, without a name, its manifest `requirements.in`, else `requirements.txt`, else the first
by name; a requirements file beside a `pyproject.toml` or below a Python unit adds to that unit and makes no
other. `-r` includes, followed to the last as pip reads them, belong to the including file's unit (a `.in` of any
name is read from disk, as the snapshot holds only one named as above; one not read, or a URL, is a `manifest_partial`
gap), `-c` constraints to none. A `-c` gives the versions to take of what something else installs
(https://pip.pypa.io/en/stable/user_guide/#constraints-files): a requirement without a version has those of its pip run,
with the line that gives them (`version_from`). It does not say that no other command installs its file: the lines stay
requests, and are a catalog's (`catalog: constraints`) only where the project's commands show that the file does nothing
but limit (`_only_limits`). `-e` and bare local paths
(from the unit's folder, where pip runs) are edges to the unit at that path, and one outside the copy or absolute
is `local_dependency_refused` (`preparation.refusal`); a gap of a line gives its number, never its words, since a line
pip refuses can hold a credential; the origins of `--index-url`,
`--extra-index-url`, `--find-links` and of the URL a requirement names (`name @ URL`, a VCS URL, `-e URL`) are
registries. The `package_origins` are each requirements file's: pip reads a file with those it includes and constrains
in one run and takes any package from any index of the run, so an index holds for every file of the run it installs, and
a named URL is its package's. The folder of the unit has the named URLs alone, and a URL without a name says no package.
A file that pip-compile or `uv pip compile` wrote names in its header the `.in` files it compiled, from the folder where
the command ran: the one that its output says, else its own or one above. It has the indexes of those files, and belongs to a unit even when it is a
constraint. A `.in` that only a header names gives its indexes and nothing else. Every requirements file of a unit is in
its `config.requirements`. Its named requirements are package signs.
"""
from __future__ import annotations

import configparser
import posixpath
from pathlib import Path, PurePosixPath
import tempfile
import tomllib

from daodan.core.analysis_services import FactContext, FactResult

from daodan.core.build_units import normalize_pypi_name
from daodan.core import graph_algorithms, preparation, python_manifests
from daodan.core.module_inventory import _decoded
from daodan.core.python_manifests import is_requirements, requirements_home
from daodan.core.premap import shell
from daodan.core.premap.origins import EVERY, LOCAL, disk_data, origin, registries, source, stated
from daodan.core.paths import inside

NAME, VERSION, RANK = "requirements", "daodan/premap/v18", "reader"
PREFERRED = ("requirements.in", "requirements.txt")
PROJECT_FILES = {"pip": python_manifests.REQUIREMENTS}
INDEXES = ("index_url", "extra_index_urls", "find_links")  # pip's option names (`dest`) for where packages come from


def _text(data: bytes) -> str:
    """A requirements file by its byte order mark, as pip decodes it (`pip freeze > requirements.txt` writes UTF-16 in
    Windows PowerShell 5). Without one it is UTF-8, where pip takes the locale of its machine."""
    from pip_requirements_parser import BOMS
    mark, encoding = next((one for one in BOMS if data.startswith(one[0])), (b"", "utf-8"))
    return _decoded(data[len(mark):], encoding)


def read(text: str):
    """A requirements file as pip reads it, with pip's own parser (`pip-requirements-parser`: pip's `req_file.py`
    and `constructors.py` as a library): its requirements, its option lines (`-r`, `-c`, the indexes), its invalid
    lines; nested files are not followed. The parser reads a path: the text goes to a temporary file with a UTF-8
    BOM, which pip decodes before any locale. It does not look at the disk, as pip does, so it takes for a path every
    other line with a `/`: one that holds an address (pip.conf's `index-url = https://...`) is an invalid line here."""
    from pip_requirements_parser import InvalidRequirementLine, RequirementsFile
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "requirements.txt"
        path.write_text(text.removeprefix("\ufeff"), encoding="utf-8-sig")
        found = RequirementsFile.from_file(str(path))
    kept = []
    for req in found.requirements:
        if req.link is None or not _address(req.link.url) or _fetched(req):
            kept.append(req)
        else:
            found.invalid_lines.append(InvalidRequirementLine(req.requirement_line, "not an address pip fetches"))
    found.requirements = kept
    return found


def _address(text: str) -> bool:
    """Whether `text` is an address, or holds one: no local path does, and its userinfo can be a credential. Git's
    `user@host:path` is one, that pip fetches only as a URL (`git+ssh://user@host/path`)."""
    from pip_requirements_parser import is_url
    return is_url(text) or "://" in text or ":" in text and origin(text) is not None


def _fetched(req) -> bool:
    """Whether pip fetches what `req` names. It reads `-e git://host/x.git` as `git+git://` (pip's `parse_editable`)."""
    from pip_requirements_parser import is_url
    return is_url(req.link.url) or req.is_editable and is_url(f"{req.link.scheme}+{req.link.url}")


def wheel_requirements(parsed) -> list[str]:
    """Registry requirements for the indexer. Pip keeps markers separately from the PEP 508 requirement.

    A wheel URL can have a name and a version too. Exclude every link and leave pip options in the file.
    """
    return sorted({str(req.req) + req.dumps_marker() for req in parsed
                   if req.req is not None and req.link is None and not req.is_editable and not req.is_constraint})


def local_path(link) -> str | None:
    """The path of this machine that pip's `link` names (a folder, an archive, a repository): as written, or that of a
    `file:` URL, a VCS's too; None for another address."""
    if link is None:
        return None
    if not _address(link.url):
        return link.url
    return link.path if link.scheme.rpartition("+")[2] == "file" else None


def _is_package(req) -> bool:
    """Whether pip's requirement names a package: bare, `name @ URL`, a URL by its `egg` fragment, a wheel's URL by its
    file. What a path or a repository of this machine holds (`local_path`) is a local project, whatever its `egg`
    says."""
    return bool(req.name) and (local_path(req.link) is None or bool(req.req.url))


def local_requirements(rel: str, text: str) -> list[tuple[str, str]]:
    """The local dependencies a Python manifest declares, `(entry, path as written)`: in a requirements file
    (pip's parser) each `-e PATH`, bare path or `file:` URL, its entry the line's number, since the line can hold
    options too; in `pyproject.toml` (`tomllib`) each `path` source of
    `[tool.uv.sources]` and of Poetry's dependency tables, and each PEP 508 `name @ file:...` of its lists."""
    if PurePosixPath(rel).name != "pyproject.toml":
        return [(f"line {req.line_number}", path) for req in read(text).requirements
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


def _compiled(comment: str) -> tuple[list[str], str | None]:
    """The `.in` files and the output of the command in the header of a compiled file: a comment, text without grammar."""
    words = comment.lstrip("#").split()
    if words[:1] == ["pip-compile"]:
        try:
            words = shell.argv(comment.lstrip("#"))  # pip-tools quotes for the shell, uv writes each word as typed
        except ValueError:
            return [], None
    elif words[:3] != ["uv", "pip", "compile"]:
        return [], None
    words = [part.replace("\\", "/") for word in words for part in (word.split("=", 1) if word.startswith("-") else [word])]
    return [word for word in words if word.endswith(".in")], next(
        (value for word, value in zip(words, words[1:]) if word in ("-o", "--output-file")), None)


def _absolute(name: str) -> bool:
    return preparation.escapes("", name) == "an absolute path"


def _places(rel: str, name: str, output: str | None) -> list[str]:
    """Where a `.in` file that the header of `rel` names can be, the likeliest first. `output`, what the command calls
    `rel`, says from where. Without it the command ran in the folder of `rel` or in one above, and an absolute path is
    of the machine that ran it: the project can have the end of it. An output under another top folder, such as `/tmp`,
    was moved later, or is of another mount: it does not say from where."""
    if _absolute(name):
        parts = PurePosixPath(name).parts
        if output and _absolute(output) and PurePosixPath(output).parts[:2] == parts[:2]:
            return [_join(_parent(rel), posixpath.relpath(name, _parent(output)))]
        return ["/".join(parts[i:]) for i in range(1, len(parts))]
    folders = [str(folder) for folder in PurePosixPath(rel).parents]
    ran = [folder for folder in folders if output and _join(folder, output) == rel]
    return [_join(folder, name) for folder in ran or folders]


def _parse(text: str) -> dict:
    found = read(text)
    out = {"includes": [], "constraints": [], "origins": [], "paths": {}, "requirements": found.requirements,
           "invalid": [item.line_number for item in found.invalid_lines]}
    first = min((item.line_number for item in [*found.options, *found.requirements, *found.invalid_lines]),
                default=None)
    commands = [_compiled(comment.line) for comment in found.comments if first is None or comment.line_number < first]
    out["compiled"] = [name for names, _ in commands for name in names]
    out["output"] = next((output for _, output in commands if output), None)
    for line in found.options:
        out["includes"] += line.options.get("requirements") or []
        out["constraints"] += line.options.get("constraints") or []
        out["origins"] += [(EVERY, source(url)) for key in INDEXES for url in _strings(line.options.get(key))]
    for req in found.requirements:
        path, name = local_path(req.link), req.name and normalize_pypi_name(req.name)
        if path is not None:  # `-e PATH`, a bare path, a `file:` URL: an edge to the unit there
            out["paths"].setdefault(path, req.line_number)
            out["origins"].append((name, LOCAL))
        elif req.link is not None:  # `name @ URL`, a VCS URL, `-e URL`, an archive's URL
            out["origins"].append((name, source(req.link.url)))
    return out


def _read_in(context, rel: str, gaps: list[dict]) -> str | None:
    """A `.in` file's text, read from disk in a folder the snapshot holds (the snapshot does not hold every
    `.in` an include or a header names); None when there is no such file or the walk of step 1 leaves it out (one Git
    ignores, or does not track in a dot folder), or when it is a link or cannot be read, which is a gap of its own."""
    from daodan.core import confinement
    try:
        data = disk_data(context, rel)
    except (OSError, confinement.ConfinementError) as error:
        # the error names the file's absolute path on this machine: the gap names it from the project's root
        gaps.append({"kind": "manifest_unreadable", "path": rel, "cause": type(error).__name__,
                     "detail": f"{rel} is a link or cannot be read, so the requirements it lists are not in the map",
                     "remedy": "Keep the file itself in the project, not a link, readable, and scan again."})
        return None
    inventory = context.inventory
    if data is None or not (rel in inventory.headers or inventory.perimeter is None
                            or inventory.perimeter.covers(context.root / rel)):
        return None
    return _text(data)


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
    said = (origin(name) or "a URL") if _address(name) else name
    where = "a URL pip fetches" if _address(name) else _join(_parent(rel), name)
    return {"kind": "manifest_partial", "path": rel, "cause": "include not read",
            "detail": f"-r {said}: {where} was not read, so the requirements pip reads there are not in the map.",
            "remedy": "Keep the included file in the project, readable and not a link, or correct the path."}


def _uncompiled(rel: str) -> dict:
    """The gap of a `.in` that the header of a compiled file names and that was not read. The name stays in the header:
    it can be a URL with a token, or a path of the machine that compiled the file."""
    return {"kind": "manifest_partial", "path": rel, "cause": "source not read",
            "detail": f"{rel} was compiled from a file that was not read: an index that only that file sets is not known.",
            "remedy": "Compile it with --emit-index-url, or keep the .in file beside the compiled one."}


def _only_limits(context, files, parsed, cited: set[str], run_of) -> tuple[set[str], set[str]]:
    """`(limits, commanded)`. The files that only limit, among those that others take with `-c` and none includes
    (`cited`), and the files that a command of the project installs (`pip_commands`, asked only where a file is cited).
    A file only limits where a command installs a list that takes it, every file that the commands install is known by
    its name and no other file of the project names it. The `requirements.txt` that a list of its own folder takes is
    the folder's manifest, which services install by its name."""
    if not cited:
        return set(), set()
    from daodan.core.premap import pip_commands  # it reads tox's `deps` with this module
    commanded, whole = pip_commands.installed(context, files)
    own = {_join(_parent(rel), name) for rel in files for name in parsed[rel]["constraints"]
           if requirements_home(_join(_parent(rel), name)) == requirements_home(rel)}
    taken = graph_algorithms.reachable(commanded, run_of) if whole else ()
    limits = {rel for rel in cited if rel in taken and rel not in commanded
              and not (rel in own and PurePosixPath(rel).name in PREFERRED)}
    return limits - pip_commands.named(context, limits, parsed), commanded


def _marker(req) -> str:
    return req.dumps_marker().lstrip("; ")


def _limits(parsed, runs) -> dict[str, list[tuple]]:
    """By package, `(marker, versions, place)` of each line of the constraints that the files `runs` of a pip run take."""
    found = {}
    for rel in sorted({_join(_parent(read), name) for read in runs for name in parsed[read]["constraints"]} & set(parsed)):
        for req in parsed[rel]["requirements"]:
            if req.name and req.specifier:
                found.setdefault(normalize_pypi_name(req.name), []).append(
                    (_marker(req), req.specifier, f"{rel}#L{req.line_number}"))
    return found


def _bounded(req, runs) -> list[tuple[str, str | None, str | None]]:
    """`(marker, version, where the version is)` of what `req` asks in the pip runs that install it. `runs` are the lines
    that limit it in each run (`_limits`), which pip intersects. Its own versions stay as written: a limit admits no
    other. A limit with a condition that `req` has not is a request with that condition, beside `req`."""
    marker = _marker(req)
    if req.specifier or req.link is not None:
        return [(marker, str(req.specifier) if req.specifier else None, None)]
    found = {}
    for lines in runs:
        plain = [line for line in lines if line[0] in ("", marker)]
        for condition in [marker] if plain else dict.fromkeys(line[0] for line in lines):
            held = plain or [line for line in lines if line[0] == condition]
            versions = held[0][1]
            for _, more, _ in held[1:]:
                versions &= more
            said = condition if condition == marker or not marker else f"({marker}) and ({condition})"
            found.setdefault((said, str(versions)), held[0][2])
    rows = [(said, version, place) for (said, version), place in found.items()]
    return rows if any(said == marker for said, _, _ in rows) else [(marker, None, None), *rows]


def run(context: FactContext) -> FactResult | None:
    inventory = context.inventory
    gaps = []
    disk = _in_files(context, gaps)
    files = sorted({rel for rel in inventory.files if is_requirements(rel)} | set(disk))
    if not files and not gaps:
        return None
    text = lambda rel: disk[rel] if rel in disk else _text(inventory.data(rel))  # noqa: E731
    from daodan.core.premap.module_graph import references
    ref = references(context.graph)
    known = {m["members"][0]["path"] for m in context.graph["modules"]
             if m["provenance"] == "build" and "python" in m["ecosystems"]}
    python = sorted(known | {_parent(rel) for rel in python_manifests.uv_manifests(inventory)},
                    key=lambda r: (-len(r), r == ".", r))
    roots = {m["members"][0]["path"]: ref[m["id"]] for m in context.graph["modules"] if m["provenance"] == "build"}
    parsed, tried = {}, set()

    def held(target: str) -> bool:
        """Can `target` be read? A `.in` whose name the listing of `.in` files does not take (`base.in`) is read here."""
        if target.endswith(".in") and not is_requirements(target) and target not in tried:
            tried.add(target)
            if (said := _read_in(context, target, gaps)) is not None:
                disk[target] = said
        return target in inventory.headers or target in disk

    def includes(rel: str, *options) -> list[str]:
        """The files `rel` includes (`-r`) that the snapshot holds, or a `.in` beside them, each read once: pip reads
        their includes too, to the last. pip's parser can follow them (`include_nested`), but it opens each from disk,
        past the snapshot and the refusal of links, and merges their lines into one file. `options` adds the lists of
        other files (`constraints`)."""
        if rel not in parsed:
            parsed[rel] = _parse(text(rel))
        return [target for option in ("includes", *options) for name in parsed[rel][option]
                if not _address(name) and held(target := _join(_parent(rel), name))]

    def sources(rel: str) -> dict[str, str | None]:
        """By the name in its header, the `.in` files that `rel` was compiled from. None for one that is not read.
        The same command in a `.in` file is a note on how to compile it."""
        return {} if rel.endswith(".in") else {
            name: next(filter(held, _places(rel, name, parsed[rel]["output"])), None) for name in parsed[rel]["compiled"]}
    files = sorted(graph_algorithms.reachable(files, includes))
    known = sorted(graph_algorithms.reachable(files, lambda rel: [  # with the `.in` files that only a header names
        *includes(rel), *filter(None, sources(rel).values())]))
    gaps += [_unread(rel, name) for rel in known for name in parsed[rel]["includes"]
             if _join(_parent(rel), name) not in parsed]
    compiled, locks = {}, {}  # by compiled file, its `.in` files; by `.in` file, those compiled from it
    for rel in known:
        if found := list(sources(rel).values()):
            compiled[rel] = [source for source in found if source]
            for source in compiled[rel]:
                locks.setdefault(source, []).append(rel)
            if None in found:
                gaps.append(_uncompiled(rel))
    included = {_join(_parent(rel), name) for rel in files for name in parsed[rel]["includes"]}
    constraints = {_join(_parent(rel), name) for rel in files for name in parsed[rel]["constraints"]}

    def run_of(rel: str) -> list[str]:
        """What a pip run on `rel` reads beside it: its includes, its constraints, and what it was compiled from."""
        return [*includes(rel, "constraints"), *compiled.get(rel, ())]

    # What pip-compile reads and the lock it writes. A lock can have no header (`--no-header`), or one with a command of
    # the project's own (`CUSTOM_COMPILE_COMMAND`): by default `base.txt` is the output of `base.in`.
    layers = {*compiled, *locks, *(rel for source in files if source.endswith(".in") and f"{source[:-3]}.txt" in files
                                   for rel in (source, f"{source[:-3]}.txt"))}
    limits, commanded = _only_limits(context, files, parsed, {
        rel for rel in files if rel in constraints and rel not in included and rel not in layers}, run_of)
    # Each file's unit folder: a file no other includes speaks for its own folder; an included one goes with the first
    # file that includes it. A lock is installed and a `requirements.txt` is the manifest of its folder, even when
    # another file takes it as a constraint. Any other constraint has none, unless a command installs it.
    home = {}
    installed = [rel for rel in files if rel not in included and rel not in limits and (
        rel not in constraints or rel in layers or rel in commanded or PurePosixPath(rel).name in PREFERRED)]
    for rel, (_, includer) in graph_algorithms.breadth_first_search(installed, lambda rel: [
            target for name in parsed[rel]["includes"] if (target := _join(_parent(rel), name)) in parsed]).items():
        home[rel] = requirements_home(rel) if includer is None else home[includer]  # a parent comes before its children
    for rel in files:
        if rel not in home and rel not in constraints:
            home[rel] = requirements_home(rel)

    given = {rel: [] for rel in files}  # each file: the origins of every run that installs what it lists
    bounds = {rel: {} for rel in files}  # and, by package, the constraints of each of those runs
    for rel in files:
        runs = graph_algorithms.reachable([rel, *locks.get(rel, ())], run_of)
        said = [pair for read in sorted(runs) for pair in parsed[read]["origins"]]
        lines = {} if rel in included else _limits(parsed, runs)  # an included file is installed in its includer's run
        for target in graph_algorithms.reachable([rel], includes):
            given[target] += said
            for name, found in lines.items():
                bounds[target].setdefault(name, []).append(found)
    units, by_folder, origins = [], {}, []
    gaps += [{"kind": "manifest_unreadable", "path": rel, "cause": "invalid pip input",
              "detail": f"pip rejected line {number}.", "remedy": "Correct the requirement or its pip options."}
             for rel in known for number in parsed[rel]["invalid"]]
    for rel, folder in sorted(home.items()):
        by_folder.setdefault(folder, []).append(rel)
    for folder, members in sorted(by_folder.items()):
        owner = next((root for root in python if inside(folder, root)), None)
        wheels = {rel: wheel_requirements(parsed[rel]["requirements"]) for rel in members if rel.endswith(".txt")}
        unit = {"root": owner or folder, "kind": "python-project",
                "config": {"requirements": sorted(members), "wheel_requirements": wheels}}
        if owner is None:
            unit["manifest"] = next((_join(folder, p) for p in PREFERRED if _join(folder, p) in members), members[0])
            unit["name"] = None
        own = [pair for rel in sorted(graph_algorithms.reachable(members, run_of)) for pair in parsed[rel]["origins"]]
        depends = set()
        for rel in members:
            paths, ran = parsed[rel]["paths"], [folder]  # pip reads a local path from where it runs: the unit's folder
            if rel in compiled:  # pip-compile writes the path of the machine where it ran, the `.in` the project's
                paths = [path for path in paths if not _absolute(path)]
                ran += map(str, PurePosixPath(folder).parents)
            named = [path for source in compiled.get(rel, ()) for path in parsed[source]["paths"]]
            for path in dict.fromkeys([*paths, *named]):
                target = next((target for place in ran if (target := _join(place, path)) in roots), None)
                if target:
                    depends.add(roots[target])
                elif path in paths:  # one outside the copy or absolute is the preparation's refusal (`preparation.refusal`)
                    number = parsed[rel]["paths"][path]
                    gaps.append(preparation.refusal(rel, f"line {number}", folder, path) or {
                        "kind": "dependency_unresolved", "path": rel, "cause": "missing local project",
                        "detail": f"Line {number} names a local path with no build unit.",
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
        for req in parsed[rel]["requirements"]:
            if not _is_package(req):
                continue
            norm = normalize_pypi_name(req.name)
            for marker, version, place in _bounded(req, () if rel in limits else bounds[rel].get(norm, ())):
                key = norm, rel, marker, version  # pip takes every line of a package, and intersects them
                if key not in seen_pkgs:
                    seen_pkgs.add(key)
                    packages.append({"ecosystem": "pypi", "name": norm, "declared_in": f"{rel}#L{req.line_number}",
                                     **({"marker": marker} if marker else {}),
                                     **({"version": version} if version else {}),
                                     **({"version_from": place} if place else {}),
                                     **({"catalog": "constraints"} if rel in limits else {})})
    return {"facts": {"units": units, **({"packages": packages} if packages else {}),
                      **({"package_origins": origins} if origins else {})}, "gaps": gaps}
