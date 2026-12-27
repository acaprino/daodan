"""The system packages a build asks pkg-config for: a `pkg-config` before the image's own on the PATH records each
module the image's pkg-config does not find, and where a build or a test stopped, the gap names the Ubuntu package of
each (`benchmarks/module-runtime/README.md`, «System packages of a build»: installing them in a run again did not
pass its decision rule, the Tauri builds asking for more modules than two runs more reached).

pkg-config says which modules are missing. The wrapper runs the image's pkg-config with the caller's arguments, and
only where it fails asks it (`--exists`) about each word of them. The table (`libraries.PKGCONFIG`, from Ubuntu's
Contents indexes and the image's pkg-config search path) keeps the words that are modules and gives their packages.
Every tool that finds pkg-config on the PATH goes through it: the pkg-config crate of Cargo's build scripts and
system-deps, Meson, CMake's FindPkgConfig.

Evaluated and not used: the build tools' own messages (`The file dbus-1.pc needs to be installed`), which differ from
tool to tool; the `system-deps` tables of the crates' manifests, which only the gtk-rs crates declare (not `libdbus-sys`,
`alsa-sys`, `libgpg-error-sys`), and which a program with a window has installed before its build
(`premap.cargo._system_packages`), with what its build scripts then ask for in vain (`native_libraries.py`); `links` of a `-sys` crate, a word of its author's (`dbus` for the module `dbus-1`).

CPUs and memory: pkg-config starts no workers and takes no shape. A wrapper killed for memory records less, and the
build's error then names the module it lacked.
"""
from __future__ import annotations

import shlex
from pathlib import Path

from . import libraries
from .base import OUT, T

IMAGE_PKG_CONFIG = "/usr/bin/pkg-config"  # the image's own (pkgconf in buildpack-deps:noble)
RECORD = "pkg-config-missing"  # in the execution's outputs: one module per line
# The wrapper, written where the PATH looks first (`preparation.PATH`, `T/bin`). No globbing: a word of the arguments
# is split on white space (`gpg-error >= 1.12`) and each part asked of pkg-config as it is. It records in the
# execution's outputs; in the preparation, which has no such folder, only where `DAODAN_PKG_CONFIG_MISSING` names a file.
WRAPPER = f"""#!/bin/sh
{IMAGE_PKG_CONFIG} "$@" && exit 0
code=$?
set -f
for word in "$@"; do
  case $word in -*) continue ;; esac
  for name in $word; do {IMAGE_PKG_CONFIG} --exists "$name" 2>/dev/null || echo "$name"; done
done 2>/dev/null >> "${{DAODAN_PKG_CONFIG_MISSING:-{OUT}/{RECORD}}}"
exit $code
"""
SETUP = (f"[ ! -x {IMAGE_PKG_CONFIG} ] || {{ mkdir -p {T}/bin && printf '%s' {shlex.quote(WRAPPER)}"
         f" > {T}/bin/pkg-config && chmod 755 {T}/bin/pkg-config ; }}")


def table() -> dict[str, list[str]]:
    """Each module of `libraries.PKGCONFIG` with its packages."""
    rows = (line.split("\t") for line in libraries.PKGCONFIG.read_text(encoding="utf-8").splitlines()
            if line and not line.startswith("#"))
    return {name.removesuffix(".pc"): packages.split() for name, packages in rows}


def missing(back: Path) -> list[str]:
    """The modules the run whose outputs are in `back` asked pkg-config for and it did not find, as the table knows
    them: a word of the arguments the table does not hold is no module (`--variable prefix`)."""
    record = back / RECORD
    known = table()
    said = record.read_text(encoding="utf-8", errors="replace").split() if record.is_file() else []
    return [name for name in dict.fromkeys(said) if name in known]


def gaps(back: Path) -> list[dict]:
    """The gaps of the modules the run whose outputs are in `back` asked pkg-config for and it did not find, each with
    the Ubuntu packages that ship it; more than one is a choice Daodan does not make."""
    known = table()
    return [{"kind": "system_package_unavailable",
             "detail": f"pkg-config did not find {name}: Ubuntu ships it in {' or '.join(known[name])}"
                       + ("" if len(known[name]) == 1 else ", a choice Daodan does not make")}
            for name in missing(back)]
