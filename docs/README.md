# Documentation map

Daodan's documentation is ordered by depth. Each level assumes the one before it. Every term is defined in the
[glossary](concepts/glossary.md); the reason behind a choice is in its [decision record](adr/README.md).

| Level | Answers | Where |
|---|---|---|
| L0 Orientation | What is it, in one page | [`README.md`](../README.md) |
| L1 Functional picture | What it does, how it is used, what it guarantees | [`overview/`](overview/) |
| L2 Concepts | What the words and the records mean | [`concepts/`](concepts/) |
| L3 Architecture | How each step and service works | [`architecture/`](architecture/README.md) |
| L4 Reference | Exact formats, tools, catalogs | specifications, plugin and build-tool pages |

## Three reading paths

- **Use Daodan.** [What is Daodan](overview/what-is-daodan.md), [Getting started](overview/getting-started.md),
  [Surfaces](overview/surfaces.md), [How Daodan works](overview/how-daodan-works.md),
  [Safety model](overview/safety-model.md).
- **Work on the analysis.** The [glossary](concepts/glossary.md) and the [data model](concepts/data-model.md),
  [How Daodan works](overview/how-daodan-works.md), the [pipeline contract](specs/pipeline-contract.md), the
  [architecture index](architecture/README.md), then the page of the step or service you touch.
- **Review a decision.** The [ADR index](adr/README.md), then the architecture page the ADR names under Evidence.

## L1 · Overview

| Page | Content |
|---|---|
| [What is Daodan](overview/what-is-daodan.md) | The problem, who uses it, what it produces, what it is not |
| [Getting started](overview/getting-started.md) | Requirements, platforms, install, a first map, turning on a model |
| [Surfaces](overview/surfaces.md) | The window, the App, the MCP server, the plugins, the command line; who answers network approvals |
| [How Daodan works](overview/how-daodan-works.md) | One analysis of an example project, step by step |
| [Safety model](overview/safety-model.md) | What is untrusted, what Daodan guarantees, the accepted limits |

## L2 · Concepts

| Page | Content |
|---|---|
| [Glossary](concepts/glossary.md) | Every term, and the Italian values the map stores |
| [Data model](concepts/data-model.md) | The folder of a run and its artifacts: who writes each one and who reads it |
| [Modules](concepts/modules.md) | Build unit, `id` and `unit_key`, category, kind, surfaces, provenance, edges between modules |
| [Map model](concepts/map-model.md) | Species and natures of nodes, edge families, step verbs, flow types, depth and views |
| [Flows and links](concepts/flows-and-links.md) | Entry points, connection points, link rules, candidate and proven links, tracing a flow |
| [Gaps](concepts/gaps.md) | The record of a gap, its cause and remedy, the classes of gap |

## L3 · Architecture

The [architecture index](architecture/README.md) opens with the pipeline diagram and lists where the code departs from
the contract. Every step and service page has the same sections: responsibility, contract, mechanics, gaps, handoffs.

| Steps | Services |
|---|---|
| [1 List files](architecture/steps/01-list-files.md) | [Pipeline orchestration](architecture/services/pipeline-orchestration.md) |
| [2 Read code](architecture/steps/02-read-code.md) | [Container and egress](architecture/services/container-and-egress.md) |
| [3 Recognize stack](architecture/steps/03-recognize-stack.md) | [Secrets and masking](architecture/services/secrets-and-masking.md) |
| [4 Find modules](architecture/steps/04-find-modules.md) | [AI touchpoints](architecture/services/ai-touchpoints.md) |
| [5 Find entry points](architecture/steps/05-find-entry-points.md) | [Views and project file](architecture/services/views-and-project-file.md) |
| [6 Link calls](architecture/steps/06-link-calls.md) | [Review](architecture/services/review.md) |
| [7 Run and observe](architecture/steps/07-run-and-observe.md) | [Algorithms and tree walks](architecture/algorithms.md) |
| [8 Assemble graph](architecture/steps/08-assemble-graph.md) | [Arrows through hidden nodes](architecture/services/hidden-node-projection.md) |
| [9 Check dependencies](architecture/steps/09-check-dependencies.md) | [Dependency security](architecture/services/security.md) |

## L4 · Reference

| Page | Content |
|---|---|
| [Specifications](specs/README.md) | The index of the normative specifications and of the proposals |
| [Pipeline contract](specs/pipeline-contract.md) | The nine steps and the facts each one owns, the plan |
| [Project file](specs/project-file.md) | The SQLite format of `.daodan` |
| [Visual envelope](specs/visual-envelope.md) | The fields of `daodan/visual@1` |
| [Module preparation and start](specs/module-preparation-and-start.md) | Preparing and starting a module in the container |
| [Access and credentials](specs/proposed/access-and-credentials.md) | Proposal for access beyond login detection |
| [ZAP passive scan](specs/proposed/zap-passive-scan.md) | Daodan can display saved evidence. Live capture is confined to isolated synthetic tests. See the [implementation plan](plans/zap-passive-scan.md) |
| [Command line](reference/cli.md) | Every subcommand of `daodan`, with options, defaults and exit codes |
| [MCP tools](reference/mcp-tools.md) | The `codebase_map_*` tools, with parameters, defaults and answers |
| [Configuration](reference/configuration.md) | Environment variables, the settings store, the keyring |
| [Gap kinds](reference/gap-kinds.md) | Every gap identifier, by step, with its cause |
| [Reference corpus](reference/reference-corpus.md) | The files of a case under `examples/` and how a case is verified |
| [Service registry](reference/service-registry.md) | Where the registry's content is taken from and how it is refreshed |
| [Languages and tools](reference/languages.md) | Languages read, and every tool with its pinned version and where it runs |
| [Codebase Map plugin](reference/plugins/codebase-map.md) | Runs, entry modes, roles, phases and contracts of the plugin |
| [senior-review catalog](reference/plugins/senior-review-catalog.md) | The reviewers, what composes them and when the roster picks them |
| [Build tools](reference/build-tools/README.md) | One page per build tool: what Daodan reads and runs |
| [Upstream gaps](upstream-gaps.md) | Official tools with a measured defect, and what Daodan does |
| [Real cases](real-cases/README.md) | The reference corpus, one row per case |
| Module pages | [`formats`](../daodan/formats/README.md), [`secrets`](../daodan/secrets/README.md), [`ui`](../daodan/ui/README.md), [`delegated_tasks`](../daodan/core/delegated_tasks/README.md), [registry notices](../daodan/data/REGISTRY-NOTICES.md) |
| Plugin pages | [`codebase-map`](../plugins/codebase-map/README.md), [`senior-review`](../plugins/senior-review/README.md) |

## Roadmap

The [general roadmap](roadmap.md) links to the [dependency coverage plan](plans/copertura-dipendenze.md).
The plan separates discovery, preparation, indexing, observation and advisory coverage for each family,
including tools with no dedicated integration.

## Decisions, research, measures

- [Development](development.md): how Daodan is checked, released and tested; nothing is built on a developer's machine.
- [Decision records](adr/README.md): one decision each, with the options rejected and the evidence.
- [Research notes](research/README.md): the literature and tool comparisons the algorithms rest on, indexed by the component each one founds.
- [Benchmarks](../benchmarks/README.md): one row per benchmark with its question, component, decision rule, status and current result; each folder states its method and the provenance of every measure.
