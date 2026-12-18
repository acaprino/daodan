"""Apache Ant in a container run: its pin unpacked alongside Temurin's JDK."""
from __future__ import annotations

import posixpath

from .base import IN, JDK_IN, T, TEMURIN, UNPACK_JDK, runs, unpacked

# Guidance for the experimental planner, keyed by Stack Analyzer technology ID.
PLANNING = {
    # https://ant.apache.org/manual/running.html
    "ant": "With no target Ant runs the default attribute of build.xml's project element. ant -projecthelp "
           "lists the targets. Use only targets the build file defines.",
}

VERSION = "1.10.18"
HOME = f"{T}/ant"
ARCHIVE = (
    f"https://archive.apache.org/dist/ant/binaries/apache-ant-{VERSION}-bin.tar.gz",
    "b45db2fdd76d639301550930d33dd7bc672c9d4fdea0fe8cfd2e6a3518388d59",
    "ant.tar.gz",
)
UNPACK = unpacked(f"{IN}/{ARCHIVE[2]}", HOME, "bin/ant")
NEED = {
    "files": [(*TEMURIN, posixpath.basename(JDK_IN)), ARCHIVE],
    "setup": [UNPACK_JDK.rstrip(), UNPACK.rstrip(), f"mkdir -p {T}/bin && ln -sf {HOME}/bin/ant {T}/bin/ant"],
    "version": VERSION,
}
# Ant runs its targets one after another, and the JVM counts the CPUs of its affinity and sizes its default heap from
# the container's memory limit (JDK 17's container support): the runner's pin (`DAODAN_CPUS`, `taskset`) and the
# container reach it, and no parameter receives the shape. A heap that runs out is an OutOfMemoryError in the step's
# log; a process the kernel kills for memory is the runner's `memory_limit_reached`.
ENV = None


def used(one: dict) -> bool:
    return runs(one, "ant")
