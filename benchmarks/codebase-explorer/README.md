# Map views at scale

## Question

When a filter hides nodes, does the service keep the same connections and supporting edges?
How much time and memory does projection add on the 12 reference projects?

With an archive of 80,001 entities and 300 nodes in the first graph:

1. How long does the service take to compute a view, and how many bytes does it send?
2. How long does the page take to lay the view out and draw it, and how fast does a selection answer?

On the graphs of real projects:

3. Where does a graph pass the layout limit, and which part of the time causes it?
4. Past the limit, can the part of the graph the page offers be laid out in time wherever the person goes?

## Hidden node projection

These cases measure how the service [projects arrows through hidden nodes](../../docs/architecture/services/hidden-node-projection.md)
before layout. The [decision record](../../docs/adr/2026-12-13-project-simple-paths-by-hidden-component.md)
explains the alternatives. Run the cases on Modal from the repository root.

```sh
modal run tests/modal_pytest.py --args "tests/test_map_contraction.py -q -s"
```

### Method and decision rule

Use the 12 reference graphs with the most `module_edges` in the corpus at `57bb46f0`.
The fixed cases are in [the test](../../tests/test_map_contraction.py). Sort the endpoint names
and show every second, third, fifth or seventh name from the first. Treat each directed edge as
proved. This measures topology on reference data, independent of extraction and classification.
Compare against ordinary reachability stopping at the first visible node and excluding returns to
the source. Count each ordered pair once per view.

Require zero missing or spurious pairs in these views. Compare the endpoint, grade, profile,
conflict and exact proof set of every arrow with exhaustive enumeration on small graphs.

- Use 250 directed multigraphs (seed 36), both plain and with profile and conflict labels (seed 37).
- Generate two batches of 2,500 graphs (seed 3613 per batch) with 6–11 hidden vertices and edge
  probability sampled uniformly from 0.16–0.53. Give each internal edge a 16% chance of being
  declared. In the second batch include refusals (28%) and representation labels (60%).
- Check dense cycles against their exact contributing edges. Verify that unrelated arrows retain
  all their evidence. Record the peak Python allocation during contraction with `tracemalloc`,
  excluding input construction. For a shared junction, measure the edge array with `json.dumps`.

### Results on Modal, 13 December 2026

| Service algorithm | Views with missing pairs | Returned of 1,153 expected | Extra | Gaps |
|---|---:|---:|---:|---:|
| [Global 2,000-step limit](https://modal.com/apps/alfio-caprino/main/ap-Vrlt6qZ7hHyBLRaQvq7B7s) | 9 of 48 | 1,014 | 0 | 44 |
| [Shared prefixes and simple path checks](https://modal.com/apps/alfio-caprino/main/ap-RTDcpGcxmDMhDwFG6Oz8Ym) | 0 of 48 | 1,153 | 0 | 0 |

The missing pairs spanned four projects. Yazi lost 65 across its four views, Iced 65, eShop 8
and PDFsam 1. The control failed the reachability assertions as expected.

| Synthetic input | Observed outcome |
|---|---|
| 40 consecutive diamonds and a disjoint two-step chain | Both arrows and all 162 proofs. The diamonds represent 2⁴⁰ paths. |
| 10,000-step chain, then a separate 10,000-node ring | Endpoints joined with all intermediate nodes in order. |
| 100 consecutive cyclic components | 401 contributing edges. Edges that require a repeated vertex stay out. |
| Complete directed graph on 50 hidden nodes with one exit vertex | All detours that must revisit the exit pruned. No gap. |
| Same dense graph with two exit vertices and a separate chain | All three pairs, every contributing edge and zero gaps. The separate chain retains both proofs. |
| [5,000 random graphs](https://modal.com/apps/alfio-caprino/main/ap-nPYkiVewbPkslNvRQilvTR) | Zero missing or extra proofs or grades in either batch. |
| 32,000 hidden vertices in a bidirectional chain | One arrow, 32,001 proofs and a traced peak of 44.75 MiB. |
| 200 visible inputs and 200 visible outputs at one hidden vertex | The connector stays dim. All 400 original edges fit in 55,740 bytes. |

In the [earlier implementation with visited sets](https://modal.com/apps/alfio-caprino/main/ap-enyCkoCgkNdEj1lqic8CVo)
the chain required 108.09 MiB of traced allocations at peak. The shared junction expanded into
40,000 edges and 18,656,000 bytes. These synthetic cases isolate specific costs. Other directed
cycles can require exponential search and other graph shapes can produce quadratic output.
Timings are diagnostics. Rendering and layout are measured separately below.

### Paired projection benchmark

Compare the two projection modules immediately before and after the NetworkX change in one
Modal container. Both versions use the same 48 inputs above and run once to warm up. Require
the expected pairs, one proved arrow per pair, identical supporting edges irrespective of order,
and zero gaps. Time only `system_levels._contract`. Alternate which version runs first over
20 rounds. Measure peak Python allocations per call separately with `tracemalloc` after garbage
collection. This excludes imports, reading the inputs, rendering and layout.

For this comparison, investigate a slowdown further if the median time per view rises by both
20% and 5 ms in at least two projects. Flag an increase in peak allocations of at least 1 MiB
per view in at least two projects. Report absolute costs as well as ratios for small inputs.

Run from the repository root with both commits available in Git. The launcher exports only
the two modules and their package initializer from each revision. The container uses the same
reference data, dependencies and test helpers for both revisions.

```sh
modal run benchmarks/codebase-explorer/modal_projection.py --out benchmarks/codebase-explorer/results/projection.json
```

In the [14 December 2026 run](https://modal.com/apps/alfio-caprino/main/ap-VwypoSzcgLoCX2atZ8oN5i)
both revisions returned all 1,153 expected pairs with identical proof sets and zero gaps.
The [per-view measurements](results/projection.json) used Python 3.13.3 and NetworkX 3.7 on
two CPUs with 4,096 MB of memory.

| Metric | Before (`72cb979ca`) | After (`6477fdd87`) |
|---|---:|---:|
| Median time for all 48 views | 52.37 ms | 70.79 ms |
| Median of the 48 view medians | 0.64 ms | 0.92 ms |
| Largest view median, Iced at stride 3 | 6.13 ms | 7.86 ms |
| Largest allocation peak, same view | 153.91 KiB | 178.73 KiB |

Every view took longer. The median round increased by 35.2%. Subtracting the earlier median
from the later one for each view gives a median increase of 0.27 ms and a maximum of 1.73 ms.
Peak allocations rose by at most 24.83 KiB. Both increases stayed below the thresholds, so
[Daodan keeps NetworkX](../../docs/adr/2026-12-11-give-each-graph-algorithm-one-named-implementation.md).

These measurements cover the whole projection change, including evidence ordering and cycle
checks. The graphs contain only proved module edges. The synthetic cases below exercise refusals
and larger cycles.

### Bounded cycle checks on Modal, 14 December 2026

The [three suites passed all 100 tests](https://modal.com/apps/alfio-caprino/main/ap-CUxshm7O0UqQu4vKI45eH1)
after the benchmark and tests began sharing the same reference inputs and expected pairs.

Run the same two batches of 2,500 graphs, the traced bidirectional chain, a chain of 3,000
refusals and the shared bottleneck with 12 diamonds on each side. The bottleneck must finish
within five seconds without a gap. The refused chain must retain all causes in one gap.

```sh
modal run tests/modal_pytest.py --args "tests/test_map_contraction.py tests/test_graph_algorithms.py tests/test_projection_semantics.py -q -n 4 --durations=15"
```

| Test duration in seconds | [develop at 231013c03](https://modal.com/apps/alfio-caprino/main/ap-FGf9tgTgf5vMWSeWGvi9dc) | [Before search pruning](https://modal.com/apps/alfio-caprino/main/ap-c9UqipZ2KIhudnwIWpGowW) | [After pruning](https://modal.com/apps/alfio-caprino/main/ap-ypG39VKtiyHbqZmDj1d5hR) |
|---|---:|---:|---:|
| Cycles with refusals and representations | 2.09 | 9.64 | 4.36 |
| Cycles without representations | 5.57 | 8.62 | 8.50 |
| Bidirectional chain | 2.58 | 7.90 | 4.61 |
| Refused chain | 0.03 | 0.09 | 0.09 |
| Shared bottleneck | No test | 0.05 | 0.08 |

These are individual pytest call times with four workers. The baseline predates the projection
semantics suite. All four cases with a baseline remain slower. The cyclic tests include
the independent exhaustive comparison, which accounts for most of the time in the batch without
representations in the [profile](https://modal.com/apps/alfio-caprino/main/ap-nKlB6IFcygircoOxcLOlbv).
All 48 reference views matched. Forty diamonds with independent optional conditions kept all 160
proofs and no common condition. The test stops any one search that expands more than 160 states.

### Grouping before projection

The exhaustive comparison starts at `system_levels._contract`. The
[grouping tests](../../tests/test_codebase_map_app.py) also check the input to projection.
Reversing the relations must give identical grouped and projected edges, including references and sites.

Use the first two relations from [`natured()`](../../tests/test_codebase_map_app.py). Give the gateway
call profile `prod` and condition `first`. Copy it with a new reference, target `file:api/main.py`,
status `inferred` and condition `second`. Leave the API module closed. Run both orders of the two calls,
followed by the common edge to Stripe, with `natures=["logico"]` and `mode="hide"`.

| Modal run on 14 December 2026 | Module call first | File call first |
|---|---|---|
| [First relation supplied the summary](https://modal.com/apps/alfio-caprino/main/ap-glSmIvZpK6RPHv5WhX5ol2) | `confirmed`, condition `first` | `inferred`, condition `second` |
| [Weakest status and shared condition](https://modal.com/apps/alfio-caprino/main/ap-LJQrCprn0ONYZ58iGDa33L) | `inferred`, no shared condition | `inferred`, no shared condition |

Both orders now give the same [grouped edge](../../docs/concepts/map-model.md#summarised-arrows).
The projected arrow keeps all three references.

## Component

| Part | Code |
| --- | --- |
| The view computed on the service | `daodan/core/app_view.py` (`view`; `BLOCK = 300` children shown of an open group at once) |
| The server and its `/api/view` route | `daodan/core/visual.py` (`make_server`, `export_routes`, `mark_files`) |
| The committed pages | `daodan/assets/viewer` |
| The part of a graph drawn past the limit | `viewer/src/part.ts` (`partAround`), `part.mjs` |
| The layout worker and its time budget | `viewer/src/layoutClient.ts` (`createLayoutClient`, 5,000 ms), `viewer/src/layout.worker.ts` (ELK) |
| The canvas | Sigrid's `GraphCanvas`, used in `viewer/src/explorer.tsx` |

The decisions these measures support are
[Build the map and its views on the service, draw them with Sigrid's GraphCanvas and ELK, and serve them on one local transport](../../docs/adr/2026-12-12-build-the-map-on-the-service-draw-it-with-graphcanvas-and-elk-and-serve-it-on-one-transport.md),
[Build the map and its views on the service, draw them with Sigrid's GraphCanvas and ELK, and serve them on one local transport](../../docs/adr/2026-12-12-build-the-map-on-the-service-draw-it-with-graphcanvas-and-elk-and-serve-it-on-one-transport.md) and
[Keep node positions with ELK's interactive layout](../../docs/adr/2026-12-12-build-the-map-on-the-service-draw-it-with-graphcanvas-and-elk-and-serve-it-on-one-transport.md).

## Method

- **Corpus.** A synthetic envelope, `view_scale.envelope()` in `tests/fixtures/benchmarks/codebase-explorer/`
  (`scale.envelope(334, files=73, wide=432)`): 267 components, each with 73 files of three symbols, the first with 432
  files (more than one block); 33 external services; 34 stores with one flow each. In all 80,001 entities, 104,262
  relations, 34 flows and 38.6 MB of JSON.
- **Cases.**

  | Case | What is asked |
  | --- | --- |
  | `primo grafo` (first graph) | nothing open |
  | `gruppo aperto` (open group) | `component:c0001` open, 73 files |
  | `gruppo a blocchi` (group in blocks) | `component:c0000` open: 300 files and a block `altri 132` (132 more) |
  | `blocco «altri N»` (the next block) | `more:component:c0000#1` open too |
  | `filtro hide` | natures `["logico"]`, mode `hide` |
  | `filtro highlight` | natures `["logico"]`, mode `highlight` |
  | `vista compatta`, `filtro hide (compatta)` | the first graph and the `hide` filter in the compact view (page only) |

- **Service view.** `view_scale.py` calls `app_view.view` on the envelope already in memory: median and maximum of 5
  calls for each case, and the bytes of the JSON the service sends (compact, not ASCII-escaped). Pure Python; nothing
  of a project runs. `tests/test_benchmark_view_scale.py` checks the archive and the views it measures.
- **Page.** `modal_page_scale.py` serves the committed pages with `visual.make_server` over the same envelope on a
  Modal machine of 2 cores and 4 GB, and `measure.js` drives headless Chromium (`playwright-core` 1.64.1, window
  1440 × 900). It refuses to measure under 30 frames a second. For each case it records:
  - the view: time of `/api/view` on the server and over HTTP, and its bytes;
  - the layout in the ELK worker, up to the page's budget of 5,000 ms;
  - the first usable drawing: from the navigation or the press that opens a group to the nodes drawn and a count
    stable for two frames;
  - 20 selections spread over the visible nodes, each up to the updated title of the detail: median, p95, maximum;
  - the JavaScript heap after a collection, and the DOM nodes.
- **Real graphs.** `page_real.py` opens a case of `examples/` as the App does, serves it with the same pages and drives
  the same `measure.js`. `--rank` counts the first graph of all 238 cases and names the densest. `+all` serves a
  graph with every group of the first level already open. `scale:<n>` is the synthetic export of `scale.py`, whose first
  graph shows 0.9 n nodes with about 2.3 edges each, like `polar`, `yaak` and `healthchecks`; `dense` is the archive
  above. Each graph is loaded five times. The times and the p95 of the selections are medians of the loads that have
  them, the service's time is the median of five calls. When the page stops a layout, the same worker runs the same
  request again without the page's budget, for up to 60 s.
- **Rerun.**

  ```sh
  modal run benchmarks/codebase-explorer/modal_page_scale.py --out benchmarks/codebase-explorer/results/page-scale.json
  python tests/fixtures/benchmarks/codebase-explorer/view_scale.py --reps 5
  ```

  The real graphs need Node.js, `playwright-core` and its Chromium, and no Modal:

  ```sh
  python benchmarks/codebase-explorer/page_real.py --rank 5
  NODE_PATH=<folder with playwright-core> python benchmarks/codebase-explorer/page_real.py \
      healthchecks polar+web polar+all tududi+all yaak yazi \
      scale:200 scale:300 scale:350 scale:400 scale:450 dense \
      --repeat 5 --out benchmarks/codebase-explorer/results/page-real.json
  ```

  `polar` alone shows a graph that is drawn, `dense` alone one that never is.

- **Part of a graph.** `page_real.py --part` takes views past the limit and asks `partAround` (`viewer/src/part.ts`) and
  ELK, in Node.js without the page, for 40 parts in a row: the first around the node with most relations, each of the
  others around a thing of the part before, whose layout ELK gets as it does in the page. It needs the packages of the
  viewer.

  ```sh
  npm ci --ignore-scripts --prefix viewer
  python benchmarks/codebase-explorer/page_real.py --part scale:400 scale:450 \
      dense dense+component:c0001 dense+component:c0000 --out benchmarks/codebase-explorer/results/part.json
  ```

- **Part of a graph in the page.** `page_real.py --press` opens the same views in Chromium, as for the real graphs. When
  the page stops the layout, `measure.js` presses «Mostra una parte del grafo», then goes to ten things among those on the
  screen, one after the other. Each time runs from the press to the drawing, with the details of the thing shown. It
  also counts the documents the page loads and its errors.

  ```sh
  NODE_PATH=<folder with playwright-core> python benchmarks/codebase-explorer/page_real.py --press scale:400 scale:450 \
      dense "dense+componente 1" "dense+componente 0" --out benchmarks/codebase-explorer/results/part-page.json
  ```

## Decision rule

Targets, measured and not promised:

1. Up to 300 visible nodes: layout and first drawing within 2 s.
2. Selection: p95 within 100 ms over 20 selections.
3. A layout that exceeds the page's budget of 5,000 ms counts as not drawn.
4. Every part of a graph past the limit: ELK within half the budget, so that a slower computer has room.

## Result

### Service view

Provenance: two runs on Modal (2 cores, 4 GB, Python 3.13) on 2026-11-28, `ap-pxLM0Tuqaupm0TPq2f0rNw` and
`ap-7JQvqQwXyRFEaOOgiUskyp`, Daodan at `5b8edc3`. **No results file is kept**, and the Modal driver those runs used
(`modal_view_scale.py`) is not in the repository. The two medians are one per run; the maximum is the worse.

| Case | Nodes (dimmed) | Edges | Median | Maximum | Weight |
| --- | --- | ---: | --- | ---: | ---: |
| `primo grafo` | 300 | 3,643 | 301 and 263 ms | 524 ms | 1.31 MB |
| `gruppo aperto` | 372 | 3,718 | 304 and 261 ms | 617 ms | 1.35 MB |
| `gruppo a blocchi` | 600 | 3,997 | 298 and 256 ms | 477 ms | 1.50 MB |
| `blocco «altri N»` | 731 | 4,134 | 293 and 262 ms | 496 ms | 1.57 MB |
| `filtro hide` | 33 | 0 | 299 and 343 ms | 707 ms | 8.5 kB |
| `filtro highlight` | 300 (267) | 3,643 | 306 and 364 ms | 482 ms | 1.32 MB |

- The time does not depend on the view: each case costs about 0.3 s, one pass over the whole envelope.
- The weight follows the edges, not the nodes: 3,643 edges between 300 nodes make 1.3 MB, about 360 bytes an edge.

### Page

Provenance: one run on Modal (2 cores, 4 GB, Python 3.13.3), Chromium headless 156.0.8078.4 at 62 frames a second;
file [`results/page-scale.json`](results/page-scale.json), 0 page errors in every case. The file holds no run id,
date or commit: the measure is recorded as run `ap-lqlr4h7SonRCd8tJHABn01` of 2026-12-02, on the pages committed at
`f62a1f31e`. Generating the envelope took 609 ms and the first load of `visual.json` 862 ms. On the server
`/api/view` took 327 to 668 ms over the ten calls.

| Case | Nodes (dimmed), drawn | Edges | View over HTTP (weight) | ELK worker | First usable drawing | Selection p50, p95, max | Heap, DOM nodes |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| `primo grafo` | 300 (0), 0 | 3,643 | 955 ms (1.36 MB) | over 5,000 ms, stopped | none | not measured | 12.6 MB, 5,454 |
| `gruppo aperto` | 372 (0), 0 | 3,718 | 798 ms (1.40 MB) | over 5,000 ms, stopped | none | not measured | 16.7 MB, 6,473 |
| `gruppo a blocchi` | 600 (0), 0 | 3,997 | 929 ms (1.55 MB) | over 5,000 ms, stopped | none | not measured | 19.8 MB, 9,665 |
| `blocco «altri N»` | 731 (0), 0 | 4,134 | 1,201 ms (1.63 MB) | over 5,000 ms, stopped | none | not measured | 24.2 MB, 11,519 |
| `filtro hide` | 33 (0), 24 | 0 | 412 ms (9.4 kB) | 384 ms | 1,304 ms | 33, 48, 58 ms | 10.5 MB, 1,633 |
| `filtro highlight` | 300 (267), 0 | 3,643 | 795 ms (1.36 MB) | over 5,000 ms, stopped | none | not measured | 12.6 MB, 5,454 |
| `vista compatta` | 300 (0), 0 | 3,643 | 816 ms (1.36 MB) | over 5,000 ms, stopped | none | not measured | 12.6 MB, 5,454 |
| `filtro hide (compatta)` | 33 (0), 27 | 0 | 432 ms (9.4 kB) | 394 ms | 1,251 ms | 34, 50, 61 ms | 10.5 MB, 1,576 |

- **Targets 1 and 2 are met only where ELK ends within its budget**: the two `hide` cases (33 nodes, no edges) draw in
  1.25 and 1.30 s and select with a p95 of 48 and 50 ms.
- **The six dense cases are not drawn** (300 to 731 nodes, 3,643 to 4,134 edges): the layout passes 5,000 ms on 2
  cores, in the extended and in the compact view. The page stops the worker and shows the recoverable state
  `Impossibile disporre il grafo` (the graph could not be laid out), with no page error.
- The service is not the limit: it answers in under 0.7 s on the server for every case.

### Real graphs on the page

Provenance: 22 December 2026, a cloud session with 4 cores and no other job running, Chromium headless 159.0.8154.112 at
61 to 62 frames a second; file [`results/page-real.json`](results/page-real.json), 0 page errors. The machine is not the
one of the table above: compare the rows of this table with each other.

| Graph | Nodes | Edges | View on the service | View over HTTP | ELK worker | Loads drawn | First usable drawing | Selection p95 | ELK without the budget |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `healthchecks` | 125 | 265 | 12 ms | 257 ms | 718 ms | 5 of 5 | 1,489 ms | 104 ms |  |
| `polar` | 157 | 332 | 12 ms | 296 ms | 871 ms | 5 of 5 | 1,697 ms | 100 ms |  |
| `polar`, group `web` open | 162 | 340 |  | 71 ms | 530 ms | 5 of 5 | 853 ms | 111 ms |  |
| `polar`, 15 groups open | 221 | 405 | 12 ms | 354 ms | 1,262 ms | 5 of 5 | 2,202 ms | 98 ms |  |
| `tududi`, 96 groups open | 476 | 308 | 17 ms | 34 ms | 1,536 ms | 5 of 5 | 3,134 ms | 132 ms |  |
| `yaak` | 133 | 307 | 6 ms | 174 ms | 902 ms | 5 of 5 | 1,599 ms | 77 ms |  |
| `yazi` | 46 | 301 | 4 ms | 75 ms | 1,184 ms | 5 of 5 | 1,768 ms | 94 ms |  |
| `scale:200` | 180 | 420 | 8 ms | 165 ms | 1,823 ms | 5 of 5 | 2,624 ms | 88 ms |  |
| `scale:300` | 270 | 631 | 14 ms | 221 ms | 2,760 ms | 5 of 5 | 3,842 ms | 96 ms |  |
| `scale:350` | 315 | 738 | 16 ms | 243 ms | 3,767 ms | 5 of 5 | 4,769 ms | 100 ms |  |
| `scale:400` | 360 | 851 | 23 ms | 44 ms | 5,000 ms | 1 of 5 | 6,076 ms | 98 ms | 5,660 ms |
| `scale:450` | 405 | 933 | 24 ms | 43 ms | 5,000 ms | 1 of 5 | 6,044 ms | 95 ms | 5,199 ms |
| `dense` | 300 | 3,643 | 237 ms | 334 ms | 5,000 ms | 0 of 5 | none | not measured | 58,145 ms |

When the layout is stopped the page shows `Impossibile disporre il grafo`, the cause `la disposizione ha richiesto più
di 5000 ms` and the button `Riprova` (try again).

- **No real graph of the corpus reaches the limit.** The first graph of the 238 cases has a median of 23 nodes and 37
  edges. The four with the most edges are in the table and are drawn within 2 s. With every group open, `polar` and
  `tududi` are drawn too, in 2.2 and 3.1 s.
- **On the synthetic graphs the limit is a band, not a number.** Up to 315 nodes all five loads are drawn, at 360 and 405
  one of five. The layouts that do not make it need 4.9 to 6.3 s alone, so the state of the machine decides. A run of
  the same graphs twenty minutes earlier, not kept, drew four loads of five at 315 nodes and none at 360 and 405.
- **The number of nodes alone does not set the limit.** `tududi` with its groups open has 476 nodes and 308 edges, and
  its layout takes about half the time of `scale:300`, with 270 nodes and 631 edges. At about 300 nodes, 3,643 edges
  instead of 631 take the layout from 3 s to about a minute. The series of `scale.py` holds for graphs with about 2.3
  edges a node: `yazi` has 6.5, and no larger graph of that density is measured.
- **The layout is what grows.** ELK takes from half to two thirds of the time to the first drawing on the real graphs,
  and about three quarters or more on the synthetic ones from 270 nodes. The service answers in 4 to 17 ms on the real graphs.
- **The dense archive would need a budget of about a minute.** Its layout alone takes from 54 s to more than 60 s.
- Target 1 holds on the first graph of every real case measured. `polar` with every group open misses it by 0.2 s and the
  synthetic graphs miss it from 180 nodes. Target 2 is missed by up to 32 ms on `healthchecks`, on `polar` with `web`
  open and on `tududi` with its groups open.

### Part of a graph past the limit

Provenance: 22 December 2026, the same cloud session with 4 cores and no other job running, Node.js 22.24.0, elkjs
0.12.1; file [`results/part.json`](results/part.json).

| Graph | Nodes | Edges | Nodes in a part | Edges in a part | ELK, median | ELK, slowest of 40 | Nodes seen in 40 parts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `scale:400` | 360 | 851 | 150 | 258–285 | 290 ms | 626 ms | 357 |
| `scale:450` | 405 | 933 | 150 | 236–274 | 260 ms | 621 ms | 403 |
| `dense` | 300 | 3,643 | 51–115 | 349–350 | 320 ms | 893 ms | 300 |
| `dense`, group `c0001` open | 372 | 3,718 | 51–116 | 350 | 270 ms | 875 ms | 309 |
| `dense`, group `c0000` open in blocks | 600 | 3,997 | 53–149 | 114–350 | 288 ms | 821 ms | 495 |

- **Target 4 is met**: the slowest of the 200 layouts takes 893 ms of the 5,000 ms. Taking the part out of the graph
  takes at most 13 ms.
- The nodes seen say that the parts move over the graph. They depend on the walk of the script, not on a limit.

In the page, on the same day and machine, Chromium 159.0.8154.112 headless at 61 frames a second, the committed pages of
`a33baaee`; file [`results/part-page.json`](results/part-page.json). The page stopped the layout of every graph:

| Graph | Nodes | Edges | Nodes in a part | Edges in a part | First part | Next, median of 10 | Next, slowest | Things visited |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `scale:400` | 360 | 851 | 150 | 263–276 | 1,354 ms | 528 ms | 1,578 ms | 11 |
| `scale:450` | 405 | 933 | 150 | 247–268 | 1,247 ms | 546 ms | 783 ms | 11 |
| `dense` | 300 | 3,643 | 52–108 | 347–350 | 1,154 ms | 522 ms | 1,204 ms | 10 |
| `dense`, group `c0001` open | 372 | 3,718 | 121 | 350 | 1,594 ms | 107 ms | 230 ms | 3 |
| `dense`, group `c0000` open in blocks | 600 | 3,997 | 149 | 115–235 | 959 ms | 384 ms | 801 ms | 9 |

- **The person goes on without a reload**: all 55 parts are drawn, in the document that the page loaded once and with no
  error of the page.
- With `c0001` open the ten steps meet three things alone, the group and two of its files. All three have the same part,
  which keeps its layout.

## Limits

- In the page a part is measured once, on a walk of ten things among those on the screen. The 40 parts in a row are
  measured without the page.
- The envelope of the 80,001 entities is synthetic and dense (3,643 edges between 300 nodes).
- The real graphs are the saved references of `examples/`, not the output of a run. Two are measured with every group of
  the first level open. Groups opened inside those are not measured.
- The real graphs ran on a cloud machine without a graphics card, not on a person's computer.
- The service view is measured on `app_view.view` alone: not the HTTP service of the App (`app.App`) with its view
  cache, nor the read of `visual.json` from disk.
- The weight is not broken down by field.
- The measured pages are those of the run; the viewer's pins in `viewer/package.json` are not recorded in the results
  file.
