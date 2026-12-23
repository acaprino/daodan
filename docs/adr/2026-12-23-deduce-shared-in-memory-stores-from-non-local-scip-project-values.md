# Deduce shared in-memory stores from non-local SCIP project values

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

Applications frequently pass state across requests or background threads through module-level containers or class and
struct fields in memory (dictionaries, maps, deques, concurrent maps, or third-party cache objects). Without a `flow-rules`
entry, `flows.link_facts` emitted no `store:*` links for those containers, leaving internal cache and state nodes
isolated and failing `_effect_store_proved` on flows whose terminal effect mutates in-process state.

Meanwhile, `code_graph.Traversal._binding` intentionally records `binding_id` only for single-assignment bindings that
nothing writes again, so `flows.Facts.constants` never folds a mutable variable as a string constant. For fields
assigned in a constructor (`this.cache = ...`) or variables reassigned at run time, the snapshot declaration identity of
the SCIP `project-value` end was dropped.

## Decision

- `code_graph.non_local_value_symbol` identifies SCIP symbols whose descriptor chain ends on a `term` and contains no
  `method`, `parameter` or `type-parameter` descriptor (excluding `#local` symbols and callable, type, module or macro
  kinds). `code_graph.Traversal._value` records the corresponding non-local snapshot declaration (or `file::Type.member`
  when an instance attribute has no separate class-body declaration) on `End.value` and `payload["value_id"]` without
  weakening `End.binding` / `binding_id`. `edge_view.load_edge_view` exposes `value_id` on `project-value` reads.
- `daodan/core/memory_stores.py` (`collect`), invoked by `flows.link_facts`, emits deterministic `scrive` and `legge`
  accesses on `store:memory/<file>/<qualified_name>` (with `origin: "dedotto"` and generator `analysis`) when a
  non-local SCIP `project-value` in non-test code has both at least one container mutation (`scrive`) and at least one
  container read (`legge`):
  - container indexing writes or deletions (`V[k] = expr`, augmented/update forms, `del V[k]`, `delete V[k]`) vs
    indexing reads, membership checks (`in` / `not in`) and container iteration;
  - postfix method chains (`V.m1(...).m2(...)`) where every call resolves exclusively to SCIP `external` symbols (none a
    project callable or contract, none in `http-clients.json`, and none in a package tied to an external service by
    `_package_services`), classified as `scrive` when the outermost call's return value is discarded at statement level
    and as `legge` when the return value is consumed.
- A non-local value whose outer type annotation names a project class or interface, whose methods resolve to a project
  callable or open contract, or whose enclosing callable is already governed by a `callee` store/route/entry rule in
  `flow-rules.json` is excluded.
- `system_map._owns` and `system_map._effect_store_proved` treat an explicit symbol member `path::symbol` on a map node
  as owning `store:memory/<path>/<symbol>` (and nested members under it), so an internal `entità` node naming the field
  or variable symbol verifies both arrows and effect reachability without requiring a hand-written `store:` member.

## Alternatives considered

- Per-library tables of cache types and method names (such as Guava, Caffeine, `Map.set`, `dict.get`): rejected; word
  lists and library-specific branches overfit known libraries and miss custom or standard containers in other languages.
- Weakening `code_graph.Traversal._binding` / `binding_id` to include mutable variables: rejected; `Facts.constants`
  relies on `binding_id` naming only immutable single-assignment bindings.
- Emitting `store:memory/*` on lexical `--no-engine` snapshots or on scalar variable reassignments (`self.table = x`):
  rejected; without SCIP call resolution a receiver's method cannot be proven external rather than a project dependency
  or service SDK, and scalar configuration variables are not keyed data stores.

## Consequences

- Shared in-memory caches and collections across Python, TypeScript/JavaScript, Java, Kotlin, Go, Rust and C# produce
  verified `store:memory/<file>/<qualified_name>` links with `rules=[]`, while read-only constants, write-only loggers
  or locks, local variables, scalar fields, injected project services/repositories, HTTP clients and external service
  SDKs emit zero stores.
- Mutations performed through a non-void call whose return value is also inspected by the caller (`old = cache.put(k, v)`)
  are classified conservatively as `legge` unless another site mutates the container as a statement or via indexing.
- `tests/test_codebase_map_link_types.py` parses `daodan/core/memory_stores.py` alongside `flows.py` and `link_types.py`
  to guarantee that zero framework, library or tool identifiers enter the module.

## Evidence

- [`docs/concepts/flows-and-links.md`](../concepts/flows-and-links.md#how-a-link-is-assembled-from-two-ends),
  «How a link is assembled from two ends»
- [`docs/concepts/map-model.md`](../concepts/map-model.md#what-verified-means), «Evidence for the effects»
- [`daodan/core/memory_stores.py`](../../daodan/core/memory_stores.py),
  [`daodan/core/code_graph.py`](../../daodan/core/code_graph.py),
  [`daodan/core/edge_view.py`](../../daodan/core/edge_view.py),
  [`daodan/core/system_map.py`](../../daodan/core/system_map.py)

## Related

- [Prove call-return arrows, unambiguous member scopes, interpolated strings and runtime wrappers](2026-12-23-prove-call-returns-unambiguous-scopes-and-runtime-wrappers.md)
- [Keep store reads beside the directed flow](2026-12-23-keep-store-reads-beside-the-directed-flow.md)
- [Resolve calls through one evidence model over SCIP indexes from the official compilers](2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md)
- [Make every edge in deterministic code, mark its generators, and keep it no more certain than its nodes](2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)
