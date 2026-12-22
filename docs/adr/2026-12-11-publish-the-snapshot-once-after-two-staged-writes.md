# Publish the snapshot once, after two staged writes

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

The snapshot (`manifest.sqlite`) is the input of every later step, of MCP and of the App. Writing it means listing
the files (`list_files`) and reading them (`read_code`); either can fail or be cancelled midway, and a half-written
snapshot must never replace a good one. On Windows a file cannot be replaced while a connection to it is open.

## Decision

- `snapshot.read_project` writes the snapshot in two writes, each into a temporary file beside the target: first the
  inventory (`file_inventory.write`, header `reading: "not-started"`), then the reading (`snapshot.write_reading`),
  which seals the semantic store (`build_semantic_store`). Only the reading publishes, once, with `os.replace`. The
  staged inventory and any leftover temporary file are removed at the end.
- `write_reading` reads exactly the files and languages of the inventory, in its order, and refuses a store whose
  header is not `reading: "not-started"`. It never walks the tree or detects languages again; a file changed since
  the inventory is read as it now is, and its row corrected.
- A failed reading is fatal for the run, and the previous snapshot stays intact. A caller that reuses the same path
  hands its open connection over to publication, which closes it before `os.replace`.

## Alternatives considered

None recorded.

## Consequences

- One file's failure is not the reading's: a parser error or non-UTF-8 bytes give that file `parse-error`, and a
  file that can no longer be read enters the header's gaps (`file_unreadable`, `file_too_large`).
- The search index is built by the callers after publication; a failed index leaves the snapshot usable.
- The steps after `read_code` see either the previous snapshot or the new one, never a mix.

## Evidence

- [Step 02 · `read_code`](../architecture/steps/02-read-code.md), «Mechanics» and «Contract»

## Related

- [Run independent checks within the selected analysis steps](2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md)
