# Search lexically by default; keep embeddings opt-in and the static context packet out of the default

- **Status:** Accepted
- **Date:** 2026-10-27

## Context

An agent that changes a project needs the code a request is about. Three ways to give it were measured: lexical search
with file reads, hybrid search that adds a local embedder, and a static 24,000-character packet built in advance from a
grounded model rewrite. The earlier scope planner plus packet had already failed its decision gate. The question was
whether a richer default would solve more real tasks.

## Decision

- **Default: lexical search.** Search runs over a snapshot-bound SQLite FTS5 index ranked by BM25 with column weights
  0/10/5/3/1 (`retrieval.py`, `RANKING_VERSION = "exact-fts5-bm25-v1"`). Indexing, ranking and graph navigation make
  no model call.
- **Hybrid only when chosen.** Dense ranks join by reciprocal rank fusion, weighted 0.75 on the embedding rank and
  0.25 on BM25 with k = 60 (`exact-rrf75-25-k60-v1`). This happens only when a caller passes an embedding result:
  `codebase_map_context(embedding_result=...)` or `snapshot search --embedding-result`.
- **No static packet by default.** The packet stays in the research harness.
- **The graph is a tool, not a ranking rule.** The agent asks `codebase_map_graph` for callers and callees with an
  explicit `hops`; graph neighbours are not used to fill a delivery.

## Alternatives considered

- Static packet (Sonnet rewrite with A+D ranking): it solved no more tasks than search (19 against 21 for lexical
  search).
- Hypothetical-code stubs: rejected on private code. They invented 134 absent names and lost 8 points at 24k.
- Graph neighbours as delivery filler: rejected; they lost 8 to 21 points at 6k.
- Generic localisation agent: rejected for cost, about 825,000 billed tokens per question.
- Local cross-encoder rerankers: deferred; about 26 CPU seconds per question.
- Semantic cards per entity: deferred; a model call per entity at indexing for an inconsistent return.
- Merging original and rewritten rankings: it lost in every public project.

## Consequences

- End-to-end gate of 2026-10-27, 23 private tasks with the same agent and limits: lexical search solved 21, hybrid 19
  and the packet 19. The differences are not significant. Cost per solved task was 0.268, 0.307 and 0.338 USD. The
  result is inconclusive for effects under about 20 points and is not evidence of equality.
- Every arm solved more than 80% of the tasks, so context was not the bottleneck. A test where it could matter needs a
  smaller model or vaguer requests and at least two replicates.
- The opt-in embedder is chosen in
  [Use EmbeddingGemma 2 q4 as the one local embedder](2026-10-26-use-embeddinggemma-2-q4-as-the-local-embedder.md).

## Evidence

- [Code-context benchmark and test diary](../research/context-retrieval-experiments.md), «Approach ledger» and
  «2026-10-27: end-to-end gate on Modal»
- [Context-retrieval literature](../research/context-retrieval-literature.md),
  [context-graph literature](../research/context-graph-literature.md)
- [`plugins/codebase-map/skills/map/references/locate.md`](../../plugins/codebase-map/skills/map/references/locate.md)
- [`daodan/core/retrieval.py`](../../daodan/core/retrieval.py)
