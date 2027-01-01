# Delegated tasks (`daodan.core.delegated_tasks`)

A delegated task is a question Daodan gives to a tool the person chose, an engine (a remote model API or a local coding
agent, always called through Mukade). Daodan builds the input from the analysis records, fixes the JSON schema of the
answer, checks the answer against the project and keeps the result as a record beside the snapshot. The code gathers
facts, the model judges, and only a person confirms
([ADR](../../../docs/adr/2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)). `TASKS` lists `commands`, `runnable`, `compose_services`, `addresses`, `hosts` and `stack_review`.
See the [task protocol](../../../docs/architecture/services/ai-task-protocol.md) for the division of
responsibilities and examples of a single question and a follow-up.

## The record

Every task answers with the same record, schema `daodan/box/v1`:

| Field | Value |
| --- | --- |
| `schema` | `daodan/box/v1` |
| `box` | `commands`, `runnable`, `compose_services`, `addresses`, `hosts` or `stack_review` |
| `version` | `Task.version`. The reader treats another version as `missing`. |
| `state` | `ran`, `stub` or `failed` |
| `engine` | the name of the engine that answered (`remote`, or a harness such as `claude_code` or `codex`); `null` without one |
| `model` | optional model name when available and permitted |
| `output` | the aggregate after `Task.check`, which can join local evidence or drop items. It is `null` unless `state` is `ran`. |
| `gaps` | what is missing or was dropped, each `kind`, `detail` and optional `remedy` |
| `digest` | what the record answers (see «Freshness»); written by `ensure` |

States:

- `stub`: no engine is set. One gap, `box_engine_unavailable`.
- `failed` means an invalid setting (`box_setting_invalid`), malformed input (`box_input_malformed`)
  or no aggregate answer from `asked`.
- `ran` means `check` processed the aggregate. Inspect `output` and `gaps` for what survived.

**Example.** Cedar has no stack questions for its modules. With an engine configured,
`stack_review` returns `ran` with an empty list of proposals and makes zero calls.

Gaps of every task: `box_engine_failed` (a call failed, its answer was cut before its end, or the run was cancelled;
after a provider fails a call as unreachable no further call is sent), `box_prompt_withheld` (masking could not run),
`box_answer_malformed` (no JSON object, or one that breaks the schema) and `box_item_malformed` (one item of a list
breaks the schema and is dropped).

**Example.** The model answers `{"commands": []} {"comm` and Mukade marks the reply `truncated`. The first object is
whole, but the call gives nothing, its gap says the answer was cut, and the next analysis asks the task again.

A registered task exposes `TASK`, `given(manifest)` and the functions that manage its record beside the
manifest. Only tasks accepting a project root need `project(root)`. Private tasks require verified records.

## Engines and settings

A task's engine is a JSON object with an `engine` field, read from `DAODAN_TASK_<NAME>` (for example
`DAODAN_TASK_COMMANDS`), else from `DAODAN_TASK`, else from a named AI profile (`DAODAN_PROFILE` or `--profile`,
resolved through `engines.profile_task_setting` against `settings.sqlite`, Mukade `endpoints.json` and Vago local
harnesses), else from `DAODAN_ENGINE`.
The setting never holds a key: `api_key_env` names the variable that does, or `profile_id` selects the isolated keyring
slot (`openai-api-key:<profile_id>`).

```sh
# a remote or local API through Mukade
DAODAN_TASK_COMMANDS='{"engine": "remote", "base_url": "http://127.0.0.1:11434/v1", "model": "qwen3"}'
DAODAN_TASK_COMMANDS='{"engine": "remote", "base_url": "https://api.openai.com/v1", "model": "gpt-5", "api_key_env": "OPENAI_API_KEY"}'
# a profile named in MUKADE_DATA_DIR/endpoints.json
DAODAN_TASK_COMMANDS='{"engine": "remote", "endpoint": "analysis"}'
# a local harness through Mukade
DAODAN_TASK='{"engine": "claude_code"}'
```

`engine` is `remote` or one of `daodan.core.engines.MUKADE_HARNESSES`
([ADR](../../../docs/adr/2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md)).

## Guarantees of a call

- **Environment files.** Command discovery can include the contents of a checked example. Private files
  contribute names only. [A command's permission in Kiri](../../../docs/reference/configuration.md#project-settings-in-kiri)
  gives the model no access to the values.
- **One turn.** `turn` sends every call, here, in UI detection and in graph consolidation, and says how it ended
  ([ADR](../../../docs/adr/2026-12-27-share-structured-model-calls-across-analysis-tasks.md)).
- **Masking.** `daodan.core.secret_mask` checks each file whole under its own path before the task numbers, cuts or
  quotes it (`commands._safe`), then each prompt. If it cannot check the prompt, Daodan withholds the call.
- **Measures.** Each Mukade process leaves a line in `model-calls.jsonl` beside the record: how it ended, elapsed time,
  and the tokens and cost the reply gave. A reused record adds none.
- **Empty folder**: each call runs in a temporary folder of its own, never in the project's.
- **Schema**: the answer is the first JSON object in the engine's text, validated with JSON Schema; the schemas are
  strict (every field required, `null` where it says nothing).
- **Nothing runs**: a task reads records and files. It starts no command of the project.

## Freshness

`ensure` returns the record on disk while it is `fresh`, and otherwise asks again and replaces the file whole. The
digest covers the record schema, the task's name and version, a digest of the input's sources and the text of the
setting. A `failed` record is never fresh, nor is a `ran` one with a call that failed (`box_engine_failed`) or a unit
no call answered (`box_modules_unanswered`). A `stub` is kept and becomes stale once a setting is there.
A private `ran` record also becomes stale on any gap outside the task's `settled` list.

## The `addresses` task

Step 6 asks this private task during a full analysis with a configured engine. Use
`daodan delegate addresses <manifest.sqlite> --input` to inspect the numbered excerpts locally.
Reusing a review requires the same verified site inventory, edge store, task version and engine setting.
`address-judgements.json` keeps accepted fields and source coordinates. It omits the excerpts.
A rejected citation leaves a gap. Full scans without an engine record `box_engine_unavailable`.
A fast scan makes no request.

**Example.** A method receives two arguments from different callers. Both domains can be cited
in the answer. Neither becomes a destination shared by all callers.

## The `hosts` task

No step asks this task and no view reads its record ([ADR](../../../docs/adr/2026-12-28-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)).
`daodan delegate hosts <manifest.sqlite>` asks it on request. It requires a fresh, verified snapshot and accepts no
raw JSON or project root. With no setting (`DAODAN_TASK_HOSTS` or the shared setting) it writes a
stub. With no eligible site it makes no call. A failed scanner's historical sites stay out.

Secretlint checks numbered JSON rows before Mukade sees them. Each row gives the catalogue pair,
relative file, line and basis (`literal`, `domain`, `variable`). Source, expressions and URLs stay
out. The task stops on a failed batch. It accepts only the first valid answer for a site in that
batch, with a context of `test`, `example`, `candidate` or `unclear`. All provenance is joined
locally. A literal remains `mentioned`. A dynamic suggestion is `inferred` or omitted on abstention.

Only `hosts-box.json` holds the review. Its receipt, attribution digest, task version and engine
setting govern reuse. A failed or partial review is retried on the next request. Provider errors
and events cannot supply free text.
No proposal selects a tool, configures a service, creates an edge or establishes use.

## The `stack_review` task

`daodan delegate stack_review <manifest.sqlite>` reviews the technologies that Step 4 assigns to each physical
module. It runs only on request. No view reads its record. The task requires a fresh pre-map and the
`technologies.json` derived from it. It rejects raw JSON and project roots. Without a setting
(`DAODAN_TASK_STACK_REVIEW` or the shared setting) it writes a stub. It makes no call without a question.

- **Questions**, ranked: `conflict` (the site an assignment rests on is another module's assignment too, or two readers
  disagree on the declaration), `omission` (a candidate with sites in two files, one a declaration or a configuration,
  and no assignment; a package keeps the registry id another module's declaration of it has, else its
  `ecosystem:name`, an unmapped image its `docker:<key>`), `scope` (the role of an assignment); the omissions of such
  unmapped packages and images come last, since they can at most flag a catalogue gap. An assignment resting
  on a file name or suffix alone is no question; one whose file suffix is only the first file Step 4 met is asked with
  that file name first and the module's other sites after it. One resting only on a sign of an earlier scan is counted
  as `box_stack_review_stale`.
- **Sites** of a module: its declarations (`unit.libraries`, with group, optional, marker, target, role and readers'
  conflicts), the stack signs of this scan in its files (one per site, `technologies.sites`; what Step 4 takes for no
  module's declaration, a version catalog's package, is none here), its configured services (a compose service only
  its own image), the CI services of the jobs that run its tests (`dynamic.test_jobs`, the join `module_commands`
  uses) and the tests runs that install a group it declares. One declaration read by the pre-map and the scanner is
  one site; the same package in two groups is two; a service is at its own image line, and the scanner's sign joins
  the service whose image it read.
- **Coverage**: each call also counts, one row per gap kind with at most `SHOWN` (3) of its paths, the pre-map's and
  the technologies record's gaps on the module's files (a fragment aside), on its folders or a folder above them (the
  root `.` above every module, so a folder above two modules reaches both), and those of no place, which bear on every
  module and count one by one: no site there reads as no evidence. A service's image line is the pre-map's.
- **Budget**: one call per module, `CALLS` (64) a snapshot, `CHARS` (12,000) characters a call with the longest
  instructions counted. Whole questions only, in rank order; a later question is still taken when an earlier one does
  not fit. What is left out is `box_stack_review_questions_skipped` and `box_stack_review_modules_skipped`. These
  budget gaps and `box_stack_review_stale` are the task's `settled` kinds: no new run removes them, so they do not make
  a record stale.
- **Answer**: per question a `decision` (`support`, `challenge`, `suggest`, `unclear`), a `scope` (`application`,
  `build`, `test`, `example`, `mixed`, `unknown`) and the site numbers it rests on. `check` keeps an answer only when its
  citations are the question's own and the decision has what it needs: `support` a site beyond a mention or a file
  name, `challenge` the original site and another, `suggest` sites in two files with one declaration or
  configuration, `unclear` the scope `unknown`. Each rejected answer is a `box_stack_review_dropped` gap; the questions
  with no answer are counted in `box_stack_review_unanswered`.
- **Output**: `proposals`, each the module, candidate, current assignment, issue, decision, scope and the `cited` and
  `uncited` rows, all joined locally. `stack-review-box.json` is the only file written: `stack.json`,
  `technologies.json`, plans, tools, approvals and graphs stay as they are.
- **Guidance**: `GUIDANCE` adapts [three sources](../../../docs/reference/upstream-repositories.md) under the
  [MIT license](NOTICE.txt). The task includes them by default (`ON`). The [benchmark](../../../benchmarks/stack-review/README.md#method)
  turns them off with `guidance=()` in arm B and keeps the same questions. The record's digest covers the instructions.
  Review upstream changes and repeat the comparison before replacing guidance.

## The `commands` task

For each module, how the dynamic step prepares, starts and tests it
([ADR](../../../docs/adr/2026-12-23-plan-module-commands-with-the-model-and-resolve-tool-versions-in-preparation.md)). The
pre-map reports commands and prerequisites from build tools and CI. The model validates or corrects them and
can construct a missing installation from project evidence. `VERSION` is 11 and the record is `commands-box.json`.

- **Input** (`daodan/box/commands-input/v3`): `modules`, the modules a file can belong to, each named by its
  `unit_key` (see [Modules](../../../docs/concepts/modules.md)) with folder, manifest and tools; `entries`, the
  processes that start each module (at most 8 a module, then a count), `found`, the pre-map's starts, tests and
  installations, each command's words whole within 1,000 characters, else its first word marked `partial`;
  `evidence`, per unit (`""` is the whole system) the index of files that may write a command, each a path and a size
  with no text. A module also sees the indexed files declaring its commands outside its folder.
  `evidence_partial` explains an incomplete index. Optional fields include `calls` for invocations listed by
  the project's tools and `gui_imports` for desktop toolkit imports in the unit's source files.
- **Calls**: one unit at a time, 4 units side by side, each call at most 24,000 characters. Where a unit's files fit
  in 24,000 bytes, the index's sizes, all are read; otherwise a first call picks from the index
  ([ADR](../../../docs/adr/2026-12-04-let-the-commands-model-choose-from-an-index-what-it-reads.md)); a pick that
  names no file of the index reads the index in its order. File lines carry their numbers, a line ended by a newline
  alone, as the pre-map counts them. Only the last call of a unit (`LAST`, after `SO FAR`) may propose a command.
- **Output**: `commands`, each with `kind` (`starts`, `tests` or `prepares`), `status` (`confirmed`, `corrected`,
  `added`), `root`, `argv`, `source` (the keys of `SOURCES`: `ci`, `project`, `convention`, `proposal`),
  `declared_in`, `has`, `rests_on`, `why`, `surface`, `port`, `runner`, and the `unit` Daodan adds; `gaps`, each `kind`
  and `why`, for a missing prerequisite, start or test. `SOURCES` maps the first three sources to the stored
  grade `dichiarato` (declared) and `proposal` to `proposto` (proposed).
- **Checks**: a command is dropped with `box_commands_dropped` when `argv` is empty or holds a control character,
  `root` is no folder of the project, the port is out of range, the cited line (3 lines around it) does not hold
  `has`, or a proposal rests on a place the project lacks, or the command repeats the first word of a `partial`
  finding at its place, in any spelling of its folder; any other command at that place quotes `has`. A confirmed
  installation must match a complete finding by module root, arguments and source.
  For a README script the validator also checks the exact command quotation and requires a reason.
  It attaches the pre-map's `script_offer` identity to the checked answer. Only the matching,
  still optional step can receive this recommendation. Changing the script invalidates the identity.
  A correction or addition cites the command and explains it. An inferred installation uses `proposal` with its
  evidence in `rests_on`. Each unit's copy of a command is checked, and the first that holds is kept. Other gaps:
  `box_evidence_partial`, `box_modules_unanswered` for the units asked and never answered (each name whole, in as
  many gaps of 300 characters as the names take), and `box_places_unchecked` when no project was given.
- **In the pipeline**: `run_and_observe` asks the task before it runs anything (`RunAndObserve.discover_commands`,
  `script_discovery.assist`), on every pass. With no engine and no setting the stub is kept and the snapshot is not
  read. `commands.merged` then offers the record's commands to the plan as `proposto`, by `assistant`, `proposed_by`
  `daodan.box.commands`, never preselected: none runs until the person confirms it. A new installation appears under
  the module's CI steps (`cited: true`, titled `Proposta citata`, when checked against a literal installation quote in
  the project; `cited: false`, titled `Proposta`, when inferred from `rests_on`) and needs a fresh choice if its
  arguments change. A folder whose command the person set is
  left as it is. The identity of an offered start or test is a digest of its kind, folder, arguments, runner,
  port, surface and cited location. It survives a change to the explanation or the order of the answer. See
  [07 · `run_and_observe`](../../../docs/architecture/steps/07-run-and-observe.md).

  **Example.** The shop's workflow quotes `apt-get install -y jq`, while the README only mentions building PDF docs. The
  model offers both `jq` and `pandoc` as unpreselected `proposto` steps: `jq` carries `cited: true` (`Proposta citata`)
  because Daodan verified the command in `.github/workflows/ci.yml`, whereas `pandoc` carries `cited: false` (`Proposta`).
- **Corpus label**: `commands.label(reference)` turns a reference `examples/<case>/commands.json` into the answer the
  task should give.

### Reviewing the native plan

Daodan computes the base plan before asking the optional module planner to review it. Each unit
includes the relevant restore roots and lockfiles, tool versions and local service declarations.
CI evidence names the environment keys for the matching job and omits their values.

For a selected container start, version 13 adds `IMAGE` lines keyed by its `base:<i>` reference.
They show the build context and Dockerfile, services, their direct dependencies, optional edges,
readiness conditions, TCP ports and environment key names. Daodan uses the existing Compose and
BuildKit records. This view cannot grant access to more files or select a service for execution.
Omitted names and blocks that exceed the input budget are recorded as evidence gaps.

The planner uses two local adaptations by default when enabled. `run-this-repo`
guides the review of commands, services, variables and ports. `repo-runner` guides checks of
versions and setup, with diagnosis by phase on correction. See [sources and licenses](NOTICE.txt)
and the [startup-skills agent's review log](../../../docs/reference/startup-skills.md).
The planner never loads skills from the project. Daodan checks proposals and Kiri alone runs the
project and verifies readiness. The [benchmark](../../../benchmarks/module-runtime/README.md)
can switch off both adaptations while keeping the same evidence.

## The `runnable` task

Which modules start and can be watched, of what type, and what each does
([ADR](../../../docs/adr/2026-12-09-classify-modules-with-runnable-v10-on-the-canonical-taxonomy.md)). Its input
holds the names of the commands the project's files declare, read and never run; an answer is checked against the
input alone. `VERSION` is 10 and the record is `runnable-box.json`.

- **Input** (`daodan/box/runnable-input/v1`): `modules`, one row per module under the same unit name `commands` uses:
  graph id, folder, manifest, kind, the manifest's description (`says`), languages, source file count, tools,
  frameworks, surfaces, entries, the pre-map's starts (one past the 1,000 characters of `commands` is its first word
  and `…`), the names of its declared commands, and the modules it uses and is used by.
- **Calls**: one JSON line per row, as many rows a call as 24,000 characters hold.
- **Output**: `modules`, each `unit`, `category` (`module`, `support` or `null`), `kind` (`app`, `service`, `worker`,
  `cli`, `library`, `plugin` for a module; `workspace`, `config`, `tooling`, `test`, `benchmark`, `example`, `docs`
  for support; or `null`), `surfaces`, `runnable` (boolean), `description`, and the graph `id` Daodan adds. The
  meaning of each axis is in [04 · `find_modules`](../../../docs/architecture/steps/04-find-modules.md).
- **Checks**: an answer for no module of the project, or a second one for the same module, is dropped
  (`box_modules_dropped`); a contradiction with `module_taxonomy` is told (`box_module_inconsistent`) and the model's
  words stay, and a `runnable: false` with no classification is told the same way; modules without an answer are told
  (`box_modules_unanswered`, each name whole, in as many gaps as the names take).
- **Where there is no judgement the module stays in** (`runnable.units`): every module when the record did not run,
  each module without an answer, and each one whose `runnable: false` has no complete classification that agrees with
  it (`module_taxonomy.validate_module_classification`). `runnable.registry` joins each row with the model's words by
  id.

  **Example.** The model says that `tools` of Cedar is a command-line tool (`kind: "cli"`) and that it does not run
  (`runnable: false`). A command-line tool starts, so the two disagree: Daodan keeps both words, tells
  `box_module_inconsistent` with the reason, and `tools` stays in the plan. `docs`, a documentation site that does not
  run, is coherent and leaves it. Staying in the plan starts nothing: a proposed command still waits for the person.
- **Who runs it**: `find_modules` (`FindModules.run`), `daodan delegate runnable`, and `run_and_observe` through
  `module_commands.ensure` (which reuses the fresh Step 4 record without a second call), planning only the units
  `runnable.units` keeps. When the record exists and its state is `ran`, `technologies.runtime_stack`,
  `MapService.modules`, `app_view.premap` and the envelope builder (`daodan/core/visual.py`) overlay its
  classifications and description (`provenance: "model"`); an unreadable record in `visual.py` is a gap.

## The `compose_services` task

Which module of the project each Compose service starts, or that the service is somebody else's product
([ADR](../../../docs/adr/2026-12-28-ask-a-model-which-module-each-compose-service-starts.md)). `VERSION` is 1 and the
record is `compose-services-box.json`. What it asks, when, and what is dropped are
[in the page of step 4](../../../docs/architecture/steps/04-find-modules.md#which-module-each-compose-service-starts-compose_services).

- **Input** (`daodan/box/compose-services-input/v1`): `project`; `modules`, one row per module a build tool declares, as
  `runnable` reads it; `services`, one row per Compose service, with `image`, `build` and `command` as Compose resolved
  them and `after`, the services it waits for. `at` numbers the modules and the services together, so that the number of
  a service names no module.
- **Output**: `services`, each the graph `id` of the service, `whose` (`project` or `others`) and `module`, the graph id
  of the module it starts or `null`.
- **Who runs it**: `find_modules` (`FindModules.run`) and `daodan delegate compose_services`. `visual.build_envelope`
  reads the record.

## Commands

```sh
daodan delegate <commands|runnable|compose_services|addresses|hosts|stack_review> SOURCE [--root DIR] [--engine JSON | --profile ID] [--input | --prompt]

daodan delegate commands <manifest.sqlite>            # the record, asked of the set engine and written beside it
daodan delegate commands <manifest.sqlite> --input    # the input, nothing asked
daodan delegate commands <manifest.sqlite> --prompt   # the texts of the first calls, nothing asked
daodan delegate commands input.json --root <project> --engine '{"engine": "claude_code"}'
daodan delegate runnable <manifest.sqlite> --prompt
daodan delegate compose_services <manifest.sqlite> --prompt
daodan delegate hosts <manifest.sqlite> --input
daodan delegate stack_review <manifest.sqlite> --prompt
```

For `commands`, `runnable` and `compose_services`, `SOURCE` is a manifest (a path ending in `.sqlite`) or an input JSON file (`-` for standard input); an input file's
record is printed and not written. `--engine` takes the place of the environment's setting. The exit code is 0 with the
JSON on standard output, and 2 with the cause on standard error for an unreadable source or setting.

## Other modules, tests and limits

- The default `commands` planner `module_commands` (active whenever an engine is configured, unless `variant: "commands"` is set) plans each unit selected by `runnable` and the system unit, and revises failed modules once from Kiri's masked failure report (`module_commands.revise`), keeping every item `proposto` for human confirmation.
  Runtime versions are inputs for diagnosis. Preparation resolves them. The planner cannot submit a
  `toolchain` action in either a plan or a correction. The same rule applies after a file read.
  The planner distinguishes prerequisites, invocations and textual mentions. It links tests to matching CI steps,
  services and candidate runner configuration files. Optional guidance uses the remaining input budget: the method and the
  [planner cards](../../../docs/reference/planner-cards.md) of the unit's technologies, at most 2,000 characters.
  A card that does not fit is named under `left`.
  The model answers with `plan`, `set_aside` and `read`. Each plan item gives a `root`, an `action` containing the
  fields of its type and a single `source` (node and arguments, citation and quote, or project paths and reason).
  After schema validation, `_unit` converts each item to the same fields as the base plan. `check` resolves
  references and checks the evidence before an item can be offered. The same checks apply after a read or a correction.
  A unit with no valid answer is named in `box_modules_unanswered`, and the record is asked again on the next run.
  The [pilot](../../../benchmarks/module-runtime/README.md) measures this variant separately.
- Tests: `tests/test_boxes.py` (the record, engines, settings and `commands`), `tests/test_box_runnable.py`
  (`runnable`), `tests/test_box_compose_services.py` (`compose_services`), `tests/test_box_hosts.py` (`hosts` and `addresses`),
  `tests/test_box_stack_review.py` (`stack_review`), `tests/test_module_commands.py` (`module_commands`).
- Limits: Secretlint masks the token and key shapes it knows, not a password a project chose. Without Git's listing
  the evidence index holds the snapshot's files only (`box_evidence_partial`).
