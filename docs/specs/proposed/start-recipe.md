# Start recipe

[← Module preparation and start](../module-preparation-and-start.md) · [Specifications](../README.md#proposed) · [Plan (Italian)](../../plans/ricetta-avvio.md)

**Proposed. No code carries it yet.** The [decision](../../adr/2026-12-23-build-a-start-recipe-before-every-start-and-record-its-prediction.md)
gives the reasons. This page says how the module works, and becomes part of
[Module preparation and start](../module-preparation-and-start.md) when the code arrives.

**Example.** The [shop](../../overview/what-is-daodan.md)'s web app has a Dockerfile with no `EXPOSE`, built on a base
image. Before building, Daodan says «to verify: the port; the built image will tell». If the image exposes 8080, the
app starts and the record keeps the prediction with the success. If it exposes nothing, the record keeps the same
prediction with the cause `image_port_missing`, and says that no process was launched.

## How a start works with the recipe

1. **Choose.** The person's choices select the starts, as today.
2. **Describe.** `recipe.py` builds one recipe per selected start from the plan (`app.plan`) and what was resolved beside
   it (`runner.beside`). It reads no project file and runs nothing.
3. **Predict.** The recipe gets its state and reasons. The prediction is written before any image is built.
4. **Run.** The executor works as today and does not read the recipe.
5. **Record.** The outcome is written with the identifier of the prediction.

Step 4 changes only with the integration (PR 1B): the executor then receives the recipe and gathers nothing the recipe
already holds.

## The eight parts

| Part | Holds | Comes from |
|---|---|---|
| Command or image | arguments, or Dockerfile, context and target | the `starts` entry |
| Port | number, or none | the `starts` entry |
| Variables | names, each with the chosen source, or none chosen | `dynamic.variables_of` |
| Files | paths and what asks for them | Compose binds, the chosen `.env` files |
| Services | names and the file that declares them | `dynamic.service_plans`, the Compose entry |
| Sources | for each fact above, the declaring file or the person | the same records |
| Missing requirements | the reasons of `incomplete` | the checks below |
| Success criterion | HTTP answer, open port, window, clean exit or live process | the rules of [start and readiness](../module-preparation-and-start.md#4-start-and-readiness) |

## The three states

`incomplete` wins over `to_verify`, which wins over `ready`. A recipe keeps all its reasons, not only the first.

### Incomplete

Only checks that already stop a start today, and only when the fact is known before building. The recipe adds no new block.

| Reason | Today |
|---|---|
| The runner has no preparation | `start_runner_not_supported` |
| The build the start needs is not declared | `build_command_missing` |
| The start states a surface Daodan does not run | `ui_execution_deferred:<surface>` |
| Private settings cannot be isolated, or no longer match the choice | the plan's `beside.unavailable` |
| A variable the person chose to supply has no value | found after the images are built, and it stops every start of that run |

**Example.** The person says they will write `DB_PASSWORD` for the shop's API and never does. The recipe says
«incomplete: `DB_PASSWORD`, chosen from the person, has no value». The run stops as it does today. The record now shows
that the cause was known before the build.

### To verify

| What is uncertain | What settles it |
|---|---|
| The port of an image with no declared port | the ports of the built image |
| The port of a web process with no declared port | the listener that belongs to the started process |
| Whether an untyped command serves the web | a listener, a clean exit or a live process at the deadline |
| A variable whose CI sources disagree, so none is chosen | the outcome of the start, with the variable's name in the reason |
| A declared service the plan could not resolve | the outcome of the start without it |

A new row enters only with both columns filled.

**Example.** Two steps of the shop's CI give `LOG_FORMAT` two different values, and Daodan chooses neither. The recipe says
«to verify: `LOG_FORMAT` has two sources that disagree; the start without it will tell». It does not say the variable
is required.

### Ready

Every applicable check passed and nothing above applies. It does not promise success: Daodan holds no list of the
variables a program reads, so a missing one that no source names cannot be flagged.

## The record

`dynamic-runs/app/attempts.jsonl`, one JSON object per line, only added to, as `container-runs.jsonl` already is. Each attempt has two rows.

| Row | Written | Fields |
|---|---|---|
| `predicted` | before the kept result is looked up and before any build | `attempt`, `at`, snapshot digest, `root`, `declared_in`, source of the choice, recipe, state, reasons |
| `ended` | when the run returns | `attempt`, `state` as Daodan returned it, `stopped_at`, `causes`, `reused`, `launched` |

- `stopped_at` is one of `plan`, `preparation`, `build`, `launch`, `readiness`, `verification`.
- `causes` are gap kinds and paths. The text of a gap (`detail`) is left out: it can quote the project's output.
- A `predicted` row with no `ended` row is an interrupted run.
- A run that fails with an exception still writes its `ended` rows, with the cause `explore_failed`.
- Retries the executor makes inside one run belong to the same attempt. A new run is a new attempt.
- A failure to write the record is logged and never changes the run.

A variable is stored as its name, its source and whether it has a value. Its value is never stored, nor a hash of it.
Command arguments can carry a secret that no detector recognises, so the record keeps the runner and the declaring file
and leaves the arguments out.

## Reading the record

| | Started | Failed | No conclusive outcome |
|---|---|---|---|
| **Ready** | as predicted | a requirement the preparation missed | look at the run |
| **To verify** | the check may be superfluous | the uncertainty was real, or another cause | look at the run |
| **Incomplete** | the prediction was wrong | as predicted | look at the run |

- **Started**: a state in `module_runtime.STARTED`. It includes `not_verified`: a failed check does not mean the program did
  not start.
- **Failed**: Daodan did not bring the program up and the cause is known. A start the plan refused is here, with
  `stopped_at: plan`.
- **No conclusive outcome**: an interrupted run, a run with no container engine, or a start never tried because another
  one stopped the shared run.
- Kept results (`reused`) are counted apart and stay out of the table.
- Causes outside the recipe, such as an unreachable host or an unavailable service, are listed apart from the others.
- An attempt with several reasons counts once in the total and once under each reason. Every count also says how many
  distinct projects it covers.

## What does not change

With the same data and choices: the selected starts, the effective commands, the execution checks and the outcomes.
The recipe enters neither `planned` nor the key of the kept result, and no program is started a second time.
