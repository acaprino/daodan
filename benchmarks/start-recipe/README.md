# Start predictions and their outcomes

## Question

Does what Daodan says of a start before running it match how the start ends? Which start fails for a cause that was
already known?

## Component

The [start recipe](../../docs/specs/module-preparation-and-start.md#the-start-recipe), `daodan/core/dynamic/recipe.py`,
and its record `dynamic-runs/app/attempts.jsonl`.

## Method

[summary.py](summary.py) reads the records and prints three tables. The analyses made in the App fill the record at no
extra cost. It is in the working folder of each project's analysis. A run of [`module-runtime`](../module-runtime/README.md)
puts the same rows in its shards, under `attempts`.

```
python -B benchmarks/start-recipe/summary.py shop=<folder>/dynamic-runs/app/attempts.jsonl
python -B benchmarks/start-recipe/summary.py <folder of a module-runtime run>/kiri-corpus-*.json
```

**Prediction against outcome.** Every attempt counts once.

| | Started | Failed | Inconclusive |
| --- | --- | --- | --- |
| `ready` | as predicted | a requirement the preparation missed | look at the run |
| `to_verify` | the check may be superfluous | the uncertainty was real, or another cause | look at the run |
| `incomplete` | the prediction was wrong | as predicted | look at the run |

- **Started**: a state in `module_runtime.STARTED`. It includes `not_verified`: a failed check does not mean that the
  program did not start.
- **Failed**: the record says where the start stopped. A start the plan refused is here.
- **Inconclusive**: an interrupted run, or a run that says nothing of that start.
- Kept results (`reused`) are counted apart and enter no table.

**Example.** The shop's API is `to_verify` for its port, and the built image exposes none: it counts under `to_verify`
and «failed», and under the reason `image_port` as «stopped by it». If instead the build could not reach the registry, the
reason `image_port` gets «external cause»: the doubt about the port was never put to the test.

**By reason.** An attempt with several reasons counts once under each. «Stopped by it» needs the gap that confirms the
doubt. A doubt about a variable or a companion has no such gap: a start that fails after its launch is «unknown» for it,
because the exit does not say whether the missing variable caused it.

**By cause.** Where the failed attempts stopped, their gap kinds, and the external kinds the same run said.

Every figure comes with the number of distinct projects. [Tests](../../tests/test_start_recipe_summary.py) cover the
counting.

## Decision rule

Written on 23 December 2026, before any measure. The first case that appears decides, in this order:

1. `incomplete` and started, even once: the prediction is wrong and is corrected before anything else uses it.
2. `ready` and failed for a cause that was already knowable: start from the cause present in most distinct projects.
3. `to_verify` and stopped by its own reason: start from the reason present in most distinct projects. It names the
   information to look for first, and so the source to add.
4. `to_verify` and always started: the check may be superfluous, and the owner decides whether to remove it.

External causes, such as a remote service that is down, do not count. If no case points elsewhere, the
[plan](../../docs/plans/ricetta-avvio.md) goes on with PR 1B.

## Result

None yet. The first measure proposed is the base group of the five-project pilot, one repetition, and Bank of Anthos. It
runs on Modal and starts only when the owner asks for it.

## Limits

- The projects of the pilot are a first look, not an estimate for every project.
- `ready` and failed has two readings: a cause Daodan could have known, and a variable that only the code of the program
  names. A person reads those runs one by one.
- The external kinds are those of the whole run, which can hold several starts.
