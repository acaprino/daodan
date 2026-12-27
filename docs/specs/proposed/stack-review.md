# Reviewing the technology stack with AI

[Specifications](../README.md#implemented-experiments) · [Stack recognition](../../architecture/steps/03-recognize-stack.md) · [Module discovery](../../architecture/steps/04-find-modules.md)

The [proposed revision](stack-review-indice.md) pairs each declaration with an indexed
use in its module. See the [Windows comparison](../../../benchmarks/step4-value/resoconto-stack-2026-12-27.md).

**On request only.** No step asks this review ([ADR](../../adr/2026-12-27-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)).
With an engine configured the task uses all three [guidance sources](../../reference/upstream-repositories.md).
Otherwise it writes a stub and makes no model call. Run the [delegated task](../../../daodan/core/delegated_tasks/README.md#the-stack_review-task)
separately with `daodan delegate stack_review <manifest.sqlite>`. Suggestions never change the recorded assignments.

The default was enabled on 18 December 2026 before the [benchmark results](../../../benchmarks/stack-review/README.md#result)
were available. Neither the review nor the added guidance met the [decision rule](#decision-rule).
On 27 December 2026 the owner switched it off, on the [measure of the four calls of step 4](../../../benchmarks/step4-value/README.md).

Which technologies might Daodan have missed or assigned to the wrong module? Show the evidence
for each proposed correction so a person can judge it.

## Example · Does the API need Redis?

Suppose a repository declares the Redis client in a test dependency group. A test imports it.
The integration job declares a Redis service. A worker shares the repository.

```text
API module
  ├─ 1  pyproject.toml:24             Redis client in the test group
  ├─ 2  tests/test_cache.py:8         client import
  └─ 3  .github/workflows/ci.yml:41   Redis service for the API integration job
```

The client declaration stands. The three sites support **test scope**. They leave the API's
production requirement open. The worker gets none of these sites without its own link to them.
A review can flag this distinction. It cannot start Redis, change the API's launch plan or assert
that Redis ran.

## Where the review belongs

[Step 3](../../architecture/steps/03-recognize-stack.md) runs Stack Analyzer and writes
`stack.json`. Its `declared` and `mentioned` signs have different meanings. [Step 4](../../architecture/steps/04-find-modules.md)
assigns evidence to modules. The [hosts review](../../../daodan/core/delegated_tasks/README.md#the-hosts-task)
classifies HTTP(S) sites. The stack reviewer then reads the module assignments and their evidence.

By then Daodan knows which workspace owns a declaration.
The review cannot recover a build reader that Step 3 did not select during the same analysis.
Report such a miss to the recognizer's maintainer for independent reproduction.

```text
Step 3    stack.json
              ↓
Step 4    premap.json + modules.json + technologies.json
              ├── existing consumers continue unchanged
              └── on request: open questions → model → check citations → stack-review-box.json
```

The [pipeline contract](../pipeline-contract.md#the-nine-steps) keeps its nine steps. The first
consumer is the person inspecting a review. A later experiment may offer checked proposals to
the module planner as questions. That requires a separate execution comparison.

## What Daodan sends

1. **Start with facts.** Reuse the current scan, physical module IDs, workspace ownership, package
   scopes and existing registry IDs. Keep requirements, resolved versions, installed packages and
   observed use distinct. A lockfile alone says nothing about installation. Missing evidence is
   inconclusive. A fact obtainable from an official tool belongs in the owning reader.
2. **Select open questions.** Consider conflicting attributions, an unclear role for a declared
   technology, or a scoped package, service or source sign without a matching module assignment.
   A known ID can come from an existing sign even when the module lacks it. Keep an unmapped
   component under its source identity, such as ecosystem and package name. A technology with no
   trace in the input remains invisible. Count these blind spots in the benchmark.
3. **Extract one small subgraph per module.** Follow existing ownership, declaration and service
   links from the question to the supporting and conflicting sites. Include a shared file only
   through the relevant workspace, job or service. Use source signs already available from Step 3.
   Preserve site identity when records repeat a declaration. Include coverage gaps. Step 4 has
   no resolved call graph.
4. **Number the questions and evidence locally.** Send the module ID, candidate, current
   assignment if any, and its allowed evidence IDs. Each evidence row gives the source, typed
   fact, relative path and line when known. A file-level fact keeps a null line. Join original
   provenance locally. A model answer, historical sign or host suggestion cannot corroborate a fact.

For the pilot, send at most **one call per module, four calls per snapshot, 12,000 input characters
per call**, including instructions. Rank questions by conflict, possible omission, then unclear role.
An omission of a package or image with no registry entry comes after all of these: it can at most flag a
catalog gap. (Changed on 2026-12-18, before any model run: in the first frozen inputs, GitHub Actions
references filled the budget and no labelled error was asked.) Rank modules by their first question. Break ties by module ID, source location and candidate.
Keep whole questions with their evidence on both sides. Count skipped questions and modules
as gaps. An empty selection costs no call.

## Answer and checks

Use a private [delegated task](../../../daodan/core/delegated_tasks/README.md) with a versioned
input schema and a closed JSON answer. In the example, Daodan supplies one question scoped
to the API, with evidence IDs from the diagram. The names below are illustrative.

```json
{
  "module": "api",
  "sites": [
    {"id": 1, "source": "premap", "fact": "test dependency redis", "path": "pyproject.toml", "line": 24},
    {"id": 2, "source": "stack", "fact": "import redis", "path": "tests/test_cache.py", "line": 8},
    {"id": 3, "source": "premap", "fact": "CI service redis for API tests", "path": ".github/workflows/ci.yml", "line": 41}
  ],
  "questions": [
    {"id": 1, "candidate": "redis", "assignment": "declared", "issue": "scope", "evidence": [1, 2, 3]}
  ]
}
```

For a missing assignment use `null`. The other issues are `omission` and `conflict`.
Daodan renders `fact` from allowlisted fields. The model returns only the following fields.

```json
{
  "reviews": [
    {"question": 1, "decision": "support", "scope": "test", "evidence": [1, 2, 3]}
  ]
}
```

| Decision | Meaning | Required evidence |
| --- | --- | --- |
| `support` | Keep an existing assignment in the indicated scope | A site for this candidate in the module |
| `challenge` | Flag a possible false positive or wrong scope | The original site and a distinct site that casts doubt on it |
| `suggest` | Propose a missing assignment or flag a catalog gap for an unmapped component | Sites in two different files, including a declaration or configuration |
| `unclear` | Abstain | Any relevant sites, possibly none, and `scope=unknown` |

`scope` describes what the citations cover. Its values are `application`, `build`, `test`,
`example`, `mixed` and `unknown`. Test evidence alone cannot rule out application use.

Require one answer per question. Reject unexpected fields, wrong types, repeated questions,
duplicate evidence IDs, citations outside the question, stale sites and decisions incompatible
with the question. Record each dropped or unanswered item as a gap. Two projections of one
declaration count once. A mention, a transitive package or a filename alone cannot establish
direct use. Only Daodan supplies identities, paths, lines and source revisions. The reply
cannot carry free text, commands or graph edges.

Derive an inspection view by joining each answer back to its question and cited sites. Show the
current assignment, proposed decision and scope, and any missing evidence side by side. Keep
unknown components available for review by the [catalog maintainer](../../../.claude/agents/stack-catalog.md).

Store checked answers as **proposals**. Validation establishes that the cited sites exist and are
in scope. [Only a person confirms a judgement](../../adr/2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md).
A challenge cannot erase a declaration. A suggestion cannot register a technology, enable a reader
or a planner card, or change the dependency security inventory. Keep `stack.json`, `technologies.json`,
the base plan, tool selection, approvals and graph intact. Kiri alone executes project code.

## Failure and reuse

- The request uses `DAODAN_TASK_STACK_REVIEW` or the [shared task setting](../../../daodan/core/delegated_tasks/README.md#engines-and-settings).
  Without an engine it records a `stub`. With no questions it makes no call. Calls go through Mukade.
  Treat all project fields as data. Send no environment values, full URLs, raw files or secrets.
  Withhold input if masking fails. Give the model no tools, checkout access or network actions.
- Use `daodan/box/v1` in `stack-review-box.json` beside the snapshot. Bind reuse to verified source
  digests, module ownership, registry revision, ordered evidence, selection limits, task and guidance
  versions and engine settings. Check the receipt on read. Reading never triggers inference.
- Missing or stale records, an unavailable scanner, timeouts and malformed answers leave the
  programmatic result available. Keep valid partial answers with explicit gaps. Retry incomplete
  reviews only on a new explicit run. Never reattach a prior proposal to a changed module.
- A failed review changes nothing in the analysis: no step asks it and no view reads it.

## Three candidate sources

Each source is MIT-licensed at the revision below. Evaluate short, locally reviewed instructions.
The links record what was studied. No skill is installed, fetched during analysis or executed.

| Source | Instruction to evaluate | Leave out |
| --- | --- | --- |
| [GitHub · acquire-codebase-knowledge](https://github.com/github/awesome-copilot/blob/b90a917abab5938d6769ccc57ac4d4ef5dfc1172/skills/acquire-codebase-knowledge/SKILL.md) and its [stack reference](https://github.com/github/awesome-copilot/blob/b90a917abab5938d6769ccc57ac4d4ef5dfc1172/skills/acquire-codebase-knowledge/references/stack-detection.md) | Review each workspace independently. Resolve ambiguous manifests against the configuration that owns them. | The bundled scanner and documentation generation |
| [Agents Inc · meta-config-stack-detect](https://github.com/agents-inc/skills/blob/845a1f2833eedc494bb82e3172710c06cab547a1/src/skills/meta-config-stack-detect/SKILL.md#L118-L133) | Look for a second, independent signal. Distinguish declaration, resolution and configuration. | External catalog downloads and publishing |
| [FullStack Pilot · stack-detection](https://github.com/AgenticPawan/FullStack-Pilot/blob/55801da1034a4a69e72b2baaabb4a608fbb59ec9/plugins/pilot-core/skills/stack-detection/SKILL.md) | Cite every judgement. Abstain when the sites cannot resolve a question. | Stack-specific assumptions and writes to the checkout |

The task includes all three adapted texts from `stack_review.GUIDANCE` by default.
Benchmark arm B omits them and arm C includes them. The
[upstream register](../../reference/upstream-repositories.md) records them under `intake` with the adopted commit,
and `daodan/core/delegated_tasks/NOTICE.txt` holds the attribution and license.
Review upstream changes against the adopted revision and rerun the comparison before replacing guidance.
The [startup skills](../../reference/startup-skills.md) and [technology cards](../../reference/planner-cards.md)
retain their own scope.

## Decision rule

The [benchmark](../../../benchmarks/stack-review/README.md) records the cases, labels, limits and scoring script.
The following protocol was set before the model runs. Start with `actual`, `healthchecks`, `paperless-ngx`,
`normcap`, `atuin` and `alacritty` at their [reference commits](../../reference/reference-corpus.md).
Freeze expected module, technology or component, scope and supporting sites by reading the pinned
sources independently. Include omissions, wrong assignments and controls for both correct presence and correct absence.
An absent label is unscored. Report how many cases lack labels.

| Arm | Inputs |
| --- | --- |
| A | Today's deterministic assignments and gaps |
| B | A plus the proposed reviewer with only the task contract |
| C | B plus the three candidate instructions |

Use the same snapshots and labelled cases throughout. Fix the model, settings, selected questions,
evidence and budgets for B and C. Reserve space for the longer instructions before selection.
Run each model arm three times. If C improves on B, remove one source at a time to isolate its value.

Score a proposed change offline against the frozen assignment and scope. Count each true omission
recovered or wrong assignment correctly challenged once. Count false additions and challenges
against the controls separately. Abstentions, skips, failed calls and missing candidates earn no recovery.
Report precision and recall for suggestions and challenges separately, scope accuracy, coverage,
input and output tokens, cost and latency per project. Keep the programmatic records untouched.

**Advance an arm only if** its median number of correctly identified errors per repository beats
A in at least two repositories, never falls below A elsewhere, and no repetition makes a false
addition or challenge on a control. A gets credit for errors its existing gaps already identify.
Keep instructions only when C also beats B by this rule. Keep an individual source only if removing
it reduces the gain. Too few labelled errors means insufficient evidence. No result here establishes
better builds, tests or starts.

**Release blockers** include accepting a foreign or fabricated citation, leaking a value, using a
stale review, changing a graph edge or executable choice, or making a call when disabled. Cover each
with a regression test, including duplicate sites, a shared lockfile, a test-only service and malicious
project text. Exercise the validator first with saved or synthetic answers and no live model.
