# Use EmbeddingGemma 2 q4 as the one local embedder, pinned and isolated

- **Status:** Accepted
- **Date:** 2026-10-26

## Context

Hybrid search needs a local embedder that runs on the CPU without network access and never imports the analysed
project. Two candidates were compared on the same projects, questions, gold and whole-entity delivery rule:
CodeRankEmbed (community INT8 ONNX, MIT) and EmbeddingGemma 2 q4.

## Decision

- **EmbeddingGemma 2 q4** is the embedder: the q4 text graph of `onnx-community/embeddinggemma-2-ONNX` (Apache-2.0, base
  `google/embeddinggemma-2`) at revision `daa72c51243991dfcaf9f9137d2c573d8f7790c0`, 768 dimensions, 2,048 input
  tokens, with document and query prefixes (`daodan/core/embedding_worker.py`, `MODEL_REVISION`, `DIMENSIONS`,
  `MAX_TOKENS`).
- **Pinned by hash.** Graph, weights and tokenizer are checked against `MODEL_SHA256`, `MODEL_DATA_SHA256` and
  `TOKENIZER_SHA256`. The weights live once per user and revision, in a shared models folder.
- **Isolated.** The worker runs as a separate Python process (`-I -B`, `HF_HUB_OFFLINE=1`) that runs only its own
  encoding entry. A query never installs anything or downloads a model, and a missing runtime or artifact is a
  failure, never an empty result.
- **Opt-in.** Embeddings are used only when selected; the lexical index works alone
  ([lexical default](2026-10-27-search-lexically-by-default-and-keep-embeddings-and-the-static-packet-optional.md)).
- CodeRankEmbed was removed.

## Alternatives considered

- CodeRankEmbed: lost every no-call comparison by 3 to 27 points (for example Starlette 0.47 / 0.55 / 0.74 against
  0.63 / 0.81 / 0.94 whole gold at 6k / 12k / 24k), with a 512-token input.

## Consequences

- Indexing is slower: about 12 minutes for Starlette's 669 entities on 4 threads, against 126.5 seconds for
  CodeRankEmbed. First-build cost, unattended long runs and large repositories remain separate gates.
- Windows CPU inference is exercised; Linux needs its own live probe.

## Evidence

- [Code-context benchmark and test diary](../research/context-retrieval-experiments.md), «2026-10-23 to 2026-10-26:
  embedder selection» and «2026-10-26: EmbeddingGemma indexing and runtime validation»
- [`plugins/codebase-map/skills/map/references/embeddings.md`](../../plugins/codebase-map/skills/map/references/embeddings.md)
- [`daodan/core/embedding_worker.py`](../../daodan/core/embedding_worker.py)
