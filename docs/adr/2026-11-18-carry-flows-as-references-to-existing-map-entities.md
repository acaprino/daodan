# Carry flows as references to existing map entities, with variants inside one flow

- **Status:** Accepted, partially superseded by [Keep one flow per entry point and leave grouping by outcome to a model](2026-12-12-keep-one-flow-per-entry-point-and-leave-grouping-by-outcome-to-a-model.md)
- **Date:** 2026-11-18 (flows reopened as references on 2026-11-09; the rule on same-outcome variants confirmed
  2026-11-26)

## Context

A person reads a system by its flows: what an entry point sets off, through which modules, services and stores. A
flow drawn as entities of its own would duplicate the map, drift from it, and need a model call each time the person
changes perspective. The codebase explorer had left flows out until the map could carry them. They were reopened on
2026-11-09 as references to the map, with the flows-and-system-map specification of 2026-11-18, and on 2026-11-18 an
extension proposed discovering features and variants before export.

## Decision

- The envelope (`daodan/visual@1`) carries flows as a list `flows` of references to entities and relations of the
  map; a flow adds no entity of its own. A symbol or store a step ends on is an entity of the map, made there when
  the flow needs it (`visual._flows`).
- `visual._flows` builds one flow per entry point of the static links (`flows.cached_links`): `ref`
  `flow:<entry id>` (`flow_paths.entry_id`), its entry, its `nodes`, and its `steps`, each step a relation of the map
  with its source, target, type, origin and site. An entry whose binding is uncertain gives a flow with only its entry
  and the gap.
- A flow has variants: one per deployment profile its edges carry ([Read deployment profiles offline with their official tools](2026-11-28-read-deployment-profiles-offline-with-their-official-tools.md)), each with its own steps, condition and
  gaps, and the divergences between them (`profile_flows.divergences`); without profiles, one default variant
  (`predefinita` in the project file). Two entry points with the same outcome are two variants of one flow, opened to
  see them.
- Branches that cross the same service point to the same entity. Changing perspective, expanding and collapsing use
  the run's references and make no model call (`app_view.view`, `app_view.flow`).
- In the project file a flow may name its feature (the `feature_id` of the `flows` table); a variant belongs to an
  active flow and a step to an active variant.

## Alternatives considered

None recorded.

## Consequences

- A flow is only as complete as the static and observed links under it; its gaps are the links' gaps.
- Renaming or moving an entity moves every flow that references it in the same commit.
- Not in code yet: `visual._flows` makes one flow per entry point, so two entries with the same outcome are still two
  flows; feature discovery does not exist, and `project_rows` writes `feature_id` as null.

## Evidence

- [`docs/concepts/map-model.md`](../concepts/map-model.md#following-a-flow-across-groups), «Following a flow across groups» and the project
  file tables `flows`, `variants`, `steps`
- [`daodan/core/visual.py`](../../daodan/core/visual.py) (`_flows`);
  [`daodan/core/project_rows.py`](../../daodan/core/project_rows.py) (flow and variant rows)
- [`docs/adr/2026-11-07-codebase-explorer.md`](2026-11-07-codebase-explorer.md)
- [`docs/plans/refactoring.md`](../plans/refactoring.md), the closed choice on system-map entries: same-outcome
  entries as variants of one flow, with the thresholds confirmed on 2026-11-26

## Related

- [Keep one flow per entry point and leave grouping by outcome to a model](2026-12-12-keep-one-flow-per-entry-point-and-leave-grouping-by-outcome-to-a-model.md)
- [Read deployment profiles offline with their official tools](2026-11-28-read-deployment-profiles-offline-with-their-official-tools.md)
- [Compute every map view on the service, in one place](2026-11-26-compute-every-map-view-on-the-service-in-one-place.md)
- [Keep each repository's map and its history in one SQLite `.daodan` file, outside the checkout](2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md)
- [Join flow links only on a shared literal key, with one link type](2026-11-27-join-flow-links-only-on-a-shared-literal-key.md)
