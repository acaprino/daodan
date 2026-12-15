# Building a repository's graph: how much it errs, and what holds on top of it

This note founds how Daodan grades and combines the edges of its code graph: every call edge carries who resolved it
and how certain it is (`daodan/core/code_graph.py`, `daodan/core/edge_store.py`;
[Resolve calls through one evidence model over SCIP indexes](../adr/2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md)),
an observed edge is added beside the static ones and never by a model (`daodan/core/dynamic/`;
[Make every edge in deterministic code, mark its generators, and keep it no more certain than its nodes](../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)),
and modules come from the build while PageRank only orders the reading (`daodan/core/modules.py`,
`daodan/core/dependency_graph.py`;
[Take modules from the build and PageRank only as a reading order](../adr/2026-12-09-take-modules-from-the-build-and-pagerank-only-as-a-reading-order.md)).

A targeted review, not a systematic one: 28 works in the tables, 9 read with less yield at the end. It answers one
question: how far a static call graph, an observed one and their union can be trusted, and which uses of the graph
(modules, impact of a change, centrality, links between components, update at every commit) have a published measure.

[Graphs for context](context-graph-literature.md) · [Flows](flow-reconstruction-literature.md) · [Upstream tool gaps](../upstream-gaps.md) · [Index](README.md)

## In brief

1. **No static graph is both complete and precise, and the gap is measured.** Java: median recall 0.884 over 31
   programs (C4); on Batik, with the JDK included, edge precision is under 1% for CHA and 21.6% for 0-CFA (C5).
   Android: on average 61% of the executed methods are missing (C6). Python: precision about 99.2%, recall about 69.9%
   (C1). JavaScript: recall 75.9% before any dynamic help (D2).
2. **The implementation weighs more than the algorithm's name.** The same RTA gives from 3,195 to 75,817 reachable
   methods depending on the framework (C3). Quality on edges is far worse than on methods (C5): a quality figure must
   say which of the two it measures.
3. **A trace is precise and partial.** On Node.js modules chosen for at least 75% coverage, the observed graph reaches
   about 69.5% recall; the union with the static one reaches 100% with at most 39.49% precision (D1). Giving the
   static analysis the facts observed at startup pays more than the union: recall from 75.9% to 88.1% for 1.5 points
   of precision (D2).
4. **To select tests after a change, coarse dependencies beat the call graph.** Static selection at method level
   misses tests in 10.6% of the revisions, at class level in 0.2%, and selects more of them (I2). For Python a graph
   of names without calls is safe on 99.6% of the commits (I4).
5. **Centrality on the static graph has no proof that holds.** Network measures beat complexity metrics on Windows
   Server 2003 (R1); the replication finds no advantage from one release to the next nor across projects (R2). HITS
   finds the key classes on observed coupling and not on static coupling (R3).
6. **In links between components precision is high and recall gives way on computed strings.** 86.1% recall on REST
   calls, 87.37% of arguments resolved in publish/subscribe (L1, L2), always with one rule per framework and from one
   to five systems.
7. **Clustering the dependencies is not enough to recover the modules.** The recent gains come from added signals:
   text, folders, an LLM that refines (A1, A2), on at most 12 systems with a reference architecture.

## Method and quality of the evidence

- The arXiv records were read from the arXiv API; the other works from an open PDF (the author's site, an
  institutional archive, the publisher's open file), with the figures taken from the text. Of 22 arXiv identifiers
  cited, 19 were rechecked on the API (title and authors); AutoPruner, OriginPruner and The Microservice Dependency
  Matrix were not.
- «Abstract», «Sec.», «Tab.» say where the figure is. A DOI marked «from a list» was seen only in a bibliographic
  list (C3, I3, R1, R2).
- The works on call graphs are almost all on Java, JavaScript and Python. For Go no empirical study was found; for
  Rust one, not opened.
- **No peer-reviewed study was found that compares a SCIP or LSP index with a resolution made on syntax alone.** It is
  the question closest to Daodan, and it has no published answer: there are only C10 (no figures) and C11 (preprint).
- **[deduction]** marks what is ours and not the source's.

## Works

### Static call graphs

| ID | Work | What it measures | Result | Limit |
| --- | --- | --- | --- | --- |
| C1 | [PyCG: Practical Call Graph Generation in Python](https://arxiv.org/abs/2103.00587). Salis, Sotiropoulos, Louridas, Spinellis, Mitropoulos. ICSE 2021. | A static graph from the assignments between identifiers, on micro-benchmarks and real packages. | Precision about 99.2%, recall about 69.9%; 0.38 s per thousand lines (abstract). | A later work (JARVIS) calls it flow-insensitive and unable to handle a program with its dependencies. |
| C2 | [An Empirical Study of Large Language Models for Type and Call Graph Analysis in Python and JavaScript](https://arxiv.org/abs/2410.00603). Venkatesh, Sunil, Sabu, Mir, Reis, Bodden. Empirical Software Engineering 2025. | 24 LLMs against PyCG, Jelly, TAJS on micro-benchmarks. | Python, 126 cases: PyCG 84.9% completeness and 87.3% soundness; the best LLM 60.3% and 62.6%. JavaScript: Jelly 38.8% completeness. The LLMs win on type inference in Python. | Micro-benchmarks, not whole repositories. |
| C3 | [Judge: Identifying, Understanding, and Evaluating Sources of Unsoundness in Call Graphs](http://michael-reif.name/publications/RKE+2019_preprint.pdf). Reif, Kübler, Eichberg, Helm, Mezini. ISSTA 2019. | A suite that tests, construct by construct, what each implementation supports: Soot, WALA, DOOP, OPAL. | The RTA of Soot, WALA and OPAL on the same program gives from 3,195 to 75,817 reachable methods, up to 23 times (Sec. 1). | Comparing graphs of the same algorithm made by different frameworks is, for the authors, meaningless. |
| C4 | [On the Recall of Static Call Graph Construction in Practice](https://ecs.wgtn.ac.nz/foswiki/pub/Main/JensDietrich/recall.pdf). Sui, Dietrich, Tahir, Fourtounis. ICSE 2020. | Recall against an oracle of executions, on 31 Java programs. | Median recall 0.884; 0.935 with support for dynamic constructs, at a high cost in time. Adding precision changes recall little. Hand-written tests show more behaviour than generated ones (abstract). | The holes come from objects created in native methods and from calls started by the JVM, not from reflection. |
| C5 | [Total Recall? How Good Are Static Call Graphs Really?](https://sse.cs.tu-dortmund.de/storages/sse-cs/r/Publications/Preprints/dyncg-issta-2024.pdf). Helm, Keidel, Kampkötter, Düsing, Roth, Hermann, Mezini. ISSTA 2024. | Precision and recall of 8 implementations (CHA, RTA, 0-CFA) against a dynamic baseline extended with fuzzing, on 4 Java programs. | Batik with the JDK (Tab. 5): CHA, edge precision 0.7–0.9% with recall 81.1–93.1%; 0-CFA, precision 21.6% with recall 58.2% or 30.0% depending on the framework. On methods the figures are much better (CHA recall 91.6–97.6%). On Xerces a single unresolved reflective instantiation empties the graph of every 0-CFA (Sec. 5.4.3). | The dynamic baseline covers from 12% to 81% of the methods; the size of the graph predicts neither precision nor recall. |
| C6 | [Call Graph Soundness in Android Static Analysis](https://arxiv.org/abs/2407.07804). Samhi, Just, Bissyandé, Ernst, Klein. ISSTA 2024. | Which executed methods are missing from the graphs of 13 tools, on 1,000 apps. | On average 61% of the executed methods are missing; more precision goes with more holes; the approaches for reflection and callbacks do not improve significantly (abstract). | The hard part is the framework's entry points. |
| C7 | [On the Effectiveness of Machine Learning-based Call Graph Pruning](https://arxiv.org/abs/2402.07294). Mir, Keshani, Proksch. MSR 2024. | Pruning with a model the false edges of 0-CFA and 1-CFA, with test traces as the truth. | +25% precision for −9% recall; graphs 69% smaller, analysis 3.5 times faster (abstract). | A trade, not a correction. |
| C8 | [Call Me Maybe: Enhancing JavaScript Call Graph Construction using Graph Neural Networks](https://arxiv.org/abs/2506.18191). Bhuiyan, De Stefano, Pellegrino, Staicu. 2025, preprint. | A GNN ranks the possible targets of the calls left unresolved, on 50 libraries. | The right target is first for over 42% of the calls and among the first 5 for 72% (abstract). | It helps to rank, it does not resolve. |
| C9 | [Where Does It Go? Refining Indirect-Call Targets with Multi-Layer Type Analysis](https://gts3.org/assets/papers/2019/lu:typedive.pdf). Lu, Hu. CCS 2019. | Function pointers in C and C++: the target is chosen from the multi-layer type of the object that holds it. | Removes from 86% to 98% more targets than comparing the types alone, with no new false negatives (abstract). | Works on the compiler's IR (LLVM), not on the source. |
| C10 | [Stack graphs: Name resolution at scale](https://arxiv.org/abs/2211.01224). Creager, van Antwerpen. EVCS 2023. | Binding names as a path search in per-file graphs, from syntax alone (tree-sitter), without a build. | No accuracy figure in the abstract. Claims per-file incremental indexing and no need to run an untrusted build. | There is no measure against an index made by the compiler. |
| C11 | [CodeNib: A Multi-View Data System for Serving Repository Context to Coding Agents](https://arxiv.org/abs/2607.25431). Yu and 14 others. 2026, preprint; only the abstract was read. | Precomputed views of a repository against the full rebuild and against a live language server. | Static definitions match the language server in 86% of the requests. Incremental repair «finishes» on every change but gives the same result as the rebuild in 13 cases out of 24. | Preprint. |

### Static plus dynamic

| ID | Work | What it measures | Result | Limit |
| --- | --- | --- | --- | --- |
| D1 | [Is JavaScript Call Graph Extraction Solved Yet?](https://publicatio.bibl.u-szeged.hu/28179/1/Is_JavaScript_Call_Graph_Extraction_Solved_Yet_A_Comparative_Study_of_Static_and_Dynamic_Tools.pdf). Antal, Hegedűs, Herczeg, Lóki, Ferenc. IEEE Access 2023. | Static and dynamic tools on 26 SunSpider programs and 12 Node.js modules with at least 75% coverage; 941 edges checked by hand. | Node.js: the dynamic tools have full precision and estimated recall 69.5%; the best static precision is 34.20%; the union reaches full recall with at most 39.49% precision (Sec. I, Tab. 8). | Only one static tool handles multi-file projects; recall is estimated on a sample. |
| D2 | [Reducing Static Analysis Unsoundness with Approximate Interpretation](https://www.cs.au.dk/~amoeller/papers/approx/paper.pdf). Laursen, Xu, Møller. PLDI 2024. | A pre-analysis approximately executes the startup code of the libraries and passes to the static analysis (Jelly) what it saw on dynamic property accesses; 141 projects. | Recall from 75.9% to 88.1% on average, precision −1.5 points; one project from 40.1% to 98.0%; from 0.6 to 51 s per program (abstract, Sec. 1). | The facts passed on are likely, not guaranteed; recall is measured against the tests. |
| D3 | [Agentic Root Cause Reasoning and Localization of Unsoundness in Static Call Graph Analysis](https://arxiv.org/abs/2611.29745). Rafieian, Hicks, Wei. 2026, preprint; only the abstract was read. | An agent explains each edge seen only at runtime and confirms it with instrumentation and a test. | On 1,459 edges: 10.3% explained directly, another 84.1% traced back to causes already confirmed. | Preprint. |

### Architecture recovery

| ID | Work | What it measures | Result | Limit |
| --- | --- | --- | --- | --- |
| A1 | [Software Architecture Recovery with Information Fusion](https://arxiv.org/abs/2311.04643). Zhang, Xu, Liu, Chen, Sun, Qiu, Liu. 2023; venue not stated on the record. | Fuses dependencies, code text and folder structure; 9 earlier techniques, 9 projects. | 36.1% more accurate on average than the best earlier technique (abstract). | A relative gain, read only in the abstract. |
| A2 | [Semantic-Enhanced Automatic Refinement of Architecture Recovery Results Using LLMs](https://arxiv.org/abs/2607.23774). Zhang and 7 others. ICSE 2026. | An LLM and dependency analysis refine the clusters of 10 existing tools. | Relative improvement of 118.57% on MoJoFM (abstract). | The premise of the work is that the starting tools are not very accurate. |

### Impact of a change and test selection

| ID | Work | What it measures | Result | Limit |
| --- | --- | --- | --- | --- |
| I1 | [Practical Regression Test Selection with Dynamic File Dependencies](https://users.ece.utexas.edu/~gligoric/papers/GligoricETAL15Ekstazi.pdf) (Ekstazi). Gligoric, Eloussi, Marinov. ISSTA 2015. | Selects the tests from the files each test touched at runtime; 615 revisions of 32 Java projects. | Test time −32% on average, −54% on long suites; faster than fine-grained techniques although it selects more tests (abstract). | Needs an earlier run. |
| I2 | [An Extensive Study of Static Regression Test Selection in Modern Software Evolution](https://www.cs.cornell.edu/~legunsen/pubs/LegunsenETAL16StaticRTSStudy.pdf). Legunsen, Hariri, Shi, Lu, Zhang, Marinov. FSE 2016. | Static selection per class, static per method (call graph) and dynamic; 985 revisions of 22 projects. | Tests selected: dynamic 20.6%, class 29.4%, method 43.8%. Revisions that miss a test the dynamic one selects: class 0.2%, method 10.6% (Sec. 4, Tab. 3). The RTA graph with the libraries included cost 81,304.2% of the time of all the tests in one case, 370.8% without (Sec. 2.4). | The misses come from reflection and from the excluded libraries. |
| I3 | [Understanding and Improving Regression Test Selection in Continuous Integration](https://par.nsf.gov/servlets/purl/10175678). Shi, Zhao, Marinov. ISSRE 2019. | Selection per module declared by the build against selection per class; 22 Maven projects, 935 builds. | Build time relative to running everything: module 79.7%, class 76.0% (Sec. I). | In CI the fixed costs eat the gain of the fine grain. |
| I4 | [Names Are All You Need: Effective and Safe Regression Test Selection for Python](https://arxiv.org/abs/2605.25356). Wang, Pradel, Liu. ISSTA 2026. | Reachability on a bipartite graph of elements and names (definitions, references), without a call graph. | Skips 69.90% of the test files; selects all the affected tests in 99.6% of the commits, against 76.6% for per-file selection (abstract). | The authors: in Python a precise call graph is hard and loses tests. |
| I5 | [Hybrid Source Code Change Impact Analysis](https://arxiv.org/abs/2611.10958). Stengg, Macho, Pinzger. 2026, preprint. | The static impact set refined by an LLM; 1,931 hand-labelled entities, 22 Java projects. | F1 at most 33.3% with three agents; median time from 0.570 to 11.214 s, tokens from 1,235 to 6,462 (abstract). | Predicting the impact set stays poor in absolute terms. |

### Centrality

| ID | Work | What it measures | Result | Limit |
| --- | --- | --- | --- | --- |
| R1 | [Predicting Defects using Network Analysis on Dependency Graphs](https://thomas-zimmermann.com/publications/files/zimmermann-icse-2008.pdf). Zimmermann, Nagappan. ICSE 2008. | Network measures on the dependency graph of the binaries of Windows Server 2003 as defect predictors. | Recall 10 points above complexity metrics; they find 60% of the binaries developers call critical, twice as many (abstract). | One proprietary system, at binary grain. |
| R2 | [Network versus Code Metrics to Predict Defects: A Replication Study](https://www.st.cs.uni-saarland.de/publications/files/premraj-esem-2011.pdf). Premraj, Herzig. ESEM 2011. | Replication of R1 on three Java projects, also across releases and across projects. | Agrees with R1 under random sampling; from one release to the next and across projects the network measures give no advantage over code metrics (abstract). | Exact scores not extracted. |
| R3 | [Automatic Identification of Key Classes in a Software System Using Webmining Techniques](https://azaidman.github.io/publications/azaidmanJSME2008b.pdf). Zaidman, Demeyer. Journal of Software Maintenance and Evolution 2008. | HITS on the coupling between classes, observed and static, against the classes maintainers document as important. | Observed: recall at least 90%, precision just under 50%. Static: recall at most 50%, precision 8% or less (Sec. 5.3, Tab. IX). | Two systems; small reference sets. |

### Links between components

| ID | Work | What it measures | Result | Limit |
| --- | --- | --- | --- | --- |
| L1 | [Advancing Static Code Analysis With Language-Agnostic Component Identification](https://ieeexplore.ieee.org/ielx7/6287639/9668973/09737496.pdf). Schiewe, Curtis, Bushong, Cerny. IEEE Access 2022. | One reader per framework extracts endpoints and HTTP calls and matches them; TrainTicket and DeathStarBench. | TrainTicket: 130 calls between services out of 151, precision 100%, recall 86.1%. DeathStarBench: 14 endpoints out of 29 (Tab. 3 and 5). | It misses URLs built inside a condition and endpoints defined in files of another language. |
| L2 | [ROSDiscover: Statically Detecting Run-Time Architecture Misconfigurations in Robotics Systems](https://par.nsf.gov/servlets/purl/10398745). Timperley, Dürschmid, Schmerl, Garlan, Le Goues. ICSA 2022. | Symbolically resolves the string arguments of publish/subscribe calls; 5 ROS systems in C++. | Arguments resolved for 87.37% of the calls; 15.19% of the nodes need a hand-written model (Tab. III). Against the observed architecture: 6.82% more, 9.09% fewer (Tab. IV–V). | It misses plugins loaded at runtime and names computed in a loop. |

### Updating the graph at every commit

| ID | Work | What it measures | Result | Limit |
| --- | --- | --- | --- | --- |
| S1 | [Incrementalizing Production CodeQL Analyses](https://arxiv.org/abs/2308.09660). Szabó. ESEC/FSE 2023. | A production Datalog analysis updated at every commit, on Ruby projects. | Fully incremental: about 15 s per commit, but over an hour of startup and up to about 70 GB of memory. Without stable node identifiers a commit rewrites more facts than the base holds: 4 million against 2.76 (Sec. 4). | Prototype. |
| S2 | [Incremental Call Graph Construction in Industrial Practice](https://seg.nju.edu.cn/uploadPublication/copyright/123-314605847.pdf). Zhao, Wang, Xu, Tang, Li, Di. ICSE-SEIP 2023. | Patching a CHA graph: removes nodes and edges no longer valid, re-analyses the changed code and the code the hierarchy touches; 735 updates. | 20.0 times faster than full construction; 72.45% of the industrial updates change fewer than 1,000 lines (abstract, Sec. I). | CHA only; an untouched virtual call changes targets when a subtype appears. |

### Read, with less yield

- **Python and JavaScript:** [JARVIS](https://arxiv.org/abs/2305.05949) (more precise and faster than PyCG on 135
  micro-programs and 6 applications, abstract). [Chakraborty and others](https://arxiv.org/abs/2205.06780): dynamic
  property accesses are the first cause of missing edges in JavaScript, 70% (Sec. 1).
- **Pruning:** [AutoPruner](https://arxiv.org/abs/2209.03230) (ESEC/FSE 2022) and
  [OriginPruner](https://arxiv.org/abs/2412.09110): the same trade as C7.
- **Modules:** [ASNER](https://arxiv.org/abs/2610.36894) (2026, preprint): community detection on dependencies
  enriched by an LLM, +19.5% ARI on the reference, 12 projects. [Sas and Capiluppi](https://arxiv.org/abs/2102.04710)
  (SANER 2021): Leiden against Infomap on 412 Java systems, without a reference architecture.
- **Tests:** [Predictive Test Selection](https://arxiv.org/abs/1810.05286) (ICSE-SEIP 2019): a selector trained on top
  of the build's dependencies halves the cost of the tests and reports over 95% of the failures (abstract).
- **Centrality in microservices:** [Bakhtin and others](https://arxiv.org/abs/2501.13520) (2025, preprint): of 902
  correlations between centrality and quality metrics, 282 are weak to moderate.
- **Microservices:** [The Microservice Dependency Matrix](https://arxiv.org/abs/2309.02804) (ESOCC 2023):
  endpoint–call matrices from static analysis, case studies with neither precision nor recall.

## What it means for Daodan

### What the product does, and the literature supports it

- **Every edge carries who resolved it and how certain it is** (`resolver`; `confidence` `confirmed` or `uncertain`;
  the status `observed`). It is the condition for a merged graph to be readable (C3, C5).
- **An observed edge is added, it does not delete a static one**
  ([step 7](../architecture/steps/07-run-and-observe.md): a call no test executed keeps what the static steps gave
  it). Absence from a trace says nothing: even a baseline extended with fuzzing covers from 12% to 81% of the methods
  (C5, D1).
- **Gaps are declared with their cause**, not filled ([Gaps](../concepts/gaps.md)). The edges the static analysis
  loses are a few known classes per language (C4, C6), and those seen only at runtime fall under a few causes (D3).
- **The unit is the module the build declares** (`find_modules`,
  [step 4](../architecture/steps/04-find-modules.md)), not a cluster derived from the dependencies (I3, A1, A2).
- **PageRank on imports is a reading order, never proof of runtime behaviour**
  ([Graph algorithms](../architecture/algorithms.md#graph-algorithms)): it is the most the literature allows one to
  say of it (R2, R3).
- **Name resolution belongs to the official indexer** ([step 5](../architecture/steps/05-link-calls.md)), and SCIP's
  stable identifiers are what makes a per-commit update possible (S1, C11).
- **A link between components joins only on a literal key; a computed key is a gap**
  ([Flows and links](../concepts/flows-and-links.md)): literals are almost always right, and computed strings are
  where recall gives way (L1, L2).

### Hypotheses to measure before writing code

None of these is implemented and no benchmark in `benchmarks/` measures them. Each asks for a benchmark on several
projects with the decision rule written first ([`AGENTS.md`](../../AGENTS.md)).

1. **[deduction] How much SCIP resolution is worth against syntax alone, per language.** Nobody has published it.
   Daodan has the two readers on the same projects: the measure is a comparison of the edges, with `run_and_observe`
   as a third entry.
2. **[deduction] Passing the observed facts to the resolution, instead of merging them into the graph.** It is the
   scheme of D2 (startup code executed, what it resolves goes back to the static analysis). It is measured on the
   `uncertain` edges a run confirms.
3. **[deduction] The impact of a change at two grains.** File, class or module to decide what is touched; reverse
   calls to explain why (I1, I2, I4). The product has the two walks (`dependency_graph.bfs_importers` on imports,
   `semantic_store.build_stale_callers` on reverse calls): what is to be measured, on dynamic languages, is how much
   the second loses against the first.
4. **[deduction] A link says whether its key was a literal or a computed value.** Literals are almost always right;
   computed ones are the hole where observation or the model is needed (L1, L2). The product keeps only literal keys
   as links and records a computed key as a gap; no measure of how many links that loses exists.
5. **[deduction] An incremental update is checked against a full rebuild**, on a sample: «it finished» does not mean
   «it is the same» (C11, S1).

### What the literature advises against building

- **A call graph asked of an LLM.** It loses to a static tool on completeness and soundness (C2).
- **A ranking of «importance» or risk from the static graph.** It does not hold outside the project it was born on
  (R2), and on static coupling it finds the key classes badly (R3).
- **Modules derived from community detection presented as architecture.** Leiden and Louvain have, in this review,
  no measure against a reference architecture: they are a view.
- **A reachability that crosses the libraries.** It is where edge precision collapses and the cost explodes (C5, I2).
- **A pruner trained on the edges.** It trades recall for precision (C7) and asks for data a single project does not
  have.

## Projecting edges through hidden nodes

Which evidence survives when a user hides intermediate nodes? These results inform the
[projection decision](../adr/2026-12-13-project-simple-paths-by-hidden-component.md).
[Arrows through hidden nodes](../architecture/services/hidden-node-projection.md) follows an example
through the service.

### Results in the literature

| Source | Result used |
|---|---|
| [Tarjan and Zwick, *Finding Strong Components Using Depth-First Search*](https://arxiv.org/abs/2201.07197), Theorem 3.5 and the discussion of condensation | Tarjan finds the strongly connected components of a directed graph in reverse topological order. Their condensation is acyclic. |
| [Mohri, *Semiring Frameworks and Algorithms for Shortest-Distance Problems*](https://cs.nyu.edu/~mohri/pub/jalc.pdf), §4 | The decomposition separates processing within a component from propagation along the acyclic component graph. The acyclic algorithm assumes suitable algebraic operations on weights. |
| [Martens et al., *Representing Paths in Graph Database Pattern Matching*](https://arxiv.org/abs/2207.13541), Figure 2 and §1 | A chain of n diamonds has 3n + 1 vertices, 4n edges and 2ⁿ shortest simple paths. A graph representation can share common parts. |
| [Martens and Trautner, *Enumeration Problems for Regular Path Queries*](https://arxiv.org/abs/1710.02317), §§1 and 3 | Simple paths forbid repeated vertices. Counting them is #P-complete in general. Polynomial delay between answers still allows exponentially many answers. |
| [Green, Karvounarakis and Tannen, *Provenance Semirings*](https://doi.org/10.1145/1265530.1265535), §§2–4 | Query provenance distinguishes combining inputs from combining alternative derivations. |
| [Sharon, Stern, Felner and Sturtevant, *Conflict-Based Search For Optimal Multi-Agent Path Finding*](https://ojs.aaai.org/index.php/AAAI/article/download/8140/7998), AAAI 2012, Algorithm 1 | A conflict splits a search into alternatives, each constraining one participant. The low-level solver finds a path under the current constraints. |
| [Royer, Reimann, Andreopoulos and Schroeder, *Unraveling Protein Networks with Power Graph Analysis*](https://doi.org/10.1371/journal.pcbi.1000108), 2008 | Bicliques represent repeated connections between two vertex sets. Power graphs can encode these connections compactly. |

### Deduction and implementation

A visible pair, grade, profile and conflict flag identify one output arrow. Parallel derivations contribute
their evidence once each. A shortest-path tree loses alternatives. Combining all edges in a cycle can add false evidence.
In `a → p → q → p → b`, the detour through `q` cannot be part of a simple path from `a` to `b`.

Daodan shares equivalent prefixes. A reverse traversal finds candidate steps for each result. A repeated
vertex must lie in a cycle. A path through a component with one entrance cannot revisit that entrance.
The same argument excludes departures from its only exit. In a tree with both directions on every edge,
every closed walk reverses an edge immediately at least once. Remembering the last vertex prevents that.

For the remaining cycles Daodan adapts the conflict split from Sharon et al. The two paths are the prefix
and suffix around a candidate step. A conflict here means visiting one physical vertex twice, regardless
of time or label. If both halves use it, any valid solution omits it from at least one half. Within a
single half, BFS visits each labelled state once, so a repetition has two different labels. A valid path
omits at least one of those states. Trying both exclusions preserves all possible solutions. Each split
removes a state, so the search is finite. It can still take exponential work.

Royer et al. motivate a separate display choice. A real shared junction with m incoming and n outgoing
neighbours can stand for up to m × n arrows. Daodan keeps that node dim and reuses the original steps
when the expansion exceeds both one display block and m + n. This threshold is a product decision.
The [projection benchmark](../../benchmarks/codebase-explorer/README.md#hidden-node-projection)
tests the adaptations separately from the results in the papers.

## Not verified

- Garcia, Ivkovic, Medvidovic, «A comparative analysis of software architecture recovery techniques» (ASE 2013): no
  readable copy; no result reported. The original papers of Bunch, ACDC, ARC, LIMBO, WCA were not opened.
- Utture and others, «Striking a Balance: Pruning False-Positives from Static Call Graphs» (ICSE 2022); Feldthaus and
  others (ACG, ICSE 2013); the original Jelly paper: seen only as citations.
- Li and others, pointer analysis for Rust (CC 2024): metadata only.
- Inoue and others, «Ranking significance of software components based on use relations» (TSE 2005); CodeRank: pages
  not readable. No verified study measures PageRank on a static call graph against a human or defect reference.
- STARTS, FaultTracer, HyRTS: not opened.
- Respector (ICSE 2024, «100% precision and 98.6% recall» on endpoints): seen only in a search summary.
- GraphQL, gRPC, frontend–backend, infrastructure–code links with measured precision and recall: nothing found.
- Doop, Soufflé, Glean: no open work with update measures.
- The venue of A1 and the «from a list» DOIs of C3, I3, R1, R2.
