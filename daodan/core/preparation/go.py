"""Go in a container run: its pin, `go.mod` / `go.work` minimum rules, and `go mod download` restores."""
from __future__ import annotations

from .base import IN, T, runs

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
# The go command defaults -p and go test's -parallel to GOMAXPROCS. Older runtimes can count
# the host. Kiri enforces memory for all processes together (dynamic.go reports tests_killed).
WORKERS = ("GOMAXPROCS",)


def used(one: dict) -> bool:
    return runs(one, "go")


def toolchains(record: dict, one: dict) -> list[dict]:
    return [item for item in record.get("toolchains") or () if item.get("tool") == "go"] if used(one) else []
