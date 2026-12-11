# Command nodes for the needs the pre-map leaves uncovered

Part of [box-context](README.md), which holds the cases, the needs (`needed/`) and the scoring rules.

## Question

For the starts and tests the pre-map alone does not give, does a command node (a task a project's file declares:
a make target, an npm script, a Compose service) hold the command, and does the module's text show it with its
lines, with the build it needs? Does running the build tools in the container add nodes?

## Component

- `daodan/core/premap/command_nodes.py`: `READERS`, the static readers by file name (make, just, `package.json`,
  `pyproject.toml`, mise, Taskfile, `tox.ini`, Compose, Ant, Turborepo). A node carries `by`, `static` or `tool`; a
  tool's node replaces the static one with its id
  ([ADR](../../docs/adr/2026-12-05-take-command-nodes-from-the-build-tool-first-and-read-files-statically-as-a-fallback.md)).
- `daodan/core/premap/compose.py`: the services of the Compose files, with a second file read as a file of its own or
  as a layer over the primary (`_secondaries`, `_secondary_commands`).
- `daodan/core/delegated_tasks/module_commands.py`, `_nodes` and `prepared`: the nodes a unit's text shows. The
  `runnable` task reads the same nodes (`runnable._nodes`).

## Method

No model is asked.

```sh
python benchmarks/box-context/reach.py <work> --out benchmarks/box-context/results/reach-nodes.json
modal run tests/modal_engine_pytest.py --command "python benchmarks/box-context/native.py /tmp/native --jobs 3 --out benchmarks/box-context/results/run7-native-compose.json" --fetch benchmarks/box-context/results/run7-native-compose.json
modal run tests/modal_engine_pytest.py --command "python benchmarks/box-context/native.py /tmp/control --control --out benchmarks/box-context/results/run7-control.json" --fetch benchmarks/box-context/results/run7-control.json
```

`reach.py` takes every group of needs that the pre-map's own starts and tests do not cover (`score.py`, run on the
pre-map record alone) and says, for each way of the group: `in_node` (a node of the project is the need's command),
`shown` (`full` where the unit's text has that node with its lines, `name` where by name only), `build_in_node` (the
same for the build the need asks for) and `in_prose` (the need cites a file the text gives whole).

`native.py` runs the pipeline through `find_entry_points` with the pre-map's tools on, in the container on Modal,
scores the pre-map against `needed/` and runs `reach.py` on the result; `--control` is the same run with the engine
off. Starts, tests and model calls stay off. It refuses a case whose labels and checkout name different commits and
reports label problems.

The tools' own listings are proved by tests: `tests/test_native_command_nodes.py` (make, just, mise, Task) and
`tests/test_real_native_task_tools.py` (Compose per-service build and start on `docker/awesome-compose` and
`otel-demo`).

## Decision rule

- **Static nodes** pass if at least 40 of the 54 uncovered groups have their command in a node, each of those is in
  its unit's text with its lines (`shown: full`), and every build needed is shown.
- **Tools in the container** are worth a new model run if the native run adds a covered start or test, or makes a
  command or a needed build citable for an uncovered need, with no label problem and no need lost.
- **A format gets a reader** only if the corpus' reference commands cite it in more than one project.

## Result

Static nodes pass. Measured on 5 December 2026 on the thirteen static snapshots, rerun on 6 December 2026; file
`results/reach-nodes.json`.

| Measure | Result |
| --- | --- |
| Static nodes read | 522 |
| Uncovered groups with their command in a node | 40 / 54 |
| Of these, shown with their lines / by name only | 40 / 0 |
| Of the other 14, with the command in a README given whole | 3 (`healthchecks` 2, `otel-demo` `shipping`) |

The 14 groups with no node: `deps.edn` 2 and `build.zig` 2 (formats cited by one project each, left as gaps), 8
conventions of a tool or a manifest (cargo, go, gradle, dotnet, a `bin` of `package.json`), 2 of `healthchecks`
(README and CI).

Tools in the container, measured in December 2026 on Modal (the files record no date) with the task at commit
`93cb962c2`; files
`results/run7-control.json`, `results/run7-native-compose.json` (the result files record `container: docker`),
[control run](https://modal.com/apps/alfio-caprino/main/ap-1nJ9mNEMnxk5c65vhWF01P),
[native run](https://modal.com/apps/alfio-caprino/main/ap-zqUP26Mkzrhhz9va1yBOsw). Both ran 13 projects with no
label problem.

| Measure | Engine off | Tools in the container |
| --- | ---: | ---: |
| Modules with a start covered by the pre-map | 7 / 33 | 7 / 33 |
| Modules with a test covered by the pre-map | 8 / 33 | 8 / 33 |
| Uncovered groups with their command in a node | 39 / 53 | 39 / 53 |
| Nodes | 522 | 566 |
| Ways whose needed build is in a node | 24 | 35 |
| Starts given that cover no need, of the starts given | 4 / 21 | 39 / 71 |

- The tools add nodes and no covered start or test. The 11 ways that gain a citable build are all Compose services of
  `otel-demo`: `docker compose up cart` has `build_in_node` true with the node `compose.yaml:build:cart`. That met the
  rule for a new model run ([starts-and-tests.md](starts-and-tests.md)).
- Of the 71 starts of the native pre-map, 36 are image plans with no `argv` (29 in `otel-demo`;
  `results/run7-native-starts.json`): the score counts them among the starts given.
- A Compose file that does not stand alone is a layer: on `otel-demo`,
  `docker compose -f compose.yaml -f compose.full.yaml up accounting` and `... up fraud-detection` are nodes with
  `build_in_node` true (`results/phaseA-native-otel.json`, 6 December 2026, 0 label problems).
- Compose per-service build and start on real projects: `results/compose-build-nodes-real.json`
  ([Modal](https://modal.com/apps/alfio-caprino/main/ap-JBeJKrVYDMdfo1up4tFN7d)). The start of `cart` answering gRPC
  health on port 7070 with Valkey and Flagd: `results/otel-cart-grpc.json`
  ([Modal](https://modal.com/apps/alfio-caprino/main/ap-NhHaSZ2VsOEP3GMNatOoBy)); in that file the automatic plan from
  Compose is `blocked` (`docker compose config: invalid proto`), and the test passes the wiring itself.

## Limits

- `in_node` says a node is citable, not that a model cites it.
- A static node resolves no variable, parameter or include.
- `zls` has no node: `build.zig` has no reader, and in the container `zig build` could not download the
  dependencies (HTTP 403).
- The native results were measured with the engine the result files name (`docker`);
  `tests/modal_engine_pytest.py` runs Daodan's Kiri.
- `compose.agent.yaml` of `otel-demo` is refused by Compose alone and over the primary; no label asks for it.
