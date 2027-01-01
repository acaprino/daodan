# Getting started

[← Safety model](safety-model.md) · [First map 3 of 3](../README.md#make-your-own-map) · [The map model →](../concepts/map-model.md)

For a first map, choose one project and one question, such as “Which function handles this request?”
To explore without starting anything, [open a saved map](../../README.md#quick-start).
A new analysis can run tests and apps by default. Review the [execution settings](safety-model.md#what-runs-by-default)
before starting. Daodan's own model engines are optional.

1. Check the [requirements](#requirements) and [what runs on your platform](#platforms).
2. For a public GitHub repository, use the [Windows window](#windows-window) or the
   [Python package](#python-package) and [open the App](#in-the-app). For a local folder, use the Python
   package with [Claude Code](#claude-code-plugins) or the [command line](#from-the-command-line).
3. Already have a map? Pick a route and [follow its first link](../concepts/flows-and-links.md).

## Requirements

| For | You need |
|---|---|
| The Windows window | Windows x64, WSL 2 (see [Platforms](#platforms)) and Git on the `PATH`. The zip carries its own Python. |
| The Python package, on any system | Python 3.12 or later and [uv](https://docs.astral.sh/uv/); for the App, Git on the `PATH` |
| Every surface | Internet access on first use: Daodan downloads its own pinned tools into its shared folder (Node, the Kiri container engine, the analyzers), each checked by SHA-256. Stack Analyzer comes inside Daodan's package and is unpacked there, checked the same way. The first analysis takes longer for this. |
| Call resolution (step 5) | Free memory for each language's indexer, from 1.5 GiB for stylesheets to 8 GiB for Rust. An indexer without enough free memory does not start, and the step records a gap with the remedy. |

The App clones with Git. For a local folder, Daodan asks Git, where it is installed, what the project ignores, with
the repository's hooks turned off.

## Platforms

Steps 1–3 and 8 read files on the host and run everywhere. The container side of steps 4–7 (build tools, route
scanners, indexers, tests and the app) needs Daodan's own container engine, Kiri
([ADR](../adr/2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)). Daodan never uses your Docker or
Podman.

| Platform | Container |
|---|---|
| Windows x64 | Yes, in a WSL 2 distribution of Daodan's own, `daodan-kiri`, which Daodan installs on first use. Enable WSL 2 once, as administrator: `wsl --install --no-distribution`, then restart Windows. The engine needs at least 1 GiB free on the drive of the shared folder. |
| Linux, with Daodan running as root | Yes, in namespaces of Daodan's own, if the kernel and system meet [these conditions](../architecture/services/container-and-egress.md#platforms-without-a-container). Run Daodan from a root shell, not with `sudo -E`: a user's `XDG_CACHE_HOME` kept by `sudo -E` makes the engine's folder fail the ownership check. |
| Linux, not as root | No |
| macOS | No |

Where there is no container, each container step ends in a gap that states the cause and the remedy, and the rest of
the analysis still runs. On Linux, "running as root" applies to the process that starts the analysis: the App, the MCP
server or `daodan snapshot write`.

## Install

### Windows window

1. Download `Daodan-<version>-windows-x64.zip` from the repository's
   [GitHub Releases](https://github.com/acaprino/daodan/releases).
2. Unzip it anywhere. The folder `Daodan/` holds `Daodan.exe`, `runtime/` (a private Python 3.13 with Daodan
   installed) and `tools/` (the Mukade and Vago command-line tools, which reach models).
3. Run `Daodan.exe`. It starts the App's server from `runtime/`, hidden, and shows the App in its window, which uses the
   system's WebView2. Only one copy runs at a time.

Closing the window stops the server. An analysis already started goes on to its end. The server's log is
`%APPDATA%\dev.daodan.desktop\server.log`.

### Python package

```text
uv tool install git+https://github.com/acaprino/daodan
```

This installs the `daodan` command (`pyproject.toml`, `[project.scripts]`). The wheel of a release,
`daodan-<version>-py3-none-any.whl`, installs the same way: `uv tool install <file>`. If the shell does not find
`daodan`, `uv tool update-shell` adds uv's tool folder to the `PATH`.

| Command | What it starts |
|---|---|
| `daodan app [--work DIR] [--port N]` | The App, a local server on `127.0.0.1` |
| `daodan mcp --project DIR` | The MCP server over stdio, bound to one folder |
| `daodan mcp --hook` | The refresh after an edit, as the Codebase Map plugin's hook runs it |
| `daodan snapshot …` | The analysis from the command line |
| `daodan formats`, `daodan secrets`, `daodan ui` | One standalone module each |
| `daodan delegate` | One delegated task |

[Surfaces](surfaces.md) describes each one. The package carries no Mukade or Vago: install them only to use a model
([Turn on a model](#turn-on-a-model)).

### Claude Code plugins

Install the Python package first, then:

```text
claude plugin marketplace add acaprino/daodan
claude plugin install codebase-map@daodan
claude plugin install senior-review@daodan
```

The plugins hold no Daodan code. They call the installed `daodan` command, which must be on the `PATH` that Claude
Code sees. `codebase-map` declares the MCP server, started as `daodan mcp --project ${CLAUDE_PROJECT_DIR}`, and
`senior-review` needs `codebase-map`. What each plugin's hook does is in
[Surfaces](surfaces.md#claude-code-plugins).

From a clone, pass its folder to `uv tool install` and to `claude plugin marketplace add`. Another MCP client starts
the same server as a stdio command: `daodan mcp --project <folder>`.

## Your first map

### In the App

1. Run `Daodan.exe`. Or run `daodan app` and open the address it prints, `http://127.0.0.1:<port>/app/?token=…`, in a
   browser. The interface is in Italian.
2. Enter the address of a public GitHub repository, `https://github.com/<owner>/<name>`, and choose a branch. The App
   offers `main` first, then `master`, then the repository's default. It takes no login.
3. Check **Esegui i test e le app del progetto** before starting. Leave it on to run the selected tests and
   apps in Kiri or turn it off to skip observation. Build tools can still run in Kiri. The App remembers
   the switch and clones one commit without submodules.
4. When a container step asks for a host that is not a package registry or a toolchain download host, the App holds
   the connection and asks you. `once` and `no` apply to this analysis. `always` and `block` are kept for the project
   ([ADR](../adr/2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)).
5. When an app needs a variable or a login that only you have, Daodan asks for it in **Esplorazione**. Use a test account.
   No model sees your answers. [One file, opened by a password you choose](../reference/configuration.md#the-vault),
   keeps them for the next analysis. The next day Daodan asks for that password before it asks a value again.
6. Explore the graph and follow a flow to its source. Open the [project history](surfaces.md#read-a-projects-history)
   to see which steps ran for that revision. Check the [observed steps and gaps](../concepts/gaps.md#reading-a-trace-in-the-app-or-mcp)
   before concluding that a request completed.

If a command needs a private setting, check whether it reads the file or the process environment.
The App's selector sets process variables. For a program that opens `.env` directly, see
[Project settings in Kiri](../reference/configuration.md#project-settings-in-kiri).

Start with one entry point. Follow the first step to its source and check why Daodan connects the two ends.
If the flow stops early, [read the gap](../concepts/gaps.md) before assuming the code ends there.

To see what an arrow crosses, switch the [nature filter](../concepts/map-model.md#nature-filter)
from **Nascondi** to **Evidenzia**. The filtered nodes reappear dimmed. Open a group to inspect
the steps inside it. You can do this on the saved map without running the analysis again.

The App also opens a `.daodan` project file someone sends you, without a new analysis. The network answers and
commands in that file apply only after you confirm them.

To send yours, choose **Salva una copia del file di progetto…** in the command palette. Turn on **Proteggi con una
password** and the copy opens only for whoever knows the password you choose
([example](../adr/2026-12-24-protect-a-saved-copy-of-the-project-file-with-a-password.md#decision)).

### With Claude Code

1. Open Claude Code in the project's folder.
2. Ask the map skill to analyze the project, for example `/codebase-map:map analyze this project`. Its agents create a
   run through the MCP server (`codebase_map_create_run`), write the analysis and publish the run.
3. From then on, the agent queries the map with the `codebase_map_*` tools. The hook refreshes it after each edit.
4. To review a change, a pull request or a document on that map, ask Claude Code for a review: the `senior-review`
   plugin runs it.

Under MCP and the command line, no one answers network requests. A host outside the open list is refused, and the step
records the gap `approval_required` with the host. The command line alone has
[`--dangerously-allow-all-hosts`](../reference/cli.md#--dangerously-allow-all-hosts), for corpora and benchmarks.
Tests and apps run in the container by default. To skip them, ask the agent to pass `run_commands="none"`.

### From the command line

```text
daodan snapshot scope PROJECT
daodan snapshot write PROJECT --out OUT/manifest.sqlite
daodan snapshot plan OUT/manifest.sqlite
```

- `scope` counts the files a run would read, by language, with the same perimeter the analysis uses.
- `write` runs steps 1–4, 6 and 9 during discovery. The background pass adds call resolution, observation
  and graph assembly, then rechecks dependencies. `--no-engine` skips the background pass.
  Use `--run-commands none` to skip observation or `--run-commands preselected` to override saved choices.
- For dependency alerts, run `daodan security update --watch` under the account running Daodan. Step 9 uses
  the resulting local catalog even on a static analysis. See [Dependency security](../architecture/services/security.md)
  for rechecking an existing snapshot.
- `plan` prints the plan as JSON: the nine steps with their state, the actions and the gaps.

Choose an `OUT` folder outside the project. Where each record of `OUT` comes from is in
[How Daodan works](how-daodan-works.md#how-an-analysis-is-started-and-where-its-results-live).

## Where results live

| Surface | Where |
|---|---|
| The App and the window | The work folder, by default `.daodan/app` in your home folder (`daodan app --work DIR` names another). Under it, `repositories/<owner>/<name>/` holds one folder per commit, with the checkout in `source/` and the analysis beside it in `.daodan/map/runs/app-<first 12 characters of the commit>/`. The same folder holds `project.daodan`, the project file that keeps the graph, your edits, network answers and commands for every commit ([ADR](../adr/2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md)). The engine setting is `settings.sqlite` in the work folder. |
| The MCP server and the hook | `.daodan/map/runs/<run-id>/` in the project folder (`--store` names another folder that starts with a dot). Daodan writes a `.gitignore` there so that Git does not track it, and refuses a store the project's repository tracks. |
| The command line | Beside the `--out` file. |
| Shared by every project | The shared folder: `%LOCALAPPDATA%\Daodan` on Windows, `$XDG_CACHE_HOME/daodan` (by default `~/.cache/daodan`) elsewhere. `DAODAN_SHARED_DIR` names another, as an absolute path. It holds the pinned tools, the container engine and, on Windows, its WSL distribution. |

Each record of a run sits beside its snapshot, `snapshot/manifest.sqlite`, with the event journal
`pipeline-events.jsonl`. The records of a run are described in the [data model](../concepts/data-model.md), and the
terms in the [glossary](../concepts/glossary.md).

## Turn on a model

Daodan's own model engines are off by default. Without an engine, UI detection in step 4 writes a
stub `ui.json` with the gap `ui_model_unavailable`. Delegated tasks such as stack review and command
discovery also record stubs. The analysis can continue using evidence from source and tools
([ADR](../adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md)).

Every model call goes through the Mukade command-line tool. Vago finds the coding-agent harnesses installed on the
machine ([ADR](../adr/2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md)). The Windows zip
carries both in `tools/`, with the `mukade-chat` that runs Mukade's remote calls beside `mukade`. With the Python
package, install them from Mukade's release (`acaprino/mukade`, which carries `vago` since 0.1.7), keeping `mukade` and
`mukade-chat` in the same folder, on an absolute `PATH` entry, or name each one with an absolute path in
`DAODAN_MUKADE` and `DAODAN_VAGO`.

An engine is one of these:

- `remote`: an HTTP API, with the protocol `openai-chat`, `openai-responses` or `anthropic`. This includes local
  servers such as Ollama, vLLM and `llama-server`.
- a local harness: `claude_code`, `codex`, `opencode`, `pi`, `hermes`, `deepseek_harness` or `antigravity`.

Choose the setting for the work you want the model to do. A task-specific setting takes precedence
over the shared `DAODAN_TASK` setting.

| Work | Setting | Kept |
|---|---|---|
| The App: questions, and the link rules and system map it writes after each fresh analysis | In the App, the screen «Motore e domande» (engine and questions), section «Motore» (engine). For work that reads the map through Daodan's tools, only `remote`, `claude_code` and `codex` qualify. `DAODAN_ENGINE` and the `DAODAN_API_*` variables, where set, take precedence over the saved setting. | `settings.sqlite` in the work folder. The key goes to the system's credential store (`keyring`), never to a file. |
| Step 4 classification of the modules | `DAODAN_TASK_RUNNABLE` | Process environment |
| Step 4 module that each Compose service starts | `DAODAN_TASK_COMPOSE_SERVICES` | Process environment |
| Step 4 UI detection (`ui.json`) | `DAODAN_UI_ENGINE` or the [UI model settings](../architecture/services/ai-touchpoints.md) | Process environment |
| Step 7 command discovery | `DAODAN_TASK_COMMANDS` | Process environment |

Each of these variables holds a JSON object. The key is never in it: `api_key_env` names the variable that holds
the key.

```text
DAODAN_TASK_COMMANDS='{"engine": "remote", "base_url": "https://api.openai.com/v1", "model": "<model>", "api_key_env": "OPENAI_API_KEY"}'
DAODAN_UI_ENGINE='{"engine": "claude_code"}'
```

A command a model proposes is stored as `proposto` (proposed). Daodan leaves it out of the preselection.
[Selecting it in the App](../architecture/steps/07-run-and-observe.md#contract-departures) is enough to let it run.
Turning a model on can send project text to it. Check the [limits of secret masking](safety-model.md#remaining-risks)
before enabling one. The available tasks and UI detection settings are in
[AI touchpoints](../architecture/services/ai-touchpoints.md). The delegated tasks are described in
[`daodan/core/delegated_tasks/README.md`](../../daodan/core/delegated_tasks/README.md).

## Where to go next

Choose a route or a button on your map. Find the first function it reaches and open the source behind
that connection. Keep the [glossary](../concepts/glossary.md) handy for the Italian labels.

---

[Reading guide](../README.md#make-your-own-map) · [How do I read my map? →](../concepts/map-model.md)
