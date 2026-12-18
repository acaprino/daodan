# Consecutive visual gestures on a real window

Decision rule recorded before running the experiment. Keep the one-point run reproducible.
Use the same pinned TAP ADQL Sandbox (Dear PyGui) in Kiri and the native CTk Theme Builder
control. Use two different, independently reviewed local controls in the first app.
The control case must keep using its native references without sharing pixels.

Count the sequence only if Mukade uses two fresh images in one session, two distinct
points are each delivered to the same window and both yield independent, stable visible
effects. Require two recorder intervals and check the counts and order outside Kiri.
Compare each interval with the pre-gesture baseline before claiming new project code.
A missing or repeated approval, stale frame, ambiguous view, missing receipt or failed
second gesture must not authorize another click or erase a prior confirmed gesture.
Keep the generic prompt, the existing budgets and the default-off setting. No external
lookup, form submission, screenshots or point coordinates in the published evidence.

## Result on 18 December 2026

**Two visual clicks in one visit reached one new Python function.** TAP ADQL Sandbox
published zero native controls. The [run records](window-sequence.jsonl) show three
observed states and two confirmed transitions. The model used one `ui_snapshot` and
two consecutive pairs of `ui_screenshot` and `ui_click_point`. No gesture was replayed.

| Interval | Visible step | Joined project functions |
| --- | --- | --- |
| Before the first gesture | Main window | `runRenderLoop` |
| First gesture | Open Tools | `runRenderLoop` |
| Second gesture | Open Simbad IDs | `runRenderLoop`, [`showSimbadIDsWindow`](https://github.com/retifrav/tap-adql-sandbox/blob/f5e16ddc4a1908ae5d303fac7a822fab1e73315a/src/tap_adql_sandbox/simbad.py#L194-L196) |

The callback's sites appeared only in the second closing interval (mark 4). They were
absent at startup, at both opening marks and after the first click. The callback hides
the menu entry and shows the form. The visit stopped without submitting anything.
Frontier alone never had a target. Its coverage is unknown, so the benchmark reports
`comparison: unmeasured`. The gain above is within the guided visit.

This run used Mukade 0.1.8 with `openrouter-sonnet`, two PNGs totalling 4,210 bytes,
12,270 input tokens and 607 output tokens. The driver took 35 seconds. The guided run
took 92.86 seconds including preparation. The result supports further benchmarking,
with automatic screen sharing still off in ordinary analyses.

CTk Theme Builder exposed 50 native controls. Both visits took one native action, used
zero model tokens and reached the same 94 project functions. Both stopped when a second
application appeared. The case checks native priority only. It still has a partial
Python index and the comparison is incomplete.

## Reproduce

Run `modal run benchmarks/ui-vision/modal_generalize.py --live openrouter-sonnet --sequence`
from the repository root. This can spend model credits. It uses the two desktop inputs,
an independent Frontier baseline for each, and a fresh Kiri launch for each guided visit.
The [one-point configuration](window-vision.md) remains available with `--vision`.

The [approved crops](visual-regions.json) are local evidence for this pinned revision.
The first contains the Tools heading. The second contains the menu entry that opens
[the Simbad IDs window](https://github.com/retifrav/tap-adql-sandbox/blob/f5e16ddc4a1908ae5d303fac7a822fab1e73315a/src/tap_adql_sandbox/simbad.py).
That callback shows the window. Querying the service would need another gesture.
There is no approved image of the form. Each crop has a single control, so the trial
tests continuity. Choosing among several candidate routes is outside its scope.

## From one gesture to the next

1. The [X11 reader](window_pixels.py) looks for exactly one unused match on screen. Order in
   the approval file has no effect. The full visible frame and focus must still match when
   the adapter requests a capture. Only the approved rectangle leaves the display worker.
2. The [host](generalize.py) rechecks the digest and dimensions, consumes the approval and
   provides one MCP image. The model uses the latest snapshot ID and image ID. A new
   point needs a new capture even in the same Mukade session.
3. [The driver](generalize.cjs) verifies delivery and a stable effect under separate
   recorder marks for each point. It then reads the same window again. A persistent menu
   heading cannot renew its approval. No remaining match, several matches, or a missing
   response end the visit without another click.
4. The host checks gesture order against the driver report. `visual.confirmed` counts
   verified gestures. `visual.complete` also requires the recorder boundaries and a clean
   stop after at least two gestures. `per_press` lists the joined project functions in
   order. An empty list means no joined function and a null entry means no interval.
