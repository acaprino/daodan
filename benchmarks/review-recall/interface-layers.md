# Interface layers

[Review recall](README.md) · [The reviewer and its examples](../../docs/reference/plugins/senior-review-catalog.md#layers-placement-and-redraw-by-example) · [Decision](../../docs/adr/2026-12-22-give-layers-placement-and-redraw-one-reviewer.md)

## Question

Does `ui-layering-auditor` find defects that other reviewers miss, how often does it report one that is not there, and
which changes does it have to read?

## Component

| Part | Code |
| --- | --- |
| What the reviewer looks for | [`ui-layering-auditor.md`](../../daodan/review/roles/ui-layering-auditor.md) |
| The job it works in | `accessibility-auditor` in [`catalog.toml`](../../daodan/review/catalog.toml) |
| Which changes bring in that job | The signal `accessibility` of [`review_roster.py`](../../daodan/core/review_roster.py) |

## Method

| Code under review | What it holds | What it tells |
| --- | --- | --- |
| Ten real defects | Defects that Sigrid had. Nine come from its confirmed repairs, three each of layers, placement and redraw. The tenth is the notice that started this work | Whether the reviewer sees what people ran into |
| Twelve ordinary changes | Interface changes that are not among the confirmed repairs, six of Sigrid and six of Daodan | How often it is wrong where nobody knows of a defect |
| Nine planted defects | Three small applications, without a framework, in Preact and in Vue, with twelve correct cases that look like a defect. A browser showed each one | Whether another model finds them too |

Every run is of 22 December 2026. Reviewers, judges and the reader who checked the repairs are agents of Claude Code,
all on one model. The planted defects also went to the Janura model.

On the real defects it is compared with six others: `accessible-navigation-auditor`, `accessible-perception-auditor`,
`ui-coherence-auditor`, `ui-race-auditor`, `react-auditor` and `local-correctness-auditor`.

A case has at most five production files and 150 KB of them. A fixed seed drew them:

- When the trial began, 16 repairs were confirmed, small enough and with their cause in Sigrid's own source: four of
  layers, nine of placement and three of redraw. The three of redraw are all in.
- The ordinary changes come from 151 commits of Sigrid and 12 of Daodan since 8 December. Of a Daodan commit only
  `viewer/` and `site/` count and are shown. They were drawn again before any review, because the first draw held pages
  that a build had written.

A reviewer gets its instructions, the source at one commit and the files in scope, which on the nine drawn defects are
the files the repair changes. The environment adds the `AGENTS.md` of that day of Sigrid, Daodan and Mukade, except for
the Janura model. A reviewer has no history, no network and no other answer: the record of every call shows that none
opened a file of another folder. A judge reads each finding without knowing who wrote it, with the history and the
repair at hand. Two judges read those on the ordinary changes.

To know which changes the reviewer has to read, other agents went through the history of Sigrid and Daodan and proposed
95 repairs of such defects. A second reader tried to disprove each one, and 88 stayed: 25 of layers, 43 of placement and
20 of redraw. [reach.py](reach.py) sends each of them whole through the roster and counts how many the reviewer would
read:

```bash
PYTHONPATH=. python -B benchmarks/review-recall/reach.py ../sigrid fixes/sigrid.json senior-review:ui-layering-auditor
PYTHONPATH=. python -B benchmarks/review-recall/reach.py . fixes/daodan.json senior-review:ui-layering-auditor
```

The defects and the answers stay outside this repository, like
[the other cases](README.md#keeping-the-two-editions-blind-and-recoverable).
[layering-1.sha256](layering-1.sha256) identifies the two archives of the first trial and
[layering-2.sha256](layering-2.sha256) those of the second. `layering-1-input.zip` holds what a reviewer may
see, with the briefs and the scripts of the runs. `layering-1-judge.zip` holds the defects, the repairs, every answer
and the scripts that count the tables below: `count.py`, `commits.py` and `cost.py`.

## Decision rule

Each rule was written before the runs it decides.

1. The reviewer keeps a file of its own if, on the ten real defects, it finds at least two that the six others miss
   together, and at most one in four of its findings is not a defect.
2. It works inside the job of `accessibility-auditor`, with no trigger of its own, if that job finds at least two thirds
   of the real defects the reviewer finds alone, and if on the ordinary changes at most one in four of its findings is
   not a defect and at most three of the twelve reviews hold such a finding.

An earlier rule, for the planted defects, asked the reviewer to add at least two to those that one light job finds. With
Claude it added one, because the others already found eight of nine. That rule failed, so the ten real defects and rule
1 were added to decide.

## Result

Rules 1 and 2 hold.

### Real defects

| Reviewers | Defects found, of 10 | Findings | Not a defect |
| --- | ---: | ---: | ---: |
| The six others, in one job | 5 | 167 | 3 |
| `ui-layering-auditor` alone | 9 | 63 | 0 |
| The job of `accessibility-auditor` with it | 8 | 109 | 1 |

The six together missed five. The reviewer alone found four of those, the notice among them. The fifth escaped
everybody.

The shared job lost one more that the reviewer finds alone. Of its eight, `ui-layering-auditor` wrote five and its two
neighbours three. That job was not run without the reviewer on these ten.

One of the ten holds two defects with one repair: a picture that vanishes while it flies back to its place, and a
"Retry" button that loses the focus when it is pressed. The six and the shared job found only the second. Counting only
the first, they find four and seven, and both rules still hold.

### Ordinary changes

Six of the twelve reviews had nothing to report. The others hold 13 findings, five of them by `ui-layering-auditor`.
Both judges confirmed all 13 and traced them to the change, and a browser showed each one. Two of the Daodan changes
make the same edit to the same screen a week apart, so the 13 findings are 12 defects, four of them by
`ui-layering-auditor`.

### Planted defects

| Reviewers | Claude, of 9 | Janura, of 9 |
| --- | ---: | ---: |
| The other reviewers in one light job | 8 | 6 |
| The same job with `ui-layering-auditor` | 9 | 8 |
| `ui-layering-auditor` alone | 9 | 7, then 8 |

Nobody reported a correct case. All the runs together, the incomplete ones too, gave 93 findings.
`ui-layering-auditor` wrote 46 of them and all are defects. Six of the other 47 are not, all with Janura.

### Changes the reviewer reads

| Repairs of | By the file that changes | By words in the changed lines |
| --- | ---: | ---: |
| Layers | 24 of 25 | 19 of 25 |
| Placement | 43 of 43 | 20 of 43 |
| Redraw | 20 of 20 | 9 of 20 |

The words are the pattern that chose the reviewer at first. The same script counts them on `caf3f3c9`, which still had
it. In 1,803 commits of Sigrid, of Mukade and of Daodan since 8 December, the pattern would add three to those the job
reads: a layer written only in a plain script, which is the repair missed above, and the two commits that wrote the
pattern.

### Cost

`composition.estimate_tokens` for the whole review of a change to one file, against the same review without the
reviewer. It gives a low and a high estimate:

| Change | Jobs | Instructions | Estimated tokens |
| --- | --- | --- | --- |
| A stylesheet, before a commit | 1, as before | 5 KB more | 0.9 to 1.2 % more |
| A stylesheet, on a branch | 2, as before | 5 KB more | 0.8 to 1.0 % more |
| A React view, on a branch | 5, as before | 5 KB more | 0.5 to 0.6 % more |

A job of its own on the same stylesheet would cost 16 to 19 % more.

## Second trial

### What it asked and its decision rule

A review of the instructions of `ui-layering-auditor` had proposed six changes, each where the text seemed to give no
clear answer: an element in front that hides what the person needs, an error under its field, a winning layer kept as an
open check, the limits of scroll anchoring, writing directions, and who owns what a redraw takes from the rest of the
screen. A changed text does not inherit the results above, so this trial asked whether to adopt it.

Written on 22 December 2026, before any case of this trial was drawn or opened.

**Groups.** The same job of `accessibility-auditor`, three times: without `ui-layering-auditor`, with its text of the
first trial (the old one) and with the changed text (the new one). The job without it uses the text its two members had
before `ui-layering-auditor`, because today's hands displaced and hidden content over to that reviewer. Nothing else
differs.

**Cases.**

- Fourteen real defects, each from the repair that removed it: eight of Sigrid (four of placement, two of layers, two of
  redraw) that no reviewer has seen, and three from each of two projects without Sigrid, on different frameworks. The one
  repair that the author of the first text had read stays out.
- Four ordinary changes: two of Sigrid and one of each other project.
- One small page with pairs written for the six changes: a defect and a correct case that looks like it. It checks that
  the text is followed. It says nothing on how often such defects occur, and its author knows the text.

A fixed seed draws the cases. In the other projects it orders the commits that call themselves a fix and change at most
five interface files and 150 KB, whatever words they use, and a reader goes down the list until three hold a defect of
layers, placement or redraw. A reviewer gets the files of the repair and others of the same folders, up to eight files
and 200 KB, without knowing which are which.

**Readings.** Every group reads every real defect twice, so each has 28 readings. The new text reads every ordinary
change twice. Old and new text, each alone, read the page of pairs three times.

**Judges.** Another model than the one that reviews. A judge sees all the findings on one case, shuffled and without
their group, with the repair at hand. A finding counts as the defect only if it names the same element and the same
consequence. A finding that decides a rule and can be shown in a browser is shown there.

**Rules.**

1. The new text replaces the old one if it finds the defect in at most two readings fewer than the old, at most one in
   four findings of `ui-layering-auditor` is not a defect, that share is at most ten points above the old one's, and on
   the page of pairs it gives no fewer expected answers than the old.
2. `ui-layering-auditor` earns its place in the job if the job with the text that rule 1 keeps finds the defect in at
   least three readings more than the job without it, and finds at least two defects that the job without it never finds.
   If it does not, the owner decides what to do with it.
3. On the ordinary changes at most one in four findings is not a defect, and at most two of the eight readings hold such
   a finding.

The figures are also given for each project. They are too few there to decide anything.

**Added after the count, before the run it describes.** The reviewers of this trial are a lighter model than users
often run, and they found few defects. A larger model therefore reads the fourteen defects once with each version of the
job. It decides none of the rules. It tells whether the model explains the low count. In both runs a judge also marks
the open checks (`gaps`) that name the known defect.

### Result

Rule 1 fails, so the six changes were dropped and the text of the first trial stays. Rule 2 holds with that text, with
the fewest defects it accepts. Rule 3 holds for the new text, the only one it was asked of.

| Same job of `accessibility-auditor` | Readings that find the defect, of 28 | Defects found at least once, of 14 | Findings of `ui-layering-auditor` | Not a defect |
| --- | ---: | ---: | ---: | ---: |
| Without `ui-layering-auditor` | 1 | 1 | | |
| With the old text | 5 | 3 | 32 | 0 |
| With the new text | 3 | 2 | 43 | 3 |

| Page of pairs, each text alone, three readings | Defects reported, of 15 | Correct cases reported, of 15 |
| --- | ---: | ---: |
| Old text | 15 | 0 |
| New text | 14 | 0 |

- **Rule 1.** The new text finds the defect in two readings fewer, which the rule allows, and its wrong findings stay
  within the limit. On the page of pairs it once missed the error that waits for the server and then moves the fields
  below. The old text gave every expected answer, so on that page the six doubts of a reader changed nothing for the
  reviewer. One answer in thirty is little, and another run could turn it, but the rule was written beforehand and the
  new text shows no gain elsewhere either.
- **Rule 2.** The job with the old text finds the defect in four readings more, and finds two defects the job without it
  never finds: a line that leaves a guided step and moves the buttons under the pointer, and a notice over the buttons
  of a dialog. The third is a button that loses the focus as it is redrawn. `accessible-navigation-auditor` finds it in
  all three versions.
- **Rule 3.** Seven of the eight readings had nothing to report. The other holds one finding, which is right.

**Few defects are found.** The first trial found eight of ten with this job, this one three of fourteen. All three are of
Sigrid, eight of the fourteen cases. Of the six defects of the two other projects no reading of the lighter model reports
one. The larger model does no better: read once, it finds one defect without the reviewer, two with the old text and three
with the new, one of them outside Sigrid. So the lighter model is not the cause. Here a reviewer had up to eight files and
not only those of the repair, and the cases were drawn anew. The trial does not tell the two causes apart.

**Many are seen and left open.** With the old text, nine of the 28 readings name the known defect among the open checks,
six defects in all. In two of those readings a finding reports it too. Four of the six defects never become a finding. A menu without a limit to its height is one: all six
readings of the three versions ask whether a long list stays within reach, and say that only a measure can tell. The
measure in the browser was [tried and did not enter](../ui-flows-auth/layout.md).

## Limits

- All ten real defects and 87 of the 88 repairs come from Sigrid, and the interface of Daodan is built on it. Outside it
  the reviewer read the three small applications and one change to the plain pages of Daodan's site.
- The instructions were written from the notice, which is one of the ten, and rewritten after their author had read the
  repairs of two more. On the other seven the reviewer finds six alone, the six others four and the shared job five.
  Both rules hold there too, the first by the least it asks.
- On the real defects a reviewer had one to five files to read, nearly always those the repair changes. That is the same
  for every group, but a review of a whole change has more to read and can find fewer.
- Each case was reviewed once by each group of reviewers. The figures do not say how stable an answer is.
- One model wrote the findings and judged them. A browser showed every planted defect and every finding on the
  ordinary changes. Most findings on the real defects were judged by reading the source and its repair.
- On the planted defects the instructions had one sentence less, on scroll anchoring, and accessible perception kept
  every defect that blocks an action.
- Ticket board also had a defect that nobody planted: an "Undo" strip moved up when another strip arrived. No reviewer
  reported it. The archive holds the application as reviewed and with that corrected.
- The catalogue explains the reviewer with cases like those of one planted application, photo desk. It is no longer
  blind.
- The repairs were replayed, not the changes that introduced the defects.
- The Janura model answered 14 of 18 reviews, six of them at a second try with more room for the answer. The second runs
  of the first two rows are incomplete, so the table leaves them out.
- In the second trial two different models of one family wrote and judged the findings. Two judges read every finding of
  `ui-layering-auditor` and every one that matches a known defect, and agreed on all of the lighter model's. On the larger
  model's they disagreed on three, and at least one judge rejected four of the 34 with the old text and three of the 33
  with the new. The page of pairs and the open checks of the
  lighter model had one judge.
- The answer keys of the second trial were written by an agent from each repair. For the guided step the message of the
  repair speaks of another reason, and the movement was read in the source, then measured in a rebuilt page at 40 px.
- The author of the page of pairs knew the six changes.
- The boundaries that the six changes gave to `react-auditor`, `ui-race-auditor` and `ui-coherence-auditor` were not
  measured, because those reviewers are not in this job. They were dropped with the rest.
