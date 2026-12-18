# Project history after a line shift

## Question

How many flow edges and steps retain their identity after a line shift? How much does the file grow when
one citation per symbol moves in a project with 2,000 cards?

## Component

`project_rows.reconcile` assigns object ids. `project_file.analyse` writes revisions to format 4.

## Method

Run `PYTHONPATH=. python benchmarks/project-history/measure.py` from the repository root with the test dependencies.
The driver uses temporary files. It takes the endpoints, verbs and numeric citations of the flow arrows in
`examples/{actual,linkding}/system.json`, excluding map-only arrows. It models endpoints as modules, replays the
same rows, then adds 1,000 to each line number to avoid coincidental matches. The counts for edges and steps
are retained ids and original ids. A separate workload writes 2,000 symbols and 2,000 cards, 20 per file. Each
symbol cites its own file and three other files. Only the first citation moves. The driver reports committed
file growth in bytes, new evidence rows and changes from the preceding revision.

## Decision rule

The unchanged replay must keep every id and open no version. Only allow a moved call to inherit a previous
identity when there is one possible correspondence in the same file with the same endpoints, verb and profile.
Keep exact matches first and leave ambiguous cases unmatched. Require an increase in retained ids on both cases.
Measure storage independently. Both old and new locations must stay readable. An improvement must retain
the same evidence, including its analysis and multiplicity.

## Result

Measurements pending on the baseline and candidate commits.

## Limits

These are controlled edits to recorded data. They do not measure the frequency of line shifts in live repositories.
SQLite page allocation affects byte counts.
