"""JVM builds (`gradle`, `maven`), JDK vendor/version resolution, Android SDK, and wrapper/container scripts."""
from __future__ import annotations

from collections.abc import Callable
import hashlib
from pathlib import Path
import posixpath
import shlex

from daodan.core import tool_progress
from daodan.core.languages import _treesitter
from daodan.core.manifest_syntax import tree
from daodan.core.paths import inside, outermost
from daodan.core.test_runners import JVM_PROGRAMS as PROGRAMS
from daodan.core.versions import jdk_major, tool_request

from .base import (PreparationPlan, IN, JAVA_USER_HOME, JDK_HOME, JDK_IN, OUT, T, UNPACK_JDK, perimeter_files, project_first,
                   restore_line, restores_for)
from .mise import TOOL_VERSIONS

# Guidance for the experimental planner, keyed by Stack Analyzer technology ID.
PLANNING = {
    # https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html
    # https://maven.apache.org/surefire/maven-failsafe-plugin/
    "maven": "Use the project's mvnw when present. test runs unit tests. Integration tests bound to Failsafe "
             "run only up to verify. In a multi-module build select the module from the root.",
    # https://docs.gradle.org/current/userguide/gradle_wrapper.html and
    # https://docs.gradle.org/current/userguide/application_plugin.html
    "gradle": "Use the project's gradlew when present. run exists only with the application plugin. test runs "
              "unit tests and check the other verification tasks too. Name a task by its project path.",
    # https://developer.android.com/studio/test/command-line,
    # https://developer.android.com/training/testing/instrumented-tests,
    # https://developer.android.com/build/building-cmdline and https://developer.android.com/tools/sdkmanager
    "android": "./gradlew test runs local unit tests. connectedAndroidTest runs instrumented tests, which run "
               "on a physical or emulated device: no test this run can make. assembleDebug builds the debug "
               "APK. The SDK needs its licenses accepted (sdkmanager --licenses).",
    # https://docs.spring.io/spring-boot/maven-plugin/run.html
    "spring-boot": "Start: spring-boot:run with Maven, bootRun with Gradle, or java -jar on the packaged "
                   "archive. Port 8080 unless server.port is set. Startup fails when a configured datasource "
                   "or broker is unreachable.",
    # https://quarkus.io/guides/maven-tooling and https://quarkus.io/guides/dev-services
    "quarkus": "Start: quarkus:dev with Maven, quarkusDev with Gradle. Dev Services start missing databases "
               "and brokers as containers and need a container runtime. A build runs with java -jar "
               "target/quarkus-app/quarkus-run.jar.",
}

JDK = 17  # `TEMURIN`
DAEMON = "gradle/gradle-daemon-jvm.properties"
WRAPPERS = {"gradle": "gradle/wrapper/gradle-wrapper.properties", "maven": ".mvn/wrapper/maven-wrapper.properties"}
JAVA_VERSION = ".java-version"
PROGRAMS_MAP = {program: tool for tool, programs in PROGRAMS.items() for program in programs}
GRADLE = ("9.9.1", "d8a18a7a841dd5df825d35a685fad6f2d7f12ac0c280e57b67c27b4a520ba228")
MAVEN = ("3.10.0", "1f6d9909266510f039f59aa0e13dcd2c66da85f043e56276e41f2918f8bddaff")
GRADLE_SITE = "https://services.gradle.org/distributions/"
MAVEN_SITE = "https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/"
READ_ONLY = ("repo1.maven.org", "repo.maven.apache.org", "dl.google.com", "maven.google.com", "jcenter.bintray.com")
PLUGIN_PORTAL = ("plugins.gradle.org", "plugins-artifacts.gradle.org")
TOOLS, KEPT = "/daodan/state/tools", "/daodan/state/out"
PIDS = 4096
BUILDS = ({"gradle-project"}, {"maven-module"})
BUILD_KINDS = frozenset().union(*BUILDS)
BUILD_TOOLS = ("gradle", "maven")
NO_JVM = "/tmp/daodan-no-jvm"
MAVEN_TEST = ["mvn", "-B", "-o", "-fae", "-Dmaven.test.failure.ignore=true", "test"]
# `install -DskipTests` compiles main and test classes and installs sibling reactor JARs into `$HOME/.m2` so
# `mvn -pl <module> spring-boot:run` resolves local multi-module dependencies offline without running tests twice.
APP_COMPILE = {"gradle": "gradle --no-daemon --console=plain classes", "maven": "mvn -B -DskipTests install"}

ANDROID_HOME = f"{T}/android"
SDKMANAGER = f"{ANDROID_HOME}/cmdline-tools/latest/bin/sdkmanager"
ANDROID = {"android-sdk": "platforms;android-{}", "android-build-tools": "build-tools;{}"}
SDK_LOG = "/tmp/daodan-sdkmanager.log"
CMDLINE_TOOLS_NEED = {
    "files": [(
        "https://dl.google.com/android/repository/commandlinetools-linux-15859902_latest.zip",
        "4e4c464f145a7512b57d088ac6c278c03c9eea610886b35a5e0804e74eedf583",
        "cmdline-tools.zip",
    )],
    "setup": [
        f"mkdir -p {ANDROID_HOME}/cmdline-tools && (cd {ANDROID_HOME}/cmdline-tools && jar xf"
        f" {IN}/cmdline-tools.zip && mv cmdline-tools latest && chmod 755 latest/bin/*)"
        f" && yes | {SDKMANAGER} --licenses > /dev/null"
    ],
    "registries": True,
    "hosts": ("dl.google.com",),
    "version": "15859902",
}
NEED = None
ENV = None

JDK_VENDORS = {
    "ADOPTIUM": {"display": "Eclipse Temurin", "mise": "temurin", "hosts": ()},
    "ADOPTOPENJDK": {"display": "AdoptOpenJDK", "mise": None, "hosts": ()},
    "AMAZON": {"display": "Amazon Corretto", "mise": "corretto", "hosts": ("corretto.aws",)},
    "APPLE": {"display": "Apple", "mise": None, "hosts": ()},
    "AZUL": {"display": "Azul Zulu", "mise": "zulu", "hosts": ("cdn.azul.com",)},
    "BELLSOFT": {"display": "BellSoft Liberica", "mise": "liberica", "hosts": ()},
    "GRAAL_VM": {"display": "GraalVM Community", "mise": "graalvm-community", "hosts": ()},
    "HEWLETT_PACKARD": {"display": "HP-UX", "mise": None, "hosts": ()},
    "IBM": {"display": "IBM", "mise": "semeru-openj9", "hosts": ()},
    "JETBRAINS": {
        "display": "JetBrains",
        "mise": "jetbrains",
        "hosts": ("cache-redirector.jetbrains.com", "d2xrhe97vsfxuc.cloudfront.net"),
    },
    "MICROSOFT": {
        "display": "Microsoft",
        "mise": "microsoft",
        "hosts": ("aka.ms", "download.visualstudio.microsoft.com"),
    },
    "ORACLE": {"display": "Oracle", "mise": "oracle", "hosts": ("download.oracle.com",)},
    "SAP": {"display": "SAP SapMachine", "mise": "sapmachine", "hosts": ()},
    "TENCENT": {"display": "Tencent", "mise": "kona", "hosts": ()},
}

RESTORES = {
    "gradle": {
        "marks": ("settings.gradle", "settings.gradle.kts", "build.gradle", "build.gradle.kts"),
        "line": "gradle --no-daemon --console=plain -q dependencies",
        "failed": " FAILED$",
        "error": " FAILED$|What went wrong|Could not ",
        "before": JAVA_USER_HOME,
        "hosts": (
            "plugins.gradle.org",
            "plugins-artifacts.gradle.org",
            "services.gradle.org",
            "dl.google.com",
            "maven.google.com",
        ),
    },
    "maven": {
        "marks": ("pom.xml",),
        "error": r"^\[ERROR\]",
        "before": JAVA_USER_HOME,
        "hosts": (),
        "line": "mvn -B -q org.apache.maven.plugins:maven-dependency-plugin:3.8.1:go-offline",
    },
    "clojure": {
        "marks": ("deps.edn",),
        "error": "Error building classpath|Execution error",
        "before": JAVA_USER_HOME,
        "hosts": ("repo.clojars.org",),
        "line": "clojure -Srepro -P",
    },
}
PROJECT_FILES = {
    "gradle": (*RESTORES["gradle"]["marks"], DAEMON, WRAPPERS["gradle"], PROGRAMS["gradle"][1]),
    "maven": (*RESTORES["maven"]["marks"], WRAPPERS["maven"], PROGRAMS["maven"][1]),
    "clojure": RESTORES["clojure"]["marks"], "java": JAVA_VERSION,
}

# How far a Gradle build is (`tool_progress`): the tasks that ended, of those its graph runs. An init script in Gradle's
# user home, which every Gradle of the run reads and which does nothing outside a watched step. Gradle hands the end of
# each task to a build service (docs.gradle.org, `BuildEventsListenerRegistry`), also where the tasks come from the
# configuration cache. It has the registry from 6.1, which ends a build with an `includeBuild` in a NullPointerException
# as soon as a listener asks for tasks: the last 6 is the first that counts, an older one stops at the first file and
# says nothing. A task of `buildSrc` or of a build included with `includeBuild` ends in the same service and is in no
# graph of the root build (`gradle.parent`): it is not counted. Where the graph has one task of tests, which runs them
# in one JVM, `Tests` (`READERS`) counts them while it works. It goes on the class path of the tests beside the
# launcher of the JUnit Platform, never without it: Gradle then takes its own launcher (until 9), whose class loader does
# not see the project's, and with a listener there a run reported 1 of its 18 tests and still passed (6.9.4, 7.6.4).
# Whether the launcher is there is asked by a provider: Gradle reads it once the libraries of the tests are built, and
# keeps it in the configuration cache, which has the class path before any `doFirst` could change it.
# Tried on 5.6.4, 6.1, 6.9.4, 7.6.4, 8.14.9, 9.2.0 and 9.9.4.
# CPU and memory: it counts none and sizes nothing. One short write to a file as each task ends.
GRADLE_PROGRESS = r'''try {
    if (System.getenv('@VARIABLE@') && gradle.parent == null
            && org.gradle.util.GradleVersion.current() >= org.gradle.util.GradleVersion.version('6.9.4')) {
        apply from: new File(gradle.gradleUserHomeDir, 'daodan-progress.gradle')
    }
} catch (Throwable failed) {
    logger.info('Daodan does not count the tasks of this build', failed)
}
'''.replace("@VARIABLE@", tool_progress.VARIABLE)
GRADLE_TASKS = r'''import java.util.concurrent.atomic.AtomicInteger
import javax.inject.Inject
import org.gradle.api.provider.SetProperty
import org.gradle.api.services.BuildService
import org.gradle.api.services.BuildServiceParameters
import org.gradle.build.event.BuildEventsListenerRegistry
import org.gradle.tooling.events.FinishEvent
import org.gradle.tooling.events.OperationCompletionListener
import org.gradle.tooling.events.task.TaskFinishEvent

interface DaodanGraph extends BuildServiceParameters { SetProperty<String> getTasks() }

abstract class DaodanTasks implements BuildService<DaodanGraph>, OperationCompletionListener, AutoCloseable {
    private final AtomicInteger done = new AtomicInteger()

    void onFinish(FinishEvent event) {
        Set<String> tasks = parameters.tasks.get()
        if (event instanceof TaskFinishEvent && event.descriptor.taskPath in tasks) {
            say("tasks ${done.incrementAndGet()} ${tasks.size()}")
        }
    }

    void close() { say('') }

    void say(String count) {
        String file = System.getenv('@VARIABLE@')
        try {
            if (file) new File(file) << "${count}\n"
        } catch (IOException ignored) {
        }
    }
}

class DaodanTasksPlugin implements Plugin<Gradle> {
    private final BuildEventsListenerRegistry events

    @Inject DaodanTasksPlugin(BuildEventsListenerRegistry events) { this.events = events }

    void apply(Gradle gradle) {
        gradle.taskGraph.whenReady { graph ->
            events.onTaskCompletion(gradle.sharedServices.registerIfAbsent('daodanTasks', DaodanTasks) {
                it.parameters.tasks.set(graph.allTasks*.path)
            })
            List<Test> tests = graph.allTasks.findAll { it instanceof Test }
            File listener = new File(System.getProperty('user.home'), '.daodan-progress/Tests')
            if (tests.size() == 1 && listener.directory) countTests(tests[0], listener)
        }
    }

    static void countTests(Test test, File listener) {
        try {
            if (test.maxParallelForks > 1 || test.forkEvery) return
            FileCollection own = test.classpath
            def launcher = own.filter { it.name.startsWith('junit-platform-launcher') }.elements
            test.classpath = own + test.project.files(launcher.map { it ? [listener] : [] })
        } catch (Exception failed) {
            test.logger.info('Daodan does not count the tests of this build', failed)
        }
    }
}

apply plugin: DaodanTasksPlugin
'''.replace("@VARIABLE@", tool_progress.VARIABLE)
# How far a Maven build is, and the tests of the JUnit Platform under Maven and Gradle: the classes of `jvm_progress/`,
# which say how. `daodan_reader <class> <jars> <file> <words>` compiles one with the image's JDK and the jars of the tool
# that will load it, for Java 8 as the oldest JVM of the tests, and only then writes the file that names it to that
# tool: a name without its class would stop the project's build.
READERS = Path(__file__).with_name("jvm_progress")
READER = 'mkdir -p "$HOME/.daodan-progress"\n' + "".join(
    f"cat > \"$HOME/.daodan-progress/{name}.java\" <<'JAVA'\n"
    + (READERS / f"{name}.java").read_text(encoding="utf-8") + "JAVA\n" for name in ("Count", "Modules", "Tests")
) + r'''daodan_reader() {
  local all=$HOME/.daodan-progress
  rm -rf "$all/$1"
  [ -n "$2" ] && /daodan/state/jdk/bin/javac --release 8 -nowarn -proc:none -cp "$2" -sourcepath "$all" -d "$all/$1" \
    "$all/Count.java" "$all/$1.java" 2>/dev/null && mkdir -p "$all/$1/${3%/*}" && printf '%s\n' "$4" > "$all/$1/$3"
}
'''
# Maven's goes in the `lib/ext` of the Maven on the path, wherever that came from: `mvn --version` says its home.
MAVEN_READER = r'''maven=$(cd / && mvn --version 2>/dev/null | sed -n 's/^Maven home: //p')
[ -n "$maven" ] && daodan_reader Modules "$maven/lib/*" META-INF/plexus/components.xml "<component-set><components>
<component><role>org.apache.maven.eventspy.EventSpy</role><role-hint>daodan-progress</role-hint>
<implementation>daodan.progress.Modules</implementation></component></components></component-set>" \
  && /daodan/state/jdk/bin/jar cf "$maven/lib/ext/daodan-progress.jar" -C "$HOME/.daodan-progress/Modules" .
'''
# The tests' is compiled once the build has fetched what its tests run on.
TESTS_READER = r'''daodan_reader Tests "$(find "$HOME/.m2/repository/org/junit/platform" \
  "$GRADLE_USER_HOME/caches/modules-2/files-2.1/org.junit.platform" -name 'junit-platform-*.jar' 2>/dev/null \
  | tr '\n' ':')" META-INF/services/org.junit.platform.launcher.TestExecutionListener daodan.progress.Tests'''

# A step of a script: its seconds and exit code (`jvm.steps`), and how far its tool is while it runs. DAODAN_RUN is the
# number of the run or of the module it builds, where there is more than one.
STEP = f"""{tool_progress.FUNCTIONS}
step() {{
  local name=$1 code
  shift
  echo "DAODAN_STEP begin $name $(date +%s.%N)"
  {tool_progress.watch('${DAODAN_RUN:-0}')}
  "$@"
  code=$?
  {tool_progress.UNWATCH}
  echo "DAODAN_STEP end $name $code $(date +%s.%N)"
  return $code
}}
"""
# `kotlin.jvm.target.validation.mode`, below, is the Kotlin plugin's own: https://kotl.in/gradle/jvm/target-validation
HEAD = r'''set -u
export LANG=C.UTF-8 LC_ALL=C.UTF-8
WORK=${DAODAN_WORK:-/work}${DAODAN_ROOT:+/$DAODAN_ROOT}
OUT=${DAODAN_OUT:-$PHASE_OUT}
SCIP_JAVA=/app/scip-java/bin/scip-java
MAVEN_TARGETROOT="$WORK/.daodan-scip-targetroot"  # `SCIP_INDEX`: outside every module's target/
mkdir -p "$OUT" /app/scip-java/bin "$HOME"
cd "$WORK" || exit 70
''' + STEP + r'''trap 'echo "DAODAN_PEAK $(cat /sys/fs/cgroup/memory.peak 2>/dev/null || echo -)"' EXIT
export JAVA_HOME=${JAVA_HOME:-/daodan/state/jdk}
JDK=17
if [ "${DAODAN_JAVA_EXACT:-}" = 1 ]; then
  JDK=$DAODAN_JDK
else
  for java in /daodan/state/tools/mise/installs/java/*/bin/java; do  # the JDK the preparation installed to run on
    [ -x "$java" ] && "$java" -version 2>&1 | grep -q "version \"\(1\.\)\?$DAODAN_JDK[.\"]" \
      && JAVA_HOME=${java%/bin/java} && JDK=$DAODAN_JDK
  done
fi
export JAVA_HOME
export PATH="$JAVA_HOME/bin:$PATH"
# The Android SDK the preparation installed (`preparation.android`), for the Android plugin in either phase.
[ -d /daodan/state/tools/android/cmdline-tools ] && export ANDROID_HOME=/daodan/state/tools/android
if ! "$JAVA_HOME/bin/java" -version 2>&1 | grep -q "version \"\(1\.\)\?$JDK[.\"]"; then  # JDK 8 is 1.8.0_N
  step jdk sh -c "echo 'no JDK $JDK at $JAVA_HOME'; exit 70"
  exit 70
fi
# The options scip-java's own image gives its JVM, for the compiler classes it reads.
JAVA_OPTS=--add-exports=jdk.compiler/com.sun.tools.javac.api=ALL-UNNAMED
for package in code model tree util; do
  JAVA_OPTS="$JAVA_OPTS --add-exports=jdk.compiler/com.sun.tools.javac.$package=ALL-UNNAMED"
done
export JAVA_OPTS
printf '#!/bin/sh\nexec java $JAVA_OPTS -classpath "%s/*" org.scip_code.scip_java.ScipJava "$@"\n' \
  /daodan/state/scip-java/lib > "$SCIP_JAVA"
chmod +x "$SCIP_JAVA"
# The JVM reads user.home from the account, not HOME: Maven's repository and Gradle's home follow HOME.
JAVA_TOOL_OPTIONS="-XX:MaxRAMPercentage=80.0 -XX:+UseContainerSupport -Duser.home=$HOME"
# HotSpot sizes the heap from the cgroup and its pools from availableProcessors().
# Gradle sizes its worker pool separately. A killed test reaches dynamic.jvm as tests_killed.
if [ -n "${DAODAN_CPUS:-}" ]; then
  JAVA_TOOL_OPTIONS="$JAVA_TOOL_OPTIONS -XX:ActiveProcessorCount=$DAODAN_CPUS -Dorg.gradle.workers.max=$DAODAN_CPUS"
fi
export GRADLE_USER_HOME="$HOME/.gradle"
# A Gradle build finds its toolchains among the image's JDK and those the preparation installed, and downloads
# none: Gradle's `org.gradle.java.installations` properties, in its user home, which every build of a run reads.
# A Kotlin plugin older than the JDK compiles for the newest JVM it knows, while Java compiles for the JDK. Both run here
# on that same JDK, so the difference the plugin stops at is a warning.
paths=/daodan/state/jdk
for java in /daodan/state/tools/mise/installs/java/*/bin/java; do
  [ -x "$java" ] && paths="$paths,${java%/bin/java}"
done
mkdir -p "$GRADLE_USER_HOME" && { printf 'org.gradle.java.installations.%s\n' "paths=$paths" auto-download=false \
  && echo kotlin.jvm.target.validation.mode=warning; } > "$GRADLE_USER_HOME/gradle.properties"
mkdir -p "$GRADLE_USER_HOME/init.d" && cat > "$GRADLE_USER_HOME/init.d/daodan-progress.gradle" <<'GRADLE'
''' + GRADLE_PROGRESS + r'''GRADLE
cat > "$GRADLE_USER_HOME/daodan-progress.gradle" <<'GRADLE'
''' + GRADLE_TASKS + "GRADLE\n"

ON_PATH = (
    "for tool in /daodan/state/tools/*/*/bin/gradle /daodan/state/tools/*/*/bin/mvn; do\n"
    '  [ -f "$tool" ] && PATH="${tool%/*}:$PATH"\ndone\nexport PATH'
)
PREPARE = r'''export JAVA_TOOL_OPTIONS
for zip in /daodan/state/tools/*.zip; do
  [ -f "$zip" ] || continue
  mkdir -p "${zip%.zip}" && (cd "${zip%.zip}" && jar xf "$zip") && rm -f "$zip" || exit 70
done
for tool in /daodan/state/tools/*/*/bin/gradle /daodan/state/tools/*/*/bin/mvn; do
  [ -f "$tool" ] || continue
  chmod +x "${tool%/*}"/*
  PATH="${tool%/*}:$PATH"
  wrapper=gradlew
  [ "${tool##*/}" = mvn ] && wrapper=mvnw
  # scip-java finds a Gradle build by settings.gradle, gradlew, build.gradle or build.gradle.kts, never by
  # settings.gradle.kts alone (a composite build's root): there it finds the wrapper.
  if [ -e "$wrapper" ] || { [ "$wrapper" = gradlew ] && [ -f settings.gradle.kts ]; }; then
    printf '#!/bin/sh\nexec %s "$@"\n' "$tool" > "$wrapper"
    chmod +x "$wrapper"
  fi
done
export PATH
''' + READER + MAVEN_READER


def _is_word_version(text: str) -> bool:
    return (bool(text) and ".." not in text and not text.startswith(".")
            and all(ch.isascii() and (ch.isalnum() or ch in "_.-") for ch in text))


def valid_distribution_url(tool: str, url: str) -> bool:
    """Whether `url` points at an official Gradle or Maven binary archive URL."""
    if tool == "gradle":
        prefix = f"{GRADLE_SITE}gradle-"
        if not url.startswith(prefix):
            return False
        tail = url.removeprefix(prefix)
        for suffix in ("-bin.zip", "-all.zip"):
            if tail.endswith(suffix):
                return _is_word_version(tail[: -len(suffix)])
        return False
    if tool == "maven":
        for host in ("repo.maven.apache.org", "repo1.maven.org"):
            prefix = f"https://{host}/maven2/org/apache/maven/apache-maven/"
            if url.startswith(prefix):
                ver, sep, filename = url.removeprefix(prefix).partition("/")
                return bool(sep) and _is_word_version(ver) and filename == f"apache-maven-{ver}-bin.zip"
    return False


def jdk_vendor(name) -> str | None:
    text = str(name or "").strip().casefold()
    return next((key for key, row in JDK_VENDORS.items() if text in (key.casefold(), row["display"].casefold())), None)


def vendor_label(name) -> str:
    key = jdk_vendor(name)
    return JDK_VENDORS[key]["display"] if key else str(name)


def asked_vendor(words) -> str | None:
    text = str(words or "").strip()
    return None if not text or text.casefold().startswith("any") else text


def vendor_key(name) -> str:
    key = jdk_vendor(name)
    return (JDK_VENDORS[key]["mise"] or key) if key else str(name or "temurin").strip().casefold()


def mise_version(item: dict) -> str:
    row = JDK_VENDORS.get(jdk_vendor(item.get("vendor")) or "") if item.get("tool") == "java" else None
    return f"{row['mise']}-{item['version']}" if row and row["mise"] else str(item.get("version") or "")


def jdk_named(least: int, said: str, stated=(), who: str = "the build", vendor=None) -> tuple[dict, dict | None]:
    asked = asked_vendor(vendor)
    newer = [
        t for t in stated or ()
        if t.get("tool") == "java"
        and (jdk_major(t.get("version")) or 0) >= least
        and (not asked or vendor_key(t.get("vendor")) == vendor_key(asked))
    ]
    if newer:
        return max(newer, key=lambda t: jdk_major(t["version"])), None
    key = jdk_vendor(asked)
    kind = f"{vendor_label(asked)} JDK" if asked else "JDK"
    return (
        {"tool": "java", "version": str(least), **({"vendor": key or asked} if asked else {}), "declared_in": f"{who}'s error"},
        {
            "kind": "jdk_from_build_error",
            "detail": (
                f"{who} said `{said}` and the project states no {kind} at or above {least}: "
                f"the build ran again on {kind} {least}, the version {who}'s error names"
            ),
        },
    )


def android(stated: list[dict]) -> dict:
    """`{files, lines, hosts, gaps}` installing stated Android SDK packages via `sdkmanager`."""
    from daodan.core import preparation as _prep

    wanted_pkgs: list[tuple[str, str]] = []
    gaps: list[dict] = []
    for item in stated:
        tool, version = item.get("tool"), str(item.get("version") or "")
        if tool not in ANDROID:
            continue
        if not _is_word_version(version):
            gaps.append({
                "kind": "toolchain_unavailable",
                "tool": tool,
                "version": version,
                "path": item.get("declared_in"),
                "detail": f"{tool} {version}: no SDK package has that name",
            })
        elif (tool, version) not in wanted_pkgs:
            wanted_pkgs.append((tool, version))
    if not wanted_pkgs:
        return {"files": [], "lines": [], "hosts": (), "gaps": gaps}
    tools = _prep.setup(["cmdline-tools"])
    said = (
        f"tr '\\r' '\\n' < {SDK_LOG} > {SDK_LOG}.txt; {{ grep -oE '(Error|Warning): .*|[^ ]*Exception.*|.*not"
        f" found.*' {SDK_LOG}.txt || tail -n 3 {SDK_LOG}.txt; }} | uniq | head -n 3 | tr -s '\\n' ' '"
    )
    lines = list(tools["lines"])
    for tool, version in wanted_pkgs:
        package = ANDROID[tool].format(version)
        lines.append(
            f"{{ {SDKMANAGER} '{package}' > {SDK_LOG} 2>&1 && [ -d {ANDROID_HOME}/{package.replace(';', '/')} ]; }}"
            f' || echo "DAODAN-MISSING {tool}@{version} {package}: $({said})" >&2'
        )
    return {"files": tools["files"], "lines": lines, "hosts": tools["hosts"], "gaps": gaps}


CONTROLS = {"t": "\t", "n": "\n", "r": "\r", "f": "\f"}  # `Properties.load`'s escapes; any other is the character


def _decoded(node, said) -> str:
    """A key or value as `java.util.Properties.load` decodes it: an escape is its character (`\\uXXXX`, the four
    controls, any other character as itself), a line continuation (`\\` ending a line) joins the next line without
    its line break and leading white space; the rest (a `${...}` the grammar marks) is kept as written."""
    raw, out, at = said(node).encode("utf-8"), [], 0
    for child in node.children:
        start, end = child.start_byte - node.start_byte, child.end_byte - node.start_byte
        if child.type == "escape":
            escape = raw[start + 1:end].decode("utf-8")
            if escape[0] == "u" and len(escape) != 5:  # the grammar takes `\u` alone when four hex digits do not follow
                raise ValueError("malformed \\uxxxx escape")
            out += [raw[at:start].decode("utf-8"), chr(int(escape[1:], 16)) if escape[0] == "u"
                    else CONTROLS.get(escape, escape)]
            at = end
        elif child.type == "\\":
            rest = raw[end:]
            rest = rest[2:] if rest.startswith(b"\r\n") else rest[1:]
            out.append(raw[at:start].decode("utf-8"))
            at = len(raw) - len(rest.lstrip(b" \t\f"))
    return "".join(out) + raw[at:].decode("utf-8")


def parse_properties(text: str) -> tuple[dict[str, str], dict[str, int], str | None]:
    """Each key of a Java `.properties` text -> its value, and -> its line, and where the grammar stopped reading it
    (`syntax error: line N`, None when it read all of it). The properties grammar (tree-sitter) finds each entry, its
    separator (`=`, `:` or white space), escapes and line continuations; `_decoded` reads them as `Properties.load`
    does, the last of a repeated key winning. An entry the grammar does not read (an unclosed `${`, a NUL: `load` takes
    them as text) is left out. ValueError when an escape `\\u` has no four hex digits (`load` refuses it too)."""
    # Evaluated: `javaproperties` (MIT) and `jproperties` (BSD-3-Clause) read a text as `load` does; neither is a
    # dependency of Daodan, which carries the grammar already (`manifest_syntax`).
    # shortcut: the grammar ends a key at a line continuation (`ke\` then `y=v` is the key `key` to `load`), takes a
    # leading separator into the key (`=v` is the empty key to `load`) and a continuation before the separator into the
    # value; take `javaproperties` once a wrapper or daemon file of a project is written so.
    root, said, picked = tree("properties", text, strict=False)
    values, lines = {}, {}
    for prop in picked(root, ("property",)):
        if prop.has_error:
            continue
        key, *rest = (child for child in prop.named_children if child.type in ("key", "value"))
        name = _decoded(key, said)
        values[name], lines[name] = _decoded(rest[0], said) if rest else "", prop.start_point[0] + 1
    return values, lines, _treesitter.check_syntax_errors(root)


def properties(path: Path) -> tuple[dict[str, str], dict[str, int], str | None]:
    """`parse_properties` of a Java `.properties` file."""
    return parse_properties(path.read_text(encoding="utf-8", errors="replace"))


def wanted(project_dir: Path) -> list[tuple[str, str, str | None, str]]:
    """`(tool, url, sha256, where)` of each Gradle or Maven build tool `project_dir` asks for."""
    from daodan.core import confinement, source_files

    project_root, out = Path(project_dir).resolve(), []
    for tool in BUILD_TOOLS:
        if not any((project_root / name).is_file() for name in RESTORES[tool]["marks"]):
            continue
        try:
            wrapper = confinement.safe_subpath(project_root, WRAPPERS[tool])
            loaded = confinement.read_source(project_root, wrapper, source_files.MAX_PARSE_BYTES) if wrapper.is_file() else None
            values, _, unread = parse_properties(loaded[1].decode("utf-8", errors="replace")) if loaded is not None else ({}, {}, None)
        except (OSError, ValueError, confinement.ConfinementError) as error:
            values, unread = {}, str(error)
        if values.get("distributionUrl"):
            out.append((tool, values["distributionUrl"], values.get("distributionSha256Sum") or None, WRAPPERS[tool]))
        elif unread:  # what the grammar did not read may hold it: no default Gradle or Maven for it
            from daodan.core import container
            raise container.Gap(f"the {tool} wrapper ({WRAPPERS[tool]}) could not be read: {unread}",
                                f"check the syntax of {WRAPPERS[tool]}")
    return out


def unwrapped(project_dir: Path, only: str | None = None) -> set[str]:
    """Build tools without a wrapper distribution. Leave wrapper URL and digest validation to builders."""
    if only in ("ant", "sbt"):
        return {only}
    wrapped = {item[0] for item in wanted(project_dir)}
    return {tool for tool in BUILD_TOOLS if tool not in wrapped and only in (None, tool)
            and (tool == only or any((project_dir / name).is_file() for name in RESTORES[tool]["marks"]))}


def registries(project_dir: Path) -> tuple[str, ...]:
    """The registries a build in `project_dir` resolves from, Gradle's plugin portal for a Gradle build: its build files
    say so alone (its wrapper is read where its Gradle is fetched, `builders`)."""
    gradle = any((Path(project_dir) / name).is_file() for name in RESTORES["gradle"]["marks"])
    return READ_ONLY + (PLUGIN_PORTAL if gradle else ())


def sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def fetched(
    url: str,
    target: Path,
    digest: str | None,
    *,
    published: str | None = None,
    sha1_url: str | None = None,
) -> Path:
    """Download `url` once into the shared directory and verify against `digest`, `published` sha256, or `sha1_url`."""
    from daodan.core import container
    from daodan.core.resolve_edges import download, open_url

    sidecar = target.with_name(target.name + ".sha256")
    try:
        if target.is_file():
            if digest is not None:
                if sha256(target) == digest:
                    return target
                raise ValueError(f"checksum mismatch for {url}")
            if sidecar.is_file():
                recorded = sidecar.read_text(encoding="ascii", errors="replace").strip().lower()
                if recorded and sha256(target) == recorded:
                    return target
                raise ValueError(f"cached checksum mismatch for {url}")
            if published:
                with open_url(published, timeout=60) as response:
                    digest = response.read().decode("ascii", "replace").split()[0].lower()
                if sha256(target) != digest:
                    raise ValueError(f"checksum mismatch for {url}")
                sidecar.write_text(digest + "\n", encoding="ascii")
                return target
            if sha1_url:
                with open_url(sha1_url, timeout=60) as response:
                    expected_sha1 = response.read().decode("ascii", "replace").split()[0].lower()
                with target.open("rb") as handle:
                    actual_sha1 = hashlib.file_digest(handle, "sha1").hexdigest()
                if actual_sha1 != expected_sha1:
                    raise ValueError(f"checksum mismatch for {url}")
                sidecar.write_text(sha256(target) + "\n", encoding="ascii")
                return target
            return target
        if digest is None and published:
            with open_url(published, timeout=60) as response:
                digest = response.read().decode("ascii", "replace").split()[0].lower()
        result = download(url, target, sha256=digest, sha1_url=None if digest else sha1_url)
        if digest or sha1_url:
            sidecar.write_text((digest or sha256(result)) + "\n", encoding="ascii")
        return result
    except (OSError, ValueError, IndexError) as error:
        raise container.Gap(
            f"{url} could not be downloaded and verified: {error}",
            "check the connection; with a mismatch, check the wrapper's distributionSha256Sum",
        ) from error


def builders(
    project_dir: Path,
    only: str | None = None,
    *,
    fetch_tool: Callable[..., Path] | None = None,
) -> dict[str, Path]:
    """Container input paths and host files for Temurin's JDK and the build tools `project_dir` asks for."""
    from daodan.core import container, preparation as _prep
    from daodan.core.resolve_edges import shared_engine_dir

    inputs = {JDK_IN: _prep.fetched(*_prep.TEMURIN, JDK_IN.rsplit("/", 1)[1])}
    downloader = fetch_tool or fetched
    for tool, url, digest, where in wanted(project_dir):
        if only not in (None, tool):
            continue
        if not valid_distribution_url(tool, url):
            site = GRADLE_SITE if tool == "gradle" else "Maven Central"
            raise container.Gap(
                f"the {tool} wrapper ({where}) asks for {url}, which is not {site}; nothing is fetched from it",
                f"point distributionUrl in {where} at {site}",
            )
        name = url.rsplit("/", 1)[1]
        inputs[f"{TOOLS}/{name}"] = downloader(
            url,
            shared_engine_dir(tool) / name,
            digest,
            published=url + ".sha256" if tool == "gradle" else None,
            sha1_url=url + ".sha1" if tool == "maven" else None,
        )
    return inputs


def script(
    phase: str,
    body: str,
    *,
    setup: str = "",
    jdk: int = JDK,
    root: str = "",
    java: str = "",
    prepare_head: str = PREPARE,
) -> str:
    """Bash script for `prepare` or `execute` of a Gradle/Maven build in `root` on `jdk` (`java` mise spec)."""
    first = (
        f"# daodan {phase}\nPHASE_OUT={KEPT if phase == 'prepare' else OUT}\nDAODAN_JDK={jdk}\n"
        + (f"DAODAN_ROOT={shlex.quote(root)}\n" if root else "")
    )
    selected = f'export PATH={T}/bin:$PATH\n'
    if java == "latest":
        selected += (f'export JAVA_HOME={T}/mise/default-jdk\n'
                     'DAODAN_JAVA_EXACT=1\n'
                     'read -r _ _ release _ < <("$JAVA_HOME/bin/java" -version 2>&1) || exit 70\n'
                     'release=${release#\\"}; DAODAN_JDK=${release%%.*}\n'
                     'echo "DAODAN-JDK $DAODAN_JDK" >&2\n')
    elif java:
        selected += f"DAODAN_JAVA={shlex.quote(java)}\nDAODAN_JAVA_EXACT=1\n"
        selected += (
            f"export JAVA_HOME={JDK_HOME}\n"
            if java == "bundled"
            else (
                # the binary the toolchains' setup installed executable (`mise.NEED`): the input in IN keeps the
                # mode of the download, not executable
                f'JAVA_HOME=$(MISE_DATA_DIR={T}/mise {T}/bin/mise where "java@$DAODAN_JAVA") || exit 70\n'
                "export JAVA_HOME\n"
            )
        )
    if phase == "prepare":
        return f"{first}{UNPACK_JDK}{setup}{selected}{HEAD}{prepare_head}{body}"
    # Before any step of the body: a step that began proves that this copy ended (`indexers.jvm.came_back`).
    carry = f'if [ -z "${{DAODAN_OUT:-}}" ] && [ -d {KEPT} ]; then cp -a {KEPT}/. "$OUT"/ || exit 70; fi\n'
    return f"{first}{UNPACK_JDK}{selected}{HEAD}{carry}export JAVA_TOOL_OPTIONS\n{body}"


# Not the specialists' `toolchains(record, one)` hook: a JVM start takes its JDK from `jvm_build` below (the app's
# `jvm` key), so the specialist states no toolchains of its own to the runner.
def record_toolchains(record: dict) -> list[dict]:
    return [item for item in record.get("toolchains", []) if item.get("tool") in ("java", "ant", "sbt", *BUILD_TOOLS, *ANDROID)]


def daemon_jdk(item: dict) -> bool:
    return item.get("declared_in", "").split("#")[0].endswith(DAEMON)


def for_tool(stated, tool: str | None) -> list[dict]:
    return [
        item for item in stated or ()
        if tool in (None, "gradle") or (not daemon_jdk(item) and item.get("tool") != "gradle")
    ]


def wanted_jdk(stated, root: str | None = None) -> dict | None:
    java = project_first((item for item in stated or () if item.get("tool") == "java"), root)
    java = [item for item in java if daemon_jdk(item)] or java
    default_vendor = vendor_key(None)
    other = lambda item: vendor_key(item.get("vendor")) != default_vendor  # noqa: E731
    above = [
        item for item in java
        if (jdk_major(item.get("version")) or 0) > JDK or (jdk_major(item.get("version")) == JDK and other(item))
    ]
    return max(above, key=lambda item: (jdk_major(item["version"]), other(item))) if above else None


def applying(stated, root: str) -> list[dict]:
    return [
        item for item in stated or ()
        for file in [item.get("declared_in", "").split("#")[0]]
        if inside(file, root) or inside(root, file.rpartition("/")[0])
    ]


def build_jdk(run: dict, stated) -> dict | None:
    filtered = [item for item in applying(for_tool(stated, run["tool"]), run["root"]) if item.get("tool") == "java"]
    above = wanted_jdk(filtered, run["root"])
    if above or run["tool"] != "maven":
        return above
    poms = [
        item for item in filtered
        if item.get("declared_in", "").split("#")[0].rsplit("/", 1)[-1] == "pom.xml"
        and inside(item["declared_in"].split("#")[0], run["root"])
    ]
    if not poms or any(item["declared_in"].endswith("release") for item in poms):
        return None
    newest = max(poms, key=lambda item: jdk_major(item["version"]) or 0)
    level = jdk_major(newest["version"]) or JDK
    return {**newest, "version": str(max(level, 8)), "stated": newest["version"]} if level < JDK else None


def default_java(stated) -> str:
    """The bundled JDK satisfies a declared compiler level or a pinned Gradle release (whose official
    compatibility matrix bounds its maximum JVM; a plugin needing > 17 retries via `gradle.asked_jdk`).
    Only an unconstrained JVM build follows latest."""
    return (
        "bundled"
        if any(
            item.get("tool") in ("java", "gradle") and str(item.get("version") or "").strip()
            for item in stated or ()
        )
        else "latest"
    )


def jdks(jdk: dict | None, stated_toolchains, builders=()) -> dict:
    from daodan.core import preparation as _prep

    others, runs_on = {}, jdk_major(jdk["version"]) if jdk else JDK
    for item in stated_toolchains:
        major = jdk_major(item.get("version")) if item.get("tool") == "java" else None
        if major and major >= 8 and ".gradle" in item.get("declared_in", "") and major not in (JDK, runs_on):
            others.setdefault(major, {**item, "version": str(major)})
    required = set(builders)
    if not jdk and default_java(stated_toolchains) == "latest":
        required.add("java")
    parts = [_prep.toolchains([item]) for item in [*([jdk] if jdk else []), *others.values()]]
    if required:
        parts.append(_prep.toolchains([item for item in stated_toolchains if item.get("tool") in builders],
                                      required=required))
    return {
        "files": list(dict.fromkeys(file for part in parts for file in part["files"])),
        "lines": ([f"mkdir -p {T}/bin"] if parts else []) + [line for part in parts for line in part["lines"]],
        "hosts": tuple(dict.fromkeys(host for part in parts for host in part["hosts"])),
        "gaps": [gap for part in parts for gap in part["gaps"]],
    }


def build_tools(record: dict) -> dict[str, list[str]]:
    from daodan.core import premap

    found: dict[str, list[str]] = {}
    for kinds, tool in zip(BUILDS, BUILD_TOOLS):
        roots = premap.roots(record, kinds)
        for root in outermost(sorted(roots)):
            found.setdefault(root, []).append(tool)
    return found


def restore_lines(project_dir: Path) -> str:
    """The Gradle and Maven restores of the build files the snapshot perimeter walks (`perimeter_files`), the files the
    snapshot's modules come from. The container's copy holds each of them, and also the files Git tracks where the walk
    does not go (a dot folder, a vendored one), which get no restore."""
    marks = {mark for manager in ("gradle", "maven") for mark in RESTORES[manager]["marks"]}
    files = [rel for rel in perimeter_files(project_dir) if posixpath.basename(rel) in marks]
    return "".join(
        restore_line(RESTORES, manager, folders) + "\n"
        for manager, folders in restores_for(RESTORES, files).items()
        if manager in ("gradle", "maven")
    )


def maven_providers(words: list[str]) -> list[str]:
    """Fetch Maven Surefire/Failsafe test providers in preparation without executing test JVMs."""
    online = shlex.join(word for word in words if word not in ("-o", "--offline"))
    return [
        f"mkdir -p {NO_JVM}/bin && printf '#!/bin/sh\\nexit 0\\n' > {NO_JVM}/bin/java && chmod +x {NO_JVM}/bin/java",
        f'cp "$JAVA_HOME/release" {NO_JVM}/ 2>/dev/null',
        f"step providers {online} -DforkCount=1 -Djvm={NO_JVM}/bin/java",
    ]


def jvm_build(record: dict, root: str, tool: str) -> dict:
    """Resolve the enclosing Gradle or Maven build folder and declared JDK for a JVM start."""
    norm = posixpath.normpath(root or ".")
    build = next(
        (held for held, tools in build_tools(record).items() if tool in tools and inside(norm, held)),
        "" if norm == "." else norm,
    )
    stated = applying(for_tool(record_toolchains(record), tool), build)
    runtime_files = {
        posixpath.join(build, name)
        for name in (JAVA_VERSION, TOOL_VERSIONS, "mise.toml", ".mise.toml", DAEMON)
    }
    runtime_jdks = [
        item for item in stated
        if item["tool"] == "java"
        and item["declared_in"].partition("#")[0] in runtime_files
        and tool_request(str(item.get("version") or "")) == "pin"
    ]
    pinned = max(runtime_jdks, key=lambda item: (daemon_jdk(item), item["declared_in"].count("/")), default=None)
    return {"root": build, "jdk": pinned or build_jdk({"root": build, "tool": tool}, stated), "toolchains": stated}


def build_jdk_major(build: dict) -> int:
    return jdk_major(build["jdk"]["version"]) if build["jdk"] else JDK


def jvm_prepared(
    root: str,
    tool: str,
    build: dict,
    chain: dict,
    *,
    providers: bool = False,
    restore_fn: Callable[..., str] | None = None,
    number: int = 0,
) -> str:
    """Build the preparation bash command for one Gradle/Maven project; `number` is the module its count is of (`STEP`)."""
    build_restore = restore_fn or (lambda mgr, folders: restore_line(RESTORES, mgr, folders))
    body = f"DAODAN_RUN={number}\n{build_restore(tool, ['.'])}\nstep compile {APP_COMPILE[tool]}\n"
    if providers:
        body += "\n".join(maven_providers(MAVEN_TEST)) + "\n"
    body += TESTS_READER + "\n"
    bash = script(
        "prepare",
        body,
        setup="".join(f"{line}\n" for line in chain["lines"]),
        jdk=build_jdk_major(build),
        root=root,
        java=mise_version(build["jdk"]) if build["jdk"] else default_java(build["toolchains"]),
    )
    return f"bash -c {shlex.quote(bash)}"


def jvm_started(build: dict, line: str, *, number: int | None = None) -> str:
    """Wrap a JVM start/build/test command under `script` with the build tools on PATH and Gradle daemon off."""
    version = "" if number is None else (
        f"""v=$(java -version 2>&1 | awk -F '"' '$1 ~ /version $/ && $2 {{print $2; exit}}')
printf 'DAODAN-VERSION {number} java %s\\n' "$v"
"""
    )
    body = (
        f"{ON_PATH}\nexport JAVA_TOOL_OPTIONS"
        f' GRADLE_OPTS="${{GRADLE_OPTS:-}} -Dorg.gradle.daemon=false"\n{version}{line}\n'
    )
    bash = script(
        "execute",
        body,
        jdk=build_jdk_major(build),
        root=build["root"],
        java=mise_version(build["jdk"]) if build["jdk"] else default_java(build["toolchains"]),
    )
    return f"DAODAN_OUT={OUT} bash -c {shlex.quote(bash)}"


def used(one: dict) -> bool:
    return "jvm" in one or one.get("family") in BUILD_TOOLS


def family(entry: dict, _record: dict) -> str | None:
    return PROGRAMS_MAP.get(posixpath.basename(entry["runner"]))


def plan(
    project: Path,
    planned: dict,
    *,
    mised: set[str] | frozenset[str] = frozenset(),
    restore_fn: Callable[..., str] | None = None,
) -> PreparationPlan:
    """Plan JDK installations, wrapper inputs, registries, and preparation scripts for Gradle/Maven modules."""
    apps = planned.get("apps") or ()
    builds = {(one["jvm"]["root"], one["family"]): one["jvm"] for one in apps if "jvm" in one}
    if not builds:
        return {}
    numbers = {(one["jvm"]["root"], one["family"]): one.get("_index", index)  # the first module of each build
               for index, one in reversed(list(enumerate(apps))) if "jvm" in one}
    maven_tests = {one["jvm"]["root"] for one in apps if one.get("family") == "maven" and one.get("verify")}
    jvm_chains = [jdks(build["jdk"], build["toolchains"], unwrapped(Path(project) / root, tool))
                  for (root, tool), build in builds.items()]
    hosts = tuple(
        host
        for (root, tool), chain in zip(builds, jvm_chains)
        for host in (*registries(Path(project) / root), *RESTORES[tool]["hosts"], *chain["hosts"])
    )
    return {
        "hosts": hosts,
        "gaps": [gap for chain in jvm_chains for gap in chain["gaps"]],
        "jvm": [
            jvm_prepared(
                root, tool, build, chain,
                providers=tool == "maven" and root in maven_tests,
                restore_fn=restore_fn,
                number=numbers[root, tool],
            )
            for ((root, tool), build), chain in zip(builds.items(), jvm_chains)
        ],
        "jvm_files": [file for chain in jvm_chains for file in chain["files"]],
        "builds": list(builds),
    }
