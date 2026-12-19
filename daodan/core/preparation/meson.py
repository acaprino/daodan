"""Meson in a container run: its pin, with Ninja, and the configure of a project."""
from __future__ import annotations

from pathlib import Path
import posixpath
import shlex

from .base import IN, T, failure_marker, guarded, runs

# Guidance for the experimental planner, keyed by the program its commands start with.
PLANNING = {
    # https://mesonbuild.com/Running-Meson.html and https://mesonbuild.com/Unit-tests.html
    "meson": "Meson builds out of source: meson setup <builddir> once, then meson compile -C <builddir> and "
             "meson test -C <builddir>. Tests are those meson.build declares, logged in "
             "meson-logs/testlog.txt. Keep the build folder and options the project uses.",
}

VERSION = "1.12.1"
WHEEL = ("https://files.pythonhosted.org/packages/py3/m/meson/meson-1.12.1-py3-none-any.whl",
         "930bc7542cbd9f57009e182fd014eba48cf1a0180a7b9006d2d32d8f168d8b02", "meson.whl")
NINJA = ("https://files.pythonhosted.org/packages/6e/53/ebfed7b689c338dd8ebeec9c0730c8d56821292f14e2536e5f3ef1a05744/"
         "ninja-1.13.2-py3-none-manylinux2014_x86_64.manylinux_2_17_x86_64.whl",
         "65a24341b5ac09fcadcc37082660be40a94174e51a937fabf6e2cae26225fa2c", "ninja.whl")
NEED = {"files": [WHEEL, NINJA],
        "setup": [f"python3 -m zipfile -e {IN}/meson.whl {T}/meson && printf '%s\\n' '#!/bin/sh'"
                  f" 'PYTHONPATH={T}/meson exec python3 -m mesonbuild.mesonmain \"$@\"' > {T}/bin/meson"
                  f" && chmod 755 {T}/bin/meson",
                  f"python3 -m zipfile -e {IN}/ninja.whl {T}/ninja-whl"
                  f" && cp {T}/ninja-whl/ninja-*.data/scripts/ninja {T}/bin/ && chmod 755 {T}/bin/ninja"],
        "version": VERSION}
ENV = None
# Meson test counts CPUs independently of compile -j. Both share the container's
# memory limit. callgrind.stopped reports tests_killed.
WORKERS = ("MESON_TESTTHREADS",)
COMPILE = 'meson compile -j "$DAODAN_CPUS"'


def command_argv(entry: dict) -> list[str] | None:
    """Ninja starts extra jobs by default, even with affinity. Pass the phase count to Meson.
    Keep project arguments separate from the shell that expands the count."""
    argv = entry.get("argv") or []
    if argv[:2] == ["meson", "compile"]:
        return ["sh", "-c", f'exec {COMPILE} "$@"', "meson", *argv[2:]]
    return None


def _build_target(one: dict) -> tuple[str, str] | None:
    build = one.get("build") or {}
    if build.get("runner") != "meson":
        return None
    argv = build.get("argv") or ()
    into = next((argv[at + 1] for at, word in enumerate(argv[:-1]) if word == "-C"), argv[-1] if argv else "")
    if not into:
        return None
    top = posixpath.normpath(posixpath.dirname((build.get("declared_in") or "").partition("#")[0]) or ".")
    return top, into


def used(one: dict) -> bool:
    return runs(one, "meson")


def restores(project: Path, apps: list[dict]) -> list[str]:
    """`meson setup` once for each folder that declares a build, into the build folder its command names."""
    scoped_tops = {target[0] for one in apps if "verify" in one and (target := _build_target(one)) is not None}
    configured: dict[str, str] = {}
    for one in apps:
        if (target := _build_target(one)) is not None:
            top, into = target
            configured.setdefault(
                top,
                guarded("meson", top, f"meson setup --buildtype=debug --wrap-mode nodownload {shlex.quote(into)}",
                        scoped=top in scoped_tops),
            )
    return list(configured.values())


def checks(one: dict) -> list[str]:
    target = _build_target(one)
    return [f"test ! -f {failure_marker('meson', target[0])}"] if target is not None else []
