"""Go in a container run: its pin, `go.mod` / `go.work` minimum rules, and `go mod download` restores."""
from __future__ import annotations

from pathlib import Path
import posixpath

from daodan.core import preparation

from .base import IN, T, failure_marker, restore_manager_folders, runs

VERSION = "1.27.3"
ARCHIVE = (
    f"https://go.dev/dl/go{VERSION}.linux-amd64.tar.gz",
    "65efbc80fdc1fa2cd2631cad5b481777a68e8725f34e89f50fc6ac714e379b40",
    "go.tar.gz",
)
NEED = {"files": [ARCHIVE], "setup": [f"tar -xzf {IN}/go.tar.gz -C {T}"], "version": VERSION}
MINIMUMS = ("go.mod", "go.work")
RESTORE = {
    "marks": ("go.mod",),
    "nested": True,
    "needs": ["go"],
    "error": "go: |go.mod:|error",
    "hosts": (),
    "line": "go mod download",
}
ENV = None


def used(one: dict) -> bool:
    return runs(one, "go")


def toolchains(record: dict, one: dict) -> list[dict]:
    if one.get("family") != "go":
        return []
    return [item for item in record.get("toolchains") or () if item.get("tool") == "go"]


def plan(project: Path, planned: dict) -> dict:
    entries = [(posixpath.normpath(one.get("root") or "."), "verify" in one)
               for one in planned.get("apps") or () if used(one)]
    if not entries:
        return {}
    mised = "go" in preparation.mised_tools(planned.get("toolchains") or ())
    return {
        "needs": [] if mised else ["go"],
        "lines": restore_manager_folders(preparation.restore, "go", entries),
        "hosts": RESTORE["hosts"],
    }


def checks(one: dict) -> list[str]:
    root = posixpath.normpath(one.get("root") or ".")
    return [f"test ! -f {failure_marker('go', root)}"] if used(one) else []
