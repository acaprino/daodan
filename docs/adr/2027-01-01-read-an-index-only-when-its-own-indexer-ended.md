# Read an index only when its own indexer ended, and keep every one that did

- **Status:** Accepted
- **Date:** 2027-01-01

## Context

One container run of step 5 often holds more than one result: several Go modules, Rust workspaces or C and C++ builds,
or one index followed by a pass that only adds causes to it. Before this decision the adapters disagreed. Some threw
away every result when the container was cut at its time limit, even the ones already written. Others read whatever
index file they found, half written or half copied, and the language could look complete.

**Example.** The shop has three Go modules. The container is cut while the third is indexed. Two indexes are whole, and
beside them lies the first half of a third file. The map should keep the two, and must not read the third.

## Decision

- An index is read only with proof that its own indexer ended with code 0. The proof is the indexer's exit code, written
  by the run's script beside the index, or the end of the script itself. The presence of a file is never the proof.
- The proof holds also when the container was cut later. What had ended is kept, and each unit without an index is a
  `build_not_indexed` gap with its cause: cut off, not reached, or the tool's own error.
- Nothing is read of a run in state `failed`: its outputs may be half copied. A copy inside the container that fails
  counts as such a run.
- A file that comes back and cannot be decoded, or a document outside the checkout, costs only itself
  (`GraphBatch.unread`, `code_graph.Index`).
- Two exceptions, whose index holds what the tool could compile. A scip-clang that ended with an error code, in a run
  that was not cut, is read with an `analysis_failed` gap. The index scip-java leaves of a build that ended with an error
  is read for Kotlin with a `build_failed` gap. The preparation makes that index, so a later cut takes nothing from it.
- A step that adds to an index writes its own file, which takes the index's place only once the step ended well. The
  Java index of a Maven build stays when adding its Kotlin fails, with a `build_failed` gap.
- An incomplete result is `partial`, is never promoted to the cache of complete indexes, and is asked again at the next
  analysis. The kinds that make it so are in one list, `analyzer_strategy.INCOMPLETE_GAP_KINDS`. That file is part of
  each graph's fingerprint, so a kind added there judges the stored graphs again.
- A second run that gives nothing does not delete what the first one gave (`indexers.jvm`, another JDK).

## Alternatives considered

- Read every index file that decodes: a cut stream of SCIP messages can decode, so a half index would look whole.
- Drop the whole language when its container is cut: it loses evidence that is already proven.
- One container for each unit: each would prepare the same dependencies again, and the time would grow with the units.

## Consequences

- A language can be `partial` for a reason that no longer applies to most of its files. The gaps name the units.
- A permanently broken unit makes the analyzer run again at every analysis.
- A cut shows two gaps: `time_limit_reached` names the container, `build_not_indexed` the unit.

## Evidence

- [`benchmarks/scip-indexing`](../../benchmarks/scip-indexing/README.md)
- `tests/test_codebase_map_indexers_go.py`, `_rust.py`, `_clang.py`, `_csharp.py`, `_jvm.py`, `_ts_py.py`,
  `tests/test_codebase_map_css_stage.py`, `tests/test_codebase_map_code_graph.py`

## Related

- [Keep only complete safe SCIP records when a protected value blocks an index](2027-01-01-keep-only-complete-safe-scip-records.md)
- [Give each analyzer one time limit, shared by its units](2027-01-01-give-each-analyzer-one-time-limit-shared-by-its-units.md)
- [Run analyzers lightest first and stop the heavier ones after an out-of-memory](2026-12-11-run-analyzers-lightest-first-and-stop-heavier-ones-after-an-out-of-memory.md)
