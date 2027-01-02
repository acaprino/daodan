# Languages and tools

[← Tool playbook](tool-playbook.md) · [L4 · Tools and catalogs](../README.md#tools-and-catalogs) · [Build tools →](build-tools/README.md)

> **Level:** L4 reference. **Read first:** [How Daodan works](../overview/how-daodan-works.md).

For [support percentages](../technology-support.md#languages-and-runtimes) or a
[framework lookup](stack-catalog.md#frameworks), start with the support guide and catalog.
This page lists source readers, analyzers, recorders and Daodan's own pins. For the versions of tools and
libraries in the project, see [version support by operation](../upstream-gaps.md#version-support).
The step pages explain how Daodan [reads code](../architecture/steps/02-read-code.md),
[links calls](../architecture/steps/05-link-calls.md) and [observes runs](../architecture/steps/07-run-and-observe.md).
See the [register of upstream gaps](../upstream-gaps.md#register-of-forks-and-gaps) for known defects.

## Supported languages

The register of languages is data: `daodan/formats/data/file-formats.json`, read by `daodan/formats/register.py`
(`SOURCES`) and exposed as `SUPPORTED_EXTENSIONS` in `daodan/core/languages/__init__.py`. It holds 17 canonical
languages and 63 extensions
([ADR: Linguist as pinned static data](../adr/2026-11-27-use-github-linguist-only-as-pinned-static-data.md)).

| Language (id) | Extensions | Step 2 reader | Step 5 analyzer | Step 7 observer |
|---|---|---|---|---|
| Python (`python`) | `.py` `.pyi` | standard library `ast` (`python.py`) | `scip-python` | `dynamic-record-python` |
| Java (`java`) | `.java` | tree-sitter (`java.py`) | `scip-java` | `dynamic-record-jvm` |
| Kotlin (`kotlin`) | `.kt` `.kts` | tree-sitter (`kotlin.py`) | `scip-kotlin` | `dynamic-record-jvm` |
| JavaScript (`javascript`) | `.js` `.mjs` `.cjs` `.jsx` | tree-sitter (`javascript.py`) | `scip-typescript` | `dynamic-record-javascript` |
| TypeScript (`typescript`) | `.ts` `.tsx` `.mts` `.cts` | tree-sitter, grammars `typescript` and `tsx` (`typescript.py`) | `scip-typescript` | `dynamic-record-javascript` |
| Vue (`vue`) | `.vue` | `sfc.py`: script blocks and template | `scip-typescript`, `stylesheet` | none |
| Svelte (`svelte`) | `.svelte` | `sfc.py`: script blocks and template | `scip-typescript`, `stylesheet` | none |
| Astro (`astro`) | `.astro` | `sfc.py`: frontmatter and script blocks | `stylesheet` | none |
| Rust (`rust`) | `.rs` | tree-sitter (`rust.py`) | `scip-rust` | `dynamic-callgrind-rust` |
| Go (`go`) | `.go` | tree-sitter (`go.py`) | `scip-go` | `dynamic-record-go` |
| C# (`csharp`) | `.cs` | tree-sitter (`csharp.py`) | `scip-dotnet` | `dynamic-record-dotnet` |
| C (`c`) | `.c` `.h` | tree-sitter (`cfamily.py`) | `scip-clang` | `dynamic-callgrind-clang` |
| C++ (`cpp`) | `.cc` `.cpp` `.cxx` `.hpp` `.hh` `.hxx` | tree-sitter (`cfamily.py`) | `scip-clang` | `dynamic-callgrind-clang` |
| SQL (`sql`) | `.sql` `.ddl` `.dml` | regular expressions, plus `sqlglot` (`sql.py`) | none | none |
| PL/SQL (`plsql`) | `.pks` `.pkb` `.plsql` `.pls` `.pck` `.prc` `.fnc` `.trg` | regular expressions (`plsql.py`) | none | none |
| Stylesheets (`css`) | `.css` `.scss` `.sass` `.less` `.pcss` `.postcss` | tree-sitter `css`, `scss`, `less` (`stylesheet.py`) | `stylesheet` | none |
| Markup (`markup`) | `.html` `.htm` `.xhtml` `.ejs` `.erb` `.hbs` `.handlebars` `.mustache` `.liquid` `.twig` `.j2` `.jinja` `.njk` `.jsp` `.jspx` `.cshtml` `.razor` `.ftl` `.vm` | `markup.py`: the rules of `<style>` blocks only | `stylesheet` for `.html`, `.htm`, `.ejs` | none |

The reader modules are in `daodan/core/languages/`. The analyzer and observer names are the `NAME` constants of
`daodan/core/indexers/*.py` and `daodan/core/dynamic/*.py`; each declares the languages it takes in `LANGUAGES`.
The `stylesheet` analyzer names the languages whose files it reads in `SNAPSHOT_LANGUAGES` instead.

Files outside the 17 languages:

- `.pug`, `.jade`, `.styl`, `.stylus` (`presentation` in the register) are recorded as file-level entries, with no
  symbols. In step 5 the stylesheet graph reads `.styl` and `.stylus` with the Stylus engine.
- The [format register](../../daodan/formats/data/file-formats.json) also names Dart (`.dart`), Elixir (`.ex`, `.exs`),
  PHP (`.php`), Ruby (`.rb`), Swift (`.swift`) and Python window scripts (`.pyw`) for stack detection.
  An entry in `stack_sources` alone supplies no step 2 symbols.
- Every other file [a reader or Stack Analyzer needs](../architecture/steps/01-list-files.md#mechanics) (configuration,
  build and text files, `nginx.conf`, a Haskell `.hs`) is recorded with no language and never parsed. Its row exists so
  that whoever asked for it can read it.

### What step 2 extracts

Every reader returns the same record (`ParseResult` in `languages/base.py`): classes or their equivalents, functions
with parameters, imports, calls to external systems (database, network, filesystem, messaging, IPC), and the
semantic facts the resolver uses (scopes, declarations, references). Language-specific shapes:

| Language | What becomes a symbol |
|---|---|
| Python | classes, functions and methods, with decorators and keyword-only arguments |
| Java, Kotlin, C# | types and their methods |
| JavaScript | classes, function declarations, function expressions and arrow functions; ES and CommonJS imports |
| TypeScript | as JavaScript, plus `interface`, `enum` and type alias declarations |
| Go | package-level functions; types (struct, interface, alias, defined); a method is a function named `Receiver.Method` |
| Rust | functions, `struct`, `enum`, `trait`, `mod`, `union`, `type`; the methods of an `impl` block belong to a synthetic entry named `Foo` or `Trait for Foo` |
| C, C++ | function definitions, structs, unions, enums, typedefs; in C++ classes with the methods defined in their body, qualified by namespace. A prototype is not a symbol |
| SQL | `CREATE TABLE`, `VIEW`, `INDEX`, `SEQUENCE`, `TYPE` as kinds of object; `FUNCTION`, `PROCEDURE`, `TRIGGER` as functions |
| PL/SQL | as SQL, plus packages, package bodies, type bodies and triggers; cursors and exceptions as variables of the package |
| Stylesheets | every applied rule, named by its flattened selector and the at-rules around it; top-level at-rules; Sass and LESS variables; mixins and Sass functions as functions |
| Markup | the rules of each `<style>` block |

### Special handling

- **Shared extensions.** `.ts`, `.sql`, `.ddl`, `.dml` and `.h` are decided on the content
  (`daodan/formats/detection.py`). A `.ts` file that starts as an XML document is not TypeScript; a SQL file with
  Oracle-only words is PL/SQL (`data/language-rules.toml`). A `.h` file is Objective-C, C++ or C, read from the
  syntax tree with the C and C++ grammars (`rules/header.py`).
- **Python syntax newer than the host interpreter.** `ast` parses with the grammar of the interpreter Daodan runs on,
  3.12 at least (`MINIMUM_PYTHON`). A file it rejects, in a folder that states a newer Python, is parsed by the
  interpreter uv provides for that statement, started with `-I -S` outside the project; no source is imported or run
  (`languages/python_newer.py`).
- **SQL and PL/SQL** are the two readers written with regular expressions
  ([ADR](../adr/2026-11-27-read-source-code-with-tree-sitter-except-sql-and-pl-sql.md)). In SQL, `sqlglot` adds the
  tables and common table expressions a statement references.
- **Vue, Svelte, Astro.** `sfc.py` blanks everything outside the script blocks, keeping byte offsets and lines, and
  gives the script to the TypeScript or JavaScript reader. A Vue or Svelte template is read with the framework's
  grammar, and each expression in it with the script's grammar. An Astro template is not read.
- **Embedded `<style>` blocks.** In markup, Vue, Svelte and Astro files each block is read by the stylesheet reader
  in its dialect (`lang="scss"`, `sass`, `less`, `postcss`, else CSS). A Stylus block is named in the file's notes
  and not read.
- **Indented Sass.** `.sass` has no grammar in the pack: its indentation is translated to SCSS line for line, then
  parsed as SCSS. PostCSS sheets are read as CSS.
- **C and C++ macros.** A macro the grammar cannot read is blanked before parsing, positions unchanged, when the
  sources of the translation unit define it as a decoration or a prototype wrapper (`cfamily.py`).
- **A missing grammar.** The file is recorded unread with the reason; no other reader takes its place
  (`languages/reading.py`).

## Tools

A tool runs either on the **host**, where it reads the project as data, or in **Daodan's container**, where the
project's own code may run ([Container isolation and egress](../architecture/services/container-and-egress.md)).
The licence column holds what the repository records beside the pin; a dash means the code records none.

Everything Daodan downloads goes once into the shared folder, verified by checksum
([`DAODAN_SHARED_DIR`](configuration.md#tools-folders-and-the-container)).

### Reading code (step 2) and secrets

| Tool | Version | Pin | Licence | Runs |
|---|---|---|---|---|
| tree-sitter | `0.26.0` | `pyproject.toml` (`dependencies`) | — | host, in Daodan's process |
| tree-sitter-language-pack (the grammars) | `1.13.5` | `pyproject.toml`; `PACK_VERSION` and the sha256 of each platform bundle in `daodan/core/languages/_treesitter.py` | — | host, in Daodan's process |
| sqlglot | `>=30`; `uv.lock` records `30.35.0` | `pyproject.toml`, `uv.lock` | — | host, in Daodan's process |
| uv | `0.11.28` | `UV_VERSION`, `UV_ASSETS` in `daodan/core/engine_tools.py` | — | host: provides the interpreter that parses newer Python syntax |
| Secretlint's rules | `14.1.0` | `SOURCES` in `daodan/secrets/patterns.py`, `VERSION` in `daodan/secrets/secretlint.py` | — | read as data, run by Daodan's engine in its own process |

The secret check (Daodan's engine with the rules of Secretlint, Betterleaks, Kingfisher, Titus and Microsoft security-utilities) reads environment files, including examples, and masks recognised secrets in
[guarded prompts and results](../architecture/services/secrets-and-masking.md#secret-check-boundary).

### Recognizing the stack (step 3)

| Tool | Version | Pin | Licence | Runs |
|---|---|---|---|---|
| Stack Analyzer, derived from Specfy's stack-analyser | [Bundled version](stack-catalog.md) | `VERSION`, `ARCHIVE`, `SHA256` in [`stack_analyser.py`](../../daodan/core/stack_analyser.py) | MIT ([registry notices](../../daodan/data/REGISTRY-NOTICES.md)) | host, on Daodan's Node, in a folder of its own outside the project |
| OSV-SCALIBR, 25 of its lockfile readers inside Mercury | Commit `51620443f66a` | [`go.mod`](../../mercury/scalibr/go.mod) | Apache-2.0, with the licences of the Go modules in `scalibr/LICENSES.txt` of the archive | host, compiled to WebAssembly, on the text of one lockfile at a time |
| Yarn's parser (`@yarnpkg/parsers`) inside Mercury | `3.1.0` | [`package.json`](../../mercury/package.json) | BSD-2-Clause, in `licenses/yarnpkg-parsers.txt` of the archive | host, on the text of `yarn.lock` |
| npm's tree of a lockfile (`@npmcli/arborist`) inside Mercury | `10.0.5` | [`package.json`](../../mercury/package.json) | ISC, with the licences of the packages it brings in `licenses/npmcli-arborist.txt` of the archive | host, on the text of an npm lockfile, without npm's installer |
| Node.js for the host | `v22.23.4` | `NODE_VERSION`, `NODE_SHA256` in `daodan/core/indexers/runtime.py` | — | host |

Mechanics: [step 03](../architecture/steps/03-recognize-stack.md). The tools of step 4 (the pre-map and the build
tools) are in [step 04](../architecture/steps/04-find-modules.md) and in [Build tools](build-tools/README.md).

### Finding entry points (step 6)

| Tool | Version | Pin | Licence | Runs |
|---|---|---|---|---|
| OWASP Noir | `1.5.0` | `VERSION`, `DOWNLOAD` in `daodan/core/entry_points/noir.py` | — | container |

Mechanics and the framework sources beside Noir: [step 06](../architecture/steps/06-find-entry-points.md).

### Linking calls (step 5)

Every analyzer declares `NEEDS_CONTAINER = True`: none runs on the host. `MIN_FREE` is the free memory its stage
needs to start. All use the same image, `buildpack-deps:noble` pinned by digest (`IMAGE` in
`daodan/core/preparation/__init__.py`; `container_runner.py`, `indexers/clang.py` and `indexers/csharp.py` state
the same reference).

| Analyzer (`NAME`) | Tool and version | Pin | Licence | `MIN_FREE` |
|---|---|---|---|---|
| `stylesheet` | `sass-parser` `0.5.6`, `less` `4.9.1`, `stylus` `0.64.0`, `@eslint/css-tree` `4.1.3`, `@vue/compiler-sfc` `3.5.45`, `svelte` `5.57.3`, `@astrojs/compiler` `4.0.0`; the project's own Tailwind; the TypeScript of `scip-typescript` | `daodan/core/indexers/css_engines/package.json` and its lockfile | — | 1536 MiB |
| `scip-python` | scip-python `0.6.8` from the owner's fork, then Pyright `1.1.414` for the checker's pass; the index states `0.6.8+daodan.0b3effba027c` | `VERSION`, `COMMIT`, `PACKAGE`, `PYRIGHT` in `indexers/python.py` | MIT | 1920 MiB |
| `scip-clang` | scip-clang `v0.4.1`; clang builtin headers `21.1.8`; Bear `3.1.3` around Make and cgo builds | `VERSION`, `SHA256`, `CLANG_HEADERS`, `BEAR` in `indexers/clang.py` | headers: Apache-2.0 WITH LLVM-exception; Bear: GPL-3.0-or-later | 2 GiB |
| `scip-java` | scip-java `0.14.2` on Temurin JDK `17.0.21+9` | `VERSION`, `CLASSPATH` in `indexers/jvm.py`; `TEMURIN` in `preparation/base.py` | — | 2 GiB |
| `scip-typescript` | `@sourcegraph/scip-typescript` `0.6.2`; `@vue/language-core` `3.3.14` where a Vue project has none | `VERSION` in `indexers/typescript.py`; `PIN` in `indexers/components.py` | `@vue/language-core`: MIT | 3 GiB |
| `scip-dotnet` | scip-dotnet `0.2.16` built from the owner's fork; the index states `0.2.16+daodan.6dda376aa17f` | `VERSION`, `COMMIT`, `SOURCE` in `indexers/csharp.py` | Apache-2.0 | 4 GiB |
| `scip-go` | scip-go `v0.2.9`, built with Go `1.27.3` | `VERSION` in `indexers/go.py`; `VERSION` in `preparation/go.py` | — | 4 GiB |
| `scip-kotlin` | scip-java `0.14.2`, then the Kotlin Analysis API (`symbol-processing-aa` `2.3.13`) | `indexers/jvm.py`; `KOTLIN_ANALYSIS`, `KOTLIN_RUNTIME`, `KOTLIN_COMPILER` in `engine_tools.py` | — | 5 GiB |
| `scip-rust` | rust-analyzer `2026-11-09` (`rust-analyzer scip`) with Rust `1.99.1` and its `rust-src` | `RUST_ANALYZER_RELEASE`, `RUST_ANALYZER_ASSETS` in `engine_tools.py`; `VERSION` in `preparation/rust.py`; `RUST_SRC` in `indexers/rust.py` | — | 8 GiB |

A build without a wrapper uses Gradle `9.9.1` or Maven `3.10.0` (`GRADLE`, `MAVEN` in `preparation/jvm.py`). Why the
forks: [scip-dotnet](../adr/2026-12-10-build-scip-dotnet-from-the-owners-fork-at-a-pinned-commit.md),
[scip-python](../adr/2027-01-01-install-scip-python-from-the-owners-fork.md).

### Running and observing (step 7)

Every observer runs in the container. The resolver of its rows is `NAME@VERSION`.

| Observer (`NAME`) | `VERSION` | Recorder and its pinned parts | Pin | Licence |
|---|---|---|---|---|
| `dynamic-record-python` | `4+2` | Daodan's recorder on `sys.monitoring`; needs Python 3.12 or later | `VERSION` in `dynamic/python_record.py`; `MONITORING` in `dynamic/python.py` | — |
| `dynamic-record-javascript` | `3` | Daodan's Babel plugin, printed with `@babel/core` `7.29.7` | `BABEL` in `dynamic/javascript.py` | `@babel/core`: MIT |
| `dynamic-record-go` | `1` | Daodan's rewrite of the copy's sources (`go_record.go`), built with Daodan's Go | `dynamic/go.py` | — |
| `dynamic-record-jvm` | `3` | Daodan's Java agent on ASM `9.11.1`, class files for Java 8 | `ASM`, `RELEASE` in `dynamic/jvm.py` | ASM: BSD-3-Clause |
| `dynamic-record-dotnet` | `1` | Daodan's assembly rewriter on Mono.Cecil `0.11.6` and a startup hook | `CECIL` in `dynamic/dotnet.py` | Mono.Cecil: MIT |
| `dynamic-callgrind-rust` | `3.22.0+8` | Valgrind Callgrind `3.22.0`; elfutils `0.194` reads the line tables; `libc6-dbg` `2.39-0ubuntu8.9` names the dynamic linker's functions | `VALGRIND`, `ELFUTILS`, `LOADER` in `dynamic/callgrind.py` | Valgrind: GPL-2.0-or-later; elfutils: GPL-3.0-or-later for the tools, LGPL-3.0-or-later or GPL-2.0-or-later for the libraries; glibc: LGPL-2.1-or-later |
| `dynamic-callgrind-clang` | `3.22.0+7` | as above | as above | as above |

Web and Electron exploration uses Playwright `1.64.1` (`PLAYWRIGHT` in `dynamic/app.py`).
See [drivers by interface](../architecture/steps/07-run-and-observe.md#active-surfaces)
and [why Daodan writes its own recorders](../adr/2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md).

### Container engine and toolchains

These are bundled inputs. [Project version selection](tool-playbook.md#how-versions-and-toolchains-are-resolved)
can give a project command a different release from the one a Daodan helper runs.

| Tool | Version | Pin | Runs |
|---|---|---|---|
| Kiri, the container engine | `0.3.2` | `KIRI_VERSION`, `KIRI_PACKAGES` in `daodan/core/container.py` | host |
| python-dotenv | `1.2.2` | `DOTENV_PARSER` in `daodan/core/container.py` | offline reader container, only for [selected file assignments](../architecture/services/secrets-and-masking.md#reading-a-private-file-at-start) |
| Base image | `buildpack-deps:noble`, by digest | `IMAGE` in `daodan/core/preparation/__init__.py` | container |
| Node.js for the container | `24.22.3` | `VERSION`, `NODE` in `preparation/node.py` | container |
| Bun | `1.4.4` | `BUN` in `preparation/node.py` | container |
| uv | `0.11.28` | `UV` in `preparation/base.py`, `UV_VERSION` in `preparation/python.py` | container |
| Poetry | `2.5.0` | `POETRY_VERSION` in `preparation/python.py` | container |
| Go | `1.27.3` | `VERSION` in `preparation/go.py` | container |
| Rust | `1.99.1` | `VERSION` in `preparation/rust.py` | container |
| .NET SDK | `10.0.404` | `VERSION` in `preparation/dotnet.py` | container |
| Temurin JDK | `17.0.21+9` | `TEMURIN` in `preparation/base.py` | container |
| mise, for a toolchain the project states at another version | `2026.11.8` | `VERSION`, `BINARY` in `preparation/mise.py` | container |

A toolchain is carried into the container only where a command needs it (`NEEDS` in
`daodan/core/preparation/__init__.py`). The engine is described in
[Container isolation and egress](../architecture/services/container-and-egress.md#the-engine); the build tools in
[Build tools](build-tools/README.md).

### Progress of the tools without a card

Whether each tool tells a program how far it is, in the
[five states](../architecture/analysis-playbook.md#report-the-progress-of-a-tool) of every integration. The build tools
have theirs [on their cards](build-tools/README.md#capability-matrix). Of these, the eight marked `returned` have a
reader, tried on the tools themselves. All were checked on the official documentation on 25 December 2026, and again the
day after the JUnit Platform, unittest, Django, Vitest, Jest, Playwright and Node's test runner. cargo-nextest has no
row: Daodan does not start it, and counts its suites as [`cargo test`](build-tools/cargo.md#a-suite-of-cargo-nextest).

| Tool | State | What it gives, and the limit |
|---|---|---|
| pytest | `total`, returned in step 7 | The [hooks](https://docs.pytest.org/en/stable/reference/reference.html) `pytest_collection_finish` (the tests to run, after the project's selection) and `pytest_runtest_logfinish` (each end, a test tried again once), in a plugin that pytest finds [as an installed one](https://docs.pytest.org/en/stable/how-to/writing_plugins.html) on `PYTHONPATH`. Under pytest-xdist the total comes from xdist's `pytest_xdist_node_collection_finished`. Nothing during the collection. A command that runs pytest twice starts again. The module tests under [tox](build-tools/tox.md#progress) have no count |
| unittest | `total`, returned in step 7 | [`countTestCases()`](https://docs.python.org/3/library/unittest.html#unittest.TestSuite.countTestCases) of the suite and [`stopTest()`](https://docs.python.org/3/library/unittest.html#unittest.TestResult.stopTest) of the result. `python -m unittest` has no option for the runner, so Daodan starts in its place a module that calls [`unittest.main`](https://docs.python.org/3/library/unittest.html#unittest.main) with one that counts. The tests of a class whose `setUpClass` fails never start: that count ends below its total |
| Django | `total`, returned in step 7 | The same two, in a test runner given with [`--testrunner`](https://docs.djangoproject.com/en/6.1/ref/django-admin/#cmdoption-test-testrunner) that inherits from the project's and changes only its [`test_runner`](https://docs.djangoproject.com/en/6.1/topics/testing/advanced/#django.test.runner.DiscoverRunner.test_runner). With `--parallel` the tests of a class are counted together, as it ends. Nothing while the test databases are created |
| JUnit Platform | `total`, returned in step 7 under Maven and Gradle | A [`TestExecutionListener`](https://docs.junit.org/current/api/org.junit.platform.launcher/org/junit/platform/launcher/TestExecutionListener.html) has the plan and each end. The Platform [finds it on the class path](https://docs.junit.org/6.0.0/advanced-topics/launcher-api.html) of the tests, so JUnit 5 and later, JUnit 4 through Vintage and every other engine of the Platform count alike. A parameterized method, or another container whose tests are known only as it runs, counts once. The total is of a plan: where a JVM runs more than one, as Surefire does [with JUnit 3 and 4](build-tools/maven.md#progress), the count goes on without a total. There is a count only where one JVM runs all the tests: the cards of Maven and [Gradle](build-tools/gradle.md#progress) say when. [Ant](build-tools/ant.md#progress) and [sbt](build-tools/sbt.md#progress) have none yet |
| Playwright | `total`, returned in step 7 from 1.63 | The [reporter](https://playwright.dev/docs/api/class-reporter)'s `onBegin` and `onTestEnd` (each attempt, a test tried again once). [`--add-reporter`](https://playwright.dev/docs/test-cli) adds it to the project's. Before 1.63 there is only `--reporter`, which takes their place |
| Vitest | `total`, returned in step 7 from 3.0 | The [reporter](https://vitest.dev/api/advanced/reporters)'s `onTestRunStart` and `onTestModuleEnd`. The unit is `files`: the tests of a file are known only when it loads. [`--reporter`](https://vitest.dev/guide/reporters) takes the place of the configuration's, which the reader names again as [`resolveConfig`](https://vitest.dev/guide/advanced/) lists them |
| Jest | `total`, returned in step 7 | A [reporter](https://jestjs.io/docs/configuration) has `numTotalTestSuites` and a call as each suite ends. The unit is `files`. [`--reporters`](https://jestjs.io/docs/cli) takes the place of the configuration's, which the reader names again as `--showConfig` prints them |
| Mocha | `total` | A reporter named in `MOCHA_OPTIONS` (10.5) or with `--reporter`: [`runner.grepTotal(suite)`](https://legacy.mochajs.org/api/runner) at the start and each `EVENT_TEST_END`. With [`--parallel`](https://mochajs.org/features/parallel-mode/) it is `events`: Mocha does not know the total |
| Node's test runner | `total`, returned in step 7 from 22.15, and from 23.11 in Node 23 | The events `test:enqueue` and `test:complete` that a [reporter](https://nodejs.org/docs/latest-v24.x/api/test.html#test-reporters) gets. Each file is a test too, and all the files are in the queue before the first test of theirs. The unit is `files`: the tests of a file are known only when it runs. [More than one](https://nodejs.org/docs/latest-v24.x/api/test.html#multiple-reporters) can be named, each with its destination, and then the usual one runs only if it is named too: the reader names it |
| webpack | `percent` | The handler of [`ProgressPlugin`](https://webpack.js.org/plugins/progress-plugin/), which must be in the configuration. The page warns that the percentage can be inaccurate |
| Vite | `events` | The plugin hook [`moduleParsed`](https://rolldown.rs/reference/Interface.Plugin) for each module, with no total. It must be in the configuration |
| APT | `percent` | [`APT::Status-Fd`](https://salsa.debian.org/apt-team/apt/-/raw/main/doc/progress-reporting.md), from 0 to 100 twice: the downloads, then the installation |
| dpkg | `events` | [`--status-fd`](https://manpages.ubuntu.com/manpages/noble/en/man1/dpkg.1.html), a line as each package changes state |
| apk, for the container engine | `undocumented` | [`--progress-fd`](https://man.archlinux.org/man/extra/apk-tools/apk.8.en) is documented, the form of its lines is not |
| Image download | `events` | The [Engine API](https://docs.docker.com/reference/api/engine/version/v1.52.yaml) gives the bytes of each layer as its download starts. The size of every layer from the start is only in Kiri's source, and `docker pull`, which Daodan runs, gives neither |
| Git | `events` | [Trace2](https://git-scm.com/docs/api-trace2) says when a phase starts and ends. The counts come at its end |
| The `scip-*` indexers and rust-analyzer | `none` | At most a bar or lines for people. scip-java starts the project's [Gradle](build-tools/gradle.md#progress) or [Maven](build-tools/maven.md#progress) |
| OWASP Noir, Corepack, `playwright install` | `none` | Text for people |

pytest, unittest and Django have one reader, [`python_progress.py`](../../daodan/core/dynamic/python_progress.py).
pytest finds it by itself. For the other two Daodan changes the command that it starts, also behind `uv run` or
`coverage run`. It first asks the changed command for its help. A run of these two has no count, and goes as it would
without the reader, where:

- another program starts the tests, such as `make`, tox or a script, or `env` for a `uv run --locked` in the check before
  a start;
- the help does not answer: Python ignores `PYTHONPATH` (`-E`, `-I`), the `test` command is one of the project's own
  with no `--testrunner`, or its `TEST_RUNNER` has no `test_runner`;
- the command names its own `--testrunner`, which prevails, or the runner makes its result in its own way, as
  unittest-xml-reporting does.

**Example.** The shop's `catalog` runs `python manage.py test --parallel`. Daodan starts
`python manage.py test --testrunner=daodan_progress.Runner --parallel`, which prints the same and does what the
project's `TEST_RUNNER` does, and the page says «24 di 60 test, 40%». Its `make test` would run the same tests, and the
page would say «Sta lavorando».

Vitest, Jest, Playwright and Node's test runner have one reader,
[`javascript_progress.cjs`](../../daodan/core/dynamic/javascript_progress.cjs). Node loads it with `--require` before the
tool, whichever package manager runs the script. It adds the option to the tool's own command line and takes it away once
the tool has read it, so the tests see the command that the project wrote. To say which reporters a configuration has,
Vitest and Jest read it once more before the run. Node has already read its own options when the reader comes, so the
same process starts over with the option added
([`process.execve`](https://nodejs.org/docs/latest-v24.x/api/process.html#processexecvefile-args-env), which Node calls
experimental). A run has no count, and goes as it would without the reader, where:

- the script names none of the four, or hands the tests to Turborepo, Nx or Lerna, which run more of them at once;
- the script sets `NODE_OPTIONS` itself, or another program runs the tool in its own process, as `react-scripts` does;
- the reader cannot name again a reporter of Vitest's or Jest's configuration: one with options of its own («Reporter
  options are not available via CLI», says Jest), and in Vitest also a relative path or an object;
- Node's test runner is older, runs all the files in one process (`--test-isolation=none`), or takes options from a
  configuration file ([`--config-file`](https://nodejs.org/docs/latest-v24.x/api/cli.html#--config-filepath---config-file),
  once `--experimental-config-file`), which can name reporters of its own.

**Example.** The shop's `admin` runs `jest`, and its configuration has `["jest-junit", { "outputName": "admin.xml" }]`.
Jest takes no options on its command line, so Daodan adds nothing: the report is written as always, and the page says
«Sta lavorando». With `"jest-junit"` alone both would run, and the page would say «3 di 12 file, 25%».

## Cross-language bridges

A link between two languages is made in step 8 from two ends read in step 2. The link types and the join are owned
by [Flows and links](../concepts/flows-and-links.md#connection-points). Two bridges cross from a page to Rust:

| Bridge | Page side | Rust side | Resolver | Code |
|---|---|---|---|---|
| Tauri command | `invoke('name')` with a literal name | a function with `#[tauri::command]`, registered in `tauri::generate_handler!` of the `src-tauri` crate of that frontend | `tauri-invoke` | `link_strategies.IpcCommandAdapter`, `import_resolution.tauri_command`, `languages/rust.py` (`_tauri_bridge`) |
| Tauri event | `listen`, `once`, `emit`, `emitTo` | the emit and listen calls of `semantic.TAURI_RUST_EVENTS` | `tauri-event` | `flows.py` |

Both links have the stored origin `dedotto` (deduced). A command whose name is not a string literal, or that has no
unique registered destination, is a gap with that reason. An event joins each emitter to each listener of the same
name on the other side; a name that is not a literal is a gap.

## Known limits per language

Limits that belong to a tool's defect are in the register of upstream gaps: [scip-clang](../upstream-gaps.md#scip-clang),
[scip-dotnet](../upstream-gaps.md#scip-dotnet), [Noir](../upstream-gaps.md#noir). The gaps each step declares, with
their identifiers, are in [Gap kinds](gap-kinds.md). The limits below have no other owner.

- **No analyzer.** SQL and PL/SQL have no step 5 analyzer: the plan declares `no-analyzer` for a language no analyzer
  lists. Astro scripts are in no SCIP index, so an Astro file whose script was read gets `no-analyzer` too; the
  stylesheet graph reads its styles and class names.
- **No observer.** Vue and Svelte are resolved by `scip-typescript` and no observer lists them: the plan declares
  `no-observer`.
- **Markup in step 5.** The stylesheet graph reads `.html`, `.htm` and `.ejs`. The other template suffixes and
  `.xhtml` are listed as missing with the reason `no reader` (`UNREAD` in `indexers/css.py`).
- **Go imports in step 2.** The Go reader does not read `go.mod`, so it records imports as not internal and step 2
  resolves no cross-file import edge for Go; `scip-go` resolves them in step 5.
- **C and C++ headers.** `rules/header.py` reads a bounded prefix of a `.h` file: a header whose first C++
  declaration lies beyond it is read as C. Without the include context of a file, the C and C++ reader
  (`cfamily.py`) takes an upper-case word where an annotation stands for a macro, which is wrong for a type named so.
- **C and C++ builds.** An MSBuild build gives no compilation database: its units have no index.
- **TypeScript declaration files.** Where an `include` matches both `x.ts` (or `x.tsx`) and `x.d.ts`, TypeScript
  keeps the first; the `.d.ts` has no document and says why.
- **Python 3.14 syntax in step 5.** The parser of `scip-python` `0.6.8` gives no occurrence to the types after the
  first of an `except A, B:` without parentheses; the site carries that reason.
- **Java and Kotlin below 17.** The compiler plugin of scip-java runs on javac 17 or newer (`OLDEST_JDK` in
  `indexers/java.py`).
