# Run review jobs in waves on one isolated worker without a shell, and give discovery jobs the gated map documents

- **Status:** Accepted
- **Date:** 2026-12-12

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
«Codebase Map Context» step of `code-review.md`, so configuration B ran as A would. The map's own `05-risks.md` already
named 11 of that review's 33 findings, the first five Medium ones among them.

## Decision

- The plugin registers one agent, `senior-review:isolated-worker` (`plugins/senior-review/roles/isolated-worker.md`).
  It has the tools `Read`, `Write`, `Glob` and `Grep`, no `Bash`, and `model: inherit`. It writes only its assigned
  output path.
- Discovery jobs, adversarial verifiers and the completeness critic all run on this worker. Catalog roles are files it
  loads, not separate agents.
- All discovery jobs start together in one wave. Each job is blind to the others. Verification runs in severity
  waves.
- With coverage, unless the bind sets `map` to null, each discovery job reads the gated map run's code-review
  documents its job record lists, as hypotheses:
  - `composition.bind` requires `map` in the bindings whenever `coverage` is bound. Its value is the path of the
    `changes.json` that the map's freshness gate writes
    (`daodan snapshot diff .daodan/map/runs/<run-id> <target> --out <dir> --verify`), or `null` for a review without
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
- Each job's part of the documents: not designed. The choice is reopened if configuration B of `review-recall` costs
  more than 1.5 times A.
- Refusing an `incremental` map: rejected. Its unchanged lines still hold, and the changed ones are `stale`.
- A map digest in the reviewer result as proof of reading: rejected. A worker without a shell can only copy the
  digest its job carries. `account` checks what the result declares in `read` or `partial`; the reads themselves are
  counted by `review-recall`.
- Verifying every finding the map suggested, at every severity and with more verifiers: rejected. It follows the
  verification rules of any `shared-context` or `mixed` finding.

## Consequences

- Token estimates start from `composition.WORKER_BASE_TOKENS = 20_000`. A job that carries the map adds its
  documents' bytes divided by four to its initial context (`composition.estimate_tokens`), which every turn reads
  again: the cost grows with the job's turns, so with its files.
- On a host without an isolated binding, a review is incomplete by design.
- The `PreToolUse` guard (`daodan/core/review_guard.py`, `evaluate`) applies to every call this worker makes, even
  outside an active review. Without an active guard that names writable roots, its writes are confined to
  `.team-review/` and `.daodan/` under the working directory.
- `composition.account` keeps every cell of a job open, noted `map changed: <path>`, while one of its map documents no
  longer matches the digest `bind` recorded, and noted `map not read: <path>` while one is in neither `read` nor
  `partial` of the result. Nothing reruns the job: its files stay open and the coverage is incomplete.
- Leaving the map out is an explicit `null`: the prepared review records it with the gap
  `map withheld: no job carries the Codebase Map`, and the output of `bind` says it.
- Every discovery job reads the same documents, so two roles that confirm the same line of the map are an echo, not a
  corroboration. At `standard` rigor a `Medium` or `Low` finding the map suggested stays unverified, like any other.
- The workers may follow `05-risks.md` and find less elsewhere. Only A against B of `review-recall`, on cases from two
  projects, measures it, and its decision rule says whether the map stays bound by default.
- In a deep review `premise-auditor` is a discovery role of the roster, so its coverage jobs carry the map like the
  others. A blind `input_mode` would keep the map from it; it is not part of this decision.
- The gate's `changes.json` records neither whether `--verify` ran nor an expiry, so an old check passes `bind`.
  Strengthening it is a change of `daodan/core/snapshot.py` (`_change_record`), or `bind` computing freshness itself.
- A review without coverage (a changeset, a pull request, a light review) binds no map: `bind` refuses a non-null
  `map` there, and nothing mechanical gives its jobs the documents.
- The measurement of the worker predates the single verifier. The benchmark that holds it is no longer in the
  repository, so the figures above are its record.

## Evidence

- [`benchmarks/review-recall/README.md`](../../benchmarks/review-recall/README.md), «Result», trials 3 and 4
- [`phase-7.md`](../../plugins/codebase-map/skills/map/references/phase-7.md), «Quick Reference: Which File to Consult»
- [`plugins/senior-review/README.md`](../../plugins/senior-review/README.md), «Execution: one isolated worker, waves and
  mechanical blocks»
- [`tests/test_senior_review_worker.py`](../../tests/test_senior_review_worker.py)
- [`tests/test_senior_review_composition.py`](../../tests/test_senior_review_composition.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Leave no project file out for its name; mask secrets with Secretlint, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
- [Anchor review findings to file and line and verify them in isolation](2026-12-11-anchor-review-findings-to-file-and-line-and-verify-them-in-isolation.md)
- [Verify each review finding with one adversarial verifier under a dynamic budget](2026-12-11-verify-each-review-finding-with-one-adversarial-verifier-under-a-dynamic-budget.md)
