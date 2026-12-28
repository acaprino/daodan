# Share a single structured model call across analysis tasks

- **Status:** Accepted
- **Date:** 2026-12-27

## Context

Daodan sends every language-model request through Mukade. Delegated tasks, graph consolidation and UI detection each
prepared and decoded a structured call, so each handled its failures in its own way: only some could be stopped or
tried again after a transient failure, a reply cut by the provider could pass for an answer, and none kept what a call
cost. The callers have different reasons to ask again and different records to publish.

## Decision

[`delegated_tasks.turn`](../../daodan/core/delegated_tasks/__init__.py) is the one structured call of
`delegated_tasks.run`, [`graph_consolidation._ask_json`](../../daodan/core/graph_consolidation.py) and
[`ui_context._EngineUIModel`](../../daodan/core/ui_context.py). It masks the prompt, sends it with the schema from an
empty folder with no tools, and refuses or reads the reply. `ended` says how: `done`, `withheld`, `cancelled`,
`timeout`, `unreachable`, `failed`, `truncated` or `malformed`. Each caller turns that into its own gap, checks the
answer against its schema and the project, owns any further turn and publishes its own record.

- **Cut reply.** Mukade's `truncated` flag refuses the whole reply before `answer_of`. It is no reason to ask again
  within the call.

  **Example.** Mukade marks as cut a reply that starts with `{"ok":true}`. The first object is whole, but the turn gives
  nothing and the gap says the answer was cut.
- **Cancellation.** A stopped run sends nothing and waits for no second attempt. A whole answer that arrived before the
  stop is kept: it is paid for and passes the same checks.
- **Retry.** Only the `remote` engine tries again, once and only after a transient failure, for every caller. A local
  harness is started once.
- **A secret read by a file's path.** The code that reads a file for a prompt masks it whole under its own path before
  it numbers, cuts or quotes it (`commands._safe`, `source_reader.read_packet(mask_named=True)`, the UI packet). The
  check of the assembled prompt stays, and withholds the turn when it fails.

  **Example.** The shop's `compose.yaml` holds `POSTGRES_PASSWORD: <value>`. The rule that reads it needs the file's name,
  so the check of the whole prompt alone would let it pass. The model reads the line with the value masked.
- **Measures.** Each Mukade process leaves a line in `model-calls.jsonl` beside the snapshot: task, attempt, how it ended,
  elapsed `ms` and the tokens and `cost_usd` the reply gives. A measure that is not given is absent, never zero. A reused
  record starts no process and adds no line. No line holds a text of the project or of the model.

`daodan ui detect` stays independent of `daodan.core` and refuses a cut reply on its own. The App's dialogues
(`llm_orchestrator.run_task`) use tools over several turns and stay outside; their closed questions refuse a cut reply.

## Alternatives considered

- One generic dialogue for every task would impose file selection, retries or correction rounds on tasks
  that can finish with one answer.
- A new wrapper around every step would duplicate the session contract and include steps with no question.
- Passing file segments (path, whole text, range) to the call, so that it masks and cuts them, would need a new input
  format in every caller. The readers already hold the path and the whole text.
- Keeping the measures in each task's record would change three record formats, and a reused record would show an old
  cost as new.

## Consequences

Step selection, task record formats, permissions and defaults are unchanged. The `runnable` task and UI detection are
now also tried again after a transient failure. Facts quoted from Daodan's own records, not from a file, pass only the
check of the whole prompt. The log grows by a line a process and nothing in the product reads it yet.

## Evidence

- [Current calls and checks](../architecture/services/ai-touchpoints.md#inventory)
- [The same failures in the three callers](../../tests/test_findings_model_tasks.py), [delegated tasks](../../tests/test_boxes.py) and [graph consolidation](../../tests/test_ai_consolidation.py)

## Related

- [Call every model through Mukade](2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md)
- [Run configured AI profiles across non-mechanical steps](2026-12-28-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)
- [Separate proposals from execution](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
- [Call models on complete evidence with minimal verifiable context in one forward analysis](2026-12-27-call-models-on-complete-evidence-with-minimal-verifiable-context.md)
- [Isolate the tool baseline across two analysis passes](2026-12-27-isolate-the-tool-baseline-across-two-analysis-passes.md)
