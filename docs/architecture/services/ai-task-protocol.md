# Asking a model during analysis

[Analysis playbook](../analysis-playbook.md#exchange-data-with-ai) · [Pipeline contract](../../specs/pipeline-contract.md#internal-api) · [Current calls](ai-touchpoints.md#inventory) · [Results by step](../../roadmap.md#ia-nei-nove-passi)

**Give each question to the first step that has enough evidence to check the answer.** The step owns
the facts. A task defines the question and its checks. Daodan sends each language-model request through
[Mukade](../../adr/2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md).
A step can have zero, one or several tasks.

**Example.** Cedar declares Redis in the test group of its API. Step 3 records the declaration.
Step 4 can put it next to the test import and ask what role Redis plays in that module. The map can show
the proposed role while step 9 still sees exactly the packages the tools found.

## Decide whether to ask

| What the person wants to know | Where the answer belongs |
|---|---|
| Which files were included and what did the parser read? | Steps 1 and 2. Report the perimeter, exclusions and read failures. A model cannot recover a file it never received. |
| What declares this technology? Which module uses it, and for what? | Step 3 records the source. On request, a review checks the assignment with module, build and test evidence in `stack_review`. |
| Where does this call land? Is this an entry point? | Step 5 retains compiler evidence and unresolved targets. Step 7 can observe a call. Step 6 can ask about an ambiguous entry shape. |
| How can I start the module? Which functions did my action reach? | Step 7 can ask for a plan. The person selects proposals and Kiri records what happened. Model-guided gestures remain [experimental](../../roadmap.md#esplorazione-dinamica). |
| How do these calls form a flow? | Step 8 can ask for rules and explanations, then verify their references. |
| Is an installed version affected by an advisory? | Step 9 uses recorded dependency facts and the local advisory catalog. |

[Steps 1, 2, 3, 5 and 9 make no model calls](../../adr/2026-12-28-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md).
Keep a missing declaration with its reader. Keep an ambiguous interpretation with the step that has the context.
Daodan alone resolves tool versions, including during corrections.

**Example.** In the [historical stack review](../../../benchmarks/stack-review/README.md#which-errors-reach-the-model),
one of 132 labelled errors reached a question. That question supplied one site and a challenge required two.
Even a correct answer would have been dropped.

Before adding a call, take a known miss and a correct control from an independent reference. Follow each
through evidence collection, question selection, the budget and the checker. Could the checker accept the
desired answer with the evidence actually sent? If no miss can pass, fix the input or question first.
Before a comparison, state what would justify the cost. On the same revisions, count verified gains,
losses, false positives and unanswered cases against tools alone. Report actual calls, time, tokens and cost
where known. Count a fallback to the base result separately.

## Contracts and owners

The [catalog](../../../daodan/core/analysis.py) exposes the step contracts and the registered task schemas
separately. Inspect them without a checkout of the project being analysed or a model call.

```sh
python -B -m daodan analysis recognize_stack
python -B -m daodan analysis find_modules
python -B -m daodan analysis
```

| Boundary | Request | Reply and owner |
|---|---|---|
| Caller ↔ [step](../../../daodan/core/pipeline/contracts.py) | `daodan/analysis/v1` with `step` and `inputs`. The caller returns the current session request unchanged. | Daodan returns `schema`, `step`, `state` and `outputs`. Each product has a session reference and a checked summary. The session keeps paths, execution options and records local. |
| Step → [delegated task](../../../daodan/core/delegated_tasks/__init__.py) | `given` contains the local evidence accepted by `Task.input_schema`. The task can retain provenance and data it never sends. | `Task.asked` combines zero or more replies. `Task.check` returns the checked output and gaps against the original evidence. |
| Task ↔ model | `ask(system, schema, text)` receives trusted instructions, the answer schema for this turn and the selected untrusted data. | A schema-checked JSON object or `None`. The runner collects call failures separately. |
| [Engine](../../../daodan/core/engines.py) ↔ Mukade | `engine.run(task, say, cancelled)` passes masked text to `mukade ask --json`. Remote engines get the schema separately. Local harnesses read it in the instructions. | The engine reads `mukade.ask/1` and returns `state` (`done`, `failed`, `cancelled`), `text`, `session` and `cause`, with flags such as `unreachable`, `timeout` or `truncated` when applicable, and `attempts` (time and usage of each Mukade process). |
| Task → local consumer | `ensure` publishes a [`daodan/box/v1` record](../../../daodan/core/delegated_tasks/README.md#the-record) for a registered task. | Read `state`, `output` and `gaps` together. The checked output can contain locally joined evidence, such as `proposals` derived from `reviews`. The step alone publishes its products. |

The full catalog gives `steps.<id>.tasks` and `tasks.<name>` with `version`, `private`, `input`, `output`
and `auxiliary`. Look under `tasks.commands.variants.module_commands` for the module planner.
`output` describes one model answer. The task documents its stored result separately.

## Organize a task

In [`stack_review.py`](../../../daodan/core/delegated_tasks/stack_review.py), `asked` requests one
review per selected module. Only the runner behind `ask` needs access to the engine.

```python
def asked(data, ask, project=None):
    reviews, answered = [], False
    for call in data["calls"]:
        result = ask(_system(data["guidance"]), OUTPUT, _text(call))
        if result is None:
            continue
        answered = True
        reviews.extend({"module": call["module"], **item} for item in result["reviews"])
    return {"reviews": reviews} if answered or not data["calls"] else None
```

1. **Step.** In [`pipeline`](../../../daodan/core/pipeline/__init__.py), declare the task in the owning
   `Step.TASKS`. Decide when sufficient facts exist, what a fast scan does and how to continue without an
   answer. Include task freshness in the step's reuse decision where its output matters.
2. **Task module.** Register `delegated_tasks/<name>.py` in `delegated_tasks.TASKS`. Define `TASK` with its
   name, version, input and answer schemas, `asked` and `check`. Build the evidence in `given` or a scoped
   preparation function. Keep prompts, admission rules, budgets and joins beside the task.
3. **Shared runner.** Use `delegated_tasks.ensure` for reuse and publication and `run` for the exchange.
   On a cache miss, `ensure` resolves the engine from the task settings. With an engine, `run` validates
   the input, supplies `ask`, collects gaps and calls `check`. Every turn repeats masking and schema checks.
4. **Consumer.** Keep accepted proposals attributed to the model. Validate citations, identities and scope
   before use. Preserve the verdict or report why it was rejected. Only the owning tools establish facts.
   [A person selects a proposed command](../../adr/2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
   before execution in Kiri. A changed command needs its own selection.

## One question and its answer

**Example.** In a reduced version of the [Redis fixture](../../../tests/test_box_stack_review.py),
the API has two sites. The model sees their numbers. Daodan retains the complete provenance of each site.

`stack_review._sent` selects the following prompt data for one module. The system instruction asks for one
review per question using only the listed evidence. The runner supplies the schema and masks the prompt.

```json
{
  "module": "api",
  "sites": [
    {"id": 1, "source": "premap", "kind": "declaration", "fact": "pypi package redis group dependency-groups.test", "path": "api/pyproject.toml", "line": 12},
    {"id": 2, "source": "stack", "kind": "source", "fact": "import redis", "path": "api/tests/test_cache.py", "line": 1}
  ],
  "questions": [
    {"id": 1, "candidate": "redis", "assignment": "declared", "issue": "scope", "evidence": [1, 2]}
  ],
  "coverage": []
}
```

The model can return this object.

```json
{"reviews":[{"question":1,"decision":"support","scope":"test","evidence":[1,2]}]}
```

`asked` attaches `api` locally. `check` joins question 1 to Redis and recovers both locations in
`output.proposals[0].cited` of `stack-review-box.json`. The classification remains an interpretation.
`stack.json` and `technologies.json` stay unchanged.

**Example.** With insufficient evidence the model can return `"decision":"unclear"` with `"scope":"unknown"`
and an empty evidence list. Citing site 9 instead fails the local check with `box_stack_review_dropped`.
Omitting the review leaves `box_stack_review_unanswered`. These outcomes have different causes.

## More than one turn

**Example.** Cedar's web module offers `GUIDE.md`. The [module planner](../../../tests/test_module_commands.py)
can ask to read lines 2–3. Daodan sends those numbered lines once and refuses files outside the offered set.

```json
{"plan":[],"set_aside":[],"read":[{"path":"GUIDE.md","from":2,"to":3}]}
```

[`module_commands._unit`](../../../daodan/core/delegated_tasks/module_commands.py) controls the dialogue.
It checks `read` against the module's `readable` index, ranges and limits. If no lines qualify, it stops.
Otherwise the second request carries the original context, `READ` excerpts and a bounded `SO FAR` summary.
The same schema applies. A successful second answer replaces the first. A failed second call leaves the
first answer for checking. A further `read` opens no third turn. A later correction after a Kiri failure
is a separate decision using the [failure report and its own limits](ai-touchpoints.md#module-planner-variant).

Keep transport retries inside the engine. A retry repeats the same request after a transient failure.
A follow-up needs a reason in the task contract, such as new permitted evidence or feedback from a checker.
Declare the call and input limits, the stop condition and which answer survives before adding a turn.

## Failure and reuse

**Example.** A scan with no configured engine can keep a `stub`. Selecting a profile invalidates that
stub. A scan with a configured engine and no eligible stack questions can finish as `ran` with zero calls.

- Keep project text in the masked data, including any feedback. Treat it as untrusted. Private environment
  values stay local. Withhold a turn if masking fails. Use an isolated temporary directory and no tools for
  delegated questions. Keep credentials and raw diagnostics out of prompts and published explanations.
- A malformed input fails before sending. `answer_of` parses the reply and `well_formed` checks its schema.
  An invalid envelope loses the call. A malformed item in a top-level list can be dropped with a gap while
  valid siblings reach `check`. No usable aggregate means `failed`. Preserve the step's independent results.
- Stop sending on cancellation or an unreachable engine. Keep a refused or missing answer visible. A model's
  silence cannot prove absence. Follow the [step failure policy](../../specs/pipeline-contract.md#failure).
- Bind reuse to the task version, sources and setting. Include the evidence, instructions and limits that
  affect the answer in the source digest or bump the task version. Recheck private receipts. A failed record
  is stale. Use [the runner's freshness rules](../../../daodan/core/delegated_tasks/README.md#freshness)
  for partial results.

## One turn for every caller

Delegated tasks, UI detection ([`_EngineUIModel`](../../../daodan/core/ui_context.py)) and Steps 6 and 8
([`graph_consolidation._ask_json`](../../../daodan/core/graph_consolidation.py)) send each call through
[`delegated_tasks.turn`](../../../daodan/core/delegated_tasks/__init__.py)
([decision](../../adr/2026-12-27-share-structured-model-calls-across-analysis-tasks.md)). It gives `ended` and the
JSON object or the cause. The caller keeps its schema check, gaps, storage and follow-ups. The standalone UI package
and the App's interactive [`run_task`](../../../daodan/core/llm_orchestrator.py) loop stay separate.
An empty `Step.TASKS` alone cannot establish that a step makes zero model calls.

**Example.** The provider answers HTTP 503, then gives a whole answer. `model-calls.jsonl` beside the snapshot gets two
lines: `{"attempt": 1, "ended": "http_503", "ms": 210, …}` and `{"attempt": 2, "ended": "done", "input_tokens": 1109,
"output_tokens": 8281, "ms": 45233, …}`. The first has no tokens because the provider gave none, which is not zero.

Mask a file you put in a prompt whole and under its own path (`commands._safe`) before you cut or quote it.

## Document a new question

In the owning step's page, link its schemas and record the following decisions. Add the call to the
[inventory](ai-touchpoints.md#inventory). Keep schema definitions in code.

| Contract | What a reviewer needs |
|---|---|
| Purpose | Step and task IDs, consumer, unresolved question, baseline and decision rule |
| Input | Current sources, allowed fields, local-only data, exclusions and when to send nothing |
| Turns | Instruction, sample request and reply per turn, evidence IDs, budgets, feedback and stopping rule |
| Checks | Valid answer, abstention, missing answer, rejected citation, partial result and fallback |
| Effect | Checked record, attribution, allowed consumers, forbidden changes, approvals and invalidation |
| Evidence | Recorded-response tests and a comparison with costs, gains and regressions |

Use the [contract tests](../../../tests/test_analysis_contracts.py), [runner tests](../../../tests/test_boxes.py)
and [consolidation tests](../../../tests/test_ai_consolidation.py) for examples.
