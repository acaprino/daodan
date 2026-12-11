# Context retrieval: how to give an agent the code a request is about

## Status

Stopped. The measures were taken between 2026-10-23 and 2026-10-28 and every corpus below is consumed: no unseen
question remains. The folder holds this report only. The harness, the raw results and the private tasks are not in
this repository, so no figure below can be checked against a results file here and no measure can be rerun from here.

The decisions taken on these measures are in two ADRs:

- [Search lexically by default; keep embeddings opt-in and the static context packet out of the
  default](../../docs/adr/2026-10-27-search-lexically-by-default-and-keep-embeddings-and-the-static-packet-optional.md)
- [Use EmbeddingGemma 2 q4 as the one local embedder, pinned and
  isolated](../../docs/adr/2026-10-26-use-embeddinggemma-2-q4-as-the-local-embedder.md)

The literature behind the variants is in
[Code-context retrieval: scientific research and findings](../../docs/research/context-retrieval-literature.md).

## Question

How should an agent be given the code a request is about: by lexical search, by hybrid search with a local embedder,
by a rewritten query, or by a static packet prepared in advance? Each measure below asks one part of it, with its own
method, decision rule, result and limits.

## Component

| Part | Code |
|---|---|
| Lexical index and ranking: a snapshot-bound SQLite FTS5 index, BM25 with column weights 0/10/5/3/1 (`RANKING_VERSION = "exact-fts5-bm25-v1"`) | `daodan/core/retrieval.py` |
| Hybrid ranking: reciprocal rank fusion, 0.75 on the embedding rank and 0.25 on the BM25 rank, k = 60 (`exact-rrf75-25-k60-v1`), only when the caller passes an embedding result | `daodan/core/retrieval.py`, `search(..., embedding_result=...)` |
| Local embedder: EmbeddingGemma 2 q4, 768 dimensions, 2,048 input tokens, document and query prefixes | `daodan/core/embedding_worker.py` |
| The search tool an agent calls: `codebase_map_search` (lexical only), with `codebase_map_index` for the index state | `daodan/core/mcp_server.py`, `daodan/core/mcp_service.py` (`search`, `index`) |
| The entries that accept an embedding result: `codebase_map_context(embedding_result=...)` and `snapshot search --embedding-result` | `daodan/core/mcp_service.py` (`context`), `daodan/core/snapshot.py` |
| The loop the agent follows with the tool | [`locate.md`](../../plugins/codebase-map/skills/map/references/locate.md) |

The query rewriters, the ranking variants A, D, E and B, the picks and the 24,000-character A+D packet measured below
belong to the research harness. None of them is in `daodan/`.

## Shared method

### Scripts and results

The scripts are not in this repository. The measures ran in a research harness on a local branch
(`context-ablation`), kept with its logs, cached vectors and manifests under
`.daodan/runs/20261025-context-redesign/`; the end-to-end gate is under `.daodan/runs/20261026-code-context-e2e-gate/`
(protocol `00-protocol.md`, `REPORT.md`, `results/summary-modal.json`). Both folders are local to the machine that ran
them and hold private code. The figures below are the ones the record of those runs reports.

### Metrics

- **Whole gold delivered.** For each question, the share of gold entities delivered complete, averaged over the
  questions, at 6,000 / 12,000 / 24,000 characters of delivery (written `6k / 12k / 24k`). It is the primary retrieval
  metric. It is not task success.
- **Claims.** Statements of a public-gold scenario whose supporting lines are inside the delivery.
- **Recall@5 and Recall@20.** Share of gold entities in the first 5 or 20 ranks.
- **Wins and losses per question.** A paired comparison, to expose an average moved by a few questions.
- **Task success** (end-to-end gate only). The hidden tests of the task pass after the agent's change.
- **Cost and latency.** Rewrite tokens and dollars, delivery tokens, indexing time, memory and query time where
  measured.

### Corpora

| Corpus | Documents and questions | Role |
|---|---|---|
| Starlette 1.9.0 | 669 documents, 24 questions, 19 claims | Development set: it guided the choices |
| click 8.1.8 | 566 documents, 24 questions, 19 claims | First public holdout |
| Jinja2 3.1.6 | 945 documents, 24 questions, 18 claims | First public holdout |
| httpx 0.28.1 | 544 documents, 24 questions, 18 claims in 5 scenarios | Frozen public confirmation, used once |
| Private trading core, snapshot 2026-01-14 | 3,116 documents, 24 questions from 29 commits | First private round |
| Private meal-planning backend, snapshot 2026-04-15 | 1,130 documents, 23 questions from 24 commits | First private round |
| Private trading core, snapshot 2026-08-13 | 3,348 documents, 19 questions from 21 commits | Private confirmation |
| Private meal-planning backend, snapshot 2026-07-22 | 1,217 documents, 9 questions from 12 commits | Private confirmation |

There are 96 public questions, half in English and half in Italian, and 75 private questions that alternate the two
languages by numeric id. All the projects are Python.

A private question is built from a `fix`, `feat` or `perf` commit made after the snapshot: the request is written as it
would be before the change. The gold is one to three functions, methods or classes that already exist in the snapshot
with their pre-commit text, at most 24,000 characters in total. A model wrote the requests without the names of the
changed symbols, files or modules; a mechanical leak check and an independent review came before the freeze.

## Static packet against plain lexical text

### Question

Does a context packet built by a scope planner deliver more of the needed code than plain lexical text retrieval at
the same character budget?

### Method

Starlette 1.9.0, 24 questions, natural queries, whole gold delivered and supported claims at the three budgets. The
packet was measured after two redesign phases and one permitted format change. Measured between 2026-10-23 and
2026-10-25.

### Decision rule

The gate was fixed before the measure: the redesign continues to its phases 3 and 4 only if the packet beats plain
text. The record gives the outcome of the gate and not its exact wording.

### Result

Before the redesign the packet path refused 72 of 72 attempts. After phases 1 and 2:

| Budget | Plain text | Redesigned packet, natural query |
|---:|---:|---:|
| 6,000 | 0.312 | 0.208 |
| 12,000 | 0.469 | 0.375 |
| 24,000 | 0.521 | 0.458 |

The packet supported no additional claim. The gate was not met and phases 3 and 4 did not run. A packet took seconds
instead of about 95 seconds, and could refuse with explicit reasons.

Provenance: Starlette 1.9.0, measured 2026-10-23 to 2026-10-25, run folder `.daodan/runs/20261025-context-redesign/`.
The raw context-scope results are not in this repository.

### Limits

One project, the development set, 24 questions, one run.

## Embedder choice

### Question

Which local embedder, CodeRankEmbed or EmbeddingGemma 2 q4, delivers more whole gold in hybrid search, and what does
indexing with it cost on a CPU?

### Method

Same projects, queries, gold and whole-entity delivery rule for both embedders. Measured between 2026-10-23 and
2026-10-26; the indexing and runtime probes on 2026-10-26, on one probe machine.

| | CodeRankEmbed | EmbeddingGemma 2 q4 |
|---|---|---|
| Artifact | Community INT8 ONNX, revision `e74f446d` | `onnx-community/embeddinggemma-2-ONNX`, revision `daa72c51` |
| Licence | MIT | Apache-2.0 |
| Files | 138.6 MB graph | 174 MB weights, 0.5 MB graph, 32 MB tokenizer |
| Input | 512 tokens | 2,048 tokens (the worker's cut) |
| Prefixes | Query only | Document and query |

"No model call" is hybrid search on the question as written. "Rewritten" adds one model rewrite of the query;
"two-pass" adds a second rewrite grounded on the names the first search found (see
[Query rewrites and ranking variants](#query-rewrites-and-ranking-variants)).

### Decision rule

No rule was written before the measure. The rule applied is the one the ADR states: the embedder that wins the
no-model-call comparisons is kept, and it is the only one.

### Result

Whole gold delivered at 6k / 12k / 24k, then claims at 24k where recorded:

| Project | Retrieval path | CodeRankEmbed | EmbeddingGemma 2 |
|---|---|---|---|
| Starlette | Hybrid, no model call | 0.47 / 0.55 / 0.74 | 0.63 / 0.81 / 0.94, 17/19 |
| Starlette | Rewritten | 0.76 / 0.88 / 0.98 | 0.88 / 0.97 / 1.00, 17/19 |
| Starlette | Two-pass rewritten | Not recorded | 0.93 / 0.97 / 0.99, 17/19 |
| Starlette | Two-pass, EmbeddingGemma only | Not recorded | 0.85 / 0.97 / 1.00, 18/19 |
| click | Hybrid, no model call | 0.35 / 0.46 / 0.58, 16/19 | 0.54 / 0.73 / 0.85, 17/19 |
| click | Rewritten | 0.64 / 0.77 / 0.84, 13/19 | 0.67 / 0.82 / 0.89, 19/19 |
| click | Two-pass rewritten | Not recorded | 0.69 / 0.83 / 0.94, 19/19 |
| Jinja2 | Hybrid, no model call | 0.46 / 0.61 / 0.73, 14/18 | 0.49 / 0.69 / 0.83, 15/18 |
| Jinja2 | Rewritten | 0.70 / 0.75 / 0.91, 16/18 | 0.68 / 0.82 / 0.98, 17/18 |
| Jinja2 | Two-pass rewritten | Not recorded | 0.67 / 0.86 / 0.94, 17/18 |
| httpx | Hybrid, no model call | Not recorded | 0.83 / 0.90 / 0.91, 14/18 |
| httpx | Two-pass, EmbeddingGemma only, unseen single run | Not recorded | 0.90 / 0.95 / 0.96, 17/18 |

The "two-pass rewritten" rows used CodeRankEmbed for the first pass; the rows marked "EmbeddingGemma only" used
EmbeddingGemma for both.

EmbeddingGemma 2 won every no-model-call comparison, by 3 to 27 points. The rewritten cells vary.

Indexing and runtime, EmbeddingGemma 2 q4 unless said otherwise (probe machine, 2026-10-26):

| Measure | Figure |
|---|---|
| Starlette index, 669 entities, 4 CPU threads | About 12 minutes; CodeRankEmbed 126.5 seconds |
| Jinja2 index, 945 entities, 4 CPU threads | About 31 minutes |
| Encoder latency, 4 threads | 324 ms at 128 tokens, 1.628 s at 512, 11.908 s at 2,048 |
| ONNX sequence axis | Dynamic: a 4,096-token input completed; 2,048 is the worker's cut, not a limit of the export |
| Processes at a fixed budget of 8 threads | 1 process of 8 threads: 0.61 texts/s; 4 processes of 2: 0.93 texts/s; about 440 MB resident per process |
| 8 processes | Native allocation failure |
| Query scan over the stored vectors | Pure Python: 98 ms at 1,000 vectors, 443 ms at 5,000; a NumPy probe: 3.2 ms and 0.8 ms |
| Estimate, one process, 10,000 entities | About 2.8 h on the probe machine, 8.3 h on a laptop 3 times slower |
| Estimate, one process, 100,000 entities | 27.8 h and 83.3 h under the same assumptions |
| Embedding unit tests | 26 passed in 54.144 seconds |

The private corpora were encoded remotely by the harness in a few minutes each, not timed.

Provenance: public corpora above, measured 2026-10-23 to 2026-10-26, cached vectors and logs under
`.daodan/runs/20261025-context-redesign/`. No results file in this repository.

### Limits

- The large-build figures are estimates, not measures.
- The worker encodes in batches of 16 under one 300-second timeout per batch, and reuses vectors only from a complete
  published generation (`refresh_index` in `daodan/core/embedding_worker.py`): a slow batch loses the vectors encoded
  in that run. No long unattended build was measured.
- The query scan in the product is the pure-Python one (`search` in `daodan/core/embedding_worker.py`).
- The memory failure at 8 processes is one observation on one machine, not a threshold.

## Query rewrites and ranking variants

### Question

Does rewriting the query with a model, or changing how the ranks are combined and delivered, raise the whole gold
delivered, on public code and on private code the model has not seen?

### Method

Hybrid search with EmbeddingGemma 2 on cached vectors and cached rewrites. The variants:

| Name | What it does |
|---|---|
| Question as written | Hybrid search, no model call |
| Two-pass rewrite | A model rewrites the query, then rewrites again from the names the first search found; rankings merged by reciprocal rank |
| A | The question and its rewrites averaged in one vector, their terms in one lexical query |
| D | A rank boost to entities linked in the graph |
| E | A one-line model description of each entity averaged into its document vector |
| B | Hypothetical-code stubs written by the model, with A+D |
| Picks | Up to five entities the model picks are delivered first |
| Semantic cards | A model-written card per entity indexed beside the code |
| Graph filler | Graph neighbours fill the delivery after the ranked entities |
| Rerankers | Local cross-encoders (gte, sno, Qwen) over the candidates |

Public runs: Starlette as development set; httpx, click and Jinja2 already used once, so diagnostic. Private runs: 47
questions of the first round, run once and then used for diagnosis; 28 questions of the confirmation, from later
snapshots and commits, unseen before their run. Rewriters: Haiku and Sonnet 5.5. The private arms are named C1 (Haiku
two-pass), C2 (Haiku A+D), C3 (Haiku picks first, then A) and C4 (Sonnet 5.5 A+D). All measured on 2026-10-26, one
run per variant.

### Decision rule

No rule was written before these measures. A variant counts as confirmed only if its gain on the public projects
holds on the 28 unseen private questions; a variant that needs a model call at indexing must also repay that call.

### Result

Public projects, whole gold delivered at 6k / 12k / 24k:

| Ranking | Starlette | httpx | click | Jinja2 | Mean |
|---|---|---|---|---|---|
| Rewritten rankings merged by reciprocal rank | 0.85 / 0.97 / 1.00 | 0.90 / 0.95 / 0.96 | 0.69 / 0.83 / 0.94 | 0.67 / 0.86 / 0.94 | 0.78 / 0.90 / 0.96 |
| A | 0.91 / 0.97 / 1.00 | 0.91 / 0.94 / 0.96 | 0.68 / 0.85 / 0.94 | 0.65 / 0.86 / 0.95 | 0.79 / 0.91 / 0.96 |
| A+D | 0.93 / 0.97 / 0.99 | 0.91 / 0.97 / 0.96 | 0.73 / 0.87 / 0.94 | 0.70 / 0.90 / 0.95 | 0.82 / 0.93 / 0.96 |
| A+D+E | 0.94 / 0.99 / 1.00 | Not run | 0.74 / 0.90 / 0.96 | 0.71 / 0.90 / 0.95 | Not comparable |
| B with A+D | 0.95 / 0.97 / 0.98 | Not run | Not run | Not run | Not comparable |

- A+D raised the 6k delivery in all four projects and the 12k in three. Recall@5 rose from 62% to 71%. Claims rose
  from 50 to 54 of 74 at 6k and from 59 to 63 at 12k; 71 at 24k in both.
- E added about one point.
- B raised Starlette Recall@5 to 88%, lost one question at 24k and cost 30% more.
- Merging the original ranking with the rewritten ones lost in every public project.

Semantic cards and graph filler, whole gold delivered at 6k / 12k / 24k:

| Project | Code only | Code + semantic cards | Code + graph as delivery filler |
|---|---|---|---|
| Starlette | 0.63 / 0.81 / 0.94 | 0.66 / 0.91 / 0.99 | 0.55 / 0.83 / 0.98 |
| click | 0.53 / 0.73 / 0.85 | 0.55 / 0.75 / 0.88 | 0.33 / 0.57 / 0.76 |
| Jinja2 | 0.49 / 0.68 / 0.83 | 0.58 / 0.72 / 0.84 | 0.28 / 0.59 / 0.82 |

- Semantic cards for 2,103 entities cost 0.42 USD.
- The graph filler lost 8 to 21 points at 6k.
- The gte cross-encoder reached 0.99 at 24k on Starlette at about 26 CPU seconds per question; sno and Qwen were too
  heavy for the machine.

Private code, whole gold delivered at 6k / 12k / 24k:

| Arm | First round, 47 questions | Confirmation, 28 unseen questions | Rewrite cost per question |
|---|---|---|---|
| Question as written | 0.34 / 0.51 / 0.56 | 0.21 / 0.38 / 0.43 | 0 |
| C1: two-pass Haiku | 0.45 / 0.50 / 0.70 | 0.18 / 0.45 / 0.55 | 0.0008 USD |
| C2: Haiku A+D on the same rewrites | 0.48 / 0.62 / 0.73 | 0.27 / 0.39 / 0.55 | 0.0008 USD |
| C3: Haiku picks first, then A | 0.54 / 0.65 / 0.75 (chosen on these questions) | 0.36 / 0.41 / 0.48 | 0.0010 USD |
| C4: Sonnet 5.5 A+D | 0.55 / 0.65 / 0.76 (diagnostic) | 0.38 / 0.59 / 0.64 | 0.016 to 0.017 USD |
| Sonnet rankings merged by reciprocal rank | Not run | 0.37 / 0.48 / 0.64 | 0.017 USD |
| C3 rewrites without picks | Not run | 0.25 / 0.38 / 0.41 | Already cached |

Paired outcomes on the confirmation set, wins / losses, the other questions tied:

| Comparison | 6k | 12k | 24k |
|---|---|---|---|
| C3 against C4 | 4 / 4 | 1 / 7 | 2 / 6 |
| C3 against C2 | 4 / 1 | 2 / 2 | 3 / 5 |
| C3 against C1 | 5 / 0 | 3 / 4 | 1 / 4 |

- C4 is the best arm at 12k and 24k on the unseen questions, at about twenty times the rewrite cost of Haiku. C2
  against C4 is the clean model comparison, because A+D is the same in both.
- A+D helped in the first round and did not hold against the Haiku two-pass rewrite in the confirmation (C2 against
  C1: 0.27 / 0.39 / 0.55 against 0.18 / 0.45 / 0.55).
- At least one of the five picks was gold in 14 of 28 questions. In five trading-core questions the picks took 20,000
  to 190,000 characters, which explains the gain at 6k and the loss at 24k.
- Three confirmation questions received no gold from any arm at any budget.
- B invented 134 names absent from the trading core, against 12 for search strings, and lost 8 points at 24k.

Outcome per variant:

| Variant | Outcome |
|---|---|
| Two-pass Haiku rewrite | Gain on public code, unstable on private code |
| A, D | Not confirmed on private code |
| Sonnet 5.5 A+D | Best retrieval figures at 12k and 24k; one run |
| Picks delivered first, uncapped | Rejected in this form |
| Picks capped to a share of the budget, or as a rank boost | Not measured |
| B, hypothetical-code stubs | Rejected on private code |
| Graph neighbours as delivery filler | Rejected |
| E and semantic cards | Deferred: a model call per entity at indexing for an uneven return |
| Local cross-encoder rerankers | Deferred on this CPU |
| Router that skips the rewrite when the query names identifiers | Not measured |
| CoIR / CosQA comparison | Not measured |

Rewrite cost:

| Item | Cost |
|---|---:|
| Haiku rewrite, public libraries | About 2,700 tokens and 0.00056 USD per question |
| Haiku rewrite, private code | 0.0008 to 0.0010 USD per question |
| Sonnet rewrite, private code | 0.016 to 0.017 USD per question |
| Haiku rewrites, per project and variant | 0.014 to 0.025 USD |
| Sonnet rewrites, per project | 0.36 to 0.39 USD in the first round, about 0.48 USD in the confirmation |

Provenance: corpora above, measured 2026-10-26, rewriters Haiku and Sonnet 5.5, embedder EmbeddingGemma 2 q4, run
folder `.daodan/runs/20261025-context-redesign/`. No results file in this repository.

### Limits

- Each variant ran once and the rewriters are not deterministic: the run-to-run spread is unknown.
- The public libraries may be memorised by the models. The stubs show it: a gain on Starlette, a loss on private code.
- A model wrote the private requests and Sonnet is also measured as a rewriter: a style advantage is possible.
- The first-round figure of C3 was chosen on those same questions.

## Localization by an agent

### Question

Does an agent that explores the code to locate it deliver more whole gold than the rewrite pipeline, and at what cost?

### Method

Starlette, 24 questions, then click for the slim variant. A "ready" state is the agent declaring its delivery
sufficient; a false ready is one where it was not. Measured 2026-10-26.

### Decision rule

No rule was written before the measure. The comparison is cost per question at equal whole gold delivered at 24k
against the rewrite pipeline.

### Result

| Variant | Result | Cost and failures |
|---|---|---|
| Generic Sonnet subagent | 0.92 at 24k on Starlette | 19.8 million billed tokens for 24 questions, about 825,000 per question; no false ready |
| Slim `claude -p` with Bash and a local locator | 0.71 at 12k, 0.99 at 24k on Starlette | 0.45 USD for 24 questions; one systematic false ready, on q19 |
| Slim locator with a sufficiency control | 0.958 at 24k on Starlette | No false ready |
| The same slim path on click | 7 of 24 ready; 0.292 at 24k against 0.535 for plain text | The harness source reader returned 131,930 characters for an eight-line method: an inexact span of a `typing.overload` |

The rewrite pipeline used about 10,700 tokens per question, delivery included, on the same corpus. The generic agent
is rejected for cost. The slim agent is unresolved: it has no measure on a second corpus with a correct reader.

Provenance: Starlette 1.9.0 and click 8.1.8, measured 2026-10-26, Sonnet, run folder
`.daodan/runs/20261025-context-redesign/`. No results file in this repository.

### Limits

The click figure measures the reader defect, not the agent.

## End-to-end gate

### Question

Does a coding agent solve more real tasks with hybrid search or with a static packet prepared in advance than with
lexical search and file reads?

### Method

- **Tasks.** 24 commits not used before, 12 from each of the two private projects, stratified. Requests written by
  Opus 5.5 and verified by Fable 5.1, naming no changed symbol or file. The hidden oracle of a task is the tests its
  commit changed, validated to fail before the gold patch and pass after it. One task (`hp-132e2647`) was excluded
  before any run because its gold patch fails on Linux: 23 tasks.
- **Agent.** Sonnet 5.5 in Claude Code 2.1.311, the same prompt ("reproduce, then fix"), tools and limits in every
  arm: 60 turns, 2.00 USD, 1,500 seconds.
- **Arms.** B0: lexical search and file reads. B1: hybrid search, EmbeddingGemma 2 q4 at 0.75 and lexical at 0.25,
  and file reads. A2: no search, a 24,000-character packet from a grounded Sonnet rewrite with A+D ranking.
- **Execution.** One Linux container per run on Modal, 8 CPU and 16 GB, 69 runs, one replicate. Measured 2026-10-27.
- **Statistics.** Difference in solved share with a 95% confidence interval and the exact McNemar test on the
  discordant pairs.

### Decision rule

Registered before the runs, in the protocol of the run (`00-protocol.md`, not in this repository). The record gives
its application and not its wording: without a significant difference in solved tasks, the static packet is not the
default, no further ranking sweep runs on these data, and the embedder stays opt-in.

### Result

| | B0 lexical | B1 hybrid | A2 packet |
|---|---:|---:|---:|
| Solved, of 23 | 21 | 19 | 19 |
| Cost per solved task, list price | 0.268 USD (one run of unknown cost: a lower bound) | 0.307 USD | 0.338 USD |
| Median wall time | 240 s | 234 s | 190 s |

| Comparison | Difference | 95% CI | Discordant pairs | p |
|---|---:|---|---|---:|
| A2 against B1 | 0.00 | -0.17 to +0.17 | 2 / 2 | 1.0 |
| B1 against B0 | -0.09 | -0.22 to 0.00 | 0 / 2 | 0.5 |
| A2 against B0 | -0.09 | -0.22 to 0.00 | 0 / 2 | 0.5 |

- No difference is significant: the packet is not the default and the embedder stays opt-in
  ([ADR](../../docs/adr/2026-10-27-search-lexically-by-default-and-keep-embeddings-and-the-static-packet-optional.md)).
  The result is inconclusive for effects under about 20 points and negative for larger ones. It is not evidence that
  the arms are equal.
- No tool or environment failure; one run (B0) ran out of wall time.
- The gold change appeared in a search result in 22 of 23 runs for both B0 and B1. The other task (`hp-c69ab2e5`)
  changes only a module-level dictionary, the gold list counts functions and classes, so the list is empty and no hit
  can register; both arms returned and edited that file. Counted per file, search found the place in 23 of 23 runs.
- Of the 10 unsolved runs, 9 edited at least one gold source file and missed part of the requested behaviour or ran
  out of time. One A2 run edited an upstream handler although its packet held the gold file.
- A separate record, never pooled with the Modal runs: 38 local runs of the same holdout, interrupted. B0 8 of 12, B1
  7 of 13, A2 9 of 13.

Expenditure at list price: requests of the dataset 12.25 USD; pilots 4.17 USD; the interrupted local holdout 6.26 USD
plus 6 runs of unknown cost; the Modal holdout 17.88 USD plus 1 run of unknown cost. Modal compute is not included.

Provenance: run `20261026-code-context-e2e-gate`, measured 2026-10-27 on Modal, Sonnet 5.5, Claude Code 2.1.311, 23
private tasks, results file `results/summary-modal.json` in the local run folder. Not in this repository.

### Limits

- Every arm solved more than 80% of the tasks: with a strong agent and read tools, context was not what limited these
  tasks. A test where it could matter needs a smaller model or vaguer requests, and at least two replicates.
- One replicate, 23 tasks, two Python projects.

## The search tool in the agent's hands

### Question

Given the search tool and the locating loop, does the agent search before it reads and edits, and does an obligation
to list the requirements before the first edit solve more tasks?

### Method

The 23 tasks, oracle and agent of the [end-to-end gate](#end-to-end-gate), with the real codebase-map server.

- **Search before read.** Codebase-map 8.12.0, the worker brief with its `locate:` line. Run
  `20261027-acceptance7`, measured 2026-10-28.
- **Requirement list.** The brief obliges a numbered list of requirements before the first edit, against the brief
  without it. Run `20261028-prompt-requirements`, measured 2026-10-28.
- **Parity.** The searches recorded in the gate replayed through the product path, measured 2026-10-27.

### Decision rule

For the requirement list, the rule was fixed before the run; the record gives its outcome and not its wording. For
the other two no rule is recorded.

### Result

| Measure | Figure |
|---|---|
| `codebase_map_search` called before the first read and the first edit | 21 of 21 judged tasks |
| Solved on the hidden oracle, same run | 19 |
| Searches per run, median | 5 |
| Cost per run | 0.25 USD; 6.43 USD known spend |
| Cells lost to a defect of the harness parser | 2 |
| Requirement list: solved | 20 of 23 |
| Requirement list, on the 21 tasks judged in both arms | 19 against 19 (one gained, one lost) |
| Requirement list: cost per run | 0.34 USD against 0.25 USD |
| Requirement list written before the first edit | 6 of 23 runs |
| Parity replay through the product path | 136 of 137 recorded searches identical |

The requirement list is inconclusive under its rule. In the first run, an index built by another interpreter was
`stale` for the server: the binding of the index holds the SQLite version (`_binding` in `daodan/core/retrieval.py`).

Provenance: runs `20261027-acceptance7` and `20261028-prompt-requirements` (local folders under `.daodan/runs/`),
measured 2026-10-28, codebase-map 8.12.0; parity replay measured 2026-10-27. No results file in this repository.

### Limits

One replicate each; the same tasks as the gate, already seen by then.

## Delivery cost

| Item | Cost |
|---|---:|
| Delivery of 6k / 12k / 24k characters | About 2,100 / 4,100 / 8,100 tokens |
| The same to Opus at 4 USD per million input tokens | About 0.008 / 0.016 / 0.032 USD |
| The same to Sonnet at 2 USD per million input tokens | About 0.004 / 0.008 / 0.016 USD |

The conversion is about 2.9 characters per token, measured with Haiku on Starlette's Python (2026-10-26). The
tokenizers of Opus and Sonnet were not measured. Not measured either: the agents that read the papers and wrote or
verified the questions, and remote compute.

## Limits

1. **Small samples.** 9 to 24 questions per project. Outside the end-to-end gate there are no confidence intervals and
   no significance tests: one question moves a project average.
2. **No unseen corpus remains.** Starlette guided development and every holdout has been used.
3. **Gold is a proxy.** Private gold is the code a commit changed, not all the code worth reading; public gold was
   written by a model. The selection favours small changes to existing Python entities.
4. **Whole gold delivered is not the task.** It does not establish a correct patch or a passed test; only the
   end-to-end gate measures that.
5. **Narrow coverage.** Python only, at most about 3,300 entities, questions in English and Italian, no monorepo.
   Vague requests, weaker models, other languages and large repositories are not measured, while the index covers
   every language Daodan parses.
6. **Incidents.** Disk exhaustion, memory pressure, a script changed while it ran, interrupted sessions and failures
   of remote services affected single runs. Frozen scripts and cached vectors preserved the results; they are not
   replications.
7. **Harness, not product.** Except where a row names the product (the search tool, the embedding worker), a figure is
   a result of the research harness.
