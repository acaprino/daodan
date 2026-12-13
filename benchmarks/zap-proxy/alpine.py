"""Alpine user space for the Modal-only compatibility run. The live Kiri root stays untouched."""
import hashlib
import os
import shutil
import subprocess
from pathlib import Path

from daodan.core import container, kiri_linux

import scanner

PACKAGES = ["openjdk17-jre", "python3", "bash", "iproute2", "util-linux"]


def prepare():
    root = scanner.ALPINE
    assert root and os.environ.get("Z1_RUNTIME") == "vm" and container.architecture() == "x64"
    url, digest = container.ALPINE["x64"]
    home = container.engine_home()
    base = home / Path(url).name
    with base.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == digest
    root.mkdir()
    root.chmod(0o755)
    kiri_linux._extract_alpine(base, root, home / "bin")
    kiri_linux._sync_resolv_conf(root)
    (root / "etc/wsl.conf").write_text(container.WSL_CONF)
    prefix = ["unshare", "--mount", "--fork", f"--root={root}"]

    def run(*args):
        return subprocess.check_output([*prefix, *args], cwd="/", timeout=300, env=kiri_linux.CLEAN_ENV,
                                       text=True, stderr=subprocess.DEVNULL)

    run(*container.INSTALL_PASTA)
    missing = [tool for tool in ("java", "python3", "bash", "setpriv", "ss")
               if not run("/bin/sh", "-c", 'command -v "$1" || true', "check", tool).strip()]
    # apk uses the signed repositories and trust store bundled in the pinned Alpine base.
    run("/sbin/apk", "add", "--no-cache", *PACKAGES)
    packages = run("/sbin/apk", "list", "--installed", *PACKAGES, "passt").splitlines()
    (root / "opt/probe").mkdir(parents=True)
    (root / "opt/probe").chmod(0o755)
    for name in ("scanner.py", "modal_probe.py"):
        shutil.copy(Path(__file__).with_name(name), root / "opt/probe" / name)
    for name in ("root", "run", "mnt", "var/tmp"):
        (root / name).chmod(0)
    return {"base": Path(url).name, "sha256": digest, "missing_before": missing,
            "packages": sorted(line.split()[0] for line in packages if line)}
