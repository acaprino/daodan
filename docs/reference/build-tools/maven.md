# Apache Maven

Maven is the JVM build tool and dependency manager that builds a reactor of modules from `pom.xml` files.
Family: [JVM build tools](families/jvm.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | static read, container model, start commands, restore, step 5 index (Java, Kotlin), step 7 observed tests and starts |
| Official site | [maven.apache.org](https://maven.apache.org/) |
| Project version | Verified wrapper distribution for builds, otherwise the project request or the latest stable release |
| Pinned plugins | `maven-help-plugin:3.5.1` (`HELP` in `premap/maven.py`), `maven-dependency-plugin:3.8.1` (`RESTORES["maven"]` in `preparation/jvm.py`) |
| Trigger files | `pom.xml`; `.mvn/wrapper/maven-wrapper.properties` for the version of steps 5 and 7 |
| `build-tools.json` gate | `"maven": ["maven"]` |

## In the pipeline

POM and MSBuild XML share one Expat reader for element locations. A comment that mentions a coordinate cannot supply its line.

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 3 `recognize_stack` | host | as the [family](families/jvm.md#recognition) | the `maven` source is enabled |
| 4 `find_modules` | host (`jvm-files`), container (`maven`, phase `prepare`) | the effective POM of each top folder that holds a `pom.xml`: inheritance and interpolation resolved, profiles activated as their `activation` says | `units` of kind `maven-module` named `groupId:artifactId` (source folders, reactor dependencies, repositories' origins, `compile_excludes`), a `maven` `workspace`, `packages`, `starts` |
| 5 `link_calls` | container | as the [family](families/jvm.md#step-5-analyzers); Maven's Kotlin is indexed after the build by the Kotlin Analysis API indexer scip-java ships, module by module | `index.scip`, `index-forward.scip`, `javap.json`, `kotlin-answers.jsonl` |
| 7 `run_and_observe` | container | as the [family](families/jvm.md#step-7-tests-and-starts): the `test` phase under the agent; a start by `spring-boot:run`, `javafx:run` or `exec:java` | observed call sites, test counts, running apps |

A module is a start when its effective POM holds `spring-boot-maven-plugin`, or `javafx-maven-plugin` or
`exec-maven-plugin` with a `mainClass` (`STARTS`; the first wins). The `mainClass` is the one a command line uses: the
plugin's own configuration, or that of its execution `default-cli`. The entry has no port and needs no build first.

## Programs with a window

`javafx-maven-plugin` runs a JavaFX application, so its start is on the `desktop` surface
([decision](../../adr/2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md)). The preparation installs the GTK, OpenGL, X11 and font libraries JavaFX needs.

**Example.** The shop's `till` configures the plugin with `mainClass` `shop.till.Main`. Daodan runs
`mvn -pl com.shop:till javafx:run` on a private screen and waits for its window.

## Fast scan

The XML parser reads the POM's direct toolchain declarations, package versions, parent, plugin and build extension
coordinates and their source lines. A coordinate can name a property of the same POM, or the group, the artifact and
the version of the POM or of its parent, as `${project.version}`, `${pom.version}`, `${version}` or
`${parent.version}`. Maven looks at the prefixed names first, then at the properties, then at the bare ones, and so
does Daodan. A text longer than 1,024 characters is cut in a row and in a gap, and gives no name and no version. A
dependency or plugin without a version takes the one the same POM's `dependencyManagement` or `pluginManagement`
section writes. Invalid XML leaves a `manifest_unreadable` gap for that POM. Correct the XML and repeat the scan.
Values that depend on an undeclared compiler property leave a `toolchain_undeclared` gap.

The background run asks Maven for the effective reactor with active profiles. It supplies each module's coordinates,
artifact name, description, source folders, workspace membership and edges to the other modules.
Each aggregator owns only the reactor projects listed in its effective `<modules>`. Nested aggregators
keep their own members regardless of the order Maven prints. A module path without a matching reactor
project leaves a `model_partial` gap on the declaring POM.

## Imported BOMs

A BOM is a POM that lists versions. A module imports it in `dependencyManagement` with type `pom` and scope `import`,
and the libraries it then asks for need no version of their own. Daodan keeps three facts apart:

- The import is a package with the role `bom`, at its line in the POM. `expression` holds what the POM writes where
  that names a property.
- A library that a module asks for is a package at that module's POM. A BOM adds none by itself.
- A BOM that is a module of the same project is a unit, no external package, in the fast scan too. Another release of it
  is external: Maven takes that one from a registry.

**Example.** The shop has `shop-bom` 2.0 among its modules. `samples/pom.xml` imports the published `shop-bom` 1.4. The map
shows 1.4 as an external BOM of the samples, and no package for the modules that import 2.0.

Maven's effective POM leaves the import out and marks each managed version with the model that wrote it. The background
run resolves the import with the properties of the effective POM, those of the parents included. Maven is a source of its
release only with a proof:

- a managed version has the mark of that release;
- or no mark of that BOM can exist, because it only imports others, and nothing can have changed what the POM
  writes: no `-D` of `.mvn/maven.config` or `.mvn/jvm.config` names its property, and the POM imports it once, its
  profiles included.

In every other case the release is the one that the POM writes, stated by the readers of the file alone. Where the marks
show the BOM only at another release, a `model_partial` gap names the BOM with both. Where the POM does not give the name
of the BOM, the gap on that name stays open. An import of a profile has a row at its own line, beside the one it replaces:
the map does not call the two releases a conflict.

**Example.** The `next` profile of the shop's `orders` imports `platform-bom` 8.0 in place of 7.2.1. Daodan shows two rows,
one for each line. In a build that leaves `next` off, Maven is a source of 7.2.1 only.

**Example.** `.mvn/maven.config` of the shop has `-Dplatform.version=8.0`, and the POM of `orders` gives that property
7.2.1. Daodan shows 7.2.1 without Maven among its sources, and a gap: "Maven takes the versions of
org.invented:platform-bom from release 8.0, not from 7.2.1, which this POM writes."

**Example.** The shop's `orders` imports `${platform.group}:platform-bom:${platform.version}` and asks for `core`
without a version. Daodan shows `org.invented:platform-bom` 7.2.1 with the role `bom` at the line of the import, and
`core` at its own line. The other libraries that the BOM lists do not appear. If that POM did not define
`platform.group`, the fast scan would show a gap that quotes the import, never a guessed name, until Maven's model
answers it.

## Modules and parents of the project

A POM can ask for another POM of the same project, as a dependency or as its parent. That one is a unit of the project
and no external package. Daodan compares what a POM asks for with the coordinates and the versions of the POMs of its
reactor: those that a `<module>`, of a profile too, or the `relativePath` of a parent ties to it, directly or through
others. A parent counts only where the POM there has its coordinates, as Maven checks. Without a version, or with one that
only Maven can evaluate, the POM of the reactor is meant. A version that no POM of the reactor builds is a published
release and stays a package. So does a parent from a repository, with the role `parent`: what it manages reaches the
module through Maven.

**Example.** `till/pom.xml` has the parent `org.invented:shop` 1.0, which is the root of the project, and asks for
`org.invented:catalogue` with `${project.version}`, its sibling. Neither is a package. The root's own parent,
`spring-boot-starter-parent` 3.4.1, is one with the role `parent`. If `till` asked for `catalogue` 0.9, that would be a
published release, and the fast scan would show it.

**Example.** `till` asks for `com.google.guava:guava`, and one of its tests reads a small POM with that same name,
`src/test/resources/fixture/pom.xml`. The map shows `guava` and the dependency check covers it, because no module and no
parent ties the POM of the test to the shop.

The background run draws an edge to another module at the release of its sources, or for a range, as Maven joins the
projects of a reactor. Another release of it is an external package. **Example.** `compat` asks for the published
`shop-core` 0.9 to test the shop against it, beside the module `shop-core` 2.0. The map shows the package 0.9 at its line
and no edge to the module.

## Commands Daodan runs

Step 4 (`MAVEN_OPTS=-Xmx512m`):

```sh
o=$(mktemp) && mvn -B -ntp -q org.apache.maven.plugins:maven-help-plugin:3.5.1:effective-pom -Dverbose -Dmaven.defaultProjectBuilder.disableGlobalModelCache=true -Doutput="$o" >&2 && cat "$o"
```

Restore:

```sh
mvn -B -q org.apache.maven.plugins:maven-dependency-plugin:3.8.1:go-offline
```

Step 5:

```sh
"$SCIP_JAVA" index --output "$OUT/index.scip" --build-tool=maven --targetroot "$WORK/.daodan-scip-targetroot"
mvn -q --batch-mode dependency:build-classpath -Dmdep.outputFile=target/daodan-classpath.txt -Dmdep.includeScope=test
"$SCIP_JAVA" aggregate --output "$OUT/index.scip" "$MAVEN_TARGETROOT"
"$SCIP_JAVA" aggregate --no-emit-inverse-relationships --output "$OUT/index-forward.scip" "$TARGETROOT"
javap -p -v <classes>
```

Step 7, observed tests (preparation, then execution under the agent):

```sh
mvn -B test-compile
mvn -B -fae -Dmaven.test.failure.ignore=true test -DforkCount=1 -Djvm=/tmp/daodan-no-jvm/bin/java
timeout -k 30 3600 mvn -B -o -fae -Dmaven.test.failure.ignore=true test
```

The second command resolves Surefire's test provider with a `java` that exits at once, so no test runs there.

Step 7, starts (`argv` of the `starts` entry; `-f` only when the reactor is not the module's folder):

```sh
mvn -B -DskipTests install
mvn [-f <reactor>] -pl <groupId:artifactId> spring-boot:run
mvn [-f <reactor>] -pl <groupId:artifactId> javafx:run
mvn [-f <reactor>] -pl <groupId:artifactId> compile exec:java
```

**Example.** The shop's Maven reactor holds `shop-common` and `shop-web`. During preparation Daodan runs
`mvn -B -DskipTests install` so `shop-common`'s JAR reaches `$HOME/.m2/repository`, and `mvn -f .. -pl com.shop:shop-web spring-boot:run`
resolves it locally offline instead of querying Maven Central.

## Progress

[`total`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool), returned in steps 5 and 7.

A [core extension](https://maven.apache.org/guides/mini/guide-using-extensions.html) in the `lib/ext` of the Maven that
Daodan runs hears each module of the build end
([`AbstractEventSpy`](https://maven.apache.org/examples/maven-3-lifecycle-extensions.html)). The unit is `modules`, and a
module that failed or was skipped has ended too. A build of one module has no such count. There the extension adds
[the listener of the JUnit Platform](../languages.md#progress-of-the-tools-without-a-card) to the class path of the tests
([`additionalClasspathElements`](https://maven.apache.org/surefire/maven-surefire-plugin/test-mojo.html)), and the unit is
`tests`. The total is missing where Surefire runs the tests in more than one plan of the Platform, and the page says how
many have ended so far. It does so for the tests that failed and are tried again (`rerunFailingTestsCount`) and, since
[3.6.1](https://maven.apache.org/surefire/index.html), for each class of a project that has only JUnit 3 and 4.

It says nothing of:

- the tests of a build with more modules, whose count is of the modules;
- the tests of a module that Surefire or Failsafe runs in more than one JVM (`forkCount`, `reuseForks`, `forkMode`), or
  whose project sets `additionalClasspathElements` itself;
- the tests that run without the Platform: TestNG, and JUnit 3 and 4 with no Vintage engine, on a Surefire before
  [3.6.0](https://maven.apache.org/surefire/maven-surefire-plugin/whats-new-3-6-x.html);
- the downloads: Maven gives the bytes of one file at a time and no total;
- a Maven that a build or a test starts: the count under way is of the one that started it.

**Example.** The shop's reactor has four modules. `web` needs `till`, and `till` does not compile: the page still goes to
«4 di 4 moduli, 100%», because the failed module and the skipped one have ended. `billing` is one module with 60 tests:
the page says «Sta lavorando» while Maven compiles, then «14 di 60 test, 23%». Were they in JUnit 4, with today's
Surefire, it would say «14 test finora».

## Code

- `daodan/core/premap/maven.py`, `daodan/core/premap/jvm_files.py`
- `daodan/core/preparation/jvm.py` (`MAVEN_READER`, the progress, with the classes of `preparation/jvm_progress/`),
  `daodan/core/container_runner.py` (`TOOLS["maven"]`)
- `daodan/core/indexers/jvm.py` (`MAVEN_KOTLIN`, `SCIP_INDEX`), `java.py`, `kotlin.py`
- `daodan/core/dynamic/jvm.py`, `daodan/core/dynamic/runner.py`

## Limits and known gaps

- A failed or empty `effective-pom` answer is `model_failed`. Maven supplies no unit for a POM outside the reactor.
- Step 4 uses the detected version or the latest stable release. Builds use the
  [verified wrapper distribution](families/jvm.md#official-distributions-and-wrappers) where present.
- scip-java's index is written to `.daodan-scip-targetroot`, outside every module's `target/`, so the build's `clean`
  does not delete it.
- A build that gives no index is built once more with the root pom's compiler plugin reduced to the plain javac and
  each level under 8 raised to 8: `build_edited`. A build that states a Java under 17 is indexed on the image's JDK:
  `jdk_unsupported`.
- The effective POM gives packages without a version. One whose version another pom of the reactor manages is a
  package at the line of that version, `used_in` each module's pom. The version is the text a pom writes, read by
  `jvm-files` at the dependency or in the same pom's `dependencyManagement` or `pluginManagement`; one an imported
  BOM or a parent outside the reactor manages stays unknown.
- Where the effective POM does not prove the release of an import, the package keeps the version that the POM writes and
  Maven is not among its sources. A gap says so only where the marks show another release. A BOM without a mark, because it
  only imports others or its parent writes the versions, has none.
- An import is stated at the POM that writes it, with the release in force there. A child that gives another value to
  the property has another release in force, because Maven inherits the import before it reads the property. The map
  does not say it. **Example.** The shop's parent imports `platform-bom` at `${platform.version}`, which is 2, and `till`
  sets the property to 1. The map shows release 2 at the line of the parent, while Maven manages the libraries of `till`
  with release 1.
- What a profile alone manages, in `pluginManagement` or in `dependencyManagement`, is not read, except the BOMs it
  imports: the file does not say whether the profile is on, and the effective POM does not show one that is off.
  **Example.** The `docker` profile of the shop's parent gives `exec-maven-plugin` the version 3.1.1, and each module uses
  the plugin in the same profile with no version. The map shows the plugin in each module without a version.
- An extension of `.mvn/extensions.xml` can set a property while Maven starts. Daodan does not read it: a BOM without a
  mark that names such a property shows the release that the POM writes.
- Coordinates inside a plugin's `configuration`, such as `artifactItem` of the dependency plugin, are that plugin's own
  text and are not read. The extensions of `.mvn/extensions.xml` are not read either.
- `starts` carry no port.
- A build that clears its test JVMs' environment (Surefire's `excludedEnvironmentVariables`) is `not_observed`.

## Tests

- `tests/test_codebase_map_premap_maven.py`
- `tests/test_codebase_map_indexers_jvm.py`
- `tests/test_codebase_map_dynamic_jvm.py`
- `tests/test_real_jvm_build_tools.py`
- `benchmarks/mercury-kiri/native/test_04_maven.py`: Maven among the sources of each BOM that two real reactors import, at
  its line and release, and the rules of the model on small projects
- `tests/test_tool_progress.py`
- Real-project measures: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/jvm-and-dotnet.md)
