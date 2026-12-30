"""CMake in a container run: its pin, Conan and vcpkg dependency restores, and out-of-tree project configure."""
from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
import posixpath
import shlex
from types import SimpleNamespace

from . import display
from .base import PreparationPlan, IN, T, TAR, failure_marker, folder, guarded, restore_log, runs

# Guidance for the experimental planner, keyed by Stack Analyzer technology ID.
PLANNING = {
    # https://cmake.org/cmake/help/latest/manual/ctest.1.html and https://cmake.org/cmake/help/latest/module/CTest.html
    "cmake": "Tests: ctest --test-dir <build> runs after the build and finds tests only where the project "
             "enables them, often behind BUILD_TESTING or an option of its own. Prefer a declared preset.",
}

VERSION = "3.28.3"
CMAKE = (
    VERSION,
    f"https://github.com/Kitware/CMake/releases/download/v{VERSION}/cmake-{VERSION}-linux-x86_64.tar.gz",
    "804d231460ab3c8b556a42d2660af4ac7a0e21c98a7f8ee3318a74b4a9a187a6",
)
NEED = {
    "files": [(CMAKE[1], CMAKE[2], "cmake.tar.gz")],
    "setup": [f"tar -xzf {IN}/cmake.tar.gz -C {T} && mv {T}/cmake-{VERSION}-linux-x86_64 {T}/cmake"],
    "version": VERSION,
    "caps": TAR,
}
PROJECT_MANAGERS = frozenset({"conan", "vcpkg"})
# The names of `premap.cmake`, which imports this package.
PROJECT_FILES = {"cmake": "CMakePresets.json", None: ("vcpkg.json", "conanfile.txt", "conanfile.py", "conan.lock")}
ENV = None
# CMake 4 refuses a project whose `cmake_minimum_required` is below 3.5. Its own remedy for who runs such a project,
# which other projects and older versions do not feel (`preparation.ENV`):
# https://cmake.org/cmake/help/latest/envvar/CMAKE_POLICY_VERSION_MINIMUM.html
POLICY = {"CMAKE_POLICY_VERSION_MINIMUM": "3.5"}
# The command whose version is the oldest CMake a project takes, not the one it asks for: a newer CMake keeps the
# policies of that version (https://cmake.org/cmake/help/latest/command/cmake_minimum_required.html). CMake 3.10, which
# many a project names, has no `cmake -S -B` (3.13).
MINIMUM = "cmake_minimum_required"
# cmake --build without -j delegates to the generator, which may count host CPUs.
# Kiri limits memory across compilers. callgrind.stopped reports tests_killed.
WORKERS = ("CMAKE_BUILD_PARALLEL_LEVEL",)


def oldest(item: dict) -> bool:
    """Whether a stated toolchain is the oldest CMake a project takes, and no request."""
    return item.get("tool") == "cmake" and str(item.get("declared_in") or "").endswith(f"#{MINIMUM}")


def used(one: dict) -> bool:
    return runs(one, "cmake")


def command_argv(entry: dict) -> list[str] | None:
    """A program with a window starts installed (`display.installed`), where the configure's prefix says."""
    build = entry.get("build") or {}
    if entry.get("runner") == build.get("runner") == "cmake" and (into := _build_dir(build)):
        return display.installed(entry, ["cmake", "--install", into])
    return None


def _top(build: dict) -> str:
    return posixpath.normpath(posixpath.dirname((build.get("declared_in") or "").partition("#")[0]) or ".")


def _build_dir(build: dict) -> str:
    argv = build.get("argv") or ()
    return next((argv[at + 1] for at, word in enumerate(argv[:-1]) if word == "--build"), argv[-1] if argv else "")


def managed_restores(
    project_dir: Path,
    roots: Sequence[str],
    consumer: str = "Release",
    *,
    scoped_roots: set[str] | frozenset[str] = frozenset(),
) -> dict[str, dict]:
    """Per configure root declaring vcpkg or Conan, return `{manager, line, init}` installing its dependencies."""
    from daodan.core import confinement, source_files
    from daodan.core.premap import cmake as premap_cmake

    project_root = Path(project_dir).resolve()
    names = [*(mark for _name, marks, _line in premap_cmake.MANAGERS for mark in marks), premap_cmake.PRESETS]
    held: set[str] = set()
    for root in roots:
        for name in names:
            rel = posixpath.join(root, name).removeprefix("./")
            try:
                path = confinement.safe_subpath(project_root, rel)
            except confinement.ConfinementError:
                continue
            if path.is_file():
                held.add(rel)

    def _read(rel: str) -> str:
        try:
            path = confinement.safe_subpath(project_root, rel)
            loaded = confinement.read_source(project_root, path, source_files.MAX_PARSE_BYTES)
        except (OSError, confinement.ConfinementError):
            return ""
        return loaded[1].decode("utf-8", errors="replace") if loaded is not None else ""

    read = SimpleNamespace(inventory=SimpleNamespace(headers=held, text=_read))
    out: dict[str, dict] = {}
    for root in roots:
        manager = premap_cmake._manager(read, root)[0]
        if manager is None:
            continue
        name, _marks, script = manager
        script = premap_cmake.conan(consumer) if name == "conan" else script
        key = premap_cmake._key(root)
        cache = f"{premap_cmake.PREP}/{key}"
        install = shlex.join(["sh", "-c", script, "prepare", key])
        target_log = restore_log()
        mark = f"touch {failure_marker('cmake', root)}; " if root in scoped_roots else ""
        line = (f"( cd {folder(root)} && mkdir -p {shlex.quote(cache)} && {install} )"
                f" > {target_log} 2>&1 || {{ {mark}printf 'DAODAN-RESTORE-FAILED {name} %s\\n' {shlex.quote(root)};"
                f" {{ grep -Ei '^error|error:' {target_log} || tail -n 30 {target_log}; }} | head -n 30;"
                " echo DAODAN-RESTORE-END; } >&2")
        out[root] = {"manager": name, "line": line, "init": f"{cache}/init.cmake"}
    return out


def debug_configure(build: str, restore: dict | None) -> str:
    """Only the container can tell whether the install produced an initial cache."""
    args = f"-S . -B {shlex.quote(build)} -DCMAKE_BUILD_TYPE=Debug"
    if restore is None:
        return f"cmake {args}"
    return (f'i={shlex.quote(restore["init"])} && if [ -f "$i" ]; then set -- -C "$i"; else set --; fi'
            f' && cmake "$@" {args}')


def plan(project: Path, planned: dict, *, mised=(), **_kwargs) -> PreparationPlan:
    """Configure each CMake root in preparation (with vcpkg or Conan when declared) while registries are open."""
    apps = [one for one in planned.get("apps") or () if used(one)]
    if not apps:
        return {}
    builds = [one for one in apps if (one.get("build") or {}).get("runner") == "cmake"]
    tops = list(dict.fromkeys(_top(one["build"]) for one in builds))
    scoped_tops = {_top(one["build"]) for one in builds if "verify" in one}
    managed = managed_restores(project, tops, "Debug", scoped_roots=scoped_tops) if tops else {}
    configured: dict[str, str] = {}
    for one in builds:
        build = one["build"]
        top = _top(build)
        bdir = _build_dir(build)
        if not bdir:
            continue
        command = debug_configure(bdir, managed.get(top))
        configured.setdefault(top, guarded("cmake", top, command, scoped=top in scoped_tops))
    return {
        "needs": [] if "cmake" in mised else ["cmake"],
        "project_tools": sorted({item["manager"] for item in managed.values()}),
        "lines": [*(item["line"] for item in managed.values()), *configured.values()],
    }


def checks(one: dict) -> list[str]:
    build = one.get("build") or {}
    if build.get("runner") != "cmake":
        return []
    return [f"test ! -f {failure_marker('cmake', _top(build))}"]
