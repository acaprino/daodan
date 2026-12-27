# The review after a run

## Status

Stages 1 and 2 measured on 27 December 2026. Stage 1 left one question of the four tasks, the type of an interface. On it
stage 2 is suspended by its own rule, with 37 readable answers where 38 were needed, and even the worst reading of the
other two cannot reach the two projects a prototype asks for. No prototype is built. Each rule was committed before its
measure (`fc6db4f1`, `d90e0e71`).

## Question

When this was measured, the [proposal of one forward analysis](../../docs/specs/proposed/ia-revisione-cumulativa.md) kept
the four AI answers of step 4 and asked again, once, the questions that the run of step 7 touches. Does the run leave
the model anything to correct that the tools cannot settle alone from the same evidence? On the result below the
proposal [dropped the review](../../docs/specs/proposed/ia-revisione-cumulativa.md#12-perché-non-riesaminare-dopo-lesecuzione).

**Example.** Cedar's admin panel was judged «does not start» at step 4. At step 7 its start answers on its port. The
start itself settles the question: no model is needed. A page that opens does not say whether it is the product or its
documentation: that question stays open, and a review could answer it.

## Component

Nothing of the product: the review does not exist yet. The questions are those of `delegated_tasks/runnable.py`,
`delegated_tasks/stack_review.py`, `delegated_tasks/hosts.py` and `daodan.ui`.

## Method

[measure.py](measure.py) reads records already in this repository and calls no model, runs no project and uses no
network. The records are the starts observed in Kiri in December 2026 that the repository keeps (the pilot of five
projects, the web starts, the Python windows), the labels of `examples/` and `stack-review`, and [visits.json](visits.json):
111 visits of 17 and 18 December with the modules `runnable` had kept, taken from the artifacts of their GitHub runs.

```sh
python benchmarks/run-review/measure.py          # writes counts.json
pytest --noconftest benchmarks/run-review/measure.py
```

A question is a project, a folder and a task. For each one the script says, from the records alone:

| State | Meaning |
| --- | --- |
| untouched | No run says anything about it |
| settled | The run answers it by itself, with a fact a tool can write |
| open | The run brought content about it (a page, a window, controls) and the answer still needs a judgement |
| failed | The start did not come up: the run brings an error, no content |

What settles a question, by task:

- `runnable`: the start is `ready`. A failed start settles nothing: the kind of a module does not change because its
  start lacks a key or a service.
- UI, presence and surface: a window opened, or a port whose pages or controls were read.
- UI, type (`app`, `docs`, `workbench`): never. What was read is the content a review could judge.
- `stack_review`: the run called the package from the module's code. An error corrected this way counts as settled.
- `hosts`: a contact whose record names the file it came from.

A question counts as settled only if every run that brought content settles it, and as open if one run leaves it so. The
count is generous to the review on purpose.

## Decision rule

Written before the counts. What was already known then: the figures of the four reports of 27 December (among them,
Healthchecks started in 14 of the 15 visits where the model had excluded it) and the case of Linkding, whose observed
pages were its documentation. A few records had been opened to learn their fields.

**Stage 1, no model.** A task goes on to stage 2 only if, in at least two distinct projects, it has at least one open
question and the answer is shown to a person or read by a later step. Otherwise the review is not built for that task.
A question the run settles is a rule for a tool, to be weighed on its own.

**Stage 2, the answers of step 4, with the model.** Only the open questions of stage 1, asked as Daodan asks them today,
three repetitions. The review is worth a prototype for a task only if the answer of step 4 is wrong, on the same
question, in two repetitions of three, in at least two distinct projects. It is suspended, and says nothing, under 95% of
readable answers.

**Stage 3, the prototype.** The same questions with the content of the run, without the earlier answer, three
repetitions. The review is adopted for a task only if, in two repetitions of three, it corrects at least one answer in
at least two distinct projects, and in no repetition turns a right answer into a wrong one.

The two projects and the two repetitions of three are those of [stack-review](../stack-review/README.md) and
[gui-python](../gui-python/README.md). The zero on right answers is the rule of `stack-review` on its controls.

### Stage 2, fixed before the calls

27 December 2026, on Daodan `25eca61d`. [ui_type.json](ui_type.json) has the 15 open questions of stage 1 in 13 projects,
each with the type expected and where it comes from: the references of `examples/`, or the declared start for the three
projects of `gui-python`. For `cart`, `mongo` and `mysql` of Robot Shop the right answer is no interface.

[ui_type.py](ui_type.py) builds the input with Daodan's steps 1 to 4 at the pin of each project, then sends it with the
code of step 4 (`ui_context._EngineUIModel`): one call per project, three repetitions, 39 calls, one at a time, to the
Janura model through Mukade 0.1.22 (`janura-bench`). It keeps every answer as it came.

- An answer is **wrong** on a question if an interface it names there has another type, or if it names one where there is
  none. The interface is found by its folder in Linkding and Robot Shop, by its surface in the other projects, which have
  one product.
- An answer that does not name the interface is **missing**, and does not count as wrong: presence is the question the
  run already settles. The score also says what would change if it counted.
- A cut or malformed answer is not readable. 95% of 39 is 38 readable answers. A failed call is asked once
  more. If a minimal request fails too, the model is down and the run stops without writing an answer.

The first attempt of 27 December measured nothing: 39 calls, 39 HTTP 500, because the gateway could not reach the server of
the model. No answer was read. The minimal request was added after it, and nothing else changed.

**Example.** For Linkding the model names the bookmarks app and, under `docs`, a site of type `docs`: right. If it called
the site `app`, wrong. If it named only the bookmarks app, missing.

The input is not exactly the product's: this ran with no Kiri, so the build tools' own models are missing and Alacritty,
Linkding and Robot Shop have fewer modules than Daodan would list. The manifests and README files that name the
interfaces are in the prompt all the same.

```sh
python benchmarks/run-review/ui_type.py freeze <folder outside the repository>
DAODAN_MUKADE=<mukade> python benchmarks/run-review/ui_type.py ask <that folder> benchmarks/run-review/results/2026-12-27.jsonl
python benchmarks/run-review/ui_type.py score benchmarks/run-review/results/2026-12-27.jsonl
```

## Result

### Stage 1

27 December 2026, on the records at `6f5750b9`. No model was called and no project was run. 210 starts of 18 projects,
in 32 folders ([counts.json](counts.json)).

| Question | Settled by the run | Open | Failed | Untouched | Projects with an open one | Stage 1 |
| --- | --- | --- | --- | --- | --- | --- |
| `runnable` | 17 | 0 | 15 | 0 | 0 | stops |
| UI, presence and surface | 15 | 0 | 16 | 1 | 0 | stops |
| UI, type | 0 | 15 | 16 | 1 | 13 | goes on |

| Task | What the records hold | Stage 1 |
| --- | --- | --- |
| `stack_review` | 101 labelled errors in four of the projects. Only NormCap keeps the calls of a run, and none reached a package of its errors | stops |
| `hosts` | One contact in all, `api.github.com` in Porcupine, with no file beside it | stops |

**`runnable`: the run corrects without a model.** In 16 of the visits Healthchecks came up, and in 14 of them step 4 had
excluded its module. Its own start says so. The other project whose starts came up in the visits, NormCap, had been kept
3 times of 3. Even if the question counted as open, the wrong answers are in one project, and stage 2 asks for two.

**A failed start is no evidence.** 12 of the 15 folders whose starts all failed belong to modules that the reference says
do start. A model that read the failure as «does not start» would be wrong on 12 of 15.

**A tool's rule needs its own care.** Two facts settle more than they should:

- A page alone is not an interface. In Robot Shop the browser read one page with no controls from `cart`, `mongo` and
  `mysql`, which are services. A window or a page with controls gives none of these three.
- A documentation site comes up too. The start of `docs` in Linkding is `ready`, and for the reference documentation is
  not a module that starts.

**Type of an interface.** The run shows content in 13 projects, and content does not say what the interface is for. The
answer is shown («Ruolo UI» in the map and in the App) and no later step reads it. The room is small: where there is a
reference, one of the observed interfaces is documentation (Linkding), three are the services of Robot Shop and the others
are the product. How often step 4 gets the type wrong has never been measured.

### Stage 2

27 December 2026, 14:50 to 15:00 UTC, the Janura model: 39 calls in 10 minutes, the longest 45 seconds
([every answer](results/2026-12-27.jsonl)).

| Answers on the type | Count |
| --- | --- |
| Questions asked, 15 for 3 repetitions | 45 |
| Right | 42 |
| Wrong | 1 |
| Missing | 0 |
| Not readable | 2 |

**The rule suspends it.** 37 of the 39 calls are readable, 94.9%, and the rule asks for 95%. The threshold stays as it was
written.

**More calls would not change the outcome.** This was worked out after reading the answers. Both unreadable answers are of
ConvertX. Counted as wrong they give one project wrong twice, and a prototype asks for two. No other project has more than
one wrong answer.

- **The wrong one.** CTk Theme Builder, one repetition of three: next to the editor, typed right, the model named the
  checking tool in `ctk_tb/utils` as a `workbench`. The score takes every desktop window there for the product.
- **Documentation.** For Linkding the model said `docs` for the documentation and `app` for the product, 3 times of 3. It
  named none of the three services of Robot Shop as an interface.
- **What made two answers unreadable was a defect of Daodan**, fixed after this measure. For ConvertX the model wrote the
  right type, `app`, and a command with the folder `/app`, the `WORKDIR` of the Dockerfile. Daodan refused an absolute
  folder while it built the command (`remote_model.parse_content`), so it dropped the whole interface and `ui.json` had
  none. An absolute program in the same command lost only the command, as the
  [contract](../../daodan/ui/README.md#contract) says.

**Example.** The model says «ConvertX, a web app, start it from `/app`». The start is unusable, the rest is right. In
these answers `ui.json` said that nothing was found. Now it keeps the app and drops the start.

## Next

Nothing on the review: with these records no task of step 4 earns a prototype. A new measure needs new evidence, such as runs
that keep calls or contacts with their file, or projects with several interfaces.

Two defects found on the way are fixed ([decision](../../docs/adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md)).
The one above, and one in step 7: on `6f5750b9` an answer that named `apps/shop` alone took `apps/admin` out of the
exploration, with no gap. A comparison that goes through step 7 needs a revision with the fix. Stage 2 reads the answers of
step 4: the first fix would make the two answers of ConvertX readable, and the outcome recorded here stays the one measured.

## Limits

- Stage 2 is one model on one day, on an input built with no Kiri. Only one of the 15 questions is about documentation, and
  none about a `workbench`.
- The projects are not a sample. Most have a single interface, the case where the type is easiest.
- `not_verified` was not in the rule. It counts as come up because the runner writes it for a start that came up and
  failed a later check.
- The records say how many controls a run read, not which. Stage 3 would need a run that keeps them.
- `stack_review` and `hosts` stop for lack of evidence in what a run records today, not because a review was tried. A run that
  kept calls or contacts with their file would reopen the count.
- A new record of a run in the folders read changes the counts, so the script is not part of Verify.
