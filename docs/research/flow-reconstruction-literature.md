# Automatically identifying and representing the flows of a software system

This note founds the reconstruction of flows in [step 8](../architecture/steps/08-assemble-graph.md): the links that
`link_facts` of `daodan/core/flows.py` joins across a boundary (with the link type of `daodan/core/link_types.py` and
the boundary strategies of `daodan/core/link_strategies.py`), the forward and backward `trace` and the review `units`
of the same module, the numbered event paths of `daodan/core/flow_paths.py` and the flows `daodan/core/visual.py`
writes into the envelope. Four of its conclusions are decisions of the product. A join without a common symbol is a
candidate until both sides share a literal key, and a computed value or a tie is a gap with its cause:
[Join flow links only on a shared literal key](../adr/2026-11-27-join-flow-links-only-on-a-shared-literal-key.md).
The call edges a flow follows are read through one view (`daodan/core/edge_view.py`), where an analyzer's proven
answer, a lexical one and an end observed in a run stay distinct and never merge:
[Resolve calls through one evidence model over SCIP indexes](../adr/2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md).
Every link edge says where it comes from (`origin`: `dedotto`, deduced by analysis; `dichiarato`, declared;
`osservato`, observed in a run), and a model labels and navigates the graph but never adds an edge to it:
[Make every edge in deterministic code, mark its generators, and keep it no more certain than its nodes](../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md).
A flow is a path over entities the map already holds:
[Carry flows as references to existing map entities](../adr/2026-12-12-carry-flows-as-references-to-map-entities-one-per-entry-point.md).
The meaning of the terms is in [Flows and links](../concepts/flows-and-links.md); the catalogue of joins is in
[Connection points](flow-connection-points.md). The note itself is not normative: its design sections are proposals
of the review, not a description of Daodan.

## An annotated scientific review of static analysis, configuration, interfaces, distributed systems, LLMs and hardware

**Sources checked:** 11 November 2026.  
**Corpus:** 38 works, 34 of them from 2015 onwards and 4 foundational or directly relevant antecedents.
[Appendix A](#appendix-a) adds 15 works of an earlier review, checked with a weaker criterion and kept outside the
corpus.  
**Nature of the document:** a targeted bibliographic search with verification of the sources, comparison of the
evidence and methodological proposals kept explicitly separate. It is not an exhaustive systematic review.  
**Language:** titles of the works, names of the benchmarks and technical terms are kept as published where that helps
a search.

The document treats a **flow as an ordered path through the components of a system**, possibly spread over interface,
services, persistent data and devices. The question is not only which components are connected, but **which
information or action crosses the connection, with which meaning, at which granularity and under which conditions**.

The tables hold the published results and their limits. The design sections propose how to combine the techniques:
they do not describe a tool that already exists, nor a capability the papers demonstrate as a whole. The application
examples are invented for teaching and are marked as such.

## Contents

1. [Result of the search and answers to the five questions](#summary)
2. [Method, selection criteria and quality of the evidence](#method)
3. [Taxonomy of flows and representations](#taxonomy)
4. [Bibliographic matrix: all 38 works](#matrix)
5. [Reading paths for the six types of flow](#reading-paths)
6. [Connecting components without direct calls](#indirect-links)
7. [Building coherent units of analysis and review](#review-units)
8. [Finding bugs between who writes and who reads](#bug-writer-reader)
9. [From the interface to the code and the data](#ui-code-data)
10. [The contribution of LLMs](#llm-contribution)
11. [Context for the review: budget and failures](#review-context)
12. [A proposed common representation and an example JSON](#proposed-representation)
13. [How to evaluate reconstruction and usefulness](#proposed-evaluation)
14. [Gaps and suggested experimental programme](#research-gaps)
15. [Datasets, tools and conditions of reuse](#artifacts)
16. [Primary sources and points of the text to check](#sources)
17. [Search strings to update the review](#query)
18. [Glossary and reading conventions](#glossary)

A. [Works of the earlier review outside the corpus](#appendix-a)

<a id="summary"></a>

## 1. Result of the search and answers to the five questions

**Conclusion of our synthesis:** the path this corpus supports best is to combine specialised analyses and keep the
evidence that justifies each join. The call graph is useful for invocations; dependencies, framework models,
configurations, queries and traces serve to recover other relations. The verified works cover significant portions of
the problem, but none demonstrates alone the whole chain UI–service–database–device, together with all the functional
meanings required. This conclusion concerns the selected corpus; it does not prove the absence of other contributions
in the literature. [C1](#c1), [C3](#c3), [C4](#c4), [C5](#c5), [C7](#c7), [U5](#u5), [E1](#e1), [H4](#h4)

The main distinction concerns the **object recovered**. A list of endpoints, a dependency between columns, a sequence
of callbacks, a BPMN diagram and a linguistic explanation can all be useful, but they support different claims. Even a
path in the graph can be made of incompatible segments. For this reason the document always distinguishes structure,
dependency, feasibility, observation and correctness with respect to a property. [F1](#f1), [U1](#u1), [D3](#d3),
[U8](#u8)

### 1.1 Orienting answers

The table is an **interpretive synthesis**, to be read together with the cards and the in-depth chapters. It contains
no new experimental measures.

| Question | Supported answer and proposed use | Works to start from | Decisive limit |
|---|---|---|---|
| **1. How to reconstruct indirect links?** | Compose alias/points-to, framework bindings, destination values, communication contracts and persistent dependencies. Keep the configuration and the conditions of the join. | [IC3](#c2), [Jasmine](#c4), [Micans](#c7), [Code2DFD](#c5), [CLOTHO](#d3). | An equal route, topic or table name identifies a candidate; it does not automatically identify the same value, message, record or instant. |
| **2. How to connect screen, code and data?** | Go back from the widget/binding to the value that feeds it; follow the handlers and the effects from the action. Keep the two directions distinct. | [SUPOR](#u5), [FlowCog](#u6), [StoryDistiller](#u3), [GUITA](#f3). | The most direct evidence concerns Android and Java/SWT; the transfer to modern reactive frontends remains to be validated within the perimeter of this search. |
| **3. How to organise the review by graph?** | Use a property, a feature or a change as the criterion; select the relevant causes and effects and make the boundaries visible. | [SDG](#f1), [CLUSTERCHANGES](#r1), [SmartCommit](#r2). | Agreement of the clustering and acceptance of the groups are not semantic independence, nor fewer escaped bugs. |
| **4. What do LLMs add?** | Semantics and descriptions, ranking, expansion of the context, queries on the graph and source–sink specifications to submit to an analysis. | [SLiCE](#d2), [RepoHyper](#l1), [CodexGraph](#l2), [RepoGraph](#l3), [IRIS](#l4). | Resolving issues or completing code does not measure the completeness of the flows. A plausible explanation does not certify a path. |
| **5. Which bugs emerge by following the flow?** | The path lets productions, consumptions and conditions be related; a property decides whether the behaviour is wrong. | [CLOTHO](#d3), [BolaRay](#c6), [IRIS](#l4), [FreeRTOS analysis](#e3), [SecVerilog](#h1). | Granularity, unit, derived state and business meaning are not specified automatically by the dependency alone. |

### 1.2 How to use the document

For a quick orientation, read the six recommended paths in [section 5](#reading-paths). To design an analysis system,
put the [matrix of joins](#indirect-links) beside the [proposed representation](#proposed-representation). To evaluate
a thesis or a prototype, start from the [evaluation protocol](#proposed-evaluation), then choose the artifacts
compatible with the property and the granularity wanted.

Every reference of the form **C7** or **U5** leads to a row of the matrix. The rows give authors, year, venue,
bibliographic link, technique, platform, representation, evaluation, numbers and limits. The reference **sources**
links to the versions consulted and to the relevant sections or tables. The availability of the artifacts is treated
separately: checking a page is not running and reproducing the experiment.

<a id="method"></a>

## 2. Method, selection criteria and quality of the evidence

### 2.1 Perimeter of the selection

The search was organised by six families: data; functionality; technical communications; control and state; interface
and operation; hardware and embedded. The terms of the six families were combined with names of techniques, platforms
and representations. The selection favours works from 2015, peer-reviewed or preprints with an evaluation, and four
antecedents useful to understand slicing, CPG, taint and UI traceability.

Experimental contributions of different nature were included: controlled benchmarks, real corpora, studies with
developers, comparisons between tools, formal verifications accompanied by application cases, and vulnerability
analyses. The results were retrieved from full text, authors' sources, official proceedings, publisher pages or arXiv.
No blog or product documentation was used as proof of scientific effectiveness. Repositories are reported for
reusability, not as substitutes for the evaluation of the papers.

**Methodological limit of the review:** there is no preregistered protocol, no exhaustive census of the results per
database and no PRISMA-style exclusion diagram. The corpus does not allow an estimate of the share of literature
covered, a universal ranking of the tools or a meta-analysis of heterogeneous metrics. Opening the sources serves to
make the claims about the included works checkable.

### 2.2 Direct relevance, enabling contributions and weak cases

Relevance does not always coincide with the title. One work can reconstruct a sequence directly; another can recover
the join needed to build it; a third can only help to locate the code. The matrix keeps these differences.

| Level of relevance | Examples in the corpus | How to use the evidence |
|---|---|---|
| Recovery of relations or sequences close to the flow asked for | [WTG](#u1), [WebSlice](#c3), [Micans](#c7), [RTL Paths](#h4). | Examine the semantics of the edges, order, conditions and limits of feasibility. |
| Infrastructure for dependencies, policies or provenance | [SDG](#f1), [CPG](#f2), [Vamsa](#d1), [CellIFT](#h2). | Identify what must be added to obtain the path and the property wanted. |
| Localisation, context and organisation of the work | [Feature location from screencasts](#u7), [SmartCommit](#r2), [RepoGraph](#l3). | Evaluate the advantage for the human or agent task without renaming it accuracy of the flows. |
| Limited demonstration, but relevant to a join that is little covered | [AUTOSAR](#e1). | Consider the mechanism illustrated; the small demonstration does not support an estimate of industrial effectiveness. |

The AUTOSAR case is kept because it explicitly connects model, ports, runnables and RTE, but it has a very small
illustrative evaluation. It must not have the same evidential weight as a study with independent ground truth and more
systems. Studies on industrial systems can also have limits of reproducibility when models, data or configurations are
not public. [E1](#e1), [E2](#e2), [R1](#r1)

### 2.3 Bibliographic versions and availability of the links

The titles link to verified DOIs or arXiv entries. For **SUPOR, FlowCog and CellIFT** no DOI or arXiv entry was found
in the primary sources consulted: the link leads to the official USENIX proceedings. This exception is declared; no
identifier is reconstructed by analogy. The presence of an arXiv entry does not imply that the work is still only a
preprint: the editorial status appears separately in the table. [U5](#u5), [U6](#u6), [H2](#h2)

The following distinctions are kept:

- **RepoHyper:** venue FORGE 2025 verified; numbers taken from the arXiv v4 version consulted. [L1](#l1)
- **CodexGraph:** schema and results of the NAACL 2025 version. The report does not attribute to it call edges that
  are indicated as future development. [L2](#l2)
- **Isadora:** extended journal version, bibliographic year 2023 and online publication in 2022; the previous version
  is not counted as an independent work. [H3](#h3)
- **Code2DFD and the EMSE comparison:** they share microSecEnD; they are not two validations on independent corpora.
  [C5](#c5), [C8](#c8)
- **StoryDroid and StoryDistiller:** they belong to one line of evolution; differences of corpus and protocol must be
  checked before comparing their numbers. [U2](#u2), [U3](#u3)
- **SLiCE, SWE-PRBench and RTL Paths:** the preprint status and any uncertainty about the final publication stay
  explicit. [D2](#d2), [L6](#l6), [H4](#h4)

For FlowCog there is a discrepancy between the official BibTeX and the list on the title page/web page: here the six
authors on which PDF and page agree are used. For Vamsa the DOI confirmed by the publisher's metadata is used, avoiding
the placeholder present in the author copy. These clarifications concern bibliographic traceability, not the quality of
the method. [U6](#u6), [D1](#d1)

### 2.4 Rules for reading the results

**Measured results:** the evaluation and results columns report the authors' experiments. A count or a percentage
computed here is identified as derived. **Declared limits:** they summarise limitations, threats and restrictions
documented in the work; when a systematic discussion is missing, this is flagged. **Interpretation:** it contains our
cautions and deductions, without presenting them as experimental conclusions of the authors.

The abbreviations **NR** and **NV** have different meanings. NR means that the measure is not reported in the work
consulted; NV means that it could not be verified in the search. «Not applicable» indicates instead that the metric
does not correspond to the type of contribution, such as an empirical precision asked of a foundational algorithm
presented mostly formally.

A result must be read together with five pieces of information: **unit evaluated, denominator, criterion of truth,
selection of the cases and cost**. The precision of UI fields does not measure that of the paths; the recall on
eligible known vulnerabilities does not measure all the bugs of an application; success on the cases that terminated
does not describe the inputs excluded for timeout. The cards highlight these points where they affect the
interpretation. [U5](#u5), [C6](#c6), [U6](#u6)

<a id="taxonomy"></a>

## 3. Taxonomy of flows and representations

### 3.1 The six types asked for

The following classification is **our own organisation of the problem**. The categories overlap: a user action can
trigger a technical flow, change a datum and cause a state transition. Belonging to a category does not imply that a
paper covers all these passages.

| Type | Characteristic question | Objects to distinguish | Useful form of the answer |
|---|---|---|---|
| **Data** | Where does this value come from, who changes it and who interprets it? | Value, field, transformation, table/column/row, aggregation, version. | Provenance graph with transformations and conditions; writer–reader path when identifiable. |
| **Functional** | Which steps realise the functionality? | Feature, activity, rules, observable effects, alternatives. | Slice relative to the effect, sequence or process model, with joins to the code. |
| **Technical** | How do requests, calls, messages and events travel? | Entry point, handler, endpoint, channel, payload, response. | Communication graph and conditioned sequences; correlation between request and effect. |
| **Logical and control** | Which operations are enabled, in which order and in which states? | Guards, state, callbacks, synchronisation, exceptions, retries. | CFG/ICFG, state machine, partial order or schedule with constraints. |
| **Operational and UX** | What does the user see and do, and how does the system change? | Widget, screen, binding, event, session, outcome. | Graph of windows/scenes and links to the code; observed journey if usage data exist. |
| **Hardware and embedded** | Which signal or sample reaches which operation or actuator? | Ports, registers, buses, MMIO, ISRs, tasks, runnables, clocks and samples. | Signal dependencies, IFT properties and temporally qualified paths. |

### 3.2 Families of representations present in the works

| Representation | Relations it makes explicit | Question it helps to answer | Caution |
|---|---|---|---|
| **AST** | Syntactic structure of expressions and declarations. | Where is a construct written? | Syntactic structure alone gives no order, alias or dynamic dependency. It is an ingredient of the integrated graphs. [F2](#f2) |
| **CFG / ICFG** | Possible transfers of control, also between procedures. | Which instructions can follow other instructions? | Implicit calls, callbacks and frameworks must be modelled. [F4](#f4), [C4](#c4) |
| **PDG / SDG** | Data and control dependencies; the SDG adds interprocedural joins. | What can influence a criterion, or be influenced by it? | The slice is not a single execution; call and return must respect the context. [F1](#f1) |
| **CPG** | Integration of AST, control and dependencies for queries. | Which patterns cross several views of the program? | The relations actually supported depend on the implementation and the version. [F2](#f2), [L5](#l5) |
| **Call graph and points-to** | Possible invocations and reachable abstract objects. | Which implementation and which object take part in the transfer? | Resolving frameworks and communications requires additional models. [C4](#c4), [C7](#c7) |
| **Architectural DFD** | Services, databases, external systems and connections. | What is the recovered communication structure? | A connection is not lineage of the payload nor a feasible sequence. [C5](#c5), [C8](#c8) |
| **WIR and structured lineage** | Operations, roles of the data and provenance of columns/fields. | Which sources and transformations produce a feature or a field? | Schema granularity does not prove identity of record, time window or business meaning. [D1](#d1), [D2](#d2) |
| **WTG / ATG / SceneTG** | Windows, activities or scenes and transitions associated with events. | Which navigations can be recovered or explored? | The granularity of the nodes changes; a GUI graph is not the journey of people. [U1](#u1), [U3](#u3), [U4](#u4) |
| **Recovered BPMN** | Activities, gateways, sequences and data objects derived from the program. | Which process does the structure of the code suggest? | Recovering the tasks does not certify all the orders and rules of the process. [U8](#u8) |
| **Transactional graphs and sync-CFG** | Reads/writes, visibility, synchronisation and interleaving. | Which concurrent order can violate a property? | Bounds, memory model and interrupt semantics delimit the conclusion. [D3](#d3), [E3](#e3) |
| **Repository graphs for LLMs** | Symbols, membership, references and other selected relations. | Which context to retrieve for a task? | Do not assume edges absent from the schema, nor deduce completeness from the success of the task. [L1](#l1), [L2](#l2), [L3](#l3) |
| **IFT, properties and RTL paths** | Influences on signals, flow conditions and successions derived from traces. | Which sources can influence signals or outputs? | Coverage of the testbench and the HW/SW join remain to be specified. [H2](#h2), [H3](#h3), [H4](#h4) |

### 3.3 Lineage, taint, causality and semantic correctness

In the vocabulary of this report, **lineage/provenance** concerns the origin and the transformations of a result,
while **taint** concerns the propagation of marked information towards uses or destinations of interest. An analysis
can deliberately abstract the values and keep only the possibility of influence. Security labels and policies then
restrict which influences are allowed. These distinctions help to read Vamsa, FlowDroid and SecVerilog without
attributing the same goal to them. [D1](#d1), [F4](#f4), [H1](#h1)

**Methodological deduction:** knowing that a datum depends on another is not enough to establish that the computation
has the meaning wanted. If the requirement concerns a monthly total, a property on the window and on the aggregated
population is needed; if it concerns authorisation, a relation between identity, object and operation is needed. A
correct path can therefore carry a semantically wrong value. [Section 8](#bug-writer-reader) develops this distinction
with examples that are declared synthetic.

Causality in turn requires caution. The temporal closeness of observed events does not automatically identify a
producer–consumer relation. We propose to record correlations, identity of the data and order constraints too when
available, leaving explicit the relations that are still candidates. This indication is a methodological choice of the
report, not a property guaranteed by every tool surveyed.

<a id="matrix"></a>

## 4. Bibliographic matrix: all 38 works

The tables are divided by topic to make them easier to read. Every work appears **only once**; the later
recommendations refer back to the same card. The columns merge some fields to keep one row per paper, keeping all the
elements required.

**Conventions:** P = precision; R = recall; TP/FP/FN = true positives/false positives/false negatives; GT = ground
truth; LOC/KLOC = lines/thousands of lines of code. The numbers are not normalised across studies. The cautions in the
last column are **our interpretation**; the results before them describe the papers. The «sources» link lets the
version and the location of the datum be checked.

### 4.1 Data, provenance and transactions

| ID, title and verified link | Authors; year; venue and status | Flow; technique; languages and platforms | Representation of the flow | Evaluation and benchmark | Main measured results | Declared limits / documented restrictions | Our interpretation and cautions |
|---|---|---|---|---|---|---|---|
| <a id="d1"></a>**D1** — [Vamsa: Automated Provenance Tracking in Data Science Scripts](https://doi.org/10.1145/3394486.3403205). [Sources](#src-d1). | Mohammad Hossein Namaki; Avrilia Floratou; Fotis Psallidas; Subru Krishnan; Ashvin Agrawal; Yinghui Wu; Yiwen Zhu; Markus Weimer.<br>**2020**. KDD 2020.<br>**Status:** Peer-reviewed. | **Flow:** Data; functional (ML pipelines)<br>**Technique:** Static; AST, dependency flows, knowledge base of APIs<br>**Platforms:** Python 3; pandas and ML libraries (scikit-learn, XGBoost, LightGBM, etc.). | Workflow Intermediate Representation (WIR): variables and operations, semantic annotations of model/dataset/feature/label; provenance of included/excluded columns. | 26,000 scripts (24,800 NTBK, 1,200 Kaggle) for coverage/performance; 150+150 manually annotated scripts, selected among those for which Vamsa produces output, for accuracy. | Feature inclusion: Kaggle precision 91.37%, recall 92.89%; NTBK 90.54% / 94.08%. Coverage of non-empty provenance: 80.85% Kaggle, 74.48% NTBK. Tab.2–3. | KB built by hand; unsupported APIs/constructs and column selection based on values; merge and train-test split errors. Provenance of the partitions and use of runtime indicated as future work. | The high P/R do not refer to all 26,000 scripts. Column granularity, not a demonstration of the correct aggregation granularity of an arbitrary application. |
| <a id="d2"></a>**D2** — [Schema Lineage Extraction at Scale: Multilingual Pipelines, Composite Evaluation, and Language-Model Benchmarks](https://arxiv.org/abs/2508.07179). [Sources](#src-d2). | Jiaqi Yin; Yi-Wei Chen; Meng-Lung Lee; Xiya Liu.<br>**2025**. arXiv:2508.07179v1.<br>**Status:** Preprint with evaluation; peer review not verified. | **Flow:** Data; transformations and aggregations<br>**Technique:** LLM; structured extraction with prompting<br>**Platforms:** SQL, Python/PySpark, C#/Scope; Microsoft enterprise pipelines. | Lineage per field/schema: source columns and tables, transformation logic, aggregations; structured records compared with SLiCE. | 50 industrial scripts, 1,700 annotated lineages, 12 models, 7 prompting strategies, 6 randomised trials. | Mean SLiCE of GPT-4.1: 0.418±0.005 base, 0.673±0.008 one-shot, 0.767±0.007 with 1 human reasoning trace. Qwen2.5-Coder32B: 0.355→0.623→0.734. Tab.2. | The paper shows a drop with greater complexity and non-uniform CoT benefits on the smaller models; it uses experts' traces. No section dedicated to general limits. | SLiCE is a composite structural/textual score, averaged first per schema and then per script; it is not a percentage of correct lineages nor a proof of executable equivalence. The data-flow matching of CodeBLEU is excluded. Public release of the 50 scripts not verified. |
| <a id="d3"></a>**D3** — [CLOTHO: Directed Test Generation for Weakly Consistent Database Systems](https://arxiv.org/abs/1908.05655). [Sources](#src-d3). | Kia Rahmani; Kartik Nagar; Benjamin Delaware; Suresh Jagannathan.<br>**2019**. OOPSLA / PACMPL 2019.<br>**Status:** Peer-reviewed; preprint verified. | **Flow:** Data; logical/control; writer-reader through a distributed DB<br>**Technique:** Hybrid: static analysis + constraints/model checking + test replay<br>**Platforms:** Java/JDBC + SQL; evaluation on Cassandra. | Abstract representation of transactions; WR/RW/WW dependency graph and order; visibility/consistency constraints; concrete schedules and inputs. | 7 OLTP-Bench programs: SEATS, TATP, TPC-C, SmallBank, Voter, Twitter, Wikipedia; comparison with random tests based on Jepsen. | Table 2: 119 anomalies in total, 98 of them reproduced automatically and 21 with manual intervention (our sums of the published counts). It searches for executions that violate 12 TPC-C requirements; the authors identify 7 additional requirements by examining the anomalies. | Search limited by bounds; SQL not wholly supported: 11 queries with JOIN out of 131 rewritten by hand. Replay sometimes requires adjustments to the loop bounds and to the order of the rows; not all anomalies are functional bugs. | The 7 additional requirements are identified by the authors, not synthesised automatically. 98/119 measures the automatic reproduction of the anomalies already detected within the limits of the search; it does not measure recall. |

### 4.2 Links between components, frameworks and architectures

| ID, title and verified link | Authors; year; venue and status | Flow; technique; languages and platforms | Representation of the flow | Evaluation and benchmark | Main measured results | Declared limits / documented restrictions | Our interpretation and cautions |
|---|---|---|---|---|---|---|---|
| <a id="c1"></a>**C1** — [IccTA: Detecting Inter-Component Privacy Leaks in Android Apps](https://doi.org/10.1109/ICSE.2015.48). [Sources](#src-c1). | Li Li; Alexandre Bartel; Tegawendé F. Bissyandé; Jacques Klein; Yves Le Traon; Steven Arzt; Siegfried Rasthofer; Eric Bodden; Damien Octeau; Patrick McDaniel.<br>**2015**. ICSE 2015, pp. 280–291.<br>**Status:** Peer-reviewed. | **Flow:** Control and data through Android inter-component communication (ICC); source-to-sink privacy leaks.<br>**Technique:** Static: Intent/URI resolution with IC3/Epicc; rewriting of the ICC edges into explicit calls; lifecycle/callback modelling and FlowDroid taint analysis.<br>**Platforms:** Android Dalvik/Java, Jimple/Soot IR; AndroidManifest and receiver registrations. | CFG/ICFG connected across components; dummyMain for lifecycle and callbacks; access paths and data propagation paths. | 31 micro-apps: 22 added to DroidBench and 9 ICC-Bench. Real corpora: 15,000 Google Play apps and 1,260 MalGenome. | Microbenchmark: IccTA 28 TP, 1 FP, 1 FN, precision and recall 96.6%; Amandroid 15 TP, 4 FP, 14 FN, precision 78.9% and recall 51.7%. In the corpora: 2,395 reports in 337 Google Play apps and 534 in 108 MalGenome apps. | Reflection resolved only with constant strings; native and multithreading incomplete; some ICC APIs and string operations not modelled; inter-app not evaluated; memory/time failures. | The reports in the corpora are not all confirmed vulnerabilities and do not estimate real-world precision. The number of apps for which the analysis completed is not verified. No DB provenance. |
| <a id="c2"></a>**C2** — [Composite Constant Propagation: Application to Android Inter-Component Communication Analysis](https://doi.org/10.1109/ICSE.2015.30). [Sources](#src-c2). | Damien Octeau; Daniel Luchaup; Matthew Dering; Somesh Jha; Patrick McDaniel.<br>**2015**. ICSE 2015, pp. 77–88.<br>**Status:** Peer-reviewed. | **Flow:** Android sender–receiver communication edges; indirect resolution that enables later data analyses.<br>**Technique:** Static: multi-valued composite constant propagation, flow/context-sensitive; COAL specifications and reduction to an IDE problem; Intent/filter/URI matching.<br>**Platforms:** Java/Android, bytecode and Soot; metadata of Intents, filters and URIs. | Correlated abstract values of composite objects and set of candidate ICC edges. | 500 apps sampled at random from 453,525 Google Play apps; 460 analyses completed, 40 timeout/OOM. Baseline Epicc. | Of 5,306 Intent/filter values, IC3 reconstructs 4,575 precisely against 3,660 for Epicc; of 522 URIs, 374 against 176. Candidate edges: 26,872 against 120,817, reported reduction of 78%. Total time 64,571 s on the 460 completed apps, about 140 s/app. | Native/reflection not covered; limited set of string operations; comparison with dynamic traces and ablation of the correlation deferred. | The 78% measures the reduction of the candidates, not precision or recall with respect to all runtime edges. IC3 is not by itself an end-to-end taint analysis. Do not mix these results with the TSE 2016 extension. |
| <a id="c3"></a>**C3** — [Cross-Language Program Slicing for Dynamic Web Applications](https://doi.org/10.1145/2786805.2786872). [Sources](#src-c3). | Hung Viet Nguyen; Christian Kästner; Tien N. Nguyen.<br>**2015**. ESEC/FSE 2015, pp. 369–380.<br>**Status:** Peer-reviewed. | **Flow:** Cross-language, cross-file and cross-page control and data dependencies; slicing of web applications.<br>**Technique:** Static: PHP symbolic execution, string origins, variability-aware parsing and VarDOM; GET/POST linking through URLs and form names; SQL SELECT towards fetch-array accesses.<br>**Platforms:** PHP, SQL, HTML and JavaScript; Eclipse prototype with TypeChef and JavaBDD. | Dependency graph between program entities, generated content and SQL columns read; slices obtained by reachability. | 5 SourceForge apps: AddressBook, SchoolMate, TimeClock, UPB and WebChess, from 8,183 to 104,640 LOC. 100 SchoolMate tests, including 20 inter-page; Quercus oracle for PHP and manual oracle for cross-language. | 40,670 slices: 4,105 cross-language, 15,317 cross-file, 5,101 cross-string and 2,303 cross-page; 9,367 cross-language edges out of 76,961 in total. 98/100 tests passed; 2 fail for infeasible inter-page edges. Time 4.6–37.6 s/app. No comparable baseline available. | SQL→PHP implemented; PHP→SQL INSERT/UPDATE and intra-SQL dependencies are future work. No AJAX, document.write or eval; loops limited to two iterations, recursion skipped; possible infeasible paths. | The number of slices measures neither bug recall nor developer productivity. It does not reconstruct a complete DB read/write cycle or the identity of the row/version between writer and reader. |
| <a id="c4"></a>**C4** — [Jasmine: A Static Analysis Framework for Spring Core Technologies](https://doi.org/10.1145/3551349.3556910). [Sources](#src-c4). | Miao Chen; Tengfei Tu; Hua Zhang; Qiaoyan Wen; Weihang Wang.<br>**2022**. ASE 2022.<br>**Status:** Peer-reviewed. | **Flow:** Control and data through dependency injection, proxy/AOP and Spring entry points.<br>**Technique:** Static: simulation of the creation and injection of singleton/prototype beans and of the aspects; IR transformation for Soot, Doop and FlowDroid.<br>**Platforms:** Java/Spring, Soot IR, annotations, XML and matching rules. | Call graph and IR with the framework's calls made explicit; access paths for downstream taint analysis. | 18 real projects represented by 21 modules; microbenchmark in 8 categories, overall number of cases not verified. Comparisons with JackEE, CHA and SPARK. | pybbs example: Jasmine+JackEE produces 2,896 edges against 1,168 for JackEE, and 715 reachable methods against 438. FlowDroid+Jasmine: 44 candidate sensitive paths in 9 projects; 12 confirmed dynamically in 3 projects, 32 excluded for control flow. Confirmed per module: mall-admin 3, mall-portal 3, Halo 4, favorites-web 2; CHA/SPARK report zero leaks on these modules. | No complete oracle to measure precision/recall of the real call graph; beans of the same class with different IDs confused; AOP on interfaces not supported; spurious aliases and path feasibility. | More edges produced do not by themselves demonstrate greater accuracy. The 44 candidates are not 44 vulnerabilities; 12/44 is not the general precision of Jasmine. No complete inter-service link. |
| <a id="c5"></a>**C5** — [Automatic Extraction of Security-Rich Dataflow Diagrams for Microservice Applications written in Java](https://doi.org/10.1016/j.jss.2023.111722). [Sources](#src-c5). | Simon Schneider; Riccardo Scandariato.<br>**2023**. Journal of Systems and Software 202, article 111722.<br>**Status:** Peer-reviewed. | **Flow:** Connections between microservices, DBs, external systems and brokers; architectural security properties.<br>**Technique:** Static: parsing of code/configurations, iterative search for keywords and identifiers, technology-specific extractors.<br>**Platforms:** Java/Spring; Docker Compose, Dockerfile and configurations/environment variables; REST, Feign, JDBC, Kafka and RabbitMQ. | DFD with service/DB/external nodes, direct connections, security tags and file/line references. Kafka/RabbitMQ modelled as producer–consumer connections. | 17 microSecEnD apps: 7 for development and 10 for validation; manual DFDs submitted to a check. Times measured with 5 runs/app. | On the 10 validation apps, all elements: 836 TP, 63 FP, 151 FN, precision 93% and recall 85% reported. Information flows only: 152 TP, 7 FP, 29 FN, derived precision 95.60% and recall 83.98%. Mean time 4 s, maximum 22 s, clone excluded. | Small/medium convenience sample; specific and incomplete technology coverage; manual ground truth; ambiguous DB names. Comparisons with baselines not always on the same set of apps. | The Kafka/DB edge is not tracking of the payload, column/row lineage or end-to-end feasibility. The metrics on all elements include more than the connections alone. |
| <a id="c6"></a>**C6** — [Detecting Broken Object-Level Authorization Vulnerabilities in Database-Backed Applications](https://doi.org/10.1145/3658644.3690227). [Sources](#src-c6). | Yongheng Huang; Chenghang Shi; Jie Lu; Haofeng Li; Haining Meng; Lian Li.<br>**2024**. ACM CCS 2024.<br>**Status:** Peer-reviewed. | **Flow:** Application–database data and authorisation relations; broken object-level authorization (BOLA) bugs.<br>**Technique:** Static: context-sensitive TChecker, SQL reconstruction/JSQLParser, variable–column binding, alias/dominance and implicit FKs; inference of ownership/membership/hierarchy/status and verification of WHERE/dominating checks.<br>**Platforms:** PHP and SQL, CREATE schema; APIs of the database abstraction layers specified by hand. | Relations between tables/columns and authorisation models connected to the control and to the flows of the program; not provenance of row versions. | Study of 101 BOLAs; evaluation on 25 PHP apps. Set of eligible known vulnerabilities: 15, after excluding 16 SELECT cases from the 31 PHP cases. | 247 alerts: 193 TP and 54 FP, derived precision 78.14%. The 193 include 15 known and 178 new; 155 new ones confirmed or fixed by the maintainers, 52 CVEs at publication. Recall on the eligible known ones: 15/15. For missing ownership checks: BolaRay 104 TP against 25 for the reimplemented comparator Mace. Maximum time 427.5 s. | Heuristics not sound/complete; PHP; unparseable SQL discarded; SELECT not a sensitive sink; checks on the wrong variable not covered; manual DALs (~13 lines/API). | The “false positive rate” 21.86% is 54/247 alerts, not FP/(FP+TN). The 100% recall does not concern all possible vulnerabilities. Mace has a smaller scope: avoid 193 vs 25 without qualification. It is not a universal verification of the business logic. |
| <a id="c7"></a>**C7** — [Bridge the Islands: Pointer Analysis for Microservice Systems](https://doi.org/10.1145/3728896). [Sources](#src-c7). | Teng Zhang; Yufei Liang; Ganlin Li; Tian Tan; Chang Xu; Yue Li.<br>**2025**. Proceedings of the ACM on Software Engineering 2, ISSTA, article ISSTA023, 23 pages.<br>**Status:** Peer-reviewed. | **Flow:** Control and data between microservices, RPC and message queues; DI and web entry points; cross-service taint.<br>**Technique:** Static: on-the-fly loop between DI/web entry point modelling, points-to kernel and RPC/messaging resolution; HTTP/path and exchange/routing-key/queue matching; transfer of arguments, payloads and returns.<br>**Platforms:** Java/Spring; OpenFeign, Apache Dubbo, RabbitMQ and RocketMQ. | Call graph, points-to sets and communication relations connected to the flows of the values; context-insensitive and context-sensitive versions. | 10 real containerised apps, mean 49.8k application LOC; drivers >4k LOC. Simulated/injected taint: 1,733 sources, 408 sinks and 335 true flows. Call graph oracle from dynamic traces. | RPC macro R 94.9%, P 99.8%; totals 744 TP, 1 FP out of 778 GT (derived micro R 95.63%). Context-sensitive messaging: 49 TP, 2 FP out of 55 GT; macro P/R 70.8%. Taint: CS 335 TP/524 reports, CI 335/1,601; both recover all 335 simulated GT. | Spring AOP/lifecycle and reflection incomplete; side-effect models omit internal calls; dynamic traces not exhaustive; limited sample/frameworks. | 335 simulated flows are not real vulnerabilities discovered. Do not confuse macro and micro means. Kafka, polyglot and DB writer–reader identity not evaluated; no general verification of business invariants. |
| <a id="c8"></a>**C8** — [Comparison of static analysis architecture recovery tools for microservice applications](https://doi.org/10.1007/s10664-025-10686-2). [Sources](#src-c8). | Simon Schneider; Alexander Bakhtin; Xiaozhou Li; Jacopo Soldani; Antonio Brogi; Tomas Cerny; Riccardo Scandariato; Davide Taibi.<br>**2025**. Empirical Software Engineering 30, article 128.<br>**Status:** Peer-reviewed. | **Flow:** Communication architecture: components, connections and REST endpoints.<br>**Technique:** Experimental comparison of static tools and of their combinations; 13 identified and 9 executed. It introduces no new analysis algorithm.<br>**Platforms:** Java/Spring applications, sources and deployment configurations. | Architectural graphs/DFDs: components, connections and endpoints; aggregation of outputs with AND/OR operators. | 17 apps of the microSecEnD dataset already used by Code2DFD; 727 ground-truth characteristics. 63 endpoints added through manual annotations that were rechecked. | Published overall F1: 0.86 for Code2DFD, 0.91 for the best combination of Code2DFD, MicroDepGraph, RAD and RAD-source. These values agree across abstract, results and arXiv entry. Overall TP/FP/FN not verified. | Small/medium homogeneous Java/Spring apps; manual ground truth; execution problems and non-comparable characteristics; for the hybrid tools only the static part examined. | It is not an independent replication on a second corpus: same dataset as Code2DFD and partly overlapping authors. Some narrative numbers for single characteristics are inconsistent and are omitted here. Architectural F1 does not demonstrate end-to-end semantic correctness. |

### 4.3 Interfaces, navigation and recovery of functionalities

| ID, title and verified link | Authors; year; venue and status | Flow; technique; languages and platforms | Representation of the flow | Evaluation and benchmark | Main measured results | Declared limits / documented restrictions | Our interpretation and cautions |
|---|---|---|---|---|---|---|---|
| <a id="u1"></a>**U1** — [Static Window Transition Graphs for Android](https://doi.org/10.1109/ASE.2015.76). [Sources](#src-u1). | Shengqian Yang; Hailong Zhang; Haowei Wu; Yan Wang; Dacong Yan; Atanas Rountev.<br>**2015**. ASE 2015, pp. 658–668.<br>**Status:** Peer-reviewed. | **Flow:** Operational/UX; logical and control: windows, callbacks and navigation.<br>**Technique:** Static; GUI analysis and semantics of the window stack.<br>**Platforms:** Java; Android. | Window Transition Graph (WTG): nodes for the windows; edges annotated with events, widgets, callbacks and push/pop operations. The paths represent ordered sequences of interaction. | 20 open source apps; manual check of the edges on six apps chosen because smaller; 1,581 tests generated and run. Comparison of the path enumeration with and without the stack check. | Six checked apps: 31/525 infeasible edges, about 6% (sum of Tab. III). BarcodeScanner: 88/516 feasible tests. In ten apps, the stack check reduces by at least 26% the paths of three events with respect to the visit without that check. | The 2015 version does not model threads, interactions between apps, asynchronous transitions, custom widgets, implicit intents and launch modes; about 13% of the nodes have no incoming edges. | The precision of the edges does not guarantee the feasibility of their concatenations. The work connects gestures, callbacks and navigation, but does not demonstrate the effects on the database or the backend. The 2018 extension must not be counted as an independent replication. |
| <a id="u2"></a>**U2** — [StoryDroid: Automated Generation of Storyboard for Android Apps](https://doi.org/10.1109/ICSE.2019.00070). [Sources](#src-u2). | Sen Chen; Lingling Fan; Chunyang Chen; Ting Su; Wenhe Li; Yang Liu; Lihua Xu.<br>**2019**. ICSE 2019, pp. 596–607.<br>**Status:** Peer-reviewed. | **Flow:** Operational/UX; screen–code traceability.<br>**Technique:** Hybrid: static recovery of transitions and code; rendering/execution of the activities.<br>**Platforms:** Java and XML; Android APK. | Navigable storyboard with screens and Activity Transition Graph (ATG); links to the layouts, to the code of the activities and to the method hierarchies. | 10 constructed apps; 100 real ones (50 open source, 50 closed source); comparison with STOAT, 30 min/app. Separate study with 8 people and 4 apps. | Activities covered: 87% open source and 74% closed source, with respect to the manifest; less than 3 min/app on average. All the transitions in the 10 constructed benchmarks. User study: exploration 2.5 against 5.2 min; coverage 86.5% against 40.8% without the tool. | Incomplete decompilation and call graph, dynamic loading; problematic rendering with onDraw and custom components. | The user study and the corpus of the 100 apps have distinct denominators. The screen–code link does not demonstrate the chain up to remote services and persistence. |
| <a id="u3"></a>**U3** — [Automatically Distilling Storyboard With Rich Features for Android Apps](https://doi.org/10.1109/TSE.2022.3159548). [Sources](#src-u3). | Sen Chen; Lingling Fan; Chunyang Chen; Yang Liu.<br>**2023**. IEEE Transactions on Software Engineering 49(2), pp. 667–683.<br>**Status:** Peer-reviewed; arXiv preprint of 2022. | **Flow:** Operational/UX; functional: storyboard, transitions and activation data.<br>**Technique:** Hybrid: static analysis, recovery of the inputs and dynamic rendering.<br>**Platforms:** Java and XML; Android APK. | Enriched storyboard and ATG; screens connected to components, layouts, logic and calls inside the activities, with information on the data needed for activation. | 150 apps: 75 from F-Droid and 75 from Google Play; timeout of 30 minutes. Comparisons with IC3, Gator, StoryDroid and STOAT. | Mean transitions/app: 23.30 against IC3 7.78 and Gator 9.96. Launch ratio (activities rendered/considered): 82.37% open source, 80.14% closed source; StoryDroid 55% on the open source subset. Image similarity based on MAE/MSE: 96.5%/91.6%. | Authentication; required data in SharedPreferences, SQLite or server not provided; incomplete decompilation and call graph; incomplete representations of fragments. | Transition counts and visual similarity do not measure correctness of the paths. It does not recover all the persistent states needed; same line of evolution as StoryDroid. |
| <a id="u4"></a>**U4** — [Scene-Driven Exploration and GUI Modeling for Android Apps](https://arxiv.org/abs/2308.10228). [Sources](#src-u4). | Xiangyu Zhang; Lingling Fan; Sen Chen; Yucheng Su; Boyuan Li.<br>**2023**. ASE 2023, Research Papers.<br>**Status:** Peer-reviewed; arXiv 2308.10228 verified. | **Flow:** Operational/UX; logical: navigation at scene granularity.<br>**Technique:** Hybrid; dynamic exploration assisted by static analysis.<br>**Platforms:** Native Android; analysis of APKs and UI hierarchies. | Scene Transition Graph (SceneTG), with scenes and transitions for activities, fragments, dialogs, menus and other states of the interface. | Ten synthetic apps with reference scenes, transitions and paths; 100 real apps, 50 open source and 50 closed source. Comparisons with GoalExplorer, ICCBot, StoryDistiller and Gator. | In the ten synthetic benchmarks it recovers all the scenes and transitions reported, with verified paths. In the real corpus, mean transitions per app: SceneDroid 30.25; GoalExplorer 0.81; ICCBot 13.52; StoryDistiller 12.03; Gator 18.68. Mean scenes per app, in the same order: 22.93; 1.63; 9.53; 13.83; 9.95. | Login and other launch failures, unsupported interactions and limited support for non-native apps. | Higher counts do not prove recall on the 100 real apps. The aggregate +168.74% of the abstract does not hold for every baseline; granularity and versions matter. arXiv is used because the candidate DOI was not verified. |
| <a id="u5"></a>**U5** — [SUPOR: Precise and Scalable Sensitive User Input Detection for Android Apps](https://www.usenix.org/conference/usenixsecurity15/technical-sessions/presentation/huang). [Sources](#src-u5). | Jianjun Huang; Zhichun Li; Xusheng Xiao; Zhenyu Wu; Kangjie Lu; Xiangyu Zhang; Guofei Jiang.<br>**2015**. 24th USENIX Security Symposium, pp. 977–992.<br>**Status:** Peer-reviewed; DOI/arXiv not found in the primary sources consulted. | **Flow:** Data; operational/UX: input field → variable → sink.<br>**Technique:** Static; geometry/texts of the layout, widget IDs, backward slicing and taint.<br>**Platforms:** Java and XML; Android APK. | Associations between UI fields and code variables; propagation paths of the data towards network, SMS, logs and content providers. | 16,000 apps; field classification checked on 40. Flow verification: 104 reported apps among the first 6,000 analysed, distinct from the 355 reported overall. | Fields: P = 145/149 = 97.3%; R = 145/(145+4) = 97.3%. 355 apps reported. Among the 104 checked, 9 contain at least one false flow: 8.7%. | Dependence on UIs defined statically in the layouts, lexical and spatial-association ambiguity, limits of the taint analysis and timeouts of the analysis. | The 97.3% concerns fields, not complete chains. The 8.7% is 9/104 reported and checked apps, not FP/(FP+TN). Privacy, not general recovery of transactions. DOI/arXiv not found: USENIX proceedings. |
| <a id="u6"></a>**U6** — [FlowCog: Context-aware Semantics Extraction and Analysis of Information Flow Leaks in Android Apps](https://www.usenix.org/conference/usenixsecurity18/presentation/pan). [Sources](#src-u6). | Xiang Pan; Yinzhi Cao; Xuechao Du; Boyuan He; Gan Fang; Yan Chen.<br>**2018**. 27th USENIX Security Symposium, pp. 1669–1685.<br>**Status:** Peer-reviewed; DOI/arXiv not found in the primary sources consulted. | **Flow:** Data and operational/UX: UI context associated with source–sink.<br>**Technique:** Hybrid; dependencies, NLP and classifiers, without LLMs.<br>**Platforms:** Android; APK, app code, layouts, UI texts and images. | Source–sink flows annotated with semantic context coming from the views and the layouts connected through control and data dependencies. | 6,000 initial APKs; FlowDroid terminates on 1,885; 616 apps produce 2,342 flows annotated by three people. Training on 1,100 flows and test on 1,242, with separation per app. The classification metrics refer to the test, not to all 6,000 apps. | Test on 1,242 flows: P 90.1%, R 93.1%, accuracy 90.2%. Positive = UI sufficient to justify the flow. Accuracy of the keyword baseline 73.5%; keyword+simple NLP 80.9%. | Dependence on the flows extracted by FlowDroid, low termination of the analysis and no analysis across components; difficulty of the value analysis and of dynamic data or texts. | The positive class does not indicate malware or an ascertained leak, nor does it prove the user's intention. DOI/arXiv not found. The six authors on which PDF and page agree are used; the USENIX BibTeX adds Rui Shao. |
| <a id="u7"></a>**U7** — [A feature location approach for mapping application features extracted from crowd-based screencasts to source code](https://doi.org/10.1007/s10664-020-09874-z). [Sources](#src-u7). | Parisa Moslehi; Bram Adams; Juergen Rilling.<br>**2020**. Empirical Software Engineering 25, pp. 4873–4926.<br>**Status:** Peer-reviewed. | **Flow:** Functional; localisation of visible or narrated features.<br>**Technique:** OCR, speech-to-text, LDA topic modelling and ranking; dynamic traces as reference.<br>**Platforms:** WordPress/PHP; Firefox/JavaScript and C/C++. | Rankings of files or directories associated with the functionality shown in the video; not an execution graph or a causal sequence. | WordPress: 554 PHP files, 2 scenarios, 10 screencasts; first 10 files evaluated. Firefox: 6 scenarios, 89 screencasts (sum of Tab. 1), 7,433 directories; first 100 evaluated. Xdebug/Gecko oracle; comparisons also with random and guided search. | Median reciprocal rank: WordPress 0.5 (Unique) and 1 (All); Firefox 0.2 at directory granularity. RR = 1/rank of the first relevant element, not a percentage of correct files. | Poor results at file level for Firefox, which motivate the move to directories; the profiler's sampling can omit calls; better accuracy on the frontend than on the backend. | Semantic localisation, not proof of execution or of UI→service→DB order. The WordPress/Firefox metrics have different granularities. |
| <a id="u8"></a>**U8** — [An Approach to Business Process Recovery from Source Code](https://doi.org/10.1109/ITNG.2015.64). [Sources](#src-u8). | Luiz A. Pacini Rabelo; Antonio F. do Prado; Wanderley Lopes de Souza; Luís Ferreira Pires.<br>**2015**. ITNG 2015, pp. 361–366.<br>**Status:** Peer-reviewed. | **Flow:** Functional: recovery of activities and business process.<br>**Technique:** Static; MoDisco → KDM → heuristic rules → BPMN/jBPM.<br>**Platforms:** Java; ProGradWeb case study. | BPMN derived from KDM: calls → tasks and sequences; conditions → gateways; inputs/outputs → data objects. The GUI classes are excluded and the database classes are abstracted as pools with communication flows. | ProGradWeb: 60.9 KLOC, 7 packages, 167 classes. 257 tasks recovered: 204 relevant, 53 not relevant; 24 relevant ones missing. Direct quantitative baseline not verified. | P = 204/257 = 0.79; R = 204/(204+24) = 0.89; F1 = 0.84 (published roundings). Unit: tasks of the single case. | Incomplete recovery of the relevant activities; a systematic section on the threats to validity is missing. The conclusion claims applicability to systems over 100 KLOC, but the documented case has 60.9 KLOC. | The exclusion of the GUI prevents a complete UI→data chain. P/R of the tasks do not measure sequences, conditions or data; the claim over 100 KLOC is not a verified benchmark. |

### 4.4 Decomposition of changes and units of review

| ID, title and verified link | Authors; year; venue and status | Flow; technique; languages and platforms | Representation of the flow | Evaluation and benchmark | Main measured results | Declared limits / documented restrictions | Our interpretation and cautions |
|---|---|---|---|---|---|---|---|
| <a id="r1"></a>**R1** — [Helping Developers Help Themselves: Automatic Decomposition of Code Review Changesets](https://doi.org/10.1109/ICSE.2015.35). [Sources](#src-r1). | Mike Barnett; Christian Bird; João Brunet; Shuvendu K. Lahiri.<br>**2015**. ICSE 2015.<br>**Status:** Peer-reviewed. | **Flow:** Functional; units of review and impact of changes<br>**Technique:** Static (CLUSTERCHANGES)<br>**Platforms:** C#; Roslyn; Bing/Office/Microsoft changesets. | Graph of changed regions connected by def-use and use-use; connected components as review partitions. | 1,000 quantitative changesets; over 100 reviews analysed by hand; interviews with 20 developers of 13 Microsoft projects. | Over 40% of the changesets potentially decomposable; 18/20 developers positive about future use. It does not measure a reduction of bugs or of review time. | Only C#/Microsoft and a small user sample; relations missing from XML/config, integration between languages, callbacks and deletions; it cannot recover every shared intention. | It provides a basis for review by dependencies, but does not demonstrate that every connected component is an independent end-to-end flow. |
| <a id="r2"></a>**R2** — [SmartCommit: A Graph-Based Interactive Assistant for Activity-Oriented Commits](https://doi.org/10.1145/3468264.3468551). [Sources](#src-r2). | Bo Shen; Wei Zhang; Christian Kästner; Haiyan Zhao; Zhao Wei; Guangtai Liang; Zhi Jin.<br>**2021**. ESEC/FSE 2021.<br>**Status:** Peer-reviewed; artifacts available/reusable. | **Flow:** Functional; units of review/commit<br>**Technique:** Static + interactive clustering/partitioning (not LLM)<br>**Platforms:** Java/Git; links also to non-code changes. | Directed, labelled and weighted graph of diff hunks; edges for dependencies, refactoring, similarity, proximity and other relations. | 3,000 synthetic composite commits from 10 Java projects; field study with 83 engineers for 9 months, on 2 industrial projects. | Median Rand Index 71.00–83.50% on the synthetic data; 74.70% and 70.45% on the two industrial projects. Over 60% of the groups accepted without changes; 90% of the commits processed in less than 5 seconds. | Synthetic commits as a proxy for real ones; limited company sample, novelty effect and interview bias. It sometimes requires human adjustments. | Accuracy means clustering agreement of the diff hunks, not precision of the flows nor semantic correctness of the commit. |

### 4.5 LLMs, repository graphs, retrieval and bug detection

| ID, title and verified link | Authors; year; venue and status | Flow; technique; languages and platforms | Representation of the flow | Evaluation and benchmark | Main measured results | Declared limits / documented restrictions | Our interpretation and cautions |
|---|---|---|---|---|---|---|---|
| <a id="l1"></a>**L1** — [RepoHyper: Search-Expand-Refine on Semantic Graphs for Repository-Level Code Completion](https://arxiv.org/abs/2403.06095). [Sources](#src-l1). | Huy N. Phan; Hoang N. Phan; Tien N. Nguyen; Nghi D. Q. Bui.<br>**2025**. FORGE 2025; arXiv preprint since 2024.<br>**Status:** Peer-reviewed; venue verified in the official programme. Results from the open arXiv v4 version. | **Flow:** Technical/structural; repository context<br>**Technique:** Static graph + retrieval, GNN/link prediction, completion LLM<br>**Platforms:** Python; RepoBench. | Repo-level Semantic Graph (RSG) of files, classes and functions; import/call/ownership/inheritance relations; semantic search, expansion by paths and reranking. | RepoBench-R/C/P. Easy and hard retrieval: each with 12,000 XF-F cases and 6,000 XF-R; additional evaluation of cross-file completion. | Hard retrieval XF-F: acc@1 25.81% with RepoHyper + UniXcoder, against 17.70% with UniXcoder; acc@3 49.51% against 39.02%. Same encoder, Table 1. | Path types selected by hand; evaluated only on RepoBench; cost of the CodeLLMs and outputs not always conforming to the intent. | The term semantic graph indicates repository structure and retrieval, not a complete model of events, DB and business semantics; the metric is retrieval. |
| <a id="l2"></a>**L2** — [CodexGraph: Bridging Large Language Models and Code Repositories via Code Graph Databases](https://doi.org/10.18653/v1/2025.naacl-long.7). [Sources](#src-l2). | Xiangyan Liu; Bo Lan; Zhiyuan Hu; Yang Liu; Zhicheng Zhang; Fei Wang; Michael Qizhe Shieh; Wenmeng Zhou.<br>**2025**. NAACL-HLT 2025.<br>**Status:** Peer-reviewed; results from the published version. | **Flow:** Technical/structural; repository understanding<br>**Technique:** Static extraction + LLM agents that formulate Cypher queries<br>**Platforms:** Python; Neo4j. | Graph of MODULE, CLASS, FUNCTION, METHOD, FIELD and GLOBAL_VARIABLE; relations CONTAINS, HAS_METHOD, HAS_FIELD, INHERITS and USES. USES connects functions/methods to globals/fields, not caller and callee. Multi-hop Cypher queries. | CrossCodeEval Lite Python, SWE-bench Lite, EvoCodeBench; GPT-4o, DeepSeek-CoderV2 and Qwen2-72B. | GPT-4o: CrossCodeEval exact match 27.90% against 21.20% for BM25; SWE-bench Lite 22.96% for both CodexGraph and AutoCodeRover. Mean tokens on SWE: 102.25 thousand against 76.01 thousand. Tables 1–2. | Python only; incomplete schema: function-call edges indicated as a future addition; higher token cost, possible query-generation loops; dependence on the capability of the model. | The published graph does not include call edges. The benefits depend on the model: with Qwen2 the SWE rate is 1.95% against 9.34% for AutoCodeRover. It is not an end-to-end behavioural reconstruction. |
| <a id="l3"></a>**L3** — [RepoGraph: Enhancing AI Software Engineering with Repository-level Code Graph](https://arxiv.org/abs/2410.14684). [Sources](#src-l3). | Siru Ouyang; Wenhao Yu; Kaixin Ma; Zilin Xiao; Zhihan Zhang; Mengzhao Jia; Jiawei Han; Hongming Zhang; Dong Yu.<br>**2025**. ICLR 2025.<br>**Status:** Peer-reviewed. | **Flow:** Technical/structural; localisation and impact of changes<br>**Technique:** Static AST/tree-sitter graph + retrieval for LLM agents<br>**Platforms:** Python in the main experiments. | Nodes for definition/reference lines, invoke/contain edges; ego-graph for local and global context. | SWE-bench Lite: 300 issues, 4 frameworks (RAG, Agentless, AutoCodeRover, SWE-agent). Additional CrossCodeEval evaluation. | Issues resolved: Agentless 27.33% → 29.67% (82 → 89 out of 300); SWE-agent 18.33% → 20.33% (55 → 61). Mean Agentless cost: 0.34 → 0.39 dollars per issue. | Main experiments on Python, SWE-bench Lite and proprietary models; costs limit the scale; it filters libraries and details external to the repository. | Absolute increments of 2–2.66 percentage points on the four frameworks; they do not measure correctness or completeness of the flows. The graph is extracted from the code, not generated freely by the model. |
| <a id="l4"></a>**L4** — [IRIS: LLM-Assisted Static Analysis for Detecting Security Vulnerabilities](https://arxiv.org/abs/2405.17238). [Sources](#src-l4). | Ziyang Li; Saikat Dutta; Mayur Naik.<br>**2025**. ICLR 2025.<br>**Status:** Peer-reviewed. | **Flow:** Data; technical; interprocedural vulnerabilities<br>**Technique:** The LLM infers sources/sinks and filters alarms; CodeQL runs the static taint analysis<br>**Platforms:** Java/Maven; CodeQL. | Taint specifications, source→sink paths and repository context. | CWE-Bench-Java: 120 validated CVEs, 4 classes (CWE-22, CWE-78, CWE-79, CWE-94); comparison with CodeQL 2.15.3 and other analysers and LLMs. | GPT-4: 55/120 CVEs detected against 27/120 for CodeQL; recall 45.83% against 22.50%; mean false discovery rate 84.82% against 90.03%; mean F1 0.177 against 0.076. Four previously unknown vulnerabilities. | Many vulnerabilities missed; cost of the model calls; generalisation beyond Java not evaluated. The false discovery rate of the benchmark is an upper bound because unlabelled vulnerabilities can be counted as false alarms. | The reduction of 5.21 points of the false discovery rate does not mean a residual rate of 5%. The result concerns taint vulnerabilities, not arbitrary functional specifications. |
| <a id="l5"></a>**L5** — [LLMxCPG: Context-Aware Vulnerability Detection Through Code Property Graph-Guided Large Language Models](https://arxiv.org/abs/2507.16585). [Sources](#src-l5). | Ahmed Lekssays; Hamza Mouhcine; Khang Tran; Ting Yu; Issa Khalil.<br>**2025**. USENIX Security 2025.<br>**Status:** Peer-reviewed. | **Flow:** Data; control; multi-function vulnerabilities<br>**Technique:** Static CPG/Joern + backward slicing + fine-tuned LLM<br>**Platforms:** C/C++; DeepSeek-Coder, StarCoder, CodeLlama models. | CPG with AST/CFG/dependencies, slices focused on the potentially vulnerable paths. | FormAI-v2, PrimeVul and SVEN; ReposVul: balanced sample of 120 examples from 53 projects; PKCO-25: 57 CVEs of 2025 with patches, 114 examples overall. | Code reduction 67.84–90.93%; ReposVul accuracy 0.634 and F1 0.610; PKCO-25 accuracy 0.600 and F1 0.617; SVEN F1 0.7048 against 0.55 for ReGVD. | Races/design errors hard to model; quality/noise of the datasets; generalisation to complex projects incomplete; selection of CVEs also by context length. | The code reduction is not directly a measure of token saving or of absence of semantic loss. It does not resolve arbitrary business invariants. |
| <a id="l6"></a>**L6** — [SWE-PRBench: Benchmarking AI Code Review Quality Against Pull Request Feedback](https://arxiv.org/abs/2603.26130). [Sources](#src-l6). | Deepak Kumar.<br>**2026**. arXiv:2603.26130v1.<br>**Status:** Preprint with evaluation; peer review not verified. | **Flow:** Review context; cross-file reasoning (benchmark)<br>**Technique:** LLM; comparison of diff/file/AST/import graph contexts<br>**Platforms:** Python (69.1% of the corpus), Go, TypeScript and others. | Textual contexts organised by diff, file and AST/import graph; review comments compared with problems reported by the developers. | Corpus of 350 PRs, experiments on 100 PRs (40/40/20 by difficulty), 8 models and 3 configurations. Judge GPT-5.2; validation of the rubric on 30 classifications (κ = 0.75); second judge on 10 PRs and 127 comments (κ = 0.616). | Configuration A, called diff-only but including task focus, LLM summary and metadata, detects 15–31% of the human problems. All 8 models get worse in the passage A → B → C in the configurations tried. | Experiment on 100/350 PRs, over-representation of the hard cases, Python dominant, LLM judge with small validation; no direct human baseline. Bias and contamination not excluded. | The comparison does not demonstrate causally that more context or graph retrieval always worsen the results: representation, budget and selection change. Diluted attention is an interpretation of the authors. |

### 4.6 Hardware, signals, models and interrupts

| ID, title and verified link | Authors; year; venue and status | Flow; technique; languages and platforms | Representation of the flow | Evaluation and benchmark | Main measured results | Declared limits / documented restrictions | Our interpretation and cautions |
|---|---|---|---|---|---|---|---|
| <a id="h1"></a>**H1** — [A Hardware Design Language for Timing-Sensitive Information-Flow Security](https://doi.org/10.1145/2694344.2694372). [Sources](#src-h1). | Danfeng Zhang; Yao Wang; G. Edward Suh; Andrew C. Myers.<br>**2015**. ASPLOS 2015, pp. 503–516.<br>**Status:** Peer-reviewed. | **Flow:** Information and security; explicit, implicit and timing influences in hardware<br>**Technique:** Static; dependent security type system, lattice and SMT obligations solved with Z3. No LLM.<br>**Platforms:** SecVerilog, an extension of Verilog; MIPS processor and caches. | Security labels on variables, registers and wires; formal semantics and obligations of timing-sensitive noninterference. It does not produce a catalogue of ordered paths. | 5-stage MIPS processor, 1,719 LOC excluding the FPU, 32 kB instruction and data caches; MiBench and OpenSSL benchmarks. Comparison between the unprotected baseline, the protected unverified design and the verified design. | Verification in 2 s. With respect to the unprotected baseline: area +0.67% and critical delay without FPU +1.22%. Mean OpenSSL overhead: 8.8% with mixed policy and 21.0% with coarse-grained policy. These are costs of the protected processor, not flow-extraction times. | Manual annotations per variable, except the default label; synchronous circuits at fixed frequency; physical attacks and power analysis outside the model. | It is a basis for verifying policies on flows, but it does not automatically identify the sensor–driver–state–actuator chain. The proof of noninterference is not the functional reconstruction of a path. |
| <a id="h2"></a>**H2** — [CellIFT: Leveraging Cells for Scalable and Precise Dynamic Information Flow Tracking in RTL](https://www.usenix.org/conference/usenixsecurity22/presentation/solt). [Sources](#src-h2). | Flavien Solt; Ben Gras; Kaveh Razavi.<br>**2022**. 31st USENIX Security Symposium, pp. 2549–2566.<br>**Status:** Peer-reviewed; DOI/arXiv not found in the primary sources consulted. | **Flow:** Information in hardware; propagation between signals, registers and memory, including microarchitectural influences of the software<br>**Technique:** Dynamic; IFT with per-bit taint logic, inserted at macrocell level through a Yosys pass. No LLM.<br>**Platforms:** Verilog/SystemVerilog RTL; sv2v, Yosys, Verilator; FPGA emulation. | Design instrumented with shadow logic and taint signals; traces of the influences on internal elements and outputs. The taint is infrastructure for the analysis, not a functional path already reconstructed. | Five RISC-V designs: Ibex, Rocket, PULPissimo, Ariane and BOOM; microbenchmarks and RISC-V benchmarks; comparison with GLIFT and, for the supported cells, RTLIFT; further vulnerability scenarios. | Simulation runtime 21–61× faster than GLIFT with no loss of precision in the evaluation. GLIFT fails on Ariane for memory and on BOOM after 96 h. BOOM FPGA synthesis: CellIFT 5.93 h against GLIFT 27.57 h; Ariane: CellIFT 4.57 h, GLIFT timeout at 48 h. | The mechanism requires scenarios or policies to find vulnerabilities; it does not generically verify functionality or hardcoded parameters. Memories are commonly replaced with models. | The completeness of the instrumentable cell types does not demonstrate complete coverage of the executions or of the sensor–actuator paths. It is a promising basis for a later extractor of paths. |
| <a id="h3"></a>**H3** — [Isadora: automated information-flow property generation for hardware security verification](https://doi.org/10.1007/s13389-022-00306-w). [Sources](#src-h3). | Calvin Deutschbein; Andres Meza; Francesco Restuccia; Ryan Kastner; Cynthia Sturton.<br>**2023**. Journal of Cryptographic Engineering 13, pp. 391–407; online since 11 November 2022.<br>**Status:** Peer-reviewed; extended version of the ASHES 2021 work. | **Flow:** Information and security in RTL; source–sink relations and conditions that allow or prevent the flow<br>**Technique:** Dynamic; Radix-S IFT, QuestaSim simulation and invariant mining with Daikon. No LLM.<br>**Platforms:** Verilog/SystemVerilog RTL; hardware testbenches. | No-flow and conditional-flow properties with predicates; relations between signals and heatmaps. It does not wholly reconstruct the intermediate paths. | Aker ACW: 1,940 LOC, 229 sources/signals, 598 cycles, 0.7 GB of traces. PicoRV32: 3,140 LOC, 181 sources/signals, 1,099 cycles, 0.6 GB. OpenTitan: 1.8 million LOC, but only 5 sources and 365 signals considered, 3.6 billion cycles and 140 GB. | Properties and mining times (min:s): ACW 303 / 29:51; PicoRV32 153 / 15:09; OpenTitan 22 / 2:50. Trace generation: 9 h 33 min, 8 h 35 min, several days. Nine ACW properties cover the designers' assertions. The 10% of false positives concerns 2 functional properties out of 20 sampled. | Dependence on the coverage of the testbench; spurious predicates and imprecision in the initialisation; scalability. OpenTitan uses five sources all in the module `u_otp_ctrl`; the sinks considered are in the module and in its immediate submodules. It excludes clocks and does not complete the postprocessing of the whole SoC. | The OpenTitan case does not demonstrate complete extraction of the flows on 1.8 million LOC. The times are not directly comparable: OpenTitan uses faster hardware and a different selection. The 10% is not precision/recall of the paths. |
| <a id="h4"></a>**H4** — [Information Flow Paths from RTL Traces](https://arxiv.org/abs/2606.13860). [Sources](#src-h4). | Calvin Deutschbein; Owyn Wyatt.<br>**2026**. arXiv:2606.13860; the author page indicates INTCEC 2026.<br>**Status:** Preprint with evaluation; the author page keeps “Forthcoming”; final publication in the proceedings and IEEE DOI not verified. | **Flow:** Ordered paths of information between RTL registers<br>**Technique:** Dynamic; analysis of the first-taint times on IFT traces, graph reconstruction and path search. No LLM.<br>**Platforms:** VCD traces of Verilog designs, Radix instrumentation; Python and tabular/sparse data structures. | Directed graph with known and candidate edges, adjacency matrix and JSON trees; temporally ordered paths. It can operate on the IFT traces without direct access to the source. | PicoRV32: 232 registers, 3,049 LOC, testbench of 86 LOC and 2,201 cycles; 182 sources with non-trivial flow. Additional case with two access controllers and three peripherals. | Trace generation: 8 h 45 min. Graph construction: 0.846 s; path extraction: 0.445 s. Counts for the declared lengths 2/3/4/5: 151/130/71/59. Storage: VCD 64 MB, dataframe 525 MB, sparse representation 419 kB. Comparative baseline and precision/recall of the paths not reported. | Coverage limited by the traces; some direct edges remain indistinguishable from indirect flows; scalability to be verified on other designs. The paper distinguishes edges confirmed by the algorithm and residual candidates. | It is the contribution closest to the definition of ordered path, but it does not automatically reconstruct the join between physical components, firmware and configurations. The parallel times envisaged are estimates, not experimental measures. |
| <a id="e1"></a>**E1** — [Verifying Data Secure Flow in AUTOSAR Models by Static Analysis](https://doi.org/10.5220/0006288707040713). [Sources](#src-e1). | Cinzia Bernardeschi; Marco Di Natale; Gianluca Dini; Maurizio Palmieri.<br>**2017**. ForSE, in ICISSP 2017, pp. 704–713.<br>**Status:** Peer-reviewed. | **Flow:** Functional and security dependencies between ports, runnables, inter-runnable variables and AUTOSAR communications<br>**Technique:** Static; abstract interpretation of the runnables' code, explicit/implicit flows and fixed point across runnables. No LLM.<br>**Platforms:** MISRA-C of the runnables; annotated AUTOSAR model; RTE APIs. | Ports mapped to variables, RTE calls to reads/writes/invocations, IRVs and globals to shared abstract memory; domain of sets of dependencies, contexts and security levels. | Example of one component with 3 runnables, 2 inputs, 4 outputs and 4 IRVs. Architectural example with sensors/GPS, PathPlanning and Throttle. No industrial corpus, runtime or precision/recall reported. | out4, irv2 and irv4 depend on the two inputs; irv1 depends only on in1. With respect to the all-inputs→all-outputs approach, the analysis avoids the spurious dependency of irv1 on in2. No aggregate percentage of accuracy is presented. | The abstract execution of all branches can introduce spurious dependencies; array indices are abstracted. | It is an explicit join between model and code, but the evaluation is small and the output consists of dependencies, not ordered paths including MMIO, interrupts, ECUs and buses. The adjective “dynamic” in the conclusions indicates the comparison with purely syntactic approaches, not runtime monitoring. |
| <a id="e2"></a>**E2** — [A Toolset for Simulink: Improving Software Engineering Practices in Development with Simulink](https://doi.org/10.5220/0005236100500061). [Sources](#src-e2). | Vera Pantelic; Steven Postma; Mark Lawford; Alexandre Korobkine; Bennett Mackenzie; Jeff Ong; Marc Bender.<br>**2015**. MODELSWARD 2015, pp. 50–61.<br>**Status:** Peer-reviewed. | **Flow:** Data and control dependencies in Simulink models, including hidden communications<br>**Technique:** Static; MATLAB fixed-point algorithms for Reach/Coreach and model slicing; extraction of the interfaces with Signature. No LLM.<br>**Platforms:** MATLAB/Simulink; MATLAB implementation. | Explicit interfaces of the subsystems, forward/backward dependencies and slices that preserve the hierarchy. It handles signal lines, Data Stores, Goto/From and buses at fine granularity. | Industrial automotive models with a mean of 800 blocks and hierarchical depth about 6; small published examples. Number of models, precision/recall and time comparison with a baseline not reported. | Reach/Coreach does not exceed 2 s on the industrial models used. Conceptual comparison with earlier slicing: treatment of the hidden dependencies through Data Store and Goto/From and of the single flows in buses. | The industrial models are proprietary and are not published. Auto Layout is still a proof of concept; this limit concerns that component of the toolset and must not be attributed automatically to Reach/Coreach. | It recovers structural dependencies from the model, not only simulation data. A slice is a set or subgraph: alone it does not certify a realisable order of events across samplings, firmware and hardware. |
| <a id="e3"></a>**E3** — [Data Races and Static Analysis for Interrupt-Driven Kernels](https://doi.org/10.1007/978-3-030-17184-1_25). [Sources](#src-e3). | Nikita Chopra; Rekha Pai; Deepak D’Souza.<br>**2019**. ESOP 2019, LNCS 11423, pp. 697–723.<br>**Status:** Peer-reviewed; open access. | **Flow:** Flows of control, synchronisation and shared state between tasks and interrupts<br>**Technique:** Static; disjoint blocks, happens-before, lockset and numeric domains of abstract interpretation. No LLM.<br>**Platforms:** C of the FreeRTOS kernel; CIL frontend and Apron library. | Sync-CFG: union of the CFGs of tasks/ISRs with synchronisation edges; lock sets and numeric invariants on regions of variables. | FreeRTOS 10.0.0: 49 task/queue APIs, over 3,500 transformed LOC and 24 variables. Relational analysis on about 1,500 abstracted LOC, 15 APIs free of region races and 15 invariants. | 64 pairs reported, 18 judged true by hand, in 3.91 s. Among these: 14 considered non-problems by the designers, 2 benign and 2 on the delayed lists fixed independently in v10.1.1. Intervals: 11/15 invariants in less than 5 min; polyhedra: 15/15 in about 30 min; octagons: about 20 min. | ISRs not preemptible in the semantics considered; semaphore/mutex APIs excluded. The abstraction of the lists produces false positives. More general priority preemption and priority inheritance require further work. | It provides a semantic basis for modelling edges across interrupts, but does not extract sensor–actuator chains. The guarantees on the invariants depend on the conditions of absence of races; the race counts do not measure accuracy of the functional paths. |

### 4.7 Foundational and directly relevant antecedents

| ID, title and verified link | Authors; year; venue and status | Flow; technique; languages and platforms | Representation of the flow | Evaluation and benchmark | Main measured results | Declared limits / documented restrictions | Our interpretation and cautions |
|---|---|---|---|---|---|---|---|
| <a id="f1"></a>**F1** — [Interprocedural Slicing Using Dependence Graphs](https://doi.org/10.1145/77606.77608). [Sources](#src-f1). | Susan Horwitz; Thomas Reps; David Binkley.<br>**1990**. ACM TOPLAS 12(1), 1990; first version PLDI 1988.<br>**Status:** Foundational, peer-reviewed. | **Flow:** Data; control; interprocedural<br>**Technique:** Static; context-sensitive slicing<br>**Platforms:** Formalised procedural imperative language. | System Dependence Graph (SDG): data/control dependencies, parameters and summary edges; slicing that respects the calling contexts. | Algorithmic/formal contribution, examples and complexity analysis; not a modern benchmark. | Interprocedural slicing algorithm with summary edges. Empirical P/R: not applicable. | Formalism and slicing criterion restricted to a variable defined/used at the point; it does not describe frameworks, HTTP, DBs, modern events. | Foundation for selecting the relevant portions: generic reachability is not enough to respect call/return. A slice does not coincide with a single executable sequence. |
| <a id="f2"></a>**F2** — [Modeling and Discovering Vulnerabilities with Code Property Graphs](https://doi.org/10.1109/SP.2014.44). [Sources](#src-f2). | Fabian Yamaguchi; Nico Golde; Daniel Arp; Konrad Rieck.<br>**2014**. IEEE Symposium on Security and Privacy, 2014.<br>**Status:** Foundational, peer-reviewed. | **Flow:** Data; control; vulnerability patterns<br>**Technique:** Static; graph queries<br>**Platforms:** C; Linux kernel; Joern. | Code Property Graph: combination of AST, CFG and PDG, queryable through graph traversals. | Analysis of known and new vulnerabilities in the Linux kernel. | 18 previously unknown vulnerabilities identified. | Original implementation without complete interprocedural analysis; only potential vulnerabilities, runtime/races not modelled. | The capabilities of modern CPGs must not be attributed to the 2014 prototype. Combining several graphs does not automatically provide the semantics of the communications between services. |
| <a id="f3"></a>**F3** — [GUI code tracing through direct program interaction](https://doi.org/10.1002/smr.1650). [Sources](#src-f3). | André L. Santos.<br>**2014**. Journal of Software: Evolution and Process 26(6), pp. 552–568.<br>**Status:** Peer-reviewed; foundational antecedent before 2015. | **Flow:** Operational/UX: visible widget → program instructions.<br>**Technique:** Dynamic; instrumentation and tracing of the direct interaction (GUITA).<br>**Platforms:** Java; SWT; AspectJ; Eclipse. | Traces and timelines of the instructions related to the UI, with navigation to the corresponding points of the source code. | Six MSc students; three programs and two maintenance tasks per program. Text Editor: 1,642 LOC; Deinonychus: 4,134 LOC; Feed N'Read: 24,367 LOC. Separate study of the overhead on an SWT demo with over 1,000 widgets. | Mean times tool/control, in the order of the three programs: 7.5/6.4 minutes; 4.2/12.2 minutes; 5.5/21.0 minutes. Reported speed-ups: 0.9×, 2.9× and 3.8×; in the first program the tool is slower. On the SWT demo, reported overhead in the order of 30–40% for memory and 5–15% for CPU. | Small sample of students and limited generalisability; some menus cannot be intercepted; widgets instantiated inside frameworks require the related code to be available. | It connects the widget to the code, without recovering complete workflows or remote effects. Bibliographic year 2014; 2013 working headers in the author copy. |
| <a id="f4"></a>**F4** — [FlowDroid: Precise Context, Flow, Field, Object-sensitive and Lifecycle-aware Taint Analysis for Android Apps](https://doi.org/10.1145/2594291.2594299). [Sources](#src-f4). | Steven Arzt; Siegfried Rasthofer; Christian Fritz; Eric Bodden; Alexandre Bartel; Jacques Klein; Yves Le Traon; Damien Octeau; Patrick McDaniel.<br>**2014**. PLDI 2014, pp. 259–269.<br>**Status:** Peer-reviewed; foundational, before 2015. | **Flow:** Intra-application Android source-to-sink taint; lifecycle and callbacks.<br>**Technique:** Static: IFDS forward taint and on-demand backward alias; dummyMain to model lifecycle/callbacks; reconstruction of the paths.<br>**Platforms:** Android Dalvik/Java and Jimple; manifest and XML layouts; Java/J2EE with manual entry points. | ICFG, access paths and data propagation graph; context, flow, field and object sensitivity. | DroidBench 1.0: 39 apps; denominator of the expected leaks 28. Baselines IBM AppScan Source 8.7 and Fortify SCA 5.14. Also SecuriBench Micro with exclusions and Google Play/VirusShare apps. | DroidBench: FlowDroid 26 TP, 4 FP, 2 FN; precision 86% and recall 93% reported (26/30 = 86.67%; 26/28 = 92.86%). AppScan: 14 TP, 5 FP, 14 FN; Fortify: 17 TP, 4 FP, 11 FN. SecuriBench in the evaluated perimeter: 117/121 true leaks found and 9 FP. | In 2014 sending an Intent is treated as a sink and receiving it as a source; precise ICC linking is future work. Array/list indices imprecise; native approximated; constant reflection; threads, implicit flows and sanitisation out of scope. | Foundational, before 2015: do not present it as an inter-app end-to-end resolution already complete. 39 apps is not the denominator of the recall; keep published and derived values distinct. |

<a id="reading-paths"></a>

## 5. Reading paths for the six types of flow

For each type **five priority works** are indicated, with a motivation. The choice favours complementarity and
adherence to the questions, not a ranking of accuracy across different metrics. Recurring techniques, open problems
and use of the datasets are **our synthesis**. For availability and constraints, see also the
[catalogue of artifacts](#artifacts).

### 5.1 Data flow

- **[Vamsa (D1)](#d1)**: semantic roles and provenance of the columns.
- **[WebSlice (C3)](#c3)**: connects PHP, SQL, HTML and JavaScript.
- **[CLOTHO (D3)](#d3)**: adds dependencies and order of the transactions.
- **[SLiCE (D2)](#d2)**: evaluates LLMs on the lineage of transformations and aggregations.
- **[BolaRay (C6)](#c6)**: connects columns, identities and authorisation checks.

**Recurring techniques.** Forward/backward slicing, alias and points-to; models of APIs and queries; column lineage;
constraints on transactions; structured LLM extraction.

**Problems still open.** Identity of row and version, tenant, unit and granularity of the aggregations; dynamic
SQL/ORMs; distributed reads and writes. Semantic correctness requires a property or an oracle beyond the path.

**Benchmarks and datasets to consider.**

- CLOTHO/OLTP-Bench: [Kiarahmani/CLOTHO](https://github.com/Kiarahmani/CLOTHO)
- BolaRay: [BolaRay-d/BolaRay](https://github.com/BolaRay-d/BolaRay)
- Vamsa: corpus declared in the paper, current link not accessible. SLiCE: public release NV.

### 5.2 Functional flow

- **[Rabelo et al. (U8)](#u8)**: recovers activities and BPMN from Java.
- **[Moslehi et al. (U7)](#u7)**: connects features visible in screencasts to the code.
- **[CLUSTERCHANGES (R1)](#r1)**: separates reviews by following dependencies.
- **[SmartCommit (R2)](#r2)**: groups changes by activity.
- **[RepoGraph (L3)](#l3)**: uses the graph for localisation and repair.

**Recurring techniques.** Feature/concept location; textual retrieval; KDM→BPMN; slicing; clustering of changes with
dependencies and similarity.

**Problems still open.** Business intention and feature boundaries are often not explicit in the code. Clustering and
ranking do not certify a functional path. A common measure of the completeness of the functionalities is missing.

**Benchmarks and datasets to consider.**

- SmartCommit: 3,000 synthetic commits from 10 Java projects; artifact cited in the paper.
- RepoGraph/SWE-bench Lite: [ozyyshr/RepoGraph](https://github.com/ozyyshr/RepoGraph)
- [U7](#u7): WordPress/Firefox and screencasts; original package NV.

### 5.3 Technical flow

- **[Micans (C7)](#c7)**: DI, endpoints, RPC and messaging with payloads.
- **[Jasmine (C4)](#c4)**: recovers the calls hidden by Spring DI/AOP.
- **[IccTA (C1)](#c1)**: chains the taint across Android components.
- **[IC3 (C2)](#c2)**: resolves Intent/URI messages and destinations.
- **[Code2DFD (C5)](#c5)**: recovers connections and configurations at architectural level.

**Recurring techniques.** Framework models; propagation of constants and strings; route/HTTP method matching;
broker/topic/queue binding; transformation of the implicit calls; fixed points between analyses.

**Problems still open.** Deserialisation, reflection, dynamic discovery, multiple deployments, unmodelled frameworks
and polyglot systems. Architectural connections do not demonstrate the passage of the single field or of the same row.

**Benchmarks and datasets to consider.**

- microSecEnD: [tuhh-softsec/microSecEnD](https://github.com/tuhh-softsec/microSecEnD)
- Micans: [DOI 10.5281/zenodo.15050505](https://doi.org/10.5281/zenodo.15050505) (artifact cited; download NV).
- DroidBench: [secure-software-engineering/DroidBench](https://github.com/secure-software-engineering/DroidBench);
  DroidBench in the versions used by [C1](#c1)/[F4](#f4); ICC-Bench in the evaluation of [C1](#c1).
- Jasmine: Spring microbenchmarks cited in [C4](#c4).

### 5.4 Logical and control flow

- **[SDG (F1)](#f1)**: keeps data/control dependencies and calling contexts.
- **[WTG (U1)](#u1)**: orders callbacks, events and operations on the window stack.
- **[CLOTHO (D3)](#d3)**: generates schedules that expose anomalies.
- **[Chopra et al. (E3)](#e3)**: models interrupts and synchronisation with the sync-CFG.
- **[Simulink toolset (E2)](#e2)**: includes control dependencies and hidden flows.

**Recurring techniques.** CFG/SDG and summary edges; state machines; lifecycle and stack; happens-before; abstract
interpretation; SMT/model checking; slicing on models.

**Problems still open.** Feasibility of the paths, state explosion, asynchrony, cancellations, retries and interrupts.
A path in the graph can combine incompatible events; a trace does not cover the paths that were not executed.

**Benchmarks and datasets to consider.**

- CLOTHO/OLTP-Bench and FreeRTOS 10.0.0 ([E3](#e3)).
- Reach/Coreach: [McSCert/Reach-Coreach](https://github.com/McSCert/Reach-Coreach) (link attributed to the project).
- Automotive corpus of [E2](#e2) proprietary; historical WTG corpus, availability NV.

### 5.5 Operational and UX flow

- **[WTG (U1)](#u1)**: navigation with semantics of windows and callbacks.
- **[SUPOR (U5)](#u5)**: input field→variable→taint.
- **[FlowCog (U6)](#u6)**: relates the data flow to the UI context.
- **[StoryDistiller (U3)](#u3)**: storyboard with navigation and input information.
- **[SceneDroid (U4)](#u4)**: UI states finer than activities alone.

**Recurring techniques.** Parsing of layouts, widget IDs, binding and slicing; graphs of windows/activities/scenes;
dynamic exploration; OCR/NLP; correlation between visible text and code.

**Problems still open.** Login and remote state, dynamic UI components, custom views, fragments and non-native apps.
GUI graphs are not the journeys users really follow; those require observations of use.

**Benchmarks and datasets to consider.**

- SceneDroid: [SceneDroid/SceneDroid](https://github.com/SceneDroid/SceneDroid) (code and experimental data).
- StoryDroid/StoryDistiller: corpora described in the papers; complete availability NV.
- SUPOR/FlowCog: historical APKs and annotations, complete release NV.

### 5.6 Hardware and embedded flow

- **[CellIFT (H2)](#h2)**: information-flow tracking engine for RTL.
- **[Isadora (H3)](#h3)**: derives flow relations and conditions.
- **[RTL Paths (H4)](#h4)**: explicitly reconstructs ordered paths.
- **[AUTOSAR (E1)](#e1)**: connects model, ports, MISRA-C runnables and RTE.
- **[Interrupt-driven kernels (E3)](#e3)**: captures dependencies through ISRs and shared state.

**Recurring techniques.** IFT at bit/cell level; VCD traces; invariant mining; security types and SMT (H1); abstract
interpretation of the code and of the models.

**Problems still open.** The join sensor→MMIO→driver/ISR→runnable→actuator, buses/ECUs and multirate timing. Coverage
of the testbench and spurious properties. No unified benchmark of this whole chain in the verified works.

**Benchmarks and datasets to consider.**

- CellIFT: [comsec-group/cellift-meta](https://github.com/comsec-group/cellift-meta)
- Isadora: [cd-public/Isadora_soc](https://github.com/cd-public/Isadora_soc)
- PicoRV32, Ibex, Rocket, PULPissimo, Ariane/CVA6, BOOM; FreeRTOS.
- AUTOSAR [E1](#e1): example only, tool/dataset NV.

<a id="indirect-links"></a>

## 6. Connecting the components when a direct call is missing

Reconstructing a flow means explaining how an effect can cross the boundaries of the program: which implementation
receives a call, which endpoint interprets a request, which consumer reads a message and which operation observes a
persisted datum. The syntactic reference to the recipient can be absent, spread over the configuration or built at
runtime. The call graph is therefore one part of the representation needed.

The selected literature addresses different joins. [IC3](#c2) reconstructs values and destinations of Android
communication; [IccTA](#c1) uses links between components to propagate sensitive information. [Jasmine](#c4) makes
Spring mechanisms analysable; [Micans](#c7) integrates the modelling of the framework with communications between
microservices. [Code2DFD](#c5) reconstructs instead an architectural view with connections and annotations. These
contributions let the recovery of a recipient be distinguished from the reconstruction of what is transferred to it.

### Matrix of joins and evidence

The following matrix is an **interpretive synthesis** of the works, not an experimental classification proposed by one
of the papers. The last column indicates what must still be established before attributing an end-to-end meaning to
the link.

| Join | Evidence to connect | Relevant contributions and documented capability | Question still to resolve |
|---|---|---|---|
| Alias and memory | References, abstract objects, fields, parameters and returns | [FlowDroid](#f4) combines taint and alias analysis; [Micans](#c7) uses points-to also to connect communications between services. | Two references can denote the same object without referring to the same field, value or instant. |
| Dependency injection and frameworks | Required type, beans, annotations, XML, proxies and entry points | [Jasmine](#c4) models DI and AOP; [Micans](#c7) integrates part of these joins in the inter-service analysis. | Which instance and configuration are active? Type compatibility does not necessarily identify the correct bean. |
| HTTP and web pages | Destination, method, route, parameters, forms and returns | [WebSlice](#c3) connects PHP pages, forms and cross-language dependencies; [Micans](#c7) joins RPC and value flows in the Java perimeter evaluated. | The field sent must correspond to the one read, considering transformations and conditions; a compatible route is not enough. |
| Message queues and events | Producer, destination, binding, routing and consumer | [Code2DFD](#c5) includes Kafka/RabbitMQ connections; [Micans](#c7) also connects values in the RabbitMQ/RocketMQ communications evaluated. | Identity of the message, schema version, duplication, order and conditions of consumption require further evidence. |
| Databases and persistence | Queries, columns, keys, predicates and transactions | [WebSlice](#c3) covers SQL→PHP reads; [BolaRay](#c6) connects DB relations and authorisation; [CLOTHO](#d3) reasons on transactional dependencies and visibility. | Sharing a table or a column does not establish that a read observes the value of the write considered. |

The differences of granularity are substantial. A service→database edge locates an architectural dependency; a
parameter→column link describes a more precise transformation; a relation between operations and persisted versions
adds a temporal dimension. It is not correct to transfer the accuracy measured at the first level to the others. In
particular, the Kafka support of [Code2DFD](#c5) does not demonstrate lineage of the payload down to the rows of the
database; [WebSlice](#c3) does not implement the complete INSERT/UPDATE→SELECT cycle.

### Composing the edges without erasing the uncertainties

**Original operational proposal.** A reconstruction system should keep, for every edge, at least the type of relation,
the granularity, the evidence in the code or in the configuration and the conditions needed to activate it. It should
also distinguish a link possible in the static abstraction, a transfer of values that was analysed and a behaviour
observed in a specific execution. These are complementary pieces of information, with different limits.

The composition must be verified on the shared boundary. If a producer builds `customerId`, a serialisation renames it
and the consumer reads `account.owner`, the transformation that makes the two accesses compatible must be explained.
Connecting only the name of the queue leaves this question open. Similarly, an HTTP route and a method can identify a
handler, while the link between the body of the request and a parameter depends on the binding adopted.

**Invented teaching example.** A service selects a payment client through DI, sends an HTTP request and publishes an
order-paid event. The HTTP recipient changes between two configurations, while the consumer reads only one version of
the event. A representation that merged all the configurations could show a path made of segments that do not coexist.
The remedy proposed is to keep configuration conditions and data contracts along the composition, highlighting the
unresolved points.

The absence of an extracted edge should therefore be accompanied by the coverage of the related extractor. An
unsupported technology, an unresolved string or an unknown callback leave a gap in the analysis. Treating that gap
automatically as absence of behaviour would turn a limit of the tool into a conclusion about the system. This is a
**methodological deduction** from the declared limits of [IC3](#c2), [Jasmine](#c4) and [Micans](#c7).

<a id="review-units"></a>

## 7. Building coherent units of review through slices and graphs

### From the changed file to the question to verify

The coherence of a review depends on the property the reviewer must evaluate. “The total is computed correctly”, “the
user can change only their own objects” and “the change keeps the compatibility of the message” require different
contexts, even when they involve the same file. Starting from the files remains useful to locate the change, but does
not by itself determine the unit of reasoning.

[Interprocedural slicing](#f1) provides a basis for selecting instructions relevant to a criterion while respecting the
calling contexts. A slice remains a set or subgraph of dependencies: it can include alternatives and
over-approximations, without describing a single executable sequence. [WebSlice](#c3) extends the reasoning across
languages and pages, with the limits of feasibility and coverage specified in its card.

The works on the decomposition of changes address a close but distinct goal. [CLUSTERCHANGES](#r1) uses relations
between changed regions to propose review partitions; [SmartCommit](#r2) combines dependencies and further relations
between diff hunks, keeping the human interaction. The evaluations concern decomposition, agreement of the groups and
usefulness. They do not demonstrate that each group constitutes a complete executable flow or a semantically
independent change.

### A proposed procedure to delimit the review

**Original operational proposal.** The preparation of a review can be articulated in four passages, using the graph as
navigable evidence:

1. **Formulate a verifiable question.** Connect the change to an observable effect: datum returned, persisted update,
   event published or authorisation decision.
2. **Expand backwards.** Look for inputs, conditions, configurations and transformations on which the effect depends.
   Unchanged code can contain decisive assumptions.
3. **Expand forwards.** Identify readers, consumers and later effects that can be influenced by the change, including
   the passages through persistence.
4. **Declare the boundaries.** For every excluded stretch, record the contract assumed and the reason for the
   exclusion. For every unresolved stretch, show the question still open.

This procedure is a proposal for using the representations studied; its effectiveness is not measured by the selected
papers. The expected result would be a motivated set of portions of code, configurations and checks, accompanied by
the dependencies that justify their inclusion.

The depth of the expansion should depend on the uncertainty and on the property. For an internal rename it can be
enough to check the users of the symbol; for a change of meaning of a persisted field, unchanged readers, data already
present and compatibility of the versions are needed too. A uniform limit of a few hops in the graph does not
distinguish these cases. It is a proposed design criterion, not an experimentally validated threshold.

### Overlapping boundaries and shared code

**Invented teaching example.** A change introduces a discount, updates the total of the order and adds the value to
the message used by the invoicing service. The computation appears in the review of the price; the serialisation
appears in the review of the event contract; the consumer appears in the review of the invoice. Forcing every
instruction into a single group could separate a transformation from its assumptions.

A proposed solution is to allow explicit overlaps. The same fragment can be recalled by several units, indicating
which obligation is checked in each. Duplicating the view does not require duplicating the work: a check already done
can be reused when assumptions and version coincide. A common library, instead, should not automatically merge all the
units only because it makes the graph connected.

To establish whether this approach helps, a future evaluation should measure errors found, relevant dependencies
omitted, time and agreement on the boundaries. Reducing lines or number of groups would be only an intermediate
indicator. This distinction avoids using the results of [SmartCommit](#r2) and [CLUSTERCHANGES](#r1) as proof of a
reduction of end-to-end bugs that those works did not measure.

<a id="bug-writer-reader"></a>

## 8. Finding bugs between who writes and who reads the data

### Identity of the datum, granularity and meaning

A writer–reader link is useful when it clarifies what is produced and under which conditions another component
interprets it. The coincidence of the table or column name is an initial clue. To connect specific operations, keys,
filters, transformations, logical partitions and version of the datum must be considered. To evaluate its correctness,
the expected property must also be known.

The selected research provides contributions at different levels: [Vamsa](#d1) reconstructs provenance of columns in
the pipelines studied; [BolaRay](#c6) infers DB relations useful for authorisation; [CLOTHO](#d3) models dependencies
between transactional operations and searches for anomalous executions. They are not three interchangeable measures of
the same notion of lineage. The provenance of a column does not prove that an aggregation of it has the meaning the
business process requires.

**Invented teaching example.** A job writes `revenue` per shop and month, while a service reads it as the daily
revenue of the single point of sale. Table, column and numeric type can correspond; the error is in the temporal
granularity. If the job aggregates all the tenants and the reader applies only a filter on the shop, the problem also
concerns the logical partition. A graph that keeps only the names of the fields makes neither difference evident.

**Original operational proposal.** Properties of the value should be put beside the lineage: unit of measure,
granularity, grouping keys, filters, treatment of nulls, time window and reference population. Some information could
be derived from the code; other information would require contracts or human clarifications. The system should
separate what it deduced from what was assumed, avoiding presenting a suggestive name as a specification.

### Derived state and partial updates

A derived state makes the join more complex: caches, counters, materialised totals and event projections depend on
other values and on an update policy. The question becomes whether the reader observes a representation coherent with
the version of the source data that the process allows it to use.

**Invented teaching example.** The orders service changes the rows and the total; the shipping service reads a
projection updated by events. A projection that is temporarily behind can be acceptable for an informative screen, but
incompatible with the obligation not to ship a cancelled order. The same delay therefore takes different meanings
according to the effect it enables.

A possible specification should declare which state is authoritative, when the projection must converge and which
actions require an up-to-date check. For event consumers, rules on duplicates, order and versions would also be
needed: applying an increment twice is not receiving two distinct updates. These are **proposals of properties to
verify**, not capabilities attributed to the extraction of connections of [Code2DFD](#c5) or to the inter-service
taint of [Micans](#c7).

### Concurrency and the properties needed to speak of a bug

[CLOTHO](#d3) shows why the order and the visibility of the operations are part of the problem: a reconstruction of
the dependencies can be used to search for anomalies and produce tests, within the limits of the analysis. The next
passage is to establish which anomalies violate a functional requirement. The card indeed distinguishes the anomalies
reproduced from business bugs, and the requirements identified by the authors from those the system would synthesise
on its own.

**Original operational proposal.** To evaluate a suspected writer–reader bug it helps to make four elements explicit:
a property, the operations that can violate it, the conditions of execution and a reproducible piece of evidence or a
verification obligation still open. Possible properties are uniqueness, conservation of a total, authorisation of the
operation, validity of a state transition or update within an allowed window. They are examples of specifications, not
an exhaustive catalogue of bugs detectable by the tools examined.

[BolaRay](#c6) offers a concrete case of this passage: it uses authorisation models derived from the DB relations to
find missing checks, in its own PHP/SQL perimeter. Its results do not authorise inferring the verification of all
business rules. Similarly, the simulated flows of the evaluation of [Micans](#c7) measure a capability of analysis,
without constituting real vulnerabilities discovered.

In the review report proposed, a reconstructed link, a candidate path, a reproduced execution and a confirmed
violation should remain explicit categories. The reviewer could thus see which part of the argument is supported by
the code, which by a test and which by the functional specification, concentrating the work on the passage still
needed to decide.

<a id="ui-code-data"></a>

## 9. From the interface to the data: what reconstructing a flow means

The question «which code produces this element and what happens when I use it?» contains two complementary searches.
The first starts from the visible information and goes back to its causes: **screen → binding → state → datum**. The
second starts from an event and follows its consequences: **action → handler → transformations → effects**. Our
synthesis proposes to keep both, because knowing the handler of a button does not necessarily explain the value shown
beside it, and knowing the provenance of the value does not identify all the operations the button triggers. The
selected works verify parts of these chains, at different granularities; they do not document a single solution for
any application stack. [U1](#u1), [U3](#u3), [U5](#u5), [U6](#u6), [F3](#f3)

### Screen, binding and state are not interchangeable identifiers

**Documented results.** SUPOR associates input fields with program variables using information from the layout, widget
identifiers and slicing, then integrates that association with the analysis of propagation towards information
destinations. It is one of the most direct pieces of evidence of the passage from the visible element to the code and
the data. The GUITA prototype, instead, starts from the interaction with a widget at runtime and lets the instructions
that create or change it be reached. StoryDroid and StoryDistiller add a navigable representation of the screens and
references to the layouts, the activities and the code. They are different links: field–variable, widget–instruction
and screen–component must not be treated as the same relation. [SUPOR, U5](#u5), [GUITA, F3](#f3),
[StoryDroid, U2](#u2), [StoryDistiller, U3](#u3)

**Proposed synthesis.** For a displayed element, the model should distinguish at least the UI instance, the expression
that determines its content, the state read, the transformation applied and the persistent or remote source. The
binding is the concrete link between a value of the program and a visual property; the label «Total» offers a semantic
clue, but does not by itself identify a table, a column or a computation rule. Keys of the entity, visibility
conditions and version of the datum must be kept too, when recoverable.

> **Teaching example, our deduction.** A screen shows «Order total: 120». The text can come from a server response,
> from a value recomputed in the client or from an earlier cache. The three cases produce the same image. To explain
> the number, the element must be connected to the rendering expression and to the value actually read, then the
> transformation followed down to the relevant rows. A simple correspondence between the name `total` and a column of
> the database is not enough.

For the other direction, we propose to keep the passage from the event to its handler and to the writes,
distinguishing the local update, the sending of a request and the confirmation of persistence. A send does not prove
that the transaction succeeded. Asynchronous responses, errors, cancellations and retries can change the path; the
model should show where these conditions are known and where they are still missing.

FlowCog adds a useful dimension: it connects information flows to the semantic context of the UI to evaluate whether
that context justifies them. Its classification does not demonstrate the user's intention nor does it automatically
turn a transfer into an error. Similarly, locating files from a screencast identifies code relevant to the
functionality described, without demonstrating that each file was executed during that specific action.
[FlowCog, U6](#u6), [Feature location from screencasts, U7](#u7)

### Possible navigation, feasible path and observed journey

**Documented results.** The Window Transition Graph models windows, events, callbacks and operations on the stack; the
stack check eliminates part of the impossible sequences. SceneDroid distinguishes UI states finer than the activity
alone, including scenes associated with fragments, dialogs and menus. StoryDistiller also shows that reaching and
rendering a screen can require activation inputs, authentication or persistent data that are not available. These
results explain why a list of linked pages is an insufficient representation. [WTG, U1](#u1), [SceneDroid, U4](#u4),
[StoryDistiller, U3](#u3)

In our reading, a static edge expresses a possibility admitted by the model; a dynamic trace documents a behaviour
observed under particular conditions. The concatenation of edges does not guarantee that an initial state compatible
with the whole sequence exists. A slice too collects potentially relevant instructions and can contain alternative
branches: it does not coincide with a single execution. [U1](#u1),
[Foundation of interprocedural slicing, F1](#f1)

> **Teaching example, our deduction.** The graph contains «Catalogue → Cart» and «Cart → Confirmation». The second
> passage requires however an authenticated session and availability of the products. Having found both edges does
> not demonstrate that the concatenation is executable for an anonymous user or with a product out of stock. A
> successful trace proves one concrete case, not all possible cases.

An *observed journey* also requires information on use: succession of the events, relevant initial state, outcome and
context of the session. The sequences produced by an automatic explorer are evidence of exploration; they do not
necessarily describe the paths people choose. As a proposal, it helps to annotate separately extracted edges, observed
edges and reproduced paths, without converting the number of scenes or transitions recovered into a measure of
satisfaction or of user behaviour. [U3](#u3), [U4](#u4)

### Transfer to React and reactive stores: hypotheses to evaluate

The GUI validation of the corpus concerns mostly native Android and Java/SWT. WebSlice offers a precedent for
connecting PHP, SQL, HTML and JavaScript, but has explicit limits on AJAX and on the recovery of the complete cycle of
SQL reads and writes. It is not a validation of the behaviour of a modern React frontend. [F3](#f3), [U1](#u1),
[U2](#u2), [U3](#u3), [U4](#u4), [WebSlice, C3](#c3)

> **Teaching example, proposal not validated by the corpus.** In a hypothetical React application, the button «Save
> address» invokes a handler that updates a store and starts a request. Another component reads the store and shows
> the updated address at once; a negative response restores the previous value. Reconstructing only handler and HTTP
> call would lose the anticipated change of the screen and its later restoration.

For this example we propose distinct relations between component and binding, read and write of the state, request
and response, temporary and persistent state. It would be necessary to identify the alternative writers and the
conditions that make a version of the value visible. The node to follow would be not only the function called, but
also the shared state that connects different components. It is a methodological transfer to submit to evaluation:
the research collected does not measure how well such a model handles reactive stores, client caches, optimistic
updates or concurrency between responses.

<a id="llm-contribution"></a>

## 10. What contribution LLMs add

The selected works suggest four distinct roles: interpreting the semantics, retrieving context, querying structures of
the code and proposing specifications for an analyser. The metrics of these roles stay separate: improving completion
or resolving more issues does not automatically measure the completeness of the graph of flows.
[RepoHyper, L1](#l1), [CodexGraph, L2](#l2), [RepoGraph, L3](#l3), [IRIS, L4](#l4)

**Semantic interpretation.** Schema Lineage evaluates the structured extraction of sources, transformations and
aggregations. The improvement with examples and reasoning traces prepared by experts documents a benefit of the
context provided. The SLiCE score, however, combines structural and textual matches; it does not demonstrate
executable equivalence. Applying this role to UI labels, proposing that «availability» corresponds to a certain
property, would be our extension: the proposed link should be checked on the code. [Schema Lineage, D2](#d2)

**Retrieval and selection.** RepoHyper combines semantic search, expansion in the graph and refinement of the context;
RepoGraph provides structures of the repository to localisation and repair agents. In these cases the graph is
extracted from the code and orients the search. The model can select relevant evidence, but the increments in the
benchmarks must not be credited as proof of reconstruction of the whole application behaviour. [L1](#l1), [L3](#l3)

**Querying.** CodexGraph lets agents formulate Cypher queries on entities and relations of the repository. One
clarification is decisive: in the NAACL version analysed there are no call edges between functions. The relation `USES`
connects functions or methods to global variables or fields. A query can therefore traverse the structure present, but
cannot automatically derive a chain of calls absent from the schema. The results also depend on the model used and on
the cost of the interaction. [CodexGraph, L2](#l2)

**Source–sink specifications.** IRIS uses the LLM to infer relevant sources and destinations and to filter alarms;
CodeQL runs the static taint analysis. The separation of tasks is substantial: the semantic proposal feeds the engine
that computes the dependencies, without demonstrating by itself the feasibility of the paths. Missed vulnerabilities
and alarms to examine remain. LLMxCPG follows a different combination, selecting context through CPG and slicing for
the classification of vulnerabilities. Neither result authorises the conclusion that an LLM recognises arbitrary
business invariants from the code alone. [IRIS, L4](#l4), [LLMxCPG, L5](#l5)

Our operational proposal is to accompany every interpretation with the symbol, the configuration or the analytic path
that supports it. When the evidence is missing, the system should present a candidate or a gap. A coherent linguistic
explanation does not demonstrate the feasibility of the execution described.

<a id="review-context"></a>

## 11. Context for the review: selection, budget and failures

To organise a review, we propose to start from a change, an event or a field and combine the relevant causes with the
possible effects. The context should include readers, writers, conditions and contracts needed to evaluate that
change, making visible the dependencies that cross the boundary. A connected component that is too large can become
unusable; distinct groups can instead share state and not be independent.

CLUSTERCHANGES and SmartCommit document the value of dependencies and of grouping the changes, but they measure
decomposition, agreement of the groups and acceptance, not a general reduction of the bugs that escape the review.
This difference determines which evidence is missing to evaluate a review organised by flows.
[CLUSTERCHANGES, R1](#r1), [SmartCommit, R2](#r2)

SWE-PRBench, a preprint with evaluation, observes a worsening when moving to the more extended context configurations
tried. The configuration called *diff-only* also includes summary, task focus and metadata; composition and budget of
the context change. Moreover, the experiment uses a sample of the corpus and an LLM judge with limited validation. The
result signals a risk to study, but does not prove that more context, or any graph retrieval, always worsens the
review. [SWE-PRBench, L6](#l6)

**Proposed protocol, not a result already validated.** A useful comparison should control at least four aspects:

1. **Budget.** Compare strategies with equal tokens available and record actual tokens, calls, latency and cost. Keep
   instructions and summaries constant. A reduction of the lines of code is not directly a token saving, as the
   evaluation of LLMxCPG requires to be made precise. [L5](#l5)
2. **Ablation.** Remove separately expansion in the graph, semantic ranking, execution conditions and inferred
   specifications, keeping the rest stable. Then vary the budget independently of the strategy, to distinguish quality
   of the selection and quantity of the context.
3. **Outcome.** Measure confirmed problems, missed problems, unfounded alarms and usefulness for the reviewers. A
   correct remark absent from the historical comments should not automatically become a false positive; an independent
   check is needed, consistently with the incompleteness of the reference discussed by SWE-PRBench. [L6](#l6)
4. **Failures.** Count analyses that did not terminate, invalid queries, agent loops, unresolved symbols and truncated
   contexts. Report the initial denominators and those actually evaluated, so that the exclusion of the hard cases
   does not look like an improvement.

Finally, we propose to separate in the report the errors of extraction, selection and interpretation. If a writer is
missing, the limit is in the recovered model; if the writer exists but does not reach the reviewer, it is in the
selection; if it is shown but interpreted badly, it is in the reasoning. This distinction makes the failure
correctable and connects every improvement to the part of the system that produced it.

<a id="proposed-representation"></a>

## 12. A common representation of flows and evidence

This section develops **our methodological synthesis**, not a standard adopted by the works examined nor a system
already implemented and evaluated. The proposal serves to compare heterogeneous results without attributing to an
analyser capabilities it does not demonstrate. It takes up the value of dependency graphs and of integrated
representations [F1](#f1), [F2](#f2), but requires that every link keep meaning, granularity, context and proof of
origin. The goal is to answer a precise question: which path connects a source to an effect, and what authorises
considering it possible, observed or still hypothetical?

### Dependency, slice, feasible path and trace

Four objects must be kept distinct.

| Object | Meaning in the proposed representation | Information it does not guarantee alone |
|---|---|---|
| Dependency | An explicit relation of influence, use, control or communication | Which intermediate components are crossed in one same execution |
| Slice | The portion selected with respect to a criterion, with given dependencies | A single, ordered and realisable sequence |
| Feasible path | A sequence compatible with data, guards and constraints of the model | That it was observed or that the model covers the real environment |
| Trace | A finite succession of events observed in a specific execution | That close events are causally connected or that absent flows are impossible |

A conservative dependency can be correct as an answer to the question «could this value contribute?» while generating
an unrealisable path when it is combined with other dependencies. Similarly, interprocedural slicing requires respect
of the calling contexts: a simple visit of the graph can connect incompatible calls and returns [F1](#f1). We
therefore propose to distinguish the **candidate structural path** from the path for which a witness of feasibility
was found.

For a candidate, feasibility should mean that inputs, versions of the state and an ordering of the events exist that
are compatible with all the accumulated constraints. If the solver does not terminate, the result stays unknown. If an
abstract model admits additional behaviours, a satisfiable solution too can require concretisation. A trace with taint
or explicit read/write relations offers a more specific proof than temporal coincidence alone; it keeps anyway the
scope of that execution.

### A typed multigraph with provenance of the edges

We propose a directed multigraph:

$$
G=(V,E,\tau_V,\tau_E,\alpha,\Pi),
$$

where the functions $\tau_V$ and $\tau_E$ assign types to nodes and edges, $\alpha$ records semantic attributes and
$\Pi$ connects the elements to the evidence. Several edges can join the same nodes: a value can contribute both to the
datum produced and to the condition that authorises its write. Collapsing these relations would erase a distinction
that is useful during verification.

The nodes would represent operations, values, persistent objects, interfaces and events. The edges would distinguish
at least data dependency, control, address selection, call/return, communication, synchronisation and correspondence
between representations. A link between an AUTOSAR port and an RTE call is different from a transfer between two
registers. The works on AUTOSAR and IFT show two useful points of observation, but the join between them requires an
explicit relation [E1](#e1), [H2](#h2).

For operations with several inputs, such as an aggregation, it is preferable to introduce an operation node with named
inputs. A set of independent edges does not necessarily express that the inputs must contribute jointly. Every edge
should also carry the version of the artifact, location, extraction method, environmental assumptions and available
precision. The provenance from a file does not automatically prove the semantic correctness of the link: it makes the
explanation checkable.

### Granularity of the data, identity and time

Granularity must be a queryable attribute, not an implicit property of the whole tool. A path could be precise per
field in the application layer and aggregated per whole table in the data layer. Column granularity, present in the
works on provenance, does not automatically determine which rows contribute to a result [D1](#d1).

| Dimension | Distinction to keep | Risk of merging |
|---|---|---|
| Datum, object and field | Variable, instance and member actually read | Attributing to all the fields the influence of one alone |
| Table, column and row | Schema, attribute, key or selection predicate | Confusing provenance of the schema with contribution of the records |
| Version of the state | Producing write and consuming read | Connecting a read to a state already overwritten |
| Event and time | Activation, task/ISR, RTL cycle and clock domain | Joining events that belong to different samples or executions |

We propose identities composed of symbol, context and version, with optional references to sample, message or
transaction. Where the identity is not available, the loss of precision should stay visible. A filter can keep the
contribution of earlier samples; a queue can separate production and consumption; an interrupt can update the state
between two apparently consecutive instructions.

Time requires both measured values and order relations. Timestamps of different domains are not comparable without a
declared correspondence. A happens-before relation or a synchronisation edge can be informative even when no reliable
global clock exists. The sync-CFG offers a reference for reasoning on these links in the specific interrupt models
studied [E3](#e3).

### An example JSON designed to make a proof checkable

The following record is **a synthetic example designed here**: names, files and lines are invented; it is not a
standard format of the papers. It represents a hypothesis of link between an MMIO read and a software sample, keeping
explicit what is missing.

```json
{
  "schema": "proposal.flow-evidence.v0",
  "example_only": true,
  "id": "edge_mmio_sample",
  "from": {
    "id": "ADC_DATA",
    "kind": "mmio_register",
    "version": "conversion_k"
  },
  "to": {
    "id": "sample_buffer.value",
    "kind": "software_field",
    "version": "write_k"
  },
  "edge_type": "read_from",
  "guard": {
    "expression": "adc_ready && irq_enabled",
    "satisfiability": "unknown"
  },
  "granularity": {
    "source": "register",
    "destination": "field",
    "sample_identity": "k",
    "time_context": "ADC_ISR activation k"
  },
  "status": "hypothesized",
  "evidence": [
    {
      "kind": "source_location",
      "file": "example/drivers/adc.c",
      "line_start": 40,
      "line_end": 43,
      "revision": "example-revision"
    }
  ],
  "missing_evidence": [
    "board_config_to_register_mapping",
    "interrupt_delivery_model"
  ]
}
```

In the proposal, `extracted` would indicate a relation derived from source, configuration or model through an
identified rule; `observed` would require an associated event and execution; `hypothesized` would signal a plausible
link still lacking the proof required. These values describe **the origin of the single claim**, not universal levels
of truth. An extracted dependency can be conservative; an observed edge may not generalise.

For the same edge distinct records could be kept, one static and one observed, without one overwriting the other. A
possible confidence score should not replace assumptions and evidence: being very sure of a hypothesis does not turn
it into an observation.

### The chain sensor–MMIO–ISR–runnable–actuator

This chain is a useful case to test the proposal. The physical sensor should be connected to a hardware interface
through board and peripheral configuration; the MMIO register, to the actual read of the driver; the interrupt, to
its enabling and to the handler; the sample, to the version consumed by the runnable; the final command, to the write
and to the channel of the actuator.

Every crossing requires a different proof. The source can show a volatile read without identifying the device
connected. A configuration can name the handler without proving when it is executed. An RTE dependency can connect
ports and variables without identifying which sample crosses a queue. An updated PWM register demonstrates a digital
command in the model considered, not the mechanical effect really obtained.

We therefore propose a rendering that allows **explicit interruptions of the chain**: extracted stretch, hypothesised
join, observed stretch. The path should not automatically receive the status of its best documented edge. Interrupt
semantics and memory models must accompany the explanation. The ambiguity between indirect paths and direct edges
discussed in the reconstruction from RTL traces makes it particularly important to keep residual candidate edges
[H4](#h4).

<a id="proposed-evaluation"></a>

## 13. How to evaluate reconstruction and usefulness without confusing the metrics

### Four units of evaluation

We propose four separate levels: **edges, paths, properties and usefulness**. A result can improve at one level and
worsen at another. Eliminating many spurious edges can also remove the single join needed by a critical chain;
producing numerous properties does not demonstrate that they describe the functional requirement sought. The
distinction is relevant for interpreting property mining and policy checking [H3](#h3), [H1](#h1).

For edges or paths, with the unit $k$ fixed, we propose:

$$
P_k=\frac{TP_k}{TP_k+FP_k},\qquad
R_k=\frac{TP_k}{TP_k+FN_k}.
$$

The counts require first a matching criterion: type of the edge, direction, identity of the nodes, context,
granularity and guard if any. The matches must prevent duplicates of the same result from increasing the true
positives. A null denominator must be reported as undefined, with the counts, avoiding conventions that artificially
improve the mean.

For the **edges**, exact match and compatibility at a coarser granularity should be distinguished. A correct edge
between components is not a correct edge between fields. For the **paths**, source–destination reachability,
correctness of the intermediate sequence and availability of a feasible witness should be recorded separately. The
match of the endpoints should not count as exact reconstruction.

### Ground truth, limits of the search and properties

The ground truth should specify whether it derives from manual annotation, controlled generator, formal proof or
trace. The trace provides observed positives, but normally does not justify classifying as false all the static edges
that were not exercised. The cases not decidable with the oracle available must stay «unclassified» and appear in the
results. The dynamic oracles used for communications between services require this caution too [C7](#c7).

With loops and persistent state, the number of paths can be unbounded. Maximum length, unrolling, number of
activations and equivalence criterion must be declared. Recall with respect to the ground truth within these limits
should be distinguished from the coverage of the overall system. The reproduction of anomalies already found also
measures a capability different from the discovery of all possible anomalies [D3](#d3).

For the **properties**, the evaluation should cover satisfaction or violation with respect to requirements fixed
independently, validity of the counterexample, assumptions needed and coverage of the classes of requirement. The
classification «interesting for security» does not coincide with the truth of the property. Macro means per project
and micro means on the counts should be presented together when the sizes of the projects differ.

### Coverage, time cost and reproducibility

Coverage should have explicit denominators. A possible operational measure is:

$$
C_{output}=\frac{N_{inputs\ with\ a\ result}}{N_{inputs\ admissible\ a\ priori}}.
$$

Timeouts, crashes and empty results must stay in the account of the admitted inputs. The precision computed only on
the completed cases must be accompanied by this coverage. Coverage of the declared languages/frameworks, of the types
of communication, of the sources and of the behaviours exercised should also be separated. The coverage of
instrumentable branches or signals must not be renamed coverage of all possible states.

For the costs, parsing, linking between artifacts, constraint solving, trace generation and path extraction should be
recorded. The overall time measured from the start to the availability of the result is different from the time of
the last phase alone. In parallel execution, sum of the process times, elapsed time and resources used must be
distinguished. Comparing instrumentation, mining and reconstruction directly would ignore the different activities
measured by [H2](#h2), [H3](#h3) and [H4](#h4).

The protocol should collect distributions of the times, median, declared quantiles, maximum memory, size of the
artifacts and frequency of the timeouts, together with hardware, cache, licences and parallelism budget. No measure is
assigned here: they are elements of the protocol to collect.

### Reusable artifacts and usefulness for who verifies

The CellIFT artifacts offer designs and experimental infrastructure; the Isadora repositories offer traces and
outputs; the Simulink implementations allow dependencies and slicing to be studied [H2](#h2), [H3](#h3), [E2](#e2).
They are starting points, not automatically datasets with ground truth of complete chains. Public traces do not
eliminate possible proprietary dependencies needed to regenerate them; unpublished industrial models do not become
reproducible thanks to the availability of the tool.

We propose to build controlled cases with versioned sources, configurations, state and observations, putting them
beside real systems. The changes introduced to create errors should vary the semantic join, not only a name: wrong
channel, overwritten sample, incompatible condition, interrupted update. The real cases would serve to verify how far
the assumptions of the laboratory survive integration.

**Usefulness** finally requires concrete tasks: locating the origin of a command, explaining an unexpected dependency,
evaluating the impact of a change. The measures would be correct completion, time to the verified explanation, manual
interventions and share of edges without sufficient proof. The useful result is a checkable explanation, with the
missing joins visible; the number of nodes displayed or the plausibility of the textual description are not enough to
demonstrate it.

<a id="research-gaps"></a>

## 14. Gaps and suggested experimental programme

### 14.1 What remains open in the verified corpus

This section expresses **our comparative evaluation**. «Open» means that the included works do not provide a
sufficient validation for the question formulated; it does not mean that no researcher has addressed the topic. The
review has greater coverage of Android, Java/Spring, information-flow security and RTL, while it covers less directly
reactive frontends, process mining from usage logs and polyglot systems with complex deployment configurations.

| Research problem | What the corpus offers | Which additional proof would be needed |
|---|---|---|
| **End-to-end identity of the datum** | Column provenance, communication models and transactional dependencies, in distinct perimeters. [D1](#d1), [C7](#c7), [D3](#d3) | Annotations that follow the same field, record or aggregate across serialisations, keys, filters and persisted versions. |
| **Semantics of the transformations** | Roles in the pipelines, LLM extraction of lineage and inference of specific authorisation models. [D1](#d1), [D2](#d2), [C6](#c6) | Independent requirements on unit, granularity, population and expected state; evaluation of the cases in which the name is plausible but the meaning is wrong. |
| **Polyglot composition and configurations** | Specific web joins and framework/microservice models in the perimeter studied. [C3](#c3), [C4](#c4), [C7](#c7) | Systems with several languages, alternative configurations, proxies, services discovered at runtime and incompatible versions; measures per type of boundary. |
| **Reactive UI down to persistence** | UI–variable binding and navigation models, mostly Android. [U1](#u1), [U5](#u5), [U6](#u6) | Cases with shared stores, caches, invalidation, optimistic updates and concurrent responses; oracles on the value actually displayed. |
| **Semantically coherent units of review** | Partitions of the changes and acceptance of the groups. [R1](#r1), [R2](#r2) | Tasks with independently confirmed bugs, controls of the context and reviewers who verify properties, including relevant unchanged code. |
| **LLMs and fidelity of the flow** | Retrieval, completion, issue solving, specifications and classification of vulnerabilities. [L1](#l1), [L3](#l3), [L4](#l4), [L5](#l5) | Metrics on the fidelity of the single joins and on the explanations; separation between errors of the graph and interpretations added by the model. |
| **Complete HW/SW temporal flows** | IFT, property mining, RTL paths, AUTOSAR dependencies and interrupt semantics. [H2](#h2), [H3](#h3), [H4](#h4), [E1](#e1), [E3](#e3) | A benchmark that joins physical configuration, MMIO, ISRs, software state, runnables, buses and actuation, with identity of the samples. |
| **Journeys actually followed by users** | GUI graphs and explored or generated paths. [U2](#u2), [U3](#u3), [U4](#u4) | Usage events with sessions and context, correlated with the versions of the code; the extracted navigability is not enough to measure human behaviour. |

### 14.2 An initial set of experimental cases

**Original proposal to evaluate.** An initial benchmark should favour explicit and verifiable boundaries before
increasing the size. Every case should contain a correct version, a change that introduces a documented violation and
a legitimate variant that looks similar. The legitimate variants are needed to verify whether the analyser recognises
the property or only flags a suspicious pattern.

| Family of case | Information to provide | Synthetic violation to introduce | Legitimate variant useful as a control |
|---|---|---|---|
| UI and persistence | Rendering, handler, store, endpoint, response, transaction. | The UI keeps an optimistic value after an error and presents it as confirmed. | The UI keeps a draft explicitly not confirmed, provided for by the requirement. |
| Writer–reader and granularity | Queries, keys, filters, transformations and specification of the aggregate. | A reader treats a monthly total as a daily value. | The reader applies a declared and verifiable transformation of the granularity. |
| Events and derived state | Producer, schema, consumer, update policy and duplication. | A retry applies a non-idempotent increment twice. | The second message represents a second distinct operation with an identity of its own. |
| Configuration and DI | Profiles, beans, endpoints and contracts for every environment. | The path combines a client configuration with an incompatible service. | Two mutually exclusive configurations both realise the contract expected. |
| Concurrency and transactions | Invariants, consistency model, schedule and initial data. | A read uses a partially updated state and violates the invariant. | The earlier read is explicitly allowed for a non-critical effect. |
| Hardware and samples | Peripheral configuration, MMIO, ISR, buffering and periodicity. | The runnable uses a sample that was overwritten or associated with the wrong activation. | The requirement allows the last sample available and keeps its identity. |

These examples are neither new bugs discovered nor benchmarks already published. They serve to make verifiable the
difference between recovering a link and recognising the correctness of the behaviour. The case should document a
property before the tool is run, so as to avoid reinterpreting afterwards what the tool manages to find.

### 14.3 Suggested comparisons and ablations

We propose to compare a base of syntactic relations with successive extensions: framework models, configuration
links, analysis of values and dependencies, dynamic evidence and semantic contribution of the LLM. Every extension
should be evaluated on the boundary it means to resolve, keeping the other elements constant when possible. A larger
pipeline can improve the final result without clarifying which part produced the advantage.

For the LLM, the comparison should include the same model with context selected textually and with context selected
from the graph, controlling the budget. A further experiment should provide the correct graph annotated by hand: if
the result stays wrong, the problem cannot be attributed to the extractor alone. In the opposite direction,
deterministic queries on the graph would let one measure how much is obtainable without linguistic interpretation.
These are controls designed here, not results of the papers.

For real systems, we propose a split per repository and, when relevant, per family of framework. A random separation
of fragments of the same system can keep in the test conventions and structures already met. Revisions,
configurations, versions of the models and prompts should be frozen; the cases that require external components that
are not available should stay documented as exclusions or unclassifiable results.

The final experimental report should let the argument of every finding be reconstructed: **property → source →
transformations → joins → effect → proof or uncertainty**. The aggregate metrics would serve to compare the methods;
the checkable cases would serve to understand why they work or fail.

<a id="artifacts"></a>

## 15. Datasets, tools and conditions of reuse

**How to interpret availability.** «Page/repository open» means that the resource could be consulted during the
search; it does not mean that dependencies, builds, datasets or experiments were run. «Cited in the paper» means that
the link is documented by the source, but access and download can remain NV. Historical URLs that were not reached are
not declared definitively gone. The reference date is 11 November 2026.

The artifacts are not interchangeable: a taint benchmark contains sources and sinks; a GUI corpus contains states and
navigations; a set of PRs contains review problems; an RTL project can offer testbenches and traces. Building a
unified benchmark would require further annotations and joins. This is our evaluation of their use.

| Work | Artifact, verified availability and conditions |
|---|---|
| [D1](#d1) | Corpus and ground truth indicated in the paper at [aka.ms/vamsa](https://aka.ms/vamsa); current link not accessible in the check. |
| [D2](#d2) | Benchmark described in the paper; public release of the industrial corpus not verified. |
| [D3](#d3) | Tool, benchmark and experiments: [Kiarahmani/CLOTHO](https://github.com/Kiarahmani/CLOTHO) (repository open). OLTP-Bench, including TPC-C and SmallBank. |
| [C1](#c1) | Tool open: [lilicoding/soot-infoflow-android-iccta](https://github.com/lilicoding/soot-infoflow-android-iccta); author artifacts: [lilicoding.github.io/artefacts.html](https://lilicoding.github.io/artefacts.html). |
| [C2](#c2) | Author page open: [docteau.github.io/tools.html](https://docteau.github.io/tools.html); it points to [siis.cse.psu.edu/ic3](http://siis.cse.psu.edu/ic3), current availability of the download not verified. |
| [C3](#c3) | URL cited in the paper: [home.engineering.iastate.edu/~hungnv/Research/WebSlice](http://home.engineering.iastate.edu/~hungnv/Research/WebSlice); current availability not verified. |
| [C4](#c4) | [SpringJasmine/Jasmine](https://github.com/SpringJasmine/Jasmine) (open); microbenchmark: [SpringJasmine/Spring-micro-benchmarks](https://github.com/SpringJasmine/Spring-micro-benchmarks); taint integration: [SpringJasmine/FlowDroid_Jasmine](https://github.com/SpringJasmine/FlowDroid_Jasmine). |
| [C5](#c5) | Tool open: [tuhh-softsec/code2DFD](https://github.com/tuhh-softsec/code2DFD); dataset: [tuhh-softsec/microSecEnD](https://github.com/tuhh-softsec/microSecEnD) and DOI 10.5281/zenodo.7714926. Repository of the microSecEnD dataset open also in the final check. |
| [C6](#c6) | Tool and dataset open: [BolaRay-d/BolaRay](https://github.com/BolaRay-d/BolaRay); appendix of the study: [BolaRay-d/BolaRay/blob/main/appendix-study.pdf](https://github.com/BolaRay-d/BolaRay/blob/main/appendix-study.pdf). Repository open in the final check. |
| [C7](#c7) | Artifact DOI verified in the bibliography: [DOI 10.5281/zenodo.15050505](https://doi.org/10.5281/zenodo.15050505); download failed during the check. |
| [C8](#c8) | Replication package open: [M3SOulu/EMSE2025SAR-Replication](https://github.com/M3SOulu/EMSE2025SAR-Replication); benchmark: [M3SOulu/EMSE2025SAR-Benchmarks](https://github.com/M3SOulu/EMSE2025SAR-Benchmarks); tools: [M3SOulu/EMSE2025SAR-Tools](https://github.com/M3SOulu/EMSE2025SAR-Tools). |
| [U1](#u1) | GATOR toolkit: [web.cse.ohio-state.edu/presto/software/gator/](http://web.cse.ohio-state.edu/presto/software/gator/). Historical URL cited in the paper; current availability not verified because not reachable during the search. |
| [U2](#u2) | [sites.google.com/view/storydroid/](https://sites.google.com/view/storydroid/) offers the benchmark of ten apps; availability of a complete repository of the tool not verified. |
| [U3](#u3) | [sites.google.com/view/storydistiller/](https://sites.google.com/view/storydistiller/) verified as the page of the project; complete download of tool and dataset not verified. Preprint verified: [arXiv 2203.06420](https://arxiv.org/abs/2203.06420). |
| [U4](#u4) | [SceneDroid/SceneDroid](https://github.com/SceneDroid/SceneDroid) verified: folders sourcecode and experimentaldata, licence GPL-3.0. SceneDroid repository open in the final check. |
| [U5](#u5) | SUPOR tool and vocabulary described in the paper; repository and verifiable public dataset not found in the sources consulted. |
| [U6](#u6) | [SocietyMaster/FlowCog](https://github.com/SocietyMaster/FlowCog) declared open source in the paper and on the official page; opening the repository failed during the search, so current availability not verified. |
| [U7](#u7) | Archives cited in the paper: [mcislab.github.io/publications/2020/emse_parisa/Firefox-File-Level-Analysis.zip](https://mcislab.github.io/publications/2020/emse_parisa/Firefox-File-Level-Analysis.zip) and [mcislab.github.io/publications/2020/emse_parisa/Firefox-Directory-Level-Analysis.zip](https://mcislab.github.io/publications/2020/emse_parisa/Firefox-Directory-Level-Analysis.zip). URLs verified in the text; download not tried. |
| [U8](#u8) | MoDisco, KDM and jBPM described; code of the specific prototype and replicable dataset not verified. |
| [R1](#r1) | Industrial corpus not public; study prototype. |
| [R2](#r2) | Tool: [Symbolk/SmartCommitCore](https://github.com/Symbolk/SmartCommitCore); data: [Symbolk/SmartCommitEvaluation-Viz](https://github.com/Symbolk/SmartCommitEvaluation-Viz) (links verified in the paper; opening the second failed). Artifacts with the FSE available/reusable badges. |
| [L1](#l1) | [FSoft-AI4Code/RepoHyper](https://github.com/FSoft-AI4Code/RepoHyper) (repository open; checkpoint and RepoBench-R RSG declared available). RepoBench. |
| [L2](#l2) | [modelscope/modelscope-agent/tree/master/apps/codexgraph_agent](https://github.com/modelscope/modelscope-agent/tree/master/apps/codexgraph_agent); public benchmarks. |
| [L3](#l3) | [ozyyshr/RepoGraph](https://github.com/ozyyshr/RepoGraph) (repository open); SWE-bench Lite and CrossCodeEval. |
| [L4](#l4) | Tool [iris-sast/iris](https://github.com/iris-sast/iris); dataset [iris-sast/CWE-Bench-Java](https://huggingface.co/datasets/iris-sast/CWE-Bench-Java) (both open). |
| [L5](#l5) | LLMxCPG artifact indicated in the official USENIX source; FormAI/PrimeVul/ReposVul/SVEN. A complete download of all the experiments and of the versions of the datasets was not verified here. |
| [L6](#l6) | [FoundryHQ-AI/swe-prbench](https://github.com/FoundryHQ-AI/swe-prbench) (repository open); dataset indicated at [foundry-ai/swe-prbench](https://huggingface.co/datasets/foundry-ai/swe-prbench). |
| [H1](#h1) | Public implementation: [aferr/secverilog](https://github.com/aferr/secverilog). Dataset of paths with ground truth not verified. |
| [H2](#h2) | [comsec-group/cellift-meta](https://github.com/comsec-group/cellift-meta) contains toolchain, benchmarks, experiments and frozen versions of the five designs. In the repository Ariane is named CVA6. cellift-meta repository open in the final check. |
| [H3](#h3) | [cd-public/Isadora](https://github.com/cd-public/Isadora) and [cd-public/Isadora_soc](https://github.com/cd-public/Isadora_soc) include VCD traces and outputs. Isadora_soc open in the check. Radix is proprietary: availability of the traces and regeneration are different conditions. |
| [H4](#h4) | Reuses public VCDs of [cd-public/Isadora](https://github.com/cd-public/Isadora). The paper declares GitHub scripts, but the specific URL of the new extractor was not verified. arXiv DOI verified: 10.48550/arXiv.2606.13860. |
| [E1](#e1) | Repository of the analyser and dedicated dataset not verified. The illustrative case is described in the paper; no replicable industrial benchmark is available here. |
| [E2](#e2) | [McSCert/Reach-Coreach](https://github.com/McSCert/Reach-Coreach), attested by the authors' MATLAB Central page; [McSCert/Signature](https://github.com/McSCert/Signature). Industrial corpus not available. |
| [E3](#e3) | FreeRTOS 10.0.0 benchmark, [freertos.org](https://freertos.org). Dedicated repository of the analyser not verified. |
| [F1](#f1) | Complete paper; Wisconsin Program-Slicing project (historical). |
| [F2](#f2) | The paper describes the Joern prototype and the analysis of the Linux kernel. A frozen package that wholly reproduces the 2014 experiments was not verified. |
| [F3](#f3) | GUITA prototype; current repository not verified. Programs of the benchmark and SourceForge links described in table I. |
| [F4](#f4) | Site cited in the paper: [sseblog.ec-spride.de/tools/flowdroid/](http://sseblog.ec-spride.de/tools/flowdroid/); author page: [blogs.uni-paderborn.de/sse/tools/flowdroid/](https://blogs.uni-paderborn.de/sse/tools/flowdroid/). Current availability of the download not verified. DroidBench open: [secure-software-engineering/DroidBench](https://github.com/secure-software-engineering/DroidBench); fix version 1.0 to compare the 2014 results. |

<a id="sources"></a>

## 16. Primary sources and points of the text to check

The following links identify the text or the primary page used to verify the cards. When several versions exist, the
version that supports the numbers is specified in the matrix or in the reference. The project resources of uncertain
availability stay in [section 15](#artifacts); they are not used as proof of an experimental result. No unverified
reference is included to complete the thematic coverage artificially.

<a id="src-d1"></a>

### D1 — Sources and location

[Bibliographic card and results](#d1) · [Main bibliographic link](https://doi.org/10.1145/3394486.3403205).

- [Full text PDF](https://www.weimo.de/files/pub/2020/2020-KDD-Vamsa.pdf)
- [Author or institutional page (2)](https://www.microsoft.com/en-us/research/publication/vamsa-automated-provenance-tracking-in-data-science-scripts/)

**Where to check:** §§ 5–7; Tables 2–3; § 9 and Reproducibility

<a id="src-d2"></a>

### D2 — Sources and location

[Bibliographic card and results](#d2) · [Main bibliographic link](https://arxiv.org/abs/2508.07179).

- [arXiv text 2508.07179v1](https://arxiv.org/html/2508.07179v1)
- [arXiv entry 2508.07179](https://arxiv.org/abs/2508.07179)

**Where to check:** §§ 2,3,5; Tables 1–2

<a id="src-d3"></a>

### D3 — Sources and location

[Bibliographic card and results](#d3) · [Main bibliographic link](https://arxiv.org/abs/1908.05655).

- [arXiv text 1908.05655v1](https://arxiv.org/html/1908.05655v1)
- [arXiv entry 1908.05655](https://arxiv.org/abs/1908.05655)

**Where to check:** §§ 6–7; Tables 2–3

<a id="src-c1"></a>

### C1 — Sources and location

[Bibliographic card and results](#c1) · [Main bibliographic link](https://doi.org/10.1109/ICSE.2015.48).

- [Full text PDF](https://www.bodden.de/pubs/lbb+15iccta.pdf)
- [Author or institutional page (2)](https://research.monash.edu/en/publications/iccta-detecting-inter-component-privacy-leaks-in-android-apps/)

**Where to check:** Table III; corpus results; section on the limitations.

<a id="src-c2"></a>

### C2 — Sources and location

[Bibliographic card and results](#c2) · [Main bibliographic link](https://doi.org/10.1109/ICSE.2015.30).

- [Full text PDF](https://patrickmcdaniel.org/pubs/icse15b.pdf)
- [Author or institutional page (2)](https://pure.psu.edu/en/publications/composite-constant-propagation-application-to-android-inter-compo/)

**Where to check:** Table I; comparison of the candidate edges with Epicc; times and limitations.

<a id="src-c3"></a>

### C3 — Sources and location

[Bibliographic card and results](#c3) · [Main bibliographic link](https://doi.org/10.1145/2786805.2786872).

- [Full text PDF](https://www.cs.cmu.edu/~ckaestne/pdf/fse15_webslice.pdf)

**Where to check:** Tables of the applications and of the slices; correctness tests; limitations.

<a id="src-c4"></a>

### C4 — Sources and location

[Bibliographic card and results](#c4) · [Main bibliographic link](https://doi.org/10.1145/3551349.3556910).

- [Full text PDF](https://weihang-wang.github.io/papers/ASE2022-Jasmine.pdf)

**Where to check:** Table V; experiments on the call graph; limitations.

<a id="src-c5"></a>

### C5 — Sources and location

[Bibliographic card and results](#c5) · [Main bibliographic link](https://doi.org/10.1016/j.jss.2023.111722).

- [arXiv PDF 2304.12769](https://arxiv.org/pdf/2304.12769)
- [Author or institutional page (2)](https://tore.tuhh.de/entities/publication/9e9162e6-4baa-4202-b007-84883526ec9a)
- [arXiv entry 2304.12769](https://arxiv.org/abs/2304.12769)

**Where to check:** Table 2 (technologies); Table 4 (TP/FP/FN); time results.

<a id="src-c6"></a>

### C6 — Sources and location

[Bibliographic card and results](#c6) · [Main bibliographic link](https://doi.org/10.1145/3658644.3690227).

- [Full text PDF](https://leehaofeng.github.io/papers/2024-BolaRay.pdf)

**Where to check:** §5, Table 5; selection of the known cases; SELECT/DAL discussion; Mace comparison.

<a id="src-c7"></a>

### C7 — Sources and location

[Bibliographic card and results](#c7) · [Main bibliographic link](https://doi.org/10.1145/3728896).

- [Full text PDF](https://zhangt2333.github.io/pdf/issta25.pdf)

**Where to check:** Table 2 RPC/MBC; call graph and taint tables; limitations; artifact reference.

<a id="src-c8"></a>

### C8 — Sources and location

[Bibliographic card and results](#c8) · [Main bibliographic link](https://doi.org/10.1007/s10664-025-10686-2).

- [Publisher page](https://link.springer.com/article/10.1007/s10664-025-10686-2)
- [arXiv entry 2412.08352](https://arxiv.org/abs/2412.08352)

**Where to check:** §2.3 dataset; §§4–5 results/combinations; §6 limitations.

<a id="src-u1"></a>

### U1 — Sources and location

[Bibliographic card and results](#u1) · [Main bibliographic link](https://doi.org/10.1109/ASE.2015.76).

- [Full text PDF](https://lilicoding.github.io/SA3Repo/papers/2015_yang2015static2.pdf)

**Where to check:** Tables II–V: corpus, edges and tests; discussion of the limits; first page for the DOI.

<a id="src-u2"></a>

### U2 — Sources and location

[Bibliographic card and results](#u2) · [Main bibliographic link](https://doi.org/10.1109/ICSE.2019.00070).

- [Full text PDF](https://lingling-fan.github.io/llfan_files/icse2019_storydroid.pdf)
- [Author or institutional page (2)](https://research.monash.edu/en/publications/storydroid-automated-generation-of-storyboard-for-android-apps/)

**Where to check:** Evaluation on constructed and real apps; comparison with STOAT; user study and discussion of the
rendering.

<a id="src-u3"></a>

### U3 — Sources and location

[Bibliographic card and results](#u3) · [Main bibliographic link](https://doi.org/10.1109/TSE.2022.3159548).

- [arXiv PDF 2203.06420](https://arxiv.org/pdf/2203.06420)
- [arXiv entry 2203.06420](https://arxiv.org/abs/2203.06420)
- [Author or institutional page (3)](https://research.monash.edu/en/publications/automatically-distilling-storyboard-with-rich-features-for-androi/)

**Where to check:** §§5.1–5.2 for the results; §7 for the limits. The MAE/MSE values are the explicit ones, avoiding a
summary that apparently inverts their order.

<a id="src-u4"></a>

### U4 — Sources and location

[Bibliographic card and results](#u4) · [Main bibliographic link](https://arxiv.org/abs/2308.10228).

- [arXiv text 2308.10228v1](https://arxiv.org/html/2308.10228v1)
- [Official programme](https://conf.researchr.org/details/ase-2023/ase-2023-papers/56/Scene-Driven-Exploration-and-GUI-Modeling-for-Android-Apps)

**Where to check:** Evaluation on synthetic benchmarks and real apps; official ASE programme for the venue.

<a id="src-u5"></a>

### U5 — Sources and location

[Bibliographic card and results](#u5) · [Main bibliographic link](https://www.usenix.org/conference/usenixsecurity15/technical-sessions/presentation/huang).

- [Official page in the proceedings](https://www.usenix.org/conference/usenixsecurity15/technical-sessions/presentation/huang)
- [Full text PDF (2)](https://files.usenix.org/s3fs-public/cdn/sec15-paper-huang.pdf)

**Where to check:** §3.5 for the binding; §§5.1–5.4 for evaluation and denominators; official USENIX metadata.

<a id="src-u6"></a>

### U6 — Sources and location

[Bibliographic card and results](#u6) · [Main bibliographic link](https://www.usenix.org/conference/usenixsecurity18/presentation/pan).

- [Official page in the proceedings](https://www.usenix.org/conference/usenixsecurity18/presentation/pan)
- [Full text PDF (2)](https://cs.uwaterloo.ca/~yaafer/teaching/papers/sec18-pan.pdf)

**Where to check:** Dataset and experimental protocol; Table 5 for metrics and baselines. Accuracy 90.2% and recall
93.1% according to the headers. Title page and official author list for the BibTeX discrepancy.

<a id="src-u7"></a>

### U7 — Sources and location

[Bibliographic card and results](#u7) · [Main bibliographic link](https://doi.org/10.1007/s10664-020-09874-z).

- [Full text PDF](https://mcis.cs.queensu.ca/publications/2020/emse_parisa.pdf)
- [Publisher page](https://link.springer.com/article/10.1007/s10664-020-09874-z)

**Where to check:** Table 1 and description of the corpora; ground-truth protocols; evaluation at file and directory
level.

<a id="src-u8"></a>

### U8 — Sources and location

[Bibliographic card and results](#u8) · [Main bibliographic link](https://doi.org/10.1109/ITNG.2015.64).

- [Full text PDF](https://ris.utwente.nl/ws/files/5365897/07113499.pdf)
- [Author or institutional page (2)](https://research.utwente.nl/en/publications/an-approach-to-business-process-recovery-from-source-code/)

**Where to check:** Transformation rules; Table I of the case study; conclusion; institutional metadata.

<a id="src-r1"></a>

### R1 — Sources and location

[Bibliographic card and results](#r1) · [Main bibliographic link](https://doi.org/10.1109/ICSE.2015.35).

- [Full text PDF](https://cabird.com/pdfs/barnett2015helping.pdf)
- [Author or institutional page (2)](https://www.microsoft.com/en-us/research/publication/helping-developers-help-themselves-automatic-decomposition-of-code-review-changesets/)

**Where to check:** Introduction; §§IV–VI

<a id="src-r2"></a>

### R2 — Sources and location

[Bibliographic card and results](#r2) · [Main bibliographic link](https://doi.org/10.1145/3468264.3468551).

- [Full text PDF](https://www.cs.cmu.edu/~ckaestne/pdf/fse21_sc.pdf)
- [Official programme](https://2021.esec-fse.org/details/fse-2021-papers/20/SmartCommit-A-Graph-Based-Interactive-Assistant-for-Activity-Oriented-Commits)

**Where to check:** § 3; § 4.2–4.3; Table 2

<a id="src-l1"></a>

### L1 — Sources and location

[Bibliographic card and results](#l1) · [Main bibliographic link](https://arxiv.org/abs/2403.06095).

- [arXiv text 2403.06095v4](https://arxiv.org/html/2403.06095v4)
- [arXiv entry 2403.06095](https://arxiv.org/abs/2403.06095)
- [Official programme](https://conf.researchr.org/details/forge-2025/forge-2025-papers/14/RepoHyper-Search-Expand-Refine-on-Semantic-Graphs-for-Repository-Level-Code-Completi)

**Where to check:** Table 1; § 8; Appendix A.5

<a id="src-l2"></a>

### L2 — Sources and location

[Bibliographic card and results](#l2) · [Main bibliographic link](https://doi.org/10.18653/v1/2025.naacl-long.7).

- [Full text PDF](https://aclanthology.org/2025.naacl-long.7.pdf)
- [Official page in the proceedings](https://aclanthology.org/2025.naacl-long.7/)

**Where to check:** Tables 1–2; § 8; App. A.4

<a id="src-l3"></a>

### L3 — Sources and location

[Bibliographic card and results](#l3) · [Main bibliographic link](https://arxiv.org/abs/2410.14684).

- [Full text PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/4a4a3c197deac042461c677219efd36c-Paper-Conference.pdf)
- [Official page in the proceedings](https://proceedings.iclr.cc/paper_files/paper/2025/hash/4a4a3c197deac042461c677219efd36c-Abstract-Conference.html)

**Where to check:** § 3.1; Table 2; Appendix E

<a id="src-l4"></a>

### L4 — Sources and location

[Bibliographic card and results](#l4) · [Main bibliographic link](https://arxiv.org/abs/2405.17238).

- [Full text PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/582d4e27fa24168f3af1f4582655034b-Paper-Conference.pdf)
- [Official page in the proceedings](https://proceedings.iclr.cc/paper_files/paper/2025/hash/582d4e27fa24168f3af1f4582655034b-Abstract-Conference.html)

**Where to check:** § 5; Table 1; § 7

<a id="src-l5"></a>

### L5 — Sources and location

[Bibliographic card and results](#l5) · [Main bibliographic link](https://arxiv.org/abs/2507.16585).

- [Full text PDF](https://www.usenix.org/system/files/usenixsecurity25-lekssays.pdf)
- [Official page in the proceedings](https://www.usenix.org/conference/usenixsecurity25/presentation/lekssays)

**Where to check:** § 4.4; Tables 5–7; § 5

<a id="src-l6"></a>

### L6 — Sources and location

[Bibliographic card and results](#l6) · [Main bibliographic link](https://arxiv.org/abs/2603.26130).

- [arXiv text 2603.26130v1](https://arxiv.org/html/2603.26130v1)
- [arXiv entry 2603.26130](https://arxiv.org/abs/2603.26130)

**Where to check:** §§ 5–6; § 8

<a id="src-h1"></a>

### H1 — Sources and location

[Bibliographic card and results](#h1) · [Main bibliographic link](https://doi.org/10.1145/2694344.2694372).

- [Full text PDF](https://www.cs.cornell.edu/andru/papers/asplos15/asplos15.pdf)

**Where to check:** §2.2 (threat model); §6 and Tables 1–3 (evaluation); §6.2 (annotations and verification); §6.3
(overhead)

<a id="src-h2"></a>

### H2 — Sources and location

[Bibliographic card and results](#h2) · [Main bibliographic link](https://www.usenix.org/conference/usenixsecurity22/presentation/solt).

- [Official page in the proceedings](https://www.usenix.org/conference/usenixsecurity22/presentation/solt)
- [Full text PDF (2)](https://www.usenix.org/system/files/sec22-solt.pdf)

**Where to check:** §6 (implementation); §§7.2–7.4 and Figures 7–9 (performance); §§8.4 and 9 (limits). The paper is
sec22-solt.pdf; usenixsecurity22-solt.pdf is the artifact appendix.

<a id="src-h3"></a>

### H3 — Sources and location

[Bibliographic card and results](#h3) · [Main bibliographic link](https://doi.org/10.1007/s13389-022-00306-w).

- [Publisher page](https://link.springer.com/article/10.1007/s13389-022-00306-w)
- [Full text PDF (2)](https://cd-public.github.io/papers/2022/JCEN2022.pdf)

**Where to check:** §§5–6; Table 1; §§5.2, 5.3, 5.5, 6.1–6.4. Author PDF made of images: PDF pages 6–14 verified
visually.

<a id="src-h4"></a>

### H4 — Sources and location

[Bibliographic card and results](#h4) · [Main bibliographic link](https://arxiv.org/abs/2606.13860).

- [arXiv entry 2606.13860](https://arxiv.org/abs/2606.13860)
- [Full text PDF (2)](https://cd-public.github.io/papers/2026/INTCEC26.pdf)
- [Author's bibliography](https://cd-public.github.io/papers/byYear.html)

**Where to check:** §III (algorithm and ambiguity of the edges); §§IV–V (implementation and measures); §§VI–VII
(extended case and limits)

<a id="src-e1"></a>

### E1 — Sources and location

[Bibliographic card and results](#e1) · [Main bibliographic link](https://doi.org/10.5220/0006288707040713).

- [Publisher page](https://www.scitepress.org/PublishedPapers/2017/62887/)
- [Full text PDF (2)](https://www.scitepress.org/PublishedPapers/2017/62887/62887.pdf)

**Where to check:** §§4–6; Figures 3, 6–8; Tables 1–2; §7. Publisher's full text consulted.

<a id="src-e2"></a>

### E2 — Sources and location

[Bibliographic card and results](#e2) · [Main bibliographic link](https://doi.org/10.5220/0005236100500061).

- [Full text PDF](https://www.scitepress.org/papers/2015/52361/52361.pdf)

**Where to check:** §1 for the sizes of the models; §3 for Reach/Coreach and times; §6 for the confidentiality of the
models.

<a id="src-e3"></a>

### E3 — Sources and location

[Bibliographic card and results](#e3) · [Main bibliographic link](https://doi.org/10.1007/978-3-030-17184-1_25).

- [Publisher page](https://link.springer.com/chapter/10.1007/978-3-030-17184-1_25)
- [Full text PDF (2)](https://link.springer.com/content/pdf/10.1007/978-3-030-17184-1_25.pdf)

**Where to check:** §3 (task/ISR semantics); §§5–6 (sync-CFG and analysis); §§7.1–7.2 and Tables 2–3 (evaluation); §9
(developments and limits)

<a id="src-f1"></a>

### F1 — Sources and location

[Bibliographic card and results](#f1) · [Main bibliographic link](https://doi.org/10.1145/77606.77608).

- [Full text PDF](https://www.cs.odu.edu/~cmo/classes/old/cs791sp05/readings/HorwitzRepsBinkley90.pdf)
- [Author or institutional page (2)](https://research.cs.wisc.edu/wpis/abstracts/toplas90.abs.html)

**Where to check:** Abstract; SDG algorithm and slicing

<a id="src-f2"></a>

### F2 — Sources and location

[Bibliographic card and results](#f2) · [Main bibliographic link](https://doi.org/10.1109/SP.2014.44).

- [Full text PDF](https://comsecuris.com/papers/06956589.pdf)

**Where to check:** Abstract; §VII

<a id="src-f3"></a>

### F3 — Sources and location

[Bibliographic card and results](#f3) · [Main bibliographic link](https://doi.org/10.1002/smr.1650).

- [Text shared by the author](https://www.researchgate.net/publication/261442641_GUI_code_tracing_through_direct_program_interaction)
- [Author or institutional page (2)](https://repositorio.iscte-iul.pt/entities/publication/a13c5cf4-cf1b-4443-b19a-62d131cd687a/full)

**Where to check:** Table I for benchmarks and sizes; Figure 7 for times and speed-ups; discussion of the limits;
institutional metadata for year and DOI.

<a id="src-f4"></a>

### F4 — Sources and location

[Bibliographic card and results](#f4) · [Main bibliographic link](https://doi.org/10.1145/2594291.2594299).

- [Full text PDF](https://jacquesklein2302.github.io/papers/2014-PLDI-flowdroid.pdf)

**Where to check:** Table 1 DroidBench; Table 2 SecuriBench; §5 ICC and limitations.

<a id="query"></a>

## 17. Search strings to update the review

The following strings are **proposals to extend or update the search**. They are not presented as an exhaustive
register of the queries executed. The syntax of quotation marks, parentheses and operators must be adapted to the
database. After retrieval, full text, venue, version, evaluation and artifacts must be checked; the title alone does
not determine inclusion.

### 17.1 Provenance and data bugs

```text
("data lineage from source code" OR "data provenance static analysis")
AND ("column-level" OR "field-sensitive" OR "row-level" OR aggregation)

("program slicing" OR "system dependence graph" OR "code property graph")
AND (database OR SQL OR ORM OR persistence OR "shared state")

("semantic bug detection" OR "business logic")
AND ("data flow" OR "writer reader" OR granularity OR "derived state")
```

### 17.2 Joins between components and languages

```text
("inter-component communication analysis" OR "microservice dependency extraction")
AND ("static analysis" OR "taint analysis")

("dependency injection" AND "call graph")
OR ("frontend-backend" AND "API linking")

("cross-language call graph" OR "polyglot program analysis")
AND (HTTP OR RPC OR message OR event OR configuration)

("software architecture recovery" OR "data flow diagram")
AND (microservice OR Kafka OR RabbitMQ OR "service discovery")
```

### 17.3 Functionalities, processes and units of review

```text
("feature location" OR "concept location" OR "program comprehension")
AND (graph OR slicing OR "traceability link recovery")

("business process recovery from source code" OR "process mining from software")
AND (evaluation OR benchmark OR "case study")

("module clustering" OR "change impact analysis" OR "code review")
AND ("dependency graph" OR "activity-oriented" OR changeset)
```

### 17.4 UI, navigation and journeys

```text
("UI-to-code traceability" OR "GUI code tracing" OR "GUI ripping")
AND (data OR source OR binding OR callback)

("event-flow graph" OR "window transition graph" OR "scene transition graph")
AND (Android OR GUI OR testing OR reconstruction)

("user journey mining" OR "interaction trace" OR screencast)
AND ("source code" OR "feature location" OR "process mining")
```

### 17.5 LLMs, repositories and retrieval

```text
("repository-level code graph" OR "graph retrieval for code")
AND (LLM OR "large language model")

("LLM code review context" OR "repository-level code review")
AND (evaluation OR benchmark OR ablation OR graph)

("LLM-assisted static analysis" OR "code property graph")
AND (vulnerability OR "source sink" OR "semantic bug")
```

### 17.6 Hardware, interrupts and embedded models

```text
("hardware information flow tracking" OR "RTL information flow")
AND (path OR property OR trace OR evaluation)

("embedded software signal flow" OR "AUTOSAR data flow analysis")
AND ("static analysis" OR slicing OR runnable OR RTE)

("interrupt-driven" OR MMIO OR "sensor actuator")
AND ("program analysis" OR "data flow" OR "dependency graph")
```

To keep an update coherent with the perimeter of this review, we suggest the time filter from 2015 and a separate
retrieval of the antecedents cited by the selected works. A list of preferred venues is a starting point, not a
sufficient condition of quality: contribution, unit of the evaluation, baseline and access to the proof must be
checked. Works of adjacent venues stay relevant when they answer directly the join studied.

<a id="glossary"></a>

## 18. Glossary and reading conventions

The following definitions fix the use of the terms in the report. They do not replace the formal definition adopted by
each paper.

| Term | Meaning used in the document |
|---|---|
| **Alias / points-to** | Possible identity or relation between references of the program and abstract objects; useful to follow shared state and accesses to fields. |
| **AST** | Abstract Syntax Tree: syntactic structure of the program. |
| **CFG / ICFG** | Control-Flow Graph, intra/interprocedural: possible transfers of control in the model. |
| **PDG / SDG** | Program/System Dependence Graph: data and control dependencies; in the SDG also interprocedural links and summaries. |
| **CPG** | Code Property Graph: representation that integrates views of the code for traversals and queries; the concrete schema depends on the tool. |
| **Slice** | Portion of the program selected with respect to a criterion and to given dependencies. Not necessarily a single executable sequence. |
| **Backward / forward slice** | Portion that can influence the criterion / portion that can be influenced by it. |
| **Taint source / sink** | Marked origin and point of use or exit relevant to an analysis policy. The meaning depends on the specification. |
| **Lineage / provenance** | Origin and transformations of a datum or result, at a declared granularity. |
| **Granularity** | Unit at which a piece of information holds: service, function, object, field, column, row, message, sample or bit. |
| **DFD** | Data Flow Diagram: here mostly an architectural view of entities and communications; not necessarily lineage of single values. |
| **WTG / ATG / SceneTG** | Graphs with nodes for windows, activities or scenes of the UI; granularity and semantics of the transitions change. |
| **BPMN / KDM** | Process notation / metamodel to represent knowledge recovered from the software; used in the corpus for a transformation from the code to the process. |
| **Structural path** | Succession of edges present in the graph; it could combine incompatible conditions. |
| **Feasible path** | Succession for which compatible conditions exist in the declared model; an abstract solution can require concretisation. |
| **Trace** | Finite sequence observed during a specific execution or simulation. |
| **Observed journey** | Path of use derived from contextualised interaction events; to be distinguished from the sequences generated by an explorer. |
| **Ground truth / oracle** | Reference used to judge the result: annotations, generators, traces, specifications or independent verifications. Its coverage must be declared. |
| **Precision (P)** | Share of positive results judged correct: TP/(TP+FP), with explicit unit and denominator. |
| **Recall (R)** | Share of the positives of the reference that are recovered: TP/(TP+FN), in the declared perimeter. |
| **F1** | Harmonic mean of precision and recall: 2PR/(P+R). It does not make different units comparable. |
| **False discovery rate (FDR)** | Share of positive reports judged false: FP/(TP+FP). |
| **False positive rate (FPR)** | FP/(FP+TN). It does not coincide with FDR; some papers use an informal name, which is clarified here. |
| **Macro / micro** | Mean of the metrics over the groups / metric computed by aggregating the counts. They can produce different results. |
| **Percentage points (pp)** | Absolute difference between percentages; distinct from the relative percentage change. |
| **RR / reciprocal rank** | Inverse of the rank of the first relevant result; it is not the percentage of elements recovered correctly. |
| **acc@k** | Retrieval success within the first k results, according to the specific protocol of the benchmark. |
| **Rand Index** | Measure of agreement between partitions through pairs of elements; used here for clustering of changes. |
| **Ablation** | Experiment that removes or replaces a component while keeping the others controlled, to attribute the contribution. |
| **RTE / runnable / IRV** | AUTOSAR Runtime Environment / executable unit of the component / Inter-Runnable Variable. |
| **ISR / MMIO** | Interrupt Service Routine / Memory-Mapped I/O: interrupt handler and access to devices through memory addresses. |
| **RTL / IFT / VCD** | Register-Transfer Level / Information Flow Tracking / Value Change Dump for simulation traces. |
| **Happens-before** | Order relation associated with the model of execution and synchronisation; it does not always require global timestamps. |
| **Noninterference** | Property that limits the influence of certain information on observations; attacker model and temporal dimension are part of the definition. |
| **NR / NV** | Not reported in the source consulted / not verified in the search. |

**Note on the use of the report.** The proposals of graph, protocol and examples are reusable as a basis for
discussion or for an experimental design, keeping their label of unvalidated synthesis. To attribute a scientific
result, cite the work and the version indicated in the matrix, together with the metric and its perimeter. To select a
tool, check compatibility and availability of the artifact again: the report records the bibliographic verification at
the declared date, not the execution of the experiments.

<a id="appendix-a"></a>

## Appendix A. Works of the earlier review outside the corpus

An earlier review held 25 works. Ten of them are in the matrix with a more complete card: FlowDroid ([F4](#f4)), IccTA
([C1](#c1)), Jasmine ([C4](#c4)), WTG ([U1](#u1)), CPG ([F2](#f2)), CLUSTERCHANGES ([R1](#r1)), SmartCommit
([R2](#r2)), RepoGraph ([L3](#l3)), CodexGraph ([L2](#l2)), IRIS ([L4](#l4)). The other fifteen are below and **are
not part of the corpus of 38**.

**Quality of the verification:** weaker than that of the matrix. For every work the arXiv, DOI or publisher page was
opened; several numbers come from the abstract or from a secondary summary, and the cell says so. There is no location
in the text of the kind [section 16](#sources) gives for the 38. The authors of A5, A9, A10, A12 and A15 were checked
on the arXiv entries.

| ID, title and link | Authors; year; venue | Flow; technique; platforms | Reported results | Limits and status of the verification |
|---|---|---|---|---|
| **A1** — [GUI Ripping: Reverse Engineering of Graphical User Interfaces for Testing](https://doi.org/10.1109/WCRE.2003.1287256). [Author copy](https://www.cs.umd.edu/~atif/pubs/MemonWCRE2003.pdf). | Memon; Banerjee; Nagarajan. 2003. WCRE. Foundational. | Operational/UX, event-flow. Dynamic: depth-first visit of the running GUI. Windows, Java Swing. | GUI forest, event-flow graph per component, integration tree; 4 Java apps, WordPad, Yahoo Messenger, WinZip. In WordPad, main window: 69 system-interaction events. | The model must be checked and corrected by the tester. Ripping times not verified. |
| **A2** — [PolyCruise: A Cross-Language Dynamic Information Flow Analysis](https://www.usenix.org/conference/usenixsecurity22/presentation/li-wen). | Li; Ming; Luo; Cai. 2022. USENIX Security. | Data between languages. Hybrid: static symbolic dependencies per language, then dynamic analysis independent of the language. Python–C. | Dynamic Information Flow Graph built from the events. 14 unknown cross-language vulnerabilities (NumPy among them): 11 confirmed, 8 CVEs, 8 fixed. | Dynamic: it covers only the executed paths. Python–C only. |
| **A3** — [Reconstructing the Holistic Architecture of Microservice Systems using Static Analysis](https://doi.org/10.5220/0011032100003200). | Bushong; Das; Cerny (authors from Crossref). 2022. CLOSER, pp. 149–157. | Technical (HTTP between services) and data (entities). Static on Java bytecode. Spring Boot. | On a microservice testbed: 135 of the 153 connections found by hand (18 missing, about 12%). Manual enumeration about 1.5 hours. | Only the `RestTemplate` client. Numbers from a [secondary summary](https://www.researchgate.net/publication/357990564_Using_Static_Analysis_to_Address_Microservice_Architecture_Reconstruction). |
| **A4** — [Static Analysis of Dynamic Database Usage in Java Systems](https://doi.org/10.1007/978-3-319-39696-5_30). | Meurice; Nagy; Cleve. 2016. CAiSE. | Data: from the code to tables and columns. Static. Java with JDBC, Hibernate, JPA. | For every access point, the reconstructed SQL queries and the tables and columns touched; according to the authors the first approach that translates ORM accesses into queries. | Very dynamic queries reconstructed in part. Numbers not extracted. |
| **A5** — [Statically Checking Web API Requests in JavaScript](https://arxiv.org/abs/1702.03906). | Erik Wittern; Annie T. T. Ying; Yunhui Zheng; Julian Dolby; Jim A. Laredo. 2017. ICSE. | Technical, from the frontend to the API. Static: string analysis. JavaScript. | Requests extracted (URL, method, data) and compared with the Swagger specifications. | It evaluates conformance to the specification, not the link to the code of the controller. Numbers not verified. |
| **A6** — [Comparing Software Architecture Recovery Techniques Using Accurate Dependencies](https://doi.org/10.1109/ICSE.2015.136). | Lutellier; Chollak; Garcia; Tan; Rayside; Medvidovic; Kroeger. 2015. ICSE (SEIP). | Architectural. Static and clustering. C/C++, Java. | Symbol dependencies give a better recovery than `include` dependencies: the quality of the input dependencies weighs more than the clustering algorithm. | Costly ground truth. Result read from [secondary sources](https://www.researchgate.net/publication/313866417_Measuring_the_Impact_of_Code_Dependencies_on_Software_Architecture_Recovery_Techniques). |
| **A7** — [Feature location in source code: a taxonomy and survey](https://doi.org/10.1002/smr.567). | Dit; Revelle; Gethers; Poshyvanyk. 2013. J. Softw. Evol. Process. Foundational. | Functional: from the feature to the code. Survey of static, dynamic and textual techniques. | Taxonomy with 9 dimensions; 89 articles classified. | Survey: no new experiment. |
| **A8** — [Flexeme: Untangling Commits Using Lexical Flows](https://doi.org/10.1145/3368089.3409693). [Author copy](https://partachi.com/papers/untangle.pdf). | Pârțachi; Dash; Allamanis; Barr. 2020. ESEC/FSE. | Data, control and names, to split a commit. Static: δ-PDG over several versions with name flows, agglomerative clustering with Weisfeiler-Lehman kernel. C#. | Accuracy 0.81 (+0.14 over the state of the art), 32 times faster. | Artificially tangled commits. About 10 seconds per commit: slow for interactive use. |
| **A9** — [LocAgent: Graph-Guided LLM Agents for Code Localization](https://aclanthology.org/2025.acl-long.426/) ([arXiv:2503.09089](https://arxiv.org/abs/2503.09089)). | Zhaoling Chen; Xiangru Tang; Gangda Deng; Fang Wu; Jialong Wu; Zhiwei Jiang; Viktor Prasanna; Arman Cohan; Xingyao Wang. 2025. ACL. | Functional: from the issue to the code. LLM on a heterogeneous directed graph (files, classes, functions; imports, invocations, inheritance). Python. | 92.7% accuracy at file level; cost about 86% lower with fine-tuned Qwen-2.5-Coder-32B; +12% Pass@10 in issue resolution. Numbers from the abstract. | Evaluation centred on Python. |
| **A10** — [LLMDFA: Analyzing Dataflow in Code with Large Language Models](https://arxiv.org/abs/2402.10754). | Chengpeng Wang; Wuqi Zhang; Zian Su; Xiangzhe Xu; Xiaoheng Xie; Xiangyu Zhang. 2024. NeurIPS. | Data, from source to sink. LLM with parser and SMT solver. Java, Android apps. | Dataflow facts per function composed into paths, feasibility validated with SMT. On average 87.10% precision and 80.77% recall; F1 up to +0.35. | Hallucinations reduced, not eliminated. The CFG is needed as input. |
| **A11** — [An Empirical Study on Concurrency Bugs in Interrupt-Driven Embedded Software](https://doi.org/10.1145/3597926.3598140). | Chao Li; Rui Chen and others (from Crossref). 2023. ISSTA, pp. 1345–1356. | Control and concurrency between hardware and software. Empirical study. Industrial embedded. | 132 bugs from 102 industrial software systems; 5 patterns; 14% involve nested interrupts. | Industrial data not public (deduction). |
| **A12** — [Automatic Detection, Validation and Repair of Race Conditions in Interrupt-Driven Embedded Software](https://arxiv.org/abs/2305.17869) (SDRacer). | Yu Wang; Fengjuan Gao; Linzhang Wang; Tingting Yu; Ke Wang; Jianhua Zhao; Xuandong Li. 2023. arXiv; the entry calls it a draft of a published article, venue not verified. | Control and data on variables shared between tasks and ISRs. Hybrid: static, symbolic execution, simulation. Embedded C. | It detects, validates and repairs the races. | Numbers not extracted. |
| **A13** — [Efficient data race detection for interrupt-driven programs via path feasibility analysis](https://doi.org/10.1007/s11227-024-06189-4) (IntRace). | Jingwen Zhao; Yanxia Wu; Jibin Dong (from Crossref). 2024. J. Supercomputing 80(15), pp. 21699–21725. | Control and data: races with the ISRs. Static with path feasibility. Embedded C. | Fewer false positives than the earlier static analyses, on benchmarks and 9 real programs. | Numbers not extracted. |
| **A14** — [Hardware Information Flow Tracking](https://doi.org/10.1145/3447867). | Hu; Ardeshiricham; Kastner. 2021. ACM Computing Surveys. | Hardware flow at bit, gate and RTL level. Survey. | GLIFT as the first consolidated precise IFT technique; at gate level all flows, also implicit and timing ones, become explicit. | Cost and scalability at gate level. |
| **A15** — [LLM-IFT: LLM-Powered Information Flow Tracking for Secure Hardware](https://arxiv.org/abs/2504.07015). | Nowfel Mashnoor; Mohammad Akyash; Hadi Kamali; Kimia Azar. 2025. arXiv; presented at IEEE VTS 2025 according to the entry. | Hardware flow. LLM: hierarchical analysis of the dependencies on the RTL. | The abstract declares 100% success on the Trust-Hub cases at IP and SoC level. | From the abstract only. |

Three indications of the earlier review that the matrix does not repeat:

- **The join by string is the weak link that was measured.** In the static link between endpoints and client calls
  about 12% of the connections escape (A3); the conformance of JavaScript requests is measured on the specification,
  not on the code that answers (A5).
- **The quality of the dependencies counts more than the algorithm that groups them** (A6): a clustering over
  imprecise edges inherits the imprecision.
- **Where the LLM traces the flow alone, tools that constrain it are needed** (A10): parser and SMT reduce the
  hallucinations, they do not eliminate them. The best supported role remains labelling and navigating a graph built
  by the analysis ([L3](#l3), [L4](#l4), A9).

Works considered and not verified in either review: Amandroid, Joern as a tool, GUITAR as a tool, ARCADE, Bunch, CHI
works on user journey mining. The absence is not a judgement on their relevance. Architecture recovery is covered,
with more recent works, by [`graph-construction-literature.md`](graph-construction-literature.md), which does not
verify ARCADE and Bunch either.
