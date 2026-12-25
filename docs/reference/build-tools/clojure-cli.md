# Clojure CLI

The Clojure CLI (`clojure`, tools.deps) is Clojure's official tool to resolve dependencies and run programs from
`deps.edn`. Family: [JVM build tools](families/jvm.md).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 4/5 ([scale](README.md#support-scale)): no step 5 index, no observed tests |
| Capabilities | container model, command nodes, restore, step 7 builds and starts |
| Official site | [clojure.org/reference/clojure_cli](https://clojure.org/reference/clojure_cli) |
| Pinned version | Clojure CLI `1.12.8.1686`: `VERSION` and `ARCHIVE` in `daodan/core/preparation/clojure.py`, `VERSION` and `DOWNLOAD` in `daodan/core/premap/clojure.py` |
| Trigger files | `deps.edn` |
| `build-tools.json` gate | none: the `clojure` source runs on every project that holds a `deps.edn` |

## In the pipeline

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| 3 `recognize_stack` | host | as the [family](families/jvm.md#recognition) | nothing gates the source |
| 4 `find_modules`, static | host | finds `deps.edn` to schedule tools.deps | `model_not_run` until the container reports the unit and aliases |
| 4 `find_modules`, model | container (`clojure`, phase `execute`) | tools.deps' own `clojure.tools.deps.edn/create-edn-maps` reads the project's EDN alone (`{:root nil :user nil}`) and lists the aliases that can be invoked | `units` of kind `clojure-project`, `command_files` with one node per alias option |
| 5 `link_calls` | none | no analyzer indexes Clojure | no index |
| 7 `run_and_observe` | container | the runner restores the aliases a command names, then runs the command with the specialist's environment | builds and running apps |

An alias is listed as `-M:<alias>` when its `:main-opts` start with `-m` or `--main` and a namespace, and as
`-X:<alias>` when its `:exec-fn` is a qualified symbol. Other aliases are not listed.

## Commands Daodan runs

Step 4:

```sh
java -cp /daodan/state/tools/clojure/libexec/clojure-tools-1.12.8.1686.jar clojure.main -e '<MODEL>'
```

The command of a node:

```sh
clojure -Srepro -M:<alias>
clojure -Srepro -X:<alias>
```

Step 7, restore in the preparation (the `-M:`, `-X:` and `-A:` words of the command; it downloads their dependencies and runs nothing):

```sh
clojure -Srepro -P <alias options>
```

The specialist's environment (`ENV`) sets `JAVA_HOME` to the image's JDK, `CLJ_CACHE="$HOME/.cache/clojure"` and
`-Duser.home=$HOME` in `JAVA_TOOL_OPTIONS`.

## Progress

[`none`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool).

[`clojure`](https://clojure.org/reference/clojure_cli) has no option that says how far a download is, and prints one line
for people as each one starts. An alias runs the project's own program, and only that program knows how much is left.

## Code

- `daodan/core/premap/clojure.py`
- `daodan/core/preparation/clojure.py`, `daodan/core/preparation/jvm.py` (`RESTORES["clojure"]`),
  `daodan/core/container_runner.py` (`TOOLS["clojure"]`)
- `daodan/core/dynamic/runner.py`

## Limits and known gaps

- An answer that fails, lacks the header `clojure-cli-aliases/1` or holds a row that is not one `-M:` or `-X:` option
  is `model_failed`.
- A node has no line: the model gives the alias, not where `deps.edn` writes it.
- The restore reaches `repo.clojars.org` beside the registries.
- A failed restore is reported with the end of its log and the preparation goes on (`guarded`).
- The JVM observer does not run Clojure tests.

## Tests

- `tests/test_clojure_aliases.py`
- Real-project measures: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/jvm-and-dotnet.md)
