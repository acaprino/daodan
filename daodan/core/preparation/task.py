"""`task` (go-task) task runner in a container run: its pin and unpack onto `PATH`."""
from __future__ import annotations

from .base import IN, T, runs

# Guidance for the experimental planner, keyed by the program its commands start with.
PLANNING = {
    # https://taskfile.dev/docs/reference/cli and https://taskfile.dev/docs/getting-started
    "task": "task <name> runs the tasks of Taskfile.yml by name. task --list shows those with a description, "
            "--list-all every one. --dir runs in another folder. Exit 100 means no Taskfile was found. "
            "Use only task names the Taskfile defines.",
}

VERSION = "3.55.0"
ARCHIVE = (
    f"https://github.com/go-task/task/releases/download/v{VERSION}/task_linux_amd64.tar.gz",
    "82ed42072d958476ee5da1619366bcc6bff06cc567eb1403e83be3b03a21dd03",
    "task.tar.gz",
)
NEED = {
    "files": [ARCHIVE],
    "setup": [f"tar -xzf {IN}/{ARCHIVE[2]} -C {T}/bin --no-same-owner task"],
    "version": VERSION,
}
# task runs the `deps` of a task at once, with no limit but `--concurrency` (`setupConcurrencyState` in v3.55.0's
# `setup.go`), and counts no CPUs: each command runs on the runner's pinned CPUs (`DAODAN_CPUS`, `taskset`) and shares
# the container's memory. task sizes nothing by the machine, so no parameter needs its shape. A command the kernel
# kills for memory is the runner's `memory_limit_reached`.
ENV = None


def used(one: dict) -> bool:
    return one.get("family") != "python" and runs(one, "task")
