"""The Clojure CLI in a container run: its pin, the environment of its commands and the restore of a project."""
from __future__ import annotations

from pathlib import Path
import posixpath
import shlex

from .base import IN, JAVA_PROXY, JDK_HOME, JDK_IN, T, TEMURIN, UNPACK_JDK, failure_marker, guarded, invocations, runs

# Guidance for the experimental planner, keyed by Stack Analyzer technology ID.
PLANNING = {
    # https://clojure.org/reference/clojure_cli
    "clojure": "The Clojure CLI has no fixed build, test or run. Aliases of deps.edn define them: -M:<alias> "
               "runs a main namespace, -X:<alias> a function, -T a tool. Use the aliases the project declares.",
}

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
# The JVM counts the CPUs of its affinity and sizes its default heap from the container's memory limit (JDK 17's
# container support), so the runner's pin (`DAODAN_CPUS`, `taskset`) and the container reach it; no parameter of the
# CLI receives the shape. A heap that runs out is an OutOfMemoryError in the step's log (`restore_failed` with its tail
# in the restore); a process the kernel kills for memory is the runner's `memory_limit_reached`.
ENV = (f'export JAVA_HOME={JDK_HOME} PATH={JDK_HOME}/bin:$PATH'
       ' CLJ_CACHE="$HOME/.cache/clojure" JAVA_TOOL_OPTIONS="${JAVA_TOOL_OPTIONS:-} -Duser.home=$HOME"')
ALIASES = ("-M:", "-X:", "-A:")  # the options of a start that name the aliases whose dependencies it needs


def _entries(one: dict) -> list[tuple[str, tuple[str, ...]]]:
    entries: list[tuple[str, tuple[str, ...]]] = []
    for run in invocations(one, "clojure"):
        root = posixpath.normpath(run.get("root") or one.get("root") or ".")
        aliases = tuple(word for word in (run.get("argv") or ())[1:] if word.startswith(ALIASES))
        if (root, aliases) not in entries:
            entries.append((root, aliases))
    if not entries and one.get("family") == "clojure":
        entries.append((posixpath.normpath(one.get("root") or "."), ()))
    return entries


def used(one: dict) -> bool:
    return runs(one, "clojure")


def restores(project: Path, apps: list[dict]) -> list[str]:
    """`clojure -Srepro -P` with each app's aliases: it downloads their dependencies and runs nothing."""
    targets: dict[tuple[str, tuple[str, ...]], bool] = {}
    for one in apps:
        scoped = "verify" in one
        for key in _entries(one):
            targets[key] = targets.get(key, False) or scoped
    return [
        guarded("clojure", root, f"{JAVA_PROXY}; {ENV}; clojure -Srepro -P " + shlex.join(aliases), scoped=scoped)
        for (root, aliases), scoped in targets.items()
    ]


def checks(one: dict) -> list[str]:
    return [f"test ! -f {failure_marker('clojure', root)}"
            for root in dict.fromkeys(root for root, _aliases in _entries(one))]
