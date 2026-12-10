"""Rust and Cargo in a container run: `rustc`/`cargo`/`rust-std` pins, `rust-toolchain` lookup, and `cargo fetch`."""
from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
import posixpath

from daodan.core import preparation

from .base import IN, T, failure_marker, restore_manager_folders, runs

VERSION = "1.99.1"
ARCHIVES = [
    ("https://static.rust-lang.org/dist/2026-10-15/rustc-1.99.1-x86_64-unknown-linux-gnu.tar.xz",
     "2ff05ff9c08a90861e7f6e4065b40a8b87463b4576186fd613871c3e37f2091f", "rustc.tar.xz"),
    ("https://static.rust-lang.org/dist/2026-10-15/cargo-1.99.1-x86_64-unknown-linux-gnu.tar.xz",
     "53f3521949404d595efb06a55c12c5658d4ed1c75566f33d3d514eaebe70bd8a", "cargo.tar.xz"),
]
RUST_STD = (
    "https://static.rust-lang.org/dist/2026-10-15/rust-std-1.99.1-x86_64-unknown-linux-gnu.tar.xz",
    "109b074225bf5b9ea3820890876bfdf4ed161adbfaf94b2b4b5984c85ee5d958",
    "rust-std.tar.xz",
)
STD_SETUP = (
    f"{{ mkdir -p {T}/x && tar -xJf {IN}/rust-std.tar.xz -C {T}/x"
    f" && cp -R {T}/x/rust-std-*/rust-std-*/. {T}/rust/ && rm -rf {T}/x"
    f" ; }} >&2 || echo 'DAODAN-MISSING rust-std@{VERSION}' >&2"
)
RUSTUP_FILES = ("rust-toolchain", "rust-toolchain.toml")
NEED = {
    "files": ARCHIVES,
    "setup": [f"for c in rustc cargo; do mkdir -p {T}/x && tar -xJf {IN}/$c.tar.xz -C {T}/x"
              f" && cp -R {T}/x/$c-*/$c/. {T}/rust/ && rm -rf {T}/x; done"],
    "version": VERSION,
}
RESTORE = {
    "marks": ("Cargo.toml",),
    "locks": ("Cargo.lock",),
    "default": True,
    "needs": ["rust"],
    "error": "^error|^Caused by|^  ",
    "hosts": (),
    "line": "if [ -f Cargo.lock ]; then cargo fetch --locked; else cargo fetch; fi",
}
ENV = None


def _inside(rel: str, folder: str) -> bool:
    return folder == "." or rel == folder or rel.startswith(folder + "/")


def crates_root(one: dict) -> str | None:
    """Cargo package root for a Cargo module or Tauri desktop app (`src-tauri`), else None."""
    root = posixpath.normpath(one.get("root") or ".")
    if one.get("pilot") == "tauri":
        return posixpath.normpath(posixpath.join(root, "src-tauri"))
    return root if runs(one, "cargo") else None


def used(one: dict) -> bool:
    return crates_root(one) is not None


def toolchain_at(stated: Sequence[dict], root: str) -> list[dict]:
    """Nearest `rust-toolchain` or `rust-toolchain.toml` declaration covering `root`."""
    found = [
        item for item in stated
        if item.get("tool") == "rust"
        and posixpath.basename(item.get("declared_in") or "") in RUSTUP_FILES
        and _inside(root, posixpath.dirname(item["declared_in"]) or ".")
    ]
    found.sort(key=lambda item: (-item["declared_in"].count("/"),
                                 RUSTUP_FILES.index(posixpath.basename(item["declared_in"]))))
    return found[:1]


def toolchains(record: dict, one: dict) -> list[dict]:
    crates = crates_root(one)
    return toolchain_at(record.get("toolchains") or (), crates) if crates is not None else []


def plan(project: Path, planned: dict) -> dict:
    entries = [(crates, "verify" in one)
               for one in planned.get("apps") or ()
               if (crates := crates_root(one)) is not None]
    if not entries:
        return {}
    mised = "rust" in preparation.mised_tools(planned.get("toolchains") or ())
    return {
        "needs": [] if mised else ["rust"],
        "setup": [] if mised else [STD_SETUP],
        "files": [] if mised else [RUST_STD],
        "lines": restore_manager_folders(preparation.restore, "cargo", entries),
        "hosts": RESTORE["hosts"],
    }


def checks(one: dict) -> list[str]:
    crates = crates_root(one)
    return [f"test ! -f {failure_marker('cargo', crates)}"] if crates is not None else []
