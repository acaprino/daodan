# JVM and .NET on real projects

## Question

On public projects, do Ant, Maven, Gradle, sbt, the Clojure CLI and .NET give Daodan their model, and does step 7
build, start, test and record calls with them in the container?

## Component

- Models: `daodan/core/premap/ant.py`, `maven.py`, `gradle.py`, `sbt.py`, `clojure.py`, `dotnet.py`.
- Preparation: `daodan/core/preparation/jvm.py`, `ant.py`, `sbt.py`, `clojure.py`, `dotnet.py`.
- Runs and recorders: `daodan/core/dynamic/jvm.py`, `dotnet.py`, `runner.py`.
- Cards: [JVM family](../../docs/reference/build-tools/families/jvm.md),
  [.NET](../../docs/reference/build-tools/dotnet.md).

Decisions: [Collect dependencies during module discovery and indexing](../../docs/adr/2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md),
[Take Gradle and Maven only from verified official distributions](../../docs/adr/2026-12-11-take-gradle-and-maven-only-from-verified-official-distributions.md),
[Record .NET calls with Daodan's own IL rewriter](../../docs/adr/2026-12-11-record-dotnet-calls-with-daodans-own-il-rewriter-and-startup-hook.md).

## Method

Tests of [`tests/test_real_jvm_build_tools.py`](../../tests/test_real_jvm_build_tools.py) and
[`tests/test_clojure_aliases.py`](../../tests/test_clojure_aliases.py), on Modal with Daodan's engine, on public
repositories at pinned commits. A host outside the default policy is approved once, for that checkout only
(`dl.google.com` for Gradle, `scala.jfrog.io` for sbt). [replay-and-scope.md](replay-and-scope.md) has the commands
that replay the folder.

## Decision rule

A row passes when the tool returns its model in the container, Daodan names the module at its manifest, and the run
ends with what the case checks: an artifact, a test result, a program's output or recorded call sites.

## Result

| Tool | Project | Result | Provenance |
| --- | --- | --- | --- |
| Ant 1.10.18 | `apache/ant` | The model gives the module at `build.xml`; the build produces `ant.jar`. The project's deliberately invalid XML fixtures keep the parser's message as a gap. | [`jvm-real-graph.json`](results/jvm-real-graph.json), Modal `ap-36fpH4Of4SLG9GLTB47l31`; [`ant-real-diagnostics.json`](results/ant-real-diagnostics.json), Modal `ap-64vC5yZiLB5hxZWE5giRr4` |
| Ant, JUnit tests | `norkator/cryptography` | The model gives the test `ant Cryptography` (`build.xml:53`). Step 7 runs it under the JVM agent: 117 JUnit tests (0 failures, 3 errors of the project) in 39 JVMs, 1,982 call sites placed. | [`ant-junit.json`](results/ant-junit.json), Modal `ap-frHHFDLqE34Ps9X8smDv77` |
| Maven 3.10.0 | `apache/commons-csv` | The effective POM gives the module; `mvn test` with a UTF-8 locale reports 923 tests, 11 skipped, no failure. | [`jvm-real-graph.json`](results/jvm-real-graph.json) |
| Gradle 9.9.1 | `gradle/gradle-build-scan-quickstart` | The model gives the root project at `build.gradle.kts`; `gradle test` succeeds. | the same |
| sbt 1.13.1 | `scala/scala-java8-compat` | The model gives the module at `build.sbt`, 3 command nodes, 1 build and 1 test. Step 7 runs one test class under the JVM agent: 25 tests, 2 JVMs, 289 call sites. | [`lotto4-jvm-systems.json`](results/lotto4-jvm-systems.json), Modal `ap-UKJqWmDRMp0kf45CgF18uK` |
| .NET 10.0.404 | `dotnet/samples`, `HelloMsBuild` | The MSBuild model gives the module at `Hello.csproj`; `dotnet restore` and the start succeed. The program, built for .NET 7, prints `Hello World!` with `DOTNET_ROLL_FORWARD=Major`. | [`jvm-real-graph.json`](results/jvm-real-graph.json) |
| Clojure CLI | `cognitect-labs/test-runner` | `deps.edn` is a unit without a container run; the `clojure` family prepares offline dependencies and runs `-M:test` offline, exit 0. The nodes of the aliases are in [native-command-sources.md](native-command-sources.md). | [`lotto4-jvm-systems.json`](results/lotto4-jvm-systems.json) |

The results files record no date.

## Limits

- `ant-junit.json` holds one project.
- The pinned Stack Analyser release emits no `clojure` id on the three Clojure projects
  ([`clojure-stack.json`](results/clojure-stack.json)); the Clojure source is triggered by `deps.edn`.
- That Stack Analyser recognises Maven, Gradle, sbt and .NET on these projects was measured in Modal
  `ap-m2IqspRXCeGrk2YbwSZ9DE`; no results file holds it.
- [`results/jvm-real.json`](results/jvm-real.json), the [`jvm-real.json`](jvm-real.json) at the root of this folder and
  [`ant-diagnostics.json`](results/ant-diagnostics.json) hold earlier measures of the same cases; the rows above do
  not use them.
