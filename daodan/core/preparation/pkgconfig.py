"""The system packages a build asks pkg-config for: a `pkg-config` before the image's own on the PATH records each
module the image's pkg-config does not find, and the run starts again with their Ubuntu packages installed in its
preparation (`benchmarks/module-runtime/README.md`, «Decision rule», system packages of a build).

pkg-config says which modules are missing. The wrapper runs the image's pkg-config with the caller's arguments, and
only where it fails asks it (`--exists`) about each word of them. The table (`libraries.PKGCONFIG`, from Ubuntu's
Contents indexes and the image's pkg-config search path) keeps the words that are modules and gives their packages.
Every tool that finds pkg-config on the PATH goes through it: the pkg-config crate of Cargo's build scripts and
system-deps, Meson, CMake's FindPkgConfig. The execution runs with no capability and cannot install, so the packages go
to a new preparation, as root (`keep_root`), as `display` installs its own. A build stops at the first build script
that fails, so the module behind it shows only in the next run: at most `AGAIN` runs more.

Evaluated and not used: the build tools' own messages (`The file dbus-1.pc needs to be installed`), which differ from
tool to tool; the `system-deps` tables of the crates' manifests, which only the gtk-rs crates declare (not `libdbus-sys`,
`alsa-sys`, `libgpg-error-sys`); `links` of a `-sys` crate, a library's name, not its module's (`dbus`, `asound`).

CPUs and memory: pkg-config and apt-get start no workers and take no shape. An apt-get killed for memory is the
`pkg-config@ubuntu` line of `DAODAN-MISSING` (`preparation.missing`); a wrapper killed for memory records less, and the
build's error then names the module it lacked.
"""
from __future__ import annotations

import shlex
import shutil
from collections.abc import Callable
from pathlib import Path

from . import libraries, system_packages
from .base import OUT, T

IMAGE_PKG_CONFIG = "/usr/bin/pkg-config"  # the image's own (pkgconf in buildpack-deps:noble)
RECORD = "pkg-config-missing"  # in the execution's outputs: one module per line
AGAIN = 2
HOSTS = system_packages.ARCHIVES
# The wrapper, written where the PATH looks first (`preparation.PATH`, `T/bin`). No globbing: a word of the arguments
# is split on white space (`gpg-error >= 1.12`) and each part asked of pkg-config as it is. It records in the
# execution's outputs; in the preparation, which has no such folder, it records nothing and says nothing.
WRAPPER = f"""#!/bin/sh
{IMAGE_PKG_CONFIG} "$@" && exit 0
code=$?
set -f
for word in "$@"; do
  case $word in -*) continue ;; esac
  for name in $word; do {IMAGE_PKG_CONFIG} --exists "$name" 2>/dev/null || echo "$name"; done
done 2>/dev/null >> {OUT}/{RECORD}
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


def install(packages: list[str]) -> list[str]:
    """Preparation lines that install `packages` as root, before anything of the project runs."""
    return [
        f"{{ export DEBIAN_FRONTEND=noninteractive && {system_packages.UPDATE} && {system_packages.install(packages)} ; }} >&2"
        " || echo 'DAODAN-MISSING pkg-config@ubuntu the system packages a build asked pkg-config for did not install"
        " (prepare.log)' >&2"
    ] if packages else []


def runs(start: Callable[[list[str]], dict], back: Path, stopped: Callable[[], bool]) -> tuple[dict, list[dict]]:
    """`start(packages)`'s result, run again with the packages of the modules pkg-config did not find, while each run
    finds one more and at most `AGAIN` times; with the gaps of the modules it leaves missing: one the table gives in
    more than one package (a choice Daodan does not make), or one still missing after the last run. Only a run where
    a build or a test `stopped` runs again: a module a build only probes for (and goes on without) costs no run."""
    installed, unchosen = [], {}
    result = start([])
    if result.get("state") != "done" or not (back / RECORD).is_file() or not stopped():
        return result, []
    known = table()

    def said(result: dict) -> list[str]:
        names = missing(back) if result.get("state") == "done" and stopped() else []
        unchosen.update({name: known[name] for name in names if len(known[name]) > 1})
        return names

    for _ in range(AGAIN):
        new = [known[name][0] for name in said(result) if len(known[name]) == 1 and known[name][0] not in installed]
        if not new:
            break
        installed += new
        shutil.rmtree(back, ignore_errors=True)  # the outputs of a run are not the next one's (`fetch` never writes over)
        result = start(installed)
    left = [name for name in said(result) if name not in unchosen]
    return result, [
        *({"kind": "system_package_unavailable",
           "detail": f"pkg-config did not find {name}, which Ubuntu ships in more than one package"
                     f" ({', '.join(packages)}): Daodan does not choose"} for name, packages in unchosen.items()),
        *({"kind": "system_package_unavailable",
           "detail": f"pkg-config did not find {name}"
                     + (f" with {', '.join(known[name])} installed" if known[name][0] in installed else
                        f" after {AGAIN} runs more; its package is {', '.join(known[name])}")} for name in left),
    ]
