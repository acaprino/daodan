# Surfaces

[← What is Daodan](what-is-daodan.md) · [First map 1 of 3](../README.md#make-your-own-map) · [Safety model →](safety-model.md)

A *surface* is one way of using Daodan. Choose where you want to work.

- **Explore a public repository or open a saved map.** Use [the App](#the-app) in a browser or its
  [desktop window](#desktop-window) on Windows.
- **Work with a coding agent on a local folder.** Connect the [MCP server](#mcp-server). In Claude Code,
  the [plugins](#claude-code-plugins) can refresh the map after an edit and review a change.
- **Analyze a folder from a script.** Use the [command line](getting-started.md#from-the-command-line).

These interfaces share [the same analysis](how-daodan-works.md). The table shows which can ask you for
network access and where a model can participate. For installation, see [Getting started](getting-started.md).

## At a glance

| Surface | Input | What it gives | Runs project code? | Who answers egress approvals | Models |
|---|---|---|---|---|---|
| Desktop window (`Daodan.exe`) | The same as the App | The App in a window of its own | The same as the App | The same as the App | The same as the App |
| The App (`daodan app`) | A public GitHub repository and branch, or a `.daodan` project file | The analysis, the graph, the code, the entry points and flows, questions to a model, the project file | In the container: build tools and analyzers during the analysis, tests and apps only when the person picks them | The person, in the App, while the connection is held | The engine configured in the App; the two analysis settings below |
| MCP server (`daodan mcp`) | A local folder | Up to 28 `codebase_map_*` tools and the explorer page | In the container; tests and apps only with `run_commands="preselected"` | No one: an unanswered host is refused | The client's own agent; the two analysis settings below |
| Plugin `codebase-map` | The folder Claude Code is open in | The skill `/codebase-map:map`, the MCP server, a refresh after each edit | The same as the MCP server | No one | Claude Code's agents |
| Plugin `senior-review` | Files, a diff, a pull request, a document or a request in words, on a finished map | A report of findings anchored to file and line | Only to reproduce a defect, in the container | No one | Claude Code's agents |
| CLI (`daodan snapshot …`) | A local folder, or the records of a run | The records of an analysis beside `--out`, and queries over them | In the container; tests and apps only with `--run-commands preselected` | No one: an unanswered host is refused. With `--dangerously-allow-all-hosts`, the flag: every public host, for that analysis | The two analysis settings below |
| `daodan formats`, `daodan secrets` | Nothing, or file names | A check of Daodan's own data; a classification | No | Does not apply | None |
| `daodan ui` | A `stack.json` or a context packet | A UI detection record | No | Does not apply | A `llama-server`, if one is named |
| `daodan delegate` | A snapshot or a JSON input | The record of one delegated task | No | Does not apply | The engine of `DAODAN_TASK_<NAME>`, `DAODAN_TASK` or `--engine` |

"The two analysis settings" are environment variables read by whichever process starts the analysis:
`DAODAN_TASK_COMMANDS` (or `DAODAN_TASK`) for the `commands` task of step 7, and `DAODAN_UI_ENGINE` for UI detection
in step 4 ([Turn on a model](getting-started.md#turn-on-a-model)). UI detection also accepts a `llama-server`
(`DAODAN_UI_MODEL_URL`, `DAODAN_UI_GGUF_PATH`, `DAODAN_UI_GGUF_URL`;
[AI touchpoints](../architecture/services/ai-touchpoints.md)). With none set, the analysis calls no model. The engine
configured in the App is not used for these two.

On every surface, project code runs only in Daodan's container, and where there is no container the step ends in a
gap ([ADR](../adr/2026-12-11-run-project-code-only-in-daodans-container.md), [Safety model](safety-model.md)).

## Network approvals

A container run reaches the network only through Daodan's egress proxy
([ADR](../adr/2026-11-27-use-daodans-own-zero-dependency-egress-proxy.md)). Package registries and toolchain download
hosts are open without a question
([ADR](../adr/2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)). Any other host needs
one of four answers: `once` and `no` last for the analysis, `always` and `block` are kept for the project.

- **The App and the window.** The proxy holds the connection, the App shows the request, and the run waits for the
  person with no time limit. `always` and `block` are written to the repository's project file, and only the rows
  written by the person running Daodan apply
  ([ADR](../adr/2026-12-12-keep-network-answers-as-a-log-in-the-daodan-applied-only-where-the-person-approved-them.md)).
- **MCP, the plugins and the CLI.** Nobody can answer, so the proxy refuses at once and the step records the gap
  `approval_required` with the host. A local folder has no project file, so it has no kept answers either.
  `codebase_map_status` and `daodan egress PROJECT…` list the waiting requests; neither can answer one.

- **The CLI with `--dangerously-allow-all-hosts`** (`daodan snapshot write`, `daodan resolve_edges MANIFEST --pass`).
  Every request for a public host is answered `once` for that one analysis, with no person; a private, loopback,
  link-local or cloud-metadata address is answered `no`. Nothing is kept after the analysis, a warning goes to stderr
  and each answer is recorded in the journal with the author `flag`. The project's code can then send data to any
  public host: the flag is for corpora and benchmarks, not for a repository that is not trusted
  ([ADR](../adr/2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)).

Only the App takes a person's answer
([ADR](../adr/2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)). The flag is not available
from the App, from MCP or through an environment variable.

## Desktop window

`Daodan.exe` (source in `apps/desktop`) is a Windows program that starts the App's server as a hidden child process
from the Python runtime beside it, with `daodan app --desktop`, and shows the App's page in its own window. It adds
no function to the App.

- Only one copy runs; a second start raises the first window.
- While the server has not answered, or after it dies, the window shows a start page of its own. A server that
  dies is started again, up to three times a minute; after that the start page asks the person.
- Closing the window ends the server and what it started. An analysis already running leaves that group on purpose
  and goes on to its end.

## The App

`daodan app [--work DIR] [--port N]` starts one local server on `127.0.0.1` and prints the address of its page, which
carries an access token. The server (`daodan/core/app.py`) serves two pages, both in Italian:

- **The App** (`/app/`): choose a repository and branch, follow the nine steps, read the graph, the code, the entry
  points and the calls, answer network requests, state or confirm commands, configure the engine and ask it
  questions, and open, save or review the project file.
- **The map** (`/`): the explorer of one run's graph, with its flows and node details. In the window the two pages
  replace each other; in a browser the map opens in another tab.

What the App can do that no other surface can: clone a public GitHub repository, answer network requests, confirm a
command a model or another person proposed, keep manual names and descriptions in the project file
([ADR](../adr/2026-11-28-write-manual-edits-only-to-the-daodan-file.md)), and hold a model engine setting with its
key in the system's credential store.

What it cannot do: analyze a local folder or a private repository, or have more than one repository and branch active
at a time. When a fresh analysis ends and an engine is configured, the App also asks the engine for the link rules and
the system map; Daodan checks them against the snapshot before it stores them.

### Read a project's history

The App records the graph when the selected analysis finishes. For a local project, publish a completed run with
`daodan snapshot publish .daodan/map/runs/<run-id>` or `codebase_map_publish`. When `project.state` is `done`,
`project.rev` gives the new revision. In the App, choose **Apri un file .daodan…** and open the file at
`project.path`. The App opens a copy, so reopen the file to see later publications.

In **Cronologia del file di progetto**, each new analysis names the interface and, when available, the account
that started it. A file can carry labels from another computer. Treat them as claims. Under **Schede**, a
Meta-Code card shows **Scheda aggiornata il** when its date was recorded.

When you open a file from disk, **File aperto · autori non verificati** gives the last revision already
in that file. A later edit to your working copy has a higher revision number. Opening another copy resets
that boundary, even if the labels in it match your own.

When changing a name, description or editable card field, use **Motivo della modifica (facoltativo)** to
explain the choice in one line. The reason travels with every copy. Leave out secrets and personal details.

1. Select a node and open **Cronologia del nodo** to see changes from analyses and people.
2. Open **Chi ha scritto e confermato un campo** and choose a field. If a new tool version returns the same
   confirmed value, the producer changes and the person who confirmed it stays on record.
3. For a grouped arrow, choose the individual relation. For a flow, open **Cronologia dei passi** to inspect a step.
   **Torna all’analisi** releases a choice so the field follows the next analysis.

The field history names the tool or input file when available. A module can come from
`codebase-modules.json` while its classification comes from `runnable`. A detected application can name
the model that found it. A page observed by the browser has its own source. A missing model name means
the analysis has no recorded id for it.

For the system map, open **Schede** and choose **Mappa di sistema: nodi**, **Mappa di sistema: flussi**
or **Mappa di sistema: aree**. Open a record, choose **Campo** and read its history. **Conferma** keeps
the current value and its producer.

Under **Cronologia del file di progetto**, open **Registri dei comandi e delle risposte di rete**.
Both lists show the latest action first. They include commands that were removed and network answers
that were forgotten. Reading a list gives no permission to run a command or contact a host.

If a call moves to another line in the same file, check **Cronologia dei passi**. The App keeps the history
and confirmations when the call can be identified uniquely after matching unchanged locations. If several
calls still fit, each gets a new identity. Review those calls before confirming them again.

When an analysis disagrees with a choice, **Tieni la modifica** confirms the current value and **Usa il valore
in arrivo** confirms the proposal. **Segui l’analisi** releases the choice. Each decision appears in the history.
If the value and producer stay the same, the decision keeps the current object version.

See [Recording a published run](../specs/project-file.md#recording-a-published-run) for file locations and failures.

## MCP server

`daodan mcp --project DIR` serves the map of one local folder to a coding agent over stdio
(`daodan/core/mcp_server.py` is the transport, `mcp_service.py` the operations). Without `--project` the folder is
the client's `CLAUDE_PROJECT_DIR`, never the folder the server starts in. It is fixed for the life of the server.
`--store` names another analysis store inside the project, and `--allow-tools a,b,…` exposes only the named tools,
which is why the count is "up to" 28.

| Group | Tools (`codebase_map_` + name) |
|---|---|
| Runs and their life cycle | `scope`, `create_run`, `runs`, `status`, `checkpoint`, `events`, `resume`, `stop`, `publish` |
| Navigate and read | `stack`, `outline`, `graph`, `modules`, `search`, `index`, `read`, `artifact` |
| Flows and the system map | `flows` |
| Before and after an edit | `context`, `edit_impact`, `symbols_at`, `stale_callers`, `meta_query`, `diff` |
| Commands | `set_command` |
| Explorer | `ui`, `ui_requests`, `ui_done` |

Fifteen tools are marked read-only and thirteen as writing. The server also publishes one resource,
`daodan://project/live`, with the latest events of the store.

- The server starts no model and no agent. The client dispatches its own workers, and writes link rules, module
  proposals and the system map through `codebase_map_modules` and `codebase_map_flows`; Daodan checks each against
  the snapshot.
- `codebase_map_set_command` only proposes a command, stored as `proposto` (proposed). Only a person confirms it, in
  the App ([ADR](../adr/2026-12-12-keep-each-stated-command-as-a-log-with-its-source-and-author-and-trust-only-what-the-person-approved.md)).
- `codebase_map_ui` starts the explorer, the same map page as the App's, on `127.0.0.1` with a token, bound to this
  project. The person can start a run there and leave requests for the agent (`codebase_map_ui_requests`). The page
  answers no network request.
- The secret check masks recognised secrets in tool results and error messages. Source reads withhold private
  environment assignments even when a command can use them in Kiri. See [MCP masking](../reference/mcp-tools.md).

## Claude Code plugins

The plugins hold skills, roles and hooks, and no Daodan code: they call the installed `daodan` command.

- **`codebase-map`** ([README](../../plugins/codebase-map/README.md)) declares the MCP server above,
  started in the folder Claude Code is open in, and the skill `/codebase-map:map`. Its PostToolUse hook,
  `daodan mcp --hook`, runs after Edit, Write, NotebookEdit and Bash. It brings the working run to the current
  source, except after an edit of a file outside the published run's perimeter. It does nothing when the project has
  no published run, and never fails the tool that triggered it. The map's writes stay confined by the skill's
  prompts and role contracts
  ([ADR](../adr/2026-09-03-confine-map-writes-through-prompts-and-role-contracts-not-hooks.md)).
- **`senior-review`** ([README](../../plugins/senior-review/README.md)) requires `codebase-map` and a
  finished map of the whole project. Its PreToolUse hook, `daodan review_guard --hook`, runs before Read, Write, Edit,
  Glob, Grep and NotebookEdit and acts only while a review's guard file is active or the caller is the review's
  isolated worker: it blocks reading or searching a file in which the secret check finds a secret, and writing outside the
  review's folders. The reasons for the review's shape are in
  [anchor findings to file and line](../adr/2026-12-11-anchor-review-findings-to-file-and-line-and-verify-them-in-isolation.md)
  and
  [one adversarial verifier](../adr/2026-12-11-verify-each-review-finding-with-one-adversarial-verifier-under-a-dynamic-budget.md).

## Command line

`daodan <name> …` runs `app`, `mcp`, one of the four standalone modules below, or any tool of `daodan/core` by its
file's name (a hyphen in the name is read as an underscore). `daodan` with no valid name prints the list of the main
commands.

`daodan snapshot` is the analysis and its queries without a server:

| Subcommand | What it does |
|---|---|
| `scope TARGET` | Counts what a run would analyze and what its perimeter leaves out |
| `write TARGET --out FILE` | Writes the snapshot and the lexical index, runs steps 3, 4 and 6 and starts steps 5, 7 and 8 in the background (`--no-engine`, `--no-index`, `--no-modules` skip parts; `--run-commands preselected` also runs tests and starts) |
| `plan MANIFEST` | Prints the plan: steps, actions and gaps, as JSON |
| `files`, `technologies` | Write the inventory, or the stack step's record, to `--out` |
| `index`, `search` | Build or repair the lexical index; rank it for a query |
| `runtime RUN_DIR` | What the dynamic step observed, per language, and its gaps |
| `context`, `edit-impact`, `symbols-at`, `stale-callers` | The same queries as the MCP tools of those names |
| `meta-query`, `meta-upsert` | Read and write the cards (descriptions bound to a symbol's digest) |
| `diff`, `carry` | Compare a parent run with the worktree; copy the parent's records and mark the stale ones |
| `prepare`, `check`, `publish`, `resolve`, `register`, `unregister` | The life cycle of a run in a project's store, as the map skill drives it |
| `refresh [PROJECT]`, `hook` | Bring the working run to the current source; the hook's entry |

Other core tools with a command line:

- `daodan visual envelope | export | serve`: write a run's view, publish it in the store, or serve an export with
  the map page on `127.0.0.1`, read-only.
- `daodan egress PROJECT…`: print the network requests waiting for an answer, as JSON.
- `daodan review_guard write | close`: open and close the guard of a review; `--hook` is the plugin's hook.
- Tools the plugins' skills call, such as `modules`, `source_reader`, `composition`, `review_roster` and
  `review_html`. They are not meant to be typed by hand.

## Standalone modules

Each of these runs one module alone, without an analysis.

- **`daodan formats check | build [--gem FILE]`** checks the file-format register and the language rules, or rebuilds
  the catalogue from the pinned github-linguist gem, verified by SHA-256. The register does not depend on the core
  ([ADR](../adr/2026-12-11-keep-the-file-format-register-independent-of-daodan-core.md)); Linguist enters only as
  static data ([ADR](../adr/2026-11-27-use-github-linguist-only-as-pinned-static-data.md)).
- **`daodan secrets check | classify PATH…`** says whether a name is an environment file or a published example of
  one. It reads the names only, never the files. The rule it applies:
  [ADR](../adr/2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md).
- **`daodan ui check | detect STACK.json`** runs UI detection on a stack list or a context packet. With no model it
  returns a stub with the gap `ui_model_unavailable`
  ([ADR](../adr/2026-12-11-leave-ui-detection-a-stub-until-a-person-configures-an-engine.md)); `--model-url`, or
  `--llama-bin` with `--gguf`, names a local `llama-server`.
- **`daodan delegate TASK SOURCE`** runs one *delegated task*: work Daodan hands to a model, with a fixed input, an
  output schema and checks against the project. The tasks are `commands` (how each module starts and runs its tests)
  and `runnable` (which modules start and can be observed). `SOURCE` is a snapshot's `manifest.sqlite` or a JSON
  input file. `--input` and `--prompt` print what would be sent and ask nothing; `--engine` replaces the environment
  setting. With no engine the record is a stub. The division of work between code, model and person:
  [ADR](../adr/2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md). Every place a model
  enters: [AI touchpoints](../architecture/services/ai-touchpoints.md).

---

[Reading guide](../README.md#make-your-own-map) · [What can run on my machine? →](safety-model.md)
