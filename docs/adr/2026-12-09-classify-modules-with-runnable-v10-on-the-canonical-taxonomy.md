# Classify modules with `runnable` v10 on the canonical module taxonomy

- **Status:** Accepted
- **Date:** 2026-12-09

## Context

`runnable` answered a scalar `type` for each module. The owner's rule of 7 December separated product modules from
support units that never start, and the canonical taxonomy (`daodan/core/module_taxonomy.py`: `category`, `kind`,
`surfaces`, `runnable`) replaced the scalar type. Each new instruction was measured against one gate, written before
each run: on the same saved static input of the 13 cases, two sequential runs per model, every call answered, with
both Sonnet and Haiku, at least 90% of the relevant modules kept (65 of 72) and none fewer than version 5 (from v9 on,
also version 8): 68 of 72. Agreement with the corpus references was reported, not decided on.

| Version | Change | Sonnet: relevant, irrelevant passed | Haiku: relevant, irrelevant passed | Gate |
| --- | --- | --- | --- | --- |
| v7 | support kinds | 68/72, 29/98 | 67/72, 29/98 | fails (Haiku) |
| v8 | `workspace` defined | 68/72, 36/98 | 68/72, 45/98 | passes |
| v9 | orthogonal taxonomy | 65/72, 10/98 | 66/72, 15/98 | fails |
| v10 | product CLI vs internal scripts; `app` surfaces from manifest and description | 68/72, 5/98 | 67/72, 16/98 | Sonnet passes, Haiku one short |
| v11 | `cli` unbound from entries; `runnable` true on null | 68/72, 8/98 | 66/72, 15/98 | Sonnet passes, Haiku two short |

## Decision

`runnable` v10 is the version on `develop` (`runnable.VERSION`, `runnable.SYSTEM`): every unit gets `category`,
`kind`, `surfaces`, `runnable` and `description` on the canonical taxonomy, with no `engine` kind; a package that
exposes a product command line is `cli` and starts, even when it is also imported as a library. It keeps all relevant
modules with Sonnet, passes the fewest irrelevant ones, and agrees with the references at least as often as any other
version (81 of 104 with Sonnet). No further instruction tuning on these 13 static cases.

## Alternatives considered

- v8, with the scalar `type`: passed, but lets 36 to 45 irrelevant modules through and has no canonical taxonomy.
- v9: lost `python-semver`, a library with a user command line, with both models.
- v11, the last attempt: worse than v10 on both models.
- Changing the `python-semver` reference instead of the instruction: rejected; a product's command line starts (the
  owner's rule of 5 December 2026).

## Consequences

- With Haiku v10 misses the gate by one unit: `zls`, whose static row is empty without the container (`build.zig`
  does not run).
- Measured on static records only: after the decision to use only Kiri, the native benchmark engine stopped before
  starting a sandbox.
- A verdict that contradicts the taxonomy keeps the model's words, with the gap `box_module_inconsistent`.

## Evidence

- [`benchmarks/box-context/runnable-taxonomy.md`](../../benchmarks/box-context/runnable-taxonomy.md) and the
  files `results/selection-v*.json` beside it
- [Step 04 · `find_modules`](../architecture/steps/04-find-modules.md), «Canonical module taxonomy (`module_taxonomy.py`)»
- [`tests/test_box_runnable.py`](../../tests/test_box_runnable.py)

## Related

- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
- [Let the model plan each module's environment and start, and correct the plan from Kiri's report](2026-12-18-let-the-model-plan-each-modules-environment-and-start-and-correct-it-from-kiris-report.md)
- [Make each build unit a module, keep loose files in one virtual module, and classify modules on four orthogonal axes with a deterministic key](2026-12-12-make-each-build-unit-a-module-and-classify-modules-on-four-orthogonal-axes-with-a-deterministic-key.md)
