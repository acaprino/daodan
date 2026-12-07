# GUI for SingBox (`gui-for-singbox`)

Written by `python tests/references/case_pages.py` from the references in `examples/gui-for-singbox/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/GUI-for-Cores/GUI.for.SingBox |
| commit | 4e457a9f8ec26f51be896fb3067c59e668a684e7 |
| licence | GPL-3.0-only AND MIT (generated Wails runtime package) |
| why | Desktop companion application with Go/Wails hosting Vue 3/Vite assets, a native system tray, local UI settings and Wails lifecycle events. CI builds Windows, macOS and Linux packages from common frontend artifacts and separately bundles rolling-release UI assets. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 14 |
| flows | 6 |
| flow steps | 27 |
| modules | 2 |
| entry points | 11 |
| routes joined to callers | 2 |
| external calls | 4 |
| stores | 1 |
| declared commands | 11 |
| proposed commands | 2 |
| environment variables | 2 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | evidence | family | registry | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GUI for SingBox | applicazione |  |  | Desktop application composed of a Go native host and a Vue webview. | `[{"at": "main.go:40", "has": "wails.Run"}]` | main.go, bridge, frontend |  |  |  |  |  |
| Wails native host | funzionalità |  | GUI for SingBox | Creates the embedded webview, exposes the app binding and manages native window lifetime. | `[{"at": "main.go:77", "has": "AssetServer"}, {"at": "main.go:108", "has": "Bind: []any"}]` | main.go, bridge/bridge.go, wails.json |  |  |  |  |  |
| Vue desktop webview | schermata |  | GUI for SingBox | Renders and initializes the Vue application inside the desktop webview. | `[{"at": "frontend/src/main.ts:24", "has": "app.mount('#app')"}, {"at": "frontend/src/App.vue:20", "has": "<AppShell v-else"}]` | frontend/src/main.ts, frontend/src/App.vue |  |  |  |  |  |
| Webview bootstrap | funzionalità |  | GUI for SingBox | Initializes local UI stores before switching from the splash to the app shell. | `[{"at": "frontend/src/hooks/useAppBootstrap.ts:34", "has": "appSettings.setupAppSettings()"}, {"at": "frontend/src/hooks/useAppBootstrap.ts:59", "has": "loading.value = false"}]` | frontend/src/hooks/useAppBootstrap.ts |  |  |  |  |  |
| Desktop shell and navigation | funzionalità |  | GUI for SingBox | Routes between desktop views in the webview and hosts shared overlays. | `[{"at": "frontend/src/components/_common/AppShell.vue:25", "has": "<RouterView"}, {"at": "frontend/src/router/index.ts:6", "has": "createWebHashHistory"}]` | frontend/src/components/_common/AppShell.vue, frontend/src/router, frontend/src/hooks/useAppLifecycle.ts |  |  |  |  |  |
| Appearance and application settings | funzionalità |  | GUI for SingBox | Loads and saves application settings, and applies appearance options in the webview. | `[{"at": "frontend/src/stores/appSettings.ts:131", "has": "WriteFile(UserFilePath, config)"}, {"at": "frontend/src/stores/appSettings.ts:219", "has": "applyAppSettings.theme"}]` | frontend/src/stores/appSettings.ts, frontend/src/views/SettingsView |  |  |  |  |  |
| Local settings file bridge | funzionalità |  | GUI for SingBox | Transports the app settings reads and writes between Vue and Go. | `[{"at": "frontend/src/bridge/io.ts:9", "has": "Bridge.WriteFile"}, {"at": "frontend/src/bridge/io.ts:21", "has": "Bridge.ReadFile"}, {"at": "bridge/io.go:81", "has": "file.WriteAt(data, start)"}]` | frontend/src/bridge/io.ts, bridge/io.go |  |  |  |  |  |
| System tray lifecycle | funzionalità |  | GUI for SingBox | Creates the system tray and exposes show and exit menu actions. | `[{"at": "bridge/tray.go:12", "has": "systray.RunWithExternalLoop"}, {"at": "bridge/tray.go:33", "has": "addClickMenuItem(\"Exit\""}]` | bridge/tray.go |  |  |  |  |  |
| Frontend and package build | altro |  | GUI for SingBox | Builds and packages platform binaries from common frontend artifacts. | `[{"at": ".github/workflows/release.yml:32", "has": "pnpm build-only"}, {"at": ".github/workflows/release.yml:64", "has": "wails build"}, {"at": ".github/workflows/release.yml:156", "has": "webkit2_41"}]` | .github/workflows/release.yml, .github/workflows/rolling-release.yml, build, frontend/package.json |  |  |  |  |  |
| Desktop user | attore | external |  | Interacts with desktop navigation, preferences, close behavior and tray actions. | `[{"at": "bridge/tray.go:31", "has": "addClickMenuItem(\"Show\""}, {"at": "frontend/src/router/routes.ts:67", "has": "'/settings'"}]` |  | bridge/tray.go:31, frontend/src/router/routes.ts:67 |  |  |  |  |
| Wails desktop runtime | servizio o API | external |  | Wails native host provides webview, event, window and notification lifecycle APIs. | `[{"at": "main.go:40", "has": "wails.Run"}, {"at": "main.go:96", "has": "runtime.InitializeNotifications"}]` |  | main.go:40, main.go:96 | provider | wails | native window and webview runtime | local Wails API |
| Operating system tray | servizio o API | external |  | Native desktop tray integrates the application's icon and menu callbacks. | `[{"at": "bridge/tray.go:13", "has": "systray.SetIcon"}, {"at": "bridge/tray.go:26", "has": "systray.AddMenuItem"}]` |  | bridge/tray.go:13, bridge/tray.go:26 | provider |  | system tray menu and icon | local platform API via systray |
| Local UI settings | filesystem | external |  | App-local YAML settings store under the selected data directory. | `[{"at": "frontend/src/constant/app.ts:18", "has": "UserFilePath"}, {"at": "bridge/bridge.go:59", "has": "initDataDir"}]` |  | frontend/src/constant/app.ts:18, bridge/bridge.go:59 |  |  |  |  |
| Github Actions | servizio o API | external |  | Runs release build stages and carries the shared frontend artifact between jobs. | `[{"at": ".github/workflows/release.yml:33", "has": "actions/upload-artifact"}, {"at": ".github/workflows/release.yml:50", "has": "actions/download-artifact"}]` |  | .github/workflows/release.yml:33, .github/workflows/release.yml:50 | provider | github.actions | release packaging and shared artifacts | GitHub Actions workflow |

## 4. Flows

### Start and initialize the application webview

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Desktop user, Vue desktop webview, Wails native host, Wails desktop runtime, Webview bootstrap, Appearance and application settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Desktop user | Opens the desktop application. |

**Effects**

| node | what |
| --- | --- |
| Vue desktop webview | The app transitions from its splash screen to the desktop shell. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Wails native host | create native application | attiva | main.go:30 | func main() |
| 2 | Wails native host | Wails desktop runtime | initialize native webview | chiama | main.go:40 | wails.Run |
| 3 | Wails desktop runtime | Vue desktop webview | embedded frontend assets | trasferisce | main.go:78 | Assets:     assets |
| 4 | Vue desktop webview | Webview bootstrap | bootstrap the UI | chiama | frontend/src/App.vue:6 | useAppBootstrap() |
| 5 | Webview bootstrap | Appearance and application settings | load app settings alongside the other stores | chiama | frontend/src/hooks/useAppBootstrap.ts:34 | appSettings.setupAppSettings() |
| 6 | Webview bootstrap | Vue desktop webview | splash completion | trasferisce | frontend/src/hooks/useAppBootstrap.ts:59 | loading.value = false |

### Navigate desktop views

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Desktop user, Vue desktop webview, Desktop shell and navigation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Desktop user | Selects a view using the desktop navigation. |

**Effects**

| node | what |
| --- | --- |
| Vue desktop webview | The selected component appears under the kept-alive route view. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Desktop shell and navigation | navigation control | attiva | frontend/src/components/_common/AppShell.vue:20 | <NavigationBar |
| 2 | Desktop shell and navigation | Vue desktop webview | selected local route component | trasferisce | frontend/src/components/_common/AppShell.vue:25 | <RouterView |

### Read and persist application appearance settings

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Desktop user, Local UI settings, Appearance and application settings, Local settings file bridge |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Desktop user | Adjusts appearance settings in the application. |

**Effects**

| node | what |
| --- | --- |
| Local UI settings | The application settings YAML is updated locally. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Appearance and application settings | appearance choices | attiva | frontend/src/stores/appSettings.ts:219 | applyAppSettings.theme |
| 2 | Local UI settings | Local settings file bridge | saved UI settings | legge | bridge/io.go:94 | os.Open(fullPath) |
| 3 | Local settings file bridge | Appearance and application settings | load saved settings before editing | trasferisce | frontend/src/stores/appSettings.ts:135 | ignoredError(ReadFile, UserFilePath) |
| 4 | Appearance and application settings | Local settings file bridge | debounced YAML save | chiama | frontend/src/stores/appSettings.ts:131 | WriteFile(UserFilePath, config) |
| 5 | Local settings file bridge | Local UI settings | save settings file | scrive | bridge/io.go:81 | file.WriteAt(data, start) |

### Handle closing the window

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Desktop user, Wails desktop runtime, Wails native host, Desktop shell and navigation, Appearance and application settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Desktop user | Closes the desktop window. |

**Effects**

| node | what |
| --- | --- |
| Wails desktop runtime | The frontend chooses to hide the window or exit according to its setting. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Wails native host | close request | attiva | main.go:99 | OnBeforeClose: |
| 2 | Wails native host | Desktop shell and navigation | before-exit event | trasferisce | main.go:105 | "onBeforeExitApp" |
| 3 | Appearance and application settings | Desktop shell and navigation | reads exitOnClose preference | legge | frontend/src/hooks/useAppLifecycle.ts:46 | appSettings.app.exitOnClose |
| 4 | Desktop shell and navigation | Wails desktop runtime | hide the window when keeping the app active | chiama | frontend/src/hooks/useAppLifecycle.ts:51 | WindowHide() |
| 5 | Desktop shell and navigation | Wails native host | request exit when enabled | chiama | frontend/src/hooks/useAppLifecycle.ts:47 | exitApp() |

### Open the main window from the system tray

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Desktop user, Vue desktop webview, Operating system tray, System tray lifecycle, Wails native host |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Desktop user | Selects Show from the native tray menu. |

**Effects**

| node | what |
| --- | --- |
| Vue desktop webview | The main desktop window is shown. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Operating system tray | tray menu interaction | attiva | bridge/tray.go:16 | menu.ShowMenu() |
| 2 | Operating system tray | System tray lifecycle | registered Show callback | trasferisce | bridge/tray.go:31 | addClickMenuItem("Show" |
| 3 | System tray lifecycle | Wails native host | show window | chiama | bridge/tray.go:31 | a.ShowMainWindow() |
| 4 | Wails native host | Vue desktop webview | show the existing main window | trasferisce | bridge/bridge.go:149 | runtime.WindowShow(a.Ctx) |

### Build frontend assets and native release packages

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Frontend and package build, Vue desktop webview, Wails native host |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Runs on a matching release tag. |

**Effects**

| node | what |
| --- | --- |
| Frontend and package build | Windows, macOS and Linux jobs produce separate packages from the shared renderer assets. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Frontend and package build | tag build and release job | attiva | .github/workflows/release.yml:6 | - "v*" |
| 2 | Frontend and package build | Vue desktop webview | compile renderer assets | chiama | .github/workflows/release.yml:32 | pnpm build-only |
| 3 | Vue desktop webview | Frontend and package build | transfer frontend-dist artifact | trasferisce | .github/workflows/release.yml:52 | name: frontend-dist |
| 4 | Frontend and package build | Wails native host | package platform Wails builds | chiama | .github/workflows/release.yml:107 | wails build |
| 5 | Frontend and package build | Github Actions | upload native package output | trasferisce | .github/workflows/release.yml:78 | path: build/bin/*.zip |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| go-module | . | go.mod |
| npm-package | frontend | frontend/package.json |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | technologies | toolchains | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| guiforcores | webview | . | go | go.mod |  | go, json, yaml | go, wails, systray | `[{"tool": "go", "version": "1.27.3", "declared_in": "go.mod:3"}]` | yes | Wails desktop app in Go that manages a sing-box core, with a system tray, and hosts the Vue interface in a webview. |
| frontend | webview | frontend | pnpm | frontend/package.json | frontend/pnpm-lock.yaml | typescript, vue, less, html | vue, vite, pinia, vue-router, vue-i18n, wails |  | yes | Vue 3 and Vite interface of GUI.for.SingBox for profiles, subscriptions, rulesets, plugins and the core, shown in the Wails webview. |

## 7. Edges between modules

| kind | from | to | at |
| --- | --- | --- | --- |
| embedded-assets | guiforcores | frontend | main.go:21 |
| wails-binding | frontend | guiforcores | frontend/src/bridge/io.ts:1 |

## 8. External services and projects

| name | type | declared_in | registry |
| --- | --- | --- | --- |
| Wails desktop runtime | servizio o API | main.go:40, main.go:96 | wails |
| Operating system tray | servizio o API | bridge/tray.go:13, bridge/tray.go:26 |  |
| Github Actions | servizio o API | .github/workflows/release.yml:33, .github/workflows/release.yml:50 | github.actions |

## 9. Entry points

### main

| module | what | symbol | at |
| --- | --- | --- | --- |
| guiforcores | Wails native app entry point | main.go::main | main.go:30 |
| frontend | Vue app mount |  | frontend/src/main.ts:24 |

### screen

| module | what | at |
| --- | --- | --- |
| frontend | Overview | frontend/src/router/routes.ts:13 |
| frontend | Profiles | frontend/src/router/routes.ts:22 |
| frontend | Subscriptions | frontend/src/router/routes.ts:31 |
| frontend | Rulesets | frontend/src/router/routes.ts:40 |
| frontend | Plugins | frontend/src/router/routes.ts:49 |
| frontend | Scheduled tasks | frontend/src/router/routes.ts:58 |
| frontend | Settings | frontend/src/router/routes.ts:67 |

### event

| module | what | at |
| --- | --- | --- |
| frontend | Handles another app invocation | frontend/src/hooks/useAppLifecycle.ts:43 |
| frontend | Handles the native before-exit event | frontend/src/hooks/useAppLifecycle.ts:45 |

## 10. Routes and their callers

| method | path | what | caller | handler |
| --- | --- | --- | --- | --- |
| INVOKE | ReadFile | Wails file bridge for loading local UI settings. | frontend/src/bridge/io.ts:21 | bridge/io.go:89 |
| INVOKE | WriteFile | Wails file bridge for persisting local UI settings. | frontend/src/bridge/io.ts:9 | bridge/io.go:24 |

## 11. Calls to external services

| kind | to | caller | at | operation |
| --- | --- | --- | --- | --- |
| native lifecycle | Wails desktop runtime | main.go:40 | main.go:40 | Run |
| native lifecycle | Wails desktop runtime | main.go:96 | main.go:96 | InitializeNotifications |
| native event | Wails desktop runtime | main.go:105 | main.go:105 | Emit the before-exit event |
| platform tray | Operating system tray | bridge/tray.go:12 | bridge/tray.go:12 | Initialize the system tray |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| local UI settings YAML | filesystem | frontend/src/constant/app.ts:18 | frontend/src/stores/appSettings.ts:135, bridge/io.go:94 | frontend/src/stores/appSettings.ts:131, bridge/io.go:81 |

## 13. Configuration

| what | at |
| --- | --- |
| Wails frontend install, build and watcher configuration | wails.json:5 |
| Wails generated binding output directory | wails.json:9 |
| Go embeds generated frontend assets | main.go:21 |
| Systray replacement module source | go.mod:54 |
| Go dependency checksums | go.sum |
| Alias for generated Wails bindings | frontend/vite.config.ts:18 |
| Frontend type check and production build scripts | frontend/package.json:8 |
| Shared frontend artifact dependency between native jobs | .github/workflows/release.yml:39 |
| Standalone rolling frontend asset build | .github/workflows/rolling-release.yml:37 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | needs | also_in | surface | before | note | whole_system | shell | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | frontend |  | . | npm, i, -g, pnpm | project | dichiarato | README.md:19 | npm i -g pnpm | Installs pnpm as described by the build guide. | not measured | yes | `{"tools": [{"name": "Node.js and npm", "at": "README.md:17"}]}` |  |  |  |  |  |  |  |
| prepares | guiforcores |  | . | go, install, github.com/wailsapp/wails/v2/cmd/wails@latest | project | dichiarato | README.md:23 | go install github.com/wailsapp/wails/v2/cmd/wails@latest | Installs the Wails v2 CLI from the Go toolchain. | not measured | yes | `{"tools": [{"name": "Go 1.27.3", "at": "go.mod:3"}]}` | .github/workflows/release.yml:49, .github/workflows/release.yml:91, .github/workflows/release.yml:140 |  |  |  |  |  |  |
| prepares | frontend |  | frontend | pnpm, install | project | dichiarato | wails.json:5 | pnpm install | Installs the frontend dependencies through the configured Wails hook. | not measured |  | `{"tools": [{"name": "Node.js", "at": "README.md:17"}, {"name": "pnpm", "at": "README.md:19"}]}` |  |  |  |  |  |  |  |
| prepares | frontend |  | frontend | pnpm, install, --frozen-lockfile | project | dichiarato | README.md:32 | pnpm install --frozen-lockfile | Installs the frontend dependencies with the checked-in pnpm lockfile. | not measured | yes | `{"tools": [{"name": "Node.js", "at": "README.md:17"}, {"name": "pnpm", "at": "README.md:19"}], "files": [{"name": "pnpm lockfile", "at": "frontend/pnpm-lock.yaml"}]}` | .github/workflows/release.yml:31, .github/workflows/rolling-release.yml:35 |  |  |  |  |  |  |
| starts | frontend | Vue desktop webview | frontend | pnpm, run, dev | project | dichiarato | wails.json:7 | pnpm run dev | Starts the Vite frontend watcher used by Wails development. A bare browser does not have the full native bridge. | not measured |  | `{"tools": [{"name": "Node.js", "at": "README.md:17"}, {"name": "pnpm", "at": "README.md:19"}]}` | frontend/package.json:7 | web | `[{"root": "frontend", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": "README.md:32"}]` | Wails detects the dev server URL via its auto setting. |  |  |  |
| builds | frontend |  | frontend | pnpm, build | project | dichiarato | README.md:32 | pnpm build | Runs frontend type checking and Vite production compilation in parallel. | not measured | yes | `{"tools": [{"name": "Node.js", "at": "README.md:17"}, {"name": "pnpm", "at": "README.md:19"}]}` | frontend/package.json:8, wails.json:6 |  | `[{"root": "frontend", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": "README.md:32"}]` |  |  |  |  |
| builds | frontend |  | frontend | pnpm, build-only | ci | dichiarato | .github/workflows/release.yml:32 | pnpm build-only | Builds frontend assets for sharing across the native compile jobs. | not measured |  | `{"tools": [{"name": "Node.js", "at": "README.md:17"}, {"name": "pnpm", "at": "README.md:19"}]}` | .github/workflows/rolling-release.yml:37, frontend/package.json:9 |  | `[{"root": "frontend", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/release.yml:31"}]` |  |  |  |  |
| builds |  |  | . | wails, build | project | dichiarato | README.md:36 | wails build | Builds the desktop application from the source checkout. | not measured | yes | `{"tools": [{"name": "Node.js", "at": "README.md:17"}, {"name": "pnpm", "at": "README.md:19"}, {"name": "Go 1.27.3", "at": "go.mod:3"}, {"name": "Wails v2 CLI", "at": "README.md:23"}]}` |  |  | `[{"root": ".", "argv": ["go", "install", "github.com/wailsapp/wails/v2/cmd/wails@latest"], "declared_in": "README.md:23"}, {"root": "frontend", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": "README.md:32"}, {"root": "frontend", "argv": ["pnpm", "build"], "declared_in": "README.md:32"}]` |  | yes |  |  |
| builds |  |  | . | ~/go/bin/wails, build, -m, -s, -trimpath, -skipbindings, -devtools, -o, $env:APP_NAME.exe | ci | dichiarato | .github/workflows/release.yml:64 | wails build | Compiles the Windows desktop build from the shared renderer artifact. | not measured |  | `{"tools": [{"name": "Go 1.27.3", "at": "go.mod:3"}, {"name": "Wails v2 CLI", "at": "README.md:23"}, {"name": "Windows native webview and build environment", "at": ".github/workflows/release.yml:40"}], "files": [{"name": "frontend-dist artifact at frontend/dist", "at": ".github/workflows/release.yml:53"}]}` |  |  | `[{"root": ".", "argv": ["go", "install", "github.com/wailsapp/wails/v2/cmd/wails@latest"], "declared_in": ".github/workflows/release.yml:49"}]` | The CI packaging function sets GOARCH for amd64, arm64, 386, downloads the Build-Frontend artifact and archives the resulting build. | yes | yes | `{"GOOS": "windows", "APP_NAME": "GUI.for.SingBox"}` |
| builds |  |  | . | ~/go/bin/wails, build, -m, -s, -trimpath, -skipbindings, -devtools, -o, $APP_NAME.exe | ci | dichiarato | .github/workflows/release.yml:107 | wails build | Compiles the macOS desktop build from the shared renderer artifact. | not measured |  | `{"tools": [{"name": "Go 1.27.3", "at": "go.mod:3"}, {"name": "Wails v2 CLI", "at": "README.md:23"}, {"name": "macOS native build tools", "at": ".github/workflows/release.yml:82"}], "files": [{"name": "frontend-dist artifact at frontend/dist", "at": ".github/workflows/release.yml:95"}]}` |  |  | `[{"root": ".", "argv": ["go", "install", "github.com/wailsapp/wails/v2/cmd/wails@latest"], "declared_in": ".github/workflows/release.yml:91"}, {"root": ".", "argv": ["go", "mod", "vendor"], "declared_in": ".github/workflows/release.yml:97"}]` | The CI packaging function sets GOARCH for amd64, arm64, downloads the Build-Frontend artifact and archives the resulting build. | yes | yes | `{"GOOS": "darwin", "APP_NAME": "GUI.for.SingBox"}` |
| builds |  |  | . | ~/go/bin/wails, build, -m, -s, -trimpath, -skipbindings, -devtools, -tags, webkit2_41, -o, $APP_NAME.exe | ci | dichiarato | .github/workflows/release.yml:156 | wails build | Compiles the Linux desktop build from the shared renderer artifact. | not measured |  | `{"tools": [{"name": "Go 1.27.3", "at": "go.mod:3"}, {"name": "Wails v2 CLI", "at": "README.md:23"}], "files": [{"name": "frontend-dist artifact at frontend/dist", "at": ".github/workflows/release.yml:144"}]}` |  |  | `[{"root": ".", "argv": ["go", "install", "github.com/wailsapp/wails/v2/cmd/wails@latest"], "declared_in": ".github/workflows/release.yml:140"}, {"root": ".", "argv": ["sudo", "apt-get", "update"], "declared_in": ".github/workflows/release.yml:146"}, {"root": ".", "argv": ["sudo", "apt-get", "install", "libgtk-3-dev", "libwebkit2gtk-4.1-dev"], "declared_in": ".github/workflows/release.yml:147"}]` | The CI packaging function sets GOARCH for amd64 and arm64 native runners, downloads the Build-Frontend artifact and archives the resulting build. | yes | yes | `{"GOOS": "linux", "APP_NAME": "GUI.for.SingBox"}` |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | whole_system | rests_on | surface | before | needs | in_daodan | targets |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  | Vue desktop webview | . | wails, dev | proposal | proposto | Starts the native desktop development window together with the frontend watcher. | The checked-in Wails config defines frontend install and watcher hooks for an auto-detected dev server. | yes | wails.json:5, wails.json:7, wails.json:8, main.go:40 | webview | `[{"root": ".", "argv": ["go", "install", "github.com/wailsapp/wails/v2/cmd/wails@latest"], "declared_in": "README.md:23"}]` | `{"tools": [{"name": "Node.js", "at": "README.md:17"}, {"name": "pnpm", "at": "README.md:19"}, {"name": "Go 1.27.3", "at": "go.mod:3"}, {"name": "Wails v2 CLI", "at": "README.md:23"}]}` | not measured | guiforcores, frontend |
| debug |  | Vue desktop webview | . | wails, dev | proposal | proposto | Opens the desktop development build with the webview inspector. | The native Wails debug options enable the webview inspector at startup. | yes | wails.json:7, main.go:112, main.go:113 | webview | `[{"root": ".", "argv": ["go", "install", "github.com/wailsapp/wails/v2/cmd/wails@latest"], "declared_in": "README.md:23"}]` | `{"tools": [{"name": "Node.js", "at": "README.md:17"}, {"name": "pnpm", "at": "README.md:19"}, {"name": "Go 1.27.3", "at": "go.mod:3"}, {"name": "Wails v2 CLI", "at": "README.md:23"}]}` | not measured | guiforcores, frontend |

## 16. Environment variables and credentials

| name | what | units | secret | required | used_for | read_in | default_in |
| --- | --- | --- | --- | --- | --- | --- | --- |
| XDG_DATA_HOME | Optional Linux base for the application data directory when absolute. | guiforcores | no | no | starts, debug | bridge/bridge.go:226 | bridge/bridge.go:230 |
| APP_NAME | Set by the native CI jobs to name their executable and archive artifacts. | guiforcores | no | no | builds | .github/workflows/release.yml:64, .github/workflows/release.yml:107, .github/workflows/release.yml:156 | .github/workflows/release.yml:42 |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Optional external core runtime behavior | This case covers the desktop lifecycle, local UI state, generic bridge wiring and packaging. External core behavior depends on separately installed software. |
| Platform display behavior | Webview availability and tray behavior depend on the target operating system. The checkout records code paths and build stages. |

### Of the graph

| what | why |
| --- | --- |
| No public HTTP routing recorded for the desktop shell. | Vue Router handles local hash routes and the bridges described here are Wails IPC. |
| External core configuration and networking behavior. | The case is scoped to the app shell, locally stored UI settings and development/build commands. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | No independent debugger task is declared. | The main native application configures the Wails webview inspector. Wails dev above is an inferred development launch. | no_debug |
|  | The local desktop app shell needs no sign-in. | The mapped UI stores application preferences locally and uses native window lifecycle APIs. | no_login |
|  | External core operation is outside the mapped desktop lifecycle. | The referenced commands build and launch the app shell. Core installations and their runtime behavior depend on local setup. | outside_repository |
| guiforcores | Tests of the Go application | No _test.go file in the repository and no test step in the workflows, which only build release artifacts. | no_tests |
| frontend | Tests of the Vue interface | No test file under frontend and no test script in frontend/package.json; type-check and lint are not tests. | no_tests |
