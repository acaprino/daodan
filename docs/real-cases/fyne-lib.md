# Fyne (`fyne-lib`)

Written by `python tests/references/case_pages.py` from the references in `examples/fyne-lib/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/fyne-io/fyne |
| commit | da3b739741cbf523c7583af356340f5aaade68bc |
| licence | BSD-3-Clause (code) AND OFL-1.1, MIT, and Bitstream Vera/Arev terms (bundled fonts) |
| why | Go cross-platform widget toolkit with a desktop GLFW driver, mobile and browser implementations, in-memory test driver, persistent preferences, runnable hello/settings/demo programs, and a deprecated but functional packaging CLI. CI distinguishes desktop, Wayland, mobile simulation and browser WebAssembly. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 11 |
| flows | 4 |
| flow steps | 12 |
| modules | 1 |
| entry points | 5 |
| routes joined to callers | 0 |
| external calls | 1 |
| stores | 1 |
| declared commands | 11 |
| proposed commands | 4 |
| environment variables | 1 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Fyne | altro |  |  | Go GUI toolkit, bundled examples and CLI. | `[{"at": "go.mod:1", "has": "module fyne.io/fyne/v2"}]` | app, widget, internal, cmd, test |  |  |  |  |
| Fyne application lifecycle | funzionalità |  | Fyne | Creates windows and runs the selected backend's event loop. | `[{"at": "app/app.go:76", "has": "func (a *fyneApp) NewWindow"}]` | app |  |  |  |  |
| Desktop driver | funzionalità |  | Fyne | GLFW and GL desktop event loop and window backend. | `[{"at": "internal/driver/glfw/driver.go:31", "has": "func NewGLDriver"}]` | internal/driver/glfw |  |  |  |  |
| Widgets and callbacks | funzionalità |  | Fyne | Reusable input widgets and application-defined callbacks. | `[{"at": "widget/button.go:214", "has": "onTapped()"}]` | widget, container |  |  |  |  |
| Preferences | funzionalità |  | Fyne | Encodes app preferences as JSON using the platform storage abstraction. | `[{"at": "app/preferences.go:85", "has": "json.NewEncoder(writer)"}]` | app/preferences.go, app/preferences_nonweb.go |  |  |  |  |
| Hello example window | schermata |  | Fyne | Minimal desktop app with a label and a button. | `[{"at": "cmd/hello/main.go:12", "has": "NewWindow(\"Hello\")"}]` | cmd/hello |  |  |  |  |
| Tests and build automation | altro |  | Fyne | CI runs toolkit tests and verifies desktop, mobile-tag and web paths. | `[{"at": ".github/workflows/platform_tests.yml:54", "has": "go test -race"}]` | .github/workflows, test |  |  |  |  |
| Desktop user | attore | external |  | Opens a Fyne desktop window and interacts with widgets. | `[{"at": "cmd/hello/main.go:22", "has": "ShowAndRun()"}]` |  |  |  |  |  |
| Host desktop window system | servizio o API | external |  | Window system and graphics support used by the native desktop driver. | `[{"at": "internal/driver/glfw/driver.go:128", "has": "runGL()"}]` |  | provider | desktop graphics and windowing | native graphics calls |  |
| Application preference storage | filesystem | external |  | App-specific local preferences on native desktop hosts. | `[{"at": "app/preferences_nonweb.go:64", "has": "storageReaderForPath"}]` |  |  |  |  |  |
| Github Actions | servizio o API | external |  | Runs platform test jobs and browser demo compilation. | `[{"at": ".github/workflows/platform_tests.yml:1", "has": "name: Platform Tests"}]` |  | provider | continuous integration | repository events | github.actions |

## 4. Flows

### Open a desktop window

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Desktop user, Hello example window, Fyne application lifecycle, Desktop driver, Host desktop window system |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Desktop user | Runs the Hello example. |

**Effects**

| node | what |
| --- | --- |
| Host desktop window system | Shows a window and runs its event loop. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Hello example window | Hello application startup | attiva | cmd/hello/main.go:10 | func main() |
| 2 | Hello example window | Fyne application lifecycle | Named window creation | chiama | cmd/hello/main.go:12 | NewWindow("Hello") |
| 3 | Fyne application lifecycle | Desktop driver | Creates a window using the selected driver | chiama | app/app.go:77 | driver.CreateWindow(title) |
| 4 | Desktop driver | Host desktop window system | Starts the desktop graphics loop | chiama | internal/driver/glfw/driver.go:128 | runGL() |

### Handle a button press

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Desktop user, Widgets and callbacks, Hello example window |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Desktop user | Presses the example button. |

**Effects**

| node | what |
| --- | --- |
| Hello example window | Replaces the greeting label text. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Desktop user | Widgets and callbacks | Pointer tap | attiva | widget/button.go:201 | func (b *Button) Tapped |
| 2 | Widgets and callbacks | Hello example window | Calls the application-defined tap handler | chiama | widget/button.go:214 | onTapped() |
| 3 | Hello example window | Widgets and callbacks | New greeting label | scrive | cmd/hello/main.go:18 | hello.SetText( |

### Persist app preferences

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | Fyne application lifecycle, Preferences, Application preference storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Fyne application lifecycle | An application changes its preferences. |

**Effects**

| node | what |
| --- | --- |
| Application preference storage | Stores the application preference values. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fyne application lifecycle | Preferences | Access to the application's preferences | usa | app/app.go:115 | func (a *fyneApp) Preferences() |
| 2 | Application preference storage | Preferences | Existing preference data | legge | app/preferences.go:100 | p.storageReader() |
| 3 | Preferences | Application preference storage | Encoded JSON preferences | scrive | app/preferences.go:89 | encode.Encode(&values) |

### Test platform implementations

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Tests and build automation, Fyne application lifecycle |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Runs on push or pull request. |

**Effects**

| node | what |
| --- | --- |
| Fyne application lifecycle | Produces Go test results using per-platform tags. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Tests and build automation | CI platform workflow | attiva | .github/workflows/platform_tests.yml:2 | on: [push, pull_request] |
| 2 | Tests and build automation | Fyne application lifecycle | Go test with race detection and platform flags | attiva | .github/workflows/platform_tests.yml:54 | go test -race |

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

| name | path | manifest |
| --- | --- | --- |
| fyne.io/fyne/v2 | . | go.mod |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fyne.io/fyne/v2 | module | library |  | no | . | go | go.mod |  | go, c, objective-c | `[{"tool": "go", "version": "1.22.0", "declared_in": "go.mod:3"}]` | Go, Fyne, GLFW, OpenGL, CGO | Fyne, a cross-platform Go GUI toolkit with desktop, mobile and browser drivers, widgets, themes and a test driver. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry |
| --- | --- | --- | --- |
| Host desktop window system | servizio o API | internal/driver/glfw/driver.go:31 |  |
| Github Actions | servizio o API | .github/workflows/platform_tests.yml:1 | github.actions |

## 9. Entry points

### application

| name | module | at |
| --- | --- | --- |
| Hello | fyne.io/fyne/v2 | cmd/hello/main.go:10 |
| Fyne demo | fyne.io/fyne/v2 | cmd/fyne_demo/main.go:25 |
| Fyne settings | fyne.io/fyne/v2 | cmd/fyne_settings/main.go:10 |
| Fyne packaging CLI | fyne.io/fyne/v2 | cmd/fyne/main.go:15 |

### test

| module | what | at |
| --- | --- | --- |
| fyne.io/fyne/v2 | Application constructor for in-memory tests. | test/app.go:196 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | what | caller |
| --- | --- | --- | --- |
| native graphics | Host desktop window system | Runs the desktop driver event loop. | internal/driver/glfw/driver.go:128 |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| application preferences | json | app/preferences.go:83 | app/preferences.go:115 | app/preferences.go:89 |

## 13. Configuration

| what | at |
| --- | --- |
| Minimum Go version for the module. | go.mod:3 |
| Integrity checksums for module versions. | go.sum |
| Optional FYNE_THEME environment override. | app/settings.go:148 |
| Per-platform Go test flags and CI environments. | .github/workflows/platform_tests.yml:14 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | needs | runner | scope | env | note | configured_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | fyne.io/fyne/v2 | . | go, install, fyne.io/demo@latest | project | dichiarato | README.md:37 | go install fyne.io/demo@latest | Installs the external current demo, separate from the pinned local demo. | not measured | yes | `{"tools": [{"name": "Go 1.22+ and platform C toolchain", "at": "README.md:18"}]}` |  |  |  |  |  |
| prepares | fyne.io/fyne/v2 | . | go, install, fyne.io/tools/cmd/fyne@latest | project | dichiarato | README.md:124 | go install fyne.io/tools/cmd/fyne@latest | Installs the external current Fyne tools, separate from the pinned local deprecated CLI. | not measured | yes |  |  |  |  |  |  |
| tests | fyne.io/fyne/v2 | . | go, test, ./... | project | dichiarato | CONTRIBUTING.md:23 | go test ./... | Runs the Go package tests documented for contributors. | not measured | yes | `{"tools": [{"name": "Go 1.22+ and platform C toolchain", "at": "README.md:18"}]}` | go test | unit |  |  |  |
| tests | fyne.io/fyne/v2 | . | go, test, -race, -tags, no_glfw,ci,wayland, ./... | ci | dichiarato | .github/workflows/platform_tests.yml:67 | go test -race -tags no_glfw,ci,wayland | Runs the Linux Wayland test configuration. | not measured |  | `{"tools": [{"name": "Linux native graphics build dependencies", "at": ".github/workflows/platform_tests.yml:36"}]}` | go test | unit | `{"CC": "clang", "CGO_LDFLAGS": "-fuse-ld=lld", "LANG": "en_US.UTF-8"}` |  |  |
| tests | fyne.io/fyne/v2 | . | xvfb-run, go, test, -race, -tags, mobile,ci,migrated_fynedo, ./... | ci | dichiarato | .github/workflows/mobile_tests.yml:35 | xvfb-run go test -race | Runs mobile-tag tests under a virtual Linux display. | not measured |  | `{"tools": [{"name": "Mobile/EGL build dependencies and Xvfb", "at": ".github/workflows/mobile_tests.yml:29"}]}` | go test | unit | `{"CC": "clang", "CGO_LDFLAGS": "-fuse-ld=lld", "LANG": "en_US.UTF-8"}` |  |  |
| builds | fyne.io/fyne/v2 | cmd/fyne_demo | go, build, -tags, mobile | ci | dichiarato | .github/workflows/mobile_tests.yml:39 | go build -tags mobile | Compiles the mobile-tagged demo on the Ubuntu CI host. | not measured |  | `{"tools": [{"name": "Go, Linux clang/lld and mobile/EGL development libraries", "at": ".github/workflows/mobile_tests.yml:29"}]}` |  |  | `{"CC": "clang", "CGO_LDFLAGS": "-fuse-ld=lld", "LANG": "en_US.UTF-8"}` | This CI job builds the mobile driver configuration on Ubuntu for host-mode testing. It does not create an Android or iOS package. |  |
| builds | fyne.io/fyne/v2 | cmd/fyne_demo | go, build | ci | dichiarato | .github/workflows/web_tests.yml:23 | go build | Compiles the demo to a browser WebAssembly binary. | not measured |  |  |  |  | `{"GOOS": "js", "GOARCH": "wasm"}` |  |  |
| tests | fyne.io/fyne/v2 | . | xvfb-run, go, test, -race, -tags, ci,migrated_fynedo, -covermode=atomic, -coverprofile=coverage.out, ./... | ci | dichiarato | .github/workflows/platform_tests.yml:54 | go test -race | Runs the CI platform test combination for ubuntu-latest. | not measured |  | `{"tools": [{"name": "Go toolchain with the CI platform development dependencies", "at": ".github/workflows/platform_tests.yml:33"}]}` | go test | unit | `{"CC": "clang", "CGO_LDFLAGS": "-fuse-ld=lld", "LANG": "en_US.UTF-8"}` |  |  |
| tests | fyne.io/fyne/v2 | . | go, test, -race, -tags, no_glfw,ci,migrated_fynedo, ./... | ci | dichiarato | .github/workflows/platform_tests.yml:54 | go test -race | Runs the macOS matrix tests with stable Go. | not measured |  | `{"tools": [{"name": "Go toolchain with the CI platform development dependencies", "at": ".github/workflows/platform_tests.yml:33"}]}` | go test | unit |  |  |  |
| tests | fyne.io/fyne/v2 | . | go, test, -race, -tags, no_glfw,ci,migrated_fynedo, -ldflags=-linkmode=external, ./... | ci | dichiarato | .github/workflows/platform_tests.yml:54 | go test -race | Runs the macOS matrix tests with the minimum Go version, using external linking. | not measured |  | `{"tools": [{"name": "Go toolchain with the CI platform development dependencies", "at": ".github/workflows/platform_tests.yml:33"}]}` | go test | unit |  |  | .github/workflows/platform_tests.yml:50 |
| tests | fyne.io/fyne/v2 | . | go, test, -race, -tags, no_glfw,migrated_fynedo, ./... | ci | dichiarato | .github/workflows/platform_tests.yml:54 | go test -race | Runs the CI platform test combination for windows-latest. | not measured |  | `{"tools": [{"name": "Go toolchain with the CI platform development dependencies", "at": ".github/workflows/platform_tests.yml:33"}]}` | go test | unit |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | surface | rests_on | in_daodan | needs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | fyne.io/fyne/v2 | . | go, run, ./cmd/hello | proposal | proposto | Opens the minimal Hello Fyne window. | This package declares a main entry point in the pinned module. | desktop | go.mod:1, cmd/hello/main.go:10 | not measured | `{"tools": [{"name": "Go 1.22+ and platform C toolchain", "at": "README.md:18"}]}` |
| starts | fyne.io/fyne/v2 | . | go, run, ./cmd/fyne_demo | proposal | proposto | Opens the bundled demo with its migration notice. | This package declares a main entry point in the pinned module. | desktop | go.mod:1, cmd/fyne_demo/main.go:25 | not measured | `{"tools": [{"name": "Go 1.22+ and platform C toolchain", "at": "README.md:18"}]}` |
| starts | fyne.io/fyne/v2 | . | go, run, ./cmd/fyne_settings | proposal | proposto | Opens the local appearance settings editor. | This package declares a main entry point in the pinned module. | desktop | go.mod:1, cmd/fyne_settings/main.go:10 | not measured | `{"tools": [{"name": "Go 1.22+ and platform C toolchain", "at": "README.md:18"}]}` |
| starts | fyne.io/fyne/v2 | . | go, run, ./cmd/fyne, --help | proposal | proposto | Prints the local packaging CLI help. | The repository keeps the deprecated CLI main package for developer tooling. |  | go.mod:1, cmd/fyne/main.go:15 | not measured |  |

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units |
| --- | --- | --- | --- | --- | --- | --- |
| FYNE_THEME | Overrides automatic theme variant selection. | no | no | app/settings.go:148 |  | fyne.io/fyne/v2 |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The system map traces the representative desktop path. | Mobile and Wasm commands are documented, while native event behavior is platform-specific and needs runtime observation. |

### Of the graph

| what | why |
| --- | --- |
| No root executable or application HTTP interface. | The module provides GUI APIs and runnable packages in cmd/. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| fyne.io/fyne/v2 | No debugger workflow is established. | Runnable example packages and a Go test driver are present, but no repository debugger procedure is cited. | no_debug |
| fyne.io/fyne/v2 | The latest demo and packaging tool are separate modules. | The README uses versioned go install module paths for the migrated tools. | outside_repository |
