# Which parts of the UI explorer should come from upstream?

Decision rule, before measurement, 18 December 2026. Compare the current agent with
[FlowState 9fe9ea5](https://github.com/AnujanKopu/wsm-browser-agent/tree/9fe9ea5b3e034807689f430628a46c70f08eca8c)
and a minimal adaptation. Measure the same browser and desktop fixtures, including
the existing 212 checks. Use both project-shaped routes and visual windows. Keep
the original tests intact. Reject changes that conflate distinct controls, lose
an exact match, weaken image validation, change the author of an action or discard
observed code. Prefer maintained decoding and a small source extraction to a
second browser, database or model stack. Keep inference exclusively in Mukade.

## What runs

The benchmark uses a [small MIT extraction](flowstate_identity.py) from
[engine/identity.py](https://github.com/AnujanKopu/wsm-browser-agent/blob/9fe9ea5b3e034807689f430628a46c70f08eca8c/engine/identity.py).
The [copyright and permission notice](LICENSE.flowstate) ships beside it.
There is one active implementation per signal. Nothing here enables the agent in ordinary step 7.

| Source | Reuse decision | Reason |
| --- | --- | --- |
| FlowState identity | Adapt the segment classifier, three-word SimHash, Hamming distance, screenshot dHash and the index grouping. | The original module imports browser schemas. The extracted functions work on strings and bytes. |
| Pillow | Use its PNG chunk reader, checksum validation, decoder, grayscale conversion and BOX resize. | The host still caps the file at 128 KiB, dimensions at 8192 and area at 2,097,152 pixels. It drops metadata, checks the exact inflated length and requires a valid final chunk. |
| [FlowState Frontier](https://github.com/AnujanKopu/wsm-browser-agent/blob/9fe9ea5b3e034807689f430628a46c70f08eca8c/engine/explorer.py#L224-L268) | Keep its journey accounting idea. Use stable sorting and Daodan's shared NetworkX BFS for replay. | The upstream queue consumes a turn at selection. Daodan can offer several choices, then count the actual gesture. A same-screen click can run new code. |
| [FlowState families](https://github.com/AnujanKopu/wsm-browser-agent/blob/9fe9ea5b3e034807689f430628a46c70f08eca8c/engine/families.py#L700-L738) | Keep sampling as a policy. | Upstream needs URL evidence and a compatible structural pair. Native desktop controls can lack URLs. Verified duplicates also require matching recorder evidence here. |
| [Midscene 1.20.1](midscene.md) | Keep the SDK and the isolated planner comparison. | Its planner finished three live fixture tasks. Its stock executor clicked a replacement target. The checked executor refused it. |
| [Alumnium and Agent TARS](../../docs/research/prompt-ui-tools.md) | Keep goal separation and native/visual tool selection as design inputs. | Alumnium plans over an XML tree. TARS registers parallel browser and GUI tools. Neither provides the existing checked gesture and code interval contract. These two decisions come from source review. |
| [Playwright](agent.md) | Retain the existing page and browser actions. | The agent needs the same live document, references and event evidence after handoff. |

The old screen search visited every node. The index now groups live nodes by container and
context. A later capture updates the same node. On the [five-node fixture](../../tests/test_ui_memory_and_planner.py)
the repeated page requires one comparison. Within a group an exact match still takes precedence.
Hashes live for one session. The new text and image projections can change fingerprint values.
No hash authorizes a click.

## Results on 18 December 2026

The [records](upstream-reuse.jsonl) cover the isolated upstream probe and two pairs
of real project runs. The adapted column below comes from Daodan's regression tests.

| Probe | Original FlowState | Adaptation |
| --- | --- | --- |
| Counter 1 → 200 | Same text hash | Same text hash |
| 保存 and 削除 | Same text hash | Distinct, beyond the 6-bit threshold |
| 18 × 16 ramp with a small bright patch | 1 bit | 1 bit |
| Same ramp with alternating columns inverted | 24 bits | 64 bits, preserving the previous test |
| A similar entry precedes the exact entry | First, similar | Second, exact |
| Inverted canvas with unchanged structure | Matched an existing state | New state |

FlowState uses ASCII tokens and Lanczos resampling. The extraction keeps Unicode words,
drops standalone numbers and preserves the previous gradient direction and bit order.
The host retains independent control flags, so a change in selection or availability
cannot be hidden by text or pixel similarity.

| Project in Kiri | Before and after | Limit |
| --- | --- | --- |
| [ConvertX](../../examples/convertx/source.json) | Same three guided clicks, four states, three edges, four browser sites and no pending controls. | Bun recording was off. The three server intervals were unavailable. |
| [CTk Theme Builder](../../examples/ctk-theme-builder/source.json) | Same one confirmed click and the same set of 94 declarations. Removing the union seen before the click in either run leaves the same 80. | Partial Python index. A second Tk application stopped both runs with `multiple_apps` and 30 pending controls. |

These are deterministic runs with no model calls. Neither project measures visual
similarity on a live canvas. The image comparisons above use synthetic crops.

The 212 original checks passed before and after the change. Five regressions cover
Unicode, restricted lookup, late crops, invalid PNGs and a two-hop replay. Another
86 reader, navigation, click and image checks passed, for **303 checks** in total.
Across the three original agent modules and the new extraction the size went from
2,256 to 2,178 lines, excluding tests, probes and documentation.

## Reproduce

Run the comparisons on Modal, with project code confined to Kiri and live inference off.
For stock FlowState, stage just the pinned `engine/identity.py`, `engine/schemas.py`, license and
[probe](flowstate_probe.py) in a fresh project. Supply binary wheels for Pillow 13.0.0 and
pydantic 2.14.4 with dependencies for CPython 3.13 on musllinux x86-64, unpacked at the
project root. Run `python -B flowstate_probe.py` via `container.run_in_container` with
`container.PROXY_IMAGE`. Only the two upstream modules run. The two index entries are
seeded explicitly to measure lookup order independently of enrollment.

Use [the memory tests](../../tests/test_ui_memory_and_planner.py) for the corresponding
Daodan cases. To update the extraction, compare the pinned file and license against the
candidate revision, repeat both probes and repeat the two project runs before changing the pin.

For the project controls use `frontier` in [ConvertX](convertx.md) and
[CTk Theme Builder](generalization.md). Compare Daodan `005c91094` and the adapted benchmark
on the same source pins and CTk index. Keep the two CTk output directories separate.
Compare actual sites and declarations as sets. Timing includes installation and cache effects.

For the UI checks use the Modal test setup from [the agent](agent.md) with Chromium,
Midscene 1.20.1, the scripted Mukade endpoint and Xvfb. Point `NODE_PATH` at the
same installed modules as `MIDSCENE_NODE_MODULES` for the reader tests.
Run these commands in the Modal VM from the repository root.

```bash
node --test tests/ui_gestures.test.cjs benchmarks/ui-vision/{generalize,readers}.test.cjs
python -B -m pytest -q tests/test_ui_{hybrid,convertx,agent,memory_and_planner,generalize,dialogue_session}.py
python -B -m pytest -q tests/test_ui_{guided,vision_benchmark,navigation_benchmark,click_benchmark}.py
DAODAN_TEST_XVFB=1 xvfb-run -a -s '-screen 0 1280x800x24' /usr/bin/python3 tests/test_ui_window_pixels.py
```
