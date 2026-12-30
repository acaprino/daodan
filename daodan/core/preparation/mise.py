"""mise in a container run: its pin, hierarchical `.tool-versions` / `mise.toml` resolution, and offline task env."""
from __future__ import annotations

from collections.abc import Sequence
import posixpath

from daodan.core.paths import inside

from .base import IN, T, invocations, runs

# Guidance for the experimental planner, keyed by the program its commands start with.
PLANNING = {
    # https://mise.jdx.dev/tasks/, https://mise.jdx.dev/tasks/running-tasks.html and
    # https://mise.jdx.dev/tasks/task-configuration.html
    "mise": "mise run <task> runs a task of mise.toml or of the task folders, after its depends. mise tasks "
            "ls lists them. A task can set its own dir, env and tools. Use only tasks the project defines.",
}

VERSION = "2026.11.8"
BINARY = (
    f"https://github.com/jdx/mise/releases/download/v{VERSION}/mise-v{VERSION}-linux-x64",
    "32b6abe844efa43d37d7ac4ed21d2ec41e9479d66feb19b0db8d2c548cd6e36d",
    "mise",
)
NEED = {"files": [BINARY], "setup": [f"install -m 755 {IN}/mise {T}/bin/mise"], "version": VERSION}
TOOL_VERSIONS = ".tool-versions"
PROJECT_FILES = {"asdf": TOOL_VERSIONS}
ENV = f"export MISE_DATA_DIR={T}/mise MISE_TRUSTED_CONFIG_PATHS=/work MISE_TASK_RUN_AUTO_INSTALL=false MISE_YES=1"
# `mise run` starts up to `jobs` tasks at once (MISE_JOBS, 8 in the settings.toml of 2026.11.8): a number, not a count
# of CPUs. Each task runs on the runner's pinned CPUs (`DAODAN_CPUS`, `taskset`) and shares the container's memory;
# mise sizes nothing by the machine, so no parameter needs its shape. A task the kernel kills for memory is the
# runner's `memory_limit_reached`.


def used(one: dict) -> bool:
    return runs(one, "mise")


def toolchains_at(stated: Sequence[dict], root: str) -> list[dict]:
    """Merge toolchains declared in `root` and ancestor folders across mise configs and `.tool-versions`."""
    from daodan.core.premap import command_nodes

    def above(item: dict) -> int | None:
        path = str(item.get("declared_in") or "").partition("#")[0]
        if command_nodes.named((*command_nodes.MISEFILES, TOOL_VERSIONS), path) is None:
            return None
        held = command_nodes.folder(path)
        if held == ".":
            return 0
        return held.count("/") + 1 if inside(root, held) else None

    found = [(depth, item) for item in stated if (depth := above(item)) is not None]
    nearest: dict[str | None, int] = {}
    for depth, item in found:
        tool = item.get("tool")
        nearest[tool] = max(nearest.get(tool, depth), depth)
    return [item for depth, item in found if depth == nearest[item.get("tool")]]


def toolchains(record: dict, one: dict) -> list[dict]:
    if not used(one):
        return []
    roots = dict.fromkeys(
        posixpath.normpath(run.get("root") or one.get("root") or ".")
        for run in invocations(one, "mise")
    ) or {posixpath.normpath(one.get("root") or "."): None}
    stated = record.get("toolchains") or ()
    found: list[dict] = []
    for root in roots:
        for item in toolchains_at(stated, root):
            if item not in found:
                found.append(item)
    return found
