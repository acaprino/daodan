# Take a flow step's verb from the kind of the edge it crosses

- **Status:** Accepted
- **Date:** 2026-12-09

## Context

A step of a flow (`steps`) has a variant, an order and a `label`. The App writes the step's type into `label`, while the
reference corpus writes a description there. Interface flows need verbs that the system map's arrows did not
have (sending without waiting, receiving, listening, changing data in place), and the verbs must hold for any project,
not for the cases seen so far. Every step already crosses at least one edge (`step_edges`), and branches and loops
already live in `step_transitions`.

## Decision

- A step's verb is not written: it is `edges.kind` of the edge the step crosses in `step_edges`. `steps.label` stays
  text; readers prefer the edge's `data` attribute for the description.
- The verbs are closed, ten: a step passes control (`attiva`, `chiama`, `invia`, `riceve`, `ascolta`), moves data
  (`legge`, `scrive`, `trasferisce`), changes data in place (`trasforma`, an edge from a node to itself) or relies on
  something without moving anything (`usa`). `system_map.ARROW_KINDS` holds them, and the system map refuses any other
  kind.
- `stessa informazione` (one datum kept in two places) stays an arrow of the map but is never a step's verb:
  `project_rows.from_envelope` refuses a step on it.
- Every step has at least one edge in `step_edges`; branches and loops are `step_transitions`, never steps without an
  edge. A composite action such as «Login» is a flow of atomic steps, never a verb.
- An arrow between two nodes with code is proved by the links between them; `trasforma` and `stessa informazione`,
  which no link proves, are declared arrows that cite a `path:line` (`system_map._declared`).

## Alternatives considered

- A new column `steps.verb`: rejected; it changes the DDL, so every existing `.daodan` is refused ([Change the `.daodan` format in place, without migrations, and raise its version at each change](2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md)), and the verb
  would be written twice.
- Control steps without edges (`decide`, `ripete`, `attende`, `termina`): rejected; they break the step identity by
  first edge (`project_rows._step_signatures`) and split the validation rule.
- Closing `steps.label` on the verb list: rejected; `label` is free text in the corpus.

## Consequences

- «Which flows share this action?» is a query on the edge's `edge_id` (`steps_using_edge`).
- No link type of `flows` proves `invia`, `riceve` or `ascolta` yet: between two nodes with code such an arrow states
  only what its links say.
- Corpus steps that crossed a `stessa informazione` arrow disappear when the reference files are regenerated; reading
  an older `.daodan` does not refuse them.

## Evidence

- [`docs/concepts/map-model.md`](../concepts/map-model.md#the-ten-step-verbs), «The ten step verbs»
- [`docs/specs/proposed/access-and-credentials.md`](../specs/proposed/access-and-credentials.md#alternatives-considered),
  «Alternatives considered»
- [`daodan/core/system_map.py`](../../daodan/core/system_map.py) (`ARROW_KINDS`),
  [`daodan/core/project_schema.sql`](../../daodan/core/project_schema.sql) (`steps`, `step_edges`, `step_transitions`)

## Related

- [Change the `.daodan` format in place, without migrations, and raise its version at each change](2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md)
- [Join flow links only on a shared literal key, with one link type](2026-11-27-join-flow-links-only-on-a-shared-literal-key.md)
- [Make every edge in deterministic code, mark its generators, and keep it no more certain than its nodes](2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)
