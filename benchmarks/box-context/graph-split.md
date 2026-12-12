# Dividing a graph too large for one call

Part of [box-context](README.md), which holds the cases.

## Question

A file graph too large for one model call must be cut into groups a call can hold. Do communities cut fewer imports
than folders? Do Daodan's own cycles give the same groups as `networkx`'s? Which files of a neighbouring group should
a call show?

## Component

- `daodan/core/graph_algorithms.py`: `strongly_connected_components` (the cycles) and `pagerank` with `weights`
  (PageRank restarting from chosen nodes).
- The split itself is `benchmarks/box-context/split_graph.py`. No code in `daodan/` splits a graph, and Louvain's
  communities are `networkx`'s, a dependency of the benchmark alone
  ([ADR](../../docs/adr/2026-12-04-split-a-large-graph-by-communities-over-daodans-cycles-with-neighbours-by-personalised-pagerank.md)).

## Method

```sh
python -I benchmarks/box-context/split_graph.py <work> --group 60 --out benchmarks/box-context/results/split-60.json
```

No model is asked. The graph is the one a static snapshot holds: its files and the imports among them (`sem_edges`),
with the rank Daodan gives each file (`sem_rank`). A group holds at most `--group` files (60, 240 and 600: one line
a file, 100 characters a line).

| Parameter | Value |
| --- | --- |
| `GROUP` | 60 files, where `--group` gives none |
| `NEAR` | 3 files stand for each neighbouring group |
| `folders` | the deepest folders whose files fit a group |
| `communities` | the cycles as one node each, then Louvain's communities (`louvain_communities`, seed 0), divided again until each fits a group |

Counted for each way: the share of imports that cross two groups (`crossing`), the lines a call reads, and `near`,
the share of a group's crossing imports whose other end is among the `NEAR` files shown for each neighbouring group.
Three ways choose those files: the global rank (`rank`), PageRank restarting from the group's own files
(`personal`), and the count of crossing imports that touch the file (`count`: the ceiling, no three files cover
more). `cycles_same` says whether Daodan's cycles are the ones `networkx` finds.

## Decision rule

- **Communities** replace folders if they cut fewer imports on at least two thirds of the cases that have imports.
  This rule was written after two of the thirteen cases (`czkawka`, `mealie`) had been tried to tune the script.
- **Cycles** come from `graph_algorithms.strongly_connected_components` in place of `networkx.condensation` if the
  groups are the same.
- **Neighbours** are chosen by personalised PageRank in place of the global rank if it covers more crossing imports
  in most of the cases that have crossing imports.

## Result

Measured on 4 December 2026 on the thirteen static snapshots; files `results/split-60.json`,
`results/split-240.json` and `results/split-600.json`.

Share of imports cut, folders / communities, and the groups of the communities:

| Case | Files | Imports | Groups of 60 | Groups of 240 | Groups of 600 |
| --- | ---: | ---: | --- | --- | --- |
| `actual` | 2,923 | 6,230 | 70% / 59%; 156 groups | 64% / 51%; 79 groups | 60% / 25%; 60 groups |
| `biff` | 69 | 0 | 0% / 0%; 2 groups | 0% / 0%; 1 group | 0% / 0%; 1 group |
| `czkawka` | 527 | 875 | 59% / 22%; 22 groups | 0% / 0%; 9 groups | 0% / 0%; 9 groups |
| `fiber-go-template` | 51 | 0 | 0% / 0%; 1 group | 0% / 0%; 1 group | 0% / 0%; 1 group |
| `healthchecks` | 1,083 | 949 | 82% / 55%; 36 groups | 71% / 21%; 12 groups | 70% / 0%; 5 groups |
| `javapoet` | 49 | 18 | 0% / 0%; 3 groups | 0% / 0%; 3 groups | 0% / 0%; 3 groups |
| `linkding` | 393 | 467 | 56% / 27%; 14 groups | 53% / 0%; 7 groups | 0% / 0%; 7 groups |
| `mealie` | 1,649 | 3,476 | 74% / 54%; 95 groups | 59% / 31%; 52 groups | 47% / 31%; 51 groups |
| `otel-demo` | 508 | 292 | 48% / 21%; 25 groups | 0% / 0%; 14 groups | 0% / 0%; 13 groups |
| `python-semver` | 103 | 41 | 71% / 0%; 3 groups | 0% / 0%; 2 groups | 0% / 0%; 2 groups |
| `simplenote-electron` | 361 | 693 | 68% / 42%; 22 groups | 68% / 22%; 15 groups | 0% / 0%; 4 groups |
| `tududi` | 1,900 | 4,653 | 78% / 55%; 107 groups | 76% / 36%; 32 groups | 61% / 36%; 31 groups |
| `zls` | 15 | 0 | 0% / 0%; 1 group | 0% / 0%; 1 group | 0% / 0%; 1 group |

Share of a group's crossing imports whose other end is among the three files shown for each neighbouring group,
global rank / personalised PageRank / ceiling (cases with no crossing import at any size are left out):

| Case | Groups of 60 | Groups of 240 | Groups of 600 |
| --- | --- | --- | --- |
| `actual` | 71% / 72% / 72% | 58% / 60% / 61% | 36% / 42% / 43% |
| `czkawka` | 60% / 68% / 70% | none crosses | none crosses |
| `healthchecks` | 65% / 66% / 67% | 52% / 59% / 61% | none crosses |
| `linkding` | 60% / 64% / 68% | none crosses | none crosses |
| `mealie` | 66% / 70% / 71% | 29% / 36% / 40% | 29% / 36% / 40% |
| `otel-demo` | 83% / 88% / 88% | none crosses | none crosses |
| `simplenote-electron` | 75% / 77% / 78% | 56% / 66% / 66% | none crosses |
| `tududi` | 80% / 82% / 82% | 47% / 51% / 53% | 47% / 51% / 53% |

- **Communities: pass.** Ten cases have imports. At groups of 60 the communities cut fewer than the folders in nine
  and the same in one (`javapoet`). At 600 files the communities cut no import in seven cases of ten and the worst is
  `tududi` at 36%; the folders stay between 47% and 70% on `actual`, `healthchecks`, `mealie` and `tududi`.
- **Cycles: the same cycles, not the same groups.** Daodan's cycles are the ones `networkx` finds in every case and
  at every size. The Louvain groups shift with the numbering of the nodes alone, by up to three points of imports cut
  (`simplenote-electron` at 240: 26% with `networkx`'s numbering, 22% with Daodan's), so the rule as written does not
  hold. The cycles are Daodan's, numbered in path order so the result does not depend on who finds them.
- **Neighbours: pass.** Personalised PageRank covers more crossing imports than the global rank in every case that
  has them, at every size (8 of 8 at 60, 5 of 5 at 240, 3 of 3 at 600): on average 73% against 70% at 60, 55% against
  49% at 240, 43% against 37% at 600, one or two points under the ceiling.
- At groups of 60, with three files for each neighbouring group, a call reaches 181 lines (`actual`).

## Limits

- The results files hold the groups made with Daodan's numbering of the cycles alone: the figure with `networkx`'s
  numbering (26%) is in no file.
- `biff`, `fiber-go-template` and `zls` have no import in the snapshot (Clojure, Go, Zig): the file graph does not
  cover every language, and there the split is by path alone.
- The graph is the imports among files, not the call graph. `graph_algorithms.reachable` is not measured: the
  evidence of the `commands` task is files no analyzer reads, with no import edges to follow.
- Louvain with one seed depends on the order of the nodes.
