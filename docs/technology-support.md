# Supported technologies

[← Docs index](README.md#find-a-topic) · [Languages](#languages-and-runtimes) · [Frameworks](#frameworks-and-libraries) · [Devices](#interfaces-and-devices) · [Build tools](#build-tools) · [Open work](#open-work)

**[Browse the Stack Analyzer catalog](reference/stack-catalog.md)** · [UI targets by technology](reference/stack-catalog.md#interfaces) · [Source registry](../daodan/data/service-registry.json)

**Can Daodan analyze a Windows app?** For a C# project with WPF, the answer depends on the task.

| Task | Score | What the score means |
| --- | ---: | --- |
| Analyze [C#](#languages-and-runtimes) | 80% | Four of five capabilities have a supported path. Local NuGet advisories are missing. |
| Recognize [WPF](reference/stack-catalog.md#interfaces) | Detected | Stack Analyzer can label the toolkit and its Windows target. |
| Operate a [native Windows window](#interfaces-and-devices) | 0% | Daodan cannot launch the native app or press its controls in Kiri. |

Compare percentages **within each table**. Each table defines its own criteria.
The scores describe available features. Check **[version support by operation](upstream-gaps.md#version-support)**
for exact releases, required combinations, evidence and limits. Unlisted versions remain unverified.
The [benchmarks](../benchmarks/README.md) give results on specific projects.

The catalog lists ten compatibility names [without detection](reference/stack-catalog.md#without-detection).
A detected technology can have narrower coverage than its name suggests. For example, an iPhone target
in Xcode settings establishes an iOS project. Running it still requires a compatible Apple environment.

## Languages and runtimes

Each filled column counts for **20%**. A dash marks a missing capability. A supported path may require
a specific build, package source or test runner. Each capability counts once.

| Stack | Coverage | Read source | Restore | Index calls | Trace tests | Advisories |
| --- | ---: | --- | --- | --- | --- | --- |
| .NET / C# | **80%** | C# | MSBuild, NuGet | SCIP .NET | dotnet test | — |
| Python | **100%** | Python | pip, uv, Poetry | SCIP Python | pytest, unittest, tox | PyPI |
| Java | **80%** | Java | Maven, Gradle | SCIP Java | JVM agent | — |
| Kotlin / JVM | **80%** | Kotlin | Gradle, Maven | SCIP Kotlin | JVM agent | — |
| JavaScript | **100%** | JS, JSX | Node packages | SCIP TypeScript | Node.js, Bun | npm |
| TypeScript | **100%** | TS, TSX | Node packages | SCIP TypeScript | Node.js, Bun | npm |
| Rust | **100%** | Rust | Cargo | SCIP Rust | Cargo, Callgrind | crates.io |
| Go | **80%** | Go | Go modules | SCIP Go | go test | — |
| C | **80%** | C | CMake, Meson | SCIP Clang | CTest, Callgrind | — |
| C++ | **80%** | C++ | CMake, Meson | SCIP Clang | CTest, Callgrind | — |
| .NET / F#, VB | **20%** | — | MSBuild, NuGet | — | — | — |
| Scala | **20%** | — | sbt | — | — | — |
| Clojure | **20%** | — | Clojure CLI | — | — | — |
| Zig | **20%** | — | Zig build | — | — | — |

- **Read and index** use the [language readers and analyzers](reference/languages.md#supported-languages). A project file alone earns no source credit.
- **Restore and trace** require a [supported package workflow](reference/build-tools/README.md#capability-matrix) and a [call recorder](architecture/steps/07-run-and-observe.md#observers), respectively. A command can run without producing a call trace.
- **Advisories** require a [local catalog](../daodan/core/ecosystems.py) for the stack's packages. Daodan checks identified versions from npm, PyPI and crates.io. Private packages and unresolved versions can still leave [gaps](architecture/services/security.md).

### Components, styles and data

Here the three checks are **read**, **index** and **record calls for the format itself**. Percentages are rounded.
A limited reader counts once, with its scope shown in the cell.

| Format | Coverage | Read | Index | Own recorder |
| --- | ---: | --- | --- | --- |
| Vue, Svelte | **67%** | Scripts, templates, styles | Scripts and styles | — |
| Astro | **67%** | Frontmatter, scripts, styles | Styles only | — |
| CSS, SCSS, Sass, Less, PostCSS | **67%** | Rules and selectors | Styles | — |
| Markup | **67%** | Embedded styles | Styles in HTML, HTM and EJS | — |
| SQL, PL/SQL | **33%** | Objects and routines | — | — |

The [format register](../daodan/formats/data/file-formats.json) also names Ruby, PHP, Dart, Elixir and Swift for
stack detection. Other files Stack Analyzer needs, such as `nginx.conf` or a Haskell source, are
[collected for it](architecture/steps/01-list-files.md#mechanics) and never parsed. Pug and Jade are file-level entries. The stylesheet analyzer can
read Stylus files. See [format-specific limits](reference/languages.md#special-handling).

## Frameworks and libraries

The catalog lists [every framework](reference/stack-catalog.md#frameworks) and
[every library](reference/stack-catalog.md#libraries) with its score, reader, UI targets and planner card.
Stack detection counts for **50%** and a dedicated reader adds **50%**. The examples below show what each
reader covers. Shared [route sources](architecture/steps/06-find-entry-points.md#route-sources) and language
analysis can still find code in a project with no dedicated reader.

| Technology | Detection and reader | What Daodan can identify |
| --- | ---: | --- |
| [Next.js](upstream-gaps.md#nextjs) | **100%** | Detection, and the pages, API routes and route handlers of both routers from Next.js's own list. Measured on the last patch of each minor line from 14.0 to 16.5. Yarn Plug'n'Play leaves a gap. |
| [Nuxt.js, SvelteKit](upstream-gaps.md#frameworks-and-libraries) | **100%** | Pages and routes from the framework's own tooling |
| React Router, Remix | **100%** | Routes from the router CLI |
| Angular | **100%** | Template events and their bindings |
| Astro | **100%** | Template events. A handler can still be unresolved. |
| Vue.js, Svelte, Tailwind | **100%** | Component styles or utility classes |
| ASP.NET Core, Blazor, .NET MAUI | **50%** | Stack identity. C# analysis is available separately. |
| Django, FastAPI, Flask, Express, Hono | **50%** | Stack identity. The shared Noir scanner can also find HTTP routes. |
| Spring Boot, Spring MVC, Quarkus, Ktor | **50%** | Stack identity. JVM indexing and recording depend on the language and build. |
| React, React Native, Android, Flutter, Jetpack Compose | **50%** | Stack identity. React Router has its own reader. Native launch is a separate capability. |

## Interfaces and devices

The [UI catalog](reference/stack-catalog.md#interfaces) shows which technologies declare each interface.
The [UI reader registry](architecture/services/ui-agent/lettori.md#copertura-per-interfaccia) shows which
controls Daodan has operated, with links to the evidence. Experimental visual tests are excluded from these scores.

These two checks count **50%** each. Can Daodan launch the interface in isolation? Can its built-in
explorer operate supported controls? Recognition alone earns no execution credit.

| Target | UI execution | Launch | Controls | Boundary |
| --- | ---: | --- | --- | --- |
| Web | **100%** | Chromium | Playwright | Accessible controls within [exploration limits](architecture/steps/07-run-and-observe.md#the-run) |
| Electron | **100%** | Electron | Playwright | Desktop webview |
| Tauri on Linux | **100%** | WebKitGTK | Web Inspector | First window only, excluding frames and shadow roots |
| Linux desktop with Tk, ttk, Qt 6 or GTK 3/4 | **100%** | Private display | Tk or AT-SPI | Only controls exposed to the [desktop readers](architecture/services/desktop-windows.md#readers) |
| Linux desktop with Kivy, Dear PyGui or PyQt5 wheels | **50%** | Compatible starts | — | A window can open without exposing usable controls |
| Linux desktop with Avalonia, Uno, GirCore, Fyne, Gio, JavaFX or Compose, in Rust, C or C++, or a GNOME program in Python or JavaScript | **50%** | [Compatible starts](upstream-gaps.md#toolchains-and-build-tools). GirCore is not yet verified in Kiri | — | The window's controls are read and [not pressed](architecture/services/desktop-windows.md#limits-and-gaps) |
| **Native Android** | **0%** | — | — | [Gradle](reference/build-tools/gradle.md#in-the-pipeline) can index compatible Android projects with the SDK. No emulator or physical device runs. |
| Native iOS | **0%** | — | — | No iOS simulator or physical device runs |
| **Native Windows** | **0%** | — | — | The [Windows app](../README.md#install) hosts Daodan. Stack Analyzer recognizes Windows Forms (WinForms), WPF and WinUI. Kiri cannot drive those native apps: Daodan names a .NET program for Windows alone and says why it does not start it. |
| Native macOS | **0%** | — | — | Native macOS execution is outside the scope of the Linux container |
| Terminal UI | **0%** | — | — | No interactive terminal driver |

**Mobile web testing** runs the [Playwright profiles your project defines](architecture/steps/07-run-and-observe.md#mobile-web-testing).
A browser can emulate phone and tablet layouts. A native build needs a separate device test.
To check a user journey, assert the result in your test. [A recorded click](concepts/gaps.md#what-can-i-conclude)
alone cannot tell you whether the task succeeded or whether a person found the interface easy to use.

## Build tools

These percentages express the [existing 1–5 support scale](reference/build-tools/README.md#support-scale)
as a fraction of five. The level depends on the tool's role. For example, Helm earns 5/5 for offline rendering,
while the .NET SDK earns 5/5 for the C# build path. Package advisories are scored separately above.

| Role | 100% · level 5 | 80% · level 4 |
| --- | --- | --- |
| Node and monorepos | npm, pnpm, Yarn, Bun, TypeScript (tsc), Angular CLI, Nx, Turborepo, Lerna | — |
| Python | pip, Poetry, uv, tox | — |
| JVM | Maven, Gradle | Ant, sbt, Clojure CLI |
| Compilers and builds | .NET SDK (C#), Go, Cargo, CMake, Meson, Autotools, Bazel | Zig |
| Native packages | Conan, vcpkg | — |
| Task runners | Make, Just, Task, mise | — |
| Containers and deployment | Docker Compose, BuildKit, Helm, Kustomize, Skaffold, GitHub Actions, Forgejo Actions, Gitea Actions, GitLab CI, SourceHut Builds | — |

See [versions checked for each operation](upstream-gaps.md#toolchains-and-build-tools) alongside the
[tool cards](reference/build-tools/README.md#capability-matrix). The cards explain partial paths, including Bazel targets
and Ant classpaths. [Ninja, Vite, Webpack, cargo-nextest and the Python script runners Poe the Poet, Hatch, PDM, Taskipy and Pipenv](reference/build-tools/README.md#tools-without-a-card) run through
other tools and have no independent rating.

## Open work

The [roadmap](roadmap.md) and [dependency plan](plans/copertura-dipendenze.md) distinguish proposals from
current gaps. These items have no promised delivery dates.

| Area | Work still open |
| --- | --- |
| Version compatibility | Show the [result for each module](specs/proposed/compatibilita-versioni.md) in the App. Measure the [cases of the first group](../benchmarks/tool-coverage/version-support.md#result) that have no proof, then the other groups. Detect the releases to review automatically ([plan](plans/compatibilita-versioni.md)). |
| Android and Windows | Launch apps in isolation, operate controls and verify the resulting calls. This includes Android targets of Flutter, React Native, Expo, Compose and MAUI, plus WinForms, WPF, WinUI and UWP. |
| Apple and terminal UI | Native iOS and macOS execution is outside current scope. Interactive terminal control is deferred. |
| Package advisories | Prioritize Maven, NuGet and Go. Verify Conan, vcpkg and Ubuntu package revisions against the actual binaries. |
| Language tooling | Extend F#, Visual Basic, Scala, Clojure and Zig beyond build support. Add the missing analysis paths for SQL and PL/SQL. |
| Manifest support | Follow RubyGems, Bundler, Composer, Pub, Melos, SwiftPM, Mix and Hex from declarations to resolved versions and observed tests. |
| More environments | Resolve Deno and JSR, Cabal and Stack, Julia Pkg, Dune and opam, CRAN and renv. Assess Rebar3, CocoaPods and Carthage. |
| Python environments | Match Pipenv, PDM and Hatch environments to the run. Account for Conda and Mamba channels and builds. |
| Builds and delivery | Resolve Windows C++ projects, GitHub Actions, Terraform and Buf. Link container images and deployment profiles to the digests actually used. |
| System packages and SBOMs | Track distribution patches, native libraries and external binaries across Linux, macOS and Windows. Reconcile CycloneDX and SPDX with the analyzed revision. |

The registry also lists [entries without a detection rule](reference/stack-catalog.md#without-detection).
Their presence in the catalog carries no roadmap commitment.

[Back to Daodan](../README.md#what-you-get) · [How to interpret a gap](concepts/gaps.md) · [Benchmark results](../benchmarks/tool-coverage/README.md)
