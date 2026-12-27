"""The system libraries that a program with a window is compiled with and the image lacks, as its own build tool names
them before the build, and the installation of their packages. This file is a program: the preparation runs it in the
container as root, after the restores, with the image's Python.

    python3 -Iu native_libraries.py <the copy of the project> <folder of the tables> <questions, a JSON list of
                                    [folder, command]>

- `go list -e -deps -f <the two fields below> ./...`: the go command reads the `#cgo` lines of every package the program
  needs, the modules that they ask pkg-config for (`CgoPkgConfig`) and the libraries that they give the linker
  (`CgoLDFLAGS`, `-lmpv`). It compiles nothing.
- `cargo check <the options of the program's build>`: Cargo runs the build scripts of the program's crates. It says the
  libraries they link (`linked_libs` of each `build-script-executed` message,
  https://doc.rust-lang.org/cargo/reference/external-tools.html), and `pkgconfig.WRAPPER` records the modules they asked
  for in vain. The compiler answers Cargo at once, without work, for a crate that no build script or procedural macro
  needs (`SKIP`): it is what rust-analyzer does for the same reason (`crates/rust-analyzer/src/bin/rustc_wrapper.rs`).
  The rest compiles in a folder that all the questions share and that goes away.

The compiler and pkg-config say what is there already, and the tables that `libraries.py` builds from Ubuntu's indexes
give the package of each other name. A build script stops at the first module it lacks, so a question that failed is
asked again after an installation. A name in more than one package is a choice Daodan does not make.

**Example.** The shop's till plays a sound when a sale ends. Its crate `alsa-sys` asks pkg-config for `alsa`, and the
image has no `alsa.pc`: this program installs `libasound2-dev`, and the build that follows finds it.

Evaluated and not used: the compiler's error in the build's log, which has the header's path and no fixed form; `links` of
a crate, a word of its author's (`dbus` for `libdbus-1`); the build itself as the first try, which spends its minutes
before it says what it lacks; rust-analyzer's own wrapper, which step 5 runs (`indexers/rust.py`), 44 MB that a start
would have to download for one condition.

shortcut: a crate that names its library only in its source (`#[link(name = "xdo")]`) is not read. The build's own error
names what it lacks.

The build scripts are the project's code, so they run as `USER`, without root's rights. They may write beside their
sources: the copy is `USER`'s for the question, then its owner's again. The sources of the crates stay root's, and `USER`
may read them: Cargo unpacks a file with the permissions of its package (the `lib.rs` of `fnv` 1.0.7 is `rw-r-----`).

CPUs and memory: the go command and Cargo have the shape of the preparation (`GOMAXPROCS`; Cargo counts the CPUs it is
given). A question killed for memory, or past the `LIMIT` of them all, names less, and the build then says what it lacked.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

USER = "65532"  # `container.NOBODY`
PKG_CONFIG = "/usr/bin/pkg-config"  # the image's own (`pkgconfig.IMAGE_PKG_CONFIG`)
TABLES = ("system-libraries.tsv", "system-pkgconfig.tsv")
LIMIT = 900  # the seconds all the questions have, those of one build (`dynamic.runner.BUILD`)
ROUNDS = 20  # each one but the last installs at least one package more
SKIP = """#!/bin/sh
[ -n "${CARGO_CFG_TARGET_ARCH:-}" ] || for word in "$@"; do
  case $word in --emit=*link*) ;; --emit=*metadata*) exit 0 ;; esac
done
exec "$@"
"""


def run(argv, **options) -> subprocess.CompletedProcess:
    return subprocess.run(argv, stdin=subprocess.DEVNULL, text=True, errors="replace", **options)


def install(*packages: str) -> bool:
    return run(["apt-get", "-o", "Acquire::Languages=none", "-q", "install", "-y", "--no-install-recommends", "--no-remove",
                *packages], env={**os.environ, "DEBIAN_FRONTEND": "noninteractive"}).returncode == 0


def go(argv: list[str], cwd: Path, left: int) -> tuple[bool, list[str]]:
    """Whether the go command answered, and what it said."""
    done = run(["timeout", "-k", "30", str(left), *argv], cwd=cwd, stdout=subprocess.PIPE)
    return done.returncode == 0, done.stdout.split()


def cargo(argv: list[str], cwd: Path, left: int, copy: str, room: Path) -> tuple[bool, list[str]]:
    """Whether the build scripts passed, and the words for what they link and, where one failed, for the modules they
    asked for in vain: a crate whose script passed without a module has another way to its library."""
    missing, owner = room / "own/missing", os.stat(copy)
    missing.unlink(missing_ok=True)
    run(["chmod", "-R", "o+rX", str(Path(os.environ["CARGO_HOME"], "registry/src"))])
    run(["chown", "-Rh", f"{USER}:{USER}", copy])
    try:  # `timeout` is `USER`'s as well: root has no right here to stop another user's process
        done = run(["setpriv", f"--reuid={USER}", f"--regid={USER}", "--clear-groups", "--no-new-privs",
                    "timeout", "-k", "30", str(left), *argv, "--keep-going", "--message-format=json-render-diagnostics"],
                   cwd=cwd, stdout=subprocess.PIPE, env={
                       **os.environ, "CARGO_NET_OFFLINE": "true", "CARGO_TARGET_DIR": str(room / "own/target"),
                       "TMPDIR": str(room / "own"), "RUSTC_WRAPPER": str(room / "rustc"),
                       "DAODAN_PKG_CONFIG_MISSING": str(missing)})
    finally:
        run(["chown", "-Rh", f"{owner.st_uid}:{owner.st_gid}", copy])
    asked = missing.read_text(encoding="utf-8", errors="replace").split() if done.returncode and missing.is_file() else []
    linked = [library.rpartition("=") for line in done.stdout.splitlines() if line.startswith("{")
              for said in [json.loads(line)] if said.get("reason") == "build-script-executed"
              for library in said["linked_libs"]]  # `asound`, `dylib=asound`, `static=skia`
    return done.returncode == 0, [*(f"{module}.pc" for module in asked),
                                  *(f"-l{name}" for kind, _, name in linked if kind in ("", "dylib"))]


def lacks(word: str) -> str | None:
    """The file that the image lacks for `word`, a word of the linker (`-lmpv`) or a module's file (`alsa.pc`); None for
    another word, and where the image has it."""
    if word.startswith("-l"):
        files = [f"lib{word[2:]}{kind}" for kind in (".so", ".a")]  # glibc's `-ldl` is a static library alone
        found = [run(["gcc", f"-print-file-name={file}"], stdout=subprocess.PIPE).stdout.strip() for file in files]
        return files[0] if found == files else None
    if word.endswith(".pc"):
        return word if run([PKG_CONFIG, "--exists", word.removesuffix(".pc")]).returncode else None
    return None


def main(copy: str, tables: str, questions: list[tuple[str, list[str]]]) -> None:
    owners = {name: packages.split() for table in TABLES
              for line in Path(tables, table).read_text(encoding="utf-8").splitlines() if not line.startswith("#")
              for name, _, packages in [line.partition("\t")]}
    end, tried = time.monotonic() + LIMIT, set()
    with tempfile.TemporaryDirectory(prefix="daodan-native-", ignore_cleanup_errors=True) as folder:
        room = Path(folder)
        room.chmod(0o755)
        (room / "rustc").write_text(SKIP, encoding="utf-8")
        (room / "rustc").chmod(0o755)
        (room / "own").mkdir()
        (room / "own").chmod(0o777)
        for _ in range(ROUNDS):
            lacking, failed = {}, []
            for root, argv in questions:
                left, cwd = max(1, int(end - time.monotonic())), Path(copy, root)
                passed, words = cargo(argv, cwd, left, copy, room) if argv[0] == "cargo" else go(argv, cwd, left)
                lacking.update((file, owners.get(file, [])) for word in dict.fromkeys(words) if (file := lacks(word)))
                failed += [] if passed else [(root, argv)]
            for file, packages in lacking.items():
                if len(packages) != 1:
                    print(f"DAODAN-LIBRARIES {file} is in {'more than one package: ' + ' '.join(packages) if packages else 'no package'}")
            fresh = list(dict.fromkeys(packages[0] for packages in lacking.values()
                                       if len(packages) == 1 and packages[0] not in tried))
            if not fresh:
                break
            tried.update(fresh)
            print("DAODAN-LIBRARIES install", *fresh)
            if not install(*fresh):  # one that cannot be installed beside another keeps none of them out
                for package in fresh:
                    if not install(package):
                        print(f"DAODAN-MISSING {package}@ubuntu the program is compiled with it, and it did not install (prepare.log)")
            questions = failed
            if not questions or time.monotonic() > end:
                break


if __name__ == "__main__":
    main(*sys.argv[1:3], json.loads(sys.argv[3]))
