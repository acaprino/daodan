# Verify Gradle and Maven wrapper distributions and resolve unwrapped builds

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

Gradle and Maven projects pin their build tool through a wrapper. The wrapper's properties
(`gradle/wrapper/gradle-wrapper.properties`, `.mvn/wrapper/maven-wrapper.properties`) carry a `distributionUrl` that
can name any site. Its script (`gradlew`, `mvnw`) is project code that downloads that distribution and runs it.

## Decision

**Example.** The shop's Gradle wrapper names the official 8.5 distribution. Daodan checks the archive before
using it for the build. A separate Maven service with no wrapper or version request gets the latest stable Maven.


- Daodan itself downloads the distribution that the wrapper names, on the host, into the shared directory. It never
  runs the wrapper. It downloads only official URLs (`preparation/jvm.valid_distribution_url`):
  - Gradle: `https://services.gradle.org/distributions/gradle-<version>-{bin,all}.zip`.
  - Maven: Maven Central's `apache-maven/<version>/apache-maven-<version>-bin.zip`, on `repo.maven.apache.org` or
    `repo1.maven.org`.
- The archive is checked against the wrapper's `distributionSha256Sum`. Without one, it is checked against the
  checksum the site publishes: Gradle's `.sha256`, Maven's `.sha1` (`preparation/jvm.fetched`, `builders`).
- For builds without wrapper distributions, resolve Gradle or Maven through mise in Kiri. Use a project
  declaration when present and the latest stable release otherwise.
- A wrapper that names another site is a gap: nothing is fetched from it, and the remedy names the official site.
- In the container, the wrapper script in the copy is replaced by a shim that runs the verified tool
  (`preparation/jvm.PREPARE`), so no build downloads a distribution.
- Gradle's toolchain auto-download is off (`org.gradle.java.installations.auto-download=false`). JDKs come only from
  the preparation, through mise ([Install the most specific version of each declared toolchain, with mise, in the container](2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)).
- The pre-map uses the detected toolchain declarations. The build's verified wrapper applies from the index on.

## Alternatives considered

- Running the wrapper (`gradlew`, `mvnw`) so that it fetches its own distribution: not taken. The wrapper is project
  code and fetches from whatever site `distributionUrl` names.

## Consequences

- A project whose wrapper points at a mirror or an internal site gets no Java index, no observed JVM tests and no
  JVM start. The gap gives the cause, and its remedy is to point `distributionUrl` at the official site.
- Wrapper archives are fetched on the host without running project code. The other installations use Kiri.

## Evidence

- [Gradle](../reference/build-tools/gradle.md), [Apache Maven](../reference/build-tools/maven.md)
- [`tests/test_codebase_map_indexers_jvm.py`](../../tests/test_codebase_map_indexers_jvm.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Install the most specific version of each declared toolchain, with mise, in the container](2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)
- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
- [Resolve calls through one evidence model over SCIP indexes from the official compilers](2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md)
