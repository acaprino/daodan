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

## Pick the interface

| Operation | Implement | Selection and result |
|---|---|---|
| Parse and walk source | [`LanguageAdapter`](../../daodan/core/languages/base.py) | Register the installed module and symbol in `languages.READERS`. The detected language selects `parse(content, file_path) -> ParseResult`. |
| Read facts statically | [`StaticSource`](../../daodan/core/analysis_services.py) | Add to `premap.SOURCES` or `entry_points.SOURCES`. Implement `run(context)`. Return facts and gaps, or `None` if inapplicable. |
| Ask a native tool | [`NativeSource` and `CommandRunner`](../../daodan/core/analysis_services.py) | `commands(context)` describes work. The runner returns one result per command in order. `read(context, commands, results)` converts it to the same facts. |
| Resolve calls or stylesheet edges | [`CodeGraphStrategy`](../../daodan/core/analyzer_strategy.py) | `indexers.analyzers()` discovers installed modules. `ModuleIndexerAdapter` supplies the common strategy. `build` returns a `GraphBatch` for the shared writer. |
| Infer targets from execution | [`Observer`](../../daodan/core/analysis_services.py) | `dynamic.observers()` discovers recorders. `plan` selects commands, `observe` returns sites and coverage, `external` describes outside callees. |
| Own a pipeline operation | [`Step` and `Product`](../../daodan/core/pipeline/contracts.py) | The ordered [registry](../../daodan/core/pipeline/__init__.py) defines dependencies, public data, execution scope and failure handling. |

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
   diagnostics in each launcher. Check the [dependency inventory](../plans/copertura-dipendenze.md),
   [upstream gaps](../upstream-gaps.md) and [repository rules](../../AGENTS.md) for new tools or ecosystems.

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
Report a known blocking failure with `StepFailed(cause, remedy)`. Preserve interruptions.

- `NAME` is a stable ID. `INPUTS` names earlier products. `OPTIONAL` allows absent evidence.
- `PRODUCTS` maps each output name to a `Product(fields, project)`. The fields are JSON Schemas.
  Project a small summary of the local report, or return `None` for absent evidence. The registry derives
  `OUTPUTS` and the input schemas of consumers from these declarations.
- `EXECUTES` declares whether project code can run in Daodan's container. `DISCOVERY` selects the reduced
  plan, including both snapshot services. `TASKS` lists optional delegated tasks by name. `WITHOUT` gives
  a remedy for a recoverable failure. `AFTER_FAILURE` identifies an
  independent successor for a blocking failure. See the [failure rules](../specs/pipeline-contract.md).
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
also declares the auxiliary file selection answer. Validate evidence before building prompts, mask project
text, validate each answer, then run `Task.check` against the supplied facts. A host review requires verified
sites. Command suggestions still need the existing approvals. A model answer alone cannot establish an edge.

Use [the conformance tests](../../tests/test_analysis_contracts.py) as a template. Cover both Python and JSON
paths, rejection before side effects, unavailable inputs, failure continuation and cleanup. Keep live tool
runs in the approved environment described in [Development](../development.md).
