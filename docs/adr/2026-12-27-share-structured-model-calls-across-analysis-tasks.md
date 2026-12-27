# Share a single structured model call across analysis tasks

- **Status:** Proposed
- **Date:** 2026-12-27

## Context

Daodan already sends language-model requests through Mukade. Delegated tasks, graph consolidation and UI
detection each prepare and decode a structured call. Their failure handling is written three times. For example, a
failed secret check produces a `box_prompt_withheld` gap in a delegated task and in graph consolidation, and a
`ui_model_error` gap in UI detection.
The callers also have different reasons to ask again and different records to publish.

Every reader of a reply already discards one that Mukade marks `truncated`, each with its own check. The rest of
this proposal is not built.

## Decision

Share the implementation behind the existing `ask(system, schema, text)` callback in
[`delegated_tasks.run`](../../daodan/core/delegated_tasks/__init__.py). Bind engine, cancellation, reporting,
privacy and retry policy in the runner. Keep the callback's result a checked object or `None`. Preserve the
outcome of each attempt separately. Distinguish withheld input, cancellation, timeout, unavailability, engine
failure, truncation and invalid output. The task retains its own diagnostics and decides whether to abstain.

**Example.** A credential in a shop configuration file can be recognised only with its file path. The model
needs a short excerpt. The runner masks the full file with its path before selecting the excerpt.

Keep the plain text callback for inputs that need no source context. For file-backed content, accept ordered
segments with a local path, the complete source and the requested range before concatenation. Withhold the
turn if required context is missing or masking fails. Check the assembled packet again before every send.
Keep local absolute paths, credentials and raw payloads out of progress events.

Isolate the call, disable tools and pass the schema once through [`engines`](../../daodan/core/engines.py).
Propagate `cancelled` and `retry_on_transient` for all adapters. Only the transport retries transient failures
within the task budget. Check cancellation while waiting and before committing an answer.

**Example.** Mukade reports `truncated=true` on a reply starting with a complete JSON object. The runner records
the cause and discards the entire turn before any application decoder can accept the prefix.

Carry the truncation flag from `mukade.ask/1` through `engines._ask_outcome` to the shared runner. Reject a
truncated reply before `answer_of`, parsing, validation, caching or publication. Never retry merely because a
reply was cut. Retain optional input and output token counts, cost with currency or unit and provider duration
when available. Measure elapsed time separately with a monotonic clock. Keep missing measures unknown.
Account for individual attempts, including failures, and distinguish cache hits from new calls.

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
remaining differences. This proposal leaves step selection, task record formats, permissions and defaults
unchanged. Replay recorded replies across callers, including path-sensitive inputs, valid prefixes of
truncated replies, malformed items, partial results, missing usage data and cancellations during retry.
An otherwise parseable truncated answer is deliberately unusable in every adapter.

## Evidence

- [Current calls and checks](../architecture/services/ai-touchpoints.md#inventory)
- [Delegated tasks](../../tests/test_boxes.py) and [graph consolidation](../../tests/test_ai_consolidation.py)

## Related

- [Call every model through Mukade](2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md)
- [Run configured AI profiles across non-mechanical steps](2026-12-23-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)
- [Separate proposals from execution](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
- [Ask the step 4 questions once in one forward analysis](2026-12-27-ask-the-step-4-questions-once-in-one-forward-analysis.md)
- [Isolate the tool baseline across two analysis passes](2026-12-27-isolate-the-tool-baseline-across-two-analysis-passes.md)
