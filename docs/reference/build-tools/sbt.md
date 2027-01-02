# sbt

sbt is the build tool of Scala and other JVM projects, whose build definition (`build.sbt`, `project/*.scala`) is
Scala code. Family: [JVM build tools](families/jvm.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 4/5 ([scale](README.md#support-scale)): no step 5 index |
| Capabilities | container model, command nodes, restore, step 7 observed tests, builds and starts |
| Official site | [scala-sbt.org](https://www.scala-sbt.org/) |
| Project version | [mise](mise.md) selects the declared launcher or the latest stable launcher. The launcher loads the `sbt.version` the build states. |
| Trigger files | `build.sbt`, `project/build.properties` |
| `build-tools.json` gate | none: the `sbt` source runs on every project that holds a trigger file |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 3 `recognize_stack` | host | as the [family](families/jvm.md#recognition) | nothing gates the source |
| 4 `find_modules` | container (`sbt`, phase `prepare`) | `sbt projects`, then `show {<uri>}<id>/thisProject` for each project the loaded builds have, whatever defines it, with the URI of the build `projects` lists it under | `units` of kind `sbt-project` with their dependencies, an `sbt` `workspace`, one `builds` and one `tests` entry per build (runner `sbt`), `command_files` with `compile`, `test` and `run` nodes per project |
| 5 `link_calls` | none | scip-java builds only Gradle and Maven: Java and Kotlin under an `sbt-project` are `unavailable`; no analyzer indexes Scala | a stated cause, no index |
| 7 `run_and_observe` | container | as the [family](families/jvm.md#step-7-tests-and-starts): the declared `tests` entry under the agent; builds and starts through the runner | observed call sites, test counts, running apps |

## Commands Daodan runs

Every command starts with the same words, below `$SBT`:

```sh
SBT="sbt -batch -no-colors -Dsbt.server.forcestart=false -Dsbt.supershell=false"
```

Step 4 (`SBT_OPTS=-Xmx1g`, `JAVA_OPTS=-Xmx1g`):

```sh
$SBT projects > /tmp/sbt-projects.txt
$SBT "show {<uri>}<id>/thisProject" ...
```

Step 7, observed tests (preparation, then execution under the agent; the `tests` entry's `argv` is
`sbt -batch -no-colors test`):

```sh
$SBT update Test/compile
timeout -k 30 3600 sbt -Dsbt.server.forcestart=false -Dsbt.supershell=false -batch -no-colors test
```

Step 7, builds and starts (restore in the preparation, then the entry's own command with `ENV`):

```sh
$SBT update compile
```

## Progress

[`events`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool), not returned yet.

sbt's server tells a client of the
[Build Server Protocol](https://build-server-protocol.github.io/docs/specification) when the compilation of each target
starts, goes on and ends. The number it sends is a percentage of that one target, in a field the protocol describes as an
amount of work: no total of the build. Daodan runs sbt with `-batch` and the server off, so it would have to start the
server. Tests on the JUnit Platform have the total of
[a listener](../languages.md#progress-of-the-tools-without-a-card), which Daodan does not add under sbt yet.

## Code

- `daodan/core/premap/sbt.py`, `daodan/core/premap/mercury_manifests.py` (the Scala
  and sbt versions as toolchains)
- `daodan/core/preparation/sbt.py`, `daodan/core/container_runner.py` (`TOOLS["sbt"]`)
- `daodan/core/indexers/jvm.py` (`OTHER_BUILDS`)
- `daodan/core/dynamic/jvm.py`, `daodan/core/dynamic/runner.py`, `daodan/core/test_runners.py` (`SBT_RUNNER`)

## Limits and known gaps

- The fast scan detects the build files. Projects, classpath edges and workspace membership wait for the background
  run to load the Scala build in the container. The selected project's display name comes from sbt's load message.
- A build that does not load, or lists no project, is `model_failed`. Resolve the build error and rerun the model.
- sbt stops at the first `show` that fails. The projects it showed before stay units; those `sbt projects` listed
  and it did not show are named in a `model_partial` gap.
- sbt resolves a bare id in the root build only. A project of another build (a `ProjectRef` to another folder,
  listed under that build's `In <uri>` header) is shown with that URI, and its command nodes are
  `{<folder>}<id>/<task>`, the folder relative to the build the command loads and encoded as in the URI
  (`{lib%20dir}`): sbt's key parser reads no space.
- No step 5 index: Java and Kotlin under an `sbt-project` are `unavailable`, with the cause the
  [family](families/jvm.md#step-5-analyzers) quotes.
- sbt reaches `repo.scala-sbt.org` and `scala.jfrog.io` beside the registries. In step 4 they pass `egress.preflight`:
  a host nobody decided stops the model until the person answers.
- An `sbt-project` with no declared `tests` entry is `no_tests`.
- Test counts come from sbt's own summary line (`Passed: Total …`, `Failed: Total …`) when the run wrote no JUnit XML
  report.
- A failed restore is reported with the end of its log and the preparation goes on (`guarded`).

## Tests

- `tests/test_codebase_map_premap_sbt.py` replays sbt's recorded answers. When the invocation changes, run
  `tests/fixtures/premap/sbt/record.py <case> ...` in a container (its image waits for its
  [conversion](../../backlog.md#8-prove-che-aspettano-la-conversione-da-modal)) for each case beside it. The script also keeps sbt's answer to each `{<folder>}<id>/` node prefix
  (`show {<folder>}<id>/baseDirectory`), which the test checks names that project's folder.
- `tests/test_codebase_map_dynamic_jvm.py`
- `tests/test_real_jvm_build_tools.py`
- Real-project measures: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/jvm-and-dotnet.md)
