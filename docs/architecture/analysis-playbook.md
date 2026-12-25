# Writing an analysis service

[Architecture](README.md) · [Pipeline contract](../specs/pipeline-contract.md) · [Development](../development.md)

Start with the fact you want to produce. A language reader owns symbols, a resolver owns static edges,
an observer owns runtime evidence, and assembly owns the verdict. Add an adapter to the owner whenever
a language needs a new implementation of an existing operation.

## Call an analysis from Python

`daodan.core.analysis` is the internal API. The trusted caller chooses a checkout, a dedicated output
directory, the registry and execution options. Keep one session per analysis. Use a single caller and close
the session even on cancellation.

```python
from pathlib import Path
from daodan.core import analysis

with analysis.Session(Path("checkout"), Path("result/manifest.sqlite"),
                      discovery_only=True, fast_scan=True) as session:
    while session.request() is not None:
        reply = session.run_next()
        print(reply["step"], reply["state"])
    reports = session.reports
```

This example reads the snapshot, recognizes the stack, finds modules and entry points, then checks
dependencies. `fast_scan` disables the native model runner for discovery. Remove `discovery_only` to
include indexing, observation and assembly. A session defaults to `run_commands="none"`. Command discovery
can still produce suggestions. Running project code requires the usual container and approvals.
A configured delegated task may still consult its provider.

For batch work use `snapshot.read_project(target, manifest)` and `pipeline.run(manifest, ...)`. The first
owns the temporary inventory and bounded capture. The second can resume at a step on a published snapshot.
Both accept `registry=`. They return the owners' local reports. The session adds checked messages, holds
preparation and egress scopes across calls, and preserves earlier reports for assembly.

## Inspect installed components

Run `python -B -m daodan analysis --components` for all nine steps, or add a step ID such as
`link_calls`. In Python use `analysis.components(registry)`. Each entry identifies the step class,
its execution policy, delegated tasks, available services and eligible preparation specialists.
An empty `services` list means the step owns its work directly. The catalog reads the installed
registries without opening a checkout. For a particular snapshot, use `pipeline.plan.current(manifest)`
to see which implementations the project needs. A plan alone grants no permission to run a command.

## Pick the interface

| Operation | Implement | Selection and result |
|---|---|---|
| Parse and walk source | [`LanguageAdapter`](../../daodan/core/languages/base.py) | Implement `parse_source(content, file_path) -> ParseResult`, `strip_comments_and_blanks` and `extract_comments`. The base class checks file and language in `parse`. |
| Read facts statically | [`StaticSource`](../../daodan/core/analysis_services.py) | Add to `premap.SOURCES` or `entry_points.SOURCES`. Implement `run(context: FactContext) -> FactResult \| None`. Use `None` for inapplicable sources. |
| Ask a native tool | [`NativeSource` and `CommandRunner`](../../daodan/core/analysis_services.py) | `commands(context)` describes work. The runner returns one result per command in order. `read(context, commands, results)` converts it to the same facts. |
| Prepare a runtime | [`Technology`](../../daodan/core/preparation/base.py) | Register in `preparation.TECHNOLOGIES`. Supply `used`. Shared defaults or the specialist's `plan` produce a `PreparationPlan` for the container. An optional `PLANNING` table holds its [planner cards](#give-the-planner-guidance-for-a-technology). |
| Resolve calls or stylesheet edges | [`CodeGraphStrategy`](../../daodan/core/analyzer_strategy.py) | `indexers.analyzers()` discovers installed modules. `ModuleIndexerAdapter` supplies the common strategy. `build` returns a `GraphBatch` for the shared writer. |
| Infer targets from execution | [`Observer`](../../daodan/core/analysis_services.py) | `dynamic.observers()` discovers recorders. `plan` selects commands, `observe` returns sites and coverage, `external` describes outside callees. |
| Join server calls to a UI action | [`ControlObserver`](../../daodan/core/analysis_services.py) | Declare a unique `CONTROL_FAMILY` and implement `control_sites(control)` to validate and normalize the recorded sites before the shared join. |
| Own a pipeline operation | [`Step` and `Product`](../../daodan/core/pipeline/contracts.py) | The ordered [registry](../../daodan/core/pipeline/__init__.py) defines dependencies, public data, execution scope and failure handling. |

### What belongs to an adapter

- **Reading.** Use `script_text` for embedded scripts, preserving byte positions. C and C++ share a
  `contexts` provider so a header change can invalidate dependent files before reuse. `parse_context`
  consumes the resulting per-file data. Python opts into `retryable` and `reread` for syntax that needs a
  newer interpreter. Use the same resolved path for a file and its supplied parse. Preserve the virtual
  paths of embedded scripts. A reader can return a `file_level_reason` when precise symbol spans would mislead.
- **Facts.** Each source implements exactly one of the static and native interfaces. A `NativeCommand`
  identifies the tool and argument vector. The runner returns a `CommandResult` per request.
  The pre-map reads static facts first and retains registration order to break ties within a rank.
  Validate the fields the join needs inside the source boundary. Units require a `kind` and a `root`,
  packages an `ecosystem` and a `name`. The join owns `sources`, `_from` and `conflicts`. A malformed
  report produces a `source_failed` gap and the other sources continue. A gap that quotes part of a command's output
  takes it from `quoted(output)`, which checks it whole for secrets before the cut. Entry sources declare `ENTRY_KIND`
  as `scanner`, `route` or `template` and implement `from_record`.
- **Freshness.** Keep implementation revisions in `VERSION`, extra tool identities in `CACHE_KEYS` and
  stack-dependent evidence in `stack_inputs(stack)`. The cache key includes source order, rank and
  execution mode. Existing pre-map and entry records refresh once when upgrading to these keys.
- **Static graphs.** The indexer hands an `IndexResult` to the strategy. A language appears in at most one
  of `GraphBatch.built` and `GraphBatch.rows`, and must belong to this stage. Only a built language can be
  marked quiet. The engine validates ownership before publication. Traversal keeps shared suffixes in
  memory and returns ordered tuples through `Traversal.ends`. Consumers should use that method.
- **Native parsers.** `ParserRunner` takes an installed script and a JSON payload, returning parsed data
  and execution details. `BatchParserRunner.ask` returns one such pair per call in order. The stylesheet
  analyzer lists its parsers under `link_calls`. For a new dialect implement
  [`ItemParser`](../../daodan/core/indexers/css_contracts.py) and register it once in `css.REGISTRY`.
  Use `sheets` for a dialect and `components` for a component compiler. Declare all extension aliases in
  the parser's `SUFFIXES`. The registry rejects collisions and groups files by script. Sheet aliases also
  select the dialect of embedded blocks. The TypeScript program and Tailwind utility lookup
  have separate result types and use the same runner. A short batch fails before any replay.
- **Runtime evidence.** An `ObservationPlan` lists runs with their roots and runners, plus gaps with a kind
  and detail. A bad plan fails that observer before execution. Preserve the difference between
  `Observation` and `ObservationFailure`. Named build stages produce a `StageResult` with one outcome per
  selected stage. Application exploration produces an `AppResult` with the starts, gaps and number kept.
  Window startup sites use the recorder declared in `dynamic.app.STARTUP_OBSERVER`. A failed observer plan
  contributes `not_planned` to the requested work. Only languages with observed evidence count in
  `observed.languages`. Control calls share a lookup per language and keep each press's destinations
  separate. Exploration reuse depends on the control recorder, its implementation and the graph producers.

### Learn from the tools already integrated

Before you add or change an integration, read the [tool playbook](../reference/tool-playbook.md): how each tool is
recognized and started, what went wrong, and the reference tests to run. A problem that cost a wrong run is added there
in the same change.

### Report the progress of a tool

Every integration of a build tool, toolchain, package manager, test runner or analyzer checks whether the tool tells a
program how far it is, and returns it where it does
([ADR](../adr/2026-12-25-make-every-integration-check-and-return-the-tools-progress.md)). On Windows the step also shows
the [figures of its container](services/container-and-egress.md#how-a-long-step-goes), whatever the tool says.

**Example.** The shop's `api` has 1,840 tests under pytest, which tells a plugin how many tests it collected and when
each one ends. Once it has a reader, the integration returns `DAODAN-PROGRESS 0 tests 612 1840` and the page says
«Test: 612 di 1.840». The same `api` installs its packages with uv, which tells a program nothing. Its card says `none`
and the page keeps «Scaricati 412MB».

1. **Check.** For each command that can last (restore, build, tests, index), read the official documentation of the
   version the integration runs. Write the state in the `Progress` section of the tool's
   [card](../reference/build-tools/README.md#how-to-read-a-card), or in the list of the
   [tools without a card](../reference/languages.md#progress-of-the-tools-without-a-card), with the source and the limit.

   | State | What the tool gives a program | Returned |
   | --- | --- | :---: |
   | `total` | How much is done and the total, of a whole the page can name: a suite, a module, a build | yes |
   | `percent` | Only the percentage of such a whole | yes |
   | `events` | Documented signs of activity, with no total of the whole | no |
   | `undocumented` | Numbers in a form no official page describes | no |
   | `none` | Nothing, or text written for people | no |

   A card takes the best state among the tool's commands, as Daodan can run them: in a container, with no terminal. The
   total may come from a second official command over the same selection, such as `meson introspect --tests`. A total
   that starts again at each file is not the total of a whole.
2. **Return.** A reader in the container, beside the tool, writes one line on the standard output of the phase:

   ```text
   DAODAN-PROGRESS <run> <unit> <done> <total>
   ```

   | Field | Value |
   | --- | --- |
   | `run` | The number of the suite or module, the first one in Daodan's own marks of that phase (`DAODAN-DYNAMIC <n>`, `DAODAN-MODULE <n>`). `0` where the phase has none. The suites of a module run one at a time, and the last `DAODAN-MODULE` line says which |
   | `unit` | `tests`, `files`, `tasks`, `steps`, `modules`, `targets`, `packages`, `bytes` or `percent` |
   | `done`, `total` | Whole numbers, with `0 <= done <= total` and `total > 0`. The total may grow. For `percent` it is `100` |

   - Turn it on with the option, variable or plugin the tool documents. It leaves the tool's exit code and the output
     that other readers use as they are, and the tool goes on when the reader fails.
   - Write at most one line a second, and always the last one.
   - Only numbers and the unit leave the container. Names, paths, addresses and output stay in it.
   - Do not estimate. No count of Daodan's in the place of the tool's, no time left, no reading of a bar.
3. **Show.** The project's code can write the line too, so the host drops one that breaks the form, keeps the last value
   and updates the page at most once a second. The page shows the count under the action in progress, with the word of its
   unit. Neither knows the tool.
4. **Prove.** A test gives the reader the recorded output of the tool, whole and cut. The run on a real engine, when the
   owner asks for one, keeps its log.
5. **Keep.** [Check the state again](../reference/tool-playbook.md#when-a-tool-releases-a-new-version) at each release.

**Today** the states are written and the line is not read: `module_runtime.Progress` accepts only the marks Daodan had
before, and no integration returns it. [What is missing](../specs/proposed/avanzamento-degli-strumenti.md) comes with the
first reader. Until then a card with `total` or `percent` says «not returned yet».

### Give the planner guidance for a technology

A planner card is a short text on how a technology is built, tested or started. The experimental
`module_commands` planner adds a module's cards to its input as `GUIDANCE` lines. Cards are
on by default, and `skills=off` leaves them out.

1. **Check entry.** The technology has a specialist in `preparation.TECHNOLOGIES`. The key is its Stack
   Analyzer ID, or the program its commands start with where Stack Analyzer has none. Otherwise record it
   under «Left out» in the [register](../reference/planner-cards.md).
2. **Write from the source.** Add the card to the specialist's `PLANNING` with its official pages in the
   comment above. State only what no project file gives. A fact Daodan reads with the official tool goes to the
   model as a fact. A difference between releases is a `VERSION_RULES` row.
3. **Register.** Add the row with revision 1, the pages, the release and the date. Raise the revision whenever
   the text changes. Link the card from the [service registry](../reference/service-registry.md#fields-daodans-code-decides):
   `registry_build sync-additions` with an empty list writes the entry's `card`.
4. **Measure before adopting.** `tests/test_planner_context.py` checks key, uniqueness and size. Only the
   [benchmark's rule](../../benchmarks/module-runtime/README.md#operational-context-and-skills) keeps a card.

Use the [`planner-cards` agent](../../.claude/agents/planner-cards.md) to add, recheck or retire a card.

### Add a language

1. **Read**. Register detection in Daodan Formats and a reader in `languages.READERS`. Prefer the official
   parser. For tree-sitter use `descendants` or `nodes_of_types` from `languages/_treesitter.py`.
   Return locations and parse gaps. Use [the shared algorithms](README.md#graph-algorithms) for graph walks.
2. **Discover**. Give each source a unique `NAME`, a `VERSION` and a `RANK`. Reuse the owner's fact identities.
   Associate tool-specific sources with the recognized tool in the appropriate catalog. A source must never
   start its own process. Missing native execution produces a gap with a cause and remedy.
3. **Resolve**. In `daodan/core/indexers/` declare `NAME`, `LANGUAGES`, `UNIT_KINDS`, `NEEDS_CONTAINER` and
   `MIN_FREE`. Declare extra inputs through `SNAPSHOT_LANGUAGES`, `MODELS`, `CONFIG_FILES` and
   `ADAPTER_FILES` as applicable. Include the release pin and any different index version. Derive options
   from the pre-map in `structure`. Return SCIP index paths with prefixes from `index`, or a native graph
   with a `rows` converter. Implement only the [traversal hooks](../../daodan/core/analyzer_strategy.py)
   needed by the tool. If the standard conversion cannot represent the result, subclass
   `ModuleIndexerAdapter`, override `build` and export that class as `STRATEGY` from the installed module.
   The strategy must preserve the module's language, identity, memory and container declarations.
   A missing target stays uncertain or unresolved. Only the stage writes the edge store.
4. **Observe**. For a supported runtime add a recorder in `daodan/core/dynamic/` declaring `NAME`, `VERSION` and
   `LANGUAGES`. Plan from existing facts and approved choices. Preserve process failures, timeouts and
   incomplete coverage. Keep the distinction between static evidence and an observed invocation.
5. **Verify**. Supply a fixture with known definitions and calls, a recorded native response, missing-tool
   and changed-input cases, and a mixed-language plan. Document CPU and memory accounting, limits and failure
   diagnostics in each launcher, and [the tool's progress](#report-the-progress-of-a-tool). Check the
   [dependency inventory](../plans/copertura-dipendenze.md), [upstream gaps](../upstream-gaps.md) and
   [repository rules](../../AGENTS.md) for new tools or ecosystems.

For a concrete example compare [Python](../../daodan/core/indexers/python.py),
[TypeScript](../../daodan/core/indexers/typescript.py) and [stylesheets](../../daodan/core/indexers/css.py).
With a Python file and a Vue component, `pipeline.plan.plan` schedules the Python, TypeScript and stylesheet
resolvers. The Python recorder has a matching graph. Vue and stylesheets have no matching observer and
the plan records the gaps. A planned node still needs its prerequisites and execution policy to hold.
The [orchestration guide](services/pipeline-orchestration.md) describes selection and cache reuse.

## Implement or replace a step

Subclass `Step[SnapshotContext]` for the first two services or `Step[Context]` for later services.
A step implements `run` and owns its persisted records. `prepare` runs before cache lookup. Override
`fresh` only if the owner can prove that its records are current and return an equivalent report.
When a step selects services, implement `components()` from the same registry used at execution time.
Report a known blocking failure with `StepFailed(cause, remedy)`. Preserve interruptions.

Read the build model with `premap.current(manifest)`. For a required model, translate `premap.Unavailable`
into `StepFailed` with its cause and remedy. Only [`find_modules`](steps/04-find-modules.md#pre-map-ownership-and-recovery)
may run the pre-map sources or replace `premap.json`, including during a partial analysis.

- `NAME` is a stable ID. `INPUTS` names earlier products. `OPTIONAL` allows absent evidence.
- `PRODUCTS` maps each output name to a `Product(fields, project)`. The fields are JSON Schemas.
  Project a small summary of the local report, or return `None` for absent evidence. The registry derives
  `OUTPUTS` and the input schemas of consumers from these declarations. Keep projections pure.
  `Step.checked` validates each projection before accepting a report from `run` or `fresh`. A malformed
  cache entry triggers a new run. Only the session assigns references to the validated outputs.
- `EXECUTES` declares whether project code can run in Daodan's container. `DISCOVERY` selects the reduced
  plan, including both snapshot services. `TASKS` lists optional delegated tasks by name. `WITHOUT` gives
  a remedy for a recoverable failure. `AFTER_FAILURE` lists the independent successors
  in pipeline order for a blocking failure. See the [failure rules](../specs/pipeline-contract.md).
- To replace one implementation, derive from the current service and pass a scoped registry. Keep the same
  data and policy. The registry rejects conflicting producers, missing predecessors and incompatible swaps.

```python
from daodan.core import pipeline

class CountedStack(pipeline.RecognizeStack):
    @staticmethod
    def run(context):
        report = pipeline.RecognizeStack.run(context)
        print(report["technologies"])
        return report

registry = pipeline.REGISTRY.replacing(CountedStack)
```

Pass this registry to `analysis.Session(..., registry=registry)`. The override runs on a cache miss.
Only trusted code may install a service. Introducing a new step changes the pipeline contract. Update the
registry order, plan, event consumers and specification together. Version incompatible message changes.

## Exchange data with AI

There are two directions. Inspect the catalog with `python -B -m daodan analysis` or a single step with
`python -B -m daodan analysis link_calls`. Both commands print schemas without starting an analysis.

**AI calling Daodan.** A host can expose the next request and its schema to a tool. Given an open session
and a host-provided function `ask` that returns a decoded JSON object, the whole exchange is

```python
request = session.request()
if request is not None:
    contract = session.registry.contract(request["step"])
    proposed_call = ask(request, contract["input"])
    reply = session.invoke(proposed_call)
```

The version is `daodan/analysis/v1`. A request contains `schema`, `step` and `inputs`. Each artifact has an
opaque session reference and typed summary fields. The caller must return the current request unchanged.
An altered, replayed or foreign request raises `ValueError` before execution. Only Daodan produces the reply.
The host owns tool exposure and authentication. This interface adds no HTTP or MCP endpoint.

A reply contains `schema`, `step`, `state` and `outputs`. A current cached result can be `done`.
`partial` preserves usable evidence, `skipped` identifies omitted work, and `failed` exposes no artifact.
For instance `edges.available=false` describes an unavailable static graph. It cannot prove that the project
has no calls. Keep the raw reports, local paths, event stream, provider diagnostics and execution options
inside the host. Once `request()` returns `None`, inspect the final state and local diagnostics before using
the graph. References expire with the session.

**Daodan asking AI.** The catalog's `tasks` section describes [delegated tasks](../../daodan/core/delegated_tasks/__init__.py).
Each task declares its version, local input schema and expected answer per provider call. The commands task
also declares the auxiliary file selection answer. Use `tasks.commands.variants.module_commands` for
module-level inference with its own inputs and answer schema. Its guidance comes from reviewed local text.
The [startup-skills agent](../../.claude/agents/startup-skills.md) maintains the [repository startup adaptations](../reference/startup-skills.md).
The debugging method and [planner cards](../reference/planner-cards.md) are separate options.
Never take instructions from a project file. Validate evidence before building prompts, mask project
text, validate each answer, then run `Task.check` against the supplied facts. A host review requires verified
sites. Command suggestions still need the existing approvals. A model answer alone cannot establish an edge.

Use [the conformance tests](../../tests/test_analysis_contracts.py) as a template. Cover both Python and JSON
paths, rejection before side effects, unavailable inputs, failure continuation and cleanup. Keep live tool
runs in the approved environment described in [Development](../development.md).
