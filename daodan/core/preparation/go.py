"""Go in a container run: its pin, `go.mod` / `go.work` minimum rules, and `go mod download` restores."""
from __future__ import annotations

import posixpath

from .base import IN, T, nearest_toolchains, runs

# Guidance for the experimental planner, keyed by Stack Analyzer technology ID.
PLANNING = {
    # https://pkg.go.dev/cmd/go#hdr-Compile_packages_and_dependencies
    "golang": "Start: go run needs a main package, often under cmd/. go build of several packages or of a "
              "non-main one writes no program. go test ./... covers every package of the module.",
}

VERSION = "1.27.3"
ARCHIVE = (
    f"https://go.dev/dl/go{VERSION}.linux-amd64.tar.gz",
    "65efbc80fdc1fa2cd2631cad5b481777a68e8725f34e89f50fc6ac714e379b40",
    "go.tar.gz",
)
NEED = {"files": [ARCHIVE], "setup": [f"tar -xzf {IN}/go.tar.gz -C {T}"], "version": VERSION}
MINIMUMS = ("go.mod", "go.work")
# actions/setup-go's name for the newest release (its README, «Supported version syntax»), which mise does not take.
# shortcut: `oldstable` stays a gap; mise's `sub-0.1:latest` is it, once a run without network can resolve that name.
CHANNELS = {"stable": "latest"}
RESTORE = {
    "marks": ("go.mod",),
    "nested": True,
    "needs": ["go"],
    "error": "go: |go.mod:|error",
    "hosts": (),
    "line": "go mod download",
}
ENV = None
# The go command defaults -p and go test's -parallel to GOMAXPROCS. Older runtimes can count
# the host. Kiri enforces memory for all processes together (dynamic.go reports tests_killed).
WORKERS = ("GOMAXPROCS",)


def used(one: dict) -> bool:
    return runs(one, "go")


def toolchains(record: dict, one: dict) -> list[dict]:
    if not used(one):
        return []
    return nearest_toolchains(record.get("toolchains") or (), posixpath.normpath(one.get("root") or "."), {"go"})
