# Cross-cutting · Secrets and masking

[← Container and egress](container-and-egress.md) · [L3 · Run an analysis](../../README.md#shared-services) · [Safety model →](../../overview/safety-model.md)

> **Contract:** [Pipeline contract](../../specs/pipeline-contract.md#common-services) ·
> **Decision:** [environment files and masking](../../adr/2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md) ·
> **Examples:** [project settings in Kiri](../../reference/configuration.md#project-settings-in-kiri) ·
> **Related:** [`daodan.secrets`](../../../daodan/secrets/README.md) · [Container and egress](container-and-egress.md) ·
> [AI touchpoints](ai-touchpoints.md) · [Glossary](../../concepts/glossary.md)

## Responsibility

Daodan inventories files even when their names suggest secrets. It controls what a command receives and
what a reader can see.

- A name rule identifies environment files (`.env` and its relatives) and published examples.
- A container step substitutes placeholders for private values, restores selected inputs for the authorised
  operation and masks values in what a run keeps.
- The secret check reads every guarded text that leaves for a model, an MCP client or a persisted context artifact.

## Contract

- **Reads** file names, environment files within each consumer's scope, and outgoing text on guarded channels.
- **Writes** the private container copy, filtered logs and outputs, and masked responses. A local cache
  holds verified example defaults. The values the person entered and the files they supplied are in
  [the vault](../../reference/configuration.md#the-vault), encrypted. A
  [command choice](../../reference/configuration.md#project-settings-in-kiri) records references.

### Guarantees

- `daodan.secrets` classifies names without opening project files. It imports nothing from `daodan.core`.
- If the engine's rules cannot be loaded or a text cannot be read, `secret_mask.masked` raises `Gap`. The caller withholds the affected text.
- A masked tool result keeps its JSON shape and gains `masked_secrets: <n>`. If masking would break the
  shape, `secret_mask.tool_result` returns `{status: withheld}`.
- A run whose environment reader does not answer does not start (`container.dotenv_answer` raises `RuntimeError`).

### Contract departures

The [pipeline contract](../../specs/pipeline-contract.md#common-services) calls for masking all outgoing text.
The [boundary table](#secret-check-boundary) lists the exceptions. The environment file check covers a specific
set of files. A general scan before text enters the graph is still pending.

## Mechanics

### Environment files by name

**Example.** The repository holds `.env`, with the database address, and `.env.example`, with `PORT=8000`. An
assistant that asks Daodan for them reads the example as it is, and of `.env` only the line numbers. If the secret
check finds a key in the example, Daodan withholds that whole file, the port too.

`daodan/secrets/__init__.py` classifies a bare file name (`classify`, `is_env_file`, `is_env_example`,
`filter_env_paths`). `ENV_PATTERNS` is the list in `daodan/secrets/data/secret-files.json` (`.env`,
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

**Example.** Git tracks the shop's `.env`, and a build script prints its `DATABASE_URL`. It prints `./daodan-dotenv-…`
instead of the address, because the copy in the container holds a placeholder. The file on your disk does not change.
The app gets the real address only when you choose that key for its start.

**Example.** Git ignores the shop's `.env`, so the container does not get that file. An app that reads it can fail to
start there, although it starts on your computer. In the App you can type the variables it needs beside its start
command. Their values go in the vault, a file on this computer that only your password opens.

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
   helper retain boolean words and numbers of up to five digits for structural fields such as ports. A Compose
   service's command, which `compose_services` sends to a model, can hold one.
4. **Blind commands.** Pre-map commands receive placeholders even for examples. Without services or
   `dotenv_env`, the isolated reader returns only the replacement texts. Other runs also receive the resolved
   variables and the values found in other tracked files for masking and service configuration. Only
   `run_commands(values=True)` gives the Dockerfile helper a private file of values at
   `/daodan/state/dotenv-values.json` outside the checkout. The run discards its temporary archive on exit.
5. **Outputs.** A run with private inputs protects the private file values and any values the person
   entered. Otherwise `secret()` can omit a value repeated in another tracked file, except when the secret check
   flagged the private file. See [how Daodan checks a run's output](#how-daodan-checks-a-runs-output).
6. **Queries the browser sent.** `masker` knows environment values only and runs on the host after the copy. Inside
   the container `explore.cjs` keeps the queries its browser context asked for, popups included, and writes each,
   wherever it appears in a string of `explore-<n>.json`, in `between_error`, in the driver's own failure and in
   `app-<n>.log`, as `?[query]`. Each query is replaced as written, longest first, before the driver shortens a
   text. A query the application prints decoded, without its `?` or cut stays as written. `app-<n>.json` holds the app's output only when the start failed, before any visit.
7. **Private command inputs.** `exported` resolves named process inputs and allows a wildcard only for examples.
   `dotenv_env` and typed `secret_env` reach the container in an environment file (`environment_args`), because every
   program of the computer can read the words of a command. The file is in the memory of the engine's own system, read
   by its root alone, for as long as the engine creates the container (`cli`). The user and the password of a login go to
   the driver of the browser alone (`LOGIN_USER`, `LOGIN_PASSWORD`). A Dockerfile stage grants
   its build arguments separately through `prepare_dotenv`. Each service gets its declared references through
   `filled`. When the app itself is an image, only its service gets the start inputs. A selected file must
   have a bind mount. A service needed before the start cannot receive the app's private start inputs. A file the person
   [supplied for a path of the manifests](../../adr/2026-12-24-give-a-start-the-file-a-person-chooses-for-a-path-its-manifests-name.md)
   (`secret_files`) goes to the same two places: the app's service before it starts, or the execution after the build and
   the tests.

   **Example.** The person supplies `/keys/public.pem` for the shop's API. The build, the tests and the database beside the
   API do not see it. The API finds it at that path.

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
on exit or cancellation.

Private test inputs belong to the approved suite and its arguments. Changing the command requires a new
choice. The observer can run that suite separately. Shared pre-start verification cannot isolate one suite's
inputs, so it stops the affected module with a cause. BuildKit test stages reject private test inputs at selection.

### How Daodan checks a run's output

**Example.** The shop's tracked `.env` holds `PIN=4821`, and a test prints `order 4821 saved`. The log keeps
`order [.env:PIN] saved`. Daodan replaces the value wherever it appears, so here it also hides an order number that
has nothing to do with the PIN.

**Example.** The shop's page starts on port 8080, which the person read in the plan, and the tracked `.env` of another
service holds `PORT=8080`. The result says `http://localhost:8080/`, and `listening on 0.0.0.0:8080` in a log becomes
`listening on 0.0.0.0:[.env:PORT]`.

1. **Keep unfinished output private.** During a run with private values, Kiri's phase logs and extracted files
   stay in a temporary directory. Progress listeners receive the phase name immediately and the checked text
   when the phase finishes. Stopping a phase cannot publish its unfinished log. A run with no private value
   keeps its log there too until it is checked, but gives the listeners its chunks as they come: their one
   listener, `module_runtime.Progress`, keeps only Daodan's marks. A process that is killed (a shutdown, a crash,
   a stopped analysis) removes nothing itself: its temporary folder is named on the run's registry entry, and the
   next run's [`sweep`](container-and-egress.md) removes it. Until then the unchecked log is on disk, in a folder
   that only the same user reads. A file the person supplied is never written there: the copy reads it from an
   unnamed temporary file.
2. **Replace known values.** `container.masker` substitutes each non-empty literal, longest first, including
   PINs, booleans and matches inside words. A file value becomes `[.env:DATABASE_URL]`, a typed one
   `[user:PIN]`, a line of a supplied file `[file:/keys/public.pem:2]`. If several keys share a value the label lists all of them. The labels are inert text.
   Each value is replaced as given and also without the white space around it, under the same label: a value pasted
   with a space at its end is masked also where a program trimmed the line. The program still receives it as given.
   A start's own address (`localhost`, `127.0.0.1` or `[::1]` with the port, and its scheme if any) keeps the port that
   the plan showed before the approval (`shown_ports`). A private value that goes past the end of that address is replaced as always.
   The user of a login stays readable where the project's files or file names hold those letters, also inside a
   longer word (`in_project`: `ada` in `metadata`). The mask replaces inside words, so masked, `admin` would hide the
   `/admin` pages that the login is given for. The password never does.
   The command schema rejects model-supplied environment selections.
3. **Check the remainder.** `secret_mask.tool_result` runs on the substituted text. This includes log and
   command streams, diagnostic fields, commands, image references, names supplied by the program and decoded
   JSON. A JSON number or boolean that matches a private value becomes a string. The reader decodes UTF-8,
   UTF-16 and UTF-32 before substitution. It withholds malformed JSON. The records of Daodan's own driver are the
   exception ([below](#the-records-of-daodans-own-driver)). What every run and image build says is
   checked as well, with private values or not, as a token can come from an `.npmrc`, a Dockerfile `ARG` or a URL
   in an error (`container.RunOutput`): its phase records (`mask_row`), its phase, build and service logs, its
   result and its gaps. A run with no private value brings its files back as printed, its commands' streams among
   them: Daodan's readers parse them (a CI workflow as a line of JSON, whose `DATABASE_URL` the project's tests then
   get), and a mask would change what they read. A reader of the execution's log reads it before the check
   (`container.phase_reporting`): the runner its test and build markers, the progress reader how far a tool is, in
   numbers alone, `docker_build.sourced` the package sources
   an image names, whose URL with a user and password the check masks whole, its host too; the gap that names such
   a source is checked where it is recorded. What a pre-map or entry-point source says of them in its gaps is
   checked where the pre-map keeps it (`premap._run`), and what it or its run's setup quotes of an output is
   checked whole before it is cut (`analysis_services.quoted`), since a token cut in two is no longer read; the
   facts it states are not, except a tool's error in a row (see [the holes](#known-secret-holes)). The log's check
   costs about 4 s for the 64 MiB a phase may print: on the fake engine of `tests/test_codebase_map_container.py`,
   a run with no private value that prints 64 MiB took a median 4.55 s instead of 0.50 s without the check, one that
   prints 1 MiB 0.54 s as before, and one that brings back a 64 MiB output 0.75 s instead of 0.69 s (three
   interleaved runs each on a shared 4-core machine, 18 December 2026). Checking a 64 MiB log alone (`mask_row`)
   raises the peak memory of Daodan's process by 134 MiB when it finds nothing and by 454 MiB when it masks one
   token. The check runs in Daodan's process after the phase, so a real engine adds the same seconds to a longer run.
<a id="the-records-of-daodans-own-driver"></a>
   **The records of Daodan's own driver.** `explore-<n>.json` and `window-<n>.json` are written by Daodan's driver and
   checked against a schema on the host. When Daodan asked for the file by that exact name, a number, a boolean and a
   null in it stay as they are, and so does a key that is the driver's own: one the record's schema names, or one of
   the driver's other words (`app.EXPLORATION_WORDS`). Every text in it, and any other key, is replaced as everywhere
   (`container._driver_names`, `_redact`). A file of that name in a folder brought back whole is whatever a program
   wrote, and keeps the rule of every output.

   **Example.** The person answers `false` for `SHOP_DEBUG`. In the exploration's record the driver's `"login": false`
   and `"press_id": 2` stay, and a button named `Paga false` becomes `Paga [user:SHOP_DEBUG]`. Before, `false` became a
   string, the record no longer matched its schema and the whole exploration was dropped. A report the shop's own
   program wrote still gets `"paid": "[user:SHOP_DEBUG]"`.

   Limits. A response code the browser read is a number of the program's and stays in that record. A text the driver
   itself wrote is replaced like any other: with the value `es`, a control's state `pressed` becomes
   `pr[user:…]sed`. `startup-<n>.json` and `app-<n>.json` keep the rule of every output: the start's record is
   repaired afterwards (`runner.checked_json`), and a short value can still break a key of it.
4. **Publish only checked content.** Daodan can rewrite logs, text, printed streams and JSON. A private run
   withholds files it cannot edit safely, including binary files containing a known value. A failed check leaves
   `output_withheld` and suppresses the unchecked content, including scanner diagnostics. If a network
   request would disclose a private value, Daodan keeps it out of the approval list and refuses a held
   connection. It never grants access to a substituted address.

The runner reads its own test and build markers before masking can hide an index. It can ask for a
specific file such as `app-0.json` even if a private flag equals `0`. The archive must contain that
exact file. A hidden duration can be missing from a successful start's report, and a hidden port too when the
plan did not show it.

An image start runs in a container of its own. When it does not answer, `not_ready` ends with the last eight lines its
program printed, checked with the 192 before them (`container.log_end`). When its port never opens, the cause of
`app_not_started` ends with the last five. What a program that answered printed is not read, as it can hold what
its visitors sent.

An App error derived from a private run's outputs therefore reaches the model, graph, MCP and exported project
with the same references. One derived from another run's outputs is checked where it leaves for a model or an
MCP client, not where the graph or `.daodan` keeps it. Other data entering those destinations has its own checks.
Export copies the current project file without rescanning earlier analyses.

### Secret check boundary

**Example.** `config.yml` holds a key that the check recognises. An assistant asks Daodan for those lines and gets
them with asterisks in place of the key, and `masked_secrets: 1` says that one value is hidden. The file on your disk
still holds the key.

[Daodan's Python engine](../../../daodan/secrets/engine.py) loads the single
[secret catalog](../../../daodan/data/secret-patterns.json) offline. Each identity, such as `github.pat`,
can have several variants. The [maintenance procedure](../../../daodan/secrets/README.md#maintenance) covers
pinned sources, custom rules and promotion. Source attribution stays in the catalog. Findings expose
Daodan IDs. Project comments cannot disable a rule.

[Scoped literals](../../../daodan/secrets/README.md#named-configuration-settings) cover a limited set of
named assignments in environment files and YAML files (Compose, Kubernetes, CI) and specific Django, Flask, Maven
and Gradle settings. A `dotenv.*` finding identifies the purpose of the setting. The value alone may have no
identifiable issuer.

`_mask` replaces matched ranges with `*` in UTF-16 units and keeps line breaks. Rules scoped to paths
need the original path, including directories. Context packets check such files before slicing the
source into the numbered receipt and compact input, and the UI packet each file before it is cut. `tool_result` also checks individual named blocks,
including nested files. `scan_texts` checks each text under its own name. Diagnostics that may quote
input are withheld on failure. A configparser or PyYAML error about a manifest, or about the configuration
`tox config` prints, is said by its line number, never its text (`build_units.parse_error`).

A PKCS#12 key store (`.p12`, `.pfx`) is withheld whole, as no rule reads the private key it encrypts
([ADR](../../adr/2026-12-21-withhold-a-pkcs12-key-store-whole-and-name-what-stays-unread.md)). `secret_mask.key_store`
tells it by its first bytes, whatever its name. Of any other binary the check reads the text it holds in clear, and
its compressed or encrypted parts are a [known hole](#known-secret-holes). The snapshot records no file with the
extension of a store, so MCP and the prompts Daodan writes have no source of one.

| Boundary | Guard | Where |
|---|---|---|
| App prompts and follow-up prompts | masked, fail-closed | `llm_orchestrator.mask_prompt` in `App._engage` and `run_task` |
| Delegated task calls | each file checked whole under its own path before it is numbered, cut or quoted, then the prompt whole; else gap `box_prompt_withheld` | `commands._safe`, `delegated_tasks._masked` |
| UI detection prompt in the pipeline | each file checked whole under its own path before the packet cuts it, each snippet again under its path, then the prompt whole (`daodan.ui.masked_prompt`); else gap `ui_model_error` | `ui_context._EngineUIModel` |
| UI detection prompt of `daodan ui detect` | each snippet under its own path, then the prompt whole (`masked_prompt`), by the check `daodan ui` gives `daodan.ui` (`llm_orchestrator.mask_prompt`); without one (`python -m daodan.ui`) or when it fails, nothing is sent and the gap is `ui_model_error` | `RemoteModel.prompt` |
| MCP tool results, errors, `daodan://project/live` | masked, else `{status: withheld}` | `mcp_server._invoke` |
| Persisted context packets | masked, else `ValueError` | `context_packet.persist_packet` |
| `source_reader` command line | masked, else exit `1` with `{status: withheld}` | `source_reader.main` |
| Rendered and multi-directory Kubernetes ConfigMaps | compared before masking, then checked together per reader. Where a match runs past its value, each value is checked alone and one that cannot be masked in place is `<masked>`. A check that still finds something, or fails, withholds the maps and their line references and records a gap | `premap.profiles._checked` |
| Literal variables of the containers of Kubernetes manifests (`workload_containers`) | a value the detector finds or cannot check, the password of an address, and one whose variable or setting is named as a credential are left out; the name alone is kept | `secret_mask.credential` in `premap.profiles._container_env` |
| Explorer entity addresses and observed screen paths | masked before display or use as screen references. A failed check withholds the affected addresses or observations | `visual.sanitize_address`, `visual._page_keys` |
| Reads during a `senior-review` session | flagged files and PKCS#12 key stores are blocked, not masked; a link is checked under its own name and the name of the file it leads to, in one scan when the two differ only in their folders and no rule reads either for itself (a path through `..` or a linked folder) | `review_guard.evaluate`, `scan_target`, `_scan_read_live`, `secret_mask.masked` |
| Source lines cited in the review page | masked, with one scan per consecutive group of citations to the same file; an environment file is scanned like any other, under its own name and the name it is cited by (a link); no line of a PKCS#12 key store | `review_html.source_lines` |
| The review page's records: the reviewer's fields, other fields and the gaps | masked, one scan per page, after each secret the check of a cited file found (a named setting of a `.env` or Compose file among them) is masked wherever a record quotes it; a text the check cannot read is `Not shown` | `review_html.checked_records`, `secret_mask.masked` |
| Other text served by explorer HTTP routes | no response-wide scan | `visual.live_routes` |
| Text given to the local embedding encoder | unmasked, stays on the machine | `embedding_worker.py` |
| `daodan delegate --input`/`--prompt`, `daodan snapshot edit-impact`, `daodan modules brief` | unmasked | command-line output |
| What every Kiri run and image build says (phase records, phase, build and service logs, result and gaps), a private run's outputs and refused requests, and the graph, `.daodan` and exports that take them | masked; a private run replaces its known values first. Another run's outputs come back as printed, for the readers that parse them, and a reader of the execution's log reads it before the check (the runner's marks, the package sources of a Dockerfile's base image) | `container.RunOutput`, `phase`, `phase_reporting`, `scrubbed`, `mask_row`, `docker_build.sourced` |
| The gaps of a pre-map or entry-point source, why it failed, and a tool's error that one of its rows keeps | masked before the record keeps them, and an output they quote checked whole before it is cut; what the check cannot read is withheld | `premap._run`, `analysis_services.quoted` |
| Other event and project data | no general scan on storage or export | `pipeline-events.jsonl`, `project_file.copy` |
| The assistant's own Read, Grep and Bash tools | outside Daodan | host session |

## Gaps

| Kind | Cause |
|---|---|
| `output_withheld` | The secret check could not verify the output, a path was unsafe or the file could not be safely redacted |
| `link_outside` | a tracked link or a path through a link leaves the project and stays out of the copy (`container.carried`) |

`box_prompt_withheld` and `ui_model_error`, raised when the secret check cannot read a prompt, belong to
[AI touchpoints](ai-touchpoints.md). Kinds are defined in the [gap-kind reference](../../reference/gap-kinds.md).

### Known secret holes

Accepted limits, kept under
[this decision](../../adr/2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md).
Isolation limits of the container are in [Container and egress](container-and-egress.md).

The owner's rule of 15 December 2026 leaves arbitrary chosen passwords outside the guarantee. The container
handles environment files by name, with placeholders in its copy and masks in what the run keeps.
Outgoing text has the additional scoped checks above. Other passwords can still pass through unchanged.
Betterleaks's rule for `password = value`, with its own filters, reports 1,865 translation strings in ten projects
([`benchmarks/secret-detection`](../../../benchmarks/secret-detection/README.md)).

| Hole | Severity | Where | Smallest fix |
|---|---|---|---|
| Project text outside the environment file checks can still enter local indexes without a secret scan | high | `source_files.iter_walked`, `retrieval._documents` | scan before text enters the graph |
| Measured misses of the rules Daodan runs: a unique token followed by a character the widened suffix does not end it at (`\|`, `(`, `!`, `?` and the like; rules 26 and 41 of the benchmark end it at `<>&,)]}` and `:[{#@` too); a name-bound value (no prefix of its own) followed by anything but a quote, a space, `;` or `)`; eight documented formats no rule reads and a Discord webhook's ID, left beside its masked token (`tests/test_secrets_adversarial.py`, `KNOWN`); since Betterleaks 2.0.3, a curl header without quotes, a PostHog project key of 41 or 42 characters and the last of one of 44, an IBM Cloud key after a name Titus's rule does not read (`APP_IBM_API_KEY=`, `export TF_VAR_ibmcloud_api_key=`) and a Cohere, Pinecone or Endor Labs key after a name 2.0 no longer reads (`CO_API_KEY_PROD=`; `tests/test_secrets_catalog.py`, rule 29 of the benchmark) | medium | [the register](../../upstream-gaps.md#register-of-forks-and-gaps) | the fix upstream, then the release that holds it |
| Provider values read only near their provider's name or at some settings: Mailchimp's key far from `mailchimp`, a Mapbox secret token far from `mapbox` or holding `_` unless it has Mapbox's own shape (`sk.eyJ1Ijoi…` and a 16-byte signature, which Betterleaks 2.0.3 reads wherever it is), Twilio's auth token outside `.env` files and YAML's forms of rule 47 (at `twilio_auth_token`, in JSON, TOML, a Dockerfile or code), the AWS secret key in XML, a property list or code (`KNOWN` in `tests/test_secrets_adversarial.py`), Box's `clientSecret` and `developerToken` in Box's JSON configuration, whose names hold no `box`. Values no rule reads, each in at most one of the benchmark's 105 projects (rule 11): Brevo's `xsmtpsib-` SMTP key, Instagram's `IGAA` token (a known miss of the Stack Analyzer probes), Twilio's API key secret (no documented format), and on the review's extra corpus Ceph and Azure keys as base64 in a Kubernetes Secret's `data`, an unarmoured DER private key, a Cosmos DB key in a comment, a `whsec_` signing secret | medium | [the register](../../upstream-gaps.md#register-of-forks-and-gaps), [the benchmark](../../../benchmarks/secret-detection/README.md#local-corpus-comparison-on-17-december-2026) | a rule upstream, then the release that holds it |
| A connection string's password is read only in a `;` pair within 200 characters after `Data Source` or `Server` (rules 35 and 37 of the benchmark): a password before the server, after Npgsql's `Host=`, on a line of its own, in a quoted value, in pairs separated by a space or a comma, or one that starts with punctuation and holds `$`, `%`, `*` or `{` among its first four characters stays readable, and a value that holds a space is masked up to it. The password is masked alone, so one that is also the user name stays readable at `User ID=` or `Username=`, where Titus's rule masked the whole string: a chosen password in code, outside the owner's pact of 15 December 2026 (1 group of the benchmark's 80 projects, `voting-app`) (`test_what_the_connection_string_reader_leaves` in `tests/test_secrets_own_rules.py`) | medium | `connection-string-password` in `daodan/secrets/data/secret-rules.json`, [the register](../../upstream-gaps.md#register-of-forks-and-gaps) | a rule upstream that reads the pairs as the connection string syntax writes them |
| A random value without a digit at a named setting stays readable: `configured_literal` wants a digit, as Gitleaks's and Betterleaks's generic rules drop `^[a-zA-Z_.-]+$` (one 20-character base64url key in 30, 0.36 % of 32-character base62 ones). An entropy floor (rule 42 of the benchmark) masks it, but also the reference `settings.DB_PASSWORD` and two placeholders that Daodan's tests keep readable | medium | `checks.configured_literal`, `test_a_random_value_without_a_digit_is_masked_at_every_named_setting` | rule 42, if the owner accepts those masks; otherwise Betterleaks's token-efficiency filter (a BPE vocabulary), which tells a random value from a reference and which the engine does not run |
| Named settings are read in `.env`-family files and in a `.yaml` or `.yml` file's block map entry, `value:` entry and list item (rule 47 of the benchmark: Compose, Kubernetes, GitHub Actions, GitLab CI); a Dockerfile's `ENV`, JSON (`app.json`), TOML, YAML's flow collections (`{KEY: value}`, `[KEY=value]`), block scalars, explicit keys, anchors and tags, Kubernetes's `value:` before `name:` or after a comment or blank line, GitLab's `description:` before `value:`, Compose's `- KEY="value"` and `- KEY='value'`, a scalar on the line after its key or its `value:`, and YAML under another file name (`compose.yml.example`) stay readable, and a plain scalar that goes on over several lines is masked on its first line only: in them the benchmark's 105 projects hold 2 literals at a named setting's name, of 5 and 12 characters (JSON only translations of a label), none on the line after its key or its `value:` and none over several lines (PyYAML's composer, 18 December 2026) | medium | `patterns._dotenv_rule`, `FORMS`, `test_a_named_setting_outside_its_read_forms_is_a_known_gap`, `test_a_named_setting_s_plain_scalar_over_two_lines_is_a_known_gap` | another form, measured as rule 47 measured the YAML ones; or YAML read with PyYAML's composer, whose ranges go to the masker: rule 47's expressions read a text with a grammar, an exception to `AGENTS.md` open for the owner's decision (the comment beside `FORMS`) |
| A short chosen password at a named setting goes as written (the owner's rule of 10 December 2026): a named password is read from 20 characters, and at the database images' password names (`POSTGRES_PASSWORD`, `MYSQL_ROOT_PASSWORD`, `MYSQL_PASSWORD`, `MARIADB_ROOT_PASSWORD`, `MARIADB_PASSWORD`) the benchmark's 105 projects hold 220 literals of 4 to 17, 219 in the forms Daodan reads | medium | `dotenv-password-env` in `secret-rules.json`, `test_a_short_chosen_database_password_goes_as_written` | none while the owner's rule holds |
| Database URLs no rule Daodan runs reads: a JDBC password in the query (`?password=`: Kingfisher's rule is refused by RE2, Titus's `kingfisher.jdbc.2` waits for the owner since it masks a sample password of Kingfisher's negatives) and a Redis URL with an empty user (`redis://:…@`: Titus's `np.redis.1` misses its own example, Betterleaks's `generic-credential-uri` stays under `except`): `kingfisher.jdbc.2` would add no finding on the benchmark's 105 projects, and the Redis form holds a literal in 3 of them | medium | `test_database_urls_left_to_the_owner_or_under_except_are_a_known_gap`, [the register](../../upstream-gaps.md#register-of-forks-and-gaps) | the owner's choice on `kingfisher.jdbc.2`; Titus's fix of `np.redis.1` |
| Names, scopes and forms no rule Daodan runs reads (some only the generic rules under `except`) and that hold a literal in fewer than 2 of the benchmark's 105 projects (rule 49): `MSSQL_SA_PASSWORD`, `SA_PASSWORD`, `MONGO_INITDB_ROOT_PASSWORD` and `mssql://` 1 each (Microsoft documents `SA_PASSWORD` as the deprecated name of `MSSQL_SA_PASSWORD`: 2 projects by setting, the owner's call); `ORACLE_PWD`, `PGPASSWORD`, `CLICKHOUSE_PASSWORD`, `DOCKER_INFLUXDB_INIT_PASSWORD`, `FLASK_SECRET_KEY`, `HCAPTCHA_SECRET`, `SANITY_AUTH_TOKEN`, `X_BEARER_TOKEN` and the like, Django's `SECRET_KEY` in a settings package, Prisma's `sqlserver://`, a NATS seed, a BIP-39 phrase outside an environment file, a Polkadot seed, a Solana `id.json`, `.npmrc`'s `_auth` and `_password` and containerd's registry password 0 | low | `test_names_and_scopes_without_two_projects_are_a_known_gap`, `test_wallet_registry_and_connection_forms_without_a_rule_are_a_known_gap` | rule 49 once a second project holds one |
| Documented forms no shipped rule reads, measured on 18 December 2026: 59 named settings and files (`PGPASSWORD`, `requirepass`, RabbitMQ's `default_pass`, `AWS_SESSION_TOKEN`, Azure Storage's `AZURE_STORAGE_SAS_TOKEN`, Tauri's updater key, Redwood's `SESSION_SECRET`, Hibernate's connection password and more), a password outside a URL's `user:password@` (libpq keywords, `.pgpass`, a JDBC query or Teradata's `PASSWORD=` property, an ODBC `PWD=` without braces), nine URL schemes and DSNs the URL rules do not read (`mariadb://`, `cockroachdb://`, `nats://`, node-mssql's `mssql://`, Oracle's Easy Connect and more), a header outside a curl command, `curl -u`, nine documented token shapes and five keys in a URL or its path. Titus `kingfisher.jdbc.1` misreads an Azure SQL JDBC URL: it masks the server and the user, also when a placeholder stands for the password, which `kingfisher.jdbc.3` masks. A chosen password in code stays outside the owner's pact (`outside_probes`) | medium | [the Stack Analyzer review](../../../benchmarks/secret-detection/README.md#coverage-claims-and-their-proof-18-december-2026) | name each setting where its tool documents it; re-measure Titus `np.http.2` and Betterleaks `curl-auth-user` and `generic-credential-uri` with a path scope under a decision rule; report the JDBC misread upstream ([upstream gaps](../../upstream-gaps.md)) |
| A run with no private value brings its files back as printed, for the readers that parse them: the facts a pre-map or entry-point source states from them (a CI's `DATABASE_URL`, which the project's tests then get) enter the pre-map record, the graph and `.daodan` unchecked, and are checked only where they leave for a model or an MCP client; the source's gaps are checked (`premap._run`) | medium | `container.fetch`, `premap._run` | check the facts' free text where `.daodan` keeps it, leaving the values Daodan gives back to the project's commands as written |
| The causes, gaps and names that steps 4, 5 and 7 take from a tool's output, a log or the source are shortened before any check, by the script in the container or on the host. No rule reads a token cut in two ([an example](../analysis-playbook.md#what-belongs-to-an-adapter)): its part stays in the records and the App, and in what leaves for a model or an MCP client. Of `scheme://user:password@host` cut before the `@`, the whole password stays | medium | [the list](../../backlog.md#6-soluzioni-provvisorie-da-sostituire-con-quella-pulita) | pass the whole text through `analysis_services.quoted` before it is shortened, as the entry-point sources and the setup of their run do |
| A part of a user name, password or token written in an address stays in the local address record, and one that reads as a host can reach the flows. The [address reader](../steps/06-find-entry-points.md#candidate-addresses) misses the `@` that follows in three cases. A call, a condition, an assignment or another operator joins the strings (`join`, `concat!`, `+=`, `<<`, `%`), or a call holds the string of the `@` (`str("@…")`). The `@` is a character or an escape (`'@'`, `\x40`), or stands in a string of a form the reader does not read (a heredoc, C#'s `@"…"`). Before the `@` come 20 strings or more, a `/`, `?` or `#`, a blank, a double quote, a backtick, an angle bracket or an escape such as `\n` or `\"`. A name or a token alone, or a password of up to five digits, then reads as a host and its port. The same happens in code written inside a string (`"url = 'https://…' + '@git.example.org'"`). The reader takes the `@` for a part of the path after a user name with a dot and a slash (`oracle://shop.admin/…@db.example.org`) and after another host (`https://proxy.example.org/admin:…@db.example.org`). A signature in the path stays (`BlobEndpoint=https://shop.blob.core.windows.net/;SharedAccessSignature=…`), and so does an address after a credential's name and a colon (`token: https://hooks.example.org/…`) or on the lines after the first of a list (`webhook_secret = [`, `WEBHOOK_SECRET=https://hooks.example.org/…,`). The secret check still reads the line | low | `address_sites._strings`, `test_a_secret_in_these_forms_of_an_address_is_a_known_gap` | read the calls that join strings as the operators are read, once a project holds a secret there |
| A run with no private value gives its live chunks to the progress reader before the check (the reader keeps Daodan's marks, how far a tool is in numbers alone and a tool's version of at most 60 characters among them), and keeps a log cut at its 64 MiB limit, where a token cut in two can go unrecognised | low | `container.phase`, `module_runtime.Progress` | check a mark's version before it is reported; withhold the cut line |
| A PEM private key in base64 wrapped over lines goes as written, in a Kubernetes Secret written as a block scalar for one: the engine decodes each line alone, so the header and the body of the key never meet. On one line it is masked | high | `test_a_pem_key_in_base64_wrapped_over_lines_is_a_known_gap`, `engine._decoded_runs` | decode the lines of one block together, once measured on two projects |
| A key in a binary form of its own, or cut by one: a .NET strong-name key (`.snk`), which holds a private key in clear, and a Google API key in a binary property list, whose next byte can be a letter | medium | [the benchmark](../../../benchmarks/secret-detection/README.md#each-format-at-each-channel-21-december-2026) | a rule for the blob once two projects hold one; the edge of the rule for the property list |
| The compressed or encrypted parts of a binary other than a PKCS#12 store are not read, and nothing says so: a Java KeyStore (JKS), an archive, a private key in binary DER. A PKCS#12 store in base64 inside a text goes as written: the engine decodes only the base64 of a text | medium | `secret_mask.key_store`, `test_stores_in_base64_and_of_another_format_are_a_known_gap`, [the benchmark](../../../benchmarks/secret-detection/README.md#each-format-at-each-channel-21-december-2026) | the same check for a format, or for base64, once two projects hold one |
| A private value of several lines, or of 64 KiB and more, goes in the words of the engine's command line, which every program of the computer can read while it creates the container: Docker's environment file has no form for it | low | `container.environment_args` | supply it as a file of the start |
| An example can contain an unrecognised password that reaches the plan or a prompt | medium | `secret_mask.read_env`, `dynamic._example_files` | keep real credentials out of examples |
| A service image filled from a tracked value is pulled by the engine, which sends the value to that registry | medium | `container.filled`, `pin` | refuse such an image with a gap |
| Of a file the person supplied, a piece under 8 characters, a piece the program prints in another form and the whole of a file that is not UTF-8 text are not known values. Of one that takes a ConfigMap's place only the credentials are, by their name or their shape. In `/etc/app.yaml` with `pin: 4821`, a log that says «pin is 4821» keeps it | medium | `container.file_pieces` | [the rule](../../adr/2026-12-24-give-a-start-the-file-a-person-chooses-for-a-path-its-manifests-name.md#delivery); supply disposable test files |
| An application can encode a value or print its parts in separate fields. Literal matching can miss both forms | medium | `container.masker` | use disposable test credentials and avoid printing credentials |
| `.daodan` stores node names and descriptions and a command's `argv` with no secret check, and export copies the file as is | medium | `project_rows.from_envelope`, `commands.entry`, `project_file.copy` | scan free-text columns on export |
| The review guard does not match Bash | medium | `plugins/senior-review/hooks/hooks.json` | match Bash and check the files a command names |
| The review page's records are checked under one name: a value a rule reads only for its file's name (a `.env`'s named setting) shows where a record quotes it from a file no finding cites, or one whose check failed | low | `review_html.checked_records` | check the records under the names of the files the review read |
| `codebase-map` has no read guard: its confinement is prompt-level ([decision](../../adr/2026-09-03-confine-map-writes-through-prompts-and-role-contracts-not-hooks.md)) | medium | `plugins/codebase-map/policies/write-confinement.toml` | none while the decision stands |
| `daodan-dockerfile` holds every tracked value in a proxied container | low | `container.dotenv_copy`, `DOTENV_VALUES` | run the helper with `--network none` |
| Private input references reveal paths and key names | low | `dynamic.variables_of` | intended for local selection |

**Example.** The row on a short chosen password. `compose.yaml` sets `POSTGRES_PASSWORD` to a word of eight letters.
The check reads a password at that name only from 20 characters, so a model gets the word as you wrote it. Use a
password that opens nothing but a test database.

**Example.** The row on an application that encodes a value. A test prints the database password in base64. Daodan
looks for the password as `.env` writes it and does not find it, so the encoded one stays in the log, and anybody can
turn it back.

## Handoffs

- [Container and egress](container-and-egress.md) runs the copy, the reader and the masks inside each run.
- [AI touchpoints](ai-touchpoints.md) lists every model call and says which boundary above guards it.
- [07 · `run_and_observe`](../steps/07-run-and-observe.md) lists sources and verified defaults. Private
  values stay hidden (`dynamic.variables_of`).
- [Safety model](../../overview/safety-model.md) gives the reader-level picture of the same chain;
  [MCP tools](../../reference/mcp-tools.md) are the results `mcp_server._invoke` masks.
