# Plan module commands with the model and resolve tool versions in preparation

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

A CI job can install executables, data and headers missing from a module's language manifests, so Daodan prepares
and starts each module from its CI and project declarations, by rules written in code. The CI reader keeps a job's
services, tests and builds only once it has proved the job runs on Ubuntu. The first job that runs a suite claims it.
A CI line declares a suite only when the runner is its first word. A literal `apt install` is the only system package
form the reader lifts. Each rule fits the projects it was measured on, and elsewhere it discards in silence. The
review of 13 December 2026 still reproduces on develop (145 of 146 characterisation tests). Of its six P1 findings,
three are in these binding rules: the platform filter, the binding the pre-map join breaks, and the first command of a
build tool taken as the suite. The other three are in Kiri's execution and the test gate. Either design has to fix
those.

The `commands` task already receives part of the pre-map and may propose installations, starts and tests. It is off
by default. `merged` ignores the status it answers, apart from skipping a confirmed installation. A correction reaches
the App only as one more proposal next to the original, and the difference between validating, correcting and adding
has no consumer. The task runs once, before anything runs, and no outcome of a run goes back to it. A model is best at
one question: "given everything this project says, how do I set it up and start it, and what went wrong?" Daodan asks
it once, with a cut input, and never with the error.

Whether a module starts cannot be read from its manifest: a folder with a manifest may be a library. Commands asked of
a library, a plugin or a support unit spend calls, and the starts given for them lower the cleanliness of what the
dynamic step runs. A model can judge each module on the facts Daodan holds, but a selection made before the commands
decides with less than there is to know. The owner's rule of 12 December 2026: first everything possible is gathered,
then the model evaluates, filters and organizes it.

Beside the `commands` task, the per-module task `module_commands` was measured on the 13 corpus cases. Given the paths
of a module's files to choose from (v5), it lost groups of needs to the read budget: of the 33 groups it lost in five
cases, 10 went to files chosen first that had spent the budget, and across the 13 cases 7 of the 54 uncovered groups
were lost before the model, because the one file that declared them was longer than the budget. Daodan already holds
what a model needs to place a command (declarations with their lines, signatures, call edges, exports, Compose
services, toolchains, technologies), so v6 sent one text per module built from it: measured without a model, 40 of
54 groups had their command in a node shown with its lines and 3 more in a README given whole. Its promotion rule,
written before the runs, asked each of Sonnet and Haiku either to lose at most 5% of completeness (modules with a
covered start) and gain 10 points of cleanliness, or to gain more than 5% of completeness without losing cleanliness,
within the per-unit task's non-repeated characters; Haiku was enough within 10 points of Sonnet. Haiku failed it, so v6
stayed out of the pipeline:

| Run | Sonnet: completeness, cleanliness | Haiku: completeness, cleanliness |
| --- | --- | --- |
| Per-unit task (then version 4) | 39.4%, 68.9% | 39.4%, 76.1% |
| v6, static snapshots | 42.4%, 50.9% | 42.4%, 51.8% |
| v6 with module selection and the corrections of 6 December | 69.7%, 70.7% | 45.5%, 61.2% |

A later scoring rule for Cargo workspaces raised completeness to 78.8% with Sonnet and 51.5% with Haiku, whose
cleanliness stayed under the per-unit task's. The per-unit task was measured on static snapshots with the labels of the
time, so the comparison is approximate.

Three constraints stand. The project's text, its README included, is untrusted and can carry instructions for the
model. Kiri alone executes project commands. Daodan stays default-off for models, so without an engine the
analysis must still prepare and start what the project declares. Only a person approves what runs.

## Decision

The owner's direction of 13 December 2026: static code gathers the evidence without discarding, the model builds the
environment and start plan, the person approves, and Kiri executes and reports the errors back to the model, which
corrects the plan. Points 1, 2, 4 and 6 are in the code, apart from the selection after the judgement that point 2
says is not. Points 3, 5 and 7 name the phase of the [plan](../plans/avvio-guidato-dal-modello.md) that brings them,
and what holds until then.

Three invariants hold over every part below (the owner, 13 December 2026):

- The model cannot widen its own authorisations.
- The model cannot redefine what success means.
- Every revision can be compared with the previous one and with the baseline plan.

1. **Code gathers evidence and owns tool versions.**
   - **Example.** The shop pins Node `20.11.1-rc.2`. A build fails and the model suggests how to run it.
     The pin remains in force even if the answer includes a different version.
   - Tool versions are read-only context. The model never looks them up, selects them or changes them during
     a correction. The closed action schema has no `toolchain` action. An obsolete action is rejected separately
     so a valid test or start in the same reply survives. A prior planner record is stale.
   - [Preparation](2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md) owns resolution.
     Respect the project's declarations and use the newest stable release for an unconstrained runtime.
     A failed read or an unavailable pin is a gap. Only Daodan’s own helpers keep their fixed bootstrap versions.
   - The CI is a primary source of prerequisites. `premap.mercury_ci` reads GitHub, Forgejo and Gitea
     Actions, GitLab CI and SourceHut Builds: the steps a job runs before a suite, with their working
     directory, variables, services and setup, each with its source (`ci_steps`, `services`), and Daodan's verdict on each job (`ci_jobs`): for a workflow, that of GitHub's
     evaluator in Kiri on the job and each step (`daodanUbuntu`); for GitLab, whether no condition or tag keeps the
     job from Daodan's runner (`mercury_ci._gitlab_runs`). Only a job or step proved to run elsewhere, or never, is left out
     (`mercury_ci._foreign`). The version of a tool that a Windows or macOS job sets up has the lowest rank: it holds where
     no job that Daodan can run sets that tool up (`mercury_ci._workflows`) and no other source gives its version
     (`premap._ranked`). One that GitHub never runs states none. A job whose condition does not resolve stays
     with its cause, its literal installations offered and never selected (`mercury_ci._unlinked`). A suite is bound to
     the first job step that runs it on Daodan's Ubuntu, one that writes the command out before one with a matrix
     expression (`mercury_ci._ci_steps`, `mercury_ci._literal_suites`). `dynamic.variables_of` offers each slot the CI variables and steps of its
     folder, never preselecting another folder's. A start is built only where it needs a build (`needs_build`,
     `built_by`), and the technology specialist prepares what the restore made
     ([Restore dependencies in the preparation](2026-11-28-restore-dependencies-in-the-preparation-and-run-from-what-it-restored.md)).
   - The model's evidence is one text per unit (`module_commands.prepared`), computed on request from what steps 3 to
     7 hold (`EVIDENCE`), with no record of its own. Its digest keys the planner's record (`sources`, `_digest`). It
     has three levels:
     - prose and environment whole: the README files of the root, then the CI files with each job's and step's
       verdict (`_ci`, `?` where Daodan cannot decide and the model reads the job's text), the same for every
       unit, then the README files of each folder above the unit and of its own, and the example environment files of
       those folders (`_around`). Only a checked example gives its text; another environment file gives its name
       (`ENV:`). The other prose files (Linguist's type `prose`, and a README with no suffix: `_prose`) are a list
       (`PROSE`);
     - build tool files as a graph of command nodes (`module_graph.text`): the unit's own with every line, those of
       the folders above within `NODE_CHARS`, then a name under `also:`; build files with no node are a list
       (`MANIFESTS`);
     - sources as a map (`SKELETON`), never whole.
   - Plan items and saved choices name content, not positions (`module_commands.identity`,
     `system_packages.content_identity`).
   - Project text enters as data. The secret check masks it before any call, and a text it cannot mask is not sent.
     For [private settings](../specs/module-preparation-and-start.md#environment-files-in-kiri), the planner may name
     keys. Only Daodan resolves locally approved inputs for the selected command in Kiri.
   - Beside the evidence, a call carries only registered, reviewed guidance, never text of the checkout: the two
     [startup adaptations](../reference/startup-skills.md) in the instruction (`STARTUP`), the debugging method
     (`METHOD`) and the [planner cards](../reference/planner-cards.md) of the unit's technologies (`_skills`, the
     experts' `PLANNING`), all of them by default (`SKILL_MODES`, `both`). The method and the cards take at most
     `SKILL_CHARS` (2,000) characters of the call; one that does not fit is left out whole and named in a gap.
   - A call holds `CALL_CHARS` (60,000) characters, the CI at most `CI_CHARS` (24,000) of them, and a README has no
     cap of its own. What does not fit is listed by path and size where the model may ask for it, and a gap names it
     (`box_evidence_partial`). An answer that asks to read (`read`) gives the unit one second call with those lines
     (`_requested`, `SOURCE_LINES` of a source file), whose answer replaces the first. A request outside what the text
     offers is the gap `box_read_dropped`.
2. **The model plans.**
   - `run_and_observe` asks the pipeline's `commands` task before it runs anything (`RunAndObserve.discover_commands`,
     `script_discovery.assist`). With an engine configured the default is `module_commands`.
     The explicit `variant: "commands"` selects `commands.ensure`. Its input holds every module a file can
     belong to (`commands._physical`), and `commands.asked` asks for each unit that holds a file of its index
     (`commands._evidence`) and for the whole system (`""`) on the files no module holds, reading them as
     [Let the commands model choose from an index of files what it reads](2026-12-04-let-the-commands-model-choose-from-an-index-what-it-reads.md)
     decides. It marks each start, test and installation the pre-map found (FOUND) `confirmed` or `corrected`, and adds
     what FOUND lacks (`added`): one start per interface and one command that runs the unit's tests. It completes an
     installation only from cited files; like any command no file writes, it constructs one only on the unit's last
     call (`LAST`, source `proposal`). Its answers reach the plan as `proposto`, never preselected
     (`script_discovery.proposed`, `commands.merged`); a `confirmed` installation adds nothing, since the pre-map holds
     it.
   - `module_commands` is the per-module variant of that task: one name and one record (`commands-box.json`, told
     apart by `VERSION`), listed under `tasks.commands.variants.module_commands` (`delegated_tasks.contracts`). The
     `commands` setting selects it (`variant: "module_commands"`, `module_commands.enabled`), and
     `script_discovery.assist` then calls `module_commands.ensure` in place of `commands.ensure`.
   - `runnable` stays the only judge of whether a module starts, with its own record (`runnable.FILE`) and the
     taxonomy of
     [Classify modules with `runnable` v10 on the canonical module taxonomy](2026-12-09-classify-modules-with-runnable-v10-on-the-canonical-taxonomy.md).
     Code gathers a row for each module (`runnable.given`, `runnable._rows`) and decides nothing; in doubt whether a
     product module starts, it starts (`runnable.SYSTEM`). Where there is no judgement the module stays in
     (`runnable.units`): every module where the record did not run, and each module the model did not answer.
     `runnable.registry` joins each row with the model's words by id.
   - The planner plans only the units `runnable.units` keeps, and the system unit `""` for files and declarations no
     module holds: `module_commands.ensure` asks `runnable` first (`runnable.ensure`). For the per-unit task the
     judgement selects nothing yet: selecting after it, filtering and ordering the modules and their commands by
     whether a module starts, how useful it is to watch, its surface and its kind, and removing nothing from the
     record, is not in code.
   - The selection gate, written before measuring, holds wherever the selection stands: against the run on every unit
     with the same model, the selection keeps at least 90% of the labelled modules of interest, lets through at least
     25% fewer of the others, no project loses a start, and every record ran (`selection_gate` in
     `benchmarks/box-context/score.py`).
   - The ordered plan for a unit uses a closed schema (`TYPES`, `OUTPUT`). It can include system packages by name,
     a restore by a preparation specialist, a CI step the input lists, a command with
     folder and argv, environment names, services, tests and starts, one start per interface. Whatever the model sets
     aside stays in its answer, with the reason (`set_aside`).
   - An item names a node (a FOUND fact, a base line or a command node), cites a line (`declared_in`, `has`) or rests
     on project places (`rests_on`, `why`). An item that names a node takes its folder, words and place from it,
     whatever the answer wrote (`_resolved`, `_based`). A cited line holds the quote, and a cited prose file passes
     only if the cited lines write the item's words (`_grounded`). Every item is `proposto`. A cited item does not
     become `dichiarato`.
   - `check` keeps the answer in shape only: schema, citations, vocabulary, and the syntax of APT names
     (`system_packages._package_name`). Daodan has no index of Ubuntu names, so APT rejects an unknown name in Kiri for
     that one item.
   - The verbs with no consumer left the planner's prompt: the plan is the validation.
3. **The person approves the plan, its goals and its perimeter.** F3 brings it.
   - The App shows each item with the exact text Kiri will run, the evidence it cites or rests on, and the hosts it
     may need.
   - With the plan the person approves, for each module, the **goals**: the suites and starts to reach, taken from the
     baseline plan and from what the model adds. They also approve the **perimeter**: the precise list of changes a
     correction may make alone. That list holds APT packages by name from the
     Ubuntu archive, restores by specialist and folder, and the items of the approved plan.
   - Being written in the repository is not being authorised. An evidence entry the person did not approve is outside
     the perimeter.
   - An approval is a `command_choice` row whose fingerprint covers the items, goals and perimeter. It is kept and
     checked on the person's computer as today (`commands.choose`, `commands.chosen`, `egress.approved`). Revisions and
     reports live in the planner's record. The `.daodan` format version rises once.
   - Who runs what:

     | Mode | Plan that runs | Correction |
     | --- | --- | --- |
     | App, person present | the approved plan | batches of three inside the approved perimeter, then a confirmation |
     | Detached pass the App starts after the approval | the approved plan | the first batch inside the approved perimeter, then the revision waits |
     | MCP, command line (`preselected`) | the baseline plan only | none |
     | Benchmark | the model's plan | one batch, confirmed only by an explicit flag, recorded `by: flag` |

   - Until F3, the plan's commands, tests, starts and packages reach the App as proposals (`module_commands.merged`),
     each `proposto` and chosen one at a time like any proposal. Its restores, CI steps, services and
     environment names offer nothing and run nothing. `preselected`, the mode of MCP and the command line, runs none
     of them.
4. **Kiri reports each module voice by voice**, with or without a model (`runner.module_voices`,
   `module_runtime.voices`): environment, build, each test and start, each with its state (`passed`, `failed`,
   `no_tests`, `not_run`), exit code and gap. A voice after a failed environment check or build is `not_run`, with that
   voice as its cause (`after`). A test stops nothing
   ([Try a module's start whatever its tests say, and call it not verified](2026-12-18-try-a-modules-start-whatever-its-tests-say.md)).
   A CI step has gaps of its own (`ci_step_failed`, `ci_step_not_run`, and `ci_step_incomplete` where its effect does
   not reach the command), and a name APT refuses fails only its step. A suite that ran no test is `no_tests`, never
   passed.
5. **The model corrects, in batches of three the person renews.** F4 brings it to the product. The owner's rule of 13
   December 2026: three automatic retries, then the person confirms and three more, and so on until the module works
   or the person stops.
   - On a failed item the planner receives the plan revision and the report, and answers a new revision. The report
     gives a capped tail of the item's log, masked by `container.masker` first, then by the secret check, fail-closed. The
     tail of a phase that did not return is never sent, and the item carries `log_withheld`.
   - A revision runs without a new approval only if it stays inside the perimeter approved with the plan. Anything else
     waits for the person, whatever the count: a constructed or new command, an evidence entry not approved, a version
     or a package outside the list. A restore is always the specialist's own command, never one the model writes.
   - The goals do not change. A module succeeds only when every approved goal is reached. A revision that removes, skips
     or replaces a goal leaves the perimeter and waits for the person. The report still counts that goal as missed.
   - Each revision carries its difference from the previous revision and from the baseline plan, and the App shows it.
   - After the third round of a batch the person sees the last report and the next revision, and either confirms
     another batch of three or ends the loop. The loop has no other end than success or the person's stop. A batch
     ends early, and asks the person, when an item fails twice the same way: the same gap kind, exit code and digest
     of the masked tail. Each batch reports its model calls and Kiri minutes.
   - An item that ends with `host_denied` or `approval_required` is not corrected. The module waits with that gap, and
     the model never sees the host or the refusal. A connection the App holds open is a wait, not a failure.
   - All rounds belong to one analysis, so a host answered once holds across them. In a detached pass the revision
     after the first batch waits with `plan_revision_unapproved`, and the App offers it on the next open.
   - The loop runs inside `run_and_observe`, which owns the executed plan. A revision's key is its input digest plus
     the report digest.
   - Until F4 nothing in the product corrects a plan: the planner is asked before anything runs
     (`RunAndObserve.discover_commands`), and a failure stays a gap. The correction exists only in
     `benchmarks/module-runtime` (F2.2). There `module_commands.report` gives a module's voices, its own gaps and the
     last `REPORT_CHARS` of the first failed voice's log, masked and checked for secrets, fail-closed (`log_withheld`),
     and none for a run with `host_denied` or `approval_required`. `module_commands.revised` asks again only the units
     that planned the failed folders, with the plan as kept (`SO FAR`) and the report (`REPORT`), and `joined` lays
     the answer over the record. `correction.py` runs one batch of at most three rounds, confirmed by `KIRI_CORRECT`
     and recorded `by: flag`, reruns only the failed folders, and ends early on the same failure twice or an unchanged
     plan.
6. **Without an engine nothing is lost.**
   - `dynamic.base` builds the baseline plan from the declarations alone, in the planner's schema
     (`module_commands.item`): what `dynamic.preselected` picks. `dynamic.run` writes it on every pass (`base.json`),
     and `dynamic.base_for` computes it without running anything. Kiri and the App run the preselection as before,
     and a failure stays a gap.
   - Each model revision names the baseline revision it starts from (`base` in the output of `check`), and only a plan
     made on the current baseline offers anything (`module_commands.merged`). The model never replaces the baseline in
     silence.
7. **Measure before promoting.** F5 brings it.
   - The planner stays behind its setting until it passes the gate written in the benchmark's
     [decision rule](../../benchmarks/module-runtime/README.md#decision-rule) before any run. The metrics are separate,
     with the owner's initial thresholds, calibrated before the runs: modules with a verified start +10 points over the
     baseline, suites that really ran +10 points, zero regressions against the baseline, Kiri minutes at most twice the
     baseline, and +5 points for correction against no correction.
   - The model's budget is absolute: at most B characters per module and per round, with B written in the rule. The
     baseline sends nothing to a model, so no multiple of its cost can bound it.
   - The goals of each module are fixed before the run. A goal removed, skipped or replaced counts as missed. Starts
     and tests are scored per module, failed starts included; a command line proves it starts by answering
     `--help` or `--version` (`benchmarks/box-context/score.py`, `ANSWERS`).
   - Each configuration runs three times. A threshold passes on the median, and regressions must be zero in every run.
     Each of a small and a large model must pass on its own. The small model is enough if it stays within 10 points of
     the large one.
   - A pilot (P) comes before the App and the product's loop: five varied projects, the baseline, the model's plan and
     the model's plan corrected. The work goes on only if the model's plan does at least as well, with no regression.
   - Once the gate passes, the planner replaces the per-unit task, and with an engine configured the App offers the
     model's plan by default. The CI reader's binding rules are removed only where the measure shows the plan does at
     least as well. The baseline plan stays complete.

## Alternatives considered

- Fix each hand-written rule, as the review's minimal plan does. This is kept for what both paths need: a non-fatal
  APT failure, truthful test outcomes, a report for each item. Beyond that, every new project shape would need one more
  rule.
- List every CI command: it mixes release jobs with development. Install a fixed list: it misses what a project needs.
- Keep the per-unit `commands` task and add a plan to it. Rejected: `module_commands` already describes a module
  as a whole, and two tasks would read the same evidence.
- A third task beside `commands` and `runnable`, for the plan or for commands no file declares. Rejected for the same
  reason: the per-unit task proposes those on a unit's last call, and the planner rests an item on project places.
- Ask the per-unit task only for the modules a selection lets through: rejected by the owner's rule of 12 December
  2026. It saves calls, and pays for them with commands lost on a wrong judgement. The planner does select first
  (point 2), and F5 measures it.
- No selection at all: rejected; starts given for libraries and support units lower the cleanliness of what the
  dynamic step runs.
- Alizer to choose the modules: rejected
  ([Do not use Alizer to choose the modules to start and observe](2026-12-05-do-not-use-alizer-to-choose-modules.md)).
- Give the model the paths of whole files to choose from (v5): groups of needs were lost to the read budget.
- A per-file cap on README files, or a list of the documents that matter: rejected; only the call's limit applies, and
  the model asks.
- Let the model run commands itself to probe. Rejected: the no-tool rule exists to keep a harness with a tool away from
  the project's text, and project code runs only in Kiri.
- Approve the whole loop once, every revision included. Rejected: a revision can bring a command the person has never
  read.
- Promote on the larger model's result alone. Rejected: each of a small and a large model must pass on its own.

## Consequences

- The model's role becomes measurable: a plan either brings a module to ready in Kiri or it does not.
- Once F4 lands, the loop adds model calls and Kiri passes to an analysis that asks to run, three rounds at a time;
  each batch reports its cost, and only the person starts another.
- Injected instructions can still shape a plan. They reach only Kiri, behind the egress proxy and host approvals, after
  a person has read the exact text.
- Until F5 two tasks share the name `commands` and its record: the per-unit one (`commands.VERSION`) and the planner
  (`module_commands.VERSION`). `runnable` reads the planner's command nodes (`module_commands._nodes`).
- The per-unit task makes more calls than a selection made first: it asks every unit with indexed files, so a wrong
  judgement of `runnable` costs it no command. It costs the planner that module's plan, never a command the pre-map
  declares (`module_commands.merged` only adds to the pre-map record). `runnable`'s record also classifies modules in
  the map (`visual.build_envelope`).
- The selection gate has been measured only on a selection before the per-module task (`benchmarks/box-context`,
  `ask.py`, run `C`), with `runnable` at version 6 (6 December 2026): Sonnet passes (34 of 36 labelled units kept, the
  others from 50 to 16, no project loses a start); Haiku fails (30 of 36 kept, starts lost in `czkawka` and
  `otel-demo`). The selection after the per-unit task has no measure.
- The phases replace these clauses when they land, and until then they hold. The benchmark's correction changes none of
  them: it runs only in `benchmarks/module-runtime`, behind a flag that stands for the person.
  - F3 and F4, since revisions run inside the perimeter of an approved plan: rule 3 of
    [Separate a model proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md),
    the re-selection clauses of
    [Verify only selected suites before application starts](2026-12-21-verify-only-selected-suites-before-application-starts.md)
    and [Keep each stated command as a log](2026-12-12-keep-each-stated-command-as-a-log-with-its-source-and-author-and-trust-only-what-the-person-approved.md).
  - F5, since the planner then replaces the per-unit task: the input rules of
    [Let the commands model choose from an index of files what it reads](2026-12-04-let-the-commands-model-choose-from-an-index-what-it-reads.md),
    which hold for the per-unit task.
  - F5 also changes the "Command discovery" row of the [AI touchpoints](../architecture/services/ai-touchpoints.md):
    input, masked evidence and masked report tails; output, plan revisions; checks, schema, citations and vocabulary;
    with no engine, the baseline plan.

## Evidence

- [Implementation plan and state of the review findings](../plans/avvio-guidato-dal-modello.md)
- [Module runtime benchmark](../../benchmarks/module-runtime/README.md), «Decision rule» and «Correction rounds»
- [Three paired trials on 23 December 2026](../../benchmarks/minimum-product/pilot.md#d193-on-23-december-2026).
  The planner stays opt-in. Ten of 15 assisted visits fell back to the base plan.
- [Starts and tests, `module_commands` v6](../../benchmarks/box-context/starts-and-tests.md), «Decision rule» and
  «Result»
- [Module text](../../benchmarks/box-context/module-text.md) and
  [command nodes](../../benchmarks/box-context/command-nodes.md)
- [`tests/test_module_commands.py`](../../tests/test_module_commands.py),
  [`tests/test_planner_context.py`](../../tests/test_planner_context.py),
  [`tests/test_corpus_correction.py`](../../tests/test_corpus_correction.py),
  [`tests/test_ci_prerequisites.py`](../../tests/test_ci_prerequisites.py),
  [`tests/test_box_runnable.py`](../../tests/test_box_runnable.py)
- [`daodan/core/delegated_tasks/README.md`](../../daodan/core/delegated_tasks/README.md), «The `commands` task» and
  «The `runnable` task»
- [AI touchpoints](../architecture/services/ai-touchpoints.md)

## Related

- [Separate a model proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
- [Explore programmatically first, and let a model act only on the gaps through a closed-schema channel](2026-12-09-explore-programmatically-first-and-let-a-model-act-only-on-the-gaps.md)
- [Classify modules with `runnable` v10 on the canonical module taxonomy](2026-12-09-classify-modules-with-runnable-v10-on-the-canonical-taxonomy.md)
- [Run a selected Codex in a read-only sandbox](2026-12-14-run-a-selected-codex-in-a-read-only-sandbox.md)
- [Keep a person's approvals on their computer, and never rewrite an author in the `.daodan`](2026-12-12-keep-a-persons-approvals-on-their-computer-and-never-rewrite-an-author-in-the-daodan.md)
- [Scope host decisions and waiting to one analysis](2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md)
- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Leave no project file out for its name; mask secrets with Daodan's engine, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
- [Take programmatic commands from four sources, and give launch files to the model as command nodes](2026-12-18-take-programmatic-commands-from-four-sources.md)
- [Do not use Alizer to choose the modules to start and observe](2026-12-05-do-not-use-alizer-to-choose-modules.md)
- [Preserve technical module identity across nested builds](2026-12-21-preserve-technical-module-identity-across-nested-builds.md)
