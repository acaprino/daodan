# Five-project Linux pilot and the separate call panel

## Baseline at a6e1af6b8

Use the [frozen D07.1 commands and counting rules](../module-runtime/README.md#d071--base-pilot-targets-before-execution).
The [five records](results/pilot-base.jsonl) retain the exact Daodan and project revisions,
planned commands, phases, statuses and available times. This is the W2 baseline, before the W3 fixes.
[The first run](https://modal.com/apps/alfio-caprino/main/ap-oxq4MoDbeg4h0lDpVXHVxp)
saved four complete records. The Cloud session disconnected while Paperless was running.
Its first VM finished after 1,132.6 seconds of workload, with only partial logs available.
[Only that row was repeated](https://modal.com/apps/alfio-caprino/main/ap-U6v7ZqoA6gHaYvOZJLGCN2)
on the same revision and profile. Both logs show the same three frontend check codes
(0, 1, 1), failed frontend launch and failing backend tests. Count only the complete row.

The five recorded durations total 2,292.1 VM seconds, including 2,191.8 seconds
inside Kiri. The lost stream adds at least 1,132.6 seconds. These are workload
durations on four CPU, 16 GiB VMs. They exclude image building and do not provide
an invoiced price. There were no model requests. The launcher allowed public
hosts for these runs only.

The saved rows contain six launch or preparation gap kinds and three
further observer gap kinds. One shared Rust planning exception affected
two projects before a structured gap could be emitted. The frozen
reference still has 29 unlabelled module and command-kind pairs. None
is a success or a failure of a labelled objective.

### Required tests

One success in 15 objectives. Count each of LLDAP's five distinct server checks,
and its workspace suite once with all eight members required. An unverified
invocation or a missing command remains in the denominator.

| Project | Commands | Result and evidence |
| --- | --- | --- |
| NormCap | 10 or 5 | The root pytest run exited 1 with 398 passed, 3 failed and 13 skipped in 23.97 s. A desktop portal was unavailable. No passing quick or encompassing CI suite. |
| Healthchecks | 1 or 2 | No Django test command reached the plan. The web service has no test receipt. |
| Paperless | 3 or 4 | Root pytest exited 1 after 375 s. 3,994 passed, 143 failed, 13 skipped, one error. The run reported refused connections. |
| Paperless | 16 or 28 | Angular ran the complete unsharded suite through `npx --no ng test --watch=false`. Exit 0, 189/189 suites and 1,785/1,785 tests in 58.071 s. The separate pnpm test script failed during install. |
| Paperless | 17 or 29 | The e2e script exited 1 before Playwright. pnpm reported EPERM changing ownership under `node_modules`. |
| Alacritty | 1 or 2, 4, 5, 6 | Four objectives blocked in Rust planning by the missing language argument to `nodes_of_types`. Darwin 3 is outside Linux. |
| LLDAP | 3 with 4–11 | Cargo workspace discovered. The Rust observer hit the same language error before member verification. |
| LLDAP | 12, 13, 14, 15, 16 | No live server for the health check and four LDAP queries. No successful query or administrative shortcut. |

### Required launches

One service responded out of six required launches. Readiness alone does
not imply test coverage. The Linux pilot cannot establish Windows behavior.

| Project | Commands | Result and evidence |
| --- | --- | --- |
| NormCap | 2 or 4 | `normcap` opened a Qt window in 3 s. Five elements read, two controls. Tests failed and no successful interaction was recorded. `not_verified`. |
| Healthchecks | 6–9 | Compose (4) invokes `docker/run.sh`, which starts Gunicorn (6) at line 27. The verified listener answered at localhost port 8000 in 1 s. This proves a local response. There is no Django suite receipt. |
| Paperless | 40 | No backend launch in the plan. The consumer (41) and background workers also have no execution evidence. |
| Paperless | 21 | The selected `pnpm run start` failed during install, before serving the UI. The driver took 63 s. A second Angular declaration is an alternative. |
| Alacritty | 7 or 33 | A Cargo launch was planned, then the reader failed before execution. |
| LLDAP | 17 or 18 | The server built but `cargo run --bin lldap` lacked the required subcommand and exited 2 with usage. The separate Dockerfile build failed at line 48. The migration and password tools exited unsuccessfully and count as neither server starts nor tests. |

The pilot reported alternate declarations and separate observer attempts.
The archived records do not give individual durations for every command
or prove command discovery across all 100 declarations. No absent time
is scored as zero. See [the Rust reader repair](../module-runtime/README.md#planning-failures-exposed-by-the-base-pilot)
for the fix after this measurement.

To project one complete run or disjoint shards without raw logs,
run the [evidence reader](../module-runtime/pilot_evidence.py) over the
`base-1/kiri-corpus-0.json` reports. It rejects profile and pin changes,
overlap, missing cases and a verified start with a failed check.

```sh
python -I -B benchmarks/module-runtime/pilot_evidence.py "$work"/base-1/kiri-corpus-0.json
```

## Call plan

Use the exact [20 W1 sites](calls.tsv) and [pins](cases.tsv) from W2.
The two columns correspond to the `direct` and `dispatch` rows for each project.
Run the project's available suites inside Kiri with the corresponding recorder.
For each exercise require a recorded call at the labelled file, name and
line with a resolved implementation. Check the target against the independent
reference. The examples of virtual dispatch are open sets. Keep any new
candidate unconfirmed until reviewed. Record a missing observer, failed
restore, skipped exercise, unplaced target or absent event explicitly.
The five startup results above contribute no automatic call credit.

| Project | Observer | Direct exercise and target | Dispatch exercise and target |
| --- | --- | --- | --- |
| NormCap | Python | Exercise clipboard copy and enter `_copy` | Select a clipboard handler and capture its `copy`. A display or desktop service may be needed |
| Linkding | JavaScript | Trigger the dropdown listener and enter `removeAll` | Mount a headless element and identify its `init` method. A Python browser test alone gives no JS recorder |
| GeoLibre | JavaScript / TypeScript | Resolve the active map CRS via `getActiveMapCrs` | Invoke a search result on a map engine and locate its `fitBounds`. Desktop-only paths may require a live engine |
| Atuin | Rust Callgrind | Save history using SQLite and enter `save_raw` | Import a local fixture and identify the concrete importer's `entries` |
| Ardalis | .NET | Initialize the web application and enter `AddLoggerConfigs` | Handle contributor deletion and identify the injected `SendEmailAsync` using a test sender. Do not send email externally |
| JavaPoet | JVM | Resolve the string overload of `ClassName.get` | Render a type and record the concrete `emit` |
| Klaxon | JVM | Parse an object via `convertToJsonObject` | Serialize with a registered converter and record `canConvert` |
| Chi | Go | Look up a route via `Find` | Dispatch an in-memory request and locate the handler's `ServeHTTP` |
| cJSON | Clang Callgrind | Parse JSON via `cJSON_ParseWithOpts` | Allocate with a test hook. A libc allocation does not prove an internal target |
| TinyXML2 | Clang Callgrind | Compare XML names via `StringEqual` | Visit a child and identify its concrete `Accept`. Inlining can remove a frame |

### Counting observed calls (D07.4)

Run `modal run benchmarks/minimum-product/modal_gate.py --observed --out /path/to/results`
on a clean revision. Each of the ten pinned projects gets a fresh Kiri VM.
Use the production observer plans for the labelled languages, including conventional
test commands, with the default CI steps. Record the batch, observer, execution
status, exit codes, gaps and number of recorded sites. A failed suite may still
supply valid events. A green suite alone supplies no evidence about any call.

Keep all twenty labels, including projects with no suite. For a confirmation require
a unique labelled call, a recorded event at its exact file, one-based callee line
and zero-based byte column, and a production join to a project declaration listed in
`calls.tsv`. Review any additional target independently before giving credit.
Report missing or ambiguous sites, absent recorders, external targets and unexercised
paths separately from wrong destinations. Count a label at most once across batches.
Report direct and dispatch results separately, including overlap with the static baseline.
