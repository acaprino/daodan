"""What the preparation of every technology shares: where a container run keeps its things, the JDK and uv the
tools come with, the shape of a restore line, and the composable hooks a technology specialist exposes.

A technology module registered in `TECHNOLOGIES` owns how that technology is configured and verified in Kiri:
- `used(one)` (required): whether a planned module process (`start`, `build`, `verify` test, or pilot) uses it;
- `NEED` / `needs(project, apps)` and `restores(project, apps)` (or `plan(project, planned)`): tools and restore lines;
- `PROJECT_MANAGERS` lists manager declarations to collect. The plan names the managers to install in `project_tools`.
- `install_steps(steps, interpreters)`: target selected installations at the environments this specialist restored.
- `ENV` / `execute_lines(apps)`, `module_lines(one)`, `checks(one)` and `command_argv(entry)`: execution environment,
  per-module verification predicates, and offline runtime flags.
- `command_prefix(one)`: the words before a command of a module (its start, a test), such as a display of its own.
- `WORKERS`: native positive worker-count variables capped by `preparation.parallelism` in each project phase.
  `WORKER_OVERRIDES` caps only variables already set, leaving affinity-aware defaults and project settings intact.
  A tool that follows affinity needs no variable. Tool-specific flags stay with the command that uses them.
- `VERSION_RULES` and what `module_lines(one)` sets from them: how the tool is sized in the container where a range of
  its versions counts the machine's CPUs or memory and not those the step is given (AGENTS.md «Regole per versione
  degli esperti»; the register is `docs/upstream-gaps.md`).
"""
from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
import hashlib
import inspect
from pathlib import Path, PurePosixPath
import posixpath
import shlex
import sys
from typing import Protocol, TypedDict, runtime_checkable

from daodan.core.paths import in_dev_container, inside, is_dev_container_config, outermost
from daodan.core.tree_scope import Perimeter
from daodan.core.versions import tool_request
from daodan.formats import detection

STATE = "/daodan/state"
OUT = "/daodan/out"
IN, T = f"{STATE}/in", f"{STATE}/tools"
HOME = f"{STATE}/home"  # `ENV["HOME"]`
WITHOUT = f"{STATE}/without-vcs.txt"  # the project's VCS requirements, as uv overrides no environment matches
LIMIT = 600  # the seconds a folder's lifecycle scripts may take (`rebuild`)
# Temurin's JDK 17 (17.0.21+9), the release asset and the sha256 Adoptium publishes for it: the JDK of scip-java
# and of the pre-map's JVM build tools.
TEMURIN = ("https://github.com/adoptium/temurin17-binaries/releases/download/jdk-17.0.21%2B9/"
           "OpenJDK17U-jdk_x64_linux_hotspot_17.0.21_9.tar.gz",
           "8b9b611d917e3dfd8419d3566b5949226f69b052fed7e109c1368add1dfe8711")
JDK_IN, JDK_HOME = f"{IN}/temurin-17.tar.gz", f"{STATE}/jdk"
GITHUB = ("github.com", "codeload.github.com", "objects.githubusercontent.com", "release-assets.githubusercontent.com")
UV = ("https://github.com/astral-sh/uv/releases/download/0.11.28/uv-x86_64-unknown-linux-gnu.tar.gz",
      "e490a6464492183c5d4534a5527fb4440f7f2bb2f228162ad7e4afe076dc0224", "uv.tar.gz")
UNPACK_UV = f"[ -x {T}/bin/uv ] || {{ mkdir -p {T}/uvc {T}/bin && tar -xzf {IN}/uv.tar.gz -C {T}/uvc && ln -sf {T}/uvc/*/uv {T}/bin/uv; }}"


def unpacked(archive: str, home: str, program: str) -> str:
    """Shell lines that unpack `archive`, a .tar.gz with one top folder, into `home` in the state volume once and
    remove it: the volume carries `home` from the preparation to the execution, and `PATH` and the scripts look
    there. Nothing goes to the container's own root, which the preparation (`NOBODY`) cannot write."""
    return (f"if [ ! -x {home}/{program} ] && [ -f {archive} ]; then\n"
            f"  mkdir -p {home} && tar -xzf {archive} -C {home} --strip-components=1 && rm -f {archive}\n"
            f"fi\n")


UNPACK_JDK = unpacked(JDK_IN, JDK_HOME, "bin/java")
# What a recipe of `NEEDS` needs as root beside `CHOWN` (`container.tool_phase`), measured by
# `https://github.com/acaprino/daodan/blob/3e5513e9/benchmarks/egress/modal_hardening.py` (T3.A.5): `tar` from root sets the archive's owners and modes; the others none.
TAR = ("CHOWN", "FOWNER")
# The JVM takes user.home from the password database, where the run's user has no entry, and not from HOME: Java
# tools are given HOME, so Maven's repository and Gradle's home lie where the run can write and keeps them.
JAVA_USER_HOME = 'export JAVA_TOOL_OPTIONS="${JAVA_TOOL_OPTIONS:-} -Duser.home=$HOME"'
LOG = "/tmp/daodan-restore.log"  # where a restore line keeps its output (`guarded`)


def restore_log(log: str | None = None) -> str:
    """Active restore log path, honoring runtime overrides on `daodan.core.preparation.LOG`."""
    if log is not None:
        return log
    return getattr(sys.modules.get("daodan.core.preparation"), "LOG", LOG)


def folder(root: str) -> str:
    """The folder `root` of the project in the container's copy, quoted for a shell line."""
    return shlex.quote(posixpath.normpath(posixpath.join("/work", root)))


def folder_of(rel: str) -> str:
    return posixpath.dirname(rel) or "."


def imaged(item: dict) -> bool:
    """Whether `item` comes from a container image file (`Dockerfile*`, `Containerfile*`, Compose, Earthly, devcontainer)."""
    from daodan.core.premap import compose

    file = str(item.get("declared_in") or "").partition("#")[0]
    name = posixpath.basename(file)
    return (
        detection.linguist_name(PurePosixPath(file)) == ["Dockerfile"]
        or name.lower().startswith(("dockerfile", "containerfile"))
        or compose.is_compose_file(name) or name in ("Earthfile", "devcontainer.json", ".devcontainer.json")
    )


def released(item: dict) -> bool:
    """Whether `item` names the release to take of its tool: the tag of an image can name none (`alpine`), and the oldest
    one a manifest admits (`rust-version`) leaves the choice to the others (`preparation.minimum_only`)."""
    from daodan.core.preparation import minimum_only

    version = str(item.get("version") or "")
    return bool(version) and not minimum_only(item) and not (imaged(item) and tool_request(version) == "name")


def stated_for(item: dict) -> str:
    """The folder a declared version is for: the one its reader names (where a step of a pipeline runs), the whole
    project for a workflow, else the folder of its file."""
    from daodan.core.premap import mercury_ci_files

    source = str(item.get("declared_in") or "").partition("#")[0]
    return (
        posixpath.normpath(item["root"]) if item.get("root")
        else "." if mercury_ci_files.in_workflows(source)
        else folder_of(source)
    )


def project_first(stated, root: str | None = None) -> list[dict]:
    """The declared tools a version is chosen from, without what only the developer's container has of a tool whose
    release another of these files names: it is where someone edits the code, not what the code is built and run on. Its
    version stays the one to take where the others say none, as the tag of an image can (`alpine`), or where, given the
    folder `root`, they say it only of a folder below."""
    def developer(item) -> bool:
        file = str(item.get("declared_in") or "").partition("#")[0]
        return in_dev_container(file) or is_dev_container_config(file)

    stated = list(stated or ())
    own = {item.get("tool") for item in stated
           if not developer(item) and released(item) and (root is None or inside(root, stated_for(item)))}
    return [item for item in stated if item.get("tool") not in own or not developer(item)]


def nearest_toolchains(stated, root: str, tools) -> list[dict]:
    """Prefer the nearest native runtime declaration; a container file describes its image at that root, and the
    developer's container only says what no other file does (`project_first`)."""
    nearest: dict[str, tuple[tuple[int, bool], list[dict]]] = {}
    for item in project_first(item for item in stated if item.get("tool") in tools and inside(root, stated_for(item))):
        tool, held = item["tool"], stated_for(item)
        depth = 0 if held == "." else held.count("/") + 1
        rank = (depth, not item.get("declared_in") or not imaged(item))
        if tool not in nearest or rank > nearest[tool][0]:
            nearest[tool] = (rank, [])
        if rank == nearest[tool][0]:
            nearest[tool][1].append(item)
    return [item for _, items in nearest.values() for item in items]


def roots_of(one: dict, tool: str) -> list[str]:
    """Deduplicated normalized roots where `one` invokes `tool` (or its own root when `family == tool`)."""
    found = [posixpath.normpath(run.get("root") or one.get("root") or ".") for run in invocations(one, tool)]
    if not found and one.get("family") == tool:
        found.append(posixpath.normpath(one.get("root") or "."))
    return list(dict.fromkeys(found))


def sq(text: str) -> str:
    """POSIX single-quoted shell literal (always quoted, escaping embedded single quotes)."""
    return "'" + text.replace("'", "'\"'\"'") + "'"


def perimeter_files(project) -> list[str]:
    """Relative sorted files the snapshot perimeter walks (`Perimeter.walk`): what Git does not ignore, outside links,
    the dot folders it does not read (`READ_DOT_DIRECTORIES` are read, and of another only the requirements files Git
    tracks) and the dependency folders that are not the project's own (uncommitted or vendored). The container's copy
    (`container.copy_perimeter`) holds these and also the files Git tracks where the walk does not go."""
    return sorted(
        (directory / name).relative_to(project).as_posix()
        for directory, names in Perimeter(project).walk()
        for name in names
    )


def escapes(base_folder: str, target: str) -> str | None:
    """Why `target`, written in a file of `base_folder`, is refused (`an absolute path` or `outside the copy...`)."""
    if target.startswith(("/", "~", "\\")) or target[1:3] in (":/", ":\\"):
        return "an absolute path"
    joined = posixpath.normpath(posixpath.join(base_folder, target))
    return "outside the copy of the project" if joined == ".." or joined.startswith("../") else None


def refusal(rel: str, entry: str, base_folder: str, path: str) -> dict | None:
    """`local_dependency_refused` gap when `path` from `base_folder` escapes the project copy, else None."""
    why = escapes(base_folder, path)
    if not why:
        return None
    owner = folder_of(rel)
    return {
        "kind": "local_dependency_refused",
        "path": owner,
        "file": rel,
        "entry": entry,
        "detail": f"{rel}: {entry} is a local dependency at {why}: the restore of {owner} does not run"
                  " (only paths inside the copy are restored)",
    }


def refused(folders, gaps: list[dict]) -> set[str]:
    """Restore folders among `folders` skipped because they hold a `local_dependency_refused` gap."""
    held = [gap["path"] for gap in gaps if gap["kind"] == "local_dependency_refused"]
    return {item for item in folders if any(inside(path, item) for path in held)}


def local_refusals(
    files: Iterable[str],
    read: Callable[[str], str | None],
    matches: Callable[[str], bool],
    entries_of: Callable[[str, str], Iterable[tuple[str, str, str]]],
) -> list[dict]:
    """`local_dependency_refused` gaps across `files` matching `matches`, parsed by `entries_of(rel, text)`."""
    gaps: list[dict] = []
    for rel in files:
        if not matches(rel):
            continue
        try:
            text = read(rel)
        except OSError:
            continue
        for entry, base_folder, path in entries_of(rel, text or ""):
            if (gap := refusal(rel, entry, base_folder, path)) is not None:
                gaps.append(gap)
    return gaps


def restores_for(specs: dict[str, dict], files) -> dict[str, list[str]]:
    """Per manager in `specs`, the folders among `files` where its dependency restore starts."""
    files = list(files)
    families: dict[str, list[str]] = {}
    for manager, spec in specs.items():
        families.setdefault(spec.get("family", manager), []).append(manager)
    out: dict[str, list[str]] = {}
    for managers in families.values():
        marks = {m for name in managers for m in specs[name]["marks"]}
        suffixes = tuple(x for name in managers for x in specs[name].get("suffixes", ()))
        marked = sorted(
            {folder_of(rel) for rel in files if posixpath.basename(rel) in marks or (suffixes and rel.endswith(suffixes))},
            key=lambda f: (f.count("/"), f),
        )
        locked = {
            folder_of(rel): name
            for name in managers
            for rel in files
            if posixpath.basename(rel) in specs[name].get("locks", ())
        }
        default = next(name for name in managers if specs[name].get("default") or not specs[name].get("locks"))
        alone, held = {m for name in managers for m in specs[name].get("alone", ())}, {}
        for rel in files if alone else ():
            if posixpath.basename(rel) in marks:
                held.setdefault(folder_of(rel), set()).add(posixpath.basename(rel))
        tops = set(outermost(marked))
        for candidate in marked:
            nested = any(specs[name].get("nested") for name in managers)
            own = bool(held.get(candidate)) and held[candidate] <= alone
            if nested or own or candidate in locked or candidate in tops:
                out.setdefault(locked.get(candidate, default), []).append(candidate)
    return out


def report_failure(specs: dict[str, dict], manager: str, mark: str, log: str | None = None, *, scoped: bool = False,
                   cause: str = "") -> str:
    """Shell printing `DAODAN-<mark>-FAILED manager folder` (`$f`), the line `cause` prints, matching error lines, and
    `DAODAN-<mark>-END`."""
    target_log = restore_log(log)
    flag = 'touch "$DAODAN_RESTORE_FAILURE"; ' if scoped else ""
    said = f"{cause}; " if cause else ""
    return (f"{{ {flag}printf 'DAODAN-{mark}-FAILED {manager} %s\\n' \"$f\"; {said}{{ grep -E '{specs[manager]['error']}'"
            f" {target_log} || tail -n 30 {target_log}; }} | head -n 30; echo DAODAN-{mark}-END; }} >&2")


def restore_line(
    specs: dict[str, dict],
    manager: str,
    folders: list[str],
    unlocked: bool = False,
    *,
    scoped: bool = False,
    project_python: bool = False,
) -> str:
    """Shell line restoring `manager`'s dependencies in each folder of `folders`. With `each` in the spec it is written
    folder by folder, each led by the shell `each(folder)` gives: what the line reads of that folder's own, such as its
    environment (`python.venv`)."""
    spec = specs[manager]
    target_log = restore_log()
    line = spec["unlocked" if unlocked else "line"]
    if project_python:
        line = spec.get("project_line", line)
    failed = f" && ! grep -Eq '{spec['failed']}' {target_log}" if spec.get("failed") else ""
    # A restore that installed a part (`partial`, the line of its log that says which) is said and stays done.
    if left := spec.get("partial"):
        said = report_failure(specs, manager, "PARTIAL", target_log, cause=f"grep '^{left}' {target_log}")
        failed += f" && {{ ! grep -q '^{left}' {target_log} || {said}; }}"

    def report(mark: str, log_path: str | None = None) -> str:
        return report_failure(specs, manager, mark, log_path or target_log, scoped=scoped)

    attempt = f"( cd \"$f\" && {line} ) > {target_log} 2>&1{failed} || {report('RESTORE')}"
    if spec.get("without"):
        first = f"{target_log}.vcs"
        attempt = (f"( cd \"$f\" && {line} ) > {target_log} 2>&1{failed} || if [ -s {WITHOUT} ]; then mv {target_log} {first};"
                   f" ( cd \"$f\" && {spec['without']} ) > {target_log} 2>&1 && {report('VCS', first)}"
                   f" || {{ cat {target_log} >> {first}; {report('RESTORE', first)}; }}; else {report('RESTORE')}; fi")
    before = f"{spec['before']}; " if spec.get("before") else ""
    if each := spec.get("each"):
        return before + "".join(f"f={sq(f)}; {each(f)}; {attempt}; " for f in folders) + "true"
    names = " ".join(sq(f) for f in folders)
    return f"{before}for f in {names}; do {attempt}; done; true"


def rebuild_line(
    specs: dict[str, dict],
    manager: str,
    folders: list[str],
    *,
    scoped: bool = False,
    corepack: tuple[str, str] | None = None,
) -> str:
    """Shell line running `manager`'s package lifecycle scripts (`rebuild`) in each folder of `folders`."""
    spec = specs[manager]
    target_log = restore_log()
    names = " ".join(sq(f) for f in folders)
    before = f"{corepack[1]}; {corepack[0]}; " if corepack and spec.get("before") == corepack[0] else ""
    # GNU timeout prints nothing when it stops the scripts: its status, 124, is said as the cause.
    stopped = f'[ "$s" -ne 124 ] || echo "stopped after {LIMIT} s, the time Daodan gives the lifecycle scripts of a folder"'
    report = report_failure(specs, manager, "GENERATE", target_log, scoped=scoped, cause=stopped)
    return (f"{before}for f in {names}; do ( cd \"$f\" && timeout {LIMIT} sh -c '{spec['rebuild']}' ) > {target_log} 2>&1"
            f" || {{ s=$?; {report}; }}; done; true")


def invocations(one: dict, name: str) -> list[dict]:
    """Process entries of `one` (`start`, `build`, `verify`) whose `runner` or leading `argv` word is `name`."""
    return [
        run for run in (one, one.get("build"), *one.get("verify", ()))
        if run and (run.get("runner") == name or (run.get("argv") or ("",))[0] == name)
    ]


def runs(one: dict, name: str) -> bool:
    """Whether a planned module belongs to family `name` or invokes `name` in `start`, `build`, or `verify`."""
    return one.get("family") == name or bool(invocations(one, name))


def guarded(name: str, root: str, command: str, *, scoped: bool = False) -> str:
    """One restore line: `command` in `root`, its output in `LOG`. A failure names the tool and the folder on
    stderr and shows the end of the log (`DAODAN-RESTORE-FAILED` ... `DAODAN-RESTORE-END`), and the preparation
    goes on."""
    target_log = restore_log()
    mark = f"touch {failure_marker(name, root)}; " if scoped else ""
    return (f"( cd {folder(root)} && {command} ) > {target_log} 2>&1 || {{ {mark}printf 'DAODAN-RESTORE-FAILED {name} %s\\n'"
            f" {shlex.quote(root)}; tail -n 30 {target_log}; echo DAODAN-RESTORE-END; }} >&2")


def folder_key(root: str) -> str:
    """The name of folder `root`'s own place in the state, one level deep whatever its depth (`tox.workdir`,
    `python.venv`)."""
    return hashlib.sha256(posixpath.normpath(root or ".").encode()).hexdigest()


def failure_marker(manager: str, root: str) -> str:
    """File shared by preparation and verification for one dependency environment."""
    key = hashlib.sha256(f"{manager}/{root}".encode()).hexdigest()
    return f"{HOME}/restore-{key}.failed"


@runtime_checkable
class Technology(Protocol):
    """The common predicate for every installed preparation specialist."""
    def used(self, one: dict, /) -> bool: ...


class PreparationPlan(TypedDict, total=False):
    """A specialist contributes data to the shared container plan."""
    needs: Sequence[str]
    project_tools: Sequence[str]
    lines: Sequence[str]
    hosts: Sequence[str]
    setup: Sequence[str]
    files: Sequence[tuple]
    inputs: dict[str, Path]
    module_setup: dict[str, str]
    checks: dict[str, str]
    interpreters: dict[str, str]
    env: dict[str, str]
    gaps: list[dict]
    builds: list[tuple[str, str]]
    jvm: list[str]
    jvm_files: list[tuple]
    keep_root: bool


def _technology_roots(name: str, technology: Technology, one: dict) -> list[str]:
    roots_fn = getattr(technology, "roots", None)
    if roots_fn is not None:
        return list(roots_fn(one))
    if not technology.used(one):
        return []
    manager = getattr(technology, "MANAGER", name)
    hits = invocations(one, manager)
    if hits:
        return list(dict.fromkeys(posixpath.normpath(hit.get("root") or one.get("root") or ".") for hit in hits))
    return [posixpath.normpath(one.get("root") or ".")]


def plan_technology(
    name: str,
    technology: Technology,
    project: Path,
    planned: dict,
    *,
    mised: set[str] | frozenset[str] = frozenset(),
    restore_fn: Callable[..., str] | None = None,
) -> PreparationPlan:
    """Return `technology`'s preparation contribution (`needs`, `lines`, and optional extra fields) for `planned`."""
    planner = getattr(technology, "plan", None)
    if planner is not None:
        params = inspect.signature(planner).parameters.values()
        if any(p.kind is inspect.Parameter.VAR_KEYWORD or p.name in ("mised", "restore_fn") for p in params):
            part = planner(project, planned, mised=mised, restore_fn=restore_fn)
        else:
            part = planner(project, planned)
        if not isinstance(part, dict):
            raise TypeError(f"{name}: expected a preparation plan")
        for field in ("lines", "needs", "project_tools", "setup", "hosts"):
            if field in part and (not isinstance(part[field], (list, tuple, set, frozenset))
                                  or not all(isinstance(item, str) for item in part[field])):
                raise TypeError(f"{name}: invalid preparation {field}")
        return part
    apps = planned.get("apps") or ()
    restore_spec = getattr(technology, "RESTORE", None)
    if restore_spec is not None:
        entries = [(root, "verify" in one) for one in apps for root in _technology_roots(name, technology, one)]
        if not entries:
            return {}
        bundled = name not in mised
        extra = getattr(technology, "EXTRA", {})
        manager = getattr(technology, "MANAGER", name)
        return {
            "needs": [name] if bundled and getattr(technology, "NEED", None) else [],
            "setup": list(extra.get("setup", ())) if bundled else [],
            "files": list(extra.get("files", ())) if bundled else [],
            "lines": restore_manager_folders(restore_fn, manager, entries) if restore_fn is not None else [],
            "hosts": restore_spec.get("hosts", ()),
        }
    if not any(technology.used(one) for one in apps):
        return {}
    needs_fn = getattr(technology, "needs", None)
    needs = list(needs_fn(project, apps)) if needs_fn is not None else (
        [name] if name not in mised and getattr(technology, "NEED", None) else [])
    restores_fn = getattr(technology, "restores", None)
    lines = list(restores_fn(project, apps)) if restores_fn is not None else []
    return {"needs": needs, "lines": lines}


def execute_lines(technology: Technology, apps: Sequence[dict]) -> list[str]:
    """Global `execute` preamble lines contributed once when any process in `apps` uses `technology`."""
    if not any(technology.used(one) for one in apps):
        return []
    lines_fn = getattr(technology, "execute_lines", None)
    if lines_fn is not None:
        return list(lines_fn(apps))
    env = getattr(technology, "ENV", None)
    return [env] if env else []


def module_lines(technology: Technology, one: dict) -> list[str]:
    """Per-module `execute` setup lines emitted before `one` runs when `technology.used(one)` holds."""
    lines_fn = getattr(technology, "module_lines", None)
    return list(lines_fn(one)) if lines_fn is not None and technology.used(one) else []


def command_prefix(technologies: Iterable[Technology], one: dict) -> str:
    """The words the specialists put before a command of `one` (its start's driver, a test): empty where none does."""
    return "".join(prefix_fn(one) for technology in technologies
                   if (prefix_fn := getattr(technology, "command_prefix", None)) is not None)


def verify_checks(technology: Technology, one: dict, name: str = "", own: dict | None = None) -> list[str]:
    """Shell predicates checking `one`'s prepared environment before tests and startup."""
    checks_fn = getattr(technology, "checks", None)
    if checks_fn is not None:
        if not technology.used(one):
            return []
        params = tuple(inspect.signature(checks_fn).parameters.values())
        positional = sum(
            1 for p in params
            if p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
        )
        if positional >= 2 or any(p.kind is inspect.Parameter.VAR_POSITIONAL for p in params):
            return list(checks_fn(one, own or {}))
        return list(checks_fn(one))
    if getattr(technology, "RESTORE", None) is not None:
        manager = getattr(technology, "MANAGER", name)
        return [f"test ! -f {failure_marker(manager, root)}" for root in _technology_roots(name, technology, one)]
    return []


def command_argv(technology: Technology, entry: dict) -> list[str] | None:
    """Rewritten `argv` for `entry` when `technology` injects offline runtime flags, else None."""
    argv_fn = getattr(technology, "command_argv", None)
    return list(rewritten) if argv_fn is not None and (rewritten := argv_fn(entry)) is not None else None


def rewrite_argv(technologies: Iterable[Technology], entry: dict) -> list[str] | None:
    """First rewritten `argv` returned by a specialist in `technologies` for `entry`, else None."""
    for technology in technologies:
        if (rewritten := command_argv(technology, entry)) is not None:
            return rewritten
    return None


def after_prepare_lines(technology: Technology, apps: Sequence[dict], own: dict | None = None) -> list[str]:
    """Preparation lines emitted after dependency and JVM restores (e.g. Xvfb and desktop pilot binaries)."""
    if not any(technology.used(one) for one in apps):
        return []
    after_fn = getattr(technology, "after_prepare", None)
    return list(after_fn(apps, own)) if after_fn is not None else []


def stated_toolchains(technology: Technology, record: dict, one: dict) -> list[dict]:
    """Project toolchains `record` states for `one` according to `technology`'s scoping rules."""
    toolchains_fn = getattr(technology, "toolchains", None)
    return list(toolchains_fn(record, one)) if toolchains_fn is not None and technology.used(one) else []


def version_lines(technology: Technology, one: dict, number: int, own: dict) -> list[str]:
    """Shell lines probing `DAODAN-VERSION <number> <tool> <version>` for `one` during module verification."""
    versions_fn = getattr(technology, "version_lines", None)
    return list(versions_fn(one, number, own)) if versions_fn is not None else []


def family_of(name: str, technology: Technology, entry: dict, record: dict, allowed: Sequence[str]) -> str | None:
    """Direct runtime family recognized by `technology` for `entry`'s explicit runner, else None."""
    family_fn = getattr(technology, "family", None)
    if family_fn is not None:
        return family_fn(entry, record)
    candidate = getattr(technology, "MANAGER", name)
    return candidate if entry["runner"] == candidate and candidate in allowed else None


def fallback_family(technology: Technology, entry: dict, record: dict) -> str | None:
    """Ambient runtime family inferred from `record`'s project units when `entry["runner"]` is an arbitrary command."""
    fallback_fn = getattr(technology, "fallback_family", None)
    return fallback_fn(entry, record) if fallback_fn is not None else None


def unprepared_reason(technology: Technology, entry: dict, toolchains: list[dict]) -> str | None:
    """Specialist-specific reason why `entry`'s runner cannot be prepared with `toolchains`, else None."""
    unprepared_fn = getattr(technology, "unprepared", None)
    return unprepared_fn(entry, toolchains) if unprepared_fn is not None else None


def restore_manager_folders(
    restore_fn,
    manager: str,
    entries: Sequence[tuple[str, bool]],
    *,
    project_python: bool = False,
) -> list[str]:
    """Build dependency restore lines for `(folder, verified)` pairs, scoping failure markers when any is verified.
    `project_python` asks the line that takes the project's own Python, for a verified folder or not: the interpreter
    is the environment's, not the tests'."""
    folders: list[str] = []
    scoped_roots: set[str] = set()
    for root, verified in entries:
        if root not in folders:
            folders.append(root)
        if verified:
            scoped_roots.add(root)
    if not folders:
        return []
    if not scoped_roots:
        return [restore_fn(manager, folders, project_python=project_python)]
    lines: list[str] = []
    for root in folders:
        scoped = root in scoped_roots
        recipe = restore_fn(manager, [root], scoped=scoped, project_python=project_python)
        if scoped:
            marker = failure_marker(manager, root)
            recipe = f"DAODAN_RESTORE_FAILURE={marker} sh -c {shlex.quote(recipe)}"
        lines.append(recipe)
    return lines
