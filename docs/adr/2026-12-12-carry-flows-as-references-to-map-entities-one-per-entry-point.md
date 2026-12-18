# Carry flows as references to map entities, one per entry point, and leave grouping by outcome to a model

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

A person reads a system by its flows: what an entry point sets off, through which modules, services and stores. A
flow drawn as entities of its own would duplicate the map, drift from it, and need a model call each time the person
changes perspective.

Two entry points can have the same outcome. Three rules that code could apply to group them were measured on the
flows of the reference corpus (`examples/`, 238 projects, 6,159 reference flows), each written before the measure.
Every one merged operations with opposite outcomes:

| Rule | Flows → groups | A wrong merge, checked on the project's source |
|---|---|---|
| Same writers, sites and written keys | 65 → 30 | Bank of Anthos: payment and deposit |
| Same written keys | 625 → 220 | Epic Stack: login and logout |
| Same written keys, or the same terminal steps where nothing is written | 1,010 → 359 | zlib: compression and decompression |

The counts are candidate merges over the reference flows, not the output of `_flows`. The wrong merges do not
depend on that: where two operations write is a fact of structure, and what they mean is not.

## Decision

- The envelope (`daodan/visual@1`) carries flows as a list `flows` of references to entities of the map; a flow adds
  no entity of its own. A symbol or store a step ends on is an entity of the map, made there when the flow needs it,
  and branches that cross the same service point to the same entity (`visual._flows`).
- `visual._flows` builds one flow per entry point of the flow links (`flows.cached_links`: the static ones, those
  the link rules recorded in `flow-rules.json` add, and those a run observed): `ref` `flow:<entry id>` (`flow_paths.entry_id`), its entry, its `nodes`, and its
  `steps`, each step an edge between two entities of the map with its source, target, type, origin, generators and
  site. An entry whose binding is uncertain (`edge_view.uncertainty`) gives a flow with only its entry and the gap.
- A flow's variants come only from deployment profiles: one per profile its edges carry (`flows.trace` with
  `profile`), each with its own steps, nodes, condition, completeness and gaps, and the divergences between them
  (`profile_flows.divergences`). A flow without profiles has no `variants` in the envelope, and one variant named
  `predefinita`, with no profile, in the project file (`project_rows.from_envelope`).
- Daodan's code never merges flows by outcome: two entry points with the same outcome are two flows. Without an
  engine, or where the pass below was not run, the map shows one flow per entry point and declares nothing missing.
- Not in code yet: grouping flows by outcome is a judgement, so it belongs to a model, in an optional pass over the
  flows the code gave: the model proposes that some flows are variants of one. Code checks only the shape of the
  proposal (each variant names a flow that exists) and marks it as a model's; a person confirms it.
- Changing perspective, expanding and collapsing use the run's references and make no model call (`app_view.view`,
  `app_view.flow`).
- In the project file a flow may name its feature (the `feature_id` of the `flows` table); a variant belongs to an
  active flow and a step to an active variant, and a revision that breaks either is refused (`project_file._checks`,
  run by `project_file.check` before each revision is committed).

## Alternatives considered

- One of the three rules above in `_flows`: rejected. Each one puts a wrong merge in the map as a fact.
- A stricter rule still: rejected. It would merge almost nothing and still could not tell a payment from a deposit.

## Consequences

- A flow is only as complete as the static and observed links under it; its gaps are the links' gaps.
- A renamed or moved entity is renamed or moved in every flow that references it, in the same revision: the flows
  are rebuilt with the map, and the project file refuses a revision where a variant or a step points at an object no
  longer active.
- The identity of a flow is its entry point (`flow:<entry id>`, a digest of the binding's site, symbol and the fields that tell it apart): an entry
  point that moves gives a new flow. A model's grouping needs no change to the project file.
- Two entry points that do the same thing are two flows in the map until a model groups them.
- Not in code yet: no model pass groups flows, and feature discovery does not exist (`project_rows.from_envelope`
  writes `feature_id` as null). The places where a model already reads flows are the system map, the event-path
  decisions and the flow cards ([AI touchpoints](../architecture/services/ai-touchpoints.md)).

## Evidence

- [`docs/concepts/map-model.md`](../concepts/map-model.md#flows), «Flows» and «Following a flow across groups»
- [`docs/specs/project-file.md`](../specs/project-file.md), «Flows: `flows`, `variants`, `variant_endpoints`,
  `steps`, `step_edges`, `step_transitions`» and «Integrity at save»
- [`daodan/core/visual.py`](../../daodan/core/visual.py) (`_flows`);
  [`daodan/core/project_rows.py`](../../daodan/core/project_rows.py) (`from_envelope`, `reconcile`);
  [`daodan/core/app_view.py`](../../daodan/core/app_view.py) (`view`, `flow`)
- The reference cases under [`examples/`](../../examples/), among them `bank-of-anthos/system.json`

## Related

- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
- [Read deployment profiles offline with their official tools](2026-11-28-read-deployment-profiles-offline-with-their-official-tools.md)
- [Build the map and its views on the service, draw them with Sigrid's GraphCanvas and ELK, and serve them on one local transport](2026-12-12-build-the-map-on-the-service-draw-it-with-graphcanvas-and-elk-and-serve-it-on-one-transport.md)
- [Keep each repository's map and its history in one SQLite `.daodan` file, outside the checkout](2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md)
- [Join flow links only on a shared literal key, with one link type](2026-11-27-join-flow-links-only-on-a-shared-literal-key.md)
- [Make every edge in deterministic code, mark its generators, and keep it no more certain than its nodes](2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)
