# Leave UI detection a stub with a declared gap until a person configures an engine

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

The module step (`find_modules`) needs to know which user interfaces a project has (app, docs, workbench), on which surface,
and how each one starts. The intended model is a small dedicated LLM that is not yet trained or published. Daodan stays
default-off for models, and an unconfigured model must not become a silent empty answer.

## Decision

- **A standalone module.** `daodan.ui` (`detect`) imports nothing from `daodan.core`. It reads the stack list and
  an optional `ContextPacket` (`daodan/ui-context/v1`) of the Step 1-4 records and hash-verified file snippets, and
  writes `ui.json` (`daodan/ui/v1`: `state`, `stack`, `targets`, `gaps`). `daodan/core/ui_context.py` is the adapter
  that builds the packet and caches the record. Nothing executes.
- **Default: a stub.** No model is pinned (`ui_runtime.GGUF_ASSET = None`), so `ui.json` has `state: "stub"`, no targets
  and the gap `ui_model_unavailable`.
- **A person configures an engine, in this order** (`ui_context._runtime_engine`): `DAODAN_UI_ENGINE` (any Mukade engine
  as JSON), then `DAODAN_UI_MODEL_URL` (an OpenAI-compatible loopback server), then a managed `llama-server` (pinned
  `LLAMA_RELEASE = "b12924"`, binary and GGUF verified by SHA-256), then the selected AI profile (`DAODAN_PROFILE` or
  `DAODAN_ENGINE`). Each runs through Mukade ([Call every model through Mukade CLI and discover harnesses with Vago CLI](2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md)).
- **Failure is a stub with its cause:** `ui_runtime_error` or `ui_model_error`; a step warning, not a failure.
- **Starts are proposals.** Validated start commands enter the starts as `proposto`, not preselected, and never replace
  a person's own start for the same root (`ui_context.merge_proposed_starts`, [Separate a model proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)).

- **An empty model answer decides nothing (`DR-D23`, 25 December 2026).** When `ui.json` has `state: "ran"` and zero
  valid targets, `dynamic.app.ui_targets_by_root` returns `None`: no folder is classified `no_ui`, starts stay planned
  as declared, and `dynamic.app.plan` emits an explicit `ui_no_targets` gap. Measuring the detector's accuracy remains
  W7 work.

**Example.** Ada configures a model for her shop and the detector returns `state: "ran"` with an empty target list.
Daodan does not drop the shop's web start or mark its folders `no_ui`; it plans the start as declared and shows a
`ui_no_targets` gap explaining that the model found no UI target.

## Alternatives considered

None recorded.

## Consequences

- Out of the box no UI target is detected. The dynamic step, the plan and the map read a stub, and the gap says why.
- When the dedicated model is published, a pinned `GGUF_ASSET` turns detection on with no change to the contract.
- When a configured model returns `state: "ran"` with zero valid targets (`DR-D23`), `dynamic.app.plan` no longer
  suppresses starts as `no_ui`: it keeps declared starts and records a `ui_no_targets` gap. Only when the model names
  at least one valid target in the project are the remaining unstated folders treated as `no_ui`.

## Evidence

- [04 · `find_modules`](../architecture/steps/04-find-modules.md), «The `ui.json` record»
- [AI touchpoints](../architecture/services/ai-touchpoints.md), «UI detection model»
- [`daodan/ui/README.md`](../../daodan/ui/README.md), [`daodan/core/ui_runtime.py`](../../daodan/core/ui_runtime.py)
- [`tests/test_ui_module.py`](../../tests/test_ui_module.py),
  [`tests/test_ui_pipeline_and_runner.py`](../../tests/test_ui_pipeline_and_runner.py)

## Related

- [Call every model through Mukade CLI and discover harnesses with Vago CLI](2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md)
- [Separate a model proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
