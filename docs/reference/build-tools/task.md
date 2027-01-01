# Task (go-task)

Task is a task runner written in Go: a `Taskfile.yml` declares tasks with commands, dependencies and includes.
Family: [Task runners](families/task-runners.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 ([scale](README.md#support-scale)) |
| Capabilities | static read, model in the container, command nodes, run in step 7; no restore, no step 5 index |
| Official site | [taskfile.dev](https://taskfile.dev/) · [github.com/go-task/task](https://github.com/go-task/task) |
| Project version | [mise](mise.md) installs the declared release or the latest stable release. |
| Trigger files | `Taskfile.yml`, `taskfile.yml`, `Taskfile.yaml`, `taskfile.yaml`, `Taskfile.dist.yml`, `taskfile.dist.yml`, `Taskfile.dist.yaml`, `taskfile.dist.yaml`, in Task's order (`premap/command_nodes.py`, `TASKFILES`) |
| `build-tools.json` gate | none: the source runs on every project |

## In the pipeline

| Step | Where | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 4 | container | Task's JSON list: every task, with included ones under their namespace, and the file and line of each | `command_files` with `task <name>` nodes |
| 6 | | not used | |
| 7 | container | as the [family](families/task-runners.md#step-7-running-a-task) | |

What differs from the family in step 4:

- Every Taskfile of a folder is listed on its own with `--taskfile <name>`. Where a folder holds more than one, the
  node's call is `task --taskfile <name> <task>`.
- The list gives the declaration's file and line; the static reader's node at that line supplies `cmds`, `deps` and
  `dir`, which the list does not carry.

## Commands Daodan runs

Step 4, for each Taskfile, in its folder:

```sh
task --taskfile <name> --list-all --json
```

In steps 4 and 7, [mise](mise.md) prepares the release in Kiri before the command runs.

Step 7: the node's call, `task <name>`.

## Progress

[`none`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

The [output modes](https://taskfile.dev/docs/guide/output) arrange text for people, and `--json` belongs to the list of
tasks. A task is as far as the tool it starts.

## Code

- [`daodan/core/premap/task_commands.py`](../../../daodan/core/premap/task_commands.py): the `task` source and the
  `_task` decoder.
- [`daodan/core/premap/command_nodes.py`](../../../daodan/core/premap/command_nodes.py): `_taskfile`.
- [`daodan/core/preparation/task.py`](../../../daodan/core/preparation/task.py): the pin.
- [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py): `TOOLS["task"]`.

## Limits and known gaps

- Task resolves `includes` and dynamic variables (`sh:`), which run shell: it runs in the container only.
- `command_origin_missing`: a task whose Taskfile is outside the inventory, or whose line is not in the file.
- `model_failed`: the list exited with an error or its output could not be read.
- The static reader reads one file alone: no `includes`. A `{{…}}` template stays as written and is marked in `open`.
  A Taskfile in which an alias repeats a list or a mapping inside one value is not read.

## Tests

- [`tests/test_command_nodes.py`](../../../tests/test_command_nodes.py)
- [`tests/test_native_command_nodes.py`](../../../tests/test_native_command_nodes.py)
- [`tests/test_real_native_task_tools.py`](../../../tests/test_real_native_task_tools.py)
- Measures on real projects: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/task-runners-and-containers.md)
  ([`results/task-runners.json`](../../../benchmarks/tool-coverage/results/task-runners.json)).
