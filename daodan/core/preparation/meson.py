"""Meson in a container run: its pin, with Ninja, the configure of a project, and the installation a program with a
window starts from."""
from __future__ import annotations

from pathlib import Path
import posixpath
import shlex

from daodan.core.paths import inside

from . import display, system_packages, typelibs
from .base import PreparationPlan, IN, T, failure_marker, guarded, perimeter_files, runs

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
# Where Ubuntu itself installs. With Meson's own default, /usr/local, Ubuntu's Python does not look for the modules of
# a project where Meson puts them (https://mesonbuild.com/Builtin-options.html#python-module).
PREFIX = "/usr"
SETUP = f"meson setup --prefix={PREFIX} --wrap-mode nodownload"
# The programs of `gnome.post_install` (https://mesonbuild.com/Gnome-module.html#gnomepost_install). The configure passes
# without one of them, and `meson install` then runs none of the project's scripts, not even the one that compiles its
# settings (`run_install_script`, mesonbuild/minstall.py 1.12.1).
POST_INSTALL = ["desktop-file-utils", "gtk-update-icon-cache", "libglib2.0-bin", "libglib2.0-dev-bin", "shared-mime-info"]
# The Python of a script that opens a window: Ubuntu's, whose modules are Ubuntu's packages (`gi`). Without this entry
# `find_installation()` takes the one Meson runs on, which is Meson's alone where mise installed it
# (`lookup_binary_entry`, mesonbuild/modules/python.py 1.12.1; https://mesonbuild.com/Machine-files.html#binaries).
NATIVE = f"{T}/meson-python.ini"
PYTHON = f"printf '%s\\n' '[binaries]' \"python = '/usr/bin/python3'\" > {NATIVE}"
# The interpreter gjs-1.0's own file names (`gjs_console`), which its development package does not bring.
GJS = ("p=$(/usr/bin/pkg-config --variable=gjs_console gjs-1.0 2>/dev/null); "
       f"[ -z \"$p\" ] || [ -x \"$p\" ] || {system_packages.checked_install(['gjs'], recommends=False)} >&2"
       " || echo 'DAODAN-MISSING gjs@ubuntu the interpreter did not install (prepare.log)' >&2")


def command_argv(entry: dict) -> list[str] | None:
    """Ninja starts extra jobs by default, even with affinity. Pass the phase count to Meson.
    Keep project arguments separate from the shell that expands the count."""
    argv = entry.get("argv") or []
    if argv[:2] == ["meson", "compile"]:
        return ["sh", "-c", f'exec {COMPILE} "$@"', "meson", *argv[2:]]
    if entry.get("runner") == "meson" and (target := _build_target(entry)) is not None:
        return display.installed(entry, ["meson", "install", "--no-rebuild", "-C", target[1]])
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


def restores(project: Path, apps: list[dict], scripts=()) -> list[str]:
    """`meson setup` once for each folder that declares a build, into the build folder its command names. A program of
    those in `scripts` runs on Ubuntu's Python (`NATIVE`)."""
    scoped_tops = {target[0] for one in apps if "verify" in one and (target := _build_target(one)) is not None}
    configured: dict[str, str] = {}
    for one in apps:
        if (target := _build_target(one)) is not None:
            top, into = target
            configured.setdefault(
                top,
                guarded("meson", top, f"{SETUP} --buildtype=debug "
                                      f"{f'--native-file {NATIVE} ' if top in scripts else ''}{shlex.quote(into)}",
                        scoped=top in scoped_tops),
            )
    return list(configured.values())


def plan(project: Path, planned: dict, *, mised=(), **_kwargs) -> PreparationPlan:
    """Configure each Meson root in preparation. A program with a window is installed before it starts
    (`command_argv`): what its installation runs comes first, and for a script, which no linker checked, the
    interpreter and the typelibs its sources name."""
    apps = [one for one in planned.get("apps") or () if used(one)]
    if not apps:
        return {}
    windows = [((one.get("argv") or [""])[0], target[0]) for one in apps
               if display.desktop(one) and (target := _build_target(one)) is not None]
    scripts = {top for program, top in windows if program.startswith(f"{PREFIX}/")}
    part = {"needs": [] if "meson" in mised else ["meson"], "lines": restores(project, apps, scripts)}
    if not windows:
        return part
    asked, unknown = typelibs.packages(project, [
        rel for rel in perimeter_files(project) if any(inside(rel, top) for top in scripts)]) if scripts else ([], [])
    names = [*POST_INSTALL, *asked]
    return {**part, "keep_root": True, "hosts": system_packages.ARCHIVES, "setup": [
        *unknown,
        f"{{ export DEBIAN_FRONTEND=noninteractive && {system_packages.UPDATE}"
        f" && {system_packages.checked_install(names, recommends=False)} ; }} >&2"
        " || echo 'DAODAN-MISSING meson-install@ubuntu what the installation runs did not install (prepare.log)' >&2",
    ], "lines": [*([PYTHON, GJS] if scripts else []), *part["lines"]]}


def checks(one: dict) -> list[str]:
    target = _build_target(one)
    return [f"test ! -f {failure_marker('meson', target[0])}"] if target is not None else []
