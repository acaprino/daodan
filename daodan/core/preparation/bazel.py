"""Bazel in a container run: its pin, the environment of its commands and the restore of a project."""
from __future__ import annotations

from pathlib import Path
import shlex

from .base import GITHUB, HOME, IN, T, guarded, runs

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


def used(one: dict) -> bool:
    return runs(one, "bazel")


def restores(project: Path, apps: list[dict]) -> list[str]:
    """`bazel fetch` of the target each app names (`//...`): what the execution, with `--nofetch`, builds from."""
    return [guarded("bazel", one["root"], f"USER=daodan bazel {ROOT} --batch fetch {shlex.quote(target)}")
            for one in apps if used(one)
            for target in [(one.get("argv") or [""])[-1]] if target.startswith("//")]
