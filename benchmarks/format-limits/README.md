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
- **Rerun.** `python benchmarks/format-limits/limits.py sample`, `tally`, and `check` and `wide` with `--checkouts DIR`, where
  `DIR/<case>` is a clone of the project at the commit of `examples/<case>/source.json`. The readings themselves are not a
  script: they are the committed answers.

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

## Result

Measured on 2026-12-23. The notes are in [`sample.jsonl`](sample.jsonl), the answers with their cited lines in
[`classified.jsonl`](classified.jsonl). `limits.py tally` prints the figures of this section and `limits.py check`
finds every quoted text on its cited line, in the 146 projects at their pinned commits.

| Draw | Same `outcome` in the second reading | Notes with a cause not seen before | Causes seen once so far |
| --- | --- | --- | --- |
| 1 | 37 of 40 | all | 33 of 120 notes |
| 2 | 19 of 20 | 30, predicted 33 | 53 of 240 |
| 3 | 19 of 20 | 39, predicted 26 | 71 of 360 |

- **The classification can be trusted** (rule 1: 37 of 40, at least 32 asked).
- **Whether the list of causes is complete is not settled** (rule 6). 71 causes seen once are within the 72 allowed, but
  only because five pairs of new causes in the third draw were joined after the readings, by the agent that ran the
  measure. Kept apart they would be 81. The third draw also gave more new causes than predicted. So the owner decides
  about the other notes.
- **The frequent causes came early.** Of the 15 below, 11 were in the first draw and two more in each of the others. The 39
  new notes of the third draw are mostly `none` (19).

By the outcome of their cause (rule 5; a tie takes the outcome that asks for less), 156 of the 360 notes ask for nothing:
75 `none`, 42 `excluded`, 39 `tool`. The others are 132 `vocabulary`, 55 `reference`, 16 `checker` and 1 `unprovable`. 78 notes
mislead a reader, 82 are about an access, a secret or production.

These causes may change the format (rule 2, at least two projects). They hold 106 of the 360 notes.

| Cause | Notes | Projects | Misleading | What cannot be told |
| --- | --- | --- | --- | --- |
| `variable-not-read-here` | 23 | 18 | 14 | A variable the project sets or documents and does not read: `read_in` is required |
| `command-kind` | 15 | 13 | 2 | A command that checks, formats, maintains, opens a console or stops |
| `secret-without-key` | 14 | 13 | 1 | A secret with no key to its left on the line |
| `set-in-where` | 13 | 11 | 6 | A variable set by program code, tests or a package manifest |
| `variable-given-by` | 8 | 8 | 6 | Whether a value comes from the build tool, from make or from the process |
| `root-per-target` | 6 | 3 | 6 | A command that runs once in the folder of each target |
| `command-cannot-work` | 5 | 4 | 1 | A declared command that cannot succeed at this commit |
| `whole-system-flag` | 5 | 5 | 4 | A command of a supporting service, which must say `whole_system` |
| `used-for-checks` | 3 | 3 | 2 | A variable used for a repository check |
| `variable-name-pattern` | 3 | 2 | 1 | A variable whose name is computed |
| `two-kind-command` | 3 | 3 | 0 | A command that does two things, for example builds and publishes |
| `argv-placeholder` | 2 | 2 | 0 | The word of `argv` a person must replace |
| `login-key-pair` | 2 | 2 | 2 | A login with a key pair |
| `login-system-user` | 2 | 2 | 0 | A local peer admitted by its system user |
| `test-command-mixed` | 2 | 2 | 0 | A test command that runs two suites |

Four more are in one project and touch a secret, an access or production, so they can only get a correction or a gap:
`image-edge`, `label-password-hash`, `login-kerberos`, `login-database-user`. Three causes are about the checks:
`leak-check-refusal` (7 notes, 6 projects), `external-name-check` (4 and 4) and `needed-for-check` (2 and 2). Apart from the
format, 52 notes on 42 projects ask to correct the case: `tally` lists the projects.

`limits.py wide` counts some of these causes on all 238 cases:

| What | Entries | Cases |
| --- | --- | --- |
| Variables whose `read_in` cites only lines that set them | 2,126 | 195 |
| Of the 11,103 variables of the 146 projects, those whose cited line does not read them (estimate) | 931 | 99 |
| Gaps for a command of another kind | 596 | 233 |
| Whole-system commands with no unit | 1,634 | 172 |
| Commands with a word to replace in `argv` | 611 | 126 |
| Variables with no `used_for` | 266 | 67 |

The first row is not an error count: a line such as `A=${A:-1}` sets and reads. The second row is the estimate of it.

**Since then.** On 24 December 2026 `read_in` could become null and `set_in.where` got `config`, `code` and `test`. 1,696 variables
whose cited line seemed only to set them were read again in the source, and 272 left out for want of a place were listed.
`wide` now gives, on 238 cases and 14,746 variables, 753 whose `read_in` cites only lines that set them. In 22 of these the
cited line does not name the variable in a form that the estimate knows, and each does take its value or hand it on (an
`ARG` line, a pass-through of Compose, the token of a workflow).

On the same day the kinds `checks` and `maintains` were added, and the gaps for a command of another kind were read again in the
source. 478 of the 596 are closed and 118 stay, in 89 cases: what they name is no command, or the project writes none for it. The
corpus went from 15,097 to 18,730 commands (1,823 `checks`, 1,843 `maintains`), and one variable has no `used_for`. With more
commands the other rows grew too: 2,299 whole-system commands with no unit and 812 with a word to replace.

Agents that had not written them read 4,110 new or changed commands against the source. 244 were wrong, 67 of these seriously (a
reader would be misled about what the command does or destroys), and were corrected. The corrections were not read a third time.

**Cost.** 440 readings took 5.96 million tokens (13,500 each) and 18 minutes, with seven or eight readers at once. The other
690 notes, read once, would take about 9.3 million tokens and half an hour. By the shares above they hold about 100 more
corrections of cases, and causes that are mostly rare.

## Limits

- The readers are agents of one model. The second reading measures that they agree, not that they are right: the
  definitions, or a habit of the model, can mislead both.
- The third draw agrees less on `harm` (15 of 20) and `misleads` (16 of 20). Whether publishing a package counts as
  `production` was left to the reader.
- The readers of the second and third draw could name a new cause freely, and how fine a cause is changes how many are
  seen once. The first draw's causes were grouped by one agent's judgement.
- The notes exist for 171 of the 238 projects, and say what a reviewer noticed. A need nobody wrote down is not here.
- The estimate of the second row looks for the name after `$`, `%`, `env`, `var`, `secrets` and similar. It misses a
  value read in another form, and a program that reads the variable elsewhere is not looked for.
- `wide` reads the other rows from the case files alone. A placeholder is any `argv` word with `<…>` or `{{`, so a template
  a tool fills in by itself is counted too.
