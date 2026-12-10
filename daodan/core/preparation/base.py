"""What the preparation of every technology shares: where a container run keeps its things, the JDK and uv the
tools come with, and the shape of a restore line.

A technology with a file of its own here (`TECHNOLOGIES` in the package) names in it, and only there, its pinned
tool (`NEED`, its row of `NEEDS`), the environment of its commands in the execution (`ENV`, where it has one), which
planned apps are its own (`used`) and the lines that restore them in the preparation (`restores`).
"""
from __future__ import annotations

import hashlib
import posixpath
import shlex

STATE = "/daodan/state"
IN, T = f"{STATE}/in", f"{STATE}/tools"
HOME = f"{STATE}/home"  # `ENV["HOME"]`
# Temurin's JDK 17 (17.0.21+9), the release asset and the sha256 Adoptium publishes for it: the JDK of scip-java
# and of the pre-map's JVM build tools.
TEMURIN = ("https://github.com/adoptium/temurin17-binaries/releases/download/jdk-17.0.21%2B9/"
           "OpenJDK17U-jdk_x64_linux_hotspot_17.0.21_9.tar.gz",
           "8b9b611d917e3dfd8419d3566b5949226f69b052fed7e109c1368add1dfe8711")
JDK_IN, JDK_HOME = f"{IN}/temurin-17.tar.gz", f"{STATE}/jdk"
GITHUB = ("github.com", "codeload.github.com", "objects.githubusercontent.com", "release-assets.githubusercontent.com")
UV = ("https://github.com/astral-sh/uv/releases/download/0.11.28/uv-x86_64-unknown-linux-gnu.tar.gz",
      "e490a6464492183c5d4534a5527fb4440f7f2bb2f228162ad7e4afe076dc0224", "uv.tar.gz")
UNPACK_UV = f"[ -x {T}/bin/uv ] || {{ mkdir -p {T}/uvc {T}/bin && tar -xzf {IN}/uv.tar.gz -C {T}/uvc && ln -sf {T}/uvc/*/uv {T}/bin/uv; }}"


def unpacked(archive: str, home: str, program: str) -> str:
    """Shell lines that unpack `archive`, a .tar.gz with one top folder, into `home` in the state volume once and
    remove it: the volume carries `home` from the preparation to the execution, and `PATH` and the scripts look
    there. Nothing goes to the container's own root, which the preparation (`NOBODY`) cannot write."""
    return (f"if [ ! -x {home}/{program} ] && [ -f {archive} ]; then\n"
            f"  mkdir -p {home} && tar -xzf {archive} -C {home} --strip-components=1 && rm -f {archive}\n"
            f"fi\n")


UNPACK_JDK = unpacked(JDK_IN, JDK_HOME, "bin/java")
# What a recipe of `NEEDS` needs as root beside `CHOWN` (`container.tool_phase`), measured by
# `benchmarks/egress/modal_hardening.py` (T3.A.5): `tar` from root sets the archive's owners and modes; the others none.
TAR = ("CHOWN", "FOWNER")
# The JVM ignores HTTPS_PROXY: Java tools get the preparation's proxy as system properties, Maven also in its
# settings (the same lines as `indexers.jvm.PREPARE`).
JAVA_PROXY = (r'if [ -n "${HTTPS_PROXY:-}" ]; then a=${HTTPS_PROXY#*://}; a=${a%%/*}; h=${a%:*}; p=${a##*:};'
              r' export JAVA_TOOL_OPTIONS="${JAVA_TOOL_OPTIONS:-} -Duser.home=$HOME -Dhttps.proxyHost=$h'
              r' -Dhttps.proxyPort=$p -Dhttp.proxyHost=$h -Dhttp.proxyPort=$p"; mkdir -p "$HOME/.m2";'
              r' printf "%s\n" "<settings><proxies>"'
              r' "<proxy><id>https</id><protocol>https</protocol><host>$h</host><port>$p</port></proxy>"'
              r' "<proxy><id>http</id><protocol>http</protocol><host>$h</host><port>$p</port></proxy>"'
              r' "</proxies></settings>" > "$HOME/.m2/settings.xml"; fi')
LOG = "/tmp/daodan-restore.log"  # where a restore line keeps its output (`guarded`)


def folder(root: str) -> str:
    """The folder `root` of the project in the container's copy, quoted for a shell line."""
    return shlex.quote(posixpath.normpath(posixpath.join("/work", root)))


def runs(one: dict, name: str) -> bool:
    """Whether a planned app is of the family `name` or is built by it."""
    return one.get("family") == name or (one.get("build") or {}).get("runner") == name


def guarded(name: str, root: str, command: str, *, scoped: bool = False) -> str:
    """One restore line: `command` in `root`, its output in `LOG`. A failure names the tool and the folder on
    stderr and shows the end of the log (`DAODAN-RESTORE-FAILED` ... `DAODAN-RESTORE-END`), and the preparation
    goes on."""
    mark = f"touch {failure_marker(name, root)}; " if scoped else ""
    return (f"( cd {folder(root)} && {command} ) > {LOG} 2>&1 || {{ {mark}printf 'DAODAN-RESTORE-FAILED {name} %s\\n'"
            f" {shlex.quote(root)}; tail -n 30 {LOG}; echo DAODAN-RESTORE-END; }} >&2")


def failure_marker(manager: str, root: str) -> str:
    """File shared by preparation and verification for one dependency environment."""
    key = hashlib.sha256(f"{manager}/{root}".encode()).hexdigest()
    return f"{HOME}/restore-{key}.failed"
