# Cross-cutting · Secrets and masking

[← Container and egress](container-and-egress.md) · [L3 · Run an analysis](../../README.md#shared-services) · [Safety model →](../../overview/safety-model.md)

> **Contract:** [Pipeline contract](../../specs/pipeline-contract.md#common-services) ·
> **Decisions:** [no file left out, Secretlint where a text leaves](../../adr/2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md),
> [one rule for environment files](../../adr/2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md) ·
> **Related:** [`daodan.secrets`](../../../daodan/secrets/README.md) · [Container and egress](container-and-egress.md) ·
> [AI touchpoints](ai-touchpoints.md) · [Glossary](../../concepts/glossary.md)

## Responsibility

Keep a secret of the analysed project from leaving Daodan in clear text. No file is left out of the snapshot, the
map or the container copy for its name or its content; three mechanisms guard what leaves, and no other rule:

- A name rule identifies environment files (`.env` and its relatives) and published examples.
- A container step substitutes placeholders for private values, restores selected inputs for the authorised
  operation and masks values in what a run keeps.
- Secretlint checks every guarded text that leaves for a model, an MCP client or a persisted context artifact.

## Contract

- **Reads:** file names, the tracked environment files inside a reader container, and each outgoing text.
- **Writes:** no artifact of its own. It rewrites the container copy, a run's kept logs and outputs, and the outgoing
  text. Private environment values live only in the run. The user's local cache holds resolved
  public examples for display.
- **Guarantees:**
  - `daodan.secrets` opens no file and forbids none; it imports nothing from `daodan.core`.
  - When Secretlint is missing, times out, fails or answers what cannot be read, `secret_mask.masked` raises `Gap` and
    the caller sends or writes nothing.
  - A masked tool result keeps its JSON shape and gains `masked_secrets: <n>`; one that masking would break becomes
    `{status: withheld}` (`secret_mask.tool_result`).
  - A run whose environment reader does not answer does not start (`container.dotenv_answer` raises `RuntimeError`).

### Contract departures

The [pipeline contract](../../specs/pipeline-contract.md#common-services) puts masking in front of every text that
leaves. The channels marked unmasked or unchecked in [Secretlint boundary](#secretlint-boundary) do not pass through
it. File texts are stored unscanned in `manifest.sqlite` and `retrieval.sqlite`: the scan before a text enters the
graph, point 4 of the
[decision](../../adr/2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md), is not
built.

## Mechanics

### Environment files by name

`daodan/secrets/__init__.py` classifies a bare file name (`classify`, `is_env_file`, `is_env_example`,
`filter_env_paths`, `find_env_shell`). `ENV_PATTERNS` is the list in `daodan/secrets/data/secret-files.json` (`.env`,
`.env.*`, `.env-*`, `.env_*`, `.flaskenv`, `.flaskenv.*`) plus the names and extensions of Linguist's `Dotenv` entry
(`daodan.formats`), which adds `*.env`. A file is an example when the deciding segment of its name is `example`,
`sample`, `template` or `dist`. The snapshot records the file (`source_files.is_inventory_path`).

`secret_mask.read_env` reads confined bytes once. `scan_env` neutralises inline disable directives and checks
the whole file before parsing or selecting lines. Command discovery checks the Git-tracked files and Kiri
checks the files in its copy perimeter. Only a verified example supplies text to command tasks, UI detection,
a Compose fallback or defaults in the App. The display cache is checked against the current file before use.
One finding withholds the whole example because another assignment can interpolate the flagged value.
Invalid UTF-8 and files beyond the reader's size limit yield no defaults. The scanner's diagnostics stay
private because they may quote the input.

The source reader keeps the verified hash and numbered lines of a private, flagged or unchecked file but
withholds the text and adds a note. This also applies to the CLI, MCP and source blocks for the model.
Search rebuilds older indexes on refresh. A file that fails verification leaves other files searchable.

### Container environment protection and output masking

1. **Copy.** `container.copy_perimeter` (`carried`) tars every file the perimeter walks and every file Git tracks,
   whatever its name. What Git ignores stays out. A failed check of a private environment file stops the copy.
   A flagged or unchecked example keeps its path with an empty body and a gap. The result names the environment
   files passed to the reader (`dotenv`) and other tracked files (`published`).
2. **Reader.** `dotenv_values` runs `RESOLVE` in Daodan's `PROXY_IMAGE` with networking disabled, user
   `65532`, 256 MiB and a limit of 64 processes. `compose_env.read` passes one temporary service per file to
   the pinned Docker Compose binary. Its `config --format json` command resolves each `env_file` with
   `compose-go/dotenv`. Daodan supplies the model, an empty project environment file and a clean process
   environment. Compose can resolve its own project name (`daodan`), the isolated `DOCKER_CONFIG` directory
   (`docker`) and, on Windows, `SystemRoot` before variables in the file. No project Compose file is loaded.
   On the host, only published examples go to this reader. A full analysis caches their resolved
   values for display in the user's local command cache, outside the shared project. The plan reads
   this cache by project, Compose version and file digest. A missing or stale entry produces a gap
   without downloading or launching Compose. Execution resolves the project files independently.
   If Compose rejects the batch, the reader first reads an empty control file: a refusal of that is
   the environment's and stops the run as an unavailable reader. It then checks the private files
   together and isolates rejected published examples by bisection. A rejected private file stops the run before project commands start. A rejected
   example gets a gap naming its path and contributes no variables. Pre-map commands see an empty file
   for that example. Ordinary runs keep its published contents. Gaps omit Compose diagnostics, which may
   contain private values.
3. **Placeholders.** `dotenv_copy` replaces non-example environment files in the private run archive before
   preparation, including Node restores and BuildKit image builds. Each resolved key gets
   `./daodan-dotenv-<file hex>-<name hex>`. Empty values stay empty. Only the blind pre-map and the Dockerfile
   helper retain boolean words and numbers of up to five digits for structural fields such as ports.
4. **Blind commands.** Pre-map commands receive placeholders even for examples. Without services or
   `dotenv_env`, the isolated reader returns only the replacement texts. Other runs also receive the resolved
   variables and the values found in other tracked files for masking and service configuration. Only
   `run_commands(values=True)` gives the Dockerfile helper a private file of values at
   `/daodan/state/dotenv-values.json` outside the checkout. The run discards its temporary archive on exit.
5. **Masks.** `secret()` selects values of private files that no other tracked file holds and the values a person
   typed (`secret_env`). A private file flagged by Secretlint keeps its masks even when another tracked file
   repeats a value. `masker` replaces each, as an exact string, with `[<file>:<name>]`: values of
   four characters or more anywhere, shorter ones only as whole words, `UNMASKED` values never. `mask_file` masks a
   phase's log once the phase returns; `scrubbed` masks `.log`, `.txt` and `.json` outputs and printed streams and
   deletes any other output whose bytes hold a value; `mask_row` masks the `cause` and `commit_failed` fields of a
   row.
6. **Queries the browser sent.** `masker` knows environment values only and runs on the host after the copy. Inside
   the container `explore.cjs` keeps the queries its browser context asked for, popups included, and writes each,
   wherever it appears in a string of `explore-<n>.json`, in `between_error`, in the driver's own failure and in
   `app-<n>.log`, as `?[query]`. Each query is replaced as written, longest first, before the driver shortens a
   text. A query the application prints decoded, without its `?` or cut stays as written. `app-<n>.json` holds the app's output only when the start failed, before any visit.
7. **Private command inputs.** `exported` resolves named process inputs and allows a wildcard only for examples.
   `dotenv_env` and locally typed `secret_env` reach execution as engine `-e` arguments. A Dockerfile stage grants
   its build arguments separately through `prepare_dotenv`. Each service gets its declared references through
   `filled`. When the app itself is an image, only its service gets the start inputs. A selected file must
   have a bind mount. A service needed before the start cannot receive the app's private start inputs.

### Reading a private file at start

The local command choice accepts `"file_env": {".env": ["DATABASE_URL"]}`. Paths are relative to the project,
even for a nested module. A key selected for a file suppresses implicit process defaults from examples and
CI. A separate `env` choice can set the same key in the process. The application loader applies its own
precedence. Both choices are covered by local approval of the command selection. The graphical selector
currently edits only process variables.

Inside the offline reader, Daodan uses the [python-dotenv 1.2.2 parser](https://github.com/theskumar/python-dotenv/blob/v1.2.2/src/dotenv/parser.py)
from a SHA-256 verified wheel to retain original assignments in order, without comments. Compose resolves
the subset again. Missing keys, duplicate assignments of a selected key, ambiguous syntax or a change to the
selected values stop delivery. The project's loader reads the file in Kiri.

With private start inputs each module runs in a separate disposable copy. The build and tests finish before
delivery. An offline helper checks the destination in the private work volume and replaces the placeholder
file. Without preparation, the execution archive contains the selection directly. The shared Node restore
and prepared images receive only placeholders. Run cleanup removes temporary archives, containers and volumes
on exit or cancellation. The short-value limits of the output masks still apply.

Private test inputs belong to the approved suite and its arguments. Changing the command requires a new
choice. The observer can run that suite separately. Shared pre-start verification cannot isolate one suite's
inputs, so it stops the affected module with a cause. BuildKit test stages reject private test inputs at selection.

### Secretlint boundary

`secret_mask.py` runs Secretlint `14.0.1` (`VERSION`), downloaded once into Daodan's shared tool folder and checked
against the release's SHA-256 (`executable`). Each text is one process: Daodan's configuration with the recommended
preset alone (`daodan/data/secretlintrc.json`), the text on standard input under a bare file name, the tool's own
folder as working directory, no `BUN_*`, `NODE_*` or `DEBUG` variable, 120 s limit. `_mask` replaces each reported
range with `*` and keeps line breaks. `tool_result`, `scan_texts` and `scan_env` neutralise `secretlint-disable` directives
(`_neutralize_directives`), so project text cannot switch the scanner off.

| Boundary | Guard | Where |
|---|---|---|
| App prompts and follow-up prompts | masked, fail-closed | `llm_orchestrator.mask_prompt` in `App._engage` and `run_task` |
| Delegated task calls | masked, else gap `box_prompt_withheld` | `delegated_tasks._masked` |
| UI detection prompt in the pipeline | masked, else gap `ui_model_error` | `ui_context._EngineUIModel` |
| MCP tool results, errors, `daodan://project/live` | masked, else `{status: withheld}` | `mcp_server._invoke` |
| Persisted context packets | masked, else `ValueError` | `context_packet.persist_packet` |
| `source_reader` command line | masked, else exit `1` with `{status: withheld}` | `source_reader.main` |
| Rendered and multi-directory Kubernetes ConfigMaps | compared before masking, then checked together per reader. A failed check withholds the maps and their line references and records a gap | `premap.profiles._result` |
| Explorer entity addresses and observed screen paths | masked before display or use as screen references. A failed check withholds the affected addresses or observations | `visual.sanitize_address`, `visual._page_keys` |
| Reads during a `senior-review` session | flagged files are blocked, not masked | `review_guard.evaluate`, `scan_target` |
| Source lines cited in the review page | masked, directives not neutralised | `review_html.source_lines` |
| Standalone `daodan ui detect` and other text served by explorer HTTP routes | no response-wide scan | `daodan/ui/remote_model.py`, `visual.live_routes` |
| Text given to the local embedding encoder | unmasked, stays on the machine | `embedding_worker.py` |
| `daodan delegate --input`/`--prompt`, `daodan snapshot edit-impact`, `daodan modules brief` | unmasked | command-line output |
| `pipeline-events.jsonl`, `container-runs.jsonl`, `.daodan` and its export | at most the container masks | on disk |
| The assistant's own Read, Grep and Bash tools | outside Daodan | host session |

## Gaps

| Kind | Cause |
|---|---|
| `mask_partial` | a short, boolean or numeric environment value that the masks leave or match only as a whole word (`container.partial`) |
| `output_withheld` | a non-text output held a masked value and was deleted (`container.scrubbed`) |
| `link_outside` | a tracked link or a path through a link leaves the project and stays out of the copy (`container.carried`) |

`box_prompt_withheld` and `ui_model_error`, raised when Secretlint cannot check a prompt, belong to
[AI touchpoints](ai-touchpoints.md). Kinds are defined in the [gap-kind reference](../../reference/gap-kinds.md).

### Known secret holes

Accepted limits, kept under
[this decision](../../adr/2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md).
Isolation limits of the container are in [Container and egress](container-and-egress.md).

| Hole | Severity | Where | Smallest fix |
|---|---|---|---|
| File texts are indexed unscanned; a secret is guarded only where a text leaves | high | `source_files.iter_walked`, `retrieval._documents` | scan before a text enters the graph |
| A password the project chose (`POSTGRES_PASSWORD=changethis`) is no format of the preset and passes | medium | `daodan/data/secretlintrc.json` | a rule for generic `key=value` passwords |
| `dotenv_env` and `secret_env` reach every proxied phase as `-e`, visible in the host's process list while the container lives | medium | `container.exported`, `run_once` | scope them to the phases that declare them; pass a `0600` environment file |
| Example environment files are public: their values enter plans (`hidden: False`) and no mask | medium | `secrets._is_env_example_lower`, `dynamic._example_files` | scan example values before planning |
| A service image filled from a tracked value is pulled by the engine, which sends the value to that registry | medium | `container.filled`, `pin` | refuse such an image with a gap |
| Masks match exact strings only: encoded or split forms, a row's `command` and a failed service's `pinned` image stay; the log of a phase stays unmasked when the run is interrupted before the phase returns | medium | `container.masker`, `mask_row`, `unstarted`, `hidden` in `run_once` | mask in `finally`; pass `pinned` through the mask |
| `.daodan` stores node names and descriptions and a command's `argv` with no Secretlint pass, and export copies the file as is | medium | `project_rows.from_envelope`, `commands.entry`, `project_file.copy` | scan free-text columns on export |
| Standalone `daodan ui detect` sends its packet unmasked | medium | `daodan/ui/__init__.py` `main` | route it through `ui_context._EngineUIModel` |
| The review guard does not match Bash and an uncaught error ends the hook without blocking; `review_html` skips directive neutralisation and prints reviewer fields unmasked | medium | `review_guard.evaluate`, `plugins/senior-review/hooks/hooks.json`, `review_html.source_lines`, `article` | catch every exception and exit `2`; call `_neutralize_directives` first |
| `codebase-map` has no read guard: its confinement is prompt-level ([decision](../../adr/2026-09-03-confine-map-writes-through-prompts-and-role-contracts-not-hooks.md)) | medium | `plugins/codebase-map/policies/write-confinement.toml` | none while the decision stands |
| `daodan-dockerfile` holds every tracked value in a proxied container | low | `container.dotenv_copy`, `DOTENV_VALUES` | run the helper with `--network none` |
| Variable names of environment files are shown; values are not | low | `dynamic.variables_of` | none: intended |

## Handoffs

- [Container and egress](container-and-egress.md) runs the copy, the reader and the masks inside each run.
- [AI touchpoints](ai-touchpoints.md) lists every model call and says which boundary above guards it.
- [07 · `run_and_observe`](../steps/07-run-and-observe.md) plans environment variables with names shown and values
  withheld (`dynamic.variables_of`).
- [Safety model](../../overview/safety-model.md) gives the reader-level picture of the same chain;
  [MCP tools](../../reference/mcp-tools.md) are the results `mcp_server._invoke` masks.
