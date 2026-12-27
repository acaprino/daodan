# Ask the step 4 questions once in one forward analysis

- **Status:** Proposed
- **Date:** 2026-12-27

## Context

A shop exposes its administration panel through a separate launch. At step 4 the model may name only the
shop. The indexes and routes of steps 5 and 6 give the step 4 questions no evidence they lack. A run does
bring new facts, and an earlier form of this proposal asked the model again about the questions those facts
touch. Measured on recorded runs, what a run settles a tool can write alone: a start that comes up, a window
or a page with controls. A failed start is no evidence. The one question a run leaves to judgement is the
type of an interface, and there the answers of step 4 were right 42 times of 45, never wrong twice in one
project. Repeating a classification without new evidence can change a decision by chance. A second full
analysis makes later observations available earlier, at the cost of coordinating two runs and preventing
one set of results from affecting the other.

## Decision

Prefer a single forward run. Ask the UI, runnable, stack and host questions once, at step 4, and do not ask
them again after a run. The accepted profile and UI decisions stay as they are, with their restrictions on
mechanical steps, approval and model transport.

- Keep the four questions in `FindModules.run`, with their records and their freshness. Each answer has
  one source, its task record. Keep steps 1, 2, 3, 5 and 9 free of model calls. Step 6 keeps only its
  existing classification of unknown entry shapes.
- After Kiri, add no model review of the four questions. A fact the run settles belongs to the tool that
  observed it. Weigh each such rule on its own: a page with no controls is not an interface, and a
  documentation site comes up too.
- Plan launches from the step 4 answers and add no question before Kiri.
  [`module_commands.ensure`](../../daodan/core/delegated_tasks/module_commands.py) already asks `runnable`
  again when the entries of step 6 change a module's row: measure it, do not extend it. An answer that
  omits a declared launch does not exclude it. Any revised command requires human selection. No outcome
  starts a second Kiri round.
- Bypass every model answer when AI is disabled. A change to profile or contract requires validation
  before an answer is reused.
- Only deterministic code builds edges. Use the existing numbered paths to synthesise the map in step 8.
  Avoid duplicate work in `App._follow`. Check dependencies from raw facts in step 9.
- Reopen the review only on new evidence: runs that keep calls or contacts with their file, or projects
  with several interfaces.

## Alternatives considered

- Deferring the four evaluations to step 6 breaks nothing, because steps 5 and 6 do not read them. It
  gains nothing either. `stack_review` and `hosts` are read only when a view is built. The references of
  step 5 that would help `stack_review` are a tool's fact, to try as a rule. `hosts` sends six fields and
  lacks the expression, which neither step produces. The row of `runnable` already holds the entries of
  step 6. For UI, pages might tell a web app from documentation. Nobody has measured it, and a desktop
  window has no page.
- Reviewing, after observation, the questions the run touches was this proposal until the measure. On 18
  projects already run, the run settles `runnable` and the presence of an interface by itself and records
  nothing that bears on `stack_review` or `hosts`. On the type of an interface the measure is suspended by
  its own rule, with 37 readable calls where 38 were needed. Even counting the two unreadable answers as
  wrong, one project repeats the error, and a prototype asked for two.
- Reviewing every subject after observation repeats unchanged questions, with no measured error to correct.
- Two full passes can recover opportunities that only become visible after observing a first run. Measure
  this gain against the cost of isolating, scheduling and resuming both passes.

## Consequences

The planner cannot benefit retroactively from observations made after the launch. A missed launch may
need a later human decision. A wrong type of an interface at step 4 stays until the inputs of step 4
change. The measure is one model on one day, on an input built with no Kiri, so the decision holds for
what a run records today. Two launches competing for one root still need a distinct identity throughout
planning and observation.

## Evidence

- [What a run leaves to a model](../../benchmarks/run-review/README.md#result): the counts, the rule
  written before them and its limits
- [Current task inventory](../architecture/services/ai-touchpoints.md#inventory)
- [Which stack errors reached the model](../../benchmarks/stack-review/README.md#which-errors-reach-the-model)
- [Why not wait for step 6](../specs/proposed/ia-revisione-cumulativa.md#11-perché-non-attendere-il-6)
- [Why not review after a run](../specs/proposed/ia-revisione-cumulativa.md#12-perché-non-riesaminare-dopo-lesecuzione)
- [Proposed contract and comparison](../specs/proposed/ia-revisione-cumulativa.md#7-casi-di-accettazione-e-misure)

## Related

- [Run independent checks within selected steps](2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md)
- [Run configured AI profiles across non-mechanical steps](2026-12-23-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)
- [Let a UI model speak only for the interfaces it names](2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md)
- [Build every edge in deterministic code](2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)
- [Separate a proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
- [Share structured model calls](2026-12-27-share-structured-model-calls-across-analysis-tasks.md)
- [Isolate the tool baseline across two analysis passes](2026-12-27-isolate-the-tool-baseline-across-two-analysis-passes.md)
