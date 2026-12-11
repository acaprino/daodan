"""Virtual X11 displays for native apps and webview pilots. Xvfb uses one fixed-size framebuffer and shares
the container's CPU affinity and memory limit. The runner reports cgroup OOM kills through module_runtime.
"""
from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from .base import OUT, folder

NEED = None
ENV = None
ARCHIVES = ("http://archive.ubuntu.com", "http://security.ubuntu.com", "http://ports.ubuntu.com")
PRIVATE_SCREEN = "xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp'"
SCREEN = {
    "packages": {
        "electron": ("libgtk-3-0t64", "libnss3", "libgbm1", "libasound2t64"),
        "tauri": (
            "libwebkit2gtk-4.1-dev", "build-essential", "curl", "wget", "file", "libxdo-dev",
            "libssl-dev", "libayatana-appindicator3-dev", "librsvg2-dev",
        ),
    },
    "display": ":99",
}


def used(one: dict) -> bool:
    return one.get("surface") == "desktop" or one.get("pilot") in SCREEN["packages"]


def plan(project: Path, planned: dict, **_kwargs) -> dict:
    """Open Ubuntu package archives, retain root for `apt-get` in preparation, and set Electron's proxy flag."""
    piloted = [one for one in planned.get("apps") or () if used(one)]
    if not piloted:
        return {}
    env = {"ELECTRON_GET_USE_PROXY": "1"} if any(one.get("pilot") == "electron" for one in piloted) else {}
    return {"hosts": ARCHIVES, "keep_root": True, **({"env": env} if env else {})}


def after_prepare(apps: Sequence[dict]) -> list[str]:
    """Install `xvfb`, toolkit system packages, and Electron's binary after package restores finish."""
    piloted = [one for one in apps if used(one)]
    if not piloted:
        return []
    apt = 'apt-get -o Acquire::http::Proxy="$HTTP_PROXY" -o Acquire::Languages=none'
    pkgs = " ".join(dict.fromkeys([
        "xvfb",
        *(("xauth", "python3-xlib") if any(one.get("surface") == "desktop" for one in piloted) else ()),
        *(("python3-tk", "python-is-python3", "libgl1", "libegl1", "libxkbcommon-x11-0", "libxcb-cursor0",
           "libxcb-icccm4", "libxcb-keysyms1", "libxcb-shape0", "libxcb-xinerama0")
          if any(one.get("surface") == "desktop" and one.get("family") == "python" for one in piloted) else ()),
        *(name for one in piloted for name in SCREEN["packages"].get(one.get("pilot"), ())),
    ]))
    lines = [
        f"{{ export DEBIAN_FRONTEND=noninteractive && {apt} -qq update && {apt} -q install -y --no-install-recommends"
        f" {pkgs} ; }} >&2"
        " || echo 'DAODAN-MISSING xvfb@ubuntu the X server or its libraries did not install (prepare.log)' >&2"
    ]
    find = "node -p \"require.resolve('electron/install.js', { paths: [process.cwd()] })\""
    return lines + [
        f"( cd {folder(one['root'])} && node \"$({find})\" ) >&2"
        " || echo 'DAODAN-MISSING electron@project its binary did not install (prepare.log)' >&2"
        for one in piloted if one.get("pilot") == "electron"
    ]


def execute_lines(apps: Sequence[dict]) -> list[str]:
    """Launch `Xvfb` on `:99` and wait for its X11 socket before starting piloted GUI apps."""
    if not any(one.get("pilot") in SCREEN["packages"] for one in apps):
        return []
    display = SCREEN["display"]
    return [
        f"Xvfb {display} -screen 0 1280x800x24 -nolisten tcp > {OUT}/xvfb.log 2>&1 &",
        f"export DISPLAY={display}",
        f"for i in $(seq 50); do [ -e /tmp/.X11-unix/X{display[1:]} ] && break; sleep 0.1; done",
    ]
