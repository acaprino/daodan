"""Autotools in a container run: `autoreconf` and out-of-tree `configure` using the base image's tools."""
from __future__ import annotations

from pathlib import Path
import posixpath
import shlex

from .base import failure_marker, guarded, runs

NEED = None
ENV = None
# GNU Make's jobserver shares -j across recursive builds. All compilers share
# the container limit, whose memory.events feeds the module runner's memory_limit_reached.
BUILD = 'make -j "$DAODAN_CPUS"'


def command_argv(entry: dict) -> list[str] | None:
    """Only add a job count to the build Daodan generates for Autotools."""
    argv = entry.get("argv")
    if entry.get("runner") == "autotools" and argv and argv[0] == "make":
        return ["sh", "-c", f'exec {BUILD} "$@"', "make", *argv[1:]]
    return None


def _build_target(one: dict) -> tuple[str, str] | None:
    build = one.get("build") or {}
    if build.get("runner") != "autotools":
        return None
    argv = build.get("argv") or ()
    bdir = argv[2] if len(argv) > 2 and argv[1] == "-C" else ""
    if not bdir:
        return None
    top = posixpath.normpath(posixpath.dirname((build.get("declared_in") or "").partition("#")[0]) or ".")
    return top, bdir


def used(one: dict) -> bool:
    return runs(one, "autotools")


def restores(project: Path, apps: list[dict]) -> list[str]:
    """Run `autoreconf -fi` and out-of-tree `configure` once for each Autotools build root."""
    scoped_tops = {target[0] for one in apps if "verify" in one and (target := _build_target(one)) is not None}
    configured: dict[str, str] = {}
    for one in apps:
        target = _build_target(one)
        if target is None:
            continue
        top, bdir = target
        src = posixpath.normpath(f"/work/{top}")
        command = (f"autoreconf -fi && mkdir -p {shlex.quote(bdir)}"
                   f" && ( cd {shlex.quote(bdir)} && {shlex.quote(src)}/configure CFLAGS='-g -O0' CXXFLAGS='-g -O0' )")
        configured.setdefault(top, guarded("autotools", top, command, scoped=top in scoped_tops))
    return list(configured.values())


def checks(one: dict) -> list[str]:
    target = _build_target(one)
    return [f"test ! -f {failure_marker('autotools', target[0])}"] if target is not None else []
