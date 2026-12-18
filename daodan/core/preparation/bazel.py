"""Bazel in a container run: its pin, the environment of its commands and the restore of a project."""
from __future__ import annotations

from itertools import takewhile
from pathlib import Path
import posixpath
import shlex

from .base import GITHUB, HOME, IN, T, failure_marker, guarded, invocations, runs

# Guidance for the experimental planner, keyed by the program its commands start with.
PLANNING = {
    # https://bazel.build/run/build, https://bazel.build/docs/user-manual and https://bazel.build/external/overview
    "bazel": "bazel build and bazel test take target patterns: //path:target, or //... for every rule target of "
             "the main repository except those tagged manual. bazel run builds and runs one target, arguments "
             "after --. Use targets the BUILD files and CI name. MODULE.bazel declares direct dependencies.",
}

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
# Bazel's action scheduler has its own concurrency limit. The container shares memory
# between actions. The module runner reports a cgroup kill as memory_limit_reached.
JOBS = '--jobs="$DAODAN_CPUS"'


def _targets(one: dict) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    for run in invocations(one, "bazel"):
        argv = run.get("argv") or ()
        root = posixpath.normpath(run.get("root") or one.get("root") or ".")
        words = argv[2:] if len(argv) >= 2 and argv[0] == "bazel" else argv[1:]
        for word in takewhile(lambda token: token != "--", words):
            if word.startswith("//") and (root, word) not in found:
                found.append((root, word))
    return found


def used(one: dict) -> bool:
    return runs(one, "bazel")


def command_argv(entry: dict) -> list[str] | None:
    """Inject Bazel's shared output root and offline cache flags into `build`, `run`, or `test` commands."""
    argv = entry.get("argv")
    if argv and argv[0] == "bazel" and len(argv) >= 2 and argv[1] in ("build", "run", "test"):
        return ["sh", "-c", f'exec bazel {ROOT} --batch {argv[1]} --nofetch {JOBS} "$@"', "bazel", *argv[2:]]
    return None


def restores(project: Path, apps: list[dict]) -> list[str]:
    """`bazel fetch` of the target each app, build or verified suite names (`//...`): what `--nofetch` builds from."""
    targets: dict[tuple[str, str], bool] = {}
    for one in apps:
        if not used(one):
            continue
        scoped = "verify" in one
        for key in _targets(one):
            targets[key] = targets.get(key, False) or scoped
    return [guarded("bazel", root, f"USER=daodan bazel {ROOT} --batch fetch {shlex.quote(target)}", scoped=scoped)
            for (root, target), scoped in targets.items()]


def checks(one: dict) -> list[str]:
    """Require Bazel's dependency fetch to have succeeded before running verified module tests or startup."""
    roots = dict.fromkeys(root for root, _target in _targets(one))
    return [f"test ! -f {failure_marker('bazel', root)}" for root in roots]
