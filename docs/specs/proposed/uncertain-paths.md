# Investigating uncertain paths

[← Flows and links](../../concepts/flows-and-links.md#where-a-trace-stops) · [Reading guide](../../README.md#roadmap) · [Specifications →](../README.md#proposed)

**Extractor implemented and offered to the LLM on request.** The graph keeps the evidence. The extractor,
`flows.investigate`, selects a subgraph. The tool `codebase_map_trace` returns it with `uncertain=true`, and no
benchmark has yet measured what an LLM does with it.

## What would the LLM see?

Suppose a second handler in the [shop](../../overview/what-is-daodan.md) also matches `POST /orders`.
The deployment settings cannot distinguish the two. Today the
[trace stops at that choice](../../concepts/flows-and-links.md#where-a-trace-stops). An investigation could
show what follows each candidate, within the available budget.

```text
POST /orders
  ├─ ? create_order  ── writes to orders
  └─ ? queue_order   ── sends a message
```

The question marks show the unresolved choice. Even if the write is clear in `create_order`, the claim
that this request reaches the write still depends on that choice. The LLM can explain both possibilities
and point to the evidence needed to tell them apart.

## How to select the subgraph

1. **Keep the evidence.** Leave the graph independent of the question. Use the existing links, conflicts,
   source locations, route candidates and the candidates of a call the analysis leaves open. A gap with no known
   destination still ends the branch.
2. **Follow supported links first.** Use 0–1 breadth-first search (0–1 BFS). Daodan takes the totals from
   Dijkstra's algorithm in NetworkX (`graph_algorithms.least_cost`), which gives the same totals with costs 0 and 1. A link the current trace
   can cross costs 0. Crossing a conflict or trying a recorded candidate costs 1. A conflict stays
   visible even when a run saw one destination.
3. **Count uncertain steps.** Start at 0. On first reaching a node or finding a lower total, record that
   total and put the node at the front of the deque for a 0-cost link or the back for a 1-cost link.
   Keep alternative links within budget even when they lead to the same node. The count only determines
   search order.
4. **Return a bounded result.** Apply the edge budget in increasing cost order, including candidate links.
   Keep the uncertainty and its reason on the relevant links. Report a cutoff so the LLM knows where
   evidence is missing. The standard trace and its completeness checks stay unchanged.

## When to add complexity

Compare investigations at the same budget on several projects. Can the LLM find the relevant handler
without presenting an alternative as a fact? Consider personalized PageRank, extra scores or new
classifications only if a benchmark shows a concrete need.
