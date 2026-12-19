"""tox in a container run: its pin, the environment of its commands and the restore of a project."""
from __future__ import annotations

import posixpath
import shlex
from pathlib import Path

from . import python
from .base import STATE, T, TAR, UNPACK_UV, UV, failure_marker, folder_key, guarded, invocations

# Guidance for the experimental planner, keyed by the program its commands start with.
PLANNING = {
    # https://tox.wiki/en/latest/reference/cli.html and https://tox.wiki/en/latest/reference/config.html
    "tox": "tox run -e <env> runs one environment, and with no -e the env_list of the configuration. "
           "--notest builds the environments without running their commands. An environment whose "
           "interpreter is missing fails unless skip_missing_interpreters is set. Use the project's names.",
}

VERSION = "4.67.21"  # tox 4: offline `tox list`/`tox config` and `--notest`/`--skip-pkg-install`
NEED = {"files": [UV], "setup": [
    f"{UNPACK_UV} && UV_PYTHON_DOWNLOADS=never uv venv -q --python python3 {T}/tox"
    f" && uv pip install -q --python {T}/tox tox=={VERSION} && ln -sf {T}/tox/bin/tox {T}/bin/tox"],
    "registries": True, "version": VERSION,
    "caps": TAR}
WORK = f"{STATE}/tox-work"  # the environments, outside the copy: made in the preparation, run offline in the execution
# tox counts CPUs, for `tox run-parallel`, by affinity (`auto_detect_cpus` in `tox/util/cpu.py` of 4.67.21), so the
# pin reaches it; it sets no memory. What it runs are Python's tools: a module that runs tox gets Python's caps, and
# tox hands a command only its `pass_env`, so `PASS_ENV` adds them there (`-x`; TOX_OVERRIDE is its default).
# A command the kernel kills for memory is the runner's `memory_limit_reached`, `tests_killed` under the recorder.
# shortcut: the `[testenv]` of an INI configuration, as `dynamic/python.py` passes PYTHONPATH; an environment that
# sets its own pass_env, or a TOML one (`env_run_base`), keeps its list: name those sections when a measured case has one.
WORKERS = python.WORKERS
PASS_ENV = f"testenv.pass_env+={','.join(WORKERS)}"
ENV = f"export TOX_SKIP_PKG_INSTALL=1 TOX_OVERRIDE={PASS_ENV}"


def _run_root(one: dict, run: dict) -> str:
    return posixpath.normpath(run.get("root") or one.get("root") or ".")


def runs(one: dict) -> list[dict]:
    """The start, build and selected functional suites that use tox."""
    return invocations(one, "tox")


def workdir(root: str) -> str:
    """Separate identically named tox environments belonging to different modules."""
    return f"{WORK}/{folder_key(root)}"


def used(one: dict) -> bool:
    return bool(runs(one))


def restores(project: Path, apps: list[dict]) -> list[str]:
    """`tox run --notest` for the environment each run names (`-e`), or for the default ones: it makes the
    environments and installs their dependencies without running the tests."""
    targets: dict[tuple[str, tuple[str, ...]], bool] = {}
    for one in apps:
        scoped = "verify" in one
        for run in runs(one):
            root = _run_root(one, run)
            argv = list(run.get("argv") or [])
            named = tuple(next((["-e", argv[at + 1]] for at, word in enumerate(argv[:-1]) if word in ("-e", "--env")), ()))
            targets[(root, named)] = targets.get((root, named), False) or scoped
    return [
        guarded("tox", root, f"tox run --workdir {workdir(root)} {shlex.join([*named, '--notest'])}", scoped=scoped)
        for (root, named), scoped in targets.items()
    ]


def module_lines(one: dict) -> list[str]:
    """Point `tox` at the module's isolated work directory created during preparation."""
    if not used(one):
        return []
    hit = next(iter(runs(one)), one)
    return [f"export TOX_WORK_DIR={workdir(_run_root(one, hit))}"]


def checks(one: dict) -> list[str]:
    """Require every tox environment prepared for `one` to have succeeded before running tests or startup."""
    return [f"test ! -f {failure_marker('tox', root)}"
            for root in dict.fromkeys(_run_root(one, run) for run in runs(one))]
