# The review after a run

## Status

Rule written on 27 December 2026, before any count of this page. No result yet.

## Question

The [proposed cumulative review](../../docs/specs/proposed/ia-revisione-cumulativa.md) keeps the four AI answers of step 4
and asks again, once, the questions that the run of step 7 touches. Does the run leave the model anything to correct
that the tools cannot settle alone from the same evidence?

**Example.** Cedar's admin panel was judged «does not start» at step 4. At step 7 its start answers on its port. The
start itself settles the question: no model is needed. A page that opens does not say whether it is the product or its
documentation: that question stays open, and a review could answer it.

## Component

Nothing of the product: the review does not exist yet. The questions are those of `delegated_tasks/runnable.py`,
`delegated_tasks/stack_review.py`, `delegated_tasks/hosts.py` and `daodan.ui`.

## Method

[measure.py](measure.py) reads records already in this repository and calls no model, runs no project and uses no
network. The records are the starts observed in Kiri from 17 to 24 December 2026 (the pilot of five projects, the web
starts, the Python windows) and the labels of `examples/`, `stack-review` and `box-context`.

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
