"""Rust and Cargo in a container run: `rustc`/`cargo`/`rust-std` pins, `rust-toolchain` lookup, and `cargo fetch`."""
from __future__ import annotations

from collections.abc import Sequence
import posixpath
import shlex

from daodan.core.paths import inside

from .base import IN, T, folder, invocations

# https://doc.rust-lang.org/cargo/commands/cargo-run.html
PLANNING = {
    "cargo": "Start: cargo run selects the package and binary before -- and passes arguments after it. "
             "If the built program prints usage, check its documented subcommands for the intended start. "
             "Use only arguments evidenced by the project or Kiri's report.",
    # https://tauri.app/start/prerequisites/ and https://tauri.app/reference/config/
    "tauri": "Start: tauri dev runs beforeDevCommand, waits for devUrl, then builds and opens a window. On "
             "Linux it needs the WebKitGTK development packages and a display. The frontend alone is not the app.",
}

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
MANAGER = "cargo"
EXTRA = {"setup": [STD_SETUP], "files": [RUST_STD]}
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
# Cargo's build jobs and libtest's threads are separate pools. Kiri limits their combined
# memory, including rustc children. callgrind.stopped reports a killed run as tests_killed.
# Cargo's default follows available_parallelism(). Setting CARGO_BUILD_JOBS unconditionally
# would override a lower [build].jobs from the project's own .cargo/config.toml.
WORKER_OVERRIDES = ("CARGO_BUILD_JOBS",)
WORKERS = ("RUST_TEST_THREADS",)


def crates_root(one: dict) -> str | None:
    """Cargo package root for a Cargo module or Tauri desktop app (`src-tauri`), else None."""
    root = posixpath.normpath(one.get("root") or ".")
    if one.get("pilot") == "tauri":
        return posixpath.normpath(posixpath.join(root, "src-tauri"))
    if hits := invocations(one, "cargo"):
        return posixpath.normpath(hits[0].get("root") or root)
    return root if one.get("family") == "cargo" else None


def roots(one: dict) -> list[str]:
    crates = crates_root(one)
    return [crates] if crates is not None else []


def used(one: dict) -> bool:
    return crates_root(one) is not None


def toolchain_at(stated: Sequence[dict], root: str) -> list[dict]:
    """Nearest `rust-toolchain` or `rust-toolchain.toml` declaration covering `root`."""
    found = [
        item for item in stated
        if item.get("tool") == "rust"
        and posixpath.basename(item.get("declared_in") or "") in RUSTUP_FILES
        and inside(root, posixpath.dirname(item["declared_in"]) or ".")
    ]
    found.sort(key=lambda item: (-item["declared_in"].count("/"),
                                 RUSTUP_FILES.index(posixpath.basename(item["declared_in"]))))
    return found[:1]


def toolchains(record: dict, one: dict) -> list[dict]:
    crates = crates_root(one)
    return toolchain_at(record.get("toolchains") or (), crates) if crates is not None else []


def version_lines(one: dict, number: int, own: dict) -> list[str]:
    """Emit `DAODAN-VERSION` probes for `rustc` and `cargo` in `one`'s Cargo root."""
    crates = crates_root(one)
    if crates is None:
        return []
    cwd = folder(crates)
    return [
        f"( cd {cwd} && v=$(rustc -V 2>/dev/null | awk '{{print $2}}')"
        f' && [ -n "$v" ] && printf "DAODAN-VERSION {number} rustc %s\\n" "$v" || true )',
        f"( cd {cwd} && v=$(cargo -V 2>/dev/null | awk '{{print $2}}')"
        f' && [ -n "$v" ] && printf "DAODAN-VERSION {number} cargo %s\\n" "$v" || true )',
    ]


def native_libraries(apps: Sequence[dict]) -> list[str]:
    """A command for each program that opens a window, in which Cargo runs the build scripts of its crates and says the
    libraries they look for (`native_libraries.py`), with the arguments of the program's build where Cargo builds it."""
    found = {}
    for one in apps:
        if one.get("surface") == "desktop" and (crates := crates_root(one)) is not None:
            argv = (one.get("build") or {}).get("argv") or []
            found[shlex.join(["cargo", "check", *(argv[2:] if argv[:2] == ["cargo", "build"] else ())]), crates] = None
    return [f"( cd {folder(crates)} && /usr/bin/python3 -I {IN}/native_libraries.py {command} )" for command, crates in found]
