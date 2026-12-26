# Project history after a line shift

## Question

Does a new analysis recognise the same nodes, flows and calls when their lines moved, on real revisions and on a
controlled shift? How much does the file grow when one citation per symbol moves in a project with 2,000 cards?

## Component

`project_rows.reconcile` assigns object ids. `project_file.analyse` writes revisions to format 4.

## Method

Run both scripts from the repository root with the test dependencies and `PYTHONPATH=.`.

### Real revisions

`revisions.py measure` replays `results/<case>.json` as two analyses of one project file and prints the counts below. It
needs no network and no checkout. The same records feed `tests/test_codebase_map_project_revisions.py`.

| Case | Older commit | Newer commit | Between them |
| --- | --- | --- | --- |
| [Actual](https://github.com/actualbudget/actual) | `d9c18477` | `9f046e7d`, the corpus commit | 59 commits |
| [Linkding](https://github.com/sissbruecker/linkding) | `b1e4109f` | `27b7303b`, the corpus commit | 59 commits |
| Daodan's viewer | `fc953007` | `ab68e14a` | 2 commits that change the page |

The commits were chosen for their distance, before any result. The viewer was added afterwards, to see on another
project the functions called after their place, which move in Actual and not in Linkding.

`revisions.py record <case> <clone with both commits>` made each record on 21 December 2026. It exports both commits
with `git archive`, maps each with `MapService.create_run(engine=False)` and takes the flows of the App's envelope. This
is the static analysis Daodan does without a container: links proved by names and scopes, and the entries its readers
find in the code. No model answered. `cases.json` classifies a few of the entry shapes the App would ask about, after
reading the source: the routes, the Huey tasks and the page events of Linkding, and `app.method` in Actual. A record
keeps only the flows that touch a file changed between the commits, because the others have the same rows. It also keeps
the hunks of `git diff -U0`.

Git's line mapping is the reference. It says on which line of the new revision each old line is, and the rule under test
does not read it. Every old object is one of these.

| Word | Meaning |
| --- | --- |
| kept | At the mapped line with its id. *Moved* are the kept ones whose line changed. |
| ambiguous | At the mapped line with a new id. Another object of that file shares all but the line. |
| lost | At the mapped line with a new id, although it had one candidate. |
| swapped | At the mapped line with a new id, while its own id went to another object. |
| rewritten | Its line was edited, and its id went on to the only candidate. |
| ended | Its line was edited or its object is no longer in the flows, and its id ended. |

The engine links, the routes Noir declares and the framework tools need Daodan's container, so these records do not have
them. `modal_revisions.py` maps the same commits with those analyzers, one VM per commit. It has not been run: it starts
Modal, which is no longer used, and waits for its [conversion](../../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal):

```bash
uv run --with 'modal[api-proxy-support]' modal run benchmarks/project-history/modal_revisions.py \
    --case linkding --clone <clone with both commits> --out <folder>
```

Repeat it with `--case actual`. It writes `<folder>/<case>.json`, which `revisions.py measure <file>` reads.

### Controlled shift

`measure.py` is the synthetic reference and shares no input with the real revisions. The driver uses temporary files. It
takes the endpoints, verbs and numeric citations of the flow arrows in `examples/{actual,linkding}/system.json`,
excluding map-only arrows. It models endpoints as modules, replays the same rows, then adds 1,000 to each line number to
avoid coincidental matches. The counts for edges and steps are retained ids and original ids. A separate workload writes
2,000 symbols and 2,000 cards, 20 per file. Each symbol cites its own file and three other files. Only the first citation
moves. The driver reports committed file growth in bytes, new evidence rows and changes from the preceding revision.

## Decision rule

The unchanged replay must keep every id and open no version. Only allow a moved object to inherit a previous identity
when there is one possible correspondence in the same file, everything but the line being equal. Keep exact matches first
and leave ambiguous cases unmatched. On real revisions nothing may be lost and nothing swapped, and every ambiguous
object must have an id of its own. A change of the rule must increase the retained ids on more than one project. Measure
storage independently. Both old and new locations must stay readable. An improvement must retain the same evidence,
including its analysis and multiplicity.

## Result

### Identities on real revisions

Measured on 21 December 2026. *Before* is the rule that followed a line shift for calls only, *after* is the
[rule in force](../../docs/adr/2026-12-21-follow-a-line-shift-only-when-one-correspondence-is-possible.md). The columns
without either word are of the rule in force.

| Case | Object | Old | Kept before | Kept after | Moved | Ambiguous | Lost before | Lost after | Rewritten | Ended |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Actual | calls | 235 | 199 | 203 | 69 | 13 | 4 | 0 | 5 | 14 |
| Actual | flows | 70 | 13 | 64 | 51 | 4 | 51 | 0 | 1 | 1 |
| Actual | nodes of the flows | 183 | 173 | 178 | 5 | 4 | 5 | 0 | 1 | 0 |
| Linkding | calls | 267 | 254 | 254 | 63 | 8 | 0 | 0 | 0 | 5 |
| Linkding | flows | 36 | 16 | 34 | 18 | 0 | 18 | 0 | 0 | 2 |
| Linkding | nodes of the flows | 190 | 187 | 187 | 0 | 0 | 0 | 0 | 0 | 3 |
| Viewer | calls | 101 | 101 | 101 | 1 | 0 | 0 | 0 | 0 | 0 |
| Viewer | flows | 11 | 2 | 11 | 9 | 0 | 9 | 0 | 0 | 0 |
| Viewer | nodes of the flows | 64 | 58 | 64 | 6 | 0 | 6 | 0 | 0 | 0 |

No id was swapped, before or after. One flow of Actual counts as ended because its line was rewritten, although a reader
would follow it: the search box of `ManagePayees.tsx` binds `applyFilter` at column 10 of line 288, then at column 12 of
line 228, one level deeper. The rule compares the column, so the flow gets a new id. The steps that keep their id go from 339 to 487 of 528 in Actual, from 463 to 599 of
630 in Linkding and from 185 to 186 of 186 in the viewer. The unmoved flows left out of the records are 181 in Actual, 57
in Linkding and 154 in the viewer, counted on the older commit.

The calls already kept their ids. What failed was the flow: its key holds the line that binds its entry, so every moved
binding made a new flow with new steps. The nodes that failed are handlers written in place, named after their line and
column. All three now follow the same rule, and the rule passes on the three cases.

The ambiguous calls are two or three calls between the same two functions in one file, such as the two calls of
`_create_html_snapshot` to `_generate_asset_filename` in Linkding's `assets.py`. The later analysis removes the old ones
and adds the new ones, and each revision shows its own with their lines. Actual's four ambiguous nodes are handlers of
`Experimental.tsx` and `settings/index.tsx`, two per file at the same column. Their four flows are ambiguous with them.
The rewritten lines of Actual were read in both commits: each is the same call or handler with other arguments. The
calls that ended were read too. In Linkding the function that made or received the call was replaced or emptied, or is
no longer an entry of its own (`background_task_view`). In Actual two calls moved from `loadBudget` to a new function,
and twelve functions of `server/auth/app.ts` have no arrow to TypeScript in the newer analysis.

### Controlled shift and growth

GitHub Actions on Linux, [before](https://github.com/acaprino/daodan/actions/runs/50272695617)
and [after](https://github.com/acaprino/daodan/actions/runs/50273042421) the second matching pass for calls.
The unchanged replay retained every id and opened no version in both projects. The shifted replay gave these counts.

| Project | Edges before | Edges after | Steps before | Steps after | Bytes added before | Bytes added after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Actual | 0/383 | 280/383 | 0/392 | 286/392 | 503,808 | 368,640 |
| Linkding | 0/153 | 131/153 | 0/153 | 131/153 | 196,608 | 118,784 |

Both projects pass the rule. The 125 remaining edges have no unique match. Both runs wrote 383 citations for
Actual and 153 for Linkding. The counts are the same with the rule for flows and handlers, which this input does not have.

The first run finished the two projects and then stopped because the synthetic envelope lacked its empty
`gaps` list. The second run supplied that list. With 2,000 symbols and 2,000 cards, the unchanged replay
added 73,728 bytes with no new versions or citations. Moving one citation per symbol added 1,204,224 bytes.
All ids survived. The 2,000 symbols opened versions carrying 8,000 citations, the cards opened none.
Format 4 keeps the full evidence for each version, including the three stationary citations per symbol.
Ignoring line changes would leave an outdated source location in the current version.

## Limits

- The real revisions are three pairs mapped without a container. The links of the engines, with their grades and
  conflicts, and the routes of the framework tools are not measured. One function that answers several routes may bind
  them at one place, which would make them ambiguous.
- An exact line comes first. A call that moves onto the line another call of the same two functions had takes its id,
  and the other gets a new one. No recorded pair has the case.
- No file was renamed between the commits. The calls and the flows of a renamed file get new ids, because a site holds
  its path.
- Gaps are not measured. Their text can hold a line, and it is part of what identifies them.
- The controlled shift edits recorded data and says nothing on how often lines move in live repositories.
- SQLite page allocation affects byte counts.

## D14.2 · Manual changes on a portable copy

[Regression cases](../../tests/test_codebase_map_project_file.py) use the
real card store and a SQLite backup. A person changes a purpose and gives
a reason. The next analysis supplies a third value. After publishing it
twice, close the database, copy it and reopen the copy.

Require one conflict, the original value, the manual choice with author
and reason, and the incoming value with its producer. The retry must leave
the revision at three. A distinct run with the same values must reach four.
A synthetic credential must stay out of manual text, the reason and
imported symbol and flow cards.

[Before](https://modal.com/apps/alfio-caprino/main/ap-alDHJvzOztIFMNIOfRuQ3z)
the retry added a revision, an imported card contained the synthetic token,
and neither form of manual submission was refused. The [first checks](https://modal.com/apps/alfio-caprino/main/ap-fabAM8zr5cITeeDcKOn4oF)
covered the transaction and the card store. After extending the check to
all record stores, [four test groups](https://modal.com/apps/alfio-caprino/main/ap-eblE90WrrpMkZy3vGtP5SG)
returned exit code zero. The Modal service logs preserve those exit codes.
The local client disconnected before collecting the combined count.
