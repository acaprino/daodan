# Gradle

Gradle is the programmable JVM and Android build tool whose builds are Groovy or Kotlin scripts (`build.gradle`,
`build.gradle.kts`). Family: [JVM build tools](families/jvm.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | static read, container model, start commands, restore, step 5 index (Java, Kotlin, Android), step 7 observed tests and starts |
| Official site | [gradle.org](https://gradle.org/) |
| Project version | Verified wrapper distribution for builds, otherwise the project request or the latest stable release |
| Android SDK | command-line tools `15859902`: `CMDLINE_TOOLS_NEED` in `preparation/jvm.py` |
| Trigger files | `settings.gradle`, `settings.gradle.kts`, `build.gradle`, `build.gradle.kts`; `gradle/wrapper/gradle-wrapper.properties` for the version of steps 5 and 7; `gradle/gradle-daemon-jvm.properties` and `gradle/libs.versions.toml`, read by `jvm-files` |
| `build-tools.json` gate | `"gradle": ["gradle"]` |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 3 `recognize_stack` | host | as the [family](families/jvm.md#recognition) | the `gradle` source is enabled |
| 3 `recognize_stack` | host | reads the releases of `gradle.lockfile` and `buildscript-gradle.lockfile`, without the configurations that need them | [`lockfiles`](../../architecture/steps/03-recognize-stack.md#lockfiles) |
| 4 `find_modules` | host (`jvm-files`), container (`gradle`, phase `prepare`) | `gradle help` with the init script `gradle_model.gradle` in each folder with a settings script (each is a build's root) and each top folder with only a build script: Gradle's own model of every build it loads (root, included builds, `buildSrc`); a folder whose build an earlier command configured, a project of a build it printed and a build among a configured project's resources run no Gradle of their own | `units` of kind `gradle-project` named by path, a `gradle` `workspace` per build, `toolchains` (`java`, `android-sdk`, `android-build-tools`), `packages` with `role` `bom` for each platform, `starts` |
| 5 `link_calls` | container | as the [family](families/jvm.md#step-5-analyzers): scip-java's own Gradle tasks with Daodan's init script; with an Android SDK installed, each project's debug compile tasks too | `index.scip`, `index-forward.scip`, `javap.json`, `kotlin-configs/`, `kotlin-answers.jsonl` |
| 7 `run_and_observe` | container | as the [family](families/jvm.md#step-7-tests-and-starts): the Test tasks an init script names, run offline under the agent; a start by `bootRun` or `run`, on a private screen for a [program with a window](#programs-with-a-window) | observed call sites, test counts, running apps |

The init script reports only the Java and Kotlin targets the build sets, never a default: the toolchain's
`languageVersion`, `sourceCompatibility`, `targetCompatibility`, `options.release`, Kotlin's `jvmTarget`; with the
Android plugin, `compileSdk` and `buildToolsVersion`. A project is a start when it applies
`org.springframework.boot` (`bootRun`), `application` (`run`) or `org.jetbrains.compose` with its `run` task; the first
wins, and the entry has no port.

## Programs with a window

Two plugins put a start on the `desktop` surface ([decision](../../adr/2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md)):

- `org.jetbrains.compose`, where the project has the `run` task that Compose adds for a desktop application;
- `org.openjfx.javafxplugin` or `org.jetbrains.compose` beside `application`, whose task `run` then is. The surface is
  inferred, because the plugin does not say that the program opens a window: a `ui.json` of the project can state another.

The preparation installs the GTK, OpenGL, X11 and font libraries that JavaFX, Compose and the JDK's own windows need. A
Swing program that applies only `application` is not seen, unless a [desktop entry](../../architecture/services/desktop-windows.md#the-path-of-one-app)
of the project runs it.

**Example.** The shop's `:till` applies Compose and has the task `run`. Daodan runs `gradle :till:run` on a private screen
and waits for its window.

## Fast scan

The fast scan reads literal package arguments and catalog uses in `plugins`, `dependencies` and `constraints` from
the Kotlin and Groovy syntax trees, in any configuration a call names ([family](families/jvm.md)) and in a Kotlin source set
(`commonMain.dependencies { }`). It reads every `*.gradle` and `*.gradle.kts` of the project: also one that another script
applies, and an init script. What a script leaves to Gradle is a `manifest_partial` gap with its lines, in both
scans, because the background run's model states only the platforms:

- a dependency in another form, as a map, a computed name, a function of the build or a method in the block of a plugin
  (`intellijPlatform { plugin("id:version") }`, which is no Maven package);
- a dependency inside a condition, a loop or a function. A coordinate written in full there is a package too, and the gap
  says that Gradle alone knows whether it applies;
- a script that `apply from` takes from elsewhere, as a URL or a file that a tool generates.

The TOML catalog supplies versions and declaration lines. A missing grammar or syntax error leaves a
`manifest_unreadable` gap for that file. Check the reported syntax or grammar and repeat the scan. A script that is no
build's has that gap only where it names a dependency, a plugin or another script: one that only publishes an artifact
hides nothing. A package written both inside a condition and outside it has the line outside.

**Example.** The shop's `till/build.gradle.kts` has `if (release) { implementation("org.invented:signer:2") }` and
`apply(from = "https://shop.example/publish.gradle.kts")`. The map shows `org.invented:signer` 2 at its line, with a gap
that says the line is conditional, and another gap at the line that applies the script.

The background run asks Gradle for project paths, the root display name, the included builds and the project
dependencies. This keeps relocated projects and projects without a build file in the correct workspace.
The wrapper can state a tool version before Gradle supplies the root unit that owns its configuration.

A plugin is one package, named by the artifact that Gradle publishes for it: `<id>:<id>.gradle.plugin`. An `alias` of the
version catalog is a use of the catalog's row. A plugin that comes with Gradle has no artifact and is no package.

**Example.** The shop's catalog gives `ksp = { id = "com.example.ksp", version = "2.0" }` and two build scripts apply it
with `alias(libs.plugins.ksp)`. Daodan shows `com.example.ksp:com.example.ksp.gradle.plugin` 2.0 once, at the line of the
catalog, used in both scripts.

## Commands Daodan runs

Step 4 (`GRADLE_OPTS=-Xmx512m`, `LC_ALL=C.UTF-8`; `$1` is the init script's text):

```sh
grep -qsxF "$PWD" /tmp/gradle-answered.txt && exit 0; rm -f /tmp/gradle-configured.txt
i=$(mktemp) && printf %s "$1" > "$i" && gradle --no-daemon --console=plain -q --no-configure-on-demand \
  --init-script "$i" help; r=$?
[ $r -eq 0 ] && cat /tmp/gradle-configured.txt >> /tmp/gradle-answered.txt 2>/dev/null; exit $r
```

The init script lists the folders a run answers for: each project's folder but its build's root, and each folder with
a settings file among a configured project's resources, in `gradle-answered.txt`; the root of each build it
configured in `gradle-configured.txt`, which joins the first list only when the run exits 0. A later command in a
listed folder exits 0 with no output.

Restore, and the Android packages the pre-map states:

```sh
gradle --no-daemon --console=plain -q dependencies
yes | sdkmanager --licenses
sdkmanager 'platforms;android-<level>'
sdkmanager 'build-tools;<version>'
```

Step 5:

```sh
"$SCIP_JAVA" index --output "$OUT/index.scip" --build-tool=gradle -- \
  clean scipPrintDependencies scipCompileAll [daodanAndroidCompile] --init-script "$init"
"$SCIP_JAVA" aggregate --no-emit-inverse-relationships --output "$OUT/index-forward.scip" build/scip-targetroot
```

Step 7, observed tests (preparation, then execution under the agent):

```sh
env DAODAN_TESTS="$OUT/test-tasks.txt" gradle --no-daemon --console=plain --init-script /daodan/state/in/dynamic-jvm/tests.gradle daodanTests
timeout -k 30 3600 gradle --no-daemon --offline --continue --console=plain <test task paths>
```

Step 7, starts (`GRADLE_OPTS` gets `-Dorg.gradle.daemon=false`):

```sh
gradle --no-daemon --console=plain classes
gradle <path>:bootRun
gradle <path>:run
```

## Progress

[`total`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool), returned in steps 5 and 7.

An init script in Gradle's user home takes the total from the build's task graph (`gradle.taskGraph.whenReady`) and gives
it to a build service that hears each task end
([`BuildEventsListenerRegistry`](https://docs.gradle.org/current/javadoc/org/gradle/build/event/BuildEventsListenerRegistry.html)),
also when the tasks come from the configuration cache. The unit is `tasks`. It does not cover:

- the restore, whose time goes in downloads: Gradle's Tooling API gives the bytes of one file at a time;
- a Gradle older than 6.9.4: before 6.1 there is no such registry, and 6.1 itself fails a build that includes another one
  once the listener is there;
- the tasks of a `buildSrc` or of a build taken in with `includeBuild`, which are builds of their own;
- a second Gradle that a task or a test starts with the same user home: it says its own tasks over the count.

Where the graph has one `Test` task, the unit is `tests` while it runs: the init script adds
[the listener of the JUnit Platform](../languages.md#progress-of-the-tools-without-a-card) to its class path. The count
stays at the tasks where:

- the graph has more than one `Test` task, or the task runs its tests in more than one JVM (`maxParallelForks`,
  `forkEvery`);
- `junit-platform-launcher` is not on the class path of the tests. Before Gradle 9, which
  [asks for it](https://docs.gradle.org/current/userguide/java_testing.html), Gradle then uses a launcher of its own that
  does not see the project's classes, and a listener there would make it leave tests out;
- the tests run on JUnit 4 without the Platform, or on TestNG.

**Example.** The shop's `billing` compiles, then runs its 60 tests in one task. The page says «41 di 126 task, 32%», then
«14 di 60 test, 23%» while they run, and «42 di 126 task, 33%» once they have ended.

## Code

- `daodan/core/premap/gradle.py`, `gradle_model.gradle`, `gradle_syntax.py`, `jvm_files.py`
- `daodan/core/preparation/jvm.py` (`RESTORES["gradle"]`, `android`, `wanted`; `GRADLE_PROGRESS`, `GRADLE_TASKS` and
  `TESTS_READER`, the progress, with the classes of `preparation/jvm_progress/`),
  `daodan/core/container_runner.py` (`TOOLS["gradle"]`)
- `daodan/core/indexers/jvm.py` (`SCIP_GRADLE`, `ANDROID_GRADLE`, `RAISE_LEVELS`), `java.py`, `kotlin.py`
- `daodan/core/dynamic/jvm.py`, `daodan/core/dynamic/jvm_record/tests.gradle`, `daodan/core/dynamic/runner.py`

## Limits and known gaps

- A build whose settings did not evaluate is `model_failed`. One that failed while configuring keeps its projects
  and is `model_partial`: its edges, targets and starts are unknown. An included build whose own run stops before its
  settings, after an earlier run printed them, keeps that run's projects and is `model_partial` too.
- Step 4 uses the detected version or the latest stable release. Builds use the
  [verified wrapper distribution](families/jvm.md#official-distributions-and-wrappers) where present.
- A step 4 command that fails because a plugin needs a newer JVM runs once more on the JDK Gradle names:
  `jdk_from_build_error`.
- A Kotlin plugin older than the JDK compiles for the newest JVM it knows, while Java compiles for the JDK. The plugin
  stops at the difference. Here both run on the same JDK, so Daodan asks the plugin for a warning
  (`kotlin.jvm.target.validation.mode`, in the `gradle.properties` of the run's own Gradle home,
  [decision](../../adr/2026-12-27-meet-a-projects-minimum-with-the-latest-release-and-the-tools-own-switch.md)). **Example.** The shop's
  `:till` applies Kotlin 2.2.20 and has one Java file. On JDK 27, Kotlin writes for 24 and Java for 27: the build says so
  and goes on.
- The hosts of the repositories a build's settings declare are never opened by the runner itself: they become
  `approval_required` or `host_denied`.
- An Android value the plugin's model does not give is `toolchain_undeclared`; an SDK package whose version is not a
  plain name, or that `sdkmanager` does not install, is `toolchain_unavailable`.
- A Gradle build's Java version lives in scripts only Gradle runs: `jvm-files` states it only from
  `gradle/gradle-daemon-jvm.properties`, else `toolchain_undeclared` at the build's folder. A build that configures
  in the background run closes that gap: Gradle's model states the targets the build sets, or the build sets none.
  The model runs with configure on demand off, so every project of the root build is configured; an included build
  that no project record shows configured (one the root build does not need), or that a failed run configured, is
  configured in its own folder by its own settings, and keeps its gap only when that run fails too. A project of the
  root build with settings of its own is the root build's project: the root's run answers for its folder, and no run
  happens there. A folder with settings that no run lists (a sample no build includes) is a build of its own.
- A folder with a settings file among the resources of a project Gradle configured (a TestKit fixture under
  `src/test/resources`) is data that project's build copies, not a build it loads: no run, no unit there or for a
  build file below it (the fixture's own projects), and its Java gap is answered.
- Step 5: a build that stops without `google-services.json` is `build_input_missing`. A build that gives no index and
  states a Java under 17 is built once more with its levels and toolchain raised: `build_edited`; a toolchain under 17
  where the plugin does not load is `jdk_unsupported`.
- A rule of a configuration, as `resolutionStrategy.force`, is no dependency and is not read.
- `apply { from(…) }`, the block form, leaves no gap. `kotlin("test")` is a package for Mercury and a dependency not read for
  `jvm-files`.
- The Groovy grammar does not read a list at the start of a statement nor `a ? b : c`: the whole script is then
  `manifest_unreadable`.
- Gradle scripts (`.kts`) and `buildSrc` have no document in the Kotlin index: no Kotlin compile task scip-java reads
  compiles them. A project whose Kotlin is only those is `unavailable`.
- A build that clears its test JVMs' environment (Gradle's `environment`) is `not_observed`.

## Tests

- `tests/test_codebase_map_premap_versions.py` replays Gradle's recorded answers. When the invocation
  or init script changes, run `tests/fixtures/premap/versions/gradle/record.py --all` in a container (its image waits
  for its [conversion](../../backlog.md#8-prove-che-aspettano-la-conversione-da-modal)) and replace the recordings with the files
  from `gradle-answers.json`.
- `tests/test_codebase_map_indexers_jvm.py`
- `tests/test_codebase_map_dynamic_jvm.py`
- `tests/test_tool_progress.py`, with a real Gradle where the machine has one
- `tests/test_real_jvm_build_tools.py`
- Real-project measures: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/jvm-and-dotnet.md)
