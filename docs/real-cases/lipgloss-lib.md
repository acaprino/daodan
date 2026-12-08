# Lip Gloss (`lipgloss-lib`)

Written by `python tests/references/case_pages.py` from the references in `examples/lipgloss-lib/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/charmbracelet/lipgloss |
| commit | 22b09d7f356617c2ed6f9fa8a4bdd697c04effef |
| licence | MIT |
| why | Go library for terminal styling, color adaptation and text layout. Its table, list and tree packages build formatted terminal blocks. A separate examples module uses a local replacement for the root library, and contains both standalone output and interactive Bubble Tea examples. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 11 |
| flows | 3 |
| flow steps | 8 |
| modules | 2 |
| entry points | 7 |
| routes joined to callers | 0 |
| external calls | 1 |
| stores | 0 |
| declared commands | 5 |
| proposed commands | 0 |
| environment variables | 0 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Lip Gloss | altro |  |  | Style definitions library for terminal layouts in Go. | . | `[{"at": "go.mod:1", "has": "module charm.land/lipgloss/v2"}]` |  |  |  |  |
| Lip Gloss library | altro |  | Lip Gloss | Go API for rendering styled terminal output. | style.go, join.go, table, list, tree, writer.go | `[{"at": "go.mod:1", "has": "module charm.land/lipgloss/v2"}]` |  |  |  |  |
| Style rendering | funzionalità |  | Lip Gloss library | Applies a style to one or more strings. | style.go, set.go, color.go | `[{"at": "style.go:268", "has": "func (s Style) Render"}]` |  |  |  |  |
| Block layout | funzionalità |  | Lip Gloss library | Aligns and joins rendered text blocks in two dimensions. | join.go, align.go, size.go | `[{"at": "join.go:28", "has": "func JoinHorizontal"}]` |  |  |  |  |
| Table rendering | funzionalità |  | Lip Gloss library | Builds and renders styled tables from structured entries. | table | `[{"at": "table/table.go:402", "has": "func (t *Table) Render"}]` |  |  |  |  |
| Color-adapting writer | funzionalità |  | Lip Gloss library | Writes output through a color-profile-aware stdout writer. | writer.go | `[{"at": "writer.go:14", "has": "colorprofile.NewWriter(os.Stdout"}]` |  |  |  |  |
| Test and coverage automation | altro |  | Lip Gloss | Runs Go tests and coverage jobs. | Taskfile.yaml, .github/workflows | `[{"at": "Taskfile.yaml:14", "has": "go test ./..."}]` |  |  |  |  |
| Calling Go application | attore | external |  | Embeds Lip Gloss or runs an example in a terminal. |  | `[{"at": "examples/layout/main.go:36", "has": "func main()"}]` |  |  |  |  |
| Terminal output | dispositivo | external |  | Receives formatted output strings. |  | `[{"at": "writer.go:25", "has": "fmt.Fprintln(Writer"}]` |  |  |  |  |
| Github Actions | servizio o API | external |  | Runs repository coverage workflow. |  | `[{"at": ".github/workflows/coverage.yml:1", "has": "name: coverage"}]` | github.actions | provider | continuous integration | repository workflow |
| Coveralls | servizio o API | external |  | Collects CI coverage reports. |  | `[{"at": ".github/workflows/coverage.yml:32", "has": "goveralls -coverprofile"}]` |  | provider | coverage reporting | CI upload |

## 4. Flows

### Render a styled terminal layout

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calling Go application, Style rendering, Block layout, Color-adapting writer, Terminal output |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling Go application | Uses the layout example or integrates the styling API. |

**Effects**

| node | what |
| --- | --- |
| Terminal output | Receives the resulting ANSI-styled text. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling Go application | Style rendering | Rendered block | chiama | examples/layout/main.go:328 | NewStyle().MarginLeft(1).Render(colors) |
| 2 | Style rendering | Block layout | Styled blocks for horizontal composition | trasferisce | examples/layout/main.go:328 | JoinHorizontal |
| 3 | Block layout | Color-adapting writer | Composed terminal output | trasferisce | examples/layout/main.go:328 | doc.WriteString |
| 4 | Color-adapting writer | Terminal output | Color-adapted standard output | scrive | writer.go:25 | fmt.Fprintln(Writer |

### Render a terminal table

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Calling Go application, Table rendering, Style rendering |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Calling Go application | Builds a table of data and supplies styling rules. |

**Effects**

| node | what |
| --- | --- |
| Table rendering | Returns a rendered terminal table string. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Calling Go application | Table rendering | Table builder | chiama | examples/table/languages/main.go:36 | table.New() |
| 2 | Table rendering | Style rendering | Styles selected per row and column | usa | examples/table/languages/main.go:43 | table.HeaderRow |

### Run the workspace coverage job

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Test and coverage automation, Coveralls |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Starts the coverage workflow on a repository event. |

**Effects**

| node | what |
| --- | --- |
| Coveralls | Receives the Go test coverage report. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Test and coverage automation | Go test with race detection | attiva | .github/workflows/coverage.yml:30 | go test -race |
| 2 | Test and coverage automation | Coveralls | Coverage profile sent by goveralls | trasferisce | .github/workflows/coverage.yml:32 | goveralls -coverprofile |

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
| charm.land/lipgloss/v2 | . | go.mod |
| examples | examples | examples/go.mod |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| charm.land/lipgloss/v2 | module | library |  | no | . | go | go.mod |  | go | `[{"tool": "go", "version": "1.26.0", "declared_in": "go.mod:5"}]` | Go, Lip Gloss, ANSI, terminal color profiles | Lip Gloss: a Go library of style definitions for terminal layouts, with color adaptation and table, list and tree packages. |
| examples | support | example |  | no | examples | go | examples/go.mod |  | go | `[{"tool": "go", "version": "1.26.0", "declared_in": "examples/go.mod:3"}]` | Go, Bubble Tea, Lip Gloss | Example programs of Lip Gloss in a separate Go module: standalone programs that print styled output, interactive Bubble Tea examples and an SSH server demo. |

## 7. Edges between modules

| kind | from | to | what | at | via |
| --- | --- | --- | --- | --- | --- |
| dependency | examples | charm.land/lipgloss/v2 | Examples import the local checkout through the module replacement. | examples/go.mod:5 | replace |

## 8. External services and projects

| name | type | declared_in | registry |
| --- | --- | --- | --- |
| Github Actions | servizio o API | .github/workflows/coverage.yml:1 | github.actions |
| Coveralls | servizio o API | .github/workflows/coverage.yml:32 |  |

## 9. Entry points

### library

| module | symbol | at |
| --- | --- | --- |
| charm.land/lipgloss/v2 | style.go::Render | style.go:268 |
| charm.land/lipgloss/v2 | join.go::JoinHorizontal | join.go:28 |
| charm.land/lipgloss/v2 | table/table.go::Render | table/table.go:402 |

### example

| module | symbol | at |
| --- | --- | --- |
| examples | examples/layout/main.go::main | examples/layout/main.go:36 |
| examples | examples/table/languages/main.go::main | examples/table/languages/main.go:14 |
| examples | examples/color/bubbletea/main.go::main | examples/color/bubbletea/main.go:152 |
| examples | examples/ssh/main.go::main | examples/ssh/main.go:132 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | what | caller |
| --- | --- | --- | --- |
| coverage upload | Coveralls | Submit CI coverage from profile.cov. | .github/workflows/coverage.yml:32 |

## 12. Stores

None.

## 13. Configuration

| what | at |
| --- | --- |
| Examples use the pinned local Lip Gloss implementation. | examples/go.mod:5 |
| Writer derives output capabilities from stdout and the caller's environment. | writer.go:14 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | runner | scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | charm.land/lipgloss/v2 | . | go, get, charm.land/lipgloss/v2 | project | dichiarato | README.md:34 | go get charm.land/lipgloss/v2 | Adds the published library dependency to a consuming Go module. | not measured | yes |  |  |
| tests | charm.land/lipgloss/v2 | . | task, test | project | dichiarato | Taskfile.yaml:11 | test: | Runs tests of the root module. | not measured |  | go test | unit |
| tests | charm.land/lipgloss/v2 | . | task, test:table | project | dichiarato | Taskfile.yaml:16 | test:table: | Runs the table package tests. | not measured |  | go test | unit |
| tests | charm.land/lipgloss/v2 | . | task, test:tree | project | dichiarato | Taskfile.yaml:21 | test:tree: | Runs the tree package tests. | not measured |  | go test | unit |
| tests | charm.land/lipgloss/v2 | . | go, test, -race, -covermode, atomic, -coverprofile=profile.cov, ./... | ci | dichiarato | .github/workflows/coverage.yml:30 | go test -race | Runs the root Go tests with race detection and emits a coverage profile. | not measured |  | go test | unit |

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
| Local rendering and color output depend on the terminal. | No terminal program is executed to generate this static reference. |

### Of the graph

| what | why |
| --- | --- |
| No root service or application lifecycle. | The SSH server is isolated in an example package; the main module exports rendering functions. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| charm.land/lipgloss/v2 | Release and build workflow implementations are shared. | The pinned workflow delegates to charmbracelet/meta. | outside_repository |
