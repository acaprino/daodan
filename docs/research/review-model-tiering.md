# Tiering the harness's models: evidence and application to the review

This note founds how a model configuration would be qualified for a family of reviews before the senior review may
choose it. The review is prepared by `daodan/core/review_roster.py` (`compute`) and `daodan/core/composition.py`
(`bind`) over the catalog, roles and contracts of `daodan/review/`; the decision is
[Route reviewer models deterministically over qualified configurations](../adr/2026-11-07-route-reviewer-models-deterministically-over-qualified-configurations.md),
whose status is Proposed. Nothing of this note is implemented: no model is qualified, there is no probe or
qualification table, every job inherits the session model, and `benchmarks/model-routing/` does not exist. Daodan
lists the models of a harness through Mukade (`engines.list_models`) for the pipeline's model tasks; the review does
not read that list.

Linked note: [programmatic automatic routing](review-model-routing.md). Here the profile of the candidates is built;
the other note decides which configuration to use for each job.

## TL;DR

1. **Discovering is not qualifying.** The runner's catalog identifies the configured candidates; a probe verifies one
   behaviour through that harness; only an evaluation pertinent to the review can support a capability level.
2. **Price, context and quality stay separate.** Price serves to choose among suitable candidates, context to verify
   compatibility and use of the information. Neither assigns T1–T4 by itself.
3. **Qualify configurations, not commercial names.** The measure concerns model/alias, provider, effort, prompt, tools
   and review method. The results of a model without tools do not automatically qualify the corresponding agent.
4. **T1–T4 are a convention of the plugin, not a scientific standard.** If useful, they must represent qualification
   levels per review family, with public criteria. An unknown candidate stays unclassified, it does not become T1.
5. **Recommended first implementation:** a normalized catalog, small deterministic probes, a review benchmark with an
   oracle of the findings and a versioned table. QueRE is a possible later experiment: it needs many queries and a
   learned predictor.

## Scope and method

The primary HTML texts of the versions indicated were read, with a check of the methodological sections, of the
results and of the pertinent limits; the relevant appendices were consulted when available. It is neither a systematic
review of the whole literature nor a reproduction of the experiments.

The numerical results below are **reported by the authors**, not measures of the plugin. The operational proposals are
explicitly distinguished from the conclusions of the papers. The linked artifacts are those the sources indicate:
their code was not run or audited. The versions are pinned to make the reading traceable, without claiming they are
always the most recent.

## Cited papers

| ID | Paper, authors and version | What it studies | Use in the plugin and main limit |
|---|---|---|---|
| H1 | Dylan Sam, Marc Finzi, J. Zico Kolter. [Predicting the Performance of Black-box LLMs through Self-Queries](https://arxiv.org/html/2501.01558v2), 2025, arXiv v2. [QueRE code](https://github.com/dsam99/QueRE). | Features obtained by querying black-box models; prediction of correctness, detection of adversarial prompts and distinction between models. | Behavioural profiling is possible, but supervised and costly compared with a simple compatibility check. |
| H2 | Xiaoyan Bai, Aryan Shrivastava, Ari Holtzman, Chenhao Tan. [Know Thyself? On the Incapability and Implications of AI Self-Recognition](https://arxiv.org/html/2510.03399v1), 2025, arXiv v1. [Code](https://github.com/ChicagoHAI/self-recognition). | Recognition of outputs and awareness of the model's family. | Do not use a model as an authority on the ranking; do not confuse attribution of outputs with self-description. |
| H3 | Kiran Kate, Yara Rizk, Poulami Ghosh, Ashu Gulati, Tathagata Chakraborti, Zidane Wright, Mayank Agarwal. [How Good Are LLMs at Processing Tool Outputs?](https://arxiv.org/html/2510.15955v2), 2025, arXiv v2. [Dataset and code](https://github.com/LongFuncEval/toolJSONprocessing). | Understanding of real JSON responses, length, position, schema, code generation and direct answer. | The probes must also check the use of the tool's result; it is not an evaluation of end-to-end tool calling. |
| H4 | Adarsh Prasad Behera, Jaya Prakash Champati, Roberto Morabito, Sasu Tarkoma, James Gross. [Towards Efficient Multi-LLM Inference: Characterization and Analysis of LLM Routing and Hierarchical Techniques](https://arxiv.org/html/2506.06579v1), 2025, arXiv v1. | Survey of routing, cascade and operational constraints. | Separate quality, latency and cost; it provides neither a universal classification of models nor a validation on our review. |
| H5 | Shweta Ramesh et al. [Automated Code Review Using Large Language Models at Ericsson: An Experience Report](https://arxiv.org/html/2507.19115v2), 2025, arXiv v2; the [record](https://arxiv.org/abs/2507.19115v2) declares acceptance at ICSME 2025. | Java review with the enclosing method extracted by Tree-sitter and evaluation by developers. | Evaluate the system in the real workflow; small sample, preliminary results and no automatic classifier of models. |

Of H1 the v2 was read; the arXiv record lists a v4 with the title «Predicting the Performance of Black-box LLMs through
Follow-up Queries», accepted at NeurIPS 2025 and not read here. Presence on arXiv is not, by itself, attestation of
peer review. The editorial status is given only when it results from the source consulted. The papers on defect review
and security agents, shared by the two notes, are analysed as R4–R5 in the
[routing note](review-model-routing.md#cited-papers).

## Critical reading

### H1 — QueRE: useful signals, not an interview on capabilities

The method generates an answer to the task, asks follow-up questions and uses the answer probabilities, together with
other signals, as input of a linear classifier. The paper describes about **50 elicitation questions** as sufficient
for good performance in its setting (§3.1); when the API does not expose probabilities, it proposes estimating them by
sampling, at additional cost. Part of the questions was generated with GPT-4 (§3.2).

The experiments (§4) include open and closed QA, among them Natural Questions, SQuAD, BoolQ, HaluEval and DHate, and
Llama and GPT models. The main evaluation uses AUROC to predict the correctness of an answer: it is a different
measure from a reviewer's success in finding a defect. In Table 1, on BoolQ and GPT-4o-mini, the classification
between a model with a harmless system prompt and an adversarial one reaches **0.9547** with QueRE, against **0.5725**
for pre-confidence alone. On the CodeContests setting the corresponding accuracy reaches **1.0000**: this is
recognition of the adversarial influence the authors set up, not perfect detection of bugs in arbitrary code.

The distinction between architectures/sizes (§4.3) is promising for detecting substitutions between known candidates.
It is not a cryptographic attestation of identity, nor a guaranteed qualification of a model never observed. The paper
also observes that sequences of language not interpretable as questions can provide useful features (§4.5): the
predictive signal does not demonstrate faithful introspection.

**To use:** the idea of measuring behaviour and stability of a black-box service. **Not to import into the MVP:**
dozens of follow-ups for every review, or a learned classifier presented as routing without AI. If tried, compare it
with a simple table of results, including labels, additional calls and the cost of requalification.

### H2 — Declared identity and recognition of outputs are different problems

Ten models produce two corpora of **1,000 texts**, of about 100 and 500 words respectively; each model evaluates its
own texts and the others' (§3). The binary task has an apparently strong baseline: always answering «not mine» gives
**90%** accuracy. Attribution to one of the ten models has a random baseline of **10%**.

Recognition of the author stays near chance. There is however an inconsistency in the version read: the introduction
and §4 swap the association between corpus length and the values **10.3% / 10.9%**. The robust result to report is the
interval near 10%, not which length wins. In the 500-word corpus, **97.7%** of the attributions go to GPT or Claude,
which make up only 40% of the generators.

The «Who are you?» test (§5) gives recognition of the model's own family at **100% for nine models**, while GLM reaches
50%, over ten rollouts. This evaluation uses GPT-4.1-mini as judge. The paper does not show that all self-descriptions
are false: it shows that recognising the family does not imply correctly attributing the outputs, knowing the exact
ID or impartially classifying the other models.

**To use:** names such as `mini`, `flash`, the brand and the model's opinion are not qualification rubrics. **Gap:**
the paper does not test prices, available tools, gateway limits or effort mapping; the authority for these data must
therefore stay in the runner/configuration, by engineering choice and not by an experimental result of H2.

### H3 — Tool calling and understanding of the result need separate tests

The dataset comprises **1,298** questions on responses of six real endpoints: 580 extractive, 394 filtering, 324
aggregation. The authors build the ground truth with Python code and evaluate **15 models** (§§2–3). The average JSON
responses of the different endpoints go from about 24,000 to 74,000 **characters**, not to be confused with tokens.
The controlled experiments on length reach instead 80,000 tokens according to the tokenizer the paper indicates.

The text reports **77%** as the best accuracy of GPT-4o and finds sensitivity to length, position of the records,
structure and type of question. Generating code to filter/aggregate and providing the schema can help; it is not a
uniform advantage for every question and model (§§4.1–4.6). The metrics include normalized exact match, `contains` and
an LLM judge: the latter is explicitly described as permissive and subject to false positives (§3.1).

The JSON projection of §4.7 reduces the average size from **60,968 to 5,056 characters**, with reported improvements
of 8–38 points depending on the model. But it selects the data already knowing the correct answer: it is an
**experimental oracle**, not a filter ready for production.

**To use:** fixtures with realistic JSON, records with the same name, similar fields, values changed at every trial
and an answer verifiable by code. Test extraction and aggregation separately. For our tools, prefer small and
pertinent structured outputs, preserving evidence and identifiers. **Not to deduce:** correctly produced JSON does not
prove native structured outputs; finding a value in 80k tokens does not certify interprocedural review at 80k tokens.

### H4 — A multidimensional profile instead of a single ranking

The survey distinguishes initial routing from hierarchical/cascade inference, and considers constraints of compute,
memory, energy, latency, cost, scalability and modality (§§II–IV). Many of the methods described use learned
predictors: the presence of an `argmax` or a threshold in the last step does not make the whole system free of ML.

**To use:** measure cost and latency of the complete path and filter compatibility first. The survey's proposal of an
aggregated metric does not justify summing dollars, seconds and recall directly without normalization and explicit
preferences. For a small plugin, distinct metrics and a selection among qualified configurations are enough; there is
no need to implement the whole taxonomy.

### H5 — Real review: context and usefulness before model size

The pipeline extracts the diff and the enclosing Java method with Tree-sitter, invokes the LLM and collects feedback
in the Gerrit/VS Code workflow (§§III–V). Eight of the nine experts complete the first survey on ten methods. In the
fifteen-day trial, **4/9** declare a saving of time; the criticisms include useless explanations, inaccuracies and
irrelevant content (§VI).

The comparisons between 7B and 13B models do not support a universal ranking. The text declares 36 pairwise
evaluations, but the votes shown in Table II sum to **22**, without an explicit reconciliation: report the
discrepancy, do not use those numbers to assign tiers. The 15 snippets with artificially inserted bugs, all found,
are also declared easy by the authors.

**To use:** a benchmark with the context our plugin provides and a judgment of the findings, plus a check of
usefulness with developers. **Not to deduce:** the enclosing method is enough for any defect; 13B is always better
than 7B; a pleasant review equals a correct review.

## What it means for the plugin

### The code as it is

The pertinent component is `plugins/senior-review`. Its [review_roster.py](../../daodan/core/review_roster.py),
`compute`, produces `rigor`, `roster`, `signals`, `required_specialists`, `grounding` and `gaps`. That `rigor`
describes the **scrutiny of the review** (`quick`, `standard`, `deep`), not an LLM model.

[composition.py](../../daodan/core/composition.py), `bind`, builds the jobs with scope, input mode, permissions,
candidate, knowledge selection and digests of the role bodies. It selects neither model nor effort. The
[verification panel](../../plugins/senior-review/skills/review-quality-gates/references/verification-panel.md)
prescribes inheriting the session model, and the isolated worker's role declares `model: inherit`. The research does
not change that rule.

In one observation of the `opencode.models` catalog of one provider, the catalog exposed IDs, variants and costs, but
not context limits or tool/schema capabilities. A threshold `cost.tier.context.size` was a **pricing band**, not a
context window. This observation is not a guarantee for every provider; an adapter must follow the host's actual
schema.

### Proposal: five steps, one qualification table

1. **Enumerate through the runner that will execute the jobs.** Use the SDK/API/configuration actually available,
   handle pagination and allowlists, keep exact IDs. The reviewers' catalog (`daodan/review/catalog.toml`) holds
   roles, not models. A catalog of another service does not automatically widen the executable candidates.
2. **Normalize only the data used.** Provider/model identity and variants; prices with units and conditions;
   limits/capabilities only when the source declares them. An absent value stays unknown. `active` does not prove
   accessibility, an absent price does not mean free, an `auto` alias does not mean a fixed model.
3. **Verify compatibility through the same adapter.** A small suite checks response, tool round-trip, output structure
   and the context needed. The result is pass/fail/unknown with evidence: it is not yet a tier.
4. **Measure real reviews on selected configurations.** Few candidates and initial efforts, the same inputs and
   contract, confirmed defects and correct controls. Separate the evaluation of the model at fixed context from the
   end-to-end evaluation of the agent.
5. **Publish reusable qualifications.** Per review family and configuration, save measured coverage,
   precision/recall, cost, latency, sample sizes and version of the test. The router reads this table; it does not
   repeat the probes at every dispatch.

No new database is needed: for the first experiment, versioned JSON/JSONL artifacts in the benchmark and the state
mechanism the host uses are enough. The final choice of persistence depends on the integration, not on these papers.

### Minimal probes and meaning of the result

| Test | Concrete fixture | Local oracle | What it does not demonstrate |
|---|---|---|---|
| Access | A short request to the exact candidate and variant | API outcome, timeout, provider error, response | Quality, physical identity of the backend or future stability |
| Tool round-trip | A fictitious read-only tool with typed arguments; it returns a random value known to the test | Valid name/arguments and exact use of the value returned | Reliability on all tools or correctness of the review |
| Output | A simple schema with required fields, enums and types | A deterministic validator on the result | Native support for the schema if the adapter uses only a prompt; JSON backticks are not enough |
| Context | Known information at start/middle/end, a dependency between two portions and distractors; sizes close to the expected jobs | Expected answer, request accepted, tokens and observable truncation | The real maximum window or reliability on arbitrary code; a retrieval error does not prove truncation |
| Effort | The same case and the same limits, two variants documented or exposed, paired replicas | Acceptance of the parameter, available telemetry, quality and cost | A universal correspondence `high = high`; different latency/tokens do not prove the internal mapping |

Run pertinent negative controls: a tool that returns an error, a schema not satisfied, insufficient context, a variant
refused. If the parameter is accepted but the host does not attest its application, the **requested configuration**
can be evaluated as a black box, leaving the mapping unknown. Do not label it as verified internal effort.

### A minimal model for the data

| Logical artifact | Necessary content | Reason |
|---|---|---|
| Catalog snapshot | Runner/provider/model identity, variants, the metadata actually available, source and date | Reproduce what was selectable, without inferring missing capabilities |
| Qualification result | Exact configuration, family/cases tested, outcomes, counts and metrics, cost/latency, fingerprint of adapter/prompt/tool/dataset | Tie capability and measure to the configuration tested |
| Routing decision | Existing job, configuration chosen, version of the profile/policy and reason | Explain and reproduce a choice without copying bodies, code or secrets |

These are responsibilities of the data, not three new mandatory services. The routing note specifies how to reuse the
existing jobs. Credentials and private content of the tasks do not belong in the model catalog.

### How to use T1–T4 without inventing a ranking

**Proposal, to be validated:** within a single review family, use four cumulative levels of cases passed. T1 covers
local checks; T2 adds dependencies between functions; T3 adds contracts between components; T4 adds
adversarial/temporal/controversial cases with causal proof. To obtain T4 the requirements of the earlier levels must
also be passed: a good result on the most complex group is not enough.

This taxonomy is an editorial starting point, not a scale the papers demonstrate. The minimum thresholds of recall,
maximum noise and acceptable uncertainty must be decided on the benchmark and on the risk of the domain. If the data
do not distinguish four levels, keep fewer or leave the field unassigned. Routing can work with explicit
qualifications without a tier number.

A model can qualify better for review of contracts than for concurrency. A higher effort can cost more without
passing an additional qualification. A model unsuitable for the T1 cases is not a «cheap T1»: it is unqualified for
that family. Do not reuse the roster's `rigor` field; if the level is persisted, it must have a distinct name,
`model_tier`, in the profile and not in the rigor contract.

### Rules for incomplete cases

| Situation | Proposed behaviour |
|---|---|
| New model or changed alias | No automatic promotion; probes and qualification before automatic selection |
| Necessary capability unknown | Exclude for that job, or keep the execution the user explicitly chose without declaring it qualified |
| Price absent | Do not treat it as zero; a rigid economic limit requires a reliable rate/limit |
| Rate limit, timeout or access denied | Record an availability error, do not automatically lower the judgment on cognitive capability |
| Prompt, tool, adapter or backend changed | Verify which measures have become stale; requalify the dependent ones. A change of price alone requires recomputing the costs, not necessarily all the quality tests |

For an automatic alias without stable identity, the subject measured can be the service. The profile must say so and
expire or be rechecked according to an explicit policy: the papers read do not fix a universally correct TTL.

## Benchmark to prepare

Proposed path, not created: `benchmarks/model-routing/`. A single dataset shared with the router avoids keeping two
truths. Its README distinguishes proposed parameters from measured results, as `AGENTS.md` requires.

1. **Fixtures and ground truth.** For each defect: snapshot, minimum input available to the reviewer, cause, affected
   path, activation conditions and correct version. Include independent clean cases and bug/fix pairs, as well as
   cases with intentionally incomplete context.
2. **Cheap pilot.** A feasibility example only: 12 bug/fix pairs, three candidates, two variants and two replicas
   produce `12 × 2 × 3 × 2 × 2 = 288` review executions, plus the probes. It is not a sample size sufficient to certify
   the recall of rare defects. Verify cost and availability first; do not launch the matrix indiscriminately.
3. **Evaluation of the findings.** An executable test can prove the defect, but not that the finding describes that
   cause. Verify cause/location/conditions, deduplicate and use human adjudication for doubtful semantic
   equivalences. A new but true report must not be marked false only because it is missing from the original list.
4. **Separation of the data.** Calibration and held-out per repository/bug family/time, without splitting a bug/fix
   pair between the two sets. Check contamination, leakage of the patches and stability under rephrasing; do not
   count the replicas as new independent defects.
5. **Qualification decision.** Report recall of the defects, precision of the confirmed findings, false alarms on the
   clean cases, incomplete coverage, protocol errors, denominators, uncertainty, total cost and latency. Compare the
   base effort too: a larger budget is not automatically better.

To make the sample-size problem concrete: with zero errors on 20 independent cases, the one-sided 95% binomial upper
bound on the error rate is about 14%, not zero. It is a statistical illustration, not a threshold approved for the
plugin.

## Development decisions the research makes possible

| Proposed decision | Basis | Observable criterion before adopting it |
|---|---|---|
| Runner catalog + probes separate from quality | Engineering distinction; H1/H3 on behaviour | A candidate listed but not invocable does not enter the qualified ones |
| Qualification per family and configuration | H1/H3/H5; R4/R5 in the linked note | On a change of role or context a non-pertinent result is not reused |
| Cost as a criterion among the suitable, not as a tier | H4 and the absence of a price→quality calibration in the works read | A cheap model that fails the findings is not selected because it is cheap |
| No self-report as authority | H2, with the distinction between family and capability | The text «I am the best/I have 1M of context» changes neither catalog nor profile |
| MVP by rules and table; QueRE only in a later comparison | Cost/method of H1 and the design constraint of simplicity | No call to an LLM classifier to assign the model to an already qualified job |

## Checks and residual limits

The primary texts and the local contracts cited were consulted; the discrepancy of the Ericsson votes was checked
arithmetically. The inspection of the code concerns roster, composition and the dispatch/verification instructions: it
does not attest all the integrations of all the hosts.

No probes on the candidates, review benchmarks, billing measures or tests of the effort mapping were run. No T1–T4
threshold is therefore validated. The initial host, the priority families, the economic criterion and the tolerance
to errors remain to be defined. The evidence read supports the single checks; it does not certify an end-to-end
pipeline ready for the plugin.

Open before any tier is assigned to a commercial name: the first review family and its set of confirmed defects.
