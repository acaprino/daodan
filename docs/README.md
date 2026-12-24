# Daodan documentation

[← Daodan](../README.md) · [Find a topic](#find-a-topic) · [Search](#search-the-docs) · [Reading guide](#reading-guide) · [Glossary](concepts/glossary.md) · [Reference](#l4--reference)

**New to Daodan?** [Follow a missing order](overview/what-is-daodan.md) through a fictional shop
without installing anything. To explore a real project, [open the saved Robot Shop map](../README.md#quick-start).

## Find a topic

| I want to… | Start here | Go deeper |
| --- | --- | --- |
| Open a saved map or analyze a project | [Quick start](../README.md#quick-start) | [App, CLI and MCP](overview/surfaces.md) · [What runs by default](overview/safety-model.md#what-runs-by-default) |
| Trace a click to code | [Flows and links](concepts/flows-and-links.md) | [Recorded calls](architecture/steps/07-run-and-observe.md) · [Missing evidence](concepts/gaps.md) |
| Check .NET, Java, Python or another language | [Support percentages](technology-support.md#languages-and-runtimes) | [Language tools and versions](reference/languages.md) · [Build tools](reference/build-tools/README.md) |
| Find a framework, library, tool or service | [Stack Analyzer catalog](reference/stack-catalog.md) | [Detection rules and registry](reference/service-registry.md) · [Planner cards](reference/planner-cards.md) |
| Check web, desktop, Windows, Android or iOS testing | [Interfaces and devices](technology-support.md#interfaces-and-devices) | [GUI technologies](reference/stack-catalog.md#interfaces) · [UI readers and tested controls](architecture/services/ui-agent/lettori.md#copertura-per-interfaccia) |
| Save AI tokens and protect secrets | [Give an agent context](reference/mcp-tools.md#before-and-after-an-edit) | [Token savings goal](product-brief.md#5-risparmio-di-token) · [MCP tools](reference/mcp-tools.md) · [Secret masking](architecture/services/secrets-and-masking.md) |
| Review a change before shipping | [Pre-release checks](../README.md#before-you-ship-a-vibe-coded-app) | [Senior Review](../plugins/senior-review/README.md) · [Review coverage](architecture/review-playbook.md#decide-what-missing-evidence-changes) |
| Check dependency versions for advisories | [Update the catalog and scan](architecture/services/security.md#one-machine) | [What step 9 checks](architecture/steps/09-check-dependencies.md) · [Coverage plan](plans/copertura-dipendenze.md) |
| Understand or extend the analysis | [Nine pipeline steps](architecture/README.md#steps) | [Analysis playbook](architecture/analysis-playbook.md) · [Decisions and benchmarks](#decisions-research-measures) |
| Compare Daodan with Repomix, CodeRabbit and other tools | [Comparison](comparison.md) | [AI context and tokens](comparison.md#repomix-and-daodan-for-ai-context) · [Product brief](product-brief.md) |
| See what is planned | [Roadmap](roadmap.md) | [Open work](technology-support.md#open-work) · [Proposals](specs/README.md#proposed) |

## Search the docs

- **On this page** use **Ctrl+F** or **⌘F**. For a specific framework such as Spring Boot or a toolkit such as WinUI, open the [catalog](reference/stack-catalog.md) and search there.
- **On GitHub** try [searching for Playwright](https://github.com/search?q=repo%3Aacaprino%2Fdaodan+path%3Adocs%2F+language%3AMarkdown+Playwright&type=code). Replace `Playwright` with your term. GitHub code search uses the default branch (`main`) and may require sign-in.
- **On your branch** open the checkout in VS Code, press **Ctrl+Shift+F** or **⇧⌘F** and enter `docs/**/*.md` in **Files to include**. To find the writer of a record, search for its filename, such as `stack.json` or `ui.json`.

## Daodan at a glance

```mermaid
flowchart LR
    files[Project files] --> analysis[Analysis]
    analysis --> map[Code map]
    map --> trace[Follow a request]
    map --> review[Review a change]
    analysis --> deps[Dependency report]
```

From [project files](architecture/steps/01-list-files.md), the [analysis](overview/how-daodan-works.md) builds a
[code map](concepts/map-model.md) you can use to [follow a request](concepts/flows-and-links.md) or
[review a change](architecture/services/review.md). The [dependency report](architecture/steps/09-check-dependencies.md)
compares recorded versions with known advisories.

## Reading guide

Follow the arrows on each page or pick a level here. The middle link returns to your section of this guide.

[L0 · Introduction](../README.md) → [L1 · Overview](#l1--overview) → [L2 · Concepts](#l2--concepts)
→ [L3 · Architecture](#l3--architecture) → [L4 · Reference](#l4--reference)

## L1 · Overview

For a first pass, read the opening example and [The picture](overview/how-daodan-works.md#the-picture).
The bold arrows take you past the detailed tables.

| Read in order | What to look for |
|---|---|
| 1. [What is Daodan](overview/what-is-daodan.md) | Find the function that handles a new order. |
| 2. [How Daodan works](overview/how-daodan-works.md) | See how Daodan connects two files that never name each other. |

**Try it.** Can you point to the handler? What more would you need to show that this order was saved?
[Continue to the map →](concepts/map-model.md)

### Make your own map

To try the same exercise on a project, [choose an interface](overview/surfaces.md) →
[check what can run](overview/safety-model.md) → [make your first map](overview/getting-started.md).
Then rejoin the guide at [The map model](concepts/map-model.md).

## L2 · Concepts

| Read in order | Question |
|---|---|
| 1. [The map model](concepts/map-model.md) | What does an arrow represent when I open or hide part of the map? |
| 2. [Flows and links](concepts/flows-and-links.md) | How far can I trust a path and where does the trace stop? |
| 3. [Gaps](concepts/gaps.md) | What can I still conclude if two handlers match? |
| 4. [Modules](concepts/modules.md) | Why do the web app and the API belong to separate modules? |
| 5. [Data model](concepts/data-model.md) | Where is the evidence stored and which step wrote it? |

**Try it.** Compare [a missing handler with two matching handlers](concepts/gaps.md).
Which case gives you candidates to inspect? The [glossary](concepts/glossary.md) explains the terms and Italian labels.

## L3 · Architecture

Start with the [architecture index](architecture/README.md). Follow all nine steps below or jump to the
[route matching rules](architecture/steps/08-assemble-graph.md#mechanics) for the shop.

| Question | Steps in order |
|---|---|
| What is in the project? | [1 List files](architecture/steps/01-list-files.md) → [2 Read code](architecture/steps/02-read-code.md) → [3 Recognize stack](architecture/steps/03-recognize-stack.md) |
| Where does a request go? | [4 Find modules](architecture/steps/04-find-modules.md) → [5 Link calls](architecture/steps/05-link-calls.md) → [6 Find entry points](architecture/steps/06-find-entry-points.md) |
| What did Daodan establish? | [7 Run and observe](architecture/steps/07-run-and-observe.md) → [8 Assemble graph](architecture/steps/08-assemble-graph.md) → [9 Check dependencies](architecture/steps/09-check-dependencies.md) |

### Shared services

- **Run an analysis.** [Orchestration](architecture/services/pipeline-orchestration.md) ·
  [Container and egress](architecture/services/container-and-egress.md) · [Secrets and masking](architecture/services/secrets-and-masking.md) ·
  [Desktop windows](architecture/services/desktop-windows.md) · [UI agent prototype](architecture/services/ui-agent/README.md)
- **Understand the graph.** [Algorithms and tree walks](architecture/algorithms.md) ·
  [Views and project file](architecture/services/views-and-project-file.md) · [Arrows through hidden nodes](architecture/services/hidden-node-projection.md)
- **Inspect the results.** [AI touchpoints](architecture/services/ai-touchpoints.md) ·
  [Review](architecture/services/review.md) · [Review a dependency change](architecture/services/review.md#dependency-changes) · [Dependency security](architecture/services/security.md)
- **Maintain Senior Review.** [Review playbook](architecture/review-playbook.md) · [Reviewer catalog](reference/plugins/senior-review-catalog.md)

## L4 · Reference

The [specifications](specs/README.md) separate current contracts from proposals.
To check the shop example, compare the [relation's status](specs/visual-envelope.md#relations) with
[the flow's completeness](specs/visual-envelope.md#flows).

### Contracts and formats

[Pipeline contract](specs/pipeline-contract.md) → [Module preparation and start](specs/module-preparation-and-start.md)
→ [Visual envelope](specs/visual-envelope.md) → [Project file](specs/project-file.md)

### Tools and catalogs

| I want to… | Open |
|---|---|
| Run or configure Daodan | [Command line](reference/cli.md) · [Configuration](reference/configuration.md) · [Project settings in Kiri](reference/configuration.md#project-settings-in-kiri) · [MCP tools](reference/mcp-tools.md) |
| Understand a plugin | [Codebase Map](reference/plugins/codebase-map.md) · [Senior Review catalog](reference/plugins/senior-review-catalog.md) |
| Investigate a gap | [Gap kinds](reference/gap-kinds.md) · [Upstream gaps](upstream-gaps.md) |
| Maintain local guidance | [Local agents](development.md#local-agents) · [Repository startup skills](reference/startup-skills.md) |
| Check technology support | [Coverage and open work](technology-support.md) · [Stack Analyzer and UI catalog](reference/stack-catalog.md) · [UI readers](architecture/services/ui-agent/lettori.md) |
| Maintain a technology integration | [Tool playbook](reference/tool-playbook.md) · [Languages and tools](reference/languages.md) · [Build tools](reference/build-tools/README.md) · [Service registry](reference/service-registry.md) · [Planner cards](reference/planner-cards.md) |
| Trace the tools Daodan reuses | [Upstream repositories](reference/upstream-repositories.md) · Stack Analyzer, GUI exploration, Kiri, ZAP, secret detection and review sources |
| Compare the map with a real project | [Reference corpus](reference/reference-corpus.md) · [Real cases](real-cases/README.md) |
| Read a module's own guide | [Formats](../daodan/formats/README.md) · [Secrets](../daodan/secrets/README.md) · [UI detection](../daodan/ui/README.md) · [UI agent](architecture/services/ui-agent/README.md) · [Delegated tasks](../daodan/core/delegated_tasks/README.md) · [Registry notices](../daodan/data/REGISTRY-NOTICES.md) |
| Use a plugin | [Codebase Map](../plugins/codebase-map/README.md) · [Senior Review](../plugins/senior-review/README.md) |

## Decisions, research, measures

Start with a [decision record](adr/README.md), read the [research notes](research/README.md) for the
alternatives, and check the [benchmarks](../benchmarks/README.md) for measured results.
[Development](development.md) explains how changes are tested and released.

For the shop, see [why two ends need a shared key](adr/2026-11-27-join-flow-links-only-on-a-shared-literal-key.md)
and [which other connection points were studied](research/flow-connection-points.md).

| Question | Where to look | What the evidence covers |
| --- | --- | --- |
| How much context does an agent need? | [Context retrieval study](../benchmarks/context-retrieval/README.md) | Historical experiments on code selection. [Token savings per task](product-brief.md#come-misurare-il-risparmio-di-token) remain unmeasured. |
| Which secrets can Daodan detect? | [Credential probes](../benchmarks/secret-detection/README.md#stack-analyzer-credential-probes) | Offline detection cases and [limits of masking](overview/safety-model.md#remaining-risks). |
| Does model review improve stack detection? | [Step 4 review](specs/proposed/stack-review.md) | Neither variant met the [benchmark criteria](../benchmarks/stack-review/README.md#result). Proposed corrections are stored separately. |
| Does a dependency change reach the right reviewer? | [Reviewer selection](../benchmarks/review-dependencies/README.md) | Selection for manifest changes. [Recall on known defects](../benchmarks/review-recall/README.md) is measured only for [interface layers](../benchmarks/review-recall/interface-layers.md). |
| Can a click be traced to a function? | [Step 7 drivers](architecture/steps/07-run-and-observe.md#active-surfaces) · [Tested controls](architecture/services/ui-agent/lettori.md) | The [guided Kiri experiment](../benchmarks/ui-vision/step7.md#results) linked presses to Python calls on web and Tk using a simulated model. |

**Guided UI exploration.** Ordinary analyses use scripts. Follow the [proposed design](plans/esplorazione-ui-guidata-dall-ai.md#in-breve)
from [what Daodan can reuse](plans/esplorazione-ui-guidata-dall-ai/intake.md) through
[state-graph memory](plans/esplorazione-ui-guidata-dall-ai/memoria-e-stati.md) to
[one decision on a partly accessible screen](plans/esplorazione-ui-guidata-dall-ai/turno-guidato.md).
For the implemented benchmark, follow [one session](architecture/services/ui-agent/sessione.md)
through the [private MCP tools](architecture/services/ui-agent/contratto-mcp.md) and
[web and desktop adapters](architecture/services/ui-agent/adattatore.md). Compare the
[live results](../benchmarks/ui-vision/agent.md#live-results) with the
[separate Midscene experiments](research/prompt-ui-tools.md#misure-di-daodan).
The [integration plan](plans/esplorazione-ui-guidata-dall-ai.md#dal-benchmark-al-passo-7) covers the work
needed to bring guided exploration into ordinary analyses.

## Roadmap

**For LLM investigations.** [Investigating uncertain paths](specs/proposed/uncertain-paths.md)
uses the shop to show how an LLM could explore both candidate handlers when a trace stops. The extractor is
`flows.investigate`, and `codebase_map_trace` returns it with `uncertain=true`.

The [product brief](product-brief.md) lists what Daodan promises, to whom and on what evidence.
The [roadmap](roadmap.md) includes the [dependency coverage plan](plans/copertura-dipendenze.md).
Proposals cover [review by property](specs/proposed/review-by-property.md),
[access and credentials](specs/proposed/access-and-credentials.md) and
[ZAP passive scanning](specs/proposed/zap-passive-scan.md). Daodan can display saved ZAP evidence.
Live capture is confined to isolated tests. See the [implementation plan](plans/zap-passive-scan.md).

[↑ Back to the reading guide](#reading-guide)
