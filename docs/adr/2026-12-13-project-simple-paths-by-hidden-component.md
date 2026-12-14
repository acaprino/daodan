# Project simple paths by hidden component

- **Status:** Accepted
- **Date:** 2026-12-13

## Context

When a user hides nodes, one arrow can stand for many simple paths to the next visible node. Listing
paths until a shared allowance runs out makes unrelated arrows depend on which source comes first.
A cycle can also make an edge appear to support a connection that would require visiting a vertex twice.

## Decision

`daodan/core/system_levels.py` supplies both the system map and `app_view._filter`.

- `_contract` drops self-loops and prunes nodes that cannot reach a visible vertex. `_cycles` uses
  Tarjan's algorithm on the remaining hidden nodes. Inside a component a simple path cannot return
  to its sole entrance or depart from its sole exit. In a bidirectional tree, forbidding an immediate
  reversal suffices. A second pass identifies cycles still requiring a check.
- `_project` uses breadth-first search (BFS) from each visible source to the next visible nodes.
  Prefixes share continuations by vertex, weakest grade, incoming representation at an entity,
  profile, conflict flag and previous vertex within a bidirectional tree. A step without a profile
  is common to all. Two distinct named profiles cannot share a path.
- For each result, follow predecessors backwards. On acyclic routes and bidirectional trees every
  such transition contributes. Where a cycle remains, `_witness` searches for a simple path containing
  the transition. Join the two BFS trees first. If a node repeats, start best-first conflict-based
  search. After `CBS_BEFORE_FLOW` expansions, use `graph_algorithms.disjoint_paths_checker` to
  check for a common dominator of both halves or a 2-unit split-vertex flow. Build the graph and
  dominator trees on first use and share them across steps leading to the same labelled result.
  If neither check settles the question, continue up to `WITNESS_BUDGET` expansions and report
  a gap if more are needed. Keep the proofs of each successful path once. A refusal or incompatible
  representation produces a gap with a path exhibiting its cause. Report the fewest causes first.
- Steps enter the search in one canonical order, so arrows, proofs and gaps do not depend on the order
  of the input. An arrow keeps a conjunction only when all its paths share it. Test for a path
  avoiding each condition after collecting proofs so optional labels do not multiply search states.
- In the graph's `hide` view, keep real junctions dim when expanding them would yield more pairs
  than both `app_view.BLOCK` and the sum of their visible input and output counts. Check each
  profile with its common steps. Visible inputs and outputs are propagated across the condensed hidden
  subgraph, so adapter layers in front of a hub do not hide it. Keep the incident edges and their
  evidence. This display rule belongs to `app_view`. A hidden member of an open frame that no visible
  pair certifies is anchored to its frame, so the frame keeps its arrows and members do not join through it.

## Alternatives considered

- A global step limit makes the answer depend on traversal order. A separate limit per component
  can still discard the only compatible prefix for an exit.
- [NetworkX](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.simple_paths.all_simple_paths.html)
  yields paths one by one and [rustworkx](https://www.rustworkx.org/apiref/rustworkx.all_simple_paths.html)
  returns a list. Both expand every combination of branches to collect all proofs. NetworkX is used for
  the parts it has whole: Tarjan, BFS, condensation, dominators and node-disjoint paths.
- An unbounded depth-first conflict-based search: exact, but a 21-node component held a request for more
  than 120 s (the 2026-12-14 review). Deciding two disjoint paths with given ends in a directed graph is
  NP-complete, so an exact answer cannot be bounded; the budget turns the rest into a gap.
- Collapsing a cycle to one vertex loses the order of its internal edges and can mix incompatible proofs.
- Keeping only a shortest path drops evidence and other grades.

## Consequences

For fixed labels the forward graph on acyclic paths grows linearly with the input. Alternative paths
through diamonds share steps. Conflict splitting terminates because each branch forbids a new
occurrence in a finite graph, and stops at the budget. A pair whose verification hits the budget has a
gap and possibly fewer proofs than exist: never a proof that does not. The junction rule covers shared
connectors. Other patterns can still have quadratic output. The layout worker has a separate time limit.

## Evidence

- [Arrows through hidden nodes](../architecture/services/hidden-node-projection.md)
- [Literature and derivation](../research/graph-construction-literature.md#projecting-edges-through-hidden-nodes)
- [Reference graphs and stress cases](../../benchmarks/codebase-explorer/README.md#hidden-node-projection)
- [Comparison of projected pairs, supporting edges and cost across 12 projects](../../benchmarks/codebase-explorer/README.md#paired-projection-benchmark)
- [Executable checks](../../tests/test_map_contraction.py) and
  [view semantics](../../tests/test_projection_semantics.py)

## Related

- [One implementation per graph algorithm](2026-12-11-give-each-graph-algorithm-one-named-implementation.md)
- [Compute the views on the service](2026-12-12-build-the-map-on-the-service-draw-it-with-graphcanvas-and-elk-and-serve-it-on-one-transport.md)
