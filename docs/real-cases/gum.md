# Gum command dispatcher (`gum`)

Written by `python tests/references/case_pages.py` from the references in `examples/gum/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/charmbracelet/gum |
| commit | b4a8eceee6552a61d683934ff736b998e3d4c80b |
| licence | MIT |
| why | Go utility for interactive shell scripts with Kong subcommand parsing, Bubble Tea selection and input, a spinner for caller-supplied commands, and text formatting. It keeps interactive terminal output separate from values emitted for shell pipelines. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 10 |
| flows | 4 |
| flow steps | 10 |
| modules | 1 |
| entry points | 7 |
| routes joined to callers | 0 |
| external calls | 1 |
| stores | 0 |
| declared commands | 7 |
| proposed commands | 1 |
| environment variables | 3 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | what | proof | members | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gum command dispatcher | applicazione |  |  | Reads CLI arguments and dispatches subcommands with Kong. | `[{"at": "main.go:75", "has": "ctx.Run()"}]` | main.go, gum.go |  |  |  |  |
| Choice and input prompts | funzionalità |  | Gum command dispatcher | Provides interactive choice and input prompts using Bubble Tea. | `[{"at": "input/command.go:65", "has": "tea.NewProgram("}]` | choose, input |  |  |  |  |
| Shell result output | funzionalità |  | Gum command dispatcher | Reports submitted values or formatted text on stdout for shell scripts. | `[{"at": "input/command.go:79", "has": "fmt.Println(m.textinput.Value())"}]` | input/command.go, choose/command.go, format/command.go |  |  |  |  |
| Spinner execution | funzionalità |  | Gum command dispatcher | Displays progress during execution of a caller-selected program. | `[{"at": "spin/command.go:40", "has": "tea.NewProgram("}]` | spin |  |  |  |  |
| Text formatting | funzionalità |  | Gum command dispatcher | Formats Markdown, code, templates and emoji as terminal output. | `[{"at": "format/command.go:22", "has": "func (o Options) Run()"}]` | format |  |  |  |  |
| Script user | attore | external |  | Invokes commands in scripts or directly in a shell. | `[{"at": "README.md:188", "has": "gum input"}]` |  |  |  |  |  |
| Interactive terminal | dispositivo | external |  | Shows the UI, while shell stdout carries the result. | `[{"at": "input/command.go:67", "has": "tea.WithOutput(os.Stderr)"}]` |  |  |  |  |  |
| Caller-selected child command | servizio o API | external |  | Program provided explicitly by the caller to the spinner. | `[{"at": "spin/spin.go:75", "has": "exec.CommandContext"}]` |  | provider | local subprocess | child process |  |
| Github Actions | servizio o API | external |  | Runs the project build through a reusable workflow. | `[{"at": ".github/workflows/build.yml:11", "has": "uses: charmbracelet/meta/.github/workflows/build.yml"}]` |  | provider | continuous integration | repository events | github.actions |
| Build automation | altro |  |  | Delegates the build to the shared GitHub Actions workflow. | `[{"at": ".github/workflows/build.yml:11", "has": "uses: charmbracelet/meta/.github/workflows/build.yml"}]` | .github/workflows |  |  |  |  |

## 4. Flows

### Prompt for a shell value

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Script user, Gum command dispatcher, Choice and input prompts, Interactive terminal, Shell result output |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Script user | Invokes an interactive choice or input subcommand. |

**Effects**

| node | what |
| --- | --- |
| Shell result output | Emits the selected or typed value for the caller. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Script user | Gum command dispatcher | Subcommand and options | attiva | main.go:45 | kong.Parse( |
| 2 | Gum command dispatcher | Choice and input prompts | Interactive input handler | chiama | input/command.go:19 | func (o Options) Run() |
| 3 | Choice and input prompts | Interactive terminal | Prompt UI on stderr | scrive | input/command.go:67 | tea.WithOutput(os.Stderr) |
| 4 | Choice and input prompts | Shell result output | Submitted input | trasferisce | input/command.go:79 | fmt.Println(m.textinput.Value()) |

### Show progress for a command

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Script user, Spinner execution, Caller-selected child command, Interactive terminal |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Script user | Invokes gum spin with the intended command. |

**Effects**

| node | what |
| --- | --- |
| Interactive terminal | Shows progress and passes through output as configured. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Script user | Spinner execution | Spinner command | attiva | README.md:293 | gum spin --spinner dot |
| 2 | Spinner execution | Caller-selected child command | Caller-selected program and arguments | attiva | spin/spin.go:75 | exec.CommandContext |
| 3 | Spinner execution | Interactive terminal | Spinner frame stream | scrive | spin/command.go:42 | tea.WithOutput(os.Stderr) |

### Format a short Markdown document

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Script user, Text formatting, Shell result output |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Script user | Provides text as arguments or from stdin. |

**Effects**

| node | what |
| --- | --- |
| Shell result output | Receives the formatted document. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Script user | Text formatting | Formatting command and input | attiva | README.md:351 | gum format -- |
| 2 | Text formatting | Shell result output | Result on standard output | scrive | format/command.go:45 | tty.Writer() |

### Trigger the reusable build workflow

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Build automation |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | Runs the CI build workflow. |

**Effects**

| node | what |
| --- | --- |
| Build automation | Build targets are selected by the reusable workflow. |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Build automation | Calls the shared build workflow | attiva | .github/workflows/build.yml:11 | uses: charmbracelet/meta/.github/workflows/build.yml |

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
| charm.land/gum/v2 | . | go.mod |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| charm.land/gum/v2 | tui | . | go | go.mod |  | go, yaml | `[{"tool": "go", "version": "1.26.7", "declared_in": "go.mod:3"}]` | Go, Kong, Bubble Tea, Bubbles, Glamour, Lip Gloss | yes | Command-line tool of interactive prompts, pickers, spinners and text formatting for shell scripts, built on Bubble Tea and Lip Gloss. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry |
| --- | --- | --- | --- |
| Caller-selected child command | servizio o API | spin/spin.go:75 |  |
| Github Actions | servizio o API | .github/workflows/build.yml:11 | github.actions |

## 9. Entry points

### cli

| module | symbol | at |
| --- | --- | --- |
| charm.land/gum/v2 | main.go::main | main.go:32 |

### subcommand

| name | module | at |
| --- | --- | --- |
| choose | charm.land/gum/v2 | choose/command.go:23 |
| input | charm.land/gum/v2 | input/command.go:19 |
| spin | charm.land/gum/v2 | spin/command.go:17 |
| format | charm.land/gum/v2 | format/command.go:22 |
| file | charm.land/gum/v2 | file/command.go:17 |

### test

| module | symbol | at |
| --- | --- | --- |
| charm.land/gum/v2 | filter/filter_test.go::TestMatchedRanges | filter/filter_test.go:10 |

## 10. Routes and their callers

None.

## 11. Calls to external services

| kind | to | what | caller | at |
| --- | --- | --- | --- | --- |
| local subprocess | Caller-selected child command | Executes the user-selected command while the spinner runs. | spin/spin.go:75 | spin/spin.go:75 |

## 12. Stores

None.

## 13. Configuration

| what | at |
| --- | --- |
| Environment-driven input prompt settings. | input/options.go:11 |
| The container expects a prebuilt gum binary. | Dockerfile:2 |

## 14. Commands the project declares

| kind | unit | root | argv | source | grade | declared_in | has | what | in_daodan | from_docs | surface | interactive | note | runner | scope | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | charm.land/gum/v2 | . | go, install, charm.land/gum/v2@latest | project | dichiarato | README.md:140 | go install charm.land/gum/v2@latest | Installs the latest published CLI, which may differ from the pinned checkout. | not measured | yes |  |  |  |  |  |  |
| starts | charm.land/gum/v2 | . | gum, input | project | dichiarato | README.md:188 | gum input | Prompts for input and prints the submitted line. | not measured | yes | tui | yes | This documented example assumes an installed Gum binary on PATH. |  |  |  |
| starts | charm.land/gum/v2 | . | gum, choose, fix, feat, docs, style, refactor, test, chore, revert | project | dichiarato | README.md:31 | gum choose | Prompts the caller to select a commit type. | not measured | yes | tui | yes | This documented example assumes an installed Gum binary on PATH. |  |  |  |
| starts | charm.land/gum/v2 | . | gum, spin, --spinner, dot, --title, Buying Bubble Gum..., --, sleep, 5 | project | dichiarato | README.md:293 | gum spin --spinner dot | Shows a spinner while the documented sleep example runs. | not measured | yes | tui | yes | This documented example assumes an installed Gum binary on PATH. |  |  |  |
| starts | charm.land/gum/v2 | . | gum, format, --, # Gum Formats, - Markdown, - Code, - Template, - Emoji | project | dichiarato | README.md:351 | gum format -- | Formats the supplied short Markdown document. | not measured | yes |  |  | This documented example assumes an installed Gum binary on PATH. |  |  |  |
| tests | charm.land/gum/v2 | . | go, test, ./... | convention | dichiarato | go.mod:1 | module charm.land/gum/v2 | Runs the Go unit tests of the module (the filter package). | not measured |  |  |  |  | go test | unit | filter/filter_test.go:10 |
| builds | charm.land/gum/v2 | . | go, build, ./... | convention | dichiarato | go.mod:1 | module charm.land/gum/v2 | Compiles every package of the module, including the gum binary. | not measured |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | rests_on | in_daodan | surface | interactive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | charm.land/gum/v2 | . | go, run, ., input | proposal | proposto | Runs the pinned input command directly. | Uses the conventional Go tool invocation for the pinned main module and its checked-in source. | main.go:32, input/command.go:19, README.md:188 | not measured | tui | yes |

## 16. Environment variables and credentials

| name | what | secret | required | read_in | default_in | units |
| --- | --- | --- | --- | --- | --- | --- |
| GUM_INPUT_PLACEHOLDER | Sets the input placeholder. | no | no | input/options.go:11 | input/options.go:11 | charm.land/gum/v2 |
| GUM_INPUT_PROMPT | Sets the text displayed before the input. | no | no | input/options.go:12 | input/options.go:12 | charm.land/gum/v2 |
| GUM_INPUT_WIDTH | Sets the input width, with zero using terminal width. | no | no | input/options.go:19 | input/options.go:19 | charm.land/gum/v2 |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The map focuses on representative input, selection, formatting and spinner commands. | Other handler packages are listed as subcommands in gum.go. |

### Of the graph

| what | why |
| --- | --- |
| No HTTP service or persistent data store | Terminal tools use arguments, stdin, environment, filesystem views and result streams. |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| charm.land/gum/v2 | CI delegates build and release commands. | The pinned workflow references charmbracelet/meta rather than declaring the shared build script locally. | outside_repository |
| charm.land/gum/v2 | No debugger workflow is declared. | The Go module exposes an ordinary main package. | no_debug |
| charm.land/gum/v2 | No application login. | Subcommands prompt for caller data locally in a shell. | no_login |
