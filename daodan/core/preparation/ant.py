"""Apache Ant in a container run: its pin unpacked alongside Temurin's JDK."""
from __future__ import annotations

import posixpath

from .base import IN, JDK_IN, T, TEMURIN, UNPACK_JDK, runs, unpacked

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
ENV = None


def used(one: dict) -> bool:
    return runs(one, "ant") or one.get("runner") == "ant"
