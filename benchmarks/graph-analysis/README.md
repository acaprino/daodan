# Graph analysis costs

## Question

How does the CPU cost of matching routes, mapping Vue positions, resolving Python methods and identifying enclosing functions grow as the number of sites doubles?

## Component

The benchmark calls `link_types.join`, `indexers.components._unbound`, `indexers.python.hops` and `code_graph._enclosing` directly. It needs no container or project execution.

## Method

Run this command from the checkout root in Daodan's Python environment.

```sh
PYTHONPATH=. python -B benchmarks/graph-analysis/measure.py
```

For each input size the script warms the operation, runs it five times and reports median process CPU milliseconds. Garbage collection runs before each timed sample. Compare revisions with the same interpreter and script by setting `PYTHONPATH` to the checkout to measure. The script prints the loaded module path.

- REST pairs N different literal GET requests with N matching offers of one service.
- Vue rewrites N checker rows against N source-map spans in one component, including temporary file I/O.
- Python indexes one class with N methods and no decorators.
- The enclosing-range lookup matches N references to N consecutive sibling definitions.

## Decision rule

Keep an optimization when the expected answers hold, the largest case is faster and doubling from the middle to the largest case costs less than three times as much. The regression tests check semantic cases such as duplicate offers, wildcards, profile expansion, declaration identity and CRLF offsets separately.

## Result

Linux, CPython 3.13.5, sequential runs against the sources at `1ea3500ff` and the updated working tree, with the same synthetic inputs and five samples per cell. All four checks passed.

| Operation | Sizes | Before (ms) | After (ms) |
| --- | --- | --- | --- |
| REST | 250 / 500 / 1,000 | 54.17 / 280.24 / 981.81 | 2.05 / 3.10 / 6.55 |
| Vue | 250 / 500 / 1,000 | 69.44 / 425.40 / 1,356.60 | 1.96 / 3.38 / 8.25 |
| Python | 500 / 1,000 / 2,000 | 14.74 / 54.45 / 234.21 | 6.39 / 8.70 / 18.54 |
| Enclosing ranges | 1,000 / 2,000 / 4,000 | 36.37 / 143.06 / 776.74 | 1.11 / 2.40 / 4.30 |

## Limits

These timings exclude package installation, compilers, language servers, database writes and container startup. Broad parameterized routes can still require comparisons with every offer in a matching group. The figures describe these four operations on these inputs.
