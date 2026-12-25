# W4 · From a browser gesture to a stored effect

22 December 2026 · [Labels and decision rule](README.md#d081--two-flows-from-the-gesture-to-the-effect)
· [Evidence](results/web-flows.jsonl) · [Separate comparison of 20 calls](w4-calls.md)

## Scope

These are **guided** Chromium visits in Kiri. The driver supplies the starts, user setup
and gestures from the two reference projects. Daodan's [press journal](../../daodan/core/dynamic/explore.cjs)
at `d82ba3c88` assigns the run and press numbers and matches answers by browser request identity.
The public example pins and each cited source line are checked before starting. The two
[reference graphs](../../examples) supply the routes. The [replay](test_flow_probe.py) joins
each recorded gesture to the appropriate reference handler with Daodan's route matcher.
This tests collection and reconciliation. Automatic selection of a command, discovery of a
workflow and inference of all the routes in a new project remain outside this measurement.

The fixture checks the setup, button and confirmation before returning a record. Each
`trials` element contains the browser records and independent observations for that
visit. Each request carries the same visit ID with its own press number. In the shop,
array positions follow the two clicks except where the control specifies a single final
read. The outcome check reads the observations before comparing them with the arm label.
A missing step, two visit IDs in a sequence or a mismatch between the screen and storage
cannot certify an effect. No cookies, form bodies, query values or live cart IDs are exported.

## Linkding

[Run](https://modal.com/apps/alfio-caprino/main/ap-e0AyelgCfwTE78piLEi2uU)
· [Revision](../../examples/linkding/source.json) · [Graph](../../examples/linkding/graph.json)

- **1–4.** Run `make init`, `npm run build` and `make serve` with Django reload off for
  recording. A test account signs in through Django's test client. Each visit opens a new
  form with a distinct reserved address, title and automatic close. SQLite starts with
  zero matches. Snapshots stay disabled. Only the second visit installs the labelled trigger.
- **5–11.** **Save and close** submits one `POST /bookmarks/new`. The reference form at
  `bookmarks/templates/bookmarks/new.html:12` targets `bookmarks/views/bookmarks.py::new`.
  Both recorder intervals contain the call to `save` in the view at 225, `create_bookmark`
  in the form at 97 and `save` in the service at 35. These are distinct executed sites.
  Python reports zero-based lines. The records use one-based source lines.
- **12–16.** Both POSTs return 302. Chromium links the redirect to the original request,
  loads `/bookmarks/close` and shows “You can now close this window.” The normal visit
  then finds the expected link and title in the list and exactly one matching database
  row. The control finds neither. **The control is missing the bookmark.**

The reserved address cannot confirm successful metadata retrieval. This test covers the
labelled save, list and row. It does not measure asynchronous enrichment or snapshots.

## Robot Shop

[First run](https://modal.com/apps/alfio-caprino/main/ap-NogoRHGWU8uyWiI5xfNHRm)
· [Revision](../../examples/robot-shop/source.json) · [Graph](../../examples/robot-shop/graph.json)

- **1–9.** Start the original catalogue, user and cart Node services with MongoDB 5,
  the repository's product seed and Redis 6.2 in a Kiri pod. Use nginx with the project's
  template, tracing off and separate loopback ports for the shared network. The browser
  receives the original AngularJS 1.6.7 scripts fetched during preparation. Fonts, ratings,
  payment and shipping are outside the path. Enter from the home page through Robot to
  Stan. Check the €67 price, anonymous cart, empty menu, quantity one and absent Redis key.
- **10–18.** Two presses of **Add to cart** send separate requests to the same URL.
  The reference route at `web/static/js/controller.js:203` goes through nginx at
  `web/default.conf.template:69`. Each request reaches `cart/server.js:139` with
  the prefix removed. Structured service events for that cart distinguish article
  lookups from cart reads. Pricing and merge rules come from the cited source.
- **19–25.** Redis monitoring sees two `SETEX` writes with a one-hour expiry. The
  fixture reads only the totals from the synthetic responses and checks the confirmation,
  menu and stored item independently. In the normal visit the two HTTP 200 replies,
  writes and menu show 67 then 134. Direct reads show one then two units of Stan.

The first negative attempt is retained. The two product lookups alternated with the cart
reads. The second write reached 134, so the intended race had not happened. The run failed
the control. Its normal visit remains a separate, complete observation.

[Control retry](https://modal.com/apps/alfio-caprino/main/ap-gUvyV7GW9bOhjFpkFFvztA).
Enable the Chromium Network domain before disabling the cache. With Redis paused for
five seconds, the two requests went out at 17 and 50 ms. Both product lookups preceded
either cart read. Chromium held one response **after** it reached the browser so that
the first “Added to cart” message could clear before the second appeared. The two
confirmations were visible at 5,345 and 8,142 ms. The two writes, response totals and
menu readings all stayed at 67. Redis ended with one unit. **The second addition was lost.**

The journal closed the first interval with `unanswered` because the other click had
already started by the time the reply arrived. The second interval retained its own
200. For this fixture only, Playwright separately followed each original request to
its response. Both returned 200. This independent measurement never fills in the
missing journal status. The overlapping service events establish the race for the
pair. They cannot say which of the identical writes won.

## Repeat after the example refresh

At `828857169`, after [the example refresh](https://github.com/acaprino/daodan/pull/178),
both guided visits and their negative controls passed on the first attempt in fresh Kiri VMs.
[Linkding](https://modal.com/apps/alfio-caprino/main/ap-ZNG1R7A7hbV2zbQiPqHM9S) returned 302 on
both visits. Only the normal save left a bookmark. [Robot Shop](https://modal.com/apps/alfio-caprino/main/ap-w1nLycw7jX9xnfeX5VjFCz)
stored two items worth €134 on the normal visit and one worth €67 after the overlapping clicks.
The journal again left the first overlapping request unanswered. The two drivers took 62 and
96 seconds. The [replay](test_flow_probe.py) requires a complete set of trials per Daodan revision
and retains the original failed setup separately.

## Candidate repeat at `fa44b825f` on 24 December 2026 (`D28.6`)

On frozen candidate commit `fa44b825fc433c6ef55349ce79f1f63f29440716`, behind PR #221's transparent gateway,
both guided visits and both paired negative controls again passed on the first attempt in fresh Kiri VMs
([records appended to `web-flows.jsonl`](results/web-flows.jsonl)):

- **[Linkding](https://modal.com/apps/alfio-caprino/main/ap-3gGbUQk1Bx0DADW5Yx7mCn) (`77 s` driver / `77.93 s` pytest):**
  both `POST /bookmarks/new` presses returned `302` to `/bookmarks/close` with the three recorded Python call sites
  (`bookmarks.py:225`, `forms.py:97`, `bookmarks.py:35`); the normal trial stored `1` visible row (`verified`) and the
  SQLite trigger control stored `0` (`missing bookmark`).
- **[Robot Shop](https://modal.com/apps/alfio-caprino/main/ap-yMCRiOyNJ3aJl3SvB1sHUh) (`94 s` driver / `95.56 s` pytest):**
  one temporary host approval (`ajax.googleapis.com`); the normal visit recorded `[67, 134]` and `[[1, 67], [2, 134]]`
  (`verified`), while the 5-second Redis pause overlapped both lookups before either cart read and left `[67, 67]` with
  `[[1, 67]]` (`missing second item`). Per `DR-D26`, the release declares this promise as a guided proof.

## Reproduction and resource use

Run from the root with a Modal account. Each command starts one disposable VM with
4 CPUs and 16 GiB. Kiri runs the project and its dependencies. The fixture accepts
public host prompts for that analysis alone and records the decisions. For the shop
the project supplies no npm lockfiles. The run uses its dependency ranges and the
service image tags in its Dockerfile and Compose declaration. Future resolutions can differ.

```sh
modal run tests/modal_engine_pytest.py --command 'env W4_FLOW=linkding python -B -m pytest --noconftest -p no:cacheprovider -s -q benchmarks/minimum-product/test_flow_probe.py -k linkding'
modal run tests/modal_engine_pytest.py --command 'env W4_FLOW=robot-shop python -B -m pytest --noconftest -p no:cacheprovider -s -q benchmarks/minimum-product/test_flow_probe.py -k robot-shop'
```

For just the cart control add `W4_CONTROL_ONLY=1` after `env`. Require two lookups before
the first cart read. A failed setup cannot supply a successful control. The recorded
driver times include checkout, preparation and execution. The original runs total 265 seconds
(59 + 122 + 84). The three initial setup and instrumentation diagnostics,
VM startup, shutdown and separate test suites are outside that total. The runs
did not return a monetary invoice.

To check the saved trials, graph comparison and labels without starting either application:

```sh
modal run tests/modal_pytest.py --args 'benchmarks/minimum-product/test_flow_probe.py benchmarks/minimum-product/test_flows.py benchmarks/minimum-product/test_edited_calls.py -q'
```
