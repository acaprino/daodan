"""scip-java for Java and Kotlin: the image, the two phases and the container run both languages share.

scip-java reads what the build compiles: it runs Maven or Gradle with its compiler plugins, and a build runs
the project's build scripts and plugins. So the build happens only in a container (`container.run_in_container`,
`docs/architecture/services/container-and-egress.md`, «Contract»), never on the host: without a container
the language is `unavailable`, with the gap's cause and remedy.

- Image: `IMAGE`, the base every language shares (`preparation.IMAGE`), pinned by digest; the engine pulls it on
  first use and keeps it. Temurin's JDK 17 (`preparation.TEMURIN`) comes as an input like the build tools and is
  unpacked into the state volume, linked where the scripts look for it (`preparation.UNPACK_JDK`), before
  anything runs Java. Another JDK a build asks for, the preparation installs; one it cannot is `unavailable`
  with that cause (`judged`).
- What the image lacks, Daodan downloads on the host into the shared directory, verified, and the copy carries
  into the container (`tools`): scip-java's classpath at `VERSION`, each jar pinned by sha256, and the build tool
  the project asks for. The wrapper's `distributionUrl` names it (`gradle/wrapper/gradle-wrapper.properties`,
  `.mvn/wrapper/maven-wrapper.properties`), checked with its `distributionSha256Sum`, else with the checksum
  the distribution site publishes; without a wrapper, `GRADLE` or `MAVEN`. A wrapper that names another site is
  `unavailable`, and nothing is fetched from it. In the container the wrapper only calls that tool, so no build
  downloads a distribution.
- Preparation, on a network that reaches only `registries` through the operation's proxy: the steps of
  `preparation` (the JVM's home at `HOME`, a JDK the pre-map states above the image's installed by mise, the Android
  SDK packages it states installed by Google's sdkmanager after its licences are accepted as a CI accepts them,
  `ANDROID_HOME` in both phases, the restore of the dependencies with Gradle's or Maven's own command), then the
  build and `scip-java index`. The build
  downloads the project's dependencies and its Gradle plugins; its scripts run there and stay in the container
  (spec, section 4). What a step could not do (`preparation.log_gaps`) is a gap of
  the contract, and the build goes on.
- Execution, behind the run's proxy, from the same image: what reads the build's output, and every output copied
  under `OUT`, which comes back into `<work_dir>/container/out`. What the preparation keeps for it lies in the
  operation's volumes (`container.STATE`): scip-java and the build tools, `HOME` with the dependency caches
  (the JVM and Gradle are pointed there too), and the index under `KEPT`, copied into `OUT` first. What the execution
  does after that copy is not the index: cut at its time limit there, the index is read and the rest is a gap
  (`came_back`).

A phase is one bash script (`script`). Each step prints `DAODAN_STEP` lines into the phase log, read back by
`steps` as the runs of the contract, with the container's memory peak (cgroup `memory.peak`).

Container runs receive the memory and CPU budget `preparation.resources(preparation.jvm, ...)` grants (`pids=PIDS`);
`preparation.jvm.HEAD` configures HotSpot with `-XX:MaxRAMPercentage=80.0 -XX:+UseContainerSupport` and, when
`DAODAN_CPUS` is set, `-XX:ActiveProcessorCount=$DAODAN_CPUS -Dorg.gradle.workers.max=$DAODAN_CPUS` so heap and
worker pools follow the container's shape. Past its heap the JVM fails with `OutOfMemoryError`; past the cgroup limit
the kernel kills it (`memory_limit_reached`).
"""
from __future__ import annotations

import collections
import posixpath
import re
import shlex
import shutil
from pathlib import Path
from typing import Callable

from daodan.core import code_graph
from daodan.core import preparation
from daodan.core.paths import inside
from daodan.core.preparation import jvm as jvm_prep

VERSION = "0.14.2"  # org.scip-code:scip-java, released 2026-11-12
IMAGE = preparation.IMAGE
JDK = jvm_prep.JDK
# The classpath coursier 2.1.24 resolves for org.scip-code:scip-java:0.14.2 (14 November 2026), from Maven Central.
CLASSPATH = (
    ("org.scip-code:scip-java:0.14.2", "77c9d643438dab356b0e760f8f427ea29d092a81cfc55591719a66772c19909a"),
    ("org.scip-code:scip-aggregator:0.14.2", "0e49cf8ffa802879176097d1c5fcd9513a66a42c0985c4ff631fd596b6d38ece"),
    ("org.scip-code:scip-kotlin-analysis:0.14.2", "f85fda876b4cabba91a6b602f15af56e0312ccf8f44fa5f3e18a9b8f993d3849"),
    ("com.github.ajalt.clikt:clikt-jvm:5.1.0", "75c330967db15a5c591fba69fc3b18ffb68271d54f90f21c1c9c52e86faeb9d6"),
    ("org.jetbrains.kotlin:kotlin-stdlib:2.4.21", "bd8250210584cb659847dce9cda660f8e9906e5def7fbebcea93dc6dcb6a88a3"),
    ("org.jetbrains.kotlinx:kotlinx-serialization-json-jvm:1.13.0",
     "389b0dd9b4b952db889c160a2478b1cbe54680804f5315756108389dbe9df251"),
    ("org.scip-code:scip-java-bindings:0.10.0", "fd3c27dabf59eab60be774ba228d38d94e01379c0790a8a66916d9ca5e8568d8"),
    ("org.scip-code:scip-shared:0.14.2", "8c58e069af784b178347849f9b0e127781d9070210201ac6617947ace4f895be"),
    ("org.scip-code:scip-kotlin-bindings:0.10.0", "cc65444c07dc9f7a1c1ad55313975cd6141ba76e9d956f1c26c4b96ef94acab1"),
    ("org.jetbrains.kotlin:kotlin-compiler:2.4.0", "66e73eacd619c9beb7c22042117af36b443529c4d80237ee82cc4b2acb6f3d0b"),
    ("com.github.ben-manes.caffeine:caffeine:3.3.1",
     "1f916d052a3f8c0c10951f343f043f176ff2d3c2f9e380e15f0be673c5e67c48"),
    ("org.jetbrains.kotlinx:kotlinx-collections-immutable-jvm:0.5.2",
     "6d7f84d544644fa857bba83292820cdb1e0dae408fa41d2dced903d290286463"),
    ("com.github.ajalt.clikt:clikt-core-jvm:5.1.0", "7f78049fa8159bac05ce09ddef4313248d4cad0014a744214c1150d14e3661e7"),
    ("com.github.ajalt.mordant:mordant-jvm:3.0.2", "9ed3b976fcccc78da746d49866fa8ebb8f10530a93c544ea0420259a607dd95e"),
    ("org.jetbrains:annotations:13.0", "ace2a10dc8e2d5fd34925ecac03e4988b2c0f851650c94b8cef49ba1bd111478"),
    ("org.jetbrains.kotlinx:kotlinx-serialization-core-jvm:1.13.0",
     "db2eb98f585a408970ce726af9dfbaccbdfe5df498ccd9dba9918d208974302d"),
    ("com.google.protobuf:protobuf-java:4.34.2", "780e269712d59ae34b87b702ce26aede7982804299dd56a65aa84bda6c145268"),
    ("com.google.protobuf:protobuf-kotlin:4.34.2", "6ceb1f0f7071682a424cf72983bb08b72b775eec3ff4afbc87a48c0060baf6e8"),
    ("org.jspecify:jspecify:1.0.1", "070d75f261fe4c5b8202508366715f7f2d4660f88c8ef7e6d3575e48c9683b66"),
    ("com.google.errorprone:error_prone_annotations:2.50.0",
     "4667724877f1d37a689202da191e23efa7657c62eef93ccdac406eccfe5cdd0a"),
    ("com.github.ajalt.mordant:mordant-core-jvm:3.0.2",
     "651c3bd74ff4e98db4d58e3dcf4b14e8099ee0d220e672f571f8cfeee4493905"),
    ("com.github.ajalt.mordant:mordant-jvm-jna-jvm:3.0.2",
     "41063442c8891b2774536a9b87a5062a7fd20e6f1949974c6da72f49472d6f4d"),
    ("com.github.ajalt.mordant:mordant-jvm-ffm-jvm:3.0.2",
     "10224784125c9f1782c1d4f1d38f3d54236fcc55c030a2ad00cbe4306e162ba4"),
    ("com.github.ajalt.mordant:mordant-jvm-graal-ffi-jvm:3.0.2",
     "6dd4bebc164aeacddacc8f98e8f871e00fd21ce7bc2eb0d18230ea83bddfc86a"),
    ("com.github.ajalt.colormath:colormath-jvm:3.6.0",
     "59f741adfe62053066782d8b1a45afd06685a4bc64b33277e54876b993ed885c"),
    ("net.java.dev.jna:jna:5.14.0", "34ed1e1f27fa896bca50dbc4e99cf3732967cec387a7a0d5e3486c09673fe8c6"),
)
GRADLE = jvm_prep.GRADLE
MAVEN = jvm_prep.MAVEN
GRADLE_SITE = jvm_prep.GRADLE_SITE
MAVEN_SITE = jvm_prep.MAVEN_SITE
READ_ONLY = jvm_prep.READ_ONLY
PLUGIN_PORTAL = jvm_prep.PLUGIN_PORTAL
LIB, TOOLS, KEPT, OUT = "/daodan/state/scip-java/lib", jvm_prep.TOOLS, jvm_prep.KEPT, "/daodan/out"
ENV = {"TERM": "dumb"}
PIDS = jvm_prep.PIDS

# scip-java's index of the build, which the analyzers' scripts run (`scip_index`). A Gradle build runs scip-java's
# own tasks (its command when none is given) with Daodan's init script, in the phase's temporary folder:
# - `SCIP_GRADLE` leaves in each project's `scipCompileAll` only the tasks the project has. scip-java 0.14.2's Gradle
#   plugin names compileKotlinJvm and compileTestKotlinJvm in every Kotlin Multiplatform project, with or without a
#   jvm() target (ScipGradlePlugin.java, `triggers`), and Gradle stops on a name the project lacks: kotlinconf's
#   app/adminApp, JavaScript only, "Task with name 'compileKotlinJvm' not found in project ':app:adminApp'".
# - `ANDROID_GRADLE`, with the SDK the preparation installed (ANDROID_HOME), also runs each project's debug variant
#   compiles, main and unit tests: the plugin puts no Android task in `scipCompileAll` (scip-java issue 177, closed
#   as not planned), though it adds its javac plugin to every JavaCompile task of an Android project and dumps the
#   configuration of every KotlinCompile task.
# A Maven build writes its targetroot outside target/ (`MAVEN_TARGETROOT`, scip-java's `--targetroot`): scip-java
# runs `mvn clean verify`, and a root pom that aggregates its modules without being their parent is built last, so
# its `clean` deletes target/scip-targetroot, the default, after the modules wrote it (Bank of Anthos, T0.B.2:
# scip-java exits 0 with no index). Gradle's default, build/scip-targetroot, stays.
SCIP_GRADLE = r'''gradle.projectsEvaluated {
    gradle.rootProject.allprojects { project ->
        def all = project.tasks.findByName('scipCompileAll')
        if (all != null) {
            all.setDependsOn(all.dependsOn.flatten().findAll {
                !(it instanceof CharSequence) || project.tasks.findByPath(it.toString()) != null
            })
        }
    }
}
'''
ANDROID_GRADLE = r'''allprojects { project ->
    project.tasks.register('daodanAndroidCompile') { task ->
        task.dependsOn(project.tasks.matching { it.name ==~ /compile\w*Debug(UnitTest)?Sources/ })
    }
}
'''
SCIP_INDEX = r'''scip_index() {
  if [ "${DAODAN_TOOL:-gradle}" = gradle ] && { [ -f build.gradle ] || [ -f build.gradle.kts ] \
      || [ -f settings.gradle ] || [ -f settings.gradle.kts ]; }; then
    local init="${TMPDIR:-/tmp}/daodan-scip.gradle"
    set -- clean scipPrintDependencies scipCompileAll
    cat > "$init" <<'GRADLE'
@SCIP_GRADLE@GRADLE
    if [ -n "${ANDROID_HOME:-}" ]; then
      cat >> "$init" <<'GRADLE'
@ANDROID_GRADLE@GRADLE
      set -- "$@" daodanAndroidCompile
    fi
    step index "$SCIP_JAVA" index --output "$OUT/index.scip" ${DAODAN_TOOL:+--build-tool=$DAODAN_TOOL} \
      -- "$@" --init-script "$init"
  else
    step index "$SCIP_JAVA" index --output "$OUT/index.scip" ${DAODAN_TOOL:+--build-tool=$DAODAN_TOOL} \
      --targetroot "$MAVEN_TARGETROOT"
  fi
}
'''.replace("@SCIP_GRADLE@", SCIP_GRADLE).replace("@ANDROID_GRADLE@", ANDROID_GRADLE)

HEAD = jvm_prep.HEAD
ON_PATH = jvm_prep.ON_PATH
PREPARE = jvm_prep.PREPARE
# Under Maven scip-java indexes Java only (its getting-started table: Maven, Kotlin no). After its build, the
# Kotlin Analysis API indexer it ships reads each module's Kotlin files, as scip-java does after a Gradle build:
# the files in the source folders Maven's own model gives the module (the pre-map's, `DAODAN_MODULES`: a line per
# module, its folder, a tab, its source folders joined by `:`), with the module's classpath (Maven's own
# `dependency:build-classpath` and the reactor's compiled classes), into the build's targetroot. Each module's
# files are written as a compile task (`kotlin.tasks`) under `$1`; the caller aggregates the targetroot again.
# It returns 1, and runs nothing, when no module has a Kotlin file.
MAVEN_KOTLIN = r'''maven_kotlin() {
  local configs=$1 targetroot="$MAVEN_TARGETROOT" tab compiled module roots name list classpath
  tab=$(printf '\t')
  mkdir -p "$configs"
  printf '%s\n' "${DAODAN_MODULES:-}" | while IFS="$tab" read -r module roots; do
    name=$(printf %s "$module" | tr -c 'A-Za-z0-9.\n' _)
    printf '%s\n' "$roots" | tr : '\n' | while read -r root; do
      [ -n "$root" ] && [ -d "$WORK/$root" ] && find "$WORK/$root" -type f -name '*.kt'
    done | sort -u > "$configs/maven-$name.list"
    [ -s "$configs/maven-$name.list" ] || rm -f "$configs/maven-$name.list"
  done
  ls "$configs"/*.list >/dev/null 2>&1 || return 1
  mkdir -p "$targetroot"
  step classpath mvn -q --batch-mode dependency:build-classpath -Dmdep.outputFile=target/daodan-classpath.txt \
    -Dmdep.includeScope=test
  compiled=$(find "$WORK" -type d \( -path '*/target/classes' -o -path '*/target/test-classes' \) | sort | paste -sd: -)
  printf '%s\n' "${DAODAN_MODULES:-}" | while IFS="$tab" read -r module roots; do
    name=$(printf %s "$module" | tr -c 'A-Za-z0-9.\n' _)
    list="$configs/maven-$name.list"
    [ -f "$list" ] || continue
    classpath=$compiled
    [ -f "$WORK/$module/target/daodan-classpath.txt" ] && classpath="$classpath:$(cat "$WORK/$module/target/daodan-classpath.txt")"
    { echo "sourceroot $WORK"; printf '%s\n' "$classpath" | tr : '\n' | sed '/^$/d;s/^/classpath /'
      sed 's/^/source /' "$list"; } > "$configs/maven-$name.txt"
    step kotlin xargs -d '\n' -a "$list" java $JAVA_OPTS -classpath "/daodan/state/scip-java/lib/*" \
      org.scip_code.scip_java.kotlin_analysis.MainKt --sourceroot "$WORK" --targetroot "$targetroot" \
      --classpath "$classpath" < /dev/null
    rm -f "$list"
  done
  return 0
}
'''
PREPARE += MAVEN_KOTLIN + SCIP_INDEX
# A Gradle build whose scripts state a Java the JDK it runs on does not compile, or scip-java's compiler plugin does
# not load on (`raise_line`): `raise_levels` writes an init script, which every later Gradle of the run reads. It
# raises to 8 the source and target of a JavaCompile task that states less; with DAODAN_RAISE=all, the analyzers',
# it also replaces a toolchain under the JDK the build runs on by that JDK, compiling for the level the toolchain
# was (8 at least; with Kotlin for the JDK's, as Kotlin compiles for its toolchain and refuses a Java task that
# targets another). Each change is printed as `DAODAN_RAISED "..."`, which `steps` reads.
RAISE_LEVELS = r'''raise_levels() {
  mkdir -p "$GRADLE_USER_HOME/init.d" && cat > "$GRADLE_USER_HOME/init.d/daodan-levels.gradle" <<'GRADLE'
allprojects { project ->
    project.afterEvaluate {
        def java = project.extensions.findByType(JavaPluginExtension)
        if (java == null) return
        def runsOn = JavaVersion.current().majorVersion as int
        def name = project.path == ':' ? 'the root project' : "project ${project.path}"
        def said = { String what ->
            println 'DAODAN_RAISED ' + groovy.json.JsonOutput.toJson("${name}: ${what}".toString())
        }
        def asked = java.toolchain.languageVersion.orNull?.asInt()
        def replaced = System.getenv('DAODAN_RAISE') == 'all' && asked != null && asked < runsOn
        if (replaced) {
            java.toolchain.languageVersion.set(JavaLanguageVersion.of(runsOn))
            said("Java toolchain ${asked} -> ${runsOn}")
        }
        def level = replaced && project.extensions.findByName('kotlin') == null ? Math.max(asked, 8) : null
        def low = false
        project.tasks.withType(JavaCompile).configureEach { task ->
            if (task.options.release.isPresent()) return
            if (level != null) {
                task.sourceCompatibility = level.toString()
                task.targetCompatibility = level.toString()
                return
            }
            def before = [task.sourceCompatibility, task.targetCompatibility]
            if (JavaVersion.toVersion(before[0]) < JavaVersion.VERSION_1_8) task.sourceCompatibility = '8'
            if (JavaVersion.toVersion(before[1]) < JavaVersion.VERSION_1_8) task.targetCompatibility = '8'
            if (before != [task.sourceCompatibility, task.targetCompatibility] && !low) {
                low = true
                said("source ${before[0]} and target ${before[1]} -> 8")
            }
        }
    }
}
GRADLE
}
'''
PREPARE += RAISE_LEVELS
# A build that needs a newer JDK says so: Gradle's toolchain request (`{languageVersion=21, vendor=JetBrains, ...}`,
# the vendor read after the words, not part of them), javac's release, a class file version (61 is Java 17's).
# Regular expressions: the lines of a build's log have no grammar.
NEWER = (re.compile(r"languageVersion=(\d+)(?=(?:, vendor=(?P<vendor>[^,}]+))?)"),
         re.compile(r"release version (\d+) not supported"), re.compile(r"invalid (?:target|source) release:? (\d+)"))
CLASS_FILE = re.compile(r"class file (?:has wrong )?version (\d+)\.0")


registries = jvm_prep.registries


def script(phase: str, body: str, *, setup: str = "", jdk: int = JDK, root: str = "", java: str = "") -> str:
    return jvm_prep.script(phase, body, setup=setup, jdk=jdk, root=root, java=java, prepare_head=PREPARE)


toolchains = jvm_prep.record_toolchains
_major = preparation.jdk_major
daemon_jdk = jvm_prep.daemon_jdk
for_tool = jvm_prep.for_tool
wanted_jdk = jvm_prep.wanted_jdk
applying = jvm_prep.applying


# What a build stops without that the project keeps out of version control: (its words, the file, the plugin that
# reads it, what the file is). Daodan makes none: the build's index is a gap that names them.
INPUTS = ((re.compile(r"File google-services\.json is missing"), "google-services.json",
           "the Google Services Gradle plugin (com.google.gms.google-services)",
           "the Firebase project's configuration, which a developer downloads from the Firebase console"),)


def missing_inputs(runs: list[dict], root: str) -> list[dict]:
    """A `build_input_missing` gap for each input of `INPUTS` a step of `runs` stopped without."""
    said = "\n".join(run.get("stderr_tail") or "" for run in runs)
    return [{"kind": "build_input_missing", "path": root or ".", "file": file,
             "detail": f"the build stopped without {file}, which {plugin} reads: {what}, kept out of the "
                       "repository; Daodan makes none, so the build gives nothing"}
            for words, file, plugin, what in INPUTS if words.search(said)]


# What a plugin a build script applies generates the build's code from: (the plugin's id, the folder it reads by
# default, the plugin, the files' suffix). A checkout without those files lacks the classes they give.
GENERATES = (("com.google.protobuf", "src/main/proto", "the protobuf Gradle plugin (com.google.protobuf)", ".proto"),)
DOCKERFILES = "*Dockerfile*"
PROJECT_FILES = {"gradle": jvm_prep.RESTORES["gradle"]["marks"], "docker": DOCKERFILES, "kotlin": "*.kt",
                 "protobuf": tuple(f"*{suffix}" for *_, suffix in GENERATES)}
UNRESOLVED = re.compile(r"Unresolved reference|cannot find symbol|package \S+ does not exist")  # kotlinc's, javac's


def ungenerated(folder: Path, checkout: Path, runs: list[dict]) -> str:
    """Why a build that stopped on names it does not find lacks them, when a plugin of `GENERATES` its scripts
    apply makes them from files the build folder has none of: the plugin, the folder, and the line of the folder's
    Dockerfile that copies them there; '' otherwise. Its files are read, never run."""
    if not any(UNRESOLVED.search(run.get("stderr_tail") or "") for run in runs):
        return ""
    scripts = "".join(path.read_text(encoding="utf-8", errors="replace")
                      for path in folder.glob("build.gradle*") if path.is_file())
    for plugin, sources, name, suffix in GENERATES:
        if plugin not in scripts or next(folder.rglob(f"*{suffix}"), None):
            continue
        why = f"the build applies {name}, which generates the classes its code uses from the {suffix} files of {sources}"
        copied = next((f"{path.relative_to(checkout).as_posix()}:{line} copies them there ({words})"
                       for path, line, words in _copies(folder)
                       if words.split()[-1].removeprefix("./").strip("/") == sources), "")
        return why + (f", and the checkout has none: {copied}; Daodan does not build that image for Java and Kotlin"
                      if copied else ", and the checkout has none")
    return ""


def _copies(folder: Path):
    """Each COPY and ADD of the folder's Dockerfiles: the file, the line it starts on, its words."""
    for path in sorted(folder.glob(DOCKERFILES)):
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines() if path.is_file() else []
        number = 0
        while number < len(lines):
            start, words = number, lines[number].strip()
            while words.endswith("\\") and number + 1 < len(lines):
                number += 1
                words = words[:-1].rstrip() + " " + lines[number].strip()
            number += 1
            if words.split()[:1] and words.split()[0].upper() in ("COPY", "ADD"):
                yield path, start + 1, " ".join(words.split())


build_jdk = jvm_prep.build_jdk
jdks = jvm_prep.jdks


def raise_line(toolchains, root: str, under: int, what: str) -> str:
    """Before a preparation's body: `DAODAN_RAISE=what`, exported, when a Gradle script of the build in `root`
    states a Java under `under`; else nothing."""
    low = any(item.get("tool") == "java" and ".gradle" in item.get("declared_in", "")
              and inside(item["declared_in"].split("#")[0], root) and (_major(item.get("version")) or under) < under
              for item in toolchains or ())
    return f"export DAODAN_RAISE={what}\n" if low else ""


def edited(runs: list[dict], root: str, declared: str = "gave no index",
           this: str = "this index is a second build's") -> list[dict]:
    """A result of a build the preparation edited: the `build_edited` gap, with what was removed from the root pom
    (`plain-javac`), each level or toolchain raised (`RAISE_LEVELS`, the pom's levels), and the errors of the build
    as declared when it ran, which `declared`; `this` names what the edited build gave."""
    runs = attempt(runs)
    removed = next((run["patched_pom_removed"] for run in runs if run.get("patched_pom_removed")), None)
    raised = list(dict.fromkeys(item for run in runs for item in run.get("build_raised", ())))
    if not removed and not raised:
        return []
    first = next((run for run in runs if run.get("returncode")), {})
    lines = (first.get("stderr_tail") or "").splitlines()
    # Maven marks its errors; Gradle says what went wrong under that heading, else its last words.
    start = next((at for at, line in enumerate(lines) if "ERROR" in line or "What went wrong" in line), None)
    last = [line.strip() for line in lines if line.strip()][-3:]
    said = (" / ".join(line.strip() for line in lines[start:start + 6] if line.strip()) if start is not None
            else " / ".join(last) or f"exit code {first.get('returncode')}") if first else ""
    how = ["of the root pom without its compiler plugin's "
           f"{'; '.join(' '.join(item.split()) for item in removed)[:600]}, compiled by the JDK's own javac"
           ] if removed else []
    if raised:
        how.append(f"with {'; '.join(raised)[:600]}")
    return [{"kind": "build_edited", "path": root or ".", "detail":
             f"the build as declared {declared}{f' ({said[:600]})' if said else ''}: {this}, " + ", and ".join(how)}]


restore_lines = jvm_prep.restore_lines
properties = jvm_prep.properties
sha256 = jvm_prep.sha256
fetched = jvm_prep.fetched


def wanted(project_dir: Path) -> list[tuple[str, str, str | None, str]]:
    return jvm_prep.wanted(project_dir)


def maven_jars(folder: str, pinned) -> dict[str, Path]:
    """The container path under `folder` and the host file of each `(coordinate, sha256)` of Maven Central,
    downloaded once into the shared directory and verified (`fetched`)."""
    from daodan.core.resolve_edges import MAVEN_CENTRAL, maven_central_dir
    jars = {}
    for coordinate, digest in pinned:
        group, artifact, version = coordinate.split(":")
        relative = f"{group.replace('.', '/')}/{artifact}/{version}/{artifact}-{version}.jar"
        jars[f"{folder}/{artifact}-{version}.jar"] = fetched(f"{MAVEN_CENTRAL}/{relative}",
                                                             maven_central_dir() / relative, digest)
    return jars


def tools(project_dir: Path) -> dict[str, Path]:
    """The container paths and host files of the JDK, scip-java's classpath and the build tools the project asks for
    (`builders`)."""
    return {**builders(project_dir), **maven_jars(LIB, CLASSPATH)}


def builders(project_dir: Path, only: str | None = None) -> dict[str, Path]:
    return jvm_prep.builders(project_dir, only, fetch_tool=fetched)


def _newer(text: str, used: int = JDK, has=None) -> tuple[int, str, str | None] | None:
    """The newest JDK a failed build's output asks for that the run's was not, with the words that ask for it and
    the vendor they name (None for none): one above `used`, or `used` itself of a vendor other than `has`, the
    vendor of the JDK the run had (None: the image's, Temurin). None when it asks for no such JDK."""
    found = [(int(match.group(1)), match.group(), preparation.asked_vendor(match.groupdict().get("vendor")))
             for pattern in NEWER for match in pattern.finditer(text)]
    found += [(int(match.group(1)) - 44, match.group(), None) for match in CLASS_FILE.finditer(text)]
    found = [item for item in found if item[0] > used or (
        item[0] == used and item[2] and preparation.vendor_key(item[2]) != preparation.vendor_key(has))]
    return max(found, key=lambda item: (item[0], bool(item[2]))) if found else None


def _jdk(major: int, vendor=None) -> str:
    """A JDK as a message names it: `JDK 17`, `JetBrains JDK 17` when its vendor is asked."""
    return f"{preparation.vendor_label(vendor)} JDK {major}" if vendor else f"JDK {major}"


def _tried(tried: dict, left: bool) -> str:
    """What became of the JDK a second run was made for (`tried`, as `preparation.jdk_named` gave it): the build ran on
    it, or `left` it did not install, whatever its major or vendor, and the image's ran."""
    kind = _jdk(_major(tried["version"]), tried.get("vendor"))
    if not left:
        return f"the build ran again on {kind}, which its first error asked for"
    return f"{kind}, which its first error asked for, did not install, so the build ran on the image's JDK {JDK}"


def judged(result: dict, text: str, used: int = JDK, tried: dict | None = None, has=None, left: bool = False) -> dict:
    """A failed preparation that asks for a JDK above the one it ran with (`used`, of the vendor `has`), or for its
    major of another vendor, is a gap. `tried` is the JDK of a second run, the one the first run's error named, and
    `left` whether it did not install: the gap says what became of it. An execution cut at its time limit
    (`timeout`) had a preparation that ended well: what its log says of a JDK is no failure."""
    found = _newer(text, used, has) if result["state"] not in ("done", "timeout", "gap") else None
    if found is None:
        return result
    asked = _jdk(found[0], found[2])
    held = f"Daodan's image holds JDK {JDK} only" if used == JDK else f"the preparation installed JDK {used}"
    remedy = (f"declare {asked} where the pre-map reads it (the build's toolchain or release), so the "
              "preparation installs it")
    if tried:
        held = _tried(tried, left)
        if left:
            remedy = (f"{_jdk(_major(tried['version']), tried.get('vendor'))} could not be installed by the "
                      "preparation: its toolchain gap says why")
    return {**result, "state": "gap", "cause": f"the build asks for {asked}; {held}", "remedy": remedy}


def _errors(line: str) -> str | None:
    # As `code_graph.measured`: an indexer's own errors.
    return line[line.find(" ERROR ") + 7:][:200] if " ERROR " in line else None


def _parse_float(value: str) -> float | None:
    try:
        return float(value)
    except ValueError:
        return None


def _parse_int(value: str) -> int | None:
    return int(value) if value.lstrip("-").isdigit() else None


def steps(text: str, phase: str, *, unmasked: str = "") -> list[dict]:
    """The runs a phase log records: one per step, with its exit code, seconds, output tail and `ERROR` lines;
    `peak_mb` is the container's memory peak over the phase. A step cut off (time limit) has no exit code."""
    runs, current, tail, errors, peak, patched = [], None, collections.deque(maxlen=80), [], None, None
    raised = []
    # Pre-masked `DAODAN_STEP` / `DAODAN_PEAK` lines captured before private-digit redaction, keyed by occurrence order.
    raw_steps: collections.deque[tuple[str, int | None, float | None]] = collections.deque()
    raw_begins: dict[str, float | None] = {}
    for line in unmasked.splitlines():
        if line.startswith("DAODAN_STEP "):
            words = line.split()
            if len(words) >= 4 and words[1] == "begin":
                raw_begins[words[2]] = _parse_float(words[3])
            elif len(words) >= 5 and words[1] == "end":
                started = raw_begins.pop(words[2], None)
                ended = _parse_float(words[4])
                secs = round(ended - started, 1) if started is not None and ended is not None else None
                raw_steps.append((words[2], _parse_int(words[3]), secs))
        elif line.startswith("DAODAN_PEAK "):
            parts = line.split()
            if len(parts) >= 2 and parts[1].isdigit():
                peak = round(int(parts[1]) / 2**20)

    def close(code, ended):
        output = "\n".join(tail)
        step_name, started_at = current
        seconds = round(ended - started_at, 1) if started_at is not None and ended is not None else None
        if raw_steps and raw_steps[0][0] == step_name:
            _, raw_code, raw_seconds = raw_steps.popleft()
            if code is None:
                code = raw_code
            if seconds is None:
                seconds = raw_seconds
        run = {"step": step_name, "phase": phase, "returncode": code,
               "seconds": seconds, "peak_mb": None,
               "stderr_tail": output[-2500:], "stderr_errors": len(errors),
               "stderr_error_examples": list(dict.fromkeys(errors))[:5]}
        if patched is not None and step_name == "plain-javac":
            run["patched_pom_removed"] = patched
        if raised:
            run["build_raised"] = list(dict.fromkeys(raised))
        runs.append(run)

    for line in text.splitlines():
        if line.startswith("DAODAN_STEP "):
            words = line.split()
            if len(words) >= 4 and words[1] == "begin":
                current, tail, errors, patched = (words[2], _parse_float(words[3])), collections.deque(maxlen=80), [], None
                raised = []
            elif current is not None and len(words) >= 5:
                close(_parse_int(words[3]), _parse_float(words[4]))
                current = None
        elif line.startswith("DAODAN_PEAK "):
            parts = line.split()
            if len(parts) >= 2 and parts[1].isdigit():
                peak = round(int(parts[1]) / 2**20)
        elif current is not None:
            if line.startswith("DAODAN_PATCHED "):
                import json
                patched = json.loads(line.split(" ", 1)[1])
            if "DAODAN_RAISED " in line:  # Gradle may print it after words of its own
                import json
                raised.append(json.loads(line.split("DAODAN_RAISED ", 1)[1]))
            tail.append(line)
            found = _errors(line)
            if found:
                errors.append(found)
    if current is not None:
        close(None, None)
    for run in runs:
        run["peak_mb"] = peak
    return runs


def unavailable(cause: str, remedy: str) -> dict:
    """No index can be built here: the contract's `unavailable`, with `reason` and `install`."""
    indexer = {"name": "scip-java", "version": VERSION, "seconds": 0, "peak_mb": None}
    return {"indexes": [], "runs": [], "indexer": indexer, "state": "unavailable", "reason": cause, "install": remedy}


def indexer(runs: list[dict]) -> dict:
    """scip-java as the contract names it, with the time and memory of `runs`: a step that was cut has no seconds."""
    return code_graph.indexer("scip-java", VERSION, [{**run, "seconds": run.get("seconds") or 0} for run in runs])


def attempt(runs: list[dict]) -> list[dict]:
    """The steps of the attempt whose outputs came back: `run` marks those of the other one `superseded`."""
    return [run for run in runs if not run.get("superseded")]


def cut(result: dict) -> str | None:
    """Why an execution stopped before the end of its script, in words a person reads; None when it did not."""
    if result["state"] == "timeout":
        return result.get("cause") or "cut off at its time limit"
    if result["state"] == "done" and result.get("exit_code"):
        return result.get("cause") or f"exit code {result['exit_code']}"
    return None


def came_back(result: dict, runs: list[dict]) -> bool:
    """Whether what the preparation kept came back whole. The execution copies it before any step of its own
    (`preparation.jvm.script`) and stops with an error when it cannot: its script ended with 0, or one of those steps
    had begun. Cut during the copy, a file may be cut too. `jdk` is the head's step, before the copy."""
    return result["state"] in ("done", "timeout") and (not cut(result) or any(
        run.get("phase") == "execute" and run["step"] != "jdk" for run in runs))


def broken(runs: list[dict]) -> list[dict]:
    """A `build_failed` gap for each step of `runs` that ended with an error, with the end of what it printed: the
    index is read, and what that step did not compile is not in it."""
    return [{"kind": "build_failed", "detail": f"{run['step']} exited with code {run['returncode']}: "
             + " ".join((run.get("stderr_tail") or "").split())[-400:]} for run in runs if run.get("returncode")]


def failed(result: dict, runs: list[dict]) -> dict:
    """No index: the cause the run gives, why where `run` knows it (`ungenerated`), with the output tail of its
    last step. An execution `cut` while it copied the index had one, which did not come back whole."""
    last = runs[-1] if runs else {}
    tail = (last.get("stderr_tail") or "").strip()[-800:]
    stopped = cut(result)
    cause = result.get("cause") or f"exit code {last.get('returncode')}"
    lost = (f"scip-java's index did not come back whole ({stopped})" if stopped
            else f"scip-java wrote no index ({cause})")
    why = f"{result['why']}. The build said: " if result.get("why") else ""
    return {"indexes": [], "runs": runs, "indexer": indexer(runs),
            "state": "failed", "reason": f"{lost}: {why}{tail}",
            "errors": sum(run.get("stderr_errors") or 0 for run in runs)}


def run(project_dir: Path, work_dir: Path, prepare: str, execute: str, *, memory: int, engine=None,
        toolchains=(), prepare_timeout: float = 1800, timeout: float = 600,
        inputs: dict[str, Path] | Callable[[], dict[str, Path]] | None = None, jdk: dict | None = None, hosts=(),
        checkout: Path | None = None, tried: dict | None = None, builder: str | None = None,
        on_status: Callable[[str], None] | None = None) -> tuple[dict, list[dict], Path]:
    """Both phases in one container run over a copy of `checkout` (`project_dir`'s when not given: a build reads
    what lies outside its folder as it does in a checkout) and the `tools` it needs, the steps in the build's
    folder `project_dir`; the preparation's steps before `prepare` (the JDK it runs on, `jdk` or the newest of
    `toolchains` above the image's, and each other JDK a Gradle toolchain of `toolchains` asks for, of those that
    state for that folder, `applying`; the restore), reaching beside the registries the `hosts` the project
    declares (`preparation.declared`): the operation's result (`judged`, with the preparation's `gaps` and the
    inputs a build stopped without, `missing_inputs`), the runs of both logs, and the folder the outputs came
    back into. A build whose output asks for a JDK above the one it ran on, or the same one of another vendor
    (Gradle's words, else `_newer`) runs once more on it, installed as the preparation installs the pre-map's
    (`preparation.jdk_named`); that second run, `tried` the JDK it is on, is never followed by a third. Where the
    first gave its outputs and the second none (`came_back`), the first's stay and the second is a `build_failed`
    gap. The runs are those of both, with the steps of the one not taken `superseded` (`attempt`)."""
    from daodan.core import container
    out_dir = Path(work_dir) / "container"
    out = out_dir / Path(OUT).name
    shutil.rmtree(out, ignore_errors=True)
    for phase in ("prepare", "execute"):
        (out_dir / f"{phase}.log").unlink(missing_ok=True)
    checkout = Path(checkout or project_dir)
    root = Path(project_dir).relative_to(checkout).as_posix().removeprefix(".")
    toolchains = applying(toolchains, root)
    jdk = jdk or wanted_jdk(toolchains, root)
    chains = jdks(jdk, toolchains, jvm_prep.unwrapped(Path(project_dir), builder))
    java = "latest" if not jdk and jvm_prep.default_java(toolchains) == "latest" else ""
    sdk = preparation.android(toolchains)
    setup = "".join(f"{line}\n" for line in chains["lines"] + sdk["lines"])
    used = _major(jdk["version"]) if jdk else JDK

    inputs_given = inputs

    def inputs(extra=inputs) -> dict:
        given = tools(project_dir)
        given.update({f"{preparation.IN}/{name}": preparation.fetched(url, digest, name)
                      for url, digest, name in chains["files"] + sdk["files"]})
        given.update((extra() if callable(extra) else extra) or {})  # a function: downloaded once an engine answers
        return given

    unmasked_logs: list[str] = []

    def read_status(log_text: str) -> None:
        if on_status is not None:
            on_status(log_text)
        unmasked_logs.append("\n".join(
            line for line in log_text.splitlines() if line.startswith(("DAODAN_STEP ", "DAODAN_PEAK "))
        ))

    with container.phase_reporting(container.phase_listener(), read_status=read_status,
                                   status_phases=("prepare", "execute")):
        result = container.run_in_container(
            checkout, ["bash", "-c", script("execute", execute, jdk=used, root=root, java=java)], image=IMAGE, out_dir=out_dir,
            prepare=["bash", "-c", script("prepare", restore_lines(project_dir) + prepare, setup=setup, jdk=used,
                                          root=root, java=java)],
            outputs=[OUT], **preparation.resources(preparation.jvm, project=checkout, least=memory, env=ENV),
            timeout=timeout, prepare_timeout=prepare_timeout, pids=PIDS,
            registries=tuple(dict.fromkeys(registries(project_dir) + chains["hosts"] + sdk["hosts"] + tuple(hosts))),
            engine=engine, inputs=inputs, **({"keep_engine": True} if isinstance(engine, container.Engine) else {}))
    runs, prepared = [], ""
    for index, phase in enumerate(("prepare", "execute")):
        log = out_dir / f"{phase}.log"
        if log.is_file():
            text = log.read_text(encoding="utf-8", errors="replace")
            prepared = text if phase == "prepare" else prepared
            raw = unmasked_logs[index] if index < len(unmasked_logs) else ""
            runs += steps(text, phase, unmasked=raw)
    said = preparation.log_gaps(prepared)
    if java:
        used = next((int(line.split()[1]) for line in prepared.splitlines()
                     if line.startswith("DAODAN-JDK ") and line.removeprefix("DAODAN-JDK ").isdigit()), used)
    # The JDK that was to run the build did not install (mise failed, or has none of the vendor): the head took
    # the image's.
    left = bool(jdk) and any(gap.get("tool") == "java" and gap["version"] in (jdk["version"], preparation.mise_version(jdk))
                             for gap in [*said, *chains["gaps"]])
    used = JDK if left else used
    has = None if left or not jdk else jdk.get("vendor")  # the vendor of the JDK the build ran on
    gaps = (chains["gaps"] + sdk["gaps"] + said
            + list(result.get("gaps") or ())  # and what the copy left out (`container.copy_perimeter`)
            + missing_inputs(runs, root))
    # A build that needs a newer JVM than it ran on, or the same one of another vendor, runs once more on the JDK it
    # names: Gradle's words first (`gradle.asked_jdk`), else any other error of a failed build (`_newer`). One the
    # first run already tried to install is not run again.
    from daodan.core.premap import gradle
    asked = None
    if tried is None and result.get("state") != "gap":
        asked = gradle.asked_jdk(prepared, toolchains)
        found = _newer(prepared, used, has) if asked is None and result["state"] not in ("done", "timeout") else None
        asked = preparation.jdk_named(found[0], found[1], toolchains, vendor=found[2]) if found else asked
    kind = lambda item: (_major(item["version"]) or 0, preparation.vendor_key(item.get("vendor")))  # noqa: E731
    again_on = kind(asked[0]) if asked else None
    if asked and again_on[0] >= used and again_on != (used, preparation.vendor_key(has)) and again_on != (
            kind(jdk) if jdk else None):
        first = None
        if out.is_dir() and came_back(result, runs):  # aside: the second run may give nothing
            first = out_dir / "first"
            shutil.rmtree(first, ignore_errors=True)
            out.rename(first)
        again, more, out = run(project_dir, work_dir, prepare, execute, memory=memory, engine=engine,
                               toolchains=toolchains, prepare_timeout=prepare_timeout, timeout=timeout,
                               inputs=inputs_given, jdk=asked[0], hosts=hosts, checkout=checkout, tried=asked[0],
                               builder=builder, on_status=on_status)
        said = [{**asked[1], "path": root or "."}] if asked[1] else []
        if first and not came_back(again, more):
            tail = " ".join(((more[-1].get("stderr_tail") if more else None) or "").split())[-400:]
            lost = {"kind": "build_failed", "path": root or ".", "detail":
                    f"{again.get('why') or 'the build ran again'}, and gave nothing "
                    f"({cut(again) or again.get('cause')}){f': {tail}' if tail else ''}. "
                    "What its first run gave is kept"}
            more_gaps = [gap for gap in again.get("gaps", ()) if gap not in gaps]
            return ({**result, "gaps": [*said, *gaps, *more_gaps, lost]},
                    runs + [{**step, "superseded": True} for step in more], first)
        if first:
            shutil.rmtree(first, ignore_errors=True)
        return ({**again, "gaps": [*said, *again.get("gaps", ())]},
                [{**step, "superseded": True} for step in runs] + more, out)
    why = ungenerated(Path(project_dir), checkout, runs)
    ended = judged(result, prepared, used, tried, has, left)
    if tried and ended["state"] not in ("done", "gap"):  # the second run, on the JDK the first error named, failed
        why = _tried(tried, left) + (f"; {why}" if why else "")
    return {**ended, **({"gaps": gaps} if gaps else {}), **({"why": why} if why else {})}, runs, out


def with_gaps(part: dict, result: dict) -> dict:
    """A build's contract with the preparation's gaps of its run beside its own."""
    gaps = [*part.get("gaps", ()), *result.get("gaps", ())]
    return {**part, "gaps": gaps} if gaps else part


BUILDS = jvm_prep.BUILDS
BUILD_KINDS = jvm_prep.BUILD_KINDS
MODELS = ("gradle", "maven")  # the pre-map sources of BUILD_KINDS: their gaps are why none is there
BUILD_TOOLS = jvm_prep.BUILD_TOOLS
build_tools = jvm_prep.build_tools


def build_roots(record: dict) -> set[str]:
    """The folders of `build_tools`."""
    return set(build_tools(record))


OTHER_BUILDS = frozenset({"sbt-project", "bazel-target", "bazel-module"})  # JVM builds Daodan does not run


def other_builds(record: dict) -> list[str]:
    """The unit kinds of the pre-map that build JVM code another way: what `combined` names when nothing ran."""
    return sorted({unit["kind"] for unit in record.get("units", [])} & OTHER_BUILDS)


def modules(record: dict) -> list[list]:
    """Each Maven module of the pre-map, '' the project's root, with the source folders Maven's model gives it."""
    return sorted(["" if unit["root"] == "." else unit["root"], list(unit.get("source_roots") or [])]
                  for unit in record.get("units", []) if unit["kind"] == "maven-module")


def modules_line(modules, root: str) -> str:
    """The script line that hands `MAVEN_KOTLIN` the modules of the build in `root` ('' the project's), their
    folders relative to the build's."""
    held = [(module, folders) for module, folders in modules if inside(module, root)]
    rows = "\n".join(f"{posixpath.relpath(module or '.', root or '.')}\t"
                     + ":".join(posixpath.relpath(folder, root or ".") for folder in folders)
                     for module, folders in held)
    return f"DAODAN_MODULES={shlex.quote(rows)}\n"


def build_root(project_dir: Path, folder: Path) -> str:
    """The build folder as the pre-map names it: relative to the checkout, '' for the project's root."""
    root = Path(folder).relative_to(project_dir).as_posix()
    return "" if root == "." else root


def tool_line(tool: str | None) -> str:
    """The script line naming the build tool scip-java runs (`--build-tool`); empty, scip-java finds it."""
    return f"DAODAN_TOOL={tool or ''}\n"


def builds(project_dir: Path, work_dir: Path, roots, one, tools=None) -> list[tuple[str, dict]]:
    """`one(folder, work, tool)` for each build folder, each in a work folder of its own (`build-N`), in order,
    with each tool `tools` (`build_tools`) names for it. Two tools build the same files of a folder, and a second
    index of a file would repeat its occurrences: the next tool builds only when the one before gave no index. Each
    folder has its own part of the analyzer's time (`container.StageTime`)."""
    from daodan.core import container
    out, number, roots = [], 0, sorted(roots)
    for done, root in enumerate(roots):
        if clock := container.STAGE_TIME.get():
            clock.unit(len(roots) - done)
        for tool in (tools or {}).get(root) or [None]:
            work = Path(work_dir) / f"build-{number}"
            work.mkdir(parents=True, exist_ok=True)
            number += 1
            part = one(Path(project_dir) / root if root else Path(project_dir), work, tool)
            out.append((root, {**part, **({"tool": tool} if tool else {})}))
            if part.get("indexes"):
                break
    return out


def combined(parts: list[tuple[str, dict]], others=(), **joined) -> dict:
    """One contract from one per build: each index named from the checkout by its build's folder, every run
    with its `build`, each build's state; without any index, the first build's failure (or `unavailable`,
    naming the builds of `others`, the pre-map's kinds Daodan does not run)."""
    if not parts and others:
        tools = ", ".join(sorted({kind.split("-")[0] for kind in others}))
        return unavailable(f"built with {tools}: Daodan builds Java and Kotlin only with Gradle and Maven",
                           "none yet: these files have no graph")
    if not parts:
        return {**unavailable("no Gradle or Maven build in the pre-map: nothing builds these files",
                              "declare the build of the project (settings.gradle, build.gradle or pom.xml)"),
                "no_unit": True}  # the stage gives the cause of the build model where it has one
    runs, indexes, states = [], [], []
    gaps = [gap for _root, part in parts for gap in part.get("gaps", ())]
    joined = {**joined, **({"gaps": gaps} if gaps else {})}
    for root, part in parts:
        runs += [{**run, "build": root} for run in part.get("runs", [])]
        indexes += [[path, "/".join(name for name in (root, prefix) if name)] for path, prefix in part["indexes"]]
        states.append({"root": root, **({"tool": part["tool"]} if part.get("tool") else {}),
                       "state": part.get("state", "done"), **({"reason": part["reason"]} if part.get("state") else {})})
    if not indexes:
        first = next((part for _root, part in parts if part.get("state") == "failed"), parts[0][1])
        return {**first, "runs": runs, "builds": states, **({"gaps": gaps} if gaps else {})}
    return {"indexes": indexes, "runs": runs, "indexer": indexer(runs),
            "builds": states, **joined}


def place(source: Path, target: Path) -> Path | None:
    """An output moved from the container's folder to where the contract names it; None when it is missing."""
    if not source.exists():
        return None
    if target.is_dir():
        shutil.rmtree(target)
    else:
        target.unlink(missing_ok=True)
    shutil.move(str(source), str(target))
    return target
