# Start of every project of the corpus

## Status

Not measured. No run has been made and no results file exists.

## Question

How many projects of `examples/` does Daodan start, and for which causes do the others not start?

## Component

`daodan/core/dynamic/app.py` (`observe`), through the whole pipeline as in
[app-exploration.md](app-exploration.md).

## Method

[`modal_engine.py`](modal_engine.py) `--corpus` passes every project of `examples/` that has a `source.json` through
the product as `--case` does, each in a Modal Sandbox VM of its own (4 CPUs, 16 GB, at most 60 minutes).

```sh
modal run benchmarks/project-model/modal_engine.py --corpus --parallel 8 \
    --out benchmarks/project-model/results/explore/corpus-starts.json
```

**Parameters:** `--parallel` (how many projects at once), `--only a,b` (a subset).

## Decision rule

Not written. What counts as "starts" outside the `web` and `webview` surfaces is not decided. The rule must be
written before the first run.

## Result

None.
