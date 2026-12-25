# Show a flow's branches only where their succession was read

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

`step_transitions` can hold branches, joins and conditions. No reader used it, because its writers do not mean the same
thing by it. An analysis links each step to the next in the order the trace visited them, which is not what causes what.
The generator of the reference corpus derived transitions from the order of the arrows, and dropped their conditions.

**Example.** The shop asks a fraud check, then saves the order as paid or as held. The App listed «save as paid» and
«save as held» one after the other, as if both happened.

## Decision

- What follows a step is declared, never derived from the order of the steps. In the corpus an arrow says it with `next`
  ([What follows a step](../reference/reference-corpus.md#what-follows-a-step)), each passage with the line that decides it.
- `project_files._system` writes it as the flow attribute `succession` and as the matching `step_transitions`. The
  attribute holds what the table has no column for: the citation, `else`, a condition nobody could read, and the
  difference between a step that ends the flow and one nobody verified.
- `project_rows.to_envelope` and `app_view.flow` answer a succession only from that attribute. A flow without it is
  shown as the list of its steps, as before, and its transitions stay out of the answer.
- The tables do not change, so the format keeps its version.

## Alternatives considered

- Read `step_transitions` for every flow: rejected; an analysis would show the order of its trace as causality.
- One variant per path: rejected; the common steps repeat in each, paths multiply with every branch, and the App keeps
  only the first variant without a profile.
- New columns on `step_transitions`: rejected for the trial; every existing `.daodan` would be refused, with its manual
  edits.

## Consequences

- The maps of an analysis look the same. An analyzer that can prove a succession can write the same attribute.
- The succession is written twice in a file. Both come from one place, and layer 1 of `verify_corpus.py` refuses a file
  that differs from what the generator writes.
- Two cases of the corpus declare one flow each. In the others the App shows no branch.

## Evidence

- [Checks of the declaration](../../tests/references/test_reference.py) and
  [from the reference to the App's answer](../../tests/references/test_project_files.py)
- [Expected facts of the two flows](../reference/reference-corpus.md#the-layers-verify_corpuspy), read apart from the reference

## Related

- [Take a flow step's verb from the kind of the edge it crosses](2026-12-09-take-a-flow-steps-verb-from-the-kind-of-its-edge.md)
- [Change the `.daodan` format in place, without migrations, and raise its version at each change](2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md)
