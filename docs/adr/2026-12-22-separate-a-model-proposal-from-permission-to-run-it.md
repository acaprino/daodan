# Separate a model proposal from permission to run it

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

Daodan asks a model where no reader can decide: which modules start and what they are (`runnable`), how a module
starts and runs its tests (`commands`), which user interfaces a project has (`daodan.ui`), module proposals, link
rules, names in the system map. A model's answer can be wrong or invented. Code that rewrites it to fit a rule hides
what the model said; code that promotes it makes a guess look like a fact; and a rule in code that decides in the
model's place is a hand-written rule on the shape of the projects it was written on.

## Decision

The owner's rule: the code decides nothing it asks the model; the model's word stands; only a person confirms.

1. **Code gathers what it can state for certain**, running nothing of the project: manifests, folders, languages,
   tools, technologies, entries, the pre-map's starts, the names of command nodes (`runnable.given`,
   `commands.given`).
2. **The model judges.** Code keeps the answer in shape only: the task's JSON Schema, then `check` against the project
   (a cited line must hold the cited text, a proposal must rest on existing places, an answer for a module the project
   does not have is dropped), each drop a gap with its reason (`delegated_tasks`). Code never rewrites a verdict: an
   answer that contradicts the module taxonomy keeps its words and raises the gap `box_module_inconsistent`
   (`runnable.check`, `module_taxonomy.validate_module_classification`). Where there is no verdict, the module stays in
   (`runnable.units`).
3. **Only a person confirms.** A proposed module stays `proposed` and `inferred`
   (`module_records.validate_modules`). UI targets can yield proposed starts.
   Commands from the model enter as `proposto` and stay out of `dynamic.preselected`.
   Neither a successful check nor a successful run changes the grade.
4. **A selection governs execution.** A person can select the exact proposal in the App.
   The selected pass in Kiri can run it. A local retry can reuse the matching choice
   (`commands.chosen`, `dynamic.picked`, `dynamic._same`). A replacement with different
   arguments needs a fresh selection. The observer matches the arguments again when taking
   runs from the combined plan, including CI variants at a shared file location.
   The default plans for MCP and `snapshot.py write`
   exclude unconfirmed proposals. Only explicit confirmation (`commands.confirm`)
   adds a statement by the person with the original proposer preserved. Confirmation
   alone starts no pass and grants no network permission.


## Alternatives considered

- Rules in code that decide whether a module starts from its stack: rejected; they fit the projects they were written
  on.
- Correcting an inconsistent answer to the nearest valid one: rejected; it hides the model's error.
- Promoting an answer that passes `check`: rejected; a check proves a citation, not that the command or the
  classification is right.

## Consequences

- Results depend on the model; checks catch invented citations, not wrong judgements.
- Without an engine the tasks are `stub` and only the programmatic results remain.
- Places where model output still reaches the map or the project file without its mark, or as `confirmed`, are listed
  in [AI touchpoints](../architecture/services/ai-touchpoints.md), «Contract departures».

## Evidence

- [Cargo member choices and unchanged defaults](../../tests/test_codebase_map_dynamic_rust.py)
- [Switching between CI variants on the same line](../../tests/test_codebase_map_dynamic.py)
- [Pinned suite selection in Kiri](../../benchmarks/module-runtime/README.md#checking-an-explicit-suite-selection)
- [`daodan/core/delegated_tasks/README.md`](../../daodan/core/delegated_tasks/README.md)
- [AI touchpoints](../architecture/services/ai-touchpoints.md)
- [`benchmarks/box-context/starts-and-tests.md`](../../benchmarks/box-context/starts-and-tests.md)
- [`tests/test_box_runnable.py`](../../tests/test_box_runnable.py),
  [`tests/test_codebase_map_commands.py`](../../tests/test_codebase_map_commands.py)

## Related

- [Verify only selected suites before application starts](2026-12-21-verify-only-selected-suites-before-application-starts.md)
- [Call every model through Mukade CLI and discover harnesses with Vago CLI](2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md)
- [Let the model plan each module's environment and start, and correct the plan from Kiri's report](2026-12-18-let-the-model-plan-each-modules-environment-and-start-and-correct-it-from-kiris-report.md)
- [Classify modules with `runnable` v10 on the canonical module taxonomy](2026-12-09-classify-modules-with-runnable-v10-on-the-canonical-taxonomy.md)
- [Preserve technical module identity across nested builds](2026-12-21-preserve-technical-module-identity-across-nested-builds.md)
- [Keep each stated command as a log, with its source and author, and trust only what the person approved](2026-12-12-keep-each-stated-command-as-a-log-with-its-source-and-author-and-trust-only-what-the-person-approved.md)
