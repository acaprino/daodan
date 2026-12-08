# Glow (`glow`)

Written by `python tests/references/case_pages.py` from the references in `examples/glow/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/charmbracelet/glow |
| commit | 6ede681f674bf55802295860dd53cd43cdbfb50e |
| licence | MIT |
| why | Go terminal Markdown reader with Cobra command dispatch, Viper config, Glamour rendering, Bubble Tea local-file browser and pager, repository README loading from GitHub/GitLab, optional image rendering, and CI coverage reporting. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 14 |
| flows | 5 |
| flow steps | 17 |
| modules | 1 |
| entry points | 3 |
| routes joined to callers | 0 |
| external calls | 5 |
| stores | 2 |
| declared commands | 10 |
| proposed commands | 1 |
| environment variables | 3 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Glow | applicazione |  |  | Command-line and interactive terminal application. | `[{"at": "main.go:448", "has": "rootCmd.Execute()"}]` | main.go, ui, utils |  |  |  |  |
| Source selection | funzionalità |  | Glow | Resolves stdin, files, directories, repository READMEs and HTTP(S) sources. | `[{"at": "main.go:84", "has": "func sourceFromArg"}]` | main.go, url.go, github.go, gitlab.go |  |  |  |  |
| Markdown rendering | funzionalità |  | Glow | Renders Markdown with Glamour, width and style settings, and terminal image support. | `[{"at": "main.go:342", "has": "glamour.NewTermRenderer"}]` | style.go, utils |  |  |  |  |
| Terminal browser and pager | schermata |  | Glow | Bubble Tea model for finding, filtering and reading Markdown documents. | `[{"at": "ui/ui.go:30", "has": "func NewProgram"}]` | ui |  |  |  |  |
| Configuration | funzionalità |  | Glow | Loads Viper configuration and opens or creates a user YAML file. | `[{"at": "main.go:529", "has": "viper.ReadInConfig()"}]` | config_cmd.go |  |  |  |  |
| Build and test automation | altro |  | Glow | Go tests and coverage from the local Taskfile and GitHub workflow. | `[{"at": "Taskfile.yaml:14", "has": "go test ./..."}]` | Taskfile.yaml, .github/workflows |  |  |  |  |
| Terminal user | attore | external |  | Invokes the tool and chooses a Markdown document. | `[{"at": "README.md:141", "has": "glow README.md"}]` |  |  |  |  |  |
| Terminal | dispositivo | external |  | Consumes text or interactive TUI output. | `[{"at": "main.go:422", "has": "prog.Run()"}]` |  |  |  |  |  |
| Local Markdown files | filesystem | external |  | Markdown files discovered in local paths. | `[{"at": "ui/stash.go:847", "has": "os.ReadFile(md.localPath)"}]` |  |  |  |  |  |
| YAML configuration | filesystem | external |  | User-supplied configuration file. | `[{"at": "main.go:541", "has": "\"glow.yml\""}]` |  |  |  |  |  |
| GitHub README API | servizio o API | external |  | Resolves and serves a requested GitHub repository README. | `[{"at": "github.go:28", "has": "http.Get(apiURL)"}]` |  | provider | Resolves and serves a requested GitHub repository README. | API or CI | github |
| Gitlab README API | servizio o API | external |  | Resolves and serves a requested GitLab project README. | `[{"at": "gitlab.go:30", "has": "http.Get(apiURL)"}]` |  | provider | Resolves and serves a requested GitLab project README. | API or CI | gitlab |
| Requested Markdown host | servizio o API | external |  | Serves the document at an explicitly supplied HTTP(S) URL. | `[{"at": "main.go:104", "has": "http.Get(u.String())"}]` |  | provider | Serves the document at an explicitly supplied HTTP(S) URL. | API or CI |  |
| Github Actions | servizio o API | external |  | Runs submitted build and coverage workflows. | `[{"at": ".github/workflows/coverage.yml:1", "has": "name: coverage"}]` |  | provider | Runs submitted build and coverage workflows. | API or CI | github.actions |

## 4. Flows

### Render a local Markdown file

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal user, Source selection, Local Markdown files, Markdown rendering, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal user | Passes a file or stdin to Glow. |

**Effects**

| node | what |
| --- | --- |
| Terminal | Receives rendered terminal output. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Source selection | Input argument | attiva | main.go:84 | func sourceFromArg |
| 2 | Local Markdown files | Source selection | Local file reader | legge | main.go:151 | os.Open(arg) |
| 3 | Source selection | Markdown rendering | Requested document consumed by renderer | chiama | main.go:353 | r.Render(content) |
| 4 | Markdown rendering | Terminal | Formatted output | scrive | main.go:385 | fmt.Fprint(w, out) |

### Browse Markdown files in the terminal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal user, Terminal browser and pager, Local Markdown files, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal user | Starts Glow without a document argument. |

**Effects**

| node | what |
| --- | --- |
| Terminal browser and pager | Shows the file browser and the interactive pager. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Terminal browser and pager | Launches TUI | attiva | main.go:420 | ui.NewProgram(cfg, content) |
| 2 | Local Markdown files | Terminal browser and pager | Selected local Markdown bytes | legge | ui/stash.go:847 | os.ReadFile(md.localPath) |
| 3 | Terminal browser and pager | Terminal | Terminal application view | scrive | main.go:422 | prog.Run() |

### Read a remote repository README

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Terminal user, Source selection, GitHub README API, Gitlab README API, Markdown rendering, Terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal user | Provides a GitHub or GitLab repository URL. |

**Effects**

| node | what |
| --- | --- |
| Terminal | Receives the requested README as terminal text. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Source selection | Repository URL | attiva | main.go:91 | readmeURL(arg) |
| 2 | Source selection | GitHub README API | README discovery | chiama | github.go:28 | http.Get(apiURL) |
| 3 | Source selection | Gitlab README API | Project and README discovery | chiama | gitlab.go:30 | http.Get(apiURL) |
| 4 | Source selection | Markdown rendering | Discovered README bytes | chiama | main.go:353 | r.Render(content) |
| 5 | Markdown rendering | Terminal | Formatted terminal text | scrive | main.go:385 | fmt.Fprint(w, out) |

### Load or create the user configuration

| field | value |
| --- | --- |
| area | amministrazione |
| types | dati |
| nodes | Terminal user, Configuration, YAML configuration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal user | Invokes Glow or opens its config command. |

**Effects**

| node | what |
| --- | --- |
| YAML configuration | Creates a default config file only when it is missing. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Configuration | Configuration command | attiva | README.md:221 | glow config |
| 2 | YAML configuration | Configuration | Existing user options | legge | main.go:529 | viper.ReadInConfig() |
| 3 | Configuration | YAML configuration | Initial YAML settings | scrive | config_cmd.go:86 | f.WriteString(defaultConfig) |

### Run the Go test suite with coverage

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Build and test automation, Glow |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Runs on push or pull request. |

**Effects**

| node | what |
| --- | --- |
| Glow | Produces Go test results and a coverage report. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Build and test automation | Coverage workflow run | attiva | .github/workflows/coverage.yml:2 | on: [push, pull_request] |
| 2 | Build and test automation | Glow | Race tests and coverage profile | attiva | .github/workflows/coverage.yml:22 | go test -race -covermode atomic |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| name | path | manifest |
| --- | --- | --- |
| charm.land/glow/v3 | . | go.mod |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| charm.land/glow/v3 | module | app | tui | yes | . | go | go.mod |  | go, yaml | `[{"tool": "go", "version": "1.27.4", "declared_in": "go.mod:3"}]` | Go, Cobra, Viper, Glamour, Bubble Tea, Bubbles, Lip Gloss | Terminal Markdown reader: a Cobra command line that renders Markdown with Glamour and a Bubble Tea browser and pager for local files. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry |
| --- | --- | --- | --- |
| GitHub README API | servizio o API | github.go:28 | github |
| Gitlab README API | servizio o API | gitlab.go:30 | gitlab |
| Requested Markdown host | servizio o API | main.go:104 |  |
| Github Actions | servizio o API | .github/workflows/coverage.yml:1 | github.actions |

## 9. Entry points

### cli

| module | symbol | at |
| --- | --- | --- |
| charm.land/glow/v3 | main.go::main | main.go:442 |

### tui

| module | symbol | at |
| --- | --- | --- |
| charm.land/glow/v3 | ui/ui.go::NewProgram | ui/ui.go:30 |

### build

| module | at |
| --- | --- |
| charm.land/glow/v3 | README.md:118 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| method | to | what | caller | at |
| --- | --- | --- | --- | --- |
| GET | GitHub README API | Get README metadata | github.go:28 | github.go:28 |
| GET | GitHub README API | Fetch README through the repository response download URL | github.go:46 | github.go:46 |
| GET | Gitlab README API | Get GitLab project metadata | gitlab.go:30 | gitlab.go:30 |
| GET | Gitlab README API | Fetch the discovered raw README URL | gitlab.go:50 | gitlab.go:50 |
| GET | Requested Markdown host | Read the user-selected document URL | main.go:104 | main.go:104 |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| glow.yml | yaml | main.go:541 | main.go:529 | config_cmd.go:86 |
| local markdown | filesystem |  | main.go:151, ui/stash.go:847 |  |

## 13. Configuration

| what | at |
| --- | --- |
| Viper accepts the glow environment prefix. | main.go:526 |
| Terminal image protocol override. | ui/config.go:20 |
| Remote images require opt-in. | ui/config.go:29 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | surface | interactive | note | runner | needs | scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | charm.land/glow/v3 | . | go, install, charm.land/glow/v3@latest | project | dichiarato | README.md:110 | go install charm.land/glow/v3@latest | Installs the currently published Glow version, independent of this checkout. | not measured | yes |  |  |  |  |  |  |
| builds | charm.land/glow/v3 | . | go, build | project | dichiarato | README.md:118 | go build | Builds the Glow executable from the pinned module. | not measured | yes |  |  |  |  |  |  |
| starts | charm.land/glow/v3 | . | glow | project | dichiarato | README.md:125 | run `glow` without arguments | Opens the interactive local Markdown browser. | not measured | yes | tui | yes | This documented example assumes a Glow binary on PATH. |  |  |  |
| starts | charm.land/glow/v3 | . | glow, README.md | project | dichiarato | README.md:141 | glow README.md | Renders the local README to terminal text. | not measured | yes |  |  | This documented example assumes a Glow binary on PATH. |  |  |  |
| tests | charm.land/glow/v3 | . | task, test | project | dichiarato | Taskfile.yaml:11 | test: | Runs the local Go test target. | not measured |  |  |  |  | go test | `{"tools": [{"name": "Task", "at": "Taskfile.yaml:3"}]}` | unit |
| tests | charm.land/glow/v3 | . | go, test, -race, -covermode, atomic, -coverprofile=profile.cov, ./... | ci | dichiarato | .github/workflows/coverage.yml:22 | go test -race -covermode atomic -coverprofile=profile.cov ./... | Runs the Go tests with the race detector and emits a coverage profile. | not measured |  |  |  |  | go test |  | unit |
| starts | charm.land/glow/v3 | . | go, run, . | convention | dichiarato | go.mod:1 | module charm.land/glow/v3 | Opens the pinned local application's interactive browser. | not measured |  | tui | yes |  |  |  |  |
| starts | charm.land/glow/v3 | . | glow, - | project | dichiarato | README.md:144 | \| glow - | Renders Markdown provided over standard input. | not measured | yes |  |  | Pass Markdown on stdin to a Glow binary on PATH. |  |  |  |
| starts | charm.land/glow/v3 | . | glow, github.com/charmbracelet/glow | project | dichiarato | README.md:147 | glow github.com/charmbracelet/glow | Displays the public repository README. | not measured | yes |  |  | Requires an installed Glow binary and access to GitHub. |  |  |  |
| starts | charm.land/glow/v3 | . | glow, https://host.tld/file.md | project | dichiarato | README.md:150 | glow https://host.tld/file.md | Renders an explicitly selected HTTP(S) Markdown document. | not measured | yes |  |  | The URL is a documentation placeholder. Use a valid document URL with a Glow binary on PATH. |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | charm.land/glow/v3 | . | go, run, ., README.md | proposal | proposto | Renders the pinned local README without relying on an installed binary. | Runs the declared main package from the pinned checkout. | go.mod:1, main.go:442, README.md:141 | not measured |

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units |
| --- | --- | --- | --- | --- | --- | --- |
| PAGER | Selects the external pager command for pager mode. | no | no | main.go:363 | main.go:365 | charm.land/glow/v3 |
| GLOW_IMAGE_PROTOCOL | Selects the terminal image protocol. | no | no | ui/config.go:20 | ui/config.go:20 | charm.land/glow/v3 |
| GLOW_LOAD_REMOTE_IMAGES | Allows downloads of remote image assets in rendered Markdown. | no | no | ui/config.go:29 | ui/config.go:29 | charm.land/glow/v3 |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Terminal graphics support varies with runtime capabilities. | Sixel and Kitty support, external pager behavior, and file discovery depend on the terminal and OS. |

### Of the graph

| what | why |
| --- | --- |
| No server routes | This terminal application reads provided documents and calls remote servers as a client. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| charm.land/glow/v3 | Configuration editor, manual generation, and release installers are documented separately. | They do not start a document viewer, build the local executable or run its test suite. | other_kind |
| charm.land/glow/v3 | The full reusable target CI build and release steps are outside the checkout. | Build and release workflows pass control to charmbracelet/meta workflows. | outside_repository |
| charm.land/glow/v3 | No debugger workflow is declared. | The Taskfile declares a log-tail command rather than a debugger launch. | no_debug |
