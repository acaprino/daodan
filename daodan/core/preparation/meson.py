"""Meson in a container run: its pin, with Ninja, and the configure of a project."""
from __future__ import annotations

from pathlib import Path
import posixpath
import shlex

from .base import IN, T, guarded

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
ENV = None  # its commands need nothing beside `PATH`


def used(one: dict) -> bool:
    return (one.get("build") or {}).get("runner") == "meson"


def restores(project: Path, apps: list[dict]) -> list[str]:
    """`meson setup` once for each folder that declares a build, into the build folder its command names."""
    tops = {}
    for build in (one["build"] for one in apps if used(one)):
        tops.setdefault(posixpath.dirname(build["declared_in"]) or ".", build["argv"][-1])
    return [guarded("meson", top, f"meson setup --buildtype=debug --wrap-mode nodownload {shlex.quote(into)}")
            for top, into in tops.items()]
