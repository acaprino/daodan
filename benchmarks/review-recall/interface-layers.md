# Interface layers

[Review recall](README.md) · [The reviewer and its examples](../../docs/reference/plugins/senior-review-catalog.md#layers-placement-and-redraw-by-example) · [Decision](../../docs/adr/2026-12-22-give-layers-placement-and-redraw-one-reviewer.md)

## Question

Does `ui-layering-auditor` find defects that the other interface reviewers miss, how often does it report one that is
not there, and which changes does it have to read?

## Component

| Part | Code |
| --- | --- |
| What the reviewer looks for | [`ui-layering-auditor.md`](../../daodan/review/roles/ui-layering-auditor.md) |
| The job it works in | `accessibility-auditor` in [`catalog.toml`](../../daodan/review/catalog.toml) |
| Which changes bring in that job | The signal `accessibility` of [`review_roster.py`](../../daodan/core/review_roster.py) |

## Method

| Code under review | What it holds | What it tells |
| --- | --- | --- |
| Ten real defects | Defects that Sigrid had. Nine are drawn with a fixed seed from its confirmed repairs, three each of layers, placement and redraw. The tenth is the notice that started this work | Whether the reviewer sees what people ran into |
| Twelve ordinary changes | Interface changes that are not among the confirmed repairs, six of Sigrid and six of Daodan, drawn with a fixed seed | How often it is wrong where nobody knows of a defect |
| Nine planted defects | Three small applications, without a framework, in Preact and in Vue, with twelve correct cases that look like a defect. A browser showed each one | Whether another model finds them too |

Every run is of 22 December 2026. Reviewers and judges are agents of Claude Code. The planted defects also went to the
Janura model.

A drawn case has at most five production files and 150 KB of them. A drawn defect has its cause in Sigrid's own source,
not in a library.

A reviewer gets its instructions, the source at one commit and the files in scope. It has no history, no network and no
other answer: the record of every call shows that none opened a file of another folder. A judge reads each finding
without knowing who wrote it, with the history and the repair at hand. Two judges read those on the ordinary changes.

To know which changes the reviewer has to read, other agents went through the history of Sigrid and Daodan and proposed
95 repairs of such defects. A second reader tried to disprove each one, and 88 stayed: 25 of layers, 43 of placement and
20 of redraw. [reach.py](reach.py) sends each of them whole through the roster and counts how many the reviewer would
read:

```bash
PYTHONPATH=. python -B benchmarks/review-recall/reach.py ../sigrid fixes/sigrid.json senior-review:ui-layering-auditor
```

The defects and the answers stay outside this repository, like
[the other cases](README.md#keeping-the-two-editions-blind-and-recoverable).
[layering-1.sha256](layering-1.sha256) identifies the two archives. `layering-1-input.zip` holds what a reviewer may
see, with the briefs and the scripts of the runs. `layering-1-judge.zip` holds the defects, the repairs and every answer.

## Decision rule

Each rule was written before the runs it decides.

1. The reviewer keeps a file of its own if, on the ten real defects, it finds at least two that the six other interface
   reviewers miss together, and at most one in four of its findings is not a defect.
2. It works inside the job of `accessibility-auditor`, with no trigger of its own, if that job finds at least two thirds
   of the real defects the reviewer finds alone, and if on the ordinary changes at most one in four of its findings is
   not a defect and at most three of the twelve reviews hold such a finding.

An earlier rule, for the planted defects, asked the reviewer to add at least two to those that one light job finds. With
Claude it added one, because the others already found eight of nine. That rule failed, so the ten real defects and rule 1
were added to decide.

## Result

Rules 1 and 2 hold.

### Real defects

| Reviewers | Defects found, of 10 | Findings | Not a defect |
| --- | ---: | ---: | ---: |
| The six other interface reviewers, in one job | 5 | 167 | 3 |
| `ui-layering-auditor` alone | 9 | 63 | 0 |
| The job of `accessibility-auditor` with it | 8 | 109 | 1 |

The six together missed five. The reviewer alone found four of those, the notice among them.
The fifth escaped everybody. The shared job lost one more that the reviewer finds alone.

### Ordinary changes

Six of the twelve reviews had nothing to report. The others hold 13 findings, five of them by `ui-layering-auditor`.
Both judges confirmed all 13 and traced them to the change, and a browser showed each one.

### Planted defects

| Reviewers | Claude, of 9 | Janura, of 9 |
| --- | ---: | ---: |
| The other reviewers in one light job | 8 | 6 |
| The same job with `ui-layering-auditor` | 9 | 8 |
| `ui-layering-auditor` alone | 9 | 7, then 8 |

Nobody reported a correct case. `ui-layering-auditor` wrote 46 of the 93 findings and all of them are defects. Six of the
other 47 are not, all with Janura.

### Changes the reviewer reads

| Repairs of | By the file that changes | By words in the changed lines |
| --- | ---: | ---: |
| Layers | 24 of 25 | 19 of 25 |
| Placement | 43 of 43 | 20 of 43 |
| Redraw | 20 of 20 | 9 of 20 |

The words are the pattern that chose the reviewer at first. In 1,783 commits of three projects it would add two to those
the job reads: a layer written only in a plain script, which is the repair missed above, and the commit that wrote the
pattern.

### Cost

`composition estimate_tokens` for a change to one file, against the same review without the reviewer:

| Change | Jobs | Instructions | Estimated tokens |
| --- | --- | --- | --- |
| A stylesheet, before a commit | 1, as before | 5 KB more | 2.5 % more |
| A stylesheet, on a branch | 2, as before | 5 KB more | 1.7 % more |
| A React view, on a branch | 5, as before | 5 KB more | 0.9 % more |

A job of its own on the same stylesheet would cost 33 % more.

## Limits

- All ten real defects and 87 of the 88 repairs come from Sigrid.
- The instructions were written from the notice, which is one of the ten. On the nine drawn with a seed it finds eight alone,
  the six others five and the shared job seven.
- Each case was reviewed once by each group of reviewers. The figures do not say how stable an answer is.
- Reviewers and judges are models of the same family. A browser showed every planted defect and every finding on the
  ordinary changes. Most findings on the real defects were judged by reading the source and its repair.
- On the planted defects the instructions had one sentence less, on scroll anchoring.
- The repairs were replayed, not the changes that introduced the defects.
- The Janura model answered 14 of 18 reviews. The second runs of the first two rows are incomplete and left out.
