# Try a module's start whatever its tests say, and call it not verified

- **Status:** Accepted
- **Date:** 2026-12-18

## Context

A module's run checked its environment, built, ran the module's required tests and then started the app. A failed
test stopped the start, and a module whose start is an image was not started at all where it had a required test,
because the image cannot run it (`module_tests_need_image_runner`).

The pilot of `benchmarks/module-runtime` on 18 December 2026
([run 50343247474](https://github.com/acaprino/daodan/actions/runs/50343247474), develop `e161e0ad`, five projects,
three repetitions of the base and of two models) shows what the rule costs:

- **Healthchecks.** The base starts its Compose image and it is ready, in every repetition. The larger model finds
  the test the CI runs (`manage.py test`) in three repetitions of three, the test becomes a required test of the
  folder, and the image is no longer started: ready in none of three.
- **NormCap.** Its pytest suite exits with code 1 in Kiri, and the start is never tried, in every run.
- **Paperless-ngx.** Two of the three suites of `src-ui` fail, and its start is never tried; its Dockerfile image is
  not started either.
- **LLDAP.** Its Dockerfile image is not started.

Four of five projects have a start that no run tries. A test the model rightly finds takes away a start that worked.
The same gap is in `benchmarks/ui-flows-auth/measure.json`.

The owner chose on 18 December 2026: the start is tried, and the module stays not verified.

## Decision

- **A test stops nothing.** Every required test still runs before the start and prints its exit code
  (`module_runtime.test_lines`). The start waits for the environment check and the build only
  (`module_runtime.voices`).
- **A failed test is said on the test.** One gap per failed test, as before: `module_test_failed`,
  `module_test_unresolved` or `memory_limit_reached`. The start has a gap only where it fails itself.
- **A module that started without every test passed is `not_verified`.** The state existed for a suite that ran no
  test. It now covers a failed test and a test with no runner too (`module_runtime.STARTED` names the two states of
  a module that started).
- **An image is started without the module's tests.** They are `not_run`, and the gap
  `module_tests_need_image_runner` says why (`runner._build_images`, `runner.run_processes`).
- **The benchmark counts them apart.** `kiri-corpus.csv` has `avviati_non_verificati`, and a project whose started
  modules are all not verified has the outcome `avviato_non_verificato`. `pronti` keeps its meaning.

Decision rule, written before the measure: on the next pilot at the same project commits, Healthchecks is started
(`ready` or `not_verified`) in every repetition of every arm, no project has fewer `ready` modules than in run
50343247474, and the starts of NormCap, of Paperless-ngx's `src-ui` and of the images are tried (a `start` voice that
is not `not_run`). Whether they become ready is the measure, not the rule.

## Alternatives considered

- Starting only an image whose tests cannot run, and still stopping a process after a failed test: NormCap and
  Paperless-ngx would stay untried.
- Keeping the rule and asking the model to leave tests out of a folder with an image: the model would hide a test it
  found, to keep a start.
- Running the module's tests inside the image: an image holds the app, seldom its test dependencies, and Daodan
  does not change a project's image.

## Consequences

- A start runs in a module whose tests fail. It runs in the same container, with the same approvals.
- Values a person selected for a start (`file_env`, `secret_env`) reach it after a failed test too. The tests still
  run before, in the phase that does not have them (`before_start`), and a failed build still stops the start.
- The correction of the benchmark still ends only where every test passed (`correction.py`): a module that is
  `not_verified` goes back to the model.
- The App says «Avvio non riuscito» for every state but `ready` (`viewer/app/notices.ts`), so a module that started
  not verified reads as not started there. Its pages are built files: the change waits for a rebuild.
- Not measured yet: the pilot costs, and starts only by hand.

## Evidence

- [`tests/test_codebase_map_dynamic_app.py`](../../tests/test_codebase_map_dynamic_app.py),
  [`tests/test_review_regressions.py`](../../tests/test_review_regressions.py),
  [`tests/test_module_runtime_report.py`](../../tests/test_module_runtime_report.py)
- [`benchmarks/module-runtime/README.md`](../../benchmarks/module-runtime/README.md)

## Related

- [Module preparation and start](../specs/module-preparation-and-start.md)
- [Let the model plan each module's environment and start, and correct the plan from Kiri's report](2026-12-18-let-the-model-plan-each-modules-environment-and-start-and-correct-it-from-kiris-report.md)
- [Take programmatic commands from four sources, and give launch files to the model as command nodes](2026-12-18-take-programmatic-commands-from-four-sources.md)
