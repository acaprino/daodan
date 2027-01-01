"""Go in a container run: its pin, `go.mod` / `go.work` minimum rules, and `go mod download` restores."""
from __future__ import annotations

from collections.abc import Sequence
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
PROJECT_FILES = {"golang": MINIMUMS}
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


# https://pkg.go.dev/cmd/go#hdr-List_packages_or_modules, the fields of `#cgo pkg-config:` and `#cgo LDFLAGS:`
CGO = '{{range .CgoPkgConfig}}{{println (print . ".pc")}}{{end}}{{range .CgoLDFLAGS}}{{println .}}{{end}}'


def native_libraries(apps: Sequence[dict]) -> list[tuple[str, list[str]]]:
    """For each folder with a program that opens a window, the command in which Go says the C libraries of its packages and
    of those they need (`native_libraries.py`), with the tags of the program's build, or of its start where it has none."""
    found = {}
    for one in apps:
        if used(one) and one.get("surface") == "desktop":
            words = (one.get("build") or one).get("argv") or []
            tags = next((words[at:at + 2 - ("=" in word)] for at, word in enumerate(words)
                         if word.partition("=")[0] in ("-tags", "--tags")), [])
            found[one["root"], *tags] = ["go", "list", "-e", "-deps", *tags, "-f", CGO, "./..."]
    return [(root, command) for (root, *_), command in found.items()]
