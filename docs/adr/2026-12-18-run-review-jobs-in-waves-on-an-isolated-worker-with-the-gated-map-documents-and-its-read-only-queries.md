# Run review jobs in waves on an isolated worker without a shell, and give discovery jobs the gated map documents and two read-only map queries

- **Status:** Accepted
- **Date:** 2026-12-18

## Context

What a review costs depends mostly on two things: the initial context every helper rereads each turn, and the number
of coordinator turns. Reviews used the host's generic helper, which starts with about 128,000 tokens. The coordinator
dispatched one worker per turn and waited for it. A generic helper with a shell also makes reads hard to trace: it can
loop, truncate with `head`, write temporary files or run code.

The change was measured on 2026-11-08, with Sonnet 5.5 on the `app/` fixture of the `whole-source-coverage`
benchmark, before the single verifier existed. Both setups found the same defects:

| Measure | Generic helper | Isolated worker |
|---|---|---|
| Initial context (tokens) | 128,300 | 20,400 |
| Cost (USD) | 13.42 | 6.49 (−52%) |
| Time (s) | 2,817 | 909 (−68%) |

A map run holds two documents that the map itself names for code review, `02-interfaces.md` and `05-risks.md` (the
«Code review» row of its quick reference), and it writes both at every depth. They reached discovery only through an
optional step of the coordinator. In two trials of the `review-recall` benchmark on `typer` no worker opened the map.
In the third trial the freshness check, given the run's name instead of its folder, reported every file changed, and
the review kept the map as leads that no worker read. In the fourth the map was fresh, but the coordinator skipped the
«Codebase Map Context» step of `code-review.md`, so configuration `map-docs` ran as `source-only` would. The map's own `05-risks.md` already
named 11 of that review's 33 findings, the first five Medium ones among them.

The documents are text written once. The map's graph also answers questions about one symbol: who calls it, what it
writes, where the data it reads comes from. A discovery worker had no way to ask: it has no map tool, and the tool
that follows a flow from a node, `codebase_map_flows`, also records rules, cards and the system map, with a
description every turn would reread. `flows.investigate`, which also follows the alternatives a trace stops at, had no
tool at all. The `context-retrieval` benchmark had shown that more graph neighbours given up front lower the result
(Starlette from 63 to 55, Click from 53 to 33, Jinja2 from 49 to 28), so what a worker gets must be what it asks for.

## Decision

- The plugin registers the agent `senior-review:isolated-worker` (`plugins/senior-review/roles/isolated-worker.md`).
  It has the tools `Read`, `Write`, `Glob` and `Grep`, no `Bash`, and `model: inherit`. It writes only its assigned
  output path.
- Discovery jobs, adversarial verifiers and the completeness critic all run on this worker. Catalog roles are files it
  loads, not separate agents.
- With a bound map, a discovery job may also query the map run its documents come from, read only, unless the
  review is asked to withhold the queries (`--no-map-tools`):
  - `composition.bind` writes the run on each discovery job that lists the map's documents, as `map_run`. The
    binding `map_tools: false` withholds it from every job; `true` is accepted only with a bound map.
  - A job with `map_run` runs on a second registered agent, `senior-review:isolated-worker-map`
    (`plugins/senior-review/roles/isolated-worker-map.md`): the same worker and the same four tools, plus
    `codebase_map_graph` and `codebase_map_trace` of the `codebase-map` plugin's server. No other job, no verifier
    and no critic runs on it.
  - `codebase_map_trace` (`MapService.trace`, `daodan/core/mcp_server.py`) is annotated read-only and has no
    parameter that records: it answers one flow from a node, and with `uncertain` the investigation of
    `flows.investigate`. Its answer passes the secret mask every tool answer passes (`mcp_server._invoke`).
  - The worker asks only when a check on its `paths` depends on code the job did not give. An answer is a lead: the
    worker reads the source it names and cites that, with `premise_provenance` `shared-context` or `mixed`
    (`daodan/review/reviewer-common.md`).
  - It is the default by the owner's decision of 18 December 2026, taken before `review-recall` measured
    `flow-groups` against `map-queries`. That measure, on cases from two projects, decides whether it stays.
- All discovery jobs start together in one wave. Each job is blind to the others. Verification runs in severity
  waves.
- With coverage, unless the bind sets `map` to null, each discovery job reads the gated map run's code-review
  documents its job record lists, as hypotheses:
  - `composition.bind` requires `map` in the bindings whenever `coverage` is bound. Its value is the path of the
    `changes.json` that the map's freshness gate writes
    (`daodan snapshot diff .daodan/map/runs/<run-id> --out <dir> --verify`, the run's own tree), or `null` for a review without
    the map (`--no-context`, or the coordinator's explicit choice). A non-null `map` without `coverage` is refused.
  - `bind` takes the map only when its run is the one the coverage inventory (`coverage.files`) came from, the run is
    `complete`, the gate's `parent_run` names that run and its `recommendation` is `none` or `incremental`. A `full`
    recommendation is refused with its `reasons`. The run must hold at least one of `composition.REVIEW_DOCUMENTS`
    (`02-interfaces.md`, `05-risks.md`).
  - Every discovery job (`review_experience.discovery_jobs`) that has `paths` lists each of those documents with its
    path, SHA-256 and size. Where the gate's `claims` cite lines of a document, the job lists them as `stale`. No
    document text enters the prepared review.
  - The worker reads each listed document whole before its `paths`, as one earlier observer's hypotheses: where to
    look, never what is true (`daodan/review/reviewer-common.md`). It uses no `stale` line. It re-derives each premise
    from source and seeks what refutes it. A premise it confirms is its own finding, with `premise_provenance`
    `shared-context` or `mixed` and `<document>:<line>` in `evidence`. Silence in the map proves nothing.
  - Premise derivation (`premise-auditor`, Mode 1) receives no map document. `bind` lists none on a verification job;
    the adversarial verifier and the completeness critic keep the complete run they already had, the one the documents
    come from, to check a `<document>:<line>` citation.
- The worker reads files in parallel with `Read`, so per-file coverage stays verifiable.
- Actions that need a shell or a container stay with the coordinator: `git`, reproductions in Daodan's container,
  fixes.
- There is no fallback. If the host has no isolated binding, the review declares jobs, verification and critic
  unavailable and stays incomplete. A verification check counts only when this worker delivered it
  (`review_experience.lens_check`).

## Alternatives considered

- The host's generic helper: rejected. Its initial context is about six times larger, and its shell makes its reads
  hard to trace.
- A worker with `Bash`: rejected. Its reads could not be traced, and it could run code or write to `/tmp`.
- One worker per coordinator turn: rejected. It needs dozens of turns.
- The map left to an optional step of the coordinator: rejected. In two trials out of two no worker opened it.
- Each job's lines of the documents copied into the prepared review: rejected. The prepared review names files by path
  and digest and holds no text, and the copy would bring Secretlint into `bind`.
- Line ranges for each job to read: rejected. They need many partial reads, and the guard scans the whole file with
  Secretlint on each read outside the review's root.
- The document paths alone, without the freshness gate: rejected. A stale map, or one of another tree, would bind.
- `05-risks.md` alone: rejected. It loses the interfaces and their contracts.
- The four documents of the coordinator's former step (`01`, `03`, `04`, `05`): rejected. A lite map has no `03` and
  no `04`.
- Each job's part of the documents: not designed. The choice is reopened if `map-docs` of `review-recall` costs
  more than 1.5 times `source-only`.
- Refusing an `incremental` map: rejected. Its unchanged lines still hold, and the changed ones are `stale`.
- A map digest in the reviewer result as proof of reading: rejected. A worker without a shell can only copy the
  digest its job carries. `account` checks what the result declares in `read` or `partial`; the reads themselves are
  counted by `review-recall`.
- Verifying every finding the map suggested, at every severity and with more verifiers: rejected. It follows the
  verification rules of any `shared-context` or `mixed` finding.
- `codebase_map_flows` given to the worker as it is: rejected. It records rules, cards, the system map and path
  decisions, and its description is long.
- The review guard narrowing the parameters of a map call: rejected. The hook matches `Read`, `Write`, `Edit`, `Glob`,
  `Grep` and `NotebookEdit` and sees no MCP call, and the rule would be written by hand on the form of one call.
- Every read-only tool of the server: rejected. Each description is reread every turn, and more context given up
  front lowered the result in `context-retrieval`.
- One worker that always has the two queries: rejected. `--no-map-tools` would withhold nothing, and the three configurations
  of `review-recall` that run without the queries could not be measured.
- The queries only on request until measured: the first version of this decision, replaced by the owner's on
  18 December 2026.
- The coordinator answering the workers' questions: rejected. The jobs run in one blind wave, and a question would
  need a second round for each.

## Consequences

- Token estimates start from `composition.WORKER_BASE_TOKENS = 20_000`. A job that carries the map adds its
  documents' bytes divided by four to its initial context (`composition.estimate_tokens`), which every turn reads
  again: the cost grows with the job's turns, so with its files.
- On a host without an isolated binding, a review is incomplete by design.
- The `PreToolUse` guard (`daodan/core/review_guard.py`, `evaluate`) applies to every `Read`, `Write`, `Glob` and `Grep` of either worker,
  even outside an active review. Without an active guard that names writable roots, its writes are confined to
  `.team-review/` and `.daodan/` under the working directory.
- `composition.account` keeps every cell of a job open, noted `map changed: <path>`, while one of its map documents no
  longer matches the digest `bind` recorded, and noted `map not read: <path>` while one is in neither `read` nor
  `partial` of the result. Nothing reruns the job: its files stay open and the coverage is incomplete.
- Leaving the map out is an explicit `null`: the prepared review records it with the gap
  `map withheld: no job carries the Codebase Map`, and the output of `bind` says it.
- Every discovery job reads the same documents, so two roles that confirm the same line of the map are an echo, not a
  corroboration. At `standard` rigor a `Medium` or `Low` finding the map suggested stays unverified, like any other.
- The workers may follow `05-risks.md` and find less elsewhere. Only `source-only` against `map-docs` of `review-recall`, on cases from two
  projects, measures it, and its decision rule says whether the map stays bound by default.
- In a deep review `premise-auditor` is a discovery role of the roster, so its coverage jobs carry the map like the
  others. A blind `input_mode` would keep the map from it; it is not part of this decision.
- The gate's `changes.json` records neither whether `--verify` ran nor an expiry, so an old check passes `bind`.
  Strengthening it is a change of `daodan/core/snapshot.py` (`_change_record`), or `bind` computing freshness itself.
- A review without coverage (a changeset, a pull request, a light review) binds no map: `bind` refuses a non-null
  `map` there, and nothing mechanical gives its jobs the documents.
- The worker with the queries starts with two more tool descriptions than the 20,000 tokens measured, and
  `estimate_tokens` does not count them or its calls: the cost of a review with the queries is what `review-recall`
  measures. Since the default changed, the estimate of every review with a map is low by that much.
- An answer of `codebase_map_graph` on several files can exceed what the harness returns to a worker in one result:
  in the first trial one of six calls did (294,000 characters) and reached the worker as a file to read.
- No guard sees a map call. What keeps the worker from writing is its list of tools: a test holds every map tool of
  the role among those the server annotates read-only (`tests/test_senior_review_worker.py`).
- A worker that asks the map may stop at what the map knows. `unnamed_recall` of `review-recall` measures it.
- The measurement of the worker predates the single verifier. The benchmark that holds it is no longer in the
  repository, so the figures above are its record.

## Evidence

- [`benchmarks/review-recall/README.md`](../../benchmarks/review-recall/README.md), «Result», trials 3 and 4
- [`phase-7.md`](../../plugins/codebase-map/skills/map/references/phase-7.md), «Quick Reference: Which File to Consult»
- [`plugins/senior-review/README.md`](../../plugins/senior-review/README.md), «Execution: one isolated worker, waves and
  mechanical blocks»
- [`tests/test_senior_review_worker.py`](../../tests/test_senior_review_worker.py)
- [`tests/test_senior_review_composition.py`](../../tests/test_senior_review_composition.py)
- [`tests/test_codebase_map_mcp.py`](../../tests/test_codebase_map_mcp.py), `SystemMapServiceTests`: the trace
  answers what `codebase_map_flows` answers for a start, and records nothing
- [Claude Code subagents](https://code.claude.com/docs/en/sub-agents): `tools` takes MCP tools available in the main
  conversation, and a plugin's agent ignores only `hooks`, `mcpServers` and `permissionMode`. An agent of one plugin
  naming the server of another is not stated there. The first trial of configuration `map-queries` (18 December 2026, `typer`,
  the internal gateway's model) showed it works: its seven discovery workers ran on `isolated-worker-map` and called
  the two tools six times. That review stopped at its spending cap before its report. The eighth trial (Claude
  Sonnet 5.5) finished with its report: its fifteen discovery workers ran on `isolated-worker-map`, read every map
  document and called neither tool

## Related

- [Compute a review's flow units in the bind and give each job its cut links, by default with a bound map](2026-12-19-compute-a-reviews-flow-units-in-the-bind-and-give-each-job-its-cut-links.md)

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Leave no project file out for its name; mask secrets with Secretlint, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
- [Anchor review findings to file and line and verify them in isolation](2026-12-11-anchor-review-findings-to-file-and-line-and-verify-them-in-isolation.md)
- [Verify each review finding with one adversarial verifier under a dynamic budget](2026-12-11-verify-each-review-finding-with-one-adversarial-verifier-under-a-dynamic-budget.md)
