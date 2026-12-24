"""The JVM observer: the tests of a Gradle or Maven build of Java and Kotlin under an exact recorder, a Java agent.

The recorder. The rule: every call, with its caller, its callee and the call site's line, in the test JVMs that
Gradle's Test task and Surefire fork, on Kotlin's bytecode too. Compared from their own documentation and source
(November 2026), no existing recorder meets it:

- java-callgraph's javacg-dynamic (BSD-2-Clause): Javassist probes at method entry and exit, method pairs printed
  at JVM exit; no call-site line, "will not work reliably (or at all) for multithreaded programs", and no release
  (0.1-SNAPSHOT, built from source).
- BTrace (Apache-2.0): `Kind.CALL` gives the probed method and the name the call instruction declares; no line,
  and not the method that ran (no dispatch, lambda or reflection target).
- Byteman (LGPL-2.1): a rule names its class or interface and, `AT INVOKE`, the called method; no pattern for
  every class, and the declared callee only.
- ByteBuddy (Apache-2.0) is a library to write an agent with; the agents built on it (OpenTelemetry's, Elastic's,
  Glowroot) record chosen library methods as spans, not every call.
- JFR: `jdk.ExecutionSample` samples, so it loses short calls, and gives no call site; `jdk.MethodTrace` (JDK 25, JEP 520) records each call of the methods its filter names, by method
  or class, with the stack, but only in a test JVM of JDK 25 or later, and the JEP sets no overhead bound for it.

So the recorder is Daodan's own, `jvm_record/`: `Agent.java` rewrites every class loaded from the project's copy
as it loads (`java.lang.instrument`, part of the JDK) and `Recorder.java` is what the rewritten code calls. It
rewrites with ASM (`ASM`, BSD-3-Clause, one jar from Maven Central pinned by sha256): the JDK's own class-file
API exists only from JDK 24 and the image holds JDK 17. The sources are compiled in the container's preparation
by the image's JDK (`agent_commands`, class files of Java `RELEASE`, so a test JVM from 8 on loads them), so no
binary of Daodan's is carried; Daodan carries the sources and the jar (`observe`).

The agent is attached without changing the project: every JVM reads JAVA_TOOL_OPTIONS when it starts, Gradle's
Test task forks its test JVMs with the build's environment ("Defaults to the environment of this process"), and
Surefire with Maven's ("inherited from the Maven process to the forked Surefire processes"; with `forkCount` 0
the tests run in Maven's own JVM, which reads it too). So the agent also starts in the build's own JVMs (Gradle,
the Kotlin daemon, Maven), where it rewrites only classes loaded from the copy: build logic of the project that
runs there (buildSrc, an annotation processor of its own) is observed as well. A build that clears its test JVMs'
environment (Gradle's `environment`, Surefire's `excludedEnvironmentVariables`) runs them without the agent: the
`not_observed` gap.

`plan` reads the pre-map: each outermost Gradle or Maven build (`indexers/jvm.py` `build_tools`) that holds a test
file (one that imports JUnit, TestNG, kotlin.test, Kotest or Spock) runs its build's own tests: Maven's `test`
phase, Surefire's where the packaging binds it; under Gradle, in each project, its `test` task, else (Kotlin
Multiplatform, which has none) each task of type Test it has (`jvmTest`), as Gradle names them once it has
configured the build. A folder Gradle and Maven both build runs the same tests under each: Maven's run only when
Gradle's did not. An Ant build (`ant-project`) runs the target its pre-map names as its tests (`premap/ant.py`: one
that runs Ant's `junit` or `junitlauncher` task), `ant <target>` as written, Ant unpacked by the preparation, which
compiles nothing: the target's own dependencies compile in the execution, offline, so a build that fetches its
libraries there (Ivy, `<get>`) does not reach them; its `<junit>` forks inherit JAVA_TOOL_OPTIONS unless it sets
`newenvironment`. A build's runner is its program, or its wrapper where its folder has one (`RUNNERS`): a `tests`
entry that runs it there with its own words (the CI's `./gradlew test`, `mvn -B verify`: `dynamic.declared`) runs in
place of the convention, its goals and tasks as written, with the convention's options it does not give (`OPTIONS`:
offline, every module's tests); its preparation is the convention's, Surefire's provider resolved by its goals.
`observe` is one container run per build, `indexers/jvm.py` `run`: its image, build tools and restore, on the JDK `jvm.build_jdk` names. The preparation, with the registries: the agent is built, the tests are
compiled and their
classpath resolved. Under Gradle that is `jvm_record/tests.gradle`, an init script that writes the paths of the
Test tasks to run: their runtime-only dependencies (a JUnit engine, a JDBC driver) are not on the compile
classpath, and offline Gradle downloads nothing. Under Maven, `test-compile` resolves the test scope, and
Surefire resolves its test provider, which it does only when it starts the tests (`dependency:go-offline` does
not fetch it): it is given a `java` that exits at once (`NO_JVM`), so no test runs there unless the build sets
`forkCount` 0. A build that does not compile is `failed`, with its output tail. The execution, behind the run's proxy:
the tests, offline, under the agent, stopped after `LIMIT` seconds; each fact is on disk as soon as it is seen.
Back come the recorder's files (one per JVM), the build's log and its JUnit XML reports' counts.

What a site is: a call instruction (`invokevirtual`, `invokespecial`, `invokestatic`, `invokeinterface`) with
the line its class file gives it and the method it names. The JVM has no column: `place` puts a site on the call
of the snapshot's parse of its file that has its line and name (a constructor's is its class's, a Kotlin getter's
or setter's its property's, Kotlin's `name$default` is `name`), as `code_graph.Snapshot.callee` places a
reference. Two calls of the same name on one line are ambiguous: the site is not placed and the `sites_ambiguous`
gap says how many. A call the source
does not write (a constructor's `super()`, string concatenation, boxing, an operator) has no call there and is
counted, never placed. A callee is the declaration of the snapshot's parse whose name it has and which holds its
first line; a lambda or a getter without one is a project callable the snapshot does not declare. A call that
entered none of the project's methods is an external end named by the class it declares; on a project type it
ran in code from outside the copy (a mock, a proxy, an inherited library method) and is no destination (`mock`).
"""
from __future__ import annotations

import collections
import json
import posixpath
import re
import shlex
from pathlib import Path

from daodan.core.analysis_services import Observation, ObservationFailure, ObservationPlan

from daodan.core import dynamic
from daodan.core import preparation
from daodan.core.indexers import jvm
from daodan.core.paths import inside

# The observer this module is (`dynamic.observers`): its entry, its recorder's version, the languages it observes.
NAME, VERSION, LANGUAGES = "dynamic-record-jvm", "3", ("java", "kotlin")
ASM = ("org.ow2.asm:asm:9.11.1", "ae4e6e10d59d0a1500317764b21881ad883f8550e33c66e6142f7032c6fb566c")
RECORD = Path(__file__).resolve().parent / "jvm_record"
AGENT = f"{preparation.IN}/dynamic-jvm"  # the agent's sources and ASM, and the jars built from them, in the container
RELEASE = 8  # the agent's class files, for test JVMs from 8 on; its JDK 9 and 10 parts are of their JDK
IMAGE_JDK = f"{preparation.JDK_HOME}/bin/"  # Temurin's JDK (`UNPACK_JDK`), which builds the agent whatever JDK runs the build
SYNTHETIC, BRIDGE = 0x1000, 0x40
# What the tests need of a build tool's command line here: offline (the execution reaches no registry), every
# module's tests whatever fails, a log to read; the convention has them, a declared command gets those it lacks.
OPTIONS = {"gradle": ["--no-daemon", "--offline", "--continue", "--console=plain"],
           "maven": ["-B", "-o", "-fae", "-Dmaven.test.failure.ignore=true"],
           "ant": [],
           "sbt": ["-batch", "-no-colors", "-Dsbt.server.forcestart=false", "-Dsbt.supershell=false"]}
GRADLE_TEST = ["gradle", *OPTIONS["gradle"]]  # + the preparation's tasks
MAVEN_TEST = ["mvn", *OPTIONS["maven"], "test"]
# The programs that run a build's tests, read by the CI's reader (`premap.renovate._runners`): each tool's, and
# its wrapper, which in the container only calls the tool Daodan brought (`indexers/jvm.py` `PREPARE`).
from daodan.core.test_runners import ANT_RUNNER as ANT, JVM_PROGRAMS as PROGRAMS, JVM_RUNNERS, SBT_RUNNER as SBT
RUNNERS = (*JVM_RUNNERS, ANT, SBT)  # Ant and sbt builds run via their pre-map / declared `tests` entry
TASKS = "$OUT/test-tasks.txt"  # the Test tasks the preparation's Gradle names, one path per line
COMPILE = {"gradle": f'env DAODAN_TESTS="{TASKS}" gradle --no-daemon --console=plain --init-script '
                     f"{AGENT}/tests.gradle daodanTests",
           "maven": "mvn -B test-compile"}
NO_JVM = "/tmp/daodan-no-jvm"
TESTS = re.compile(r"^\s*import\s+(?:static\s+)?(?:org\.junit|junit\.framework|org\.testng|kotlin\.test|io\.kotest"
                   r"|org\.spockframework|spock\.lang)\b", re.M)
SOURCES = (".java", ".kt")
# CPUs and memory: JVMs in the container receive `container.shape` via `-XX:ActiveProcessorCount=$DAODAN_CPUS` and tool
# worker caps (`indexers/jvm.py` `run`, `daodan-workers`), with container memory at least `MEMORY` (`container.granted`).
# A JVM or build killed by the cgroup memory limit before `LIMIT` arrives as a `tests_killed` gap naming the GB limit.
MEMORY = 4 * 2**30
LIMIT = 3600  # the seconds one build's tests may take
JDK_PACKAGES = ("java.", "javax.", "jdk.", "sun.", "com.sun.")
PACKAGE = re.compile(r"^\s*package\s+([\w.]+)", re.M)
SUITE = re.compile(r'\b(tests|failures|errors|skipped)="(\d+)"')
EXAMPLES = 20
NO_CALL = "no call of that name on its line"


def agent_commands(source: str, into: str, separator: str = ":", bin: str = "") -> list[list[str]]:
    """The commands that build the agent from the sources in `source` into `into`, where `asm.jar` already is, with
    the JDK in `bin`: `record.jar` for the bootstrap class path, `agent.jar` with the manifest that names both. Of
    Java `RELEASE`, but `Walker` (StackWalker's frame descriptors, JDK 10) and `Modular` (modules, JDK 9), which
    the agent loads only on their JDK."""
    def javac(release: int, *args: str) -> list[str]:
        return [f"{bin}javac", "--release", str(release), "-nowarn", *args]

    record, agent, asm = f"{into}/record", f"{into}/agent", f"{into}/asm.jar"
    return [javac(RELEASE, "-d", record, f"{source}/Recorder.java"),
            javac(10, "-classpath", record, "-d", record, f"{source}/Walker.java"),
            [f"{bin}jar", "--create", "--file", f"{into}/record.jar", "-C", record, "."],
            javac(RELEASE, "-classpath", f"{asm}{separator}{record}", "-d", agent, f"{source}/Agent.java"),
            javac(9, "-classpath", separator.join((asm, record, agent)), "-d", agent, f"{source}/Modular.java"),
            [f"{bin}jar", "--create", "--file", f"{into}/agent.jar", "--manifest", f"{source}/MANIFEST.MF",
             "-C", agent, "."]]


def external(callee: dict) -> dict:
    """The package of a callee outside the project: the class's package, of the JDK or of a library; the run does
    not see the library's coordinates."""
    module = callee.get("module") or ""
    return {"manager": "jdk" if module.startswith(JDK_PACKAGES) else "maven",
            "package": module.rpartition(".")[0] or module, "version": None}


def plan(record: dict, files: list[str], read) -> ObservationPlan:
    """`{runs, gaps, sources, toolchains}` from the pre-map `record` and the snapshot's `files`: a run is `{root,
    tool, runner, argv}`, the runner the build's wrapper where its folder has one, else its program (`PROGRAMS`),
    the command a `tests` entry declares for that runner and folder (`dynamic.declared`, with its `declared_in`)
    else the convention; a build without a test file a `no_tests` gap; `sources` are the Java and Kotlin files
    `place` reads and `toolchains` the JDKs the pre-map states."""
    from daodan.core import premap
    common = {"sources": sorted(rel for rel in files if rel.endswith(SOURCES)), "toolchains": jvm.toolchains(record)}
    builds, ants, sbts = jvm.build_tools(record), premap.roots(record, {"ant-project"}), premap.roots(record, {"sbt-project"})
    if not builds and not ants and not sbts:
        others = ", ".join(sorted({kind.split("-")[0] for kind in jvm.other_builds(record)}))
        detail = (f"built with {others}: Daodan runs the tests of Gradle, Maven, Ant and sbt builds only" if others else
                  "the pre-map names no Gradle, Maven, Ant or sbt build: no `test` to run")
        return {"runs": [], "gaps": [{"kind": "no_tests", "detail": detail}], **common}
    runs, gaps, listed = [], [], set(files)
    for root, tools in sorted(builds.items()):
        for tool in tools:
            if any(inside(rel, root) and rel.endswith((*SOURCES, ".groovy")) and TESTS.search(read(rel) or "")
                   for rel in files):
                program, wrapper = PROGRAMS[tool]
                runner = wrapper if posixpath.join(root, wrapper) in listed else program
                chosen = dynamic.declared(record, runner, root)
                runs.append({"root": root, "tool": tool, "runner": runner, "argv": chosen["argv"],
                             "declared_in": chosen.get("declared_in")} if chosen else
                            {"root": root, "tool": tool, "runner": runner,
                             "argv": GRADLE_TEST if tool == "gradle" else MAVEN_TEST})
            else:
                gaps.append({"kind": "no_tests", "path": root, "detail": f"the {tool} build in {root or '.'} holds no "
                             "test file (none imports JUnit, TestNG, kotlin.test, Kotest or Spock): no test runs"})
    for root in sorted(ants):  # Ant has no convention: the command a `tests` entry declares, as written
        chosen = dynamic.declared(record, ANT, root)
        if chosen:
            runs.append({"root": root, "tool": ANT, "runner": ANT, "argv": chosen["argv"],
                         "declared_in": chosen.get("declared_in")})
        elif root not in builds:
            gaps.append({"kind": "no_tests", "path": root, "detail": f"the ant build in {root or '.'} has no target "
                         "whose own tasks run Ant's junit or junitlauncher task (one nested in another task, a macro or an "
                         "antcall is not seen): no test runs"})
    for root in sorted(sbts):
        chosen = dynamic.declared(record, SBT, root)
        if chosen:
            runs.append({"root": root, "tool": SBT, "runner": SBT, "argv": chosen["argv"],
                         "declared_in": chosen.get("declared_in")})
        elif root not in builds:
            gaps.append({"kind": "no_tests", "path": root,
                         "detail": f"the sbt build in {root or '.'} has no declared test entry: no sbt test runs"})
    runs += [{**run, "tool": builds[run["root"]][0] if run["root"] in builds else (SBT if run["root"] in sbts else ANT)}
             for run in dynamic.scripted(record, {*builds, *ants, *sbts})]
    return {"runs": runs, "gaps": gaps, **common}


def executed(run: dict) -> list[str]:
    """The words the execution runs: the run's `argv` with each option of `OPTIONS` it does not give (by name); an
    arbitrary command's as written."""
    if run.get("script"):
        return run["argv"]
    given = {word.split("=", 1)[0] for word in run["argv"]}
    missing = [word for word in OPTIONS[run["tool"]] if word.split("=", 1)[0] not in given]
    if run["tool"] == SBT and run["argv"]:
        return [run["argv"][0], *missing, *run["argv"][1:]]
    return [*run["argv"], *missing]


maven_providers = preparation.jvm.maven_providers


def scripts(run: dict) -> tuple[str, str]:
    """The preparation's body and the execution's, each after `indexers/jvm.py`'s head (`jvm.script`). The
    convention's Gradle run takes the Test tasks the preparation named; a declared command runs its own."""
    build = " && ".join(shlex.join(command) for command in agent_commands(AGENT, AGENT, bin=IMAGE_JDK))
    # The build compiles as declared; a Gradle one that fails and states a level under 8, which the image's JDK
    # does not compile, compiles once more with the levels raised (`jvm.RAISE_LEVELS`), a declared second attempt.
    prepare = [f"step agent sh -c {shlex.quote(build)} || exit 70"]
    if run["tool"] == ANT:  # Ant compiles as the target's own dependencies say, in the execution
        prepare.append(f"step ant sh -c {shlex.quote(preparation.UNPACK_ANT)} || exit 70")
    elif run["tool"] == SBT:
        sbt_compile = (f'export PATH="{preparation.sbt.HOME}/bin:$PATH" SBT_OPTS="-Xmx1g" JAVA_OPTS="-Xmx1g"; '
                       f'sbt {" ".join(OPTIONS[SBT])} update Test/compile')
        prepare.append(f"step sbt sh -c {shlex.quote(preparation.sbt.UNPACK)} || exit 70")
        prepare.append(f"step compile sh -c {shlex.quote(sbt_compile)} || exit $?")
    else:
        compile = f"step compile {COMPILE[run['tool']]}"
        again = (f' || {{ code=$?; [ -n "${{DAODAN_RAISE:-}}" ] || exit $code; raise_levels; {compile}; }}'
                 if run["tool"] == "gradle" else "")
        prepare.append(f"{{ {compile}{again}; }} || exit $?")
    words = executed(run)
    if run["tool"] == "maven":  # the command's own goals, online, with a `java` that runs no test
        goals = executed({"tool": "maven", "argv": MAVEN_TEST}) if run.get("script") else words
        prepare += maven_providers(goals)
    tests = f"timeout -k 30 {LIMIT} {shlex.join(words)}"
    tests = [f"{tests} > $OUT/tests.log 2>&1", "echo $? > $OUT/tests.code"] \
        if run["tool"] in ("maven", ANT, SBT) or run.get("declared_in") else [
        f'if [ -s "{TASKS}" ]; then', f'  {tests} $(sort -u "{TASKS}") > $OUT/tests.log 2>&1',
        "  echo $? > $OUT/tests.code", "else",
        "  echo 'the build has no Test task' > $OUT/tests.log && echo 0 > $OUT/tests.code", "fi"]
    execute = [jvm.ON_PATH,
               *([f'export ANT_HOME={preparation.ANT_HOME} PATH="{preparation.ANT_HOME}/bin:$PATH"']
                 if run["tool"] == ANT else []),
               *([f'export PATH="{preparation.sbt.HOME}/bin:$PATH" SBT_OPTS="-Xmx1g" JAVA_OPTS="-Xmx1g"']
                 if run["tool"] == SBT else []),
               f'JAVA_TOOL_OPTIONS="$JAVA_TOOL_OPTIONS -javaagent:{AGENT}/agent.jar=out=$OUT/calls,root=$WORK"',
               "export JAVA_TOOL_OPTIONS", "touch $OUT/tests.start", *tests,
               "printf 'DAODAN-CODE tests.code %s\\n' \"$(cat $OUT/tests.code)\"",
               "find \"$WORK\" -name 'TEST-*.xml' -newer $OUT/tests.start"
               " -exec grep -h -m1 -o '<testsuite [^>]*>' {} + > $OUT/suites.txt"]
    return "\n".join([*prepare, "exit 0"]) + "\n", "\n".join([*execute, "exit 0"]) + "\n"


def smap(text: str | None) -> list[tuple[int, int, int, int, str, str]]:
    """The first stratum of a class's SourceDebugExtension (JSR-45): `(first output line, input lines, output
    lines per input line, first input line, source file, class path)` per entry. Kotlin writes one for a class
    that holds inlined bodies: their lines lie past the file's end and map back to where the body is written."""
    files, entries, section, pending, last = {}, [], None, None, None
    for line in (text or "").splitlines():
        if line.startswith("*"):
            if line[:2] in ("*S", "*E") and entries:
                break
            section = line[:2]
        elif section == "*F":
            if pending is not None:
                files[pending[0]], pending = (pending[1], line), None
            elif line.startswith("+ "):
                pending = line[2:].split(" ", 1)
            else:
                number, name = line.split(" ", 1)
                files[number] = (name, name)
        elif section == "*L":
            given, _, output = line.partition(":")
            given, _, repeat = given.partition(",")
            start, _, file = given.partition("#")
            first, _, step = output.partition(",")
            last = file or last
            if last in files:
                entries.append((int(first), int(repeat or 1), int(step or 1), int(start), *files[last]))
    return entries


def _where(row: dict):
    """`line -> (package, source file, line)` for the lines of one class of the recorder's file."""
    entries, package = smap(row.get("smap")), row["class"].rpartition("/")[0]

    def where(line: int) -> tuple[str, str, int]:
        for first, repeat, step, start, source, path in entries:
            if first <= line < first + repeat * step:
                return path.rpartition("/")[0], source, start + (line - first) // step
        return package, row["source"], line

    return where


def _shaped(row) -> bool:
    """Whether a line of a recorder's file is one the agent writes (`Agent.java`, `Recorder.java`): the project's
    processes write in that folder too, so a line of another shape is no fact."""
    def row_of(values, kinds) -> bool:
        return isinstance(values, list) and len(values) == len(kinds) and all(
            type(value) is kind for value, kind in zip(values, kinds))

    if not isinstance(row, dict):
        return False
    if "class" in row:
        return (isinstance(row["class"], str) and isinstance(row.get("from"), str)
                and all(isinstance(row.get(key), (str, type(None))) for key in ("source", "smap"))
                and isinstance(row.get("methods"), list) and isinstance(row.get("sites"), list)
                and all(row_of(method, (int, str, str, int, int)) for method in row["methods"])
                and all(row_of(site, (int, int, int, str, str, str)) for site in row["sites"]))
    if "call" in row:
        return row_of(row["call"], (int, int))
    if "outside" in row:
        return type(row["outside"]) is int
    if "sql" in row:
        return row_of(row["sql"], (str, str, int, str)) and row["sql"][2] > 0 and bool(row["sql"][3])
    return "skipped" not in row or (isinstance(row["skipped"], str) and isinstance(row.get("why"), str))


def read(folder: Path) -> dict:
    """What the recorder's files in `folder` say, one file per JVM (untrusted, `dynamic.recorded`; a line of
    another shape, `_shaped`, is left out): `sites`, each call site that ran, with the
    class and method holding it, the `package`, `source` file and `line` it is written at (through the class's
    `smap`), the `owner`, `name` and `desc` it names, the project methods it reached (`callees`, each with its
    class, name, descriptor, source place and whether it is a `lambda` body) and whether it also ran `outside`
    the project's classes; `classes`, the classes rewritten; `skipped`, the classes the agent could not rewrite,
    with the reason; `jvms`, the files read.

    A synthetic method is the compiler's, not the source's: a site that reaches one (a bridge, Kotlin's
    `name$default`, an accessor) gets what that method's own call of the same name reached. A lambda's body is
    synthetic too and is a callee itself.
    """
    merged, skipped, classes, jvms = {}, {}, set(), 0
    sql_rows: dict[tuple, dict] = {}
    for path in sorted(Path(folder).glob("*.jsonl")):
        methods, sites_of, places, calls, outside = {}, collections.defaultdict(list), {}, \
            collections.defaultdict(set), set()
        class_where: dict[str, tuple] = {}
        pending_sql: list[tuple[str, str, int, str]] = []
        jvms += 1
        try:
            lines = dynamic.recorded(path, "replace").splitlines()
        except (OSError, ValueError):
            lines = []
        for text in lines:
            try:
                row = dynamic.decoded(text)
                if not _shaped(row):
                    continue
                where = _where(row) if "class" in row else None
            except (ValueError, IndexError):
                continue  # the line a JVM was writing when it was killed, or a class's map no compiler writes
            if "class" in row:
                classes.add(row["class"])
                class_where[row["class"]] = (where, row["from"])
                for identity, name, desc, access, line in row["methods"]:
                    package, source, mapped = where(line)
                    body = bool(access & SYNTHETIC) and "lambda$" in name
                    methods[identity] = {
                        "class": row["class"], "name": name, "desc": desc, "package": package, "source": source,
                        "line": mapped, "from": row["from"], "lambda": body,
                        "forwards": bool(access & (SYNTHETIC | BRIDGE)) and not body}
                for identity, method, line, owner, name, desc in row["sites"]:
                    places[identity] = (method, where(line), owner, name, desc)
                    sites_of[method].append(identity)
            elif "call" in row:
                calls[row["call"][0]].add(row["call"][1])
            elif "outside" in row:
                outside.add(row["outside"])
            elif "sql" in row:
                pending_sql.append(tuple(row["sql"]))
            elif "skipped" in row:
                skipped[row["skipped"]] = row["why"]
        for cls_name, method_name, raw_line, masked_sql in pending_sql:
            found_cls = class_where.get(cls_name)
            if found_cls is None:
                continue
            cls_mapper, cls_from = found_cls
            package, source, mapped_line = cls_mapper(raw_line)
            if source and mapped_line > 0:
                key = (cls_name, method_name, package, source, mapped_line, cls_from, masked_sql)
                sql_rows.setdefault(key, {
                    "class": cls_name, "method": method_name, "package": package,
                    "source": source, "line": mapped_line, "from": cls_from, "sql": masked_sql,
                })

        def ends(site: int, seen: frozenset) -> tuple[list[int], bool]:
            found, out = [], site in outside
            for method in sorted(calls.get(site, ())):
                if method not in methods:
                    continue  # a call to a method no class of the file declares
                if not methods[method]["forwards"] or method in seen:
                    found.append(method)
                    continue
                for inner in _forwarded(methods[method]["name"], [(i, places[i][3]) for i in sites_of[method]]):
                    more, left = ends(inner, seen | {method})
                    found, out = found + more, out or left
            return found, out

        for site, (method, (package, source, line), owner, name, desc) in places.items():
            if (site not in calls and site not in outside) or method not in methods:
                continue
            try:
                found, out = ends(site, frozenset())
            except RecursionError:
                continue  # a chain of forwarding methods no compiler writes
            holder = methods[method]
            key = (holder["class"], holder["name"], holder["desc"], package, source, line, owner, name, desc)
            entry = merged.setdefault(key, {
                "class": holder["class"], "method": holder["name"], "package": package, "source": source,
                "line": line, "from": holder["from"], "owner": owner, "name": name, "desc": desc, "outside": False,
                "callees": {}})
            entry["outside"] = entry["outside"] or out
            for callee in found:
                kept = {field: value for field, value in methods[callee].items() if field != "forwards"}
                entry["callees"][(kept["class"], kept["name"], kept["desc"])] = kept
    sites = [{**entry, "callees": [entry["callees"][key] for key in sorted(entry["callees"])]}
             for _key, entry in sorted(merged.items())]
    return {"sites": sites, "classes": sorted(classes),
            "skipped": [{"class": name, "why": why} for name, why in sorted(skipped.items())], "jvms": jvms,
            **({"sql": [sql_rows[k] for k in sorted(sql_rows)]} if sql_rows else {})}


def _forwarded(name: str, sites: list[tuple[int, str]]) -> list[int]:
    """The sites of a synthetic method that are the call it stands for: the ones naming the method it is named
    after (`name$default` and a bridge call `name`), else its only site (an accessor, `access$000`)."""
    same = [site for site, called in sites if called == name.removesuffix("$default")]
    return same or ([sites[0][0]] if len(sites) == 1 else [])


def _simple(name: str) -> str:
    """A class's name as its source writes it: `fx/Outer$Inner` is `Inner`."""
    return name.rpartition("/")[2].rpartition("$")[2]


def _properties(name: str) -> tuple[str, ...]:
    """The Kotlin property an accessor's name stands for: `getPercent` and `setPercent` for `percent` (or `URL`
    for `getURL`), `isOpen` for itself."""
    match = re.fullmatch(r"(get|set|is)([A-Z]\w*)", name)
    if not match:
        return ()
    rest = match.group(2)
    return (name,) if match.group(1) == "is" else (rest[0].lower() + rest[1:], rest)


def place(observed: dict, root: str, sources: list[str], text) -> tuple[list[dict], dict]:
    """The contract's sites from what the recorder saw (`read`) in the build at `root` ('' the project's), over the
    snapshot's Java and Kotlin `sources` (`text(rel)` their text), and what the placing says of itself: the sites
    `recorded`, `placed`, `ambiguous` (count and examples) and `unplaced` by cause (see the module docstring)."""
    from daodan.core import languages
    from daodan.core.edge_grading import callee_column
    files = [rel for rel in sources if inside(rel, root)]
    parsed, packages = {}, {}
    project = set(observed.get("classes") or ())

    def parse(rel: str) -> tuple[list[str], dict]:
        """The file's lines and its semantic facts, by the parser the snapshot's are from."""
        if rel not in parsed:
            content = text(rel) or ""
            try:
                result = languages.get_adapter("java" if rel.endswith(".java") else "kotlin").parse(content, rel)
                semantic = result.semantic if isinstance(result.semantic, dict) else {}
            except (ValueError, RecursionError):
                semantic = {}
            parsed[rel] = (content.split("\n"), semantic)
        return parsed[rel]

    def where(package: str, source: str, origin: str) -> str | None:
        """The file of the snapshot a class's `source` file is: the one of that name that declares its package,
        in the module the class was loaded from when two do."""
        named = []
        for rel in files:
            if posixpath.basename(rel) == source:
                if rel not in packages:
                    found = PACKAGE.search(text(rel) or "")
                    packages[rel] = found.group(1) if found else ""
                if packages[rel] == package.replace("/", "."):
                    named.append(rel)
        if len(named) > 1:
            parts = origin.split("/")
            module = "/".join(parts[:next((at for at, part in enumerate(parts) if part in ("target", "build")),
                                          len(parts))])
            named = [rel for rel in named if inside(rel, posixpath.join(root, module) if module else root)] or named
        return named[0] if len(named) == 1 else None

    def callee(entry: dict) -> dict:
        kind = "constructor" if entry["name"] == "<init>" else "lambda" if entry["lambda"] else "method"
        name = _simple(entry["class"]) if kind == "constructor" else entry["name"]
        rel, line, column = where(entry["package"], entry["source"], entry["from"]), entry["line"], None
        if rel is not None:
            wanted = "(lambda)" if kind == "lambda" else name
            spans = [tuple(item["span"]) for item in parse(rel)[1].get("declarations", ())
                     if item["kind"] in ("function", "method", "class") and item["name"] == wanted
                     and item["span"][0] <= line <= item["span"][2]]
            inner = [span for span in spans if not any(other != span and span[:2] <= other[:2] and other[2:] <= span[2:]
                                                      for other in spans)]
            if len(inner) == 1:
                line, column = inner[0][0], inner[0][1]
        file = rel or posixpath.join(root, entry["from"], entry["class"] + ".class")
        return {"kind": "project", "file": file, "line": max(line - 1, 0), "column": column, "name": name, "type": kind}

    found, ambiguous, unplaced = collections.defaultdict(dict), [], collections.Counter()
    for site in observed["sites"]:
        rel = where(site["package"], site["source"], site["from"])
        if rel is None:
            unplaced["no source file in the snapshot"] += 1
            continue
        if not site["line"]:
            unplaced["no line in the class file"] += 1
            continue
        lines, semantic = parse(rel)
        called = site["name"].removesuffix("$default")  # Kotlin's call of `name` that leaves arguments to defaults
        names = {_simple(site["owner"])} if called == "<init>" else {called}
        reads = set(_properties(called)) if rel.endswith(".kt") else set()
        at = set()
        for reference in semantic.get("references", ()):
            parts, span = reference.get("parts") or [], reference["span"]
            if parts and span[2] == site["line"] and span[2] <= len(lines) and (
                    parts[-1] in names if reference["kind"] == "call" else parts[-1] in reads):
                column = callee_column(lines[span[2] - 1], list(span), parts[-1])
                if column is not None:
                    at.add((column, parts[-1]))
        if len(at) != 1:
            if at:
                ambiguous.append(f"{rel}:{site['line']} {site['name']}")
            else:
                unplaced[NO_CALL] += 1
            continue
        [(column, name)] = at
        callees = found[(rel, site["line"] - 1, column, name)]
        for item in site["callees"]:
            item = callee(item)
            callees[json.dumps(item, sort_keys=True)] = item
        if site["outside"]:
            item = {"kind": "external", "module": site["owner"].replace("/", "."), "name": called,
                    **({"mock": True} if site["owner"] in project else {})}
            callees[json.dumps(item, sort_keys=True)] = item
    sites = [{"file": rel, "line": line, "column": column, "name": name, "role": "call",
              "callees": list(callees.values())} for (rel, line, column, name), callees in sorted(found.items())]
    return sites, {"recorded": len(observed["sites"]), "placed": len(observed["sites"]) - len(ambiguous)
                   - sum(unplaced.values()), "ambiguous": {"count": len(ambiguous),
                                                           "examples": sorted(set(ambiguous))[:EXAMPLES]},
                   "unplaced": dict(sorted(unplaced.items()))}


def place_protocol(observed: dict, root: str, sources: list[str], text) -> list[dict]:
    """Map observed JDBC `sql` rows to snapshot files under `root`."""
    raw_sql = observed.get("sql") or ()
    if not raw_sql:
        return []
    files = [rel for rel in sources if inside(rel, root)]
    packages: dict[str, str] = {}

    def where(package: str, source: str, origin: str) -> str | None:
        named = []
        for rel in files:
            if posixpath.basename(rel) == source:
                if rel not in packages:
                    found = PACKAGE.search(text(rel) or "")
                    packages[rel] = found.group(1) if found else ""
                if packages[rel] == package.replace("/", "."):
                    named.append(rel)
        if len(named) > 1:
            parts = origin.split("/")
            module = "/".join(parts[:next((at for at, part in enumerate(parts) if part in ("target", "build")),
                                          len(parts))])
            named = [rel for rel in named if inside(rel, posixpath.join(root, module) if module else root)] or named
        return named[0] if len(named) == 1 else None

    held: dict[tuple[str, int, str], dict] = {}
    for item in raw_sql:
        rel = where(item["package"], item["source"], item["from"])
        if rel is None or item["line"] <= 0:
            continue
        ev = {"kind": "sql", "file": rel, "line": item["line"], "sql": item["sql"]}
        if dynamic.well_formed_protocol_event(ev):
            held.setdefault((rel, item["line"], item["sql"]), ev)
    return [held[k] for k in sorted(held)]


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def _outcome(run: dict, code: str, log: str, suites: str, ended: str, memory: int = MEMORY) -> tuple[dict, list[dict]]:
    """One build's entry (`root`, `runner`, how its tests ended as `dynamic.TESTS` says) and its gaps, from the
    tests' exit code, their log and the counts of the JUnit XML reports this run wrote (Gradle's and Surefire's
    are of one format)."""
    counts = collections.Counter()
    for key, value in SUITE.findall(suites):
        counts[key] += int(value)
    if not counts["tests"] and run.get("tool") == SBT:
        for raw_line in log.splitlines():
            for prefix in ("Passed: Total ", "Failed: Total "):
                if prefix in raw_line:
                    fields = {}
                    for part in raw_line.partition(prefix)[2].split(","):
                        words = part.strip().split()
                        if len(words) == 1 and words[0].isdigit() and "Total" not in fields:
                            fields["Total"] = int(words[0])
                        elif len(words) == 2 and words[1].isdigit():
                            fields[words[0]] = int(words[1])
                    if {"Total", "Failed", "Errors", "Passed"} <= fields.keys():
                        counts["tests"] += fields["Total"]
                        counts["failures"] += fields["Failed"]
                        counts["errors"] += fields["Errors"]
    entry = {"root": run["root"], "runner": run["runner"], "state": "ran", "tool": run["tool"], "argv": run["argv"],
             "exit_code": int(code) if code.strip().isdigit() else None,
             **{key: counts[key] for key in ("tests", "failures", "errors", "skipped")}}
    command = f"{' '.join(run['argv'])} in {run['root'] or '.'}"
    tail = " | ".join(line.strip() for line in log.strip().splitlines()[-8:])[-600:]
    failed, tests, exit_code = counts["failures"] + counts["errors"], counts["tests"], entry["exit_code"]

    def gap(kind: str, detail: str) -> dict:
        return {"kind": kind, "path": run["root"], "detail": detail}

    gaps, stop = [], dynamic.stopped(exit_code, None, LIMIT)
    if exit_code is None:
        entry["state"] = "not_started"
        gaps.append(gap("tests_not_started", f"{command}: the run ended before the tests' exit ({ended})"))
    elif stop == "timeout":
        entry["state"] = "timeout"
        gaps.append(gap("tests_timeout", f"{command} did not end in {LIMIT} s: what ran until then is observed"))
    elif stop == "killed":  # the container's memory limit, or `timeout`'s KILL of a build that outlived its TERM
        entry["state"] = "killed"
        gaps.append(gap("tests_killed", f"{command} was killed before its end, at the container's memory limit "
                                        f"({memory / 2**30:g} GB) or {LIMIT} s: what ran until then is observed: "
                                        f"{tail}"))
    elif not tests and not (run.get("script") and exit_code == 0):  # a script's reports are its own
        entry["state"] = "no_tests" if exit_code == 0 else "not_started"
        gaps.append(gap("no_tests", f"{command} ran no test") if exit_code == 0 else
                    gap("tests_not_started", f"{command}: no test started (exit code {exit_code}): {tail}"))
    elif exit_code and not failed:
        gaps.append(gap("tests_not_started", f"{command} stopped (exit code {exit_code}) after {tests} tests: the "
                                             f"tests of some modules may not have started: {tail}"))
    if failed:
        gaps.append(gap("tests_failed", f"{command}: {failed} of {tests} tests failed, and a test that fails may stop "
                                        f"before its calls: {tail}"))
    said = [line.strip() for line in log.splitlines() if "DAODAN_RECORD_ERROR" in line]
    if said:
        gaps.append(gap("recorder_failed", f"{command}: the agent could not record in some JVM: {said[0][:300]}"))
    return entry, gaps


def observe(project: Path, planned: ObservationPlan, out_dir: Path, engine=None) -> Observation | ObservationFailure:
    """The planned runs, one container run per build over a copy of its folder, read back from `out_dir`:
    `{state, sites, runs, gaps, facts}`, `state` `ran`, `gap` (no container, or a JDK the image lacks: `cause`,
    `remedy`) or `failed` (the preparation failed: `cause`, `remedy`) when no build's tests ran; a build that did
    not run beside one that did is a run `not_started` with its `tests_not_started` gap. `facts` is what the
    recorder and the placing say of themselves."""
    from daodan.core import container
    from daodan.core.engine_tools import MAVEN_CENTRAL, maven_central_dir
    runs, out_dir = planned["runs"], Path(out_dir)
    if not runs:
        return {"state": "ran", "sites": [], "runs": [], "gaps": [], "facts": {}}  # the plan's gaps say why
    group, artifact, version = ASM[0].split(":")
    relative = f"{group.replace('.', '/')}/{artifact}/{version}/{artifact}-{version}.jar"
    try:
        asm = jvm.fetched(f"{MAVEN_CENTRAL}/{relative}", maven_central_dir() / relative, ASM[1])
    except container.Gap as gap:
        return {"state": "gap", "cause": gap.cause, "remedy": gap.remedy, "sites": [], "runs": [], "gaps": [],
                "facts": {}}
    carried = {f"{AGENT}/asm.jar": asm,
               **{f"{AGENT}/{path.name}": path for path in sorted(RECORD.iterdir()) if path.is_file()}}
    if any(run["tool"] == ANT for run in runs):  # Ant's distribution, unpacked by the preparation (`scripts`)
        try:
            carried[f"{preparation.IN}/{preparation.ANT[2]}"] = preparation.fetched(*preparation.ANT)
        except container.Gap as gap:
            return {"state": "gap", "cause": gap.cause, "remedy": gap.remedy, "sites": [], "runs": [], "gaps": [],
                    "facts": {}}
    if any(run["tool"] == SBT for run in runs):
        try:
            carried[f"{preparation.IN}/{preparation.sbt.ARCHIVE[2]}"] = preparation.fetched(*preparation.sbt.ARCHIVE)
        except container.Gap as gap:
            return {"state": "gap", "cause": gap.cause, "remedy": gap.remedy, "sites": [], "runs": [], "gaps": [],
                    "facts": {}}

    def text(rel: str) -> str:
        return _text(Path(project) / rel)

    def ran(attempt: dict) -> bool:
        return attempt.get("entry", {}).get("state") in dynamic.TESTS[:3]

    attempts = []  # per run started: its root, its entry or why it stopped, its gaps, sites and placing
    for number, run in enumerate(runs):
        if not run.get("script") and any(item["root"] == run["root"] and not item["script"] and ran(item)
                                         for item in attempts):
            continue  # the folder's other build ran the same tests
        work = out_dir / f"build-{number}"
        prepare, execute = scripts(run)
        prepare = jvm.raise_line(planned.get("toolchains"), run["root"], 8, "levels") + prepare
        extra_hosts = (*planned.get("declared", {}).get("hosts", ()),
                       *(preparation.NEEDS["sbt"]["hosts"] if run["tool"] == SBT else ()))
        codes: dict[str, str] = {}
        result, steps, back = jvm.run(Path(project) / run["root"] if run["root"] else Path(project), work, prepare,
                                      execute, memory=MEMORY, engine=engine,
                                      toolchains=jvm.for_tool(planned.get("toolchains"), run["tool"]),
                                      timeout=LIMIT + 300, inputs=carried,
                                      jdk=jvm.build_jdk(run, planned.get("toolchains")),
                                      hosts=extra_hosts, checkout=Path(project),
                                      on_status=lambda text: dynamic.capture_codes(codes, text))
        attempt = {"root": run["root"], "script": run.get("script", False), "gaps": [
            *result.get("gaps", []),
            *jvm.edited(steps, run["root"], "does not compile on the JDK it runs on", "its tests ran on a build")]}
        attempts.append(attempt)
        if result["state"] in ("gap", "failed"):
            failing = next((step for step in steps if step["returncode"]), steps[-1] if steps else {})
            tail = (failing.get("stderr_tail") or "").strip()[-800:]
            cause = result.get("cause") or "the container run failed"
            attempt["stopped"] = {"root": run["root"], "tool": run["tool"], "runner": run["runner"],
                                  "argv": run["argv"],
                                  "state": result["state"],
                                  "cause": f"{cause}: {tail}" if result["state"] == "failed" and tail else cause,
                                  "remedy": result.get("remedy")
                                  or f"see prepare.log and execute.log in {work / 'container'}"}
            continue
        if run["tool"] == "gradle" and not run.get("declared_in"):  # the Test tasks the preparation named
            run = {**run, "argv": [*run["argv"], *sorted(set(_text(back / "test-tasks.txt").split()))]}
        entry, own = _outcome(run, dynamic.read_code(back / "tests.code", codes), _text(back / "tests.log"),
                              _text(back / "suites.txt"), result["state"],
                              result.get("memory", MEMORY))
        observed = read(back / "calls")
        entry["jvms"] = observed["jvms"]
        attempt["entry"] = entry
        attempt["gaps"] += own
        command = f"{' '.join(run['argv'])} in {run['root'] or '.'}"
        if entry["tests"] and not observed["jvms"]:
            attempt["gaps"].append({"kind": "not_observed", "path": run["root"], "detail": f"{command}: "
                                    f"{entry['tests']} tests ran and no JVM recorded a call: the build starts its "
                                    "test JVMs without JAVA_TOOL_OPTIONS"})
        if observed["skipped"]:
            first = observed["skipped"][0]
            attempt["gaps"].append({"kind": "classes_unrecorded", "path": run["root"], "detail":
                                    f"{len(observed['skipped'])} classes ran as built, unrecorded: the agent could "
                                    f"not rewrite them ({first['class']}: {first['why'][:200]})"})
        attempt["observed"] = observed
        attempt["sites"], attempt["said"] = place(observed, run["root"], planned.get("sources") or [], text)
        attempt["protocol_events"] = place_protocol(observed, run["root"], planned.get("sources") or [], text)
    # Where a folder's tests ran, the other build's attempt there says nothing of what they call.
    done = {item["root"] for item in attempts if ran(item) and not item["script"]}
    attempts = [item for item in attempts if item["root"] not in done or item["script"] or ran(item)]
    sites = [site for item in attempts for site in item.get("sites", ())]
    protocol_events = list({
        json.dumps(ev, sort_keys=True): ev
        for item in attempts for ev in item.get("protocol_events", ())
    }.values())
    entries = [item["entry"] for item in attempts if "entry" in item]
    gaps = [gap for item in attempts for gap in item["gaps"]]
    stopped = [item["stopped"] for item in attempts if "stopped" in item]
    facts = {"jvms": 0, "skipped": 0, "recorded": 0, "placed": 0, "ambiguous": {"count": 0, "examples": []},
             "unplaced": collections.Counter()}
    for item in attempts:
        if "said" not in item:
            continue
        observed, said = item["observed"], item["said"]
        facts["jvms"] += observed["jvms"]
        facts["skipped"] += len(observed["skipped"])
        for key in ("recorded", "placed"):
            facts[key] += said[key]
        facts["ambiguous"]["count"] += said["ambiguous"]["count"]
        facts["ambiguous"]["examples"] = (facts["ambiguous"]["examples"] + said["ambiguous"]["examples"])[:EXAMPLES]
        facts["unplaced"].update(said["unplaced"])
    if not entries:
        first = next((item for item in stopped if item["state"] == "gap"), stopped[0])
        return {"state": first["state"], "cause": first["cause"], "remedy": first["remedy"], "sites": [], "runs": [],
                "gaps": gaps, "facts": {}}
    for item in stopped:
        entries.append({"root": item["root"], "runner": item["runner"], "state": "not_started", "tool": item["tool"],
                        "argv": item["argv"]})
        gaps.append({"kind": "tests_not_started", "path": item["root"],
                     "detail": f"the {item['tool']} build in {item['root'] or '.'} did not run its tests: "
                               f"{item['cause']}"})
    if facts["ambiguous"]["count"]:
        gaps.append({"kind": "sites_ambiguous", "detail": f"{facts['ambiguous']['count']} observed call sites share "
                     "their line with another call of the same name, so the reference each answers is unknown and "
                     f"they are not placed: {', '.join(facts['ambiguous']['examples'][:3])}"})
    facts["unplaced"] = dict(sorted(facts["unplaced"].items()))
    completed = {entry["root"]: entry["tool"] for entry in entries
                 if entry["state"] == "ran" and entry.get("exit_code") == 0}
    equivalent = [index for index, run in enumerate(runs) if run["root"] in completed
                  and run["tool"] != completed[run["root"]] and not run.get("script")]
    return {"state": "ran", "sites": sites, "runs": entries, "gaps": gaps, "facts": facts,
            **({"protocol_events": protocol_events} if protocol_events else {}),
            **({"equivalent_completed": equivalent} if equivalent else {})}
