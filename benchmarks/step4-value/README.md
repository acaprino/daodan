# What the four model calls of step 4 are worth

## Status

Measured on 27 December 2026 with no container, and again [on the records of the container](#in-the-container): there the kind of
`runnable` is right on 87 to 89% of the modules and stays as it is. The owner then set the direction: **the four calls stay**, and what is
measured is what to give the model and how to ask
([ADR](../../docs/adr/2026-12-28-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)). The outcomes below
are no longer keep or remove. They say which call gives too little as it asks today, and so where to try other facts and
another question first. `hosts` and `stack_review` are out of the analysis until their new request is measured.

## Question

Which facts does each request add to the tools' results, which correct answers does it
lose, and what evidence would improve it? Start with [interface and module results](#in-the-container),
then compare [technology roles](#does-the-source-of-a-use-show-the-role) and
[service addresses](../service-hosts/README.md#what-does-the-configuration-value-add).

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
python benchmarks/step4-value/value.py scopes
python benchmarks/step4-value/value.py crossing
```

`ask --repeat 2` asks one repetition, in a file of its own, so that more than one can run together.

### The kind of `runnable` in the container

The owner asked for this measure on 27 December 2026, before any redesign. Steps 1 to 4 run on the 40 projects of the sample
in Daodan's container, on GitHub Actions, with no model. Each case leaves its record and the masked inputs of the two asked
tasks in a log, kept for 14 days. The model is asked from outside, with the same code.

```bash
for k in $(seq -w 1 10); do gh workflow run windows-containers.yml --ref <branch> \
  -f "tests=benchmarks/step4-value/value.py -k \"container and v$k\""; done
gh run download <run-id> -n logs -D /elsewhere/logs/<run-id>
python benchmarks/step4-value/value.py collect /elsewhere/logs /elsewhere/work
python benchmarks/step4-value/value.py ask /elsewhere/work benchmarks/step4-value/results/<date>-container.jsonl
python benchmarks/step4-value/value.py score --container benchmarks/step4-value/results/<date>-container.jsonl
```

**Rule, written before the counts.** The kind stays as it is if it is right on at least 80% of all the paired modules, merged
rows included, in at least two repetitions of three. Under that it is redesigned, starting from the commonest confusion
on the rows of one module. The other three outcomes do not change with this measure. If one of their gates would now give
another outcome, the README says so and the owner decides.

## Decision rule

Written before the counts. Already known then: the results of the three earlier benchmarks above, the 14 visits of 15 in which
`runnable` had excluded Healthchecks, and the record of Linkding, read to check the script. The results of `step4-baseline`
had not been read.

These gates explain the original 27 December experiment. Its keep/remove labels describe
the requests tested then. The [current decision](#status) retains all four integrations.
The first applicable gate determined the label.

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

## Result

27 December 2026, records and answers of Daodan `74f2c864` (`runnable.units` as in `f40e1e343`). 254 projects for the ceiling. 40 projects, 240 calls to
the Janura model, all readable ([answers](results/2026-12-27.jsonl)).

| Task | What is lost with the model off | Gate | Original verdict without a container |
| --- | --- | --- | --- |
| `daodan.ui` | About 29 of the 40 interfaces of the sample, in 23 of 29 projects | 4, met in two repetitions of three | **Keep** |
| `runnable`, kind | The kind of 43 to 45 modules of 57: no tool gives one | 5: right 75%, 79% and 79%, under 80% | **Redesign** |
| `runnable`, selection | 28 to 30 of the 35 modules that do not start stay in the plan | Its own, met in two repetitions of three | **Keep** |
| `stack_review` | No technology of the reference | 2: it can add 0 of 638 | **Remove** as it is |
| `hosts` | Nothing the map or the App shows | 1: no reader | **Remove** |

### `daodan.ui`

| | Repetition 1 | 2 | 3 |
| --- | --- | --- | --- |
| Interfaces right, off and on, of 40 | 5, 33 | 5, 32 | 5, 33 |
| Recovered, lost | 29, 1 | 28, 1 | 29, 1 |
| Projects with one recovered, of 29 | 23 | 22 | 23 |
| Statements right, of those on a folder of the reference | 33 of 40 (82%) | 31 of 73 (42%) | 33 of 37 (89%) |

Repetition 2 fails on one project: 35 examples of `ratatui-lib` were called interfaces. The one lost, in every repetition, is
the web view of `clash-verge-rev`, which the model calls desktop and web. `runnable` gives 12 or 13 of the recovered
interfaces, under half, so one call does not answer both.

**Example.** The shop's admin panel is a terminal program. No technology of its folder shows a surface to the tools, and the
model names it. With the model off it is not in the map.

### `runnable`

**The kind.** A third of the wrong kinds are one confusion, a `workspace` called `app` (13 of 38 in the three repetitions).
A count made after the outcome gives the cause. With no container Daodan does not split 15 of the 57 modules: their row
holds other modules of the reference too, and the model is asked for one kind of all of them.

| Kinds right | Repetition 1 | 2 | 3 |
| --- | --- | --- | --- |
| Rows of one module, 42 | 36 (86%) | 38 (90%) | 37 (88%) |
| Rows that hold more modules, 15 | 7 | 7 | 8 |

On the rows of one module the kind is above the 80% of the rule. The split was chosen after seeing the errors, so it does
not change the outcome of the rule. It says what to measure before a redesign: the same question on the modules of a run
in the container.

**Example.** The shop's repository holds a storefront and an API, declared to the build tool in a way only the container
reads. Without it Daodan has one module for the whole repository and the model calls it an app. The reference has a
workspace and two modules, so the answer counts as wrong.

**The selection** keeps 19, 22 and 21 of the 22 modules that start and removes 28, 28 and 30 of the 35 that do not. The signal without a
model (a declared start or an entry) keeps 12 and removes 24. The modules lost are `glow`, `gum` and `typer`, programs called libraries or
tooling.

### In the container

27 December 2026, records of Daodan `18ad3dda` from ten runs on GitHub Actions (`52163285780` to `52163305336`), 240 calls to
the Janura model on the same day, all readable ([answers](results/2026-12-27-container.jsonl)). 226 modules are paired, 57
without the container.

| `runnable` | Repetition 1 | 2 | 3 |
| --- | --- | --- | --- |
| Kinds right, of 226 | 200 (88%) | 197 (87%) | 202 (89%) |
| Rows of one module, of 219 | 197 (90%) | 193 (88%) | 197 (90%) |
| The 57 modules both runs have: no container, container | 43, 48 | 45, 49 | 45, 51 |
| Modules that start and stay in the plan, of 51 | 49 | 49 | 49 |
| Modules that do not start and stay, of 175 | 6 | 7 | 4 |

**The kind stays as it is.** It passes the 80% of [its rule](#the-kind-of-runnable-in-the-container) in all three repetitions. The
same question on the same 57 modules gains 4 to 6 of them, so the redesign it needed was the split of the modules, and the
container does that. A `workspace` called `app` was a third of the errors: now it is 2 modules of the 25 that are wrong at
least twice. Eight of the 25 are the plugins of one project, `pdfsam`, called libraries. No other confusion comes back more
than twice.

**Listing the modules inside a row was not tried.** Only 3 of the 25 have modules inside, so the best such a row could do is
correct 3 modules of 226.

**Example.** In the container the shop's storefront and API have one row each, and the model calls the first an app and the
second a service. In the run without it one row held both, and any single kind was wrong for one of them.

| `daodan.ui` | Repetition 1 | 2 | 3 |
| --- | --- | --- | --- |
| Interfaces right, off and on, of 40 | 8, 34 | 8, 33 | 8, 35 |
| Recovered, lost | 28, 2 | 26, 1 | 28, 1 |
| Statements right, of those on a folder of the reference | 32 of 71 (45%) | 32 of 37 (86%) | 34 of 78 (44%) |

**Gate 4 would now give another outcome for `daodan.ui`**: two repetitions of three are under 80%. It is the error seen without the
container, and it comes and goes with the repetition: the 35 examples of the library `ratatui-lib` are called interfaces in
repetitions 1 and 3. Without that project the three are 32 of 36, 32 of 37 and 34 of 43. The call recovers as many interfaces as
before, so the case to try another request on is the examples of a library.

### `stack_review`

- **Reach.** On 254 projects the tools leave out 638 of 3,595 technologies of the paired modules, in 148 projects. The calls
  carry 4,085 questions. The 580 on an omission are about packages with no registry id, except one, and none is about one of the 638. With
  no budget the answer is the same.
- **Wrong assignments.** A question can also challenge one. In the 18 runs of `stack-review` none was corrected.
- **Scope.** Right in 62 answers of 78 with the guidance (79.5%) and in 72 of 96 without (75%), against 55% and 56% for always
  giving the commonest. Under the 80% of the rule, by half a point with the guidance: it does not count.
- **The crossing without inference** corrects 6 of the 18 errors of NormCap and adds nothing false on a control, where the
  model corrected none. Its index is partial and the other five projects have no record of one, so by the rule **no project
  is measurable** and the crossing is neither proved nor rejected.

#### Which technology questions does the evidence support?

The [Windows results of 27 December 2026](resoconto-stack-2026-12-27.md) separate
question reach, corrections from the join alone and Janura's decisions. The
[proposal](../../docs/specs/proposed/stack-review-indice.md) describes the next request.

**Example.** A shop declares a translation package. The index links it to an import in
the checkout module. Ask whether checkout uses the package and in what role, with the
declaration and import as numbered evidence. The admin module needs its own evidence.

Protocol fixed on 27 December 2026 before running this comparison. Hold instructions,
reply schema, module boundaries, budgets and revision fixed. Change the evidence used to
form a question. The reference is available to the scorer only.

1. On the 254 saved fast scans, [measure reach](stack_reach.py) on the same paired modules
   as `ceiling`. Count which missing registry assignments an omission question could cover.
   Also count the candidate volume and overlap if every technology recorded elsewhere or
   mentioned in the project were considered. These broad pools are diagnostic only.
   A name outside a module's reference is unconfirmed. Never send these pools to Janura.
2. On the six [labelled cases](../stack-review/README.md), capture a current step 5 index
   in Kiri on Windows. The earlier saved NormCap crossing is partial. Keep it as a diagnostic.
   Freeze the module assignments and two sets of questions before scoring. A uses the
   current `stack_review` questions. B joins declarations to indexed package references
   owned by the same module before selecting questions. A package without a registry ID
   counts separately, as a catalogue gap. Installed packages alone do not prove use.
3. Measure reach again with the existing stack review scorer on those frozen modules.
   Only replay modules where the questions or their evidence change. A module identical
   in both arms has no treatment effect to measure. Compare three paired repetitions on
   Janura. Report missing or partial indices separately as diagnostics. A missing index,
   unchanged input or transport failure is never a measured zero for the model.

Count labelled errors reached, corrections, false additions, false challenges, unlabelled
proposals, role accuracy, calls, latency and tokens. Prefer B if it corrects more verified
errors in each paired repetition on complete indices without new false moves. At equal
quality prefer fewer calls, then fewer tokens. Separate the contribution of the join by
also scoring the new omission candidates directly, without inference.

```sh
gh workflow run windows-containers.yml --ref develop -f stack_case=all
gh workflow run windows-containers.yml --ref develop -f stack_case=all -f stack_run=CAPTURE_RUN_ID
```

For a missing project, replace `all` with that case alone. The first job stores the checked
inputs for 14 days. Supply its numeric run ID to the second command. Only the replay gets
the Janura key. No source tree or indexer runs there. The step 5 comparison measures index
coverage independently of the historical full assembly check above.

**Replay parameter, 27 December 2026.** The default effort returned no usable answer for
the first current-question batch on [NormCap](https://github.com/acaprino/daodan/actions/runs/52173310558)
and [Healthchecks](https://github.com/acaprino/daodan/actions/runs/52173808403).
An [instrumented repeat](https://github.com/acaprino/daodan/actions/runs/52174105950) on
NormCap returned Mukade exit 4, kind `answer`, after 222 seconds. The cause within that
category is unknown. Retry failed comparisons at `low` effort for both arms on the same
inputs. Report each effort separately. Do not mix trials across settings.

#### Which use shows the role?

**Example.** A shop declares a storage client in its development requirements. Two of
its files import the client: a helper that sorts first by path, and the command that
deletes old orders, which an entry point reaches in one call. Today the model sees the
helper. Show it the command with its entry point, and a test file when one imports the
client too, and compare the role it answers.

Protocol fixed on 27 December 2026 before any capture or count. The
[first comparison](resoconto-stack-2026-12-27.md) gave the first use by path, and on
complete indices Janura's role was right in 20 of 21, 16 of 18 and 14 of 17 valued answers
on Alacritty and in 5 of 9 on Healthchecks. Hold the instructions, the reply schema, the
budgets, the revision, the modules and the candidates of B fixed. Change only which
indexed uses a question shows and what each says about how it is reached.

- **B** shows the first indexed use in another file of the module, in path order.
- **C** reads the entry points and the evidenced calls of the same scan
  (`flows.cached_links`, the calls `flows.reached_symbols` follows) and Daodan's own
  rule for a test file (`semantic_store._is_test_path`). It shows one use per kind:
  the file an entry point reaches in the fewest calls, with the entry point's kind, its
  name and the number of calls, a test file, and a file neither covers, as B words it.
  A file that no entry point reaches says nothing about its role and gets no extra words.

The capture runs through step 6 in Kiri on Windows without a model, and prints how many
entry points the scan has and how many shown uses are reached, tests or neither. A
project where no question changes has no treatment to measure. Replay only the modules
where B and C differ, three paired repetitions on Janura at `low` effort, as the first
comparison ended. The labels stay with the scorer.

Count valued roles, correct roles, corrections, false additions, false challenges, calls,
tokens and latency for each repetition. Prefer C on a project only if all three pairs
complete and in each one C has more correct roles than B, no fewer corrections and no
more false additions or false challenges. Adopt C for the request only if that holds on
both projects with a complete index, Alacritty and Healthchecks. At equal counts keep B,
which sends less. A mixed result is reported by project and chooses nothing. A failed or
cut pair is not a zero. This compares two selections of indexed uses with one
wording. It does not test the proposed wording, uses in build scripts or examples, or
the return of `stack_review` to the analysis.

```sh
gh workflow run windows-containers.yml --ref develop -f stack_case=alacritty
gh workflow run windows-containers.yml --ref develop -f stack_case=alacritty -f stack_run=CAPTURE_RUN_ID -f stack_arms=B,C
```

#### Does the source of a use show the role?

**Example.** A shop has two management commands. One deletes old orders with a storage
client, the other colours the code samples of its manual with a highlighter. Both are
started the same way, so the entry point says the same of each. The lines that call the
package do not: one deletes a stored file, the other writes a page of the manual. Show
the model those lines and compare the role it answers.

Protocol fixed on 27 December 2026, before any capture with the source. The owner chose
this comparison over B and C, which stays available and unrun. Hold the instructions,
the reply schema, the characters of a call, the revision, the modules and the candidates
of B fixed.

- **B** is unchanged.
- **D** shows one indexed use with its source: the first file by path outside the tests,
  else the first test. It gives the lines around the file's first use and around the
  first one inside a declaration, three on each side, with secrets masked before they
  are cut. An assigned technology with a declared package gets its use too, which B
  never shows. A call holds at most eight questions, because one of 21 ran past the
  time limit on Healthchecks, so a module can take several calls.
- **The rule** uses no model and reads the same rows as D. Cargo's own groups decide
  first: a package only in `dev-dependencies` is for tests, only in `build-dependencies`
  for the build. Then the shown use: a test file is `test`, any other is `application`.
  With no use the declaration's group decides, and with no group it is `application`.

D changes three things together: the file chosen, its source and the assigned
technologies. A win says the whole request is better, not which part made it so.

The rule was written after its author had read the labels and the saved B rows, so it is
a bar for the model and not a measure of a rule on unseen projects. On those rows it is
right on 24 of 24 labelled roles of Alacritty, 9 of 12 of Healthchecks and 9 of 16 of
NormCap. Alacritty therefore has no role left for a model to gain and is the control.

Three paired repetitions on Janura at `low` effort. A role the model leaves out or calls
`unknown` is not right. D wins on a project only if all three pairs complete and in each
one it has more right roles than B and than the rule on D's rows, no fewer corrections
than B and no more false additions or false challenges. Adopt D only if it wins on
Healthchecks and on NormCap, and on Alacritty no completed pair has fewer right roles,
fewer corrections or more false additions or challenges than B, with all three complete.
NormCap's index is partial: its uses are evidence, a missing one is not. If D beats B
and not the rule, the role stays with the tools and the next variant changes the
wording. A mixed result chooses nothing, and a failed or cut pair is not a zero.

The capture prints under `code` how many uses reached a question, assigned or not, and how
many had no source to show. With none, there is nothing to measure. Each answer line
lists the labelled questions with the label's role, the rule's and the model's.

```sh
gh workflow run windows-containers.yml --ref develop -f stack_case=healthchecks
gh workflow run windows-containers.yml --ref develop -f stack_case=healthchecks -f stack_run=CAPTURE_RUN_ID -f stack_arms=B,D
```

**Captures, 28 December 2026, no model.** The files are in
[`stack-review/captures/2026-12-28/`](../stack-review/captures/2026-12-28/), from Daodan `5ab6e8f8`.
Every shown use has its source. See the [paired results](#janura-bd-results).

The workflow reads the original Actions artifacts by run ID. Those expire on
11 January 2027 between 06:40 and 06:48 UTC. The JSON copies in Git remain available
for inspection. After expiry the current workflow requires a fresh capture.

| Project | Index | Uses shown, assigned + not | Labelled roles, B / D | Rule right, B / D | Calls of D |
| --- | --- | ---: | ---: | ---: | ---: |
| [Healthchecks](https://github.com/acaprino/daodan/actions/runs/52240413184) | complete | 2 + 15 | 12 / 16 | 9 / 13 | 4 |
| [NormCap](https://github.com/acaprino/daodan/actions/runs/52240415501) | partial | 2 + 6 | 16 / 17 | 9 / 9 | 4 |
| [Alacritty](https://github.com/acaprino/daodan/actions/runs/52240417873) | complete | 3 + 34 | 24 / 24 | 24 / 24 | 7 |

Labelled roles and calls count the modules where B and D differ. The smaller calls of D also
carry questions that B's budget leaves out, four labelled ones on Healthchecks and one on
NormCap. The decision above is unchanged. Report the questions both arms ask as well, because
B cannot answer the others.

**Example.** A module needs two calls. If both finish and pass the checks, the scorer
receives one completed result with both sets of proposals. If one call is missing or
fails, the log reports the attempts and the pair has no score.

To recover an interrupted third pair, add `-f stack_trial=3` to the comparison command
with the same case, capture ID and arms. Both arms run for that repetition alone.
Keep the failed attempt in the report. Never replace a completed pair.

#### Janura B/D results

**28 December 2026 · Keep D out of automatic analysis.** Showing source alongside
the other changes in D produced two more correct roles on the 144 shared judgements,
six false challenges and 80% more tokens. The rule without a model got 117 roles
right on the same questions. It was designed with these labels in view.

**Example.** In Healthchecks, D correctly identifies Django and Pydantic as application
dependencies where B answers `unknown`. The rule also gets both right. Four additional
corrections per repetition come from omissions that only D asks about. The index and
declarations already establish all four without a model.

Each cell lists correct roles per repetition. The denominator is per repetition.
An unknown or unanswered role earns no credit. Shared questions have the same module,
candidate and issue. Each repeated answer counts once, so 144 is not a count of distinct packages.

| Project | B | D on B's questions | Rule on B's questions | D on all its questions | Rule on all D's questions |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Healthchecks](https://github.com/acaprino/daodan/actions/runs/52268571134) | 6, 6 / 12 | 8, 8 / 12 | 9 / 12 | 12, 11 / 16 | 13 / 16 |
| [NormCap](https://github.com/acaprino/daodan/actions/runs/52268575684) · partial index | 8, 7, 9 / 16 | 6, 9, 6 / 16 | 9 / 16 | 6, 9, 7 / 17 | 9 / 17 |
| [Alacritty](https://github.com/acaprino/daodan/actions/runs/52268580449) · control | 14, 14, 20 / 24 | 18, 16, 15 / 24 | 24 / 24 | 18, 16, 15 / 24 | 24 / 24 |
| Eight completed pairs | 84 / 144 | 86 / 144 | 117 / 144 | 94 / 155 | 125 / 155 |

| Project | Corrections B → D | False challenges by D | Calls B / D | Input + output tokens B / D | Elapsed seconds B / D |
| --- | --- | --- | ---: | ---: | ---: |
| Healthchecks | 8, 8 → 12, 12 | 0, 0 | 2 / 8 | 24,128 / 34,157 | 191 / 212 |
| NormCap | 6, 6, 6 → 6, 6, 6 | 1, 0, 0 | 3 / 12 | 38,060 / 66,377 | 325 / 459 |
| Alacritty | 16, 15, 16 → 15, 15, 15 | 1, 3, 1 | 12 / 21 | 57,971 / 115,509 | 374 / 779 |

B made no false challenges. Neither arm made a false addition on labelled controls.
Each arm also made 87 proposals without labels. Their correctness is unknown.
The eight pairs used 120,159 tokens for B and 216,043 for D. Token and time totals
exclude the two interrupted attempts. Janura reported no monetary cost.
Healthchecks B hit the output limit on repetition 3 and on the
[isolated retry](https://github.com/acaprino/daodan/actions/runs/52270633899) at `513c27523`.
D did not run for that pair. Even a perfect third pair could not undo the control failures.

The [saved records](results/2026-12-28-stack-bd.jsonl) preserve the comparison and answer
payloads by Actions run. At `ab107bdc3`, the scorer received a combined answer without
its completion state. This set `answer.failed` to true even on passing tests.
`scored` identifies the 16 completed arms with all expected calls, zero failed calls,
roles and a passing test. Both real failures have `attempts` and no roles. The
[fix](https://github.com/acaprino/daodan/commit/88349b5bb) preserves the state and checks
the reported flag. No scores or labels were changed.

### `hosts`

The answer goes to `technologies.runtime_stack`, read by the MCP server and the command line only. It cannot add a service
either: the tools miss 1,201 of 2,384 external services, and no site gives a hint of one. 84 projects have a site to
ask about.

## Limits

- **The counts of a run in the container move these.** Modules and starts a build tool declares are missing without it, so the
  tools look weaker and only 57 modules are paired. `daodan.ui` and `runnable` have [both](#in-the-container), `stack_review` and `hosts` do not.
- The rule did not change after the counts. The code of the selection did: the merge of `develop` brought the check that a
  «does not run» agrees with its own kind. Without it the removals are 29, 29 and 30, and the outcome is the same.
- The first repetition ran mostly one call at a time (median 15 seconds for `daodan.ui`, 9 for `runnable`), the others three
  at a time: their times are not comparable.
- One model on one day. The references are not a random sample of software.
- With no container the off arm is weaker than the product's where a build tool declares modules or starts. Both arms share
  the gap, but a fact the container would give counts here as recovered by the model.
- A technology or a service of the reference with no registry id is not a fact here.
- The descriptions `runnable` writes have no reference. They are counted, not judged.
