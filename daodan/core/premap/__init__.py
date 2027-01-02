"""The pre-map of a snapshot: what the project holds and how each unit is analysed, before any indexer.

`premap.json` (`daodan/premap/v1`) beside the manifest, in Daodan's store, never in the project; the shape is
in `references/premap.md`. It records project structure, declared toolchains and packages, and the package graphs
a build tool returns during this step. A source is a thin adapter in this package (`NAME`, `VERSION`, `RANK`) that states
facts in that shape: Daodan detects nothing on its own. A reader reads files and runs nothing (`run(context)`).
A model source is a build system's own command: `commands(context)` describes it as data, a runner the caller
supplies executes it in Daodan's container, and `read(context, commands, results)` reads its output; without a
runner it is `not_run`. The readers run first: the toolchains they state go to a runner that takes `toolchains`,
which prepares them, so a model command runs on the version the project declares; the gaps of that preparation
ride on the answers (`gaps`) and are the source's, as is a `model_failed` gap for each command the memory limit of its
run killed (`memory`, on each answer). The model sources run in `SOURCES`' order, each reading what
those before it state (`Context.stated`). The join keeps one entry per fact with the sources that state it
(`tool@version`).
Where two sources give a field different values, the value of the source with precedence stays (`RANKS`: a
model command, a file reader, a scanner; between equals, the earlier in `SOURCES`) and the other goes to the
entry's `conflicts` with its source; a unit's `registries`, where some of its dependencies come from as each
source reads it, add up. A source that answers for every unit or gap of a kind at a path (`covers`) closes what the
others state there of that kind: their units are `superseded`, their gaps go; a `model_unit_missing` cover means the
module graph asks that source for no unit there (Gradle: a TestKit fixture among a configured project's resources), a
`packages` cover that it gives every request of that file, and the others' go.
What no source establishes is a gap
with its class. Deterministic for the same snapshot, source versions and command outputs.
"""
from __future__ import annotations

from bisect import bisect_left
from collections import Counter
from functools import cache, lru_cache
import hashlib
import inspect
import json
import os
from pathlib import Path, PurePosixPath
import tempfile
import time

SCRIPT_DIR = Path(__file__).resolve().parents[1]

from daodan.core import confinement  # noqa: E402
from daodan.core.analysis_services import (CommandRunner, FactContext as Context, NativeSource, StaticSource,
                                           check_commands, check_facts, check_results, fact_sources, memory_gb,
                                           source_inputs)
from daodan.core.build_units import normalize_pypi_name  # noqa: E402
from daodan.core import modules  # noqa: E402
from daodan.core.module_inventory import _is_address  # noqa: E402
from daodan.core import preparation  # noqa: E402
from daodan.core.paths import holders, inside, outermost  # noqa: E402
from daodan.core import python_manifests  # noqa: E402
from daodan.core.router import CatalogRouter  # noqa: E402
from daodan.core import test_runners, versions  # noqa: E402
from daodan.core.snapshot_store import inventory_digest, open_snapshot  # noqa: E402

from daodan.core.premap import (angular_workspace, ant, autotools, bazel, cargo, clojure, cmake, compose,
                    composer_scripts, desktop_entries, devcontainer, dockerfile, dotnet,  # noqa: E402
                    documented_setup, gitmodules, go, gradle, jvm_files, lerna, make, maven, mercury_ci, mercury_ci_files, mercury_manifests, mercury_yarn, meson, module_graph, nextest, npm, npm_installed, npm_lock, npm_start, nx,
                    npm_tests, origins, procfile, profiles, project_files, python_build, python_tests, requirements, sbt,
                    poetry, stack_packages, suffix_table, task_commands, tox, tsc, turbo, uv, uv_pip, vcpkg, zig)

SCHEMA = "daodan/premap/v1"
FILE = "premap.json"
RULE = "premap@" + SCHEMA  # the source of what the pre-map derives itself: `run` and the coverage gaps
PYPROJECT, SETUP, UV_LOCK = "pyproject.toml", "setup.py", "uv.lock"
PROJECT_FILES = {"python": PYPROJECT, "setuptools": SETUP, "uv": UV_LOCK}  # each source declares its own
RANKS = ("model", "reader", "scanner")
LISTED = "list_files"  # the source of the files the snapshot's header leaves out (`file_inventory.excluded`)
DEFERRED_CAUSE = "deferred"  # a model_not_run's cause without a runner: its commands wait for one (`freshness`)
SOURCES = fact_sources(module_graph, python_build, requirements, python_tests, npm_lock, npm_tests, npm_start, composer_scripts, procfile, devcontainer, jvm_files, project_files, documented_setup,
           gitmodules, autotools, vcpkg, profiles.FILES_READER, mercury_ci_files, mercury_ci, mercury_yarn, mercury_manifests, compose, profiles,
           dockerfile, go, cargo, nextest, uv, poetry, uv_pip, tox, tsc,
           angular_workspace, npm, npm_installed, nx, lerna, turbo, cmake, meson, bazel, make, autotools.MODEL, *task_commands.SOURCES, zig, clojure, ant, gradle, maven,
           sbt, dotnet, stack_packages)
# Each build tool the stack names (a registry id of `category` `tool`) -> the `NAME`s of the sources that model it
# (`daodan/data/build-tools.json`); its coherence with the registry and `SOURCES` is a test of the pre-map. A source it
# names can also receive a current package declaration through ecosystems.REGISTRY in routes().
BUILD_TOOLS = json.loads((SCRIPT_DIR.parent / "data" / "build-tools.json").read_text(encoding="utf-8"))
_BUILD_TOOLS_ROUTER = CatalogRouter("premap.build_tools", BUILD_TOOLS, lambda source: source.NAME)
_BUILTIN_SOURCE_IDS = frozenset(id(source) for source in SOURCES)
# Native sources whose `commands(context)` reads `context.stated` before running in the container.
_STATED_BEFORE_COMMANDS = frozenset({"compose", "dockerfile", "turbo", "uv-pip"})
IDENTITY = {  # the fields that make two entries one fact, from the strictest to the loosest
    "excluded": (("path",),),
    "node_installations": (("root",),),
    "node_declarations": (("root",),),
    "node_lockfiles": (("path",),),
    "units": (("root", "kind", "name", "manifest"), ("root", "kind", "name"), ("root", "kind")),
    "workspace": (("root", "tool", "manifest"), ("root", "tool")),  # two build systems in one folder are two workspaces
    "toolchains": (("tool", "declared_in", "version"), ("tool", "declared_in")),
    "tests": (("root", "runner"),),  # how the tests of a folder run: the dynamic step's command
    "test_profiles": (("tool", "profile", "declared_in"),),  # the profiles of a test runner's own file (`nextest`)
    "prepares": (("root", "argv", "declared_in"),),  # literal installations for the same module
    # how a module starts: the exploration's command (`npm_start`, `procfile`, `devcontainer`, `gradle`, `maven`,
    # `angular_workspace`, `cargo`, `go`, `dotnet`, `python_build`)
    "starts": (("root", "declared_in"),),
    "builds": (("root", "declared_in"),),  # how a module builds: what a start that reads compiled output needs
    "command_files": (("path",),),  # the native command nodes of an invocation file, for the commands boxes
    "targets": (("root", "surface"),),  # declared platform targets of an app whose surface may wait (e.g. Tauri mobile)
    "services": (("declared_in",),),  # a service container a CI job starts beside its steps: the dynamic step's too
    "configured_services": (("declared_in", "name"),),  # Compose declarations; not instructions to start containers
    "workflow_triggers": (("declared_in", "event"),),
    "compose": (("declared_in",),),  # a CI step that starts Docker Compose: what `compose` reads
    "ci_builds": (("declared_in", "argv"),),  # a `docker` command a CI step runs: what `dockerfile` reads
    "ci_jobs": (("declared_in",),),  # a CI job, with Daodan's verdict on it and on its steps (`mercury_ci`)
    "ci_steps": (("declared_in", "tests"),),  # a step a CI job runs before the tests of an entry: the dynamic step's
    "docker_builds": (("dockerfile", "context"),),  # a Dockerfile's stages as BuildKit reads them (`dockerfile`)
    "profiles": (("profile", "tool", "declared_in"),),  # deployment/runtime profiles (`compose`, `profiles`)
    "image_builds": (("image", "declared_in", "context", "dockerfile", "module"),),  # an image name a project file builds
    # a container of a Kubernetes workload, with what it gives its program (`profiles`): read by `dynamic.deployment`
    "workload_containers": (("declared_in", "profile", "tool", "kind", "namespace", "workload", "container"),),
    "packages": (("ecosystem", "name", "declared_in"),),  # declared package/image signs for the stack step
    "package_graphs": (("ecosystem", "path"),),  # one native resolution per workspace manifest
    "package_origins": (("ecosystem", "path"),),  # where a folder or a requirements file takes packages from (`origins`)
    "lockfiles": (("path",),),  # the releases a lockfile records, with the groups that need them (`stack_packages`)
}
PACKAGE_RESULTS = {"packages", "lockfiles"}  # model commands consume structure and tools, never package results
EXECUTES = {  # unit kinds whose model or index exists only when the build runs project code
    "gradle-project": "Gradle runs the build scripts for the model and the compile tasks the index needs",
    "maven-module": "Maven runs the build's plugins to compile the module the index reads",
    "sbt-project": "sbt compiles and runs the build definition",
    "dotnet-project": "MSBuild evaluates the project files and runs their targets",
    "msbuild-project": "MSBuild evaluates the project files and runs their targets",
    "cmake-project": "configuration evaluates the project’s CMake scripts",
    "cmake-target": "the compile commands come from cmake configure, which runs the project's CMake scripts",
    "meson-target": "the compile commands come from meson setup, which runs meson.build",
    "make-target": "the compile commands come from running make",
    "zig-package": "Zig evaluates build.zig to list its targets",
    "autotools-project": "the compile commands come from autoreconf, configure and make, which run its scripts",
    "bazel-target": "Bazel evaluates the BUILD files and runs the repository rules",
    "bazel-module": "Bazel evaluates the BUILD files and runs the repository rules",
    "swift-package": "SwiftPM compiles and runs Package.swift",
    "mix-project": "Mix evaluates mix.exs and expands the project's macros",
    "xcode-target": "the build settings come from xcodebuild",
    "ant-project": "Ant configures build.xml, which runs its top-level tasks and imports",
}
ALSO = {"typescript": ("TSX",)}  # Linguist's other programming languages inside one of the snapshot's
# Linguist marks `Procfile` as `programming`, while Daodan reads its process declarations directly in step 4 (`procfile`).
MANIFEST_LANGUAGES = frozenset({"Procfile"})


def path(manifest: Path) -> Path:
    return Path(manifest).with_name(FILE)


def check_output(manifest: Path, output: Path | None) -> None:
    """Keep caller-selected graph and report destinations separate from the model."""
    if output is None:
        return
    target = path(Path(manifest).resolve())
    output = Path(output).resolve()
    if output == target.resolve() or (output.exists() and target.exists() and output.samefile(target)):
        raise ValueError(f"{FILE} is reserved for find_modules")


def label(source) -> str:
    return f"{source.NAME}@{source.VERSION}"


# ---------------------------------------------------------------------- join

def _canonical(value) -> str:
    if isinstance(value, list):
        return json.dumps(sorted(_canonical(v) for v in value))
    return json.dumps(value, sort_keys=True)


def _key(facet: str, field: str, value, ecosystem=None) -> tuple[str, str]:
    """What two values of a field are compared by: the same fact's when their keys are equal. Names fold as PEP 503
    does: uv prints `acme-cli` for `acme_cli`; a unit's name is compared only between entries of the same root and
    kind. The first word keeps a folded value apart from a value as written (`null` from no name)."""
    if value and field == "name" and (facet == "units" or (facet == "packages" and ecosystem == "pypi")):
        return "name", normalize_pypi_name(value)
    if value and (facet, field) in (("toolchains", "declared_in"), ("packages", "declared_in")):
        return "file", str(value).split("#", 1)[0]
    if value and (facet, field) == ("packages", "name"):
        return "name", str(value).casefold()
    if value and (facet, field) == ("packages", "version"):  # PEP 440's clauses have no order
        return "version", versions.library_request(ecosystem, value)
    return "value", _canonical(value)


def _same(facet: str, field: str, a, b, ecosystem=None) -> bool:
    return _key(facet, field, a, ecosystem) == _key(facet, field, b, ecosystem)


def _set(entry: dict, facet: str, field: str, key: str | None, value, source: str) -> None:
    holder = entry["config"] if key is not None else entry
    name, where = (key, f"config.{key}") if key is not None else (field, field)
    if name not in holder:
        holder[name] = value
        entry["_from"][where] = source
    elif facet in ("units", "node_declarations") and where == "registries":  # each source states where some dependencies come from
        holder[name] = sorted({*holder[name], *value})
    elif (facet, where) == ("package_origins", "origins"):
        holder[name] = origins.joined(entry["ecosystem"], [*holder[name].items(), *value.items()])
    elif (facet, where) == ("command_files", "nodes"):  # package scripts and workspace tool targets can share a manifest
        held = {node["id"] for node in holder[name]}
        holder[name] = [*holder[name], *(node for node in value if node["id"] not in held)]
    elif (facet, where) == ("command_files", "partial"):
        holder[name] = holder[name] or value
    elif (facet, where) == ("packages", "used_in"):  # each source states some of the files that use the package
        holder[name] = _places([*holder[name], *value])
    elif (facet, where) == ("packages", "declared_in") and _same(facet, field, holder[name], value) and (
            "#" in str(value) and "#" not in str(holder[name])):  # the same file, and its line
        holder[name] = value
    elif (facet, where, entry.get("ecosystem")) == ("packages", "version", "nuget") and "$(" in str(value) and (
            entry["_from"][where].startswith(f"{dotnet.NAME}@")):
        pass  # the expression that the file writes: the value kept is the one MSBuild evaluates
    elif (facet, where, entry.get("ecosystem")) == ("packages", "target", "nuget") and (
            str(holder[name]).startswith(f"({value}) and (")):
        pass  # the condition of the reference alone: the one kept holds it with that of its version (`dotnet.both`)
    elif not _same(facet, field, holder[name], value, entry.get("ecosystem")):
        entry.setdefault("conflicts", []).append({"field": where, "value": value, "source": source,
                                                  "kept_from": entry["_from"][where]})


def _file(place) -> str:
    return str(place or "").split("#", 1)[0]


def _places(places: list[str]) -> list[str]:
    """One place per file, the one with its line where a source gives it."""
    out: dict[str, str] = {}
    for place in places:
        if "#" in place or _file(place) not in out:
            out[_file(place)] = place
    return sorted(out.values())


def _used(packages: list[dict]) -> list[dict]:
    """Group central declarations by catalog, then fold unambiguous uses with their original scopes."""
    def key(entry, place):
        return entry["ecosystem"], str(entry["name"]).casefold(), _file(place), _request(entry)

    def fold(target, entry, places):
        target["used_in"] = _places([*target["used_in"], *places])
        target["sources"] += [s for s in entry["sources"] if s not in target["sources"]]
        if entry.get("role") and "role" not in target:
            target["role"] = entry["role"]
        if entry.get("conflicts"):
            target.setdefault("conflicts", []).extend(entry["conflicts"])

    def central_key(entry):
        return key(entry, entry.get("declared_in")), entry.get("catalog"), entry.get("group")

    central = {}
    for entry in packages:
        if entry.get("used_in"):
            central.setdefault(central_key(entry), entry)
    if not central:
        return packages
    kept, uses = [], {}
    for entry in packages:
        target = central.get(central_key(entry))
        if target is None or target is entry or (
                entry.get("version") and target.get("version") and entry["version"] != target["version"]):
            kept.append(entry)
            continue
        target["declared_in"] = _places([target["declared_in"], entry["declared_in"]])[0]
        if entry.get("version"):
            target.setdefault("version", entry["version"])
        fold(target, entry, entry.get("used_in") or [])
    for entry in kept:
        for place in entry.get("used_in") or ():
            for catalog in {entry.get("catalog"), None}:  # one file can take a package from two catalogs
                site = *key(entry, place), catalog
                uses[site] = entry if site not in uses else None
    out = []
    for entry in kept:
        place = entry.get("declared_in")
        catalog = entry.get("catalog")
        target = uses.get((*key(entry, place), catalog))
        if target is None or entry.get("used_in") or (entry.get("version") and (
                entry.get("group") and not catalog or entry["version"] != target.get("version"))):
            out.append(entry)
            continue
        fold(target, entry, [place])
        details = {k: entry[k] for k in ("group", "package_name", "target", "alias", "marker", "optional", "root")
                   if k in entry}
        if details:
            target.setdefault("use_sites", {}).setdefault(_file(place), []).append({"declared_in": place, **details})
    return out


def _request(item: dict) -> str | None:
    """What tells apart two requests of one name in one file, with a version each: an MSBuild project can name an SDK as it
    names a package, and a pom depend on the artifact that is its parent or a BOM it imports. Of a Gradle script only the
    build's model knows the role, which the same request in the file does not have."""
    if item["ecosystem"] == "nuget":
        return item.get("group")
    return item.get("role") if PurePosixPath(_file(item.get("declared_in"))).name == jvm_files.POM else None


def _import_line(item: dict) -> str:
    """The line of a BOM that a pom imports, where a source gives it: a profile can import another release of the same one."""
    return str(item["declared_in"]).partition("#")[2] if _request(item) == "bom" else ""


def _ranked(toolchains: list[dict]) -> list[dict]:
    """The version of a tool that only a Windows or macOS job sets up (`elsewhere`, `mercury_ci`) has the lowest rank: it
    counts where no other statement gives one, in any folder, since not every reader of the record looks for the nearest."""
    stated = {entry["tool"] for entry in toolchains if entry.get("version") and "elsewhere" not in entry}
    return [entry for entry in toolchains if not entry.pop("elsewhere", False) or entry["tool"] not in stated]


def package_variant(item: dict):
    """A workflow can use several refs, two npm groups can give one alias distinct targets, and two conditions of an
    MSBuild file two versions."""
    if item.get("ecosystem") == "npm" and item.get("package_name"):
        return item.get("group"), item["package_name"]
    return item.get({"github-actions": "version", "nuget": "target"}.get(item.get("ecosystem"), "marker"))


def _package_matcher(entries: list[dict], source: str):
    """Hash join on package identity. A reader can confirm each previous declaration only once.
    Index the exact condition and version as well as either unspecified (Ellipsis means any)."""
    def site(item):
        ecosystem, name = item["ecosystem"], item["name"]
        return (ecosystem, normalize_pypi_name(name) if ecosystem == "pypi" else str(name).casefold(),
                _file(item.get("declared_in")), _request(item))

    def request(item):
        version = item.get("version")
        return versions.library_request(item["ecosystem"], version) if version else None

    def keys(item):
        base = site(item)
        for variant in (package_variant(item) or None, ...):
            for version in (request(item), ...):
                yield base, variant, version

    index: dict[tuple, set[int]] = {}
    for i, entry in enumerate(entries):
        if source not in entry["sources"] and entry.get("declared_in") is not None:
            for key in keys(entry):
                index.setdefault(key, set()).add(i)

    @cache
    def conditions(base):
        """The rows of a package in one file, sorted: those whose condition starts with a text are together."""
        return sorted((entries[i].get("target") or "", i) for i in index.get((base, ..., ...), ()))

    def match(item):
        if not index or item.get("declared_in") is None:
            return None
        base, variant, version = site(item), package_variant(item) or None, request(item)
        found = index.get((base, variant, ...))
        if line := _import_line(item):  # two sources that give one line read one import, whatever release each gives it
            found = {i for i in found or () if _import_line(entries[i]) == line}
        elif found:
            if len(found) > 1:  # an unrestricted request can coexist with a pin in a different group
                # Two groups can take the package from a catalog, whose version only one of the two sources reads.
                found = index.get((base, variant, version)) or {
                    i for i in found if entries[i].get("group") == item.get("group") and not (version and entries[i].get("version"))}
        else:
            # Only an unmarked declaration can corroborate a different condition.
            fallback = None if variant else ...
            # The version that MSBuild evaluated can be that of another condition of the file.
            found = index.get((base, fallback, version if variant and item["ecosystem"] == "nuget" else version or ...))
            if not found and version:
                found = index.get((base, fallback, None))
            if not version and item["ecosystem"] == "nuget":
                # The reference alone, whose versions another file gives: each of its rows says it, with its condition first
                # (`dotnet.both`). A file can ask for one package under many conditions: each is found by a binary search.
                rows, start = conditions(base), f"({variant}) and (" if variant else ""
                first, last = (bisect_left(rows, (text,)) for text in (start, f"{start}\U0010ffff"))
                said = index.get((base, ..., ...), set()).intersection(i for _, i in rows[first:last])
                found = {min(said)} if said else found
        if not found or len(found) != 1:
            return None
        i = next(iter(found))
        for key in keys(entries[i]):
            index[key].remove(i)
        return entries[i]

    return match


def _matcher(facet: str, entries: list[dict], source: str, identity: dict):
    """Hash join on the identity levels of `facet`, the strictest first: an item joins the one entry that has its fields
    at the first level where any entry has them, none where several do. An entry `source` states is no match, also once
    an item of `source` joins it."""
    levels = identity[facet]
    index: list[dict[tuple, list[dict]]] = [{} for _ in levels]
    for entry in entries:
        if source not in entry["sources"]:
            for level, held in zip(levels, index):
                if all(field in entry for field in level):
                    held.setdefault(tuple(_key(facet, field, entry[field]) for field in level), []).append(entry)

    def match(item):
        for level, held in zip(levels, index):
            if any(item.get(field) is None for field in level):
                continue
            found = [entry for entry in held.get(tuple(_key(facet, field, item[field]) for field in level), ())
                     if source not in entry["sources"]]
            if found:
                return found[0] if len(found) == 1 else None
        return None

    return match


def _add(facet: str, entries: list[dict], item: dict, source: str, match: dict | None) -> None:
    if match is None:
        match = {"sources": [], "_from": {}}
        entries.append(match)
    match["sources"].append(source)
    for field, value in item.items():
        if field == "config" and isinstance(value, dict):
            match.setdefault("config", {})
            for key, inner in value.items():
                _set(match, facet, field, key, inner, source)
        else:
            _set(match, facet, field, None, value, source)


def _covered(parts: list[dict]) -> dict[tuple, str]:
    """(kind, path) -> the source whose part answers there for every unit or gap of that kind (`covers`). A cover is by
    kind and exact path: every other source's unit or gap of that kind there is closed by that answer."""
    return {(kind, path): part["source"] for part in parts for kind, paths in (part.get("covers") or {}).items()
            for path in paths}


def join(parts: list[dict], identity: dict = IDENTITY, *, for_model: bool = False) -> dict:
    """The facts of `parts` (`{"source", "rank", "facts", "covers"}`) as one entry per fact, each facet one of `identity`
    (the pre-map's, or that of another record made with this machinery: `entry_points`); see the module's docstring.
    `covers` (`{kind: [paths]}`, `_covered`) is where a source answers for every unit or gap of a kind: a unit of that
    kind and folder no such source states goes to `superseded`, a gap each; `derive` drops the other sources' gaps of
    that kind and path. Of a file under `packages`, only the requests that source states stay."""
    order = sorted(range(len(parts)), key=lambda i: (RANKS.index(parts[i]["rank"]), i))
    out: dict[str, list[dict]] = {}
    suite_sites = {}
    for i in order:
        for facet, items in (parts[i].get("facts") or {}).items():
            if facet not in identity:
                raise ValueError(f"{parts[i]['source']}: no facet {facet} in the record")
            if for_model and facet in PACKAGE_RESULTS:
                continue
            entries = out.setdefault(facet, [])
            source = parts[i]["source"]
            match = (_package_matcher(entries, source) if facet == "packages"
                     else _matcher(facet, entries, source, identity))
            for item in items:
                for field in ("version", "expression"):  # what a manifest writes for a version
                    if _is_address(str(item.get(field) or "")):  # no tool takes it, and it can hold a password
                        item = {key: value for key, value in item.items() if key != field}
                prior = match(item)
                if facet == "tests" and prior and item.get("source") == "ci":
                    if (prior.get("argv") and item.get("argv") != prior["argv"]) or (
                            item.get("runner") == test_runners.RUST_RUNNER
                            and test_runners.cargo_target(item.get("argv") or (), item.get("root") or ".") is not None):
                        prior = None  # a different invocation has its own setup, even in the same slot
                    elif prior.get("declared_in") and item.get("declared_in"):
                        suite_sites[item["declared_in"]] = prior["declared_in"]
                _add(facet, entries, item, source, prior)
    for step in out.get("ci_steps", ()):
        if step.get("tests") in suite_sites:
            step["tests"] = suite_sites[step["tests"]]
    for entries in out.values():
        for entry in entries:
            entry.pop("_from")
    if out.get("toolchains"):
        out["toolchains"] = _ranked(out["toolchains"])
    covers = _covered(parts)
    if out.get("packages"):
        out["packages"] = _used([one for one in out["packages"] if covers.get(
            ("packages", _file(one.get("declared_in"))), one["sources"][0]) in one["sources"]])
    kept, superseded = [], []
    for unit in out.get("units", []):
        by = covers.get((unit["kind"], unit["root"]))
        (superseded if by and by not in unit["sources"] else kept).append(unit)
    if superseded:
        out["units"] = kept
        out["superseded"] = [{"kind": "superseded", "path": u["root"], "source": RULE,
                              "detail": f"{u['kind']} {u.get('name')} of {', '.join(u['sources'])}: "
                                        f"{covers[(u['kind'], u['root'])]} answers for this folder without it"}
                             for u in superseded]
    return out


# ------------------------------------------------------- what the join derives

def _prerequisites(record: dict, gaps: list[dict], models: set[str]) -> list[dict]:
    """A model that failed inside a folder whose CI job installs system packages, or whose configure lacked some, ran
    without them, but those its own configure lacked (`installed`): step 7 installs them (`container.beside`). Its gap
    keeps its kind and says which (`packages`, and `cause` when its source gave none of its own). An installation only
    offered (`optional`) is no job's for the folder, and the libraries that a program's crates declare are its build's
    alone: `cargo metadata` needs none."""
    apt = [p for p in record.get("packages", ()) if p.get("ecosystem") == "apt" and not p.get("optional")
           and p.get("sources") != [label(cargo)]]
    out = []
    for gap in gaps:
        lacking = sorted({p["name"] for p in apt if inside(gap.get("path") or ".", p["root"])}
                         - set(gap.get("installed") or ())) if (
            gap.get("kind") == "model_failed" and gap.get("source") in models) else []
        cause = gap["cause"] if gap.get("cause") not in (None, gap.get("detail")) else "system prerequisites not applied"
        out.append({**gap, "cause": cause, "packages": lacking,
                    "detail": f"{gap.get('detail') or ''} It ran without system packages this folder needs "
                              f"({', '.join(lacking)}).".strip()}
                   if lacking else gap)
    return out


def _run_facts(record: dict, context: Context, reported: list[dict]) -> list[dict]:
    """Each unit's `run`: whether its model or index runs project code, and why; and the gap of what Daodan
    reads without running it."""
    gaps = []
    # Keep any specific `not_executed` finding already reported on a file. One source and remedy per finding.
    not_executed: dict[str, list[dict]] = {}
    for gap in reported:
        if gap.get("kind") == "not_executed" and gap.get("path"):
            not_executed.setdefault(gap["path"], []).append(gap)
    for unit in record["units"]:
        why = EXECUTES.get(unit["kind"])
        unit["run"] = {"executes_project_code": bool(why),
                       "reason": f"{unit.get('manifest') or unit['root']}: {why}" if why else ""}
        name = unit.get("name") or unit["root"]
        script = (unit.get("config") or {}).get("build_script")
        if unit["kind"] == "cargo-crate" and script:
            gaps.append({"kind": "not_executed", "unit": name, "path": script, "source": RULE,
                         "detail": "a build script is present and Daodan's index does not run it: the code it "
                                   "generates and the cfg flags it sets are unknown"})
        setup = modules._join(unit["root"], SETUP)
        if unit["kind"] == "python-project" and setup in context.inventory.headers:
            try:
                is_setup = python_manifests.document(context.inventory, setup, context.inventory.text(setup)) is not None
            except ValueError:
                is_setup = False
            if not is_setup:
                continue
            if setup in not_executed:
                for gap in not_executed[setup]:
                    gap.setdefault("unit", name)
                continue
            gaps.append({"kind": "not_executed", "unit": name, "path": setup, "source": RULE,
                         "cause": "setup.py requires execution for dynamic metadata",
                         "detail": "Static parsing leaves dependencies and packages computed at runtime unknown.",
                         "remedy": "Declare the metadata in pyproject.toml or setup.cfg."})
    return gaps


def _analyzers() -> list:
    """The same declarations as the scheduler, loaded lazily to avoid an import cycle."""
    from daodan.core import engine_pass
    return [spec.descriptor for spec in engine_pass.ENGINES]


def indexed_by() -> dict[str, frozenset]:
    """The unit kinds able to index each language, in Linguist's spelling: the ones its analyzer declares
    (`LANGUAGES`, `UNIT_KINDS`). An analyzer that takes no unit reads the snapshot's files wherever they are, and a
    language no analyzer lists has no row: its gap is `no_analyzer`."""
    return {suffix_table.NAMES.get(language, language): frozenset(analyzer.unit_kinds)
            for analyzer in _analyzers() if analyzer.unit_kinds for language in analyzer.emits_languages}


def _unlisted(unread: dict) -> list[dict]:
    """Each programming language among the files the snapshot does not read, counted by Linguist's name and type
    (`unread`, from the names alone), that no analyzer lists: its code is in no graph. A suffix several languages list
    (`candidates`) is a gap when all are programming and none is listed, as the files may be any of them."""
    listed = ({name for analyzer in _analyzers() for language in analyzer.emits_languages
               for name in (suffix_table.NAMES.get(language, language), *ALSO.get(language, ()))}
              | MANIFEST_LANGUAGES)
    counted = []
    for name, item in sorted(unread.items()):
        names = item.get("candidates") or [name]
        if item["type"] == "programming" and not listed & set(names):
            counted.append({"language": " / ".join(names), "files": item["files"]})
    return [{"kind": "no_analyzer", "language": item["language"], "files": item["files"], "source": RULE,
             "detail": f"{item['files']} {item['language']} files and no analyzer lists the language: their code is "
                       "in no graph"}
            for item in counted]


def _coverage(record: dict, context: Context) -> list[dict]:
    """Code of a language that no unit able to index it holds, per outermost folder."""
    excluded = {e["path"].rstrip("/") for e in record.get("excluded", [])}
    table = indexed_by()
    # the folders that claim a language's files: an excluded one, or the root of a unit able to index it
    claimed = {language: excluded | {u["root"] for u in record["units"] if u["kind"] in kinds}
               for language, kinds in table.items()}
    loose: dict[str, list[str]] = {}
    for rel, header in context.inventory.headers.items():
        language = suffix_table.NAMES.get(header.get("language"))
        if language in claimed and not holders(rel) & claimed[language]:
            loose.setdefault(language, []).append(rel)
    gaps = []
    for language, files in sorted(loose.items()):
        folders = {PurePosixPath(rel).parent.as_posix() for rel in files}
        outer = set(outermost(folders))
        held = Counter(next(iter(holders(rel) & outer)) for rel in files)  # one outer folder holds each file
        kinds = ", ".join(sorted(table[language]))
        gaps.extend({"kind": "code_outside_units", "path": folder, "language": language, "files": held[folder],
                     "detail": f"{held[folder]} {language} files that no unit of kind {kinds} holds", "source": RULE}
                    for folder in sorted(outer))
    return gaps


# ------------------------------------------------------------------ views

def _relative(path: str, root: str) -> str:
    return path if root == "." else "." if path == root else path[len(root) + 1:]


def roots(record: dict, kinds, tools=()) -> set[str]:
    """The folders an indexer runs in: the roots of the units of `kinds` and of the workspaces of `tools`, ''
    for the project's root. An indexer looks for no manifest on its own."""
    found = {u["root"] for u in record.get("units", []) if u["kind"] in kinds}
    found |= {w["root"] for w in record.get("workspace", []) if w.get("tool") in tools}
    return {"" if root == "." else root for root in found}


def python_runs(record: dict) -> list[dict]:
    """The indexer stage's Python runs: one per outermost Python root, a `python-project` unit or a uv
    workspace that no other one holds, the units inside folded into it (one run reads its whole folder). Each
    run: `root` ('' for the project's root), `name` (the outer unit's, None for a virtual workspace),
    `manifests` (the files declaring the packages of every folded unit: manifests, requirements files, the setup.cfg
    and setup.py setuptools reads beside them, `uv.lock` where uv read one), `wheel_requirements` (pip's registry requirements by file), `source_roots` (declared
    ones, relative to the run's root)."""
    units = [u for u in record.get("units", []) if u["kind"] == "python-project"]
    workspaces = [w for w in record.get("workspace", []) if w.get("tool") == "uv"]
    roots = {u["root"] for u in units} | {w["root"] for w in workspaces}
    # Python files no unit holds (`code_outside_units`) are code too: the checkout is then the run, the projects
    # inside it folded in, each keeping its folder as the root of its own imports (`unit_roots`).
    loose = roots and "." not in roots and any(
        gap["kind"] == "code_outside_units" and gap.get("language") == "Python" for gap in record.get("gaps", []))
    if loose:
        folded, roots = sorted(roots), roots | {"."}
    outer = outermost(sorted(roots))
    runs = []
    for root in outer:
        held = [u for u in units if inside(u["root"], root)]
        manifests = {u["manifest"] for u in held if u.get("manifest")}
        manifests |= {rel for u in held for rel in (u.get("config") or {}).get("requirements", [])}
        # the setup.cfg and setup.py whose requirements setuptools reads beside the unit's pyproject.toml (`python_build`)
        manifests |= {rel for u in held for rel in (u.get("config") or {}).get("setup_requirements", [])}
        wheels = {rel: lines for u in held for rel, lines in (u.get("config") or {}).get("wheel_requirements", {}).items()}
        locked = [w["root"] for w in workspaces if inside(w["root"], root)]
        locked += [u["root"] for u in held if any(s.startswith(f"{uv.NAME}@") for s in u.get("sources", ()))
                   and not any(inside(u["root"], w) for w in locked)]
        for folder in locked:  # the lock is read with the pyproject beside it
            manifests |= {name if folder == "." else f"{folder}/{name}" for name in (PYPROJECT, UV_LOCK)}
        top = next((u for u in held if u["root"] == root), None)
        runs.append({"root": "" if root == "." else root, "name": top.get("name") if top else None,
                     "manifests": sorted(manifests),
                     **({"wheel_requirements": wheels} if wheels else {}),
                     "source_roots": sorted({_relative(s, root) for u in held for s in u.get("source_roots", [])}),
                     **({"unit_roots": folded} if loose else {})})
    return runs


# --------------------------------------------------------------- lifecycle

def _snapshot_stamp(manifest: Path) -> list:
    from daodan.core.store_graph import source_stamp
    wal = manifest.with_name(manifest.name + "-wal")
    try:
        wal_stamp = list(source_stamp(wal))
    except FileNotFoundError:
        wal_stamp = None
    return [list(source_stamp(manifest)), wal_stamp]


@lru_cache(maxsize=4)
def _snapshot_binding(manifest: Path, stamp: tuple | None) -> tuple:
    """Cache only facts read from the snapshot. A stamp supplied by a JSON record cannot certify its own digest."""
    with open_snapshot(manifest) as store:
        return inventory_digest(store), store["root"], store.get("unread") or {}, store.get("excluded") or []


def binding_matches(manifest: Path, binding: dict) -> bool:
    """Refuse a project-supplied store even on a cache hit. The pre-map carries commands the container runs."""
    from daodan.core.database_identity import database_stamp
    from daodan.core.run_store import own_store, store_of
    held = store_of(manifest)
    if held is not None:
        own_store(held)
    stamp = database_stamp(manifest)
    read = _snapshot_binding if stamp else _snapshot_binding.__wrapped__
    return read(manifest, stamp) == (binding.get("inventory_digest"), binding.get("root"),
                                     binding.get("unread"), binding.get("excluded"))


def _inputs(digest, root, sources, stack=None, decisions=None) -> str:
    value = [digest, root, source_inputs(sources, stack), decisions, SCHEMA, "package-used-in-v3", "model-gaps-v8",
             "compose-dotenv-v3", "checked-rows-v1", "package-origins-v2", "unbound-job-env-v1", "checked-gap-words-v2",
             "desktop-entries-v1", "procfile-v3", "nextest-suites-v1", "devcontainer-v1", "package-constraints-v1",
             "address-versions-v1"]
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode("utf-8")).hexdigest()


WORDS = ("detail", "cause", "remedy")  # what a gap says, where a command's output or a file's text can be quoted


def _said(gaps: list[dict], status: dict) -> list[dict]:
    """`gaps`, and `status`'s `reason`, with each secret the check finds masked, in one check before the record keeps
    them (`secret_mask.tool_result`): a source's words can quote what its commands printed, which a run with no
    private value brings back as printed for the readers (`container.RunOutput`), or what a file holds. The facts stay
    as the source states them. When the check cannot read them, each of those words is withheld."""
    words = [[gap.get(key) for key in WORDS] for gap in gaps]
    reason = status.get("reason")
    if not reason and not any(word for row in words for word in row):
        return gaps
    from daodan.core import secret_mask  # it imports the container module, whose runner imports this package
    checked = secret_mask.tool_result({"words": words, "reason": reason})
    if "words" not in checked:
        checked = {"words": [[word and secret_mask.UNAVAILABLE for word in row] for row in words],
                   "reason": reason and secret_mask.UNAVAILABLE}
    if reason:
        status["reason"] = checked["reason"]
    return [{**gap, **{key: word for key, word in zip(WORDS, row) if key in gap}}
            for gap, row in zip(gaps, checked["words"])]


def _failed(status: dict, error: Exception) -> dict:
    if hasattr(error, "install"):  # runtime.Unavailable's contract
        status.update(state="unavailable", reason=error.reason, install=error.install)
        return {"kind": "source_unavailable", "source": status["source"], "detail": error.reason,
                "remedy": error.install}
    status.update(state="failed", reason=f"{type(error).__name__}: {error}")
    return {"kind": "source_failed", "source": status["source"], "detail": status["reason"]}


def _takes(runner, name: str) -> bool:
    try:
        return name in inspect.signature(runner).parameters
    except (TypeError, ValueError):
        return False


def _check_rows(facts: dict) -> None:
    """Fields consumed unconditionally by the join. Matching can use additional, optional fields."""
    for facet, fields in (("units", ("kind", "root")), ("packages", ("ecosystem", "name")),
                          ("workspace", ("root", "tool")), ("excluded", ("path",)), ("command_files", ("path",)),
                          ("package_origins", ("ecosystem", "path")), ("lockfiles", ("path",)),
                          ("starts", ("root", "declared_in")),
                          ("image_builds", ("image", "declared_in")),
                          ("test_profiles", ("tool", "profile", "declared_in")),
                          ("workload_containers", ("declared_in", "workload", "image"))):
        for item in facts.get(facet, ()):
            for name in fields:
                if not isinstance(item.get(name), str) or not item[name]:
                    raise ValueError(f"{facet}: expected a non-empty {name}")
    for item in facts.get("units", ()):
        if item.get("name") is not None and not isinstance(item["name"], str):
            raise TypeError("units: invalid name")
    for facet in ("units", "node_declarations"):
        for item in facts.get(facet, ()):
            registries = item.get("registries", ())
            if not isinstance(registries, (tuple, list)) or not all(isinstance(url, str) for url in registries):
                raise TypeError(f"{facet}: invalid registries")
    for item in facts.get("starts", ()):  # read by the start plan (`dynamic.app.plan`)
        if not isinstance(item.get("needs_build"), bool):
            raise TypeError("starts: invalid needs_build")
        if item.get("port") is not None and not isinstance(item["port"], int):
            raise TypeError("starts: invalid port")
        if item.get("argv") is None and not isinstance(item.get("image"), dict):
            raise ValueError("starts: expected a command or an image")
    for item in facts.get("test_profiles", ()):
        if not isinstance(item.get("settings", {}), dict):
            raise TypeError("test_profiles: invalid settings")
    for item in facts.get("tests", ()):  # said by `nextest.bind`
        if any(not isinstance(item.get(key, ""), str) for key in ("nextest_profile", "nextest_config")):
            raise TypeError("tests: invalid nextest profile")
    for item in facts.get("package_origins", ()):
        if not isinstance(item.get("origins"), dict) or not all(isinstance(url, str) for url in item["origins"].values()):
            raise TypeError("package_origins: invalid origins")
    for item in facts.get("packages", ()):
        if item.get("declared_in") is not None and not isinstance(item["declared_in"], str):
            raise TypeError("packages: invalid declaration")
        places = item.get("used_in", ())
        if not isinstance(places, (list, tuple)) or not all(isinstance(place, str) for place in places):
            raise TypeError("packages: invalid use sites")
        if places and not item.get("declared_in"):
            raise ValueError("packages: missing declaration for use sites")
        # A package's variant and version are keys of the hash join.
        hash((package_variant(item), item.get("version"), item.get("catalog"), item.get("group")))
    for item in facts.get("command_files", ()):
        for node in item.get("nodes", ()):
            if not isinstance(node, dict) or not isinstance(node.get("id"), str):
                raise TypeError("command_files: invalid node")


def _killed(commands: list[dict], results: list[dict]) -> list[dict]:
    """A gap for each command the memory limit of its run killed: exit 137, or no exit status where the kill ended the
    run's shell before the command wrote one; the commands after it in that shell never started and give no status
    either: they have no killed gap of their own, and their source still reads each as a command with no status. The
    run's time limit ends the whole run, which raises (`container_runner`): no answer reaches here. Under its source's
    own `timeout`, 137 is also `timeout`'s, and the source says both
    (`entry_points.frameworks.stopped`). A runner that does not say the limit (`memory`) gets no number; a run that had
    the most a pre-map run gets (`container.MEMORY`) gets no more from memory freed on the machine."""
    from daodan.core.container import MEMORY
    out, ended = [], False
    for command, result in zip(commands, results):
        if result["returncode"] is None and ended:
            continue
        if result["returncode"] is None or (result["returncode"] == 137 and command["argv"][0] != "timeout"):
            ended |= result["returncode"] is None
            limit = f" ({memory_gb(result, 0)} GB)" if result.get("memory") else ""
            cause = f"killed at the memory limit of its run{limit}"
            said = "exited with 137" if result["returncode"] else "gave no exit status"
            out.append({"kind": "model_failed", "path": command.get("cwd") or ".", "cause": cause,
                        "detail": f"{command['tool']} {said}: {cause}",
                        "remedy": f"Nothing on this machine helps: the tool needs more than the {MEMORY / 2**30:g} GB a "
                                  "pre-map run gets at most." if result.get("memory", 0) >= MEMORY else
                                  "Free memory on this machine, then analyze again: a run takes the memory that is "
                                  "free over its tool's least."})
    return out


def _run(source: NativeSource | StaticSource, context: Context, runner: CommandRunner | None, toolchains=(), refused=(),
         identity: dict = IDENTITY, *, prepare=None) -> tuple[dict, dict | None, list[dict]]:
    started = time.monotonic()
    status = {"source": label(source), "rank": source.RANK}
    try:
        if isinstance(source, NativeSource):
            commands = source.commands(context)
            check_commands(commands)
            if commands:  # the tools that run them (the one `egress.asking` names) and the phases they run in, for the plan
                status.update(tools=sorted({command["tool"] for command in commands}),
                              phases=sorted({command["phase"] for command in commands if "phase" in command}))
            if not commands:
                result = None
            elif runner is None:
                status.update(state="not_run", commands=len(commands), seconds=round(time.monotonic() - started, 3))
                return status, None, [{"kind": "model_not_run", "source": status["source"],
                                       "cause": DEFERRED_CAUSE,
                                       "detail": f"{len(commands)} model commands not run yet: they run in "
                                                 "Daodan's container",
                                       "remedy": module_graph.REMEDIES["not_run"]}]
            else:
                if prepare is not None:
                    toolchains, refused = prepare()
                try:
                    given = {name: value for name, value in (("toolchains", toolchains), ("refused", refused))
                             if _takes(runner, name)}
                    results = runner(commands, **given)
                except Exception as error:  # no container here (`container.Gap`): not run, retried when one answers
                    if not (hasattr(error, "cause") and hasattr(error, "remedy")):
                        raise
                    status.update(state="not_run", commands=len(commands),
                                  seconds=round(time.monotonic() - started, 3))
                    return status, None, [{"kind": "model_not_run", "source": status["source"], "cause": error.cause,
                                           "detail": f"{len(commands)} model commands not run: {error.cause}",
                                           "remedy": error.remedy},
                                          *({**gap, "source": status["source"]} for gap in getattr(error, "gaps", ()))]
                check_results(results, len(commands))
                prepared = [g for r in results for g in r.get("gaps") or ()] + _killed(commands, results)
                result = source.read(context, commands, [{k: v for k, v in r.items() if k != "gaps"} for r in results])
                if prepared:
                    result = {**(result or {"facts": {}}), "gaps": [*prepared, *((result or {}).get("gaps") or ())]}
        elif isinstance(source, StaticSource):
            result = source.run(context)
        else:
            raise TypeError("expected run(context) or commands(context) and read(context, commands, results)")
        check_facts(result, identity)
        if result:
            _check_rows(result.get("facts", {}))
    except Exception as error:  # an adapter's every failure is the source's gap, never the pre-map's end
        gap = _failed(status, error)
        status["seconds"] = round(time.monotonic() - started, 3)
        return status, None, _said([gap], status)
    status.update(state="not_needed" if result is None else "ran", seconds=round(time.monotonic() - started, 3))
    if result is None:
        return status, None, []
    if result.get("version"):  # the version that answered, when it is not the pinned one
        status["source"] = f"{source.NAME}@{result['version']}"
    name = status["source"]
    return (status, {"source": name, "rank": source.RANK, "facts": result.get("facts") or {},
                     "covers": result.get("covers") or {}},
            _said([{**gap, "source": name} for gap in result.get("gaps") or []], status))


def routes(sources, tools, stack):
    """Use only the current inventory's scanner evidence. An absent or empty result cannot veto a model."""
    from daodan.core import ecosystems
    sources = SOURCES if sources is None else fact_sources(*sources)
    declared = {}
    if tools:
        for eco in {row["ecosystem"] for row in stack_packages.declarations(stack)
                    if isinstance(row, dict) and isinstance(row.get("ecosystem"), str) and row.get("declared_in")}:
            for reader in ecosystems.describe(eco).readers:
                declared.setdefault(reader, set()).add(eco)
    build_tools = [t for t in (tools or ()) if t in BUILD_TOOLS]
    active_tools = None if (tools is None or (not build_tools and not declared)) else build_tools
    return _BUILD_TOOLS_ROUTER.plan(sources, active_tools, declarations=declared)


def _chosen(sources, tools) -> tuple:
    return routes(sources, tools, {})[0]


def _stack(manifest: Path, digest: str):
    from daodan.core import stack_recognition
    return stack_recognition.for_inventory(manifest, digest)


# The remedy of a source's gap by its kind, where the source states none (`_explain`): only kinds whose remedy does not
# depend on the site. Not model_not_run: `_run` gives it the remedy of its cause, and a deferred one stays pending by
# `DEFERRED_CAUSE`.
_REMEDIES = {
    "source_failed": "Check the source error and retry the scan.",
    "source_unavailable": "Restore the missing tool or parser and retry the scan.",
    "model_failed": "Check the build tool diagnostics and rerun the model in the container.",
    "model_partial": "Check the missing model inputs and rerun the tool in the container.",
    "manifest_unreadable": "Check the manifest syntax and parser availability, then scan again.",
    "command_origin_missing": "Keep the file that declares the command inside the project and in the snapshot; a "
                              "command the tool generates has no line to cite.",
    "config_outside_units": "Declare the package that holds this tsconfig with a package.json, deno.json or "
                            "project.json in its folder or above it.",
    "no_start_command": "Declare a dev or start script that starts the app, or state the folder's start command in "
                        "the App.",
    "build_command_missing": "Declare a build script in this package.json that writes what the start reads.",
}


def _explain(gap: dict) -> dict:
    """Preserve the adapter's own advice when it can be more specific."""
    remedy = _REMEDIES.get(gap.get("kind"))
    if not remedy:
        return gap
    return {"cause": gap.get("detail") or gap["kind"], "remedy": remedy, **gap}


def derive(manifest: Path, store, sources=None, runner=None, report=None, tools=None, *, stack=None, inventory=None) -> dict:
    """The pre-map of the snapshot in `store`; `runner(commands) -> results` runs the model commands, each
    `{tool, argv, cwd, env}` under the project's root, each result `{returncode, stdout, stderr, root, memory}` with
    `root` the project's absolute path where it ran and `memory` the limit of its run; `tools`, the build tools the
    stack found, and current package declarations choose the sources (`routes`)."""
    context = Context(manifest, store, inventory)
    digest = context.inventory.digest
    context.stack = _stack(manifest, digest) if stack is None else stack
    sources, decisions = routes(sources, tools, context.stack)
    ran: dict[int, tuple] = {}
    # Stable partition. Keep declaration order for equal-ranked facts during the join.
    ordered = sorted(enumerate(sources), key=lambda item: isinstance(item[1], NativeSource))
    dirty = True

    def refresh_stated():
        nonlocal dirty
        if dirty:
            context.stated = join([part for _, part, _ in ran.values() if part], for_model=True)
            dirty = False

    def prepare_run():
        refresh_stated()
        # the `yarn.lock` entries outside the copy the sources before it refused: a restore its runner makes skips them
        return (context.stated.get("toolchains", ()),
                preparation.refusals({"gaps": [gap for _, _, found in ran.values() for gap in found]}))

    for i, source in ordered:
        if isinstance(source, NativeSource):
            if source.NAME in _STATED_BEFORE_COMMANDS or id(source) not in _BUILTIN_SOURCE_IDS:
                refresh_stated()
            ran[i] = _run(source, context, runner, prepare=prepare_run)
        else:
            if source is mercury_ci_files:  # Compose starts in scripts of suites already declared.
                refresh_stated()
            ran[i] = _run(source, context, runner)
        part = ran[i][1]
        if part and (part.get("covers") or (part.get("facts") or {}).keys() - PACKAGE_RESULTS):
            dirty = True
        if report is not None:  # `report(status, done, total)`: each source as it ends
            report(ran[i][0], len(ran), len(sources))
    statuses, parts, gaps = [], [], []
    for i in range(len(sources)):  # the sources' order: the join's precedence between equals
        status, part, found = ran[i]
        statuses.append(status)
        if part:
            parts.append(part)
        gaps.extend(_explain(gap) for gap in found)
    covers = _covered(parts)  # a gap of a kind at a path another source answers for there is closed by that answer
    gaps = [gap for gap in gaps if covers.get((gap["kind"], gap.get("path")), gap.get("source")) == gap.get("source")]
    listed = store.get("excluded") or []
    if listed:  # the files the snapshot leaves out are the pre-map's, joined with the submodules (`gitmodules`)
        parts.append({"source": LISTED, "rank": "reader", "facts": {"excluded": listed}})
    if store.get("excluded_unknown"):
        gaps.append({"kind": "attributes_unread", "path": ".", "detail": store["excluded_unknown"], "source": LISTED})
    gaps.extend({**gap, "source": LISTED} for gap in store.get("gaps") or ())  # what the inventory could not read
    record = {"schema": SCHEMA,
              "binding": {"manifest": str(Path(manifest).resolve()), "inventory_digest": digest,
                          "root": store["root"], "unread": store.get("unread") or {}, "excluded": listed},
              "inputs_digest": _inputs(digest, store["root"], sources, context.stack, decisions),
              "routes": decisions, "sources": statuses, **join(parts)}
    # The build configuration and requirements files augment locked units. They can supply model inputs
    # without creating a project when uv has supplied none. A requirements-only unit has its own manifest.
    locked = python_manifests.uv_manifests(context.inventory)
    if locked:
        record["units"] = [unit for unit in record.get("units", ())
                           if unit["kind"] != "python-project" or unit.get("manifest")
                           or modules._join(unit["root"], PYPROJECT) not in locked]
    npm_lock.attach(record)
    desktop_entries.attach(record, context.inventory)
    gaps.extend({**gap, "source": label(nextest)} for gap in nextest.bind(record, context))
    if record.get("packages"):  # the units' own packages leave; PyPI's also by the module graph, Maven's by the poms
        held = {p["ecosystem"] for p in record["packages"]}
        record["packages"] = module_graph.external_packages(
            context.graph if "pypi" in held else {"modules": [], "edges": []}, record["packages"],
            record.get("units", ()), jvm_files.projects(context.inventory) if "maven" in held else None)

    gaps.extend(record.pop("superseded", []))
    record.setdefault("units", [])
    for unit in record["units"]:
        unit.setdefault("depends_on", [])
    if module_graph in sources:
        gaps.extend(module_graph.missing_units(record, context.inventory, gaps, covers))
    record["units"].sort(key=lambda u: (u["root"], u["kind"], u.get("name") or ""))
    gaps = _prerequisites(record, gaps, {s["source"] for s in statuses if s.get("rank") == "model"})
    record["gaps"] = (gaps + _run_facts(record, context, gaps) + _coverage(record, context)
                      + _unlisted(store.get("unread") or {}))
    return record


def write(manifest: Path, sources=None, runner=None, report=None, *, inventory=None) -> dict:
    """Atomic publisher for FindModules. Readers use load_record or current."""
    manifest = Path(manifest).resolve()
    target = path(manifest)
    confinement.reject_link_chain(target)
    with open_snapshot(manifest) as store:
        stamp = _snapshot_stamp(manifest)
        digest = inventory_digest(store)
        if inventory is not None and inventory.digest != digest:
            raise ValueError("snapshot changed before the pre-map; retry")
        stack = _stack(manifest, digest)
        record = derive(manifest, store, sources, runner, report, stack.get("tools"), stack=stack, inventory=inventory)
        if inventory_digest(store) != record["binding"]["inventory_digest"] or _snapshot_stamp(manifest) != stamp:
            raise ValueError("snapshot changed during the pre-map; retry")
        record["binding"]["snapshot_stamp"] = stamp
    record["egress"] = egress_state(record)  # stale for a request only when its answer changes (`_asked`)
    data = json.dumps(record, indent=1, ensure_ascii=False, sort_keys=True).encode("utf-8")
    record = json.loads(data)
    _validate(record)
    descriptor, name = tempfile.mkstemp(prefix=".premap-", dir=target.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
        os.replace(name, target)
    except BaseException:
        Path(name).unlink(missing_ok=True)
        raise
    return record


class Unavailable(ValueError):
    remedy = "restart the analysis at find_modules (step 4)"

    def __init__(self, state: str, reason: str):
        self.state = state
        super().__init__(f"{FILE} is {state}: {reason}. {self.remedy}")


def _validate(record: dict) -> None:
    if not isinstance(record, dict) or record.get("schema") != SCHEMA or not isinstance(record.get("binding"), dict):
        raise ValueError("invalid pre-map record")
    binding = record["binding"]
    if not (isinstance(binding.get("root"), str) and isinstance(binding.get("inventory_digest"), str)
            and isinstance(binding.get("unread"), dict) and isinstance(binding.get("excluded"), list)
            and isinstance(record.get("inputs_digest"), str)):
        raise ValueError("invalid pre-map binding or input digest")
    for key in {"sources", "gaps", "units"} | (IDENTITY.keys() & record.keys()):
        if not isinstance(items := record.get(key), list) or not all(isinstance(item, dict) for item in items):
            raise ValueError(f"invalid pre-map {key}")
    _check_rows(record)
    if any(p.get("root") and not p.get("declared_in") for p in record.get("packages", ())):
        raise ValueError("invalid pre-map package declaration")
    for key in ("starts", "tests", "builds", "prepares"):
        for item in record.get(key, ()):
            argv = item.get("argv")  # None: a start that is an image (`dockerfile`, `compose`) has no command
            if argv is not None and (not isinstance(argv, list) or not all(isinstance(arg, str) for arg in argv)):
                raise ValueError(f"invalid pre-map {key} command")
    if any(not isinstance(s.get("source"), str) or not isinstance(s.get("state"), str) for s in record["sources"]):
        raise ValueError("invalid pre-map source status")
    if any(not isinstance(g.get("kind"), str) for g in record["gaps"]):
        raise ValueError("invalid pre-map gap")
    if any(not isinstance(unit.get("observed_at"), (int, float)) for unit in record.get("node_installations", ())):
        raise ValueError("invalid pre-map Node installation")


def load_record(manifest: Path) -> dict:
    """Read one snapshot-bound record, including records from a caller-selected set of sources."""
    manifest = Path(manifest).resolve()
    target = path(manifest)
    confinement.reject_link_chain(target)
    try:
        record = json.loads(target.read_text(encoding="utf-8"))
        _validate(record)
    except FileNotFoundError as error:
        raise Unavailable("missing", "no pre-map beside the manifest") from error
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as error:
        raise Unavailable("corrupt", str(error)) from error
    if not binding_matches(manifest, record["binding"]):
        raise Unavailable("stale", "the pre-map belongs to a different snapshot")
    return record


def _current(manifest: Path, sources, runner) -> tuple[dict, dict]:
    """Also check the selected sources and their inputs. Only the producer supplies a runner for retry decisions."""
    manifest = Path(manifest).resolve()
    record = load_record(manifest)
    binding = record["binding"]
    digest = binding["inventory_digest"]
    stack = _stack(manifest, digest)
    selected, decisions = routes(sources, stack.get("tools"), stack)
    inputs = _inputs(digest, binding["root"], selected, stack, decisions)
    if record["inputs_digest"] != inputs:
        raise Unavailable("stale", "snapshot or sources changed since the pre-map")
    try:
        status = freshness(record, runner)
    except (KeyError, TypeError, ValueError) as error:
        raise Unavailable("corrupt", str(error)) from error
    if status["state"] != "fresh":
        raise Unavailable(status["state"], status["reason"])
    return record, status


def current(manifest: Path, sources=None, runner=None) -> dict:
    """Read the record that passed the input and freshness checks, without reopening it."""
    return _current(manifest, sources, runner)[0]


def state(manifest: Path, sources=None, runner=None) -> dict:
    """Describe reuse without running sources, publishing records or collecting network requests."""
    manifest = Path(manifest).resolve()
    report = {"premap": str(path(manifest)), "manifest": str(manifest)}
    try:
        _, status = _current(manifest, sources, runner)
    except Unavailable as error:
        return {**report, "state": error.state, "reason": str(error)}
    return {**report, **status}


def _told(record: dict) -> list[dict]:
    return [gap for gap in record.get("gaps", ()) if gap.get("kind") in ("approval_required", "host_denied")]


def egress_state(record: dict) -> dict:
    """What `egress.decide` says now of each host the record's sources asked about (the hosts its `approval_required`
    and `host_denied` gaps name): "ask", "allow" or "deny". The record keeps it when written (`egress`, its fingerprint
    of the answers)."""
    hosts = sorted({row["host"] for gap in _told(record) for row in _approval_requests(gap)})
    root = (record.get("binding") or {}).get("root")
    if not hosts or not root:
        return {}
    from daodan.core import egress
    project = str(Path(root).resolve())  # `egress.project_of`: the store's root
    state, said = egress.load(project), egress.session(project)
    return {host: egress.decide(host, project, state, said) for host in hosts}


def _asked(record: dict) -> bool:
    """Whether the answer about a host a source of the record asked for changed since it was written (`egress_state`
    against the record's `egress`; the owner's decision of 28 November 2026, `T0.C.10`): a request still waiting keeps it as it
    is, the user's answer makes it run again with it; a "no" lasts one analysis, so the next asks again; a host the
    proxy opens at 443 only and was asked at another port stays refused, its answer unchanged. As
    `engine_pass._keep` keeps no contract that waited."""
    return (record.get("egress") or {}) != egress_state(record)


def _approval_requests(gap: dict):
    rows = gap.get("requests")
    if isinstance(rows, list):
        return [row for row in rows if isinstance(row, dict) and isinstance(row.get("host"), str)
                and "port" in row]
    return [{"host": host, "port": "443"} for host in gap.get("hosts") or [gap.get("host")] if host]


def ask_again(record: dict) -> None:
    """The requests of a record kept as it is that still wait for an answer, pending again under the tool of the source
    that asked (`egress.begin` emptied them when the analysis began): the app shows them, and MCP and the command line
    read them, until the user answers."""
    root = (record.get("binding") or {}).get("root")
    if not root:
        return
    from daodan.core import egress
    project = str(Path(root).resolve())
    tools = {status.get("source"): status.get("tools") or [""] for status in record.get("sources", ())}
    state, said = egress.load(project), egress.session(project)
    for gap in _told(record):
        if gap["kind"] != "approval_required":
            continue
        by_tool: dict[str, list[dict]] = {}
        for row in _approval_requests(gap):
            if egress.decide(row["host"], project, state, said) == "ask":
                tool = row.get("tool") or (tools.get(gap.get("source")) or [""])[0]
                by_tool.setdefault(tool, []).append({"host": row["host"], "port": row["port"]})
        for tool, requests in by_tool.items():
            with egress.asking(tool):
                egress.collect(project, requests, proxy_refused=False)


def freshness(record: dict, runner) -> dict:
    """The state of a record already bound to the present snapshot and sources (the pre-map, or another record `_run` made):
    with a runner, stale while model commands are left `not_run`, unless an explicitly disabled container is their recorded
    cause, and once the answer about a host a source asked for changed (`_asked`)."""
    if runner is not None and any(time.time() - unit["observed_at"] >= npm_installed.REFRESH_SECONDS
                                  for unit in record.get("node_installations", ())):
        return {"state": "stale", "reason": "refresh the Node restore and npm dist-tags in Kiri"}
    if runner is not None and _asked(record):
        return {"state": "stale", "reason": "the answer about a host a run asked for changed: it runs again with it"}
    if runner is not None and (any(s.get("state") in ("failed", "unavailable") for s in record.get("sources", []))
                               or any(g.get("kind") in ("model_failed", "system_packages_failed")
                                      for g in record.get("gaps", ()))):
        return {"state": "stale", "reason": "a model source failed or was unavailable"}
    unrun = [s for s in record.get("sources", []) if s.get("state") == "not_run"]
    if runner is not None and unrun:
        from daodan.core.container import OFF_CAUSE
        gaps = {g["source"]: g for g in record["gaps"] if g["kind"] == "model_not_run"}
        def disabled(source):
            gap = gaps.get(source["source"], {})
            # Older records keep the cause in the detail beside the exact number of commands.
            return (gap["cause"] == OFF_CAUSE if "cause" in gap else
                    gap.get("detail") == f"{source['commands']} model commands not run: {OFF_CAUSE}")
        if (getattr(runner, "uses_default_container", False) is not True or os.environ.get("DAODAN_CONTAINER") != "off"
                or not all(disabled(s) for s in unrun)):
            return {"state": "stale", "reason": "model commands not run yet"}
    # A reader-only scan defers commands (cause `DEFERRED_CAUSE`): those sources are pending. When an actual attempt
    # finds no container, its gap records the engine's cause and remedy, and the scan is current with gaps.
    pending = sum(g.get("kind") == "model_not_run" and g.get("cause") == DEFERRED_CAUSE for g in record.get("gaps", ()))
    return {"state": "fresh", **({"pending_sources": pending} if pending else {})}


