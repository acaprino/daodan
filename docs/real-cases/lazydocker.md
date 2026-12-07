# lazydocker (`lazydocker`)

Written by `python tests/references/case_pages.py` from the references in `examples/lazydocker/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/jesseduffield/lazydocker |
| commit | 596fd59df6b088bb1e38c5bb08cd4fbf28b3ebfb |
| licence | MIT |
| why | Go terminal interface for local Docker resource status, logs and statistics, with a Compose view, vendored dependencies, and separate native, CI and container builds. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 17 |
| flows | 5 |
| flow steps | 23 |
| modules | 1 |
| entry points | 4 |
| routes joined to callers | 0 |
| external calls | 4 |
| stores | 2 |
| declared commands | 10 |
| proposed commands | 1 |
| environment variables | 12 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lazydocker | applicazione |  |  | Terminal app displays Docker containers, Compose services, images, networks and volumes. | `[{"at": "main.go:48", "has": "flaggy.SetName(\"lazydocker\")"}]` | . |  |  |  |  |
| Terminal user | attore | external |  | Runs the program and inspects resources on an authorized Docker daemon. | `[{"at": "main.go:49", "has": "manage everything docker"}]` |  |  |  |  |  |
| Command entry | funzionalità |  | lazydocker | Parses args, provides the built-in configuration print action and starts the app. | `[{"at": "main.go:58", "has": "flaggy.Parse()"}]` | main.go, pkg/app |  |  |  |  |
| Terminal display | dispositivo | external |  | Interactive display and event loop rendered by gocui. | `[{"at": "pkg/gui/gui.go:275", "has": "g.MainLoop()"}]` |  |  |  |  |  |
| Settings loader | funzionalità |  | lazydocker | Loads default settings and merges the local YAML config for the terminal, logs and statistics. | `[{"at": "pkg/config/app_config.go:559", "has": "loadUserConfig(configDir, &config)"}]` | config, pkg/config |  |  |  |  |
| Local lazydocker settings | filesystem |  | lazydocker | Per-user config.yml with terminal and Compose settings. | `[{"at": "pkg/config/app_config.go:563", "has": "filepath.Join(configDir, \"config.yml\")"}]` | pkg/config/app_config.go |  |  |  |  |
| Docker connection | funzionalità |  | lazydocker | Selects the endpoint from Docker host, context or platform defaults, then configures the Docker Go client. | `[{"at": "pkg/commands/docker.go:95", "has": "client.NewClientWithOpts("}]` | pkg/commands/docker.go, pkg/commands/docker_host_unix.go, pkg/commands/docker_host_windows.go |  |  |  |  |
| Docker Engine | servizio o API | external |  | Daemon supplies authenticated or locally authorized resource inventory, logs, stats and event streams. | `[{"at": "pkg/commands/docker.go:378", "has": "c.Client.ContainerList("}]` |  | piattaforma di integrazione | Source of Docker resource state and container telemetry | Docker Engine API over configured SDK transport |  |
| Compose service discovery | funzionalità |  | lazydocker | Determines project scope and reads the service names from the supported Compose CLI. | `[{"at": "pkg/commands/docker.go:439", "has": "config --services"}]` | pkg/commands/docker.go, pkg/commands/service.go, pkg/gui/services_panel.go |  |  |  |  |
| Resource panels | schermata |  | lazydocker | Displays project, services and container lists along with image, network and volume panels. | `[{"at": "pkg/gui/containers_panel.go:286", "has": "gui.Panels.Containers.SetItems(containers)"}]` | pkg/gui/containers_panel.go, pkg/gui/project_panel.go, pkg/gui/images_panel.go, pkg/gui/networks_panel.go, pkg/gui/volumes_panel.go |  |  |  |  |
| Event-driven refresh | funzionalità |  | lazydocker | Listens to Docker events, throttles refreshes and updates periodic container details. | `[{"at": "pkg/gui/gui.go:262", "has": "go gui.listenForEvents(ctx, throttledRefresh.Trigger)"}]` | pkg/gui/gui.go |  |  |  |  |
| Container log view | schermata |  | lazydocker | Streams the selected container stdout and stderr logs into the main terminal pane. | `[{"at": "pkg/gui/container_logs.go:108", "has": "gui.DockerCommand.Client.ContainerLogs("}]` | pkg/gui/container_logs.go |  |  |  |  |
| Container statistics view | schermata |  | lazydocker | Displays CPU and memory figures and graphs for the selected container. | `[{"at": "pkg/gui/containers_panel.go:237", "has": "presentation.RenderStats("}]` | pkg/gui/presentation/container_stats.go |  |  |  |  |
| Container statistics history | entità |  | lazydocker | In-memory timestamped container statistics subject to the configured history duration. | `[{"at": "pkg/commands/container_stats.go:162", "has": "c.StatHistory = append(c.StatHistory, stats)"}]` | pkg/commands/container_stats.go |  |  |  |  |
| Build and packaging | funzionalità |  | lazydocker | CI builds amd64 binaries. The Dockerfile and tagged GoReleaser workflow define separate packaging paths. | `[{"at": "Dockerfile:13", "has": "go build -a -mod=vendor"}]` | Dockerfile, .goreleaser.yml |  |  |  |  |
| Go test suite | funzionalità |  | lazydocker | Runs Go tests of client setup, terminal list logic, configuration, and CPU calculation with package coverage. | `[{"at": "test.sh:15", "has": "-race -coverprofile=profile.out -covermode=atomic"}]` | test.sh, pkg/commands/docker_test.go, pkg/commands/container_stats_test.go, pkg/gui/panels/filtered_list_test.go |  |  |  |  |
| Github Actions | servizio o API | external |  | Tests Ubuntu and Windows on Go 1.24.x and cross-builds Linux, macOS and Windows binaries on Ubuntu. | `[{"at": ".github/workflows/ci.yml:40", "has": "bash ./test.sh"}]` |  | provider | Automated platform tests and native build checks | GitHub Actions workflow | github.actions |

## 4. Flows

### Initialize the terminal and Docker client

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Terminal user, Command entry, Settings loader, Local lazydocker settings, Docker connection, Terminal display |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal user | Open lazydocker in a terminal. |

**Effects**

| node | what |
| --- | --- |
| Terminal display | Shows Docker inventory and relevant project panels when daemon access succeeds. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Command entry | Start lazydocker | attiva | main.go:48 | flaggy.SetName("lazydocker") |
| 2 | Command entry | Settings loader | Load per-user settings on normal launch | chiama | main.go:76 | config.NewAppConfig("lazydocker" |
| 3 | Local lazydocker settings | Settings loader | Read the existing config.yml after checking its path | legge | pkg/config/app_config.go:577 | os.ReadFile(fileName) |
| 4 | Command entry | Docker connection | Create the configured Docker client before constructing the GUI | chiama | pkg/app/app.go:46 | commands.NewDockerCommand( |
| 5 | Command entry | Terminal display | Start the gocui main loop | attiva | pkg/gui/gui.go:275 | g.MainLoop() |

### Refresh Docker status from events

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | Event-driven refresh, Docker Engine, Docker connection, Resource panels, Terminal display |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Docker Engine | Docker notifies the event listener of a resource state change. |

**Effects**

| node | what |
| --- | --- |
| Terminal display | Displays refreshed resources and their state. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Event-driven refresh | Docker Engine | Subscribe to the Docker event stream | chiama | pkg/gui/gui.go:339 | gui.DockerCommand.Client.Events( |
| 2 | Docker Engine | Event-driven refresh | A Docker event requests a refresh | trasferisce | pkg/gui/gui.go:365 | case message := <-messageChan: |
| 3 | Event-driven refresh | Docker connection | Reload cached container details | chiama | pkg/gui/gui.go:295 | gui.DockerCommand.RefreshContainerDetails( |
| 4 | Docker connection | Docker Engine | List containers and their current state | chiama | pkg/commands/docker.go:378 | c.Client.ContainerList( |
| 5 | Event-driven refresh | Resource panels | Refresh resource lists after event updates | attiva | pkg/gui/gui.go:302 | gui.refreshContainersAndServices() |
| 6 | Resource panels | Terminal display | Render updated container and service lists | scrive | pkg/gui/containers_panel.go:301 | gui.renderContainersAndServices() |

### Read Compose project services

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Command entry, Compose service discovery, Resource panels, Terminal display |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Command entry | Start the terminal from a Compose project or choose an existing project explicitly. |

**Effects**

| node | what |
| --- | --- |
| Resource panels | Service lists are scoped to the detected project. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Command entry | Compose service discovery | Check whether the current launch is in a Compose project | chiama | pkg/commands/docker.go:148 | config.UserConfig.CommandTemplates.CheckDockerComposeConfig |
| 2 | Compose service discovery | Resource panels | Render services returned by the Compose service listing | trasferisce | pkg/gui/containers_panel.go:285 | gui.Panels.Services.SetItems(services) |
| 3 | Resource panels | Terminal display | Draw the service list in the terminal | scrive | pkg/gui/containers_panel.go:305 | gui.Panels.Services.RerenderList() |

### Read container logs and statistics

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, dati |
| nodes | Terminal user, Container log view, Docker Engine, Terminal display, Container statistics view, Container statistics history |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Terminal user | Choose the log or statistics view for a container. |

**Effects**

| node | what |
| --- | --- |
| Terminal display | Displays the selected log stream or the computed usage data. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal user | Container log view | Select the container log view | attiva | pkg/gui/container_logs.go:19 | renderContainerLogsToMain( |
| 2 | Container log view | Docker Engine | Read the selected container output stream | chiama | pkg/gui/container_logs.go:108 | gui.DockerCommand.Client.ContainerLogs( |
| 3 | Container log view | Terminal display | Stream log output into the main terminal view | scrive | pkg/gui/container_logs.go:40 | gui.writeContainerLogs(container, ctx, mainView) |
| 4 | Container statistics view | Docker Engine | Subscribe to the selected container statistics | chiama | pkg/commands/docker.go:194 | c.Client.ContainerStats( |
| 5 | Container statistics view | Container statistics history | Save timestamped samples to bounded history | scrive | pkg/commands/docker.go:220 | container.appendStats(recordedStats, c.Config.UserConfig.Stats.MaxDuration) |
| 6 | Container statistics view | Terminal display | Render requested usage graphs in the main pane | scrive | pkg/gui/containers_panel.go:242 | gui.reRenderStringMain(contents) |

### Run native platform checks

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Go test suite, Docker connection, Build and packaging |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | A pull request or push to the configured branch triggers CI. |

**Effects**

| node | what |
| --- | --- |
| Build and packaging | Reports Linux, Windows and macOS build status alongside package test results. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Go test suite | Run test.sh on both configured runners | attiva | .github/workflows/ci.yml:40 | bash ./test.sh |
| 2 | Go test suite | Docker connection | Exercise client API negotiation configuration without an actual Docker daemon | usa | pkg/commands/docker_test.go:49 | newDockerClient allows version negotiation |
| 3 | Github Actions | Build and packaging | Cross-compile the platform binaries using the checked-in vendor tree | attiva | .github/workflows/ci.yml:62 | GOOS=linux go build |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| go-module | . | go.mod |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | technologies | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/jesseduffield/lazydocker | tui | . | go | go.mod | go.sum | go | go, docker, docker compose, gocui, flaggy, goreleaser | yes | Terminal interface for Docker and Docker Compose: containers, services, images, volumes, their logs and statistics. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | used_by | registry |
| --- | --- | --- | --- |
| Docker Engine | servizio o API | pkg/commands/docker.go:378, pkg/gui/gui.go:339, pkg/gui/container_logs.go:108 |  |
| Github Actions | servizio o API | .github/workflows/ci.yml:1, .github/workflows/cd.yml:1 | github.actions |

## 9. Entry points

### main

| name | module | at | symbol |
| --- | --- | --- | --- |
| Terminal UI or configuration output | github.com/jesseduffield/lazydocker | main.go:35 | main.go::main |

### test

| module | at |
| --- | --- |
| github.com/jesseduffield/lazydocker | pkg/commands/docker_test.go:19 |
| github.com/jesseduffield/lazydocker | pkg/commands/container_stats_test.go:9 |
| github.com/jesseduffield/lazydocker | pkg/gui/panels/filtered_list_test.go:61 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | caller | operation |
| --- | --- | --- | --- |
| Docker SDK | Docker Engine | pkg/commands/docker.go:378 | List container state |
| Docker SDK event stream | Docker Engine | pkg/gui/gui.go:339 | Subscribe to state-change notifications |
| Docker SDK log stream | Docker Engine | pkg/gui/container_logs.go:108 | Read logs from the selected container |
| Docker SDK stats stream | Docker Engine | pkg/commands/docker.go:194 | Read CPU and memory measurements from the selected container |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| Local lazydocker settings | YAML file | pkg/config/app_config.go:563 | pkg/config/app_config.go:577 | pkg/config/app_config.go:567, pkg/config/app_config.go:608 |
| Container statistics history | in-memory samples | pkg/commands/container_stats.go:158 | pkg/commands/container_stats.go:180 | pkg/commands/container_stats.go:162 |

## 13. Configuration

| name | at |
| --- | --- |
| Debug and Compose project flags | main.go:53 |
| Config directory override | pkg/config/app_config.go:528 |
| Docker endpoint precedence | pkg/commands/docker.go:531 |
| Vendored dependency inventory | vendor/modules.txt |
| GoReleaser build matrix | .goreleaser.yml:8 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | from_docs | in_daodan | runner | needs | env | surface | before | also_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | github.com/jesseduffield/lazydocker |  | . | go, install | project | dichiarato | README.md:228 | go install | Installs the pinned local CLI in the Go binary directory. | yes | not measured |  |  |  |  |  |  |
| tests | github.com/jesseduffield/lazydocker |  | . | bash, ./test.sh | ci | dichiarato | .github/workflows/ci.yml:40 | bash ./test.sh | Run per-directory Go tests with the race detector and atomic coverage, using the checked-in vendor tree. The script selects gotest when installed and otherwise uses go test. |  | not measured | Go testing (gotest optional) and Go race detector | `{"tools": [{"name": "Go 1.24.x used by GitHub Actions", "at": ".github/workflows/ci.yml:30"}, {"name": "Bash and shell utilities used by the test wrapper", "at": "test.sh:13"}, {"name": "Platform C compiler and cgo support for the Go race detector", "at": "test.sh:15"}]}` | `{"GOFLAGS": "-mod=vendor"}` |  |  |  |
| tests | github.com/jesseduffield/lazydocker |  | . | go, test, -v, ./... | ci | dichiarato | .circleci/config.yml:26 | go test -v ./... | Run the verbose Go package suite from the CircleCI configuration. |  | not measured | Go testing | `{"tools": [{"name": "Go toolchain satisfying the manifest version", "at": "go.mod:3"}]}` | `{"GOFLAGS": "-mod=vendor"}` |  |  |  |
| builds | github.com/jesseduffield/lazydocker |  | . | go, build | ci | dichiarato | .github/workflows/ci.yml:62 | GOOS=linux go build | Build the linux/amd64 binary on the Ubuntu CI runner using vendored dependencies. |  | not measured |  | `{"tools": [{"name": "Go 1.24.x used by GitHub Actions", "at": ".github/workflows/ci.yml:30"}]}` | `{"GOOS": "linux", "GOARCH": "amd64", "GOFLAGS": "-mod=vendor"}` |  |  |  |
| builds | github.com/jesseduffield/lazydocker |  | . | go, build | ci | dichiarato | .github/workflows/ci.yml:65 | GOOS=windows go build | Build the windows/amd64 binary on the Ubuntu CI runner using vendored dependencies. |  | not measured |  | `{"tools": [{"name": "Go 1.24.x used by GitHub Actions", "at": ".github/workflows/ci.yml:30"}]}` | `{"GOOS": "windows", "GOARCH": "amd64", "GOFLAGS": "-mod=vendor"}` |  |  |  |
| builds | github.com/jesseduffield/lazydocker |  | . | go, build | ci | dichiarato | .github/workflows/ci.yml:68 | GOOS=darwin go build | Build the darwin/amd64 binary on the Ubuntu CI runner using vendored dependencies. |  | not measured |  | `{"tools": [{"name": "Go 1.24.x used by GitHub Actions", "at": ".github/workflows/ci.yml:30"}]}` | `{"GOOS": "darwin", "GOARCH": "amd64", "GOFLAGS": "-mod=vendor"}` |  |  |  |
| starts | github.com/jesseduffield/lazydocker | Terminal display | . | lazydocker | convention | dichiarato | main.go:48 | flaggy.SetName("lazydocker") | Open the installed terminal program against the Docker endpoint selected by its configuration. |  | not measured |  | `{"devices": [{"name": "Interactive terminal", "at": "pkg/gui/gui.go:275"}], "services": [{"name": "Authorized Docker Engine connection for resource views", "at": "pkg/commands/docker.go:378"}], "tools": [{"name": "Docker Compose CLI for project and service views", "at": "pkg/commands/docker.go:182"}]}` |  | tui | `[{"root": ".", "argv": ["go", "install"], "declared_in": "README.md:228"}]` |  |
| debug | github.com/jesseduffield/lazydocker |  | . | lazydocker, --config | project | dichiarato | main.go:52 | "config", "Print the current default config" | Print built-in config defaults and exit before creating a Docker connection. |  | not measured |  |  |  |  |  | main.go:63, main.go:68 |
| debug | github.com/jesseduffield/lazydocker | Terminal display | . | lazydocker, --debug | project | dichiarato | main.go:53 | flaggy.Bool(&debuggingFlag, "d", "debug" | Start the terminal UI and write application debug output to development.log inside the selected config directory. |  | not measured |  | `{"devices": [{"name": "Interactive terminal", "at": "pkg/gui/gui.go:275"}], "services": [{"name": "Authorized Docker Engine connection for resource views", "at": "pkg/commands/docker.go:378"}], "tools": [{"name": "Docker Compose CLI for project and service views", "at": "pkg/commands/docker.go:182"}]}` |  | tui |  | pkg/config/app_config.go:516, pkg/log/log.go:46 |
| starts | github.com/jesseduffield/lazydocker |  | . | go, run, main.go | project | dichiarato | README.md:231 | go run main.go | Compiles and runs the terminal interface from source. | yes | not measured |  |  |  | tui |  | CONTRIBUTING.md:35 |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | in_daodan | rests_on | needs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | github.com/jesseduffield/lazydocker | . | docker, compose, -f, test/docker-compose.yml, config, --services | proposal | proposto | List the service names in the checked-in sample Compose configuration without launching the fixture containers. | The app already probes Compose service names. The proposal applies the same inspection to the explicit local fixture. | not measured | test/docker-compose.yml:2, pkg/config/app_config.go:388, pkg/commands/docker.go:439 | `{"tools": [{"name": "Docker Compose CLI for project and service views", "at": "pkg/commands/docker.go:182"}]}` |

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units | used_for | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DOCKER_HOST | Selects the managed Docker endpoint before context metadata and platform defaults. | no | no | pkg/commands/docker.go:534 | pkg/commands/docker.go:552 | github.com/jesseduffield/lazydocker | starts, debug |  |
| DOCKER_CONTEXT | Selects a named Docker context if DOCKER_HOST is unset. Unset means consult the Docker CLI configuration. | no | no | pkg/commands/docker.go:538 | pkg/commands/docker.go:540 | github.com/jesseduffield/lazydocker | starts, debug |  |
| DOCKER_CERT_PATH | Optional local certificate directory for the separately configured Docker TLS transport. | no | no | vendor/github.com/docker/docker/client/options.go:172 | vendor/github.com/docker/docker/client/options.go:173 | github.com/jesseduffield/lazydocker | starts, debug |  |
| DOCKER_TLS_VERIFY | Optional Docker SDK TLS verification setting when using certificate-based transport. | no | no | vendor/github.com/docker/docker/client/options.go:180 | vendor/github.com/docker/docker/client/options.go:169 | github.com/jesseduffield/lazydocker | starts, debug |  |
| DOCKER_API_VERSION | The test uses this to verify that the application client still negotiates the API version. The production client enables negotiation explicitly. | no | no | pkg/commands/docker_test.go:21 |  | github.com/jesseduffield/lazydocker | tests |  |
| CONFIG_DIR | Overrides the per-user configuration directory. | no | no | pkg/config/app_config.go:528 | pkg/config/app_config.go:533 | github.com/jesseduffield/lazydocker | starts, debug |  |
| DEBUG | The exact value TRUE enables debug logging. The CLI debug flag can also enable it. | no | no | pkg/config/app_config.go:516, pkg/log/log.go:16 | pkg/log/log.go:19 | github.com/jesseduffield/lazydocker | starts, debug |  |
| LOG_LEVEL | Chooses log verbosity for the development logger. Debug level is the fallback. | no | no | pkg/log/log.go:35 | pkg/log/log.go:38 | github.com/jesseduffield/lazydocker | debug |  |
| GOFLAGS | Forces vendored dependency lookup in the configured CI jobs, test wrapper and GoReleaser build. | no | no | test.sh:6, .github/workflows/ci.yml:23, .goreleaser.yml:5 |  | github.com/jesseduffield/lazydocker | tests, builds, release | `[{"where": "ci", "how": "literal", "at": ".github/workflows/ci.yml:23"}, {"where": "script", "how": "literal", "at": "test.sh:6"}]` |
| GOOS | Selects the CI binary operating system for each cross-build command. | no | no | .github/workflows/ci.yml:62, .github/workflows/ci.yml:65, .github/workflows/ci.yml:68 |  | github.com/jesseduffield/lazydocker | builds | `[{"where": "ci", "how": "literal", "at": ".github/workflows/ci.yml:62"}]` |
| GOARCH | CI cross-builds target amd64. The Dockerfile also has its own architecture argument. | no | no | .github/workflows/ci.yml:45, Dockerfile:12 | Dockerfile:6 | github.com/jesseduffield/lazydocker | builds | `[{"where": "ci", "how": "literal", "at": ".github/workflows/ci.yml:45"}, {"where": "dockerfile", "how": "literal", "at": "Dockerfile:6"}]` |
| CGO_ENABLED | The Dockerfile and GoReleaser compile the distributable binary with cgo disabled. The race-enabled test wrapper has different compiler requirements. | no | no | Dockerfile:12, .goreleaser.yml:4 |  | github.com/jesseduffield/lazydocker | builds, release | `[{"where": "dockerfile", "how": "literal", "at": "Dockerfile:12"}, {"where": "script", "how": "literal", "at": ".goreleaser.yml:4"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Docker daemon setup and user access | The terminal app targets an existing authorized daemon. The repository includes synthetic Compose services as a development fixture. |

### Of the graph

| what | why |
| --- | --- |
| No inbound application HTTP routes | The terminal program is a Docker Engine client and paints its output locally. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | Docker daemon setup and access | The application connects to an existing Docker Engine through the configured socket, context or endpoint. It does not enroll Docker users. | outside_repository |
|  | Container image packaging and tag publishing flow | The Dockerfile and GoReleaser workflow define packaging. This command inventory documents local runtime and source build/test workflows. | outside_repository |
| github.com/jesseduffield/lazydocker | Linting is a separate CI diagnostics step. | .github/workflows/ci.yml:126 invokes golangci-lint without running the Go tests. | other_kind |
| github.com/jesseduffield/lazydocker | Dedicated end-to-end TUI test launcher | The declared suite tests packages and panel models. The sample Compose project is available separately for manual viewing. | no_ui_tests |
