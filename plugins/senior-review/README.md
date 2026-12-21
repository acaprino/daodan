# senior-review

`senior-review` is the Daodan plugin that reviews code, changes and documents. It resolves the object under review,
selects the reviewers whose mandates fit it, collects findings anchored to `file:line`, and puts the selected findings
through an adversarial verification with a bounded spend.

The plugin holds seven skills, two agents (`isolated-worker` and `isolated-worker-map`) and one hook. The reviewer catalogue
(`daodan/review/catalog.toml`), the role files (`daodan/review/roles/`) and the contracts (`daodan/review/contracts/`)
live in the Daodan application, with the helpers the skills call (`daodan review_roster`, `composition`,
`review_guard`, `review_experience`, `review_html`).

Before changing Senior Review, follow the [maintainer playbook](../../docs/architecture/review-playbook.md).
It traces a missed defect from the first signal through reviewer selection, delivery and verification.

The design choices are recorded in
[Anchor review findings to file and line and verify them in isolation](../../docs/adr/2026-12-11-anchor-review-findings-to-file-and-line-and-verify-them-in-isolation.md),
[Verify each review finding with one adversarial verifier under a dynamic budget](../../docs/adr/2026-12-11-verify-each-review-finding-with-one-adversarial-verifier-under-a-dynamic-budget.md)
and
[Run review jobs in waves on an isolated worker without a shell, and give discovery jobs the gated map documents and two read-only map queries](../../docs/adr/2026-12-18-run-review-jobs-in-waves-on-an-isolated-worker-with-the-gated-map-documents-and-its-read-only-queries.md).


## Prerequisite

- The Daodan application is installed (`uv tool install git+https://github.com/acaprino/daodan`): the hook and the
  skills call the `daodan` command.
- The `codebase-map` plugin, the only plugin dependency (`plugin.toml`), **has completed the mapping of the whole
  project** ([How Daodan analyzes a codebase](../../docs/overview/how-daodan-works.md)). The review queries the
  indexes of that run; no phase analyzes the project in its place.
- The host can dispatch `senior-review:isolated-worker`. Without it the review declares jobs, verification and critic
  unavailable and stays incomplete; the host's generic worker is never a substitute.

## Invocation

The entry is the `review-method` skill (`/senior-review:review-method`) with a target and optional flags.

| Argument | Meaning |
|---|---|
| target | A file, a folder, a git diff range (`main...HEAD`), a PR (`#123`), a plan, specification or document, or a request in words ("the checkout flow") |
| `--reviewers` | Reviewers to use, or `auto` (default) |
| `--base-branch` | Base of the comparison (default `main`) |
| `--no-context` | Withholds the shared context from the workers (the bound map is `null`); roster and checks stay |
| `--no-flow-units` | Groups the files of a whole-content review by path. By default, with a bound map, the review groups them by the map's flows by itself and each job gets the links its group cuts |
| `--no-map-tools` | Withholds the map's queries. By default, with a bound map, each discovery job of a whole-content review may query that run, read only: the static links around files and one flow from a symbol or a store |
| `--fast` | Skips optional work only (an optional critic, the follow-up round) |
| `--rigorous` | Lifts the cost guard and verifies `Low` findings too |

## How much of the map a review uses

A review of a whole content can lean on the Codebase Map at four levels. Each adds one thing to the one before it,
and the names are those of the [`review-recall`](../../benchmarks/review-recall/README.md) benchmark, which measures
what each step is worth.

| Level | What the reviewers get | How to get it |
|---|---|---|
| `source-only` | The code alone | `--no-context` |
| `map-docs` | Also the map's two review documents: the interfaces and the risks it found. The files are grouped by folder | `--no-flow-units --no-map-tools` |
| `flow-groups` | Also groups that follow the map's flows: the code that writes a datum and the code that reads it go to the same reviewer. Where a group still cuts a link, the reviewer is told which file is at the other end | `--no-map-tools` |
| `map-queries` | Also questions to the map while working: who calls this function, where this datum comes from | No flag: the default with a map |

An example: a server stores a date in UTC and a client reads it as local time. With `map-docs` the two files can go
to two reviewers, and neither sees both ends. With `flow-groups` they share a job, or the reviewer of one is told of
the other. With `map-queries` a reviewer can also ask the map who reads what its file writes.

Without a complete and fresh map, or in a review of a change rather than of a whole content, no job carries the map
and the last three levels do not apply.

## A review in five steps

```text
1. Scope and rigor      ->  what to review and how deeply
2. Reviewer selection   ->  the pertinent roles of the catalogue, bound into jobs
3. Discovery            ->  all jobs in one wave on isolated-worker, none seeing another's findings
4. Consolidation        ->  merge duplicates, then one fresh verifier per selected finding
5. Critic and report    ->  in deep, one critic names what stayed uncovered; report.md
```

### Step 1: scope and rigor (Phases 0 and 0b)

A request in words becomes files in four moves: find the candidates with the cheapest tool of the map, confirm each
file with the line that ties it to the request, stop when the evidence suffices (or at about 6 queries and 10 reads),
and answer `resolved`, `partial` or `clarify`. `clarify` suspends only the part that depends on the answer.

The model reads the request and chooses the **rigor**: `quick`, `standard` (the default) or `deep`.
`daodan review_roster compute` then raises it to `deep` on any of these signals and never lowers it:

- a changed public interface;
- a sensitive path (authentication, payments, persistence, concurrency, cryptography and secrets);
- a changed dependency manifest or contract file (OpenAPI, Protobuf, GraphQL, schema);
- 20 or more callers of a changed symbol.

The same command fixes the verification level and whether the critic runs.

For a manifest or lockfile change, [follow the dependency to its consumers](../../docs/architecture/services/review.md#dependency-changes).
A dependency used by a helper that feeds a React view can require React review even if the view is unchanged.
The plan distinguishes mapped consumers from an owning unit suggested because a comparison is unavailable.

### Step 2: choose the reviewers (Phase 1)

Each role covers one defect class (authorization, transaction integrity, temporal resilience, …), and
`catalog.toml` composes roles into larger reviewers. The computed roster is `code-auditor` in `quick` and `standard`,
and nine reviewers in `deep`; signals in the change add specialists at any rigor. The coordinator reads the mandates
([reviewer catalogue](../../docs/reference/plugins/senior-review-catalog.md)) and replaces that roster with the reviewers
pertinent to the object. `daodan composition bind` turns the choice into jobs, each a list of focused role files:

- **One job per chosen reviewer**, on the whole scope, plus one for each required specialist no chosen reviewer
  covers.
- **No duplicate work:** a leaf role shared by two reviewers (such as `secret-exposure-auditor` or
  `algorithmic-cost-auditor`) is assigned to one job per scope.
- **Whole content** (`coverage`, when the review judges files as they are instead of a change): each reviewer's files
  are split into groups under a byte budget, one job per group. The stack reviewers (TypeScript, React, Python, Rust,
  Tauri, Stripe) mark `not-applicable` each file that clearly lacks their stack, and a reviewer with no open file gets no
  job. After delivery, `daodan composition account` counts the `(file, reviewer)` cells as `covered`, `open` or
  `not-applicable`.

Eight [standalone security specialists](../../docs/reference/plugins/senior-review-catalog.md#security)
can enter from a production path. A changeset can also use stored ZAP observations
with `--passive-map`. Check all queued assignments and the critic against the
[prepared review](skills/review-preparation/references/composition.md) before dispatch.
Content coverage reopens if a source changes, even for an earlier skip.

`bind` also estimates context reads in batches and supplies `token_estimate`, a low–high range in tokens (`input`, `cache_creation`, `cache_read`,
`output`) for discovery, the verification cap at 25%, and the coordinator, with no prices.

### Step 3: discovery (Phases 2 and 3)

All jobs start in **one wave**. No job receives another job's findings. Unless `--no-context` is set, each job
receives the coordinator's context notes and the map run as hypotheses to check against the source, never as facts.
With coverage, `bind` lists the map run's code-review documents (`02-interfaces.md`, `05-risks.md`) on each discovery
job, and a job that lists them in neither `read` nor `partial` closes none of its files.

Each finding is a falsifiable hypothesis that declares:

- `file`, `line`, the evidence in the code and the direction of the fix;
- `premise`, the single proposition whose falsity makes the finding fall, and `premise_provenance` (`independent`,
  `shared-context` or `mixed`);
- `trigger`, the concrete input, state or timing that sets the defect off, and `counterevidence_checked`;
- `severity`, `confidence` (0–100) and `evidence_class` (`reproduced`, `tool-reported`, `measured` or `derived`).

A barrier waits until every job is recorded `delivered` or `failed`: silence never counts as "no defect".

### Step 4: consolidation and adversarial verification (Phases 4 and 4b)

**Consolidation.** Findings with the same root cause and the same trigger are merged, across files too: the merged
finding lists every `file:line` and is verified once. Findings on the same line with a different cause stay separate.
Conflicting severities take the higher one. Agreement between independent findings is a corroboration; agreement
inherited from one shared premise is an echo and raises neither confidence nor severity.

**Verification.** Findings with confidence of at least 50% and a severity the rigor selects each get **one** fresh
`isolated-worker` that shares no context with discovery. In one pass it checks:

- **Premise and reachability:** the cited line exists, the premise holds along callers and alternative paths, and
  the defect is reachable.
- **False alarms:** it tries to refute the finding as a misread, a framework convention, a documented intentional
  choice, or pre-existing code that the change's base policy excludes.
- **Severity (only when `REAL`):** `Critical`, `High`, `Medium` or `Low` on the actual impact; a `derived` number
  alone does not justify `Critical`.

| Verifier's verdict | Requirement | Effect on the report |
|---|---|---|
| `REAL` | Citation and path confirmed | `verified`, with the verifier's severity |
| `FALSE_POSITIVE` | `file:line` evidence of the misread, convention or intended design | Discarded (`filtered`, counted) |
| `PREMISE_REFUTED` | A `file:line` counterexample that falsifies the premise | Discarded (`filtered: premise-refuted`, counted) |
| `UNCERTAIN`, no valid verdict, or a discard without `file:line` | None | `contested`, with the reviewer's severity |

### Step 5: completeness critic and report (Phases 4c and 5)

In a `deep` review, one isolated **completeness critic** lists what is missing (reviewers warranted but not run,
files not examined, context hypotheses left open, findings closed on a derived number alone) without redoing the
review. It may name one follow-up round on a high-risk uncovered area.

The report (`report.md` in the review's output folder) lists the findings by severity with their state (`verified`,
`contested`, `unverified (rigor)`, `unverified (cost-guard)`), the counts of filtered findings, the examined coverage,
the coverage gaps and the questions for the author. On request, `daodan review_html render` writes `REPORT.html` from
the same record; the Markdown stays authoritative.

## Cost guard

Verification has no fixed number of findings: its budget follows the size of the review.

- **Budget.** 25% of the tokens spent in discovery, and at least 10 verifier calls. When the host does not expose
  the workers' tokens, the budget is `max(10, number of discovery jobs)` calls.
- **Order.** `Critical`, then `High`, then `Medium`; within a severity, the highest confidence first.
- **`Critical` and `High`** are verified first. When they exceed the budget, an interactive session asks whether to
  verify the rest; an unattended run stops at the budget. The rest stay `unverified (cost-guard)`.
- **`Medium`** (only in `deep`) uses the budget left, in batches; the rest stay `unverified (cost-guard)`.
- **`Low`** is verified only with `--rigorous`; otherwise it stays `unverified (cost-guard)` in `deep` and
  `unverified (rigor)` in `quick` and `standard`.

| Rigor / flag | Verified (confidence ≥ 50%) | Critic | Cost guard |
|---|---|---|---|
| `quick` | `Critical` | No | On |
| `standard` (default) | `Critical` and `High` | No | On |
| `deep` | `Critical`, `High`, then `Medium` while budget remains | Yes | On |
| `--rigorous` | Every finding, `Low` included, at any rigor | As the rigor says | Off |
| `--fast` | As the rigor says | Only a required one | On |

## Light review

The `light` form ([light.md](skills/review-method/references/light.md)) reviews the current changes, a commit, a
file or a document with one reviewer in a single job: `code-auditor` for code, `premise-auditor` for plans,
specifications and documents. `bind` folds the required specialists into that job. Verification uses the same single
verifier and cost guard, on `Critical` and `High` (only `Critical` in `quick`); there is no critic and no `deep`.
The verdict is `BLOCK` while a verified or contested `Critical` or `High` remains, otherwise `PASS`. Branches and
pull requests use the full review. The choice is recorded in
[Run the light review as one job with folded specialists](../../docs/adr/2026-10-19-run-the-light-review-as-one-job-with-folded-specialists.md).

## Learned facts

`daodan review_experience record` appends the decided findings of a `changeset` review to the project's ledger
(`.daodan/review-experience/ledger.jsonl`). `daodan review_experience brief` reads it before dispatch and gives the
discovery jobs, and only them, the premises that earlier reviews refuted on the same unchanged symbol. Protocol:
[learned-facts.md](skills/review-consolidation/references/learned-facts.md).

## Execution: one isolated worker, waves and mechanical blocks

**One worker.** Discovery jobs, the verifier and the critic all run on `senior-review:isolated-worker`
([roles/isolated-worker.md](roles/isolated-worker.md)). It has four tools
(`Read`, `Write`, `Glob`, `Grep`) and no `Bash`, so it cannot execute code. With a bound map, unless `--no-map-tools`, a discovery job runs
instead on `senior-review:isolated-worker-map` ([roles/isolated-worker-map.md](roles/isolated-worker-map.md)): the
same worker, plus the map's read-only `codebase_map_graph` and `codebase_map_trace` on the run its job names. Its
answers are leads the worker checks in the source. The plugin registers no other agent. Actions that need a shell or a container
(`git`, reproductions in Daodan's container, fixes) stay with the coordinator. A catalogue identity
(`senior-review:<name>`) is a role file of `daodan/review/roles/` that the worker reads, not a separate agent.

**Waves.** Every worker of a step that depends on no other goes out in a single turn, and the coordinator waits for
the whole wave. For example, all discovery jobs are one wave; the verifiers of the `Critical` and `High` findings are
the next.

**Mechanical blocks.** [hooks/hooks.json](hooks/hooks.json) registers one `PreToolUse` hook on
`Read|Write|Edit|Glob|Grep|NotebookEdit` that runs `daodan review_guard --hook`. At the start of a review,
`daodan review_guard write` walks the project and scans its text files with Secretlint: the files where it finds a
secret, the PKCS#12 key stores and the paths given with `--forbid` are forbidden. No file is forbidden for its name
([ADR](../../docs/adr/2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)). While
the guard is active, and for every such call of either worker, the hook blocks before the tool opens the file:

- `Read`, `Write`, `Edit` and `NotebookEdit` on a forbidden file, and `Grep` and `Glob` whose search path is one;
- `Read` of a file that was not scanned at the start or changed since, when Secretlint finds a secret in it, does not
  answer, or the file is a PKCS#12 key store or exceeds the scan limit;
- `Grep` outside the reviewed project and the output folders, `Grep` when the scan at the start did not complete, and
  `Grep` on a folder that holds forbidden files without a `glob` or `type` that excludes them (such as
  `!**/jwt-secret.yaml`);
- `Write`, `Edit` and `NotebookEdit` outside the output folders (the `--writable` folders of the guard; for a worker
  without a guard, `.team-review/` and `.daodan/`) and on `guard.json` itself.

Outside a review the hook allows everything; `daodan review_guard close` deactivates the guard.

## Limits

- The workers read source and run nothing: reading proves no execution, and a `derived` number alone does not
  justify `Critical`. Evidence of runtime behaviour enters only as a tool result or as a reproduction the coordinator
  runs in Daodan's container.
- Reviewers do not run the tests: `testing-auditor` reads tests, fixtures and recorded results. In the light review
  the coordinator runs the project's tests and linters only in Daodan's container; without a container each is a gap.
- Stack reviewers exist for TypeScript, React, Python, Tauri and Stripe. A browser, PWA or mobile platform has no
  specialist: the review declares the gap.
- A `covered` cell means the check concluded, not that the file is free of defects.
- Findings left out by the rigor or the budget are reported as unverified, never dropped.

## Operating texts

- Preparation and "Request to files": [team-review.md](skills/review-preparation/references/team-review.md)
- Binding jobs: [composition.md](skills/review-preparation/references/composition.md)
- Verification and cost guard: [verification-panel.md](skills/review-quality-gates/references/verification-panel.md)
- Prompts of the verifier and the critic:
  [panel-and-critic-prompts.md](skills/review-quality-gates/references/panel-and-critic-prompts.md)
- Consolidation and report: [team-review.md](skills/review-consolidation/references/team-review.md)
