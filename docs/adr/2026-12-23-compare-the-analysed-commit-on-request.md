# Compare the analysed commit on request

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

The App reads the code of one commit and could not show what changed in it. The checkout is a clone of depth 1, so
the previous commit is not on the computer. A comparison is useful only to a person who asks for it.

## Decision

- `GET /api/app/changes` compares the analysed commit with its first parent, or with another commit already analysed
  on this computer for the same repository and branch. No other commit is accepted.
- The parent is fetched with `--depth 1` the first time the comparison is asked for. Commits already analysed are
  read from their own checkouts, without the network. The analysis itself fetches nothing more.
- Git reads objects only: no checkout, no filter and no external diff of the project.
- Each side is masked with `secret_mask` before it leaves the server. A file whose text cannot be shown, and one over
  the size limits, is named with the reason.
- The change set is not part of the map or of the `.daodan` file.

## Alternatives considered

- Cloning with depth 2: rejected. Every analysis would pay for a comparison few people ask for.
- Asking GitHub's API for the comparison: rejected. It has its own limits, and the text would bypass the masking.
- Comparing two graphs instead of two texts: it answers another question and stays open.

## Consequences

- The first comparison needs the network. Without it the App says why and offers to try again.
- A merge commit is compared with its first parent only.
- The mask reads the lines of the change, not the whole file: a changed line inside a long key whose first line is
  outside the change can stay readable in the person's own page.

## Evidence

- [`daodan/core/commit_changes.py`](../../daodan/core/commit_changes.py) (`changes`),
  [`daodan/core/app.py`](../../daodan/core/app.py) (`/api/app/changes`)
- [`tests/test_commit_changes.py`](../../tests/test_commit_changes.py),
  [`viewer/test/app-model.test.ts`](../../viewer/test/app-model.test.ts)
