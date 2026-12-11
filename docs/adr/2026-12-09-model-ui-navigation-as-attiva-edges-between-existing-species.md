# Model UI navigation as `attiva` edges between existing species, inside `run_and_observe`

- **Status:** Accepted
- **Date:** 2026-12-09

## Context

The analysis of a project's interface is part of the map, not an extra (owner, 2026-11-28). The explorer
(`daodan/core/dynamic/explore.cjs`) already records for every press the page it reached (`navigated`), the handler it
ran (`handler_id`) and the controls it revealed, in `observed-controls.json`, but the map kept only a `triggers` edge
per screen and handler from `ui.json`, with no control name and no screen-to-screen move. The question was where an
interface action lives: as a node, as a flow step only, or as an edge; and whether exploring needs a pipeline step of
its own. «Niente overfitting» asks for a measurement on several projects, with the rule written first, before any code.

## Decision

- Model C: an interface action is an `attiva` edge between nodes of the existing 24 species; no `azione` species, no
  new column in `edges` or `steps`. Its identity key holds source, target, kind, control name and event
  (`attiva:<A>-><B> click:<name>`), so two controls between the same screens stay two edges; control name, role, event
  and opener are attributes (`visual.build_envelope`, `project_rows._signature`).
- Only what the explorer sees is `observed`: `schermata --attiva--> schermata` for a press with `navigated`. A press
  with no effect stays in `observed-controls.json`, never in the project file. A screen the browser opened is a
  `confirmed` node; `observed` is the grade of its edges.
- Exploration stays inside step 7, `run_and_observe`, as its `explore` action beside `observe`
  (`daodan/core/pipeline/plan.py`, `ACTIONS`), with its own pause and resume: the pipeline keeps eight steps.
- An edge's family is derived from its kind (`node_model.EDGE_FAMILY`, [Give each map node a species from a closed list, and derive its natures](2026-11-26-give-each-map-node-a-closed-species-and-derive-its-natures.md)) and its `ui` channel from a `schermata`
  end; neither is stored. Only the family table is in the code.
- Links to `autenticazione` nodes are `inferred` (`declared` when OpenAPI or Compose states them), never `observed`. A
  `dispositivo` is an `attore` only when it starts or receives on its own (sensor, POS, IoT); otherwise it stays a
  `dispositivo`. Neither is in the code: both come with access recognition ([Recognise access barriers only from protocol signals, official parsers and servers' structured logs](2026-12-09-recognize-access-barriers-from-protocol-signals-and-structured-logs.md)).
- Each kind of UI edge enters only through the measurement in `benchmarks/ui-flows-auth`, with its rule written first:
  a project counts as explored with at least 10 presses; the measurement counts if at least 4 UI projects are explored;
  an edge kind enters if, in at least 3 explored projects and at least half of them, at least 10% of presses produce it.

## Alternatives considered

- An action only as a flow step, with no edge: rejected; no navigation graph before flows exist, and shared actions are
  duplicated in every variant.
- A 25th species for controls: rejected; a control does not answer «where is it?», it would flood the map with leaf
  nodes tied to a runtime label, and `step_edges` already finds the flows sharing an action by `edge_id`.
- A ninth pipeline step `explore_ui`: rejected; it breaks the eight-step contract and forces services to restart or a
  live pod hand-off between steps.

## Consequences

- Fifth measurement (2026-12-11, four explored projects on Django, Deno Fresh, Qwik and Tornado): 27-83% of presses
  navigate, so `schermata --attiva--> schermata` entered `develop`. No press had a `handler_id`, so
  `schermata --attiva--> simbolo` stays the gap `calls_unmapped` (scripts without source maps).
- `attiva` is meant to replace `triggers`; `visual.build_envelope` still writes `triggers` from a screen to its
  handlers (a framework page's handler, a UI flow's entry, an observed `handler_id`), and `triggers` has no family in
  `node_model.EDGE_FAMILY`.
- If a control's accessible name changes between revisions, its edge gets a new identity and manual edits do not
  follow it.

## Evidence

- [`benchmarks/ui-flows-auth/README.md`](../../benchmarks/ui-flows-auth/README.md), «Regola di decisione», «Quinta
  misura»
- [`docs/concepts/map-model.md`](../concepts/map-model.md#the-attiva-edge), «The `attiva` edge»
- [`docs/specs/proposed/access-and-credentials.md`](../specs/proposed/access-and-credentials.md#alternatives-considered),
  «Alternatives considered»

## Related

- [Give each map node a species from a closed list, and derive its natures](2026-11-26-give-each-map-node-a-closed-species-and-derive-its-natures.md)
- [Recognise access barriers only from protocol signals, official parsers and servers' structured logs](2026-12-09-recognize-access-barriers-from-protocol-signals-and-structured-logs.md)
- [Explore programmatically first, and let a model act only on the gaps through a closed-schema channel](2026-12-09-explore-programmatically-first-and-let-a-model-act-only-on-the-gaps.md)
- [Run project commands for observation only when the person asks](2026-11-28-run-project-commands-for-observation-only-when-the-person-asks.md)
