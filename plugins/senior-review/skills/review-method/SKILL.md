---
name: review-method
description: >
  Unified review engine: the light review and the branch review (variants team-review and pr-review, and code-review), including signal-selected stack specialists.
  TRIGGER WHEN: the user asks to review current changes, a commit, a file, a plan, a specification, a document, a branch or a pull request for defects, or a host review entry/lifecycle phase runs a review.
  DO NOT TRIGGER WHEN: establishing the root cause of a reported failure without reviewing an artifact (use investigation-method), or removing dead code (use application-cleanup-method).
---

# Unified review method

Input: variant, target/flags, output root; optional same-snapshot `prepared` bundle.
Preparation resolves absent `shape` (`light`/`branch`) and `target-kind`
(`changeset`/`plan`/`spec`/`doc`). Output: native report and project-result envelope.

The first action of every review is loading `senior-review:review-preparation`
(step 1), unless a prepared bundle exists. Whoever cannot follow this method says
so in the first line of the reply and stops; it never reviews on its own.

Before either shape, verify the [Codebase Map prerequisite](../../README.md#prerequisite):
the entire project's map must already be complete.

**Shape `light`:** read only `references/light.md` in this method. Branch uses
`team-review`, or `pr-review` for a pull request, through these steps.

Do not delegate execution to another workflow or nested lifecycle scheduler.
Team-review Phase 1 runs in the coordinator's context with the complete run's
Codebase Map tools; it dispatches nothing and starts no analysis.
Keep one review preparation and final report owner; required workers retain isolation.

The isolated-worker binding is `senior-review:isolated-worker`, four tools
(`Read, Write, Glob, Grep` — no `Bash`) and no host extras: discovery jobs, the
adversarial verifier and the completeness critic run on it, batching parallel
`Read` calls in one turn so every read is verifiable. Operations that need shell
or Daodan's container (`git` history/hygiene, container reproduction, fix/test
runs) stay with the coordinator. A discovery job that carries `map_run`
(every one with a bound map, unless `--no-map-tools`) runs on `senior-review:isolated-worker-map`, the same worker with
two read-only queries of that map run. The plugin registers no other agent. A catalog identity
(`senior-review:<name>`) names a role of the Daodan application, not an agent:
it runs on the isolated worker, whose brief gives the role file
`<root>/roles/<name>.md` to read first (`root` of `CATALOG.json`, from
`daodan composition catalog`; a composition is its members' files), and its
delivery keeps the identity as `role`. Where the host has not registered it, declare those workers unavailable
and the review incomplete; never substitute the host's generic worker or invent a role.
Dispatch in waves: every worker of one step that depends on no other goes out in a
single turn, and the coordinator waits for that wave's results without spending a
turn per worker. The README section "Execution: one isolated worker, waves and mechanical blocks" gives the reason and an example.
Bind scope, authorization, budget, report path and delivered/failed outcome for
every brief. If no isolated binding exists, declare the missing independence.

1. Load `senior-review:review-preparation`, unless a prepared bundle exists.
   Validate target, run, snapshot, knowledge schema/candidate/fingerprints/scope,
   delivery IDs and applicable activation evidence or skip/gap reason. Reprepare
   stale or incomplete bindings against this candidate, without another run or
   duplicate dispatch.
2. Read `references/<variant>.md`. Dispatch validated `jobs` once each, in one wave, under
   preparation's `references/composition.md`, including stack members. The roster
   supplies coverage obligations, never another dispatch list. Core inputs remain
   canonical in `senior-review:review-quality-gates`; stack members use their
   provider definitions and shared preparation. Preserve `knowledge_selection`;
   assign scoped `knowledge_ids`, fingerprint and exact catalog load/reference
   bindings. Workers read assigned knowledge, apply it against source and return
   `knowledge_usage` with scope, worker, hashes, references and application evidence.
   Account for knowledge lenses in the same ledger.
   No worker receives peer findings before delivery.
   Use isolated contexts and the host's coordination mechanism.
   Account for every selected worker before starting consolidation.
   Each member retains canonical checks, coverage and finding references.
   Context and verification keep separate inputs and deliveries.
3. Load `senior-review:review-consolidation` with native results. Finish it before
   the variant's output/fix tail.
4. Code review then reads `references/code-review-delivery.md`; team/PR delivery
   stays in consolidation. Execute delivery and authorized fixes once. Application
   subtraction uses `senior-review:application-cleanup-method`; significant semantic
   refactors return to the caller's development plan, never cleanup.

Read-only review preserves application files and preexisting edits.
Before accepted fixes use the host run-record mechanism for preflight,
authorizations, baseline, candidate gate and owned recovery. If it is absent,
declare those gates unavailable. Commit/publication require separate
authorization; review grants neither.
