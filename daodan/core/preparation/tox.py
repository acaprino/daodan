"""tox in a container run: its pin, the environment of its commands and the restore of a project."""
from __future__ import annotations

import hashlib
import posixpath
import shlex
from pathlib import Path

from .base import STATE, T, TAR, UNPACK_UV, UV, failure_marker, guarded

VERSION = "4.67.21"  # tox 4: offline `tox list`/`tox config` and `--notest`/`--skip-pkg-install`
NEED = {"files": [UV], "setup": [
    f"{UNPACK_UV} && UV_PYTHON_DOWNLOADS=never uv venv -q --python python3 {T}/tox"
    f" && uv pip install -q --python {T}/tox tox=={VERSION} && ln -sf {T}/tox/bin/tox {T}/bin/tox"],
    "registries": True, "version": VERSION,
    "caps": TAR}
WORK = f"{STATE}/tox-work"  # the environments, outside the copy: made in the preparation, run offline in the execution
ENV = "export TOX_SKIP_PKG_INSTALL=1"


def runs(one: dict) -> list[dict]:
    """The start, build and selected functional suites that use tox."""
    return [run for run in (one, one.get("build"), *one.get("verify", ())) if run and run.get("runner") == "tox"]


def workdir(root: str) -> str:
    """Separate identically named tox environments belonging to different modules."""
    key = hashlib.sha256(posixpath.normpath(root or ".").encode()).hexdigest()
    return f"{WORK}/{key}"


def used(one: dict) -> bool:
    return bool(runs(one))


def restores(project: Path, apps: list[dict]) -> list[str]:
    """`tox run --notest` for the environment each run names (`-e`), or for the default ones: it makes the
    environments and installs their dependencies without running the tests."""
    lines = []
    for one in apps:
        for run in runs(one):
            argv = list(run.get("argv") or [])
            named = next((["-e", argv[at + 1]] for at, word in enumerate(argv[:-1]) if word in ("-e", "--env")), [])
            command = f"tox run --workdir {workdir(run['root'])} {shlex.join([*named, '--notest'])}"
            lines.append(guarded("tox", run["root"], command, scoped="verify" in one))
    return list(dict.fromkeys(lines))


def module_lines(one: dict) -> list[str]:
    """Point `tox` at the module's isolated work directory created during preparation."""
    return [f"export TOX_WORK_DIR={workdir(one['root'])}"] if used(one) else []


def checks(one: dict) -> list[str]:
    """Require every tox environment prepared for `one` to have succeeded before running tests or startup."""
    return [f"test ! -f {failure_marker('tox', root)}"
            for root in dict.fromkeys(run["root"] for run in runs(one))]
