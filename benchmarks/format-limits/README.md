# The limits of the reference format

## Question

While reviewing the 238 projects of [`examples/`](../../docs/reference/reference-corpus.md), the reviewers wrote down
what they could not say in the case files. Which of these notes ask for a change, where does the information get lost,
and is it worth classifying all of them?

**Example.** In the shop, a reviewer notes that the command that cleans old carts has no kind of its own. Someone opens
the source, finds the command, sees that the case can only tell it in a sentence, and marks the note `vocabulary`. If a
second project has the same need, a new kind can be proposed.

## Component

The case files (`examples/<case>/*.json`), their checks (`tests/references/`), the generator of the `.daodan` files
(`tests/references/project_files.py`), the reader and the App's answer (`project_rows.py`, `app_view.py`).

## Method

- **Notes.** The reviewers' reports were kept in the repository until `1e8ce5a3` removed them. `limits.py` reads them
  from git history: 1,090 notes on 171 projects, 1,050 once the same words on the same project count as one. The proposal
  that asked for this measure counted 1,089 and 1,049.
- **Sample.** 360 notes in three draws of 120, with the seed 20261223, each size of project (S, M, L) in proportion to its
  notes. Rule 3 asked for the second draw (33 causes seen once in 120 notes) and for the third (53 in 240).
- **Reading.** For each note, the source at the commit of `source.json`, then the case files as they are now, then the
  `.daodan` file and the App's answer. No code of a project is run. The case is evidence of what is lost, never of what
  is true.
- **Second reading.** 40 notes of the first draw and 20 of each of the others, drawn with the same seed, are read again by
  someone who has not seen the first answer.
- **Causes.** The notes of the first draw were grouped by what they ask to tell apart. The readers of the second and
  third got the list so far ([`causes.json`](causes.json)) and gave each note one of its causes, or a new one.

| Field | Values |
| --- | --- |
| `proven` | `yes`: the source shows what the note says. `no`: it does not. `unprovable`: the source cannot tell |
| `lost_at` | The first place that loses it: `json` (the case file), `file` (the `.daodan`), `api`, `screen`, `nowhere` |
| `misleads` | `true` when a reader of the App or of the case gets a false answer, not just a shorter one |
| `harm` | `access`, `secret`, `production` when the false or missing answer is about one of these, else `no` |
| `outcome` | See the next table |

| Outcome | When | What follows |
| --- | --- | --- |
| `reference` | A field for it exists and the case leaves it out or has it wrong | Correct the case |
| `vocabulary` | Only prose tells it, or a value that also means something else | A candidate for a new value or field |
| `checker` | The format can hold it, and a check in `tests/references/` refuses it or fails to notice an error | Correct the check |
| `pipeline` | The case file has it as data and the `.daodan`, the App's answer or the screen does not | Correct the first place that loses it |
| `excluded` | It is left out on purpose, by a written rule | Nothing, or say the rule where it is missing |
| `unprovable` | It depends on where the project runs, or the proof is outside the repository | A gap with its reason |
| `tool` | It is about a script of the finished review, which is no longer in the repository | Nothing |
| `none` | The note is wrong, or the case already tells it as well as a reader needs | Nothing |

## Decision rule

Written before any note was read against its source.

1. **The classification can be trusted** when the two readings give the same `outcome` for at least 32 of the 40 notes.
   Below that the definitions are corrected and all 120 are read again.
2. **A cause may change the format** when it is `vocabulary`, proven and seen in at least two projects. One project is
   enough when `harm` is not `no`, and then only for a correction or a gap: a new value still needs two projects.
3. **The other notes are not read one by one** when the causes found once in the sample are at most 24 of the 120 notes
   (Good's estimate of the share of notes whose cause the sample has not seen, 20%). The known causes are then corrected
   and looked for in every case. Above 24, another 120 are drawn.

Added after the first draw and before the second:

4. The list of causes is checked by the second draw. The first predicts that 33 of 120 notes, about 28%, have a cause it
   has not seen. Rule 3 is then read on the 240 notes: at most 48 causes seen once.
5. Notes with the same cause get the same outcome, the one most of them have. Where the readers of the first draw
   disagreed: a required field that forces a false line is `vocabulary`, and a note told by data in another field is `none`.

Added after the second draw, which gave 30 notes with a new cause where 33 were predicted, and before the third:

6. The third draw is the last. Rule 3 is read on the 360 notes: at most 72 causes seen once. If there are more, the
   owner decides between reading the other notes and stopping, with the time and the count of what is likely missing.
