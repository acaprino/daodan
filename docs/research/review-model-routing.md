# Programmatic automatic routing of reviews: research and proposed operational specification

This note founds the rule by which the senior review would choose a model and an effort for each job without asking
another model. The jobs it would route are those `daodan/core/composition.py` (`bind`) builds from the roster of
`daodan/core/review_roster.py` (`compute`), over the catalog and roles of `daodan/review/`; the decision is
[Route reviewer models deterministically over qualified configurations](../adr/2026-11-07-route-reviewer-models-deterministically-over-qualified-configurations.md),
whose status is Proposed. The router is not implemented: no code selects a model or an effort, every job inherits the
session model, and the benchmark `benchmarks/model-routing/` does not exist.

Prerequisite: [profiling and tiering of the harness's models](review-model-tiering.md). That note produces qualified
candidates; this one defines how to use them for a job without entrusting the selection to another LLM.

## TL;DR

1. **A router without AI is feasible:** filters of compatibility and authorization, lookup of empirical
   qualifications, choice of the minimum estimated cost with a stable tie-break. The quality of the choice depends on
   the table and on the rules, not on their deterministic execution.
2. **Separate three decisions:** which checks are needed, which models are qualified, which configuration costs least
   for the job. The existing roster governs the first; it is not to be replaced by a ranking of models.
3. **Select model and effort together**, using the host's native labels. Number of samples, token limit, tool budget
   and reasoning effort are different controls: the papers offer no universal conversion.
4. **The cascade is not free:** a second review costs even when the first is not enough. Missing context requires
   context; zero findings is not a certificate of correctness; protocol errors are not automatically limits of
   reasoning.
5. **Start from rules and measure on our task.** The surveys include ML, LLM judges and bandits; RADAR uses ML and LLM
   review. They are not demonstrations that a regex policy or four universal tiers keep the quality.

## Scope and reliability

The primary texts of the versions below, the methodological sections and the pertinent results were consulted, with
targeted appendices. For R5 the 21-page PDF was read. For the two surveys, taxonomy and reported results of other
works are distinguished: the latter do not become independent replications. The metrics are attributed to the
authors; they are not Daodan results.

The note connects the literature to the code, but it is neither approval of a new architecture, nor authorization to
change model, nor authorization to automate merges. The proposals are a starting point for development and
benchmarks, not validated requirements. The versions are pinned: the record of R1 also lists a v3, accepted by TMLR
in 2026, and that of R3 a v2, not analysed here.

## Cited papers

| ID | Paper and version | Type of evidence | Practical relevance |
|---|---|---|---|
| R1 | Yasmin Moslem, John D. Kelleher. [Dynamic Model Routing and Cascading for Efficient LLM Inference: A Survey](https://arxiv.org/html/2603.04445v2), 2026, arXiv v2. | Survey on selection among distinct LLMs, not MoE inside one model. | Distinguishes when the decision is taken, which signals are used and how the choice is computed. |
| R2 | Zhiyuan Zhai, Bingcong Li, Bingnan Xiao, Ming Li, Xin Wang. [Adaptive Test-Time Compute Allocation for Reasoning LLMs via Constrained Policy Optimization](https://arxiv.org/html/2604.14853v1), 2026, arXiv v1. | Solve-then-Learn method and mathematical benchmarks. | Marginal utility of compute; important limits for a deterministic transposition, described below. |
| R3 | Chris Adams et al. [Automating Low-Risk Code Review at Meta: RADAR, Risk Calibration, and Review Efficiency](https://arxiv.org/html/2605.30208v1), 2026, arXiv v1. | Observational industrial study of a review and landing pipeline. | Separate admissibility, risk, semantic review and validation; it is not a router of models without ML. |
| R4 | Junyi Lu, Lili Jiang, Xiaojia Li, Jianbing Fang, Fengjun Zhang, Li Yang, Chun Zuo. [Towards Practical Defect-Focused Automated Code Review](https://arxiv.org/html/2505.17928v2), 2025; [record](https://arxiv.org/abs/2505.17928v2) with Spotlight acceptance at ICML 2025. [Artifact](https://zenodo.org/records/14779175). | C++ review on real fault reports, context, multiple reviewers and validator. | Measure findings and false alarms; qualify roles/configurations, not only the base model. |
| R5 | Ziyu Chen, Qiangpu Chen, Yuwei Li, Taiyan Wang, Shiwen Ou, Qingsong Xie, Lu Zhang, Zulie Pan. [Do LLM Vulnerability-Detection Agents Reason Better? An Empirical Decomposition of Robustness, Resistance, and Grounding](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.28), ESEM 2026, pp. 28:1–28:21. [Declared replication package](https://github.com/cielverse/llm-vuln-agent-reasoning-eval). | Controlled comparisons between context, agent, verification and multi-role on six models. | Do not attribute to orchestration the gains of retrieval; evaluate robustness, grounding and cost. |

H4, the survey of Behera et al., and H5, the Ericsson experience, are read in the
[tiering note](review-model-tiering.md#cited-papers): they complete respectively the evaluation of the operational
constraints and the integration into the workflow. For R1–R3 no peer review is assumed from availability on arXiv
alone. The artifacts cited were not run.

## Critical reading of the papers

### R1 — A final threshold does not make the whole router free of ML

The taxonomy (§1.4) distinguishes three axes: decision before/after generation or multi-stage; signals of the query,
metadata of the models, response and feedback; rules, classifiers, bandits or reinforcement learning. It is the most
useful distinction for our requirement.

A router can be deterministic in execution and still depend on embeddings or learned predictors. For example, the
survey describes SCOPE as a learned estimate of correctness/cost followed by a selection by rules (§5.1). UniRoute
adds new models by evaluating them on existing clusters, but uses representations and clustering (§4). These are not
equivalent to a lookup table built on declared review families.

The cascade (§7) decides after a first response and must estimate its reliability. Verbalized confidence is not
automatically calibrated (§6); the survey also reports supervised approaches that improve it. No percentage of saving
of the methods cited is transferred to the plugin.

**Application:** classification of the job from data already available, explicit constraints, an empirical table and
a stable tie-break. Evaluate the cascade separately: do not add it only because it exists in the literature.

### R2 — Allocation of compute: a useful idea, controls and guarantees not to over-interpret

The paper maximizes expected accuracy under a constraint of average cost. The offline phase estimates utility per
input/budget; a Lagrangian penalty produces oracle actions; a classifier learns to predict them. In the experiments
(§5.1), the budget is the **number of sampled responses** in `{1, 2, 4, 8, 16}`, aggregated by self-consistency, not
the API parameter `reasoning_effort`.

The dataset uses 200 MATH questions and 200 GSM8K; three backbones and four model/dataset combinations. The authors
collect 48 responses per question, reporting **38,400 calls** overall (Appendix E.4). XGBoost uses 16 features,
including the entropy obtained with an LLM call: so it does not satisfy our requirement of selection without
additional inference.

Table 1 reports, for DeepSeek-V3 on MATH at maximum average budget 3, accuracy **0.575** and average cost **2.73**,
against **0.517** and cost **2.00** for Fixed-b. It is a comparison under the same ceiling, not at identical actual
consumption. The gains do not become a guaranteed saving in dollars; the cost of the entropy feature is to be
accounted in any comparison of ours. The paper's replicas are on three seeds; the pooled ablation of Table 2 uses a
different setting and is not to be merged with the main table.

**A theoretical limit found in the reading.** Appendix C.4 states that the relaxation over stochastic policies has
only deterministic vertices even after the intersection with the budget constraint. This step does not hold in
general. Counterexample: one input, costs `1, 2`, utilities `0, 1`, budget `1.5`. The admissible deterministic policy
has utility 0; a 50% mixture has average cost 1.5 and utility 0.5. The intersection introduces a fractional vertex.
The computation was verified locally with rational arithmetic, not by replicating the paper. Moreover Appendix E.3
explicitly declares stochastic mixing to reach exact budgets.

This remark limits the use of the guarantee for our discrete deterministic case; it does not show that all the
empirical measures are false. Bisection on a step function does not by itself guarantee a deterministic allocation
that saturates every budget exactly.

**Application:** measure the marginal benefit of every configuration; do not assume more compute always helps. **Not
to adopt without a new check:** the guarantee of deterministic optimality, the LLM feature or the samples→effort
conversion. For few candidates it is enough to enumerate the admissible choices.

### R3 — RADAR: deterministic admissibility around learned components

RADAR combines classification of the source of the diff, admissibility rules, a learned Diff Risk Score, LLM semantic
review and validation checks (§2). The DRS is a predictor of negative outcomes, mainly production incidents; it is
not a simple function of the number of lines. The percentile threshold governs which diffs enter the flow, not which
LLM model is assigned.

The paper reports over **535,000 diffs reviewed** and **331,000 landed**, with an approve rate of **60.31%** after
the widening of the threshold. Revert and incident rates are reported respectively as 1/3 and 1/50 of the non-RADAR
ones. These ratios are not isolated causal effects of the automatic review: the diffs are selected by risk, the
assignment is not random and infrastructure/policy can change (§6). The full specification of the
difference-in-differences model and the diff-level data are not published in the text.

The work uses the expression «reduction of over 330%» of the median time to close: it cannot be interpreted as a
normal percentage reduction of a non-negative time. It is therefore not reused as a measure of effectiveness. A
reconciled definition and denominator would be needed.

**Application:** clear admissibility rules, recorded reasons, thresholds calibrated per domain and monitoring of the
results. **Not to transfer:** Meta's percentiles, LLM confidence ≥8/10 as a universal threshold, or auto-landing in
the plugin. RADAR does not prove an automatic tiering of models and does not authorize skipping mandatory checks.

### R4 — A review configuration can change the precision/recall trade-off

Evaluation on **45 real fault reports** of four C++ repositories, with 12 logic errors, 31 security ones and two
performance ones (Appendix K). Context slicing, number and roles of the reviewers, meta-reviewer, validator and
prompting are compared. The main models are open-weight from 70B to 405B; the precision/quantization conditions are
not all identical (Appendices L–N).

KBI measures the recovery of the key bugs. FAR counts as noise the comments not referred to the bug of the fault
report: it does not coincide with the normal probability of a false positive on clean code. The authors themselves
acknowledge that some comments so penalized could indicate true problems (Appendix V). CPI harmonizes KBI and the
complement of FAR: it does not replace the separate analysis of both.

A practical comparison (Appendix O, Table 10, Left Flow slicing): a Llama-3.1-70B reviewer and a 405B validator
produce **KBI 17.78, FAR1 55.74, CPI1 25.37**; 405B in both roles produces **20.00, 75.37, 22.07**. The mix improves
CPI and reduces FAR, but loses recall. It is not an improvement on every axis and does not demonstrate a measured
economic saving. The inverse setup does not keep the same results.

**Application:** choose per job/role, then verify the end-to-end combination too. Do not automatically assign the
same model to discovery and verification for symmetry; do not promote a combination because it maximizes only an
aggregated metric. The numbering of valid lines eases verification, but an existing line does not prove the finding.

### R5 — First attribute the benefit to the context, then to the agent

The design separates a single prompt (C1), replay of the observations the agent chose (L1), ReAct (C2), self-review
(C3), a verifier isolated from the trace (C4) and multi-role composition (C5). The main benchmark comprises **150
vulnerable/fixed pairs**, 300 functions, with three strata of difficulty and six models. SecVulEval and
SV-TrustEval-C provide complementary controls (§§3–4).

For DeepSeek-V3.2 (Table 5), from C1 to C2 F1 rises from **0.351 to 0.630**, but pair accuracy rises only from
**0.068 to 0.122**; L1 is already at **0.116**. The rate of «vulnerable» predictions rises from **0.270 to 0.805**.
The aggregated gain therefore does not demonstrate a corresponding improvement in distinguishing bug and fix. For
other models the direction changes: it is not a rule «agents always get worse».

Perturbations without semantic change increase the C1→C2 flip rate on five models out of six (§5.2). The citations of
evidence stay weak; metrics and denominators of grounding depend on the eligible subsets (§5.4). The causal audit of
50 traces, evaluated by one author, classifies 30% as causal: exploratory support, not universal ground truth.

Verification blind to the misleading hint reduces the damage in the particular stress test D2; it does not mean that
any second pass or different model is independent. The L1 replay uses context selected by C2: the attribution is
conditional on that retrieval policy. Its cost of replay alone **does not include the cost needed to produce the
trace**. Table 9 shows for DeepSeek-V3.2 average C1/C2/C4 costs of **0.003 / 0.026 / 0.044 USD** per sample;
comparisons transferable only to that specific setup.

**Application:** a paired benchmark, correct cases, realistic perturbations, causal proofs, independent inputs when
the method requires them and the cost of the whole workflow. Changing model does not compensate for passing the
verifier the same contaminated premise.

## Boundary in the plugin's code

| Point | Behaviour in the code | Consequence for development |
|---|---|---|
| [review_roster.py](../../daodan/core/review_roster.py), `compute` | Computes rigor, roles, obligations, signals, grounding and gaps. A threshold on the callers of a changed symbol and sensitive signals raise the rigor; size alone (files, modules) does not. None of it measures the quality of a model. | Reuse signals and obligations; do not duplicate a second analyser of the diff to assign the model. |
| [composition.py](../../daodan/core/composition.py), `bind` | Produces jobs with members, scope, input mode, permissions, candidate and digests. `light` requires exactly one discovery job. | The selection happens after the job and its content are known, before dispatch; it changes neither the number nor the members of the roster. |
| [composition.md](../../plugins/senior-review/skills/review-preparation/references/composition.md), section «Execute and account» | Dispatch through the host's isolated binding; report and provenance tied to the job; prepared records immutable. | Place the choice in the dispatch adapter/record without retroactively mutating the prepared review. |
| [verification-panel.md](../../plugins/senior-review/skills/review-quality-gates/references/verification-panel.md), «Adversarial Verification» | The verifier inherits the session model. | Before automation an opt-in extension of the host contract is needed. Without it a selection function could only advise, not impose the override. |
| [review_roster.py](../../daodan/core/review_roster.py), `check` | Checks the dispatched roles, the critic and the schema, not model/effort compatibility. | Add the check of the selection at the point that governs dispatch, without presuming that `check` does it. |

These are candidate integration points, not a complete audit of the consumers. Before implementing, the actual
invocation, the validators of the record, the accounting of tokens/costs and the retry behaviour must be located in
the chosen host. The host's code is outside this note.

## Proposed minimal procedure

### Inputs and output

The router receives the **prepared job** and its obligations, the signals already computed, the profile of the
harness's candidates, the authorized policy and the residual budget. To classify the request it uses identifiers of
role/members and structured data, not an LLM that interprets the prompt again.

The configuration is the pair `(model_id, effort)` in the corresponding provider/adapter. The qualification is tied
to the job's contract too: a security-review profile is not automatically applied to the premise auditor. For a
composed job all the required members must be covered, or a specifically evaluated composition; the simplest
specialty is not enough.

The minimal logical output is the configuration chosen, a reference to the profile/policy and the reason, associated
with the existing `job_id`. If no choice is possible, it returns a distinguishable reason: incompatibility,
unqualified quality, insufficient data, economic constraint or unauthorized override. These are proposed outcomes,
not fields present in the schema.

### Selection rule

For a job `j`, form the set `A(j)` of the configurations that:

1. are admitted by the policy and selectable through the current binding;
2. support the technical requirements of the job, including the context needed;
3. are qualified for the obligations and the class of cases of the job, with a profile that is not stale;
4. respect the operational/economic constraints defined;
5. keep isolation, permissions and obligations of the review method.

Among these choose the minimum total estimated cost; on a tie use estimated latency and finally stable IDs. In
declarative form:

```text
if the user explicitly chose a configuration:
    verify compatibility and contract; do not silently replace it
otherwise, if automatic routing is not authorized:
    keep the session inheritance the current contract prescribes
otherwise:
    compute A(job) with purely programmatic filters
    if A(job) is empty: return cause and gap, without automatic dispatch
    choose min(A(job), key=(estimated_cost, estimated_latency, provider, model, variant))
    fix the decision in the dispatch record before the invocation
```

It is proposal pseudocode, not an executed implementation. The inheritance in use is not to be described as a
«qualified model» while no measures exist. An explicit override stays a choice of the user and must keep any gaps
visible.

Deterministic reproducibility holds for the same job, snapshot of the profiles, policy, budget and available state.
If prices or availability change, the choice can change: recording the snapshot avoids a false promise of an always
identical output.

### Signals to reuse without turning them into quality

| Signal | Proposed use | Inference to avoid |
|---|---|---|
| Role, members, scope, kind | Identify the qualifications required | A global tier suits every reviewer |
| Interfaces, effects, dependencies, sensitive paths | Select the most pertinent benchmark classes and requirements | A regex demonstrates presence/absence of a defect |
| Number of files/modules/callers | Describe the context and activate rules already calibrated | A long diff is necessarily hard; a short diff is safe |
| Gaps of the context | Request evidence or keep the review incomplete | Raising the effort creates the missing information |
| Estimated input, prices, latency | Filter compatibility and order the suitable ones | A costly model or a large context implies better recall |

Not all the signals are needed in every job. Start from the fields already available and add a feature only if a
benchmark shows a routing error it resolves.

### Cost, budget and concurrency

Estimate input/output, cache only if actually applicable, reasoning billed according to the provider, tools and
retries. Then record the observed consumption separately from the estimate. Effort is not a universal cost
multiplier.

An expected average cost does not guarantee a rigid ceiling. If the contract requires a spending limit, enforceable
limits of the host and a conservative estimate/reserve must exist; if they are missing, declare the limit
non-guaranteeable instead of inventing a maximum price. An unknown price is not a zero cost.

In parallel dispatch, do not let two jobs read the same residual budget and both consume it. Reuse the host's
ledger/accounting for an atomic reservation and reconcile the consumption at the end, with `job_id` as the identity
to avoid logical double charges. It is a requirement of the possible integration, not a new service to build if the
host offers it.

### Escalation: distinct triggers, no universal automatic ladder

| Event | Proposed action | Limit |
|---|---|---|
| Tool/schema failed | Limited retry or a compatible configuration according to policy | Keep the protocol failure distinct from the missed detection of the bug |
| Context missing or truncated | Retrieve pertinent context or keep a gap | More effort does not repair an absent premise |
| Model temporarily unavailable | A fallback qualified for the same obligations, if authorized | Do not use an inferior model only because it answers |
| Critic/verification reports incomplete coverage | Apply the existing requirement and re-evaluate resources/context | Do not eliminate lenses, members or independence to fit the budget |
| No finding or high confidence | No special closure based on these signals alone | An empty output can be a false negative; confidence requires calibration |

A possible cascade must have a maximum of attempts and a total budget, compared with direct selection. In `light` do
not introduce a hidden second discovery job; if the work requires more jobs, the explicit passage to the mode the
method prescribes applies. A retry must stay traced and not pretend that two executions are one measure.

## Practical material to take into development

### Five circumscribed interventions

1. **Discovery adapter of the initial host.** Translate the real catalog without guessing variants or limits; reuse
   identity and authentication of the runner. Tests: pagination, same names across providers, absent price, automatic
   alias, unknown capability.
2. **Shared empirical profiles.** Use the fixtures and the data model of the
   [tiering note](review-model-tiering.md#benchmark-to-prepare). Test: a profile with a different
   prompt/tool/provider does not silently qualify the current job.
3. **Pure selection function.** Structured input, no network and no LLM. Test the filter of the obligations, the
   minimum of cost, the tie-break, no candidate and the user's explicit selection. Do not replace
   `review_roster.compute`.
4. **Binding and accounting.** In authorized opt-in mode, apply the model/effort actually supported; record the
   decision before the call and the consumption after. Tests: parameter refused/ignored, concurrent jobs, retries and
   immutable prepared record.
5. **Replay and end-to-end comparison.** Compare the policy with fixed configurations and the session inheritance;
   measure quality and cost including tools, verification and retries. Adopt only a policy that satisfies criteria
   chosen before the final test.

This order defines technical dependencies, not an approved plan or a delivery estimate. No new ML dependency is
needed for the proposed MVP; any learned predictors must justify themselves against the simple baseline.

### Benchmark of the router

Use the same proposed path `benchmarks/model-routing/`, without duplicating the qualification corpus. Separate two
levels of test:

| Level | Comparison | What it demonstrates |
|---|---|---|
| Unit/replay without models | Synthetic profiles and then recorded outcomes; the same policy/input produces the same choice | Correctness of the rules, compatibility, handling of the budget and reproducibility; not quality of the findings |
| Real held-out reviews | The same cases, a fixed cheap qualified configuration, a fixed more capable qualified one, the session inheritance and the router | The actual trade-off on defects, noise, cost and latency in our harness |

An oracle that chooses a posteriori the cheapest correct result can be reported as an **experimental upper bound**,
not as an implementable policy: it knows the answers. The replay of context of R5 can isolate the effect of a
configuration, but the economic benchmark must also charge the construction of that context.

Measure recall per family/severity, precision of the confirmed findings, false alarms on the clean cases, accuracy
of the bug/fix pairs, protocol failure rate and completion of the obligations. Count operational errors, missing
cases and non-adjudicated findings separately; do not exclude the failures to make the router look better. Report
total cost and end-to-end latency, with queues/parallelism made explicit and percentiles only if the sample size
makes them sensible.

Use splits per repository or defect family and keep together bug/fix and variants of the same fixture. Select
thresholds on calibration, freeze them, then evaluate the held-out. A change of the thresholds after seeing the test
requires a new uncontaminated test. The replicas measure variability, they do not widen the number of independent
defects.

### Proposed observable acceptance criteria

| Requirement | Test |
|---|---|
| The router does not use AI to choose | Execution with network and model invocations disabled, profiles already available |
| No loss of obligations | Members, scope, permissions, isolation and verifications identical before/after the choice |
| Unknown does not equal supported | A case with a tool/context requirement without evidence does not enter automatic selection |
| No silent override | The default mode keeps the session contract; override only with an authorized policy |
| Quality/cost demonstrated separately | Held-out results with thresholds and margins set in advance, denominators and intervals; a saving not obtained by omitting checks |

Values of minimum recall, non-inferiority margin, maximum noise and budget are not fixed by these papers: they are
decisions to take for the first review family. The note invents no numerical product target.

## Conclusion and checks

The minimal sustainable solution is **existing roster → prepared job → filters on measured profiles → choice of
model/effort → authorized dispatch → existing verification and accounting**. The numerical tier is optional for the
decision; it serves only if it compresses real qualifications without hiding differences between domains.

Roster, composition and the local contracts cited were inspected, the papers of the two selections consulted and the
rational counterexample to the relaxation of R2 verified. The authors' benchmarks were not reproduced, their
repositories not audited, and dispatch/billing/models of the harness not tried. The inconsistencies found in the
sources are reported, not resolved by supposition.

Open before implementing: the initial host and the authorization of the binding extension, the first review family
and the quality criteria, with the session inheritance as the baseline. The practical material above allows the
hypothesis to be developed and put to the test; it does not prove that the router saves while keeping recall in the
plugin.
