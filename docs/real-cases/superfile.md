# Superfile (`superfile`)

Written by `python tests/references/case_pages.py` from the references in `examples/superfile/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/yorukot/superfile |
| commit | 59e64c57384bdef070a90323f5b2678a54790e6f |
| licence | MIT |
| why | Terminal file manager in Go with a Bubble Tea model, native directory browsing and a separate Astro documentation package. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 10 |
| flows | 2 |
| flow steps | 7 |
| modules | 2 |
| entry points | 3 |
| routes joined to callers | 0 |
| external calls | 2 |
| stores | 0 |
| declared commands | 14 |
| proposed commands | 0 |
| environment variables | 0 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Superfile | altro |  |  | Modern terminal file manager, CI checks, and documentation site. | . | `[{"at": "src/cmd/main.go:164", "has": "tea.NewProgram("}]` |  |  |  |  |
| Terminal user | attore | external |  | Starts the file manager and chooses a directory. |  | `[{"at": "website/src/content/docs/reference/cli.md:18", "has": "spf ~/projects /tmp"}]` |  |  |  |  |
| Superfile TUI | applicazione |  | Superfile | Launches the Bubble Tea file manager. | main.go, src/cmd | `[{"at": "src/cmd/main.go:164", "has": "tea.NewProgram("}]` |  |  |  |  |
| File manager model | funzionalità |  | Superfile TUI | Handles terminal messages and updates file panel state. | src/internal/model.go | `[{"at": "src/internal/model.go:125", "has": "m.fileModel.UpdateFilePanelsIfNeeded(false)"}]` |  |  |  |  |
| Directory panel | funzionalità |  | Superfile TUI | Resolves the current directory and refreshes visible entries. | src/internal/ui/filepanel, src/internal/ui/filemodel | `[{"at": "src/internal/ui/filepanel/get_elements.go:18", "has": "os.ReadDir(m.Location)"}]` |  |  |  |  |
| Local filesystem | filesystem | external |  | Provides files and directories for the current panel. |  | `[{"at": "src/internal/ui/filepanel/get_elements.go:18", "has": "os.ReadDir(m.Location)"}]` |  |  |  |  |
| Interactive terminal | dispositivo | external |  | Displays file panels and supplies input. |  | `[{"at": "src/internal/model.go:600", "has": "m.fileModel.Render()"}]` |  |  |  |  |
| Github Actions | servizio o API | external |  | Runs workflow tasks on repository events. |  | `[{"at": ".github/workflows/superfile-build-test.yml:55", "has": "go test -v ./..."}]` | github.actions | provider | continuous integration | repository events |
| Go CI checks | altro |  | Superfile | Builds and tests Go packages on Linux, macOS and Windows. | .github/workflows/superfile-build-test.yml | `[{"at": ".github/workflows/superfile-build-test.yml:55", "has": "go test -v ./..."}]` |  |  |  |  |
| Documentation website | applicazione |  | Superfile | Serves the separate Astro documentation. | website | `[{"at": "website/README.md:12", "has": "pnpm dev"}]` |  |  |  |  |

## 4. Flows

### Browse a local directory

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal user, Superfile TUI, File manager model, Directory panel, Local filesystem, Interactive terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal user | Opens the TUI and navigates to a directory. |

**Effects**

| node | what |
| --- | --- |
| Interactive terminal | Shows the current directory contents. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Superfile TUI | Starts spf with an optional directory | attiva | website/src/content/docs/reference/cli.md:18 | spf ~/projects /tmp |
| 2 | Superfile TUI | File manager model | Initialize and run Bubble Tea model | chiama | src/cmd/main.go:164 | tea.NewProgram( |
| 3 | File manager model | Directory panel | Open the selected directory | chiama | src/internal/model.go:470 | panel.UpdateCurrentFilePanelDir(path) |
| 4 | Local filesystem | Directory panel | Directory entries | legge | src/internal/ui/filepanel/get_elements.go:18 | os.ReadDir(m.Location) |
| 5 | Directory panel | File manager model | Refreshed panel entries | trasferisce | src/internal/model.go:125 | m.fileModel.UpdateFilePanelsIfNeeded(false) |
| 6 | File manager model | Interactive terminal | Rendered file panel | scrive | src/internal/model.go:600 | m.fileModel.Render() |

### Run Go tests in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Github Actions, Go CI checks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Github Actions | A repository event starts the Go CI workflow. |

**Effects**

| node | what |
| --- | --- |
| Go CI checks | Runs the Go package tests on the matrix hosts. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Go CI checks | Run the declared Go test command | attiva | .github/workflows/superfile-build-test.yml:55 | go test -v ./... |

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

| name | path | manifest |
| --- | --- | --- |
| github.com/yorukot/superfile | . | go.mod |
| superfile-website | website | website/package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/yorukot/superfile | module | app | tui | yes | . | go | go.mod |  | go | `[{"tool": "go", "version": "1.26.0", "declared_in": "go.mod:3"}]` | Go, Bubble Tea, Bubbles, Lip Gloss | superfile (spf), a terminal file manager in Go built on Bubble Tea. |
| superfile-website | support | docs |  | no | website | pnpm | website/package.json | website/pnpm-lock.yaml | javascript, astro | `[{"tool": "node", "version": "22", "declared_in": ".github/workflows/website-ci.yml:49"}, {"tool": "pnpm", "version": "10.34.9", "declared_in": "website/package.json:27"}]` | Astro, Pagefind | The Astro Starlight documentation website of superfile. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry |
| --- | --- | --- | --- |
| Local filesystem | filesystem | src/internal/ui/filepanel/get_elements.go:18 |  |
| Interactive terminal | dispositivo | src/internal/model.go:600 |  |
| Github Actions | servizio o API | .github/workflows/superfile-build-test.yml:55 | github.actions |

## 9. Entry points

### cli

| module | symbol | at |
| --- | --- | --- |
| github.com/yorukot/superfile | main.go::main | main.go:14 |

### web

| name | module | at |
| --- | --- | --- |
| Astro home page | superfile-website | website/src/pages/index.astro |

### test

| module | symbol | at |
| --- | --- | --- |
| github.com/yorukot/superfile | src/internal/ui/filepanel/utils_test.go::TestGetChildCount | src/internal/ui/filepanel/utils_test.go:78 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | what | caller | at |
| --- | --- | --- | --- | --- |
| local directory read | Local filesystem | Enumerates entries for the active directory pane. | src/internal/ui/filepanel/get_elements.go:18 | src/internal/ui/filepanel/get_elements.go:18 |
| terminal frame | Interactive terminal | Builds the file manager frame displayed by Bubble Tea. | src/internal/model.go:600 | src/internal/model.go:600 |

## 12. Stores

None.

## 13. Configuration

| what | at |
| --- | --- |
| Default application configuration is embedded at build time. | main.go:10 |
| CLI supports per-run TOML overrides. | website/src/content/docs/reference/cli.md:49 |
| Separate Astro development server uses port 4321. | website/README.md:12 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | note | runner | scope | surface | interactive | before | port | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | github.com/yorukot/superfile | . | go, mod, download | ci | dichiarato | .github/workflows/superfile-build-test.yml:45 | go mod download | Downloads Go module dependencies. | not measured |  |  |  |  |  |  |  |  |  |
| builds | github.com/yorukot/superfile | . | ./build.sh | project | dichiarato | README.md:131 | ./build.sh | Builds the spf binary on a Unix host. | not measured | yes | Uses a compatible Go toolchain; the script sets CGO_ENABLED as needed. |  |  |  |  |  |  |  |
| builds | github.com/yorukot/superfile | . | go, build, -o, bin/spf.exe | project | dichiarato | README.md:143 | go build -o bin/spf.exe | Builds the Windows executable. | not measured | yes |  |  |  |  |  |  |  |  |
| builds | github.com/yorukot/superfile | . | go, build, -v, ./... | ci | dichiarato | .github/workflows/superfile-build-test.yml:50 | go build -v ./... | Checks compilation of all Go packages. | not measured |  | CI runs on Linux, macOS and Windows. |  |  |  |  |  |  |  |
| prepares | github.com/yorukot/superfile | . | winget, install, --id, yorukot.superfile | project | dichiarato | README.md:91 | winget install --id yorukot.superfile | Installs the published Windows application. | not measured | yes |  |  |  |  |  |  |  |  |
| prepares | github.com/yorukot/superfile | . | sudo, mv, ./bin/spf, /usr/local/bin | project | dichiarato | README.md:137 | sudo mv ./bin/spf /usr/local/bin | Installs the locally built program on the documented system path. | not measured | yes | Optional Unix install step after ./build.sh. Requires administrator access. |  |  |  |  |  |  |  |
| tests | github.com/yorukot/superfile | . | go, test, -v, ./... | ci | dichiarato | .github/workflows/superfile-build-test.yml:55 | go test -v ./... | Runs Go tests across the declared CI OS matrix. | not measured |  | CI installs exiftool and zoxide on Linux. | go test | unit |  |  |  |  |  |
| tests | github.com/yorukot/superfile | . | make, testsuite | project | dichiarato | Makefile:24 | ./dev.sh --testsuite | Runs the development workflow and Python integration tests. | not measured |  | Requires a Unix shell, Go, Python 3 and a terminal harness. The Unix setup documents tmux. | composite | integration |  |  |  |  |  |
| starts | github.com/yorukot/superfile | . | spf | project | dichiarato | README.md:151 | spf | Starts the superfile terminal file manager in the current directory. | not measured |  | Requires the spf binary built by build.sh on PATH and an interactive terminal. |  |  | tui | yes | `[{"root": ".", "argv": ["./build.sh"], "declared_in": "README.md:131"}, {"root": ".", "argv": ["sudo", "mv", "./bin/spf", "/usr/local/bin"], "declared_in": "README.md:137"}]` |  |  |
| debug | github.com/yorukot/superfile | . | spf, --debug-info | project | dichiarato | website/src/content/docs/troubleshooting.md:38 | spf --debug-info | Prints diagnostic information about the installation and available tools. | not measured | yes | Requires an installed spf on PATH. |  |  |  |  |  |  |  |
| debug | github.com/yorukot/superfile | . | spf, --wco, debug=true, --wco, theme="gruvbox", --wco, sidebar_sections=["home","pinned"] | project | dichiarato | website/src/content/docs/reference/cli.md:52 | spf --wco 'debug=true' | Runs the TUI with the documented debug and presentation overrides. | not measured | yes | Overrides apply for this invocation. Requires an installed spf on PATH. |  |  | tui | yes |  |  |  |
| prepares | superfile-website | website | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/workflows/website-ci.yml:54 | pnpm install --frozen-lockfile | Installs website dependencies from its own lockfile. | not measured |  |  |  |  |  |  |  |  |  |
| starts | superfile-website | website | pnpm, dev | project | dichiarato | website/README.md:12 | pnpm dev | Starts the Astro documentation development server. | not measured | yes | Requires website dependencies. Independent from the desktop TUI. |  |  | web |  |  | 4321 | website/README.md:12 |
| builds | superfile-website | website | pnpm, build | ci | dichiarato | .github/workflows/website-ci.yml:60 | pnpm build | Builds the documentation and Pagefind search index. | not measured |  | CI requires release tags for the versioned documentation sync. |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

None.

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Representative local directory browsing | File operations and optional preview tools are available through other handlers. The documentation site builds independently from the TUI. |

### Of the graph

| what | why |
| --- | --- |
| Representative local directory browsing | File operations and optional preview tools are available through other handlers. The documentation site builds independently from the TUI. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| github.com/yorukot/superfile | No account required for local browsing. | The TUI manages directories accessible to the local user. | no_login |
