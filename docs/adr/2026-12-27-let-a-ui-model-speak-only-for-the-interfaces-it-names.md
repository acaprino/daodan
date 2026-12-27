# Let a UI model speak only for the interfaces it names, and keep detection a stub until a person configures one

- **Status:** Accepted
- **Date:** 2026-12-27

## Context

The module step (`find_modules`) needs to know which user interfaces a project has (app, docs, workbench), on which surface,
and how each one starts. The intended model is a small dedicated LLM that is not yet trained or published. Daodan stays
default-off for models, and an unconfigured model must not become a silent empty answer.

A configured model can also leave something out, or get one field wrong. The schema of the answer has no way to say «this
folder has no interface», so a folder it does not name is one it said nothing about. A model that names the wrong folder for
a command can still be right about the interface.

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
- **Failure is a stub with its cause:** `ui_runtime_error`, `ui_model_error`, or `ui_model_malformed` where no target of the
  answer is valid; a step warning, not a failure.
- **Starts are proposals.** Validated start commands enter the starts as `proposto`, not preselected, and never replace
  a person's own start for the same root (`ui_context.merge_proposed_starts`, [Separate a model proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)).
- **A command that fails its checks takes only itself away.** The target stays with `command: null` and the gap
  `ui_command_rejected`, whether the command cannot be built (`remote_model.parse_content`: a folder outside the project,
  no words, a port out of range) or is refused afterwards (`validate.check_command`).
- **An answer decides only for the folders it names** (`DR-D23`). A target gives its folder the surface it runs on. A
  start in any other folder is planned, run and explored as when no model ran (`dynamic.app.plan`,
  `plan._alternatives`): no folder is ever taken for one with no interface because the model left it out. An answer that
  ran with no target (`state: "ran"`) also records the gap `ui_no_targets`.
- **The map shows what was explored.** The pages of a folder no target names are an application of their own, given by
  the run (`visual._ui_nodes`). A file under a named folder stays a screen of that target alone.

**Example.** Ada's shop has two sites, `apps/shop` and `apps/admin`, and she configures a model. It answers with `apps/shop`
alone, to start from `/app`, the folder of the shop's Dockerfile. Daodan keeps the shop without that command, says why in
`ui_command_rejected`, and starts and explores both sites with the commands their files declare. On the map the shop comes
from the model and the admin site from the run.

## Alternatives considered

- Take a folder the model does not name for one with no interface, and skip its exploration. One omission then removed an app
  from the run and from the map with no gap to say so.
- Drop the whole target when its command cannot be built. The interface was right, and `ui.json` said that nothing was found.
- Read a container's folder (`/app`) as the project's. The `WORKDIR` of an image is no folder of the repository, and the
  declared starts already cover it.

## Consequences

- Out of the box no UI target is detected. The dynamic step, the plan and the map read a stub, and the gap says why.
- When the dedicated model is published, a pinned `GGUF_ASSET` turns detection on with no change to the contract.
- With a configured model a service with no page is opened in the browser too, as it already was without one. The run takes
  longer, and what the browser opened there is an application on the map.
- A target whose command runs in another folder gets no page from it. The map cannot tell whose start ran there, so it shows
  that folder as an application of its own rather than give one app's pages to another.
- A model cannot spare an exploration. That would take an explicit «no interface» in the schema, and a measure of how often
  it is right.

## Evidence

- [What a model says of an interface's type](../../benchmarks/run-review/README.md), stage 2: 42 right of 45, and the 2 answers
  nobody could read were a wrong command folder
- [04 · `find_modules`](../architecture/steps/04-find-modules.md), «The `ui.json` record»
- [AI touchpoints](../architecture/services/ai-touchpoints.md), «UI detection model»
- [`daodan/ui/README.md`](../../daodan/ui/README.md), [`daodan/core/ui_runtime.py`](../../daodan/core/ui_runtime.py)
- [`tests/test_ui_module.py`](../../tests/test_ui_module.py),
  [`tests/test_ui_pipeline_and_runner.py`](../../tests/test_ui_pipeline_and_runner.py)

## Related

- [Call every model through Mukade CLI and discover harnesses with Vago CLI](2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md)
- [Separate a model proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
