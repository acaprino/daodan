"""Bazel in a container run: its pin, the environment of its commands and the restore of a project."""
from __future__ import annotations

from pathlib import Path
import shlex

from .base import GITHUB, HOME, IN, T, failure_marker, guarded, runs

VERSION = "9.3.1"
BINARY = (f"https://github.com/bazelbuild/bazel/releases/download/{VERSION}/bazel-{VERSION}-linux-x86_64",
          "7f775b54bbec487efaf0f49ccda1d2ed02cd34f582edfdd6aeeec76e39ef585c", "bazel")
HOSTS = ("bcr.bazel.build", "mirror.bazel.build", *GITHUB)
NEED = {"files": [BINARY],
        "setup": [f"cp {IN}/bazel {T}/bin/bazel && chmod 755 {T}/bin/bazel"],
        "hosts": HOSTS, "version": VERSION}
# Bazel names its output root after the user: one name and one root, so that the preparation's fetch and the
# execution's offline build read the same cache.
ENV = "export USER=daodan"
ROOT = f"--output_user_root={HOME}/.cache/bazel-root"


def _invocations(one: dict) -> list[dict]:
    return [run for run in (one, one.get("build"), *one.get("verify", ()))
            if run and (run.get("runner") == "bazel" or (run.get("argv") or [""])[0] == "bazel")]


def used(one: dict) -> bool:
    return runs(one, "bazel") or bool(_invocations(one))


def command_argv(entry: dict) -> list[str] | None:
    """Inject Bazel's shared output root and offline cache flags into `build`, `run`, or `test` commands."""
    argv = entry.get("argv")
    if argv and argv[0] == "bazel" and len(argv) >= 2 and argv[1] in ("build", "run", "test"):
        return ["bazel", ROOT, "--batch", argv[1], "--nofetch", *argv[2:]]
    return None


def restores(project: Path, apps: list[dict]) -> list[str]:
    """`bazel fetch` of the target each app, build or verified suite names (`//...`): what `--nofetch` builds from."""
    targets: dict[tuple[str, str], bool] = {}
    for one in apps:
        if not used(one):
            continue
        scoped = "verify" in one
        for run in _invocations(one):
            target = (run.get("argv") or [""])[-1]
            if target.startswith("//"):
                key = (run.get("root") or one["root"], target)
                targets[key] = targets.get(key, False) or scoped
    return [guarded("bazel", root, f"USER=daodan bazel {ROOT} --batch fetch {shlex.quote(target)}", scoped=scoped)
            for (root, target), scoped in targets.items()]


def checks(one: dict) -> list[str]:
    """Require Bazel's dependency fetch to have succeeded before running verified module tests or startup."""
    roots = dict.fromkeys(
        run.get("root") or one["root"]
        for run in _invocations(one)
        if (run.get("argv") or [""])[-1].startswith("//")
    )
    return [f"test ! -f {failure_marker('bazel', root)}" for root in roots]
