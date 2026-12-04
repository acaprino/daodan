# axum (`axum`)

Written by `python tests/references/case_pages.py` from the references in `examples/axum/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/tokio-rs/axum |
| commit | 216d1aebdd00e94fcd0ca0af8561dcdc42a899de |
| licence | MIT |
| why | Dual virtual Rust Cargo workspace (5 core HTTP framework, server, and proc-macro crates plus a nested 55-crate examples workspace) exercising workspace-inherited MSRV and lints, mutual workspace dev-dependencies, target-gated wasm32 dependencies, compile-time include_str! markdown docs, pinned nightly trybuild UI snapshot tests, git symlinks, and multi-tool CI validation (cargo-hack, cargo-deny, cargo-check-external-types, release-plz). |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 27 |
| flows | 9 |
| flow steps | 35 |
| modules | 6 |
| entry points | 19 |
| routes joined to callers | 0 |
| external calls | 0 |
| stores | 0 |
| declared commands | 22 |
| proposed commands | 0 |
| environment variables | 9 |
| of which secret | 1 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| axum | altro |  |  | Ergonomic, modular asynchronous HTTP routing, extraction, middleware, and server library suite for Rust (axum, axum-core, axum-extra, axum-macros, tower-serve) plus standalone example applications. | . | `[{"at": "Cargo.toml:2", "has": "members = [\"axum\", \"axum-*\", \"tower-serve\"]"}, {"at": "axum/Cargo.toml:2", "has": "name = \"axum\""}]` |  |  |  |  |  |
| Core primitives (axum-core) | altro |  | axum | Foundational workspace crate defining axum's boxed HTTP body, opaque error wrapper, request extraction traits, default body limits, and response conversion traits. | axum-core | `[{"at": "axum-core/Cargo.toml:9", "has": "name = \"axum-core\""}, {"at": "axum-core/src/lib.rs:26", "has": "pub mod body;"}]` |  |  |  |  |  |
| HTTP body and error types | altro |  | Core primitives (axum-core) | Type-erased http_body::Body wrapper (Body) and boxed Send + Sync error type (Error) shared across axum crates. | axum-core/src/body.rs, axum-core/src/body/unknown.rs, axum-core/src/error.rs | `[{"at": "axum-core/src/body.rs:42", "has": "pub struct Body(BoxBody);"}, {"at": "axum-core/src/error.rs:6", "has": "pub struct Error {"}]` |  |  |  |  |  |
| Extraction traits and body limits | altro |  | Core primitives (axum-core) | FromRequest, FromRequestParts, FromRef, DefaultBodyLimit, RequestExt, and RequestPartsExt traits and rejection types. | axum-core/src/extract, axum-core/src/ext_traits | `[{"at": "axum-core/src/extract/mod.rs:55", "has": "pub trait FromRequestParts<S>: Sized {"}, {"at": "axum-core/src/extract/default_body_limit.rs:78", "has": "pub struct DefaultBodyLimit {"}]` |  |  |  |  |  |
| Response conversion traits | altro |  | Core primitives (axum-core) | IntoResponse, IntoResponseParts, and AppendHeaders traits converting handler values and rejections into HTTP responses. | axum-core/src/response | `[{"at": "axum-core/src/response/into_response.rs:115", "has": "pub trait IntoResponse {"}, {"at": "axum-core/src/response/into_response_parts.rs:76", "has": "pub trait IntoResponseParts {"}]` |  |  |  |  |  |
| HTTP framework (axum) | altro |  | axum | Main web framework crate providing radix-tree routing, Tower-compatible handlers and middleware, built-in extractors and responders, WebSockets, SSE, and serve re-exports. | axum | `[{"at": "axum/Cargo.toml:2", "has": "name = \"axum\""}, {"at": "axum/src/lib.rs:586", "has": "pub use self::routing::Router;"}]` |  |  |  |  |  |
| Router and method dispatch | altro |  | HTTP framework (axum) | PathRouter backed by matchit::Router, MethodRouter HTTP-verb dispatch, nesting, merging, fallbacks, state binding, and Tower Service implementation for Router. | axum/src/routing, axum/src/boxed.rs, axum/src/service_ext.rs, axum/src/util.rs | `[{"at": "axum/src/routing/mod.rs:90", "has": "pub struct Router<S = ()> {"}, {"at": "axum/src/routing/path_router.rs:16", "has": "pub(super) struct PathRouter<S> {"}]` |  |  |  |  |  |
| Handlers and middleware | altro |  | HTTP framework (axum) | Async function Handler trait and HandlerService adapter, from_fn/from_extractor/map_request/map_response Tower layers, HandleErrorLayer, and Extension. | axum/src/handler, axum/src/middleware, axum/src/error_handling, axum/src/extension.rs | `[{"at": "axum/src/handler/mod.rs:148", "has": "pub trait Handler<T, S>: Clone + Send + Sync + Sized + 'static {"}, {"at": "axum/src/middleware/from_fn.rs:164", "has": "pub fn from_fn_with_state<F, S, T>(state: S, f: F) -> FromFnLayer<F, S, T> {"}]` |  |  |  |  |  |
| Built-in extractors and responders | altro |  | HTTP framework (axum) | Feature-gated extractors and responders including Path, Query, State, Json, Form, Multipart, WebSocketUpgrade, Sse, Redirect, MatchedPath, and OriginalUri. | axum/src/extract, axum/src/json.rs, axum/src/form.rs, axum/src/response, axum/src/body | `[{"at": "axum/src/json.rs:97", "has": "pub struct Json<T>(pub T);"}, {"at": "axum/src/extract/ws.rs:183", "has": "pub struct WebSocketUpgrade<F = DefaultOnFailedUpgrade> {"}]` |  |  |  |  |  |
| Serve re-export and benchmark harness | altro |  | HTTP framework (axum) | Re-export of tower_serve under axum::serve, private reqwest-backed TestClient helpers, panic-location integration test, and rewrk HTTP benchmark runner. | axum/src/serve.rs, axum/benches, axum/src/test_helpers, axum/tests | `[{"at": "axum/src/serve.rs:3", "has": "pub use tower_serve::{"}, {"at": "axum/benches/benches.rs:15", "has": "fn main() {"}]` |  |  |  |  |  |
| HTTP server runner (tower-serve) | servizio o API |  | axum | Standalone workspace crate serving Tower services over HTTP/1 and HTTP/2 via hyper-util and Tokio listeners with graceful shutdown and connection limits. | tower-serve | `[{"at": "tower-serve/Cargo.toml:2", "has": "name = \"tower-serve\""}, {"at": "tower-serve/src/serve.rs:107", "has": "pub fn serve<L, M, S, B>(listener: L, make_service: M) -> Serve<L, M, S, B, TokioExecutor>"}]` |  |  |  |  |  |
| Listener abstraction and connection limiter | altro |  | HTTP server runner (tower-serve) | Listener and ListenerExt traits for TCP/Unix listeners, IO tapping (TapIo), and semaphore-based concurrent connection limiting (ConnLimiter). | tower-serve/src/listener.rs | `[{"at": "tower-serve/src/listener.rs:16", "has": "pub trait Listener: Send + 'static {"}, {"at": "tower-serve/src/listener.rs:135", "has": "pub struct ConnLimiter<T> {"}]` |  |  |  |  |  |
| Hyper connection server and graceful shutdown | servizio o API |  | HTTP server runner (tower-serve) | Accept loop, TowerToHyperService bridge wrapping Incoming bodies in axum_core::Body, HTTP/1 and HTTP/2 upgrade handling, connection age limits, and graceful shutdown. | tower-serve/src/serve.rs | `[{"at": "tower-serve/src/serve.rs:379", "has": "pub struct Serve<L, M, S, B, E = TokioExecutor> {"}, {"at": "tower-serve/src/serve.rs:593", "has": "pub struct WithGracefulShutdown<L, M, S, F, B, E = TokioExecutor> {"}]` |  |  |  |  |  |
| Procedural macros (axum-macros) | altro |  | axum | Proc-macro workspace crate providing compile-time diagnostics and derives for axum handlers, middleware, extractors, state refs, and typed paths. | axum-macros | `[{"at": "axum-macros/Cargo.toml:9", "has": "name = \"axum-macros\""}, {"at": "axum-macros/Cargo.toml:18", "has": "proc-macro = true"}]` |  |  |  |  |  |
| Diagnostic and derive macro expanders | altro |  | Procedural macros (axum-macros) | Proc-macro implementations for #[debug_handler], #[debug_middleware], #[derive(FromRequest)], #[derive(FromRequestParts)], #[derive(FromRef)], and #[derive(TypedPath)]. | axum-macros/src | `[{"at": "axum-macros/src/lib.rs:576", "has": "pub fn debug_handler(_attr: TokenStream, input: TokenStream) -> TokenStream {"}, {"at": "axum-macros/src/lib.rs:664", "has": "pub fn derive_typed_path(input: TokenStream) -> TokenStream {"}]` |  |  |  |  |  |
| Macro UI test suite | altro |  | Procedural macros (axum-macros) | Nightly trybuild compile-pass and compile-fail diagnostic snapshot suite pinned via axum-macros/rust-toolchain. | axum-macros/tests, axum-macros/rust-toolchain | `[{"at": "axum-macros/src/lib.rs:800", "has": "let t = trybuild::TestCases::new();"}, {"at": "axum-macros/rust-toolchain:1", "has": "nightly-2026-05-04"}]` |  |  |  |  |  |
| Extra utilities (axum-extra) | altro |  | axum | Companion crate offering feature-gated cookies, typed headers, typed routing, protobuf, JSON lines, file range streaming, caching, and handler combinators. | axum-extra | `[{"at": "axum-extra/Cargo.toml:9", "has": "name = \"axum-extra\""}, {"at": "axum-extra/src/lib.rs:45", "has": "pub mod body;"}]` |  |  |  |  |  |
| Typed routing and resource helpers | altro |  | Extra utilities (axum-extra) | TypedPath and RouterExt typed route registration, REST Resource builder, Handler Or fallback combinator, option_layer, and Either extractor/responder. | axum-extra/src/routing, axum-extra/src/handler, axum-extra/src/middleware.rs, axum-extra/src/either.rs | `[{"at": "axum-extra/src/routing/mod.rs:119", "has": "pub trait RouterExt<S>: sealed::Sealed {"}, {"at": "axum-extra/src/routing/resource.rs:36", "has": "pub struct Resource<S = ()> {"}]` |  |  |  |  |  |
| Cookies, typed headers, and extra extractors | altro |  | Extra utilities (axum-extra) | CookieJar, SignedCookieJar, PrivateCookieJar, TypedHeader, Protobuf, JsonLines, Cached, WithRejection, AsyncReadBody, and streaming Multipart extractors. | axum-extra/src/extract, axum-extra/src/typed_header.rs, axum-extra/src/protobuf.rs, axum-extra/src/json_lines.rs, axum-extra/src/body | `[{"at": "axum-extra/src/extract/cookie/mod.rs:100", "has": "pub struct CookieJar {"}, {"at": "axum-extra/src/typed_header.rs:55", "has": "pub struct TypedHeader<T>(pub T);"}]` |  |  |  |  |  |
| File streaming and extra responders | altro |  | Extra utilities (axum-extra) | FileStream range-capable file responder, Attachment, ContentDisposition, ErasedJson, ErrorResponse, and Multipart response helpers. | axum-extra/src/response, axum-extra/test_files | `[{"at": "axum-extra/src/response/file_stream.rs:59", "has": "pub struct FileStream<S> {"}, {"at": "axum-extra/src/response/file_stream.rs:226", "has": "let file = File::open(path).await?;"}]` |  |  |  |  |  |
| Example applications | altro |  | axum | Standalone nested Cargo workspace of 55 runnable example binaries demonstrating routing, extractors, middleware, TLS, WebSockets, SSE, databases, OAuth, JWT, and WebAssembly. | examples | `[{"at": "examples/Cargo.toml:2", "has": "members = [\"*\"]"}, {"at": "examples/simple-router-wasm/src/main.rs:41", "has": "async fn app(request: Request<String>) -> Response {"}]` |  |  |  |  |  |
| Application developer | attore | external |  | Rust developer building HTTP services with axum crates, invoking proc macros, and running tests or benchmarks. |  | `[{"at": "axum/src/lib.rs:586", "has": "pub use self::routing::Router;"}]` | axum/src/lib.rs:586, axum/benches/benches.rs:15 |  |  |  |  |
| HTTP client | attore | external |  | Remote HTTP/1.1, HTTP/2, or WebSocket client connecting to an axum server served through tower-serve. |  | `[{"at": "tower-serve/src/serve.rs:530", "has": "let (io, remote_addr) = listener.accept().await;"}]` | tower-serve/src/serve.rs:530, axum/src/extract/ws.rs:491 |  |  |  |  |
| Host filesystem | filesystem | external |  | Local disk filesystem opened by axum_extra::response::FileStream (try_range_response / from_path) to stream files in HTTP responses. |  | `[{"at": "axum-extra/src/response/file_stream.rs:226", "has": "let file = File::open(path).await?;"}]` | axum-extra/src/response/file_stream.rs:226 |  |  |  |  |
| Github Actions | servizio o API | external |  | CI/CD platform running clippy, rustfmt, rustdoc, cargo-hack, cargo-deny, cross-target checks, test matrices, and release-plz. |  | `[{"at": ".github/workflows/CI.yml:1", "has": "name: CI"}, {"at": ".github/workflows/release-plz.yml:1", "has": "name: Release-plz"}]` | .github/workflows/CI.yml:1, .github/workflows/release-plz.yml:1 | github.actions | provider | continuous integration and automated release runner | GitHub-hosted workflow execution on push and pull request |
| GitHub | servizio o API | external |  | Source hosting platform triggering CI/release workflows and hosting release pull requests created by release-plz. |  | `[{"at": ".github/workflows/release-plz.yml:55", "has": "command: release-pr"}]` | .github/workflows/CI.yml:7, .github/workflows/release-plz.yml:55 | github | provider | source repository and release pull request host | repository events and GitHub API via release-plz |
| crates.io | servizio o API | external |  | Public Rust crate registry where release-plz publishes axum, axum-core, axum-extra, axum-macros, and tower-serve. |  | `[{"at": ".github/workflows/release-plz.yml:34", "has": "command: release"}]` | .github/workflows/release-plz.yml:34 | crates-io | provider | Rust crate package registry | automated crate publishing via release-plz |

## 4. Flows

### HTTP request routing and handler execution

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | HTTP client, Listener abstraction and connection limiter, Hyper connection server and graceful shutdown, HTTP body and error types, Router and method dispatch, Handlers and middleware, Extraction traits and body limits, Response conversion traits |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | HTTP client | opens a TCP/Unix connection and sends an HTTP/1.1 or HTTP/2 request |

**Effects**

| node | what |
| --- | --- |
| HTTP client | receives the serialized HTTP response returned by the matched handler |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | HTTP client | Listener abstraction and connection limiter | incoming network connection | attiva | tower-serve/src/serve.rs:530 | let (io, remote_addr) = listener.accept().await; |
| 2 | Listener abstraction and connection limiter | Hyper connection server and graceful shutdown | accepted IO stream and remote address | trasferisce | tower-serve/src/serve.rs:531 | handle_connection( |
| 3 | Hyper connection server and graceful shutdown | HTTP body and error types | hyper Incoming stream wrapped into axum_core::body::Body | chiama | tower-serve/src/serve.rs:809 | .map_request(\|req: Request<Incoming>\| req.map(Body::new)); |
| 4 | Hyper connection server and graceful shutdown | Router and method dispatch | HTTP request forwarded via TowerToHyperService | chiama | tower-serve/src/serve.rs:827 | let mut conn = pin!(builder.serve_connection_with_upgrades(io, hyper_service)); |
| 5 | Router and method dispatch | Handlers and middleware | matched route request and router state | chiama | axum/src/routing/path_router.rs:366 | Ok(method_router.call_with_state(req, state)) |
| 6 | Handlers and middleware | Extraction traits and body limits | request parts, body, and state for typed extraction | chiama | axum/src/handler/mod.rs:242 | let $ty = match $ty::from_request_parts(&mut parts, &state).await { |
| 7 | Handlers and middleware | Response conversion traits | handler return value or extraction rejection | chiama | axum/src/handler/mod.rs:255 | self($($ty,)* $last,).await.into_response() |
| 8 | Hyper connection server and graceful shutdown | HTTP client | serialized HTTP response | trasferisce | tower-serve/src/serve.rs:827 | builder.serve_connection_with_upgrades(io, hyper_service) |

### Middleware wrapping and extractor execution

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Application developer, Router and method dispatch, Handlers and middleware, Extraction traits and body limits, Response conversion traits |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Application developer | attaches an async function or extractor middleware layer to a Router |

**Effects**

| node | what |
| --- | --- |
| Response conversion traits | produces the final or short-circuited HTTP response |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application developer | Router and method dispatch | from_fn_with_state layer registration on Router | chiama | axum/src/middleware/from_fn.rs:164 | pub fn from_fn_with_state<F, S, T>(state: S, f: F) -> FromFnLayer<F, S, T> { |
| 2 | Router and method dispatch | Handlers and middleware | incoming Request passed into FromFn Tower service | chiama | axum/src/middleware/from_fn.rs:283 | fn call(&mut self, req: Request) -> Self::Future { |
| 3 | Handlers and middleware | Extraction traits and body limits | request parts and middleware state | chiama | axum/src/middleware/from_fn.rs:293 | let $ty = match $ty::from_request_parts(&mut parts, &state).await { |
| 4 | Handlers and middleware | Response conversion traits | middleware output or extraction rejection | chiama | axum/src/middleware/from_fn.rs:295 | Err(rejection) => return rejection.into_response(), |

### WebSocket connection upgrade

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | HTTP client, Built-in extractors and responders, Extraction traits and body limits |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | HTTP client | sends an HTTP Upgrade: websocket handshake request |

**Effects**

| node | what |
| --- | --- |
| HTTP client | upgrades to a bidirectional WebSocket stream |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | HTTP client | Built-in extractors and responders | HTTP WebSocket upgrade handshake headers | chiama | axum/src/extract/ws.rs:491 | impl<S> FromRequestParts<S> for WebSocketUpgrade<DefaultOnFailedUpgrade> |
| 2 | Built-in extractors and responders | Extraction traits and body limits | header validation via FromRequestParts | usa | axum/src/extract/ws.rs:491 | impl<S> FromRequestParts<S> for WebSocketUpgrade<DefaultOnFailedUpgrade> |
| 3 | Built-in extractors and responders | HTTP client | 101 Switching Protocols response and upgraded WebSocketStream | trasferisce | axum/src/extract/ws.rs:418 | WebSocketStream::from_raw_socket(upgraded, protocol::Role::Server, Some(config)) |

### Typed route registration and cookie extraction

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Application developer, Diagnostic and derive macro expanders, Typed routing and resource helpers, Router and method dispatch, Cookies, typed headers, and extra extractors, Response conversion traits |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Application developer | derives TypedPath and registers a typed handler using CookieJar |

**Effects**

| node | what |
| --- | --- |
| Response conversion traits | appends Set-Cookie response headers alongside the handler response |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application developer | Diagnostic and derive macro expanders | struct annotated with #[derive(TypedPath)] | chiama | axum-macros/src/lib.rs:664 | pub fn derive_typed_path(input: TokenStream) -> TokenStream { |
| 2 | Diagnostic and derive macro expanders | Typed routing and resource helpers | generated TypedPath implementation | chiama | axum-extra/src/routing/mod.rs:295 | fn typed_get<H, T, P>(self, handler: H) -> Self |
| 3 | Typed routing and resource helpers | Router and method dispatch | compile-time P::PATH registered on axum::Router | chiama | axum-extra/src/routing/mod.rs:301 | self.route(P::PATH, axum::routing::get(handler)) |
| 4 | Router and method dispatch | Cookies, typed headers, and extra extractors | Cookie header extracted into CookieJar | chiama | axum-extra/src/extract/cookie/mod.rs:104 | impl<S> FromRequestParts<S> for CookieJar |
| 5 | Cookies, typed headers, and extra extractors | Response conversion traits | Set-Cookie response header updates | chiama | axum-extra/src/extract/cookie/mod.rs:216 | impl IntoResponseParts for CookieJar { |

### File range streaming response

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Host filesystem, File streaming and extra responders, Response conversion traits |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Host filesystem | file bytes read from disk by FileStream::try_range_response |

**Effects**

| node | what |
| --- | --- |
| Response conversion traits | streams the opened file as an HTTP response body |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Host filesystem | File streaming and extra responders | file handle and byte chunks opened from disk | legge | axum-extra/src/response/file_stream.rs:226 | let file = File::open(path).await?; |
| 2 | File streaming and extra responders | Response conversion traits | FileStream converted via IntoResponse | chiama | axum-extra/src/response/file_stream.rs:398 | impl<S> IntoResponse for FileStream<S> |

### Compile-time handler diagnostics and UI testing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, tecnico |
| nodes | Application developer, Diagnostic and derive macro expanders, Macro UI test suite |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Application developer | annotates handlers with #[debug_handler] or runs nightly trybuild tests |

**Effects**

| node | what |
| --- | --- |
| Diagnostic and derive macro expanders | emits actionable compile-time diagnostics verified against .stderr snapshots |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application developer | Diagnostic and derive macro expanders | handler item passed to #[debug_handler] | chiama | axum-macros/src/lib.rs:576 | pub fn debug_handler(_attr: TokenStream, input: TokenStream) -> TokenStream { |
| 2 | Application developer | Macro UI test suite | cargo test invocation in axum-macros | attiva | .github/workflows/CI.yml:121 | run: cargo test |
| 3 | Macro UI test suite | Diagnostic and derive macro expanders | pass/fail UI test compilation via trybuild | chiama | axum-macros/src/lib.rs:800 | let t = trybuild::TestCases::new(); |

### HTTP server benchmark execution

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Application developer, Serve re-export and benchmark harness, Hyper connection server and graceful shutdown, Router and method dispatch |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Application developer | runs the axum rewrk HTTP benchmark binary |

**Effects**

| node | what |
| --- | --- |
| Hyper connection server and graceful shutdown | serves benchmark routers over localhost for rewrk load testing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application developer | Serve re-export and benchmark harness | cargo bench execution | attiva | axum/benches/benches.rs:15 | fn main() { |
| 2 | Serve re-export and benchmark harness | Router and method dispatch | benchmark Router construction | chiama | axum/benches/benches.rs:22 | benchmark("minimal").run(Router::new); |
| 3 | Serve re-export and benchmark harness | Hyper connection server and graceful shutdown | local HTTP server started via axum::serve | chiama | axum/benches/benches.rs:168 | rt.block_on(axum::serve(listener, app).into_future()); |

### Continuous integration validation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Github Actions, HTTP framework (axum), Macro UI test suite, Example applications |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push to main/v0.* or pull request event |

**Effects**

| node | what |
| --- | --- |
| HTTP framework (axum) | verified across clippy, rustfmt, rustdoc, cargo-hack, cargo-deny, external-types, MSRV, and cross targets |
| Macro UI test suite | verified on pinned nightly Rust toolchain |
| Example applications | verified with clippy, rustfmt, cargo test, and wasm32-unknown-unknown check |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Github Actions | push and pull_request workflow trigger | attiva | .github/workflows/CI.yml:7 | on: |
| 2 | Github Actions | HTTP framework (axum) | clippy, rustfmt, cargo-hack, cargo-deny, and workspace cargo test runs | chiama | .github/workflows/CI.yml:102 | run: cargo test --locked --workspace --all-features --all-targets --manifest-path ${{ matrix.workspace }}/Cargo.toml |
| 3 | Github Actions | Macro UI test suite | nightly trybuild test run in axum-macros | chiama | .github/workflows/CI.yml:121 | run: cargo test |
| 4 | Github Actions | Example applications | examples workspace test matrix and wasm32-unknown-unknown cargo check | chiama | .github/workflows/CI.yml:198 | --manifest-path ./examples/simple-router-wasm/Cargo.toml |

### Automated crate release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Github Actions, crates.io |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push to main or v0.8.x on tokio-rs/axum |

**Effects**

| node | what |
| --- | --- |
| GitHub | opens or updates release pull request via release-plz |
| crates.io | publishes updated workspace crates |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Github Actions | push trigger on main or v0.8.x | attiva | .github/workflows/release-plz.yml:3 | on: |
| 2 | Github Actions | GitHub | release pull request via release-plz release-pr | chiama | .github/workflows/release-plz.yml:55 | command: release-pr |
| 3 | Github Actions | crates.io | crate package publication via release-plz release | trasferisce | .github/workflows/release-plz.yml:34 | command: release |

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
| cargo-crate | axum | axum/Cargo.toml |
| cargo-crate | axum-core | axum-core/Cargo.toml |
| cargo-crate | axum-extra | axum-extra/Cargo.toml |
| cargo-crate | axum-macros | axum-macros/Cargo.toml |
| cargo-crate | tower-serve | tower-serve/Cargo.toml |
| cargo-crate | examples/anyhow-error-response | examples/anyhow-error-response/Cargo.toml |
| cargo-crate | examples/auto-reload | examples/auto-reload/Cargo.toml |
| cargo-crate | examples/chat | examples/chat/Cargo.toml |
| cargo-crate | examples/compression | examples/compression/Cargo.toml |
| cargo-crate | examples/consume-body-in-extractor-or-middleware | examples/consume-body-in-extractor-or-middleware/Cargo.toml |
| cargo-crate | examples/cors | examples/cors/Cargo.toml |
| cargo-crate | examples/customize-extractor-error | examples/customize-extractor-error/Cargo.toml |
| cargo-crate | examples/customize-path-rejection | examples/customize-path-rejection/Cargo.toml |
| cargo-crate | examples/dependency-injection | examples/dependency-injection/Cargo.toml |
| cargo-crate | examples/diesel-async-postgres | examples/diesel-async-postgres/Cargo.toml |
| cargo-crate | examples/diesel-postgres | examples/diesel-postgres/Cargo.toml |
| cargo-crate | examples/error-handling | examples/error-handling/Cargo.toml |
| cargo-crate | examples/form | examples/form/Cargo.toml |
| cargo-crate | examples/global-404-handler | examples/global-404-handler/Cargo.toml |
| cargo-crate | examples/graceful-shutdown | examples/graceful-shutdown/Cargo.toml |
| cargo-crate | examples/handle-head-request | examples/handle-head-request/Cargo.toml |
| cargo-crate | examples/hello-world | examples/hello-world/Cargo.toml |
| cargo-crate | examples/http-proxy | examples/http-proxy/Cargo.toml |
| cargo-crate | examples/jwt | examples/jwt/Cargo.toml |
| cargo-crate | examples/key-value-store | examples/key-value-store/Cargo.toml |
| cargo-crate | examples/low-level-native-tls | examples/low-level-native-tls/Cargo.toml |
| cargo-crate | examples/low-level-openssl | examples/low-level-openssl/Cargo.toml |
| cargo-crate | examples/low-level-rustls | examples/low-level-rustls/Cargo.toml |
| cargo-crate | examples/mongodb | examples/mongodb/Cargo.toml |
| cargo-crate | examples/multipart-form | examples/multipart-form/Cargo.toml |
| cargo-crate | examples/oauth | examples/oauth/Cargo.toml |
| cargo-crate | examples/parse-body-based-on-content-type | examples/parse-body-based-on-content-type/Cargo.toml |
| cargo-crate | examples/print-request-response | examples/print-request-response/Cargo.toml |
| cargo-crate | examples/prometheus-metrics | examples/prometheus-metrics/Cargo.toml |
| cargo-crate | examples/readme | examples/readme/Cargo.toml |
| cargo-crate | examples/request-id | examples/request-id/Cargo.toml |
| cargo-crate | examples/reqwest-response | examples/reqwest-response/Cargo.toml |
| cargo-crate | examples/reverse-proxy | examples/reverse-proxy/Cargo.toml |
| cargo-crate | examples/routes-and-handlers-close-together | examples/routes-and-handlers-close-together/Cargo.toml |
| cargo-crate | examples/serve-with-hyper | examples/serve-with-hyper/Cargo.toml |
| cargo-crate | examples/simple-router-wasm | examples/simple-router-wasm/Cargo.toml |
| cargo-crate | examples/sqlx-postgres | examples/sqlx-postgres/Cargo.toml |
| cargo-crate | examples/sse | examples/sse/Cargo.toml |
| cargo-crate | examples/static-file-server | examples/static-file-server/Cargo.toml |
| cargo-crate | examples/stream-to-file | examples/stream-to-file/Cargo.toml |
| cargo-crate | examples/templates-minijinja | examples/templates-minijinja/Cargo.toml |
| cargo-crate | examples/templates | examples/templates/Cargo.toml |
| cargo-crate | examples/testing-websockets | examples/testing-websockets/Cargo.toml |
| cargo-crate | examples/testing | examples/testing/Cargo.toml |
| cargo-crate | examples/tls-graceful-shutdown | examples/tls-graceful-shutdown/Cargo.toml |
| cargo-crate | examples/tls-rustls | examples/tls-rustls/Cargo.toml |
| cargo-crate | examples/todos | examples/todos/Cargo.toml |
| cargo-crate | examples/tokio-postgres | examples/tokio-postgres/Cargo.toml |
| cargo-crate | examples/tokio-redis | examples/tokio-redis/Cargo.toml |
| cargo-crate | examples/tracing-aka-logging | examples/tracing-aka-logging/Cargo.toml |
| cargo-crate | examples/unix-domain-socket | examples/unix-domain-socket/Cargo.toml |
| cargo-crate | examples/validator | examples/validator/Cargo.toml |
| cargo-crate | examples/versioning | examples/versioning/Cargo.toml |
| cargo-crate | examples/websockets-http2 | examples/websockets-http2/Cargo.toml |
| cargo-crate | examples/websockets | examples/websockets/Cargo.toml |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies |
| --- | --- | --- | --- | --- | --- | --- | --- |
| axum | axum | cargo | axum/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.85", "declared_in": "Cargo.toml:6"}]` | cargo, http, hyper, matchit, multer, rust, serde, serde_json, tokio, tokio-tungstenite, tower, tower-http, tracing |
| axum-core | axum-core | cargo | axum-core/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.85", "declared_in": "Cargo.toml:6"}]` | bytes, cargo, http, http-body, rust, tower, tracing |
| axum-extra | axum-extra | cargo | axum-extra/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.85", "declared_in": "Cargo.toml:6"}]` | cargo, cookie, headers, http, multer, prost, rust, serde, serde_json, tokio, tower, tracing |
| axum-macros | axum-macros | cargo | axum-macros/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.85", "declared_in": "Cargo.toml:6"}, {"tool": "rust", "version": "nightly-2026-05-04", "declared_in": "axum-macros/rust-toolchain:1"}]` | cargo, proc-macro2, quote, rust, syn, trybuild |
| tower-serve | tower-serve | cargo | tower-serve/Cargo.toml | Cargo.lock | rust | `[{"tool": "rust", "version": "1.85", "declared_in": "Cargo.toml:6"}]` | cargo, http, hyper, hyper-util, rust, tokio, tower, tracing |
|  | examples | cargo | examples/Cargo.toml | examples/Cargo.lock | rust, html, javascript, sql, jinja | `[{"tool": "rust", "version": "1.75", "declared_in": "examples/Cargo.toml:8"}]` | axum, cargo, rust, tokio, tower, tower-http, tracing, wasm |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| cargo-dependency | axum | axum-core | axum/Cargo.toml:111 |
| cargo-optional-dependency | axum | axum-macros | axum/Cargo.toml:131 |
| cargo-optional-dependency | axum | tower-serve | axum/Cargo.toml:144 |
| cargo-dev-dependency | axum | axum-extra | axum/Cargo.toml:187 |
| cargo-dev-dependency | axum | axum-macros | axum/Cargo.toml:188 |
| cargo-dev-dependency | axum-core | axum | axum-core/Cargo.toml:54 |
| cargo-dev-dependency | axum-core | axum-extra | axum-core/Cargo.toml:55 |
| cargo-dev-dependency | axum-core | axum-macros | axum-core/Cargo.toml:56 |
| cargo-dependency | axum-extra | axum-core | axum-extra/Cargo.toml:101 |
| cargo-optional-dependency | axum-extra | axum | axum-extra/Cargo.toml:114 |
| cargo-optional-dependency | axum-extra | axum-macros | axum-extra/Cargo.toml:115 |
| cargo-dev-dependency | axum-extra | axum | axum-extra/Cargo.toml:145 |
| cargo-dev-dependency | axum-extra | axum-macros | axum-extra/Cargo.toml:146 |
| cargo-dev-dependency | axum-macros | axum | axum-macros/Cargo.toml:35 |
| cargo-dev-dependency | axum-macros | axum-extra | axum-macros/Cargo.toml:36 |
| cargo-optional-dependency | tower-serve | axum-core | tower-serve/Cargo.toml:49 |
| cargo-dev-dependency | tower-serve | axum | tower-serve/Cargo.toml:68 |
| cargo-dependency | examples | axum | examples/simple-router-wasm/Cargo.toml:13 |
| cargo-dependency | examples | axum-extra | examples/simple-router-wasm/Cargo.toml:16 |

## 8. External services and projects

| type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- |
| servizio o API | .github/workflows/CI.yml:1, .github/workflows/release-plz.yml:1 | github.actions | .github/workflows/CI.yml:15, .github/workflows/release-plz.yml:11 |  |
| servizio o API | axum/Cargo.toml:12, .github/workflows/release-plz.yml:55 | github | .github/workflows/release-plz.yml:55 | https://github.com/tokio-rs/axum |
| servizio o API | .github/workflows/release-plz.yml:34 | crates-io | .github/workflows/release-plz.yml:34 |  |

## 9. Entry points

### main

| kind | module | binary | symbol | at |
| --- | --- | --- | --- | --- |
| benchmark | axum | benches | axum/benches/benches.rs::main | axum/benches/benches.rs:15 |
| example | examples | example-simple-router-wasm | examples/simple-router-wasm/src/main.rs::main | examples/simple-router-wasm/src/main.rs:31 |

### proc_macro

| name | module | symbol | at |
| --- | --- | --- | --- |
| debug_handler | axum-macros | axum-macros/src/lib.rs::debug_handler | axum-macros/src/lib.rs:576 |
| debug_middleware | axum-macros | axum-macros/src/lib.rs::debug_middleware | axum-macros/src/lib.rs:632 |
| FromRequest | axum-macros | axum-macros/src/lib.rs::derive_from_request | axum-macros/src/lib.rs:376 |
| FromRequestParts | axum-macros | axum-macros/src/lib.rs::derive_from_request_parts | axum-macros/src/lib.rs:425 |
| FromRef | axum-macros | axum-macros/src/lib.rs::derive_from_ref | axum-macros/src/lib.rs:714 |
| TypedPath | axum-macros | axum-macros/src/lib.rs::derive_typed_path | axum-macros/src/lib.rs:664 |

### test

| kind | module | at |
| --- | --- | --- |
| integration | axum | axum/tests/panic_location.rs:11 |
| unit | axum | axum/src/routing/tests/mod.rs:49 |
| unit | axum-core | axum-core/src/body.rs:241 |
| unit | axum-extra | axum-extra/src/extract/cookie/mod.rs:242 |
| integration | axum-macros | axum-macros/src/debug_handler.rs:882 |
| integration | axum-macros | axum-macros/src/lib.rs:796 |
| unit | tower-serve | tower-serve/src/serve.rs:934 |
| unit | tower-serve | tower-serve/src/listener.rs:278 |
| unit | examples | examples/testing/src/main.rs:54 |
| unit | examples | examples/compression/src/tests.rs:15 |
| unit | examples | examples/static-file-server/src/tests.rs:11 |

## 10. Routes and their callers

None.

## 11. Calls to external services

None.

## 12. Stores

None.

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| axum-macros/src/lib.rs:749 | AXUM_MACROS_DEBUG | axum-macros/src/lib.rs:749 |
| axum-macros/src/lib.rs:802 | AXUM_TEST_ONLY | axum-macros/src/lib.rs:802 |
| axum/benches/benches.rs:249 | GITHUB_ACTIONS | axum/benches/benches.rs:249 |
| .github/workflows/CI.yml:4 | CARGO_TERM_COLOR | .github/workflows/CI.yml:4 |
| .github/workflows/CI.yml:5 | MSRV | .github/workflows/CI.yml:142, .github/workflows/CI.yml:147 |
| .github/workflows/CI.yml:51 | RUSTDOCFLAGS | .github/workflows/CI.yml:51 |
| .github/workflows/CI.yml:57 | RUSTFLAGS | .github/workflows/CI.yml:57 |
| .github/workflows/CI.yml:179 | CC | .github/workflows/CI.yml:179 |
| .github/workflows/release-plz.yml:36 | GITHUB_TOKEN | .github/workflows/release-plz.yml:36, .github/workflows/release-plz.yml:57 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | whole_system | in_daodan | from_docs | env | needs | shell | runner | scope | note | before | evidence | port | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares |  | . | cargo, +nightly, update, -Z, minimal-versions | ci | dichiarato | .github/workflows/CI.yml:133 | cargo +nightly update -Z minimal-versions | Resolve Cargo.lock to minimal compatible dependency versions before the CI MSRV test run. | yes | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | examples | examples/auto-reload | cargo, install, cargo-watch, systemfd | project | dichiarato | examples/auto-reload/README.md:11 | cargo install cargo-watch systemfd | Install cargo-watch and systemfd required by the auto-reload example. |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| builds |  | . | cargo, hack, check, --each-feature, --no-dev-deps, --all | ci | dichiarato | .github/workflows/CI.yml:66 | cargo hack check --each-feature --no-dev-deps --all | Type-check every core workspace crate across each individual Cargo feature with warnings denied. | yes | not measured |  | `{"RUSTFLAGS": "-D warnings"}` | `{"tools": [{"name": "cargo-hack", "at": ".github/workflows/CI.yml:64"}]}` |  |  |  |  |  |  |  |  |
| builds |  | . | cargo, check, --all-targets, --all-features, --target, armv5te-unknown-linux-musleabi | ci | dichiarato | .github/workflows/CI.yml:180 | cargo check --all-targets --all-features --target armv5te-unknown-linux-musleabi | Cross-check the core workspace for the 32-bit armv5te-unknown-linux-musleabi target without 64-bit atomics. | yes | not measured |  | `{"CC": "clang"}` | `{"tools": [{"name": "clang", "at": ".github/workflows/CI.yml:179"}]}` |  |  |  |  |  |  |  |  |
| builds | examples | . | cargo, check, --manifest-path, ./examples/simple-router-wasm/Cargo.toml, --target, wasm32-unknown-unknown | ci | dichiarato | .github/workflows/CI.yml:198 | --manifest-path ./examples/simple-router-wasm/Cargo.toml | Check that axum and axum-extra compile for wasm32-unknown-unknown via the simple-router-wasm example. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | axum | . | cargo, build, -p, axum | convention | dichiarato | axum/Cargo.toml:2 | name = "axum" | Build the axum library crate with default features. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | axum-core | . | cargo, build, -p, axum-core | convention | dichiarato | axum-core/Cargo.toml:9 | name = "axum-core" | Build the axum-core library crate. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | axum-extra | . | cargo, build, -p, axum-extra, --all-features | convention | dichiarato | axum-extra/Cargo.toml:9 | name = "axum-extra" | Build the axum-extra library crate with all optional features enabled. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | axum-macros | . | cargo, build, -p, axum-macros | convention | dichiarato | axum-macros/Cargo.toml:9 | name = "axum-macros" | Build the axum-macros procedural macro crate. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| builds | tower-serve | . | cargo, build, -p, tower-serve, --all-features | convention | dichiarato | tower-serve/Cargo.toml:2 | name = "tower-serve" | Build the tower-serve library crate with all features enabled. |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests |  | . | cargo, test, --locked, --workspace, --all-features, --all-targets, --manifest-path, ${{ matrix.workspace }}/Cargo.toml | ci | dichiarato | .github/workflows/CI.yml:102 | cargo test --locked --workspace --all-features --all-targets --manifest-path ${{ matrix.workspace }}/Cargo.toml | Run all unit and integration tests across the root and examples Cargo workspaces on stable and beta toolchains. | yes | not measured |  |  |  | yes | cargo test | unit | CI matrix expands matrix.workspace over '.' and 'examples' across stable and beta Rust. |  |  |  |  |
| tests | axum-macros | axum-macros | cargo, test | ci | dichiarato | .github/workflows/CI.yml:121 | run: cargo test | Run axum-macros unit and nightly trybuild compile-pass/compile-fail diagnostic UI tests. |  | not measured |  |  | `{"tools": [{"name": "rust nightly-2026-05-04", "at": "axum-macros/rust-toolchain:1"}]}` |  | cargo test | integration |  |  |  |  |  |
| tests |  | . | cargo, +${{ env.MSRV }}, test, --locked, --all-features | ci | dichiarato | .github/workflows/CI.yml:147 | cargo +${{ env.MSRV }} test --locked --all-features | Run core workspace tests on MSRV 1.85 against minimal dependency versions. | yes | not measured |  | `{"MSRV": "1.85"}` |  | yes | cargo test | unit |  | `[{"root": ".", "argv": ["cargo", "+nightly", "update", "-Z", "minimal-versions"], "declared_in": ".github/workflows/CI.yml:133"}, {"root": ".", "argv": ["cargo", "+nightly", "update", "-p", "crc32fast", "--precise", "1.1.1"], "declared_in": ".github/workflows/CI.yml:135"}, {"root": ".", "argv": ["cargo", "+nightly", "update", "-p", "version_check@0.1.0", "--precise", "0.1.4"], "declared_in": ".github/workflows/CI.yml:137"}, {"root": ".", "argv": ["cargo", "+nightly", "update", "-p", "lazy_static", "--precise", "1.1.0"], "declared_in": ".github/workflows/CI.yml:139"}]` |  |  |  |
| tests |  | . | cargo, test, --doc | project | dichiarato | CONTRIBUTING.md:125 | cargo test --doc | Run Rust doctests across the workspace crates. | yes | not measured | yes |  |  |  | cargo test | unit |  |  |  |  |  |
| tests | axum | . | cargo, test, -p, axum, --all-features | convention | dichiarato | axum/Cargo.toml:2 | name = "axum" | Run axum unit and integration tests with all features enabled. |  | not measured |  |  |  |  | cargo test | unit |  |  | axum/src/routing/tests/mod.rs:49, axum/tests/panic_location.rs:11 |  |  |
| tests | axum-core | . | cargo, test, -p, axum-core, --all-features | convention | dichiarato | axum-core/Cargo.toml:9 | name = "axum-core" | Run axum-core unit tests with all features enabled. |  | not measured |  |  |  |  | cargo test | unit |  |  | axum-core/src/body.rs:241 |  |  |
| tests | axum-extra | . | cargo, test, -p, axum-extra, --all-features | convention | dichiarato | axum-extra/Cargo.toml:9 | name = "axum-extra" | Run axum-extra unit tests across all feature-gated modules. |  | not measured |  |  |  |  | cargo test | unit |  |  | axum-extra/src/extract/cookie/mod.rs:242 |  |  |
| tests | tower-serve | . | cargo, test, -p, tower-serve, --all-features | convention | dichiarato | tower-serve/Cargo.toml:2 | name = "tower-serve" | Run tower-serve unit tests covering listeners, connection limits, and graceful shutdown. |  | not measured |  |  |  |  | cargo test | unit |  |  | tower-serve/src/serve.rs:934, tower-serve/src/listener.rs:278 |  |  |
| tests | examples | examples | cargo, test, --workspace, --all-features, --all-targets | convention | dichiarato | examples/Cargo.toml:2 | members = ["*"] | Run unit tests across the examples Cargo workspace. |  | not measured |  |  |  |  | cargo test | unit |  |  | examples/testing/src/main.rs:54, examples/compression/src/tests.rs:15 |  |  |
| starts | examples | examples | cargo, run, -p, example-compression | project | dichiarato | examples/compression/README.md:10 | cargo run -p example-compression | Start the example-compression demonstration HTTP server on 127.0.0.1:3000. |  | not measured | yes |  |  |  |  |  |  |  |  | 3000 | examples/compression/src/main.rs:22 |
| starts | examples | examples | cargo, run, -p, example-customize-extractor-error | project | dichiarato | examples/customize-extractor-error/README.md:15 | cargo run -p example-customize-extractor-error | Start the example-customize-extractor-error demonstration HTTP server on 127.0.0.1:3000. |  | not measured | yes |  |  |  |  |  |  |  |  | 3000 | examples/customize-extractor-error/src/main.rs:31 |
| starts | examples | examples/auto-reload | systemfd, --no-pid, -s, http::3000, --, cargo, watch, -x, run | project | dichiarato | examples/auto-reload/README.md:17 | systemfd --no-pid -s http::3000 -- cargo watch -x run | Start the auto-reload example server under systemfd and cargo-watch on port 3000. |  | not measured | yes |  | `{"tools": [{"name": "systemfd", "at": "examples/auto-reload/README.md:11"}, {"name": "cargo-watch", "at": "examples/auto-reload/README.md:11"}]}` |  |  |  |  |  |  | 3000 | examples/auto-reload/README.md:17 |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AXUM_MACROS_DEBUG | When set, prints expanded token streams produced by axum-macros to stderr during compilation. | no | axum-macros | builds, tests, debug | axum-macros/src/lib.rs:749 | no | proc-macro expanded token stream stderr dump |  |  |
| AXUM_TEST_ONLY | Filters axum-macros nightly trybuild UI tests to run only the specified pass/fail test file. | no | axum-macros | tests | axum-macros/src/lib.rs:802 | no | single-file filter for trybuild UI tests |  |  |
| GITHUB_ACTIONS | When set in GitHub Actions, causes axum/benches/benches.rs to auto-install rewrk and shorten benchmark runs from 10s to 1s. | no | axum | tests | axum/benches/benches.rs:249 | no | CI benchmark duration and rewrk auto-install |  |  |
| CARGO_TERM_COLOR | Forces colored Cargo terminal output in GitHub Actions CI logs. | no |  | tests, builds | .github/workflows/CI.yml:4 | no |  |  | `[{"where": "ci", "at": ".github/workflows/CI.yml:4", "how": "literal"}]` |
| MSRV | Specifies the minimum supported Rust version (1.85) tested by the CI test-msrv job. | no |  | tests | .github/workflows/CI.yml:142, .github/workflows/CI.yml:147 | no |  |  | `[{"where": "ci", "at": ".github/workflows/CI.yml:5", "how": "literal"}]` |
| RUSTDOCFLAGS | Configures rustdoc lint flags (-D rustdoc::all -A rustdoc::private-doc-tests) during CI doc checks. | no |  | builds | .github/workflows/CI.yml:51 | no |  |  | `[{"where": "ci", "at": ".github/workflows/CI.yml:51", "how": "literal"}]` |
| RUSTFLAGS | Denies rustc warnings during the CI cargo-hack feature-matrix check. | no |  | builds | .github/workflows/CI.yml:57 | no |  |  | `[{"where": "ci", "at": ".github/workflows/CI.yml:57", "how": "literal"}]` |
| CC | Selects clang as the C cross-compiler for the CI armv5te-unknown-linux-musleabi check. | no |  | builds | .github/workflows/CI.yml:179 | no |  |  | `[{"where": "ci", "at": ".github/workflows/CI.yml:179", "how": "literal"}]` |
| GITHUB_TOKEN | GitHub Actions token used by release-plz to create release PRs and publish releases. | yes |  | release | .github/workflows/release-plz.yml:36, .github/workflows/release-plz.yml:57 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/release-plz.yml:36", "how": "secret"}, {"where": "ci", "at": ".github/workflows/release-plz.yml:57", "how": "secret"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level repository metadata, tooling, and documentation files (.github/, .clippy.toml, .gitignore, Cargo.toml, Cargo.lock, CHANGELOG.md, CONTRIBUTING.md, LICENSE, README.md, deny.toml, release-plz.toml, contrib/ide/vscode/settings.json) | Repository-level configuration, workspace manifest/lockfile, CI definitions, IDE snippet, and documentation sit under the root axum node rather than an application runtime subsystem. |
| Individual routes, HTML/JS assets, SQL migrations, and optional Postgres/Redis/MongoDB/OAuth demo integrations inside the 55 standalone crates under examples/ | examples/ is a separate demonstration workspace showing consumer usage of axum rather than production endpoints or required external services of the axum library itself; all 55 example crates are grouped under the Example applications node. |

### Of the graph

| what | class |
| --- | --- |
| routes is empty because axum is a reusable Rust HTTP framework library workspace rather than a deployed web application; demonstration Router::route calls inside the 55 standalone crates under examples/ are consumer usage examples, not production endpoints of axum. | no_http_routes |
| The nested examples/ Cargo workspace contains 55 standalone example crates (11 containing unit tests, 1 checked for wasm32-unknown-unknown in CI); they are grouped under the virtual examples module rather than enumerated as 55 separate graph modules, and their internal demo routes/env vars are omitted. | examples_workspace_members |
| Repository-level tooling configuration (.clippy.toml, deny.toml, release-plz.toml, contrib/ide/vscode/settings.json) lives outside individual Cargo crate modules. | non_module_config |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | axum has no application login or user authentication | axum is a Rust HTTP framework library workspace; standalone OAuth and JWT demos inside examples/oauth and examples/jwt are optional consumer demonstrations rather than logins of axum itself. | no_login |
| axum | axum is a library crate and is not started directly | axum/Cargo.toml defines a Rust library crate (plus a benchmark harness in axum/benches/benches.rs) consumed by downstream binaries. | not_started |
| axum-core | axum-core is a library crate and is not started directly | axum-core/Cargo.toml defines only a Rust library target. | not_started |
| axum-extra | axum-extra is a library crate and is not started directly | axum-extra/Cargo.toml defines only a Rust library target. | not_started |
| axum-macros | axum-macros is a procedural macro library crate and is not started directly | axum-macros/Cargo.toml defines only a proc-macro library target invoked by rustc at compile time. | not_started |
| tower-serve | tower-serve is a library crate and is not started directly | tower-serve/Cargo.toml defines only a Rust library target providing serve() for downstream servers. | not_started |
| axum | No debug launcher or IDE debug configuration is declared for axum | contrib/ide/vscode/settings.json only sets rust-analyzer.linkedProjects and the repo has no .vscode/launch.json; debugging requires rust-gdb or rust-lldb. | no_debug |
| axum-core | No debug launcher is declared for axum-core | axum-core is a pure Rust library crate without a debug configuration. | no_debug |
| axum-extra | No debug launcher is declared for axum-extra | axum-extra is a pure Rust library crate without a debug configuration. | no_debug |
| axum-macros | No debug launcher is declared for axum-macros | axum-macros is a proc-macro crate; macro expansion output can be inspected via AXUM_MACROS_DEBUG rather than a runtime debugger. | no_debug |
| tower-serve | No debug launcher is declared for tower-serve | tower-serve is a pure Rust library crate without a debug configuration. | no_debug |
| examples | No debug launcher is declared for the examples workspace | No .vscode/launch.json or debugger script is committed for the example binaries. | no_debug |
| axum | Linting, formatting, rustdoc, external-type auditing, dependency sorting/denying, spell-checking, benchmarks, and release automation outside the 5 command kinds: cargo clippy (.github/workflows/CI.yml:30), cargo fmt --all --check (.github/workflows/CI.yml:32), cargo doc (.github/workflows/CI.yml:43-49), cargo hack check-external-types (.github/workflows/CI.yml:83), cargo-deny (.github/workflows/CI.yml:162), cargo-sort (.github/workflows/CI.yml:210), typos (.github/workflows/CI.yml:221), release-plz (.github/workflows/release-plz.yml:34,55), and cargo bench (axum/benches/benches.rs:15) | Static checks, documentation builds, dependency audits, benchmarks, and crate publishing fall outside tests, starts, builds, prepares, and debug. | other_kind |
| examples | Linting, formatting, and dependency-sorting checks for examples: cargo clippy (.github/workflows/CI.yml:30), cargo fmt --all --check (.github/workflows/CI.yml:32), and cargo-sort --workspace --grouped --check (.github/workflows/CI.yml:212) | Formatting, linting, and Cargo.toml dependency ordering checks fall outside the five command kinds. | other_kind |
| examples | Individual start commands and optional demo environment variables (such as DATABASE_URL, JWT_SECRET, CLIENT_ID, CLIENT_SECRET, RUST_LOG) for the remaining 52 standalone example binaries under examples/ | The 55 example crates are grouped under the virtual examples module; the 3 examples with explicit README start commands are listed, while the remaining 52 follow standard cargo run -p <example> inside examples/ and are not individually enumerated. | not_established |
