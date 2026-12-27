# What the four model calls of step 4 are worth

## Status

Rule written, 27 December 2026. Nothing counted yet.

## Question

If the model were switched off at step 4, which concrete results would be lost? For each of its four calls (`daodan.ui`,
`runnable`, `stack_review`, `hosts`) the outcome is keep, redesign or remove. The benchmark recommends, the owner decides.

**Example.** The shop has a web storefront and an API. The tools already know that the storefront is a React app, so a
model that says «web» adds nothing. If the tools know nothing of the admin panel and the model names it, switching the
model off loses the admin panel. If the model calls the API an interface, switching it off removes an error.

## Component

- `daodan/core/ui_context.py` and `daodan/core/dynamic/app.py` (`surfaces`): the interfaces of each folder.
- `daodan/core/delegated_tasks/runnable.py`: the kind of each module, and `units`, the modules the planner is asked about.
- `daodan/core/delegated_tasks/stack_review.py` (`build`): the technologies of each module.
- `daodan/core/delegated_tasks/hosts.py` (`given`): the context of the service addresses.

Step 7's command planner is another call. It is out of this question, except for the modules `runnable` takes from it.

## Method

Two arms on the same snapshot. **Off** is what steps 1 to 4 record with no model, the arm of
[step4-baseline](../step4-baseline/README.md). **On** is the same record with the answer applied as the product applies it.
The truth is `examples/<case>/graph.json`, written from the sources and never from Daodan's output.

Steps 1 to 4 run with no container (`fast_scan`), so no code of a project runs. The models of the build tools are missing in
both arms alike.

1. **Readers.** For each answer, who reads it: a later step, the map, the App, the MCP server.
2. **Ceiling, no model.** For `stack_review` and `hosts`, on every case of `examples/`: how many facts the tools miss, and
   how many a perfect answer to the questions actually sent could add. No call is made where a perfect answer adds nothing.
3. **Answers.** For `daodan.ui` and `runnable`, 40 projects drawn by the SHA-256 of their name among those on which neither
   instruction was tuned or read before (`SEEN`), three repetitions, the Janura model through Mukade 0.1.22.
4. **Earlier measures**, not repeated: [stack-review](../stack-review/README.md) (18 runs),
   [run-review](../run-review/README.md) (type of an interface) and
   [runnable-taxonomy](../box-context/runnable-taxonomy.md) (13 projects, two other models).

A fact of the reference is, for each task:

| Task | Fact | Off | On |
| --- | --- | --- | --- |
| `daodan.ui` | A folder and a surface of an interface | The surfaces of the folder's technologies and declared starts | The model's surfaces in the folders it names, the tools' elsewhere |
| `runnable`, kind | The kind of a module | None: no tool gives one | The model's |
| `runnable`, selection | Whether a module starts | Every module stays in the plan | The modules said not to start leave it |
| `stack_review` | A registry technology of a module | The assigned technologies | The same and the omissions a sent question names |
| `hosts` | A registry service the project calls | The technologies and mentions of the project | The same and the hints of the sites |

A module of the reference with no pair in Daodan's modules is left out: finding modules belongs to the readers.

```sh
python benchmarks/step4-value/value.py capture <folder outside the repository>
DAODAN_MUKADE=<mukade> python benchmarks/step4-value/value.py ask <that folder> benchmarks/step4-value/results/2026-12-27.jsonl
python benchmarks/step4-value/value.py score benchmarks/step4-value/results/2026-12-27.jsonl
python benchmarks/step4-value/value.py ceiling
```

## Decision rule

Written before the counts. Already known then: the results of the three earlier benchmarks above, the 14 visits of 15 in which
`runnable` had excluded Healthchecks, and the record of Linkding, read to check the script. The results of `step4-baseline`
had not been read.

The gates apply in this order, to each task. The first that decides gives the outcome.

1. **No reader, remove.** No later step, and neither the map nor the App, reads the answer.
2. **No reach.** The questions sent could add less than 10% of the missing facts, or do so in fewer than two projects.
   *Redesign* if the crossing of declared packages with the index (below) brings the evidence and still leaves a judgement
   to the model. *Remove* otherwise.
3. **Not measured.** Under 95% of the calls of a task are readable: no outcome from this measure.
4. **Keep** if, in at least two repetitions of three, all of these hold:
   - it recovers facts in at least a quarter of the projects that have some;
   - at least 80% of what it states on a fact of the reference is right;
   - it loses at most one fact of the tools for every ten it recovers.
5. **Redesign** if it recovers facts in at least two projects without meeting gate 4. **Remove** otherwise.

Three additions:

- **`runnable` has two uses, judged apart.** The kind follows the gates. The selection stays only if it keeps at least 90% of
  the modules that start, the threshold of `runnable-taxonomy`, and more of them than a signal without a model (the module
  has a declared start or an entry) at no lower share of modules removed.
- **Overlap.** If the kind and surfaces of `runnable` already give at least 90% of the interfaces `daodan.ui` recovers, the
  outcome of `daodan.ui` is redesign: one call can answer both.
- **The scope `stack_review` gives** (application, build, test) is its second use. It counts only if, on the labels of
  `stack-review`, it is right at least 80% of the time and at least 10 points above always answering the commonest scope.

**The crossing without inference.** Base A plus the declared packages of a module that the index sees called from its code, on the
labels and the score of `stack-review`. It is worth building if it corrects more errors than A in at least two projects,
falls below A in none and adds nothing false on a control. A project with a partial or missing index is not measurable, and
never a zero.

## Limits

- One model on one day. The references are not a random sample of software.
- With no container the off arm is weaker than the product's where a build tool declares modules or starts. Both arms share
  the gap, but a fact the container would give counts here as recovered by the model.
- A technology or a service of the reference with no registry id is not a fact here.
- The descriptions `runnable` writes have no reference. They are counted, not judged.
