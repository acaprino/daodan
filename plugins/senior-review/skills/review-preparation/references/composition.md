# Bind specialist jobs

This is the composition step of preparation, including light's distinct preparation; it
does not select another roster, run a worker or replace the native review method.

## Prepare once

For **team-review**, Phase 1 chooses the reviewers and `bind` receives them as
`selection`. They become the roster; `required_specialists` supported only by the
automatic roster or code floor drop, caller/source-required obligations stay, and
rigor, verification level, critic, scope and candidate do not change. Validate the
dispatch against the prepared jobs as described below. An evidenced exclusion
applies when expanding the roster as well as when deriving obligations.

Preserve the generalist's boundary floor through canonical members. To narrow a
computed family, preparation records `applicability` rows: `specialist_id`,
`scope_id`, exact `candidate`, `status: not-applicable`, and `evidence` entries
with a source `path` and concrete `reason`. The coordinator reads that evidence;
the helper validates its binding, not its truth. Missing, unknown, conflicting or
stale decisions retain the obligation. Explicit required/source obligations and
the core local checks cannot be removed this way. Preserve dependency obligations
(`dependency-manifest`, `dependency-impact`, `dependency-unit`), `boundary-path`
and `passive-alert` through selection.
On a changeset, give each job its bound `context_paths` as source locations to
check. Supply no map interpretation under `--no-context`. Preserve exclusions in the
grounding record rather than treating lexical silence as proof.

Turn an evidenced cross-provider handoff into a required receiving specialist
through existing source/configuration/requirement rows or `required_specialists`.
For example: direct React Server Actions require authorization at the action;
offline conflict policy requires transaction integrity; client-declared authority
requires authoritative authorization and any implicated domain invariant. A note
without the receiving obligation and its source/policy cannot close coverage.

The reviewer catalog is the application's (`catalog.toml`, with its `roles/`,
`contracts/` and `reviewer-common.md` beside it): `[components].roles` are the
identities, `[reviewers.compositions]` the members. `daodan composition catalog`
writes it as `CATALOG.json`, whose `root` is that folder: every `source_bindings`
and `common` path is relative to it; include it in the context supplied to `review_roster.py`.
A composition expands to its leaf roles; a method binding, when a host supplies
one, also retains its audit-only method task. An identity absent from the
catalog, a missing role file, unknown applicability or an unmet prerequisite
remains an explicit failure or gap.

Satisfy the expanded members' prerequisites before binding jobs: for
`testing-auditor` the affected modules with their tests and the runner
configuration, for `workspace-hygiene-auditor` the tracked file list and ignore
rules, for `prior-art-auditor` and `tauri-auditor` the complete map run. Reuse
recorded run or coverage evidence once; record missing inputs and stale/unmeasured
metrics. This prepares inputs without another reviewer, standalone workflow or
repeated settled checks.

Build one `BINDINGS.json` from verified values:

- `candidate`: the exact roster grounding candidate; a different value is an error.
- `selection`: required for a branch bind. The catalog identities Phase 1 of
  team-review chose, or `"automatic"` for code review, PR review and document
  kinds, which keep the computed roster. A missing value is an error.
- `knowledge_selection`: fingerprint of the once-prepared selection, `""` for an
  explicit empty selection. Changes invalidate the job; do not select again per member.
- `output_dir`: job report directory inside the owned run; `input_mode` is the
  enum in `contracts/reviewer-binding.toml`: `independent` (default, discovery),
  `full-context` (standalone premise challenge / claim check), or `verification`
  (adversarial verifier). Unknown values fail binding, including scope overrides.
- Optional `scopes`, keyed by `scope_id`, each with its own `input_mode`,
  `permissions` and `output_dir`. Modes and grants must agree with the member
  brief. Independent modes never share a job.
- `coverage`, bound by every branch review on content basis and by no other:
  `{"files": "FILES.json", "root": ".", "budget": 120000}`. `budget` defaults
  to `GROUP_BYTES`; a budget the caller states replaces it. `units`, optional,
  replaces the units the bind computes from a bound map (`flow_units`, below): it
  accepts unit records (`files` and optional `context`) or path lists,
  or the path of a file holding what `daodan flows units` prints: then each link in its
  `cuts` also reaches, as `cut_links`, the jobs that hold one of its ends and
  not all of them, with the other ends' files in their `context_paths`.
  Each unit splits at the byte budget. An individually larger file has its own
  job with `over_budget_bytes`. Files outside the units are packed by path.
  Each reviewer owns a shared file once. Related jobs receive its path in
  `context_paths` for on-demand consultation. Job `bytes` counts the full reads of assigned `paths`.
  Without a map run
  to list `FILES.json` from, bind without `coverage` and declare the gap; with a
  run the freshness gate does not accept, refresh the map, or bind `map` null
  and state why (below). `FILES.json` is
  `snapshot.py files` on the bound run after the map-freshness gate of
  `references/candidate-grounding.md`; give `compute` only the perimeter's
  inventory, so `conclusion_paths` stays the resolved perimeter. Each perimeter
  file gets one cell per planned reviewer of the default scope, and each such
  job becomes one job per group of its open files under `budget` bytes, with
  `paths` and one JSON result at `output_path`. A stack reviewer skips only a
  file that clearly lacks its stack; a requested file missing from the inventory
  stays open without a job until the map lists it; a reviewer with no open file
  has no job. Each inventoried source in scope must still match its SHA-256.
  Refresh and rebind if it is missing or changed. Accounting checks the bytes
  again and reopens affected cells, including previous skips.
- `map`, required with `coverage`, absent or `null` without it: the `changes.json` the
  map-freshness gate wrote for the run `FILES.json` came from, or `null` to
  withhold the map (`--no-context`, or no usable run; state why). A run that is
  not complete and a `full` change set fail binding: refresh the map, or bind
  `null` and state why. Another run's change set fails too: run the gate on the
  run `FILES.json` came from, or bind `null` and state why.
  Each discovery job with `paths` then lists the run's code-review documents
  (`02-interfaces.md`, `05-risks.md`) in `map`, each with `path`, `sha256`,
  `bytes` and the `stale` lines that cite changed code; `null` is the gap
  `map withheld`.
- `map_tools`, optional, `true` when omitted with a bound `map`: each
  discovery job that lists the map also carries `map_run`, the run its worker
  may query. `false` withholds it; `true` without a bound `map` is refused.
- `flow_units`, optional, `true` when omitted with a bound `map`: the bind
  computes the run's flow units for the perimeter under `coverage.budget`
  (what `daodan flows units` prints) and groups the files by them, with their
  `cuts` as above; the prepared review names the run's manifest in
  `coverage.flow_units`. No step of the caller is needed. A run whose links
  cannot be read is the gap `flow units withheld: <reason>`, and the files are
  packed by path. `false` packs by path; `true` without a bound `map` is refused.

The helper makes one job per roster identity (support roles are not jobs),
expands compositions to leaf role files, adds one job per required specialist
not already covered on its scope (light folds them into its single job), and
records for each job `job_id`, `role`, `specialist_ids`, `scope_id`,
`input_mode`, `permissions`, `candidate`, `knowledge_selection`,
`source_bindings` (role file and SHA-256 per member), `body_sha256` (members'
digests plus `reviewer-common.md`), `output_path` and `status`, and for a
discovery group job of a bound map `map`, with `map_run` unless `map_tools` is `false`. Role prose and map text are never copied: a worker receives the files the bindings name. Session
permissions and the read-only review contract still govern every operation.

The commands of the installed application:

```text
daodan composition catalog --out CATALOG.json
daodan composition bind --roster ROSTER.json --bindings BINDINGS.json --out PREPARED-REVIEW.json
daodan composition estimate --prepared PREPARED-REVIEW.json
daodan review_roster check --roster PREPARED-REVIEW.json --dispatch DISPATCH.json
```

Build `DISPATCH.json` from the host's actual queue before starting workers.
Include `jobs` with each full queued assignment once and `critic` with the
planned boolean. The order of jobs may differ. If supplied, `roles` must list
the job identities once each and may include support. Require both `conforms`
and `dispatch_checked` to be true. Checking a raw roster authorizes no wave.
Resolve any missing, duplicate, extra, unbound or altered assignment first.

An `unbound` job (identity or role file missing) leaves the exit status non-zero
and its gap in `gaps`; do not dispatch such a plan.

The result preserves the roster and adds `jobs`, `common`, `catalog_sha256` and
`token_estimate` (model-agnostic `low`–`high` token ranges split into `input`,
`cache_creation`, `cache_read` and `output` across `discovery`, `verification_cap`
at 25%, `coordinator` and `total`, with no currency/pricing tables). Validate before
dispatch and append that complete review to the run's immutable `reviews`; an
empty raw `jobs` list from the roster is not an executable plan. Record pending
deliveries with the review ID, job ID, role and assigned path. Keep one canonical
body artifact; plans, selection tables and logs reference its binding. Continuing a stale/unprepared review
requires a fresh prepared entry, never mutation of the immutable old entry.

## Execute and account

Each job carries its role, canonical `specialist_ids`, scope, input mode,
candidate, knowledge and source fingerprints, body digest and output path.
Dispatch every job in one wave on the isolated-worker binding,
`senior-review:isolated-worker`, with the complete actual worker role and exact
job body supplied once through the active host mechanism, plus the native variant's
prepared inputs. A job with `map_run` goes instead on
`senior-review:isolated-worker-map`, the same worker with the two read-only
queries of that map run; no other job, verifier or critic runs on it. If the host supplies no isolated binding, declare the job
unavailable instead of running it in a shared context. Give each worker its own
job record whole, `paths`, `context_paths`, `cut_links`, `map` and `map_run` included, and never narrow its
reads below it. Supply body-free job metadata for accounting; do not make a worker
reload a task body already injected in its initial prompt. Bind the worker role's
verified provider/root separately from each member's provider/root. A job ID is a
delivery identity, never an invented agent type.
Read `context_paths` in order. Each count in `context_batches` gives the number
of successive paths in the next batch within that job. Keep the same worker
and delivery. Report any partial read and the reason. The estimate includes
`context_bytes` and counts unknown file sizes in `context_unknown`.
Do not load a role as a skill. Qualified named presets and single specialists
remain invocable through their registered host bindings.

Learned facts: before dispatch, run `brief` on the prepared review and append its
facts to the dispatch prompt of each discovery job, never to the composed body, blind
derivation, a lens or the critic. After the checks close, run `record` once.
review-consolidation's `references/learned-facts.md` holds the commands, the facts
block, the decline rule and the `Learned facts` report section. A review without a
ledger, a bound target or a project home runs as before and reports the facts unavailable.

Discovery jobs with compatible scope, mode and permissions may unite members;
the same member on different scopes remains distinct. Premise derivation,
verification lenses and critic keep independent contexts, inputs, delivery IDs
and output files. A discovery delivery cannot also satisfy a verification check.

Light requires exactly one discovery job: a second roster identity or scope fails
binding. A job that cannot finish its members reports them incomplete, which
prevents `PASS`; no silent member omission or hidden fan-out.
Budget splitting in branch review is `coverage`'s groups: every group keeps its
job's members, obligations and evidence.

At delivery, bind job ID, role, members, scope, candidate and body digest. Each
`member_results` row declares `specialist_id`, `status` (`delivered`/`failed`),
`coverage` (`complete`/`incomplete`), `findings` (canonical finding IDs) and
`gaps`, the keys of `## Deliver once`. Write a finding
once and reference it from all relevant members. A clean member still reports
completed checks; silence, an empty file or a worker stopping is not delivery.
Failed mandatory coverage prevents completion even when all workers have stopped.

With `coverage`, after the delivery barrier and before consolidation, run once
`composition.py account --prepared PREPARED-REVIEW.json --out .team-review/coverage.json`.
A cell is `covered` only when its job's result is bound to the job, delivered,
complete for every member, lists the job's `map` documents in `read` or
`partial` while they still match their `sha256` (else `map changed: <path>`),
and lists the file in `read` and not in `partial`;
the other assigned cells stay `open` with the reason. Exit 0 means the count
succeeded, not that the review is complete. No job closes another job's cells.

The coordinator checks expected jobs and member outcomes, then the native
blind/critic/verification requirements through the host isolation/run-record
mechanism. Lens results have separate files, candidate bindings and evidence.
Required checks survive fast/no-context options. Consolidation retains finding
provenance and every coverage limitation; the existing final writer alone
publishes the report.
