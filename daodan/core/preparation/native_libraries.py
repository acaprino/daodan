"""The system libraries that a program with a window is compiled with and the image lacks, as its own build tool names
them before the build. This file is a program: the preparation runs it in the container, after the restores, with the
image's Python and the tool's command, in the folder of the program.

    python3 -I native_libraries.py go list -e -deps -f <the two fields below> ./...
    python3 -I native_libraries.py cargo check <the arguments of the program's build>

- The go command reads the `#cgo` lines of every package the program needs: the modules that they ask pkg-config for
  (`CgoPkgConfig`) and the libraries that they give the linker (`CgoLDFLAGS`, `-lmpv`). It compiles nothing.
- Cargo runs the build scripts of the program's crates. It says the libraries they link (`linked_libs` of each
  `build-script-executed` message, https://doc.rust-lang.org/cargo/reference/external-tools.html), and
  `pkgconfig.WRAPPER` records the modules they asked for in vain. The compiler answers Cargo at once, without work, for a
  crate that no build script or procedural macro needs (`SKIP`): it is what rust-analyzer does for the same reason
  (`crates/rust-analyzer/src/bin/rustc_wrapper.rs`). The rest compiles in a folder that goes away.

It prints, one a line, the files that `libraries.lines` finds a package for: `libmpv.so`, `alsa.pc`. The compiler and
pkg-config say what is there already.

**Example.** The shop's till plays a sound when a sale ends. Its crate `alsa-sys` asks pkg-config for `alsa`, and the
image has no `alsa.pc`: this program prints `alsa.pc`, and the preparation installs `libasound2-dev` before the build.

Evaluated and not used: the compiler's error in the build's log, which has the header's path and no fixed form; `links` of
a crate, a word of its author's (`dbus` for `libdbus-1`); the build itself as the first try, which spends its minutes
before it says what it lacks.

shortcut: a crate that names its library only in its source (`#[link(name = "xdo")]`), and a build script that runs only
after one that failed, are not read. The build's own error names what they lack.

CPUs and memory: the go command and Cargo have the shape of the preparation (`GOMAXPROCS`; Cargo counts the CPUs it is
given). A check killed for memory or past `LIMIT` names less, and the build then says what it lacked.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

USER = "65532"  # `container.NOBODY`
PKG_CONFIG = "/usr/bin/pkg-config"  # the image's own (`pkgconfig.IMAGE_PKG_CONFIG`)
LIMIT = 900  # the seconds the tool has, a build's own (`dynamic.runner.BUILD`)
SKIP = """#!/bin/sh
[ -n "${CARGO_CFG_TARGET_ARCH:-}" ] || for word in "$@"; do
  case $word in --emit=*link*) ;; --emit=*metadata*) exit 0 ;; esac
done
exec "$@"
"""


def run(argv, **options) -> subprocess.CompletedProcess:
    return subprocess.run(["timeout", "-k", "30", str(LIMIT), *argv], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          text=True, errors="replace", **options)


def crates(argv: list[str]) -> list[str]:
    """What the build scripts of the program's crates link and, where one failed, what they asked pkg-config for in vain:
    a crate whose script passed without a module has another way to its library. They are the project's code, so they run
    without root's rights, in a folder of their own."""
    with tempfile.TemporaryDirectory(prefix="daodan-crates-") as folder:
        room = Path(folder)
        wrapper, missing = room / "rustc", room / "missing"
        wrapper.write_text(SKIP, encoding="utf-8")
        wrapper.chmod(0o755)
        drop = []
        if os.geteuid() == 0:
            os.chown(room, int(USER), int(USER))
            drop = ["setpriv", f"--reuid={USER}", f"--regid={USER}", "--clear-groups", "--no-new-privs"]
        done = run([*drop, *argv, "--offline", "--keep-going", "--message-format=json"], env={
            **os.environ, "CARGO_TARGET_DIR": str(room / "target"), "TMPDIR": folder, "RUSTC_WRAPPER": str(wrapper),
            "DAODAN_PKG_CONFIG_MISSING": str(missing)})
        asked = missing.read_text(encoding="utf-8", errors="replace").split() if done.returncode and missing.is_file() else []
    linked = [library for line in done.stdout.splitlines() if line.startswith("{")
              for said in [json.loads(line)] if said.get("reason") == "build-script-executed"
              for library in said["linked_libs"]]
    kinds = [library.rpartition("=") for library in linked]  # `asound`, `dylib=asound`, `static=skia`
    return [*(f"{module}.pc" for module in asked), *(f"-l{name}" for kind, _, name in kinds if kind in ("", "dylib"))]


def lacks(word: str) -> str | None:
    """The file that the image lacks for `word`, a word of the linker (`-lmpv`) or a module's file (`alsa.pc`); None for
    another word, and where the image has it."""
    if word.startswith("-l"):
        files = [f"lib{word[2:]}{kind}" for kind in (".so", ".a")]  # glibc's `-ldl` is a static library alone
        return files[0] if all(run(["gcc", f"-print-file-name={file}"]).stdout.strip() == file for file in files) else None
    if word.endswith(".pc"):
        return word if run([PKG_CONFIG, "--exists", word.removesuffix(".pc")]).returncode else None
    return None


def main(argv: list[str]) -> int:
    if argv[0] == "cargo":
        words = crates(argv)
    else:
        done = run(argv)
        if done.returncode:
            return done.returncode
        words = done.stdout.split()
    for word in dict.fromkeys(words):
        if name := lacks(word):
            print(name)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
