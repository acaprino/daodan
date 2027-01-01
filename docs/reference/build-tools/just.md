# Just

Just is a command runner: a `justfile` declares recipes with parameters and dependencies. Family:
[Task runners](families/task-runners.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | static read, model in the container, command nodes, run in step 7; no restore, no step 5 index |
| Official site | [just.systems](https://just.systems/) · [github.com/casey/just](https://github.com/casey/just) |
| Project version | [mise](mise.md) installs the declared release or the latest stable release. |
| Trigger files | `justfile`, `Justfile`, `.justfile` (`premap/command_nodes.py`, `JUSTFILES`) |
| `build-tools.json` gate | none: the source runs on every project |

## In the pipeline

| Step | Where | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 | container | Just's JSON dump: recipes, parameters, dependencies and the tree of `mod` modules | `command_files` with `just <recipe>` nodes |
| 6 | | not used | |
| 7 | container | as the [family](families/task-runners.md#step-7-running-a-task) | |

What differs from the family in step 4:

- Every justfile of a folder is dumped on its own with `--justfile <name>`. Where a folder holds more than one, the
  node's call is `just --justfile <name> <recipe>`.
- A recipe of a submodule is named by its path (`module::recipe`).
- The dump flattens `import` and omits where an imported recipe is declared. Daodan follows the imports breadth-first
  with the static reader (`just_imports`, `Source._declaring`) and cites the first file that declares the recipe.
- A node the static reader does not find keeps the parameter names of the dump.

## Commands Daodan runs

Step 4, for each justfile, in its folder:

```sh
just --justfile <name> --dump --dump-format json
```

In steps 4 and 7, [mise](mise.md) prepares the release in Kiri before the command runs.

Step 7: the node's call, `just <recipe>`.

## Progress

[`none`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

[`--timestamp`](https://just.systems/man/en/timestamps.html) and `--time` add text for people. A recipe is as far as the
tool it starts.

## Code

- [`daodan/core/premap/task_commands.py`](../../../daodan/core/premap/task_commands.py): the `just` source and the
  `_just` decoder.
- [`daodan/core/premap/command_nodes.py`](../../../daodan/core/premap/command_nodes.py): `_just` and `just_imports`.
- [`daodan/core/preparation/just.py`](../../../daodan/core/preparation/just.py): the pin.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py): `TOOLS["just"]`.

## Limits and known gaps

- Just can evaluate backtick expressions while it parses: it runs in the container only. The static reader leaves a
  backtick value as written.
- `command_origin_missing`: an imported recipe whose file the snapshot does not hold or the `just` grammar does not
  read. The recipe stays cited at the importing file and the listing is `partial`.
- `model_failed`: the dump exited with an error or its output could not be read.
- The static reader reads no `import` or `mod` file: each is a gap line of the file.

## Tests

- [`tests/test_command_nodes.py`](../../../tests/test_command_nodes.py)
- [`tests/test_native_command_nodes.py`](../../../tests/test_native_command_nodes.py)
- [`tests/test_real_native_task_tools.py`](../../../tests/test_real_native_task_tools.py)
- Measures on real projects: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/task-runners-and-containers.md)
  ([`results/task-runners.json`](../../../benchmarks/tool-coverage/results/task-runners.json)).
