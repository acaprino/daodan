# Apache Ant

Ant is the Java build tool whose builds are XML files of targets (`build.xml`). Family:
[JVM build tools](families/jvm.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 4/5 ([scale](README.md#support-scale)): no restore, no step 5 index |
| Capabilities | static read (tree-sitter `xml` grammar), container model, command nodes, step 7 observed tests, builds and starts |
| Official site | [ant.apache.org](https://ant.apache.org/) |
| Pinned version | Ant `1.10.18`: `VERSION` and `ARCHIVE` in `daodan/core/preparation/ant.py` |
| Trigger files | `build.xml` |
| `build-tools.json` gate | none: the `ant` source runs on every project that holds a `build.xml` |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 3 `recognize_stack` | host | as the [family](families/jvm.md#recognition) | nothing gates the source |
| 4 `find_modules` | container (`ant`, phase `execute`) | `AntModel.java` calls Ant's own `ProjectHelper.configureProject` on each `build.xml`: imports resolved, no target requested | `units` of kind `ant-project`, `command_files` with one `ant <target>` node per callable target (file, line, dependencies), a `tests` entry for the first target in declaration order (the build file's own by line, then its imports' by path and line) whose own tasks include `junit` or `junitlauncher` |
| 4, static reader | host (`command_nodes._ant`) | the `<target>` and `<extension-point>` elements of the file itself, from the syntax tree | command nodes with line, `depends` and the target's tasks |
| 5 `link_calls` | none | scip-java builds only Gradle and Maven | Java under an Ant build alone is `unavailable`: "no Gradle or Maven build in the pre-map" |
| 7 `run_and_observe` | container | as the [family](families/jvm.md#step-7-tests-and-starts): the `tests` entry's target as written, under the agent; builds and starts through the runner | observed call sites, test counts from `TEST-*.xml`, running apps |

## Commands Daodan runs

Step 4:

```sh
java -Dant.home=/daodan/state/tools/ant -Dant.library.dir=/daodan/state/tools/ant/lib \
  --class-path "/daodan/state/tools/ant/lib/*" /daodan/state/in/AntModel.java build.xml
```

Step 7, observed tests (execution; `JAVA_TOOL_OPTIONS` carries the agent):

```sh
timeout -k 30 3600 ant <target>
```

The command of a node, a build or a start is `ant <target>`.

## Progress

[`events`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool), not returned yet.

A [`BuildListener`](https://ant.apache.org/manual/listeners.html) loaded with `-listener` and `-lib` hears each target
and task start and end. No event carries a total, and a nested `<ant>` or `<antcall>` adds targets while the build runs.
Tests on the JUnit Platform have the total of [a listener](../languages.md#progress-of-the-tools-without-a-card), which
Daodan does not add under Ant yet.

## Code

- `daodan/core/premap/ant.py`, `daodan/core/premap/AntModel.java`
- `daodan/core/premap/command_nodes.py` (`_ant`)
- `daodan/core/preparation/ant.py`, `daodan/core/container_runner.py` (`TOOLS["ant"]`)
- `daodan/core/dynamic/jvm.py`, `daodan/core/dynamic/runner.py`, `daodan/core/test_runners.py` (`ANT_RUNNER`)

## Limits and known gaps

- Configuring a project evaluates its top-level tasks, so the model runs only in the container. `AntModel.java`
  sends their output to standard error and closes standard input.
- A model command that fails, or whose answer is not the expected document, is `model_failed`.
- A target whose file is outside the inventory, or whose line is not in the file, is `command_origin_missing`.
- Targets whose name starts with `-`, and the implicit empty target, are not callable and are left out.
- The static reader reads only the file itself: each `<import>` and `<include>` is a stated gap of the listing, and a
  task that holds `${…}` leaves the node open.
- One `tests` entry per folder. A `junit` task nested in another task, a macro or an `antcall` is not seen: `no_tests`.
- No restore, and the preparation compiles nothing: the target's own dependencies compile in the execution. Ant
  gets no offline option, so a build that fetches its libraries there (Ivy, `<get>`) asks the run's proxy like any
  program: over `https` an allowed host answers and any other host asks, and a plain `http` address is refused. No
  run on a real Kiri has shown it yet.
- A `<junit>` that sets `newenvironment` starts its forks without the agent: `not_observed`.

## Tests

- `tests/test_ant_command_nodes.py`
- `tests/test_codebase_map_dynamic_jvm.py`
- `tests/test_real_jvm_build_tools.py`
- Real-project measures: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/jvm-and-dotnet.md)
