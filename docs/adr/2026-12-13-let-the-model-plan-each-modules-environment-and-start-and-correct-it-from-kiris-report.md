# Let the model plan each module's environment and start, and correct the plan from Kiri's report

- **Status:** Proposed
- **Date:** 2026-12-13

## Context

Daodan prepares and starts a module from rules written in code. The CI reader keeps a job's services, tests and
builds only once it has proved the job runs on Ubuntu. The first job that runs a suite claims it. A CI line declares a
suite only when the runner is its first word. A literal `apt install` is the only system package form the reader
lifts. Each rule fits the projects it was measured on, and elsewhere it discards in silence. The review of 13 December
2026 still reproduces on develop (145 of 146 characterisation tests). Of its six P1 findings, three are in these
binding rules: the platform filter, the binding the pre-map join breaks, and the first command of a build tool taken
as the suite. The other three are in Kiri's execution and the test gate. Either design has to fix those.

The `commands` task already receives part of the pre-map and may propose installations, starts and tests. It is off
by default. `merged` ignores the status it answers, apart from skipping a confirmed installation. A correction reaches
the App only as one more proposal next to the original, and the difference between validating, correcting and adding
has no consumer. The task runs once, before anything runs, and no outcome of a run goes back to it. A model is best at
one question: "given everything this project says, how do I set it up and start it, and what went wrong?" Daodan asks
it once, with a cut input, and never with the error.

Three constraints stand. The project's text, its README included, is untrusted and can carry instructions for the
model; the harness has no tool and Kiri alone executes. Daodan stays default-off for models, so without an engine the
analysis must still prepare and start what the project declares. Only a person approves what runs.

## Decision

Proposed, not implemented. The owner's direction of 13 December 2026: static code gathers the evidence without
discarding, the model builds the environment and start plan, the person approves, and Kiri executes and reports the
errors back to the model, which corrects the plan.

1. **Code gathers and reports. It does not decide.**
   - Each module's evidence is the per-module text `module_commands` v6 already builds
     (`daodan/core/delegated_tasks/module_commands.py`, `prepared`). It is extended with every CI job and step, the
     job's platform verdict (`daodanUbuntu`) and the job's own text. A verdict the evaluator cannot reach stays in the
     evidence: the model reads the `runs-on`, `container` and `if` that left it open.
   - The evidence is computed on request from what steps 3 to 6 own, and has no record of its own. Its digest enters
     the planner's record key.
   - Each entry has a content identity: path, place and digest of the text. Plans and approvals name content, not
     positions.
   - Project text enters as data, masked by Secretlint, fail-closed.
   - Within the budget the text keeps its three levels. An entry that does not fit is listed by identity, and the
     model may ask to read it. An entry cut short is a gap that names it.
2. **The model plans.**
   - `module_commands` becomes the pipeline's `commands` task. It replaces today's per-unit task, and files no module
     holds go to the system unit `""`.
   - `runnable` stays the only judge of whether a module starts. The planner plans the modules `runnable.units` keeps.
   - For each module the planner answers an ordered plan in a closed schema. Its items are a toolchain through mise,
     system packages by name, a restore by a preparation specialist, a CI step by its content identity, a command with
     cwd and argv, environment names, Compose services, tests and starts.
   - Every item is `proposto`, whether it cites the project (`declared_in`, `has`) or rests on it (`rests_on`, `why`).
     A cited item does not become `dichiarato`. Whatever the model sets aside stays in its answer, with the reason.
   - `check` keeps the answer in shape only: schema, citations, vocabulary, and the syntax of APT names
     (`system_packages._package_name`). Daodan has no index of Ubuntu names, so APT rejects an unknown name in Kiri for
     that one item.
   - The verbs with no consumer leave the prompt: the plan is the validation.
3. **The person approves a plan.**
   - The App shows each item with the exact text Kiri will run, the evidence it cites or rests on, and the hosts it
     may need.
   - An approval is a `command_choice` row whose fingerprint covers the plan revision's ordered items. It is kept and
     checked on the person's computer as today (`commands.choose`, `commands.chosen`, `egress.approved`). Revisions and
     reports live in the planner's record. The `.daodan` format version rises once.
   - `preselected` (MCP, the command line) runs only the baseline plan.
4. **Kiri executes and reports each item.** This holds with or without a model.
   - A failed item ends that item, not the run. The items after it in the same module are `not_run`, with the failed
     item as their cause.
   - The report gives each item its state, exit code and gap kind. It says when no test ran, and when a step left
     state that does not reach the command.
   - The model receives a capped tail of the item's log. The tail is masked by `container.masker` first, then by
     Secretlint, fail-closed. The tail of a phase that did not return is never sent, and the item carries
     `log_withheld`.
5. **The model corrects, in batches of three the person renews.** The owner's rule of 13 December 2026: three
   automatic retries, then the person confirms and three more, and so on until the module works or the person stops.
   - On a failed item the planner receives the plan revision and the report, and answers a new revision.
   - A revision runs without a new approval only inside a closed perimeter: it changes a toolchain version among those
     mise lists, an APT package name, a restore by an existing preparation specialist (the specialist's own command,
     never one the model writes), or an item already in the evidence or already approved. A revision with a
     constructed or a new command waits for the person, whatever the count.
   - A batch is three automatic rounds per module. After the third the person sees the last report and the next
     revision, and either confirms another batch of three or ends the loop. The loop has no other end than success or
     the person's stop.
   - A batch ends early, and asks the person, when an item fails twice the same way: the same gap kind, exit code and
     digest of the masked tail.
   - Each batch reports its model calls and Kiri minutes in the outcome.
   - An item that ends with `host_denied` or `approval_required` is not corrected. The module waits with that gap, and
     the model never sees the host or the refusal. A connection the App holds open is a wait, not a failure.
   - All rounds belong to one analysis, so a host answered once holds across them.
   - Where nobody can confirm (MCP, the command line, a detached pass), the loop runs the first batch inside the
     perimeter and then the revision waits with `plan_revision_unapproved`; the App offers it on the next open. A
     benchmark confirms batches only with an explicit flag, recorded `by: flag`.
   - The loop runs inside `run_and_observe`, which owns the executed plan. A revision's key is its input digest plus
     the report digest.
6. **Without an engine nothing is lost.**
   - `dynamic` builds the baseline plan from the declarations, in the same schema: today's preselection. The App and
     Kiri use it unchanged, and a failure stays a gap.
   - With an engine, each model revision names the baseline revision it starts from. The model never replaces the
     baseline in silence.
7. **Measure before promoting.**
   - The planner stays behind its setting until it passes a gate, written in `benchmarks/module-runtime/README.md`
     before any run. Each of a small and a large model must pass on its own: modules with a ready start or a verifying
     suite reach at least the baseline plus X; no project loses a ready module or a verifying suite the baseline had;
     and characters sent and Kiri minutes stay at most Y times the baseline.
   - The loop is promoted apart from the planner, by comparing the model with correction to the model without it.
   - The small model is enough if it stays within 10 points of the large one.
   - The CI reader's binding rules are removed only where the measure shows the plan does at least as well.

## Alternatives considered

- Fix each hand-written rule, as the review's minimal plan does. This is kept for what both paths need: a non-fatal
  APT failure, truthful test outcomes, a report for each item. Beyond that, every new project shape would need one more
  rule.
- Keep today's per-unit `commands` task and add a plan to it. Rejected: `module_commands` already describes a module
  as a whole, and two tasks would read the same evidence.
- A third task beside `commands` and `runnable`. Rejected for the same reason.
- Let the model run commands itself to probe. Rejected: the no-tool rule exists to keep a harness with a tool away from
  the project's text, and project code runs only in Kiri.
- Approve the whole loop once, every revision included. Rejected: a revision can bring a command the person has never
  read.

## Consequences

- The model's role becomes measurable: a plan either brings a module to ready in Kiri or it does not.
- The loop adds model calls and Kiri passes to an analysis that asks to run, three rounds at a time; each batch reports its cost, and only the person starts another.
- Injected instructions can still shape a plan. They reach only Kiri, behind the egress proxy and host approvals, after
  a person has read the exact text.
- Once accepted, this decision replaces the following in one merged ADR, as the index rules require:
  - [Prepare each module from its CI and project declarations](2026-12-12-prepare-each-module-from-its-ci-and-project-declarations.md);
  - [Keep `module_commands` v6 out of the pipeline until it passes its promotion gate](2026-12-06-keep-module-commands-v6-out-of-the-pipeline-until-it-passes-its-gate.md);
  - the input rules of [Let the commands model choose from an index of files what it reads](2026-12-04-let-the-commands-model-choose-from-an-index-what-it-reads.md)
    and [Describe a module to the commands model by its subgraph, in three levels](2026-12-05-describe-a-module-to-the-commands-model-by-its-subgraph-in-three-levels.md);
  - the "before it runs anything" clause of
    [Gather the commands of every module, then let the model select](2026-12-12-gather-the-commands-of-every-module-then-let-the-model-select.md).
- Since revisions run inside the perimeter of an approved plan, it also replaces:
  - rule 3 of [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md);
  - the re-selection clauses of
    [Run project commands for observation only when the person asks](2026-12-13-run-project-commands-for-observation-only-when-the-person-asks.md)
    and [Keep each stated command as a log](2026-12-12-keep-each-stated-command-as-a-log-with-its-source-and-author-and-trust-only-what-the-person-approved.md).
- The "Command discovery" row of the [AI touchpoints](../architecture/services/ai-touchpoints.md) changes:
  - input: masked evidence and masked report tails;
  - output: plan revisions;
  - checks: schema, citations, vocabulary;
  - with no engine: the baseline plan.

## Evidence

- [Implementation plan and state of the review findings](../plans/avvio-guidato-dal-modello.md)
- [Module runtime benchmark](../../benchmarks/module-runtime/README.md)
- [Starts and tests, `module_commands` v6](../../benchmarks/box-context/starts-and-tests.md)
- [AI touchpoints](../architecture/services/ai-touchpoints.md)

## Related

- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
- [Explore programmatically first, and let a model act only on the gaps through a closed-schema channel](2026-12-09-explore-programmatically-first-and-let-a-model-act-only-on-the-gaps.md)
- [Classify modules with `runnable` v10 on the canonical module taxonomy](2026-12-09-classify-modules-with-runnable-v10-on-the-canonical-taxonomy.md)
- [Give the project's text only to a harness that runs with no tool](2026-12-12-give-the-projects-text-only-to-a-harness-that-runs-with-no-tool.md)
- [Keep a person's approvals on their computer, and never rewrite an author in the `.daodan`](2026-12-12-keep-a-persons-approvals-on-their-computer-and-never-rewrite-an-author-in-the-daodan.md)
- [Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)
- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
