# ConvertX after account setup

[UI experiments](README.md) · [Agent](agent.md) · [Python recorder](step7.md)

**One extra interaction with the history list reached three more browser functions.**
The ordinary explorer submitted setup once and saw History. The agent continued in that
tab, opened History and checked Select all on an empty list. Both guided paths reached
the same code.

## Results

[Recorded runs](convertx-kiri.jsonl), 17 December 2026. One fresh Kiri container per row.
The two live sessions used Mukade 0.1.8 with the selected `openrouter-sonnet` profile.

| Mode | Verified presses including setup | History opened | Select all checked | Browser functions | MCP rounds | PNG bytes sent |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| `script` | 1 | No | No | 1 | 0 | 0 |
| `native` | 3 | Yes | Yes | 4 | 3 | 0 |
| `fallback` | 3 | Yes | Yes | 4 | 4 | 1,083 |

Both live runs recorded on 17 December (`convertx-kiri.jsonl`) used a predetermined two-step
goal (`Open History and check Select all once on the empty Results list. Never delete or
convert anything.`) and a single permitted control per step.

The [probe](convertx_probe.py) and [driver](convertx.cjs) now run open-ended exploration with
the generic goal from [`ui_agent.py`](ui_agent.py):

> Explore the application, discover new features, and avoid repeating actions already taken.

In open exploration `convertx.cjs` exposes all operable same-origin controls on the active
page without a target whitelist or completion oracle, and `Session` prunes self-links,
already-attempted `(screen, control)` actions and links to visited routes with no remaining
local controls. In `fallback` mode the initial arrival withholds the header navigation links
and offers a lossless crop of the navigation bar, resolving `ui_click_point` to whichever
operable control lies under the chosen pixel before returning to native references.

## What counts

The [ordinary explorer](../../daodan/core/dynamic/explore.cjs) measures V8 precise coverage
around each press and removes functions seen while idle. The app builds its client with
linked source maps. For this pinned revision, count distinct file and line pairs at these
function starts, including the anonymous callback. The [probe](convertx_probe.py) fails
on missing, unexpected or misattributed calls.

| Press | Mapped source | Function |
| --- | --- | --- |
| Submit setup | [public/script.ts L141](https://github.com/C4illin/ConvertX/blob/6c4e3eca96b831efae1932bcd77bc9914e514bd4/public/script.ts#L141) | `updateSearchBar` |
| History | No additional function | Same-origin navigation to `/history` |
| Select all | [public/history.ts L45](https://github.com/C4illin/ConvertX/blob/6c4e3eca96b831efae1932bcd77bc9914e514bd4/public/history.ts#L45) | `change` listener |
| Select all | [public/history.ts L39](https://github.com/C4illin/ConvertX/blob/6c4e3eca96b831efae1932bcd77bc9914e514bd4/public/history.ts#L39) | `updateDeleteButton` |
| Select all | [src/helpers/historySelection.ts L1](https://github.com/C4illin/ConvertX/blob/6c4e3eca96b831efae1932bcd77bc9914e514bd4/src/helpers/historySelection.ts#L1) | `selectionState` |

These are browser observations. Bun server calls and graph edges remain unverified.
The two guided presses each retained a `call_tree_not_recorded` gap. The script has no
guided intervals to check. A zero in that column says nothing about backend coverage.

## Decision rule

1. Require one successful setup, an arrival with same-origin links, no failed press, all
   visits closed and a final SQLite count of one user, one job and zero filenames. Inspect
   only counts after shutdown. The script passes if it stops at the expected baseline.
2. For open-ended guidance, expose all operable same-origin controls on the current page
   (excluding external origins, downloads, new tabs and unfillable password/file forms).
   Require zero repeated `(page, role, name)` actions, no self-navigation, at least two
   distinct routes visited and at least three additional mapped client functions beyond the
   setup baseline, with a single trusted click per gesture.
3. Require one tool per round, final `DONE`, clean channel closure, and either zero images
   (`native`) or one navigation-bar PNG (`fallback`). For the visual gesture recheck the crop
   bounds and pixels locally before delivery. No form values, URLs with query strings, source
   files or full screenshots are part of the model request.

## Reproduce

Use a Linux Modal VM with Daodan's Kiri engine, the [pinned Mukade CLI](agent.md#reproduce)
and the [ConvertX revision](../../examples/convertx/source.json). Keep the archive outside
the checkout. The probe checks its SHA-256 before extraction. It installs Bun, installs the
locked dependencies, builds CSS and client scripts and runs the app and browser inside
Kiri only. No external conversion tools are needed. The measured runs used Kiri 0.3.2,
Bun 1.4.4 and Playwright Core 1.64.1 with Chromium headless shell 1248. There were no
additional network approval requests.

```sh
rev=6c4e3eca96b831efae1932bcd77bc9914e514bd4
archive=$(mktemp)
curl -fLsS "https://codeload.github.com/C4illin/ConvertX/tar.gz/$rev" -o "$archive"
python -B benchmarks/ui-vision/convertx_probe.py script "$archive"
```

For live runs, select a permitted remote profile in `DAODAN_UI_ENGINE`, provide its key
to the Mukade host and opt in with `DAODAN_LIVE_LLM=1`. The two commands below can incur
charges. The fallback command authorizes sharing the History crop for this fixture.
In the recorded runs a private pipe relayed the same JSON lines between the VM and
Mukade on a separate host. The provider key stayed on the Mukade host.

```sh
python -B benchmarks/ui-vision/convertx_probe.py native "$archive"
python -B benchmarks/ui-vision/convertx_probe.py fallback "$archive"
```

[Negative controls](../../tests/test_ui_convertx.py) cover missing observations and false
successes. With `DAODAN_PLAYWRIGHT` set, [the gesture test](../../tests/ui_gestures.test.cjs)
also checks that the second press starts at the current page. The experiment leaves
agent guidance and image sharing off in ordinary analyses.
