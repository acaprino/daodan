# Verify only selected suites before application starts

- **Status:** Accepted
- **Date:** 2026-12-21

## Context

The observer measures calls. The application launcher prepares a module and
can check its tests in that environment. Reconstructing the checks from the
whole project lets an unselected script run and affect an otherwise successful
start. New commands can also appear after a person has approved a selection.

## Decision

[Step 7](../architecture/steps/07-run-and-observe.md) plans the alternatives
in `dynamic-runs/offered.json`. Planning alone starts no suites or applications.
Project commands run inside Kiri with the analysis's network policy.

| Mode | Work requested |
| --- | --- |
| `none` | Skip execution and record `step.skipped` with the cause. No outcome or missing-observation gap. |
| `preselected` | The first eligible alternative per slot, in user, CI, project and convention order. Exclude every unconfirmed proposal. |
| `chosen` (default) | Replay the saved local selection. When no locally approved selection exists use preselection. An explicit empty list stays empty. |

The App remembers the execution switch on the repository screen.
MCP and `snapshot.py write` can request `none` or `preselected`. The App's
`/api/app/run` accepts a single decision. A fresh Yes covers every eligible
suite, each named Dockerfile test stage and one start per folder, including
services without a browser. `dynamic.all_commands` checks the current offers
and applies the reviewed alternatives and variable sources. A submitted list
that misses an eligible command requires a fresh review. No clears the stored
approval and requests `none`. Either decision starts a pass through
`engine_pass.engine_command`.

`commands.choose` saves the concrete list. `commands.chosen` checks its
fingerprint against the local approvals for that project. An author's name
alone confers no authority. Retry replays only the matches found by
`dynamic.picked`. A new eligible command stays out. Choosing an exact proposal
allows that invocation without changing its grade. Changed proposal arguments
require a new selection.

**Example.** Cedar runs two test variants from one CI step. The reviewer
selects the second. Both the recorder and the check before startup receive
only that variant.

`dynamic.run` passes the selected observer suites to `app.plan` for the
launcher. `module_runtime.tests` checks folder, runner, source and declaration
and matches the arguments of explicit commands. An observer can also supply
an invocation for a declaration without one. Independent
declarations remain independent. Verification takes place in the prepared
module. A failing check leaves the start eligible and the module unverified.
The test step's variables stay out of the default launch environment. A person
can select a CI profile explicitly.

## Alternatives considered

- Reapproving every replay prevents unattended reuse of a local choice.
- Adding new defaults during retry extends approval to unseen commands.
- Reusing an observer's receipt would require proof of the same runtime,
  dependencies, inputs and instrumentation in the module.
- Blocking startup on a test assertion loses independent runtime evidence.

## Consequences

Selected tests may run twice. A nested pytest declaration in the scope of
another suite has no independent run and gets a gap. Parent collection
remains unproven until observed. A missing chosen command produces
`chosen_command_gone` and a failed item. Other completed work can yield a
partial result.

A new pass can reuse fresh static work. Each revision keeps step and action
results in `analyses.config_json.pipeline`, including `requested` separately
from `total`, `partial` or `none`. A completed suite with a failed assertion
still ran. A timeout is incomplete. An app lists checks by declaration,
state and available exit code. The graph has its own verdict and can remain
usable even if observation fails.

## Evidence

- [Shared CI sites and ambiguous Python invocations](../../tests/test_findings_selection.py)
The same scope applies to preparation. A test with no declaration has
no implicit CI steps. Unbound system packages from the project root
can be offered to a nested module. They require an explicit selection
for that module. Suite bindings, unresolved platform or job conditions,
project installs, scripts and model suggestions keep their local scope.
The `commands` task names proposals by the command, launch parameters,
folder and citation. Reordering unrelated suggestions leaves a choice intact.
Earlier position-based identifiers need a fresh choice.

- [Selection and real Kiri checks](../../tests/test_findings_selection.py)
- [Module verification, launch and private inputs](../../tests/test_codebase_map_dynamic_app.py)
- [Local approvals](../../tests/test_codebase_map_commands.py) and [observer selection](../../tests/test_codebase_map_dynamic.py)
- [CLI modes](../../tests/test_codebase_map_pipeline.py) and [detached passes](../../tests/test_codebase_map_resolve_edges.py)
- [Revision history](../../tests/test_codebase_map_app.py) and [outcomes](../../tests/test_codebase_map_plan.py)

## Related

- [Try a module's start whatever its tests say](2026-12-18-try-a-modules-start-whatever-its-tests-say.md)
- [Keep each stated command as a log, with its source and author, and trust only what the person approved](2026-12-12-keep-each-stated-command-as-a-log-with-its-source-and-author-and-trust-only-what-the-person-approved.md)
- [Keep a person's approvals on their computer, and never rewrite an author in the `.daodan`](2026-12-12-keep-a-persons-approvals-on-their-computer-and-never-rewrite-an-author-in-the-daodan.md)
- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Run independent checks within the selected analysis steps](2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md)
- [Compute the plan on each call and share it across the App, MCP and the CLI](2026-11-25-compute-the-plan-on-each-call-and-share-it-across-surfaces.md)
- [Let the model plan each module's environment and start, and correct the plan from Kiri's report](2026-12-18-let-the-model-plan-each-modules-environment-and-start-and-correct-it-from-kiris-report.md)
