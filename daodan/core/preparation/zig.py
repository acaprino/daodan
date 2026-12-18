"""Zig in a container run: its pin, the environment of its commands and the restore of a project."""
from __future__ import annotations

from pathlib import Path
import posixpath

from .base import IN, STATE, T, failure_marker, guarded, invocations, runs

# Guidance for the experimental planner, keyed by Stack Analyzer technology ID.
PLANNING = {
    # https://ziglang.org/learn/build-system/
    "zig": "zig build runs the default install step. run and test exist only where build.zig defines those "
           "steps. zig build --help lists them.",
}

VERSION = "0.16.0"
ARCHIVE = (f"https://ziglang.org/download/{VERSION}/zig-x86_64-linux-{VERSION}.tar.xz",
           "70e49664a74374b48b51e6f3fdfbf437f6395d42509050588bd49abe52ba3d00", "zig.tar.xz")
# Keep extraction under the installer UID so tar can restore modes with the tool phase's limited capabilities.
NEED = {"files": [ARCHIVE], "setup": [f"mkdir -p {T}/zig && tar -xJf {IN}/{ARCHIVE[2]} -C {T}/zig"
                                      " --strip-components=1 --no-same-owner"],
        "version": VERSION}
ENV = f"export PATH={T}/zig:$PATH NO_COLOR=1 ZIG_GLOBAL_CACHE_DIR={STATE}/zig-cache"
# `zig build` sizes its parallelism by the CPUs of its affinity (`std.Thread.getCpuCount`, `sched_getaffinity`), so the
# runner's pin (`DAODAN_CPUS`, `taskset`) reaches it and Daodan passes no `-j`. Its memory option, `--maxrss`, is the
# machine's memory where none is given (`process.totalSystemMemory`, `sysinfo`, in `lib/compiler/build_runner.zig` of
# 0.16.0), and only schedules the steps a build declares with a `max_rss`. A process the kernel kills for memory is the
# runner's `memory_limit_reached`.
# shortcut: Daodan passes no `--maxrss`, so such steps run side by side by the machine's memory; pass the shape's
# memory once a measured project has one killed for memory.


def _roots(one: dict) -> list[str]:
    found = [posixpath.normpath(run.get("root") or one.get("root") or ".") for run in invocations(one, "zig")]
    if not found and one.get("family") == "zig":
        found.append(posixpath.normpath(one.get("root") or "."))
    return list(dict.fromkeys(found))


def used(one: dict) -> bool:
    return runs(one, "zig")


def restores(project: Path, apps: list[dict]) -> list[str]:
    """`zig build --list-steps` where an app's folder declares packages (`build.zig.zon`): it fetches them into the
    cache the execution, offline, reads."""
    scoped_roots = {root for one in apps if "verify" in one for root in _roots(one)}
    lines: dict[str, str] = {}
    for one in apps:
        for root in _roots(one):
            if root not in lines and (project / root / "build.zig.zon").is_file():
                lines[root] = guarded("zig", root, f"{ENV}; zig build --list-steps", scoped=root in scoped_roots)
    return list(lines.values())


def checks(one: dict) -> list[str]:
    return [f"test ! -f {failure_marker('zig', root)}" for root in _roots(one)]
