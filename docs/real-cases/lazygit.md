# Lazygit (`lazygit`)

Written by `python tests/references/case_pages.py` from the references in `examples/lazygit/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/jesseduffield/lazygit |
| commit | 509975043a0ac3965d1e72235a569063033e5703 |
| licence | MIT |
| why | Terminal Git client in one Go module with an interactive staging workflow, local Git subprocesses, a headless integration suite and a test browser. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 10 |
| flows | 2 |
| flow steps | 6 |
| modules | 1 |
| entry points | 3 |
| routes joined to callers | 0 |
| external calls | 1 |
| stores | 0 |
| declared commands | 14 |
| proposed commands | 0 |
| environment variables | 1 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | members | proof | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Lazygit | altro |  |  | Terminal UI for Git commands, integration harness, and CI checks. | . | `[{"at": "main.go:23", "has": "app.Start(ldFlagsBuildInfo, nil)"}]` |  |  |  |  |
| Repository user | attore | external |  | Starts a terminal session for a local repository. |  | `[{"at": "README.md:535", "has": "go run main.go"}]` |  |  |  |  |
| LazyGit launcher | applicazione |  | Lazygit | Starts LazyGit and dispatches to the interactive application. | main.go, pkg/app | `[{"at": "main.go:23", "has": "app.Start(ldFlagsBuildInfo, nil)"}]` |  |  |  |  |
| Terminal Git interface | funzionalità |  | LazyGit launcher | Renders the repository and handles interactive file selection. | pkg/gui | `[{"at": "pkg/app/app.go:134", "has": "gui.NewGui("}]` |  |  |  |  |
| Working tree staging | funzionalità |  | LazyGit launcher | Builds and runs Git staging commands. | pkg/commands/git_commands/working_tree.go | `[{"at": "pkg/commands/git_commands/working_tree.go:46", "has": "NewGitCmd(\"add\")"}]` |  |  |  |  |
| Git CLI | servizio o API | external |  | Executes Git operations in a local repository. |  | `[{"at": "pkg/commands/oscommands/cmd_obj_builder.go:48", "has": "exec.Command(args[0], args[1:]...)"}]` | provider | local version control CLI | child process |  |
| Local Git index | filesystem | external |  | Holds staged changes in the current repository index. |  | `[{"at": "pkg/commands/git_commands/working_tree.go:46", "has": "NewGitCmd(\"add\")"}]` |  |  |  |  |
| Integration harness | altro |  | Lazygit | Runs integration scenarios against temporary Git repositories. | cmd/integration_test, pkg/integration | `[{"at": "pkg/integration/clients/go_test.go:25", "has": "func TestIntegration("}]` |  |  |  |  |
| Github Actions | servizio o API | external |  | Runs checks declared in the repository CI workflow. |  | `[{"at": ".github/workflows/ci.yml:38", "has": "go test ./... -short"}]` | provider | continuous integration | repository events | github.actions |
| Repository checks | altro |  | Lazygit | Declares unit tests, integration jobs and cross-compilation checks. | .github/workflows/ci.yml | `[{"at": ".github/workflows/ci.yml:38", "has": "go test ./... -short"}]` |  |  |  |  |

## 4. Flows

### Stage a selected file

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Repository user, LazyGit launcher, Terminal Git interface, Working tree staging, Git CLI, Local Git index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Repository user | Opens LazyGit from source in a terminal. |

**Effects**

| node | what |
| --- | --- |
| Local Git index | The selected change is staged for a later commit. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Repository user | LazyGit launcher | Interactive invocation | attiva | README.md:535 | go run main.go |
| 2 | LazyGit launcher | Terminal Git interface | Initialize terminal UI | chiama | pkg/app/app.go:134 | gui.NewGui( |
| 3 | Terminal Git interface | Working tree staging | Selected file path | chiama | pkg/gui/controllers/files_controller.go:976 | WorkingTree.StageFile(path) |
| 4 | Working tree staging | Git CLI | git add arguments | attiva | pkg/commands/git_commands/working_tree.go:46 | NewGitCmd("add") |
| 5 | Git CLI | Local Git index | Selected contents staged in the index | scrive | pkg/commands/git_commands/working_tree.go:46 | NewGitCmd("add") |

### Run repository checks

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Github Actions, Repository checks |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Github Actions | A repository event starts the workflow. |

**Effects**

| node | what |
| --- | --- |
| Repository checks | Runs the short Go test suite. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Repository checks | Run short Go suite | attiva | .github/workflows/ci.yml:38 | go test ./... -short |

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
| github.com/jesseduffield/lazygit | . | go.mod |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/jesseduffield/lazygit | module | app | tui | yes | . | go | go.mod |  | go, yaml | `[{"tool": "go", "version": "1.26.0", "declared_in": "go.mod:3"}, {"tool": "go", "version": "1.26.x", "declared_in": ".github/workflows/ci.yml:4"}]` | Go, tcell, Git, just | Terminal user interface for Git, which runs local git commands for staging, committing, branching and rebasing. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry |
| --- | --- | --- | --- |
| Git CLI | servizio o API | pkg/app/entry_point.go:337 |  |
| Github Actions | servizio o API | .github/workflows/ci.yml:38 | github.actions |

## 9. Entry points

### cli

| module | symbol | at |
| --- | --- | --- |
| github.com/jesseduffield/lazygit | main.go::main | main.go:15 |

### test

| module | symbol | at |
| --- | --- | --- |
| github.com/jesseduffield/lazygit | pkg/integration/clients/go_test.go::TestIntegration | pkg/integration/clients/go_test.go:25 |
| github.com/jesseduffield/lazygit | cmd/integration_test/main.go::main | cmd/integration_test/main.go:52 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | what | caller | at |
| --- | --- | --- | --- | --- |
| local subprocess | Git CLI | Dispatches built Git commands such as git add for staging. | pkg/commands/git_commands/working_tree.go:46 | pkg/commands/oscommands/cmd_obj_builder.go:48 |

## 12. Stores

None.

## 13. Configuration

| what | at |
| --- | --- |
| CONFIG_DIR optionally overrides the configuration directory. | pkg/config/app_config.go:791 |
| Go module uses go.sum checksums for dependency verification. | go.mod:1 |
| Go debugger launch with a dedicated configuration file. | .vscode/launch.json:5 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | surface | interactive | note | scope | runner |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | github.com/jesseduffield/lazygit | . | go, install, github.com/jesseduffield/lazygit@latest | project | dichiarato | README.md:500 | go install github.com/jesseduffield/lazygit@latest | Installs the latest published CLI. | not measured | yes |  |  |  |  |  |
| prepares | github.com/jesseduffield/lazygit | . | go, install | project | dichiarato | README.md:532 | go install | Installs the CLI from the pinned source checkout. | not measured | yes |  |  |  |  |  |
| starts | github.com/jesseduffield/lazygit | . | go, run, main.go | project | dichiarato | README.md:535 | go run main.go | Compiles and starts the pinned application. | not measured | yes | tui | yes | Requires Git on PATH, a terminal and a local Git repository for normal use. |  |  |
| builds | github.com/jesseduffield/lazygit | . | go, build, -gcflags=all=-N -l | project | dichiarato | Makefile:6 | go build -gcflags='all=-N -l' | Builds the TUI binary with compiler optimizations disabled. | not measured |  |  |  |  |  |  |
| starts | github.com/jesseduffield/lazygit | . | just, run | project | dichiarato | justfile:11 | run: build | Builds the binary and starts it in the current terminal. | not measured |  | tui | yes | Requires just, Go and Git. |  |  |
| debug | github.com/jesseduffield/lazygit | . | go, run, main.go, -debug | project | dichiarato | Makefile:19 | go run main.go -debug | Starts the application with debug logging. | not measured |  | tui | yes | Requires Git on PATH and a terminal. |  |  |
| debug | github.com/jesseduffield/lazygit | . | go, run, main.go, --logs | project | dichiarato | Makefile:23 | go run main.go --logs | Tails application logs in a separate terminal. | not measured |  |  |  | Run alongside the debug process to watch its log output. |  |  |
| tests | github.com/jesseduffield/lazygit | . | go, test, ./..., -short | ci | dichiarato | .github/workflows/ci.yml:38 | go test ./... -short | Runs the short Go test suite. | not measured |  |  |  |  | unit | go test |
| tests | github.com/jesseduffield/lazygit | . | just, test | project | dichiarato | justfile:26 | test: unit-test e2e | Runs unit and integration tests on Unix. On Windows the recipe runs unit tests. | not measured |  |  |  | Requires just, Go and Git. Integration tests are supported on Unix. | integration | go test |
| tests | github.com/jesseduffield/lazygit | . | just, e2e | project | dichiarato | pkg/integration/README.md:8 | just e2e | Runs the headless Git integration suite. | not measured | yes |  |  | Requires just, Go, Git and a Unix environment. | integration | go test |
| tests | github.com/jesseduffield/lazygit | . | just, e2e-tui | project | dichiarato | pkg/integration/README.md:14 | just e2e-tui | Opens the integration test browser. | not measured | yes | tui | yes | Requires just, Go, Git, a Unix environment and a terminal. | ui | LazyGit integration test browser |
| builds | github.com/jesseduffield/lazygit | . | go, build | ci | dichiarato | .github/workflows/ci.yml:127 | GOOS=linux go build | Cross-compiles the LazyGit TUI for linux. | not measured |  |  |  | The CI shell sets GOOS=linux for this invocation. |  |  |
| builds | github.com/jesseduffield/lazygit | . | go, build | ci | dichiarato | .github/workflows/ci.yml:130 | GOOS=windows go build | Cross-compiles the LazyGit TUI for windows. | not measured |  |  |  | The CI shell sets GOOS=windows for this invocation. |  |  |
| builds | github.com/jesseduffield/lazygit | . | go, build | ci | dichiarato | .github/workflows/ci.yml:133 | GOOS=darwin go build | Cross-compiles the LazyGit TUI for darwin. | not measured |  |  |  | The CI shell sets GOOS=darwin for this invocation. |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | required | read_in | units | default_in |
| --- | --- | --- | --- | --- | --- | --- |
| CONFIG_DIR | Overrides the user configuration directory. | no | no | pkg/config/app_config.go:791 | github.com/jesseduffield/lazygit |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Representative local Git staging flow | Other actions, integrations and platform packaging are outside this map. |

### Of the graph

| what | why |
| --- | --- |
| Representative local Git staging flow | Other actions, integrations and platform packaging are outside this map. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| github.com/jesseduffield/lazygit | Opening a local repository has no application login. | A terminal session operates on a local Git checkout. | no_login |
| github.com/jesseduffield/lazygit | The repository also declares Go debugger launch and attach profiles for VS Code. | VS Code invokes the Go extension from .vscode/launch.json. The launch profiles are editor configurations. | other_kind |
| github.com/jesseduffield/lazygit | GitHub Actions also compiles integration runner and injector helpers. | They are test harness executables rather than application surfaces. See .github/workflows/ci.yml:136 and .github/workflows/ci.yml:139. | other_kind |
