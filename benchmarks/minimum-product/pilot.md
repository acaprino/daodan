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

In the [first call panel](https://modal.com/apps/alfio-caprino/main/ap-jU6IS427vobQ6U2C2krR6T)
at 51e151a4e, eight VMs returned their records. The output stream
was reset on Atuin after 3,083 VM seconds and GeoLibre after 3,216.
Those are missing receipts, with four labels still in the denominator.
For long builds poll the same Modal execution before opening its result
stream. Keep the existing limits and never start another VM implicitly.
Collect only the two lost records with `--observed --only atuin,geolibre`
and account for both attempts.

## First repetition at 6c1c14d1f (D07.4)

[Run](https://modal.com/apps/alfio-caprino/main/ap-MwxOAX51yTiZD76N8gY2qv) · [Five public records](results/pilot-repeat.jsonl)

The same five commits, base-1 settings, one VM each, no model calls. Total elapsed
VM time was 2,746.8 seconds including 2,606.5 seconds in Kiri. This is 454.7 VM
seconds above the baseline. The two Rust test commands now ran. No invoice was
available. Replay the projection with
`python -I -B benchmarks/module-runtime/pilot_evidence.py runs/d07-repeat/base-1/kiri-corpus-0.json`.

| Project | Suites | Launches |
| --- | --- | --- |
| NormCap | 10 or 5 failed. Pytest reported 398 passed, 3 failed, 13 skipped in 22.89 s. The desktop portal was missing. | 2 or 4 opened a Qt window in 2 s with five elements and two controls. No successful interaction. |
| Healthchecks | 1 or 2 still absent from the plan. | 6–9 via Compose 4 kept its verified listener. HTTP 400 on `/` in 1 s proves a local response. Page health remains unproved. |
| Paperless | 3 or 4 failed after 300 s. Pytest reported 3,995 passed, 142 failed, 13 skipped and one error. 16 or 28 retained 189/189 Angular suites and 1,785/1,785 tests in 50.075 s. Both the pnpm alternative and 17 or 29 stopped at a second install. | 40 still absent, with no observations for 41 or the other workers. 21 stopped before serving. The second pnpm install reported EPERM on ownership of a temporary lockfile. |
| Alacritty | **2 recovered**. Cargo exited 0 with 267 passed in 68 s. The distinct terminal 4 and feature combinations 5 and 6 were not run. | 7 or 33 now built. The binary exited 1 because no X11 or Wayland display was set. |
| LLDAP | 3 with 4–11 ran in 520 s. Cargo exited 101 with 169 passed and 6 failed across the workspace. No passing server check for 12–16. | 17 or 18 still failed. The binary needs a subcommand and the image failed to build at Dockerfile line 48. Neither administrative command provides server evidence. |

**2/15 suite objectives passed, up from 1/15. 1/6 launch objectives responded, unchanged.**
No previous passing suite or ready module was lost. The startup improvement criterion
remains open. An unattempted command, including an alternative to a failed launch, has
no duration. The 29 unlabelled module/kind pairs are unchanged.

## Rust window evidence

The pinned [Alacritty entry](https://github.com/alacritty/alacritty/blob/791efff6d74c66bee390c259e322626ca93aadb6/alacritty/src/main.rs#L24)
imports the event loop and constructs it on line 138.
[Neovide](https://github.com/neovide/neovide/blob/89ef6d59254cd546e7f12ddf7ef75fe74575d095/src/main.rs#L81)
imports its proxy and calls the constructor helper on line 129.
Both binaries have unconditional Cargo dependencies on winit and glutin.
[Spotify Player](https://github.com/aome510/spotify-player/blob/8d17edec9bceb568e23aed290202bc64c9f05eb3/spotify_player/Cargo.toml#L75)
uses winit only for selected targets. A symbol in an optional dependency
cannot justify a Linux desktop launch.

Count a recovered launch only for a window the probe sees with the
same verification settings and a successful interaction, as the
[frozen D07.1 rule](../module-runtime/README.md#d071--base-pilot-targets-before-execution) asks of every desktop launch. A selection hint,
successful compilation, live process or window alone earns no credit.
Report a failed check separately.
Run `python benchmarks/module-runtime/pilot.py --groups base-1 --only alacritty,neovide --out runs/rust-window`.
Neovide is an independent control, outside the five-project denominator.

The [Neovide control](https://modal.com/apps/alfio-caprino/main/ap-t5A1TFNuefzKXDSFj8E3jO)
used 525.5 Kiri seconds at 6c1c14d1f. Its Cargo test exited 101,
and pkg-config reported missing graphics packages. The binary still
built and ran. Like Alacritty, winit 0.30.13 failed while creating the
event loop because neither a Wayland nor an X11 display was set.
The [reader and runtime checks](https://modal.com/apps/alfio-caprino/main/ap-VxYPwKn3lVp5RR4PJcFydq)
passed 430 tests with 31 skips. Checked cases include renamed imports,
other binaries, conditional dependencies and a malformed source.

At 041fab95c the [two launches](https://modal.com/apps/alfio-caprino/main/ap-rmNt4n883IG6uVkgUFdf0H)
both selected the private display. Both stopped loading `libXcursor.so.1`
in winit's X11 backend, before a window appeared. Alacritty used
241.7 VM seconds (210.2 in Kiri) and Neovide 590.0 (558.5 in Kiri).
Both lockfiles pin [winit 0.30.13](https://static.crates.io/crates/winit/winit-0.30.13.crate).
Its `XConnection::new` loads Xlib, Xcursor, Xlib-xcb and XInput2.
Supply the missing Xcursor and XInput2 runtimes on the private Cargo
desktop. [Preparation checks](https://modal.com/apps/alfio-caprino/main/ap-MlZJPKAydEJvjes4c0XcE0)
passed 385 tests with 11 skips, including a Cargo web negative control.

## Node restore controls

On [the same revision](https://modal.com/apps/alfio-caprino/main/ap-EcZ2GDptsTedJRuT1oBKLw),
the pinned Pocket ID and Umami runs took 924.4 and 250.8 seconds in
Kiri. Neither reproduced Paperless's ownership error on the pnpm
lockfile. Pocket ID reported missing front-end artifacts. Umami
needed database configuration and credentials. These controls give
no basis for changing the package manager, permissions or restore
validation. Repeat with `--groups base-1 --only pocket-id,umami`.

## Observed calls at 51e151a4e

[First run](https://modal.com/apps/alfio-caprino/main/ap-jU6IS427vobQ6U2C2krR6T) · [Receipts and per-site evidence](results/observed-calls.jsonl) · [Graph check](w4.md#recorded-runs-at-the-original-revisions)

The ten attempts took 7,168 VM seconds, including the two lost streams.
The run used no model and returned no invoice. The public records contain
the run ID, pins, batch, tool, state, counts and target coordinates.
Host approvals and full process logs stay outside the published evidence.
These are the original files. W2 measured the callers with an extra newline.

| Project | Direct | Dispatch |
| --- | --- | --- |
| Ardalis | `AddLoggerConfigs` in the web project, one of the two static candidates | No event for `SendEmailAsync`. One test project could not start. |
| Atuin | Lost VM stream | Lost VM stream |
| Chi | `Find` reached the concrete mux | `ServeHTTP` in chain.go, one observed handler |
| cJSON | No event at the labelled `cJSON_ParseWithOpts` site | An external allocator was observed. No project hook was proved. One test command failed. |
| GeoLibre | Lost VM stream | Lost VM stream |
| JavaPoet | `ClassName.get` at line 218 | Six concrete `emit` destinations, including the base method. The suite returned 1 after recording events. |
| Klaxon | `convertToJsonObject` in JsonValue.kt | Thirteen `canConvert` declarations, reviewed below |
| Linkding | No JavaScript suite in the plan | Same missing suite |
| NormCap | Pytest exited 4. Setup activity never reached `_copy`. | No event at `copy` |
| TinyXML2 | `StringEqual` in the header. The separate external event is unresolved. | Five concrete `Accept` destinations |

**Manual review.** The Klaxon receipt retains `review-target`. At the
pinned commit, each of the 13 declarations is an override of
`canConvert`. Two belong to DefaultConverter and EnumConverter and 11
to test code. Every location appears among the W2 candidates after the
line adjustment. Count this one dispatch site once. A test converter
observed here does not establish use in production.

The first ten attempts support **5/10 direct and 4/10 dispatch** sites.
Four direct sites overlap the nine W2 confirmations. The additional
direct site and four dispatch sites give **5/11 recoveries**. There
are 30 project destinations and no unsupported project target in
the reviewed traces. Eleven sites have no confirmed project target
in this panel. Four of those have no receipt at all. The separate
graph comparison retains the static evidence for unexercised paths.

### Retry of the two lost streams

[Second run](https://modal.com/apps/alfio-caprino/main/ap-WNABHWTJMjIHgKoQMePQbS) at `859b05905` used the original
Atuin and GeoLibre revisions. Only those two cases ran again. Their first
records remain under `lost_attempt`. After the client disconnected,
we checked the existing VMs and read their execution events.

| Project | Last stage seen | Driver seconds | Result |
| --- | --- | ---: | --- |
| Atuin | `cargo test` with a Callgrind child | 3480 | 3480 s limit |
| GeoLibre | Node test and install processes | 3480 | 3480 s limit |

Both driver executions ended at the 3,480 s limit with exit code 137.
Each event reported 78 bytes of stdout. The clients lost the streams
and the output directories contained no saved trace.
For these two retries `vm_seconds` counts only the driver interval, rounded
to seconds. It excludes VM startup and shutdown. No invoice was available.

Neither attempt supplied a usable trace for the four labelled sites.
Their reachability remains unknown. Across all twenty sites the final
counts stay at **5/10 direct, 4/10 dispatch and 5/11 recoveries**.
All 30 reported destinations have support in the reviewed traces.
The five-project launch pilot and the two end-to-end flows have separate
denominators.

## Five-project comparison at f1031d31b

[Linux repeat](https://modal.com/apps/alfio-caprino/main/ap-GavfvXsE4UfU97x1XPPCfv) · [Five records](results/pilot-final.jsonl) · [Neovide control](https://modal.com/apps/alfio-caprino/main/ap-sEOMoW4d0d2aEVN3UVeFwZ)

Same pinned commits and base-1 profile. The five VMs took 2,593.5 seconds,
including 2,467.8 in Kiri. This is 301.4 VM seconds above the baseline
and 153.3 below the first repeat. One run per project cannot establish a
speed trend. No model was requested and no invoice was available.

| Project | Suite objectives | Launch objectives |
| --- | --- | --- |
| NormCap | 10 or 5 failed, missing desktop portal. Pytest reported 398 passed, 3 failed and 13 skipped in 21.15 s. | 2 or 4 still opened a Qt window in 2 s with five elements and two controls. No successful interaction. Failed tests leave it unverified. |
| Healthchecks | 1 or 2 absent from the plan. | 6–9 via Compose 4 still responded locally in 1 s. HTTP 400 proves a response and leaves page health unknown. |
| Paperless | Backend 3 or 4 exited 1 in 332 s, 3,995 passed, 142 failed, 13 skipped, one error. Frontend 16 or 28 passed all 189 suites and 1,785 tests in 53.536 s. The pnpm alternative and e2e 17 or 29 stopped at a second install. | No backend 40, consumer 41 or worker observation. Frontend 21 stopped at the second pnpm install with EPERM changing ownership of the temporary lockfile. |
| Alacritty | Workspace 2 passed 267 tests in 67 s. Separate terminal 4 and Linux features 5 and 6 absent. | 7 or 33 now opens its window, seen by the probe in 11 s. No control was read and no interaction was recorded, so D07.1 leaves the launch `not_verified`. |
| LLDAP | Workspace 3 with 4–11 exited 101 in 387 s, 170 passed and 5 failed. No separate server check 12–16 passed. | 17 or 18 still missing the subcommand. The alternative image failed at Dockerfile line 48. The administrative tools gave no server evidence. |

**2/15 suite objectives and 1/6 launch objectives** compared with 1/15 and
1/6 at the baseline. Both successes of the first repeat remain. All
29 unlabelled module/kind pairs stay outside the score. The unknown
duration of an absent command remains unknown.

Outside the denominator, Neovide opened a window in 11 s, with no
readable controls. A failing Cargo test (101) kept the start unverified.
The graphics development packages reported by pkg-config remain
unavailable. The separate builder image has no declared port and
was never launched. This run took 699.6 VM
seconds including 675.0 in Kiri.

**Correction, 22 December 2026.** This section first counted Alacritty as a second successful launch. Its record says
`ready`, Daodan's own state for a window that opened with no failed test, while D07.1 also asks for a successful
interaction. That left the recovered launch criterion open until the [decision below](#the-recovered-start).

### Still open for D07.4

D07.4 closed on 22 December 2026 with the [recovered start](#the-recovered-start). The objectives below are still missing.
They keep the W3 gate open.

| Project | Missing objectives | Cause or missing evidence |
| --- | --- | --- |
| NormCap | Suite 10 or 5, launch 2 or 4 | The desktop portal has no screenshot interface. The window opens, with no successful interaction |
| Healthchecks | Suite 1 or 2 | The Django suite is not in the plan |
| Paperless | Suites 3 or 4 and 17 or 29, backend 40, frontend 21 | 142 backend tests and one error. The second pnpm install failed with EPERM, [explained and corrected below](#why-pnpm-installed-again). The browser suite now stops because its web server needs `uv` and the Python backend. The backend, consumer 41 and workers are not observed |
| Alacritty | Suites 4, 5 and 6, launch 7 or 33 | The three suites are not in the plan. The launch has no recorded interaction, and the probe reads no control |
| LLDAP | Suites 3 with 4–11 and 12–16, launch 17 or 18 | Five failed tests, a start without its subcommand and an image that stops at Dockerfile line 48 |

### Why pnpm installed again

Daodan restored the packages without `CI` and ran the project's commands with `CI=true`. From 11.5.3 to 11.28.0
pnpm reads that difference as a changed setting and installs again before `pnpm run`
([issue 12337](https://github.com/pnpm/pnpm/issues/12337), fixed in 11.28.1). Paperless pins 11.15.1. In Kiri the second
install cannot change the owner of a file, so the UI start, the e2e script and the pnpm test script stopped there.
The restore now runs with `CI=true`. `test_pnpm_runs_a_script_on_what_the_restore_installed_without_installing_again`
fails without the change at 11.15.1 and 11.28.0 and passes with it, with a real pnpm outside Kiri. In Kiri the UI now
starts ([repetition on WSL 2](#repetition-on-wsl-2-at-d65cf24f-on-22-december-2026)).

## Paired pilot at 7c1df4cbe on 22 December 2026

The [protocol](../module-runtime/README.md#d192--paired-diagnostic-with-janura) fixes one repetition,
the same five revisions and the original 15 suite or check objectives and six launches. Both runs
precede the change to the standalone JavaScript recorder. Exploration was off. An open window
without a recorded interaction still earns no launch.

### D07.4 · Control without a model

The [five records](results/pilot-2026-12-22-base.jsonl) from
[Kiri](https://modal.com/apps/alfio-caprino/main/ap-gsfF6s4prHFBTxgI31kB4Z) retain the two passing
suites and one launch at `f1031d31b`. No additional launch was verified. The VMs took 2,959.8 s
in total, including 2,711.6 s in Kiri. Seven test commands returned an exit code. Five got as
far as running tests and two stopped during the additional pnpm install.

| Project | Tests run | Launch evidence | Kiri seconds |
| --- | --- | --- | ---: |
| Alacritty | Workspace passed 267 tests | Window opened, zero controls read | 288.0 |
| Healthchecks | No Django suite in the plan | Local web service answered HTTP 400, sufficient for the response check | 199.9 |
| LLDAP | Workspace passed 170 and failed 5 across the GraphQL, integration and LDAP targets | Server printed usage. No health check or LDAP response. The image build also failed | 991.6 |
| NormCap | 398 passed, 3 failed, 13 skipped. The desktop portal was unavailable | Two controls visible, no interaction recorded | 301.8 |
| Paperless | Angular passed 1,785 tests. Backend passed 3,994 with 143 failures, 13 skips and one error | pnpm 11.15.1 stopped on the installed lockfile with EPERM before the browser tests and UI start. No backend response | 930.3 |

### D19.2 · What Janura added

The [assisted run](https://modal.com/apps/alfio-caprino/main/ap-xajgGXKLrY3Xm6zPmFkRfh)
finished all five Kiri jobs and returned exit 1 for **three incomplete plans**.
The [records](results/pilot-2026-12-22-janura.jsonl) distinguish the initial plan, each correction
request and the last observed outcome. The rows below report what the user would retain, including
the native fallback. The last row includes the previous row's work.

| Variant | Modules marked ready | Commands returning a suite status | Suites with observed tests | Passed objectives | Verified launches | Gained / lost vs control | Kiri min | Input characters |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Base | 2 | 7 | 5 | 2/15 | 1/6 | — | 45.19 | 0 |
| With Janura, first plan | 2 | 7 | 5 | 2/15 | 1/6 | 0 / 0 | 41.78 | 534,659 |
| With Janura, after corrections | 2 | 7 | 5 | 2/15 | 1/6 | 0 / 0 | 43.49 | 591,996 |

No project lost or gained a verified objective, a ready module or a suite execution. The only
verified launch was Healthchecks, on the fallback. The other ready module was Alacritty.
The same five suites reached tests in both runs. Two other Paperless commands returned a failure
status before reaching tests. None of the three incomplete plans earns Janura credit.

| Project | Initial answers / requests | Input characters | Kiri seconds before / after corrections | What ran |
| --- | ---: | ---: | ---: | --- |
| Alacritty | 2/3 | 64,424 | 291.2 / 291.2 | Partial plan. Same 267 passing tests. The ready window triggered no correction |
| LLDAP | 3/6 | 177,216 | 694.4 / 796.8 | Partial plan. One more Cargo test entry, only one workspace execution recorded. Same five failures. The correction retried three starts and the server still printed usage |
| Healthchecks | 1/4 | 139,423 | 294.2 / 294.2 | Native fallback. HTTP 400, Django suite absent |
| NormCap | 1/2 | 44,935 | 282.1 / 282.1 | Native fallback. Same three failures and no interaction |
| Paperless | 1/3 | 108,661 | 945.0 / 945.0 | Native fallback. Same Angular pass and pnpm error. Backend varied by one test, with 3,995 passing, 142 failing, 13 skipped and one error |

**Incomplete responses.** All five module selections returned answers. Three of the next 13
requests returned answers. The planner reported output limits on every project. Only LLDAP
entered correction. Its first request used 28,554 characters and produced a revision.
The second used 28,783 and yielded no executable revision. It added no Kiri run. Overall,
9 of 20 requests returned answers. These counts include module selection and exclude the
[separate synthetic check](../module-runtime/README.md#d192--paired-diagnostic-with-janura).

**Timing.** Use `kiri_seconds` throughout, including discovery and excluding the reader queue
and inference. The initial assisted total is estimated from the phase timestamps. Only LLDAP
ran a correction, from 1,882.4 to 1,984.8 seconds on the VM clock. Subtract those 102.4 seconds
from the final 2,609.3 seconds. The inner driver recorded 551.7 seconds for LLDAP's first run
and 99.9 for its retry. Those narrower timings exclude discovery and invocation overhead.
The assisted VMs occupied 7,064.8 seconds in aggregate including waits. The single pair gives
no speed estimate or median for D19.3.

**Decision.** Keep the planner opt-in. Before another full run, isolate why the model runs out
of output on realistic inputs. Compare completion and retention of declared commands at a fixed
input, and record any extra time. An unanswered request provides no evidence about the quality
of a proposed command.

The [same-day comparison of two effort settings](../module-runtime/README.md#janura-output-limits-on-two-planning-requests)
recovered a reply matching the schema on Healthchecks alone. Changing effort did not resolve both failures.
In the [separate comparison of output limits](../module-runtime/README.md#live-results-on-22-december-2026),
the larger allowance yielded 13 checked commands across five units. One follow-up timed out before a retry
and another never received an answer. The smaller allowance yielded no commands to test for loss.
Keep the current cap. These planning requests add no suite or launch observations to the pilot.

## Repetition on WSL 2 at d65cf24f on 22 December 2026

[Run](https://github.com/acaprino/daodan/actions/runs/51055186000) · [Five public records](results/pilot-2026-12-22-wsl.jsonl)

The control without a model again, after the [pnpm correction](#why-pnpm-installed-again). Same five revisions, driver,
settings and planned commands as at `7c1df4cbe`, exploration off, each container again with 4 CPUs and 10 GiB. Each
project ran in a WSL 2 distribution (kernel 6.18.58.1) on its own hosted `windows-2025` runner, at no cost. The owner
approved this run once. [Its workflow](https://github.com/acaprino/daodan/blob/d65cf24f/.github/workflows/wsl-pilot-case.yml)
does not stay in the repository. The later repetitions go back to Modal.

| Project | Tests run | Launch evidence | Against the control |
| --- | --- | --- | --- |
| Alacritty | Workspace passed 267 tests | Window opened, zero controls read | Same |
| Healthchecks | No Django suite in the plan | Local web service answered HTTP 400 | Same |
| LLDAP | Workspace passed 170 and failed 5 | Server printed usage. The image build failed at Dockerfile line 48 | Same |
| NormCap | 398 passed, 3 failed, 13 skipped | Two controls visible, no interaction recorded | Same |
| Paperless | Angular passed 1,785 tests, through `ng` and now through the pnpm script too. Backend passed 3,995 with 142 failures, 13 skips and one error. The browser suite stopped before its tests | **UI 21 answered HTTP 200 on port 4200 after 21 s.** No backend response | Start and pnpm test script recovered |

**2/15 suites passed, as before. 2/6 launch objectives answered, up from 1/6.** No passing suite or ready module was
lost. Daodan keeps the Paperless UI `not_verified`, because a required suite of the module fails. `ready` launches with
their evidence stay 1/6.

**What stops the rest.** Playwright's web server runs `uv` and the Python backend, which the UI's Node container does
not hold. LLDAP's image downloads `gosu` with the `wget` of Alpine. BusyBox's `wget` asks a proxy for `GET https://…`
instead of a CONNECT tunnel, and Daodan's proxy refuses it. That gives the gap in the record, `github.com` allowed and
then refused. The saved build log is cut before `wget`'s own line, so this cause is inferred. Two more `wget` steps follow
in the same Dockerfile. Opening TLS in the proxy would change the
[relay decision](../../docs/adr/2026-12-09-relay-tls-tunnels-without-interception.md): count the projects affected first.

**Counted and fixed on 24 December 2026.** The `wget` of Alpine 3.22 (BusyBox 1.37.0), run against this proxy, gets that
403 for an allowed host, so the cause is proven. Two unrelated projects stop there. The other is linkding, whose
`docker/alpine.Dockerfile:25` runs an installer that uses `wget` where `curl` is missing
([record](../blind-discovery/results/linkding-mistral-5-nano.json): `github.com` allowed, then refused). The proxy now
makes such a request itself, and tunnels stay blind
([ADR](../../docs/adr/2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md)).

The same `wget`, with the proxy in the image Daodan pins for it, now downloads the file. It waits for a person's answer,
follows a redirect to a second host, gets 403 on a no and 502 where the certificate names another host. That trial was
by hand, against a TLS site on the same machine. [`tests/test_egress_proxy.py`](../../tests/test_egress_proxy.py)
repeats each case but the redirect, which `wget` follows by itself, with a client that behaves like it. The smoke test
`test_one_container_on_this_machine` has the real one. The [next pilot](#pilot-on-24-december-2026) built the image again
and started the server with its subcommand.

**Timing.** `seconds` is the driver's own time and has no `kiri_seconds`. It does not compare with the Modal records.

## Repetition on Modal at 2134b6c2 on 22 December 2026

[Run](https://modal.com/apps/alfio-caprino/main/ap-Yi0ONMlx3AV5GmRHkp6yl7) · [Five public records](results/pilot-2026-12-22-modal.jsonl)

The same control without a model on the Modal VMs of the baseline, after [PR #170](https://github.com/acaprino/daodan/pull/170)
was merged. The owner asked for this run. Revisions, settings and planned commands are those of the two runs above.

**Every start and suite ends as [on WSL 2](#repetition-on-wsl-2-at-d65cf24f-on-22-december-2026): 2/15 suites passed, 2/6
launch objectives answered, 1/6 `ready` with its evidence.** The Paperless UI answered HTTP 200 on port 4200 after 12 s, and
at `7c1df4cbe` it did not start. The counts of the tests that ran are the same too.

The five VMs took 2,892.2 seconds, 2,772.6 of them in Kiri, against 2,959.8 and 2,711.6 of the
[control](#d074--control-without-a-model). One run per project gives no speed trend, and no invoice was available.

```sh
uv run --with 'modal[api-proxy-support]' python benchmarks/module-runtime/pilot.py --out <folder> --groups base-1
```

## D07.4 · Independent comparison of the saved starts

The [replay](test_pilot_comparison.py) checks both repeats against the original baseline
and the last pre-fix control. It compares all five pins, ready modules, successful test
commands and observer receipts by identity. This catches a loss even when a new success
keeps the count unchanged. Two commands that pass the same Angular suite still earn
one objective.

| Observation | Original | Pre-fix control | WSL 2 | Modal |
| --- | ---: | ---: | ---: | ---: |
| Required suites passed | 1/15 | 2/15 | 2/15 | 2/15 |
| Starts with the required response or interaction | 1/6 | 1/6 | 2/6 | 2/6 |
| Of those, also verified by Daodan | 1/6 | 1/6 | 1/6 | 1/6 |

The [two comparisons passed](https://modal.com/apps/alfio-caprino/main/ap-JDoeFLkl5E8YCCFWMbDwRT).
Paperless gained an HTTP 200 on the same UI command on both platforms. Its e2e check
still fails. Healthchecks answers HTTP 400, which proves a response without establishing
health. The [verification rule](../../docs/adr/2026-12-18-try-a-modules-start-whatever-its-tests-say.md)
keeps the Paperless launch unverified. Alacritty has the opposite gap. Its module is
ready, but the window lacks an interaction in these runs. The [W3 pilot target](README.md#decision-rule)
requires each of the five projects to meet its applicable objectives. All five still have
at least one outstanding objective.

```sh
modal run tests/modal_pytest.py --args 'benchmarks/minimum-product/test_pilot_comparison.py -q'
```

### Supplementary desktop check

The original `base-1` runs use `explore=false`. A passive window reading cannot establish
a successful interaction. Keep the same pins, suite checks and model settings for the two
observed windows. Enable exploration only in this separate check. Require an action and
a response in the same visit. Seeing a control or losing a window cannot prove success.
No receipt from this check changes the original counts.

```sh
KIRI_EXPLORE=1 uv run --no-project --with 'modal[api-proxy-support]' python -B benchmarks/module-runtime/pilot.py --out <folder> --groups base-1 --only normcap,alacritty
```

[Run at `948be8406`](https://modal.com/apps/alfio-caprino/main/ap-0Ojns12csiZRJOJcT1jE08) · [Two receipts](results/pilot-2026-12-22-desktop.json)

| Window | Evidence from the same visit | Verification |
| --- | --- | --- |
| NormCap | Open after 3 s. Five elements, two actionable controls. One “Show Menu” press succeeded and the recorder linked calls in its interval. | The module check exited 1. The launch stays `not_verified`. No visual assertion about the menu. |
| Alacritty | Open after 11 s. No accessible control, no press. | 267 workspace tests passed. Daodan reports `ready`. D07.1 still lacks interaction evidence. |

The [desktop driver](../../daodan/core/dynamic/app.py) only presses controls under the Python
window recorder. Turning on exploration cannot supply Rust interaction evidence by itself.
The two VMs took 744.7 seconds in total, including 667.6 seconds in Kiri. No model was called.

The comparable runs still lack an additional launch that has both its surface evidence and a
verified module. The supplementary run shows why a window alone would overstate coverage.

### Reading and using a desktop window on 23 December 2026

**Example.** Cedar opens a window with six buttons. The third opens a second window.
Daodan retains the first three presses and stops before sending the fourth. A recorded call
shows work during the press, but only a check of the result can prove what changed on screen.

Use the [desktop check](#supplementary-desktop-check) settings at `0363a98e6` with two workers.
The extra projects require the corpus runner.

```sh
KIRI_VERIFY=1 KIRI_AUTO_APPROVE=1 KIRI_EXPLORE=1 KIRI_PILOT_REPEAT=1 KIRI_READERS=1 \
  KIRI_CORPUS_ENDPOINT=base KIRI_CORPUS_LLM=0 KIRI_PLANNER=0 KIRI_SKILLS=off KIRI_CORRECT=0 \
  uv run --no-project --with 'modal[api-proxy-support]' python -m modal run benchmarks/module-runtime/modal_corpus.py \
  --only normcap,alacritty,neovide,fluent-m3u8,ctk-theme-builder --parallel 2 --out runs/desktop.json
```

Run the [explicit starts](../module-runtime/README.md#checking-one-start-on-its-own) separately
with `--execute --explore`. They omit the module checks. Keep each visit independent.
[Five projects in Kiri](https://modal.com/apps/alfio-caprino/main/ap-NbC3eULkhFpTj58NGdAZ6V)
· [Filtered evidence](results/pilot-2026-12-23-desktop.json).

| Window | Check with the project's tests | Explicit start alone |
| --- | --- | --- |
| Alacritty and Neovide | Both windows opened. Zero elements and no controls returned. Alacritty was ready. Neovide failed its module check. | No additional selection |
| NormCap | Two controls, one eligible press and calls linked to it. Tests failed. | [Start 2](https://modal.com/apps/alfio-caprino/main/ap-WA859fEeicDQmZk7504kv7) exposed three controls. Both eligible presses had calls. |
| CTk Theme Builder | Six of 50 eligible controls pressed, all six with linked calls. The driver skipped 44 when a second window appeared. | No additional selection |
| Fluent-M3U8 | No start selected | [Start 5](https://modal.com/apps/alfio-caprino/main/ap-SfCUyu66ZoOuiM9mf4uSx2) exposed 104 controls. Of 80 eligible, eight were pressed, two with calls. Another window stopped the remaining 72. |
| Pyfa | Outside the panel | [Start 5](https://modal.com/apps/alfio-caprino/main/ap-LHOZGalnhSOoPOK8vI2Pfl) stopped while building wxPython 4.3.1. No window. |

An empty accessibility reading cannot identify the toolkit. The driver now reports the reader's
counts and the outcome of the Tk attempt. It also reports the number pressed and the number
skipped when the [window changes](../../docs/adr/2026-12-21-stop-native-actions-when-the-window-changes.md).
The stop rule and pilot scores are unchanged.

**Repeat with the reporting change on the same base.** In the
[three-project run](https://modal.com/apps/alfio-caprino/main/ap-MVeUO8C591AyBb4oFBx8Hd),
Alacritty and Neovide again returned zero controls. CTk Theme Builder stopped after two
presses with linked calls and skipped 48. [Fluent-M3U8](https://modal.com/apps/alfio-caprino/main/ap-h5xfgoTGQWd1R7Qckpo09P)
again stopped after eight and skipped 72. The number of presses before a second window
appears can vary. The [driver test](../../tests/ui_gestures.test.cjs) checks that a lost
window receives no further dispatch or recording.
[Python](https://modal.com/apps/alfio-caprino/main/ap-KxrRXGfdsSVj9N6D0lOWdk) passed 229 tests
and skipped 11 that need Kiri. The [Tk start in Kiri](https://modal.com/apps/alfio-caprino/main/ap-gruvmHQt2g61DSHR2qOIkr)
and [14 gesture tests including Chromium](https://modal.com/apps/alfio-caprino/main/ap-ydurhdkeemWIjsNXXL4l3O) passed.

### The recovered start

**Decision, 22 December 2026.** The owner counts the Paperless UI as the recovered start, and D07.4 closes with it. The UI
did not start at the baseline and answers HTTP 200 on both platforms, with no suite or ready module lost. It stays
`not_verified`, and the starts Daodan also verifies stay 1/6. The [missing objectives](#still-open-for-d074) stay with the
W3 gate.

### Reference refresh in PR #180

The [replay after the refresh](https://modal.com/apps/alfio-caprino/main/ap-L1k5CofneQr2x7QW4w5nnN)
kept all 101 numbered target rows, including the proposal. Each number still refers to the same
case, commit, module, root, kind, program, source and grade. The same run checked the saved W4
flows against the reference routes and the D16.3 sample against its original totals.

## Evening control on 22 December 2026

[Modal run at `ed66600d3`](https://modal.com/apps/alfio-caprino/main/ap-VkWavzSxEt2Ugb0QpL3TLi) ·
[Five records](results/pilot-2026-12-22-evening.jsonl) ·
[Replay](https://modal.com/apps/alfio-caprino/main/ap-C0eH6UTSLYx2bbsFBJLEVP)

The `base-1` profile with exploration off reached the same objectives as the previous Modal repeat.
Two of 15 suites passed, two of six starts answered and only Healthchecks also had a verified module.
The five VMs used 3,178 seconds in aggregate, including 3,083.5 in Kiri.

| Project | Suite evidence | Start evidence |
| --- | --- | --- |
| Alacritty | 267 workspace tests passed | Window open without an interaction |
| Healthchecks | Django suite absent from the plan | HTTP 400 on port 8000 |
| LLDAP | 170 passed, 5 failed | The server printed usage. The image failed to build |
| NormCap | 398 passed, 3 failed, 13 skipped | Five elements, two controls, no interaction |
| Paperless | Two invocations of the same 1,785 Angular tests passed. The Python suite is now visible in the plan as well as the observer. It had 3,994 passes, 143 failures, 13 skips and one error | HTTP 200 on port 4200. Playwright's server exited 127 because `uv` was missing |

**Example.** Cedar offers two ways to open the same window. A reviewer selects the documented start and
the project's test suite together. The window appears after a failed test, so the launch remains unverified.

The [separate NormCap check](https://modal.com/apps/alfio-caprino/main/ap-8hYsyxzpdx5w6fso3eppII)
selected command 2 from the README and retained the same pytest suite. Kiri opened the window in two
seconds. The two screenshot portal failures and the missing-binary test for Tesseract persisted.
The [smoke test](../../tests/test_ci_prerequisites.py) now checks the selected suite, the start voice and
the window independently. The [earlier interaction](#supplementary-desktop-check) belongs to its own visit.
This additional selection leaves the five-project totals unchanged.

## Command retention on 22–23 December 2026

**Example.** Cedar has already selected a test suite and found a second start command.
The model proposes both along with a new invocation. Only the third suggestion adds a choice.
Its value still depends on what happens when the user selects it.

With [the larger reply allowance first](../module-runtime/README.md#reversing-the-order-on-2223-december-2026),
Janura returned eight checked commands. Five were already selected, two were available
alternatives and one was a new way to start NormCap. The [separate window
check](#evening-control-on-22-december-2026) leaves the verified count unchanged.
At both limits LLDAP also had reference 3 among the known alternatives.
In the [separate run](https://modal.com/apps/alfio-caprino/main/ap-jtgsXahw28RhlH49Ofqmu4),
`cargo test --workspace` recorded 10 passing tests and two timeouts before stopping.
The larger limit lost a command on Koa outside the pilot. Keep the existing 16,384-token
limit and the [paired protocol](../module-runtime/README.md#d193--repeating-the-paired-pilot).

## Two of the projects in `Daodan.exe` on Windows

[Healthchecks](https://github.com/acaprino/daodan/actions/runs/51100994878) ·
[Paperless](https://github.com/acaprino/daodan/actions/runs/51110896817) ·
[Paperless with its Python graph](https://github.com/acaprino/daodan/actions/runs/51139104868) ·
[The workflow that drove the window](https://github.com/acaprino/daodan/blob/75ef5b86/.github/workflows/windows-app.yml), which
does not stay in the repository

The owner asked for this check on 22 December 2026. The published Windows zip was used through its own window, on a hosted
`windows-2025` runner (4 CPUs, 16 GB) with WSL 2 and without a model. A script pressed what a person would: the analysis
with tests and apps on, and “allow once” for each host Kiri asked for. The projects are at the head of their `main` and
exploration is on, so nothing here enters the counts above.

| Project | Build | Start | Explored | Whole analysis |
| --- | --- | --- | --- | ---: |
| Healthchecks at `54c16e92` | `dev-63131ad` | `ready`. HTTP 400 on port 8000 | 25 pages, 300 of 1,125 controls pressed | 21 min |
| Paperless UI at `37537671` | `dev-8288571` | `not_verified`. HTTP 200 on port 4200, after 1,990 passing tests. The browser suite still needs `uv` | 4 pages, 20 of 66 controls pressed, 22 presses failed | 60 min |

In a [first run](https://github.com/acaprino/daodan/actions/runs/51092497742) the Paperless UI did not start. These runs led to
three corrections:

- Stack Analyzer failed on a temporary path of Windows ([PR #177](https://github.com/acaprino/daodan/pull/177)).
- The files WSL keeps in memory counted as used memory, so the UI got 1 CPU and 2.5 GB and was killed
  ([PR #179](https://github.com/acaprino/daodan/pull/179), [measure](../module-runtime/README.md#result)).
- `scip-python` had a fixed heap of 1.5 GB and aborted, so Paperless had no Python graph in either run
  ([PR #181](https://github.com/acaprino/daodan/pull/181)).

Paperless ran again on two runners with `dev-35bcc0a`, the build that has the three corrections. On the first the whole
analysis ended after 76 minutes:

- `scip-python` built the Python graph. It is partial, because `langdetect`, `mysqlclient` and `torch` were not installed.
- With a Python graph, the project's Python tests ran too: 4,688 passed, 155 failed, 13 were skipped and 1,874 calls were observed.
- The PC always had at least 3.1 GB of memory free, with at most 8.0 GB in the WSL machine. Free space on the disk went from 24.7 to 7.5 GB
  and was back to 22.8 GB after the end. Every container that left a record exited with 0.
- The UI is still `not_verified`: HTTP 200 on port 4200, 4 pages, 20 of 66 controls pressed, 22 presses failed.
- The window did not say that the analysis had ended. It still showed “Analisi in corso” 30 minutes later, because neither the
  server of the App nor its pages took a `partial` graph as an end. That build has this defect; the correction and its tests
  came after it. The run was cancelled in that state, so its last records are those of minute 106.

The other runner lost its connection to GitHub, like the only one of [an earlier attempt](https://github.com/acaprino/daodan/actions/runs/51126674376).
GitHub closed both jobs 47 minutes after they began. The second runner had not saved its records at minute 5, and the Python graph
starts after minute 9: the loss points to the first minutes, before any Python step. Its cause is not known.

Every container had a limit of 10 GB inside a WSL machine of 7.75 GB. The programs in it never used more than 4.4 GB,
but one that needed more than the machine has would be stopped before its container's limit. After that build a container
gets [no more than the machine has](../module-runtime/README.md#result), with fewer CPUs.

[Paperless again](https://github.com/acaprino/daodan/actions/runs/51168402840), on the same evening, with `dev-f43aeeb`, the build
that has both corrections. The analysis ended after 79 minutes:

- The window said “Analisi completata con lacune” at the end.
- All 46 recorded containers had a limit of 7 GB, and 16 of them a share of two CPUs. All exited with 0.
- The tests gave the same counts with the smaller shape: 4,688 Python tests passed and 155 failed, with 1,874 calls
  observed, and the 1,990 of the UI passed. The Python tests took 17 minutes instead of 16.
- The programs in the WSL machine never used more than 4.4 GB, and the PC always had at least 3.0 GB free.
- The UI is still `not_verified`, with HTTP 200 on port 4200.

## Recorded calls on 23 December 2026

**Example.** On Monday the order tests in Cedar reached the tax calculator. On Tuesday a dependency
check stops their build. Monday's trace remains valid for Monday. Tuesday has no such observation.

[Full run](https://modal.com/apps/alfio-caprino/main/ap-xo0gPOY9oFcuVFgQ4ECjaq) at
`f86f62d46` · [Ten receipts](results/observed-calls-2026-12-23.jsonl) ·
[Previous observations](#observed-calls-at-51e151a4e) · [W2 and W4 by site](w4-calls.md)

The same ten checkouts and 20 labels gave **4/10 direct and 4/10 dispatch** sites
with project targets. Execution covered **4/11** sites open after W2, previously 5/11.
All 29 target locations match the earlier run at the same call line and column. The
[comparison](test_edited_calls.py) requires an actual event in the named recording batch
for every target. Unsupported observations remain at zero. The W4 report retains its
original run IDs and 30 targets.

| Project | Group | Call and line | Project targets in this run |
| --- | --- | --- | --- |
| Ardalis | Direct | `AddLoggerConfigs` 6 | No event. One lost target, investigated below |
| Ardalis | Dispatch | `SendEmailAsync` 13 | No event |
| Atuin | Direct | `save_raw` 529 | Driver timeout |
| Atuin | Dispatch | `entries` 180 | Driver timeout |
| chi | Direct | `Find` 374 | 1 |
| chi | Dispatch | `ServeHTTP` 491 | 1 |
| cJSON | Direct | `cJSON_ParseWithOpts` 1229 | No event |
| cJSON | Dispatch | `allocate` 199 | An external allocator, no project target |
| GeoLibre | Direct | `getActiveMapCrs` 93 | Driver timeout |
| GeoLibre | Dispatch | `fitBounds` 57 | Driver timeout |
| JavaPoet | Direct | `get` 78 | 1 |
| JavaPoet | Dispatch | `emit` 221 | 6 |
| Klaxon | Direct | `convertToJsonObject` 305 | 1 |
| Klaxon | Dispatch | `canConvert` 268 | 13. The same targets outside the examples remain in the reviewed static candidate set |
| Linkding | Direct | `removeAll` 24 | No JavaScript suite |
| Linkding | Dispatch | `init` 23 | No JavaScript suite |
| NormCap | Direct | `_copy` 60 | No event. Pytest stopped before running tests |
| NormCap | Dispatch | `copy` 41 | No event in the 296 recorded sites |
| TinyXML2 | Direct | `StringEqual` 731 | 1 |
| TinyXML2 | Dispatch | `Accept` 787 | 5 |

Use `modal run benchmarks/minimum-product/modal_gate.py --observed --out <directory>`.
Eight VM measurements total 909 s. The Cloud client disconnected before the two longest
jobs ended. The original VM events show exit 137 after 3,480 s each, 78 stdout bytes and
no returned trace. These two timings cover the driver alone. The total recorded duration
is 7,869 s. The [shorter control](../module-runtime/README.md#leaving-time-to-collect-a-partial-run)
has its own time limit and cannot fill these four gaps.

In a [separate selection](../module-runtime/README.md#recorded-calls-from-individual-suites),
the Atuin CLI tests reached the client's `save_raw` at line 499. The seven test
failures remain visible. The client suite itself timed out. One additional direct
site has a trace in the selected run. The full panel above remains at four per group.

### Why Ardalis lost one destination

Four of six test projects ran, previously five. The recording fell from 821 to 504 sites.
The lost edge went to `src/Clean.Architecture.Web/Configurations/LoggerConfigs.cs:7`.
The functional tests stopped before execution. NuGet reported NU1903 on YamlDotNet
16.3.0 ([advisory](https://github.com/advisories/GHSA-r5w3-c3gf-w53h)).
The project [treats warnings as errors](https://github.com/ardalis/CleanArchitecture/blob/ecf2f4df89199e5d9e101484c990a6652bcf9065/Directory.Build.props#L5).

The same-day [current control](https://modal.com/apps/alfio-caprino/main/ap-QC7xkAU7AgUo9u4UerJLiD)
at `f86f62d46` took 214.7 Kiri seconds. The [earlier code](https://modal.com/apps/alfio-caprino/main/ap-lTycy5RVkZfl4fnVZMwghu)
at `51e151a4e` took 198.2. Both reproduced the same failure. These checks isolate a
restore problem shared by both revisions. They cannot establish which test would have
reached the lost target. Keep the project's dependency policy intact.

```sh
KIRI_VERIFY=1 KIRI_AUTO_APPROVE=1 KIRI_EXPLORE=0 KIRI_READERS=1 KIRI_PILOT_REPEAT=1 \
  KIRI_CORPUS_ENDPOINT=base KIRI_CORPUS_LLM=0 KIRI_PLANNER=0 KIRI_SKILLS=off KIRI_CORRECT=0 \
  modal run benchmarks/module-runtime/modal_corpus.py --only ardalis-cleanarchitecture \
  --parallel 1 --out <private-file>
```


## D19.3 on 23 December 2026

**Keep Janura opt-in at 16,384 tokens. Defer the larger trial.** On the [fixed protocol](../module-runtime/README.md#d193--repeating-the-paired-pilot)
at `703b03b39`, no project gained or lost a verified objective in any repetition.
Ten of the 15 assisted project visits used the base plan. The five plans that contributed
model output all reported incomplete evidence. This preserves the observed baseline while
leaving the contribution of a complete plan unproven.

**Example.** Cedar gets its original build and checkout tests when the planner cannot answer.
A second command for the same checkout suite also passes. Cedar keeps its result, and there is
still one passing objective.

### Median results and losses

All three pairs used the same five pins, 15 test objectives and six launch objectives. Each
repetition had the counts shown here. Use the median of each arm's three totals for time and
input. Corrections share the first visit. Count the standalone tests only once.

| Arm | Ready modules | Test commands with exit / reached tests | Passing objectives | HTTP responses | Verified launches | Kiri minutes | Input characters |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Base | 2 | 7 / 6 | 2/15 | 2/6 | 1/6 | 47.44 | 0 |
| Assisted, first plan | 2 | 7 / 6 | 2/15 | 2/6 | 1/6 | 44.62 | 499,577 |
| Assisted, after corrections | 2 | 7 / 6 | 2/15 | 2/6 | 1/6 | 49.08 | 552,842 |

| Project | Lost objectives in pairs 1, 2, 3 | Fallbacks | Evidence across all three pairs |
| --- | --- | ---: | --- |
| Alacritty | 0, 0, 0 | 1 | Workspace passed 267 tests. Ready window without an interaction. |
| Healthchecks | 0, 0, 0 | 3 | Ready, HTTP 400. The Django suite was absent. |
| LLDAP | 0, 0, 0 | 0 | Cargo passed 170 and failed five. The server never answered. No added goal has a passing receipt. |
| NormCap | 0, 0, 0 | 3 | 398 passed, three failed and 13 skipped. Unverified window. |
| Paperless | 0, 0, 0 | 3 | Two Angular runs each passed 1,785 tests, one objective. The UI answered HTTP 200. Missing `uv` stopped browser setup. No backend response. |

The six commands that reached tests cover five distinct suites. Paperless backend passed
3,995 tests and failed 142, except in base run 2 with 3,994 passing and 143 failing.
All six backend reports show 13 skips and one error. A failed suite remains a missed objective.
The unverified UI and the two windows do not satisfy the launch criteria.
The [separate selections](../module-runtime/README.md#a-selected-build-test-and-start-in-one-visit)
use a later revision and cannot add credit here.

### Receipts and cost

| Pair | Projected records | Kiri seconds, base / first / final | Requests answered including corrections | Fallbacks | Extra Kiri runs | Largest module input in one round |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 1 | [Base](results/pilot-2026-12-23-base-1.jsonl) · [Janura](results/pilot-2026-12-23-janura-1.jsonl) | 2,701.5 / 2,572.6 / 2,572.6 | 9/19 | 3 | 0 | 69,337 |
| 2 | [Base](results/pilot-2026-12-23-base-2.jsonl) · [Janura](results/pilot-2026-12-23-janura-2.jsonl) | 2,846.4 / 2,677.2 / 2,944.8 | 12/20 | 4 | 2 | 57,460 |
| 3 | [Base](results/pilot-2026-12-23-base-3.jsonl) · [Janura](results/pilot-2026-12-23-janura-3.jsonl) | ≈3,207.2 / ≈2,857.6 / ≈2,993.8 | 10/20 | 3 | 1 | 58,756 |

Janura answered 26 of 52 initial requests and five of seven correction requests.
The [reader](../../tests/corpus_reader.py) reported output limits on all 28 missing
replies. In 23 cases the limit came before any answer, in five during the JSON.
These counts come from the saved requests. The [reverse trial](../module-runtime/README.md#reversing-the-order-on-2223-december-2026)
does not support raising the limit for every project. A [separate check after PR #194](../module-runtime/README.md#result-of-the-two-correction-checks)
retained the first observations but produced no executable correction.

Only LLDAP reached correction. It ended with failed inference, an unchanged plan, then
failed inference respectively. The initial Kiri times subtract only the execution of a
correction from the final Kiri time. The phase clock gives 134.2 and 133.4 seconds in
pair 2, then 136.2 in pair 3. The input includes retries and follow-up requests.
Kiri time excludes model waits. Aggregate VM occupancy including waits was 2,790.8 /
6,915.4 seconds in pair 1, then 2,893.7 / 6,515.5 in pair 2.

**Example.** A workstation reconnects after Cedar has already run its tests. The VM still
has the test results and the time spent in the process. Time spent by the old client
collecting the results is unknown.

The client restarted during pair 3. The same VMs supplied the four rows marked `recovery`.
No projects or requests were repeated. Paperless base preserves the driver outcomes,
test exits and local probe from the VM. The complete list of gaps and the step-by-step
report are unavailable. The assisted runs for LLDAP, NormCap and Paperless used saved
answers and the original execution records. Their report assembly recovered the revision
from each checkout after the client omitted that field. Recovered Kiri seconds use process
time without client overhead. The pause also affects occupancy, so these medians describe
the trial and give no speed guarantee.

- Pair 1 · [Base](https://modal.com/apps/alfio-caprino/main/ap-Wd4PS3wRCYPvuZMoRaO4PE) · [Janura](https://modal.com/apps/alfio-caprino/main/ap-uBsaC1Mlmwbkw4K0PEVTqq)
- Pair 2 · [Base](https://modal.com/apps/alfio-caprino/main/ap-wR5Y1V0kaYCt9vo7keEC2K) · [Janura](https://modal.com/apps/alfio-caprino/main/ap-83iYgPZ0IKjBdwcpdaHc4y)
- Pair 3 · [Base](https://modal.com/apps/alfio-caprino/main/ap-rsonue0C6igUpXS9VQ3fiC) · [Janura](https://modal.com/apps/alfio-caprino/main/ap-mGluAGOfEC1FhO0fTk14Um) · [Continuation](https://modal.com/apps/alfio-caprino/main/ap-MY0k6U1DqJuw4tCkUxRNjM)

The [comparison tests](test_pilot_comparison.py) check each project's first and final outcomes,
standalone runs, metering and recovery marks. [109 tests passed](https://modal.com/apps/alfio-caprino/main/ap-coTmiih5NLnzdhy39rYDHF).
These pins precede the [selection fix](../module-runtime/README.md#one-approved-test-before-one-start)
and [PR #194](https://github.com/acaprino/daodan/pull/194). A proposed test without an
execution record earns no credit.

### Separate thresholds for an extended trial

A single lost objective in any repetition blocks promotion, even if another project
improves. The [extended thresholds](../module-runtime/README.md#decision-rule) apply separately.
Require gains of at least ten percentage points each on ready modules and suites run,
zero regressions in every repetition, and at most twice the base Kiri minutes.
Correction must add five points on each measure. Limit input to 135,000 characters per
module per round. Each model size must qualify independently. These five projects
show no improvement on either measure and cannot establish the extended result.

## Automatic recheck on 23 December 2026

**Four of six targets showed a window or answered HTTP. Two of 15 test objectives passed.**
The [base run](https://modal.com/apps/alfio-caprino/main/ap-NFgSxE3AffO260FXTJAUOo)
at `da98aa101` used the [same five pins and objectives](../module-runtime/README.md#d071--base-pilot-targets-before-execution)
as [the first pair at `703b03b39`](#d193-on-23-december-2026). All five projects ran in Kiri.
The [new records](results/pilot-2026-12-23-recheck-base.jsonl) preserve the same planned commands,
ready modules and passing suites. W3 stays open with zero of five
projects meeting all requirements.

**Example.** Cedar's server rejects a request with HTTP 400. The response proves the server is listening.
If the plan missed the server's test suite, even a `ready` label leaves the user journey unchecked.

| Target | Observed automatically | Required checks |
| --- | --- | --- |
| Healthchecks | HTTP 400 on port 8000, `ready` | No Django suite in the plan |
| Paperless UI | HTTP 200 on port 4200, `not_verified` | Angular passed 1,785 tests twice, one objective. The Playwright setup could not find `uv` |
| Paperless backend | The plan omitted command 40. No evidence of the consumer or workers | 3,994 passed, 143 failed, 13 skipped, one error |
| Alacritty | Window opened, `ready` | Workspace passed 267 tests. The three other Linux suites are absent |
| NormCap | Window opened, `not_verified` | 398 passed, three failed, 13 skipped |
| LLDAP | The server command lacked a subcommand, printed usage and exited 2. The image build stopped at Dockerfile line 48 | Cargo passed 170 and failed five. No server check or LDAP query succeeded |

Keep the [original counting rule](#d074--independent-comparison-of-the-saved-starts).
The two HTTP responses meet the response criterion. Exploration was off, so neither window
has interaction evidence from this run. Only Healthchecks combined a response with `ready`
in one visit (1/6). Only the Paperless UI returned HTTP 200. Neither service demonstrates
a complete working flow. The [selected commands](../module-runtime/README.md#one-approved-test-before-one-start)
and temporary environments from earlier checks earn no automatic credit.

### Active desktop recheck

The [two additional visits](https://modal.com/apps/alfio-caprino/main/ap-Dasdb0jw5rHbdYX5wdXtL0)
used the [desktop protocol](#supplementary-desktop-check) at the same revision.
Both windows opened. The [records](results/pilot-2026-12-23-recheck-desktop.json) show one
successful “Show Menu” press on NormCap with linked calls. Its test failures persisted.
No assertion checked the menu contents. Alacritty exposed zero controls, so Daodan
could not try a press. These visits took 652.0 seconds in Kiri and 677.5 seconds of VM time.
Keep the single recorded interaction separate from the five-project totals.

### Assisted recheck

Both [Janura checks](https://modal.com/apps/alfio-caprino/main/ap-8FjbqtpbLQoUN8kG4HtWjM)
passed before this [single pair](../module-runtime/README.md#d192--paired-diagnostic-with-janura).
The [assisted run](https://modal.com/apps/alfio-caprino/main/ap-jtAqdDcv5rtWzJMd8hk4QB)
returned [all five execution records](results/pilot-2026-12-23-recheck-janura.jsonl) then exited 1.
Four plans failed, so Daodan used the base plan for Alacritty, Healthchecks, NormCap and Paperless.
The fifth plan, for LLDAP, had partial evidence. This diagnostic leaves the three-pair decision in place.

| Plan | Ready modules | Test commands with exit / reached tests | Passing objectives | Launches with a response and `ready` | Kiri minutes | Input characters |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Base | 2 | 7 / 6 | 2/15 | 1/6 | 54.67 | 0 |
| Assisted, first | 2 | 7 / 6 | 2/15 | 1/6 | 54.26 | 559,858 |
| Assisted, final | 2 | 7 / 6 | 2/15 | 1/6 | 59.33 | 768,146 |

Every project retained exactly the same objectives. The Paperless backend varied by one test
(3,995 passed, 142 failed, 13 skipped, one error in the assisted visit).
Janura answered 11 of 19 initial requests and three of seven correction requests.
The other 12 reached the 16,384-token output limit before an answer began.
The largest module input in a round was 93,834 characters. Kiri ran two corrections for LLDAP.
The server failed to start both times. The third request produced no runnable revision.

Count the first and final plans as two views of one visit. The first Kiri total excludes
the two correction intervals on the runner clock (151.5 and 152.6 seconds).
Total VM time including waits was 3,372.6 seconds for the base and 7,916.1 for the assisted run.
The base, assisted and desktop runs recorded 25, 32 and seven one-time public host approvals
respectively. These durations exclude the separate Janura checks and do not establish a billed price.

The [replay and related checks](https://modal.com/apps/alfio-caprino/main/ap-3s7Jr5T8hSkA9rCunloJl8)
passed 119 tests. The [replay](test_pilot_comparison.py) compares starts and suites by project,
checks the four fallbacks and keeps the separate desktop visit out of the passive totals.

## Pilot after the catalogue review

**Four of 15 test objectives passed, up from two.** On 23 December 2026 both visits at
[`a0b26b36f`](https://github.com/acaprino/daodan/commit/a0b26b36f765ad0f924e89a2bfb2ef9292a4bf7a)
kept the [five project revisions and historical labels](../module-runtime/README.md#resolving-pilot-labels-after-a-catalogue-review).
Compare with the [morning control](#automatic-recheck-on-23-december-2026) at `da98aa101`.
The engine includes the [Django, Cargo and Playwright changes](https://github.com/acaprino/daodan/commit/ff792a789).
The label check runs before the VMs and supplies no commands to either plan.

**Example.** Cedar's homepage starts answering after its browser checks pass. Another service
still answers but loses its ready status when a newly detected check cannot run.
The total stays at one. Looking up the two services separately reveals both changes.

| Target | Automatic result in both visits | Change since the morning |
| --- | --- | --- |
| Alacritty | Workspace passed 267 tests. The terminal package passed 132 with default features disabled | Gained suite 4. Suites 5 and 6 remain absent. The window opens without a recorded interaction |
| Paperless UI | HTTP 200 on port 4200, `ready`. Each Angular invocation passed 1,785 tests. Playwright passed 31 | Gained the browser objective and a verified UI start. The two Angular invocations still count once |
| Paperless backend | No planned start for label 40. The suite exited 1 with 13 skips and one error | Still missing. Base passed 3,995 tests and failed 142. Assisted passed 3,994 and failed 143 |
| Healthchecks | HTTP 400 on port 8000, `not_verified` | Lost `ready`. The newly recognized Django suite could not run in the image. The separate observer exited 127 before testing because `coverage` was unavailable |
| NormCap | Window opened. 398 tests passed, three failed and 13 skipped | Still unverified. Exploration was off |
| LLDAP | Server exited 2, the image build failed. Cargo passed 170 tests and failed five | No server response or successful LDAP query |

The two windows and two HTTP responses still give four observed starts out of six.
Only Paperless UI combines a response with `ready` (1/6), replacing Healthchecks.
Alacritty is the other module marked `ready`. Its window still lacks a recorded interaction.
No previously passing suite was lost. None of the five projects meets all objectives.
The UI's temporary Playwright server does not establish a separate backend start.

### One assisted comparison

Use the [single-pair protocol](../module-runtime/README.md#d192--paired-diagnostic-with-janura)
with one reader and 16,384 tokens. The [live check](https://modal.com/apps/alfio-caprino/main/ap-0ap98ioWNySaM93j04UyC4)
passed. The [base run](https://modal.com/apps/alfio-caprino/main/ap-eCjFjf6zEvPMQfPgEnRV2R)
completed. The [assisted run](https://modal.com/apps/alfio-caprino/main/ap-aTpg9UmrwPLefkxiSEAbYl)
returned all five execution records and exited 1 for four failed plans.

| Plan | Ready modules | Test commands with exit / reached tests | Passing objectives | Kiri minutes | Input characters |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Base](results/pilot-2026-12-23-catalogue-base.jsonl) | 2 | 9 / 8 | 4/15 | 55.58 | 0 |
| Assisted, first | 2 | 9 / 8 | 4/15 | ≈49.09 | 503,091 |
| [Assisted, final](results/pilot-2026-12-23-catalogue-janura.jsonl) | 2 | 9 / 8 | 4/15 | 53.67 | 680,033 |

Janura answered ten of 17 initial requests and two of six correction requests.
The other 11 reached the limit before an answer began. Peak module input was 93,572
characters in a round. Alacritty, Healthchecks, NormCap and Paperless used the base plan.
Only LLDAP contributed a partial plan. Kiri ran two corrections. The server stayed
`not_started` and the loop stopped at `same_failure`. No additional objective was
gained or lost through assistance. Keep the [three-pair decision](#d193-on-23-december-2026).

The initial time subtracts two correction intervals (137.1 and about 138.1 seconds)
from the final total. The second interval ends at the case receipt. Count each VM once.
Including waits, base and assisted VM times totalled 3,425.5 and 7,127.2 seconds.
They recorded 26 and 33 one-time public host approvals respectively.

### Django controls outside the pilot

For [Wger and NetBox](results/pilot-2026-12-23-catalogue-django.json) use the base settings
with `--only netbox,wger --parallel 2`. Both projects declare direct and coverage variants.
The [control](https://modal.com/apps/alfio-caprino/main/ap-zdp9IlMrOm7uz5tEbcTwLy)
took 2,111.1 VM seconds and recorded four one-time approvals on Wger.
Wger selected the direct command and stopped during setup on a missing `DJANGO_DB_ENGINE`.
The [explicit CI settings](../../docs/adr/2026-12-23-offer-unbound-ci-job-settings-only-for-explicit-test-selections.md)
remain a separate choice. NetBox returned exit −1 at the 1,800-second limit without a plan
or test receipt. Its selection is unknown. These observations give no second confirmed
case of a missing `coverage` executable. Keep both controls outside the five-project counts.

The [176 passing checks](https://modal.com/apps/alfio-caprino/main/ap-xeTL1B8pCgGeYYoCeb9Rtb)
include a [replay of both visits](test_pilot_comparison.py). It checks gains and losses
by module and command, including the change of ready service at a constant total.

### When a service starts from an image

**Example.** Cedar's store responds on port 8000. Its checkout has a test command,
but the image only contains the deployed store. Report the HTTP response, the test
required for the launch and the outcome of a separate test run independently.

**Control.** Look for a second checkout with an image, at least one required test
marked `not_run` and `module_tests_need_image_runner` for the same start. A failed
build or a missing execution record does not confirm the same gap. The
[launch decision](../../docs/adr/2026-12-18-try-a-modules-start-whatever-its-tests-say.md)
keeps the result of an independent observer separate from verification of that start.

On Healthchecks both visits above recorded the gap on `docker/docker-compose.yml#services.web`.
The web image answered HTTP 400. The [standalone observer](../module-runtime/observer_suites.py)
tried the selected Django suite. The installation in `coverage.yml#jobs.test.steps.2`
requests APT packages for Ubuntu 26.04, while Kiri prepares Ubuntu 24.04.
The APT rule of those runs skipped that step, including
[installation of coverage](../../examples/healthchecks/commands.json#L194-L217). The
[rule now in force](../../docs/adr/2026-12-26-install-a-ci-jobs-apt-names-on-daodans-image-and-check-each-one.md)
runs it on the image. No pilot run has measured it yet.
The next step exited 127 with no test process. Restoring that executable alone would
leave the image check unresolved.

On 23 December the [Full Stack FastAPI control](https://modal.com/apps/alfio-caprino/main/ap-4u3zl59sldKSrd9hI7r2xK)
used Daodan `591b552d1` and the [same checkout as on 11 December](../ui-flows-auth/measure.json#L465-L588).
Run the [corpus driver](../module-runtime/modal_corpus.py) with `--only full-stack-fastapi --parallel 1`,
verification on, exploration and the planner off. It took 438.3 VM seconds and eight one-time
approvals. Of five declarations, the three selected starts needed a Bun version missing from
the plan. Neither image was attempted. The separate backend pytest invocation stopped before
testing with exit 4. The older image gap remains unconfirmed on this run.

The [11 controlled checks](https://modal.com/apps/alfio-caprino/main/ap-9HgATEnjH4S7OiCzaUaow8)
cover launch selection, image verification and CI prerequisites. The control also exposed
a [separate Compose reader error](../tool-coverage/task-runners-and-containers.md#compose-build-arguments).
Its reproduction on Pocket ID concerns build declarations only. Both projects stay outside
the five-project totals.

### A ready service with no suite in the plan

The [Flower control](results/pilot-2026-12-23-flower.json) on 23 December used Daodan
`61bd6f20d` and the same settings with `--only flower --parallel 1`. Its
[Kiri run](https://modal.com/apps/alfio-caprino/main/ap-vipVEpaKXxs4w64DlLROCO)
took 219.1 VM seconds with four one-time host approvals. Of three declared starts,
Kiri ran `docker-compose.yml#services.flower`. The service answered HTTP 200 at
`/` on port 5555. The worker has a separate unsupported Compose setting.

The [reference](../../examples/flower/commands.json) lists `python -m tests.unit`
under both `.github/workflows/build.yml:60` and `tox.ini:25` for the same module.
The automatic plan recorded zero declared tests and no separate test result.
The service reached `ready` with an empty test list. Healthchecks has a required
test marked `not_run`, so Flower does not reproduce the image runner gap.
Track command discovery separately from the launch response. Flower stays outside
the five-project totals.

## Pilot on 24 December 2026

[Run](https://modal.com/apps/alfio-caprino/main/ap-5leZgqGC9GyK3cZ2LBizNE) · [Five public records](results/pilot-2026-12-24-base.jsonl)

**Three of 15 test objectives passed, down from four. One launch of six is verified and four are observed, as before:
two windows and two HTTP responses.** The control without a model again, at
[`6b2966fe0`](https://github.com/acaprino/daodan/commit/6b2966fe038f2eb3400cc6def22eb60a784f18ce), for two changes: the
[start a systemd service declares](../../docs/adr/2026-12-24-start-a-cargo-binary-with-the-subcommand-its-systemd-service-gives.md)
and the [proxy that downloads for `wget`](../../docs/adr/2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md).
Same five revisions and settings as at [`a0b26b36f`](#pilot-after-the-catalogue-review). The commits between the two
hold other work as well.

**Example.** A server needs a subcommand and a password. Once it has the subcommand it no longer prints its usage: it
stops later and asks for the password. The start still fails, for a cause a person can settle.

| Target | Result | Against `a0b26b36f` |
| --- | --- | --- |
| LLDAP | The server ran as `cargo run --bin lldap -- run`, the word `example_configs/lldap.service` gives, and exited 1 because no JWT secret is set. The image build failed later, by its exit code at `gpg --recv-keys`. Cargo passed 170 tests and failed five | The server had printed its usage and exited 2. The proxy had refused the first `wget` of the image |
| Alacritty | Workspace passed 267 tests. The window opened, zero controls read | Lost suite 4, which is no longer in the plan |
| Paperless UI | HTTP 200 on port 4200, `ready`. Each Angular invocation passed 1,785 tests. Playwright passed 31, one of them on its second attempt | Same |
| Paperless backend | The suite did not start: `hiredis` does not build on Python 3.15.3 | It had run on the image's Python 3.12, with 3,995 passed and 142 failed |
| Healthchecks | HTTP 400 on port 8000, `not_verified`. `coverage` is still missing | Same |
| NormCap | Window opened, two controls read. 398 tests passed, three failed and 13 skipped | Same, now on Python 3.14.6 |

**The two changes.** The server stops and names the variable of its secret. The App now
[asks the person for such a variable](../../docs/adr/2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md), a
change that reached `develop` after this run. In the image the proxy refused nothing (`host_denied` is gone). The
driver keeps only the two ends of a log, without the line of the command that failed, so the step is read from its exit
code. It is 2, as `gpg --recv-keys` gives when it cannot reach its key server, where BusyBox's `wget` gives 1. That gap
has its [row in the register](../../docs/upstream-gaps.md#register-of-forks-and-gaps).

**The two losses.** Neither comes from the two changes. Both commits were already on `develop`.

- `cargo test -p alacritty_terminal --no-default-features` stands only in a CI job that runs on
  [Windows and macOS](../../examples/alacritty/graph.json#L719). Since
  [`e7bbd476`](https://github.com/acaprino/daodan/commit/e7bbd476eb20bd7b3740c63fdd3fa2f327ac5bd4) such a job declares
  no test, although this suite passes on Ubuntu.
- Paperless states Python `>=3.11` and locks with uv. Since
  [`2987079d`](https://github.com/acaprino/daodan/commit/2987079d220bdb1188ca0daeb7e660f3c4105983) the test recorder
  installs a Python in every run, and where uv picks the interpreter it drops the range the project states (`_python` in
  `daodan/core/dynamic/python.py`). It took the latest stable, 3.15.3. The setup of the locked `hiredis` 3.3.0 calls
  `SourceFileLoader.load_module`, which that version does not have. The browser tests of the same project got 3.14.6,
  and the same lock installs there.

  Corrected after this run, not measured again: the recorder now installs a release of the range in the project's
  `uv.lock`, for `>=3.11` the 3.14.6 of the pinned uv's list. The range admits 3.15 too, so it will pick that again
  when the pinned uv lists it. The suite had 142 failures on 3.12, so starting it again does not by itself add a passed
  objective.

**Decision.** The rule of the first ADR, written before the run, asks for three things. The server got past its usage,
and no ready start was lost. The third fails by its letter, since a suite that had passed is gone. The reader adds no
start in that project and an earlier commit removed the suite, so the reader stays.

**Cost.** 2,747.2 VM seconds, 43.40 Kiri minutes and 36 one-time public host approvals. The backend suite that did not
start had taken 487 seconds. The [replay](test_pilot_comparison.py) compares the two records.

## D07.9 · Classification of the 21 pilot targets and candidate run profile

**Example.** In the sample shop, the shipping check fails because it queries a live courier sandbox declared only in one CI script. Because no second project in the pilot shares that cause, it stays a declared gap (`casi: 1`) without project-specific code.

All 21 frozen targets of [D07.1](../module-runtime/README.md#d071--base-pilot-targets-before-execution) (15 test objectives and 6 launch objectives across the five pinned repositories) are classified below from the saved records at [`6b2966fe0`](results/pilot-2026-12-24-base.jsonl), cross-checked against [`a0b26b36f`](results/pilot-2026-12-23-catalogue-base.jsonl) and [`da98aa101` active desktop](results/pilot-2026-12-23-recheck-desktop.json), without running a new full pilot.

### Complete 21-target table

| # | Project | Target (frozen D07.1 labels) | Outcome on `base-1` (`6b2966fe0`) | Cause read from the saved records | Class (DR-D24) | Saved record |
| ---: | --- | --- | --- | --- | --- | --- |
| T1 | NormCap | Suite `5` or `10` (`pyproject.toml#tool.pytest.ini_options`) | Failed (`exit 1`: 398 passed, 3 failed, 13 skipped on Python 3.14.6) | Desktop screenshot portal (`org.freedesktop.portal.Screenshot`) unavailable under headless Xvfb in Kiri (`casi: 1`) | Environment or observer limit | `pilot-2026-12-24-base.jsonl` (`normcap.apps[0].tests[0]`) |
| T2 | Healthchecks | Django suite `1` or `2` (`coverage.yml#jobs.test.steps.3`) | Not started (`exit 127` in standalone observer; `not_run` in Compose image) | `coverage.yml#jobs.test.steps.2` requests Ubuntu 26.04 APT packages, skipped on Kiri's fixed Ubuntu 24.04 image (`DR-D1`), leaving `coverage` absent (`casi: 1`, checked against Wger and NetBox) | Environment or observer limit | `pilot-2026-12-24-base.jsonl` (`healthchecks.other_tests[0].runs[0]`) |
| T3 | Paperless-ngx | Backend pytest `3` or `4` (`pyproject.toml#tool.pytest`) | Not started at `6b2966fe0` (`exit 4`); failed at `a0b26b36f` (`exit 1`: 3,995 passed, 142 failed, 13 skipped, 1 error) | Exit 4 at `6b2966fe0`: Python 3.15.3 picked outside `uv.lock` range (`hiredis` 3.3.0 `load_module`), fixed after the run in PR #220 (picks 3.14.6). The 142/143 failures on Python 3.12 are **not readable from the two ends of the log** (only `services_unreachable` / `ci_step_not_run` survive in public records; `casi: 1`) | Regression (startup on 3.15.3, fixed in PR #220; to confirm on candidate) / This project only (`casi: 1`) | `pilot-2026-12-24-base.jsonl` & `pilot-2026-12-23-catalogue-base.jsonl` (`paperless-ngx.other_tests[0]`) |
| T4 | Paperless-ngx | Angular unit suite `16` or `28` (`angular.json` / `package.json#scripts.test`) | **Passed** (`exit 0`: 189/189 suites, 1,785/1,785 tests; two runs counted once) | — | Reached | `pilot-2026-12-24-base.jsonl` (`paperless-ngx.apps[0].tests[0..1]`) |
| T5 | Paperless-ngx | Playwright browser suite `17` or `29` (`src-ui/package.json#scripts.e2e`) | **Passed** (`exit 0`: 31 Playwright tests) | — | Reached | `pilot-2026-12-24-base.jsonl` (`paperless-ngx.apps[0].tests[2]`) |
| T6 | Alacritty | Workspace suite `1` or `2` (`Cargo.toml` `cargo test --release`) | **Passed** (`exit 0`: 267 tests in 68 s) | — | Reached | `pilot-2026-12-24-base.jsonl` (`alacritty.other_tests[0].runs[0]`) |
| T7 | Alacritty | Terminal suite `4` (`.github/workflows/ci.yml:21` `cargo test -p alacritty_terminal --no-default-features`) | Not in plan at `6b2966fe0` (had passed 132 tests at `a0b26b36f`) | Declared only in `.github/workflows/ci.yml`, whose matrix resolves exclusively to Windows and macOS (`daodanUbuntu = false` since `e7bbd476`; Linux CI is in `.builds/linux.yml`) | Outside section 1.1 Linux CI scope (written decision below) | `pilot-2026-12-24-base.jsonl` vs `pilot-2026-12-23-catalogue-base.jsonl` (`alacritty`) |
| T8 | Alacritty | Wayland feature suite `5` (`.builds/linux.yml:47`) | Not in `base-1` plan (passes 82 tests under explicit Cargo selection) | Declared in SourceHut `.builds/linux.yml`, outside the four programmatic command sources | Kept for model or explicit selection (22 Dec decision) | `pilot-2026-12-24-base.jsonl` (`alacritty.planned`) |
| T9 | Alacritty | X11 feature suite `6` (`.builds/linux.yml:50`) | Not in `base-1` plan (passes 82 tests under explicit Cargo selection) | Declared in SourceHut `.builds/linux.yml`, outside the four programmatic command sources | Kept for model or explicit selection (22 Dec decision) | `pilot-2026-12-24-base.jsonl` (`alacritty.planned`) |
| T10 | LLDAP | Cargo workspace `3` with `4`–`11` (`cargo test --workspace --no-fail-fast`) | Failed (`exit 101` in 525 s: 170 passed, 5 failed across workspace) | Server integration tests time out under workspace-wide Callgrind instrumentation (`service_incomplete`, `tests_failed`; `casi: 1`). Since 26 December they [run once more at normal speed](../recording-time/README.md#result) and pass | Environment or observer limit | `pilot-2026-12-24-base.jsonl` (`lldap.other_tests[0].runs[0]`) |
| T11 | LLDAP | Server check `12` (`docker-build-static.yml:224` `bin/lldap healthcheck`) | Not planned / not run | Project-specific shell step inside Docker build CI workflow against a pre-started server (`casi: 1`) | This project only | `pilot-2026-12-24-base.jsonl` (`lldap.planned`) |
| T12 | LLDAP | LDAP query `13` (`docker-build-static.yml:358`, port 3890) | Not planned / not run | Project-specific `ldapsearch` CI step against a bootstrapped server with `$LDAP_BIND_PASSWORD` (`casi: 1`) | This project only | `pilot-2026-12-24-base.jsonl` (`lldap.planned`) |
| T13 | LLDAP | LDAP query `14` (`docker-build-static.yml:455`, port 3891) | Not planned / not run | Project-specific TLS/LDAPS `ldapsearch` CI step (`casi: 1`) | This project only | `pilot-2026-12-24-base.jsonl` (`lldap.planned`) |
| T14 | LLDAP | LDAP query `15` (`docker-build-static.yml:457`, port 3892) | Not planned / not run | Project-specific secondary `ldapsearch` CI step (`casi: 1`) | This project only | `pilot-2026-12-24-base.jsonl` (`lldap.planned`) |
| T15 | LLDAP | LDAP query `16` (`docker-build-static.yml:459`, port 3893) | Not planned / not run | Project-specific secondary `ldapsearch` CI step (`casi: 1`) | This project only | `pilot-2026-12-24-base.jsonl` (`lldap.planned`) |
| L1 | NormCap | Desktop launch `2` or `4` (`pyproject.toml#project.scripts.normcap`) | Observed, `not_verified` (Qt window in 2 s, 5 elements, 2 controls) | Required suite T1 fails on missing desktop portal (`module_test_failed`) and `base-1` runs with `explore=False` (active desktop visit presses 1 `"Show Menu"` control with linked calls; `casi: 1`) | Environment or observer limit | `pilot-2026-12-24-base.jsonl` (`normcap.apps[0]`) & `pilot-2026-12-23-recheck-desktop.json` |
| L2 | Healthchecks | Web launch `3`–`9` (`docker/docker-compose.yml#services.web`) | Observed, `not_verified` (HTTP 400 on `/` port 8000 in 1 s) | Since `a0b26b36f`, Django suite T2 is in the plan under `verify=True`, cannot run inside the deployed image (`module_tests_need_image_runner`) and exits 127 standalone (`casi: 1`) | Environment or observer limit (written decision below) | `pilot-2026-12-24-base.jsonl` (`healthchecks.apps[0]`) |
| L3 | Paperless-ngx | Frontend UI launch `21`–`24` (`src-ui/package.json#scripts.start`) | **Verified (`ready`)** (HTTP 200 on `/` port 4200 in 9 s, all 3 checks green) | — | Reached | `pilot-2026-12-24-base.jsonl` (`paperless-ngx.apps[0]`) |
| L4 | Paperless-ngx | Backend server launch `40` / `57`–`61` (`granian` in s6-overlay / `runserver` in `tasks.json`) | Not planned on `base-1` (HTTP 302 in separate controlled check) | Declared in s6-overlay rootfs scripts and `.devcontainer/vscode/tasks.json` (outside the four programmatic sources) and requires optional `webserver` group plus a user-supplied secret/key (`casi: 1`) | Needs the person | `pilot-2026-12-24-base.jsonl` (`paperless-ngx.planned`) |
| L5 | Alacritty | Terminal window launch `7` or `33` (`alacritty/src/main.rs`) | Observed (`state: ready` in 11 s, X11 window open, `controls: 0`), not verified under D07.1 | OpenGL/winit terminal canvas exposes zero AT-SPI accessibility controls in both passive and active desktop visits, while D07.1 requires a recorded interaction (`casi: 1`) | Environment or observer limit (outside toolkit UI scope) | `pilot-2026-12-24-base.jsonl` (`alacritty.apps[0]`) & `pilot-2026-12-23-recheck-desktop.json` |
| L6 | LLDAP | Server launch `17`–`31` (`example_configs/lldap.service` `cargo run --bin lldap -- run` & `Dockerfile`) | Not started (`exit 1` on `lldap.service`; `image_build_failed` `exit 2` on `Dockerfile`) | `lldap -- run` gets past usage and stops asking for `LLDAP_JWT_SECRET` (now requested in App dialogue; HTTP 200 with temporary secret); `Dockerfile` stops at `gpg --recv-keys` (`casi: 1`, registered in `docs/upstream-gaps.md`) | Needs the person | `pilot-2026-12-24-base.jsonl` (`lldap.apps[0,2]`) |

**Common defects across two projects: zero.** Every open non-perimetric failure belongs to a single project (`casi: 1`) and receives no project-specific code.

### Paperless-ngx backend failures (criterion 2)

On `6b2966fe0` (`pilot-2026-12-24-base.jsonl`), `pyproject.toml#tool.pytest` exited 4 before collection because `daodan/core/dynamic/python.py` selected Python 3.15.3 and `hiredis` 3.3.0 failed to build; PR #220 fixed interpreter selection from `uv.lock` (`3.14.6`). For the 142–143 test failures observed on Python 3.12 (`pilot-2026-12-23-catalogue-base.jsonl`), the individual failing assertions are **non leggibile dai due capi del log** (only `services_unreachable`, `ci_step_not_run` and `tests_failed` survive in the saved records). Single-project command ready for an on-request recheck (covered by the candidate run `D28.6`, or standalone if needed):

```sh
uv run --with 'modal[api-proxy-support]' python benchmarks/module-runtime/pilot.py --groups base-1 --only paperless-ngx --out runs/d079-paperless
```

### Written decisions on the two lost objectives (criterion 3)

1. **Healthchecks verified launch (L2, `ready` at `da98aa101` → `not_verified` from `a0b26b36f`).** Kept as `not_verified`. The Compose web service still starts and answers HTTP 400 on port 8000 in 1 s, as before. It lost `ready` only because Daodan now recognizes the module's Django test suite in `.github/workflows/coverage.yml`, and under `DR-D3` (`verify=True`) a start whose required module suite has not passed (`not_run` in the deployed image, `exit 127` standalone due to the Ubuntu 26.04 APT guard of `DR-D1`) must not claim `ready`. Calling it `ready` without a passing test check was an optimistic omission.
2. **Alacritty terminal suite 4 (T7, 132 tests passed at `a0b26b36f` → omitted at `6b2966fe0`).** Kept omitted from automatic Linux CI discovery. In Alacritty's `.github/workflows/ci.yml`, `cargo test -p alacritty_terminal --no-default-features` exists solely inside a job whose matrix resolves every row to `windows-*` or `macos-*` (Linux CI lives in SourceHut `.builds/linux.yml`). Before `e7bbd476`, `workflow_linux.mjs` left an all-foreign matrix at `daodanUbuntu = null` (unknown OS) instead of `false`; fixing that imprecision rightly excludes Windows/macOS-only CI jobs from Linux automatic runs. Running `alacritty_terminal` on Ubuntu remains available through explicit suite selection or model proposals, as with suites 5 and 6.

### Candidate run profile (criterion 5, for D28.6)

The candidate run `D28.6` measures a single frozen `develop` commit with green Verify using:

1. **Automatic five-project profile (`base-1`, identical to the 13 historical base records):**
   - `verify=True`, `discovery=False`, `planner=False`, `explore=False`, `automatic_approvals=True`, `skills="off"`, `correct=0`, `memory_gb=None`, `repetition=1`, pins from `benchmarks/module-runtime/pilot-targets.tsv`.
   - Command:
     ```sh
     uv run --with 'modal[api-proxy-support]' python benchmarks/module-runtime/pilot.py --groups base-1 --out <candidate-dir>/pilot
     ```
2. **Separate active desktop visit (outside the passive `base-1` totals):**
   - `KIRI_VERIFY=1 KIRI_EXPLORE=1 KIRI_AUTO_APPROVE=1 KIRI_PLANNER=0 KIRI_CORPUS_LLM=0` on `alacritty,normcap`, keeping desktop interaction counts separate from `base-1`:
     ```sh
     KIRI_VERIFY=1 KIRI_EXPLORE=1 KIRI_AUTO_APPROVE=1 KIRI_PLANNER=0 KIRI_CORPUS_LLM=0 \
       uv run --with 'modal[api-proxy-support]' modal run benchmarks/module-runtime/modal_corpus.py \
       --only alacritty,normcap --parallel 2 --out <candidate-dir>/pilot-desktop.json
     ```
3. **Tool versions in the projected record:** `module_runtime.VERSION_TOOLS`, `preparation/{python,node,jvm,rust}.version_lines`, `dynamic.rust` (`versions.txt`) and `pilot_evidence.project` now retain `versions` (`node`, `npm`, `bun`, `pnpm`, `yarn`, `java`, `python`, `pip`, `uv`, `rustc`, `cargo`) on `apps`, `python` / `python_request` / `versions` on `other_tests[].runs[]`, and `declared_toolchains` on each projected project row.

## D28.6 · Candidate pilot and 20-call measurement at `fa44b825f` on 24 December 2026

[Base run](https://modal.com/apps/alfio-caprino/main/ap-8jkHCuz83HZz0McciItcKH) · [`--only lldap` retry](https://modal.com/apps/alfio-caprino/main/ap-HZvzNoI5K5iz1uXHXhEj7i) · [Five candidate records](results/pilot-2026-12-24-candidate.jsonl) · [Active desktop visit](https://modal.com/apps/alfio-caprino/main/ap-sxlcwutkMZQisEsPwr9CaD) ([receipts](results/pilot-2026-12-24-candidate-desktop.json)) · [Observed calls](https://modal.com/apps/alfio-caprino/main/ap-FTAqkBKjqSZYF6IcvzSsZL) ([receipts](results/observed-calls-2026-12-24-candidate.jsonl)) · [Edited static calls](https://modal.com/apps/alfio-caprino/main/ap-rRQSiJVDi3cKntwg5uUI5y) ([receipts](results/native-edited-2026-12-24-candidate.jsonl))

**Three of 15 test objectives passed and one launch of six is verified (`ready`), matching `6b2966fe0` on the four completed projects while exposing two candidate regressions (`R-0018`, `R-0019`) and one JVM pre-map defect on the 20-call panel (`R-0017`).**

| Project | Candidate `base-1` suites and tool versions | Candidate `base-1` launches (and separate active desktop visit) | Against `6b2966fe0` |
| --- | --- | --- | --- |
| Alacritty | Workspace `cargo test --release` passed `267` tests in `58 s` (`rustc 1.100.1`, `cargo 1.100.1`) | Window opened in `11 s`, `state: ready`, `controls: 0` in both passive (`327.9` Kiri s) and active desktop (`338.0` VM s) visits | Same (`T6` passed, `L5` `ready` window with `0` AT-SPI controls) |
| Healthchecks | Standalone Django observer exited `127` before starting (`python 3.15.3`; Ubuntu `26.04` APT step skipped on `24.04`) | Compose `services.web` answered HTTP `400` on port `8000` in `1 s`, `not_verified` (`324.5` Kiri s) | Same (`L2` kept `not_verified` by written decision) |
| NormCap | Root pytest exited `1` (`python 3.14.6`, `pip 26.2.1`, `uv 0.14.0`; missing screenshot portal) | Qt window opened in `2 s`, `5` elements, `2` controls, `not_verified` (`244.1` Kiri s); active desktop visit (`423.8` VM s) pressed `1` `"Show Menu"` control with `1` linked call | Same (`L1` observed, active press confirmed) |
| Paperless-ngx | Angular passed `1,785` tests twice and Playwright passed `31` (`node v24.24.0`, `npm 12.2.3`, `pnpm 11.15.1`). **Backend pytest (`T3`) still exited `4` (`not_started`) on `python 3.15.3`** | UI `src-ui` answered HTTP `200` on port `4200` in `9 s`, **`state: ready`** (`621.5` Kiri s). Backend `L4` not in `base-1` plan | `T4`, `T5` and `L3` preserved; **`R-0019`:** `uv.lock` `>=3.11` still admits `3.15.3` despite PR #220 (`f20ba6be9`) |
| LLDAP | **Timed out at `1,800.6` Kiri s (`state: blocked`, `cause: "exit -1: "`)** in both `ap-8jkHCuz83HZz0McciItcKH` (`1,837.6` VM s) and `--only lldap` retry `ap-HZvzNoI5K5iz1uXHXhEj7i` (`1,815.3` VM s) | Blocked before returning start receipts | **Regression (`R-0018`):** had completed in `1,062.0` VM s (`1,033.0` Kiri s) at `6b2966fe0` |

**Cost of the pilot slice.** `3,503.8` VM seconds (`3,318.6` Kiri seconds = `55.31` Kiri minutes) for the 5-project `base-1` batch, `1,815.3` VM seconds (`1,800.6` Kiri seconds = `30.01` Kiri minutes) for the single `--only lldap` retry, and `761.8` VM seconds for the two-VM active desktop visit. Per the `D28.6` stop rule, no third `lldap` VM was launched after two deterministic `1,800.6 s` timeouts on the same commit.

**20-call panel on `fa44b825f`.** Following `DR-D25`, `atuin` and `geolibre` were not re-run dynamically (`3,480 s` limit in W3). Across the remaining 8 observed VMs (`967` VM seconds) and all 10 edited static VMs (`3,517` VM seconds), `chi` (`Find`, `ServeHTTP`) and `tinyxml2` (`StringEqual`, `Accept`) preserved all four dynamic confirmations (`2/10` direct, `2/10` dispatch, **`0` false certainties**), while `javapoet` and `klaxon` returned `analyzers: unavailable` and `no-suite` (`4` static and `4` dynamic sites lost) because `container_runner.py` (`2987079d2`) ran their Step 4 Maven/Gradle pre-map models on `mise` `java@latest` (JDK 27, class file major version `71`) instead of Temurin JDK 17 (`R-0017`, the same root cause that dropped `actual`'s two Android Gradle units in `ap-6YvaKCLZkVIj3srHNz0mUQ`). In `ardalis-cleanarchitecture`, `Clean.Architecture.FunctionalTests` stayed `not_started` (`504` recorded sites vs `821`), leaving `AddLoggerConfigs` `site-not-observed` dynamically while keeping its two static candidates.

**DR-D28 targeted recheck on 25 December 2026 (`b01b7dc80`, PR #236 + PR #237).** Only the affected cases were re-run:
- **Pilot `base-1` (`--only lldap,paperless-ngx`, `7644a8117`, [`ap-pNwRSOIL6PHkAJuvcoPvup`](https://modal.com/apps/alfio-caprino/main/ap-pNwRSOIL6PHkAJuvcoPvup), [`pilot-2026-12-25-dr-d28.jsonl`](results/pilot-2026-12-25-dr-d28.jsonl)):** `lldap` completed (`state: ran`, `1,939.8 s`, `dynamic-callgrind-rust` `170 passed / 5 failed` on `rustc 1.91.0`, `4/4` starts accounted, `R-0018` closed); `paperless-ngx` completed (`state: ran`, `1,160.9 s`, `src-ui ready` + `3/3` UI suites passed, backend `dynamic-record-python` `state: ran` on Python `3.14.6` with `3,996 passed, 141 failed, 13 skipped`, `R-0019` closed).
- **20-call panel (`--only javapoet,klaxon`, `7644a8117` / `6c9ade980` -> `b01b7dc80`, [`native-edited-2026-12-25-dr-d28.jsonl`](results/native-edited-2026-12-25-dr-d28.jsonl), [`observed-calls-2026-12-25-dr-d28.jsonl`](results/observed-calls-2026-12-25-dr-d28.jsonl)):** both `javapoet` (`129 s` edited, `6,026` observed sites) and `klaxon` (`323 s` edited [`ap-vhO4NgP8r3eoEzRAzI7uen`](https://modal.com/apps/alfio-caprino/main/ap-vhO4NgP8r3eoEzRAzI7uen), `239 s` / `1,779` observed sites [`ap-a0QJEUizYT7a2KBPDjKdbL`](https://modal.com/apps/alfio-caprino/main/ap-a0QJEUizYT7a2KBPDjKdbL)) returned `fresh` static indexes and `confirmed` dynamic traces, restoring `9/10` static direct concrete, `8/20` dynamic (`4/10` direct, `4/10` dispatch), `13/20` W4 union, and `0/20` false certainties (`R-0017` closed).
