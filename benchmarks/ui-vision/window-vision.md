# A window with no native controls

For two gestures in the same visit, see the [consecutive image experiment](window-sequence.md).
The one-point protocol below remains a separate baseline.

Decision rule set before the measurement. Run TAP ADQL Sandbox (Dear PyGui, empty native
reading) and CTk Theme Builder (partial Tk reading) on their pinned revisions in Kiri.
Keep the ordinary script and the native planner unchanged. With visual guidance enabled, a
usable native reference still takes priority. An empty reading can start a visual session.

In the private display, use one reviewed, non-destructive region of one application window.
Only explicitly approved pixels may leave for the selected Mukade profile. A changed image,
window, focus, geometry, invalid point, missing consent or missing evidence must fail closed.
Use no OCR. Count a point only with confirmed delivery and an independent visible effect.
Count project code separately through the normal recorder and host join. An absent callback
is a gap. Do not enable automatic screen sharing in the product.

## Desktop runs on 18 December 2026

The [measurements](window-vision.jsonl) cover the visible menu bar of the pinned Dear PyGui
app and a CustomTkinter control case. The crop is 210 × 36 pixels. It includes the three menu
headings. The service address, query editor and button that submits a query are outside it.

CTk Theme Builder had 50 native controls. Both runs pressed one on the Tk path, with no
image or model request. The next observation found two applications, so both stopped.
The recorder reached 101 and 100 function IDs respectively, 87 and 86 after removing
the union seen before the gesture. The comparison remains incomplete.

On TAP ADQL Sandbox, Frontier again saw zero native controls. The first hybrid attempt
requested the advisor but the engine failed before its first tool call. No image or
gesture left the driver in that attempt.

With the configured Modal secret and Mukade 0.1.8 on `openrouter-sonnet`, the next
independent start completed the following sequence in a single lease.

| Observation | Result |
| --- | --- |
| Native controls | 0 |
| MCP calls | `ui_snapshot`, `ui_screenshot`, `ui_click_point` |
| Image shared | 1 reviewed PNG, 2,173 bytes |
| Delivered gesture and stable effect | 1 click, 2 states, 1 transition |
| Recorded project functions | 1, [`runRenderLoop`](https://github.com/retifrav/tap-adql-sandbox/blob/f5e16ddc4a1908ae5d303fac7a822fab1e73315a/src/tap_adql_sandbox/__main__.py#L351) |
| Previously unseen functions | 0 |
| Model usage reported by Mukade | 6,856 input tokens, 303 output tokens |
| Time | 25 s in the driver, 75.46 s including preparation |

**Keep this as an opt-in benchmark.** The visual handoff worked on a real application.
The only project function in the interval was already rendering frames before the click.
There is no evidence for a new Python callback. Frontier had no comparable gesture, hence
`comparison: unmeasured`. The session exhausted the one permitted region. Other menus,
new screens, arbitrary windows and an improvement in code coverage remain untested.

## Reproduce

Run `modal run benchmarks/ui-vision/modal_generalize.py --live openrouter-sonnet --vision`.
This explicitly enables metered vision for [reviewed crops](visual-regions.json) in the desktop
comparison. It leaves the original [three-project runs](generalization.md) separate. Each
revision has one index, a native Frontier run, then a hybrid run in a fresh container.
Only the separate advisor sandbox receives the credential. The benchmark app and its
dependencies run in Kiri. The standalone X11 checks use a synthetic window on Modal.

```sh
DAODAN_TEST_XVFB=1 xvfb-run -a -s '-screen 0 1280x800x24' /usr/bin/python3 tests/test_ui_window_pixels.py
```

## What the receipt proves

1. Daodan starts the window and asks Tk and AT-SPI. Only a complete empty reading on an
   opted-in start with a recorder can activate the [visual adapter](generalize.cjs).
   Multiple apps, a failed reader or a truncated reading stop that path.
2. The [X11 helper](window_pixels.py) checks the original XID, visibility, focus and
   geometry on a private display. Only a fresh PNG of the reviewed area can leave Kiri.
   The host checks its size, dimensions and exact SHA-256 against the pinned revision
   before it enters the private advisor channel. No matching policy means no screenshot.
3. The same [session](ui_agent.py) and prompt serve every reader. Mukade receives
   an MCP image block and can choose one point within the crop. A full-window digest stays
   with the driver. The point expires with the image, including on failure.
4. The helper rechecks the visible frame, moves the pointer and rejects changes outside
   the region. It serializes the final check and XTEST press on the private X server.
   X RECORD must see both button events delivered to the original window at the requested
   point. After restoring the pointer, two stable frames must differ from the original
   outside the region. A hover, a lost receipt or a click alone cannot pass.
5. A changed display proves a visible effect only. The driver reports the Python recorder
   interval separately. The host resolves its sites against the index. No visual
   point is replayed. A further screen requires a new reviewed region.

The pilot reuses python-xlib and installs the distribution's Pillow only in visual
benchmark containers. Neither adds a project dependency or changes the security inventory.
PyAutoGUI and Midscene's ComputerDevice can dispatch input. They do not report the X server's
delivery of both events to the target window.
