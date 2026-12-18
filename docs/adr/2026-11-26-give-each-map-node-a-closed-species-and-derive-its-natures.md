# Give each map node a species from a closed list, and derive its natures

- **Status:** Accepted
- **Date:** 2026-11-26

## Context

The map has no node limit and is read two ways: in depth, opening and closing nodes, and across, showing the nodes of
one or more natures. The words for those natures were scattered and contradicted each other: the system map's levels
(`persone`, `funzioni`, `dati`, `codice`, `infrastruttura`), the flows' levels, where «fisico» meant code, the module
graph's `nature` field, which means concreteness, and the explorer's «physical» and «logical» views. A node type free
to each producer would let every reader and the project file disagree on what a node is.

## Decision

- Every node has one species from a closed list of 24 (`node_model.SPECIES`): `attore`, `applicazione`, `schermata`;
  `funzionalità`, `servizio o API`, `gateway`, `autenticazione`, `lavoro a orario`, `altro`; `entità`, `store`;
  `modulo`, `cartella`, `file`, `simbolo`; `database`, `coda`, `filesystem`, `dispositivo`, `container`,
  `servizio in esecuzione`, `rete`; `tecnologia`; `gruppo`. The `CHECK` on `nodes.species` in
  `daodan/core/project_schema.sql` holds the same list. `node_model.species_of` maps the envelope's `type` and the
  system map's `type` to a species.
- There are five natures, `persone`, `logico`, `dati`, `codice`, `fisico` (`node_model.NATURES`, the list the owner
  approved). A nature is never written: `node_model.natures` derives it from the species (`NATURE_OF`) and the position;
  an external logical node is also `fisico`, and a group has the natures of what it holds. `fisico` is where things run
  and every device; folders and files are `codice`.
- Concreteness is computed from the species (`node_model.concrete`): actors, entities, features, groups and logical
  modules are abstract. Unlike the natures, it is stored on the node (`nodes.abstraction`).
- A node has a type (`node_type`) only when it is bound to a catalog entry or a store rule (interface nodes repeat their
  species there); otherwise its species gives its icon.
- An edge's family (`Struttura`, `Dipendenza`, `Comunicazione`, `Flusso`) is derived from its kind
  (`node_model.EDGE_FAMILY`, `edge_family`) and has no column in `edges`; the mapping came with the UI navigation model
  ([Model UI navigation as `attiva` edges between existing species, inside `run_and_observe`](2026-12-09-model-ui-navigation-as-attiva-edges-between-existing-species.md)).
- An old level name (`funzioni`, `infrastruttura`) is refused with its new name (`system_levels.RENAMED`).

## Alternatives considered

- A type free to each producer: rejected; the reader, the filter and the project file need one closed vocabulary.
- Storing natures or edge families: rejected; a stored copy can disagree with the species or kind it comes from.
- Renaming the module graph's `nature` field: rejected; it means concreteness, no reader gains from the rename, and it
  touches caches and tests.
- A 25th species for UI actions: rejected in [Model UI navigation as `attiva` edges between existing species, inside `run_and_observe`](2026-12-09-model-ui-navigation-as-attiva-edges-between-existing-species.md).

## Consequences

- The project file's tests check that every species of `node_model.SPECIES` enters `nodes` and an invented one is
  refused, so the code's list and the DDL's cannot drift.
- Adding a species changes the DDL, which refuses files written before ([Change the `.daodan` format in place, without migrations, and raise its version at each change](2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md)).
- `container`, `servizio in esecuzione` and `rete` have no nodes yet. The App builds the natures `persone`, `codice` and
  `fisico` (`app_view.SUPPORTED_LEVELS`); `logico` and `dati` wait for the system map.

## Evidence

- [`docs/concepts/map-model.md`](../concepts/map-model.md), «Species», «Natures»
- [`daodan/core/node_model.py`](../../daodan/core/node_model.py)

## Related

- [Model UI navigation as `attiva` edges between existing species, inside `run_and_observe`](2026-12-09-model-ui-navigation-as-attiva-edges-between-existing-species.md)
- [Change the `.daodan` format in place, without migrations, and raise its version at each change](2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md)
