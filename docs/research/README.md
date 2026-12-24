# Research

[← Decisions](../adr/README.md) · [Reading guide](../README.md#decisions-research-measures) · [Benchmarks →](../../benchmarks/README.md)

Research notes: literature read and tools evaluated. They are the basis of the algorithms; none is a spec. What the
product does is in [`docs/architecture/`](../architecture/README.md), the decisions are in [`docs/adr/`](../adr/README.md)
and the measures are in `benchmarks/`.

## Rules of the folder

- **File name:** `<theme>-<topic>[-<type>].md`. The theme is one of `context`, `flow`, `graph`, `prompt`, `review`,
  `stack`. The type says what is inside: `literature` is a survey of published works, `tools` a comparison of tools.
- **One note, one question.** A new survey on the same theme enters the note that exists, not a file beside it.
- **Each note starts by naming the algorithm or component of Daodan it founds**, with the code path and the ADR. A
  note that founds nothing says so and names the component it would inform.
- **Each note separates three things:** what a source measures, what Daodan deduces from it, what the product does.
  A number carries its source; what was not re-read at the source is written «not verified».
- **A note does not become code by itself.** A hypothesis enters the product after a measure in `benchmarks/`, on
  several projects, with the decision rule written first ([`AGENTS.md`](../../AGENTS.md)).

## Index by component

| Component it founds | Note | What it contains | Status in the product |
| --- | --- | --- | --- |
| [UI agent](../architecture/services/ui-agent/README.md) for [step 7](../architecture/steps/07-run-and-observe.md) | [`prompt-ui-tools.md`](prompt-ui-tools.md) | What Daodan borrows from Alumnium, Midscene, Agent TARS and FlowState. [How WebArena, AndroidWorld and Explore, Compile, Replay verify outcomes](prompt-ui-tools.md#studi-sulla-verifica-dei-gesti). Results for the [Midscene planner](../../benchmarks/ui-vision/midscene.md) and the [direct Mukade loop](../../benchmarks/ui-vision/agent.md). | [Proposed](../adr/2026-12-09-explore-programmatically-first-and-let-a-model-act-only-on-the-gaps.md). The direct loop covers synthetic Chromium, Tkinter and GTK views. State-graph memory and guided actions remain outside ordinary exploration. |
| Service registry (`daodan/core/registry_build.py`, `daodan/data/service-registry.json`), read by [stack recognition](../architecture/steps/03-recognize-stack.md) | [`stack-service-catalogs.md`](stack-service-catalogs.md) | Public catalogs of services and technologies for the registry; a trial of stack-analyser on a real case | Adopted in `registry_build.py`: Stack Analyzer catalogue, Simple Icons, CNCF Landscape, plus Rune Icons Brands and curated additions. Recognition is Stack Analyzer's; registry entries hold no signs |
| Pre-map and module discovery (`daodan/core/premap/`), [step 4](../architecture/steps/04-find-modules.md); installation of the declared toolchains (`daodan/core/preparation/`) | [`stack-project-model-tools.md`](stack-project-model-tools.md) | Existing tools that give the pre-map of a project without running its code; five adoptions to measure | Adopted: the pre-map is read from the build tools' own models (`premap.SOURCES`, joined by `premap.join`), every model command in the container; declared versions are read by Renovate and installed with mise. No file scanner (Trivy, Syft) is used. Measures in [`benchmarks/project-model`](../../benchmarks/project-model/README.md) |
| Call edges and their evidence (`daodan/core/code_graph.py`, `edge_store.py`), [step 5](../architecture/steps/05-link-calls.md); observed edges (`daodan/core/dynamic/`), [step 7](../architecture/steps/07-run-and-observe.md); modules from the build (`modules.py`) and import PageRank as a reading order (`dependency_graph.py`) | [`graph-construction-literature.md`](graph-construction-literature.md) | 28 works: how wrong static and observed call graphs are, module recovery, impact of a change, centrality, links between components, update per commit | Adopted as decisions: each edge carries its resolver and confidence; an observed edge is added and never removes a static one; modules come from the build and PageRank only orders the reading. Its hypotheses are not implemented and have no benchmark |
| Flows and their steps (`daodan/core/flows.py`: `link_facts`, `trace`, `units`; `link_types.py`, `link_strategies.py`, `flow_paths.py`, `visual.py`), [step 8](../architecture/steps/08-assemble-graph.md) | [`flow-reconstruction-literature.md`](flow-reconstruction-literature.md) | A survey of 38 works on how the flows of a system are reconstructed, plus 15 of an earlier survey in an appendix | Not normative: its design sections are proposals. Four of its conclusions are decisions of the product: a join needs a shared literal key; proven, lexical and observed call answers stay distinct; edges come only from analysis or observation, and a model labels and navigates the graph; a flow is a path over entities the map holds |
| Links between parts with no common symbol (`daodan/core/link_types.py`, `flows.link_facts`, `link_strategies.py`) | [`flow-connection-points.md`](flow-connection-points.md) | A catalogue of the ways two parts without a common symbol connect: three pairs of roles, types, keys | Adopted in part: routes (`link_types.REST`), stores, Tauri commands and events. No other type of the catalogue is read |
| `codebase_map_search` (`daodan/core/retrieval.py`) and the graph as a tool (`codebase_map_graph`) | [`context-retrieval-literature.md`](context-retrieval-literature.md) | 12 works on retrieving code for a request: rewriting the question, the unit to deliver, one hop in the graph | Adopted: lexical FTS5/BM25 search by default over whole entities; embeddings only when the caller passes an embedding result; no query rewriting in the product |
| Graph tools and bounded traversals (`codebase_map_graph`, `flows._bfs_trace`, `graph_algorithms.pagerank`) | [`context-graph-literature.md`](context-graph-literature.md) | 22 works on how a code graph chooses an LLM's context: hops, edge types, Personalized PageRank, budget, reranking; when grep is enough | Founds no code: hypotheses to measure. Supports the explicit `hops`, the uncertain edge as a barrier and the fixed RRF fusion |
| MCP tool surface (`daodan/core/mcp_server.py`), delegated tasks (`daodan/core/delegated_tasks/`), senior-review | [`context-cost-literature.md`](context-cost-literature.md) | What an agent's context costs and what reduces it: search against index, context files, history management, compression, cache | Founds no code: hypotheses to measure. Supports lexical search as the default and the index round of the commands task |
| Security roles of senior-review (`daodan/review/roles/`, `daodan/review/catalog.toml`) | [`review-security-classes.md`](review-security-classes.md) | Which roles own each attack class and what evidence they need | Eight standalone roles from the first study and five more on 19 December 2026. Production paths can require them. The 21 December comparison of twenty web attacks refined six checks within existing responsibilities. Detection remains unmeasured for these changes. |
| None: candidates for the white-hat analysis of wave W8 ([D30.1](../plans/prodotto-minimo/piano.md#86--d301--definire-perimetro-e-regole-dingaggio-dellanalisi-white-hat)) | [`review-whitehat-tools.md`](review-whitehat-tools.md) | ARTEX and Decepticon read at their sources on 24 December 2026 and compared: isolation, model calls, findings, licence, known attacks. Proposes to try Decepticon first | Founds no code. Neither tool was run |
| Prompts and roles of senior-review (`daodan/review/roles/`, `reviewer-common.md`, `contracts/`), composed into jobs by `daodan/core/composition.py` | [`prompt-design-literature.md`](prompt-design-literature.md) | 18 works on instructions, constraints, self-correction and citations; five practices to reorder instructions | Recommendations, not validated on Daodan's own measures. Evidence of the decision to anchor findings to file and line and verify them in isolation. Of the five practices, `composition.py` implements two parts: the hash of every role body a job delivers and `estimate_tokens`; the inventory of obligations and the load graph are not implemented |
| Qualification of a model configuration for a family of reviews in senior-review (no code; the jobs are those of `review_roster.compute` and `composition.bind`) | [`review-model-tiering.md`](review-model-tiering.md) | How to qualify a model for a family of reviews: catalogue, probe, benchmark, levels | Not implemented: no model is qualified, there is no probe or qualification table, `benchmarks/model-routing/` does not exist; every role declares `model: inherit`. The ADR is proposed |
| Choice of the reviewer model and effort per job in senior-review (no code; same jobs) | [`review-model-routing.md`](review-model-routing.md) | How to choose model and effort for a job without another LLM; follows the note on tiering | Not implemented: no code selects a model or an effort; the ADR is proposed |
| None: positioning of Codebase Map and senior-review; the explorer's exploration ideas | [`context-code-intelligence-tools.md`](context-code-intelligence-tools.md) | Daodan against seven alternatives: search, code maps and review of changes, with pros and cons per scenario | Founds no algorithm. Floorplan's exploration ideas, none of its code, are in the explorer |

The ADRs behind each row: [service registry](../adr/2026-12-12-keep-the-service-registry-as-daodans-own-data-built-from-pinned-public-catalogs.md),
[pre-map](../adr/2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md) and
[declared toolchains](../adr/2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md),
[call evidence](../adr/2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md) and
[PageRank as a reading order](../adr/2026-12-09-take-modules-from-the-build-and-pagerank-only-as-a-reading-order.md),
[edges only from analysis or observation](../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md),
[flow links](../adr/2026-11-27-join-flow-links-only-on-a-shared-literal-key.md) and
[flows as references](../adr/2026-12-12-carry-flows-as-references-to-map-entities-one-per-entry-point.md),
[lexical search](../adr/2026-10-27-search-lexically-by-default-and-keep-embeddings-and-the-static-packet-optional.md),
[index round of the commands task](../adr/2026-12-04-let-the-commands-model-choose-from-an-index-what-it-reads.md),
[security roles](../adr/2026-11-28-import-security-attack-classes-as-standalone-review-roles.md),
[security classes by mechanism](../adr/2026-12-19-bring-security-classes-in-by-mechanism.md),
[review findings](../adr/2026-12-11-anchor-review-findings-to-file-and-line-and-verify-them-in-isolation.md),
[reviewer model routing](../adr/2026-11-07-route-reviewer-models-deterministically-over-qualified-configurations.md)
(proposed), [codebase explorer](../adr/2026-12-12-build-the-map-on-the-service-draw-it-with-graphcanvas-and-elk-and-serve-it-on-one-transport.md).

Measures of Daodan's own are benchmarks, not notes. The measures behind `codebase_map_search` (static packet,
embedder, rewrites, end-to-end gate) are in the
[context-retrieval benchmark](../../benchmarks/context-retrieval/README.md).

## What holds, in ten lines

The conclusions several notes share, each with the note that supports it. They are readings of the literature and of
small measures, not guarantees.

1. **Search first, then read the whole code.** With a strong model and precise requests, lexical search plus reading
   the files solves as much as hybrid search and as a static packet, at a lower cost
   ([context-retrieval benchmark](../../benchmarks/context-retrieval/README.md)).
2. **Code is delivered as it is written.** Whole entities or whole files beat fragments and compression, because the
   patch must quote the lines ([retrieval](context-retrieval-literature.md), [cost](context-cost-literature.md)).
3. **The graph filters and orders, it does not fill.** The signal is one or two hops away over calls; imports as
   expansion add almost nothing, and neighbours used as filler take away 8 to 21 points in the
   [context-retrieval benchmark](../../benchmarks/context-retrieval/README.md). A budget raises the result, not
   only the cost ([retrieval](context-retrieval-literature.md), [graph](context-graph-literature.md)).
4. **The quality of the edges weighs more than the algorithm above them.** The same analysis gives graphs that
   differ up to 23 times depending on who implements it; a trace is precise but partial, and does not delete a
   static edge; a centrality on the static graph is not a proof ([flow](flow-reconstruction-literature.md),
   [graph construction](graph-construction-literature.md)).
5. **A link without a symbol is a candidate, not a proof.** Same route, same topic or same table do not say same
   datum nor same moment ([flow](flow-reconstruction-literature.md), [connection points](flow-connection-points.md)).
6. **The LLM labels and navigates the graph; it does not replace it** ([flow](flow-reconstruction-literature.md)).
7. **Every further instruction costs obedience to the others, and every token of the fixed context is paid at every
   turn** ([prompt](prompt-design-literature.md), [cost](context-cost-literature.md)).
8. **Without an external proof a model does not correct itself**: tests, a compiler, a verifier that has not seen the
   trace ([prompt](prompt-design-literature.md), [routing](review-model-routing.md)).
9. **A configuration is qualified, not a model name**, and price chooses only among the suitable configurations
   ([tiering](review-model-tiering.md)).
10. **An official tool before a reader of Daodan's own**, and where it has a gap the gap is declared
    ([project model](stack-project-model-tools.md), [register of upstream gaps](../upstream-gaps.md)).
