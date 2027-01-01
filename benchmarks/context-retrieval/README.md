# Context retrieval for a coding agent

## Status

**Stopped.** Measurements ran from 23 to 28 October 2026. This repository lacks the private tasks,
harness and raw results. Every holdout was used.
The [full historical tables](https://github.com/acaprino/daodan/blob/6f16e6f2afa13f7831d9c140adf7bdb807d1d42c/benchmarks/context-retrieval/README.md)
include per-project rankings, latency and costs.

## Question

Does hybrid search or a prepared context packet help an agent solve more tasks than lexical search
and file reads?

## Component

[Lexical search and optional ranking](../../daodan/core/retrieval.py) ·
[Embedding worker](../../daodan/core/embedding_worker.py) ·
[Agent instructions](../../plugins/codebase-map/skills/map/references/locate.md).
The research harness supplied query rewrites, ranking experiments and the static packet.

## Method

**Example.** An agent finds the function a patch changes but misses a required edge case.
Retrieval gets credit for supplying the function. The task fails its hidden test.

### Shared method

The end-to-end comparison measured hidden test passes. Earlier experiments measured the mean fraction
of reference entities delivered in full at 6,000, 12,000 and 24,000 characters per question.

### Scripts and results

The private run folders were `20261025-context-redesign` and `20261026-code-context-e2e-gate`.
The latter held the protocol and `results/summary-modal.json`. These measurements cannot be reproduced
from this checkout.

### Metrics

Recall at 5 or 20 is the fraction of all reference entities among the top 5 or 20 results. Delivery counts only
complete entities within budget. The hidden oracle checks whether the tests of the reference patch pass.

### Corpora

All projects used Python. The 96 public questions covered Starlette 1.9.0, click 8.1.8, Jinja2 3.1.6
and httpx 0.28.1. Starlette guided development. The 75 private questions covered a trading core and
a meal-planning backend in two rounds (47 development, 28 confirmation). Questions in English and
Italian omitted changed symbol and file names. The task comparison used a separate set of commits.

## Decision rule

The registered end-to-end rule required a significant gain in solved tasks to change the default.
With no such gain the ranking search stopped and the embedder stayed optional.
See the [search decision](../../docs/adr/2026-10-27-search-lexically-by-default-and-keep-embeddings-and-the-static-packet-optional.md)
and [embedder decision](../../docs/adr/2026-10-26-use-embeddinggemma-2-q4-as-the-local-embedder.md).
The early ranking and embedder comparisons had no preregistered rule.

## Result

### End-to-end gate

On 27 October the agent attempted 23 unseen private tasks per method, one run per task and method.
One of 24 tasks was excluded before the experiment because its reference patch failed on Linux.
Each task's test suite failed before and passed after the reference patch. Sonnet 5.5 in Claude Code 2.1.311
had 60 turns, USD 2 and 1,500 seconds per run in an 8-CPU, 16 GB Linux container.

| Method | Solved | USD per solved task | Median seconds |
| --- | ---: | ---: | ---: |
| Lexical search and reads | 21/23 | 0.268 (lower bound, one cost unknown) | 240 |
| Hybrid search and reads | 19/23 | 0.307 | 234 |
| Static packet of 24,000 characters | 19/23 | 0.338 | 190 |

Hybrid search combined EmbeddingGemma 2 q4 and lexical ranks at 0.75/0.25. The packet used a
grounded rewrite and graph ranking with no search during the task. Each alternative lost two tasks
and gained none against lexical search (difference −0.09, 95% CI −0.22 to 0.00, exact McNemar
p = 0.5). The alternatives traded two wins each (95% CI −0.17 to +0.17, p = 1).
The small sample cannot establish equivalence. Both searches reached the right file on all 23 tasks.

### Static packet against plain lexical text

The 23–25 October Starlette experiment required the redesigned packet to beat plain text before
further work. Its scores were 0.208 / 0.375 / 0.458 against 0.312 / 0.469 / 0.521 and it supported
no extra claims. Work stopped after phase two.

### Embedder choice

With no model rewrite, EmbeddingGemma 2 q4 (`daa72c51`) beat CodeRankEmbed INT8 (`e74f446d`)
at all three budgets on Starlette, click and Jinja2. At 24,000 characters the scores were
0.94 vs 0.74, 0.85 vs 0.58 and 0.83 vs 0.73 respectively. On the 26 October probe, indexing
669 Starlette entities on four threads took about 12 minutes against 126.5 seconds.
The eight-process probe exhausted memory on that machine.

### Query rewrites and ranking variants

On 26 October the graph boost over averaged rewrites improved the 6,000-character public mean
from 0.79 to 0.82. On 28 unseen private questions the Haiku variant scored 0.27 / 0.39 / 0.55
against 0.18 / 0.45 / 0.55 for its two-pass rewrite. Sonnet 5.5 scored 0.38 / 0.59 / 0.64
with the same boost at about twenty times the rewrite cost. No consistent gain held across budgets.
[Background research](../../docs/research/context-retrieval-literature.md).

### Localization by an agent

On Starlette a general agent reached 0.92 at 24,000 characters using about 825,000 billed tokens
per question. A smaller locator with a sufficiency check reached 0.958. Its click run suffered a
source-span defect, leaving the second-corpus comparison unresolved.

### The search tool in the agent's hands

On 28 October, `20261027-acceptance7` recorded search before reading and editing on 21/21 judged
tasks, with two parser failures. Requiring a list before editing (`20261028-prompt-requirements`)
left both methods at 19/21 for shared tasks, with only 6/23 runs following the instruction.
A separate replay reproduced 136/137 recorded searches.

### Delivery cost

The Starlette probe estimated 2,100 / 4,100 / 8,100 input tokens at the three budgets with Haiku.
Other tokenizers were not measured.

## Limits

The experiments had one replicate per method. Private references track changed code, which may omit
other useful context. Retrieval scores cannot predict task completion for other languages, larger
projects or weaker agents. The interrupted local batch of 38 runs stayed outside the 69-run comparison.
