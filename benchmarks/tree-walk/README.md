# Tree-sitter query against the walk, to pick nodes by type

About ten walks of a syntax tree only pick the nodes of some types (`docs/modules/README.md`, "Syntax tree walks", the row "Every node, pick by type"). tree-sitter has an official tool for exactly that, the query (`_treesitter.query_captures`), which Daodan already uses for entry points. This benchmark measures whether the query can take the place of `_treesitter.descendants` in those walks.

## Decision rule (written before the measure)

The query replaces the walk for a pick only if, on every corpus of that pick:

1. it returns the same nodes as the walk (`same_nodes`), and
2. it takes at most 1.1 times the walk's time (`query_over_walk` ≤ 1.1).

If the first fails on any corpus the query is not adopted for that pick, whatever the time. If only the second fails, the walk stays and the pick is listed here as measured.

## Subjects

Six public projects, each at a tag, shallow clones; at most the first 400 files of the language, in path order.

| Grammar | Project | Tag | Commit |
|---|---|---|---|
| `c` | redis/redis | `7.2.4` | `d2c8a4b` |
| `cpp` | fmtlib/fmt | `10.2.1` | `e69e5f9` |
| `kotlin` | square/okhttp | `parent-4.12.0` | `4984568` |
| `rust` | tokio-rs/tokio | `tokio-1.38.0` | `14c17fc` |
| `typescript` | vitejs/vite | `v5.2.0` | `e4572b8` |
| `javascript` | facebook/react | `v18.3.1` | `f1338f8` |

## Parameters

- **Picks:** the node types of the real walks (`PICKS` in `measure.py`): calls and macro definitions in C, lambdas in C++, the four implicit-operator nodes in Kotlin, `mod` items in Rust, the six function nodes in TypeScript and JavaScript, and comments in every grammar.
- **What is timed:** collecting the nodes from trees already parsed, over all the files of the corpus; the best of 5 runs, each on trees parsed afresh, because a tree-sitter node in Python keeps its children once read and a second walk of the same tree costs far less than the first, the only one Daodan makes. Parsing is not timed. The query is compiled once and cached, as in Daodan.
- **What is compared:** the nodes by start byte, end byte and type, file by file.

## Command

```sh
python benchmarks/tree-walk/measure.py benchmarks/tree-walk/results/<date>.json \
    c=<redis> cpp=<fmt> kotlin=<okhttp> rust=<tokio> typescript=<vite> javascript=<react>
```

It needs only `tree-sitter` and the grammar pack of `pyproject.toml`; it runs no project code.

## Results

Measured on 2026-12-04, in a cloud session (4 cores, Python 3.13, `tree-sitter` 0.26.0, `tree-sitter-language-pack` 1.13.5). Raw numbers: [`results/2026-12-04.json`](results/2026-12-04.json).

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
- **Time:** the query takes between 0.08 and 0.262 of the walk's time, so it is about 4 to 12 times faster. The walk's times vary between picks of the same corpus (0.37 to 0.83 s on C) because each run allocates a Python object per node; the query's do not.
- **By the rule:** the query replaces the walk for every pick measured.

What the measure does not cover, to weigh before the change:

- **Size of the gain.** About 0.2 to 0.7 s saved per walk on 400 files; reading and indexing the same files takes far longer, so this is cleanliness (the official tool) more than speed.
- **Order.** A query returns the nodes in document order. Several of these walks go right to left today (`mirrored`), and the order reaches lists that are returned (`callgrind`'s callables, Kotlin's holes, Rust's `mod` items): each must be checked or sorted when it is moved.
- **Node types per grammar.** A query that names a type the grammar lacks does not compile, so a list shared by several grammars (the comment types, the function types) must be filtered for each grammar, as `measure.py` does.
- **First walk only.** On a tree whose nodes Python has already read, the walk costs about twice the query, not 4 to 12 times.
