"""tox in a container run: its pin, the environment of its commands and the restore of a project."""
from __future__ import annotations

from pathlib import Path
import shlex

from .base import STATE, T, TAR, UNPACK_UV, UV, guarded

VERSION = "4.67.21"  # tox 4: offline `tox list`/`tox config` and `--notest`/`--skip-pkg-install`
NEED = {"files": [UV], "setup": [
    f"{UNPACK_UV} && UV_PYTHON_DOWNLOADS=never uv venv -q --python python3 {T}/tox"
    f" && uv pip install -q --python {T}/tox tox=={VERSION} && ln -sf {T}/tox/bin/tox {T}/bin/tox"],
    "registries": True, "version": VERSION,
    "caps": TAR}
WORK = f"{STATE}/tox-work"  # the environments, outside the copy: made in the preparation, run offline in the execution
ENV = f"export TOX_WORK_DIR={WORK} TOX_SKIP_PKG_INSTALL=1"


def runs(one: dict) -> list[dict]:
    """The start and the build of a planned app that tox runs."""
    return [run for run in (one, one.get("build")) if run and run.get("runner") == "tox"]


def used(one: dict) -> bool:
    return bool(runs(one))


def restores(project: Path, apps: list[dict]) -> list[str]:
    """`tox run --notest` for the environment each run names (`-e`), or for the default ones: it makes the
    environments and installs their dependencies without running the tests."""
    lines = []
    for run in (run for one in apps for run in runs(one)):
        argv = list(run.get("argv") or [])
        named = next((["-e", argv[at + 1]] for at, word in enumerate(argv[:-1]) if word in ("-e", "--env")), [])
        lines.append(guarded("tox", run["root"], f"tox run --workdir {WORK} {shlex.join([*named, '--notest'])}"))
    return lines
