"""`task` (go-task) task runner in a container run: its pin and unpack onto `PATH`."""
from __future__ import annotations

from .base import IN, T, runs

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
ENV = None


def used(one: dict) -> bool:
    return runs(one, "task") or one.get("runner") == "task"
