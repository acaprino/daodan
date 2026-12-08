# gh-dash (`gh-dash`)

Written by `python tests/references/case_pages.py` from the references in `examples/gh-dash/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/dlvhdr/gh-dash |
| commit | 38fca36ba753805ad2df3598e68ea5f0790425b7 |
| licence | MIT |
| why | Bubble Tea terminal dashboard for GitHub pull requests, issues and notifications, available as a gh extension. The Go module reads layered YAML and persists notification state in local JSON. A separate Astro/Starlight documentation app has its own pnpm lock and container build. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 14 |
| flows | 6 |
| flow steps | 25 |
| modules | 2 |
| entry points | 8 |
| routes joined to callers | 1 |
| external calls | 5 |
| stores | 4 |
| declared commands | 36 |
| proposed commands | 0 |
| environment variables | 10 |
| of which secret | 1 |
| logins | 1 |

## 3. System nodes

| name | type | position | inside | what | members | proof | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gh-dash | applicazione |  |  | Go application and GitHub CLI extension for working with repository activity in a terminal. | gh-dash.go, cmd, internal | `[{"at": "gh-dash.go:25", "has": "cmd.Execute()"}]` |  |  |  |  |
| Terminal dashboard | schermata |  | gh-dash | Bubble Tea dashboard, section navigation, pagination and scheduled refresh. | internal/tui | `[{"at": "cmd/root.go:260", "has": "tea.NewProgram(&model)"}]` |  |  |  |  |
| Configuration loader | funzionalità |  | gh-dash | Loads the global YAML and merges a selected configuration plus included files. | internal/config | `[{"at": "internal/config/parser.go:870", "has": "parser.mergeConfigs"}]` |  |  |  |  |
| GitHub data client | funzionalità |  | gh-dash | Loads pulls, issues and notifications through the configured GitHub GraphQL or REST client. | internal/data | `[{"at": "internal/data/prapi.go:580", "has": "client.Query(\"SearchPullRequests\""}]` |  |  |  |  |
| Notification actions | funzionalità |  | gh-dash | Updates notifications through GitHub and remembers hidden and bookmarked entries in local state. | internal/tui/components/notificationssection, internal/data/donestore.go, internal/data/bookmarks.go | `[{"at": "internal/tui/components/notificationssection/commands.go:46", "has": "data.GetDoneStore().MarkDone"}]` |  |  |  |  |
| Documentation site | applicazione |  | gh-dash | Independent Astro/Starlight documentation website with a standalone Node build. | docs | `[{"at": "docs/astro.config.mjs:122", "has": "mode: \"standalone\""}]` |  |  |  |  |
| Build and checks | funzionalità |  | gh-dash | Runs Go build/test jobs and a separate documentation build. | .github/workflows, Taskfile.yaml, devbox.json | `[{"at": ".github/workflows/test.yaml:25", "has": "run: go test ./..."}]` |  |  |  |  |
| Local Go profiler | funzionalità |  | gh-dash | Optional developer profiling listener scoped to localhost. | gh-dash.go, Taskfile.yaml | `[{"at": "gh-dash.go:19", "has": "http.ListenAndServe(\"localhost:6060\", nil)"}]` |  |  |  |  |
| Terminal user | attore | external |  | Starts the GitHub dashboard and interacts with its terminal views. |  | `[{"at": "docs/src/content/docs/getting-started/usage.mdx:16", "has": "gh dash"}]` |  |  |  |  |
| Documentation visitor | attore | external |  | Reads project installation and configuration guidance. |  | `[{"at": "docs/src/content/docs/getting-started/index.mdx:2", "has": "title: Installation"}]` |  |  |  |  |
| Dashboard configuration files | filesystem | external |  | Local global and per-project YAML inputs, selected using the environment or command line. |  | `[{"at": "internal/config/parser.go:606", "has": "filepath.Join(configDir, DashDir, ConfigYmlFileName)"}]` |  |  |  |  |
| Notification state files | filesystem | external |  | Local JSON bookkeeping for bookmarks and done notifications. |  | `[{"at": "internal/data/donestore.go:199", "has": "newDoneStore(\"done.json\")"}]` |  |  |  |  |
| GitHub | servizio o API | external |  | Supplies repository activity and user identity through the GitHub APIs. |  | `[{"at": "internal/data/user.go:18", "has": "client.Query(\"UserCurrent\""}]` | github | provider | Hosted repository activity and identity | GraphQL and REST |
| Github Actions | servizio o API | external |  | Runs the Go build, tests and docs workflows on GitHub Actions. |  | `[{"at": ".github/workflows/test.yaml:19", "has": "uses: actions/setup-go"}]` | github.actions | provider | Continuous integration | CI workflow |

## 4. Flows

### Terminal dashboard startup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Terminal user, gh-dash, Terminal dashboard, Configuration loader, Dashboard configuration files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal user | Runs the installed gh extension or the local executable. |

**Effects**

| node | what |
| --- | --- |
| Terminal dashboard | The terminal dashboard starts with its combined configuration. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | gh-dash | Dashboard command entry | attiva | gh-dash.go:25 | cmd.Execute() |
| 2 | gh-dash | Terminal dashboard | Bubble Tea program | attiva | cmd/root.go:260 | tea.NewProgram(&model) |
| 3 | Terminal dashboard | Configuration loader | Configuration lookup | chiama | internal/tui/ui.go:153 | config.ParseConfig( |
| 4 | Dashboard configuration files | Configuration loader | YAML configuration and included files | legge | internal/config/parser.go:739 | parser.k.Load |
| 5 | Configuration loader | Dashboard configuration files | Creates default configuration when needed | scrive | internal/config/parser.go:566 | newConfigFile.WriteString |
| 6 | Configuration loader | Terminal dashboard | Combined global and local configuration | trasferisce | internal/config/parser.go:874 | return mergedCfg, nil |

### Refresh GitHub work items

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Terminal dashboard, GitHub data client, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Terminal dashboard | The configured nonzero refresh interval expires. |

**Effects**

| node | what |
| --- | --- |
| Terminal dashboard | Receives updated pull request and issue datasets. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal dashboard | GitHub data client | Paginated pull request list | chiama | internal/tui/components/prssection/prssection.go:513 | data.FetchPullRequests |
| 2 | Terminal dashboard | GitHub data client | Paginated issue list | chiama | internal/tui/components/issuessection/issuessection.go:335 | data.FetchIssues |
| 3 | GitHub data client | GitHub | Pull request GraphQL search | chiama | internal/data/prapi.go:580 | client.Query("SearchPullRequests" |
| 4 | GitHub data client | GitHub | Issue GraphQL search | chiama | internal/data/issueapi.go:168 | client.Query("SearchIssues" |
| 5 | GitHub | GitHub data client | Search results and counts | trasferisce | internal/data/issueapi.go:172 | queryResult.Search.IssueCount |
| 6 | GitHub data client | Terminal dashboard | Pull request page | trasferisce | internal/tui/components/prssection/prssection.go:513 | data.FetchPullRequests |

### Display authenticated notifications

| field | value |
| --- | --- |
| area | comunicazioni |
| types | funzionale |
| nodes | Terminal dashboard, GitHub data client, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Terminal dashboard | Opens or refreshes a notification section. |

**Effects**

| node | what |
| --- | --- |
| Terminal dashboard | The notification section consumes the current notification page. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal dashboard | GitHub data client | Notifications query | chiama | internal/tui/components/notificationssection/notificationssection.go:635 | data.FetchNotifications |
| 2 | GitHub data client | GitHub | Account notification request | chiama | internal/data/notificationapi.go:152 | client.Get(path, &allNotifications) |
| 3 | GitHub | GitHub data client | Notification list response | trasferisce | internal/data/notificationapi.go:152 | client.Get(path, &allNotifications) |
| 4 | GitHub data client | Terminal dashboard | Notification page | trasferisce | internal/tui/components/notificationssection/notificationssection.go:635 | data.FetchNotifications |

### Mark a notification done

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale, dati |
| nodes | Terminal dashboard, Notification actions, GitHub data client, GitHub, Notification state files |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Terminal dashboard | Chooses the mark-done action on a notification. |

**Effects**

| node | what |
| --- | --- |
| Notification state files | Persists the completed notification so it stays hidden across sessions. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal dashboard | Notification actions | Mark selected notification done | chiama | internal/tui/components/notificationssection/commands.go:25 | markAsDone() |
| 2 | Notification actions | GitHub data client | Notify GitHub of the user action | chiama | internal/tui/components/notificationssection/commands.go:43 | markNotificationDoneFunc(notificationId) |
| 3 | GitHub data client | GitHub | Mark thread done | chiama | internal/data/notificationapi.go:274 | client.Delete(path, nil) |
| 4 | Notification actions | Notification state files | Save local done-notification timestamp | scrive | internal/data/donestore.go:145 | os.Rename(tmpPath, s.filePath) |

### Open documentation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Documentation visitor, Documentation site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Documentation visitor | Opens the installation documentation page. |

**Effects**

| node | what |
| --- | --- |
| Documentation visitor | Receives the generated installation page. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Documentation visitor | Documentation site | Installation topic | chiama | docs/astro.config.mjs:56 | "getting-started" |
| 2 | Documentation site | Documentation visitor | Static installation content | trasferisce | docs/src/content/docs/getting-started/index.mdx:2 | title: Installation |

### Run build and checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Build and checks, gh-dash, Documentation site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Starts the repository CI workflow. |

**Effects**

| node | what |
| --- | --- |
| Build and checks | Records Go build or test results and a separate docs build. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Build and checks | Declared verification workflow | attiva | .github/workflows/test.yaml:25 | run: go test ./... |
| 2 | Build and checks | gh-dash | Compile dashboard Go packages | chiama | .github/workflows/build.yaml:25 | run: go build ./... |
| 3 | Build and checks | Documentation site | Build and upload documentation output | chiama | .github/workflows/build-docs.yaml:16 | uses: withastro/action@v5 |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | no |
| comunicazioni | yes |
| amministrazione | no |
| esercizio | yes |

None.

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/dlvhdr/gh-dash/v4 | module | app | tui | yes | . | go | go.mod | go.sum | go, yaml | `[{"tool": "go", "version": "1.27.1", "declared_in": "go.mod:3"}, {"tool": "go", "version": "1.27.0", "declared_in": "devbox.json:11"}]` | Go, Bubble Tea, Cobra, Lip Gloss, Glamour, go-gh | Bubble Tea terminal dashboard, also a gh extension, that lists and acts on GitHub pull requests, issues and notifications. |
| docs | support | docs |  | no | docs | pnpm | docs/package.json | docs/pnpm-lock.yaml | javascript, typescript, mdx, css | `[{"tool": "pnpm", "version": "10.14.0", "declared_in": "docs/package.json:31"}, {"tool": "node", "version": "20", "declared_in": "docs/Dockerfile:1"}]` | pnpm, Astro, Starlight, Tailwind CSS, Docker | Astro Starlight documentation site of gh-dash, with its own Docker image. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
| GitHub | servizio o API | internal/data/prapi.go:553 | github | internal/data/prapi.go:580, internal/data/issueapi.go:168, internal/data/notificationapi.go:152 |
| Github Actions | servizio o API | .github/workflows/test.yaml:25 | github.actions | .github/workflows/test.yaml |

## 9. Entry points

### main

| module | what | symbol | at |
| --- | --- | --- | --- |
| github.com/dlvhdr/gh-dash/v4 | Passes control to the Cobra-based command. | gh-dash.go::main | gh-dash.go:14 |
| github.com/dlvhdr/gh-dash/v4 | Runs the root command and Bubble Tea dashboard. | cmd/root.go::Execute | cmd/root.go:78 |
| docs | Astro documentation site configuration. |  | docs/astro.config.mjs:13 |

### route

| module | path | what | literal | at |
| --- | --- | --- | --- | --- |
| docs | /getting-started/ | File-based Starlight installation page. | "getting-started" | docs/astro.config.mjs:56 |

### scheduled

| module | what | symbol | at |
| --- | --- | --- | --- |
| github.com/dlvhdr/gh-dash/v4 | Refresh tick when a nonzero refetch interval is configured. | internal/tui/ui.go::doRefreshAtInterval | internal/tui/ui.go:1769 |

### debug

| module | what | at |
| --- | --- | --- |
| github.com/dlvhdr/gh-dash/v4 | Optional loopback profiling listener enabled by DASH_PROFILE. | gh-dash.go:19 |

### test

| module | what | at | runner | scope |
| --- | --- | --- | --- | --- |
| github.com/dlvhdr/gh-dash/v4 | Configuration parser tests. | internal/config/parser_test.go | go test | unit |
| github.com/dlvhdr/gh-dash/v4 | Terminal UI model tests. | internal/tui/ui_test.go | go test | unit |

## 10. Routes and their callers

| method | path | what | caller | handler |
| --- | --- | --- | --- | --- |
| GET | /getting-started/ | Documentation page generated from Starlight content. | docs/astro.config.mjs:56 | docs/src/content/docs/getting-started/index.mdx |

## 11. Calls to external services

| kind | method | path | to | what | caller | operation |
| --- | --- | --- | --- | --- | --- | --- |
| GraphQL |  |  | GitHub |  | internal/data/prapi.go:580 | SearchPullRequests |
| GraphQL |  |  | GitHub |  | internal/data/issueapi.go:168 | SearchIssues |
|  | GET | /notifications | GitHub | Fetches paginated account notifications. | internal/data/notificationapi.go:152 |  |
| GraphQL |  |  | GitHub | Looks up the last published release. | internal/data/commonapi.go:33 |  |
|  | DELETE | /notifications/threads/{threadId} | GitHub | Marks a user-selected notification thread as done. | internal/data/notificationapi.go:274 |  |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| Global and override YAML | yaml | internal/config/parser.go:606 | internal/config/parser.go:739 | internal/config/parser.go:566 |
| bookmarks.json | json | internal/data/bookmarks.go:193 | internal/data/bookmarks.go:62 | internal/data/bookmarks.go:121 |
| done.json | json | internal/data/donestore.go:199 | internal/data/donestore.go:52 | internal/data/donestore.go:145 |
| debug.log | log | cmd/root.go:193 |  | cmd/root.go:193 |

## 13. Configuration

| what | at |
| --- | --- |
| GH_DASH_CONFIG selects an override after explicit command-line input. | internal/config/parser.go:633 |
| The parser ensures the global YAML file exists and applies local overrides. | internal/config/parser.go:864 |
| Notification state honors the XDG state directory. | internal/data/bookmarks.go:43 |
| The configured minute interval controls refresh ticks. | internal/tui/ui.go:1775 |
| The standalone documentation container exposes port 4321. | docs/Dockerfile:22 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | needs | before | also_in | surface | interactive | runner | scope | port | port_in | env | launcher | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | github.com/dlvhdr/gh-dash/v4 |  | . | gh, extension, install, dlvhdr/gh-dash | project | dichiarato | docs/src/content/docs/getting-started/index.mdx:20 | gh extension install dlvhdr/gh-dash | Installs the published dashboard as a GitHub CLI extension. | not measured | yes | `{"tools": [{"name": "GitHub CLI", "at": "docs/src/content/docs/getting-started/index.mdx:12"}]}` |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dlvhdr/gh-dash/v4 |  | . | gh, extension, install, . | project | dichiarato | docs/src/content/docs/getting-started/index.mdx:70 | gh extension install . | Installs the local checkout as a GitHub CLI extension. | not measured | yes | `{"tools": [{"name": "GitHub CLI", "at": "docs/src/content/docs/getting-started/index.mdx:12"}, {"name": "Go 1.27.1", "at": "go.mod:3"}]}` |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dlvhdr/gh-dash/v4 |  | . | task, install | project | dichiarato | Taskfile.yaml:24 | install: | Builds the local binary and replaces any installed dashboard extension with the local checkout. | not measured |  | `{"tools": [{"name": "Go 1.27.1", "at": "go.mod:3"}, {"name": "Go Task", "at": "devbox.json:14"}, {"name": "GitHub CLI", "at": "docs/src/content/docs/getting-started/index.mdx:12"}]}` | `[{"argv": ["go", "mod", "download"], "root": ".", "declared_in": ".github/workflows/test.yaml:23"}]` |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dlvhdr/gh-dash/v4 |  | . | task, install:prod | project | dichiarato | Taskfile.yaml:32 | install:prod: | Replaces the installed dashboard extension with the published build. | not measured |  | `{"tools": [{"name": "Go Task", "at": "devbox.json:14"}, {"name": "GitHub CLI", "at": "docs/src/content/docs/getting-started/index.mdx:12"}]}` |  |  |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dlvhdr/gh-dash/v4 |  | . | devbox, shell | project | dichiarato | docs/src/content/docs/contributing/index.mdx:58 | devbox shell | Starts the project development shell with tools listed in devbox.json and its initialization hooks. | not measured | yes | `{"tools": [{"name": "Devbox", "at": "docs/src/content/docs/contributing/index.mdx:39"}]}` |  | devbox.json:21, devbox.json:22 |  |  |  |  |  |  |  |  |  |
| prepares | github.com/dlvhdr/gh-dash/v4 |  | . | go, mod, download | ci | dichiarato | .github/workflows/test.yaml:23 | go mod download | Downloads the Go dependencies before CI build or test. | not measured |  | `{"tools": [{"name": "Go 1.27.1", "at": "go.mod:3"}]}` |  | .github/workflows/build.yaml:23 |  |  |  |  |  |  |  |  |  |
| prepares | docs |  | docs | pnpm, install | project | dichiarato | docs/README.mdx:36 | pnpm install | Installs the dependencies for the independent documentation package. | not measured | yes | `{"tools": [{"name": "pnpm 10.14.0", "at": "docs/package.json:31"}]}` |  | Taskfile.yaml:154 |  |  |  |  |  |  |  |  |  |
| starts | github.com/dlvhdr/gh-dash/v4 | Terminal dashboard | . | gh, dash | project | dichiarato | docs/src/content/docs/getting-started/usage.mdx:16 | gh dash | Starts the installed terminal dashboard for the configured GitHub account. | not measured | yes | `{"tools": [{"name": "GitHub CLI", "at": "docs/src/content/docs/getting-started/index.mdx:12"}], "services": [{"name": "GitHub", "at": "internal/data/user.go:8"}]}` | `[{"argv": ["gh", "extension", "install", "dlvhdr/gh-dash"], "root": ".", "declared_in": "docs/src/content/docs/getting-started/index.mdx:20"}]` |  | tui | yes |  |  |  |  |  |  |  |
| starts | github.com/dlvhdr/gh-dash/v4 | Terminal dashboard | . | task | project | dichiarato | Taskfile.yaml:10 | go run . {{.CLI_ARGS}} | Runs the default source development task and launches the terminal dashboard. | not measured |  | `{"tools": [{"name": "Go 1.27.1", "at": "go.mod:3"}, {"name": "Go Task", "at": "devbox.json:14"}], "services": [{"name": "GitHub", "at": "internal/data/user.go:8"}]}` |  |  | tui | yes |  |  |  |  |  |  |  |
| builds | github.com/dlvhdr/gh-dash/v4 | Terminal dashboard | . | task, build | project | dichiarato | Taskfile.yaml:16 | go build . | Builds the dashboard executable from the root Go module. | not measured |  | `{"tools": [{"name": "Go 1.27.1", "at": "go.mod:3"}, {"name": "Go Task", "at": "devbox.json:14"}]}` |  |  |  |  |  |  |  |  |  |  |  |
| builds | github.com/dlvhdr/gh-dash/v4 | Terminal dashboard | . | go, build, ./... | ci | dichiarato | .github/workflows/build.yaml:25 | go build ./... | Compiles the Go module packages in the build workflow. | not measured |  | `{"tools": [{"name": "Go 1.27.1", "at": "go.mod:3"}]}` | `[{"argv": ["go", "mod", "download"], "root": ".", "declared_in": ".github/workflows/build.yaml:23"}]` |  |  |  |  |  |  |  |  |  |  |
| tests | github.com/dlvhdr/gh-dash/v4 |  | . | go, test, ./... | ci | dichiarato | .github/workflows/test.yaml:25 | go test ./... | Runs tests for the Go module in the CI test workflow. | not measured |  | `{"tools": [{"name": "Go 1.27.1", "at": "go.mod:3"}]}` | `[{"argv": ["go", "mod", "download"], "root": ".", "declared_in": ".github/workflows/test.yaml:23"}]` |  |  |  | go test | unit |  |  |  |  |  |
| tests | github.com/dlvhdr/gh-dash/v4 |  | . | task, test | project | dichiarato | Taskfile.yaml:135 | prism test {{.CLI_ARGS}} ./... | Runs the Go test suite through the configured Prism runner. | not measured |  | `{"tools": [{"name": "Go 1.27.1", "at": "go.mod:3"}, {"name": "Go Task", "at": "devbox.json:14"}, {"name": "Prism", "at": "devbox.json:21"}]}` |  |  |  |  | Prism | unit |  |  |  |  |  |
| tests | github.com/dlvhdr/gh-dash/v4 |  | . | task, test:one | project | dichiarato | Taskfile.yaml:125 | gotip | Opens the development test selector for a targeted Go test. | not measured |  | `{"tools": [{"name": "Go 1.27.1", "at": "go.mod:3"}, {"name": "Go Task", "at": "devbox.json:14"}, {"name": "gotip", "at": "devbox.json:22"}]}` |  |  |  |  | gotip | unit |  |  |  |  |  |
| tests | github.com/dlvhdr/gh-dash/v4 |  | . | task, test:rerun | project | dichiarato | Taskfile.yaml:129 | gotip --rerun | Reruns the last test selected with gotip. | not measured |  | `{"tools": [{"name": "Go 1.27.1", "at": "go.mod:3"}, {"name": "Go Task", "at": "devbox.json:14"}, {"name": "gotip", "at": "devbox.json:22"}]}` |  |  |  |  | gotip | unit |  |  |  |  |  |
| debug | github.com/dlvhdr/gh-dash/v4 | Terminal dashboard | . | gh, dash, --debug | project | dichiarato | docs/src/content/docs/getting-started/usage.mdx:70 | gh dash --debug | Starts the terminal dashboard and appends debug output to debug.log. | not measured | yes | `{"tools": [{"name": "GitHub CLI", "at": "docs/src/content/docs/getting-started/index.mdx:12"}], "services": [{"name": "GitHub", "at": "internal/data/user.go:8"}]}` | `[{"argv": ["gh", "extension", "install", "dlvhdr/gh-dash"], "root": ".", "declared_in": "docs/src/content/docs/getting-started/index.mdx:20"}]` |  | tui | yes |  |  |  |  |  |  |  |
| debug | github.com/dlvhdr/gh-dash/v4 | Terminal dashboard | . | task, debug | project | dichiarato | Taskfile.yaml:46 | go run . --debug {{.CLI_ARGS}} | Starts the dashboard in debug mode with the task’s logging level, after resetting the local debug log. | not measured |  | `{"tools": [{"name": "Go 1.27.1", "at": "go.mod:3"}, {"name": "Go Task", "at": "devbox.json:14"}], "services": [{"name": "GitHub", "at": "internal/data/user.go:8"}]}` |  | docs/src/content/docs/contributing/index.mdx:95 | tui | yes |  |  |  |  |  |  |  |
| debug | github.com/dlvhdr/gh-dash/v4 | Terminal dashboard | . | task, debug:warn | project | dichiarato | Taskfile.yaml:56 | go run . --debug {{.CLI_ARGS}} | Runs the terminal dashboard with its warning log level preset. | not measured |  | `{"tools": [{"name": "Go 1.27.1", "at": "go.mod:3"}, {"name": "Go Task", "at": "devbox.json:14"}], "services": [{"name": "GitHub", "at": "internal/data/user.go:8"}]}` |  |  | tui | yes |  |  |  |  |  |  |  |
| debug | github.com/dlvhdr/gh-dash/v4 | Terminal dashboard | . | task, debug:info | project | dichiarato | Taskfile.yaml:66 | go run . --debug {{.CLI_ARGS}} | Runs the terminal dashboard with its informational log level preset. | not measured |  | `{"tools": [{"name": "Go 1.27.1", "at": "go.mod:3"}, {"name": "Go Task", "at": "devbox.json:14"}], "services": [{"name": "GitHub", "at": "internal/data/user.go:8"}]}` |  |  | tui | yes |  |  |  |  |  |  |  |
| debug | github.com/dlvhdr/gh-dash/v4 |  | . | task, logs | project | dichiarato | Taskfile.yaml:105 | tail -f ./debug.log | Resets and follows the project debug log in the current terminal. | not measured |  | `{"tools": [{"name": "Go Task", "at": "devbox.json:14"}, {"name": "Unix tail and filesystem utilities", "at": "Taskfile.yaml:103"}]}` |  |  |  | yes |  |  |  |  |  |  |  |
| debug | github.com/dlvhdr/gh-dash/v4 | Terminal dashboard | . | task, profile | project | dichiarato | Taskfile.yaml:77 | go run . --debug {{.CLI_ARGS}} | Starts the dashboard with the optional Go profiler listening on localhost:6060. | not measured |  | `{"tools": [{"name": "Go 1.27.1", "at": "go.mod:3"}, {"name": "Go Task", "at": "devbox.json:14"}], "services": [{"name": "GitHub", "at": "internal/data/user.go:8"}]}` |  |  | tui | yes |  |  | 6060 | gh-dash.go:19 |  |  |  |
| debug | github.com/dlvhdr/gh-dash/v4 | Terminal dashboard | . | task, dlv | project | dichiarato | Taskfile.yaml:98 | dlv debug --headless --api-version=2 | Starts the local Go debugger through the documented Delve task. | not measured |  | `{"tools": [{"name": "Go 1.27.1", "at": "go.mod:3"}, {"name": "Go Task", "at": "devbox.json:14"}, {"name": "Delve", "at": "Taskfile.yaml:98"}]}` |  |  | tui |  |  |  | 43000 | Taskfile.yaml:98 |  |  |  |
| starts | docs | Documentation site | docs | pnpm, dev | project | dichiarato | docs/README.mdx:37 | pnpm dev | Serves the documentation locally for development. | not measured | yes | `{"tools": [{"name": "pnpm 10.14.0", "at": "docs/package.json:31"}]}` | `[{"argv": ["pnpm", "install"], "root": "docs", "declared_in": "docs/README.mdx:36"}]` | Taskfile.yaml:158, docs/package.json:6, docs/package.json:7 | web |  |  |  | 4321 | docs/README.mdx:37 |  |  |  |
| builds | docs | Documentation site | docs | pnpm, build | project | dichiarato | docs/README.mdx:38 | pnpm build | Builds the production documentation output into dist. | not measured | yes | `{"tools": [{"name": "pnpm 10.14.0", "at": "docs/package.json:31"}]}` | `[{"argv": ["pnpm", "install"], "root": "docs", "declared_in": "docs/README.mdx:36"}]` | Taskfile.yaml:165, docs/package.json:8 |  |  |  |  |  |  |  |  |  |
| starts | docs | Documentation site | docs | pnpm, preview | project | dichiarato | docs/README.mdx:39 | pnpm preview | Previews the compiled documentation. | not measured | yes | `{"tools": [{"name": "pnpm 10.14.0", "at": "docs/package.json:31"}]}` | `[{"argv": ["pnpm", "install"], "root": "docs", "declared_in": "docs/README.mdx:36"}, {"argv": ["pnpm", "build"], "root": "docs", "declared_in": "docs/README.mdx:38"}]` | Taskfile.yaml:171, docs/package.json:9 | web |  |  |  |  |  |  |  |  |
| starts | docs | Documentation site | docs | node, ./dist/server/entry.mjs | project | dichiarato | docs/Dockerfile:23 | CMD node ./dist/server/entry.mjs | Starts the packaged Astro Node documentation server in its container. | not measured |  | `{"tools": [{"name": "Node.js 20 (container base)", "at": "docs/Dockerfile:1"}]}` |  | docs/Dockerfile:20, docs/Dockerfile:22 | web |  |  |  | 4321 | docs/Dockerfile:21 | `{"HOST": "0.0.0.0", "PORT": "4321"}` |  |  |
| builds | docs | Documentation site | . |  | ci | dichiarato | .github/workflows/build-docs.yaml:16 | uses: withastro/action@v5 | Builds the Astro documentation package and uploads the site output through the CI action. | not measured |  | `{"tools": [{"name": "pnpm 10.14.0", "at": "docs/package.json:31"}]}` |  |  |  |  |  |  |  |  |  | `{"type": "Github Actions step", "action": "withastro/action@v5", "path": "./docs"}` |  |
| builds | docs | Documentation site | . |  | ci | dichiarato | .github/workflows/publish-docs.yaml:24 | uses: docker/build-push-action@v4 | Builds the documentation container from its separate Dockerfile. The workflow publishes on repository pushes. | not measured |  | `{"tools": [{"name": "Docker Buildx", "at": ".github/workflows/publish-docs.yaml:24"}]}` |  |  |  |  |  |  |  |  |  | `{"type": "Github Actions step", "action": "docker/build-push-action@v4", "context": "docs", "platform": "linux/amd64"}` |  |
| builds | github.com/dlvhdr/gh-dash/v4 | Terminal dashboard | . |  | ci | dichiarato | .github/workflows/go-release.yml:25 | uses: goreleaser/goreleaser-action@v6 | Builds platform binaries and prepares a draft release using GoReleaser. | not measured |  | `{"tools": [{"name": "GoReleaser v2", "at": ".github/workflows/go-release.yml:28"}], "env": [{"name": "GITHUB_TOKEN", "at": ".github/workflows/go-release.yml:31"}]}` | `[{"argv": ["go", "mod", "tidy"], "root": ".", "declared_in": ".goreleaser.yaml:5"}]` | .github/workflows/go-release.yml:29 |  |  |  |  |  |  |  | `{"type": "Github Actions step", "action": "goreleaser/goreleaser-action@v6", "args": "release --clean --draft"}` |  |
| debug | github.com/dlvhdr/gh-dash/v4 |  | . | task, profile:cpu | project | dichiarato | Taskfile.yaml:83 | go tool pprof -http :6061 | Samples the CPU profile from a running local dashboard profiling session. | not measured |  | `{"tools": [{"name": "Go 1.27.1", "at": "go.mod:3"}, {"name": "Go Task", "at": "devbox.json:14"}]}` |  |  | web |  |  |  | 6061 | Taskfile.yaml:83 |  |  | Requires a separately running task profile session. |
| debug | github.com/dlvhdr/gh-dash/v4 |  | . | task, profile:heap | project | dichiarato | Taskfile.yaml:88 | go tool pprof -http :6061 | Opens the heap profile from a running local dashboard profiling session. | not measured |  | `{"tools": [{"name": "Go 1.27.1", "at": "go.mod:3"}, {"name": "Go Task", "at": "devbox.json:14"}]}` |  |  | web |  |  |  | 6061 | Taskfile.yaml:88 |  |  | Requires a separately running task profile session. |
| debug | github.com/dlvhdr/gh-dash/v4 |  | . | task, profile:allocs | project | dichiarato | Taskfile.yaml:93 | go tool pprof -http :6061 | Opens the allocations profile from a running local dashboard profiling session. | not measured |  | `{"tools": [{"name": "Go 1.27.1", "at": "go.mod:3"}, {"name": "Go Task", "at": "devbox.json:14"}]}` |  |  | web |  |  |  | 6061 | Taskfile.yaml:93 |  |  | Requires a separately running task profile session. |
| prepares | docs |  | . | task, docs-prepare | project | dichiarato | Taskfile.yaml:152 | docs-prepare: | Installs docs dependencies by running pnpm in the docs directory. | not measured |  | `{"tools": [{"name": "pnpm 10.14.0", "at": "docs/package.json:31"}, {"name": "Go Task", "at": "Taskfile.yaml:1"}]}` |  |  |  |  |  |  |  |  |  |  |  |
| starts | docs | Documentation site | . | task, docs | project | dichiarato | Taskfile.yaml:156 | docs: | Starts Astro development after the separate docs preparation task. | not measured |  | `{"tools": [{"name": "pnpm 10.14.0", "at": "docs/package.json:31"}, {"name": "Go Task", "at": "Taskfile.yaml:1"}]}` | `[{"root": ".", "argv": ["task", "docs-prepare"], "declared_in": "Taskfile.yaml:152"}]` |  | web |  |  |  | 4321 | docs/README.mdx:37 |  |  |  |
| builds | docs | Documentation site | . | task, docs-build | project | dichiarato | Taskfile.yaml:161 | docs-build: | Runs docs-prepare, then builds the production site. | not measured |  | `{"tools": [{"name": "pnpm 10.14.0", "at": "docs/package.json:31"}, {"name": "Go Task", "at": "Taskfile.yaml:1"}]}` |  |  |  |  |  |  |  |  |  |  |  |
| starts | docs | Documentation site | . | task, docs-preview | project | dichiarato | Taskfile.yaml:167 | docs-preview: | Runs docs-build including docs-prepare, then serves the production preview. | not measured |  | `{"tools": [{"name": "pnpm 10.14.0", "at": "docs/package.json:31"}, {"name": "Go Task", "at": "Taskfile.yaml:1"}]}` |  |  | web |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | read_in | default_in | units | used_for | secret | required | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GH_DASH_CONFIG | Selects a YAML override after the explicit command flag and before repository config lookup. | internal/config/parser.go:633 | internal/config/parser.go:636 | github.com/dlvhdr/gh-dash/v4 | starts, debug | no | no |  |
| XDG_CONFIG_HOME | Locates the configuration root. The fallback is .config under the user home directory. | internal/config/parser.go:597 | internal/config/parser.go:603 | github.com/dlvhdr/gh-dash/v4 | starts, debug | no | no |  |
| XDG_STATE_HOME | Locates persisted notification state. The fallback is the user-local XDG state subdirectory. | internal/data/bookmarks.go:43 | internal/data/bookmarks.go:49 | github.com/dlvhdr/gh-dash/v4 | starts | no | no |  |
| LOG_LEVEL | Selects the dashboard debug log level. | cmd/root.go:105, internal/data/prapi.go:545 | cmd/root.go:106 | github.com/dlvhdr/gh-dash/v4 | debug | no | no | `[{"where": "script", "how": "literal", "at": "Taskfile.yaml:42"}]` |
| DASH_PROFILE | Enables the built-in loopback Go profiler when set. | gh-dash.go:15 |  | github.com/dlvhdr/gh-dash/v4 | debug | no | no | `[{"where": "script", "how": "literal", "at": "Taskfile.yaml:72"}]` |
| SHELL | Selects the platform shell for configured commands on Unix hosts. | internal/shell/shell.go:21 |  | github.com/dlvhdr/gh-dash/v4 | starts | no | no |  |
| COMSPEC | Selects the platform command interpreter for configured commands on Windows. | internal/shell/shell.go:25 |  | github.com/dlvhdr/gh-dash/v4 | starts | no | no |  |
| HOST | Sets the packaged documentation server bind address. | docs/Dockerfile:20 | docs/Dockerfile:20 | docs | starts | no | no | `[{"where": "dockerfile", "how": "literal", "at": "docs/Dockerfile:20"}]` |
| PORT | Sets the packaged documentation server port. | docs/Dockerfile:21 | docs/Dockerfile:21 | docs | starts | no | no | `[{"where": "dockerfile", "how": "literal", "at": "docs/Dockerfile:21"}]` |
| GITHUB_TOKEN | The CI release job uses its GitHub credential to create the draft release. | .github/workflows/go-release.yml:31 |  | github.com/dlvhdr/gh-dash/v4 | builds, release | yes | yes | `[{"where": "ci", "how": "secret", "at": ".github/workflows/go-release.yml:31"}]` |

## 17. Logins

| unit | interface | method | has | what | external | account | at |
| --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/dlvhdr/gh-dash/v4 | Terminal dashboard | external provider | gh.DefaultGraphQLClient() | Authenticated dashboard operations use the existing GitHub CLI credentials for the selected host. | GitHub | `{"from": "external"}` | internal/data/user.go:8 |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Actual repository, identity and notification contents are runtime-dependent. | They come from the GitHub CLI client and user-selected filters, so no account data is part of the reference. |
| The Go profiler’s handlers are outside the checkout. | The optional dashboard startup opens the local listener and Go supplies its pprof implementation. |
| Documentation routes are represented by one page. | Starlight generates navigation and routes from checked-in content. |

### Of the graph

| what | why |
| --- | --- |
| Dashboard repository filters and GitHub host are runtime inputs. | Queries and credentials come from local configuration and the GitHub CLI client. |
| The docs route list is representative. | Astro generates Starlight paths from the content files; the dashboard itself has no application HTTP router. |
| Optional Go profiler handlers are defined by the standard library. | The source declares the loopback listener and imports net/http/pprof; the handlers are supplied by Go. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| github.com/dlvhdr/gh-dash/v4 | Dashboard authentication is provided by GitHub. | The Go client obtains the current account through go-gh. Actual accounts, credentials and repository results are external. | outside_repository |
|  | Formatting, lint, release maintenance and sponsor updates are represented separately from everyday startup. | Taskfile.yaml and CI declare these helpers and optional publishing credentials. | other_kind |
