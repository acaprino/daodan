# Stack review

**Historical comparison, 18 December 2026.** Neither variant passed. Of 132 labelled errors,
only one reached the model and the available evidence could not support a correction.
See [which errors reached the model](#which-errors-reach-the-model).

For the [28 December results](../step4-value/README.md#janura-bd-results), see the indexed comparison.
Here B and C differed in instructions. B and D in the later study also differed in evidence and batching.

## Question

Does a model, asked the review's questions about each module's technologies with the evidence Daodan already holds,
correct errors of Step 4's assignments (an omission, a wrong assignment) without adding or challenging what is right?
And do the three guidance texts add to that?

## Component

- `daodan/core/delegated_tasks/stack_review.py`: the questions (`build`), the call (`asked`), the checks (`check`) and
  `GUIDANCE`.
- The records it reads: `technologies.json`, `premap.json` and `modules.json` of `find_modules`.

## Method

Corpus: `actual`, `healthchecks`, `paperless-ngx`, `normcap`, `atuin` and `alacritty` at the commits of their
`examples/<case>/source.json` (`corpus.py`).

1. **Labels** (`cases.json`): for one module (its root in `examples/<case>/graph.json`), one technology or component
   (`ids`: the registry id where there is one, and `ecosystem:name`), whether the module uses it, the scope
   (`application`, `build`, `test`, `example`, `mixed`) and the `path:line` sites that show it. Written by reading the
   pinned sources only, never Daodan's output, and checked again line by line by a second reader that tried to refute
   each one; a label it refuted was corrected from the source or dropped. They include declarations whose scope is not
   obvious, services a module's manifest does not declare, cross-module confusions, and controls for a correct presence
   and a correct absence. A label is not exhaustive: what has none is unscored. Each case's `limits` says how its source
   was fetched and what was left out.

   | Case | Labels | Absent | Components | Corrected | Dropped |
   | --- | ---: | ---: | ---: | ---: | ---: |
   | actual | 60 | 10 | 19 | 1 | 0 |
   | healthchecks | 46 | 9 | 19 | 0 | 0 |
   | paperless-ngx | 59 | 12 | 18 | 2 | 0 |
   | normcap | 38 | 12 | 20 | 4 | 5 |
   | atuin | 58 | 10 | 28 | 1 | 1 |
   | alacritty | 48 | 11 | 34 | 2 | 7 |

   *Components* are labels with only `ecosystem:name` ids (no registry entry). Of the 13 dropped, 12 named a system tool or service
   with neither a registry entry nor a package (tesseract, xclip, wl-clipboard, dylibbundler, flatpak, builds.sr.ht,
   scdoc, terminfo twice, make, snapcraft, nix), and one gave cargo-deny a test scope its CI step does not show.
2. **Frozen inputs.** `discover.py` read each pinned project up to `find_modules` in Kiri.
   `inputs/<case>.json` records the modules, assignments, gaps, source states, container
   engine, network approvals, questions sent and unbounded questions (`open`).
   Build models matter. Without its workspace model, `actual` appeared as one virtual module.
   Network approvals applied once per analysis.
3. **Arms.** A used the records alone. B added the task contract. C added three guidance
   texts to B. The [original B/C runner](ask.py)
   used the same frozen questions and evidence for three paired repetitions.
   The pilot (`b0399769`) allowed one call per module, up to four per snapshot. The runner set a
   300-second timeout for the remote engine. Both arms reserved space for the longer instructions
   within 12,000 characters per call. Each call logged its index,
   tokens, cost, duration and outcome without the message body.

   The first routing trial could not establish that both instructions reached the model
   in seven of nine calls. This excluded three logs.
   Both arms were repeated at most twice for an authentication or credit failure,
   interrupted worker or unproven instructions. Malformed and cut answers remained in
   the score. This retry rule was set after the first failures, before the remaining runs.
   The [archive at `c3f116eca`](https://github.com/acaprino/daodan/tree/c3f116eca/benchmarks/stack-review/results)
   retains those three routing logs (`unpinned/`) and 13 superseded attempts (`retried/`).
   The 18 logs in [results/](results/) reproduce the score offline. The indexed comparison
   uses the same call guard and has its own Janura test in [compare_index.py](compare_index.py).
4. **Score** (`score.py`, offline): `python benchmarks/stack-review/score.py benchmarks/stack-review/results/*.log`.
   Against the labels, A's assignments give each label an error (an omission, a wrong assignment) or a control. An
   assignment is a technology among the module's technologies, as the review reads one: a declared package with no
   registry entry is not, the review asks it as an omission and a `suggest` flags the catalogue gap. Those errors are
   also counted apart (`component_errors`, `components_corrected`). Identities are compared as Daodan spells them
   (`daodan/core/ecosystems.py`: `cargo:` is `crates:`, a PyPI name is normalised), and a package that the frozen
   records map to one registry id anywhere in the case is that id too, as the review asks it, when the label says it is
   present (a package's absence does not say no other brings its technology). A proposal answers the one label it names
   most closely (its own identity, then what it is, then what a present label's package is; the first label among
   equals), whatever the labels' order. A `suggest` on an omission recovers it, a `challenge` on a wrong assignment
   corrects it, each label once per module and run, as A's errors are counted; recall counts what is corrected, not
   how many proposals said so. A `suggest` on a label of absence is a false addition, a `challenge` on a
   label of presence a false challenge.
   Reported per project and arm: errors corrected per run and their median, false moves on controls, precision and
   recall of suggestions and of challenges, scope accuracy, labelled errors the review asked about (`asked_errors`) and
   would ask with no budget (`askable_errors`), each with a question whose decisions can correct it (an omission
   question only suggests); the rest are blind spots, errors no question reaches, unscored labels
   and proposals, failed runs and failed calls, tokens, cost and time. Each case also says what its input counts show:
   `guidance_unread`, C calls not above the B call of their repetition, and `input_unproven`, counted calls whose
   differences from the same call's counts in the other arm are not all the guidance's 163 tokens (`GUIDANCE_TOKENS`
   in `corpus.py`, for `PROFILE`'s model), alone or with a shift: a route may add text of its own, the same number of
   tokens wherever it adds it, and the shifts are the differences between counts of one call. A difference that is a
   shift alone, nothing, or could be either, proves nothing. Either above zero, no arm is measured. `input_varies`, calls of an arm whose count changes between
   repetitions of the same call (another provider), is only reported. Changed on 2026-12-18 after `actual-r1` and
   `actual-r2` on `qwen/qwen4-35b-a3b`, whose `score.py` output had been read: `input_varies` stopped on a B call that
   counted 161 tokens more in one repetition, and let through a call routed the same way in every repetition, such as
   a B call whose system message is dropped while C's is read. Changed again on 2026-12-19, after the 18 logs of
   2026-12-18 had been scored: an exact 163 left 11 calls unproven, every one of them 161 tokens (the one shift seen)
   above or below a pair that is 163 apart, so no arm was measured though no count showed a system message unread. An arm is scored only with its three repetitions in
   every case, and a repetition logged twice (two logs of one case) is refused: pass one log per case.
   `pytest benchmarks/stack-review/score.py benchmarks/stack-review/ask.py benchmarks/stack-review/discover.py
   benchmarks/stack-review/received.py` runs their offline checks.

## Decision rule

The rule was set before the first run. An arm **advances** only if its median number of errors corrected per
repository beats A in at least two repositories, never falls below A elsewhere, and no repetition makes a false
addition or a false challenge on a control. A gets credit for an error a gap of its own record names (a gap with the
candidate's id). C keeps the guidance only if it also beats B by the same rule; then each source is removed in turn and
kept only if removing it reduces the gain. Fewer than two repositories with a labelled error is insufficient evidence.
No result here says anything about builds, tests or starts.

The December 18 study used the default of that revision. The current review is available
through [`daodan delegate stack_review`](../../daodan/core/delegated_tasks/README.md#the-stack_review-task).

### D21.2 · Before spending on another comparison

**Example.** A shop has two misassigned libraries. The question about the first cites a single file where the
checker requires two sites. The second never reaches the model. Even a perfect review cannot correct either.

For a repeat of this six-project protocol, first apply `received.py` to the new inputs alone.
`possible_wins` lists projects where the number of labelled errors that can change exceeds A's existing credit.
With fewer than two such projects, stop before inference and report the input limitation. Reaching two only
makes a comparison possible. Keep the 18 December inputs paired with their original logs. The offline
checks replay all 18 logs, including the false challenge on NormCap. The score reports
false challenges and false additions separately as well as their combined veto. This changes no product default.

## Result

On 18 December 2026 each arm ran three times per case with `qwen/qwen4-35b-a3b` through OpenRouter
(`openrouter-qwen4-35b`, Mukade 0.1.8). `actual` r1–r3, `normcap-r1` and two attempts of `healthchecks-r1`
ran on Modal's live worker. The rest ran in a cloud session with the same Mukade, key and environment.
Every count shows both system messages read
(`guidance_unread` and `input_unproven` 0 in every case).

**Neither arm advances.** B: rejected, a false challenge on a control (`normcap`). C: rejected, it beats A in no
repository. Neither corrects a labelled error in any run (median 0 everywhere), and only one labelled error, in
`paperless-ngx`, is reached by a question at all (`askable_errors`, `asked_errors`): the review asks about what Step 4
assigned, while the labelled errors are omissions no question names.

| Case | Errors | Asked | B corrected | C corrected | B false on controls | C false on controls | Failed calls B / C |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| actual | 2 | 0 | 0 0 0 | 0 0 0 | 0 | 0 | 1 / 2 |
| healthchecks | 31 | 0 | 0 0 0 | 0 0 0 | 0 | 0 | 1 / 1 |
| paperless-ngx | 23 | 1 | 0 0 0 | 0 0 0 | 0 | 0 | 2 / 3 |
| normcap | 18 | 0 | 0 0 0 | 0 0 0 | 1 | 0 | 1 / 1 |
| atuin | 29 | 0 | 0 0 0 | 0 0 0 | 0 | 0 | 0 / 0 |
| alacritty | 29 | 0 | 0 0 0 | 0 0 0 | 0 | 0 | 0 / 0 |

A failed call is a malformed answer (`answer`), kept in its log; one run per arm in `normcap` failed whole. The step
the decision rule names next, Step 4 integration, is not considered.

## Which errors reach the model

**Question.** For each of the 132 labelled errors of the [result](#result): did the model receive the case, and if not,
why?

**Rule.** Written on 2026-12-21 and committed before the classification was run. The published score was known: 132
errors, one asked. Everything is read from the frozen files (`inputs/`, `cases.json`), with no model and no new
analysis. One row is one label in one module of the frozen record, as `score.baseline` counts it.

An error is **received** when a question that was sent (`given`) answers its label with a decision that can correct it:
the same test as `asked_errors`. Otherwise it has one reason, the first that holds in the order the review works, from
the module to its evidence to the question:

1. `module_missing`: the model read nothing about the module, because no call was sent for it.
2. `context_not_enough`: a call was sent for the module, and the record holds the technology there, but with too little
   to ask or to send. Either the question exists with no budget (`open`) and did not fit (`over_budget`), or the record
   names the technology and no question exists (`one_place`). `stack_review._questions` asks about a declared package
   only when its sites are in two files, and about an assignment only when it rests on more than a file name. So a
   declared package with no question has its evidence in one file, and an assignment with none rests on a file name.
3. `question_not_generated`: a call was sent for the module and the record does not name the technology there: it is
   neither assigned nor a declared package (`not_in_record`). The same reason covers a question that names the
   technology but answers another label more closely, or cannot correct this error (`unfit`).

`module_missing` can hide a second obstacle, since a call for the module would not add the question. So each row keeps
both: the state of the module (`sent`; `over_budget`, it has questions and none was sent; `no_question`) and the state of
the technology, the first that holds of `sent`, `over_budget`, `unfit`, `one_place` and `not_in_record`. Names are
compared as the score compares them (`score._level`).

The controls are listed apart and never enter the counts of the errors: a correct presence (the module uses the
technology and Step 4 assigns it) and a correct absence (neither). For a control, received means that a sent question
answers its label, whatever its decisions. The labels whose module is not in the frozen record are a third list: Step 4
gave them no assignment to compare, so they are neither errors nor controls and are not among the 132.

**Method.** `received.py`, offline. It writes [`received.json`](received.json), one row per error (`errors`), control
(`controls`) and label without a module (`no_module`), and prints the counts below. A label's `label` is its position in
its case's list in `cases.json`. Its test classifies again and compares the file.

```sh
python benchmarks/stack-review/received.py
```

One field was added after the first counts, and changes no reason: `can_change`, whether the review's own checks
(`stack_review._drop`) would keep an answer that changes the assignment and cites every site of its question.

**Result, 2026-12-21.** The model received 1 error of 132.

| Case | Errors | Received | Module missing | Context not enough | Question not generated |
| --- | ---: | ---: | ---: | ---: | ---: |
| actual | 2 | 0 | 0 | 1 | 1 |
| healthchecks | 31 | 0 | 0 | 14 | 17 |
| paperless-ngx | 23 | 1 | 0 | 18 | 4 |
| normcap | 18 | 0 | 0 | 15 | 3 |
| atuin | 29 | 0 | 17 | 12 | 0 |
| alacritty | 29 | 0 | 0 | 20 | 9 |
| all | 132 | 1 | 17 | 80 | 34 |

Whatever the module, 89 technologies are in one place, 42 are not in the record and one was sent.

- **The budget is not the cause.** No error has a question that the budget left out. Of the 17 errors whose module is
  missing, 9 are in one place and 8 are not in the record: more calls would add none of them. 16 are in modules the four
  calls left out, one is in a module with no question.
- **Context not enough is one structural case.** Of the 89 technologies in one place, one is an assignment that rests on
  a file name (`mkdocs` in `normcap`). The other 88 are declared packages, and the record gives none of them a registry
  id. The scanner's signs carry registry ids, so an import never becomes a site of such a package: it has only its
  declarations (`stack_review._module_sites`), and a question needs two files. 82 of the 88 labels cite a second file of
  the pinned source. The project shows it, the record does not.
- **Question not generated.** The labels of the 42 technologies not in the record were read from configuration (13),
  source (12), CI (10) and declarations (7). Of the declarations, three name a sibling crate, two are features of
  `sqlx`, one is a Gradle project and one a Python package, none in the record of that module.
- **The one error received could not be corrected.** `playwright` in `paperless-ngx` is a wrong assignment, asked with
  one site. A `challenge` must cite two, so the checks would drop it. In its six runs (`results/`) the model answered
  `support` twice and `unclear` once, and three times the call failed (`answer`).

So no answer of any model could have corrected a labelled error with these inputs. The decision above stands for the
review as built, but its zero corrections measure the questions, not how well a model answers them.

The controls, apart:

| Control | All | Received | Can change |
| --- | ---: | ---: | ---: |
| Correct presence | 65 | 40 | 14 |
| Correct absence | 52 | 0 | 0 |

No question names a correct absence, so the zero false additions of B and C test nothing. A false challenge that the
checks would keep was possible on 14 of the 65 correct presences.

60 labels have no module in the frozen record and are outside every count above: 55 of the 60 of `actual`, on 15 roots
under `packages/`, and 5 of `atuin`, on `vendor/axoasset`. 50 say the technology is present, 10 absent. The record of
`actual` has four modules (the root, a compose service and two of the Android project), and its frozen file gives no
cause for the missing ones.

**Limits.**

- The frozen record keeps the assignments and the declared packages of a module, not the scanner's signs or the services.
  `not_in_record` cannot tell no trace at all from a weak one. That a declared package is in one file is deduced from the
  rule of `_questions`, which has not changed since the freeze.
- A technology is looked up by its id or its package name, so one declared only through its CI action counts as not in
  the record. A reading of the 42 found two: `uv` in `normcap` (`astral-sh/setup-uv`) and `mariadb` in `healthchecks`
  (`ankane/setup-mariadb`). Their packages are in the record, each in one file: by the rule they are in one place, which
  gives 82 context not enough and 32 question not generated. The counts above are the script's.
- A label's second file can be a lockfile, a document or another module's file. It does not prove that a question would
  have passed the checks.
- The order of the reasons decides 17 rows. Both states are in the file, so another order can be counted from it.
- The inputs are those of 2026-12-18 (`b0399769`). Nothing was analysed again, so a later Daodan may record more.

## Limits

- The labels are a sample of each project, not its whole stack: a technology no label names is not scored, and the
  counts above say how many labels and proposals are unscored.
- Step 4 rests every compose service of one image on the first image line of the file, so in a module per service the
  review asks the later services' image as a `conflict`.
- A system tool with no registry entry and no package (a binary installed by apt or Homebrew, a build tool such as
  make) has no identity a detector could emit, so it has no label: neither arm can be scored on it.
- The labels were written and checked by two model readers working from the pinned sources, each told to verify every
  `path:line`; the sites, modules and ids were then checked again mechanically. A wrong label left after that moves A
  and the arms alike.
- A label's module is a root of the reference graph; a label whose root is no physical module of Daodan's record is
  unscored.
- A source that did not run on the VM worker is in `sources`, and its facts are missing from every arm alike.
