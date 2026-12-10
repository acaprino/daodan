"""The Clojure CLI in a container run: its pin, the environment of its commands and the restore of a project."""
from __future__ import annotations

from pathlib import Path
import posixpath
import shlex

from .base import IN, JAVA_PROXY, JDK_HOME, JDK_IN, T, TEMURIN, UNPACK_JDK, guarded, runs

VERSION = "1.12.8.1686"
HOME = f"{T}/clojure"
ARCHIVE = (f"https://github.com/clojure/brew-install/releases/download/{VERSION}/clojure-tools-{VERSION}.tar.gz",
           "0615476c9e4f36212169653b7023a9a9703133c32c98d386b187bfb0c8f8d059", "clojure-tools.tar.gz")
SETUP = (f"mkdir -p {HOME}/libexec {T}/bin && "
         f"tar -xzf {IN}/{ARCHIVE[2]} -C {HOME} --strip-components=1 && "
         f"mv {HOME}/*.jar {HOME}/libexec/ && sed 's@PREFIX@{HOME}@g' {HOME}/clojure "
         f"> {T}/bin/clojure && chmod 755 {T}/bin/clojure")
NEED = {"files": [(*TEMURIN, posixpath.basename(JDK_IN)), ARCHIVE],
        "setup": [UNPACK_JDK.rstrip(), SETUP],
        "hosts": ("repo.clojars.org",), "version": VERSION}
ENV = (f'export JAVA_HOME={JDK_HOME} PATH={JDK_HOME}/bin:$PATH'
       ' CLJ_CACHE="$HOME/.cache/clojure" JAVA_TOOL_OPTIONS="${JAVA_TOOL_OPTIONS:-} -Duser.home=$HOME"')
ALIASES = ("-M:", "-X:", "-A:")  # the options of a start that name the aliases whose dependencies it needs


def used(one: dict) -> bool:
    return runs(one, "clojure")


def restores(project: Path, apps: list[dict]) -> list[str]:
    """`clojure -Srepro -P` with each app's aliases: it downloads their dependencies and runs nothing."""
    return [guarded("clojure", one["root"], f"{JAVA_PROXY}; {ENV}; clojure -Srepro -P "
                    + shlex.join(word for word in (one.get("argv") or ())[1:] if word.startswith(ALIASES)))
            for one in apps if used(one)]
