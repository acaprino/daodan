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
- **Work on the analysis.** The [glossary](concepts/glossary.md), [How Daodan works](overview/how-daodan-works.md),
  the [architecture index](architecture/README.md), then the page of the step or service you touch and the
  specifications it names.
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
| [Concepts and definitions](concetti-e-definizioni.md) (Italian) | Modules, `unit_key`, kinds, surfaces, nodes, edges, flows |

## L3 · Architecture

The [architecture index](architecture/README.md) lists the pipeline, the algorithms and the tree walks.

| Steps | Services |
|---|---|
| [1 List files](architecture/steps/01-list-files.md) | [Pipeline orchestration](architecture/services/pipeline-orchestration.md) |
| [2 Read code](architecture/steps/02-read-code.md) | [Container and egress](architecture/services/container-and-egress.md) |
| [3 Recognize stack](architecture/steps/03-recognize-stack.md) | [Secrets and masking](architecture/services/secrets-and-masking.md) |
| [4 Find modules](architecture/steps/04-find-modules.md) | [AI touchpoints](architecture/services/ai-touchpoints.md) |
| [5 Find entry points](architecture/steps/05-find-entry-points.md) | |
| [6 Link calls](architecture/steps/06-link-calls.md) | |
| [7 Run and observe](architecture/steps/07-run-and-observe.md) | |
| [8 Assemble graph](architecture/steps/08-assemble-graph.md) | |

## L4 · Reference

| Page | Content |
|---|---|
| [Architecture contract](specs/architettura.md) (Italian) | Which step owns each fact, the plan, the node model |
| [`.daodan` format](formato-daodan.md) (Italian) | The project file |
| [Module preparation and start](specs/2026-12-10-ambiente-kiri-modulo.md) (Italian) | Preparing and starting a module in the container |
| [Engines through Vago and Mukade](specs/2026-12-09-motori-vago-mukade.md) (Italian) | How Daodan reaches a model |
| [Access and credentials](specs/2026-11-29-accessi-e-credenziali.md), [ZAP passive scan](specs/2026-11-28-zap-scansione-passiva.md) (Italian) | Proposals |
| [Codebase Map plugin](plugins/codebase-map.md), [languages](plugins/codebase-map-linguaggi.md) (Italian) | The plugin's contracts; analyzers per language |
| [senior-review catalog](plugins/senior-review-catalogo.md) (Italian) | The reviewers and what composes them |
| [Build tools](build-tools/README.md) (Italian) | One page per build tool: what Daodan reads and runs |
| [Upstream gaps](upstream-gaps.md) (Italian) | Official tools with a measured defect, and what Daodan does |
| [Real cases](real-cases/README.md) | The reference corpus, one row per case |
| Module pages | [`formats`](../daodan/formats/README.md), [`secrets`](../daodan/secrets/README.md), [`ui`](../daodan/ui/README.md), [`delegated_tasks`](../daodan/core/delegated_tasks/README.md), [registry notices](../daodan/data/REGISTRY-NOTICES.md) |
| Plugin pages | [`codebase-map`](../plugins/codebase-map/README.md), [`senior-review`](../plugins/senior-review/README.md) |

## Decisions, research, measures

- [Decision records](adr/README.md): one decision each, with the options rejected and the evidence.
- [Research notes](research/README.md): the literature and tool comparisons the algorithms rest on.
- [`benchmarks/`](../benchmarks/): each folder states its question, method, decision rule and measured result.
