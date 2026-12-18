# Tool inventory

## Question

For each technology of the registry, at which steps of the pipeline does Daodan have an explicit adapter, and which
pre-map sources take the commands of a module from the build tool itself?

## Component

- The registry `daodan/data/service-registry.json` and the gate `daodan/data/build-tools.json`.
- The registered sources of each step, as the generator reads them from the checkout: `daodan/core/premap/`,
  `daodan/core/build_units.py` (`READERS`), `daodan/core/registry_build.py` (`READERS`),
  `daodan/core/preparation/`, `daodan/core/indexers/`, `daodan/core/dynamic/`.
- The pinned Stack Analyser release (`daodan/core/stack_analyser.py`).

The per-tool cards are in [`docs/reference/build-tools/`](../../docs/reference/build-tools/README.md).

## Method

[`catalog.py`](catalog.py) joins the registry with the sources each step registers. The unit of the stack catalogue
is a registry id; the unit of `sources` is one registered input of a step, which can serve several technologies.

```sh
python benchmarks/tool-coverage/catalog.py --out catalog.json
python benchmarks/tool-coverage/catalog.py --upstream-json <export>.json --out catalog.json
modal run tests/modal_pytest.py --command "python benchmarks/tool-coverage/catalog.py --upstream --out benchmarks/tool-coverage/results/catalog.json" --fetch benchmarks/tool-coverage/results/catalog.json
```

The first form reads the checkout. The second adds the types of Stack Analyser's `--catalogue` export and checks
its ids against the registry. The third takes that export from the pinned release, on Modal. With the same inputs
the output is sorted and reproducible.

| Field | What it holds |
| --- | --- |
| `stack_catalogue` | For each registry id: category, origins and `stack_rule` (the id has a recognition rule). `stack_type` comes from the official export, when given. |
| `summary.premap_route_ids`, `summary.dedicated_reader_ids` | How many ids `daodan/data/build-tools.json` routes to a pre-map source, and how many `registry_build.READERS` has. |
| `sources` | Every registered input by stage: inventory formats, manifest readers, pre-map, entry points, static command readers, native runner tools, restores, analyzers, observer and start families. `emits_command_nodes` marks a pre-map source that publishes the tool's list of commands. |
| `historical_fixture_hits`, `historical_command_contexts` | Counts per id in the stack run named by `inputs.historical_stack`. The link is by file, so it can show support for the script that calls a tool even where the tool has no reader of its own. |

## Decision rule

The inventory decides nothing by itself: it is a count. A registry id counts as covered at a step only when a
source registered at that step names it or its manifest.

## Result

The counts in [`results/catalog.json`](results/catalog.json) come from the
[Modal run](https://modal.com/apps/alfio-caprino/main/ap-iLCwrjUdb0Ob57FprHiBr4) using schema
`daodan/tool-coverage/v1` and the official types from Stack Analyser `1.27.6-daodan.10`.
The module graph and Python build versions follow the source declarations directly
(`unit-resolution.32` and `daodan/premap/v10`).

| Figure | Value |
| --- | --- |
| Registry ids | 2,677 |
| Ids with a Stack Analyser rule (`stack_rule`) | 1,329 |
| Ids by category | 1,410 frameworks, 873 services, 217 libraries, 177 tools |
| Ids routed to a pre-map source | 14 |
| Ids with a dedicated reader | 10 |
| Registered sources | 197 in total, including 24 manifest readers, 44 pre-map sources, 38 native runner tools, 22 toolchain preparations, 21 start families, 14 restores, 10 static command readers, 9 analyzers, 7 entry-point sources, 7 observers and 1 inventory |
| Pre-map sources that emit command nodes | 21 in total, including `angular-workspace`, `ant`, `autotools-model`, `bazel`, `buildkit`, `clojure`, `cmake`, `compose`, `just`, `lerna`, `make`, `meson`, `mise`, `npm`, `nx`, `sbt`, `task`, `tox`, `tsc`, `turbo` and `zig` |

## Limits

The inventory counts registrations. A manifest handled by a build tool's model can appear under pre-map
sources without a separate manifest reader. The other pages in this folder report which tools ran on real projects.
