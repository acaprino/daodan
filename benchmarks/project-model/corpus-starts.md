# Start of every project of the corpus

## Status

No run took place under this proposal. For later measurements use the
[runtime catalogue](../module-runtime/README.md) and [five-project pilot](../minimum-product/pilot.md).

## Question

How many projects of `examples/` does Daodan start, and for which causes do the others not start?

## Component

`daodan/core/dynamic/app.py` (`observe`), through the whole pipeline as in
[app-exploration.md](app-exploration.md).

## Method

The [retired launcher](README.md#status) would have assigned four CPUs, 16 GB and
60 minutes to each pinned project, with up to eight projects at once.

## Decision rule

Not written. What counts as "starts" outside the `web` and `webview` surfaces is not decided. The rule must be
written before the first run.

## Result

None.
