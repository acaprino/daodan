# Command line reference

[← Getting started](../overview/getting-started.md) · [L4 · Tools and catalogs](../README.md#tools-and-catalogs) · [Configuration →](configuration.md)

Every subcommand of the `daodan` command: synopsis, arguments, options with their defaults, output and exit codes.
The functional picture of each surface is in [Surfaces](../overview/surfaces.md); terms are in the
[glossary](../concepts/glossary.md). The tools of the MCP server are in [MCP tools](mcp-tools.md); the environment
variables in [Configuration](configuration.md).

## Dispatch

`daodan <name> [arguments…]` is resolved by `daodan/__main__.py` in this order.

| `<name>` | Runs |
|---|---|
| `formats` | `daodan.formats.catalog.main` |
| `security` | [`daodan.security.cli.main`](../architecture/services/security.md). Use `daodan security ecosystems` for the offline registry of names, aliases and advisory sources. |
| `secrets` | `daodan.secrets.main` |
| `ui` | `daodan.ui.main` |
| `delegate`, `box` | `daodan.core.delegated_tasks.main` (`box` is an alias of `delegate`) |
| `mcp` | the module `daodan.core.mcp_server` |
| any other name | the module `daodan/core/<name>.py`, run as a program with the remaining arguments |

- A hyphen in `<name>` is read as an underscore: `daodan review-guard` is `daodan review_guard`.
- The name must match `[a-z][a-z0-9_]*` and name a file directly in `daodan/core`. A module in a subpackage of
  `daodan/core` is not reachable.
- A core module that has no command line runs and prints nothing.
- With no name or an unknown name, `daodan` prints its list of main commands on standard error and exits 2. With `-h`
  or `--help` as the name it prints the same list and exits 0.

Unless a table says otherwise, a command prints JSON on standard output, prints `{"error": "…"}` on standard error
when it fails, and argparse exits 2 on a wrong argument.

## Surfaces

### `daodan app`

`daodan app [--work DIR] [--port N] [--desktop]`

| Option | Default | Meaning |
|---|---|---|
| `--work DIR` | `~/.daodan/app` | Where checkouts and their analyses live |
| `--port N` | `0` (a free port) | The port on `127.0.0.1` |
| `--desktop` | off | For the desktop window: end when standard input ends, print the address and nothing else, and take a free port when the one asked for cannot be had |

Prints one line, `http://127.0.0.1:<port>/app/?token=<token>`, then serves until interrupted. Exit code 0. Without
`--desktop`, a port that cannot be bound is an error.

### `daodan mcp`

`daodan mcp [--project DIR] [--store PATH] [--allow-tools a,b,…]` or `daodan mcp --hook`

| Option | Default | Meaning |
|---|---|---|
| `--project DIR` | the environment variable `CLAUDE_PROJECT_DIR` | The project the server is bound to for its whole life. The folder the server starts in is never used |
| `--store PATH` | `.daodan/map` | A project-relative analysis store. Its first segment starts with a dot |
| `--allow-tools a,b,…` | all tools | Comma-separated tool names to expose. An empty list or an unknown name is an argument error |
| `--hook` | off | Run `daodan snapshot hook` and exit with its code |

Serves the [MCP tools](mcp-tools.md) over stdio. With neither `--project` nor `CLAUDE_PROJECT_DIR` it exits 2 with an
argument error.

## Analysis: `daodan snapshot`

`daodan snapshot <subcommand> …` has 24 subcommands. `MANIFEST` is the snapshot file of a run
(`manifest.sqlite`, [data model](../concepts/data-model.md)); `RUN_DIR` is a run folder inside an analysis store
([where a run folder lives](../concepts/data-model.md#where-a-run-folder-lives)). The delivery, the phases, the
mirror and the cards that some subcommands name belong to the
[Codebase Map plugin](plugins/codebase-map.md#runs-and-snapshots-as-the-skill-uses-them).

A query marked *gated* first checks that the working run or the published run
([data model](../concepts/data-model.md#working-run-and-published-run)) still matches the source. If it does not, the
command prints `{"state": "needs_refresh", "run_id", "reason", "action"}` and exits 1.

### Source tree and snapshot

| Subcommand | Arguments and options (default) | Effect | Exit codes |
|---|---|---|---|
| `scope TARGET` | none | Prints `target`, `files`, `sets`, `languages` and `scope`: what a run would analyze and what its perimeter leaves out. Reads no file content | 0 |
| `write TARGET --out FILE` | `--out FILE` (required): the manifest file to write. `--format sqlite\|json` (`sqlite`). `--reuse MANIFEST`: a prior manifest whose parses are reused after each file is verified. `--no-index`: skip the lexical index. `--no-modules`: skip the stack, the pre-map, the modules and the entry points. `--no-engine` skips the background pass and keeps the selected build and route tools in discovery. `--run-commands none\|preselected` overrides the default in the container (saved choices or preselection). `--dangerously-allow-all-hosts`: see [below](#--dangerously-allow-all-hosts) | Writes the snapshot, then the lexical index, then runs fast discovery by default. The background pass runs the deferred tools and builds the graph. Prints one text line per part (`snapshot:`, `index:`, `modules:`, `premap:`, `engine:`) | 0; 1 when the index is not fresh, the module step failed or the pass failed; 2 when the manifest cannot be written |
| `plan MANIFEST` | none | Prints the plan of the snapshot: steps, policy, actions and gaps | 0; 2 on error |
| `files MANIFEST --out FILE` | `--out FILE` (required) | Writes the inventory (`schema` `codebase-map/files/v1`: per file `path`, `sha256`, `size`, `lines`, `language`, `status`, `imports`) and prints `{"files": n}` | 0; 2 on error |
| `technologies MANIFEST --out FILE` | `--out FILE` (required) | Writes the stack step's record and prints `{"technologies": n, "units": n}` | 0; 2 on error |
| `index MANIFEST` | `--check`: report and write nothing. `--break-lock`: remove the lock a crashed build left | Builds or repairs the lexical index beside the manifest and prints its state | 0 when the index ends `fresh`, else 1; 2 on error |
| `search MANIFEST --query TEXT` | `--query TEXT` (required). `--anchor VALUE` (repeatable): an entity id or a JSON object with keys among `entity_id`, `path`, `symbol`, `line`, `start`, `end`. `--limit N` (`20`, 1 to 1000). `--embedding-result FILE`: a `daodan/embedding-result/v1` JSON. `--verify-tree`: reread the source tree before ranking | Ranks the lexical index for the query. Gated. An index that is not fresh gives a result with no hits and a gap, not an error | 0; 1 when gated; 2 on error |

### Runs

| Subcommand | Arguments and options (default) | Effect | Exit codes |
|---|---|---|---|
| `resolve RUN_DIR` | none | Prints `path`, `format`, `storage_version`, `metadata` and `file_count` of the run's snapshot | 0; 2 on error |
| `runtime RUN_DIR` | none | Prints what the dynamic step observed, per language, and its gaps | 0; 2 on error |
| `diff PARENT_RUN TARGET --out DIR` | `--out DIR` (required): a folder. `--verify`: hash every file, ignoring size and modification time. `--threshold X` (`0.4`). `--flags JSON`: this run's flags, compared with the parent's | Compares the parent run's snapshot with the worktree and writes `changes.json` and `changes.md` in `DIR`. Prints one text line with the recommendation (`none`, `incremental` or `full`) | 0; 2 when the parent run holds a link |
| `carry PARENT_RUN RUN_DIR` | none | Copies the parent's phase files and `knowledge/` into the run, marks the stale claims and writes `carry.json`. Needs `changes.json` from `diff` | 0; 2 on error |
| `prepare RUN_DIR` | `--phase N`. `--stop-after N`. `--resume-from [N]` (`auto` when given without a value; an explicit value is 1 to 7). `--run-name NAME` (required with `--resume-from`, the exact run id). `--mode classic\|team`. `--flags JSON` | Declares the delivery of a run (which artifacts each phase produces), or resumes it. Writes `state.json` and prints the delivery. `--mode` and `--flags` only assert that they equal the run's | 0; 1 when a resume finds earlier artifacts incomplete; 2 on error |
| `check RUN_DIR` | `--json`: print the delivery result alone | Verifies the delivery before publishing. Without a declared delivery and without `--json` it applies the change-set gate: no claim still marked stale, every added symbol cited | 0 when the invocation is complete, else 1; 2 on error |
| `publish RUN_DIR` | none | Replaces the mirror of the phase files. Returns `published`, `run_id`, `mirror` and the [project revision result](../specs/project-file.md#recording-a-published-run). A refusal returns `published: false` and `check`. | 0 when published (check `project.state` separately), 1 when refused, 2 on error |
| `register RUN_DIR` | none | Marks the run active in the store's registry (`runs.json`) | 0; 2 on error |
| `unregister RUN_DIR` | none | Marks the run not active in the registry | 0; 2 on error |

`prepare`, `check`, `publish`, `register` and `unregister` print their error object on standard output. `diff` and
`carry` print one text line, and their errors as text on standard error.

### Queries

| Subcommand | Arguments and options (default) | Effect | Exit codes |
|---|---|---|---|
| `meta-query MANIFEST` | `--path PATH` (repeatable). `--symbol NAME`. `--freshness VALUE`: `fresh`, `stale_body`, `stale_interface`, `stale_callee`, `orphan` or `uncovered`. `--no-history`. `--limit N` (`100`). `--cards FILE` (the `cards.sqlite` of the analysis store the snapshot belongs to) | Prints `summary`, `symbols`, `orphans` and `changesets`: the symbols, their cards with freshness against this snapshot, and the change-set history | 0; 2 on error |
| `context MANIFEST` | `--request FILE`, `--recipient FILE`, `--authority FILE`, `--out PATH` (all required; the first three are JSON files). `--cursor FILE`. `--indexes FILE` (JSON) | Writes a bounded evidence packet and a resumable cursor; prints paths and counts, never source | 0; 1 on error |
| `edit-impact MANIFEST --target ID` | `--target ID` (required, repeatable): a symbol id `path::Name` or a file path. `--neighbors N` (`20`). `--history N` (`5`). `--hops 1\|2` (`1`). `--neighbor-source`. `--slices`. `--budget-chars N` (`120000`). `--no-source`. `--engine-store FILE`. `--cards FILE` (as `meta-query`) | Prints what to know before editing the targets: digests, signatures, cards, callers and callees, verified source. Gated | 0; 1 when gated; 2 on error |
| `symbols-at MANIFEST` | `--request PATH:START:END` (repeatable). `--base MANIFEST` and `--diff FILE` (`-` is standard input) go together and exclude `--request` | Maps line ranges, or the hunks of a unified diff between two snapshots, to symbols. Gated | 0; 1 when gated; 2 on error |
| `stale-callers MANIFEST --base MANIFEST` | `--base MANIFEST` (required). `--limit N` (`100`). `--base-engine-store FILE`. `--candidate-engine-store FILE` | Compares two snapshots and classifies callers by edit and validation impact. Gated on the candidate | 0, 1 when gated, 2 on error |

### Upkeep

| Subcommand | Arguments and options (default) | Effect | Exit codes |
|---|---|---|---|
| `refresh [PROJECT]` | `PROJECT` (`.`). `--store PATH` (`.daodan/map`) | Brings the working run (`runs/working`) to the current source of the published run's target. Prints a record with `status`; `skipped` when the store has no published run, `queued` when another refresh already waits | 0; 2 when `status` is `failed` |
| `hook` | none; reads a PostToolUse event as JSON on standard input | Finds the store from the event's `cwd` upward and refreshes the working run. Does nothing when there is no published run, or when the edited file is outside the published run's target or perimeter | always 0 |
| `meta-upsert MANIFEST --input FILE` | `--input FILE` (required; `-` is standard input): a JSON list of cards or `{"cards": […]}`. `--cards FILE` (as `meta-query`) | Writes cards bound to the digests of this snapshot. Prints `upserted`, `missing_symbols` and `store` | 0; 2 on error |

## Views and network

### `daodan visual`

| Subcommand | Arguments and options (default) | Effect |
|---|---|---|
| `envelope RUN_DIR` | `--out FILE` (standard output) | Prints or writes the run's [`daodan/visual@1` envelope](../specs/visual-envelope.md) |
| `export RUN_DIR` | none | Publishes the envelope under `views/<run>/<digest>/visual.json` of the run's analysis store and prints the path. An existing export is not rewritten |
| `serve EXPORT_DIR` | `--assets DIR` (the packaged viewer, `daodan/assets/viewer`). `--port N` (`0`, a free port) | Serves the export and the map page on `127.0.0.1`, read-only. Prints `http://127.0.0.1:<port>/` and serves until interrupted |

Exit code 0.

### `daodan egress`

`daodan egress PROJECT…` (one or more project folders) prints the network requests that wait for an answer, as a
list of `{"tool", "project", "requests": [{"host", "port", "address", "network", "declared_in"}]}`. It answers none.
Exit code 0.

### `--dangerously-allow-all-hosts`

An option of `daodan snapshot write` and of `daodan resolve_edges MANIFEST --pass`, off by default. With it, every
network request of that one analysis is answered at once with no person: `once` for a public host, `no` for a
literal private, loopback, link-local or cloud-metadata address and for a `localhost` name. A name that resolves to
such an address is refused by the proxy. `snapshot write` hands the flag to
the background pass it starts.

- **Risk.** The egress proxy is what stops analysed code from sending data out. With the flag an install script, a
  build or a test of the project reaches any public host. Use it for corpora and benchmarks of known projects, never
  for a repository that is not trusted.
- **Limits.** The answers end with the analysis. Nothing is written to the project's kept answers or to the list of
  hosts open without asking. A host the project blocked stays blocked, and the proxy connects only to publicly
  routable addresses, at port 443 only (an apt archive's files at 80).
- **Record.** One warning line on stderr when the analysis starts. The journal beside the snapshot
  (`pipeline-events.jsonl`) carries a `warning` event at the start and one at the end, whose `answers` list each host
  with its answer and `"by": "flag"`.
- **Where it is not.** The App, the MCP tools and the environment have no such option. `daodan resolve_edges
  MANIFEST --engine NAME` refuses it unless a pass that is still running started that stage.

See the [ADR](../adr/2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md).

### `daodan egress_proxy`

`daodan egress_proxy [--ports DNS,HTTP,TLS,TUNNEL] [ALLOWED…]` runs the egress proxy alone until interrupted. It
listens on four ports: 53/udp for names, 80 for HTTP, 443 for TLS and 3128 for `CONNECT` tunnels. `--ports` names
four others, in that order, and `0` takes a free one; the first line it prints is `ready` and the four ports it took.
Each `ALLOWED` is a bare host, open for TLS at port 443 and for a tunnel to it, or `http://<host>` for the files of
an apt archive over HTTP at port 80; with none, no host is allowed. Every other plain HTTP request gets `403`. With
`DAODAN_ASK` set to a folder it holds a TLS connection or a tunnel request to any other host until an answer file
appears there, and without it refuses at once.

**Example.** `daodan egress_proxy registry.npmjs.org` runs on a machine at `10.0.0.1`. A second machine has no other
route and `nameserver 10.0.0.1` as its resolver. A program there that was told nothing reaches
`https://registry.npmjs.org`, and for any other host gets a TLS alert. A request for `http://registry.npmjs.org`
gets `403`.

The proxy is described in [Container & Egress](../architecture/services/container-and-egress.md#standalone-egress-proxy-egress_proxypy).

## Standalone modules

| Command | Arguments and options (default) | Effect | Exit codes |
|---|---|---|---|
| `daodan formats check` | none | Checks the register of the files step 1 collects against what the modules declare, the file formats, the Linguist catalogue and the language rules. Prints the problems on standard error, or `<catalogue file>: holds` | 0; 1 with problems |
| `daodan formats build` | `--gem FILE` (downloads the pinned github-linguist gem): a local `.gem`, verified by SHA-256 | Rebuilds `linguist-catalog.json`, then runs `check` | as `check` |
| `daodan formats criteria` | `--catalogue FILE` takes the scanner's part from the file `cli.mjs --inventory FILE` wrote; without it that part stays as it is. `--check` compares only | Writes `file-criteria.json`, [the register of the files step 1 collects](../../daodan/formats/README.md#changing-the-data), from what the modules declare. A wrong declaration or a rules-only export is refused before writing | 0; 1 with problems |
| `daodan secrets check` | none | Checks classification, source pins, register, catalog integrity and compilation offline, and writes Daodan's own variants and the overrides again from the register. Reports the number of Daodan secret identities and names the workflow that rebuilds the variants of the pinned catalogues | 0 or 1 on error |
| `daodan secrets build` | `--catalogue FILE` repeatable, `--report FILE` optional | Builds the [canonical secret catalog](../../daodan/secrets/README.md#maintenance) from verified upstream inputs and custom rules. The optional report lists skipped candidates and upstream placeholders | 0 or 1 on error |
| `daodan secrets classify PATH…` | one or more names or paths | Prints, per path, `kind` (`env_secret`, `env_example` or `none`), `pattern`, `env` and `example`. Reads names only | 0 |
| `daodan secrets` | no subcommand | Prints the help on standard error | 2 |
| `daodan ui check` | none | Checks the module's contract invariants. Prints `ok (stub: small UI model not wired)` | 0; 1 with problems |
| `daodan ui detect STACK` | `STACK`: a `stack.json`, a context packet JSON, or `-` for standard input. `--root DIR`. `--model-url URL` (`DAODAN_UI_MODEL_URL`, else no model). `--llama-bin FILE` and `--gguf FILE`, given together, start a temporary local `llama-server` | Prints the UI detection record. The packet reaches the model only through Daodan's secret check | 0; 2 on error |

## Delegated tasks

`daodan delegate TASK SOURCE [--root DIR] [--engine JSON] [--input | --prompt]`

| Argument or option | Default | Meaning |
|---|---|---|
| `TASK` | required | `commands`, `runnable`, `compose_services`, `hosts` or `stack_review` |
| `SOURCE` | required | A path ending in `.sqlite` is a snapshot's manifest: the input comes from the analysis's records and the record is kept beside it. Anything else is a JSON input file; `-` is standard input. `hosts` and `stack_review` take only a snapshot, without `--root` |
| `--root DIR` | none | The project folder against which a JSON input is read and checked |
| `--engine JSON` | `DAODAN_TASK_<TASK>`, then `DAODAN_TASK` | The engine setting for this call |
| `--input` | off | Print the task's input and ask nothing |
| `--prompt` | off | Print the texts of the task's first calls and ask nothing. Excludes `--input` |

Prints the task's record. Exit code 0; 2 on an unreadable source or an invalid value, with the message on standard
error as text.

## Tools the plugins call

These core modules have a command line that the skills of the plugins call. Each prints JSON unless its row says
text.

| Command | Subcommands and options (default) | Effect | Exit codes |
|---|---|---|---|
| `daodan review_guard --hook` | reads a PreToolUse event on standard input | Evaluates the event against the active review guard. A refusal prints its reason on standard error | 0 allowed; 2 blocked |
| `daodan review_guard write` | `--out FILE`, `--root DIR`, `--writable DIR` (repeatable), all required. `--forbid PATH` and `--forbid-glob PATTERN` (repeatable) | Scans the target with the secret check and writes an active guard file. Prints `out`, `forbidden`, `secretlint`, `secretlint_flagged` | 0 |
| `daodan review_guard close` | `--guard FILE` (required) | Deactivates a guard file | 0 |
| `daodan review_guard` | no subcommand | Prints the help on standard error | 2 |
| `daodan modules build MANIFEST` | `--check`: report only. `--force`: rebuild even when fresh | Derives `modules.json` and `modules.md` beside the manifest | 0 when the graph ends `fresh`, else 1; 2 on error |
| `daodan modules query MANIFEST NAME` | `--limit N` (`10`) | The candidates for a module name, alias or path | 0; 2 on error |
| `daodan modules brief MANIFEST` | `--symbol-limit N` (`2000`) | What a model needs before it proposes modules | 0; 2 on error |
| `daodan modules propose MANIFEST PROPOSALS` | `PROPOSALS`: a JSON file (a list or `{"modules": […]}`) or `-`. `--replace`: drop earlier proposals first | Validates and records proposals, then rebuilds | 0; 2 on error |
| `daodan source_reader outline MANIFEST` | `--path PATH`. `--pattern TEXT`. `--limit N` (`100`) | Symbol metadata of the snapshot, without reading sources | 0; 1 when gated or withheld by masking; 2 on error |
| `daodan source_reader graph MANIFEST` | `--path PATH` (repeatable). `--hops 1\|2\|3` (`2`). `--limit N` (`100`). `--engine-store FILE` | Verified call and import links | as `outline` |
| `daodan source_reader read MANIFEST` | one of `--path PATH` or `--requests FILE`. `--symbol NAME` (repeatable). `--lines RANGE` (repeatable). `--full` | Source blocks verified against the snapshot. Even `--full` withholds [private environment assignments](../architecture/services/secrets-and-masking.md#environment-files-by-name) | as `outline` |
| `daodan flows links\|trace\|units\|candidates\|shapes\|paths\|wrappers MANIFEST` | All: `--rules FILE` (the rules recorded beside the snapshot). `candidates`, `shapes`, `paths`: `--offset N` (`0`), `--limit N` (`20`, 1 to 1000). `paths`: one of `--id ID`, `--decision FILE`, `--about NAME`, `--next`, `--effects`. `units`: `--perimeter PATH` (required, repeatable), `--limit N` (`120000`), `--share N`. `trace`: one of `--from NODE`, `--to NODE`, `--through NODE` (required); `--boundary VALUE` (repeatable); `--level codice\|moduli\|dati\|persone` (`codice`) | The links of a snapshot from its link rules, one flow, the units for workers, and the pages of entry candidates, unknown forms and path cards | 0; 1 when gated, or when `candidates`, `shapes` or `paths` answers with `status` `refused` |
| `daodan composition catalog` | `--out FILE` (required). Common: `--plugin-root DIR` (`daodan/review`) | Writes the review catalog | 0 |
| `daodan composition bind` | `--roster FILE`, `--bindings FILE`, `--out FILE` (all required) | Binds a roster's jobs to roles | 0; 1 when a job stays unbound; 2 on error |
| `daodan composition estimate` | `--prepared FILE` (required) | Estimates the tokens of a prepared roster | 0; 2 on error |
| `daodan composition account` | `--prepared FILE`, `--out FILE` (required) | Accounts the coverage of a review | 0; 2 on error |
| `daodan review_roster compute` | `--shape light\|branch`, `--diff FILE`, `--out FILE` (required). `--kind changeset\|plan\|spec\|doc` (`changeset`). `--id ID`. `--stage NAME`. `--numstat FILE` (plain or `-z`). `--impact FILE`. `--technologies FILE`. `--files FILE`. [`--dependency-maps BASE CANDIDATE`](../architecture/services/review.md#dependency-changes) takes two SQLite snapshot paths matching the locators in the context. `--passive-map CANDIDATE` reads stored alerts from the candidate SQLite snapshot. `--context FILE`. `--rigor quick\|standard\|deep`. `--deeper` | Computes the roster of a review | 0 success, 2 invalid input |
| `daodan review_roster check` | `--roster PREPARED-REVIEW.json --dispatch DISPATCH.json`. Supply `{"jobs": […], "critic": bool}` with the full queued jobs. The optional `roles` summary lists unique identities. | Checks every bound assignment exactly once and the critic. A raw roster supports only role preflight (`dispatch_checked: false`). | 0 conforms, 1 mismatch, 2 input error |
| `daodan review_experience brief` | `--project DIR`, `--roster FILE`, `--out FILE` (required). `--form-after N` (`3`) | Writes the active facts of a prepared roster's jobs. Prints `facts` (a count) and `gaps` | 0; 2 when `--out` is refused; 1 on any other error, as text on standard error |
| `daodan review_experience record` | `--project DIR`, `--run-id ID`, `--review-id ID` (required). `--form-after N` (`3`) | Appends the outcome rows of one review | 0; 1 on error, as text on standard error |
| `daodan review_html render RESULTS…` | `--out FILE` (required). `--root DIR`. `--title TEXT` (`Review findings`) | Renders result files as one HTML page. Prints `output_path`, `findings`, `gaps` | 0; 1 on error |
| `daodan semantic_map MANIFEST` | `--cards-path FILE`. `--path PATH` (repeatable). `--out FILE`. `--engine-store FILE` | Renders the semantic map and prints `output`, `provenance`, `coverage`, `llm_calls` | 0; 1 on error |
| `daodan embedding_worker` | `--request FILE`, `--report-out FILE` (required). `--runtime-python FILE` (the running interpreter) | Runs one embedding request and writes its report | 0; 1 on failure |
| `daodan analyze_file` | `-f, --file FILE` (required). `-s, --symbol NAME`. `-o, --output-format json\|markdown\|summary` (`summary`). `-u, --find-usages`. `--project-root DIR` (`.`). `--snapshot FILE` | Classification, structure and optional usage lookup of one source file, as text unless `-o json` | 0; 2 without `--file` |
| `daodan rewrite_comments analyze\|rewrite\|scan\|report\|standards` | `analyze FILE`: `-r, --report`, `--json`, `-i, --issues-only`. `rewrite FILE`: `-o, --output FILE`, `-a, --apply` (dry run), `-b, --backup`. `scan DIR`: `-r, --recursive`, `-i, --issues-only`, `--json`. `report DIR`: `-o, --output FILE` (`comment_health.md`), `-r, --recursive` (on). `--version` | Analyzes or rewrites the comments of source files, as text unless `--json` | 0, also with no subcommand (prints the help); 1 on error |
| `daodan doc_review scan\|validate-links\|validate-markers\|verify\|update-indexes\|full-maintenance` | Common: `--base-path DIR` (`.`). `scan`, `validate-links`, `validate-markers`, `update-indexes`, `full-maintenance`: `-p, --path DIR` (`docs/`). `scan`, `full-maintenance`: `-o, --output FILE`. `validate-links`: `--fix`, `--dry-run`. `verify`: `-d, --doc FILE`, `-s, --source FILE` (required). `update-indexes`: `--search-index FILE`, `--by-domain FILE`, `--dry-run`. `full-maintenance`: `--auto-fix`, `--dry-run` | Reviews the documentation of an analysed project; prints a log as text | 0; 1 with no subcommand (prints the help) or on error |
| `daodan comment_rewriter FILE` | none | Prints a comment report of one file as text | 1 with no argument or on error |
| `daodan usage_finder SYMBOL [SOURCE_FILE]` | `SOURCE_FILE` (`.`) | Prints up to 20 usages of a symbol under the current folder | 1 with no argument |
| `daodan ast_parser FILE` | none | Prints the classes, functions, imports and constants of one file | 1 with no argument; 2 when the file is missing |
| `daodan classifier FILE` | none | Prints the classification of one file as text | 1 with no argument; 2 when the file is missing |

## Development tools

These read and write Daodan's own data. None reads an analysed project.

| Command | Arguments and options (default) | Effect | Exit codes |
|---|---|---|---|
| `daodan resolve_edges MANIFEST --pass` | `--run-commands none\|preselected\|chosen` (`chosen` uses saved choices or preselection). `--report-out FILE` (`engine-report.json` beside the manifest). `--dangerously-allow-all-hosts`: see [above](#--dangerously-allow-all-hosts) | Runs the whole pipeline on the snapshot in the foreground, as the background pass does. Prints `available`, `languages`, `assembly` | 0; 1 when the pipeline or the assembly failed, or the snapshot has languages and the pass was not available; 2 when the manifest is missing |
| `daodan resolve_edges MANIFEST --engine NAME` | `--engine NAME`: one analyzer of the pass. `--out FILE` (`engine-edges.sqlite` beside the manifest). `--report-out FILE`. `--compact`: a summary in place of the full report | Runs one analyzer and prints its report | 0 when the analyzer was available, else 1; 2 when the manifest is missing |
| `daodan pipeline_tree build` | none | Writes `viewer/pipeline/data.ts`, the tree of the pipeline read from the code's own declarations, then checks it | 0; 1 with problems |
| `daodan pipeline_tree check` | none | Says where the declarations and the written tree disagree; prints `data.ts: holds` when they agree | 0; 1 with problems |
| `daodan registry_build build` | `--out FILE` (required). `--cache DIR` (`~/.cache/daodan/registry-build`). `--additions FILE` (`registry-additions.json` in Daodan's data) | Builds the registry of external services from the public catalogues. Prints `<n> entries -> FILE` | 0; 1 on a gap |
| `daodan registry_build check FILE` | `--additions FILE` (as `build`) | Checks a registry and the marks beside it. Prints the problems or `ok` | 0; 1 with problems |
| `daodan registry_build marks` | `--registry FILE` (`service-registry.json` in Daodan's data). `--additions FILE`. `--cache DIR` | Sets the marks of the registry's entries | 0; 1 with problems |
| `daodan registry_build add-mark ID FILE` | one of `--url URL` or `--own` (required). `--terms URL`. `--registry FILE`. `--additions FILE` | Adds one mark from an SVG file | 0; 1 when refused |
| `daodan registry_build add-package-mark ID ARCHIVE` | `--url URL`, `--member PATH`, `--terms URL` (required). `--registry FILE`. `--additions FILE` | Adds one mark from an SVG inside a package archive | 0; 1 when refused |
| `daodan registry_build sync-additions SOURCE` | `--registry FILE`. `--additions FILE` | Syncs the additions from a JSON file. Prints `<n> entries -> FILE` | 0; 1 with problems |
