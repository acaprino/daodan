# Pake (`pake`)

Written by `python tests/references/case_pages.py` from the references in `examples/pake/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/tw93/Pake |
| commit | ba67529c1b3e8fa2de0ebde7b65fb107c8a9b8fd |
| licence | GPL-3.0-or-later |
| why | Pake is a TypeScript command-line tool (npm pake-cli) that turns any website into a small desktop app by writing a configuration and compiling its Rust Tauri 2 shell, which loads the site and injects bridge scripts; the case proves an npm package and a nested Cargo crate joined by a generated configuration and a local tauri build, thirteen IPC commands called from injected page scripts, and CI that builds, notarizes and publishes apps, the npm package and a Docker image. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 60 |
| flows | 22 |
| flow steps | 80 |
| modules | 2 |
| entry points | 36 |
| routes joined to callers | 13 |
| external calls | 12 |
| stores | 9 |
| declared commands | 33 |
| proposed commands | 1 |
| environment variables | 40 |
| of which secret | 7 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pake | altro |  |  |  | The whole system: a command-line tool that turns a website into a small desktop app by configuring and compiling a Rust Tauri 2 shell, with its GitHub Action, Docker image, tests and CI that builds, notarizes and publishes apps. | . | `[{"at": "package.json:4", "has": "Turn any website into a lightweight desktop app with one command"}, {"at": "src-tauri/Cargo.toml:2", "has": "name = \"pake\""}]` |  |  |  |  |  |  |
| CLI | applicazione |  | Pake | Mac, Windows PC, Linux PC | The pake command (npm package pake-cli): reads a URL or local folder and options, resolves an icon, writes the app configuration, installs what the build needs and runs tauri build to produce an installer. | bin, package.json, pnpm-lock.yaml, rollup.config.js, tsconfig.json, dist/cli.js, schema/pake.schema.json, .npmrc, .npmignore | `[{"at": "package.json:11", "has": "\"pake\": \"dist/cli.js\""}, {"at": "bin/cli.ts:90", "has": "program.action("}]` |  |  |  |  |  |  |
| Desktop app shell | applicazione |  | Pake | Mac, Windows PC, Linux PC | The Rust Tauri 2 template (crate pake, library app_lib) that every packaged app is compiled from: it opens the configured website in a webview window, injects bridge scripts, and offers tray, shortcuts, downloads, notifications, passkeys and content blocking. | src-tauri/src/main.rs, src-tauri/src/lib.rs, src-tauri/src/app/mod.rs, src-tauri/Cargo.toml, src-tauri/Cargo.lock, src-tauri/build.rs, src-tauri/tauri.conf.json, src-tauri/tauri.linux.conf.json, src-tauri/tauri.macos.conf.json, src-tauri/tauri.windows.conf.json, src-tauri/capabilities, src-tauri/icons, src-tauri/png, src-tauri/assets, src-tauri/Info.plist, src-tauri/entitlements.plist, src-tauri/rust_proxy.toml, rust-toolchain.toml | `[{"at": "src-tauri/src/main.rs:7", "has": "app_lib::run()"}, {"at": "src-tauri/src/lib.rs:290", "has": "pub fn run_app()"}]` |  |  |  |  |  |  |
| GitHub Action | altro |  | Pake | Github Actions | The composite GitHub Action (uses: tw93/Pake) that installs the dependencies, builds the CLI, installs Rust when missing and packages a URL inside another repository's workflow. | action.yml | `[{"at": "action.yml:1", "has": "Pake Web App Builder"}, {"at": "action.yml:129", "has": "node dist/cli.js"}]` |  |  |  |  |  |  |
| Docker image | altro |  | Pake |  | The Linux container image that precompiles the Rust shell, builds the CLI and runs it as its entrypoint to produce deb and AppImage packages into /output. | Dockerfile, .dockerignore | `[{"at": "Dockerfile:77", "has": "ENTRYPOINT [\"node\", \"/pake/dist/cli.js\"]"}]` |  |  |  |  |  |  |
| CI and release workflows | altro |  | Pake | Github Actions | The GitHub Actions workflows and the shared setup action: quality checks and tests, releases of popular apps, the npm package and the Docker image, on-demand app builds and the contributors update. | .github/workflows, .github/actions/setup-env/action.yml, default_app_list.json | `[{"at": ".github/workflows/quality-and-test.yml:1", "has": "name: Quality & Testing"}, {"at": ".github/actions/setup-env/action.yml:1", "has": "name: Setup Development Environment"}]` |  |  |  |  |  |  |
| Test suites | altro |  | Pake |  | The Vitest unit tests, the Node test runner that drives the built CLI and real builds, and the native WebView, browser and blocking checks run by hand. | tests, vitest.config.ts | `[{"at": "vitest.config.ts:9", "has": "tests/unit/**/*.{test,spec}.{ts,js}"}, {"at": "tests/index.js:4", "has": "Unified Test Runner for Pake CLI"}]` |  |  |  |  |  |  |
| Maintenance scripts | altro |  | Pake |  | Node scripts for releases and reviews (version check, incident ledger check, risk tier, filter list download) and a Python script that converts the bundled .icns icons to PNG. | scripts, icns2png.py | `[{"at": "scripts/update-filter-lists.mjs:42", "has": "await fetch(url)"}, {"at": "icns2png.py:3", "has": "Batch convert ICNS files to PNG files"}]` |  |  |  |  |  |  |
| Command-line options | funzionalità |  | CLI |  | The command's arguments and options, the JSON config file, input validation, the app name prompt and the human or --json result. | bin/cli.ts, bin/dev.ts, bin/helpers/cli-program.ts, bin/helpers/config-file.ts, bin/options/index.ts, bin/options/logger.ts, bin/utils/validate.ts, bin/utils/url.ts, bin/utils/name.ts, bin/utils/error.ts, bin/utils/output.ts, bin/utils/info.ts, bin/utils/combine.ts, bin/defaults.ts, bin/types.ts, schema/pake.schema.json | `[{"at": "bin/helpers/cli-program.ts:21", "has": ".argument('[url]'"}, {"at": "bin/options/index.ts:46", "has": "export default async function handleOptions("}]` |  |  |  |  |  |  |
| Icon resolver | funzionalità |  | CLI |  | Finds the app icon: a given file or URL, else logo and favicon services or the site itself, else a dashboard icon or the default, converted to the platform's format. | bin/options/icon.ts, bin/helpers/icon-composer.ts, bin/utils/ico.ts, bin/utils/icon-source.ts | `[{"at": "bin/options/icon.ts:737", "has": "await fetch(iconUrl"}]` |  |  |  |  |  |  |
| Config writer | funzionalità |  | CLI |  | Merges the options into the template's pake.json and Tauri configuration and writes them, with the platform bundle settings, into src-tauri/.pake. | bin/helpers/merge.ts, bin/helpers/tauriConfig.ts | `[{"at": "bin/helpers/merge.ts:592", "has": "outputJSON(pakeConfigPath"}]` |  |  |  |  |  |  |
| Platform builders | funzionalità |  | CLI |  | The macOS, Windows and Linux builders: they install Rust and the npm dependencies when missing, run tauri build with the cli-build feature, and copy the installer next to the user. | bin/builders, bin/helpers/rust.ts, bin/utils/shell.ts, bin/utils/build-workspace.ts, bin/utils/tauri-cli.ts, bin/utils/targets.ts, bin/utils/platform.ts, bin/utils/mirror.ts, bin/utils/dir.ts | `[{"at": "bin/builders/BaseBuilder.ts:509", "has": "const features = ['cli-build'];"}]` |  |  |  |  |  |  |
| Generated app configuration | filesystem |  | CLI |  | src-tauri/.pake/: the pake.json, tauri.conf.json and platform bundle file the CLI writes for one app and the cli-build feature compiles in. | bin/utils/dir.ts, bin/helpers/merge.ts::mergeConfig | `[{"at": "bin/utils/dir.ts:14", "has": "'src-tauri', '.pake'"}]` |  |  |  |  |  |  |
| Packaged installers | filesystem |  | CLI |  | The installers (.dmg or .app, .msi, .deb, .AppImage, .rpm) the CLI copies into the current folder as <name>.<ext>. | bin/builders/BaseBuilder.ts::copyBuildArtifacts | `[{"at": "bin/builders/BaseBuilder.ts:367", "has": "fsExtra.copy(appPath, distPath)"}]` |  |  |  |  |  |  |
| App window | schermata |  | Desktop app shell | Mac, Windows PC, Linux PC | The window a person uses: the wrapped website with Pake's injected scripts (native bridge, shortcuts, find bar, toast, title bar, styles, notification and badge shims, passkey bridge). | src-tauri/src/inject | `[{"at": "src-tauri/src/inject/toast.js:9", "has": "function pakeToast(msg, action)"}, {"at": "src-tauri/src/inject/bridge.js:17", "has": "function invoke(command, args, options)"}]` |  |  |  |  |  |  |
| Window manager | funzionalità |  | Desktop app shell |  | Builds the main, extra and popup webview windows with the configured URL, user agent, proxy and data folder, injects the scripts, and handles navigation, sign-in popups, dialogs and recovery. | src-tauri/src/app/window.rs, src-tauri/src/app/navigation.rs, src-tauri/src/app/popup_close.rs, src-tauri/src/app/nav_buttons.rs, src-tauri/src/app/tab_bar.rs, src-tauri/src/app/header_bar.rs, src-tauri/src/app/recovery.rs, src-tauri/src/app/script_dialogs.rs, src-tauri/src/app/media_permission.rs, src-tauri/src/app/color_scheme.rs, src-tauri/src/app/auth.rs, src-tauri/src/app/local_site.rs | `[{"at": "src-tauri/src/app/window.rs:219", "has": "pub fn set_window("}, {"at": "src-tauri/src/app/window.rs:930", "has": "WebviewWindowBuilder::new(app, label, url)"}]` |  |  |  |  |  |  |
| IPC commands | servizio o API |  | Desktop app shell |  | The thirteen Tauri commands the injected scripts may call, with their permission manifest and capability. | src-tauri/src/app/invoke.rs, src-tauri/build.rs, src-tauri/capabilities/default.json | `[{"at": "src-tauri/src/lib.rs:434", "has": "tauri::generate_handler!["}, {"at": "src-tauri/build.rs:5", "has": "AppManifest::new().commands"}]` | INVOKE download_file, INVOKE send_notification, INVOKE close_notification, INVOKE increment_dock_badge, INVOKE set_dock_badge, INVOKE set_dock_badge_label, INVOKE clear_dock_badge, INVOKE update_theme_mode, INVOKE set_zoom, INVOKE webview_navigate, INVOKE set_title_bar_color, INVOKE quit_app, INVOKE reveal_download |  |  |  |  |  |
| App configuration | funzionalità |  | Desktop app shell |  | Reads the compiled pake.json and Tauri configuration (the template's own, the generated one with cli-build, or a pake-runtime folder for the runtime template). | src-tauri/src/app/config.rs, src-tauri/src/util.rs, src-tauri/pake.json, src-tauri/tauri.conf.json | `[{"at": "src-tauri/src/util.rs:7", "has": "pub fn get_pake_config()"}]` |  |  |  |  |  |  |
| Tray, menu and shortcuts | funzionalità |  | Desktop app shell |  | The system tray icon and menu, the macOS app menu and the global activation shortcut that show or hide the windows. | src-tauri/src/app/setup.rs, src-tauri/src/app/menu.rs | `[{"at": "src-tauri/src/app/setup.rs:186", "has": "pub fn set_system_tray("}, {"at": "src-tauri/src/app/setup.rs:431", "has": "global_shortcut().register"}]` |  |  |  |  |  |  |
| Windows native downloads | funzionalità |  | Desktop app shell |  | On Windows, redirects WebView2's own downloads into the configured downloads folder. | src-tauri/src/app/download.rs, src-tauri/src/app/native_download_smoke.rs | `[{"at": "src-tauri/src/app/download.rs:23", "has": "add_DownloadStarting"}]` |  |  |  |  |  |  |
| Notifications | funzionalità |  | Desktop app shell |  | Shows the page's web notifications as native notifications and routes their clicks back to the window. | src-tauri/src/app/notification.rs | `[{"at": "src-tauri/src/app/notification.rs:146", "has": "pub fn send("}]` |  |  |  |  |  |  |
| Content blocking | funzionalità |  | Desktop app shell |  | Blocks ads, trackers and cookie notices with filter lists compiled into the runtime template (content-blocking feature). | src-tauri/src/app/content_blocking.rs, filters | `[{"at": "src-tauri/src/app/content_blocking.rs:16", "has": "/../filters/"}]` |  |  |  |  |  |  |
| Passkeys | autenticazione |  | Desktop app shell |  | On macOS answers the page's WebAuthn passkey requests itself, since WKWebView refuses them in this app, and keeps the passkeys in a local store. | src-tauri/src/app/passkey | `[{"at": "src-tauri/src/app/passkey/macos.rs:896", "has": "pub fn install("}]` |  |  |  |  |  |  |
| Browser extensions | funzionalità |  | Desktop app shell |  | Loads web extensions of a runtime app on macOS and Windows and keeps their settings. | src-tauri/src/app/extensions | `[{"at": "src-tauri/src/app/extensions/settings.rs:395", "has": "std::fs::write(&partial, text)"}]` |  |  |  |  |  |  |
| Launch at login | funzionalità |  | Desktop app shell |  | Keeps a runtime app's login item in line with its setting. | src-tauri/src/app/autostart.rs | `[{"at": "src-tauri/src/lib.rs:307", "has": "app::autostart::reconcile("}]` |  |  |  |  |  |  |
| Last URL file | filesystem |  | Desktop app shell |  | last-url.txt in the app data folder: the page the main window showed when it closed, reopened at the next launch. | src-tauri/src/app/window.rs::save_last_url, src-tauri/src/util.rs::write_last_url, src-tauri/src/util.rs::read_last_url | `[{"at": "src-tauri/src/app/window.rs:1723", "has": "join(\"last-url.txt\")"}]` |  |  |  |  |  |  |
| Passkey store | filesystem |  | Desktop app shell |  | passkeys.json in the app data folder (mode 0600): every passkey the app created and its key token. | src-tauri/src/app/passkey/macos.rs::save, src-tauri/src/app/passkey/macos.rs::load | `[{"at": "src-tauri/src/app/passkey/mod.rs:37", "has": "STORE_FILE: &str = \"passkeys.json\""}]` |  |  |  |  |  |  |
| Downloads folder | filesystem |  | Desktop app shell |  | The folder downloads are saved to: the configured download_dir or the system downloads folder. | src-tauri/src/util.rs::get_download_dir | `[{"at": "src-tauri/src/util.rs:298", "has": "pub fn get_download_dir("}]` |  |  |  |  |  |  |
| Runtime folder | filesystem |  | Desktop app shell |  | The pake-runtime folder beside the executable (Contents/Resources on macOS) whose pake.json and identity a prebuilt runtime-template app reads at launch. | src-tauri/src/util.rs::runtime_dir_for_exe | `[{"at": "src-tauri/src/util.rs:41", "has": "const RUNTIME_DIR: &str = \"pake-runtime\""}]` |  |  |  |  |  |  |
| Quality and test workflow | altro |  | CI and release workflows | Github Actions | Runs Rust format, clippy and unit tests, the CLI fast suite on three systems, full real builds and the Docker packaging check. | .github/workflows/quality-and-test.yml | `[{"at": ".github/workflows/quality-and-test.yml:144", "has": "node tests/index.js --no-build"}]` |  |  |  |  |  |  |
| Release workflow | altro |  | CI and release workflows | Github Actions | On a V* tag: creates the GitHub release, builds the CLI, builds every app of default_app_list.json and publishes the Docker image. | .github/workflows/release.yml | `[{"at": ".github/workflows/release.yml:1", "has": "name: Release & Publish"}]` |  |  |  |  |  |  |
| Popular app build workflow | altro |  | CI and release workflows | Github Actions | Builds one app with the CLI on Linux, macOS and Windows, signs and notarizes the macOS DMG, and uploads the installers to the release. | .github/workflows/single-app.yaml | `[{"at": ".github/workflows/single-app.yaml:1", "has": "name: Build Single Popular App"}]` |  |  |  |  |  |  |
| On-demand app build workflow | altro |  | CI and release workflows | Github Actions | A manually dispatched build of any URL with the CLI on a chosen platform, uploading the installer as an artifact. | .github/workflows/pake-cli.yaml | `[{"at": ".github/workflows/pake-cli.yaml:1", "has": "name: Build App With Pake CLI"}]` |  |  |  |  |  |  |
| npm publish workflow | altro |  | CI and release workflows | Github Actions | Checks the release version and formatting, runs the unit tests, builds the CLI and publishes pake-cli to npm. | .github/workflows/npm-publish.yml | `[{"at": ".github/workflows/npm-publish.yml:1", "has": "name: Publish npm Package"}]` |  |  |  |  |  |  |
| Contributors update job | lavoro a orario |  | CI and release workflows | Github Actions | Every Sunday and on each push: regenerates CONTRIBUTORS.svg, applies Prettier and cargo fmt and commits the result. | .github/workflows/update-contributors.yml | `[{"at": ".github/workflows/update-contributors.yml:8", "has": "cron: \"0 0 * * 0\""}]` |  |  |  |  |  |  |
| Unit tests | altro |  | Test suites |  | The Vitest suites of the CLI, the injected scripts, the workflows and the scripts. | tests/unit, tests/integration/workflow-paths.test.js, vitest.config.ts | `[{"at": "vitest.config.ts:9", "has": "tests/unit/**/*.{test,spec}.{ts,js}"}]` |  |  |  |  |  |  |
| CLI test runner | altro |  | Test suites |  | The Node runner that runs Vitest, checks the built CLI's behaviour and, unless --no-build, packages real apps. | tests/index.js, tests/config.js, tests/helpers, tests/release.js | `[{"at": "tests/index.js:63", "has": "execSync(\"npx vitest run\""}]` |  |  |  |  |  |  |
| Native WebView checks | altro |  | Test suites |  | Scripts run by hand on a real WebView, a Playwright browser or an offscreen WKWebView: IPC origin checks, URL restoration, sign-in popups, downloads, style injection and content blocking. | tests/integration/build-workspace.mjs, tests/integration/ipc-security.mjs, tests/integration/last-url.mjs, tests/integration/signin-popup-server.mjs, tests/integration/windows-native-download.mjs, tests/browser, tests/blocking | `[{"at": "tests/blocking/run.mjs:9", "has": "node tests/blocking/run.mjs"}]` |  |  |  |  |  |  |
| Developer | attore | external |  |  | A person who packages a website or local page into a desktop app with the pake command, the GitHub Action, the Docker image or the on-demand workflow. |  | `[{"at": "bin/helpers/cli-program.ts:21", "has": "The web URL you want to package"}]` |  | bin/helpers/cli-program.ts:21, action.yml:6 |  |  |  |  |
| App user | attore | external |  |  | A person using a packaged app: browsing the site, downloading, receiving notifications, using the tray and the shortcut. |  | `[{"at": "src-tauri/src/lib.rs:554", "has": "CloseRequested"}]` |  | src-tauri/src/lib.rs:554, src-tauri/src/app/setup.rs:431 |  |  |  |  |
| Maintainer | attore | external |  |  | A maintainer who pushes V* tags, dispatches the release and publish workflows and refreshes the filter lists. |  | `[{"at": ".github/workflows/release.yml:6", "has": "\"V*\""}]` |  | .github/workflows/release.yml:6, .github/workflows/npm-publish.yml:11 |  |  |  |  |
| Mac | dispositivo | external |  |  | A macOS computer running the CLI or a packaged app (.app or .dmg). |  | `[{"at": "src-tauri/tauri.macos.conf.json:5", "has": "\"targets\": [\"dmg\"]"}]` |  | src-tauri/tauri.macos.conf.json:5, src-tauri/Info.plist |  |  |  |  |
| Windows PC | dispositivo | external |  |  | A Windows computer running the CLI or a packaged app (.msi, WebView2). |  | `[{"at": "src-tauri/tauri.windows.conf.json:6", "has": "\"targets\": [\"msi\"]"}]` |  | src-tauri/tauri.windows.conf.json:6 |  |  |  |  |
| Linux PC | dispositivo | external |  |  | A Linux computer running the CLI or a packaged app (.deb, .AppImage, WebKitGTK). |  | `[{"at": "src-tauri/tauri.linux.conf.json:10", "has": "\"targets\": [\"deb\", \"appimage\"]"}]` |  | src-tauri/tauri.linux.conf.json:10 |  |  |  |  |
| Wrapped website | servizio o API | external |  |  | The website the developer packages; the app window loads it and the shell fetches its downloads. |  | `[{"at": "src-tauri/pake.json:4", "has": "\"url\": \"https://weekly.tw93.fun/en\""}]` |  | src-tauri/pake.json:4, src-tauri/src/app/window.rs:930 | piattaforma di integrazione | the website the app shows | loaded in the webview; downloads fetched over HTTP with the page's cookies |  |
| npm registry | servizio o API | external |  |  | The npm registry the CLI checks for updates and installs dependencies from, and to which pake-cli is published. |  | `[{"at": ".github/workflows/npm-publish.yml:109", "has": "npm publish"}]` |  | bin/cli.ts:85, bin/builders/BaseBuilder.ts:222, .github/workflows/npm-publish.yml:109 | provider | package registry of the CLI and its dependencies | update check, package installs and publication | npm |
| Logo.dev | servizio o API | external |  |  | Logo API the icon resolver tries first. |  | `[{"at": "bin/options/icon.ts:524", "has": "img.logo.dev"}]` |  | bin/options/icon.ts:524 | provider | source of app icons | HTTP image request with an API key |  |
| Brandfetch | servizio o API | external |  |  | Brand logo CDN the icon resolver tries. |  | `[{"at": "bin/options/icon.ts:529", "has": "cdn.brandfetch.io"}]` |  | bin/options/icon.ts:529 | provider | source of app icons | HTTP image request with a client id |  |
| Clearbit | servizio o API | external |  |  | Clearbit's logo service, tried for an icon. |  | `[{"at": "bin/options/icon.ts:534", "has": "logo.clearbit.com"}]` |  | bin/options/icon.ts:534 | provider | source of app icons | HTTP image request |  |
| Google favicon service | servizio o API | external |  |  | Google's s2 favicon service, tried for an icon. |  | `[{"at": "bin/options/icon.ts:535", "has": "www.google.com/s2/favicons"}]` |  | bin/options/icon.ts:535 | provider | source of app icons | HTTP image request | google |
| favicon.is | servizio o API | external |  |  | Favicon service tried for an icon. |  | `[{"at": "bin/options/icon.ts:536", "has": "favicon.is/"}]` |  | bin/options/icon.ts:536 | provider | source of app icons | HTTP image request |  |
| jsDelivr | servizio o API | external |  |  | CDN serving the walkxcode dashboard-icons, the last fallback for self-hosted apps. |  | `[{"at": "bin/options/icon.ts:548", "has": "cdn.jsdelivr.net/gh/walkxcode/dashboard-icons"}]` |  | bin/options/icon.ts:548 | provider | source of dashboard icons | HTTP image request |  |
| rustup | servizio o API | external |  |  | The Rust installer script the CLI and the GitHub Action download when cargo is missing. |  | `[{"at": "bin/helpers/rust.ts:97", "has": "https://sh.rustup.rs"}]` |  | bin/helpers/rust.ts:97, action.yml:64 | provider | Rust toolchain installer | downloads and runs rustup-init.sh |  |
| crates.io | servizio o API | external |  |  | The Rust package registry the shell's crates come from. |  | `[{"at": "Dockerfile:38", "has": "cargo fetch"}]` |  | src-tauri/Cargo.lock:8, Dockerfile:38 | provider | Rust package registry | cargo fetch and build | crates-io |
| GitHub | servizio o API | external |  |  | Hosts the releases the app installers are uploaded to, the container registry ghcr.io and the contributor list. |  | `[{"at": ".github/workflows/single-app.yaml:433", "has": "ncipollo/release-action"}]` |  | .github/workflows/single-app.yaml:433, .github/workflows/release.yml:21, .github/workflows/update-contributors.yml:27 | provider | release hosting and container registry | release uploads, image push and API reads from workflows | github |
| Github Actions | servizio o API | external |  |  | The CI service that runs the workflows and, for other repositories, the Pake action. |  | `[{"at": ".github/workflows/quality-and-test.yml:3", "has": "on:"}]` |  | .github/workflows/quality-and-test.yml:3, action.yml:47 | provider | continuous integration runner | workflow files triggered by pushes, tags, schedules and dispatches | github.actions |
| Apple notary service | servizio o API | external |  |  | Apple's notarization service for the macOS DMGs of the popular apps. |  | `[{"at": ".github/workflows/single-app.yaml:341", "has": "xcrun notarytool submit"}]` |  | .github/workflows/single-app.yaml:341 | provider | macOS notarization | xcrun notarytool from CI | apple |
| EasyList | servizio o API | external |  |  | Source of the ads, trackers and China filter lists. |  | `[{"at": "scripts/update-filter-lists.mjs:15", "has": "easylist.to/easylist/easylist.txt"}]` |  | scripts/update-filter-lists.mjs:15, scripts/update-filter-lists.mjs:23 | piattaforma di integrazione | source of ad and tracker filter lists | download by a maintenance script |  |
| AdGuard | servizio o API | external |  |  | Source of the cookie-notice filter list. |  | `[{"at": "scripts/update-filter-lists.mjs:19", "has": "filters.adtidy.org"}]` |  | scripts/update-filter-lists.mjs:19 | piattaforma di integrazione | source of the cookie-notice filter list | download by a maintenance script |  |
| uBlock Origin | servizio o API | external |  |  | Source of the unbreak list that fixes sites the other lists break. |  | `[{"at": "scripts/update-filter-lists.mjs:28", "has": "ublockorigin.github.io"}]` |  | scripts/update-filter-lists.mjs:28 | piattaforma di integrazione | source of the unbreak filter list | download by a maintenance script |  |

## 4. Flows

### Website packaging into a desktop app

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, Command-line options, Platform builders, Config writer, Generated app configuration, Desktop app shell, App configuration, Packaged installers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | pake <url> --name <name> [options] |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | Packaged installers | an installer <name>.<ext> in the current folder |
|  | App configuration | the app's settings compiled into the binary |
|  | Desktop app shell | the shell compiled for the app |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Command-line options | URL or local path and options | attiva | bin/cli.ts:90 | program.action( |
| 2 | Command-line options | Platform builders | validated app options | chiama | bin/cli.ts:167 | BuilderProvider.create(appOptions) |
| 3 | Platform builders | Config writer | URL and app options | chiama | bin/builders/BaseBuilder.ts:279 | mergeConfig(url |
| 4 | Config writer | Generated app configuration | pake.json of the app | scrive | bin/helpers/merge.ts:592 | outputJSON(pakeConfigPath |
| 5 | Config writer | Generated app configuration | Tauri configuration of the app | scrive | bin/helpers/merge.ts:600 | outputJSON(configJsonPath |
| 6 | Platform builders | Desktop app shell | tauri build with the cli-build feature | chiama | bin/builders/BaseBuilder.ts:317 | shellExec(buildCommand |
| 7 | Generated app configuration | App configuration | pake.json compiled into the app | legge | src-tauri/src/util.rs:9 | include_str!("../.pake/pake.json") |
| 8 | Platform builders | Packaged installers | the installer of the app | scrive | bin/builders/BaseBuilder.ts:367 | fsExtra.copy(appPath, distPath) |

### Build prerequisites installation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Developer, Platform builders, rustup, npm registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | the first pake run, or one without Rust |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | rustup | Rust installed |
|  | npm registry | dependencies installed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Platform builders | first build on this machine | attiva | bin/cli.ts:169 | await builder.prepare() |
| 2 | Platform builders | rustup | rustup-init.sh download | chiama | bin/helpers/rust.ts:87 | executable: 'curl' |
| 3 | Platform builders | npm registry | install of the template's npm dependencies | chiama | bin/builders/BaseBuilder.ts:222 | getInstallCommand(packageManager, useCnMirror) |

### App icon lookup

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Command-line options, Icon resolver, Logo.dev, Brandfetch, Clearbit, Google favicon service, favicon.is, Wrapped website, jsDelivr |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Command-line options | pake <url> without --icon |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | Icon resolver | an icon file for the platform |
|  | Logo.dev | logo requested |
|  | Brandfetch | logo requested |
|  | Clearbit | logo requested |
|  | Google favicon service | favicon requested |
|  | favicon.is | favicon requested |
|  | Wrapped website | favicon requested |
|  | jsDelivr | dashboard icon requested |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Command-line options | Icon resolver | app options and URL | chiama | bin/options/index.ts:105 | handleIcon(appOptions, url) |
| 2 | Icon resolver | Logo.dev | domain of the site | chiama | bin/options/icon.ts:524 | img.logo.dev |
| 3 | Icon resolver | Brandfetch | domain of the site | chiama | bin/options/icon.ts:529 | cdn.brandfetch.io |
| 4 | Icon resolver | Clearbit | domain of the site | chiama | bin/options/icon.ts:534 | logo.clearbit.com |
| 5 | Icon resolver | Google favicon service | domain of the site | chiama | bin/options/icon.ts:535 | s2/favicons |
| 6 | Icon resolver | favicon.is | domain of the site | chiama | bin/options/icon.ts:536 | favicon.is |
| 7 | Icon resolver | Wrapped website | request for /favicon.ico | chiama | bin/options/icon.ts:537 | /favicon.ico |
| 8 | Icon resolver | jsDelivr | dashboard icon slug of the app name | chiama | bin/options/icon.ts:548 | cdn.jsdelivr.net |

### CLI update check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Command-line options, npm registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Command-line options | any pake run without --json |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | Command-line options | a notice when a newer pake-cli exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Command-line options | npm registry | installed pake-cli version | chiama | bin/cli.ts:85 | updateNotifier( |

### Website window opening

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | App user, Window manager, App configuration, Wrapped website, App window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | App user | opens the packaged app |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | App window | the website shown in the app window |
|  | Wrapped website | page served |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App user | Window manager | app launch | attiva | src-tauri/src/lib.rs:501 | set_window(app.app_handle() |
| 2 | App configuration | Window manager | window settings and URL | legge | src-tauri/src/lib.rs:297 | get_pake_config() |
| 3 | Window manager | Wrapped website | page request with the configured user agent | chiama | src-tauri/src/app/window.rs:930 | WebviewWindowBuilder::new(app, label, url) |
| 4 | Window manager | App window | injected bridge and event scripts | scrive | src-tauri/src/app/window.rs:1072 | include_str!("../inject/event.js") |

### File download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | App user, App window, IPC commands, Wrapped website, Downloads folder, Windows native downloads |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App user | clicks a download link |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | Downloads folder | the file saved |
|  | Wrapped website | file served |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App user | App window | click on a download link | attiva | src-tauri/src/inject/event.js:886 | function downloadFile(url, filename) |
| 2 | App window | IPC commands | download_file with URL, file name and page URL | chiama | src-tauri/src/inject/event.js:898 | invoke("download_file" |
| 3 | IPC commands | Wrapped website | HTTP request with the page's cookies | chiama | src-tauri/src/app/invoke.rs:1207 | download_response( |
| 4 | IPC commands | Downloads folder | the downloaded file | scrive | src-tauri/src/app/invoke.rs:1247 | create_unique_file(path_str) |
| 5 | App window | Windows native downloads | WebView2 download start | attiva | src-tauri/src/app/download.rs:23 | add_DownloadStarting |
| 6 | Windows native downloads | Downloads folder | destination of the download | scrive | src-tauri/src/app/download.rs:37 | get_download_dir( |

### Web notification delivery

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale, hardware |
| nodes | Wrapped website, App window, IPC commands, Notifications |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Wrapped website | the page raises a web notification |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | Notifications | a native notification shown by the system |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Wrapped website | App window | new Notification(title, body) | chiama | src-tauri/src/inject/event.js:1580 | value: PakeNotification |
| 2 | App window | IPC commands | send_notification with title and body | chiama | src-tauri/src/inject/event.js:1489 | invoke("send_notification" |
| 3 | IPC commands | Notifications | notification parameters | chiama | src-tauri/src/app/invoke.rs:1321 | notification::send(&app, &window, &params) |

### Dock badge update

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Wrapped website, App window, IPC commands |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Wrapped website | the page calls the Badging API |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | IPC commands | the dock or taskbar badge set |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Wrapped website | App window | navigator.setAppBadge(count) | chiama | src-tauri/src/inject/event.js:1595 | const setAppBadge = (count) |
| 2 | App window | IPC commands | set_dock_badge with the count | chiama | src-tauri/src/inject/event.js:1368 | invoke("set_dock_badge", { count }) |

### Last page restoration

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | App user, Window manager, Last URL file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App user | closes the window or quits |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | Window manager | the next launch reopens the last page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App user | Window manager | closing the main window | attiva | src-tauri/src/lib.rs:556 | save_last_url(_window.app_handle()) |
| 2 | Window manager | Last URL file | URL of the current page | scrive | src-tauri/src/app/window.rs:1724 | write_last_url(&path, &url) |
| 3 | Last URL file | Window manager | URL to reopen | legge | src-tauri/src/app/window.rs:794 | read_last_url( |

### Passkey sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, dati |
| nodes | Wrapped website, App window, Passkeys, Passkey store |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Wrapped website | the site asks to create or use a passkey |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | Passkeys | the credential returned to the page |
|  | Passkey store | passkey saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Wrapped website | App window | navigator.credentials.create or get | chiama | src-tauri/src/inject/passkey.js:20 | window.CredentialsContainer.prototype |
| 2 | App window | Passkeys | WebAuthn request as JSON | chiama | src-tauri/src/inject/passkey.js:116 | target.postMessage(JSON.stringify(request)) |
| 3 | Passkeys | Passkey store | new passkey and key token | scrive | src-tauri/src/app/passkey/macos.rs:308 | store.to_json() |
| 4 | Passkey store | Passkeys | saved passkeys | legge | src-tauri/src/app/passkey/macos.rs:283 | std::fs::read_to_string(path) |

### Ad and tracker blocking

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Window manager, Content blocking |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Window manager | a window of a runtime app with content_blocking is built |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | Content blocking | rule lists attached to the webview |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Window manager | Content blocking | webview and selected filter groups | chiama | src-tauri/src/app/window.rs:1460 | content_blocking::install(&webview, groups) |

### Window toggling from tray and shortcut

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | App user, Tray, menu and shortcuts, Window manager |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App user | clicks the tray icon or presses the shortcut |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | Window manager | windows shown or hidden |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | App user | Tray, menu and shortcuts | tray click or activation shortcut | attiva | src-tauri/src/app/setup.rs:431 | global_shortcut().register |
| 2 | Tray, menu and shortcuts | Window manager | show or hide all windows | chiama | src-tauri/src/app/setup.rs:358 | toggle_all_app_windows( |

### Runtime app configuration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Runtime folder, App configuration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Runtime folder | a runtime-template app starts |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | App configuration | the app runs with the folder's configuration |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Runtime folder | App configuration | pake.json and app identity | legge | src-tauri/src/util.rs:27 | env::current_exe() |

### Filter list refresh

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Maintenance scripts, EasyList, AdGuard, uBlock Origin, Content blocking |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maintainer | node scripts/update-filter-lists.mjs |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | Content blocking | filters/*.txt.gz refreshed |
|  | EasyList | list served |
|  | AdGuard | list served |
|  | uBlock Origin | list served |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Maintenance scripts | run before a runtime release | attiva | scripts/update-filter-lists.mjs:4 | Run it before a runtime release |
| 2 | Maintenance scripts | EasyList | list download | chiama | scripts/update-filter-lists.mjs:15 | easylist.to |
| 3 | Maintenance scripts | AdGuard | list download | chiama | scripts/update-filter-lists.mjs:19 | filters.adtidy.org |
| 4 | Maintenance scripts | uBlock Origin | list download | chiama | scripts/update-filter-lists.mjs:28 | ublockorigin.github.io |
| 5 | Maintenance scripts | Content blocking | gzipped filter lists in filters/ | scrive | scripts/update-filter-lists.mjs:49 | writeFileSync(join(out |

### Continuous quality checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Quality and test workflow, Desktop app shell, CLI test runner, Unit tests, CLI, Docker image |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | push or pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | Desktop app shell | Rust tests pass |
|  | Unit tests | Vitest passes |
|  | CLI | CLI behaves |
|  | Docker image | deb and AppImage produced |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Quality and test workflow | push or pull request to main or dev | attiva | .github/workflows/quality-and-test.yml:4 | push: |
| 2 | Quality and test workflow | Desktop app shell | cargo test --lib | chiama | .github/workflows/quality-and-test.yml:68 | cargo test --lib |
| 3 | Quality and test workflow | CLI test runner | fast suite without a real build | chiama | .github/workflows/quality-and-test.yml:144 | node tests/index.js --no-build |
| 4 | CLI test runner | Unit tests | npx vitest run | chiama | tests/index.js:63 | npx vitest run |
| 5 | CLI test runner | CLI | built CLI runs | chiama | tests/index.js:148 | --version |
| 6 | Quality and test workflow | Docker image | image build and a packaging run | chiama | .github/workflows/quality-and-test.yml:200 | docker run --rm pake-validation:local --version |

### Popular app release

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Release workflow, Popular app build workflow, CLI, Apple notary service, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | pushes a V* tag or dispatches with release_apps |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | GitHub | installers attached to the release |
|  | Apple notary service | DMG notarized |
|  | CLI | apps built |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Release workflow | V* tag | attiva | .github/workflows/release.yml:6 | "V*" |
| 2 | Release workflow | Popular app build workflow | one app of default_app_list.json | chiama | .github/workflows/release.yml:148 | uses: ./.github/workflows/single-app.yaml |
| 3 | Popular app build workflow | CLI | URL, name, icon and size of the app | chiama | .github/workflows/single-app.yaml:236 | node dist/cli.js |
| 4 | Popular app build workflow | Apple notary service | macOS DMG | chiama | .github/workflows/single-app.yaml:341 | xcrun notarytool submit |
| 5 | Popular app build workflow | GitHub | installers uploaded to the release | scrive | .github/workflows/single-app.yaml:433 | ncipollo/release-action |

### npm package publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, npm publish workflow, Unit tests, CLI, npm registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | pushes a V* tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | npm registry | pake-cli published |
|  | Unit tests | tests pass |
|  | CLI | dist/cli.js built |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | npm publish workflow | V* tag or a dispatch with the checked commit | attiva | .github/workflows/npm-publish.yml:6 | "V*" |
| 2 | npm publish workflow | Unit tests | npx vitest run | chiama | .github/workflows/npm-publish.yml:100 | npx vitest run |
| 3 | npm publish workflow | CLI | pnpm run cli:build | chiama | .github/workflows/npm-publish.yml:103 | pnpm run cli:build |
| 4 | npm publish workflow | npm registry | the pake-cli package | scrive | .github/workflows/npm-publish.yml:109 | npm publish |

### Docker image publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Release workflow, Docker image, crates.io, npm registry, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | pushes a V* tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | GitHub | image in ghcr.io |
|  | crates.io | crates fetched |
|  | npm registry | dependencies fetched |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Release workflow | V* tag or a dispatch with publish_docker | attiva | .github/workflows/release.yml:171 | inputs.publish_docker |
| 2 | Release workflow | Docker image | image build | chiama | .github/workflows/release.yml:203 | docker/build-push-action |
| 3 | Docker image | crates.io | crates of the shell | chiama | Dockerfile:38 | cargo fetch |
| 4 | Docker image | npm registry | npm dependencies | chiama | Dockerfile:61 | pnpm install --frozen-lockfile |
| 5 | Release workflow | GitHub | image pushed to ghcr.io | scrive | .github/workflows/release.yml:206 | push: true |

### On-demand app build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, funzionale |
| nodes | Developer, On-demand app build workflow, CLI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Developer | dispatches the workflow |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | CLI | an installer uploaded as an artifact |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | On-demand app build workflow | URL, name and options | attiva | .github/workflows/pake-cli.yaml:8 | workflow_dispatch: |
| 2 | On-demand app build workflow | CLI | arguments built from the inputs | chiama | .github/workflows/pake-cli.yaml:168 | node dist/cli.js |

### App build with the GitHub Action

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | devops, funzionale |
| nodes | Developer, GitHub Action, rustup, CLI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Developer | a workflow of another repository uses the action |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | CLI | the package path set as the action output |
|  | rustup | Rust installed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub Action | url, name, icon, size inputs | attiva | action.yml:8 | inputs: |
| 2 | GitHub Action | rustup | rustup-init.sh when cargo is missing | chiama | action.yml:64 | https://sh.rustup.rs |
| 3 | GitHub Action | CLI | arguments built from the inputs | chiama | action.yml:129 | node dist/cli.js |

### Contributors list refresh

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, devops |
| nodes | Contributors update job, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Contributors update job | every Sunday at 00:00 UTC and each push |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | GitHub | CONTRIBUTORS.svg and formatting committed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Contributors update job | GitHub | contributors read and CONTRIBUTORS.svg committed | chiama | .github/workflows/update-contributors.yml:27 | tw93/contributors-list |

### Release version

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | CLI, Desktop app shell, App configuration, Maintenance scripts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | CLI | a release changes package.json version |

**Effects**

| kind | node | what |
| --- | --- | --- |
|  | Desktop app shell | Cargo version kept equal |
|  | App configuration | tauri.conf.json version kept equal |
|  | Maintenance scripts | mismatch reported |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CLI | Desktop app shell | the release version | stessa informazione | src-tauri/Cargo.toml:3 | version = "3.21.0" |
| 2 | CLI | App configuration | the release version | stessa informazione | src-tauri/tauri.conf.json:4 | "version": "3.21.0" |
| 3 | CLI | Maintenance scripts | package.json version | legge | scripts/check-release-version.mjs:50 | readJson("package.json") |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | yes |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |
| cargo-crate | src-tauri | src-tauri/Cargo.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pake-cli | module | cli |  | yes | . | pnpm | package.json | pnpm-lock.yaml | typescript, javascript, json, yaml, swift, python, dockerfile | `[{"tool": "node", "version": ">=22.12.0", "declared_in": "package.json:7"}, {"tool": "pnpm", "version": "10.26.2", "declared_in": "package.json:9"}, {"tool": "node", "version": "22", "declared_in": ".github/actions/setup-env/action.yml:70"}, {"tool": "pnpm", "version": "10.26.2", "declared_in": ".github/actions/setup-env/action.yml:63"}, {"tool": "node", "version": "24", "declared_in": ".github/workflows/npm-publish.yml:86"}, {"tool": "node", "version": "22-bookworm", "declared_in": "Dockerfile:48"}, {"tool": "pnpm", "version": "10.26.2", "declared_in": "Dockerfile:55"}]` | node, typescript, commander, rollup, rollup-plugin-typescript2, vitest, vite, prettier, tauri-cli, tauri-api, execa, sharp, fs-extra, chalk, ora, prompts, loglevel, psl, file-type, tmp-promise, update-notifier, cross-env, pnpm, docker, github.actions | The pake command line: turns any website into a lightweight desktop app by writing the configuration of the Tauri shell and building it. |
| pake | module | app | webview | yes | src-tauri | cargo | src-tauri/Cargo.toml | src-tauri/Cargo.lock | rust, javascript, json, toml, xml | `[{"tool": "rust", "version": "1.95.0", "declared_in": "rust-toolchain.toml:2"}, {"tool": "rust", "version": "1.85.0", "declared_in": "src-tauri/Cargo.toml:9"}, {"tool": "rust", "version": "stable", "declared_in": ".github/actions/setup-env/action.yml:83"}, {"tool": "rust", "version": "stable-x86_64-msvc", "declared_in": ".github/actions/setup-env/action.yml:90"}, {"tool": "rust", "version": "latest", "declared_in": "Dockerfile:3"}]` | rust, tauri, tauri-build, tauri-plugin-window-state, tauri-plugin-http, tauri-plugin-global-shortcut, tauri-plugin-shell, tauri-plugin-opener, tauri-plugin-single-instance, tauri-plugin-notification, tokio, serde, serde_json, base64, sha2, psl, adblock, flate2, objc2, objc2-web-kit, objc2-app-kit, objc2-foundation, block2, dispatch, system-configuration, webkit2gtk, webkit2gtk-sys, gtk, zbus, windows, windows-sys, webview2-com, windows-core, wkwebview, webview2, webkitgtk, wix | The Rust Tauri shell of a packaged app: opens the website in a webview window, injects the bridge scripts and answers their IPC commands. |

## 7. Edges between modules

| kind | from | to | declared_in | from_root | to_root | note | via |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ipc | pake-cli | pake | bin/helpers/merge.ts:592, bin/helpers/merge.ts:600, bin/builders/BaseBuilder.ts:317, bin/builders/BaseBuilder.ts:509, src-tauri/src/util.rs:9, src-tauri/build.rs:2 | . | src-tauri | the CLI writes src-tauri/.pake/pake.json and tauri.conf.json, then runs tauri build --config src-tauri/.pake/tauri.conf.json --features cli-build, which compiles the crate with that configuration embedded by include_str! | generated configuration and local tauri build |
| dependency | pake-cli | pake | package.json:37 | . | src-tauri | files includes src-tauri, so the published pake-cli carries the Rust template that the user's machine compiles | npm package ships the crate sources |

## 8. External services and projects

| name | type | declared_in | used_by | registry |
| --- | --- | --- | --- | --- |
| Wrapped website | servizio o API | src-tauri/pake.json:4, bin/options/index.ts:46 | src-tauri/src/app/window.rs::build_window_with_label, src-tauri/src/app/invoke.rs::download_response, bin/options/icon.ts::generateIconServiceUrls |  |
| npm registry | servizio o API | bin/cli.ts:85, bin/builders/env.ts:188, .github/workflows/npm-publish.yml:87, Dockerfile:61 | bin/cli.ts::checkUpdateTips, bin/builders/BaseBuilder.ts::prepare, .github/workflows/npm-publish.yml:109 | npm |
| Logo.dev | servizio o API | bin/options/icon.ts:524 | bin/options/icon.ts::generateIconServiceUrls |  |
| Brandfetch | servizio o API | bin/options/icon.ts:529 | bin/options/icon.ts::generateIconServiceUrls |  |
| Clearbit | servizio o API | bin/options/icon.ts:534 | bin/options/icon.ts::generateIconServiceUrls |  |
| Google favicon service | servizio o API | bin/options/icon.ts:535 | bin/options/icon.ts::generateIconServiceUrls | google |
| favicon.is | servizio o API | bin/options/icon.ts:536 | bin/options/icon.ts::generateIconServiceUrls |  |
| jsDelivr | servizio o API | bin/options/icon.ts:548 | bin/options/icon.ts::generateDashboardIconUrls |  |
| rustup | servizio o API | bin/helpers/rust.ts:97, action.yml:64 | bin/helpers/rust.ts::installRust, action.yml:64 |  |
| crates.io | servizio o API | src-tauri/Cargo.lock:8, Dockerfile:38 | Dockerfile:38, bin/builders/BaseBuilder.ts:317 | crates-io |
| GitHub | servizio o API | .github/workflows/release.yml:21, .github/workflows/single-app.yaml:433, .github/workflows/update-contributors.yml:27 | .github/workflows/release.yml:203, .github/workflows/single-app.yaml:433, .github/workflows/single-app.yaml:443, .github/workflows/single-app.yaml:453, .github/workflows/update-contributors.yml:27, .github/workflows/update-contributors.yml:67 | github |
| Github Actions | servizio o API | .github/workflows/quality-and-test.yml:3, action.yml:47 | .github/workflows/quality-and-test.yml:28, action.yml:47 | github.actions |
| Apple notary service | servizio o API | .github/workflows/single-app.yaml:341 | .github/workflows/single-app.yaml:341, .github/workflows/single-app.yaml:348 | apple |
| EasyList | servizio o API | scripts/update-filter-lists.mjs:15, scripts/update-filter-lists.mjs:16, scripts/update-filter-lists.mjs:23 | scripts/update-filter-lists.mjs:42 |  |
| AdGuard | servizio o API | scripts/update-filter-lists.mjs:19 | scripts/update-filter-lists.mjs:42 |  |
| uBlock Origin | servizio o API | scripts/update-filter-lists.mjs:28 | scripts/update-filter-lists.mjs:42 |  |

## 9. Entry points

### main

| name | kind | module | at | handler | note |
| --- | --- | --- | --- | --- | --- |
| pake | npm bin | pake-cli | package.json:11 | bin/cli.ts:90 | dist/cli.js is the rollup bundle of bin/cli.ts (rollup.config.js:43) |
| development CLI | rollup watch entry | pake-cli | rollup.config.js:43 | bin/dev.ts:10 |  |
| pake | rust binary | pake | src-tauri/src/main.rs:6 | src-tauri/src/lib.rs::run_app |  |
| app_lib | rust library (staticlib, cdylib, lib) | pake | src-tauri/Cargo.toml:12 | src-tauri/src/lib.rs::run |  |

### cli

| module | command | handler | at | note |
| --- | --- | --- | --- | --- |
| pake-cli | pake [url] [options] | bin/cli.ts:90 | bin/helpers/cli-program.ts:21 | one command with options; --config loads a JSON file (bin/helpers/config-file.ts), --json prints a machine result |

### ipc

| name | kind | module | module_root | handler | at | registered_at | permission_at |
| --- | --- | --- | --- | --- | --- | --- | --- |
| download_file | ipc_command | pake | src-tauri | src-tauri/src/app/invoke.rs::download_file | src-tauri/src/app/invoke.rs:1177 | src-tauri/src/lib.rs:435 | src-tauri/build.rs:5 |
| send_notification | ipc_command | pake | src-tauri | src-tauri/src/app/invoke.rs::send_notification | src-tauri/src/app/invoke.rs:1314 | src-tauri/src/lib.rs:436 | src-tauri/build.rs:5 |
| close_notification | ipc_command | pake | src-tauri | src-tauri/src/app/invoke.rs::close_notification | src-tauri/src/app/invoke.rs:1325 | src-tauri/src/lib.rs:437 | src-tauri/build.rs:5 |
| increment_dock_badge | ipc_command | pake | src-tauri | src-tauri/src/app/invoke.rs::increment_dock_badge | src-tauri/src/app/invoke.rs:1343 | src-tauri/src/lib.rs:438 | src-tauri/build.rs:5 |
| set_dock_badge | ipc_command | pake | src-tauri | src-tauri/src/app/invoke.rs::set_dock_badge | src-tauri/src/app/invoke.rs:1330 | src-tauri/src/lib.rs:439 | src-tauri/build.rs:5 |
| set_dock_badge_label | ipc_command | pake | src-tauri | src-tauri/src/app/invoke.rs::set_dock_badge_label | src-tauri/src/app/invoke.rs:1363 | src-tauri/src/lib.rs:440 | src-tauri/build.rs:5 |
| clear_dock_badge | ipc_command | pake | src-tauri | src-tauri/src/app/invoke.rs::clear_dock_badge | src-tauri/src/app/invoke.rs:1355 | src-tauri/src/lib.rs:441 | src-tauri/build.rs:5 |
| update_theme_mode | ipc_command | pake | src-tauri | src-tauri/src/app/invoke.rs::update_theme_mode | src-tauri/src/app/invoke.rs:1376 | src-tauri/src/lib.rs:442 | src-tauri/build.rs:5 |
| set_zoom | ipc_command | pake | src-tauri | src-tauri/src/app/invoke.rs::set_zoom | src-tauri/src/app/invoke.rs:1437 | src-tauri/src/lib.rs:443 | src-tauri/build.rs:5 |
| webview_navigate | ipc_command | pake | src-tauri | src-tauri/src/app/invoke.rs::webview_navigate | src-tauri/src/app/invoke.rs:1448 | src-tauri/src/lib.rs:444 | src-tauri/build.rs:5 |
| set_title_bar_color | ipc_command | pake | src-tauri | src-tauri/src/app/invoke.rs::set_title_bar_color | src-tauri/src/app/invoke.rs:1391 | src-tauri/src/lib.rs:445 | src-tauri/build.rs:5 |
| quit_app | ipc_command | pake | src-tauri | src-tauri/src/app/invoke.rs::quit_app | src-tauri/src/app/invoke.rs:1485 | src-tauri/src/lib.rs:446 | src-tauri/build.rs:5 |
| reveal_download | ipc_command | pake | src-tauri | src-tauri/src/app/invoke.rs::reveal_download | src-tauri/src/app/invoke.rs:1474 | src-tauri/src/lib.rs:447 | src-tauri/build.rs:5 |

### event

| name | kind | module | handler | at |
| --- | --- | --- | --- | --- |
| activation shortcut | global_shortcut | pake | src-tauri/src/app/setup.rs::set_global_shortcut | src-tauri/src/app/setup.rs:431 |
| tray icon click | tray_icon_event | pake | src-tauri/src/app/setup.rs::set_system_tray | src-tauri/src/app/setup.rs:336 |
| macOS app menu click | menu_event | pake | src-tauri/src/app/menu.rs::handle_menu_click | src-tauri/src/lib.rs:483 |
| CloseRequested | window_event | pake | src-tauri/src/app/window.rs::save_last_url | src-tauri/src/lib.rs:554 |
| Exit | run_event | pake | src-tauri/src/app/window.rs::save_last_url | src-tauri/src/lib.rs:597 |
| second launch | single_instance | pake | src-tauri/src/lib.rs:367 | src-tauri/src/lib.rs:367 |
| page load finished | page_load | pake | src-tauri/src/lib.rs:397 | src-tauri/src/lib.rs:397 |
| macOS WebKit process ended | web_content_process_terminate | pake | src-tauri/src/app/recovery.rs::on_web_process_terminated | src-tauri/src/lib.rs:328 |
| webview download | webview_download | pake | src-tauri/src/app/window.rs:1294 | src-tauri/src/app/window.rs:1294 |
| WebView2 DownloadStarting (Windows) | webview2_download_starting | pake | src-tauri/src/app/download.rs:23 | src-tauri/src/app/download.rs:23 |

### scheduled

| name | module | interval | at |
| --- | --- | --- | --- |
| contributors and formatting update |  | cron 0 0 * * 0 | .github/workflows/update-contributors.yml:8 |

### test

| name | module | runner | at |
| --- | --- | --- | --- |
| vitest unit and integration suites | pake-cli | vitest | vitest.config.ts:7 |
| CLI test runner | pake-cli | node | tests/index.js:1 |
| release build test | pake-cli | node | tests/release.js:1 |
| native WebView IPC security check | pake-cli | node | tests/integration/ipc-security.mjs:1 |
| browser checks | pake-cli | node:test with Playwright | tests/browser/fullscreen.mjs:1 |
| content blocking check | pake-cli | node | tests/blocking/run.mjs:1 |
| rust unit tests | pake | cargo test | src-tauri/src/lib.rs:625 |

## 10. Routes and their callers

| kind | module | method | path | from | caller | from_root | module_root | handler | at | registered_at | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tauri_ipc | pake | INVOKE | download_file | pake | src-tauri/src/inject/event.js:898 | src-tauri | src-tauri | src-tauri/src/app/invoke.rs::download_file | src-tauri/src/app/invoke.rs:1177 | src-tauri/src/lib.rs:435 |  |
| tauri_ipc | pake | INVOKE | send_notification | pake | src-tauri/src/inject/event.js:1489 | src-tauri | src-tauri | src-tauri/src/app/invoke.rs::send_notification | src-tauri/src/app/invoke.rs:1314 | src-tauri/src/lib.rs:436 |  |
| tauri_ipc | pake | INVOKE | close_notification | pake | src-tauri/src/inject/event.js:1400 | src-tauri | src-tauri | src-tauri/src/app/invoke.rs::close_notification | src-tauri/src/app/invoke.rs:1325 | src-tauri/src/lib.rs:437 |  |
| tauri_ipc | pake | INVOKE | increment_dock_badge | pake | src-tauri/src/inject/event.js:1379 | src-tauri | src-tauri | src-tauri/src/app/invoke.rs::increment_dock_badge | src-tauri/src/app/invoke.rs:1343 | src-tauri/src/lib.rs:438 |  |
| tauri_ipc | pake | INVOKE | set_dock_badge | pake | src-tauri/src/inject/event.js:1368 | src-tauri | src-tauri | src-tauri/src/app/invoke.rs::set_dock_badge | src-tauri/src/app/invoke.rs:1330 | src-tauri/src/lib.rs:439 |  |
| tauri_ipc | pake | INVOKE | set_dock_badge_label | pake | src-tauri/src/inject/event.js:1374 | src-tauri | src-tauri | src-tauri/src/app/invoke.rs::set_dock_badge_label | src-tauri/src/app/invoke.rs:1363 | src-tauri/src/lib.rs:440 |  |
| tauri_ipc | pake | INVOKE | clear_dock_badge | pake | src-tauri/src/inject/event.js:1370 | src-tauri | src-tauri | src-tauri/src/app/invoke.rs::clear_dock_badge | src-tauri/src/app/invoke.rs:1355 | src-tauri/src/lib.rs:441 |  |
| tauri_ipc | pake | INVOKE | update_theme_mode | pake | src-tauri/src/inject/theme_refresh.js:38 | src-tauri | src-tauri | src-tauri/src/app/invoke.rs::update_theme_mode | src-tauri/src/app/invoke.rs:1376 | src-tauri/src/lib.rs:442 |  |
| tauri_ipc | pake | INVOKE | set_zoom | pake | src-tauri/src/inject/event.js:68 | src-tauri | src-tauri | src-tauri/src/app/invoke.rs::set_zoom | src-tauri/src/app/invoke.rs:1437 | src-tauri/src/lib.rs:443 |  |
| tauri_ipc | pake | INVOKE | webview_navigate | pake | src-tauri/src/inject/event.js:7 | src-tauri | src-tauri | src-tauri/src/app/invoke.rs::webview_navigate | src-tauri/src/app/invoke.rs:1448 | src-tauri/src/lib.rs:444 |  |
| tauri_ipc | pake | INVOKE | set_title_bar_color | pake | src-tauri/src/inject/title_bar.js:83 | src-tauri | src-tauri | src-tauri/src/app/invoke.rs::set_title_bar_color | src-tauri/src/app/invoke.rs:1391 | src-tauri/src/lib.rs:445 |  |
| tauri_ipc | pake | INVOKE | quit_app | pake | src-tauri/src/inject/event.js:118 | src-tauri | src-tauri | src-tauri/src/app/invoke.rs::quit_app | src-tauri/src/app/invoke.rs:1485 | src-tauri/src/lib.rs:446 |  |
| tauri_ipc | pake | INVOKE | reveal_download | pake | src-tauri/src/inject/toast.js:18 | src-tauri | src-tauri | src-tauri/src/app/invoke.rs::reveal_download | src-tauri/src/app/invoke.rs:1474 | src-tauri/src/lib.rs:447 | the toast's action names the command; src-tauri/src/util.rs:378 shows the toast with action reveal_download after a download |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| npm | update-notifier checks the npm registry for a newer pake-cli | bin/cli.ts:85 |
| npm | installs the template's npm dependencies with pnpm, yarn or npm before the first build | bin/builders/BaseBuilder.ts:222 |
| rustup | downloads rustup-init.sh with curl and runs it when Rust is missing | bin/helpers/rust.ts:87 |
| Logo.dev, Brandfetch, Clearbit, google, favicon.is, jsDelivr, Wrapped website | fetches candidate icon URLs in order until one returns an image | bin/options/icon.ts:737 |
| Wrapped website | the webview window loads the configured URL | src-tauri/src/app/window.rs:930 |
| Wrapped website | downloads a file over HTTP with the page's cookies, user agent and proxy | src-tauri/src/app/invoke.rs:1207 |
| EasyList, AdGuard, uBlock Origin | downloads the filter lists and stores them gzipped in filters/ | scripts/update-filter-lists.mjs:42 |
| apple | submits the macOS DMG for notarization | .github/workflows/single-app.yaml:341 |
| github | uploads the installers to the GitHub release | .github/workflows/single-app.yaml:433 |
| github | builds and pushes the Docker image to ghcr.io | .github/workflows/release.yml:203 |
| npm | publishes pake-cli | .github/workflows/npm-publish.yml:109 |
| crates-io | cargo fetch of the shell's crates | Dockerfile:38 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| src-tauri/.pake | generated pake.json, tauri.conf.json and platform bundle file of one app | bin/utils/dir.ts:14 | filesystem | bin/helpers/merge.ts:592, bin/helpers/merge.ts:600, bin/helpers/merge.ts:589 | src-tauri/src/util.rs:9, src-tauri/src/util.rs:17, bin/builders/BaseBuilder.ts:253 |
| installer output | <name>.<ext> installers in the current folder | bin/builders/BaseBuilder.ts:366 | filesystem | bin/builders/BaseBuilder.ts:367 | action.yml:137 |
| app_data/last-url.txt | text file in the Tauri app data folder | src-tauri/src/app/window.rs:1723 | filesystem | src-tauri/src/util.rs::write_last_url, src-tauri/src/app/window.rs:1724 | src-tauri/src/util.rs::read_last_url, src-tauri/src/app/window.rs:794 |
| app_data/passkeys.json | JSON file (mode 0600) in the app data folder, macOS only | src-tauri/src/app/passkey/mod.rs:37, src-tauri/src/app/window.rs:1577 | filesystem | src-tauri/src/app/passkey/macos.rs:308 | src-tauri/src/app/passkey/macos.rs:283 |
| downloads folder | configured download_dir or the system downloads folder | src-tauri/src/util.rs:298 | filesystem | src-tauri/src/app/invoke.rs:1247, src-tauri/src/app/download.rs:37, src-tauri/src/app/window.rs:1310 |  |
| pake-runtime | folder beside the executable that a runtime-template app reads at launch | src-tauri/src/util.rs:41 | filesystem |  | src-tauri/src/util.rs:27 |
| webview data folder | per-app webview data (cookies, storage) under the data folder | src-tauri/src/util.rs:204 | filesystem | src-tauri/src/app/window.rs:1210 | src-tauri/src/app/window.rs:783 |
| extension settings | settings of a runtime app's web extensions in the app local data folder | src-tauri/src/app/extensions/settings.rs:87 | filesystem | src-tauri/src/app/extensions/settings.rs:395 | src-tauri/src/app/extensions/settings.rs:405 |
| filters | gzipped filter lists in the repository, embedded by include_bytes! | filters/sources.json | filesystem | scripts/update-filter-lists.mjs:49 | src-tauri/src/app/content_blocking.rs:14 |

## 13. Configuration

| declared_in | key | reads | note |
| --- | --- | --- | --- |
| bin/utils/mirror.ts:3 | PAKE_USE_CN_MIRROR | bin/utils/mirror.ts:5 |  |
| bin/builders/MacBuilder.ts:23 | PAKE_CREATE_APP | bin/builders/MacBuilder.ts:23 |  |
| bin/builders/LinuxBuilder.ts:292 | PAKE_VERBOSE | bin/builders/LinuxBuilder.ts:292, bin/builders/LinuxBuilder.ts:332 |  |
| bin/builders/BaseBuilder.ts:297 | NO_STRIP | bin/builders/BaseBuilder.ts:297 |  |
| bin/builders/BaseBuilder.ts:553 | CARGO_TARGET_DIR | bin/builders/BaseBuilder.ts:553, bin/utils/build-workspace.ts:156 |  |
| bin/helpers/rust.ts:19 | CARGO_HOME | bin/helpers/rust.ts:19 |  |
| bin/builders/env.ts:45 | CARGO_PROFILE_RELEASE_PANIC | bin/builders/env.ts:45 |  |
| bin/builders/env.ts:64 | RUSTFLAGS | bin/builders/env.ts:64 |  |
| bin/builders/env.ts:65 | CARGO_ENCODED_RUSTFLAGS | bin/builders/env.ts:65 |  |
| bin/builders/env.ts:84 | RUSTUP_TOOLCHAIN | bin/builders/env.ts:84 |  |
| rollup.config.js:20 | NODE_ENV | rollup.config.js:20, bin/helpers/merge.ts:596 |  |
| rollup.config.js:14 | MACOSX_DEPLOYMENT_TARGET | rollup.config.js:15 |  |
| rollup.config.js:16 | CFLAGS | rollup.config.js:16 |  |
| rollup.config.js:17 | CXXFLAGS | rollup.config.js:17 |  |
| src-tauri/src/lib.rs:20 | PAKE_LINUX_WEBKIT_SAFE_MODE | src-tauri/src/lib.rs:234 |  |
| src-tauri/src/lib.rs:28 | GDK_BACKEND | src-tauri/src/lib.rs:224 |  |
| src-tauri/src/lib.rs:22 | WEBKIT_DISABLE_DMABUF_RENDERER | src-tauri/src/lib.rs:271 |  |
| src-tauri/src/lib.rs:24 | WEBKIT_DISABLE_COMPOSITING_MODE | src-tauri/src/lib.rs:272 |  |
| src-tauri/src/app/invoke.rs:715 | HTTP_PROXY / HTTPS_PROXY / all_proxy | src-tauri/src/app/invoke.rs:715 |  |
| src-tauri/pake.json:1 | pake.json | src-tauri/src/util.rs:14 | window, tray, user agent, proxy and download settings of the template app |
| src-tauri/tauri.conf.json:1 | tauri.conf.json | src-tauri/src/util.rs:21 |  |
| schema/pake.schema.json:1 | CLI config file (--config) | bin/cli.ts:117 |  |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | env | runner | scope | configured_in | before | needs | note | in_daodan | shell | surface | targets | from_docs | also_in | port | interactive | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | pake-cli |  | . | node, tests/index.js, --no-build | ci | dichiarato | .github/workflows/quality-and-test.yml:144 | node tests/index.js --no-build | Runs the fast suite on Linux, Windows and macOS: Vitest, CLI health checks and builder checks, without a real Tauri build. | `{"PAKE_CREATE_APP": "1"}` | node | integration | vitest.config.ts:4 | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/setup-env/action.yml:76"}, {"root": ".", "argv": ["pnpm", "run", "cli:build"], "declared_in": ".github/workflows/quality-and-test.yml:128"}]` | `{"tools": [{"name": "node 22", "at": ".github/actions/setup-env/action.yml:70"}, {"name": "pnpm 10.26.2", "at": ".github/actions/setup-env/action.yml:63"}], "env": [{"name": "PAKE_CREATE_APP", "at": ".github/workflows/quality-and-test.yml:144"}, {"name": "NODE_ENV", "at": ".github/workflows/quality-and-test.yml:148"}]}` | the step also sets CI=true and NODE_ENV=test (lines 147-148); tests/index.js runs npx vitest run (tests/index.js:63) and then node checks of dist/cli.js | not measured |  |  |  |  |  |  |  |  |
| tests | pake-cli |  | . | pnpm, test | ci | dichiarato | .github/workflows/quality-and-test.yml:172 | run: pnpm test | Runs the full suite with a real Tauri build of a test app on each system, after merges to main or dev and on dispatch. |  | node | integration |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/setup-env/action.yml:76"}]` | `{"tools": [{"name": "node 22", "at": ".github/actions/setup-env/action.yml:70"}, {"name": "pnpm 10.26.2", "at": ".github/actions/setup-env/action.yml:63"}, {"name": "rust stable", "at": ".github/actions/setup-env/action.yml:83"}, {"name": "webkit2gtk and build packages on Linux", "at": ".github/actions/setup-env/action.yml:112"}], "env": [{"name": "NODE_ENV", "at": ".github/workflows/quality-and-test.yml:176"}]}` | package.json:50 makes it pnpm run cli:build && cross-env PAKE_CREATE_APP=1 node tests/index.js | not measured |  |  |  |  |  |  |  |  |
| tests | pake-cli |  | . | pnpm, test | project | dichiarato | package.json:50 | "test": "pnpm run cli:build && cross-env PAKE_CREATE_APP=1 node tests/index.js" | Builds the CLI, then runs Vitest, the CLI checks and a real build of a test app. |  | node | integration |  |  | `{"env": [{"name": "PAKE_CREATE_APP", "at": "package.json:50"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| tests | pake-cli |  | . | npx, vitest, run | ci | dichiarato | .github/workflows/npm-publish.yml:100 | run: npx vitest run | Runs the Vitest suites before the npm package is published. |  | vitest | unit | vitest.config.ts:4 | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/npm-publish.yml:91"}]` | `{"tools": [{"name": "node 24", "at": ".github/workflows/npm-publish.yml:86"}, {"name": "pnpm 10.26.2", "at": ".github/workflows/npm-publish.yml:80"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| tests | pake-cli |  | . | docker, run, --rm, --privileged, --device, /dev/fuse, -v, $RUNNER_TEMP/pake-docker-output:/output, pake-validation:local, https://example.com, --name, dockersmoke, --icon, /pake/src-tauri/icons/icon.png, --targets, deb,appimage, --json | ci | dichiarato | .github/workflows/quality-and-test.yml:202 | docker run --rm --privileged --device /dev/fuse | Packages example.com with the Docker image and checks that a .deb and an .AppImage come out. |  | docker | integration |  | `[{"root": ".", "argv": ["docker", "run", "--rm", "pake-validation:local", "--version"], "declared_in": ".github/workflows/quality-and-test.yml:200"}]` | `{"env": [{"name": "RUNNER_TEMP", "at": ".github/workflows/quality-and-test.yml:201"}]}` | the image is built just before by docker/build-push-action (line 189) with tag pake-validation:local; the command spans lines 202-205 | not measured | yes |  |  |  |  |  |  |  |
| tests | pake-cli | App window | . | node, tests/integration/ipc-security.mjs | project | dichiarato | scripts/risk-tier.mjs:74 | node tests/integration/ipc-security.mjs | Checks on a real macOS WebView that only the packaged origins reach the IPC commands and what a download discloses. |  | node | ui |  |  |  | named as a gate of the ipc-permission tier in scripts/risk-tier.mjs; run by hand on macOS, no workflow runs it | not measured |  | webview | pake |  |  |  |  |  |
| tests | pake-cli | App window | . | node, tests/browser/style-injection.mjs | project | dichiarato | tests/browser/style-injection.mjs:1 | node tests/browser/style-injection.mjs | Runs the injected style helper in a Playwright browser. |  | node:test | ui |  |  | `{"tools": [{"name": "playwright", "at": "tests/browser/style-injection.mjs:1"}], "env": [{"name": "PAKE_PLAYWRIGHT_MODULE", "at": "tests/browser/style-injection.mjs:2"}, {"name": "PAKE_BROWSER_EXECUTABLE", "at": "tests/browser/style-injection.mjs:2"}]}` | only the file's header comment writes the command; the other tests/browser/*.mjs files are run the same way | not measured |  | web | pake | yes |  |  |  |  |
| tests | pake-cli | App window | . | node, tests/blocking/run.mjs | project | dichiarato | tests/blocking/run.mjs:9 | node tests/blocking/run.mjs | Loads each page of tests/blocking/sites.txt in an offscreen WKWebView with and without the built-in blocking and fails a page that loses its content. |  | node | ui |  |  | `{"tools": [{"name": "swiftc on macOS", "at": "tests/blocking/run.mjs:78"}]}` | written in the file's header comment; macOS only (tests/blocking/run.mjs:64) | not measured |  | webview | pake | yes |  |  |  |  |
| tests | pake-cli |  | . | node, ./tests/release.js | project | dichiarato | docs/advanced-usage.md:278 | node ./tests/release.js | Runs the release smoke test that packages sample popular apps with the built CLI. |  | node | integration |  |  | `{"tools": [{"name": "rust", "at": "rust-toolchain.toml:2"}]}` | tests/index.js also runs it after a successful real build (tests/index.js:1070); it packages two apps of default_app_list.json with dist/cli.js | not measured |  |  |  | yes |  |  |  |  |
| tests | pake |  | src-tauri | cargo, test, --lib | ci | dichiarato | .github/workflows/quality-and-test.yml:68 | run: cargo test --lib | Runs the Rust unit tests of the shell on Linux (and on Windows, line 99). |  | cargo test | unit |  |  | `{"tools": [{"name": "rust stable", "at": ".github/actions/setup-env/action.yml:83"}, {"name": "webkit2gtk and build packages on Linux", "at": ".github/actions/setup-env/action.yml:112"}]}` |  | not measured |  |  |  |  | .github/workflows/quality-and-test.yml:99 |  |  |  |
| tests | pake |  | src-tauri | cargo, test, --features, content-blocking, content_blocking | project | dichiarato | filters/README.md:13 | cargo test --features content-blocking content_blocking | Checks that every filter list unpacks and that the groups fit WebKit's rule limit. |  | cargo test | unit |  |  |  |  | not measured |  |  |  | yes |  |  |  |  |
| builds | pake-cli |  | . | pnpm, run, cli:build | ci | dichiarato | .github/workflows/quality-and-test.yml:128 | run: pnpm run cli:build | Bundles bin/ into dist/cli.js with rollup. |  |  |  |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/setup-env/action.yml:76"}]` | `{"tools": [{"name": "node 22", "at": ".github/actions/setup-env/action.yml:70"}, {"name": "pnpm 10.26.2", "at": ".github/actions/setup-env/action.yml:63"}]}` |  | not measured |  |  |  |  | .github/workflows/release.yml:125, .github/workflows/npm-publish.yml:103, .github/workflows/pake-cli.yaml:94, .github/workflows/single-app.yaml:148 |  |  |  |
| builds | pake-cli |  | . | cross-env, NODE_ENV=production, rollup, -c | project | dichiarato | package.json:49 | "cli:build": "cross-env NODE_ENV=production rollup -c" | Bundles bin/cli.ts into dist/cli.js with a shebang. |  |  |  |  |  | `{"env": [{"name": "NODE_ENV", "at": "package.json:49"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| builds | pake-cli |  | . | pnpm, run, cli:build | project | dichiarato | Dockerfile:73 | RUN pnpm run cli:build | Builds the CLI inside the Docker image. |  |  |  |  | `[{"root": ".", "argv": ["npm", "install", "-g", "pnpm@10.26.2"], "declared_in": "Dockerfile:55"}, {"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": "Dockerfile:61"}]` |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | pake-cli |  | . | npm, run, cli:build | project | dichiarato | action.yml:57 | npm run cli:build | Builds the CLI inside the GitHub Action when dist/cli.js is missing. |  |  |  |  | `[{"root": ".", "argv": ["npm", "install"], "declared_in": "action.yml:53"}]` |  |  | not measured |  |  |  |  |  |  |  |  |
| builds | pake-cli |  | . | tauri, build | project | dichiarato | package.json:42 | "build": "tauri build" | Builds the template app (src-tauri with its own pake.json) into installers. |  |  |  |  |  | `{"tools": [{"name": "rust", "at": "rust-toolchain.toml:2"}]}` | a wrapper of the crate in src-tauri; the CLI builds with tauri build --config src-tauri/.pake/tauri.conf.json --features cli-build instead (bin/builders/BaseBuilder.ts:522) | not measured |  |  | pake |  |  |  |  |  |
| builds | pake-cli |  | . | tauri, build, --debug | project | dichiarato | package.json:43 | "build:debug": "tauri build --debug" | Builds the template app with a debug profile. |  |  |  |  |  |  |  | not measured |  |  | pake |  |  |  |  |  |
| builds | pake-cli |  | . | tauri, build, --target, universal-apple-darwin | project | dichiarato | package.json:44 | "build:mac": "tauri build --target universal-apple-darwin" | Builds a universal macOS app of the template. |  |  |  |  | `[{"root": ".", "argv": ["rustup", "target", "add", "x86_64-apple-darwin"], "declared_in": ".github/actions/setup-env/action.yml:103"}, {"root": ".", "argv": ["rustup", "target", "add", "aarch64-apple-darwin"], "declared_in": ".github/actions/setup-env/action.yml:104"}]` |  |  | not measured |  |  | pake |  |  |  |  |  |
| builds | pake |  | src-tauri | cargo, build, --release | project | dichiarato | Dockerfile:39 | cargo build --release | Precompiles the shell in the Docker image so the CLI's later builds reuse the dependencies. |  |  |  |  | `[{"root": "src-tauri", "argv": ["cargo", "fetch"], "declared_in": "Dockerfile:38"}]` |  |  | not measured |  |  |  |  |  |  |  |  |
| starts | pake-cli |  | . | node, dist/cli.js, "${ARGS[@]}", --targets, deb,appimage | ci | dichiarato | .github/workflows/single-app.yaml:236 | node dist/cli.js "${ARGS[@]}" --targets deb,appimage | Packages one popular app as .deb and .AppImage on Linux. |  |  |  |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/setup-env/action.yml:76"}]` |  | ARGS is built from the step's INPUT_* variables (URL, name, icon, window flags); the release workflow downloads dist/cli.js as an artifact first | not measured | yes |  |  |  |  |  |  |  |
| starts | pake-cli |  | . | node, dist/cli.js, "${ARGS[@]}", --targets, universal, --multi-arch | ci | dichiarato | .github/workflows/single-app.yaml:297 | --targets universal --multi-arch | Packages one popular app as a universal macOS DMG. |  |  |  |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/setup-env/action.yml:76"}]` | `{"env": [{"name": "TAURI_BUNDLER_DMG_IGNORE_CI", "at": ".github/workflows/single-app.yaml:266"}]}` |  | not measured | yes |  |  |  |  |  |  |  |
| starts | pake-cli |  | . | node, dist/cli.js, $args | ci | dichiarato | .github/workflows/single-app.yaml:386 | node dist/cli.js $args | Packages one popular app as an x64 MSI on Windows (PowerShell). |  |  |  |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/setup-env/action.yml:76"}]` |  |  | not measured | yes |  |  |  | .github/workflows/pake-cli.yaml:229 |  |  |  |
| starts | pake-cli |  | . | node, dist/cli.js, "${ARGS[@]}" | ci | dichiarato | .github/workflows/pake-cli.yaml:168 | node dist/cli.js "${ARGS[@]}" | Packages the dispatched URL on Linux or macOS. |  |  |  |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/actions/setup-env/action.yml:76"}, {"root": ".", "argv": ["pnpm", "run", "cli:build"], "declared_in": ".github/workflows/pake-cli.yaml:94"}]` |  |  | not measured | yes |  |  |  |  |  |  |  |
| starts | pake-cli |  | . | node, dist/cli.js, "${ARGS[@]}" | project | dichiarato | action.yml:129 | node dist/cli.js "${ARGS[@]}" | Packages a URL inside another repository's workflow through the composite action. | `{"PAKE_CREATE_APP": "1"}` |  |  |  | `[{"root": ".", "argv": ["npm", "install"], "declared_in": "action.yml:53"}, {"root": ".", "argv": ["npm", "run", "cli:build"], "declared_in": "action.yml:57"}]` | `{"env": [{"name": "PAKE_CREATE_APP", "at": "action.yml:105"}]}` | PAKE_CREATE_APP is exported on line 105, before the command | not measured | yes |  |  |  |  |  |  |  |
| starts | pake-cli | App window | . | cross-env, NODE_ENV=development, rollup, -c, -w | project | dichiarato | package.json:47 | "cli": "cross-env NODE_ENV=development rollup -c -w" | Watches bin/, rebuilds dist/dev.js and reruns it with the given URL, which starts the app with tauri dev. |  |  |  |  |  | `{"env": [{"name": "NODE_ENV", "at": "package.json:47"}]}` | the rollup dev plugin spawns node ./dist/dev.js with the arguments after -- (rollup.config.js:98); docs/contributing.md:17 writes pnpm run cli:dev -- https://web.telegram.org/k/ | not measured |  | webview |  |  | package.json:48 |  | yes |  |
| starts | pake-cli | App window | . | pnpm, run, tauri, dev | project | dichiarato | package.json:41 | "dev": "pnpm run tauri dev" | Starts the template app (src-tauri with its own pake.json) in development mode. |  |  |  |  |  | `{"tools": [{"name": "rust", "at": "rust-toolchain.toml:2"}]}` | tauri dev compiles and runs the crate pake in src-tauri (the shell); no dev server: frontendDist is ../dist (src-tauri/tauri.conf.json:18) and the window loads the URL of src-tauri/pake.json:4; start (package.json:40) runs pnpm run dev | not measured |  | webview | pake |  | package.json:40 |  |  |  |
| starts |  |  | . | node, /pake/dist/cli.js | project | dichiarato | Dockerfile:77 | ENTRYPOINT ["node", "/pake/dist/cli.js"] | Runs the CLI in the Docker image, which compiles the shell and writes Linux packages to /output. |  |  |  |  |  |  | runs in /output inside the image, where the project is copied to /pake; arguments (URL and options) follow docker run, as in .github/workflows/quality-and-test.yml:204 | not measured |  |  |  |  |  |  |  | yes |
| prepares | pake-cli |  | . | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/actions/setup-env/action.yml:76 | run: pnpm install --frozen-lockfile | Installs the npm dependencies from the lockfile in every CI job that sets up Node. |  |  |  |  |  | `{"tools": [{"name": "node 22", "at": ".github/actions/setup-env/action.yml:70"}, {"name": "pnpm 10.26.2", "at": ".github/actions/setup-env/action.yml:63"}]}` |  | not measured |  |  |  |  | .github/workflows/npm-publish.yml:91 |  |  |  |
| prepares | pake-cli |  | . | pnpm, install, --frozen-lockfile | project | dichiarato | Dockerfile:61 | pnpm install --frozen-lockfile | Installs the npm dependencies in the Docker image. |  |  |  |  | `[{"root": ".", "argv": ["npm", "install", "-g", "pnpm@10.26.2"], "declared_in": "Dockerfile:55"}]` |  |  | not measured |  |  |  |  |  |  |  |  |
| prepares | pake-cli |  | . | npm, install | project | dichiarato | action.yml:53 | npm install | Installs the npm dependencies in the GitHub Action. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |
| prepares | pake |  | src-tauri | cargo, fetch | project | dichiarato | Dockerfile:38 | cargo fetch | Downloads the shell's crates in the Docker image. |  |  |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |
| prepares | pake |  | . | rustup, target, add, x86_64-apple-darwin | ci | dichiarato | .github/actions/setup-env/action.yml:103 | rustup target add x86_64-apple-darwin | Adds the Intel macOS target for universal builds. |  |  |  |  |  |  | line 104 adds aarch64-apple-darwin the same way | not measured |  |  |  |  |  |  |  |  |
| prepares | pake-cli |  | . | node, scripts/update-filter-lists.mjs | project | dichiarato | filters/README.md:13 | node scripts/update-filter-lists.mjs | Downloads the filter lists and stores them gzipped in filters/, which the content-blocking feature embeds. |  |  |  |  |  |  | run before a runtime release (scripts/update-filter-lists.mjs:4) | not measured |  |  | pake | yes |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | rests_on | before | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | pake-cli | . | node, --inspect-brk, dist/cli.js, https://example.com, --name, Example | proposal | proposto | Runs the CLI under the Node inspector to step through one packaging run. | the CLI is a Node program started as node dist/cli.js and node --inspect is Node's documented way to attach a debugger; no debug configuration exists | package.json:11, .github/workflows/quality-and-test.yml:204 | `[{"root": ".", "argv": ["pnpm", "run", "cli:build"], "declared_in": ".github/workflows/quality-and-test.yml:128"}]` | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PAKE_CREATE_APP | On macOS makes the CLI build a .app instead of a .dmg. | no | pake-cli | tests, builds | bin/builders/MacBuilder.ts:23 | no | app bundle instead of DMG on macOS |  | `[{"where": "ci", "at": ".github/workflows/quality-and-test.yml:144", "how": "literal"}, {"where": "script", "at": "package.json:50", "how": "literal"}, {"where": "script", "at": "action.yml:105", "how": "literal"}]` |
| NODE_ENV | Chooses the production bundle (bin/cli.ts) or the development one (bin/dev.ts). | no | pake-cli | builds, tests, starts | rollup.config.js:20, bin/helpers/merge.ts:596 | no |  |  | `[{"where": "script", "at": "package.json:49", "how": "literal"}, {"where": "script", "at": "package.json:47", "how": "literal"}, {"where": "ci", "at": ".github/workflows/quality-and-test.yml:148", "how": "literal"}]` |
| PAKE_USE_CN_MIRROR | Uses rsproxy.cn and registry.npmmirror.com instead of rustup, crates.io and npm. | no | pake-cli | prepares, builds | bin/utils/mirror.ts:5 | no | Chinese mirrors |  |  |
| NO_STRIP | Skips linuxdeploy's strip step of an AppImage build. | no | pake-cli | builds | bin/builders/BaseBuilder.ts:297 | no | AppImage without strip |  |  |
| CARGO_TARGET_DIR | Cargo's output folder the CLI reads the bundles from. | no | pake-cli | builds, tests | bin/builders/BaseBuilder.ts:553, tests/integration/build-workspace.mjs:42 | no |  | bin/builders/BaseBuilder.ts:553 |  |
| PAKE_VERBOSE | Prints the full Linux build output. | no | pake-cli | builds | bin/builders/LinuxBuilder.ts:292 | no | verbose Linux builds |  |  |
| CARGO_HOME | Where the CLI looks for cargo before installing Rust. | no | pake-cli | prepares, builds | bin/helpers/rust.ts:19 | no |  |  |  |
| CARGO_PROFILE_RELEASE_PANIC | Overrides the panic strategy the CLI sets for release builds. | no | pake-cli | builds | bin/builders/env.ts:45 | no |  |  |  |
| RUSTFLAGS | Rust compiler flags the CLI extends for Windows GNU builds. | no | pake-cli | builds | bin/builders/env.ts:64 | no |  |  |  |
| CARGO_ENCODED_RUSTFLAGS | Encoded Rust compiler flags the CLI extends instead of RUSTFLAGS for Windows GNU builds when set. | no | pake-cli | builds | bin/builders/env.ts:65 | no |  |  |  |
| RUSTUP_TOOLCHAIN | Toolchain of a Windows GNU build. | no | pake-cli | builds | bin/builders/env.ts:84 | no |  | bin/builders/env.ts:84 |  |
| MACOSX_DEPLOYMENT_TARGET | Minimum macOS version set while bundling on macOS. | no | pake-cli | builds | rollup.config.js:15 | no |  | rollup.config.js:15 |  |
| CFLAGS | C compiler flags set while bundling on macOS. | no | pake-cli | builds | rollup.config.js:16 | no |  | rollup.config.js:16 |  |
| CXXFLAGS | C++ compiler flags set while bundling on macOS. | no | pake-cli | builds | rollup.config.js:17 | no |  | rollup.config.js:17 |  |
| TAURI_BUNDLER_DMG_IGNORE_CI | Lets Tauri's DMG bundler run its Finder layout in CI. | no |  | release | .github/workflows/single-app.yaml:266 | no |  |  | `[{"where": "ci", "at": ".github/workflows/single-app.yaml:266", "how": "literal"}]` |
| PAKE_LINUX_WEBKIT_SAFE_MODE | Forces or disables the WebKitGTK renderer workarounds of a Linux app. | no | pake | starts | src-tauri/src/lib.rs:234 | no | Linux WebKit renderer workarounds |  |  |
| GDK_BACKEND | GTK display backend, which the app sets to wayland on pure Wayland sessions. | no | pake | starts | src-tauri/src/lib.rs:224 | no |  |  |  |
| WEBKIT_DISABLE_DMABUF_RENDERER | WebKitGTK renderer switch the app sets unless already given. | no | pake | starts | src-tauri/src/lib.rs:271 | no |  |  |  |
| WEBKIT_DISABLE_COMPOSITING_MODE | WebKitGTK compositing switch the app sets unless already given. | no | pake | starts | src-tauri/src/lib.rs:272 | no |  |  |  |
| WEBKIT_DMABUF_RENDERER_FORCE_SHM | WebKitGTK shared-memory renderer switch the app sets unless already given. | no | pake | starts | src-tauri/src/lib.rs:276 | no |  |  |  |
| PAKE_DUMP_BLOCKING | Folder an ignored Rust test writes the converted lists to for tests/blocking/run.mjs. | no | pake | tests | src-tauri/src/app/content_blocking.rs:1399 | no | dump of the blocking lists |  |  |
| PAKE_PLAYWRIGHT_MODULE | Selects an installed Playwright module for the browser checks. | no | pake-cli | tests | tests/browser/fullscreen.mjs:7 | no |  |  |  |
| PAKE_BROWSER_EXECUTABLE | Selects a browser executable for the browser checks. | no | pake-cli | tests | tests/browser/fullscreen.mjs:22 | no |  |  |  |
| PAKE_INJECT_ROOT | Folder of the injected scripts the browser checks load. | no | pake-cli | tests | tests/browser/fullscreen.mjs:14 | no |  |  |  |
| PAKE_STYLE_SOURCE | Selects an earlier style helper for regression runs. | no | pake-cli | tests | tests/browser/style-injection.mjs:11 | no |  |  |  |
| PAKE_CLI_SOURCE | CLI bundle the build workspace check runs. | no | pake-cli | tests | tests/integration/build-workspace.mjs:55 | no |  | tests/integration/build-workspace.mjs:55 |  |
| PAKE_SIGNING_IDENTITY | macOS code signing identity of the popular apps; ad-hoc signing without it. | yes |  | release | .github/workflows/single-app.yaml:157 | no | Developer ID signing |  | `[{"where": "ci", "at": ".github/workflows/release.yml:150", "how": "secret"}]` |
| PAKE_CERTIFICATE_P12 | Base64 signing certificate imported into a temporary keychain. | yes |  | release | .github/workflows/single-app.yaml:158 | no | Developer ID signing |  | `[{"where": "ci", "at": ".github/workflows/release.yml:151", "how": "secret"}]` |
| PAKE_CERTIFICATE_PASSWORD | Password of the signing certificate. | yes |  | release | .github/workflows/single-app.yaml:159 | no | Developer ID signing |  | `[{"where": "ci", "at": ".github/workflows/release.yml:152", "how": "secret"}]` |
| PAKE_NOTARIZE_APPLE_ID | Apple ID used to notarize the DMGs; notarization is skipped without it. | yes |  | release | .github/workflows/single-app.yaml:323 | no | notarization |  | `[{"where": "ci", "at": ".github/workflows/release.yml:153", "how": "secret"}]` |
| PAKE_NOTARIZE_TEAM_ID | Apple team id for notarization. | yes |  | release | .github/workflows/single-app.yaml:324 | no | notarization |  | `[{"where": "ci", "at": ".github/workflows/release.yml:154", "how": "secret"}]` |
| PAKE_NOTARIZE_PASSWORD | App-specific password for notarization. | yes |  | release | .github/workflows/single-app.yaml:325 | no | notarization |  | `[{"where": "ci", "at": ".github/workflows/release.yml:155", "how": "secret"}]` |
| RUNNER_TEMP | Temporary folder of the GitHub runner that receives the Docker packaging output. | no |  | tests | .github/workflows/quality-and-test.yml:201 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/quality-and-test.yml:201", "how": "variable"}]` |
| GH_TOKEN | Token the manual npm publish uses to check the quality run with gh. | yes |  | release | .github/workflows/npm-publish.yml:45 | no | manual publish gate |  | `[{"where": "ci", "at": ".github/workflows/npm-publish.yml:45", "how": "secret"}]` |
| ALL_PROXY | Proxy the app's downloads go through when no proxy is configured in pake.json. | no | pake | starts | src-tauri/src/app/invoke.rs:707 | no | download proxy |  |  |
| all_proxy | Proxy the app's downloads go through when no proxy is configured in pake.json. | no | pake | starts | src-tauri/src/app/invoke.rs:708 | no | download proxy |  |  |
| HTTP_PROXY | Proxy the app's downloads go through when no proxy is configured in pake.json. | no | pake | starts | src-tauri/src/app/invoke.rs:709 | no | download proxy |  |  |
| http_proxy | Proxy the app's downloads go through when no proxy is configured in pake.json. | no | pake | starts | src-tauri/src/app/invoke.rs:710 | no | download proxy |  |  |
| HTTPS_PROXY | Proxy the app's downloads go through when no proxy is configured in pake.json. | no | pake | starts | src-tauri/src/app/invoke.rs:711 | no | download proxy |  |  |
| https_proxy | Proxy the app's downloads go through when no proxy is configured in pake.json. | no | pake | starts | src-tauri/src/app/invoke.rs:712 | no | download proxy |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| gallery/ | data: site recipes (URL, icon, injected CSS or JS) shown by the Pake apps for Mac and Windows, which live outside this repository; here only tests/unit/gallery.test.ts reads them |
| who writes the pake-runtime folder | the runtime template reads it (src-tauri/src/util.rs:41) but the builder that fills it is not in this repository |
| docs/, README*.md, llms.txt, CONTRIBUTING.md, CODE_OF_CONDUCT.md, TRADEMARK.md, LICENSE, LICENSE-EXCEPTION | documentation |
| .claude/, .agents/, .claude-plugin/, plugins/, AGENTS.md, .github/copilot-instructions.md, .github/ISSUE_TEMPLATE/, .github/FUNDING.yml | AI agent rules and skills, issue templates and funding: documentation and tooling, no running code |
| assets/, CONTRIBUTORS.svg, .editorconfig, .prettierignore, .gitattributes, .gitignore | images (CONTRIBUTORS.svg is generated by the contributors job) and editor or formatter settings |
| Chinese mirrors rsproxy.cn and registry.npmmirror.com | used instead of rustup, crates.io and npm when PAKE_USE_CN_MIRROR is set (bin/utils/mirror.ts:3, bin/builders/env.ts:189, bin/helpers/rust.ts:96); not drawn as separate nodes |
| sign-in popups, basic auth and certificate handling of the wrapped site | src-tauri/src/app/auth.rs and window.rs route them inside the window; the site's own login is outside the system, so no login flow is drawn |
| the remaining IPC commands (close_notification, increment_dock_badge, set_dock_badge_label, clear_dock_badge, update_theme_mode, set_zoom, webview_navigate, set_title_bar_color, quit_app, reveal_download) | listed as routes of IPC commands and joined to callers in graph.json; not drawn as separate flows |
| Browser extensions and Launch at login | nodes of the runtime template with no flow drawn: who installs the extensions and the login setting is the unseen builder |

### Of the graph

| what | why |
| --- | --- |
| no HTTP routes | the system is a CLI and a desktop shell; its entry points are the CLI command, thirteen Tauri IPC commands and window, tray, shortcut and webview events |
| Tauri plugin commands called by the injected scripts (plugin:window\|*, plugin:shell\|open, notification plugin) | handled by Tauri's own plugins, not by project code (src-tauri/src/inject/bridge.js:34, src-tauri/src/inject/event.js:879); not listed as routes |
| keyboard shortcuts and page hooks inside the injected scripts | about 1,700 lines of src-tauri/src/inject/event.js and the other scripts bind shortcuts, link handling and fullscreen; only the hooks that reach an IPC command are enumerated, through routes |
| individual tests | 76 Vitest files under tests/unit and tests/integration and 188 Rust #[test] functions in src-tauri/src are counted as suites in entry_points.test, not one by one |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| pake | no debug configuration for the Rust shell | no .vscode or launch configuration; profile.dev keeps line tables for lldb (src-tauri/Cargo.toml:172) but no command attaches a debugger, and the brief's attach conventions do not cover Rust | no_debug |
| pake-cli | format (package.json:51), format:check (package.json:52), release:check (package.json:53), update (package.json:54), analyze with cargo bloat (package.json:45), node scripts/check-release-version.mjs (.github/workflows/npm-publish.yml:94), npm pack --dry-run (.github/workflows/npm-publish.yml:106), npm publish (.github/workflows/npm-publish.yml:109), npx prettier --write (.github/workflows/update-contributors.yml:61), node scripts/check-incidents.mjs and node scripts/risk-tier.mjs (scripts/check-incidents.mjs:4, scripts/risk-tier.mjs:4) | format, lint, release and review commands, none of the five kinds | other_kind |
| pake | cargo fmt --all -- --color=always --check (.github/workflows/quality-and-test.yml:62), cargo hack --feature-powerset clippy (.github/workflows/quality-and-test.yml:65), cargo clippy --all-targets (.github/workflows/quality-and-test.yml:95 and 96), cargo fmt --all --manifest-path src-tauri/Cargo.toml (.github/workflows/update-contributors.yml:64) | format and lint commands | other_kind |
|  | Pake has no login of its own | the CLI and the packaged app ask for no account; any sign-in belongs to the wrapped website, and passkeys are answered for that site (src-tauri/src/app/passkey) | no_login |
|  | signing and notarizing the macOS releases | an Apple Developer ID certificate and Apple ID for notarization come from CI secrets (.github/workflows/release.yml:150-155) | external_account_required |
| pake-cli | API keys of Logo.dev and Brandfetch written in bin/options/icon.ts:85 | the icon resolver's keys are constants in the source, not variables; the values were not read | secret_in_source |
|  | INPUT_* variables of the workflows and action.yml | each step maps workflow inputs to INPUT_* variables and builds the CLI's ARGS from them; they are plumbing of the inputs, not listed one by one | not_established |
| pake | operating-system variables the shell reads (DISPLAY, WAYLAND_DISPLAY, XDG_CURRENT_DESKTOP, XDG_SESSION_DESKTOP, DESKTOP_SESSION, NIRI_SOCKET, XDG_CONFIG_HOME, HOME, LANG, LC_ALL, LC_MESSAGES, LANGUAGE) | supplied by the desktop session (src-tauri/src/lib.rs:225, src-tauri/src/util.rs:415, src-tauri/src/app/autostart.rs:155), not by a person preparing a run | not_established |
