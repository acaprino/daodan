# Supported technologies

[← Daodan](../README.md) · [Languages](#languages-and-runtimes) · [Frameworks](#frameworks-and-libraries) · [Devices](#interfaces-and-devices) · [Build tools](#build-tools) · [Open work](#open-work)

**Can I trace a .NET checkout from a button to the code behind it?** Daodan can index C#, record calls during
`dotnet test` and explore the web checkout. It cannot yet drive the same checkout in a native Android app.
The two interfaces can share code and still need different tests.

Compare percentages **within each table**. They count available capabilities. A score of 100% means all
listed capabilities have a supported path. Actual results vary by project, version and configuration.
See the [benchmarks](../benchmarks/README.md) for measured results.

[Open the filterable Excel catalog](reference/technology-support.xlsx) · [View the source registry](../daodan/data/service-registry.json)

## Languages and runtimes

Each filled column counts for **20%**. A dash means Daodan lacks that capability for this stack.
For example, C# scores **80%** because Daodan reads the code, restores packages, indexes calls and records
test execution. Local NuGet advisory checks are still missing.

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

Each check counts once when a supported path exists. For example, the JVM rows cover Java and Kotlin tests
in compatible builds. Their scores say nothing about driving an Android screen.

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

The [format register](../daodan/formats/data/file-formats.json) also recognizes files such as Ruby, PHP,
Dart, Elixir and Swift for stack detection. Pug and Jade are file-level entries. The stylesheet analyzer can
read Stylus files. See [format-specific limits](reference/languages.md#special-handling).

## Frameworks and libraries

Daodan checks two things in the [registry](../daodan/core/registry_build.py). Can Stack Analyzer identify
the technology? Does Daodan have a dedicated reader for its routes, templates or styles?
Each counts for **50%**. A reader covers the feature named below. Framework versions, native launch and
end-to-end behavior need separate checks.

| Technology | Coverage | What Daodan can identify |
| --- | ---: | --- |
| Next.js, Nuxt.js, SvelteKit | **100%** | Pages and routes from the framework's own tooling |
| React Router, Remix | **100%** | Routes from the router CLI |
| Angular | **100%** | Template events and their bindings |
| Astro | **100%** | Template events. A handler can still be unresolved. |
| Vue.js, Svelte, Tailwind | **100%** | Component styles or utility classes |
| ASP.NET Core, Blazor, .NET MAUI | **50%** | Stack identity. C# analysis is available separately. |
| Django, FastAPI, Flask, Express, Hono | **50%** | Stack identity. The shared Noir scanner can also find HTTP routes. |
| Spring Boot, Spring MVC, Quarkus, Ktor | **50%** | Stack identity. JVM indexing and recording depend on the language and build. |
| React, React Native, Android, Flutter, Jetpack Compose | **50%** | Stack identity. React Router has its own reader. Native launch is a separate capability. |

The registry lists **212 frameworks** and **217 libraries**. Eight frameworks and two libraries have
dedicated readers. Shared [route sources](architecture/steps/06-find-entry-points.md#route-sources) and
language analysis still work where applicable.

<details>
<summary>All 204 frameworks with detection only in the registry (50%)</summary>

**A–C** · Actix Web, AdonisJS, aiohttp, Alpine.js, Android, AngularJS, Api Platform, Apollo Server, appJar, ASP.NET Core, Assemble, Avalonia, Axum, Bevy, Blazor, Blitzjs, Bottle, Capacitor, Celery, Chi, Compose for Wear OS, Compose Multiplatform, Connect (RPC), Connect (Node.js), Cordova, CustomTkinter

**D–F** · Dash, Dear PyGui, Dioxus, Django, Django Channels, Django REST framework, Docsify, Docus, Docusaurus, Duende IdentityServer, Echo, egui, Electron, Element UI, Eleventy, ElysiaJS, Ember, Enaml, Expo, Express, ExUnit, FastAPI, FastEndpoints, Fastify, FastMCP, Fiber, Flask, Flet, Flutter, flutter_test, FreeSimpleGUI, FumaDocs

**G–K** · Gatsby, Gin, go-restful, Goji, Gooey, Gradio, Gridsome, GTK, guidata, guiqwt, guizero, HexoJS, Hono, Hugo, Inferno, Ink, Ionic, Iris, JavaFX, Jekyll, Jersey, Jetpack Compose, Kivy, KivyMD, Knockout, Koa, Kotlin Multiplatform, Ktor

**L–O** · LangChain4j, Laravel, Lit, Livewire, magicgui, MapKit, Martini, Materialize, Meteor, Metro, Micronaut, Middleman, Mithril, MkDocs, MudBlazor, MyBatis, NestJS, .NET Aspire, .NET MAUI, Netty, NiceGUI

**P–R** · Panel, Phaser, Phoenix, Phoenix LiveView, Pico CSS, Preact, proptest, Pyface, Pygubu, PyQt, PyQt-Fluent-Widgets, PyQtGraph, PySide, PySimpleGUI, pywebview, QtPy, Quarkus, Quarkus REST, Quarkus WebSockets Next, Qwik, React, React Native, RedwoodJs, Refine, Reflex, Remi, reveal.js, Rocket, Roq, rstest, Ruby on Rails

**S** · Scrapy, Shelf, Shiny, Shopify Hydrogen, Silex, Sinatra, Slate, Slim, Solid js, Sphinx, Spring AI, Spring AMQP, Spring Boot, Spring Boot Admin, Spring Cloud Config, Spring Cloud Gateway, Spring Cloud Netflix, Spring Data Elasticsearch, Spring Data JPA, Spring Data MongoDB, Spring Data Redis, Spring Framework, Spring MVC, Spring Security, Spring WebFlux, Starlette, Stencil, Stimulus, Strawberry GraphQL, Streamlit, superqt, SwiftUI, Symfony

**T–Z** · Tanstack Start, Tauri, test (Dart), Textual, tkcalendar, Tkinter, TkinterDnD2, tksheet, Toga, Tornado, TraitsUI, ttkbootstrap, ttkthemes, tui-rs, Twisted, UIKit, UmiJS, Uno Platform, UWP, VitePress, VuePress, Vuetify, Wagtail, Wails, Warp, Wasp, Windows Forms, WinUI, WPF, wxPython, Yew, Yii2, Zend Framework

</details>

<details>
<summary>All 215 libraries with detection only in the registry (50%)</summary>

**A–C** · Ant Design, Ant Design Icons, Apache Avro, Apache Beam, Apache Thrift, AriaKit UI, Ark UI, ArkType, Axios, Base UI, Basecoat, Bootstrap, Bootstrap Icons, Broadway, BullMQ, Bulma, Casbin, Catalyst, Cats, Chakra UI, Chart.js, clap, class-transformer, class-validator, Click, Cobra, CodeMirror, Coil, Compass

**D–F** · D3.js, daisyUI, dart_mappable, Dask, Diesel, Doctrine ORM, DOMPurify, dotenv, Drizzle ORM, Ecto, EffectJS, Element Plus, ELK.js, ent., Entity Framework Core, Expo Router, Exposed, Feather Icons, Fluent UI, flutter_rust_bridge, Font Awesome

**G–K** · GORM, graphql_client, gRPC, gRPC-Gateway, Headless UI, Hero UI, Heroicons, Hibernate, Hibernate Reactive, Horologist, HTMX, HTTPX, HugeIcons, Hyper, `_hyperscript`, Imago, Ionicons, Jackson, Jinja, JMS Serializer, Joi, jOOQ, jQuery, jQuery UI, JSON Schema, Json.NET, Juniper, Keras, keyring, Knex, Koin, kotlinx.html, kotlinx.serialization, Kysely

**L–O** · LangChain, Lexical Editor, LikeC4, LlamaIndex, Lodash, Lombok, Lord Icon, Lucide Icons, Mantine UI, MapStruct, Marked, marshmallow, Material Design Icons, Material UI, Matplotlib, MessagePack, MiniJinja, Mlflow, Mockall, Model Context Protocol SDK, Moment.js, Monaco Editor, Mongoose, Mono.Cecil, MUI Icons, NetworkX, ng-bootstrap, NumPy, Oban, ONNX, OpenAPI, OpenCV, OpenTelemetry

**P–R** · Panache, pandas, Passport, Pebble, Phosphor Icons, picocli, Pillow, Pinia, pino, Plotly, Polars, Prisma, Protocol Buffers, Pydantic, Pytorch, PyYAML, Qmgo, Qute, Radix Icons, Radix UI, Ratatui, Ray, React Bootstrap, React DOM, React Email, React Flow, React Hook Form, React Icons, React Native Elements, React Navigation, Reactstrap, Redux, Refena, Reka UI, Remix Icons, Remix Router, Remult, Requests, Resilience4j, Rich, Routerino, RQ

**S** · Sandpack, Sass parser, scikit-learn, SciPy, Seaborn, SeaORM, Sequel, Sequelize, Serde, serde_json, Shadcn, Sidekiq, Simple Icons, SmallRye Reactive Messaging, Socket.io, Solid Queue, spaCy, SQLAlchemy, SQLGlot, SQLModel, sqlx (Go), SQLx (Rust), styled-components, Superstruct

**T–Z** · Tabler, Tabler Icons, TanStack Router, tempfile, Tensorflow, testify, Testing Library, Thymeleaf, Tiptap, Tokio, Tree-sitter, Tree-sitter Language Pack, TRPC, ts-rest, Turbo, Twig, TypeBox, TypeORM, Typer, urfave/cli, urql, Valibot, Viper, Vue Router, WatermelonDB, webview2-com, Windows for Rust, wiremock, XGBoost, XState, YARP, Zod

</details>

## Interfaces and devices

These two checks count **50%** each. Can Daodan launch the interface in isolation? Can its built-in
explorer operate supported controls? Recognition alone earns no execution credit.

| Target | Coverage | Launch | Controls | Boundary |
| --- | ---: | --- | --- | --- |
| Web | **100%** | Chromium | Playwright | Accessible controls within [exploration limits](architecture/steps/07-run-and-observe.md#the-run) |
| Electron, Tauri desktop | **100%** | Electron, WebKitGTK | Playwright, Web Inspector | Desktop webviews only |
| Linux desktop with Tk, ttk, Qt 6 or GTK 3/4 | **100%** | Private display | Tk or AT-SPI | Only controls exposed to the [desktop readers](architecture/services/desktop-windows.md#readers) |
| Linux desktop with Kivy, Dear PyGui or PyQt5 wheels | **50%** | Compatible starts | — | A window can open without exposing usable controls |
| **Android native** | **0%** | — | — | Android targets can be detected. Emulator and device runs are pending. |
| **iOS native** | **0%** | — | — | No iOS simulator or physical device runs |
| Native Windows, macOS | **0%** | — | — | Running Daodan on Windows is separate from driving another Windows app |
| Terminal UI | **0%** | — | — | No interactive terminal driver |

**Mobile web testing** runs the [Playwright profiles your project defines](architecture/steps/07-run-and-observe.md#mobile-web-testing).
A browser can emulate phone and tablet layouts. An Android or iOS build still needs a native test.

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
| Containers and deployment | Docker Compose, BuildKit, Helm, Kustomize, Skaffold | — |

The [37 tool cards](reference/build-tools/README.md#capability-matrix) explain partial paths, including Bazel targets
and Ant classpaths. [Ninja, Vite and Webpack](reference/build-tools/README.md#tools-without-a-card) run through
other tools and have no independent rating.

## Open work

The [roadmap](roadmap.md) and [dependency plan](plans/copertura-dipendenze.md) distinguish proposals from
current gaps. These items have no promised delivery dates.

| Area | Work still open |
| --- | --- |
| Android and Windows | Launch apps in isolation, operate controls and verify the resulting calls. This includes Android targets of Flutter, React Native, Expo, Compose and MAUI, plus WinForms, WPF, WinUI and UWP. |
| Apple and terminal UI | Native iOS and macOS execution is outside current scope. Interactive terminal control is deferred. |
| Package advisories | Prioritize Maven, NuGet and Go. Verify Conan, vcpkg and Ubuntu package revisions against the actual binaries. |
| Language tooling | Extend F#, Visual Basic, Scala, Clojure and Zig beyond build support. Add the missing analysis paths for SQL and PL/SQL. |
| Manifest support | Follow RubyGems, Bundler, Composer, Pub, Melos, SwiftPM, Mix and Hex from declarations to resolved versions and observed tests. |
| More environments | Resolve Deno and JSR, Cabal and Stack, Julia Pkg, Dune and opam, CRAN and renv. Assess Rebar3, CocoaPods and Carthage. |
| Python environments | Match Pipenv, PDM and Hatch environments to the run. Account for Conda and Mamba channels and builds. |
| Builds and delivery | Resolve Windows C++ projects, GitHub Actions, Terraform and Buf. Link container images and deployment profiles to the digests actually used. |
| System packages and SBOMs | Track distribution patches, native libraries and external binaries across Linux, macOS and Windows. Reconcile CycloneDX and SPDX with the analyzed revision. |

**Catalog scope.** The [19 December 2026 snapshot](https://github.com/acaprino/daodan/blob/9f0f6942e6e62551b6af331f0e9ae1c6f86c5fea/daodan/data/service-registry.json) includes 2,685 entries.
Of these, 1,337 have a detection rule. The other 1,348 are catalog entries without a rule.
The [workbook](reference/technology-support.xlsx) lists both groups separately from the open work above.
Filter **Registry → Rule** to **No** to see entries without detection. Use **Open work** for proposals,
deferred targets and known gaps. A catalog entry alone carries no roadmap commitment.

[Back to Daodan](../README.md#what-you-get) · [How to interpret a gap](concepts/gaps.md) · [Benchmark results](../benchmarks/tool-coverage/README.md)
