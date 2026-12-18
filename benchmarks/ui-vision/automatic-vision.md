# Automatic fallback on a private X11 display

Decision rule recorded before measurement on 18 December 2026. Compare a window with no
native controls (TAP ADQL Sandbox) and a partial Tk reading (CTk Theme Builder) in Kiri.
Also move painted controls on a private test display without updating any saved position.
Exercise both a fully visual window and one with a remaining native control.

Locate candidate areas from the response of the window to pointer motion, with no press.
The reader may capture locally only on the private display. Skip ambiguous windows and
unstable screens. Never release arbitrary pixels. Authorize content independently of where
it was found, and require a separate grant for input. A native recommendation takes
priority. A failed or truncated reading cannot authorize a screenshot.

Count a successful fallback only when the current area is found without coordinates from
a fixture, the crop is verified outside the container, and a point has a delivery receipt
and an independent stable effect. Count code through the recorder separately. Keep the
existing fixed-region controls and ordinary step 7 unchanged. Test without a live model
first. Do not send unreviewed content or persist screenshots or application coordinates.

## What the pilot does

The [ordinary window driver](../../daodan/core/dynamic/app.cjs) offers a separate point
dispatcher to the benchmark only on explicit opt-in. The [adapter](generalize.cjs)
can retain the native controls of one application alongside a visual target. It rechecks
the native reading before acting. A failed scan leaves only independently revalidated
native references. Empty native readings still require an unambiguous X11 window.

The [reader](window_pixels.py) uses the existing private display, XTEST and Pillow.
It samples at most 224 positions, looks for a repaint containing the pointer, restores
the pointer and compares the entire frame with the original. The first search covers
the visible window. The revised search after a point covers the bounds of the stable
effect outside that control, bound to the exact post-click frame. This reduces the
risk of moving over unrelated menus. The bounds stay inside Kiri.

The [host](generalize.py) sends only the reviewed SHA-256 values for the pinned
revision from the [existing sequence](visual-regions.json). The search receives
no saved control positions or dimensions. Exactly one matching candidate is required.
The host checks the PNG again and consumes the approval. The driver requires a fresh
image ID and a point inside the crop. X RECORD checks delivery and the reader checks
a stable change outside the control. Only the recorder can attribute project calls.

## Measurements on 18 December 2026

These are [benchmark records](automatic-vision.jsonl) from a Modal VM. Each visit had
a fresh Kiri launch. Mukade 0.1.8 exercised the real MCP interface with the scripted
offline endpoint. Its existing narrow-strip rule picks a point inside the image. No
external model interpreted these images. The [live sequence](window-sequence.md) used
fixed regions and is a separate measurement.

- **TAP ADQL Sandbox** exposed zero native controls. The initial search located four
  responsive areas. Exactly one matched the approved Tools image. The first version
  repeated a full-window scan after the click. It retained one confirmed gesture and
  one recorded interval, then stopped at `observation_failed`. The interval contained
  only `runRenderLoop`, already active at startup.
- **TAP ADQL Sandbox, revised search.** The second hybrid record limits the second
  search to the stable change. It found one candidate there. Two fresh crops
  (4,210 bytes in total) yielded two confirmed points, three states and two recorder
  intervals. The second interval added [`showSimbadIDsWindow`](https://github.com/retifrav/tap-adql-sandbox/blob/f5e16ddc4a1908ae5d303fac7a822fab1e73315a/src/tap_adql_sandbox/simbad.py#L194-L196)
  within this visit. The native visit had no action to measure, so the comparison
  remains `unmeasured`. The driver took 32 seconds. The visit took 88.09 seconds.
  The two records establish the observed outcomes. The first failure's precise cause
  was unavailable.
- **CTk Theme Builder** exposed 50 native controls. The visual probe returned no usable
  reading (`null` in the candidate counts). Both visits confirmed one native action and
  observed the same 94 project functions. Both stopped at `multiple_apps`. The Python
  index was partial. There was no image handoff. This case measures native continuity.
- **Private Xvfb fixture** painted one control at two positions with the same grant.
  The scans delivered no clicks. A fresh capture at the second position allowed one
  confirmed click. A repeated request failed. The adapter tests cover a remaining
  native reference, a point, new native references and stale commands.

## Limits and reproduction

Hover can change a menu or trigger application logic. Sampling can miss small, static,
slow or overlapped controls. Identical reviewed content at two sampled locations is
ambiguous. The method cannot share an arbitrary new screen. Even a theme change may
invalidate a grant. A native tree with some controls still needs independent evidence
that the missing command can be reached visually on that particular app.

The Modal entry point is `modal run benchmarks/ui-vision/modal_generalize.py --automatic`.
The measurements above used the worker directly with `--automatic --offline` in an
already prepared VM. The optional live mode requires explicit `--live openrouter-sonnet`
and can incur model charges. The reader adds no package to the ordinary product or
the project's dependency inventory.
