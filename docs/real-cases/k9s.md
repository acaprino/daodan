# K9s (`k9s`)

Written by `python tests/references/case_pages.py` from the references in `examples/k9s/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/derailed/k9s |
| commit | a54dd89573168e82e0746048ffbce06221941f49 |
| licence | Apache-2.0 |
| why | Go terminal interface for viewing Kubernetes resources, with an informer-backed table, context-aware settings and separate native, CI and release build paths. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 16 |
| flows | 5 |
| flow steps | 23 |
| modules | 1 |
| entry points | 5 |
| routes joined to callers | 0 |
| external calls | 3 |
| stores | 2 |
| declared commands | 10 |
| proposed commands | 2 |
| environment variables | 7 |
| of which secret | 1 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| K9s | applicazione |  |  | Go terminal application for viewing Kubernetes clusters. | `[{"at": "cmd/root.go:32", "has": "K9s is a CLI to view and manage your Kubernetes clusters."}]` | . |  |  |  |  |
| Terminal operator | attore | external |  | Terminal user opens a K9s session against an authorized Kubernetes context. | `[{"at": "cmd/root.go:269", "has": "\"readonly\""}]` |  |  |  |  |  |
| Cobra startup | funzionalità |  | K9s | Root command reads options, initializes the app paths and connection, and starts the terminal session. | `[{"at": "cmd/root.go:46", "has": "RunE:  run"}]` | main.go, cmd |  |  |  |  |
| Terminal display | dispositivo | external |  | Interactive tview display and event loop. | `[{"at": "internal/ui/app.go:36", "has": "tview.NewApplication()"}]` |  |  |  |  |  |
| Settings loader | funzionalità |  | K9s | Loads global and per-context view settings and validates the main config YAML against the embedded schema. | `[{"at": "internal/config/config.go:282", "has": "data.JSONValidator.Validate(json.K9sSchema, bb)"}]` | internal/config |  |  |  |  |
| Local K9s configuration | filesystem |  | K9s | Persistent K9s global and per-context YAML settings, independent from Kubernetes credentials. | `[{"at": "internal/config/config.go:324", "has": "data.SaveYAML(path, c)"}]` | internal/config/data |  |  |  |  |
| User-provided Kubernetes configuration | filesystem | external |  | User-provided Kubernetes connection and identity configuration selected using client-go loader flags. | `[{"at": "internal/client/config.go:100", "has": "c.flags.ToRawKubeConfigLoader()"}]` |  |  |  |  |  |
| Context selection | funzionalità |  | K9s | Switches to an existing context, restores its namespace and view settings, and initializes resource watching for the active context. | `[{"at": "internal/view/app.go:469", "has": "a.Config.ActivateContext(contextName)"}]` | internal/view/context.go, internal/view/app.go |  |  |  |  |
| Kubernetes client | funzionalità |  | K9s | Constructs typed and dynamic clients and a cached discovery client using the active Kubernetes configuration. | `[{"at": "internal/client/client.go:530", "has": "dynamic.NewForConfig(cfg)"}]` | internal/client |  |  |  |  |
| Kubernetes API server | servizio o API | external |  | External Kubernetes API supplies discovery metadata and current resource objects. | `[{"at": "internal/client/client.go:630", "has": "dial.Discovery().ServerGroups()"}]` |  | piattaforma di integrazione | Discover, list and watch resources for the active authorized context | Kubernetes API through client-go |  |
| Resource informer cache | funzionalità |  | K9s | Namespace-scoped client-go dynamic shared informers populate the local resource cache. | `[{"at": "internal/watch/factory.go:299", "has": "di.NewFilteredDynamicSharedInformerFactory("}]` | internal/watch/factory.go |  |  |  |  |
| Resource table | schermata |  | K9s | Displays namespace-filtered resource tables refreshed by the model. Read-only mode still provides resource descriptions. | `[{"at": "internal/view/browser.go:99", "has": "b.SetReadOnly(b.app.Config.IsReadOnly())"}]` | internal/view/browser.go, internal/model/table.go, internal/dao/resource.go, internal/ui/table.go |  |  |  |  |
| Resource renderers | funzionalità |  | K9s | Converts runtime objects into rows using the renderer corresponding to the resource metadata. | `[{"at": "internal/model/table.go:290", "has": "t.data.Render(ctx, meta.Renderer, oo)"}]` | internal/render |  |  |  |  |
| Build and release recipes | funzionalità |  | K9s | Makefile builds the local binary. Dockerfile builds the container image, and GoReleaser configures release archives. | `[{"at": "Makefile:38", "has": "-o ${OUTPUT_BIN} main.go"}]` | Makefile, Dockerfile, .goreleaser.yml |  |  |  |  |
| Go test suite | funzionalità |  | K9s | Go tests use fake clients, an in-process HTTP server and a generated temporary kubeconfig to cover client and context behavior. | `[{"at": "internal/client/switch_context_test.go:100", "has": "writeSwitchTestKubeconfig(t, srv.URL, srv.URL)"}]` | internal/client/switch_context_test.go, internal/watch/factory_test.go, cmd/root_test.go |  |  |  |  |
| Github Actions | servizio o API | external |  | Runs the pinned Go toolchain and Make test target on the Ubuntu GitHub-hosted runner. | `[{"at": ".github/workflows/test.yml:31", "has": "run: make test"}]` |  | provider | CI testing and linting | GitHub Actions workflow | github.actions |

## 4. Flows

### Initialize a terminal session

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Terminal operator, Cobra startup, Settings loader, Local K9s configuration, Kubernetes client, Terminal display |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal operator | Open K9s in an interactive terminal. |

**Effects**

| node | what |
| --- | --- |
| Terminal display | Shows the selected resource view or the context view when no valid connection is present. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal operator | Cobra startup | Run the root command | attiva | main.go:45 | cmd.Execute() |
| 2 | Cobra startup | Settings loader | Load K9s settings | chiama | cmd/root.go:153 | k9sCfg.Load(config.AppConfigFile, false) |
| 3 | Local K9s configuration | Settings loader | Read the configured YAML file | legge | internal/config/config.go:277 | os.ReadFile(path) |
| 4 | Cobra startup | Kubernetes client | Initialize the Kubernetes connection | chiama | cmd/root.go:147 | client.InitConnection(k8sCfg, slog.Default()) |
| 5 | Cobra startup | Terminal display | Enter the app event loop | attiva | internal/view/app.go:569 | a.Application.Run() |

### Resolve the Kubernetes context and reload settings

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, dati |
| nodes | Terminal operator, Context selection, Settings loader, Kubernetes client, User-provided Kubernetes configuration, Resource informer cache, Local K9s configuration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Terminal operator | Choose an existing active context in the terminal. |

**Effects**

| node | what |
| --- | --- |
| Resource informer cache | Subsequent resource requests use the active context and namespace. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal operator | Context selection | Select an existing Kubernetes context | attiva | internal/view/context.go:146 | func useContext(app *App, name string) |
| 2 | Context selection | Settings loader | Activate selected context | chiama | internal/view/app.go:469 | a.Config.ActivateContext(contextName) |
| 3 | Context selection | Kubernetes client | Refresh connection state for the selected context | attiva | internal/client/client.go:572 | a.config.SwitchContext(name) |
| 4 | User-provided Kubernetes configuration | Kubernetes client | Resolve Kubernetes REST configuration and identity via the kubeconfig loader | legge | internal/client/config.go:100 | c.flags.ToRawKubeConfigLoader() |
| 5 | Context selection | Resource informer cache | Initialize the resource factory for the active namespace | attiva | internal/view/app.go:503 | a.initFactory(ns) |
| 6 | Context selection | Local K9s configuration | Save K9s context settings locally | scrive | internal/view/app.go:491 | a.Config.Save(true) |

### List and refresh visible resources

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale, tecnico |
| nodes | Kubernetes client, Kubernetes API server, Resource table, Resource informer cache, Resource renderers, Terminal display |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Resource table | Refresh the active resource table. |

**Effects**

| node | what |
| --- | --- |
| Terminal display | Displays current resource rows for the selected context and namespace. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Kubernetes client | Kubernetes API server | Read available Kubernetes API groups | chiama | internal/client/client.go:630 | dial.Discovery().ServerGroups() |
| 2 | Resource table | Resource informer cache | Read the selected resource type and namespace | chiama | internal/dao/resource.go:36 | r.getFactory().List(r.gvr, ns, false, lsel) |
| 3 | Resource informer cache | Kubernetes API server | Start the resource informer against the Kubernetes API | usa | internal/watch/factory.go:299 | di.NewFilteredDynamicSharedInformerFactory( |
| 4 | Kubernetes API server | Resource informer cache | Resource snapshots and changes fill the informer cache | trasferisce | internal/watch/factory.go:280 | fact.Start(f.stopChan) |
| 5 | Resource informer cache | Resource table | Provide the latest cached objects | trasferisce | internal/watch/factory.go:90 | inf.Lister().ByNamespace(ns).List(lbls) |
| 6 | Resource table | Resource renderers | Generate table data from updated objects | chiama | internal/model/table.go:290 | t.data.Render(ctx, meta.Renderer, oo) |
| 7 | Resource table | Terminal display | Queue and display the updated table | scrive | internal/view/browser.go:241 | b.app.QueueUpdateDraw( |

### Compile or prepare release artifacts

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Terminal operator, Build and release recipes, K9s |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Terminal operator | Invoke the Make build target or configure a release build. |

**Effects**

| node | what |
| --- | --- |
| K9s | Produces the local executable or the separately configured release artifacts. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Terminal operator | Build and release recipes | Invoke the local binary build | attiva | Makefile:35 | build: |
| 2 | Build and release recipes | K9s | Emit the compiled command and embed build metadata | scrive | Makefile:38 | -o ${OUTPUT_BIN} main.go |

### Run CI and synthetic client tests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Go test suite, Kubernetes client, Resource informer cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | A configured push, pull request or manual workflow run starts tests. |

**Effects**

| node | what |
| --- | --- |
| Go test suite | Go reports test results for client and resource behavior using synthetic fixtures. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Go test suite | Invoke the Go test suite through Make | attiva | Makefile:25 | go test ./... |
| 2 | Go test suite | Kubernetes client | Exercise client context switching against the synthetic configuration | usa | internal/client/switch_context_test.go:116 | func TestSwitchContextSuccess( |
| 3 | Go test suite | Resource informer cache | Check resource lookup with an intentionally cold informer cache | usa | internal/watch/factory_test.go:29 | func TestFactoryGetColdCache( |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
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
| github.com/derailed/k9s | tui | . | go | go.mod | go.sum | go | go, cobra, tview, tcell, kubernetes, client-go, make | yes | K9s, a terminal interface in Go (tview and tcell) to navigate, observe and manage the resources of Kubernetes clusters. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | used_by | registry |
| --- | --- | --- | --- |
| Kubernetes API server | servizio o API | internal/client/client.go:530, internal/client/client.go:630, internal/watch/factory.go:299 |  |
| Github Actions | servizio o API | .github/workflows/test.yml:1, .github/workflows/lint.yml:1 | github.actions |

## 9. Entry points

### main

| name | module | at | symbol |
| --- | --- | --- | --- |
| K9s binary | github.com/derailed/k9s | main.go:44 | main.go::main |
| Cobra terminal launch | github.com/derailed/k9s | cmd/root.go:83 | cmd/root.go::run |

### test

| module | at |
| --- | --- |
| github.com/derailed/k9s | cmd/root_test.go:13 |
| github.com/derailed/k9s | internal/client/switch_context_test.go:116 |
| github.com/derailed/k9s | internal/watch/factory_test.go:29 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | caller | operation |
| --- | --- | --- | --- |
| Kubernetes discovery | Kubernetes API server | internal/client/client.go:630 | List server API groups |
| client-go informer | Kubernetes API server | internal/watch/factory.go:299 | List and watch namespaced resources through the dynamic informer |
| client-go dynamic client | Kubernetes API server | internal/dao/generic.go:60 | List a collection in a selected namespace |

## 12. Stores

| store | kind | declared_in | reads | writes |
| --- | --- | --- | --- | --- |
| Local K9s configuration | YAML files | internal/config/files.go:174 | cmd/root.go:153, internal/config/data/dir.go:85 | internal/config/config.go:324, internal/config/data/dir.go:78 |
| Resource informer cache | client-go informer cache | internal/watch/factory.go:299 | internal/watch/factory.go:88, internal/watch/factory.go:90 |  |

## 13. Configuration

| name | at |
| --- | --- |
| Kubeconfig path flag | cmd/root.go:293 |
| Read-only interface mode | cmd/root.go:269 |
| K9s configuration directory override | internal/config/files.go:125 |
| Discovery cache directory override | internal/client/client.go:503 |
| Local build defaults | Makefile:4 |
| Release preparation hooks | .goreleaser.yml:5 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | in_daodan | also_in | needs | before | runner | surface | from_docs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | github.com/derailed/k9s |  | . | go, mod, download | project | dichiarato | .goreleaser.yml:7 | go mod download | Download Go dependencies as configured in the release hooks and Docker builder. | not measured | Dockerfile:12 | `{"tools": [{"name": "Go 1.26.10 or compatible toolchain", "at": "go.mod:3"}]}` |  |  |  |  |
| prepares | github.com/derailed/k9s |  | . | go, generate, ./... | project | dichiarato | .goreleaser.yml:8 | go generate ./... | Run the generation hook declared for the release pipeline. | not measured |  | `{"tools": [{"name": "Go 1.26.10 or compatible toolchain", "at": "go.mod:3"}]}` | `[{"argv": ["go", "mod", "download"], "root": ".", "declared_in": ".goreleaser.yml:7"}]` |  |  |  |
| tests | github.com/derailed/k9s |  | . | make, test | ci | dichiarato | .github/workflows/test.yml:31 | run: make test | Clear the Go test cache and run all packages using the Go test runner. Representative context and cache tests use synthetic fixtures. | not measured | Makefile:25 | `{"tools": [{"name": "Go 1.26.10 or compatible toolchain", "at": "go.mod:3"}, {"name": "Make and POSIX-compatible recipe shell", "at": "Makefile:25"}]}` | `[{"argv": ["go", "env", "-w", "CGO_ENABLED=0"], "root": ".", "declared_in": ".github/workflows/test.yml:28"}]` | Go testing (go test ./...) |  |  |
| tests | github.com/derailed/k9s |  | . | go, test, ./... | project | dichiarato | Makefile:25 | go test ./... | Run all Go package tests without the Make target’s separate cache-clear step. | not measured |  | `{"tools": [{"name": "Go 1.26.10 or compatible toolchain", "at": "go.mod:3"}]}` |  | Go testing |  |  |
| tests | github.com/derailed/k9s |  | . | make, cover | project | dichiarato | Makefile:31 | cover: | Run the Go test suite with coverage and render the HTML report from cov.out. | not measured |  | `{"tools": [{"name": "Go 1.26.10 or compatible toolchain", "at": "go.mod:3"}, {"name": "Make and POSIX-compatible recipe shell", "at": "Makefile:25"}]}` |  | Go testing and go tool cover |  |  |
| builds | github.com/derailed/k9s |  | . | make, build | project | dichiarato | Makefile:38 | -o ${OUTPUT_BIN} main.go | Build execs/k9s by default, using netgo and embedded version, commit and date. | not measured | Dockerfile:17 | `{"tools": [{"name": "Go 1.26.10 or compatible toolchain", "at": "go.mod:3"}, {"name": "Make and POSIX-compatible recipe shell", "at": "Makefile:25"}, {"name": "Git for the default build commit value", "at": "Makefile:8"}, {"name": "Date utility for default build timestamp", "at": "Makefile:19"}]}` |  |  |  |  |
| builds | github.com/derailed/k9s |  | . | make, imgx | project | dichiarato | Makefile:44 | docker buildx build --platform | Request a Buildx image build through the declared Make target and load the result into the local image store. | not measured |  | `{"tools": [{"name": "Make and POSIX-compatible recipe shell", "at": "Makefile:25"}, {"name": "Docker Buildx with a builder and image store supporting the selected platforms and --load", "at": "Makefile:44"}]}` |  |  |  |  |
| starts | github.com/derailed/k9s | Terminal display | . | k9s | convention | dichiarato | internal/config/files.go:27 | AppName = "k9s" | Open the installed terminal application. The active authorized Kubernetes context determines which resource views can load. | not measured | main.go:44, Dockerfile:35 | `{"devices": [{"name": "Interactive terminal", "at": "internal/ui/app.go:36"}], "services": [{"name": "Reachable authorized Kubernetes API for a live resource view", "at": "cmd/root.go:147"}], "files": [{"name": "Existing kubeconfig or equivalent configured client-go context for a live resource view", "at": "internal/client/config.go:100"}]}` |  |  | tui |  |
| debug | github.com/derailed/k9s |  | . | k9s, info | project | dichiarato | cmd/info.go:21 | Use:   "info" | Print K9s file and configuration locations using its diagnostic subcommand. | not measured |  |  |  |  |  |  |
| starts | github.com/derailed/k9s | Terminal display | . | k9s, --readonly | project | dichiarato | README.md:317 | k9s --readonly | Opens the installed terminal application with cluster modification controls disabled. | not measured |  | `{"devices": [{"name": "Interactive terminal", "at": "internal/ui/app.go:36"}], "services": [{"name": "Reachable authorized Kubernetes API for a live resource view", "at": "cmd/root.go:147"}], "files": [{"name": "Existing kubeconfig or equivalent configured client-go context for a live resource view", "at": "internal/client/config.go:100"}]}` |  |  | tui | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | in_daodan | rests_on | before | needs | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | github.com/derailed/k9s | Terminal display | . | ./execs/k9s, --readonly | proposal | proposto | Start the binary produced by Make in the declared read-only interface mode. | Combine the default native build output with the read-only CLI flag for a local verification launch. | not measured | cmd/root.go:269, Makefile:4, Makefile:38 | `[{"argv": ["make", "build"], "root": ".", "declared_in": "Makefile:35"}]` | `{"devices": [{"name": "Interactive terminal", "at": "internal/ui/app.go:36"}], "services": [{"name": "Reachable authorized Kubernetes API for a live resource view", "at": "cmd/root.go:147"}], "files": [{"name": "Existing kubeconfig or equivalent configured client-go context for a live resource view", "at": "internal/client/config.go:100"}]}` | tui |
| debug | github.com/derailed/k9s | Terminal display | . | k9s, --readonly, --logLevel, debug | proposal | proposto | Start the installed terminal application with debug detail written to the selected K9s log file. | Cobra exposes both read-only mode and debug logging, which can be combined to inspect startup and refresh behavior. | not measured | cmd/root.go:215, cmd/root.go:217, cmd/root.go:221, cmd/root.go:269 |  | `{"devices": [{"name": "Interactive terminal", "at": "internal/ui/app.go:36"}], "services": [{"name": "Reachable authorized Kubernetes API for a live resource view", "at": "cmd/root.go:147"}], "files": [{"name": "Existing kubeconfig or equivalent configured client-go context for a live resource view", "at": "internal/client/config.go:100"}]}` | tui |

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units | used_for | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| K9S_CONFIG_DIR | Overrides the local K9s settings directory. | no | no | internal/config/files.go:125 | internal/config/files.go:169 | github.com/derailed/k9s | starts, debug |  |
| K9S_LOGS_DIR | Overrides the directory containing the K9s log. | no | no | internal/config/files.go:93 | internal/config/files.go:92 | github.com/derailed/k9s | starts, debug |  |
| K9S_SKIN | Selects a named skin if the corresponding local skin file exists. | no | no | internal/ui/config.go:254 |  | github.com/derailed/k9s | starts |  |
| KUBECACHEDIR | Overrides the Kubernetes discovery and HTTP cache base path. | no | no | internal/client/client.go:503 | internal/client/client.go:505 | github.com/derailed/k9s | starts |  |
| KUBECONFIG | Kubernetes configuration path from the environment, with the explicit CLI path taking precedence where K9s reads it. | no | no | internal/view/helpers.go:98, internal/client/config.go:100 |  | github.com/derailed/k9s | starts |  |
| CGO_ENABLED | Native builds default to zero in Make. The test job and release config also set it to zero. | no | no | Makefile:36 | Makefile:7 | github.com/derailed/k9s | builds, tests, release | `[{"where": "ci", "how": "literal", "at": ".github/workflows/test.yml:28"}, {"where": "script", "how": "literal", "at": ".goreleaser.yml:14"}]` |
| GITHUB_TOKEN | The CI workflow forwards its GitHub Actions token reference. No local test token requirement is declared. | yes | no | .github/workflows/test.yml:33, .github/workflows/lint.yml:23 |  | github.com/derailed/k9s | tests | `[{"where": "ci", "how": "secret", "at": ".github/workflows/test.yml:33"}, {"where": "ci", "how": "secret", "at": ".github/workflows/lint.yml:23"}]` |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Live Kubernetes cluster provisioning and account enrollment | K9s uses a preconfigured context. Repository tests cover selected cluster behavior with synthetic fixtures. |

### Of the graph

| what | why |
| --- | --- |
| No inbound application HTTP routes | The terminal program calls the external Kubernetes API, and selects views through local terminal actions. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | Kubernetes account and live cluster setup | Kubernetes identity and permissions come from the externally supplied context. The source fixture constructs a synthetic local configuration for tests. | outside_repository |
|  | One default multi-platform Docker build working with every local image store | The imgx target passes both BUILD_PLATFORMS and --load. The selected builder and image store determine which results can be loaded. | not_established |
|  | Cross-platform release invocation | GoReleaser config declares preparation and target platforms. These references record the configured build inputs and the Make-based local command. | other_kind |
| github.com/derailed/k9s | The Make lint target runs static diagnostics. | Makefile:29 invokes golangci-lint separately from executable tests. | other_kind |
