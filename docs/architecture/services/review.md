# Cross-cutting · Review (`senior-review`)

[← AI touchpoints](ai-touchpoints.md) · [L3 · Inspect the results](../../README.md#shared-services) · [Dependency security →](security.md)

> **Role:** The code behind the `senior-review` plugin: what computes the roster, binds the jobs, guards the worker,
> keeps the learned facts and renders the report, and what is left to the plugin's operating texts.  
> **What it is and how to use it:** [`plugins/senior-review/README.md`](../../../plugins/senior-review/README.md) ·
> [Maintaining Senior Review](../review-playbook.md) ·
> **Index:** [`docs/architecture/README.md`](../README.md) · **Related:** [AI touchpoints](ai-touchpoints.md) ·
> [Secrets and masking](secrets-and-masking.md) · [Reviewer catalog](../../reference/plugins/senior-review-catalog.md)

## Responsibility

Give a review session, which is a model following the plugin's skills, the parts it must not decide by itself: how
much scrutiny a candidate gets and which reviewers it needs, how those reviewers become isolated jobs, what the
isolated worker may read and write, which past verdicts it is told, and how the findings are shown. Each part is a
command-line helper of `daodan/core/`, run as `daodan <module> ...` (`daodan/__main__.py`), that reads and writes
JSON files. No helper calls a model. The phases of a review, as a person meets them, are in the plugin's
[README](../../../plugins/senior-review/README.md#a-review-in-five-steps).

## Contract

**Reads.** A unified diff and its numstat, the map's packets of the candidate (`daodan/edit-impact/v2`,
`daodan/stale-callers/v1`, the technologies record, `codebase-map/files/v1`) and, for dependency changes, the base
and candidate SQLite maps. Preparation also reads the freshness gate's `changes.json`, the map run's code-review
documents and flow links (`flow-links.json`), the reviewer catalog, roles and contracts in `daodan/review/`,
the run record `.daodan/runs/<run>/work.json`, reviewer results and final reports.

**Writes.**

| File | Schema | Writer |
|---|---|---|
| The roster | `daodan/review-roster/v1` | `review_roster compute` |
| The prepared review, with its coverage cells and token estimate | `daodan/prepared-review/v1`, `daodan/review-coverage/v1`, `daodan/token-estimate/v1` | `composition bind` |
| The reviewer catalog | `daodan/reviewer-catalog/v1` | `composition catalog` |
| The coverage after delivery | `daodan/review-coverage/v1` | `composition account` |
| The guard file `.team-review/guard.json` | `daodan/review-guard/v1` | `review_guard write`, `close` |
| The ledger `.daodan/review-experience/ledger.jsonl` | `daodan/review-outcome/v1` | `review_experience record` |
| The facts of one review | `daodan/review-facts/v1` | `review_experience brief` |
| The report page | HTML | `review_html render` |

**Guarantees.**

- The rigor and the roster are computed from measured signals; the model passes the rigor it read in the request
  and cannot lower a rigor that a risk signal raised (`review_roster.compute`).
- A prepared review names role files by path and SHA-256 and never copies role text (`composition.bind`).
- A coverage cell requires a bound result, current source bytes and completed checks on both
  the assigned file and required shared inputs. See [what keeps a check open](../review-playbook.md#decide-what-missing-evidence-changes).
- While a guard file is active, or for the isolated worker, a read of a file the secret check flags and a write outside
  the allowed roots are refused before the tool runs (`review_guard.evaluate`).
- A learned fact is never stored: it is computed from the ledger each time (`review_experience.evaluate`).

Decisions: [light review as one job](../../adr/2026-10-19-run-the-light-review-as-one-job-with-folded-specialists.md),
[waves on an isolated worker without a shell, with the gated map documents and its read-only queries](../../adr/2026-12-18-run-review-jobs-in-waves-on-an-isolated-worker-with-the-gated-map-documents-and-its-read-only-queries.md),
[findings anchored to file and line](../../adr/2026-12-11-anchor-review-findings-to-file-and-line-and-verify-them-in-isolation.md),
[one adversarial verifier under a dynamic budget](../../adr/2026-12-11-verify-each-review-finding-with-one-adversarial-verifier-under-a-dynamic-budget.md),
[security classes as standalone roles, by mechanism](../../adr/2026-12-19-bring-security-classes-in-by-mechanism.md),
[one reviewer for layers, placement and redraw](../../adr/2026-12-22-give-layers-placement-and-redraw-one-reviewer.md).

### Contract departures

None: the [pipeline contract](../../specs/pipeline-contract.md) covers the nine steps of the map, and the review
runs after them on a finished map. What the code leaves to the operating texts is listed under
[Verification panel and cost guard](#verification-panel-and-cost-guard-code-and-prompts).

## Mechanics

### Manifest and hook (`plugins/senior-review/`)

`plugin.toml` declares the plugin's required capabilities (`repository.read`, `shell.execute`, `repository.write`,
`contexts.isolate`, `roles.dispatch`; `execution.parallel` is optional), its one dependency (`codebase-map`), its
skills and two roles. `isolated-worker` has the tools Read, Write, Glob and Grep and no shell.
`isolated-worker-map` is the same worker with two read-only tools of the map's server, `codebase_map_graph` and
`codebase_map_trace`; only a discovery job that carries `map_run` runs on it. A link those answers mark
`observed` was executed in a recorded run: the reviewer cites it in the finding's trigger
([decision](../../adr/2026-12-19-cite-observed-links-as-evidence-that-a-call-happens.md)).

`hooks/hooks.json` registers one PreToolUse hook, `daodan review_guard --hook`, on the tools Read, Write, Edit,
Glob, Grep and NotebookEdit. Bash is not matched.

### Catalog, roles and contracts (`daodan/review/`)

- `catalog.toml` lists the reviewer identities. An identity with a table `[reviewers.compositions.<name>]` is a composition, a list of members; any other
  is the role file `roles/<name>.md` (`composition.load_catalog`). The
  [reviewer catalog](../../reference/plugins/senior-review-catalog.md) describes them.
- `reviewer-common.md` holds the conventions every reviewer follows: how to establish evidence, context economy and
  coverage, and how to deliver once.
- `contracts/` holds the record contracts (`daodan/record/v1`): `review-brief`, `reviewer-binding`,
  `reviewer-selection`, `evidenced-finding`, `reviewer-result`, `delivery-ledger` and `final-report`. The code reads
  one of them: the `input_mode` values of `reviewer-binding` (`composition.input_modes`,
  `review_experience.input_modes`). The others bind the texts that reviewers and the coordinator follow.

### Roster (`review_roster.py`)

`compute` takes a shape (`light` before a commit, `branch` before a merge), a kind (`changeset`, `plan`, `spec`,
`doc`) and a review basis (`changeset`, `content` or `claims`). The rules a person sees are in the README
([scope and rigor](../../../plugins/senior-review/README.md#step-1-scope-and-rigor-phases-0-and-0b)).

**Example.** You ask for a `quick` review, before a merge, of one changed line in `api/payments/refund.py`. The path
says `payments`, so Daodan makes the review `deep`, the most careful level, and gives `sensitive paths` as the
reason. Without this rule, a request made in a hurry would decide how carefully code that moves money is read.

- **Signals.** All mechanical: the numstat and the diff (changed files and lines, changed public interfaces,
  touched symbols); the path of each file, classified as production, test, manifest, contract or document; content
  patterns over the diff and the supplied texts (`SIGNAL_PATTERNS`) and path patterns (`SIGNAL_PATHS`); the map's
  impact packet and stale-callers delta, used only when bound to the candidate's snapshots (`impact_signals`); the
  technologies of the build units that hold the changed files. A missing or unbound map packet is a gap and changes
  no rigor.
- **Rigor.** `standard` without a request, one step more with `--deeper`. In a branch review of a changeset a
  changed public interface, a path `SENSITIVE_PATH` matches, a changed manifest or contract file, or
  `DEEP_CALLERS` (20) callers of a changed symbol force `deep`. A light review is never `deep`: it answers
  `standard` with the advice to run a branch review.
- **Roster.** `LIGHT_ROSTER` for a light review (`code-auditor` for a changeset, `premise-auditor` for a plan, a
  spec or a doc); in a branch review `KIND_ROSTER` for a plan, a spec or a doc, `STANDARD_ROSTER` (`code-auditor`)
  for a `quick` or `standard` changeset and `DEEP_ROSTER` for a `deep` one, each plus the signal roles.
- **Signal roles** (`signal_roles`): a language reviewer (`LANGUAGE_ROLE`), a technology reviewer
  (`TECHNOLOGY_ROLE`, left out for a library of `TECHNOLOGY_IMPORTS` that no changed file or one-hop neighbour
  imports, `unused_technologies`) and one role per content signal (`SIGNAL_ROLE`).
- **Obligations.** `required_specialists` lists what a roster must check, each with its evidence
  (`specialist_obligations`); for a changeset they include the generalist's floor (`CODE_FLOOR`).

The roster also carries `support` (`premise-auditor`, `isolated-worker` and `isolated-worker-map`), `verification` (`critical` for `quick`,
`critical-high` for `standard`, `all-above-floor` for `deep`), `critic` (true only for a `deep` branch review), the
`signals`, `grounding` and `gaps`. The [dispatch check](#jobs-compositionpy) uses the prepared jobs.

`review_diff.py` recovers both names of a rename, Git's quoted UTF-8 paths and
binary changes even without line counts. A patch supplies the actual names when
plain numstat abbreviates a rename. Prefer `git diff --numstat -z`. The fallback
for public signatures compares parsed declarations in the same file on both
sides. A name moved across files supplies no such signal. Use bound symbol
digests for changes that a fragment cannot establish.

Eight [standalone security roles](../../reference/plugins/senior-review-catalog.md#security)
can enter from a relevant production path. Deployment also considers deployment
manifests outside test paths. Each `boundary-path` obligation survives team
selection. A matched path points to a contract to inspect. A file with a neutral
name can still require the specialist by source or coordinator decision.

**Example.** An earlier scan with ZAP, a web security scanner, left an alert on `POST /orders`, and on the map only
`create_order` answers that request. Your change edits that function's file, so a security reviewer joins and gets
the alert as a lead to check. If two functions could answer, no reviewer gets it and the review lists a gap.

For changesets, `--passive-map CANDIDATE` reuses stored passive ZAP alerts. The
candidate locator and current sources must match. Only a uniquely bound exact
handler in the change or its computed read scope can require security review.
The relevant independent jobs receive the reduced records in `passive`.
Stale links, excluded browser observations and incomplete scans remain gaps, including
an attempted passive check that produced no report. This step starts no scanner.
Content reviews keep their existing map and handler assignment.

### Dependency changes

A manifest can be the only changed file. `review_roster.compute` runs this selection
only for a code changeset with at least one path classified as a manifest, including
the old name of a rename. The dependency review and the existing branch rigor floor
still apply. Content audits and claims keep their own selection rules.

```mermaid
flowchart TD
    A[Changed manifests and lockfiles] --> B{Comparable maps?}
    B -->|Yes| C[Compare requests and pins in scope]
    C --> D[Identify direct production consumers in each unit]
    D --> E[Follow verified imports back to other consumers]
    B -->|No| F[Record a gap and consult the bound owning unit]
    E --> G[Apply existing specialist rules]
    F --> G
    G --> H[Bind required members and source locations]
```

**Binding.** The coordinator supplies the two SQLite manifests explicitly with
[`--dependency-maps BASE CANDIDATE`](../../reference/cli.md#tools-the-plugins-call).
`review_dependencies.impact` checks each against the independently retained
`base` and `candidate` locators used for `stale-callers`. Root, target and parser
fingerprint must agree across the pair. Creation time and repository revision
are checked per side. The two paths must identify distinct files. Only the candidate
goes through `snapshot.query_gate` with source verification, even outside a
published or working run. Both sides need current pre-map and technology
records. A file name in the diff or a JSON packet never tells this comparison
which database to open.

**Change and use.** The [module records](../steps/04-find-modules.md) provide
`units[].libraries` and `resolved_libraries`. The comparison groups evidence by
declaration or lock path, unit roots and `versions.library_key` identity. It compares
sets of requests and pins, including groups and conditions. A request can take its
version from another file, a catalog or a constraints file (`version_from`). It is
compared when that file changes too, in the unit that makes the request. When a reader
records no version, a declaration line inside a removed or added range is a lead. A
package name in an unrelated unit cannot seed the search.

**Example.** A pull request only raises `react` in the shop's `pnpm-workspace.yaml`.
`ui/package.json` asks for React with `catalog:`. The review compares React in `ui`, and
looks there for the files that import it. The root, which uses no React, is not compared.

`engine_pass.indexed_dependencies` supplies external references. The second source
is the snapshot's parsed imports. For JS/TS the match uses the local npm name,
including its scope and any alias. Two aliases for the same package keep separate
evidence. A literal `import()` inside a callback counts. A computed module name
leaves the file's imports incomplete. For Python use a normalized top-level
module name. A module resolved to a
local file in `sem_modules` is excluded from that lexical match. Distribution and
import names can differ. The reviewer must verify the binding in source.

**Propagation.** `dependency_graph.bfs_importers` follows reversed `sem_edges`
between verified production files. An actual edge can cross a workspace boundary.
The multi-source breadth-first search terminates on cycles and keeps one shortest
witness per reached file. Every direct importer has depth zero and lists the packages
that reached it. Further rows give the importer, depth, direct `seed` and predecessor
`via`. This is application import reachability. It cannot infer a missing edge
between two third-party packages in a lockfile.

| Record | What a coordinator can check |
|---|---|
| `grounding.graph.dependency_impact` | Direct package sites and shortest witnesses. An empty list means no path was established. An absent field means the comparison was unavailable or inapplicable. |
| `grounding.graph.dependency_uncertain` | Sites needing inspection, including unresolved loaders. These can coexist with proven consumers. |
| `grounding.read_scope` | Includes reached production files. `conclusion_paths`, `changes`, file totals and line counts still describe the requested delta. |
| `signals` | Languages, technologies and path signals include affected consumers. The existing `map_available` field still describes symbol impact. |
| `required_specialists[].evidence` | `dependency-manifest` identifies declaration review. `dependency-impact` gives a consumer and its signal. `dependency-unit` identifies the weaker unit-only basis. |
| `jobs[].context_paths` | The dependency reviewer gets direct importers and unresolved sites. Each specialist receives its relevant consumers and every intermediate file on their recorded paths to the seeds. |

**Example.** A change to `lib/package.json` updates a package imported by
`lib/colors.ts`. The map says `lib/index.ts` imports that module and
`web/Screen.tsx` imports the index. The last row has depth 2, seed
`lib/colors.ts` and via `lib/index.ts`. The TSX file activates React,
TypeScript, UI coherence and accessibility. An unrelated desktop unit adds no
reviewer.

Check the effective build configuration, the normal view and the recovery
view, including the providers available when normal children are replaced. Explain
how the dependency change exposes a failure before attributing it to the candidate.

**Partial evidence.** With no usable pair, bound `--technologies` data can nominate the
closest owning unit's specialists. A missing package delta, a partial external index,
incomplete imports or unknown use can retain this lead alongside verified consumers.
The reason remains in `gaps`. Inspect registrations, dynamic loaders and build scripts.
Use confined to tests supplies no production seed. For a library such as Stripe,
a reached file with complete evidence needs an import to trigger its unit's check.
For ordinary changes, suppress the declared specialist only when bound neighbours
and their import inventories support that conclusion. Omitted neighbours, unknown
languages and unresolved loaders keep the check.

**Example.** A change moves `widget` from 1.2 to 2.0 in `web/package.json`, and the project has no map from before
the change. Daodan cannot tell which files use `widget`. It adds the reviewers that fit `web/`, such as the React
one, and writes the gap `production consumers unknown`. Their presence is a place to look, not a problem found.

See the [selection decision](../../adr/2026-12-19-select-reviewers-from-dependency-consumers.md)
and [replay](../../../benchmarks/review-dependencies/README.md).

### Jobs (`composition.py`)

`bind` turns a roster and the session's bindings into jobs; what the jobs are is in the README
([choose the reviewers](../../../plugins/senior-review/README.md#step-2-choose-the-reviewers-phase-1)).

1. `apply_selection`: a branch review must state `selection`, the identities the session chose or `"automatic"`. A
   stated list replaces the computed roster and drops the obligations whose only source was automatic.
2. Plan: one job per roster identity, a composition expanded to its leaf roles (`leaf_roles`), then one job per
   required specialist no job covers. A light review folds them into its single job and is refused with more than
   one.
3. `deduplicate_plan` gives each leaf role to one job per scope: a full-scope job before a stack-only one, then the
   job with the fewest leaves, then roster order. A job left with no member is dropped.
4. Each job takes its scope's `input_mode`, `permissions` (`read-only` by default) and output folder; it is
   `bound`, or `unbound` when an identity is absent from the catalog or its role file is missing.
5. `coverage_scope` (a branch review on content basis only) gives every file of the resolved perimeter one cell per
   planned reviewer; `pack` and `coverage_groups` put each job's files into groups under a byte budget
   (`GROUP_BYTES`, 120 000, or the binding's own), one job per group, a larger file alone. With a bound map,
   unless the bindings set `flow_units` to `false` (`--no-flow-units`), `bind` computes the map's flow units
   (`flow_units`), the groups follow them and each job carries the links its group cuts
   ([ADR](../../adr/2026-12-19-compute-a-reviews-flow-units-in-the-bind-and-give-each-job-its-cut-links.md)).
6. `stack_skip` and `reviewer_cells` mark `not-applicable` the files with no sign of a stack-only reviewer's stack;
   a file named by an obligation's evidence keeps the check.
7. `context_batches` partitions the ordered `context_paths` by consecutive counts.
   The job stays whole. Context uses the group's budget or `GROUP_BYTES`, with
   4,096 bytes per unknown file. `context_unknown` counts estimates. A single
   oversized context file gets its own batch and a gap. `estimate_tokens` includes
   these reads for each job that receives them.

**Example.** The plan gives work to three reviewers, and the session queues only two of them. The check answers
`conforms: false` with `missing job: job-03`. Without it, the reviewer that never started would look like one that
found nothing.

`review_roster check` compares a prepared review with the queued assignments by
job ID. Each bound job must occur exactly once with its entire record unchanged.
The critic must match. A raw roster only supports role preflight and returns
`dispatch_checked: false`. Checking a queue cannot establish that workers finished.
An evidenced exclusion applies during composition too. Explicit source and
required obligations still receive a job.

**Example.** A reviewer reads `api/orders/service.py` and finds nothing. Before the results are counted, somebody
edits the file. Its check goes back to `open` with the note `source changed or unavailable`, because the verdict was
about code that is no longer there.

For content coverage, `bind` compares the SHA-256 digest of each present inventory
file in scope with its current source. A mismatch requires a refresh. `account`
checks each file again, including skipped cells. A changed or unavailable file
reopens its cells even after a successful delivery. It also reopens jobs that depend on the
file through `context_paths`. A job or member gap with `impact: required` blocks the named
file, or the job when shared or unscoped. An advisory limitation stays in the report.
Otherwise the result determines
`covered` or `open` with the reason (`delivery_problem`, including no result, a
result bound to another job, a failed result, incomplete member checks, a file not read or read in part). The
arguments and exit codes of each command are in the [CLI reference](../../reference/cli.md#tools-the-plugins-call):
`composition bind` exits 1 when a job is `unbound`, with the prepared review written all the same.

### Guard (`review_guard.py`)

**Example.** A key is written in `api/settings.py`. A reviewer that opens the file is refused, and so is a search
through the whole `api/` folder, because its results could show the key. The refusal names the file and how to leave
it out of the search. An `.env` that holds only a port number is read like any other file.

`review_guard write` walks the target under Daodan's perimeter, scans its text files with the secret check
(`scan_target`) and writes the guard file: `active`, the root, the writable roots, the flagged files as
`forbidden_paths`, optional `forbidden_globs`, the scan summary and the size and modification time of
every scanned file. `close` sets `active` to false.

The hook (`--hook`) reads the tool event from standard input and calls `evaluate`. It exits 2 with the reason on
standard error to refuse, 0 to allow. It acts when a guard file is found and active (`DAODAN_REVIEW_GUARD`, or
`.team-review/guard.json` in the working folder, the project folder or a parent), or when the caller is
`isolated-worker` or `isolated-worker-map`; otherwise it allows everything. A guard file that cannot be read refuses the tool.

| Tool | Refused when |
|---|---|
| Read, Write, Edit, NotebookEdit | the path is a forbidden path or matches a forbidden glob |
| Write, Edit, NotebookEdit | the target is the guard file; or it lies outside the writable roots (unless the policy says `allow_writes`) |
| Read | the file is not known clean and a live secret check finds a secret, cannot run, or the file is a PKCS#12 key store or exceeds the scan limit |
| Grep, Glob | the search path is forbidden |
| Grep | the path is outside the reviewed root and the writable roots; the scan at the review's start did not complete; the folder holds a forbidden file the `glob` or `type` does not exclude; or the search reaches more than 500 files that scan did not verify |

The writable roots are the policy's `writable_roots`; for an isolated worker with no policy they are
`.team-review/` and `.daodan/` under its working folder. A file is known clean when it lies in a writable root,
when it is one of Daodan's own packaged review files, or when its size and modification time equal those recorded
by the scan (`_is_verified_clean`). No file is refused for its name
([ADR](../../adr/2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)):
a key store is told by its first bytes
([ADR](../../adr/2026-12-21-withhold-a-pkcs12-key-store-whole-and-name-what-stays-unread.md)).
A link is never known clean: the live check reads it under its own name and the name of the file it leads to, so the
rules a name brings (an environment file's named settings) apply to a `.env` that leads to `settings.conf`.

The start scan reads binary files too: ripgrep 14.1.0 answers `-l` and `-c` for a binary file a Grep names, so an
unread binary would answer a pattern. In six corpus projects (17 December 2026, at `79866434`) the scan read 644 binary
files in about 4.0 s of its 22.9 s and flagged none. A text file over the 2 MB scan limit is forbidden as unchecked:
in one of the six (`mremoteng`, a 7.8 MB C# file) it refuses a Grep of a folder that holds it, unless `glob` or `type`
leaves it out.

### Learned facts (`review_experience.py`)

**Example.** In three reviews of a branch, the same reviewer says that `create_order` accepts a negative quantity,
and a second one, the verifier, finds the line that stops it. In the fourth, that reviewer is told so and leaves the
claim out, and the report says it did. If `create_order` was edited in between, the old verdicts no longer count.

The ledger is one append-only file of outcome rows in the project home, which must hold `.daodan/.daodan-root`; a
linked worktree shares the ledger of its main checkout (`checkout_home`).

- `record` derives the rows of one changeset review from the run record alone (`derive_rows`): for each finding the
  bound verification level selects (`selected`) and whose verifier check gives a verdict (`disposition`), one row
  per member, keyed by member, symbol, review basis, the symbol's three digests and the parser fingerprint.
  A `FALSE_POSITIVE` or `PREMISE_REFUTED` verdict without a located `file:line` counterexample is recorded
  `CONTESTED`. Rows are appended under an exclusive lock (`append_with_ended`).
- `brief` computes the facts for a prepared review. A fact exists for a member and a symbol when at least
  `form_after` reviews (3 by default, at least 2) say `FALSE_POSITIVE`, `PREMISE_REFUTED` or `USER_DISMISSED` at the
  same key and no row there says `REAL` or `USER_CONFIRMED`. A symbol whose digests changed has no fact.

### Report (`review_html.py`)

`render` reads `retained_findings` of a final report, or `findings` of a reviewer result, with their gaps, and
writes one standalone HTML page: an index by finding and by file, each finding ordered by severity, file and line,
the coverage gaps, and a block the reader pastes back with the fixes accepted or rejected. It adds no finding and
no judgement; an absent field is shown as `unknown`. Every text of the records, the reviewer's fields and the gaps,
goes through the secret check once for the page. With `--root` it shows the cited line and two lines around it,
masked by the secret check under the file's own name and the name it is cited by (a link, `.env` to `settings.conf`,
or the reverse); an environment file is shown like any other, so a short chosen value goes as the project wrote it
(the owner's rule of 10 December 2026). A secret the check finds in a cited file, a named setting among them, is
masked too wherever a record quotes it, since the records' check reads them under one name. A text the check
cannot read is `Not shown`, and so is a line of a PKCS#12 key store. A page built from reviewer results says that it
precedes verification.
The page and command count declared gaps and degraded dimensions. A member gap repeated in the
parent report counts once. Coverage, incomplete member names and the count of filtered findings
are displayed separately and pass through the same masking and escaping as the gaps.

### `doc_review.py`

`daodan doc_review` is a separate tool for a project's Markdown documentation
([CLI reference](../../reference/cli.md#tools-the-plugins-call)). No file of the `senior-review` plugin invokes it.

### How the review uses the map

The session reads the map through the MCP server of `codebase-map` ([MCP tools](../../reference/mcp-tools.md)), as
the plugin's preparation texts direct. The code takes four of those answers as files: the impact packet, the
stale-callers delta inside the context file, the technologies record (all `review_roster`) and the file inventory
(`review_roster`, and `composition` for coverage and the stack filter). `isolated-worker` calls no map tool, and
`isolated-worker-map` can query the review's map.

**Example.** The map of a shop is a month old, and so much code has changed that the map's own check asks for a
`full` new one. A review of the whole code refuses to start on that map. You refresh it, or you go on without it and
the review lists the gap `map withheld`.

With coverage, `composition bind` also binds the map run's code-review documents, read as files and not through the
MCP server. Its bindings must name `map`: the `changes.json` that the map's freshness gate writes
(`daodan snapshot diff .daodan/map/runs/<run-id> --out <dir> --verify`, which compares the run's own tree), or `null` (`--no-context`, or the
coordinator's choice). A non-null `map` without coverage is refused. `bind` takes the map only when its run is the one
the file inventory came from, the run is `complete`, the gate's `parent_run` names that run, its `recommendation` is
`none` or `incremental`, and the run holds at least one of `REVIEW_DOCUMENTS` (`02-interfaces.md`, `05-risks.md`).
Every discovery job that has `paths` (`review_experience.discovery_jobs`) lists those documents by path, SHA-256 and
size, with the lines the gate's `claims` cite as `stale`. No other job gets them: verification and full-context jobs,
other scopes. `premise-auditor` gets them as a discovery role of a deep roster, and never in Mode 1, which has no job.
No document text enters the prepared review. `estimate_tokens` adds each job's document bytes divided by four to its
initial context, which every turn reads again. `account` keeps every cell of a job open, noted
`map changed: <path>` while a listed document no longer matches its SHA-256, and `map not read: <path>` while it is in
neither `read` nor `partial` of the job's result. A partial map document or assigned context is
reported as `partial context` and keeps the job open. The worker reads the documents with `Read`, as hypotheses. Unless the bindings set `map_tools` to `false`, each of those jobs also carries
`map_run` and runs on `isolated-worker-map`, which may query that run
([ADR](../../adr/2026-12-18-run-review-jobs-in-waves-on-an-isolated-worker-with-the-gated-map-documents-and-its-read-only-queries.md)).

The same discovery jobs carry `passive`: the alerts the map run's links gave a handler (`passive.bind`), each with
its `handler`, for the job whose `paths` hold the handler's file (`passive.held`). The flow card and the MCP answer
show the same items. `bind` reads the links only when they are current (`flows.read_cached_links`) and computes
none. A handler whose file the gate lists as modified or removed delivers nothing. The prompts give each item as a
lead to confirm in the handler's code, never a finding alone: an HTTP 500 alone shows no traceback
([measure](../../../benchmarks/zap-proxy/README.md#reviewer-delivery-before-measurement)).

### Verification panel and cost guard: code and prompts

What the panel and the cost guard are is in the plugin's
[README](../../../plugins/senior-review/README.md#cost-guard). This table says which part is code.

| Part | Where it lives |
|---|---|
| The verification level of a rigor, and whether the critic runs | code: `review_roster.VERIFICATION`, `critic` |
| Refusing a role or a critic the roster lacks | code: `review_roster check` |
| The size of the verification cap in an estimate (25% of the discovery estimate) | code: `composition.VERIFICATION_CAP_RATIO` |
| Which findings a level selects, the confidence floor, and the verdict a check gives | code, after the fact: `review_experience.selected`, `disposition` |
| Dispatching the verifier and the critic, the order by severity, batching | prompts: `skills/review-quality-gates/references/verification-panel.md`, `skills/review-consolidation/references/team-review.md` |
| The budget during a review and stopping at it; labelling what was not verified | prompts: the same texts |

**Example.** A reviewer reports that `create_order` accepts a negative quantity. The verifier, which tries to prove
it wrong, answers that it is a false alarm but names no line that stops it. The finding stays in the report as
`contested`. With that line, it would be filtered out and only counted.

**Example.** A deep review ran six jobs, and the session cannot see how many tokens they used, so it may verify ten
findings. It has 3 `High` and 12 `Medium`. The 3 `High` go first, then 7 `Medium`. The last 5 stay in the report as
`unverified (cost-guard)`, which means that nobody checked them, not that they are wrong.

No code counts the tokens a review spends or stops a verifier: the cost guard is a rule the coordinator follows.

## Gaps

The review emits no gap kind of the pipeline. It reports its own, as text:

| Gap | Cause | Where |
|---|---|---|
| No impact packet, or one not bound to the candidate | callers and digest changes unknown | roster `gaps` |
| Technologies record of another snapshot | unit technologies unknown | roster `gaps` |
| Dependency comparison unavailable or incomplete | Check snapshot freshness, unit ownership and unmapped consumers as described under [Dependency changes](#dependency-changes) | roster and prepared review `gaps` |
| Unmatched content signals | applicability unknown; preparation must ground a skip | roster `gaps` |
| Identity absent from the catalog, or role file missing | the job is `unbound` | prepared review `gaps` |
| A file of the perimeter absent from the inventory | its cell stays open with no job | coverage cells |
| `map` bound to `null` in a review with coverage | discovery reads no map document | prepared review `gaps` (`map withheld`) |
| Passive alerts withheld: links not current while a passive record exists, or a handler changed since the run | no job carries those alerts | prepared review `gaps` |
| A passive scan not complete, or alerts without a single handler | those alerts reach no reviewer | prepared review `gaps` |
| A cell left `open` | the reason `account` gives | coverage |
| The secret check did not scan at the review's start | Grep is refused until the guard is written again | guard file `secretlint.status` |
| No project home, no ledger, unreadable ledger lines | no facts offered | facts `gaps` |

**Example.** The row on unmatched content signals. A change to `api/orders.py` holds none of the words that call the
performance reviewer. Daodan records `performance` as `unknown`, not as `no`, because slow code can lack a telling
word. Somebody has to look at the code before the review leaves that check out.

The guard does not match Bash, a limit listed with the other
[known secret holes](secrets-and-masking.md#known-secret-holes). A file that changed after the review's start is
checked again when a Grep reaches it.

## Handoffs

- **The person:** the HTML report, and the final report it is built from
  ([README](../../../plugins/senior-review/README.md)).
- **The explorer:** a result file with `retained_findings` or `findings`, named when the host closes an explorer
  request, is shown on the map's page ([Views and the project file](views-and-project-file.md)).
- **The next review:** the ledger's facts, offered by `review_experience brief`.
- **Models:** which texts reach which model is in [AI touchpoints](ai-touchpoints.md#inventory).
