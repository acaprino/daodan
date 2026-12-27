# Share a single structured model call across analysis tasks

- **Status:** Proposed
- **Date:** 2026-12-27

## Context

Daodan already sends language-model requests through Mukade. Delegated tasks, graph consolidation and UI
detection each prepare and decode a structured call. Their failure handling is written three times. For example, a
failed secret check produces a `box_prompt_withheld` gap in a delegated task and in graph consolidation, and a
`ui_model_error` gap in UI detection.
The callers also have different reasons to ask again and different records to publish.

## Decision

Share the implementation behind the existing `ask(system, schema, text)` callback in
[`delegated_tasks.run`](../../daodan/core/delegated_tasks/__init__.py). Bind engine, cancellation, reporting,
privacy and retry policy in the runner. For each turn, mask the data, isolate the call, pass the schema once
through [`engines`](../../daodan/core/engines.py), parse the reply and report validation failures to the caller.
Keep the callback's result a checked object or `None`. Preserve the cause separately so a caller can distinguish
withheld input, cancellation, engine failure and invalid output.

The task chooses what to send, checks references, owns any further turns and publishes its own result.
Apply the shared call first to [`graph_consolidation._ask_json`](../../daodan/core/graph_consolidation.py).
For [`ui_context._EngineUIModel`](../../daodan/core/ui_context.py), preserve packet masking and UI validation
at the adapter boundary. Keep standalone `daodan.ui` independent of `daodan.core`.

## Alternatives considered

- One generic dialogue for every task would impose file selection, retries or correction rounds on tasks
  that can finish with one answer.
- A new wrapper around every step would duplicate the session contract and include steps with no question.

## Consequences

The [task protocol](../architecture/services/ai-task-protocol.md) describes the existing interfaces and the
remaining differences. This proposal changes no step selection, record format, model permissions or defaults.
Before sharing the implementation, compare recorded replies across callers, including malformed items,
masking failures, cancellations and partial results. Preserve each caller's output and diagnostics policy.

## Evidence

- [Current calls and checks](../architecture/services/ai-touchpoints.md#inventory)
- [Delegated tasks](../../tests/test_boxes.py) and [graph consolidation](../../tests/test_ai_consolidation.py)

## Related

- [Call every model through Mukade](2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md)
- [Run configured AI profiles across non-mechanical steps](2026-12-23-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)
- [Separate proposals from execution](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
