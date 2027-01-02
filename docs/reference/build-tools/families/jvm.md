# JVM build tools

The family of the build tools that run on a Java virtual machine: [Maven](../maven.md), [Gradle](../gradle.md),
[sbt](../sbt.md), [Apache Ant](../ant.md) and the [Clojure CLI](../clojure-cli.md). This page states once what they
share; each card keeps only its tool's differences. Every one of them runs project code (build scripts, plugins, a
build definition), so each runs only in Daodan's container
([ADR](../../../adr/2026-12-11-run-project-code-only-in-daodans-container.md)).

The problems met with these tools, the rule that holds today and the tests to run when one changes are in the
[tool playbook](../../tool-playbook.md#jvm).

## Recognition

Step 3 (`recognize_stack`) names the build tools of the stack. `daodan/data/build-tools.json` maps a stack id to the
pre-map sources that model it: `"gradle": ["gradle"]` and `"maven": ["maven"]`. A source that file names runs only
when the stack found its tool; a source it does not name runs on every project that holds its manifest. The `sbt`,
`ant`, `clojure` and `jvm-files` sources are not named there.

## The JDK

- **The image's JDK.** Eclipse Temurin JDK `17.0.21+9` (`TEMURIN` in `daodan/core/preparation/base.py`) comes into the
  container as a verified input and is unpacked into the state volume (`UNPACK_JDK`) before anything runs Java.
- **One JDK per build.** `build_jdk` in `daodan/core/preparation/jvm.py` chooses the JDK a Gradle or Maven build runs
  on from the `java` toolchains the pre-map states for the build's folder: the newest one above 17, or 17 of a vendor
  other than Temurin. In step 7 a Maven build whose poms state a level under 17 (and no `release`) runs on that
  level, 8 at least. Without a stated JDK the build runs on the image's. A start, build or declared test of the
  step 7 runner takes first the exact version a runtime file of the build's folder pins (`.java-version`,
  `.tool-versions`, `mise.toml`, `.mise.toml`, the daemon properties; `jvm_build`).
- **A declared JDK is installed by mise.** The preparation installs the chosen JDK with mise, by vendor and version
  (`JDK_VENDORS`, `mise_version`); see the
  [ADR](../../../adr/2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md). A range, or a vendor mise does not
  carry, is a `toolchain_unavailable` gap and the build runs on the image's JDK.
- **Other Gradle toolchains.** Each other JDK a Gradle script asks for (major 8 or above) is installed the same way.
  Gradle finds its toolchains among the image's JDK and the installed ones and downloads none: the scripts write
  `org.gradle.java.installations.paths` and `auto-download=false` into Gradle's user home.
- **A JDK named by an error.** A build that fails with words asking for a newer JDK, or the same major of another
  vendor, runs once more on that JDK, with a `jdk_from_build_error` gap; a second run is never followed by a third.
- The environment line of sbt and of the Clojure CLI (`ENV`) sets `JAVA_HOME` to the image's JDK.

## Official distributions and wrappers

Gradle and Maven come only from verified official distributions
([ADR](../../../adr/2026-12-23-verify-gradle-and-maven-wrappers-and-resolve-unwrapped-builds.md)).

- Step 4 uses detected declarations or the latest stable release.
- Steps 5 and 7 follow the wrapper (`wanted`, `builders` in `daodan/core/preparation/jvm.py`): the `distributionUrl`
  of `gradle/wrapper/gradle-wrapper.properties` or `.mvn/wrapper/maven-wrapper.properties`, read with the properties
  grammar as `java.util.Properties` reads it; without a wrapper, use the project request or latest stable release. A wrapper whose
  `distributionUrl` the grammar does not read is a gap.
- A Gradle URL must be `https://services.gradle.org/distributions/gradle-<version>-(bin|all).zip`; a Maven URL must be
  `apache-maven-<version>-bin.zip` on `repo.maven.apache.org` or `repo1.maven.org`. Any other site raises a gap and
  nothing is fetched from it.
- The archive is downloaded on the host and checked against the wrapper's `distributionSha256Sum`; without one, against
  the `.sha256` Gradle publishes or the `.sha1` Maven Central publishes.
- In the container the project's `gradlew` or `mvnw` is replaced by a two-line script that calls the verified tool, so
  no build downloads a distribution.

sbt, Ant and the Clojure CLI are pinned archives with a SHA-256 each (`ARCHIVE` in their file of
`daodan/core/preparation/`).

## Step 4: the model

Each tool has a model source in `daodan/core/premap/` that asks the tool itself (see its card). All run through
`daodan/core/container_runner.py`: the tool's setup first, then each command with `-Duser.home=$HOME` added to
`JAVA_TOOL_OPTIONS` (`JAVA_USER_HOME`), with a time limit of 1,800 s.

`premap/jvm_files.py` (source `jvm-files`) reads, without running anything, what the files of a Gradle or Maven build
declare: the wrapper and its version, the Java levels and the `kotlin-maven-plugin` version of a pom, the JDK of
`gradle/gradle-daemon-jvm.properties`, and the packages a pom, a Gradle script or `gradle/libs.versions.toml` names.
The properties grammar identifies each wrapper and daemon setting, including its line; a line it does not read is a
`manifest_unreadable` gap, and the settings it read stand. Wrapper configuration belongs to the unit that the
corresponding model supplies. The fast scan can report the tool version on its own. A toolchain value it cannot resolve
is a `toolchain_undeclared` gap; so is the Java version of a Gradle build with settings and no daemon JVM file, at the
build's folder, until Gradle's model configures the build and answers for it (`covers`). A pom dependency or plugin
with no version takes the one its `dependencyManagement` or `pluginManagement` section writes. In a Gradle script a
call by a bare name in a `dependencies` or `constraints` block names a configuration, except DependencyHandler's own
methods (`create`, `module`, `components`, `registerTransform` and the like) and `print`; a dependency that is no
literal coordinate, no use of the `libs` catalog and no project or file dependency (a map, an interpolated group or
name, another catalog, a helper such as `kotlin("test")`) is one `manifest_partial` gap per script, with its lines, in
both scans, and so is one inside a condition, a loop or a function, whose literal coordinates are packages all the same
([cases](../gradle.md#fast-scan)): Gradle's model states only the platforms among a project's dependencies. An
interpolated version is read as no version.

## Restore and network

- The JVM gets no proxy property and Maven no proxy in its settings: a Java tool reaches the run's proxy like any
  program, with nothing set ([Container and egress](../../../architecture/services/container-and-egress.md#forwarding-rules)).
- `JAVA_USER_HOME` (`preparation/base.py`) adds `-Duser.home=$HOME` to `JAVA_TOOL_OPTIONS`. The JVM takes `user.home`
  from the password database, where the run's user has no entry, so without it Maven's repository and Gradle's home
  would not follow `HOME`.
- `RESTORES` in `preparation/jvm.py` holds the restore commands of Gradle, Maven and the Clojure CLI. The sbt and
  Clojure specialists build the restore line of a module themselves (`restores`). Ant has no restore.
- Registries opened without asking: `READ_ONLY` (`repo1.maven.org`, `repo.maven.apache.org`, `dl.google.com`,
  `maven.google.com`, `jcenter.bintray.com`), plus Gradle's plugin portal for a Gradle build. A host beyond the
  registries passes `egress.preflight`: one nobody decided stops the run until the person answers
  ([ADR](../../../adr/2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)).
- Both phases of a run are behind the same proxy. In the observed tests of step 7 the test commands of Gradle and
  Maven carry the tool's offline option (`--offline`, `-o`): the execution reads the caches the preparation filled.
  A command of the step 7 runner (`jvm_started`) carries no offline option.

## Step 5: analyzers

Two analyzers, both with `NEEDS_CONTAINER = True`, share `daodan/core/indexers/jvm.py`:

| Analyzer | Module | Languages | Unit kinds it builds |
| --- | --- | --- | --- |
| `scip-java` `0.14.2` | `indexers/java.py` | Java | `gradle-project`, `maven-module` |
| `scip-kotlin` | `indexers/kotlin.py` | Kotlin | `gradle-project`, `maven-module` |

- scip-java's classpath is 26 jars of Maven Central, each pinned by SHA-256 (`CLASSPATH`).
- Each build folder is indexed in a container run of its own: restore, the build, `scip-java index` in the
  preparation; the read of the build's output in the execution.
- Java and Kotlin are built only with Gradle and Maven. For an `sbt-project` (and Bazel) the result is `unavailable`
  with the cause "built with sbt: Daodan builds Java and Kotlin only with Gradle and Maven"; with no Gradle or Maven
  build in the pre-map (an Ant or Clojure project) it is `unavailable` with "no Gradle or Maven build in the pre-map".
- scip-java's compiler plugin runs on javac 17 or newer. A build that states an older Java is a `jdk_unsupported`
  gap. A build that gives no index gets one declared second attempt, said by a `build_edited` gap.
- Under Kotlin, a standalone session of the Kotlin Analysis API (`KotlinAsk.kt`, jars pinned in
  `daodan/core/engine_tools.py`) settles overloads across compile tasks; its failure is an `analysis_failed` gap.

How the indexes become edges is owned by [step 5](../../../architecture/steps/05-link-calls.md).

## Step 7: tests and starts

**Observed tests.** `daodan/core/dynamic/jvm.py` is the observer `dynamic-record-jvm` for Java and Kotlin. Its
recorder is a Java agent (`daodan/core/dynamic/jvm_record/`), built in the preparation by the image's JDK with ASM
`9.11.1` (one jar pinned by SHA-256) and attached through `JAVA_TOOL_OPTIONS`
(`-javaagent:…/agent.jar=out=$OUT/calls,root=$WORK`), so the project is not changed
([ADR](../../../adr/2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)).

- It runs the tests of Gradle, Maven, Ant and sbt builds; the Clojure CLI has no observed tests.
- One container run per build: the preparation compiles the tests with the registries open; the execution runs them
  offline under `timeout -k 30 3600`.
- A `tests` entry of the pre-map that runs the build's runner replaces the convention; the options of `OPTIONS` it
  lacks are added.
- Counts come from the JUnit XML reports the run wrote (`TEST-*.xml`).

**Builds and starts.** `daodan/core/dynamic/runner.py` runs a module's build, start and declared tests. A Gradle or
Maven command is wrapped by `jvm_started` (the chosen JDK, the build tools on `PATH`, `-Dorg.gradle.daemon=false`);
sbt and Clojure commands get their specialist's environment line (`ENV`). Ant has none: its setup links `ant` into
the tools' `bin` folder.

## Shared gaps

| Gap | Where | Cause |
| --- | --- | --- |
| `model_failed` | step 4 | the tool's model command failed |
| `toolchain_undeclared`, `toolchain_unavailable` | steps 4, 5 and 7 | a JDK version is not stated, or cannot be installed |
| `jdk_from_build_error` | steps 4, 5 and 7 | the build named a JDK in its error and ran again on it |
| `jdk_unsupported`, `build_edited`, `build_input_missing`, `implementations_both_ways` | step 5 | see above and `indexers/java.py` |
| `no_tests`, `tests_not_started`, `tests_failed`, `tests_timeout`, `tests_killed` | step 7 | how the tests ended |
| `not_observed` | step 7 | tests ran and no JVM recorded a call: the build starts its test JVMs without `JAVA_TOOL_OPTIONS` |
| `classes_unrecorded`, `recorder_failed`, `sites_ambiguous` | step 7 | the agent could not rewrite a class, could not record, or two calls of one name share a line |

Every kind is defined in [gap kinds](../../gap-kinds.md).

## CPU and memory in the container

**What the JVM counts.** Every script of `preparation/jvm.py` (`HEAD`) exports
`JAVA_TOOL_OPTIONS="-XX:MaxRAMPercentage=80.0 -XX:+UseContainerSupport -Duser.home=$HOME"`: each JVM of a Gradle or
Maven build, in steps 5 and 7, sizes its heap from the container's memory limit, not the machine's: the JVM reads
the limit itself, and no parameter carries the memory. Where the run has its shape's CPUs (`DAODAN_CPUS`), the same
variable gets `-XX:ActiveProcessorCount=$DAODAN_CPUS`, the CPUs HotSpot sizes its pools by, and
`-Dorg.gradle.workers.max=$DAODAN_CPUS`, Gradle's worker pool, which Gradle sizes apart. These reach every version
alike, so the family has no `VERSION_RULES` (the register is
[Version rules: how they are maintained](../../../upstream-gaps.md#version-rules-how-they-are-maintained)).

**Fixed heaps.** Where a step sets a heap, it is a constant under the least memory of its run (below), so it
needs no shape:

| Where | Setting |
| --- | --- |
| step 4, Maven | `MAVEN_OPTS=-Xmx512m` |
| step 4, Gradle | `GRADLE_OPTS=-Xmx512m` |
| sbt, every step | `SBT_OPTS=-Xmx1g JAVA_OPTS=-Xmx1g` |
| step 5, Kotlin Analysis API | `-Xmx1g` to compile `KotlinAsk.kt`, `-Xmx3072m` to run it (`ASK_HEAP_MB`) |

**The container's memory.** The limit is the larger of the tool's least and what the host gives from its free memory
(`container.granted`; [ADR](../../../adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md)):

| Run | Least |
| --- | --- |
| step 4, Gradle and sbt | 3 GB |
| step 4, Maven, Ant, Clojure CLI | 2 GB |
| step 5, `scip-java` | 2 GB (`MIN_FREE`) |
| step 5, `scip-kotlin` | 5 GB (`MIN_FREE`) |
| step 7, observed tests | 4 GB (`MEMORY`) |
| step 7, builds and starts | the project's shape (`runner.shape`), passed exactly |

**CPUs.** `run` in `indexers/jvm.py`, which steps 5 and 7 share, passes no CPU limit to the container. In the step 7
runner the script pins itself, with `taskset`, to the CPUs of the shape (`DAODAN_CPUS`); the processes it starts
inherit that affinity. A JVM run allows 4,096 processes (`PIDS`).

**A process killed for memory.**

- Step 4: each answer carries the limit the run had (`memory`); a command killed at it (exit 137 outside `timeout`,
  or no exit status, the first only where the kill ended the run's shell) is a `model_failed` gap on its folder whose
  cause names that limit in GB.
- Step 5: every phase log ends with the container's memory peak (`DAODAN_PEAK`, from cgroup `memory.peak`), kept as
  `peak_mb` on each run. A stage whose log says it ran out of memory stops the heavier analyzers after it, with the
  remedy to close programs and analyze again
  ([ADR](../../../adr/2026-12-11-run-analyzers-lightest-first-and-stop-heavier-ones-after-an-out-of-memory.md)).
- Step 7, observed tests: exit code 137 is the `tests_killed` gap, which names the memory limit in GB and the time
  limit; what ran until then stays observed.
- Step 7, builds and starts: a kernel kill counted during a step is the `memory_limit_reached` gap, with the limit, the
  CPUs the step had and the remedy to give the project's containers more memory.

## Code

- `daodan/core/preparation/jvm.py`, `jvm_progress/`, `sbt.py`, `ant.py`, `clojure.py`, `base.py`
- `daodan/core/premap/jvm_files.py` and one source per tool
- `daodan/core/indexers/jvm.py`, `java.py`, `kotlin.py`, `KotlinAsk.kt`; `daodan/core/engine_tools.py`
- `daodan/core/dynamic/jvm.py`, `jvm_record/`, `runner.py`
- `daodan/core/container_runner.py`
