# Arrows through hidden nodes

[← Views and project file](views-and-project-file.md) · [L3 · Understand the graph](../../README.md#shared-services) · [Visual envelope →](../../specs/visual-envelope.md)

## Responsibility

When the [nature filter](../../concepts/map-model.md#nature-filter) hides a node, the service decides
which visible nodes are still connected and which steps support each connection. This is **projection**.
It changes the answer to a view request.
The original relations in the [envelope](../../specs/visual-envelope.md) and their history in the
[`.daodan` file](../../specs/project-file.md) stay intact.

Suppose a checkout screen reaches an external payment service through two modules, API and Web.
Start with the application open and the two modules closed. The graph includes `persone`, `codice`
and `fisico`. Filtering by `persone` and `fisico` in `hide` mode hides the code.

```text
Before filtering                         With the modules hidden

             ┌──→ API ────┐
Checkout ────┤            ├─→ Payments    Checkout ──→ Payments
             └──→ Web ────┘
```

If both routes have the same status, profile and conflict flag, the arrow cites all four steps.
Its `through` list names both modules. Each route uses just one of them. The arrow shows connectivity
at the current grouping. To establish whether a flow connects the entry and exit **inside** a closed
module, read the [flow view](../../concepts/map-model.md#following-a-flow-across-groups). Asked with the
same opening, profile, `natures` and `mode` as the graph, `app_view.flow` identifies the projected
arrow in `edge` when the match is unique. If several arrows share the step and the labels do
not distinguish them, `edge_reason` explains the ambiguity.

## Contract

Both callers give [`system_levels._contract`](../../../daodan/core/system_levels.py) the visible nodes,
directed steps, the entities whose storage representations matter and an ordering of grades.
A path ends at the **next visible node**. It must be a **simple path**, visiting each node at most once.
Including `codice` in the filter makes API and Web visible again. Each route then ends its first step
at the module, so the view shows the four original edges.

| Caller | What enters the projection | What the caller returns |
|---|---|---|
| [`app_view._filter`](../../../daodan/core/app_view.py) in `hide` mode | Edges with at least one hidden end, after grouping. Open group frames count as visible. A hidden member of an open frame whose steps no visible pair certifies is anchored to that frame, so the frame keeps its own arrows and two unrelated members never join through it. | Projected arrows alongside the original edges between visible nodes. Each projected arrow lists contributing edges in `steps`, relation references in `relations`, up to 20 sites in `evidence`, and the `generators` and single `provenance` of its steps. Projection gaps go to the view's `gaps`. |
| [`system_levels.view`](../../../daodan/core/system_levels.py) | The named flow's arrows at the requested natures. The code view also projects links between files. | Arrows with `proof`, `through` and storage keys in `via`, plus gaps for unsupported paths. |

Projection groups compatible paths by source, destination, weakest status, profile and conflict flag.
Each contributing step counts once per projected arrow, however many paths use it. On the graph, a
step is an [already grouped edge](../../concepts/map-model.md#summarised-arrows). Parallel relations
in that group contribute their weakest status and only a condition they all share.

- **Status and conflict.** An `observed` step in conflict followed by an `uncertain` step gives an
  `uncertain` arrow with `conflict: true`. The [map model](../../concepts/map-model.md) gives the order
  of statuses. The graph combines `confirmed` and `inferred` paths into one `inferred` arrow unless
  they are in conflict. On the system map a `declared` step makes the path `declared` even if all others are `proved`.

  **Example.** Take only the way through API. The step from Checkout to API is `confirmed`, and the step from API to
  Payments is `uncertain`. With API hidden, the arrow from Checkout to Payments is `uncertain`. A chain is as sure as
  its least sure step, so hiding the middle never makes a link look stronger than it is.

- **Profiles.** A common step can join any profile. If the step into API belongs to `dev` and the step
  out belongs to `prod`, only the Web route remains. If the API route belongs to `dev` and the Web route
  to `prod`, the view shows two arrows when no profile is selected.
- **Conditions.** The conditions along one path all hold together: a path carries the conjunction of its
  steps' conditions (`A && B`, sorted). Parallel paths are alternatives: the arrow keeps a condition only
  when every contributing path carries the same one. One unconditional path makes the arrow unconditional.
  A path through `BACKEND=stripe` then `BACKEND=adyen` keeps `BACKEND=adyen && BACKEND=stripe`, never
  an empty condition. Conditions are opaque strings: whether two of them can hold together is not decided.

  **Example.** Checkout reaches Payments through API only when `CARD=on`, and through Web always. The arrow has no
  condition, because the link is there even without the card. If both ways needed `CARD=on`, the arrow would say
  `CARD=on`.

## Mechanics

### Choosing visible junctions

Hiding one connector with 200 distinct inputs and 200 other outputs would turn 400 edges into 40,000.
Before projection, `app_view._junctions` checks each profile together with common edges. It condenses the
hidden subgraph (`nx.condensation`) and propagates, in topological order, the visible nodes that reach each
hidden node (**L**) and those it reaches (**R**), across any number of hidden layers.

The number of possible ordered pairs is `|L| × |R| − |L ∩ R|`. The subtraction excludes returns to the
source. When this count exceeds both `app_view.BLOCK` (300) and `|L| + |R|`, and the node is where branches
meet or split, the graph keeps it visible with `dim: true`. In the example the original connector and all
400 edges remain. With one adapter file between each input and the hub and one between the hub and each
output, 600 edges stay 300 plus the hub instead of 22,500 projected arrows.
This rule applies to the graph's `hide` mode. In `highlight` mode every node stays visible.

### Finding the supporting steps

1. **Discard dead ends.** A reverse search from visible nodes finds every node that can reach one.
   `_contract` excludes self-loops and steps that cannot lead back to the visible graph.
2. **Separate cycles.** `_cycles` uses Tarjan's algorithm to find strongly connected components of
   hidden nodes. Within each component every node can reach every other. After leaving a component
   a path cannot re-enter it. Returning to a component's only entrance or taking a detour from its
   only exit would force a repeat. In a tree with edges in both directions, every closed walk reverses
   an edge immediately at least once. Remembering the previous node rules out such reversals.
   A second pass identifies cycles that still need checking.
3. **Share the search.** From each visible source, `_project` runs breadth-first search (BFS).
   Routes reaching a node can share the remaining search when they agree on grade, profile, conflict,
   incoming representation at an entity and, in a bidirectional tree, previous node. The search keeps
   every predecessor step so that two branches meeting at a node retain both sets of evidence.
4. **Check each result.** A reverse BFS from each destination and combination of labels finds the
   steps that can contribute to that arrow. Where cycles remain, `_witness` checks that each contributing
   step lies on at least one simple path. One successful path certifies all its steps.
5. **Compare conditions.** For each distinct condition among the supporting steps, `_common_condition`
   checks whether a simple path to the same result can avoid all steps carrying it. One such path
   suffices to omit the condition field. This keeps independent optional conditions out of the BFS
   state and avoids listing every combination when branches rejoin.

### Why a cycle needs a witness

Suppose `API → Retry → API` is the only way through a hidden Retry module. A search can reach Payments
after that detour, but both added steps require visiting API twice. Neither supplies evidence for the
projected arrow. An independent exit `Retry → Payments` would make `API → Retry` eligible.

The **witness** for a step is one simple path between the visible endpoints that includes that step.
`_witness` decides it in three stages:

1. It joins the BFS path to the step's source and the BFS path from its target. Without a repeated node
   that is the witness, and nothing else is computed.
2. A best-first
   [conflict-based search](../../research/graph-construction-literature.md#projecting-edges-through-hidden-nodes)
   branches on each repeated node, fewest constraints first. Each constrained search starts at
   the required step and stops when it reaches the corresponding endpoint.
3. After `CBS_BEFORE_FLOW` (16) expansions, `_lazy_checker` builds the physical graph and two
   dominator trees on demand. Steps leading to the same labelled result reuse them through
   `graph_algorithms.disjoint_paths_checker`. A common dominator
   (`nx.immediate_dominators`) rules out disjoint halves. Otherwise a 2-unit flow on split vertices
   (`nx.node_disjoint_paths`) can rule out a pair or supply one. A crossed pairing or a pair
   incompatible with the labels leaves the question open. The search continues up to
   `WITNESS_BUDGET` (512) expansions. Beyond that the step contributes no proof and the pair gets a gap.

The search checks repeated nodes independently of the `conflict` flag on a relation.

### Cost and limits

For a single source, one BFS visits each reachable labelled state and transition once. With fixed
labels on an acyclic graph the forward search grows linearly with the input. Forty consecutive
two-way branches that rejoin have 2⁴⁰ paths but only 160 steps. Sharing the search keeps those steps
without listing all paths.

A shared step budget let one busy branch exhaust the search before it reached unrelated sources.
On [48 reference views](../../../benchmarks/codebase-explorer/README.md#hidden-node-projection) that
approach missed 139 of 1,153 expected pairs. The current algorithm has no global step budget. It returned
all 1,153 pairs in the same comparison, with no extras.

The [paired benchmark](../../../benchmarks/codebase-explorer/README.md#paired-projection-benchmark)
compares two revisions that already returned every pair. It also checks the set of supporting edges
for each pair. The median time for all 48 views rose from 52.37 to 70.79 ms (+35.2%). These are
warm calls to `_contract` on proved module edges. They exclude loading the graph, layout and drawing.

Reverse searches repeat for each result. The witness budget bounds the cost of a difficult directed
cycle: a component whose two halves share a bottleneck behind 12 shared two-way branches took more than
240 s before the dominator check and the budget, and now resolves in under a second without a gap. The
number of visible pairs can still grow quadratically. The separate
[layout time limit](../../../benchmarks/codebase-explorer/README.md#component) applies after the
service has computed the view. Identical requests share one computation and different requests run in
parallel ([`view_cache`](../../../daodan/core/view_cache.py)): a slow view no longer holds the others.

The search visits outgoing steps in canonical order and breaks ties in evidence depth by discovery
order. Only parallel steps need a comparison of labels and proof details. Gaps of one pair are
selected with the fewest causes first.

## Gaps

In the system map a simple path between visible nodes produces a gap if a step is `refused` or if
the steps into and out of a hidden entity both list storage keys and have none in common. For example,
writing only `orders` and reading only `invoices` at the same entity leaves the connection unproved.
The gap gives `from`, `to`, `through` and `reason`. A different valid route can still produce an arrow
between those endpoints. At `fisico` both checks run before a hidden node is put on what it runs on:
a refused step between two services on the same host, or an entity stored on a database with two
unjoined representations, stays a gap instead of disappearing into the host. A node runs on its host
through any chain of hidden hosts, whatever the order of the flow's nodes. A `declared` arrow keeps its
`cite`. Both callers also record a gap when the witness budget runs out.

An incompatible profile simply excludes that route. A missing link **inside a closed group** is a
separate question that [`app_view.flow`](views-and-project-file.md#gaps) records in `to_prove`.

## Handoffs

- [Views and the project file](views-and-project-file.md) describes the service and its consumers.
  The graph pages draw the returned arrows. The system map returns the selected flow at its requested natures.
- The [decision record](../../adr/2026-12-13-project-simple-paths-by-hidden-component.md) explains the
  alternatives. The [algorithm catalogue](../algorithms.md#graph-algorithms) identifies the shared routines.
- The [projection tests](../../../tests/test_map_contraction.py) compare the supporting steps and grades
  with exhaustive enumeration on small graphs. The [view tests](../../../tests/test_codebase_map_app.py)
  cover mixed profiles and conflicts. The [benchmark](../../../benchmarks/codebase-explorer/README.md#hidden-node-projection)
  reports the checks on 12 projects, plus memory and output size on synthetic graphs.
