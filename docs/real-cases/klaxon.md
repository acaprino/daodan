# Klaxon (`klaxon`)

Written by `python tests/references/case_pages.py` from the references in `examples/klaxon/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/cbeust/klaxon.git |
| commit | 1173bdc568a6d339b45cf24a6a9c5c2f6847f42d |
| licence | Apache-2.0 |
| why | Multi-project Gradle Kotlin DSL library (core parser and optional Jackson backend) with buildSrc version constants, loop-declared dependencies, Kotlin sources under src/main/java, a legacy parallel Kobalt build, and CI/Maven Central publishing workflows. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 33 |
| flows | 12 |
| flow steps | 59 |
| modules | 4 |
| entry points | 85 |
| routes joined to callers | 0 |
| external calls | 14 |
| stores | 4 |
| declared commands | 16 |
| proposed commands | 0 |
| environment variables | 10 |
| of which secret | 3 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Klaxon | altro |  |  |  | Kotlin library for parsing, streaming, querying, object-binding, and serializing JSON, together with its optional Jackson parser backend, test suites, build definitions, and CI/publishing workflows. | . | `[{"at": "README.md:4", "has": "Klaxon is a library to parse JSON in Kotlin"}, {"at": "settings.gradle.kts:3", "has": "include(\"klaxon\", \"klaxon-jackson\")"}]` |  |  |  |  |  |
| Core library | altro |  | Klaxon |  | The core com.beust:klaxon library implementing the Klaxon facade, lexer and state-machine parser, streaming reader, JSON path matching, JSON tree/DSL model, reflection-based object binding and converters, and JSON rendering. | klaxon/src/main | `[{"at": "klaxon/build.gradle.kts:6", "has": "artifactId = \"klaxon\""}, {"at": "klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:16", "has": "class Klaxon("}]` |  |  |  |  |  |
| Jackson parser backend | funzionalità |  | Klaxon |  | Optional parser module implementing Klaxon's Parser interface on FasterXML Jackson via Parser.jackson(), converting Jackson JsonNode trees into Klaxon JsonObject and JsonArray instances. | klaxon-jackson/src/main | `[{"at": "klaxon-jackson/src/main/kotlin/com/beust/klaxon/jackson/JacksonParser.kt:22", "has": "fun Parser.Companion.jackson()"}, {"at": "klaxon-jackson/build.gradle.kts:17", "has": "jackson-databind:2.9.6"}]` |  |  |  |  |  |
| Test suites | altro |  | Klaxon |  | TestNG unit tests for the core library, root-project cross-parser tests covering both default and Jackson parsers, and shared JSON test fixtures. | klaxon/src/test, src/test | `[{"at": "build.gradle.kts:29", "has": "useTestNG()"}, {"at": "klaxon/build.gradle.kts:131", "has": "useTestNG()"}]` |  |  |  |  |  |
| Build and publishing configuration | altro |  | Klaxon |  | The active Gradle 7.3 Kotlin DSL multi-project build with buildSrc constants, unused Groovy publishing scripts, and the older Kobalt build configuration. | build.gradle.kts, settings.gradle.kts, buildSrc, klaxon/build.gradle.kts, klaxon-jackson/build.gradle.kts, gradle/wrapper, gradle/publishing.gradle, gradle/publishing-maven.gradle, gradle/publishing-jcenter.gradle, gradlew, gradlew.bat, kobalt, kobaltw, kobaltw.bat | `[{"at": "settings.gradle.kts:1", "has": "klaxon-root"}, {"at": "buildSrc/src/main/kotlin/KlaxonConfig.kt:1", "has": "KOTLIN_VERSION"}]` |  |  |  |  |  |
| Repository automation | altro |  | Klaxon |  | GitHub Actions workflows for pull-request verification and Maven Central publication, plus the Travis CI build configuration. | .github, .travis.yml, gradle/buildWithTravis.sh | `[{"at": ".github/workflows/gradle.yml:4", "has": "Java CI with Gradle"}, {"at": ".github/workflows/publish-maven-central.yml:3", "has": "Publish to Maven Central"}]` |  |  |  |  |  |
| Klaxon facade | funzionalità |  | Core library |  | Primary entry point (Klaxon) coordinating parser instantiation, path matchers, property strategies, field renamers, converter resolution, parse/parseArray, and toJsonString/toJsonObject. | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt, klaxon/src/main/kotlin/com/beust/klaxon/KlaxonSettings.kt, klaxon/src/main/kotlin/com/beust/klaxon/KlaxonException.kt, klaxon/src/main/kotlin/com/beust/klaxon/Debug.kt | `[{"at": "klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:44", "has": "fun <reified T> parse(json: String)"}, {"at": "klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:271", "has": "fun toJsonString("}]` |  |  |  |  |  |
| Lexer and default parser | funzionalità |  | Core library |  | Tokenizer (Lexer), token hierarchy, Parser interface and default factory, and mutable state-machine parser (KlaxonParser, StateMachine, World, Status) for full and partial JSON parsing. | klaxon/src/main/kotlin/com/beust/klaxon/Parser.kt, klaxon/src/main/kotlin/com/beust/klaxon/KlaxonParser.kt, klaxon/src/main/kotlin/com/beust/klaxon/Lexer.kt, klaxon/src/main/kotlin/com/beust/klaxon/StateMachine.kt, klaxon/src/main/kotlin/com/beust/klaxon/World.kt, klaxon/src/main/kotlin/com/beust/klaxon/Status.kt, klaxon/src/main/kotlin/com/beust/klaxon/token/Token.kt | `[{"at": "klaxon/src/main/kotlin/com/beust/klaxon/Parser.kt:56", "has": "fun default("}, {"at": "klaxon/src/main/kotlin/com/beust/klaxon/KlaxonParser.kt:54", "has": "fullParseLoop"}]` |  |  |  |  |  |
| Streaming reader | funzionalità |  | Core library |  | Pull-based streaming JSON reader (JsonReader) backed by Lexer for reading objects, arrays, field names, and typed scalar values incrementally. | klaxon/src/main/kotlin/com/beust/klaxon/JsonReader.kt | `[{"at": "klaxon/src/main/kotlin/com/beust/klaxon/JsonReader.kt:10", "has": "class JsonReader("}, {"at": "klaxon/src/main/kotlin/com/beust/klaxon/JsonReader.kt:113", "has": "fun <T> beginObject("}]` |  |  |  |  |  |
| JSON path matcher | funzionalità |  | Core library |  | Callback contract (PathMatcher) and Klaxon's DefaultPathMatcher invoked while parsing whenever scalar values match registered JSON paths or @Json(path = ...) annotations. | klaxon/src/main/java/com/beust/klaxon/PathMatcher.kt, klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt::DefaultPathMatcher | `[{"at": "klaxon/src/main/java/com/beust/klaxon/PathMatcher.kt:6", "has": "interface PathMatcher"}, {"at": "klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:168", "has": "class DefaultPathMatcher"}]` |  |  |  |  |  |
| JSON model and DSL | funzionalità |  | Core library |  | In-memory JSON DOM types (JsonBase, JsonObject, JsonArray, JsonValue), the json { ... } builder DSL (KlaxonJson), and dot/slash path traversal via JsonBase.lookup. | klaxon/src/main/kotlin/com/beust/klaxon/JsonBase.kt, klaxon/src/main/kotlin/com/beust/klaxon/JsonObject.kt, klaxon/src/main/kotlin/com/beust/klaxon/JsonArray.kt, klaxon/src/main/kotlin/com/beust/klaxon/JsonValue.kt, klaxon/src/main/kotlin/com/beust/klaxon/KlaxonJson.kt, klaxon/src/main/kotlin/com/beust/klaxon/Lookup.kt | `[{"at": "klaxon/src/main/kotlin/com/beust/klaxon/JsonObject.kt:9", "has": "data class JsonObject"}, {"at": "klaxon/src/main/kotlin/com/beust/klaxon/KlaxonJson.kt:58", "has": "fun <T> json("}, {"at": "klaxon/src/main/kotlin/com/beust/klaxon/Lookup.kt:9", "has": "fun <T> JsonBase.lookup"}]` |  |  |  |  |  |
| Object binding and converters | funzionalità |  | Core library |  | Reflection-based conversion between JSON structures and Kotlin objects, collections, maps, and enums, honoring @Json, @TypeFor/TypeAdapter, FieldRenamer, PropertyStrategy, and custom Converters. | klaxon/src/main/kotlin/com/beust/klaxon/Converter.kt, klaxon/src/main/kotlin/com/beust/klaxon/DefaultConverter.kt, klaxon/src/main/kotlin/com/beust/klaxon/JsonObjectConverter.kt, klaxon/src/main/kotlin/com/beust/klaxon/EnumConverter.kt, klaxon/src/main/kotlin/com/beust/klaxon/Annotations.kt, klaxon/src/main/java/com/beust/klaxon/Json.kt, klaxon/src/main/java/com/beust/klaxon/TypeFor.kt, klaxon/src/main/kotlin/com/beust/klaxon/FieldRenamer.kt, klaxon/src/main/kotlin/com/beust/klaxon/PropertyStrategy.kt, klaxon/src/main/kotlin/com/beust/klaxon/Reflection.kt, klaxon/src/main/kotlin/com/beust/klaxon/internal/ConverterFinder.kt, klaxon/src/main/kotlin/com/beust/klaxon/internal/Extensions.kt | `[{"at": "klaxon/src/main/kotlin/com/beust/klaxon/DefaultConverter.kt:15", "has": "class DefaultConverter("}, {"at": "klaxon/src/main/kotlin/com/beust/klaxon/JsonObjectConverter.kt:21", "has": "class JsonObjectConverter("}, {"at": "klaxon/src/main/java/com/beust/klaxon/Json.kt:11", "has": "annotation class Json("}]` |  |  |  |  |  |
| JSON renderer | funzionalità |  | Core library |  | Compact, pretty-printed, and canonical JSON writer and string escaper used by JsonObject, JsonArray, and DefaultConverter. | klaxon/src/main/kotlin/com/beust/klaxon/Render.kt | `[{"at": "klaxon/src/main/kotlin/com/beust/klaxon/Render.kt:6", "has": "fun renderValue("}, {"at": "klaxon/src/main/kotlin/com/beust/klaxon/Render.kt:30", "has": "fun escapeString("}]` |  |  |  |  |  |
| Core unit tests | altro |  | Test suites |  | 59 TestNG test classes covering lexing, RFC 7159 compliance, object binding, converters, streaming, path matching, polymorphism, serialization, and issue regressions, plus the Main.kt scratch file. | klaxon/src/test/kotlin | `[{"at": "klaxon/src/test/kotlin/com/beust/klaxon/BindingTest.kt:12", "has": "class BindingTest"}, {"at": "klaxon/src/test/kotlin/com/beust/klaxon/StreamingTest.kt:12", "has": "class StreamingTest"}]` |  |  |  |  |  |
| Cross-parser tests | altro |  | Test suites |  | Root-project TestNG suite running shared parser and type tests against both Parser.default() and Parser.jackson(). | src/test/kotlin | `[{"at": "src/test/kotlin/com/beust/klaxon/KlaxonTest.kt:16", "has": "class DefaultParserTest"}, {"at": "src/test/kotlin/com/beust/klaxon/KlaxonTest.kt:22", "has": "class JacksonParserTest"}]` |  |  |  |  |  |
| Test JSON fixtures | filesystem |  | Test suites |  | Eleven sample JSON files loaded as classpath resources by the root cross-parser test suite. | src/test/resources | `[{"at": "src/test/kotlin/com/beust/klaxon/KlaxonTest.kt:34", "has": "getResourceAsStream(name)"}, {"at": "src/test/kotlin/com/beust/klaxon/TestTypes.kt:26", "has": "read(\"/types.json\")"}]` |  |  |  |  |  |
| Gradle build | altro |  | Build and publishing configuration |  | Active Gradle 7.3 Kotlin DSL multi-project build defining klaxon-root, :klaxon, :klaxon-jackson, and buildSrc constants, plus JAR/sources/javadoc packaging, GPG signing, and Sonatype publication. | build.gradle.kts, settings.gradle.kts, buildSrc, klaxon/build.gradle.kts, klaxon-jackson/build.gradle.kts, gradle/wrapper, gradlew, gradlew.bat | `[{"at": "gradle/wrapper/gradle-wrapper.properties:5", "has": "gradle-7.3-all.zip"}, {"at": "klaxon/build.gradle.kts:55", "has": "create<MavenPublication>(\"custom\")"}]` |  |  |  |  |  |
| Legacy publishing scripts | altro |  | Build and publishing configuration |  | Unused Groovy Gradle publishing scripts (copied from TestNG) targeting Sonatype, Bintray/JCenter, and JFrog Artifactory; never applied by any Kotlin build script. | gradle/publishing.gradle, gradle/publishing-maven.gradle, gradle/publishing-jcenter.gradle | `[{"at": "gradle/publishing.gradle:54", "has": "apply from: 'gradle/publishing-maven.gradle'"}, {"at": "gradle/publishing-jcenter.gradle:19", "has": "Testing framework for Java"}]` |  |  |  |  |  |
| Legacy Kobalt build | altro |  | Build and publishing configuration |  | Older Kobalt 1.0.129 build configuration for klaxon and klaxon-jackson with older Kotlin/TestNG/AssertJ versions and Bintray publishing. | kobalt, kobaltw, kobaltw.bat | `[{"at": "kobalt/src/Build.kt:13", "has": "val klaxon = project"}, {"at": "kobalt/wrapper/kobalt-wrapper.properties:1", "has": "kobalt.version=1.0.129"}]` |  |  |  |  |  |
| Gradle CI workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflow running wrapper validation and ./gradlew clean build test on Java 8 and Java 9 for pull requests to master. | .github/workflows/gradle.yml | `[{"at": ".github/workflows/gradle.yml:28", "has": "./gradlew clean build test"}]` |  |  |  |  |  |
| Maven Central publish workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflow triggered on pushes to master that imports the GPG secret key and runs ./gradlew ... publish to Sonatype OSSRH. | .github/workflows/publish-maven-central.yml | `[{"at": ".github/workflows/publish-maven-central.yml:40", "has": "publish"}]` |  |  |  |  |  |
| Travis CI configuration | altro |  | Repository automation | TravisCI | Travis CI build script running ./gradlew check --console=plain -q on OpenJDK 8, plus the gradle/buildWithTravis.sh wrapper. | .travis.yml, gradle/buildWithTravis.sh | `[{"at": ".travis.yml:7", "has": "./gradlew  check --console=plain -q"}, {"at": "gradle/buildWithTravis.sh:1", "has": "../gradlew check"}]` |  |  |  |  |  |
| Developer | attore | external |  |  | The person who builds, tests, pushes changes to, or publishes Klaxon. |  | `[{"at": "README.md:32", "has": "./gradlew build"}, {"at": "README.publish:4", "has": "./gradlew publish"}]` | README.md:32, README.md:43, README.publish:4, .github/workflows/gradle.yml:7 |  |  |  |  |
| JSON input file | filesystem | external |  |  | A caller-supplied JSON file on disk opened by Klaxon.parse(File), Klaxon.parseArray(File), or Parser.parse(fileName). |  | `[{"at": "klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:58", "has": "FileReader(file)"}, {"at": "klaxon/src/main/kotlin/com/beust/klaxon/Parser.kt:21", "has": "FileInputStream(File(fileName))"}]` | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:58, klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:66, klaxon/src/main/kotlin/com/beust/klaxon/Parser.kt:21 |  |  |  |  |
| GPG keyring | filesystem | external |  |  | The GPG secret keyring at $HOME/.gnupg/secring.gpg written by the publish workflow and read by Gradle signing. |  | `[{"at": "build.gradle.kts:57", "has": "/.gnupg/secring.gpg"}, {"at": ".github/workflows/publish-maven-central.yml:31", "has": "secring.gpg"}]` | build.gradle.kts:57, .github/workflows/publish-maven-central.yml:31, .github/workflows/publish-maven-central.yml:40 |  |  |  |  |
| Github Actions | servizio o API | external |  |  | Runs the Java CI workflow and the Maven Central publish workflow and provides signing and Sonatype secrets. |  | `[{"at": ".github/workflows/gradle.yml:12", "has": "runs-on: ubuntu-latest"}, {"at": ".github/workflows/publish-maven-central.yml:17", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/gradle.yml, .github/workflows/publish-maven-central.yml | github.actions | provider | CI and release workflow runner | workflow files triggered on pull requests and pushes to master |
| TravisCI | servizio o API | external |  |  | Runs Gradle verification on OpenJDK 8 according to .travis.yml. |  | `[{"at": ".travis.yml:3", "has": "openjdk8"}]` | .travis.yml | travisci | provider | CI build runner | configuration file executed on repository builds |
| Sonatype OSSRH | servizio o API | external |  |  | Hosts com.beust:klaxon snapshot and staged release artifacts for Maven Central. |  | `[{"at": "klaxon/build.gradle.kts:98", "has": "https://oss.sonatype.org/content/repositories/snapshots/"}, {"at": "klaxon/build.gradle.kts:99", "has": "https://oss.sonatype.org/service/local/staging/deploy/maven2/"}]` | klaxon/build.gradle.kts:96, klaxon/build.gradle.kts:98, klaxon/build.gradle.kts:99, .github/workflows/publish-maven-central.yml:44, README.publish:5 | sonatype | provider | Maven Central staging and snapshot repository | HTTPS upload via Gradle maven-publish with credentials |
| Maven Central | servizio o API | external |  |  | Resolves Kotlin, TestNG, AssertJ, and Jackson dependencies during Gradle builds. |  | `[{"at": "build.gradle.kts:13", "has": "mavenCentral()"}]` | build.gradle.kts:13, build.gradle.kts:24, buildSrc/build.gradle.kts:10, klaxon-jackson/build.gradle.kts:4 |  | provider | JVM dependency repository | HTTPS artifact resolution by Gradle |
| Gradle Plugin Portal | servizio o API | external |  |  | Supplies Gradle plugins such as the Kotlin JVM plugin. |  | `[{"at": "build.gradle.kts:25", "has": "https://plugins.gradle.org/m2"}]` | build.gradle.kts:25, buildSrc/build.gradle.kts:11, klaxon-jackson/build.gradle.kts:5 |  | provider | Gradle plugin repository | HTTPS plugin resolution at plugins.gradle.org/m2 |
| JCenter | servizio o API | external |  |  | Legacy repository still declared alongside Maven Central in Gradle build scripts. |  | `[{"at": "build.gradle.kts:23", "has": "jcenter()"}]` | build.gradle.kts:23, buildSrc/build.gradle.kts:9, klaxon-jackson/build.gradle.kts:3 |  | provider | legacy JVM dependency repository | HTTPS artifact resolution declared via jcenter() |
| Gradle distribution server | servizio o API | external |  |  | services.gradle.org, serving gradle-7.3-all.zip when the wrapper installs Gradle. |  | `[{"at": "gradle/wrapper/gradle-wrapper.properties:5", "has": "services.gradle.org/distributions/gradle-7.3-all.zip"}]` | gradle/wrapper/gradle-wrapper.properties:5 |  | provider | Gradle wrapper distribution host | HTTPS zip download by gradlew |
| Bintray | servizio o API | external |  |  | Legacy publication target configured in kobalt/src/Build.kt for klaxon and klaxon-jackson. |  | `[{"at": "kobalt/src/Build.kt:35", "has": "bintray {"}]` | kobalt/src/Build.kt:35, kobalt/src/Build.kt:59 |  | provider | legacy Maven publication target | Kobalt bintray plugin publication |

## 4. Flows

### JSON parsing to tree

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | JSON input file, Lexer and default parser, JSON model and DSL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Lexer and default parser | Parser.default().parse(...) called with a StringBuilder, Reader, InputStream, or file path |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | JSON model and DSL | parsed JsonObject, JsonArray, or scalar value (or KlaxonException on syntax error) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | JSON input file | Lexer and default parser | raw JSON bytes from file path | legge | klaxon/src/main/kotlin/com/beust/klaxon/Parser.kt:21 | FileInputStream(File(fileName)) |
| 2 | Lexer and default parser | JSON model and DSL | JsonObject and JsonArray tree assembled by state-machine transitions | scrive | klaxon/src/main/kotlin/com/beust/klaxon/KlaxonParser.kt:85 | JsonObject() |

### JSON parsing with Jackson backend

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | JSON input file, Jackson parser backend, JSON model and DSL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Jackson parser backend | Parser.jackson() extension factory and JacksonParser.parse(...) call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | JSON model and DSL | Klaxon JsonObject, JsonArray, or scalar value decoded by Jackson ObjectMapper |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | JSON input file | Jackson parser backend | raw JSON bytes via inherited Parser.parse(fileName) | legge | klaxon/src/main/kotlin/com/beust/klaxon/Parser.kt:21 | FileInputStream(File(fileName)) |
| 2 | Jackson parser backend | JSON model and DSL | Jackson JsonNode trees converted into Klaxon JsonObject and JsonArray via json DSL | chiama | klaxon-jackson/src/main/kotlin/com/beust/klaxon/jackson/JacksonParser.kt:71 | = json { |

### JSON object binding

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | JSON input file, Klaxon facade, Lexer and default parser, JSON path matcher, JSON model and DSL, Object binding and converters |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Klaxon facade | Klaxon.parse<T>(...) or Klaxon.parseArray<T>(...) call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Object binding and converters | instantiated Kotlin object or List<T> populated via reflection, converters, @Json, and @TypeFor |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | JSON input file | Klaxon facade | JSON text opened via FileReader | legge | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:58 | FileReader(file) |
| 2 | Klaxon facade | Object binding and converters | target class inspected for @Json(path = ...) annotations | chiama | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:176 | Annotations.findJsonPaths(kc) |
| 3 | Klaxon facade | JSON path matcher | DefaultPathMatcher registered for annotated JSON paths | scrive | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:181 | DefaultPathMatcher(result.toSet()) |
| 4 | Klaxon facade | Lexer and default parser | reader and active PathMatcher list passed to Parser.default | chiama | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:184 | Parser.default(pathMatchers |
| 5 | Lexer and default parser | JSON path matcher | matched JSON path and scalar value captured during parsing | chiama | klaxon/src/main/kotlin/com/beust/klaxon/World.kt:99 | it.onMatch(path, value) |
| 6 | Lexer and default parser | JSON model and DSL | parsed JsonObject or JsonArray tree | scrive | klaxon/src/main/kotlin/com/beust/klaxon/KlaxonParser.kt:85 | JsonObject() |
| 7 | JSON model and DSL | Klaxon facade | parsed JsonObject or JsonArray returned for binding | legge | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:45 | maybeParse(parser(T::class) |
| 8 | Klaxon facade | Object binding and converters | JsonValue with target Class and KType passed to resolved Converter.fromJson | chiama | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:298 | classConverter.fromJson(JsonValue( |
| 9 | JSON path matcher | Object binding and converters | captured path values read from allPaths for @Json(path) fields | legge | klaxon/src/main/kotlin/com/beust/klaxon/JsonObjectConverter.kt:222 | allPaths[path] |

### Streaming JSON reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Streaming reader, Lexer and default parser, Klaxon facade, JSON model and DSL, Object binding and converters |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Streaming reader | JsonReader.beginObject/beginArray/next* calls |
| comando | Klaxon facade | Klaxon.parse<T>(jsonReader) or Klaxon.parseArray<T>(jsonReader) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | JSON model and DSL | streamed JsonObject, JsonArray, or scalar values |
| returned value | Object binding and converters | bound Kotlin object or List<T> read incrementally from the stream |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Streaming reader | Lexer and default parser | incremental token reads and lookahead through Lexer | chiama | klaxon/src/main/kotlin/com/beust/klaxon/JsonReader.kt:146 | val lexer = Lexer(reader) |
| 2 | Streaming reader | JSON model and DSL | JsonObject constructed incrementally by nextObject() | scrive | klaxon/src/main/kotlin/com/beust/klaxon/JsonReader.kt:71 | JsonObject().let |
| 3 | Streaming reader | Klaxon facade | open JsonReader and its Lexer passed into streaming parse | legge | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:90 | jsonReader.lexer, streaming = true |
| 4 | Klaxon facade | Lexer and default parser | partial parse loop stopping at closing brace or bracket | chiama | klaxon/src/main/kotlin/com/beust/klaxon/KlaxonParser.kt:24 | partialParseLoop(stateMachine |
| 5 | Lexer and default parser | JSON model and DSL | single streamed JsonObject or JsonArray element | scrive | klaxon/src/main/kotlin/com/beust/klaxon/KlaxonParser.kt:48 | world.popValue() as JsonBase |
| 6 | Klaxon facade | Object binding and converters | streamed JsonObject or JsonArray bound to Kotlin type | chiama | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:91 | maybeParse(p.parse(jsonReader) |

### JSON path matching during parsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Klaxon facade, JSON path matcher, Lexer and default parser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Klaxon facade | Klaxon.pathMatcher(...) followed by parse |
| comando | Lexer and default parser | Parser.default(pathMatchers).parse(...) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| emitted event | JSON path matcher | PathMatcher.onMatch(path, value) invoked for each matching scalar value |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Klaxon facade | JSON path matcher | user PathMatcher registered on Klaxon | scrive | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:153 | pathMatchers.add(po) |
| 2 | Klaxon facade | Lexer and default parser | registered PathMatcher list passed to Parser.default | chiama | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:184 | Parser.default(pathMatchers |
| 3 | Lexer and default parser | JSON path matcher | current JSONPath string checked with pathMatches and dispatched to onMatch | chiama | klaxon/src/main/kotlin/com/beust/klaxon/World.kt:97 | it.pathMatches(path) |

### Object serialization to JSON

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Klaxon facade, Object binding and converters, JSON renderer, JSON model and DSL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Klaxon facade | Klaxon.toJsonString(value) or Klaxon.toJsonObject(obj) call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Object binding and converters | JSON string produced by custom, enum, or default converter |
| returned value | JSON renderer | escaped JSON string literals |
| returned value | JSON model and DSL | JsonObject holding converted property values |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Klaxon facade | Object binding and converters | Kotlin value and optional property passed to selected Converter.toJson | chiama | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:281 | toJsonMethod.call(converter, value) |
| 2 | Object binding and converters | JSON renderer | strings and enum names escaped for JSON output | chiama | klaxon/src/main/kotlin/com/beust/klaxon/DefaultConverter.kt:55 | Render.escapeString( |
| 3 | Klaxon facade | JSON model and DSL | Kotlin object converted into a JsonObject via JsonValue.convertToJsonObject | chiama | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:305 | JsonValue.convertToJsonObject(obj, this) |
| 4 | JSON model and DSL | Object binding and converters | property values serialized via ConverterFinder.findConverter().toJson() | chiama | klaxon/src/main/kotlin/com/beust/klaxon/JsonValue.kt:183 | converterFinder.findConverter( |

### JSON tree construction, lookup, and rendering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | JSON model and DSL, JSON renderer, Klaxon facade, Object binding and converters |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | JSON model and DSL | json { ... }, JsonBase.lookup(...), or JsonBase.toJsonString(...) call |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | JSON renderer | JSON text written to an Appendable or returned as a String |
| returned value | Object binding and converters | serialized JSON text for non-JSON values embedded in a JsonObject or JsonArray |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | JSON model and DSL | JSON renderer | JsonObject and JsonArray entries formatted in compact, pretty-printed, or canonical JSON | chiama | klaxon/src/main/kotlin/com/beust/klaxon/JsonObject.kt:40 | Render.renderValue( |
| 2 | JSON renderer | Klaxon facade | embedded non-JSON object resolved through Klaxon().findConverter | chiama | klaxon/src/main/kotlin/com/beust/klaxon/Render.kt:23 | Klaxon().findConverter(v).toJson(v) |
| 3 | Klaxon facade | Object binding and converters | converter lookup and toJson() serialization for embedded object | chiama | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:227 | findConverterFromClass( |

### Local build and test with Gradle

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Gradle build, Gradle distribution server, Maven Central, Gradle Plugin Portal, JCenter, Core library, Jackson parser backend, Core unit tests, Cross-parser tests, Test JSON fixtures |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Gradle build | ./gradlew build, ./gradlew test, or .\gradlew.bat build |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Gradle build | compiled JAR artifacts and TestNG pass/fail results for klaxon-root, :klaxon, and :klaxon-jackson |
| state change | Core library | compiled :klaxon classes and JAR archives |
| state change | Jackson parser backend | compiled :klaxon-jackson classes and JAR archive |
| returned value | Core unit tests | TestNG results for 59 core unit test classes |
| returned value | Cross-parser tests | TestNG results verifying Parser.default() and Parser.jackson() |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Gradle build | ./gradlew build or ./gradlew test command | attiva | README.md:32 | ./gradlew build |
| 2 | Gradle build | Gradle distribution server | Gradle 7.3 distribution zip fetched by wrapper | usa | gradle/wrapper/gradle-wrapper.properties:5 | gradle-7.3-all.zip |
| 3 | Gradle build | Maven Central | Kotlin, TestNG, AssertJ, and Jackson dependencies | usa | build.gradle.kts:13 | mavenCentral() |
| 4 | Gradle build | Gradle Plugin Portal | Kotlin JVM Gradle plugin | usa | build.gradle.kts:25 | plugins.gradle.org/m2 |
| 5 | Gradle build | JCenter | fallback artifact repository | usa | build.gradle.kts:23 | jcenter() |
| 6 | Gradle build | Core library | compilation and JAR assembly of :klaxon | attiva | settings.gradle.kts:3 | include("klaxon" |
| 7 | Gradle build | Jackson parser backend | compilation of :klaxon-jackson against :klaxon | attiva | klaxon-jackson/build.gradle.kts:16 | project(":klaxon" |
| 8 | Gradle build | Core unit tests | TestNG run of :klaxon test suite | attiva | klaxon/build.gradle.kts:131 | useTestNG() |
| 9 | Gradle build | Cross-parser tests | TestNG run of root cross-parser suite | attiva | build.gradle.kts:29 | useTestNG() |
| 10 | Core unit tests | Core library | unit test assertions against Klaxon, Parser, Lexer, and JsonReader | chiama | klaxon/src/test/kotlin/com/beust/klaxon/BindingTest.kt:28 | klaxon.toJsonString(h) |
| 11 | Test JSON fixtures | Cross-parser tests | sample JSON resources from src/test/resources | legge | src/test/kotlin/com/beust/klaxon/KlaxonTest.kt:34 | getResourceAsStream(name) |
| 12 | Cross-parser tests | Core library | shared parser contract tests on Parser.default() | chiama | src/test/kotlin/com/beust/klaxon/KlaxonTest.kt:18 | Parser.default() |
| 13 | Cross-parser tests | Jackson parser backend | shared parser contract tests on Parser.jackson() | chiama | src/test/kotlin/com/beust/klaxon/KlaxonTest.kt:24 | Parser.jackson() |

### Pull request CI check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Gradle CI workflow, Gradle build |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Gradle CI workflow | pull request against master |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Gradle build | clean build and TestNG verification results across all projects |
| returned value | Gradle CI workflow | pass/fail check status across Java 8 and Java 9 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | pull request targeting master | attiva | .github/workflows/gradle.yml:7 | pull_request: |
| 2 | Github Actions | Gradle CI workflow | Java 8 and Java 9 matrix jobs | attiva | .github/workflows/gradle.yml:15 | java: [8, 9] |
| 3 | Gradle CI workflow | Gradle build | wrapper validation, chmod +x gradlew, and ./gradlew clean build test | attiva | .github/workflows/gradle.yml:28 | ./gradlew clean build test |

### Travis CI check

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, TravisCI, Travis CI configuration, Gradle build |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Travis CI configuration | repository event received by TravisCI |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Gradle build | Gradle check and TestNG verification results across all projects |
| returned value | Travis CI configuration | build status on OpenJDK 8 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | TravisCI | repository push triggering Travis build | attiva | .travis.yml:1 | language: java |
| 2 | TravisCI | Travis CI configuration | OpenJDK 8 build job | attiva | .travis.yml:3 | openjdk8 |
| 3 | Travis CI configuration | Gradle build | ./gradlew check --console=plain -q | attiva | .travis.yml:7 | ./gradlew  check --console=plain -q |

### Release publication to Sonatype

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, Maven Central publish workflow, GPG keyring, Gradle build, Core library, Sonatype OSSRH |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maven Central publish workflow | push to master branch |
| comando | Gradle build | ./gradlew publish (README.publish:4) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Sonatype OSSRH | com.beust:klaxon snapshot or staged release uploaded to Sonatype OSSRH (manual Close and Release required for releases) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push to master branch | attiva | .github/workflows/publish-maven-central.yml:9 | branches: [ master ] |
| 2 | Github Actions | Maven Central publish workflow | publish job with GPG and Sonatype secrets | attiva | .github/workflows/publish-maven-central.yml:37 | SONATYPE_USER |
| 3 | Maven Central publish workflow | GPG keyring | exported GPG secret keyring at $HOME/.gnupg/secring.gpg | scrive | .github/workflows/publish-maven-central.yml:31 | secring.gpg |
| 4 | Maven Central publish workflow | Gradle build | ./gradlew ... publish with signing properties and Sonatype credentials | attiva | .github/workflows/publish-maven-central.yml:40 | publish |
| 5 | GPG keyring | Gradle build | GPG signing key file for Maven publication signatures | legge | build.gradle.kts:57 | signing.secretKeyRingFile |
| 6 | Core library | Gradle build | compiled classes, sources, and javadoc packaged into custom MavenPublication | legge | klaxon/build.gradle.kts:55 | MavenPublication |
| 7 | Gradle build | Sonatype OSSRH | com.beust:klaxon JAR, sources, javadoc, POM, and signatures | scrive | klaxon/build.gradle.kts:98 | oss.sonatype.org |

### Legacy Kobalt build and publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Legacy Kobalt build, Core library, Jackson parser backend, Bintray |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Legacy Kobalt build | ./kobaltw command reading kobalt/src/Build.kt |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Bintray | configured Bintray publication target in legacy Kobalt build |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Legacy Kobalt build | ./kobaltw invocation (commented out in .travis.yml) | attiva | .travis.yml:8 | ./kobaltw |
| 2 | Core library | Legacy Kobalt build | klaxon sources compiled and packaged into Maven JARs | legge | kobalt/src/Build.kt:18 | directory = "klaxon" |
| 3 | Jackson parser backend | Legacy Kobalt build | klaxon-jackson sources compiled and packaged into Maven JARs | legge | kobalt/src/Build.kt:50 | directory = "$name" |
| 4 | Legacy Kobalt build | Bintray | Maven JAR artifacts for klaxon and klaxon-jackson | scrive | kobalt/src/Build.kt:36 | publish = true |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| gradle-project | . | build.gradle.kts |
| gradle-project | klaxon | klaxon/build.gradle.kts |
| gradle-project | klaxon-jackson | klaxon-jackson/build.gradle.kts |
| gradle-project | buildSrc | buildSrc/build.gradle.kts |
| kobalt-project | klaxon | kobalt/src/Build.kt |
| kobalt-project | klaxon-jackson | kobalt/src/Build.kt |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | test |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| klaxon-root | . | gradle | build.gradle.kts |  | kotlin, groovy, shell, batch, yaml | `[{"tool": "gradle", "version": "7.3", "declared_in": "gradle/wrapper/gradle-wrapper.properties:5"}, {"tool": "java", "version": "1.8", "declared_in": "build.gradle.kts:18"}, {"tool": "java", "version": "8, 9 (GitHub Actions matrix)", "declared_in": ".github/workflows/gradle.yml:15"}, {"tool": "java", "version": "openjdk8 (Travis CI)", "declared_in": ".travis.yml:3"}, {"tool": "kotlin", "version": "1.6.0", "declared_in": "buildSrc/src/main/kotlin/KlaxonConfig.kt:1"}]` | kotlin, java, gradle, kotlin-stdlib, kotlin-reflect, kotlin-test, testng, assertj, github-actions, travis-ci, gpg, kobalt | `{"command": "./gradlew :test", "declared_in": "build.gradle.kts:28", "runner": "testng", "source": "convention"}` |
| klaxon | klaxon | gradle | klaxon/build.gradle.kts |  | kotlin, java | `[{"tool": "kotlin", "version": "1.6.0", "declared_in": "buildSrc/src/main/kotlin/KlaxonConfig.kt:1"}]` | kotlin, java, gradle, kotlin-stdlib, kotlin-reflect, kotlin-test, testng, assertj, maven-publish, gradle-signing | `{"command": "./gradlew :klaxon:test", "declared_in": "klaxon/build.gradle.kts:131", "runner": "testng", "source": "convention"}` |
| klaxon-jackson | klaxon-jackson | gradle | klaxon-jackson/build.gradle.kts |  | kotlin | `[{"tool": "kotlin", "version": "1.6.0", "declared_in": "buildSrc/src/main/kotlin/KlaxonConfig.kt:1"}]` | kotlin, java, gradle, kotlin-stdlib, jackson-databind |  |
| buildSrc | buildSrc | gradle | buildSrc/build.gradle.kts |  | kotlin | `[{"tool": "gradle", "version": "7.3", "declared_in": "gradle/wrapper/gradle-wrapper.properties:5"}]` | kotlin, java, gradle, gradle-kotlin-dsl |  |

## 7. Edges between modules

| kind | from | to | declared_in | what |
| --- | --- | --- | --- | --- |
| implementation | klaxon-root | klaxon | build.gradle.kts:44 | root project depends on :klaxon for cross-parser tests |
| implementation | klaxon-root | klaxon-jackson | build.gradle.kts:44 | root project depends on :klaxon-jackson for cross-parser tests |
| implementation | klaxon-jackson | klaxon | klaxon-jackson/build.gradle.kts:16 | JacksonParser implements Parser and builds Klaxon JsonObject/JsonArray instances |
| build-logic | klaxon-root | buildSrc | build.gradle.kts:4 | uses KOTLIN_VERSION constant from buildSrc/src/main/kotlin/KlaxonConfig.kt |
| build-logic | klaxon | buildSrc | klaxon/build.gradle.kts:4 | uses KLAXON_VERSION constant from buildSrc/src/main/kotlin/KlaxonConfig.kt |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url | note |
| --- | --- | --- | --- | --- | --- | --- |
|  | servizio o API | .github/workflows/gradle.yml:4, .github/workflows/publish-maven-central.yml:3 | github.actions | .github/workflows/gradle.yml, .github/workflows/publish-maven-central.yml |  |  |
|  | servizio o API | .travis.yml:1 | travisci | .travis.yml, gradle/buildWithTravis.sh |  |  |
| Sonatype OSSRH | servizio o API | klaxon/build.gradle.kts:98, klaxon/build.gradle.kts:99, .github/workflows/publish-maven-central.yml:44, README.publish:5 | sonatype | klaxon/build.gradle.kts, .github/workflows/publish-maven-central.yml | https://oss.sonatype.org |  |
| Maven Central | servizio o API | build.gradle.kts:13, build.gradle.kts:24, buildSrc/build.gradle.kts:10, klaxon-jackson/build.gradle.kts:4 |  | build.gradle.kts, buildSrc/build.gradle.kts, klaxon-jackson/build.gradle.kts |  |  |
| Gradle Plugin Portal | servizio o API | build.gradle.kts:25, buildSrc/build.gradle.kts:11, klaxon-jackson/build.gradle.kts:5 |  | build.gradle.kts, buildSrc/build.gradle.kts, klaxon-jackson/build.gradle.kts | https://plugins.gradle.org/m2 |  |
| JCenter | servizio o API | build.gradle.kts:23, buildSrc/build.gradle.kts:9, klaxon-jackson/build.gradle.kts:3 |  | build.gradle.kts, buildSrc/build.gradle.kts, klaxon-jackson/build.gradle.kts |  |  |
| Gradle distribution server | servizio o API | gradle/wrapper/gradle-wrapper.properties:5 |  | gradlew, gradlew.bat | https://services.gradle.org/distributions/gradle-7.3-all.zip |  |
| Bintray | servizio o API | kobalt/src/Build.kt:35, kobalt/src/Build.kt:59, gradle/publishing-jcenter.gradle:12 |  | kobalt/src/Build.kt |  |  |
|  | servizio o API | gradle/publishing-jcenter.gradle:34 | jfrog-artifactory |  |  | declared only in unused gradle/publishing-jcenter.gradle |

## 9. Entry points

### route

None.

### page

None.

### api

| module | what | symbol | at |
| --- | --- | --- | --- |
| klaxon | High-level facade for object binding, parsing, streaming, path matching, converters, and JSON serialization | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt::Klaxon | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:16 |
| klaxon | Factory for the default Kotlin state-machine JSON parser | klaxon/src/main/kotlin/com/beust/klaxon/Parser.kt::Parser.default | klaxon/src/main/kotlin/com/beust/klaxon/Parser.kt:56 |
| klaxon | Pull-based streaming JSON reader | klaxon/src/main/kotlin/com/beust/klaxon/JsonReader.kt::JsonReader | klaxon/src/main/kotlin/com/beust/klaxon/JsonReader.kt:10 |
| klaxon | Entry point to the declarative and imperative JSON builder DSL | klaxon/src/main/kotlin/com/beust/klaxon/KlaxonJson.kt::json | klaxon/src/main/kotlin/com/beust/klaxon/KlaxonJson.kt:58 |
| klaxon | Dot/slash path lookup extension on JsonBase | klaxon/src/main/kotlin/com/beust/klaxon/Lookup.kt::lookup | klaxon/src/main/kotlin/com/beust/klaxon/Lookup.kt:9 |
| klaxon | JSON object map model with typed accessors and JSON rendering | klaxon/src/main/kotlin/com/beust/klaxon/JsonObject.kt::JsonObject | klaxon/src/main/kotlin/com/beust/klaxon/JsonObject.kt:9 |
| klaxon | JSON array list model with child projection helpers and JSON rendering | klaxon/src/main/kotlin/com/beust/klaxon/JsonArray.kt::JsonArray | klaxon/src/main/kotlin/com/beust/klaxon/JsonArray.kt:10 |
| klaxon | Streaming JSON tokenizer supporting strict and lenient modes | klaxon/src/main/kotlin/com/beust/klaxon/Lexer.kt::Lexer | klaxon/src/main/kotlin/com/beust/klaxon/Lexer.kt:10 |
| klaxon | Extension interface for custom type serialization and deserialization | klaxon/src/main/kotlin/com/beust/klaxon/Converter.kt::Converter | klaxon/src/main/kotlin/com/beust/klaxon/Converter.kt:6 |
| klaxon | Callback interface for JSONPath matching while parsing | klaxon/src/main/java/com/beust/klaxon/PathMatcher.kt::PathMatcher | klaxon/src/main/java/com/beust/klaxon/PathMatcher.kt:6 |
| klaxon | Annotation customizing field name, ignored flag, JSON path, property order index, and null serialization | klaxon/src/main/java/com/beust/klaxon/Json.kt::Json | klaxon/src/main/java/com/beust/klaxon/Json.kt:11 |
| klaxon | Polymorphic type-dispatch annotation paired with TypeAdapter | klaxon/src/main/java/com/beust/klaxon/TypeFor.kt::TypeFor | klaxon/src/main/java/com/beust/klaxon/TypeFor.kt:13 |
| klaxon | Algorithmic field-name mapping interface with camel/underscore helpers | klaxon/src/main/kotlin/com/beust/klaxon/FieldRenamer.kt::FieldRenamer | klaxon/src/main/kotlin/com/beust/klaxon/FieldRenamer.kt:6 |
| klaxon | Filter interface deciding which Kotlin properties are mapped | klaxon/src/main/kotlin/com/beust/klaxon/PropertyStrategy.kt::PropertyStrategy | klaxon/src/main/kotlin/com/beust/klaxon/PropertyStrategy.kt:5 |
| klaxon-jackson | Extension factory Parser.jackson() returning a FasterXML Jackson-backed Parser | klaxon-jackson/src/main/kotlin/com/beust/klaxon/jackson/JacksonParser.kt::jackson | klaxon-jackson/src/main/kotlin/com/beust/klaxon/jackson/JacksonParser.kt:22 |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Main.kt::main | klaxon/src/test/kotlin/com/beust/klaxon/Main.kt:6 | manual scratch example runner in test sources; not packaged as an application entry point |

### command

| module | what | symbol | at |
| --- | --- | --- | --- |
| klaxon | Gradle task sourcesJar | klaxon/build.gradle.kts::sourcesJar | klaxon/build.gradle.kts:41 |
| klaxon | Gradle task javadocJar | klaxon/build.gradle.kts::javadocJar | klaxon/build.gradle.kts:48 |
| klaxon | Gradle task publishSnapshotOnly | klaxon/build.gradle.kts | klaxon/build.gradle.kts:112 |

### workflow

| module | what | at |
| --- | --- | --- |
| klaxon-root | GitHub Actions pull request CI on Java 8 and 9 | .github/workflows/gradle.yml:7 |
| klaxon-root | GitHub Actions Maven Central publish on push to master | .github/workflows/publish-maven-central.yml:8 |
| klaxon-root | Travis CI verification on OpenJDK 8 | .travis.yml:7 |

### test

| module | at | symbol | runner |
| --- | --- | --- | --- |
| klaxon-root | src/test/kotlin/com/beust/klaxon/KlaxonTest.kt:16 | src/test/kotlin/com/beust/klaxon/KlaxonTest.kt::DefaultParserTest | testng |
| klaxon-root | src/test/kotlin/com/beust/klaxon/KlaxonTest.kt:22 | src/test/kotlin/com/beust/klaxon/KlaxonTest.kt::JacksonParserTest | testng |
| klaxon-root | src/test/kotlin/com/beust/klaxon/TestTypes.kt:10 | src/test/kotlin/com/beust/klaxon/TestTypes.kt::KlaxonTestTypes | testng |
| klaxon-root | src/test/kotlin/com/beust/klaxon/TestTypes.kt:16 | src/test/kotlin/com/beust/klaxon/TestTypes.kt::JacksonTestTypes | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/AnnotationsTest.kt:8 | klaxon/src/test/kotlin/com/beust/klaxon/AnnotationsTest.kt::AnnotationsTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/BindingAdapterTest.kt:17 | klaxon/src/test/kotlin/com/beust/klaxon/BindingAdapterTest.kt::BindingAdapterTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/BindingTest.kt:12 | klaxon/src/test/kotlin/com/beust/klaxon/BindingTest.kt::BindingTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/EnumTest.kt:7 | klaxon/src/test/kotlin/com/beust/klaxon/EnumTest.kt::EnumTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/FieldRenamerTest.kt:7 | klaxon/src/test/kotlin/com/beust/klaxon/FieldRenamerTest.kt::FieldRenamerTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/InstanceSettingsTest.kt:8 | klaxon/src/test/kotlin/com/beust/klaxon/InstanceSettingsTest.kt::InstanceSettingsTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue118Test.kt:6 | klaxon/src/test/kotlin/com/beust/klaxon/Issue118Test.kt::Issue118Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue125Test.kt:10 | klaxon/src/test/kotlin/com/beust/klaxon/Issue125Test.kt::Issue125Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue132Test.kt:6 | klaxon/src/test/kotlin/com/beust/klaxon/Issue132Test.kt::Issue132Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue133Test.kt:12 | klaxon/src/test/kotlin/com/beust/klaxon/Issue133Test.kt::Issue133Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue149Test.kt:7 | klaxon/src/test/kotlin/com/beust/klaxon/Issue149Test.kt::Issue149 | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue167Test.kt:12 | klaxon/src/test/kotlin/com/beust/klaxon/Issue167Test.kt::Issue167Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue168Test.kt:6 | klaxon/src/test/kotlin/com/beust/klaxon/Issue168Test.kt::Issue168Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue169Test.kt:7 | klaxon/src/test/kotlin/com/beust/klaxon/Issue169Test.kt::Issue169Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue177Test.kt:7 | klaxon/src/test/kotlin/com/beust/klaxon/Issue177Test.kt::Issue177Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue180Test.kt:8 | klaxon/src/test/kotlin/com/beust/klaxon/Issue180Test.kt::Issue180Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue197.kt:11 | klaxon/src/test/kotlin/com/beust/klaxon/Issue197.kt::ThingerTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue198Test.kt:12 | klaxon/src/test/kotlin/com/beust/klaxon/Issue198Test.kt::Issue198Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue207Test.kt:6 | klaxon/src/test/kotlin/com/beust/klaxon/Issue207Test.kt::Issue207Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue208Test.kt:6 | klaxon/src/test/kotlin/com/beust/klaxon/Issue208Test.kt::KlaxonTest2 | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue208Test.kt:32 | klaxon/src/test/kotlin/com/beust/klaxon/Issue208Test.kt::KlaxonTest3 | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue210Test.kt:8 | klaxon/src/test/kotlin/com/beust/klaxon/Issue210Test.kt::Issue210Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue215Test.kt:7 | klaxon/src/test/kotlin/com/beust/klaxon/Issue215Test.kt::Issue215Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue216Test.kt:7 | klaxon/src/test/kotlin/com/beust/klaxon/Issue216Test.kt::Issue216Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue220Test.kt:9 | klaxon/src/test/kotlin/com/beust/klaxon/Issue220Test.kt::Issue220Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue221Test.kt:9 | klaxon/src/test/kotlin/com/beust/klaxon/Issue221Test.kt::Issue221Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue224Test.kt:7 | klaxon/src/test/kotlin/com/beust/klaxon/Issue224Test.kt::Issue224Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue228Test.kt:7 | klaxon/src/test/kotlin/com/beust/klaxon/Issue228Test.kt::Issue228Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue229Test.kt:8 | klaxon/src/test/kotlin/com/beust/klaxon/Issue229Test.kt::Issue229Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue230Test.kt:8 | klaxon/src/test/kotlin/com/beust/klaxon/Issue230Test.kt::Issue230Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue231Test.kt:8 | klaxon/src/test/kotlin/com/beust/klaxon/Issue231Test.kt::Issue231Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue236Test.kt:8 | klaxon/src/test/kotlin/com/beust/klaxon/Issue236Test.kt::Issue236Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue237Test.kt:7 | klaxon/src/test/kotlin/com/beust/klaxon/Issue237Test.kt::Issue237Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue253Test.kt:7 | klaxon/src/test/kotlin/com/beust/klaxon/Issue253Test.kt::Issue253Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue263Test.kt:9 | klaxon/src/test/kotlin/com/beust/klaxon/Issue263Test.kt::Issue263Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue278Test.kt:8 | klaxon/src/test/kotlin/com/beust/klaxon/Issue278Test.kt::Issue278Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue311Test.kt:9 | klaxon/src/test/kotlin/com/beust/klaxon/Issue311Test.kt::Issue311Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue340Test.kt:8 | klaxon/src/test/kotlin/com/beust/klaxon/Issue340Test.kt::Issue340Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue82Test.kt:7 | klaxon/src/test/kotlin/com/beust/klaxon/Issue82Test.kt::Issue82Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue84Test.kt:6 | klaxon/src/test/kotlin/com/beust/klaxon/Issue84Test.kt::Issue84Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/Issue95Test.kt:6 | klaxon/src/test/kotlin/com/beust/klaxon/Issue95Test.kt::Issue95Test | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/IssuesTest.kt:7 | klaxon/src/test/kotlin/com/beust/klaxon/IssuesTest.kt::IssuesTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/JazzerTest.kt:5 | klaxon/src/test/kotlin/com/beust/klaxon/JazzerTest.kt::JazzerTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/JsonAnnotationTest.kt:8 | klaxon/src/test/kotlin/com/beust/klaxon/JsonAnnotationTest.kt::JsonAnnotationTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/LexerTest.kt:9 | klaxon/src/test/kotlin/com/beust/klaxon/LexerTest.kt::LexerTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/MapTest.kt:74 | klaxon/src/test/kotlin/com/beust/klaxon/MapTest.kt::MapTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/NullValueTest.kt:7 | klaxon/src/test/kotlin/com/beust/klaxon/NullValueTest.kt::NullValueTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/ParseFromEmptyNameTest.kt:7 | klaxon/src/test/kotlin/com/beust/klaxon/ParseFromEmptyNameTest.kt::ParseFromEmptyNameTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/ParseObjectTest.kt:7 | klaxon/src/test/kotlin/com/beust/klaxon/ParseObjectTest.kt::ParseObjectTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/PathMatcherTest.kt:10 | klaxon/src/test/kotlin/com/beust/klaxon/PathMatcherTest.kt::PathMatcherTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/PrettyPrintTest.kt:6 | klaxon/src/test/kotlin/com/beust/klaxon/PrettyPrintTest.kt::PrettyPrintTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/PropertyOrderTest.kt:8 | klaxon/src/test/kotlin/com/beust/klaxon/PropertyOrderTest.kt::PropertyOrderTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/PropertyStrategyTest.kt:8 | klaxon/src/test/kotlin/com/beust/klaxon/PropertyStrategyTest.kt::PropertyStrategyTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/SerializationTest.kt:7 | klaxon/src/test/kotlin/com/beust/klaxon/SerializationTest.kt::SerializationTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/SpecialTypesTest.kt:7 | klaxon/src/test/kotlin/com/beust/klaxon/SpecialTypesTest.kt::SpecialTypesTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/StreamingTest.kt:12 | klaxon/src/test/kotlin/com/beust/klaxon/StreamingTest.kt::StreamingTest | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/TestLexerInputSize.kt:10 | klaxon/src/test/kotlin/com/beust/klaxon/TestLexerInputSize.kt::TestLexerInputSize | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/TestRFC7159.kt:9 | klaxon/src/test/kotlin/com/beust/klaxon/TestRFC7159.kt::TestRFC7159 | testng |
| klaxon | klaxon/src/test/kotlin/com/beust/klaxon/TypeAdapterTest.kt:8 | klaxon/src/test/kotlin/com/beust/klaxon/TypeAdapterTest.kt::TypeAdapterTest | testng |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller | used_by |
| --- | --- | --- | --- |
| Maven Central | resolves Kotlin, TestNG, AssertJ, and Jackson dependencies at build time | build.gradle.kts:13 |  |
| JCenter | legacy repository declared for root build dependency resolution | build.gradle.kts:23 |  |
| Gradle Plugin Portal | resolves Gradle plugins from https://plugins.gradle.org/m2 | build.gradle.kts:25 |  |
| JCenter | legacy repository declared for buildSrc dependency resolution | buildSrc/build.gradle.kts:9 |  |
| Maven Central | resolves buildSrc dependencies | buildSrc/build.gradle.kts:10 |  |
| Gradle Plugin Portal | resolves buildSrc Gradle plugins from https://plugins.gradle.org/m2 | buildSrc/build.gradle.kts:11 |  |
| JCenter | legacy buildscript repository declared in klaxon-jackson | klaxon-jackson/build.gradle.kts:3 |  |
| Maven Central | buildscript repository declared in klaxon-jackson | klaxon-jackson/build.gradle.kts:4 |  |
| Gradle Plugin Portal | buildscript plugin repository declared in klaxon-jackson | klaxon-jackson/build.gradle.kts:5 |  |
| Gradle distribution server | downloads gradle-7.3-all.zip when Gradle wrapper is invoked | gradle/wrapper/gradle-wrapper.properties:5 | gradlew, gradlew.bat |
| sonatype | publishes com.beust:klaxon SNAPSHOT artifacts to https://oss.sonatype.org/content/repositories/snapshots/ | klaxon/build.gradle.kts:98 | .github/workflows/publish-maven-central.yml:40 |
| sonatype | publishes com.beust:klaxon release artifacts to https://oss.sonatype.org/service/local/staging/deploy/maven2/ | klaxon/build.gradle.kts:99 | .github/workflows/publish-maven-central.yml:40 |
| Bintray | legacy Kobalt publication of klaxon artifacts | kobalt/src/Build.kt:35 |  |
| Bintray | legacy Kobalt publication of klaxon-jackson artifacts | kobalt/src/Build.kt:59 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| files/json-input | caller-supplied JSON file on disk | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:58, klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:66, klaxon/src/main/kotlin/com/beust/klaxon/Parser.kt:21 | filesystem |  | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt::parse, klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt::parseArray, klaxon/src/main/kotlin/com/beust/klaxon/Parser.kt::parse |
| files/test-resources | eleven JSON test fixture files in src/test/resources | src/test/resources | filesystem |  | src/test/kotlin/com/beust/klaxon/KlaxonTest.kt::KlaxonBaseTest.read, src/test/kotlin/com/beust/klaxon/TestTypes.kt::BaseTestTypes.read |
| files/gpg-secring | GPG secret keyring at $HOME/.gnupg/secring.gpg used to sign Maven publications | build.gradle.kts:57, .github/workflows/publish-maven-central.yml:31 | filesystem | .github/workflows/publish-maven-central.yml:31 | build.gradle.kts:57, .github/workflows/publish-maven-central.yml:40 |
| files/local-maven-repo | local Maven repositories (mavenLocal and file://$buildDir/repo) configured as publish targets | klaxon/build.gradle.kts:94, klaxon/build.gradle.kts:107 | filesystem | klaxon/build.gradle.kts:94, klaxon/build.gradle.kts:107 |  |

## 13. Configuration

| kind | declared_in | key | value | reads |
| --- | --- | --- | --- | --- |
| buildSrc constant | buildSrc/src/main/kotlin/KlaxonConfig.kt:1 | KOTLIN_VERSION | 1.6.0 | build.gradle.kts:4 |
| buildSrc constant | buildSrc/src/main/kotlin/KlaxonConfig.kt:2 | KLAXON_VERSION | 5.7-SNAPSHOT | klaxon/build.gradle.kts:4 |
| environment key or Gradle property sonatypeUser | .github/workflows/publish-maven-central.yml:37, klaxon/build.gradle.kts:101 | SONATYPE_USER |  | klaxon/build.gradle.kts:101, gradle/publishing-maven.gradle:12, gradle/publishing-maven.gradle:46, gradle/publishing-maven.gradle:49 |
| secret environment key or Gradle property sonatypePassword | .github/workflows/publish-maven-central.yml:38, klaxon/build.gradle.kts:102 | SONATYPE_PASSWORD |  | klaxon/build.gradle.kts:102, gradle/publishing-maven.gradle:13, gradle/publishing-maven.gradle:46, gradle/publishing-maven.gradle:49 |
| GitHub Actions secret | .github/workflows/publish-maven-central.yml:30 | GPG_SECRET_KEY |  | .github/workflows/publish-maven-central.yml:30 |
| GitHub Actions secret passed as -P signing.keyId | .github/workflows/publish-maven-central.yml:40 | GPG_KEY_ID |  | .github/workflows/publish-maven-central.yml:40 |
| Gradle extra/project property | build.gradle.kts:57, .github/workflows/publish-maven-central.yml:40 | signing.secretKeyRingFile |  | klaxon/build.gradle.kts:124 |
| Gradle project property | .github/workflows/publish-maven-central.yml:40 | signing.password |  | klaxon/build.gradle.kts:124 |
| optional Gradle project property controlling signing.isRequired | klaxon/build.gradle.kts:125 | release |  | klaxon/build.gradle.kts:126 |
| environment key for JDK location | README.md:19 | JAVA_HOME |  | gradlew:70, gradlew.bat:20 |
| optional environment key for JVM options | gradlew:30, gradlew.bat:16 | JAVA_OPTS |  | gradlew:165, gradlew.bat:69 |
| optional environment key for Gradle JVM options | gradlew:30, gradlew.bat:16 | GRADLE_OPTS |  | gradlew:165, gradlew.bat:69 |
| compile-time constant | klaxon/src/main/kotlin/com/beust/klaxon/Debug.kt:5 | Debug.verbose | no | klaxon/src/main/kotlin/com/beust/klaxon/Klaxon.kt:308, klaxon/src/main/kotlin/com/beust/klaxon/KlaxonParser.kt:229, klaxon/src/main/kotlin/com/beust/klaxon/Lexer.kt:215 |
| runtime setting default | klaxon/src/main/kotlin/com/beust/klaxon/KlaxonSettings.kt:9 | KlaxonSettings.serializeNull | yes | klaxon/src/main/kotlin/com/beust/klaxon/DefaultConverter.kt:86, klaxon/src/main/kotlin/com/beust/klaxon/JsonObjectConverter.kt:212 |
| environment key or Gradle property in unused gradle/publishing-jcenter.gradle | gradle/publishing-jcenter.gradle:35 | artifactory_user |  | gradle/publishing-jcenter.gradle:44, gradle/publishing-jcenter.gradle:57 |
| secret environment key or Gradle property in unused gradle/publishing-jcenter.gradle | gradle/publishing-jcenter.gradle:36 | artifactory_password |  | gradle/publishing-jcenter.gradle:45, gradle/publishing-jcenter.gradle:58 |
| environment key or Gradle property in unused gradle/publishing-jcenter.gradle | gradle/publishing-jcenter.gradle:37 | artifactory_contextUrl |  | gradle/publishing-jcenter.gradle:39 |
| untracked properties file read for bintray.user and bintray.apikey in unused gradle/publishing-jcenter.gradle | gradle/publishing-jcenter.gradle:9, .gitignore:1 | local.properties |  | gradle/publishing-jcenter.gradle:13, gradle/publishing-jcenter.gradle:14 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | whole_system | in_daodan | runner | scope | before | needs | from_docs | configured_in | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  | . | chmod, +x, gradlew | ci | dichiarato | .github/workflows/gradle.yml:26 | chmod +x gradlew | Grants execute permission to the Gradle wrapper script before running Gradle in CI. | yes | not measured |  |  |  |  |  |  |  |
| tests |  | . | ./gradlew, clean, build, test | ci | dichiarato | .github/workflows/gradle.yml:28 | ./gradlew clean build test | Cleans, builds, and runs all TestNG suites across klaxon-root, :klaxon, and :klaxon-jackson in GitHub Actions on Java 8 and Java 9. | yes | not measured | testng | unit | `[{"root": ".", "argv": ["chmod", "+x", "gradlew"], "declared_in": ".github/workflows/gradle.yml:26"}]` | `{"tools": [{"name": "java", "at": ".github/workflows/gradle.yml:22"}]}` |  |  |  |
| tests |  | . | ./gradlew, check, --console=plain, -q | ci | dichiarato | .travis.yml:7 | ./gradlew  check --console=plain -q | Runs Gradle verification tasks including TestNG across all projects in Travis CI on OpenJDK 8. | yes | not measured | testng | unit |  | `{"tools": [{"name": "openjdk8", "at": ".travis.yml:3"}]}` |  |  |  |
| tests |  | gradle | ../gradlew, check | project | dichiarato | gradle/buildWithTravis.sh:1 | ../gradlew check | Runs Gradle check from the gradle/ subdirectory via the buildWithTravis helper script. | yes | not measured | testng | unit |  |  |  |  |  |
| tests |  | . | ./gradlew, test | project | dichiarato | README.md:43 | ./gradlew test | Runs all TestNG test suites across the multi-project Gradle build. | yes | not measured | testng | unit |  | `{"tools": [{"name": "java", "at": "README.md:19"}]}` | yes | build.gradle.kts:29, klaxon/build.gradle.kts:131 |  |
| tests | klaxon | . | ./gradlew, test, --tests, com.beust.klaxon.BindingTest | project | dichiarato | README.md:49 | ./gradlew test --tests com.beust.klaxon.BindingTest | Runs the single BindingTest class in :klaxon using Gradle's test filter. |  | not measured | testng | unit |  | `{"tools": [{"name": "java", "at": "README.md:19"}]}` | yes | klaxon/build.gradle.kts:131 |  |
| tests | klaxon-root | . | ./gradlew, :test | convention | dichiarato | build.gradle.kts:28 | val test by tasks.getting(Test::class) | Runs the root-project TestNG cross-parser suite covering both Parser.default() and Parser.jackson(). |  | not measured | testng | integration |  |  |  |  | src/test/kotlin/com/beust/klaxon/KlaxonTest.kt:16, src/test/kotlin/com/beust/klaxon/TestTypes.kt:10 |
| tests | klaxon | . | ./gradlew, :klaxon:test | convention | dichiarato | klaxon/build.gradle.kts:130 | tasks.test { | Runs the 59 TestNG unit test classes of the :klaxon core module. |  | not measured | testng | unit |  |  |  |  | klaxon/src/test/kotlin/com/beust/klaxon/BindingTest.kt:12, klaxon/src/test/kotlin/com/beust/klaxon/LexerTest.kt:9 |
| builds |  | . | ./gradlew, build | project | dichiarato | README.md:32 | ./gradlew build | Compiles, assembles JARs, and verifies all Gradle projects on Unix/macOS. | yes | not measured |  |  |  | `{"tools": [{"name": "java", "at": "README.md:19"}]}` | yes | build.gradle.kts:1 |  |
| builds |  | . | .\gradlew.bat, build | project | dichiarato | README.md:37 | .\gradlew.bat build | Compiles, assembles JARs, and verifies all Gradle projects on Windows. | yes | not measured |  |  |  | `{"tools": [{"name": "java", "at": "README.md:19"}]}` | yes | build.gradle.kts:1 |  |
| builds |  | . | ./gradlew, assemble | project | dichiarato | README.md:55 | ./gradlew assemble | Compiles and assembles JAR archives for all Gradle projects without running tests. | yes | not measured |  |  |  | `{"tools": [{"name": "java", "at": "README.md:19"}]}` | yes | build.gradle.kts:1 |  |
| builds | klaxon | . | ./gradlew, :klaxon:assemble | convention | dichiarato | klaxon/build.gradle.kts:25 | kotlin("jvm") | Compiles and packages the :klaxon JAR. |  | not measured |  |  |  |  |  |  |  |
| builds | klaxon | . | ./gradlew, :klaxon:sourcesJar | project | dichiarato | klaxon/build.gradle.kts:41 | val sourcesJar by tasks.creating(Jar::class) | Assembles the :klaxon sources JAR attached to the custom MavenPublication. |  | not measured |  |  |  |  |  |  |  |
| builds | klaxon | . | ./gradlew, :klaxon:javadocJar | project | dichiarato | klaxon/build.gradle.kts:48 | val javadocJar by tasks.creating(Jar::class) | Generates Javadoc and assembles the :klaxon javadoc JAR attached to the custom MavenPublication. |  | not measured |  |  |  |  |  |  |  |
| builds | klaxon-jackson | . | ./gradlew, :klaxon-jackson:assemble | convention | dichiarato | klaxon-jackson/build.gradle.kts:11 | kotlin("jvm") | Compiles and packages the :klaxon-jackson JAR depending on :klaxon and jackson-databind. |  | not measured |  |  |  |  |  |  |  |
| builds | buildSrc | . | ./gradlew, -p, buildSrc, assemble | convention | dichiarato | buildSrc/build.gradle.kts:4 | `kotlin-dsl` | Compiles the buildSrc Kotlin DSL build-logic module (also compiled automatically by any root Gradle task). |  | not measured |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| JAVA_HOME | Path to the JDK installation used by the Gradle wrapper scripts when java is not resolved from PATH. | no | klaxon-root, klaxon, klaxon-jackson, buildSrc | tests, builds, release | gradlew:70, gradlew.bat:20 | no |  |  |  |
| JAVA_OPTS | Optional JVM flags passed to java by gradlew and gradlew.bat. | no | klaxon-root, klaxon, klaxon-jackson, buildSrc | tests, builds, release | gradlew:165, gradlew.bat:69 | no |  |  | custom JVM options for Gradle wrapper |
| GRADLE_OPTS | Optional Gradle-specific JVM flags passed by gradlew and gradlew.bat. | no | klaxon-root, klaxon, klaxon-jackson, buildSrc | tests, builds, release | gradlew:165, gradlew.bat:69 | no |  |  | custom Gradle JVM options |
| SONATYPE_USER | Sonatype OSSRH username used when publishing :klaxon artifacts (overridable via -PsonatypeUser). | no | klaxon | release | klaxon/build.gradle.kts:101, gradle/publishing-maven.gradle:12, gradle/publishing-maven.gradle:46, gradle/publishing-maven.gradle:49 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-maven-central.yml:37", "how": "secret"}]` |  |
| SONATYPE_PASSWORD | Sonatype OSSRH password used when publishing :klaxon artifacts (overridable via -PsonatypePassword). | yes | klaxon | release | klaxon/build.gradle.kts:102, gradle/publishing-maven.gradle:13, gradle/publishing-maven.gradle:46, gradle/publishing-maven.gradle:49 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-maven-central.yml:38", "how": "secret"}]` |  |
| GPG_SECRET_KEY | ASCII-armored GPG private key imported into $HOME/.gnupg/secring.gpg by the Maven Central publish workflow. | yes |  | release | .github/workflows/publish-maven-central.yml:30 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-maven-central.yml:30", "how": "secret"}]` |  |
| GPG_KEY_ID | GPG signing key ID passed via -P signing.keyId in the Maven Central publish workflow. | no |  | release | .github/workflows/publish-maven-central.yml:40 | yes |  | `[{"where": "ci", "at": ".github/workflows/publish-maven-central.yml:40", "how": "secret"}]` |  |
| artifactory_user | Artifactory username read only by the unapplied legacy gradle/publishing-jcenter.gradle script. | no |  | release | gradle/publishing-jcenter.gradle:35 | no |  |  | unused Artifactory publication script |
| artifactory_password | Artifactory password read only by the unapplied legacy gradle/publishing-jcenter.gradle script. | yes |  | release | gradle/publishing-jcenter.gradle:36 | no |  |  | unused Artifactory publication script |
| artifactory_contextUrl | Artifactory base URL read only by the unapplied legacy gradle/publishing-jcenter.gradle script. | no |  | release | gradle/publishing-jcenter.gradle:37 | no |  |  | unused Artifactory publication script |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| doc/klaxon.png, empty-javadoc.jar, README.md, README.publish, RELEASE_NOTES.txt, LICENSE.txt, and .gitignore have no node of their own. | Documentation, logo image, unused placeholder javadoc archive, license, and git ignore rules at the repository root. |
| klaxon/src/main/java/com/beust/klaxon/KlaxonJsonProvider.kt and KlaxonDoc.java do not participate in any runtime flow. | KlaxonJsonProvider.kt is an entirely commented-out JSR-353 JsonProvider stub and KlaxonDoc.java is an empty dummy Java class whose sole purpose is to make the javadoc task produce a non-empty archive. |
| klaxon/src/test/kotlin/com/beust/klaxon/translate.js, Asserts.kt, Issue122Test.kt, and Main.kt are not active TestNG tests. | translate.js is an empty 0-byte file, Asserts.kt is a test assertion helper, Issue122Test.kt defines only helper types/converter and a commented-out main function with no @Test methods, and Main.kt is a manual scratch runner referencing /src/test/resources/... paths. |
| JFrog Artifactory and the Bintray/Nexus-Staging targets in gradle/publishing*.gradle are not modeled as active external nodes. | gradle/publishing.gradle, gradle/publishing-maven.gradle, and gradle/publishing-jcenter.gradle (copied from TestNG) are not applied by any .gradle.kts build script. |
| No Gradle release flow publishes klaxon-jackson. | klaxon-jackson/build.gradle.kts does not apply maven-publish or declare a MavenPublication; only :klaxon is published by ./gradlew publish, whereas kobalt/src/Build.kt configured publication for both modules. |
| No runtime external services or user interfaces exist. | Klaxon is an in-process JVM library; the Slack link in README.md:61 and URLs inside src/test/resources/data.json and generated.json are documentation or static test fixture strings, not runtime network calls. |
| Conflicting versions and coordinates exist across build files. | build.gradle.kts sets group org.gradle.kotlin.dsl.samples.multiproject and version 1.0, klaxon/build.gradle.kts sets group com.beust and KLAXON_VERSION (5.7-SNAPSHOT), and kobalt/src/Build.kt sets 5.0.14-SNAPSHOT with Kotlin 1.3.70 and javac 1.7. |

### Of the graph

| what | class |
| --- | --- |
| no HTTP routes, web pages, or runtime network services exist: Klaxon is a pure in-process JVM JSON library | note |
| buildSrc/src/main/kotlin/KlaxonConfig.kt defines KOTLIN_VERSION (1.6.0) and KLAXON_VERSION (5.7-SNAPSHOT) outside the root and subproject build scripts, and kotlin("stdlib"), kotlin("reflect"), kotlin("test") inherit 1.6.0 from the Kotlin Gradle plugin without inline versions | version_indirect |
| build.gradle.kts and klaxon/build.gradle.kts declare dependencies inside listOf(...).forEach { ... } loops rather than literal implementation("group:name:version") calls | computed_dependencies |
| klaxon/src/main/java/com/beust/klaxon holds four Kotlin source files (Json.kt, KlaxonJsonProvider.kt, PathMatcher.kt, TypeFor.kt) alongside KlaxonDoc.java; the Kotlin Gradle plugin compiles src/main/java as part of the main source set | custom_source_roots |
| kobalt/src/Build.kt (Kobalt 1.0.129, kobaltw, kobaltw.bat) is a legacy parallel build defining the same klaxon and klaxon-jackson roots with older, conflicting versions (Klaxon 5.0.14-SNAPSHOT, Kotlin 1.3.70, TestNG 6.13.1, AssertJ 3.5.2, javac 1.7); it is commented out in .travis.yml:8 and unused by GitHub Actions | secondary_build_system |
| gradle/publishing.gradle, gradle/publishing-maven.gradle, and gradle/publishing-jcenter.gradle are legacy Groovy scripts copied from TestNG and never applied by any .gradle.kts build file | unused_configuration |
| klaxon-jackson has no test directory of its own: Parser.jackson() is tested from klaxon-root (src/test/kotlin/com/beust/klaxon/KlaxonTest.kt and TestTypes.kt) | tests_in_parent_module |
| klaxon-jackson/build.gradle.kts does not configure maven-publish; only :klaxon defines a MavenPublication for ./gradlew publish | note |
| no Gradle dependency lockfile (gradle.lockfile) exists in the repository | no_lockfile |
| KlaxonJsonProvider.kt is entirely commented out, KlaxonDoc.java is a dummy Javadoc class, translate.js is an empty 0-byte file, Issue122Test.kt has no @Test methods, and MapTest.bigFile is disabled (@Test(enabled = false)) because /data.json sits in root src/test/resources rather than klaxon/src/test/resources | dead_or_disabled_code |
| Klaxon.toJsonString (Klaxon.kt:278-281), JsonObjectConverter (JsonObjectConverter.kt:82, 127, 135, 237), and JsonValue (JsonValue.kt:194) invoke converter methods, constructors, setters, fields, and TypeAdapter instances via Kotlin and Java reflection | dynamic_dispatch |
| the root project sets group org.gradle.kotlin.dsl.samples.multiproject and version 1.0 in build.gradle.kts:8-10, whereas klaxon/build.gradle.kts:16-19 overrides group to com.beust and version to KLAXON_VERSION (5.7-SNAPSHOT) inside :klaxon | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| klaxon-root | klaxon-root has no start command | the root Gradle project aggregates JVM library subprojects and cross-parser tests; it is not a runnable server or application | not_started |
| klaxon | klaxon has no start command | :klaxon is a JVM JSON library; klaxon/src/test/kotlin/com/beust/klaxon/Main.kt:6 is only a manual scratch snippet in test sources | not_started |
| klaxon-jackson | klaxon-jackson has no start command | :klaxon-jackson is an optional parser library implementing Parser.jackson() | not_started |
| buildSrc | buildSrc has no start command | buildSrc holds only Gradle Kotlin DSL build constants (KlaxonConfig.kt) | not_started |
| klaxon-jackson | klaxon-jackson declares no tests of its own | klaxon-jackson/src/test does not exist; Parser.jackson() is exercised by klaxon-root tests (src/test/kotlin/com/beust/klaxon/KlaxonTest.kt and TestTypes.kt) | no_tests |
| buildSrc | buildSrc has no tests | buildSrc contains only buildSrc/src/main/kotlin/KlaxonConfig.kt with two version constants | no_tests |
| klaxon-root | no debug command for klaxon-root | no debug configuration is declared and the module is a non-started library root | no_debug |
| klaxon | no debug command for klaxon | no debug configuration is declared and the module is a non-started library | no_debug |
| klaxon-jackson | no debug command for klaxon-jackson | no debug configuration is declared and the module is a non-started library | no_debug |
| buildSrc | no debug command for buildSrc | no debug configuration is declared and the module is Gradle build logic | no_debug |
| klaxon | ./gradlew publish (README.publish:4), ./gradlew publishToMavenLocal (README.md:56), ./gradlew signCustomPublication (README.md:57, klaxon/build.gradle.kts:123), and task publishSnapshotOnly (klaxon/build.gradle.kts:112) | release publication and artifact signing tasks are none of the five command kinds | other_kind |
| klaxon-root | GPG import/export and ./gradlew ... publish in .github/workflows/publish-maven-central.yml:30-40, unused legacy publishing commands ./gradlew uploadArchives (gradle/publishing-maven.gradle:39), ./gradlew artifactoryPublish and ./gradlew bintrayUpload (gradle/publishing-jcenter.gradle:3-4), and commented-out legacy ./kobaltw --noIncrementalKotlin test (.travis.yml:8) | release/signing commands and commented-out or unapplied legacy build/publishing commands are outside the five active command kinds | other_kind |
|  | Klaxon has no user interface, server, or login flow | the project is an in-process Kotlin JSON library; credentials exist only as CI secrets for Sonatype/GPG release publishing | no_login |
| klaxon-root | whether the legacy Kobalt build (kobalt/src/Build.kt, kobaltw, kobaltw.bat) still compiles or passes tests | its command is commented out in .travis.yml:8, its Kotlin/TestNG/AssertJ/Java versions diverge from the Gradle build, and no project code is executed during reference authoring | not_established |
| klaxon | MapTest.bigFile (klaxon/src/test/kotlin/com/beust/klaxon/MapTest.kt:101) is disabled and Issue122Test.kt has no active tests | MapTest.bigFile is annotated @Test(enabled = false) because /data.json sits in root src/test/resources rather than klaxon/src/test/resources, and Issue122Test.kt defines only helper types/converter and a commented-out main function with no @Test methods | not_established |
