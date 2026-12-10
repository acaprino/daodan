"""What the preparation of every technology shares: where a container run keeps its things, the JDK and uv the
tools come with, the shape of a restore line, and the composable hooks a technology specialist exposes.

A technology module registered in `TECHNOLOGIES` owns how that technology is configured and verified in Kiri:
- `used(one)` (required): whether a planned module process (`start`, `build`, `verify` test, or pilot) uses it;
- `NEED` / `needs(project, apps)` and `restores(project, apps)` (or `plan(project, planned)`): tools and restore lines;
- `ENV` / `execute_lines(apps)`, `module_lines(one)`, `checks(one)` and `command_argv(entry)`: execution environment,
  per-module verification predicates, and offline runtime flags.
"""
from __future__ import annotations

from collections.abc import Sequence
import hashlib
from pathlib import Path
import posixpath
import shlex

STATE = "/daodan/state"
IN, T = f"{STATE}/in", f"{STATE}/tools"
HOME = f"{STATE}/home"  # `ENV["HOME"]`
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
# `benchmarks/egress/modal_hardening.py` (T3.A.5): `tar` from root sets the archive's owners and modes; the others none.
TAR = ("CHOWN", "FOWNER")
# The JVM ignores HTTPS_PROXY: Java tools get the preparation's proxy as system properties, Maven also in its
# settings (the same lines as `indexers.jvm.PREPARE`).
JAVA_PROXY = (r'if [ -n "${HTTPS_PROXY:-}" ]; then a=${HTTPS_PROXY#*://}; a=${a%%/*}; h=${a%:*}; p=${a##*:};'
              r' export JAVA_TOOL_OPTIONS="${JAVA_TOOL_OPTIONS:-} -Duser.home=$HOME -Dhttps.proxyHost=$h'
              r' -Dhttps.proxyPort=$p -Dhttp.proxyHost=$h -Dhttp.proxyPort=$p"; mkdir -p "$HOME/.m2";'
              r' printf "%s\n" "<settings><proxies>"'
              r' "<proxy><id>https</id><protocol>https</protocol><host>$h</host><port>$p</port></proxy>"'
              r' "<proxy><id>http</id><protocol>http</protocol><host>$h</host><port>$p</port></proxy>"'
              r' "</proxies></settings>" > "$HOME/.m2/settings.xml"; fi')
LOG = "/tmp/daodan-restore.log"  # where a restore line keeps its output (`guarded`)


def folder(root: str) -> str:
    """The folder `root` of the project in the container's copy, quoted for a shell line."""
    return shlex.quote(posixpath.normpath(posixpath.join("/work", root)))


def runs(one: dict, name: str) -> bool:
    """Whether a planned app is of the family `name` or is built by it."""
    return one.get("family") == name or (one.get("build") or {}).get("runner") == name


def guarded(name: str, root: str, command: str, *, scoped: bool = False) -> str:
    """One restore line: `command` in `root`, its output in `LOG`. A failure names the tool and the folder on
    stderr and shows the end of the log (`DAODAN-RESTORE-FAILED` ... `DAODAN-RESTORE-END`), and the preparation
    goes on."""
    mark = f"touch {failure_marker(name, root)}; " if scoped else ""
    return (f"( cd {folder(root)} && {command} ) > {LOG} 2>&1 || {{ {mark}printf 'DAODAN-RESTORE-FAILED {name} %s\\n'"
            f" {shlex.quote(root)}; tail -n 30 {LOG}; echo DAODAN-RESTORE-END; }} >&2")


def failure_marker(manager: str, root: str) -> str:
    """File shared by preparation and verification for one dependency environment."""
    key = hashlib.sha256(f"{manager}/{root}".encode()).hexdigest()
    return f"{HOME}/restore-{key}.failed"


def plan_technology(name: str, technology: object, project: Path, planned: dict) -> dict:
    """Return `technology`'s preparation contribution (`needs`, `lines`, and optional extra fields) for `planned`."""
    planner = getattr(technology, "plan", None)
    if planner is not None:
        return planner(project, planned)
    apps = planned.get("apps") or ()
    if not any(technology.used(one) for one in apps):
        return {}
    needs_fn = getattr(technology, "needs", None)
    needs = list(needs_fn(project, apps)) if needs_fn is not None else ([name] if getattr(technology, "NEED", None) else [])
    restores_fn = getattr(technology, "restores", None)
    lines = list(restores_fn(project, apps)) if restores_fn is not None else []
    return {"needs": needs, "lines": lines}


def execute_lines(technology: object, apps: Sequence[dict]) -> list[str]:
    """Global `execute` preamble lines contributed once when any process in `apps` uses `technology`."""
    if not any(technology.used(one) for one in apps):
        return []
    lines_fn = getattr(technology, "execute_lines", None)
    if lines_fn is not None:
        return list(lines_fn(apps))
    env = getattr(technology, "ENV", None)
    return [env] if env else []


def module_lines(technology: object, one: dict) -> list[str]:
    """Per-module `execute` setup lines emitted before `one` runs when `technology.used(one)` holds."""
    lines_fn = getattr(technology, "module_lines", None)
    return list(lines_fn(one)) if lines_fn is not None and technology.used(one) else []


def verify_checks(technology: object, one: dict) -> list[str]:
    """Shell predicates checking `one`'s prepared environment before tests and startup."""
    checks_fn = getattr(technology, "checks", None)
    return list(checks_fn(one)) if checks_fn is not None and technology.used(one) else []


def command_argv(technology: object, entry: dict) -> list[str] | None:
    """Rewritten `argv` for `entry` when `technology` injects offline runtime flags, else None."""
    argv_fn = getattr(technology, "command_argv", None)
    return list(rewritten) if argv_fn is not None and (rewritten := argv_fn(entry)) is not None else None


def after_prepare_lines(technology: object, apps: Sequence[dict]) -> list[str]:
    """Preparation lines emitted after dependency and JVM restores (e.g. Xvfb and desktop pilot binaries)."""
    if not any(technology.used(one) for one in apps):
        return []
    after_fn = getattr(technology, "after_prepare", None)
    return list(after_fn(apps)) if after_fn is not None else []


def stated_toolchains(technology: object, record: dict, one: dict) -> list[dict]:
    """Project toolchains `record` states for `one` according to `technology`'s scoping rules."""
    toolchains_fn = getattr(technology, "toolchains", None)
    return list(toolchains_fn(record, one)) if toolchains_fn is not None and technology.used(one) else []


def restore_manager_folders(
    restore_fn,
    manager: str,
    entries: Sequence[tuple[str, bool]],
    *,
    project_python: bool = False,
) -> list[str]:
    """Build dependency restore lines for `(folder, verified)` pairs, scoping failure markers when any is verified."""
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
        return [restore_fn(manager, folders)]
    lines: list[str] = []
    for root in folders:
        scoped = root in scoped_roots
        recipe = restore_fn(manager, [root], scoped=scoped, project_python=project_python and scoped)
        if scoped:
            marker = failure_marker(manager, root)
            recipe = f"DAODAN_RESTORE_FAILURE={marker} sh -c {shlex.quote(recipe)}"
        lines.append(recipe)
    return lines
