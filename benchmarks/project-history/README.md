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

GitHub Actions on Linux, [before](https://github.com/acaprino/daodan/actions/runs/50272695617)
and [after](https://github.com/acaprino/daodan/actions/runs/50273042421) the second matching pass.
The unchanged replay retained every id and opened no version in both projects. The shifted replay gave these counts.

| Project | Edges before | Edges after | Steps before | Steps after | Bytes added before | Bytes added after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Actual | 0/383 | 280/383 | 0/392 | 286/392 | 503,808 | 368,640 |
| Linkding | 0/153 | 131/153 | 0/153 | 131/153 | 196,608 | 118,784 |

Both projects pass the rule. The 125 remaining edges have no unique match. Both runs wrote 383 citations for
Actual and 153 for Linkding.

The first run finished the two projects and then stopped because the synthetic envelope lacked its empty
`gaps` list. The second run supplied that list. With 2,000 symbols and 2,000 cards, the unchanged replay
added 73,728 bytes with no new versions or citations. Moving one citation per symbol added 1,204,224 bytes.
All ids survived. The 2,000 symbols opened versions carrying 8,000 citations, the cards opened none.
Format 4 keeps the full evidence for each version, including the three stationary citations per symbol.
Ignoring line changes would leave an outdated source location in the current version.

## Limits

These are controlled edits to recorded data. They do not measure the frequency of line shifts in live repositories.
SQLite page allocation affects byte counts.
