# Repository graphs for choosing an LLM's context: what is measured

This note founds no code of its own: its conclusions are hypotheses to measure. It supports choices the product
already makes: the graph as a tool the model queries with an explicit radius (`codebase_map_graph`, `hops`, in
`daodan/core/mcp_server.py`), the uncertain edge as a barrier in `flows._bfs_trace` (`daodan/core/flows.py`) and the
fixed Reciprocal Rank Fusion of `daodan/core/retrieval.py`
([ADR](../adr/2026-10-27-search-lexically-by-default-and-keep-embeddings-and-the-static-packet-optional.md)). Its
hypotheses would inform the default radius of the graph tools and the order of neighbours within a budget; the
Personalized PageRank of `graph_algorithms.pagerank` (its `weights`) is used only by the split script of
`benchmarks/box-context`, measured in
[Split a graph too large for one call by communities over Daodan's cycles](../adr/2026-12-04-split-a-large-graph-by-communities-over-daodans-cycles-with-neighbours-by-personalised-pagerank.md);
no product code passes a restart distribution.

A targeted survey, not a systematic one: 22 works in the tables, 12 read with less yield, 5 vendor pages. It answers
one question: given a graph of the code, which algorithm chooses what to give the model (how many hops, over which
edges, with which budget), and when the graph helps less than a simple search. The works already in
[`context-retrieval-literature.md`](context-retrieval-literature.md) (RepoGraph, CodexGraph, LocAgent, RepoHyper,
Agentless and the others) are not repeated: here they appear only as terms of comparison.

[Context retrieval](context-retrieval-literature.md) · [Cost of context](context-cost-literature.md) · [Graph construction](graph-construction-literature.md) · [Index](README.md)

## In short

1. **The useful signal is one or two hops away; every further hop is paid in tokens.** First-level dependency files
   carry almost all the value (W11). Two hops over imports exceed one by little and push the right context out
   (W10). 74% of the functions with the defect are two hops from the node of the issue, none beyond four (W1). Going
   from depth 4 to 8 multiplies the tokens of the filter by 8.2 (W8).
2. **The type of edge counts more than depth.** Calls at depth 2 beat containment at depth 4 (Recall@20 0.56 against
   0.49) and imports add almost nothing (0.44 against 0.42 for dense alone), but calls cost about 8 times the tokens
   (W8). Callers and call chains have the best yield per token (W12).
3. **At the same budget a propagation beats a fixed radius, but its ranking is noisy.** Personalized PageRank from
   the seeds beats the seeds alone and the best radius k with 15 nodes (W6). In the only work that fuses it with
   BM25, removing it raised the ranking before the reranking (W7).
4. **Almost all the accuracy is carried by whoever reranks after the graph.** An LLM validator takes the Top-3 of
   files from 0.356 to 0.767 (W7); without reranking a system drops from 43.0% to 18.3% (W5); the candidates of the
   graph alone cover less than those of the LLM alone (W1).
5. **A budget improves the result, not only the cost.** Removing the node limit costs 3.3 points of success;
   refreshing the view at every call is the worst variant (W6). From 50,000 to 8,000 tokens with more accuracy
   (W11).
6. **Grep in the hands of an agent is a strong baseline.** An agent with grep alone exceeds a trained retriever on
   LocBench, and the same agent with a dense index costs 1.9 times as much (W21). An agent with the shell alone has
   the best file precision among five scaffolds, one graph-based included (W20).
7. **Summaries are written from the dependencies upward.** Topological order with the strongly connected components
   condensed (Tarjan): the existence of what the summary names rises from 86.75% to 94.64% (W15).

## Method and quality of the evidence

- Each work was opened on a primary page: the arXiv record from the API and the HTML text for the numbers. Title and
  authors of the 22 of the tables are checked against the arXiv API.
- The venue is written only where the arXiv comment, the heading of the work, Crossref or the proceedings page
  declares it. Elsewhere it is a **preprint without verified review**: W6, W7, W18 and W21 are of 2026 and in this
  condition; W21 was one day old when read.
- The names of the models are those the works write.
- The results on GraphRAG for text (W16, W17, W22) are not on code: they hold as warnings.
- Almost everything is Python on SWE-bench and derivatives. The exceptions are W8 (Java, JavaScript, TypeScript), W18
  and W20 (several languages).
- **[deduction]** marks what is Daodan's and not the source's.

## Works

### Graph and search to find where to intervene

| ID | Work | Graph and algorithm | Measured result | Limit |
| --- | --- | --- | --- | --- |
| W1 | [Enhancing repository-level software repair via repository-aware knowledge graphs](https://arxiv.org/abs/2503.21710) (KGCompass). Yang, Ren, Jin, Liu, Liu, Le, Tian. 2025, preprint. | Issues, pull requests, files, classes, functions; containment, calls, imports. Score of a function: similarity with the issue damped by the length of the shortest path (Dijkstra) from the node of the issue. 15 candidates from the graph plus 5 from the model. | Coverage with 20 candidates (Tab. 5): graph alone 68.7% files and 40.4% functions; LLM alone 81.0% and 53.1%; together 84.3% and 57.7%. Distance between issue and function with the defect (Fig. 8): one hop 10.3%, two 74.0%, three 14.4%, four 1.4%. | Python only; needs the history of issues and pull requests. |
| W2 | [OrcaLoca: An LLM Agent Framework for Software Issue Localization](https://arxiv.org/abs/2502.00350). Yu, Zhang, Zhao, Huang, Yao, Ding, Zhao. ICML 2025. | Entities with containment and references. The agent's actions go through a priority queue; the 12 results nearest, by shortest path, to the current candidates stay in the context. | On a subset of 93 cases (Tab. 3): complete 76.34%; without queue 73.12%; without distance pruning 72.04%. | Graph rebuilt at every commit; cost per case 1.77 against 1.05 for Agentless-1.5. |
| W3 | [Issue Localization via LLM-Driven Iterative Code Graph Searching](https://arxiv.org/abs/2503.22424) (CoSIL). Jiang, Ren, Yan, Jiang, Li, Liu. ASE 2025. | Import graph only around the files named; calls expanded on request. Only the neighbours of nodes already accepted become visible; an LLM accepts or discards each node. No prebuilt index. | On SWE-bench Lite (Tab. IV): without the module graph the Top-1 of files goes from 0.613 to 0.540; without iterative search that of functions from 0.433 to 0.320. More iterations do not improve monotonically (Tab. V). | The agents compared, LocAgent most of all, localize nothing in about 20% of the cases with open models. |
| W4 | [Alibaba LingmaAgent](https://arxiv.org/abs/2406.01422). Ma, Yang, Cao, Li, Huang, Li. FSE 2025. | Tree of files, classes and functions plus calls. Monte Carlo tree search on the graph, with an LLM that gives the reward. | 21.33% against 18.00% for SWE-agent; without the call graph 19.67% (Tab. 1 and 4). 50 iterations give almost all the gain of 600 (Tab. 6). | 3.99 dollars per case against 2.51 for SWE-agent. |
| W5 | [Code Graph Model (CGM)](https://arxiv.org/abs/2505.16901). Tao and 14 others. 2025, preprint. | Seven node types, five edge types. Anchor nodes by string and similarity, plus the neighbours at one hop; an LLM reranks; the reader is a trained model that uses the graph as an attention mask. | Recall of files at one hop 94% before reranking (Tab. 7). Ablation (Tab. 10): 43.00% complete; without reranking 18.33%; the graph flattened into text 5.33%. | Requires training a model; the last comparison changes the reader too. |
| W6 | [RepoAtlas: Guiding Coding Agents via Evolving Multimodal Repository Views](https://arxiv.org/abs/2609.16936). Zhang and 7 others. 2026, preprint. | Containment, inheritance, calls, imports, use of symbols. Direct relevance per node, then Personalized PageRank restarting on that distribution; a connected region is chosen within a node budget; the view is rebuilt only when it is stale. | Selection with 15 nodes on LocBench (Tab. 4), FA@3: seeds alone 0.222; best radius k 0.256; without PageRank 0.290; complete 0.336. Without the node budget success goes from 63.1% to 59.8%; rebuilding the view at every call gives 51.0% with more tokens (Tab. 3). | About 909,000 input tokens per task. |
| W7 | [LIDL: LLM Integration Defect Localization](https://arxiv.org/abs/2601.05539). Tan and 10 others. 2026, preprint. | Graph from tree-sitter with prompts and configuration; each candidate edge has confidence 1 divided by the number of possible targets, and ambiguous edges stay out of the expansion. Five rankings fused with weighted Reciprocal Rank Fusion (k = 60); one is the Personalized PageRank seeded by the others. Then an LLM validator. | Top-3 of files 0.7671 after the validator, 0.3562 before. Before the validator, removing PageRank raises the Top-3 to 0.4247 and removing BM25 to 0.4452. | Fusion weights chosen on 30 cases of the evaluation set; narrow domain. |
| W8 | [SpIDER: Spatially Informed Dense Embedding Retrieval](https://arxiv.org/abs/2512.16956). Chaudhari, Jacob, Cao, Rashid, Goswami, Bock. EMNLP 2026. | Containment, invocations, imports, inheritance from tree-sitter. The first 5 of dense retrieval are seeds; breadth-first search up to depth d over the chosen edges; an LLM filters; the budget stays K. | Recall@20 on Python (Tab. 3): dense alone 0.42; containment at depth 4 0.49 (12,900 tokens); invocations at depth 2 0.56 (109,900 tokens); imports 0.44; containment plus invocations 0.60. | The ablation on edges has a single random seed; the headline results use containment only. |

### Graph to complete and generate code

| ID | Work | Graph and algorithm | Measured result | Limit |
| --- | --- | --- | --- | --- |
| W9 | [GraphCoder](https://arxiv.org/abs/2406.07003). Liu, Yu, Zan, Shen, Zhang, Zhao, Jin, Wang. ASE 2024. | Statement-level graph: control flow, data and control dependencies. The key of a statement is its slice at h hops. First BM25 on the slice, then reranking by distance between subgraphs. | +6.06 of exact match on code; the coarse phase alone beats the fine phase alone by 2.34 (Sec. 6.3.2). | Recall drops where the code repeats little. |
| W10 | [Dataflow-Guided Retrieval Augmentation for Repository-Level Code Completion](https://arxiv.org/abs/2405.19782) (DraCo). Cheng, Wu, Hu. ACL 2024. | Modules, classes, functions, variables with edges from a data-flow analysis. From the imports of the incomplete file one reaches the definitions needed. | +3.43% of exact match over RepoCoder; the prompt is prepared in 40–44 ms against more than 4,000. In the comparison on imports, two hops exceed one «only by little» and truncate the relevant context (Sec. 5.1). | Python only. |
| W11 | [Hierarchical Context Pruning](https://arxiv.org/abs/2406.18294). Zhang and 9 others. AAAI 2025. | Dependency levels of files from the imports, collected breadth-first. Files are kept in topological order, without the function bodies of the dependent files. | Input from over 50,000 to about 8,000 tokens with more accuracy. Dependencies reach four levels but almost only the first is needed (Sec. 4.3). | Completion only, models pretrained on the repository. |
| W12 | [RepoScope: Leveraging Call Chain-Aware Multi-View Context](https://arxiv.org/abs/2507.14791). Liu and 8 others. ICSE 2026. | Heterogeneous graph with calls weighted by count. Four views: callers, predicted call chains, similar functions, similar fragments; token budget divided and then reassigned by priority. No LLM call in retrieval. | On DevEval 41.56 against 30.48 for DraCo with about 3,700 tokens; an agent with 5,600–5,900 tokens stays below simple retrieval (Tab. 2, Sec. 5.1). Callers and chains have «the highest utility per token» (Sec. 5.2). | Python benchmark. |
| W13 | [RepoMaster](https://arxiv.org/abs/2505.21577). Wang and 13 others. 2025, preprint. | Code tree, call graph, module graph. Importance of a module as the sum of six signals, one of which is Personalized PageRank. | 95% fewer tokens than OpenHands. Removing the structural analysis gives «slight drops» and +9.67% of tokens; the large loss is removing the exploration tools (Tab. 3). | Weights all at 1, not tuned. |

### Graph as a tool, and order of summaries

| ID | Work | Graph and algorithm | Measured result | Limit |
| --- | --- | --- | --- | --- |
| W14 | [Codebase-Memory: Tree-Sitter-Based Knowledge Graphs for LLM Code Exploration via MCP](https://arxiv.org/abs/2603.27277). Vogel, Meyer-Eschenbach, Kohler, Grünewald, Balzer. 2026, preprint. | Tree-sitter for 66 languages, names resolved with six strategies and a confidence; one SQLite file; 14 MCP tools (call paths, impact, hubs, communities). | Quality of the answers 83% against 92% for a file explorer, with 10 times fewer tokens. The graph wins on hubs and callers in 19 languages out of 31; the explorer on complete context and on the exhaustive search of call sites. | Answers graded by the first author; structural questions. |
| W15 | [DocAgent: A Multi-Agent System for Automated Code Documentation Generation](https://arxiv.org/abs/2504.08725). Yang, Simoulin, Qian, Liu, Cao, Teng, Yang. ACL 2025, demonstrations. | Calls, inheritance, accesses, imports; cycles found with Tarjan and condensed. Topological order, dependencies first: each component is documented with the documentation already written of its dependencies at one hop. | Topological order against random: usefulness 3.88 against 3.44; existence of what is named 94.64% against 86.75% (Tab. 4 and 5). | Python; LLM judge; table and text disagree on one score. |

### GraphRAG on text, not on code

| ID | Work | What it does | Measured result | Limit |
| --- | --- | --- | --- | --- |
| W16 | [HippoRAG](https://arxiv.org/abs/2405.14831). Gutiérrez, Shu, Gu, Yasunaga, Su. NeurIPS 2024. | Personalized PageRank seeded by the entities of the question on a graph extracted by an LLM. | Recall of passages R@5 (Tab. 5): PageRank 72.9; seeds alone 56.2; seeds plus direct neighbours 59.2. | The graph is built by an LLM. |
| W17 | [From Local to Global: A Graph RAG Approach](https://arxiv.org/abs/2404.16130). Edge and 9 others. 2025, preprint. | Hierarchical communities (Leiden) and one LLM summary per community. | For global questions the root summaries ask for 9 to 43 times fewer tokens than the source text. | Indexing a corpus took 281 minutes; it does not serve to look for a detail. |
| W22 | [RAG vs. GraphRAG: A Systematic Evaluation and Key Insights](https://arxiv.org/abs/2502.11371). Han and 11 others. KDD 2026. | Vector RAG against GraphRAG with triples and with communities, same generator. | The vector one wins on one-hop and detail questions, the graph on multi-hop ones. Only 65.8% of the answer entities exist in the built graph. Construction: 135 s against 5,560 s (Tab. 4). | Text corpora. |

### Terms of comparison without a graph

| ID | Work | What it compares | Measured result | Limit |
| --- | --- | --- | --- | --- |
| W18 | [Embeddings vs. Grep: Rethinking the Dense Advantage in Code Search](https://arxiv.org/abs/2611.20455). Xue, Zhang, Liao, Qin, Mu, Yu. 2026, preprint. It is S1 in the [note on cost](context-cost-literature.md). | BM25 on whole files, dense, RRF fusion, identifiers generated and then searched, a router per request. | nDCG@10 on the development set (Tab. 3): BM25 0.507; dense 0.550; RRF of the two 0.609; RRF of dense with the generated identifiers 0.638. On the held-out set the RRF of the two gives 0.551 against 0.533 for dense. A router per request gains 0.005 over the fixed fusion. | BM25 setting chosen on the evaluation requests. |
| W19 | [SweRank: Software Issue Localization with Code Ranking](https://arxiv.org/abs/2505.07849). Reddy and 9 others. ICLR 2026. | Trained two-stage retrieval, without a graph, against agents. | Acc@10 of functions on SWE-bench Lite: BM25 36.86; the retriever with the reranker 88.69; LocAgent 77.37, at 0.66 dollars against 0.011–0.015 per case. Perfect file localization adds 1.4 points to the repair (Tab. 6). | Requires trained models and an index. |
| W20 | [ContextBench: A Benchmark for Context Retrieval in Coding Agents](https://arxiv.org/abs/2602.05892). Li and 9 others. 2026, preprint. | 1,136 tasks, 8 languages, gold context annotated by hand; five scaffolds. | File precision (Tab. 2): shell alone 0.709; SWE-agent 0.537; OpenHands 0.400; Agentless 0.352; Prometheus, graph-based, 0.336. Success is however higher for Prometheus (0.512 against 0.472). | Shares authors with Prometheus; the agents differ in more than retrieval. |
| W21 | [Agentic-Grep](https://arxiv.org/abs/2612.13150). Tao, Araki, Lange. 8 December 2026, preprint. | Grep on the working tree, with and without a reranker trained on the agents' traces. | NDCG@10 of functions on LocBench and cost per task (Tab. 2): SweRank 70.52; agent with grep 72.69 at 0.293 dollars; with a dense index 71.88 at 0.553; with the reranker 74.18 at 0.118. The dense indexes of the 560 tasks take 53 GB. | One day old when read. |

### Read, with less yield

- **Selection:** [CodeRAG](https://arxiv.org/abs/2509.16112) (EMNLP 2025): three retrieval paths (sparse, dense,
  data flow) and a reranker; the gain flattens going from 5 to 10 items kept.
  [Repoformer](https://arxiv.org/abs/2403.10059) (ICML 2024): the context of other files improves about 20% of the
  completions, does not change over 60% and makes about 20% worse. [SWE-bench](https://arxiv.org/abs/2310.06770)
  (ICLR 2024): more BM25 context lowers success; reducing the files to the changed lines raises it.
- **Graph agents:** [Prometheus](https://arxiv.org/abs/2507.19942) (preprint): a graph without call or import edges,
  built in 1.99 s; the ablation is on working memory, not on the graph.
  [RANGER](https://arxiv.org/abs/2509.25257) (preprint): Monte Carlo search on the graph, +0.019 of NDCG@10 after 500
  iterations.
- **Language server:** [Does a Language Server Save Tokens for Coding Agents?](https://arxiv.org/abs/2608.13568)
  (2026, preprint, a single author): on localization by name the LSP tool costs more tokens, and the models free to
  choose use it in 0–6% of the cases; on references they use it in 45–57% and it gives precision, not saving.
  [SemNav](https://arxiv.org/abs/2609.31176) (2026, preprint): relations resolved on request by a language server,
  with BM25 as the seed. [TypeScript Repository Indexing](https://arxiv.org/abs/2604.18413) (2026): an index from
  the compiler API, 1.2 million lines in less than 12 minutes.
- **Summaries:** [RAPTOR](https://arxiv.org/abs/2401.18059): searching all the levels together yields more than
  descending from the top. [RepoAgent](https://arxiv.org/abs/2402.16667) (EMNLP 2024, demonstrations): bottom-up
  topological order, cycles ignored.
  [Core-based Hierarchies for Efficient GraphRAG](https://arxiv.org/abs/2603.05207) (KDD 2026, abstract only): it
  argues that on sparse graphs Leiden communities are not reproducible.
- **Subgraph as optimization:** [G-Retriever](https://arxiv.org/abs/2402.07630): selection as a prize-collecting
  Steiner tree; it is not on code and requires a trained encoder.

## Vendor reports

Not peer-reviewed; the writer describes its own product.

- **Aider, repository map** ([documentation](https://aider.chat/docs/repomap.html),
  [source](https://github.com/Aider-AI/aider/blob/main/aider/repomap.py)). Definition and reference tags from
  tree-sitter; PageRank with a personalization vector (files in the conversation, identifiers named) and hand-written
  multipliers on the edges; binary search on the number of tags to stay in the budget, 1,000 tokens by default. No
  ablation or benchmark of the map on the pages read.
- **Cursor, «Improving agent with semantic search»** ([post](https://cursor.com/blog/semsearch), 6 November 2025).
  Grep plus its own embedding search against grep alone: +12.5% of accuracy on average on an unpublished internal
  set.
- **Sourcegraph**
  ([post](https://sourcegraph.com/blog/lessons-from-building-ai-coding-assistants-context-retrieval-and-evaluation),
  20 February 2025; short paper at [RecSys 2024](https://arxiv.org/abs/2408.05344)). Three complementary retrievers
  (keywords, embeddings, dependency graph), then a ranker and a choice within a token budget. No numbers.
- **Anthropic, «Effective context engineering for AI agents»**
  ([post](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), 29 September 2025).
  Glob and grep at the moment of need instead of a prebuilt index; sub-agents that explore and return a summary. No
  numbers.
- **Microsoft Research, LazyGraphRAG**
  ([post](https://www.microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost/),
  25 November 2024). No summary at index time; declared index cost equal to 0.1% of GraphRAG. Text corpora.

## What it means for Daodan

### What the product already does, and the literature supports

- **The graph is a tool the model queries, with an explicit radius** (`hops` on callers and callees), not injected
  context: it is the shape that holds in the comparisons (W3, W14, W20).
- **An uncertain edge is a barrier, not a neighbour** (`flows._bfs_trace`): W7 leaves ambiguous edges out of the
  expansion for the same reason.
- **BM25 plus embeddings with Reciprocal Rank Fusion, k = 60** (`retrieval.py`), with lexical as the default: W18
  measures that the fixed fusion beats each of the two and that a router per request does not exceed it.
- **One digest per import cycle, after everything it imports** (`code_graph.dependency_digests`): it is the order of
  W15. Daodan uses it for the digest that decides whether a kept index can be reused, not to write summaries.
- **The visits have a budget** (`max_edges` in `flows._bfs_trace`, the recipient's limits in `context_packet`, the
  cumulative caps of `scope_planner`): W6 and W11 measure that a budget raises the result.

### Hypotheses to measure before writing code

None enters the product from this note: each asks for a benchmark on several projects, with the decision rule
written first and more than one replicate ([`AGENTS.md`](../../AGENTS.md); on the reason for replicates see the
[note on cost](context-cost-literature.md)).

1. **[deduction] Default radius per type of edge.** One or two hops over calls, with a cap of nodes; never imports as
   expansion (W8, W10, W11). It is measured on the graph tools that have `hops`: tokens returned and success, at
   radius 1, 2 and 3.
2. **[deduction] BM25 on whole files or on smaller units.** In W18 the way of chunking decides almost all the
   advantage of dense. `retrieval.py` indexes one document per symbol and one for the rest of each file: the
   alternative is to be measured.
3. **[deduction] Identifiers written by the model and then searched.** In W18 they add from 0.11 to 0.19 to BM25 at
   the price of one call. The measure on rewrites of the
   [context-retrieval benchmark](../../benchmarks/context-retrieval/README.md) is to be re-read against this shape
   before repeating it.
4. **[deduction] Personalized PageRank from the search results, as the order of neighbours within a budget.**
   `graph_algorithms.pagerank` takes the restart distribution as `weights`. W6 is in favour, W7 against: a measure
   of Daodan's own is needed, and without a reranking afterwards it is not to be fused into the ranking.
5. **[deduction] On which questions the graph tools beat grep and reading.** Hubs, callers, chains yes; complete
   context and exhaustive search no (W14). It is hypothesis 5 of the note on cost, with the classes of question to
   use.

### What the literature advises against building

- **A neighbourhood flattened into text and injected.** It is the worst result of W5 and agrees with the measures of
  the [context-retrieval benchmark](../../benchmarks/context-retrieval/README.md).
- **Expansion along imports.** It adds 0.02 of recall (W8) and truncates the useful context (W10).
- **Monte Carlo search on the graph.** In W4 it costs about 1.6 times SWE-agent for 3.3 points; in RANGER 500
  iterations give +0.019 of NDCG@10.
- **Community summaries (Leiden, Louvain) as context.** No measure on code; on text they are expensive to build and
  weak on details (W17, W22).
- **A propagated ranking fused without a reranking afterwards** (W7).
- **A dense index as the default of an agent** (W21, and the note on cost).

## Not verified

- Venues not confirmed on a page of the venue, hence left as preprints: CGM (W5), GraphRAG (W17), KGCompass (W1),
  RepoMaster (W13), G-Retriever, RAPTOR.
- No direct comparison between PageRank and a trained retriever on a code benchmark. No use of the prize-collecting
  Steiner tree on code graphs. No evaluation of community summaries or of RAPTOR-style trees on code.
- Program slicing as the context of an LLM: only the slice of GraphCoder (W9) was read.
- GraphCodeAgent ([2504.10046](https://arxiv.org/abs/2504.10046)) and the survey by Tao and others
  ([2510.04905](https://arxiv.org/abs/2510.04905)): metadata or abstract only. CORTEXA: not found.
- «Sourcegraph removed embeddings from search»: a search summary said so; the opened pages do not.
- The weights of Aider's map were read from the source, not from a measure.
