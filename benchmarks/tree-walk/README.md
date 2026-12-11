# Tree-sitter query against the walk, to pick nodes by type

## Question

Can tree-sitter's query take the place of the hand-written walk of the syntax tree where a walk only picks the nodes
of some types?

## Component

`nodes_of_types` in `daodan/core/languages/_treesitter.py`, which picks by a tree-sitter query (`get_query`, `QueryCursor.captures`; `measure.py` times `query_captures`, the same
query call), against
`descendants` in the same file, which visits every node. The decision is in
[Pick syntax nodes by type with a tree-sitter query](../../docs/adr/2026-12-04-pick-syntax-nodes-by-type-with-a-tree-sitter-query.md);
the walks that remain are listed in [`docs/architecture/algorithms.md`](../../docs/architecture/algorithms.md).

## Method

Corpus: six public projects, each at a tag, shallow clones; at most the first 400 files of the language, in path
order.

| Grammar | Project | Tag | Commit |
|---|---|---|---|
| `c` | redis/redis | `7.2.4` | `d2c8a4b` |
| `cpp` | fmtlib/fmt | `10.2.1` | `e69e5f9` |
| `kotlin` | square/okhttp | `parent-4.12.0` | `4984568` |
| `rust` | tokio-rs/tokio | `tokio-1.38.0` | `14c17fc` |
| `typescript` | vitejs/vite | `v5.2.0` | `e4572b8` |
| `javascript` | facebook/react | `v18.3.1` | `f1338f8` |

Parameters:

- **Picks:** the node types of Daodan's walks (`PICKS` in `measure.py`): calls and macro definitions in C, lambdas
  in C++, the four implicit-operator nodes in Kotlin, `mod` items in Rust, the six function nodes in TypeScript and
  JavaScript, and comments in every grammar.
- **What is timed:** collecting the nodes from trees already parsed, over all the files of the corpus; the best of 5
  runs (`REPEATS`), each on trees parsed afresh, because a tree-sitter node in Python keeps its children once read
  and a second walk of the same tree costs far less than the first, the only one Daodan makes. Parsing is not timed.
  The query is compiled once and cached, as in Daodan.
- **What is compared:** the nodes by start byte, end byte and type, file by file, as sets (`same_nodes`).
- **Order:** `order.py` compares, on the first 60 files of each corpus and picking every named type at once, the
  order of the query's captures with the walk's document order, raw and sorted by position.

Rerun (it needs only `tree-sitter` and the grammar pack of `pyproject.toml`, and runs no project code):

```sh
python benchmarks/tree-walk/measure.py benchmarks/tree-walk/results/<date>.json \
    c=<redis> cpp=<fmt> kotlin=<okhttp> rust=<tokio> typescript=<vite> javascript=<react>
python benchmarks/tree-walk/order.py \
    c=<redis> cpp=<fmt> kotlin=<okhttp> rust=<tokio> typescript=<vite> javascript=<react>
```

## Decision rule

The query replaces the walk for a pick only if, on every corpus of that pick:

1. it returns the same nodes as the walk (`same_nodes`), and
2. it takes at most 1.1 times the walk's time (`query_over_walk` ≤ 1.1).

If the first fails on any corpus the query is not adopted for that pick, whatever the time. If only the second fails,
the walk stays and the pick is listed here as measured.

## Result

Measured on 2026-12-04 in a cloud session (4 cores, Python 3.13, `tree-sitter` 0.26.0, `tree-sitter-language-pack`
1.13.5). Results file: [`results/2026-12-04.json`](results/2026-12-04.json).

| Grammar | Files | Nodes | Pick | Found | Same nodes | Walk (s) | Query (s) | Query / walk |
|---|---|---|---|---|---|---|---|---|
| `c` | 400 | 674534 | calls (dynamic/callgrind.py) | 24343 | yes | 0.5377 | 0.0756 | 0.141 |
| `c` | 400 | 674534 | macros (languages/semantic.py) | 735 | yes | 0.8267 | 0.066 | 0.08 |
| `c` | 400 | 674534 | comments | 5395 | yes | 0.371 | 0.0677 | 0.183 |
| `cpp` | 67 | 536959 | lambdas (indexers/clang.py) | 49 | yes | 0.2482 | 0.0609 | 0.245 |
| `cpp` | 67 | 536959 | comments | 14886 | yes | 0.2588 | 0.065 | 0.251 |
| `kotlin` | 251 | 376290 | operators (indexers/kotlin.py) | 649 | yes | 0.1785 | 0.0424 | 0.238 |
| `kotlin` | 251 | 376290 | comments | 3250 | yes | 0.1657 | 0.0429 | 0.259 |
| `rust` | 400 | 708708 | modules (indexers/rust.py) | 269 | yes | 0.3703 | 0.0722 | 0.195 |
| `rust` | 400 | 708708 | comments | 41195 | yes | 0.537 | 0.0863 | 0.161 |
| `typescript` | 400 | 417963 | functions (entries.py) | 4131 | yes | 0.1983 | 0.0519 | 0.262 |
| `typescript` | 400 | 417963 | comments | 3413 | yes | 0.3317 | 0.0475 | 0.143 |
| `javascript` | 400 | 424067 | functions (entries.py) | 4095 | yes | 0.2124 | 0.0422 | 0.198 |
| `javascript` | 400 | 424067 | comments | 4211 | yes | 0.2656 | 0.0411 | 0.155 |

- **Same nodes:** yes for all 13 picks on all six corpora.
- **Time:** the query takes between 0.08 and 0.262 of the walk's time.
- **By the rule:** the query replaces the walk for every pick measured.

Order (`order.py`, same date and environment; its output is printed, not stored in a results file):

- With many types in one query the raw order of the captures matched the walk's in 8 files of 360.
- Sorted by position (start, the longer first) it matched in 102 of 360. The rest have pairs of picked nodes that span
  the very same bytes, a node and its only child (14,468 such pairs in the Kotlin files), which positions cannot tell
  apart.

## Limits

- The query gives which nodes, and their order only by position: a pick whose types can nest with the same span and
  that needs parent before child keeps the walk.
- `daodan/core/languages/comments.py` keeps its walk: it has the tree and not the grammar's name, and goes in
  document order.
- The times are of the first walk of a tree. On a tree whose nodes Python has already read, the walk costs about twice
  the query.
- The gain is 0.15 to 0.76 s per walk on 400 files; reading and indexing the same files takes far longer.
