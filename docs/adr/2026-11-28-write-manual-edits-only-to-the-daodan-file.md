# Write manual edits only to the `.daodan`, never to the analysed project

- **Status:** Accepted
- **Date:** 2026-11-28

## Context

A person can rename or describe a node in the App. Two files of the analysed project already confirm facts:
`codebase-modules.json` (declared modules) and `codebase-system-map.json` (the system map an assistant records). The
question was who owns a manual edit when the App changes a value that one of those files also declares.

## Decision

- The `.daodan` is the only place the App writes a manual edit. An edit never touches the analysed project, and Daodan
  never writes the project's files.
- `codebase-modules.json` and `codebase-system-map.json` stay inputs of the analysis: a declared value arrives like
  every other value of the analysis, with provenance `declared` in its version and `origin` in a conflict.
- A declared value that changes under an edit is a conflict shown with both values and their provenance, never a silent
  precedence. Compatible edits are kept on re-analysis.
- The rule lives in one function, `project_file.incoming`: another answer of the owner changes only that function, its
  test and the spec's sentence.

## Alternatives considered

- Writing the App's edits into `codebase-modules.json` or `codebase-system-map.json`: rejected; Daodan never writes the
  analysed project.
- Letting declared files win over edits, or edits over declared files, silently: rejected; a change on either side must
  be visible as a conflict.

## Consequences

- An edit records author, field (a JSON Pointer), starting value and starting revision (`manual_edits`); a conflict
  keeps the incoming value, its provenance and evidence until and after resolution.
- The App lets a person change `name` and `description` (`project_file.FIELDS`).

## Evidence

- [`docs/specs/project-file.md`](../specs/project-file.md#manual-edits-and-conflicts), «Manual edits and conflicts»
- [`tests/test_codebase_map_project_file.py`](../../tests/test_codebase_map_project_file.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
