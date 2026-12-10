"""sbt in a container run: its pin, the environment of its commands and the restore of a project."""
from __future__ import annotations

from pathlib import Path
import posixpath

from .base import IN, JAVA_PROXY, JDK_HOME, JDK_IN, T, TEMURIN, UNPACK_JDK, guarded, runs, unpacked

VERSION = "1.13.1"
HOME = f"{T}/sbt"
ARCHIVE = (f"https://github.com/sbt/sbt/releases/download/v{VERSION}/sbt-{VERSION}.tgz",
           "4a20e36c1642b6d5be34ef641d2ed6c8c0d464e6145283730d5566716e4083be", "sbt.tgz")
UNPACK = unpacked(f"{IN}/{ARCHIVE[2]}", HOME, "bin/sbt")
NEED = {"files": [(*TEMURIN, posixpath.basename(JDK_IN)), ARCHIVE],
        "setup": [UNPACK_JDK.rstrip(), UNPACK.rstrip(), f"mkdir -p {T}/bin && ln -sf {HOME}/bin/sbt {T}/bin/sbt"],
        "hosts": ("repo.scala-sbt.org", "scala.jfrog.io"), "version": VERSION}
ENV = (f'export JAVA_HOME={JDK_HOME} PATH={HOME}/bin:{JDK_HOME}/bin:$PATH'
       ' SBT_OPTS=-Xmx1g JAVA_OPTS=-Xmx1g JAVA_TOOL_OPTIONS="${JAVA_TOOL_OPTIONS:-} -Duser.home=$HOME"')


def used(one: dict) -> bool:
    return runs(one, "sbt")


def restores(project: Path, apps: list[dict]) -> list[str]:
    """`sbt update compile` in each app's folder: the dependencies and the classes the execution, offline, runs on."""
    return [guarded("sbt", one["root"], f"{JAVA_PROXY}; {ENV}; sbt -batch -no-colors -Dsbt.server.forcestart=false"
                                         " -Dsbt.supershell=false update compile")
            for one in apps if used(one)]
