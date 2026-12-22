# Senior Review maintainer playbook

[Architecture](README.md) · [Review service](services/review.md) · [Reviewer catalog](../reference/plugins/senior-review-catalog.md) · [Run a review](../../plugins/senior-review/README.md)

Use this playbook when changing a reviewer, a skill, a selection rule, a job or the way Daodan reports coverage.
Start with one defect that a review should find. **What must one reviewer see together to recognise it, and
what would disprove it?** Follow that question from the first signal to the final report.

## Find the first place the review lost the evidence

Suppose a dependency update lets the build omit the default icons. The normal view gets its icons from a
React provider. When a child fails, an error boundary replaces the subtree containing that provider.
If the recovery view requires an icon and has no other source for it, rendering can fail before the user
sees the Retry button.

A manifest change already forces a deep branch review. That alone says nothing about who checks the recovery
view. Before changing the React mandate, inspect what happened to the evidence.

| Question | Inspect | If the answer is no |
|---|---|---|
| Did the map connect the changed package to the application? | Package identity, declaring unit, direct imports and the path to the view | Check the producer and record missing edges or unresolved loaders. |
| Did the right specialist survive selection? | `required_specialists` and the bound jobs' `specialist_ids` on this scope | Inspect the trigger, exclusions and composition. A role can be a member of another job. |
| Did the worker receive the relevant locations? | The prepared job, the queued assignment and the actual brief | Restore the missing paths or member at the handoff. |
| Did someone examine both ends? | The delivery, partial reads and, when available, the worker's read history | Identify the missing read, denied access or split between jobs. |
| Did the reviewer connect the facts? | The discovery result and the counterevidence it considered | Refine the responsible role's causal check if it missed a demonstrated failure. |
| Did the finding reach the report with the right status? | The original finding, consolidation decision and independent verdict | Check for a mistaken merge, a disputed premise or a verification limit. |

If the run did not retain the evidence needed to answer a question, record that uncertainty. A missing finding
alone cannot tell you where the review failed.

## Ten design principles

### 1. Give each defect class an owner

Name the contract at risk and the observable consequence. Use the
[defect taxonomy](../../plugins/senior-review/skills/defect-taxonomy/SKILL.md) to classify the failure and
the [catalog](../reference/plugins/senior-review-catalog.md) to find its owner. Extend the existing mandate
when it already covers that failure.
Create a separate role only for a distinct responsibility. Define its triggers, counterevidence and the
neighbouring role that takes over at each boundary. A composition reuses those members.

### 2. Make activation observable

Specify the smallest input that should require the specialist, a similar input that should leave it out and
the expected action when the input is missing. Test the final member and scope. Check automatic selection,
an explicit team and the single `light` job wherever they apply. A coordinator can still require a specialist
when a neutral path hides the risk. Record why the member is needed.

**Example.** A change to `api/queues/orders.py` brings in `message-authority-auditor`. The same change in
`tests/queues/orders.py` does not. If the file is called `api/jobs.py`, its name says nothing, and the coordinator
has to ask for the role and write why. Test all three cases.

### 3. Follow the effect into unchanged code

For a changeset, keep `conclusion_paths` tied to the requested change. Use `read_scope` to reach the
configuration, callers and consumers needed to judge it. Give the responsible worker the relevant
`context_paths`, including intermediate files. Show how the change introduces or exposes the failure.
For a content review the assigned perimeter admits existing defects. For claims, check the stated claim.

### 4. Check what remains available after failure

Trace the success path and the relevant alternatives, including loading, cancellation, retry and recovery.
At each transition identify what was replaced or released, what the next step needs and which operation
the user loses. A retry may depend on a closed resource. A fallback may depend on a provider inside the
subtree it replaces. Look for an outer owner or a usable default before reporting either failure.

### 5. Keep uncertainty visible

Separate a verified path, a plausible lead and an unresolved prerequisite. With incomplete imports,
truncated neighbours or a stale map, state the affected scope, the reason and what would resolve it.
An owning unit can suggest a reviewer while the consumer remains unknown. Preserve that distinction in the
brief. An absent observation cannot establish that an unvisited path is safe.

### 6. Require evidence for exclusions

Bind a `not-applicable` decision to the exact candidate, scope and specialist with a source path and concrete
reason. Inspect that reason against the source. Conflicting, stale or missing decisions leave the check
required. Apply valid exclusions when expanding compositions. Preserve explicit source obligations and the
protected core checks. Reassess the decision when its evidence changes.

**Example.** A change only rewords a message, and the coordinator marks the data reviewer `not-applicable`. With the
path of the file and the reason, that reviewer is left out. Without them it stays in the review, because nobody has
shown why it can be skipped.

### 7. Check each handoff separately

Keep the existing [selection](../../daodan/review/contracts/reviewer-selection.toml),
[delivery](../../daodan/review/contracts/delivery-ledger.toml) and
[result](../../daodan/review/contracts/reviewer-result.toml) contracts aligned.

| Stage | Evidence required |
|---|---|
| Select | The specialist, scope and supporting evidence survive the team's choice. |
| Bind | Each required member has an owner on its scope. Content groups retain the members for their assigned files. |
| Dispatch | Run `review_roster check` on the prepared review and actual queue. Require each full job exactly once and the planned critic. Both `conforms` and `dispatch_checked` must be true. |
| Deliver | Reconcile the job, candidate, scope, body digest and every assigned member. A reported failure can close the delivery barrier while coverage stays open. |
| Account | For content coverage, check the current source bytes and full reads. Reopen cells for missing or changed files, including earlier skips. Keep partial reads open with their cause. |

For other review bases, use member results and declared gaps. A count of covered files cannot establish
that a worker saw both sides of a relationship.

#### Decide what missing evidence changes

Start with the exact claim and the [limits of its evidence](../concepts/gaps.md#what-can-i-conclude).
A source match can prove that a fallback is outside a provider. To establish a regression, check the
dependency contract on the candidate and the base. To claim recovery worked, observe the failure path.
Name the proof still needed and the conclusion it limits.

| Evidence missing | Record and decision |
| --- | --- |
| A required check on one assigned file | Give the path, `impact: required`, reason and remedy. Keep that file open even if the worker read all its lines. |
| A required shared input | Keep the job open. A changed, unread or partial map document or assigned context prevents its dependent cells from closing. |
| An optional runtime observation | Keep an `advisory` gap when the required claim is fully established from source. Preserve the limit on execution claims. |
| An alert from passive ZAP | Cite the tool and revision, locate the handler and verify independently. A missing binding or stale report cannot establish a clean result. |
| New evidence | Rebind changed inputs, repeat the affected check and cite the evidence that closed the gap. |

**Example.** The first row. The reviewer reads every line of `api/orders/service.py`, but whether an order can be
sent twice depends on a setting kept outside the project. It reports a `required` gap that says what is missing. The
file stays `open`, and the review cannot end with `PASS` even with no findings.

Carry unresolved checks through consolidation. A mandatory gap prevents `PASS` even with no findings.
Count an issue repeated by a member and its parent once for the same scope. Keep totals and filtered
findings separate in the [HTML report](../../daodan/core/review_html.py). An empty gap list alone
cannot establish coverage.

### 8. Keep positive, negative and regression cases

For each new reviewer or changed rule, preserve a triggering case, a nearby counterexample and a regression
for the failure that motivated the change. Include the missing-evidence case when the rule can exclude work.
Before generalising, write the decision rule and measure it on multiple projects under the
[repository rules](../../AGENTS.md). Keep the repeatable evidence in tests or a benchmark. Avoid matching
one application's names or teaching a reviewer the answer to a benchmark.

Use the [roster tests](../../tests/test_senior_review_roster.py) for signals and the
[composition tests](../../tests/test_senior_review_composition.py) for exclusions, duplicate assignments,
partial deliveries and sources that change after binding. Exercise the behaviour through the public command
when the defect crossed a command boundary.

### 9. Measure detection independently

Use the [selection replay](../../benchmarks/review-dependencies/README.md) to measure assignments and unwanted
activations. Use the [blind recall protocol](../../benchmarks/review-recall/README.md) to measure recognition
on confirmed defects. Keep the answer key outside the review, pin the candidate and hold the other variables
fixed. Count each confirmed defect found once. Divide by the number of confirmed defects in scope for recall.
Report misses, false positives and unmeasured outcomes separately. Reviewers repeating a shared
premise provide one observation. Require a reachable trigger, a violated contract and a consequence, then
preserve the independent verifier's verdict or the reason verification remains open.

### 10. Show the cost of broader coverage

Compare jobs, distinct members, context files and bytes per job, unknown sizes and estimated tokens against
the baseline. Record actual tokens and elapsed time separately when measured. Deduplicate overlapping checks
within a scope. Batch large reads without dropping paths. If a budget interrupts a check, identify the
unfinished work. Keep verification deferred by the cost guard visible in the report.

## Change the component that owns the decision

| If the change concerns | Start here |
|---|---|
| A missing source fact, import edge or observation | Follow the [analysis service playbook](analysis-playbook.md) at the producing step. Reuse its parser, graph and freshness rules. |
| A shared rule of evidence or a domain check | Use [reviewer conventions](../../daodan/review/reviewer-common.md) for all reviewers and the [role files](../../daodan/review/roles/) for domain checks. Register identities and membership in [catalog.toml](../../daodan/review/catalog.toml). |
| Who is required and why | [Roster](../../daodan/core/review_roster.py), [dependency consumers](../../daodan/core/review_dependencies.py) and [candidate preparation](../../plugins/senior-review/skills/review-preparation/references/candidate-grounding.md) |
| Who receives the work and how it is counted | [Composition](../../daodan/core/composition.py), [binding instructions](../../plugins/senior-review/skills/review-preparation/references/composition.md) and [contracts](../../daodan/review/contracts/) |
| Evidence quality, independent verification or the report | [Quality gates](../../plugins/senior-review/skills/review-quality-gates/SKILL.md) and [consolidation](../../plugins/senior-review/skills/review-consolidation/SKILL.md) |

Keep project execution inside Daodan's container. Reuse already collected evidence within its original scope.
For example, `--passive-map` reads stored ZAP observations for a changeset. A current, exact handler in scope
can require security review. The reviewer must still establish the effect in source. Reading the observation
starts no scanner and grants no permission to run the project.

## Work the example through to a decision

Change only `package.json`. With [comparable maps](services/review.md#dependency-changes), suppose `icons.ts`
imports the package, `index.ts` re-exports the helper and `Recovery.tsx` consumes it. Inspect the bound job
containing `senior-review:react-auditor`. It should receive all three paths even if the coordinator chose only
the generalist. In `light`, look for the member in the single job. The manifest remains the only changed file.

Then compare the effective icon settings on base and candidate. The [React specialist](../../daodan/review/roles/react-auditor.md)
needs the boundary, the recovery component and the provider placement. If the import path misses that evidence,
request the missing source within the review's permissions and keep the gap open until it arrives.

| Evidence in the candidate | Expected decision |
|---|---|
| A reachable error replaces the only provider. The build drops the default and the recovery action fails. | Cite the controlling change and the failed action. Check the same path on the base to establish attribution. |
| An outer provider supplies the value, or the effective build retains a usable default. | Reject this failure hypothesis and record the counterevidence. The reviewer may still have been correctly selected. |
| The build setting or the provider's position is unknown. | Name the missing evidence and leave the question open. |
| The dependency is confined to tests and complete evidence rules out production use. | This dependency alone supplies no production trigger. Keep any independent reason for review. |

The [decision record](../adr/2026-12-19-select-reviewers-from-dependency-consumers.md) explains why selection
follows consumers. The [regression cases](../../tests/test_review_dependencies.py) exercise the handoff.
Only a separate detection measurement can say how often reviewers recognise the defect.

## Before handing off a change

In the change description, identify the failure and its owner, the earliest affected stage, the evidence
before and after, and the remaining uncertainty and cost. Update the affected skill, contract and reference
alongside the implementation. Keep the result reproducible under the [development rules](../development.md).
Review Markdown by reading it. Test the executable behaviour the change affects.
