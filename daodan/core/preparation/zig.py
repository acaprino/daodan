"""Zig in a container run: its pin, the environment of its commands and the restore of a project."""
from __future__ import annotations

from pathlib import Path

from .base import IN, STATE, T, guarded, runs

VERSION = "0.16.0"
ARCHIVE = (f"https://ziglang.org/download/{VERSION}/zig-x86_64-linux-{VERSION}.tar.xz",
           "70e49664a74374b48b51e6f3fdfbf437f6395d42509050588bd49abe52ba3d00", "zig.tar.xz")
# Keep extraction under the installer UID so tar can restore modes with the tool phase's limited capabilities.
NEED = {"files": [ARCHIVE], "setup": [f"mkdir -p {T}/zig && tar -xJf {IN}/{ARCHIVE[2]} -C {T}/zig"
                                      " --strip-components=1 --no-same-owner"],
        "version": VERSION}
ENV = f"export PATH={T}/zig:$PATH NO_COLOR=1 ZIG_GLOBAL_CACHE_DIR={STATE}/zig-cache"


def used(one: dict) -> bool:
    return runs(one, "zig")


def restores(project: Path, apps: list[dict]) -> list[str]:
    """`zig build --list-steps` where an app's folder declares packages (`build.zig.zon`): it fetches them into the
    cache the execution, offline, reads."""
    return [guarded("zig", one["root"], f"{ENV}; zig build --list-steps")
            for one in apps
            if one.get("family") == "zig" and (project / (one["root"] or ".") / "build.zig.zon").is_file()]
