# Does the hybrid explorer reach more project code?

Decision recorded before the three runs. Start from the revisions in the two example source files
(healthchecks and ctk-theme-builder) and the gui-python case tap-adql-sandbox. Build one index
through step 6 per revision. Use separate Kiri runs for the script, Frontier and Frontier with
Mukade on exhaustion. Give the planners the same initial UI and up to eight gestures each.
Keep the ordinary script as a reference and report its actual workload separately if it differs.

Count distinct project declarations joined to actions, beyond startup. Compare sets, including losses.
Report missing observations as gaps. Track failed gestures, time and model usage separately. Never let
the model bypass the adapter's safety checks or send an unmasked application image.

Keep the experiment outside step 7 unless the hybrid adds verified project code over Frontier in
at least two applications, without losing verified coverage or weakening safety. Even then AI must
remain off by default.

## Decision on 18 December 2026

**Keep the hybrid in the benchmark.** The planner handled every confirmed action. The
three hybrid starts used zero advisor leases and zero model tokens. These runs test when
to hand over, and give no evidence about the quality of a model's choices after handover.

| Project | Frontier clicks | Hybrid clicks | Raw functions, Frontier / hybrid | After excluding calls already seen, Frontier / hybrid | Stop |
| --- | ---: | ---: | ---: | ---: | --- |
| Healthchecks | 8 | 8 | 11 / 11 | 5 / 5 | Gesture limit |
| CTk Theme Builder | 1 | 1 | 94 / 100 | 80 / 80 | Second Tk application, incomplete |
| TAP ADQL Sandbox | — | — | — | — | No usable reader |

The [separate visual follow-up](window-vision.md) enabled one reviewed crop on the same
Dear PyGui revision. The hybrid session verified one click and a visible change, with
zero new project functions in the interval. These results belong to a different configuration.

Both guided arms used the same sequence of controls on each measurable project.
The last count excludes the union of functions seen before the first press in the
two runs. This is a conservative diagnostic added after the runs. It can remove real
work that ran both at rest and during a gesture. A dash means no measurement.

On Healthchecks both arms had eight confirmed intervals and eight distinct UI states.
The internal session reported 41 declarations including aliases and external symbols.
Only 11 distinct IDs resolved to project functions or methods. Service calls outside
the instrumented Python process remain unobserved.

### Workload and timing

| Project | Arm | Confirmed / failed / skipped | Intervals with joined calls | Raw functions | Driver seconds | Total seconds |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Healthchecks | Script | 295 / 0 / 113 | 253 | 22 | 905 | 973.70 |
| | Frontier | 8 / 0 / 0 | 8 | 11 | 36 | 119.33 |
| | Hybrid | 8 / 0 / 0 | 8 | 11 | 35 | 114.30 |
| CTk Theme Builder | Script | 6 / 34 / 10 | 5 | 107 | 28 | 94.93 |
| | Frontier | 1 / 0 / 0 | 1 | 94 | 9 | 72.24 |
| | Hybrid | 1 / 0 / 0 | 1 | 100 | 9 | 77.48 |
| TAP ADQL Sandbox | Script | — | — | — | 15 | 72.64 |
| | Frontier | — | — | — | 15 | 71.67 |
| | Hybrid | — | — | — | 15 | 73.65 |

The script reached every function the guided runs reached. On Healthchecks it visited
nine pages before the 900-second exploration limit. The script omits empty server
intervals, so the 42 presses without sites carry no coverage claim. On CTk a grab
blocked 34 attempts and one confirmed press lacked a complete recording. The single
run per arm and different limits do not support a speed ranking.

## Reproduce

Run `modal run benchmarks/ui-vision/modal_generalize.py --live openrouter-sonnet` from the
repository root. Omit `--live` for script and Frontier only. The live option authorizes a
metered request if a session actually hands control to the advisor. The advisor alone gets
the Modal secret `daodan-llm`. The client relays masked tool results to the pinned Mukade
process. No images, project files or code intervals enter that channel. No model is needed
to score an action. Each completed stage appends a row to [generalization.jsonl](generalization.jsonl).

| Input | Start in Kiri | Declarations of functions and methods in the index | Step 6 binding rows |
| --- | --- | ---: | ---: |
| [Healthchecks](../../examples/healthchecks/source.json) | Django with SQLite | 4,607 | 258 |
| [CTk Theme Builder](../../examples/ctk-theme-builder/source.json) | Declared Python entry point | 603 | 6 |
| [TAP ADQL Sandbox](../gui-python/cases/tap-adql-sandbox/source.json) | Declared Python entry point | 53 | 1 |

Healthchecks defaults to a Compose image without the Python recorder. All three arms use
the [documented development commands](../../examples/healthchecks/commands.json) with migrations
and `--noreload` to keep one server. The desktop starts come from Daodan's launcher analysis.
The CTk Python index is partial. Its pinned pyperclip 1.8.2 has no wheel usable by the static
indexer's install. The application still starts in Kiri.

## How to read the comparison

1. The script runs with the production limits, including up to 300 presses in the browser or
   40 on desktop. Compare the two guided runs for the effect of a handoff. Script totals give
   context only. Times include installation unless marked as driver time.
2. Both guided runs use one Session, the step 6 routes, the same Frontier and a shared
   eight-gesture ceiling. The web pilot exposes visible, enabled same-origin links outside
   forms and permits only GET and HEAD. It uses Playwright references and checks the actual
   click. It keeps public links available on a sign-in page and leaves the form alone.
3. Tk needs one application, an uncut reading, an unambiguous target and the same reading
   immediately before dispatch. The invocation must succeed and the reading change. Two
   matching reads after the press are required to continue. Losing the next observation
   preserves an already verified action. It makes the comparison incomplete.
4. The host checks the driver result, accepted action order and lease protocol. It resolves
   recorded Python sites using `app._join_control_calls` and counts distinct function or
   method IDs on either side of a joined reference. It excludes startup, client-side
   coverage and failed gestures. An interval can still include background work.
5. A guided browser interval up to 32 KiB also reaches the planner immediately. Larger
   intervals and desktop intervals are scored after the visit. The session's internal
   declaration counter can include aliases and is unsuitable as the coverage measure.
   Missing intervals, failed actions and an uncertain next view preclude a gain claim.
   A run with no handoff cannot establish an AI benefit.

## What changed during the experiment

The first Healthchecks visit was redirected to a sign-in page and stopped with no action.
The benchmark now retains the public navigation links on such a page, with requests restricted
to the same origin. The ordinary ConvertX reader still stops at the login.

The first CTk visit lost its second target between observation and dispatch. The stable-read
check moved that stop to observation, before a second gesture was attempted. A repeat with a
reader diagnostic reported multiple Tk apps after the first theme opened its preview.
The single-application guard remains in force. TAP ADQL opened a visible window but neither
Tk nor the accessibility bus supplied an actionable tree. No independently checked image
region or point receipt was available for that window.

### Background calls

This follow-up was prompted by a difference between two runs of the same gesture. Keep
the raw set difference. Also flag additions seen before a first press in either guided arm.
The host uses `CodeTracker.record_idle` on the recorder files for the opening mark. On
desktop the startup boundary is mark 0 and the opening mark is 1. In the guided browser
the first mark includes startup and the initial page load. A missing mark proves nothing.

On CTk, the hybrid recorded six additional functions in the first gesture interval.
All six were present **before** the gesture in three Frontier runs. They include
`start_update_check`, `_check_for_updates`, `fetch_update_status` and `_apply_update_status`.
No model chose a different action. This explains why attributing every call between two
marks to a UI gesture overstates the evidence. Later timers can still escape this check.

The ledger includes the early attempts under `attempt`. All results were rescored from
the same saved driver files. The Healthchecks script ran in a second Modal VM with a copy
of the same checkout and snapshot. Each arm started with a fresh Kiri execution.
