# Version in the `.daodan` the envelope the App shows, without symbols

- **Status:** Accepted
- **Date:** 2026-11-28

## Context

The project file needed a rule for what becomes a versioned object. The envelope (`daodan/visual@1`) has every symbol
of every file, and each tool's raw results are large. In the envelope a file belongs to several groups (its folder, the
logical modules that hold it, «Tecnologie»), while a node of the file has one parent. Calls between two files are
summarised in one relation with a count; only flow steps carry a site.

## Decision

- The file versions the envelope the App shows, built with `symbols=False`
  (`visual.build_envelope`, `view_cache`, `project_rows.from_envelope`). A symbol is an object only where it is an end
  of a flow step. Tool results stay in the run's snapshot, cited by `analyses.config_json`; `technical_records` holds
  only `identity_match` proposals.
- An envelope entity is a node. Its parent is the physical membership (the folder that holds it, or
  `group:technologies`); every logical membership (the module that holds a file, a build unit) is a `member` edge.
- The identity key of a node or a relation is its `ref` in the envelope (`attributes.identity`, producer
  `daodan/visual@1`). A flow step is an edge of its own, with site and kind in its key; an edge whose grade changes is a
  new edge.
- On re-analysis (`project_rows.reconcile`), the same key and kind keep the `object_id`; a file gone and a file new with
  one equal SHA-256 in both inventories keep it too. Several candidates give no automatic match: an `identity_match`
  record and a gap ask the person (`project_file.confirm`, `pair`). Git's similarity is not used.
- A flow of the envelope is one variant without profile (`predefinita`) until the envelope carries variants per profile;
  then each is a variant with its profile.

## Alternatives considered

- Versioning tool results: rejected; they are large and reproducible from the run's snapshot.
- Versioning every symbol: rejected; the App does not show them, and most never change meaning for the map.
- Several parents per node: rejected; the spec gives one parent, and logical memberships are relations.
- Matching renamed files by Git's similarity: rejected; an uncertain candidate asks for confirmation instead.

## Consequences

- A rename with changes has no digest candidate: the old node stays with a `removed` conflict, and the person says
  which node it is.
- A repeated membership in the envelope is one `member` edge; one that repeats the parent is none.
- Summarised arrows, counts and screen geometry are derived data and are not stored.

## Evidence

- [`docs/specs/architettura.md`](../specs/architettura.md), «Tabelle», «Identità e storia»
- [`docs/formato-daodan.md`](../formato-daodan.md)
- [`tests/test_codebase_map_project_rows.py`](../../tests/test_codebase_map_project_rows.py)

## Related

- [Give each map node a species from a closed list, and derive its natures](2026-11-26-give-each-map-node-a-closed-species-and-derive-its-natures.md)
