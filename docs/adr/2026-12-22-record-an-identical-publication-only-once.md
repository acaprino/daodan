# Record an identical publication only once

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

An analysis can be delivered to the portable project file more than once.
A retry can add an empty revision, including when the initial delivery
already retained a conflict on a manually corrected field. A subsequent
analysis of unchanged sources can also produce identical fields. Its
identity and timing are evidence.

## Decision

After reconciliation, under the existing write transaction
(`project_file.commit`, `_same_run`), reuse the
current analysis revision only when no version, edit or conflict changes
and the same author repeats a fully identified run. Match the complete
source snapshot including its inventory digest, Daodan version, recorded
configuration including the run identifier and any explicit start time.
Check the expected head before making this decision. Keep the original
publication summary. Preserve every manual revision and every distinct
analysis. A missing inventory digest or run identifier prevents reuse.

## Alternatives considered

- Comparing only values would lose runs, producers and changes of evidence.
- Deduplicating by run identifier alone would hide a newer result from a
  partially completed run.
- A second publication ledger would duplicate the identity stored with
  the revision.

## Consequences

A retry returns the same revision number, even across an open conflict.
The current source inventory and full run configuration have to match.
A changed setting can therefore add a revision with no changed objects.
No file schema change is needed.

## Evidence

- [Writer and transaction](../../daodan/core/project_file.py)
- [Portable card, conflict and repeated publication](../../tests/test_codebase_map_project_file.py)
- [Revision contract](../specs/project-file.md#revisions)

## Related

- [Keep each repository's map and history in one SQLite file](2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md)
- [Follow every field of an object](2026-12-18-follow-every-field-of-an-object-and-tell-its-history-with-the-analyses.md)
