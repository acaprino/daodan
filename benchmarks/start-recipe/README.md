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

### 23 December 2026, Daodan `0f22be9b`

Base group of the five-project pilot and Bank of Anthos, one repetition, six machines, 22 minutes. Nothing was
interrupted, refused by the plan or taken from a kept result.

```
uv run --with 'modal[api-proxy-support]' python benchmarks/module-runtime/pilot.py --out <folder> --groups base-1 \
  --only normcap,healthchecks,paperless-ngx,alacritty,lldap,bank-of-anthos
```

| | Started | Failed | Inconclusive |
| --- | --- | --- | --- |
| `ready` | 2 (2 projects) | 0 | 0 |
| `to_verify` | 2 (2 projects) | 15 (2 projects) | 0 |
| `incomplete` | 0 | 0 | 0 |

`to_verify` holds 17 of the 19 starts. The 15 failures belong to Bank of Anthos (11) and lldap (4). Read one by one
against the output and the reference of each case in `examples/`:

| Cause | Starts | Which |
| --- | --- | --- |
| The port is only in the Kubernetes manifests | 3 | `frontend`, `contacts`, `userservice` |
| `VERSION` is missing, the first variable the program checks | 3 | `balancereader`, `ledgerwriter`, `ledgermonolith` |
| The database password is missing | 2 | `accounts-db`, `ledger-db` |
| It serves nothing: a test suite and a traffic generator | 2 | `ui-tests`, `loadgenerator` |
| The command lacks its arguments | 3 | lldap `server`, `set-password`, `migration-tool` |
| The project's `pom.xml` names a class that does not exist | 1 | `transactionhistory` |
| The proxy of the run refused a download of the image build | 1 | lldap's `Dockerfile` |

**The rule.** Cases 1 and 2 do not appear. Case 3 does: `image_port` stopped 5 starts and is the only reason that
stopped any. It names the Kubernetes manifests as the source to look at. All 5 are in one project, and 2 of them serve
nothing, so the measure does not say how common the case is.

**What the tables do not say.**

- The recipe foresaw none of the missing variables: no Bank of Anthos start lists one, so none is `incomplete`.
- The port of the images in the manifests is already read for the map (`profile_flows.deployment`), and no start uses it.
- Both profile sources lost every ConfigMap of the project (`source_unavailable`). The secret check withholds the whole
  answer when one value is a connection address with a password: the match runs past the end of the value and into the
  JSON around it. An invented ConfigMap with one such address reproduces it.
- The three lldap commands count as «external cause» for the refused download of another start of the same run. They
  stopped for their arguments.

### 24 December 2026, the frontend of Bank of Anthos with the file a person supplies

[supplied.py](supplied.py) makes the choices a person makes in the App, over the image start of `src/frontend`, and asks the
run as the App does: `/` must answer and is visited. Daodan `73d21d4f`, one VM, 286 seconds,
[the result](results/bank-of-anthos-frontend.json). The command is at the top of the script.

| Choices | Foreseen | Outcome |
| --- | --- | --- |
| `/tmp/.ssh/publickey` from the project's demo Secret, `PUB_KEY_PATH` and the three ledger addresses from the manifests | `to_verify` | No answer on port 8080 in 90 seconds |
| The same and `ENABLE_TRACING=false` | `to_verify` | HTTP 200 on `/`, port 8080, 3 pages visited, 6 controls pressed |

- **The file and the port are enough to go past the first stop.** The request to `metadata.google.internal` comes in
  `frontend.py` after the line that opens the key, so the key was read in both tries. The port comes from `skaffold.yaml`.
- **`ENABLE_TRACING` is what stopped the first try**: it is the only choice that changes. With `true`, the value of the
  manifests, the program sets up Google Cloud Trace at its start. The exact error is not known, because the run kept no
  output of the program.
- **An open port proves little.** An earlier run of the same day asked for the port alone and said «ready» with
  `ENABLE_TRACING=true`: gunicorn opens the port before it loads the program. The App asks a web start for an answer.

**Two faults found, corrected after this run.** Tests cover both corrections. This run was not repeated, so its result
still shows them.

- The gap of an image start that did not answer ended without the output of its container («readiness check failed on
  port 8080 after 90 s: »), so the person did not learn why. It now ends with the last lines the program printed,
  as does the gap of a start whose port never opens.
- The address of the start read `http://localhost:[src/ledgermonolith/init/ledgermonolith.env:PORT]/` and `port` was
  empty when it started: that tracked file gives `PORT` the same value, and every value of a tracked `.env` file is
  masked. A start's own address now keeps the port its plan showed.

## Limits

- The start of the frontend ran alone. What a signed-in customer sees needs the other services.
- The projects of the pilot are a first look, not an estimate for every project.
- `ready` and failed has two readings: a cause Daodan could have known, and a variable that only the code of the program
  names. A person reads those runs one by one.
- The external kinds are those of the whole run, which can hold several starts.
