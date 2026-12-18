"""CMake in a container run: its pin, Conan and vcpkg dependency restores, and out-of-tree project configure."""
from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
import posixpath
import shlex
from types import SimpleNamespace

from .base import PreparationPlan, GITHUB, IN, T, TAR, UNPACK_UV, UV, failure_marker, folder, guarded, restore_log, runs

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
# The registry's release 2026.10.16, its commit. Its ports and scripts are what a manifest without builtin-baseline
# builds (vcpkg's `BuiltinFilesRegistry`: the checkout's `ports`). The versions database stays the newest, which only
# grows: vcpkg reads a baseline's port versions from the checkout's `versions` (`BuiltinGitRegistry::get_port_entry`,
# `src/vcpkg/registries.cpp` of the tool's 2026-10-29), so a baseline newer than the release still resolves.
# shortcut: a port of such a baseline builds with the release's scripts; move the pin with the tool.
VCPKG_REGISTRY = "9eec002df1cd109f8f104cd966a763daf9751489"
VCPKG_NEED = {
    "files": [("https://github.com/microsoft/vcpkg-tool/releases/download/2026-10-29/vcpkg-glibc",
               "8b10d43c1392a2d51622b1e439cb952289dcf56cbb595eb935847e79fe00d303", "vcpkg")],
    "setup": [f"git clone -q --filter=blob:none https://github.com/microsoft/vcpkg {T}/vcpkg"
              f" && git -C {T}/vcpkg checkout -q {VCPKG_REGISTRY} && git -C {T}/vcpkg checkout -q origin/HEAD -- versions"
              f" && cp {IN}/vcpkg {T}/vcpkg/vcpkg && chmod 755 {T}/vcpkg/vcpkg && touch {T}/vcpkg/.vcpkg-root"
              f" && ln -sf {T}/vcpkg/vcpkg {T}/bin/vcpkg"],
    "registries": True,
    "hosts": GITHUB,
    "version": "2026-10-29",
}
CONAN_NEED = {
    "files": [UV],
    "setup": [f"{UNPACK_UV} && uv venv -q --python python3 {T}/conan"
              f" && uv pip install -q --python {T}/conan conan==2.34.0"
              f" && ln -sf {T}/conan/bin/conan {T}/bin/conan"],
    "registries": True,
    "hosts": ("center2.conan.io",),
    "version": "2.34.0",
    "caps": TAR,
}
ENV = None
# cmake --build without -j delegates to the generator, which may count host CPUs.
# Kiri limits memory across compilers. callgrind.stopped reports tests_killed.
WORKERS = ("CMAKE_BUILD_PARALLEL_LEVEL",)


def used(one: dict) -> bool:
    return runs(one, "cmake")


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
    from daodan.core.premap import cmake as premap_cmake

    project_dir = Path(project_dir)
    names = [*(mark for _name, marks, _line in premap_cmake.MANAGERS for mark in marks), premap_cmake.PRESETS]
    held = {posixpath.join(root, name).removeprefix("./") for root in roots for name in names
            if (project_dir / root / name).is_file()}
    read = SimpleNamespace(inventory=SimpleNamespace(
        headers=held, text=lambda rel: (project_dir / rel).read_text(encoding="utf-8", errors="replace"),
    ))
    out: dict[str, dict] = {}
    for root in roots:
        try:
            manager = premap_cmake._manager(read, root)[0]
        except ValueError:
            manager = None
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


def plan(project: Path, planned: dict, **_kwargs) -> PreparationPlan:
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
        "needs": ["cmake", *(item["manager"] for item in managed.values())],
        "lines": [*(item["line"] for item in managed.values()), *configured.values()],
    }


def checks(one: dict) -> list[str]:
    build = one.get("build") or {}
    if build.get("runner") != "cmake":
        return []
    return [f"test ! -f {failure_marker('cmake', _top(build))}"]
