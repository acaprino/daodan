# JavaPoet (`javapoet`)

Written by `python tests/references/case_pages.py` from the references in `examples/javapoet/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/square/javapoet.git |
| commit | b9017a9503b76e11b4ad4c1a9f050e2d29112cb0 |
| licence | Apache-2.0 |
| why | Single-module Java 8 Maven library with zero compile dependencies, parent POM inheritance, property-driven test dependency versions, Error Prone compiler and Checkstyle build plugins, no runtime entry point or lockfile, and CI snapshot deployment via Maven settings. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 20 |
| flows | 7 |
| flow steps | 55 |
| modules | 1 |
| entry points | 35 |
| routes joined to callers | 0 |
| external calls | 9 |
| stores | 2 |
| declared commands | 4 |
| proposed commands | 0 |
| environment variables | 2 |
| of which secret | 1 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| JavaPoet | altro |  |  |  | Java API library for programmatically modeling and generating formatted .java source files, with its JUnit test suite, Maven/Checkstyle build, and CI automation. | . | `[{"at": "pom.xml:16", "has": "<name>JavaPoet</name>"}, {"at": "README.md:4", "has": "`JavaPoet` is a Java API for generating `.java` source files."}]` |  |  |  |  |  |
| Code generation library | altro |  | JavaPoet |  | Zero-dependency Java 8 library (com.squareup:javapoet) providing immutable spec and type models, code block templates, import resolution, and source emitters. | src/main/java/com/squareup/javapoet | `[{"at": "pom.xml:13", "has": "<artifactId>javapoet</artifactId>"}, {"at": "src/main/java/com/squareup/javapoet/JavaFile.java:46", "has": "public final class JavaFile"}]` |  |  |  |  |  |
| Test suite | altro |  | JavaPoet |  | JUnit 4 test suite verifying spec builders, type mirror conversion under both javac and Eclipse ECJ, line wrapping, import resolution, and file/Filer emission. | src/test/java | `[{"at": "src/test/java/com/squareup/javapoet/JavaFileTest.java:38", "has": "public final class JavaFileTest"}, {"at": "src/test/java/com/squareup/javapoet/TypesEclipseTest.java:50", "has": "TypesEclipseTest extends AbstractTypesTest"}]` |  |  |  |  |  |
| Maven build | altro |  | JavaPoet |  | Maven project definition and Checkstyle ruleset configuring Java 1.8 compilation with Error Prone, JUnit testing, style enforcement in verify, and JAR manifest packaging. | pom.xml, checkstyle.xml | `[{"at": "pom.xml:99", "has": "<compilerId>javac-with-errorprone</compilerId>"}, {"at": "pom.xml:131", "has": "<configLocation>checkstyle.xml</configLocation>"}]` |  |  |  |  |  |
| Repository automation | altro |  | JavaPoet |  | GitHub Actions CI/snapshot-deploy workflow, Maven snapshot settings, and Renovate dependency update configuration. | .github/workflows, renovate.json | `[{"at": ".github/workflows/build.yml:1", "has": "name: build"}, {"at": "renovate.json:2", "has": "renovate-schema.json"}]` |  |  |  |  |  |
| Declaration specs | funzionalità |  | Code generation library |  | Immutable models and fluent builders for Java classes, interfaces, enums, annotations, methods, constructors, fields, parameters, and compiler element overrides. | src/main/java/com/squareup/javapoet/TypeSpec.java, src/main/java/com/squareup/javapoet/MethodSpec.java, src/main/java/com/squareup/javapoet/FieldSpec.java, src/main/java/com/squareup/javapoet/ParameterSpec.java, src/main/java/com/squareup/javapoet/AnnotationSpec.java | `[{"at": "src/main/java/com/squareup/javapoet/TypeSpec.java:48", "has": "public final class TypeSpec"}, {"at": "src/main/java/com/squareup/javapoet/MethodSpec.java:43", "has": "public final class MethodSpec"}]` |  |  |  |  |  |
| Type name model | funzionalità |  | Code generation library |  | Immutable identifiers for Java primitive, class, nested, array, parameterized, type variable, and wildcard types, convertible from java.lang.reflect.Type and javax.lang.model.type.TypeMirror. | src/main/java/com/squareup/javapoet/TypeName.java, src/main/java/com/squareup/javapoet/ClassName.java, src/main/java/com/squareup/javapoet/ArrayTypeName.java, src/main/java/com/squareup/javapoet/ParameterizedTypeName.java, src/main/java/com/squareup/javapoet/TypeVariableName.java, src/main/java/com/squareup/javapoet/WildcardTypeName.java | `[{"at": "src/main/java/com/squareup/javapoet/TypeName.java:68", "has": "public class TypeName"}, {"at": "src/main/java/com/squareup/javapoet/ClassName.java:33", "has": "public final class ClassName"}]` |  |  |  |  |  |
| Code blocks and naming | funzionalità |  | Code generation library |  | Format-string code fragment builder supporting relative, positional, and named placeholders ($L, $N, $S, $T, control flow, wrapping) plus collision-free Java identifier allocation. | src/main/java/com/squareup/javapoet/CodeBlock.java, src/main/java/com/squareup/javapoet/NameAllocator.java | `[{"at": "src/main/java/com/squareup/javapoet/CodeBlock.java:65", "has": "public final class CodeBlock"}, {"at": "src/main/java/com/squareup/javapoet/NameAllocator.java:81", "has": "public final class NameAllocator"}]` |  |  |  |  |  |
| Java file writer | funzionalità |  | Code generation library |  | Top-level .java compilation unit builder orchestrating two-pass import collection and source emission to an Appendable, Path, File, annotation processor Filer, or in-memory JavaFileObject. | src/main/java/com/squareup/javapoet/JavaFile.java | `[{"at": "src/main/java/com/squareup/javapoet/JavaFile.java:87", "has": "public void writeTo(Appendable out)"}, {"at": "src/main/java/com/squareup/javapoet/JavaFile.java:164", "has": "public void writeTo(Filer filer)"}]` |  |  |  |  |  |
| Code formatter and import resolver | funzionalità |  | Code generation library |  | Package-private emission engine that resolves type imports and static imports, manages indentation and Javadoc/comment prefixes, escapes Java string/char literals, and soft-wraps lines at 100 columns. | src/main/java/com/squareup/javapoet/CodeWriter.java, src/main/java/com/squareup/javapoet/LineWrapper.java, src/main/java/com/squareup/javapoet/Util.java | `[{"at": "src/main/java/com/squareup/javapoet/CodeWriter.java:44", "has": "final class CodeWriter"}, {"at": "src/main/java/com/squareup/javapoet/LineWrapper.java:26", "has": "final class LineWrapper"}]` |  |  |  |  |  |
| CI build and snapshot deploy workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflow that verifies and packages JavaPoet on Zulu JDK 8 for every push and pull request and deploys snapshots to Sonatype Nexus on pushes to master. | .github/workflows/build.yml, .github/workflows/settings.xml | `[{"at": ".github/workflows/build.yml:16", "has": "mvn --no-transfer-progress verify source:jar javadoc:jar"}, {"at": ".github/workflows/settings.xml:4", "has": "<id>sonatype-nexus-snapshots</id>"}]` |  |  |  |  |  |
| Dependency update settings | altro |  | Repository automation |  | Renovate configuration extending config:base for automated dependency update pull requests. | renovate.json | `[{"at": "renovate.json:4", "has": "\"config:base\""}]` |  |  |  |  |  |
| Developer | attore | external |  |  | The contributor or maintainer who builds, verifies, submits pull requests, and publishes releases of JavaPoet. |  | `[{"at": ".github/CONTRIBUTING.md:9", "has": "mvn clean verify"}, {"at": "RELEASING.md:7", "has": "`mvn-release`"}]` | .github/CONTRIBUTING.md:9, RELEASING.md:4 |  |  |  |  |
| Caller application | applicazione | external |  |  | External Java application, build tool, or javac annotation processor that constructs JavaPoet specs and consumes emitted source code. |  | `[{"at": "README.md:71", "has": "JavaFile javaFile = JavaFile.builder("}, {"at": "src/main/java/com/squareup/javapoet/JavaFile.java:164", "has": "public void writeTo(Filer filer)"}]` | README.md:59, src/main/java/com/squareup/javapoet/JavaFile.java:105, src/main/java/com/squareup/javapoet/JavaFile.java:164 | piattaforma di integrazione | host JVM program or annotation processor calling JavaPoet | in-process Java API calls and javax.annotation.processing.Filer |  |
| Generated source files | filesystem | external |  |  | Caller-supplied output directory on disk where JavaFile creates package subdirectories and writes generated .java source files. |  | `[{"at": "src/main/java/com/squareup/javapoet/JavaFile.java:138", "has": "Files.createDirectories(outputDirectory)"}, {"at": "src/main/java/com/squareup/javapoet/JavaFile.java:142", "has": "Files.newOutputStream(outputPath)"}]` | src/main/java/com/squareup/javapoet/JavaFile.java:138, src/main/java/com/squareup/javapoet/JavaFile.java:142 |  |  |  |  |
| GitHub | servizio o API | external |  |  | Hosts square/javapoet source code, SCM tags created during releases, issues, and events triggering CI and Renovate. |  | `[{"at": "pom.xml:31", "has": "scm:git:git://github.com/square/javapoet.git"}, {"at": ".github/workflows/build.yml:19", "has": "github.repository == 'square/javapoet'"}]` | pom.xml:18, pom.xml:30, pom.xml:37, .github/workflows/build.yml:19 | provider | source repository, pull requests, release tags, and issue tracker | Git SCM push, pull requests, and repository events | github |
| Github Actions | servizio o API | external |  |  | Runs the ubuntu-latest build job with Azul Zulu JDK 8 on pushes and pull requests. |  | `[{"at": ".github/workflows/build.yml:7", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/build.yml:3, .github/workflows/build.yml:7 | provider | CI build and snapshot deployment runner | workflow YAML executed on push and pull_request events | github.actions |
| Maven Central | servizio o API | external |  |  | Supplies org.sonatype.oss:oss-parent:7, test dependencies, and Maven build plugins, and distributes released com.squareup:javapoet JARs. |  | `[{"at": "pom.xml:8", "has": "<artifactId>oss-parent</artifactId>"}, {"at": "README.md:968", "has": "search.maven.org"}]` | pom.xml:7, pom.xml:54, pom.xml:95, README.md:968 | provider | public Maven artifact, parent POM, and plugin repository | Maven dependency resolution at build time and release distribution |  |
| Sonatype Nexus | servizio o API | external |  |  | Receives CI snapshot deployments (sonatype-nexus-snapshots) and manual signed releases (sonatype-nexus-staging) promoted to Maven Central. |  | `[{"at": ".github/workflows/settings.xml:4", "has": "<id>sonatype-nexus-snapshots</id>"}, {"at": "RELEASING.md:31", "has": "<id>sonatype-nexus-staging</id>"}]` | pom.xml:7, .github/workflows/build.yml:18, .github/workflows/settings.xml:4, RELEASING.md:12 | provider | Maven snapshot and release staging repository | Maven deploy and release plugin uploads with Nexus credentials | sonatype |
| Renovate | servizio o API | external |  |  | Reads renovate.json and pom.xml to open dependency update pull requests on GitHub. |  | `[{"at": "renovate.json:2", "has": "docs.renovatebot.com"}]` | renovate.json | provider | automated dependency update bot | repository configuration file read by the bot | renovate |

## 4. Flows

### Java source file generation to disk

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Caller application, Type name model, Code blocks and naming, Declaration specs, Java file writer, Code formatter and import resolver, Generated source files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Declaration specs | TypeSpec, MethodSpec, FieldSpec, ParameterSpec, and AnnotationSpec builders |
| comando | Java file writer | JavaFile.writeTo(Path\|File), writeToPath(Path[, Charset]), or writeToFile(File) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Generated source files | package directories created and <TypeName>.java written in UTF-8 or the requested charset |
| returned value | Java file writer | written Path or File returned by writeToPath / writeToFile |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Caller application | Type name model | class, primitive, array, generic, and wildcard type references | chiama | src/main/java/com/squareup/javapoet/ClassName.java:218 | public static ClassName get(String packageName |
| 2 | Caller application | Code blocks and naming | format strings, placeholder arguments, control flow, and identifier allocations | chiama | src/main/java/com/squareup/javapoet/CodeBlock.java:238 | public Builder add(String format, Object... args) |
| 3 | Caller application | Declaration specs | type, field, method, parameter, and annotation builder configurations | chiama | src/main/java/com/squareup/javapoet/TypeSpec.java:127 | public static Builder classBuilder(String name) |
| 4 | Declaration specs | Type name model | converted superclass, superinterface, field, parameter, and return TypeName references | usa | src/main/java/com/squareup/javapoet/TypeSpec.java:504 | superclass(TypeName.get(superclass)) |
| 5 | Declaration specs | Code blocks and naming | method statements, field initializers, and Javadoc fragments | usa | src/main/java/com/squareup/javapoet/MethodSpec.java:525 | code.addStatement(format, args) |
| 6 | Caller application | Java file writer | package name, top-level TypeSpec, and target output directory | chiama | src/main/java/com/squareup/javapoet/JavaFile.java:130 | public Path writeToPath(Path directory, Charset charset) |
| 7 | Java file writer | Code formatter and import resolver | two-pass emission: pass 1 collects importable types, pass 2 writes formatted Java source | chiama | src/main/java/com/squareup/javapoet/JavaFile.java:89 | CodeWriter importsCollector = new CodeWriter( |
| 8 | Java file writer | Declaration specs | top-level TypeSpec emission request with active CodeWriter | chiama | src/main/java/com/squareup/javapoet/JavaFile.java:217 | typeSpec.emit(codeWriter, null, Collections.emptySet()) |
| 9 | Declaration specs | Code formatter and import resolver | Javadoc, annotations, modifiers, signatures, and nested member emissions | chiama | src/main/java/com/squareup/javapoet/TypeSpec.java:216 | codeWriter.emitJavadoc(javadoc) |
| 10 | Code formatter and import resolver | Declaration specs | embedded TypeSpec or AnnotationSpec literals passed via $L | chiama | src/main/java/com/squareup/javapoet/CodeWriter.java:359 | typeSpec.emit(this, null, Collections.emptySet()) |
| 11 | Code blocks and naming | Code formatter and import resolver | format parts and arguments expanded during emission | legge | src/main/java/com/squareup/javapoet/CodeWriter.java:235 | codeBlock.formatParts.listIterator() |
| 12 | Code formatter and import resolver | Type name model | type references emitted for $T placeholders | chiama | src/main/java/com/squareup/javapoet/CodeWriter.java:268 | typeName.emit(this) |
| 13 | Type name model | Code formatter and import resolver | import-aware simple or qualified class name resolution | chiama | src/main/java/com/squareup/javapoet/ClassName.java:265 | out.lookupName(className) |
| 14 | Code formatter and import resolver | Java file writer | suggested imports collected during pass 1 | legge | src/main/java/com/squareup/javapoet/JavaFile.java:96 | importsCollector.suggestedImports() |
| 15 | Java file writer | Generated source files | package subdirectories and encoded .java source file | scrive | src/main/java/com/squareup/javapoet/JavaFile.java:142 | Files.newOutputStream(outputPath) |

### Annotation processor source generation via Filer

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Caller application, Type name model, Declaration specs, Java file writer, Code formatter and import resolver |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Java file writer | JavaFile.writeTo(Filer) invoked during javac annotation processing |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Caller application | JavaFileObject created and written through the compiler Filer, or deleted on emission error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Caller application | Type name model | javax.lang.model TypeMirror and TypeElement adapted into TypeName and ClassName | chiama | src/main/java/com/squareup/javapoet/TypeName.java:251 | public static TypeName get(TypeMirror mirror) |
| 2 | Caller application | Declaration specs | ExecutableElement, VariableElement, AnnotationMirror, and originating elements | chiama | src/main/java/com/squareup/javapoet/MethodSpec.java:257 | public static Builder overriding( |
| 3 | Declaration specs | Type name model | resolved method return, parameter, exception, and annotation types from compiler mirrors | chiama | src/main/java/com/squareup/javapoet/MethodSpec.java:265 | TypeName.get(resolvedReturnType) |
| 4 | Caller application | Java file writer | JavaFile with originating elements and compiler Filer target | chiama | src/main/java/com/squareup/javapoet/JavaFile.java:164 | public void writeTo(Filer filer) |
| 5 | Java file writer | Code formatter and import resolver | two-pass import resolution and formatted emission into the Filer writer | chiama | src/main/java/com/squareup/javapoet/JavaFile.java:172 | writeTo(writer) |
| 6 | Java file writer | Declaration specs | top-level TypeSpec emission | chiama | src/main/java/com/squareup/javapoet/JavaFile.java:217 | typeSpec.emit(codeWriter |
| 7 | Declaration specs | Code formatter and import resolver | formatted declarations and member emissions | chiama | src/main/java/com/squareup/javapoet/TypeSpec.java:216 | codeWriter.emitJavadoc(javadoc) |
| 8 | Type name model | Code formatter and import resolver | import-aware simple or qualified class name lookup | chiama | src/main/java/com/squareup/javapoet/ClassName.java:265 | out.lookupName(className) |
| 9 | Code formatter and import resolver | Java file writer | suggested imports collected during pass 1 | legge | src/main/java/com/squareup/javapoet/JavaFile.java:96 | importsCollector.suggestedImports() |
| 10 | Java file writer | Caller application | generated Java source file created via Filer.createSourceFile with originating elements | scrive | src/main/java/com/squareup/javapoet/JavaFile.java:169 | filer.createSourceFile(fileName |

### In-memory Java source emission

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Caller application, Java file writer, Code formatter and import resolver, Declaration specs |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Java file writer | JavaFile.writeTo(Appendable), JavaFile.toString(), or JavaFile.toJavaFileObject() |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Caller application | emitted Java source written to caller Appendable or exposed as in-memory JavaFileObject |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Caller application | Java file writer | request to stream to an Appendable, format as String, or wrap as JavaFileObject | chiama | src/main/java/com/squareup/javapoet/JavaFile.java:243 | public JavaFileObject toJavaFileObject() |
| 2 | Java file writer | Code formatter and import resolver | two-pass import collection and 100-column soft-wrapped source emission | chiama | src/main/java/com/squareup/javapoet/JavaFile.java:99 | CodeWriter codeWriter |
| 3 | Java file writer | Declaration specs | top-level TypeSpec emission | chiama | src/main/java/com/squareup/javapoet/JavaFile.java:217 | typeSpec.emit(codeWriter |
| 4 | Declaration specs | Code formatter and import resolver | formatted type and member declarations | chiama | src/main/java/com/squareup/javapoet/TypeSpec.java:222 | codeWriter.emit("$L $L" |
| 5 | Code formatter and import resolver | Java file writer | suggested imports collected during pass 1 | legge | src/main/java/com/squareup/javapoet/JavaFile.java:96 | importsCollector.suggestedImports() |
| 6 | Java file writer | Caller application | formatted Java source text or SimpleJavaFileObject with UTF-8 InputStream | trasferisce | src/main/java/com/squareup/javapoet/JavaFile.java:248 | new SimpleJavaFileObject(uri, Kind.SOURCE) |

### Local Maven verification and checkstyle

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Maven build, Maven Central, Code generation library, Test suite |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maven build | mvn clean verify |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Maven build | compiled classes, packaged JAR with Automatic-Module-Name, JUnit test results, and Checkstyle verdict |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Maven build | mvn clean verify command | attiva | .github/CONTRIBUTING.md:9 | mvn clean verify |
| 2 | Maven build | Maven Central | parent oss-parent:7, test dependencies, Error Prone compiler, and Checkstyle plugins | usa | pom.xml:8 | <artifactId>oss-parent</artifactId> |
| 3 | Maven build | Code generation library | Java 1.8 compilation with javac-with-errorprone and JAR packaging | attiva | pom.xml:99 | <compilerId>javac-with-errorprone</compilerId> |
| 4 | Maven build | Test suite | JUnit 4 test run via Maven Surefire | attiva | pom.xml:68 | <artifactId>junit</artifactId> |
| 5 | Test suite | Code generation library | unit, javac/ECJ compiler-integration, and in-memory/temp-directory file tests | chiama | src/test/java/com/squareup/javapoet/FileWritingTest.java:81 | JavaFile.builder("", type).build().writeTo(fsRoot) |
| 6 | Code generation library | Maven build | Java source files checked against checkstyle.xml during the verify phase | legge | pom.xml:131 | <configLocation>checkstyle.xml</configLocation> |

### Continuous integration verification and snapshot deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, GitHub, Github Actions, CI build and snapshot deploy workflow, Maven build, Maven Central, Code generation library, Test suite, Sonatype Nexus |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | CI build and snapshot deploy workflow | push or pull_request on GitHub |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | CI build and snapshot deploy workflow | pass or fail status of verify, source:jar, and javadoc:jar |
| state change | Sonatype Nexus | new SNAPSHOT artifact published to sonatype-nexus-snapshots on pushes to square/javapoet master |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub | Git push or pull request | trasferisce | .github/workflows/build.yml:3 | on: [push, pull_request] |
| 2 | GitHub | Github Actions | push or pull_request repository event | attiva | .github/workflows/build.yml:3 | on: [push, pull_request] |
| 3 | Github Actions | CI build and snapshot deploy workflow | build job on ubuntu-latest with Azul Zulu JDK 8 | attiva | .github/workflows/build.yml:13 | distribution: 'zulu' |
| 4 | CI build and snapshot deploy workflow | Maven build | mvn --no-transfer-progress verify source:jar javadoc:jar | attiva | .github/workflows/build.yml:16 | mvn --no-transfer-progress verify source:jar javadoc:jar |
| 5 | Maven build | Maven Central | parent POM, test dependencies, and build plugins | usa | pom.xml:96 | maven-compiler-plugin |
| 6 | Maven build | Code generation library | Error Prone compilation, Checkstyle verification, and main/source/Javadoc JAR packaging | attiva | pom.xml:151 | com.squareup.javapoet |
| 7 | Maven build | Test suite | JUnit 4 test execution during verify | attiva | pom.xml:68 | <artifactId>junit</artifactId> |
| 8 | Test suite | Code generation library | automated verification of specs, types, code formatting, and file I/O | chiama | src/test/java/com/squareup/javapoet/JavaFileTest.java:64 | JavaFile.builder("com.example.helloworld", hello) |
| 9 | CI build and snapshot deploy workflow | Sonatype Nexus | snapshot artifact upload on pushes to master using .github/workflows/settings.xml | trasferisce | .github/workflows/build.yml:18 | mvn --no-transfer-progress deploy |

### Maven Central release publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Maven build, Code generation library, GitHub, Sonatype Nexus, Maven Central |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maven build | mvn-release shell alias documented in RELEASING.md |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | release tag javapoet-X.Y.Z and bumped SNAPSHOT pom.xml pushed |
| state change | Maven Central | new release of com.squareup:javapoet published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Maven build | mvn-release alias (verify, release:prepare, release:perform) with GPG signing | attiva | RELEASING.md:42 | mvn release:prepare release:perform |
| 2 | Maven build | Code generation library | verified JAR, sources JAR, and Javadoc JAR built for the release version | attiva | RELEASING.md:42 | mvn clean source:jar javadoc:jar verify |
| 3 | Maven build | GitHub | release version commits and SCM tag javapoet-X.Y.Z | scrive | pom.xml:31 | scm:git:git://github.com/square/javapoet.git |
| 4 | Maven build | Sonatype Nexus | signed release artifacts uploaded to sonatype-nexus-staging | trasferisce | RELEASING.md:31 | sonatype-nexus-staging |
| 5 | Developer | Sonatype Nexus | manual promotion of the staged release repository | attiva | RELEASING.md:12 | Visit Sonatype Nexus and promote the artifact |
| 6 | Sonatype Nexus | Maven Central | promoted com.squareup:javapoet release artifacts | trasferisce | README.md:968 | search.maven.org |

### Automated dependency updates

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Dependency update settings, Maven build, Renovate, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Renovate | periodic Renovate scan configured by renovate.json |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | GitHub | pull requests proposing updated Maven dependency and plugin versions |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependency update settings | Renovate | config:base ruleset | legge | renovate.json:4 | "config:base" |
| 2 | Maven build | Renovate | declared Maven parent, plugin, and test dependency versions | legge | pom.xml:53 | <dependencies> |
| 3 | Renovate | GitHub | dependency update pull requests | scrive | renovate.json:2 | renovate-schema.json |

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
| maven-module | . | pom.xml |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | build | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| com.squareup:javapoet | library | . | maven | pom.xml |  | java, xml, yaml | `[{"tool": "java", "version": "1.8", "declared_in": "pom.xml:23"}, {"tool": "java", "version": "8 (zulu)", "declared_in": ".github/workflows/build.yml:14"}]` | java, maven, javax.lang.model, javax.annotation.processing, javax.tools, junit, truth, compile-testing, jimfs, mockito, eclipse-ecj, guava, jsr305, error-prone, checkstyle, maven-compiler-plugin, maven-checkstyle-plugin, maven-jar-plugin, maven-source-plugin, maven-javadoc-plugin, oss-parent, github-actions, renovate | `{"command": "mvn --no-transfer-progress verify source:jar javadoc:jar", "declared_in": ".github/workflows/build.yml:16"}` | `{"command": "mvn --no-transfer-progress verify source:jar javadoc:jar", "declared_in": ".github/workflows/build.yml:16", "runner": "junit", "source": "ci"}` | no | JavaPoet: a Java library with an API for generating .java source files. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | servizio o API | .github/workflows/build.yml:1 | github.actions | .github/workflows/build.yml |
| Sonatype Nexus | servizio o API | pom.xml:7, .github/workflows/settings.xml:4, RELEASING.md:12 | sonatype | .github/workflows/build.yml:18, .github/workflows/settings.xml:4, RELEASING.md:31 |
| Maven Central | servizio o API | pom.xml:7, pom.xml:54, pom.xml:95 |  | pom.xml, .github/workflows/build.yml:16 |
|  | servizio o API | renovate.json:1 | renovate | renovate.json |
|  | servizio o API | pom.xml:18, pom.xml:30, pom.xml:37 | github | .github/workflows/build.yml:3, .github/workflows/build.yml:19 |

## 9. Entry points

### public_api

| module | what | symbol | at |
| --- | --- | --- | --- |
| com.squareup:javapoet | Top-level .java compilation unit builder and emitter (writeTo Appendable/Path/File/Filer, writeToPath, writeToFile, toJavaFileObject) | src/main/java/com/squareup/javapoet/JavaFile.java::JavaFile | src/main/java/com/squareup/javapoet/JavaFile.java:46 |
| com.squareup:javapoet | Class, interface, enum, annotation, and anonymous class declaration model | src/main/java/com/squareup/javapoet/TypeSpec.java::TypeSpec | src/main/java/com/squareup/javapoet/TypeSpec.java:48 |
| com.squareup:javapoet | Method and constructor declaration model, including overriding(ExecutableElement) | src/main/java/com/squareup/javapoet/MethodSpec.java::MethodSpec | src/main/java/com/squareup/javapoet/MethodSpec.java:43 |
| com.squareup:javapoet | Field declaration model with modifiers, annotations, Javadoc, and initializer | src/main/java/com/squareup/javapoet/FieldSpec.java::FieldSpec | src/main/java/com/squareup/javapoet/FieldSpec.java:32 |
| com.squareup:javapoet | Method and constructor parameter model, convertible from VariableElement | src/main/java/com/squareup/javapoet/ParameterSpec.java::ParameterSpec | src/main/java/com/squareup/javapoet/ParameterSpec.java:34 |
| com.squareup:javapoet | Annotation declaration model, convertible from reflection Annotation or AnnotationMirror | src/main/java/com/squareup/javapoet/AnnotationSpec.java::AnnotationSpec | src/main/java/com/squareup/javapoet/AnnotationSpec.java:44 |
| com.squareup:javapoet | Format-string code fragment model ($L, $N, $S, $T, control flow, joining collectors) | src/main/java/com/squareup/javapoet/CodeBlock.java::CodeBlock | src/main/java/com/squareup/javapoet/CodeBlock.java:65 |
| com.squareup:javapoet | Collision-free Java identifier allocator with cloneable scopes | src/main/java/com/squareup/javapoet/NameAllocator.java::NameAllocator | src/main/java/com/squareup/javapoet/NameAllocator.java:81 |
| com.squareup:javapoet | Base Java type identifier (primitives, void, boxing/unboxing, reflection Type and TypeMirror adapters) | src/main/java/com/squareup/javapoet/TypeName.java::TypeName | src/main/java/com/squareup/javapoet/TypeName.java:68 |
| com.squareup:javapoet | Qualified top-level and nested class name identifier | src/main/java/com/squareup/javapoet/ClassName.java::ClassName | src/main/java/com/squareup/javapoet/ClassName.java:33 |
| com.squareup:javapoet | Java array and varargs type identifier | src/main/java/com/squareup/javapoet/ArrayTypeName.java::ArrayTypeName | src/main/java/com/squareup/javapoet/ArrayTypeName.java:30 |
| com.squareup:javapoet | Generic parameterized type identifier | src/main/java/com/squareup/javapoet/ParameterizedTypeName.java::ParameterizedTypeName | src/main/java/com/squareup/javapoet/ParameterizedTypeName.java:31 |
| com.squareup:javapoet | Bounded generic type variable identifier | src/main/java/com/squareup/javapoet/TypeVariableName.java::TypeVariableName | src/main/java/com/squareup/javapoet/TypeVariableName.java:34 |
| com.squareup:javapoet | Upper- and lower-bounded wildcard type identifier | src/main/java/com/squareup/javapoet/WildcardTypeName.java::WildcardTypeName | src/main/java/com/squareup/javapoet/WildcardTypeName.java:31 |

### test

| kind | module | at | symbol | runner | tests | ignored |
| --- | --- | --- | --- | --- | --- | --- |
|  | com.squareup:javapoet | src/test/java/ClassNameNoPackageTest.java:26 | src/test/java/ClassNameNoPackageTest.java::ClassNameNoPackageTest | junit | 1 |  |
| abstract base inherited by TypesTest and TypesEclipseTest | com.squareup:javapoet | src/test/java/com/squareup/javapoet/AbstractTypesTest.java:52 | src/test/java/com/squareup/javapoet/AbstractTypesTest.java::AbstractTypesTest | junit | 20 |  |
|  | com.squareup:javapoet | src/test/java/com/squareup/javapoet/AnnotatedTypeNameTest.java:30 | src/test/java/com/squareup/javapoet/AnnotatedTypeNameTest.java::AnnotatedTypeNameTest | junit | 22 |  |
|  | com.squareup:javapoet | src/test/java/com/squareup/javapoet/AnnotationSpecTest.java:32 | src/test/java/com/squareup/javapoet/AnnotationSpecTest.java::AnnotationSpecTest | junit | 11 |  |
|  | com.squareup:javapoet | src/test/java/com/squareup/javapoet/ClassNameTest.java:34 | src/test/java/com/squareup/javapoet/ClassNameTest.java::ClassNameTest | junit | 13 |  |
|  | com.squareup:javapoet | src/test/java/com/squareup/javapoet/CodeBlockTest.java:29 | src/test/java/com/squareup/javapoet/CodeBlockTest.java::CodeBlockTest | junit | 36 |  |
|  | com.squareup:javapoet | src/test/java/com/squareup/javapoet/CodeWriterTest.java:9 | src/test/java/com/squareup/javapoet/CodeWriterTest.java::CodeWriterTest | junit | 1 |  |
|  | com.squareup:javapoet | src/test/java/com/squareup/javapoet/FieldSpecTest.java:25 | src/test/java/com/squareup/javapoet/FieldSpecTest.java::FieldSpecTest | junit | 4 |  |
|  | com.squareup:javapoet | src/test/java/com/squareup/javapoet/FileReadingTest.java:43 | src/test/java/com/squareup/javapoet/FileReadingTest.java::FileReadingTest | junit | 5 |  |
|  | com.squareup:javapoet | src/test/java/com/squareup/javapoet/FileWritingTest.java:40 | src/test/java/com/squareup/javapoet/FileWritingTest.java::FileWritingTest | junit | 12 |  |
|  | com.squareup:javapoet | src/test/java/com/squareup/javapoet/JavaFileTest.java:38 | src/test/java/com/squareup/javapoet/JavaFileTest.java::JavaFileTest | junit | 41 | 1 |
|  | com.squareup:javapoet | src/test/java/com/squareup/javapoet/LineWrapperTest.java:25 | src/test/java/com/squareup/javapoet/LineWrapperTest.java::LineWrapperTest | junit | 16 |  |
|  | com.squareup:javapoet | src/test/java/com/squareup/javapoet/MethodSpecTest.java:51 | src/test/java/com/squareup/javapoet/MethodSpecTest.java::MethodSpecTest | junit | 28 |  |
|  | com.squareup:javapoet | src/test/java/com/squareup/javapoet/NameAllocatorTest.java:24 | src/test/java/com/squareup/javapoet/NameAllocatorTest.java::NameAllocatorTest | junit | 11 |  |
|  | com.squareup:javapoet | src/test/java/com/squareup/javapoet/ParameterSpecTest.java:37 | src/test/java/com/squareup/javapoet/ParameterSpecTest.java::ParameterSpecTest | junit | 10 |  |
|  | com.squareup:javapoet | src/test/java/com/squareup/javapoet/TypeNameTest.java:32 | src/test/java/com/squareup/javapoet/TypeNameTest.java::TypeNameTest | junit | 14 |  |
| runs AbstractTypesTest against EclipseCompiler (ECJ) | com.squareup:javapoet | src/test/java/com/squareup/javapoet/TypesEclipseTest.java:50 | src/test/java/com/squareup/javapoet/TypesEclipseTest.java::TypesEclipseTest | junit | 20 |  |
|  | com.squareup:javapoet | src/test/java/com/squareup/javapoet/TypeSpecTest.java:50 | src/test/java/com/squareup/javapoet/TypeSpecTest.java::TypeSpecTest | junit | 122 |  |
| runs AbstractTypesTest against javac via compile-testing CompilationRule | com.squareup:javapoet | src/test/java/com/squareup/javapoet/TypesTest.java:28 | src/test/java/com/squareup/javapoet/TypesTest.java::TypesTest | junit | 20 |  |
|  | com.squareup:javapoet | src/test/java/com/squareup/javapoet/UtilTest.java:22 | src/test/java/com/squareup/javapoet/UtilTest.java::UtilTest | junit | 2 |  |

### workflow

| module | what | at |
| --- | --- | --- |
| com.squareup:javapoet | GitHub Actions build workflow on push and pull_request (verify, source:jar, javadoc:jar, and master snapshot deploy) | .github/workflows/build.yml:3 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| Maven Central | resolves parent POM org.sonatype.oss:oss-parent:7 | pom.xml:6 |
| Maven Central | resolves test-scope dependencies (truth, compile-testing, junit, jimfs, mockito-core, ecj) | pom.xml:53 |
| Maven Central | resolves build plugins and plugin dependencies (maven-compiler-plugin, plexus-compiler-javac-errorprone, error_prone_core, maven-checkstyle-plugin, checkstyle, maven-jar-plugin) | pom.xml:93 |
| github | checks out repository via actions/checkout@v4 | .github/workflows/build.yml:9 |
| Maven Central | resolves Maven plugins and dependencies during CI verify, source:jar, and javadoc:jar | .github/workflows/build.yml:16 |
| sonatype | deploys snapshot artifacts to sonatype-nexus-snapshots on pushes to square/javapoet master | .github/workflows/build.yml:18 |
| sonatype | uploads signed release artifacts to sonatype-nexus-staging via mvn release:prepare release:perform | RELEASING.md:42 |
| github | pushes release commits and SCM tags via mvn release:prepare | RELEASING.md:42 |
| renovate | configures Renovate dependency update bot with config:base | renovate.json:2 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| filesystem/generated-java-source | caller-supplied output directory receiving package subdirectories and generated .java source files | src/main/java/com/squareup/javapoet/JavaFile.java:130, src/main/java/com/squareup/javapoet/JavaFile.java:138, src/main/java/com/squareup/javapoet/JavaFile.java:142 | filesystem | src/main/java/com/squareup/javapoet/JavaFile.java::JavaFile.writeToPath, src/main/java/com/squareup/javapoet/JavaFile.java::JavaFile.writeTo, src/main/java/com/squareup/javapoet/JavaFile.java::JavaFile.writeToFile |  |
| filer/generated-java-source | javax.annotation.processing.Filer source output (deletes created JavaFileObject on write error) | src/main/java/com/squareup/javapoet/JavaFile.java:164, src/main/java/com/squareup/javapoet/JavaFile.java:169 | filesystem | src/main/java/com/squareup/javapoet/JavaFile.java::JavaFile.writeTo |  |

## 13. Configuration

| kind | declared_in | key | reads | note | value |
| --- | --- | --- | --- | --- | --- |
| environment variable for CI Maven snapshot deployment | .github/workflows/settings.xml:5 | SONATYPE_DEPLOY_USERNAME | .github/workflows/settings.xml:5 | Referenced in .github/workflows/settings.xml for sonatype-nexus-snapshots; .github/workflows/build.yml defines no env block binding it. |  |
| secret environment variable for CI Maven snapshot deployment | .github/workflows/settings.xml:6 | SONATYPE_DEPLOY_PASSWORD | .github/workflows/settings.xml:6 | Referenced via ${env.SONATYPE_DEPLOY_PASSWORD} for sonatype-nexus-snapshots; .github/workflows/build.yml defines no env block binding it. |  |
| Maven build property | pom.xml:21 | project.build.sourceEncoding |  |  | UTF-8 |
| Maven build property | pom.xml:23 | java.version | pom.xml:101, pom.xml:102 |  | 1.8 |
| Maven dependency version property | pom.xml:24 | junit.version | pom.xml:69 |  | 4.13.2 |
| Maven dependency version property | pom.xml:25 | truth.version | pom.xml:57 |  | 1.4.4 |
| Maven dependency version property | pom.xml:26 | compile-testing.version | pom.xml:63 |  | 0.21.0 |
| Maven compiler plugin setting | pom.xml:99 | compilerId | pom.xml:99 | Configured with forceJavacCompilerUse=true (pom.xml:100), plexus-compiler-javac-errorprone 2.8.2, and error_prone_core 2.3.1. | javac-with-errorprone |
| Checkstyle configuration file | pom.xml:131, checkstyle.xml:1 | checkstyle.xml | pom.xml:131 |  |  |
| JAR manifest entry | pom.xml:151 | Automatic-Module-Name |  |  | com.squareup.javapoet |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | runner | scope | needs | note | in_daodan | from_docs | configured_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | com.squareup:javapoet | . | mvn, --no-transfer-progress, verify, source:jar, javadoc:jar | ci | dichiarato | .github/workflows/build.yml:16 | mvn --no-transfer-progress verify source:jar javadoc:jar | Compiles JavaPoet, runs the full JUnit 4 test suite and Checkstyle check in verify, and builds the sources and Javadoc JARs. | junit | unit | `{"tools": [{"name": "java", "at": ".github/workflows/build.yml:14"}, {"name": "maven", "at": ".github/workflows/build.yml:16"}], "files": [{"name": "pom.xml", "at": "pom.xml:1"}, {"name": "checkstyle.xml", "at": "pom.xml:131"}]}` | CI runs on Zulu JDK 8 (.github/workflows/build.yml:13-14); JDK 8 is required because Error Prone 2.3.1 (pom.xml:113) fails on newer JDKs. Maven resolves parent oss-parent:7, plugins, and test dependencies automatically from Maven Central. | not measured |  |  |
| tests | com.squareup:javapoet | . | mvn, clean, verify | project | dichiarato | .github/CONTRIBUTING.md:9 | mvn clean verify | Cleans target output, compiles with Error Prone, runs the JUnit 4 test suite, packages the JAR, and runs Checkstyle verification. | junit | unit | `{"tools": [{"name": "java", "at": "pom.xml:23"}, {"name": "maven", "at": "pom.xml:3"}], "files": [{"name": "pom.xml", "at": "pom.xml:1"}, {"name": "checkstyle.xml", "at": "pom.xml:131"}]}` | Requires JDK 8 because Error Prone 2.3.1 (pom.xml:113) fails on newer JDKs; Checkstyle is bound to the verify phase in pom.xml:136-139. | not measured | yes | pom.xml:136 |
| builds | com.squareup:javapoet | . | mvn, --no-transfer-progress, verify, source:jar, javadoc:jar | ci | dichiarato | .github/workflows/build.yml:16 | mvn --no-transfer-progress verify source:jar javadoc:jar | Compiles Java 1.8 bytecode with Error Prone, verifies tests and Checkstyle, and builds the main JAR, sources JAR, and Javadoc JAR. |  |  | `{"tools": [{"name": "java", "at": ".github/workflows/build.yml:14"}, {"name": "maven", "at": ".github/workflows/build.yml:16"}], "files": [{"name": "pom.xml", "at": "pom.xml:1"}, {"name": "checkstyle.xml", "at": "pom.xml:131"}]}` | CI runs on Zulu JDK 8 (.github/workflows/build.yml:13-14); JDK 8 is required by Error Prone 2.3.1 (pom.xml:113). Maven downloads parent POM, plugins, and test dependencies automatically from Maven Central. | not measured |  |  |
| builds | com.squareup:javapoet | . | mvn, clean, verify | project | dichiarato | .github/CONTRIBUTING.md:9 | mvn clean verify | Cleans target output, compiles Java 1.8 bytecode with Error Prone, runs tests, packages the JAR with Automatic-Module-Name, and runs Checkstyle. |  |  | `{"tools": [{"name": "java", "at": "pom.xml:23"}, {"name": "maven", "at": "pom.xml:3"}], "files": [{"name": "pom.xml", "at": "pom.xml:1"}, {"name": "checkstyle.xml", "at": "pom.xml:131"}]}` | Requires JDK 8 because Error Prone 2.3.1 (pom.xml:113) fails on newer JDKs. | not measured | yes | pom.xml:96 |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SONATYPE_DEPLOY_USERNAME | Sonatype Nexus username used by Maven snapshot deployment via .github/workflows/settings.xml. | no | com.squareup:javapoet | release | .github/workflows/settings.xml:5 | yes |  |  |
| SONATYPE_DEPLOY_PASSWORD | Sonatype Nexus password used by Maven snapshot deployment via .github/workflows/settings.xml. | yes | com.squareup:javapoet | release | .github/workflows/settings.xml:6 | yes |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Root documentation and repository metadata files (README.md, CHANGELOG.md, LICENSE.txt, RELEASING.md, .github/CONTRIBUTING.md, .gitignore) | Documentation and repository metadata rather than runtime or build code; owned only by the root JavaPoet node (.). RELEASING.md documents a manual shell alias rather than an executable script in the repository. |
| Inherited Maven parent POM (org.sonatype.oss:oss-parent:7) | Declared at pom.xml:6-10 and resolved from Maven Central outside the checkout; distributionManagement URLs for sonatype-nexus-snapshots and sonatype-nexus-staging and unpinned plugin versions (source, javadoc, release) live in that external parent. |
| CI credential binding for Sonatype snapshot deployment | .github/workflows/build.yml:18 runs mvn deploy with .github/workflows/settings.xml, which reads SONATYPE_DEPLOY_USERNAME and SONATYPE_DEPLOY_PASSWORD (settings.xml:5-6), but build.yml declares no env: block mapping GitHub Actions secrets to those variables. |
| Runtime host context and external integration absence | JavaPoet is a passive in-process Java library with zero compile-scope dependencies, no UI, no server, and no runtime network calls; callers supply all inputs and output targets (Path, File, Filer, Appendable) at runtime. |

### Of the graph

| what | class |
| --- | --- |
| JavaPoet is a pure Java library with no main() method, HTTP routes, UI screens, or background workers; all 14 public API classes in src/main/java/com/squareup/javapoet/ are invoked in-process by external host applications or annotation processors. | library_without_runtime_entry |
| Maven pom.xml has no lockfile and inherits org.sonatype.oss:oss-parent:7 from Maven Central (pom.xml:6-10); transitive dependency versions and inherited distributionManagement repository URLs live outside the checkout. | no_lockfile |
| pom.xml:94-116 binds maven-compiler-plugin 3.12.1 to javac-with-errorprone using error_prone_core 2.3.1 targeting java.version=1.8 (pom.xml:23); Error Prone 2.3.1 requires a Java 8 JDK (matching CI's Zulu JDK 8 at .github/workflows/build.yml:13-14) and fails on newer JDKs. | build_toolchain_constraint |
| CI (.github/workflows/build.yml:16) and RELEASING.md:42 invoke source:jar, javadoc:jar, and release goals whose plugin versions are not pinned in pom.xml. | unversioned_ci_plugins |
| src/test/java/ClassNameNoPackageTest.java intentionally lives in the unnamed default Java package to test ClassName.get() on packageless classes. | default_package_test |
| entry_points.test lists the 20 JUnit test classes (19 runnable test classes plus AbstractTypesTest) rather than enumerating all 369 @Test methods declared across src/test/java (389 test cases — 388 executed and 1 @Ignore at JavaFileTest.java:153 — because TypesTest and TypesEclipseTest both inherit AbstractTypesTest's 20 @Test methods). | grouped_test_entries |
| .github/workflows/settings.xml:5-6 reads ${env.SONATYPE_DEPLOY_USERNAME} and ${env.SONATYPE_DEPLOY_PASSWORD} for the mvn deploy step at .github/workflows/build.yml:18, but build.yml defines no env: block mapping GitHub Actions secrets to those variables. | missing_ci_env_binding |
| FileReadingTest.java:18, MethodSpecTest.java:43, TypesEclipseTest.java:18-19,46-47, and TypeSpecTest.java:18 directly import com.google.common.* (Guava), and ParameterSpecTest.java:21 imports javax.annotation.Nullable (JSR-305); neither is declared directly in pom.xml and both arrive transitively via test dependencies (truth, compile-testing, jimfs). | transitive_test_dependency |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| com.squareup:javapoet | com.squareup:javapoet is a Java library with no executable entry point, server, or UI | src/main/java contains only library classes for generating .java source files; no main() method, CLI, or runtime service exists. | not_started |
| com.squareup:javapoet | no debug command declared for com.squareup:javapoet | No IDE launch configuration or Maven Surefire debug script is declared, and the module is a library that is not started directly. | no_debug |
| com.squareup:javapoet | the system has no user or client login | JavaPoet is an in-process Java code-generation library with no UI, HTTP server, or authentication layer. | no_login |
| com.squareup:javapoet | CI snapshot deploy `mvn --no-transfer-progress deploy --settings=".github/workflows/settings.xml" -Dmaven.test.skip=true` (.github/workflows/build.yml:18), documented release alias `mvn clean source:jar javadoc:jar verify && mvn clean release:clean && mvn release:prepare release:perform` (RELEASING.md:42), and Checkstyle lint goal `checkstyle` bound to verify (pom.xml:136-139) | Artifact deployment, release automation, and style linting are outside the five command kinds (tests, starts, builds, prepares, debug). | other_kind |
| com.squareup:javapoet | parent POM org.sonatype.oss:oss-parent:7 (pom.xml:6-10) and maintainer release credentials (~/.m2/settings.xml and GPG key in RELEASING.md:11,25-36) | Inherited Maven repository URLs (sonatype-nexus-snapshots, sonatype-nexus-staging) and unpinned plugin versions (source, javadoc, release) live in oss-parent on Maven Central, while release credentials live outside the repository. | outside_repository |
| com.squareup:javapoet | how SONATYPE_DEPLOY_USERNAME and SONATYPE_DEPLOY_PASSWORD are provided to the CI deploy step (.github/workflows/build.yml:18) | .github/workflows/settings.xml:5-6 reads both variables, but .github/workflows/build.yml declares no env: block mapping GitHub Actions secrets to them. | not_established |
