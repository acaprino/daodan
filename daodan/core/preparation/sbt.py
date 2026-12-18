"""sbt in a container run: its pin, the environment of its commands and the restore of a project."""
from __future__ import annotations

from pathlib import Path
import posixpath

from .base import IN, JAVA_PROXY, JDK_HOME, JDK_IN, T, TEMURIN, UNPACK_JDK, failure_marker, guarded, invocations, runs, unpacked

# Guidance for the experimental planner, keyed by Stack Analyzer technology ID.
PLANNING = {
    # https://www.scala-sbt.org/1.x/docs/Running.html and https://www.scala-sbt.org/1.x/docs/Multi-Project.html
    "sbt": "Pass commands as arguments (sbt test) so sbt runs in batch mode and exits. With none it opens a "
           "shell and waits. In a multi-project build address a subproject as <id>/<task>.",
}

VERSION = "1.13.1"
HOME = f"{T}/sbt"
ARCHIVE = (f"https://github.com/sbt/sbt/releases/download/v{VERSION}/sbt-{VERSION}.tgz",
           "4a20e36c1642b6d5be34ef641d2ed6c8c0d464e6145283730d5566716e4083be", "sbt.tgz")
UNPACK = unpacked(f"{IN}/{ARCHIVE[2]}", HOME, "bin/sbt")
NEED = {"files": [(*TEMURIN, posixpath.basename(JDK_IN)), ARCHIVE],
        "setup": [UNPACK_JDK.rstrip(), UNPACK.rstrip(), f"mkdir -p {T}/bin && ln -sf {HOME}/bin/sbt {T}/bin/sbt"],
        "hosts": ("repo.scala-sbt.org", "scala.jfrog.io"), "version": VERSION}
# The JVM counts the CPUs of its affinity (JDK 17's container support), so the runner's pin (`DAODAN_CPUS`, `taskset`)
# reaches sbt's task pool. The heap is the constant 1 GB of `ENV`, under the 2.5 GB of the smallest container Daodan
# sizes itself (one CPU's `container.WORKER`), so no parameter needs the container's shape; where the person sets the
# project's memory to 1 GB (`commands.memory_gb`, from 1 GB), the container holds no more than that heap, and the
# kernel kills the JVM once its heap and its own memory pass it. A heap that runs out is an OutOfMemoryError in the
# step's log (`restore_failed` with its tail in the restore); a process the kernel kills for memory is the runner's
# `memory_limit_reached`.
ENV = (f'export JAVA_HOME={JDK_HOME} PATH={HOME}/bin:{JDK_HOME}/bin:$PATH'
       ' SBT_OPTS=-Xmx1g JAVA_OPTS=-Xmx1g JAVA_TOOL_OPTIONS="${JAVA_TOOL_OPTIONS:-} -Duser.home=$HOME"')


def _roots(one: dict) -> list[str]:
    found = [posixpath.normpath(run.get("root") or one.get("root") or ".") for run in invocations(one, "sbt")]
    if not found and one.get("family") == "sbt":
        found.append(posixpath.normpath(one.get("root") or "."))
    return list(dict.fromkeys(found))


def used(one: dict) -> bool:
    return runs(one, "sbt")


def restores(project: Path, apps: list[dict]) -> list[str]:
    """`sbt update compile` in each app's folder: the dependencies and the classes the execution, offline, runs on."""
    scoped_roots = {root for one in apps if "verify" in one for root in _roots(one)}
    lines: dict[str, str] = {}
    for one in apps:
        for root in _roots(one):
            lines.setdefault(
                root,
                guarded("sbt", root, f"{JAVA_PROXY}; {ENV}; sbt -batch -no-colors -Dsbt.server.forcestart=false"
                                     " -Dsbt.supershell=false update compile", scoped=root in scoped_roots),
            )
    return list(lines.values())


def checks(one: dict) -> list[str]:
    return [f"test ! -f {failure_marker('sbt', root)}" for root in _roots(one)]
