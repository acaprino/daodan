# Separate call declarations from implementation evidence

- **Status:** Accepted
- **Date:** 2026-12-21

## Context

A call through an interface can resolve to its declaration while several classes
implement the method. A missing dependency can leave just one visible implementation.
Counting that survivor as the only possible target makes the answer more confident
as coverage falls.

## Decision

Keep the declaration when the static evidence identifies it. In
[`edge_view._store_answer`](../../daodan/core/edge_view.py), distinguish an indexed
definition from an end reached through an implementation link. With a single
interface or protocol declaration, select a concrete implementation only if the
coverage is complete, exactly one concrete implementation is identified and no
external or uncertain alternative remains. Keep `declaration_id` alongside the
selected target.

The [semantic reader](../../daodan/core/languages/semantic.py) marks a method
without a body as a contract: an interface's, an abstract or a native one. Methods
with their own bodies remain definitions, including default interface methods.
Use the grammar's body node for this distinction. A Python function records
whether its body is trivial (`_py_trivial`); which of those still leave a call
open is decided in
[Keep the destinations a call leaves open beside the links](2026-12-21-keep-the-destinations-a-call-leaves-open-beside-the-links.md).

When the contract is known but the implementation is undecided, retain the
declaration as the static target, list the supported `implementation_candidates`
and explain the `implementation_gap`. A lone implementation reached without a
direct declaration remains a candidate under partial coverage. A direct static
link can remain valid even if another part of the index is incomplete.

## Alternatives considered

- Select the first visible implementation. Results would depend on index order and missing files.
- Discard every link in a partial index. That would lose supported direct calls along with uncertain choices.

## Consequences

Measure direct links and calls with multiple possible destinations separately.
A fresh index can still contain holes. An observed execution documents the path
taken in that run. Other possible implementations remain visible for review.

## Evidence

- [Static resolution and coverage](../architecture/steps/05-link-calls.md)
- [Complete and partial implementation evidence](../../tests/test_codebase_map_edge_view.py)
- [Paired caller and target shifts](../../benchmarks/minimum-product/test_edited_calls.py)
- [Interface and implementation locations](../../benchmarks/minimum-product/interfaces.tsv)
- [Twenty labelled calls](../../benchmarks/minimum-product/w2.md#calls-d052)

## Related

- [Resolve calls through one evidence model over SCIP indexes from the official compilers](2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md)
- [Cite observed links as evidence that a call happens](2026-12-19-cite-observed-links-as-evidence-that-a-call-happens.md)
