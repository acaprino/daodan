# Leptos Axum starter (`leptos-start-axum`)

Written by `python tests/references/case_pages.py` from the references in `examples/leptos-start-axum/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/leptos-rs/start-axum |
| commit | 6de10e4e89c80fea5121a95ed163a2b7da1b51dd |
| licence | Unlicense (the template, LICENSE); the end2end/ npm package manifest declares ISC (end2end/package.json) |
| why | cargo-generate template of a Leptos 0.8 SSR + WASM hydration app on Axum: one Cargo crate built twice by cargo-leptos (ssr bin, hydrate cdylib) from settings in [package.metadata.leptos], a Liquid-templated Cargo.toml no TOML parser reads, and a nested npm Playwright end-to-end package. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 15 |
| flows | 10 |
| flow steps | 36 |
| modules | 2 |
| entry points | 10 |
| routes joined to callers | 3 |
| external calls | 0 |
| stores | 2 |
| declared commands | 13 |
| proposed commands | 0 |
| environment variables | 7 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Leptos Axum starter | altro |  |  |  | cargo-generate template of a Leptos web application rendered on the server by Axum and hydrated in the browser as WebAssembly, built and served by cargo-leptos, with a Playwright end-to-end test package. | src, public, style, end2end, Cargo.toml, cargo-generate.toml, rust-toolchain.toml | `[{"at": "README.md:6", "has": "Leptos Axum Starter Template"}, {"at": "Cargo.toml:42", "has": "[package.metadata.leptos]"}]` |  |  |
| Web server | servizio o API |  | Leptos Axum starter |  | Axum server binary compiled with the ssr feature: it renders the Leptos routes into the HTML shell and serves the site-root files and error pages through the Leptos file and error handler, listening on the configured site address. | src/main.rs, src/app.rs::shell | `[{"at": "src/main.rs:17", "has": "Router::new()"}, {"at": "src/main.rs:28", "has": "tokio::net::TcpListener::bind(&addr)"}, {"at": "Cargo.toml:82", "has": "bin-features = [\"ssr\"]"}]` | GET /, GET /* |  |
| Server-side renderer | funzionalità |  | Web server |  | The shell function that wraps the App in a full HTML document with auto-reload, hydration script and meta tags, used for every server-rendered route and for error pages. | src/app.rs::shell | `[{"at": "src/app.rs:8", "has": "pub fn shell(options: LeptosOptions)"}, {"at": "src/main.rs:20", "has": "shell(leptos_options.clone())"}]` |  |  |
| Static file and error fallback | servizio o API |  | Web server |  | The Axum fallback that answers every path without a Leptos route with a file from the site root (compiled JS, WASM, CSS and copied assets) or a rendered error page. | src/main.rs | `[{"at": "src/main.rs:22", "has": ".fallback(leptos_axum::file_and_error_handler(shell))"}]` | GET /* |  |
| Web application | applicazione |  | Leptos Axum starter | Browser | The Leptos App component and its router, compiled with the hydrate feature into a WebAssembly library that takes over the server-rendered page in the browser. | src/lib.rs, src/app.rs::App, style/main.scss | `[{"at": "src/lib.rs:8", "has": "leptos::mount::hydrate_body(App)"}, {"at": "src/app.rs:27", "has": "pub fn App() -> impl IntoView"}, {"at": "Cargo.toml:92", "has": "lib-features = [\"hydrate\"]"}]` |  |  |
| Welcome to Leptos | schermata |  | Web application | Browser | The home page, titled Welcome to Leptos, with a heading and a button that counts its clicks. | src/app.rs::HomePage | `[{"at": "src/app.rs:43", "has": "<Route path=StaticSegment(\"\") view=HomePage/>"}, {"at": "src/app.rs:37", "has": "<Title text=\"Welcome to Leptos\"/>"}, {"at": "src/app.rs:58", "has": "Welcome to Leptos!"}]` | GET / |  |
| Page not found | schermata |  | Web application | Browser | The text the router shows for a path that matches no route. | src/app.rs::App | `[{"at": "src/app.rs:42", "has": "\"Page not found.\".into_view()"}]` |  |  |
| Click count | entità |  | Web application | Browser | The reactive in-memory counter of the home page button, kept in the page and lost on reload. | store:signal/count | `[{"at": "src/app.rs:54", "has": "let count = RwSignal::new(0);"}]` |  |  |
| Site root folder | filesystem |  | Leptos Axum starter |  | The target/site folder cargo-leptos writes the compiled JS, WASM and CSS into (under pkg) and copies the public/ assets into; the server serves it. Only public/ is tracked. | store:files/target-site, public | `[{"at": "Cargo.toml:47", "has": "site-root = \"target/site\""}, {"at": "Cargo.toml:51", "has": "site-pkg-dir = \"pkg\""}, {"at": "Cargo.toml:59", "has": "assets-dir = \"public\""}]` |  |  |
| Build configuration | altro |  | Leptos Axum starter |  | The crate manifest with the ssr and hydrate features, the size-optimised WASM profile and the cargo-leptos settings (site root, address, reload port, style file, end-to-end command), plus the nightly toolchain file. | Cargo.toml, rust-toolchain.toml | `[{"at": "Cargo.toml:19", "has": "[features]"}, {"at": "Cargo.toml:42", "has": "[package.metadata.leptos]"}, {"at": "rust-toolchain.toml:2", "has": "channel = \"nightly\""}]` |  |  |
| Template configuration | altro |  | Leptos Axum starter |  | The cargo-generate settings: the nightly prompt, the removal of rust-toolchain.toml when nightly is not chosen, and the public/ files left out of substitution. | cargo-generate.toml | `[{"at": "cargo-generate.toml:2", "has": "Use nightly features?"}, {"at": "cargo-generate.toml:5", "has": "ignore = [\"rust-toolchain.toml\"]"}]` |  |  |
| End-to-end tests | altro |  | Leptos Axum starter |  | The npm package with the Playwright configuration and the test that opens the home page on localhost:3000 in Chromium, Firefox and WebKit. | end2end | `[{"at": "end2end/tests/example.spec.ts:3", "has": "homepage has title and heading text"}, {"at": "Cargo.toml:70", "has": "end2end-cmd = \"npx playwright test\""}]` |  |  |
| Visitor | attore | external |  |  | A person who opens the site in a browser and clicks the counter button. |  | `[{"at": "src/app.rs:59", "has": "<button on:click=on_click>"}]` |  | src/app.rs:59 |
| Developer | attore | external |  |  | The person who generates a project from the template and runs cargo-leptos to watch, build and test it. |  | `[{"at": "README.md:20", "has": "cargo leptos new --git https://github.com/leptos-rs/start-axum"}, {"at": "README.md:36", "has": "cargo leptos watch"}]` |  | README.md:20, README.md:36 |
| Browser | dispositivo | external |  |  | The web browser that loads the server-rendered page and runs the WebAssembly client; the tests drive Desktop Chrome, Firefox and Safari profiles. |  | `[{"at": "src/lib.rs:4", "has": "#[wasm_bindgen::prelude::wasm_bindgen]"}, {"at": "end2end/playwright.config.ts:50", "has": "devices[\"Desktop Chrome\"]"}]` |  | src/lib.rs:4, end2end/playwright.config.ts:50 |

## 4. Flows

### Home page server rendering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Welcome to Leptos, Web server, Server-side renderer |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Welcome to Leptos | GET / |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Welcome to Leptos | Welcome to Leptos! heading and the Click Me button rendered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Welcome to Leptos | navigation to / | attiva | src/app.rs:43 | StaticSegment("") |
| 2 | Welcome to Leptos | Web server | GET / request matched by the generated Leptos route list | chiama | src/main.rs:18 | .leptos_routes(&leptos_options, routes |
| 3 | Web server | Server-side renderer | Leptos options for the HTML shell | chiama | src/main.rs:20 | shell(leptos_options.clone()) |
| 4 | Server-side renderer | Welcome to Leptos | server-rendered HTML document with hydration scripts and meta tags | trasferisce | src/app.rs:16 | <HydrationScripts options/> |

### Client hydration of the page

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Welcome to Leptos, Static file and error fallback, Site root folder, Web application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Welcome to Leptos | page load runs the hydration scripts |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Welcome to Leptos | page becomes interactive in the browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Welcome to Leptos | Static file and error fallback | requests for the JS and WASM bundle named by the hydration scripts | chiama | src/app.rs:16 | <HydrationScripts options/> |
| 2 | Site root folder | Static file and error fallback | compiled JS and WASM files under the site root | legge | src/main.rs:22 | file_and_error_handler(shell) |
| 3 | Static file and error fallback | Web application | WebAssembly module exporting the hydrate entry | trasferisce | src/lib.rs:4 | #[wasm_bindgen::prelude::wasm_bindgen] |
| 4 | Web application | Welcome to Leptos | App mounted over the server-rendered body | attiva | src/lib.rs:8 | hydrate_body(App) |

### Click counter increment

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Welcome to Leptos, Click count |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Welcome to Leptos | Click Me button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Click count | counter signal incremented |
| shown value | Welcome to Leptos | button label shows the new count |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Welcome to Leptos | click on the Click Me button | attiva | src/app.rs:59 | on:click=on_click |
| 2 | Welcome to Leptos | Click count | count incremented by one | scrive | src/app.rs:55 | *count.write() += 1 |
| 3 | Click count | Welcome to Leptos | current count shown on the button | legge | src/app.rs:59 | "Click Me: " {count} |

### Page-not-found response

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Static file and error fallback, Server-side renderer, Page not found |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Static file and error fallback | GET of any unmatched path |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Page not found | Page not found. text |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Static file and error fallback | request for a path that is neither a route nor a file | attiva | src/main.rs:22 | .fallback( |
| 2 | Static file and error fallback | Server-side renderer | error response rendered through the HTML shell | chiama | src/main.rs:22 | file_and_error_handler(shell) |
| 3 | Server-side renderer | Page not found | router fallback text for the unmatched path | trasferisce | src/app.rs:42 | Routes fallback= |

### Stylesheet compilation and delivery

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, tecnico |
| nodes | Web application, Build configuration, Site root folder, Welcome to Leptos, Static file and error fallback |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Build configuration | cargo leptos watch or build compiling the style file |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Welcome to Leptos | page styled with the compiled stylesheet |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web application | Build configuration | SCSS source style/main.scss named as the style file | legge | Cargo.toml:54 | style-file = "style/main.scss" |
| 2 | Build configuration | Site root folder | SCSS compiled into CSS under the site package folder | scrive | Cargo.toml:53 | compiled by dart-sass into CSS |
| 3 | Welcome to Leptos | Static file and error fallback | request for the /pkg stylesheet with id leptos | chiama | src/app.rs:34 | <Stylesheet id="leptos" |
| 4 | Site root folder | Static file and error fallback | compiled CSS file | legge | src/main.rs:22 | file_and_error_handler |

### Development watch build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Build configuration, Web server, Web application, Site root folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Build configuration | cargo leptos watch |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web server | server running on 127.0.0.1:3000 with the fresh build |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Build configuration | cargo leptos watch command | attiva | README.md:36 | cargo leptos watch |
| 2 | Build configuration | Web server | bin target built with the ssr feature | usa | Cargo.toml:82 | bin-features = ["ssr"] |
| 3 | Build configuration | Web application | lib target built with the hydrate feature | usa | Cargo.toml:92 | lib-features = ["hydrate"] |
| 4 | Build configuration | Site root folder | compiled JS, WASM and CSS output | scrive | Cargo.toml:49 | all compiled output (JS, WASM and CSS) is written |

### Live reload during development

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, devops |
| nodes | Build configuration, Server-side renderer, Welcome to Leptos |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Build configuration | cargo leptos watch with env DEV |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Welcome to Leptos | page carries the auto-reload script bound to the reload port |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Build configuration | Server-side renderer | reload port 3001 for automatic reload monitoring | usa | Cargo.toml:65 | reload-port = 3001 |
| 2 | Server-side renderer | Welcome to Leptos | auto-reload script in the document head | trasferisce | src/app.rs:15 | <AutoReload options=options.clone() /> |

### Release build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Build configuration, Web server, Web application, Site root folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Build configuration | cargo leptos build --release |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Site root folder | release site package and server binary produced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Build configuration | cargo leptos build --release command | attiva | README.md:51 | cargo leptos build --release |
| 2 | Build configuration | Web server | server binary built with the ssr feature | usa | Cargo.toml:82 | bin-features = ["ssr"] |
| 3 | Build configuration | Web application | WASM library built with the size-optimised wasm-release profile | usa | Cargo.toml:102 | lib-profile-release = "wasm-release" |
| 4 | Build configuration | Site root folder | site package written to target/site | scrive | Cargo.toml:46 | where cargo-leptos generate all output |

### End-to-end test run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Build configuration, End-to-end tests, Browser, Welcome to Leptos |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Build configuration | cargo leptos end-to-end |

**Effects**

| kind | node | what |
| --- | --- | --- |
| test report | End-to-end tests | Playwright HTML report |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Build configuration | cargo leptos end-to-end command | attiva | README.md:58 | cargo leptos end-to-end |
| 2 | Build configuration | End-to-end tests | npx playwright test run in the end2end folder | attiva | Cargo.toml:70 | end2end-cmd = "npx playwright test" |
| 3 | End-to-end tests | Browser | Chromium, Firefox and WebKit test projects | usa | end2end/playwright.config.ts:48 | name: "chromium" |
| 4 | End-to-end tests | Welcome to Leptos | GET http://localhost:3000/ and checks of the title and h1 text | chiama | end2end/tests/example.spec.ts:4 | page.goto("http://localhost:3000/") |

### Project generation from the template

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Template configuration, Build configuration, Web server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Template configuration | cargo leptos new --git https://github.com/leptos-rs/start-axum |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Build configuration | a buildable project with its own name |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Template configuration | cargo leptos new --git command with the template URL | attiva | README.md:20 | cargo leptos new --git |
| 2 | Template configuration | Build configuration | project name and nightly choice substituted into the manifest | scrive | Cargo.toml:10 | {% if nightly == "Yes" %} |
| 3 | Template configuration | Build configuration | rust-toolchain.toml dropped when nightly is No | scrive | cargo-generate.toml:5 | ignore = ["rust-toolchain.toml"] |
| 4 | Template configuration | Web server | crate name substituted into the app import | scrive | src/main.rs:9 | use {{crate_name}}::app::*; |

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
| cargo-crate | . | Cargo.toml |
| npm-package | end2end | end2end/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | build | test | note | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | module | app | web | yes | . | cargo | Cargo.toml |  | rust, scss, toml | `[{"tool": "rust", "version": "nightly", "declared_in": "rust-toolchain.toml"}]` | rust, cargo, cargo-leptos, cargo-generate, leptos, leptos_router, leptos_meta, leptos_axum, axum, tokio, wasm-bindgen, webassembly, console_error_panic_hook, sass, lightningcss | `{"command": "cargo leptos watch", "declared_in": "README.md:36", "port": 3000}` | `{"command": "cargo leptos build --release", "declared_in": "README.md:51"}` | `{"command": "cargo leptos end-to-end", "declared_in": "README.md:58", "runner": "playwright", "source": "docs"}` | Cargo.toml:2 names the package {{project-name}}, a cargo-generate placeholder Cargo does not accept as a name: the module is named by its root. One crate builds twice: the ssr bin (Cargo.toml:82) and the hydrate cdylib for WASM (Cargo.toml:7, :92). | Leptos template app rendered on the server with Axum and hydrated in the browser with WebAssembly. |
| end2end | support | test |  | no | end2end | npm | end2end/package.json | end2end/package-lock.json | typescript, json |  | typescript, playwright, npm, nodejs |  |  | `{"command": "npx playwright test", "declared_in": "Cargo.toml:70", "runner": "playwright", "source": "project"}` |  | Playwright end-to-end tests that drive the running Leptos app in a browser. |

## 7. Edges between modules

| kind | from | to | declared_in | via |
| --- | --- | --- | --- | --- |
| tests | end2end | . | Cargo.toml:71 | cargo-leptos end2end-dir; the test opens http://localhost:3000/ (end2end/tests/example.spec.ts:4) |

## 8. External services and projects

None.

## 9. Entry points

### route

| kind | module | method | path | literal | handler | at |
| --- | --- | --- | --- | --- | --- | --- |
| Leptos router route, server-rendered through leptos_routes (src/main.rs:18) and hydrated in the browser | . | GET | / | StaticSegment("") | src/app.rs::HomePage | src/app.rs:43 |
| Axum fallback serving site-root files (/pkg JS, WASM, CSS and public/ assets) or a rendered error page | . | GET | /* | file_and_error_handler | src/main.rs::main | src/main.rs:22 |

### page

| kind | module | template | title | rendered_by | at | route |
| --- | --- | --- | --- | --- | --- | --- |
|  | . | src/app.rs | Welcome to Leptos | src/app.rs::HomePage | src/app.rs:52 | / |
| router fallback for unmatched paths | . | src/app.rs | Page not found. | src/app.rs::App | src/app.rs:42 | * |

### layout

| kind | module | template | symbol | at | used_by |
| --- | --- | --- | --- | --- | --- |
| HTML document shell with AutoReload, HydrationScripts and MetaTags | . | src/app.rs | src/app.rs::shell | src/app.rs:8 | src/main.rs:20, src/main.rs:22 |

### action

| label | in | at | does |
| --- | --- | --- | --- |
| Click Me: {count} | src/app.rs | src/app.rs:59 | increments the count signal |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| . | src/main.rs::main | src/main.rs:4 | tokio main of the Axum server, compiled only with the ssr feature (bin-features, Cargo.toml:82) |
| . | src/lib.rs::hydrate | src/lib.rs:5 | wasm_bindgen export run by the hydration scripts, compiled only with the hydrate feature (lib-features, Cargo.toml:92) |
| . | src/main.rs::main | src/main.rs:35 | empty main when the ssr feature is off: no client-side main, hydration lives in src/lib.rs (src/main.rs:36-38) |

### test

| name | module | symbol | at | runner |
| --- | --- | --- | --- | --- |
| homepage has title and heading text | end2end | end2end/tests/example.spec.ts | end2end/tests/example.spec.ts:3 | playwright |

## 10. Routes and their callers

| kind | module | method | path | caller | handler |
| --- | --- | --- | --- | --- | --- |
| Playwright page.goto of http://localhost:3000/ | . | GET | / | end2end/tests/example.spec.ts:4 | src/app.rs::HomePage |
| JS and WASM bundle under /pkg loaded by HydrationScripts | . | GET | /* | src/app.rs:16 | src/main.rs:22 |
| stylesheet /pkg/{{project-name}}.css | . | GET | /* | src/app.rs:34 | src/main.rs:22 |

## 11. Calls to external services

None.

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | note |
| --- | --- | --- | --- | --- | --- | --- |
| signal/count | in-memory Leptos RwSignal in the browser | src/app.rs:54 | entità | src/app.rs::HomePage | src/app.rs::HomePage |  |
| files/target-site | cargo-leptos site root directory, generated and untracked | Cargo.toml:47, Cargo.toml:51, Cargo.toml:59 | filesystem |  | src/main.rs:22 | written by cargo-leptos (not in the checkout) from style/main.scss, the compiled lib target and the public/ assets |

## 13. Configuration

| kind | declared_in | key | value | reads | note |
| --- | --- | --- | --- | --- | --- |
| cargo-leptos setting | Cargo.toml:44 | package.metadata.leptos.output-name | {{project-name}} | src/main.rs:11 |  |
| cargo-leptos setting | Cargo.toml:47 | package.metadata.leptos.site-root | target/site | src/main.rs:11 |  |
| cargo-leptos setting | Cargo.toml:51 | package.metadata.leptos.site-pkg-dir | pkg | src/main.rs:11 |  |
| cargo-leptos setting | Cargo.toml:54 | package.metadata.leptos.style-file | style/main.scss |  |  |
| cargo-leptos setting (env LEPTOS_ASSETS_DIR) | Cargo.toml:59 | package.metadata.leptos.assets-dir | public |  |  |
| cargo-leptos setting | Cargo.toml:62 | package.metadata.leptos.site-addr | 127.0.0.1:3000 | src/main.rs:11, src/main.rs:12 |  |
| cargo-leptos setting | Cargo.toml:65 | package.metadata.leptos.reload-port | 3001 | src/main.rs:11, src/app.rs:15 |  |
| cargo-leptos setting | Cargo.toml:70 | package.metadata.leptos.end2end-cmd | npx playwright test |  |  |
| cargo-leptos setting | Cargo.toml:71 | package.metadata.leptos.end2end-dir | end2end |  |  |
| cargo-leptos setting | Cargo.toml:74 | package.metadata.leptos.browserquery | defaults |  |  |
| cargo-leptos setting | Cargo.toml:77 | package.metadata.leptos.env | DEV |  |  |
| cargo-leptos setting | Cargo.toml:82 | package.metadata.leptos.bin-features | ["ssr"] |  |  |
| cargo-leptos setting | Cargo.toml:87 | package.metadata.leptos.bin-default-features | false |  |  |
| cargo-leptos setting | Cargo.toml:92 | package.metadata.leptos.lib-features | ["hydrate"] |  |  |
| cargo-leptos setting | Cargo.toml:97 | package.metadata.leptos.lib-default-features | false |  |  |
| cargo-leptos setting | Cargo.toml:102 | package.metadata.leptos.lib-profile-release | wasm-release |  | names the [profile.wasm-release] of Cargo.toml:35 |
| Cargo feature | Cargo.toml:25 | features.ssr |  | Cargo.toml:82, src/main.rs:2, src/main.rs:34 |  |
| Cargo feature | Cargo.toml:20 | features.hydrate |  | Cargo.toml:92, src/lib.rs:3 |  |
| environment variable documented for running the server binary | README.md:81 | LEPTOS_OUTPUT_NAME |  | src/main.rs:11 |  |
| environment variable documented for running the server binary | README.md:82 | LEPTOS_SITE_ROOT |  | src/main.rs:11 |  |
| environment variable documented for running the server binary | README.md:83 | LEPTOS_SITE_PKG_DIR |  | src/main.rs:11 |  |
| environment variable documented for running the server binary | README.md:84 | LEPTOS_SITE_ADDR |  | src/main.rs:11 |  |
| environment variable documented for running the server binary | README.md:85 | LEPTOS_RELOAD_PORT |  | src/main.rs:11 |  |
| environment variable overriding assets-dir for cargo-leptos | Cargo.toml:58 | LEPTOS_ASSETS_DIR |  |  |  |
| environment variable read by the Playwright configuration | end2end/playwright.config.ts:27 | CI |  | end2end/playwright.config.ts:27, end2end/playwright.config.ts:29, end2end/playwright.config.ts:31 |  |
| cargo-generate placeholder (prompt, default No) | cargo-generate.toml:2 | nightly |  | cargo-generate.toml:4, Cargo.toml:10, Cargo.toml:11 |  |
| cargo-generate built-in placeholder | Cargo.toml:2 | project-name |  | Cargo.toml:44, src/app.rs:34 |  |
| cargo-generate built-in placeholder | src/main.rs:9 | crate_name |  | src/main.rs:9 |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | from_docs | interactive | configured_in | needs | note | in_daodan | port | port_in | ports | surface | whole_system | also_in | runner | scope | targets |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | . |  |  | . | cargo, leptos, new, --git, https://github.com/leptos-rs/start-axum | project | dichiarato | README.md:20 | cargo leptos new --git https://github.com/leptos-rs/start-axum | Generates a new project from this template, asking for the project name and the nightly choice and substituting the placeholders. | yes | yes | cargo-generate.toml:1 | `{"tools": [{"name": "cargo-leptos", "at": "README.md:15"}, {"name": "cargo-generate", "at": "README.md:45"}]}` | It runs in the folder that will hold the new project and clones the template from GitHub; cargo leptos watch, build and end-to-end work only in the generated project (the tool installs and npm install in end2end/ do not need it), because the tracked Cargo.toml (lines 10-11) and src/main.rs:9 are not valid TOML and Rust until the placeholders are substituted (README.md:26 then cd {{project-name}}). | not measured |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | cargo, install, cargo-leptos, --locked | project | dichiarato | README.md:15 | cargo install cargo-leptos --locked | Installs the cargo-leptos build tool that watches, builds, serves and tests the project. | yes |  |  | `{"tools": [{"name": "cargo", "at": "Cargo.toml:1"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | rustup, toolchain, install, nightly, --allow-downgrade | project | dichiarato | README.md:43 | rustup toolchain install nightly --allow-downgrade | Installs the nightly Rust toolchain. | yes |  | rust-toolchain.toml:2 |  | rust-toolchain.toml asks for nightly, but cargo-generate.toml:4-5 removes that file when the generated project answers No (the default) to the nightly prompt. | not measured |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | rustup, target, add, wasm32-unknown-unknown | project | dichiarato | README.md:44 | rustup target add wasm32-unknown-unknown | Adds the WebAssembly compilation target needed to build the hydrate lib target. | yes |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | cargo, install, cargo-generate | project | dichiarato | README.md:45 | cargo install cargo-generate | Installs cargo-generate, which cargo leptos new uses to instantiate the template. | yes |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| prepares | . |  |  | . | npm, install, -g, sass | project | dichiarato | README.md:46 | npm install -g sass | Installs dart-sass globally, used to compile style/main.scss. | yes |  | Cargo.toml:54 |  | README.md:46 calls it optional in future; Cargo.toml:53 says a .scss style file is compiled by dart-sass. | not measured |  |  |  |  |  |  |  |  |  |
| prepares | end2end |  |  | end2end | npm, install | project | dichiarato | README.md:47 | Run `npm install` in end2end subdirectory before test | Installs Playwright, TypeScript and the Node types locked in end2end/package-lock.json. | yes |  | end2end/package-lock.json:4 | `{"files": [{"name": "end2end/package-lock.json", "at": "end2end/package-lock.json:4"}], "tools": [{"name": "npm", "at": "end2end/package-lock.json:4"}]}` | Playwright browsers themselves are not installed by any declared command (npx playwright install is not written anywhere). | not measured |  |  |  |  |  |  |  |  |  |
| starts | . | Web application |  | . | cargo, leptos, watch | project | dichiarato | README.md:36 | cargo leptos watch | Builds the ssr server and the hydrate WASM client, serves the site on 127.0.0.1:3000 and rebuilds on change with live reload on port 3001. | yes |  | Cargo.toml:42 | `{"tools": [{"name": "cargo-leptos", "at": "README.md:15"}, {"name": "wasm32-unknown-unknown", "at": "README.md:44"}, {"name": "sass", "at": "README.md:46"}], "commands": [{"name": "cargo leptos new --git https://github.com/leptos-rs/start-axum", "at": "README.md:20"}]}` | Starts the whole system (server and browser client of the one crate). Reload port at Cargo.toml:65; env DEV at Cargo.toml:77. | not measured | 3000 | Cargo.toml:62 | `[{"service": "site", "port": 3000, "port_in": "Cargo.toml:62"}, {"service": "live-reload", "port": 3001, "port_in": "Cargo.toml:65"}]` | web |  |  |  |  |  |
| starts |  | Web application |  | . | cargo, leptos, watch | project | dichiarato | README.md:36 | cargo leptos watch | Starts the whole system: the ssr Axum server and the hydrate WASM client built from the one crate, served on 127.0.0.1:3000 with live reload on port 3001. | yes |  | Cargo.toml:42 | `{"tools": [{"name": "cargo-leptos", "at": "README.md:15"}, {"name": "wasm32-unknown-unknown", "at": "README.md:44"}, {"name": "sass", "at": "README.md:46"}], "commands": [{"name": "cargo leptos new --git https://github.com/leptos-rs/start-axum", "at": "README.md:20"}]}` | The same declared command as the start of the crate: the system is one crate whose two builds (bin-features ssr, lib-features hydrate, Cargo.toml:82, :92) cargo-leptos builds and serves together; end2end/ is a test package and is not started. | not measured | 3000 | Cargo.toml:62 | `[{"service": "site", "port": 3000, "port_in": "Cargo.toml:62"}, {"service": "live-reload", "port": 3001, "port_in": "Cargo.toml:65"}]` | web | yes |  |  |  |  |
| builds | . |  |  | . | cargo, leptos, build, --release | project | dichiarato | README.md:51 | cargo leptos build --release | Builds the release server binary and the size-optimised WASM site package into target/site. | yes |  | Cargo.toml:102 | `{"tools": [{"name": "cargo-leptos", "at": "README.md:15"}, {"name": "wasm32-unknown-unknown", "at": "README.md:44"}], "commands": [{"name": "cargo leptos new --git https://github.com/leptos-rs/start-axum", "at": "README.md:20"}]}` | README.md:54 puts the server binary in target/release, README.md:71 in target/server/release. | not measured |  |  |  |  |  | README.md:69 |  |  |  |
| tests | . | Web application |  | . | cargo, leptos, end-to-end | project | dichiarato | README.md:58 | cargo leptos end-to-end | Builds and starts the site, then runs the Playwright tests of end2end/ against http://localhost:3000/ in Chromium, Firefox and WebKit. | yes |  | Cargo.toml:70 | `{"tools": [{"name": "cargo-leptos", "at": "README.md:15"}], "commands": [{"name": "cargo leptos new --git https://github.com/leptos-rs/start-axum", "at": "README.md:20"}, {"name": "npm install", "at": "README.md:47"}]}` | cargo-leptos runs end2end-cmd (Cargo.toml:70) in end2end-dir (Cargo.toml:71). | not measured | 3000 | end2end/tests/example.spec.ts:4 |  | web |  |  | playwright | ui |  |
| tests | . | Web application |  | . | cargo, leptos, end-to-end, --release | project | dichiarato | README.md:62 | cargo leptos end-to-end --release | Runs the same Playwright end-to-end tests against a release build of the site. | yes |  | Cargo.toml:70 | `{"tools": [{"name": "cargo-leptos", "at": "README.md:15"}], "commands": [{"name": "cargo leptos new --git https://github.com/leptos-rs/start-axum", "at": "README.md:20"}, {"name": "npm install", "at": "README.md:47"}]}` |  | not measured | 3000 | end2end/tests/example.spec.ts:4 |  | web |  |  | playwright | ui |  |
| tests | end2end | Web application | Cargo.toml | end2end | npx, playwright, test | project | dichiarato | Cargo.toml:70 | end2end-cmd = "npx playwright test" | Runs the Playwright test that checks the home page title and heading in Chromium, Firefox and WebKit. |  |  | end2end/playwright.config.ts:13 | `{"commands": [{"name": "npm install", "at": "README.md:47"}, {"name": "cargo leptos watch", "at": "README.md:36"}], "env": [{"name": "CI", "at": "end2end/playwright.config.ts:27"}]}` | The end2end-cmd that cargo leptos end-to-end runs, in end2end-dir (Cargo.toml:71). Run alone it needs the site already listening on localhost:3000: webServer is commented out in end2end/playwright.config.ts:101-104. Cargo.toml:68 says to use npx.cmd playwright test on Windows without WSL. | not measured | 3000 | end2end/tests/example.spec.ts:4 |  | web |  |  | playwright | ui | . |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LEPTOS_OUTPUT_NAME | Name of the JS/WASM bundle the server binary serves, matching output-name (Cargo.toml:44); README.md:79 asks to set it when running the binary without the toolchain. | no | . | starts | src/main.rs:11 | no |  | `[{"where": "docs", "at": "README.md:81", "how": "literal"}]` |  |
| LEPTOS_SITE_ROOT | Folder the server binary serves the site from, matching site-root (Cargo.toml:47). | no | . | starts | src/main.rs:11 | no |  | `[{"where": "docs", "at": "README.md:82", "how": "literal"}]` |  |
| LEPTOS_SITE_PKG_DIR | Site-root relative folder of the compiled JS, WASM and CSS, matching site-pkg-dir (Cargo.toml:51). | no | . | starts | src/main.rs:11 | no |  | `[{"where": "docs", "at": "README.md:83", "how": "literal"}]` |  |
| LEPTOS_SITE_ADDR | IP and port the server binds, matching site-addr 127.0.0.1:3000 (Cargo.toml:62); used at src/main.rs:12. | no | . | starts | src/main.rs:11 | no |  | `[{"where": "docs", "at": "README.md:84", "how": "literal"}]` |  |
| LEPTOS_RELOAD_PORT | Port of the automatic reload monitoring, matching reload-port 3001 (Cargo.toml:65). | no | . | starts | src/main.rs:11 | no |  | `[{"where": "docs", "at": "README.md:85", "how": "literal"}]` |  |
| LEPTOS_ASSETS_DIR | Overrides assets-dir (public, Cargo.toml:59), the folder cargo-leptos copies into the site root. | no | . | builds, starts | Cargo.toml:58 | no | Cargo.toml:59 |  |  |
| CI | Switches the Playwright run to CI settings when set. | no | end2end | tests | end2end/playwright.config.ts:27, end2end/playwright.config.ts:29, end2end/playwright.config.ts:31 | no |  |  | CI test mode: test.only forbidden, two retries, one worker |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The tracked files are a cargo-generate template, not a buildable project. | Cargo.toml:2 and :44 hold {{project-name}}, Cargo.toml:10-11 hold Liquid {% if nightly == "Yes" %} tags (not valid TOML), src/main.rs:9 imports {{crate_name}} (not valid Rust) and src/app.rs:34 links /pkg/{{project-name}}.css; cargo-generate (README.md:20) substitutes them. |
| The application content beyond one home page and a counter is left to the user. | README.md:30 says src/app.rs is where to start the application code; there are no server functions, data stores, external services, logins or further routes. |
| The live-reload connection and the watch/rebuild loop are drawn only as far as Cargo.toml and src/app.rs:15 declare them. | The reload server, its WebSocket protocol and the file watching belong to cargo-leptos, which is not in the checkout. |
| target/site (the site root) has no tracked file. | It is generated by cargo-leptos at build time (Cargo.toml:46-47); only its source assets public/ and style/ are tracked. Cargo.lock is ignored (.gitignore:8). |
| README.md, LICENSE and .gitignore have no node of their own. | Documentation, the Unlicense of the template (README.md:91 asks to replace it) and ignore rules. |
| The route list is computed when the server starts. | src/main.rs:15 calls generate_route_list(App) over the routes declared inside the view! macro of src/app.rs:42-44. |

### Of the graph

| what | class |
| --- | --- |
| Leptos routes are written inside the view! macro (src/app.rs:42-44) and become Axum routes only at start, through generate_route_list (src/main.rs:15) and leptos_routes (src/main.rs:18) | framework_routing |
| the tracked sources are a cargo-generate template: Cargo.toml:10-11 carry Liquid {% if %} tags (not valid TOML), Cargo.toml:2 and :44 and src/app.rs:34 carry {{project-name}}, src/main.rs:9 imports {{crate_name}} (not valid Rust); no tool reads the manifest or compiles the crate before cargo leptos new / cargo generate substitutes them | templated_source |
| the /pkg file names of the JS, WASM and CSS bundle come from output-name (Cargo.toml:44) inside HydrationScripts and cargo-leptos; no line of the checkout writes the JS or WASM path | generated_route |
| the live-reload server on reload-port 3001 (Cargo.toml:65) that AutoReload (src/app.rs:15) connects to is part of cargo-leptos, outside the checkout; its path and protocol are not listed | outside_repository |
| no Cargo.lock: .gitignore:8 ignores it, so no Rust dependency has a resolved version | no_lockfile |
| end2end/playwright.config.ts:39 comments out baseURL and :101-104 comment out webServer: the test hard-codes http://localhost:3000/ and expects the server to be running (cargo leptos end-to-end starts it) | note |
| the repository has no CI workflow, Dockerfile, compose file, debug configuration or Rust unit test | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | the system has no login | the template has one public home page and a client-side counter (src/app.rs:42-60); authentication is left to the user of the template | no_login |
| . | the crate has no Rust unit or integration tests | there is no #[test], tests/ folder or test module; its only tests are the Playwright end-to-end tests of end2end/ | no_unit_tests |
| . | no debug command is declared or proposed for the server or the WASM client | the repository has no debugger or IDE launch configuration, and attaching a debugger is not a documented convention of cargo-leptos or of Rust that a proposal could rest on | no_debug |
| . | how the release server binary is started and whether it needs the LEPTOS_* variables | README.md:87 says only to run the server binary, README.md:54 puts it in target/release and README.md:71 in target/server/release; the binary name is the {{project-name}} placeholder, and get_configuration(None) (src/main.rs:11) reads the configuration inside the leptos library, outside the checkout | not_established |
| . | the crate's start, build and end-to-end commands (cargo leptos watch, build --release, end-to-end) need a project generated from the template first; the tool installs and npm install in end2end/ do not | the tracked Cargo.toml (Liquid tags at lines 10-11, placeholders at lines 2 and 44) and src/main.rs:9 ({{crate_name}}) do not parse until cargo leptos new or cargo generate substitutes them (README.md:20) | not_established |
