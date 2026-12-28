# Daodan and eight alternatives for understanding and reviewing code

This note founds no algorithm of Daodan: it is a comparison of documented features, used to position Codebase Map and
senior-review. One decision cites it: the explorer of the map takes its exploration ideas from Floorplan and none of
its code ([Build the map and its views on the service, draw them with Sigrid's GraphCanvas and ELK, and serve them on one local transport](../adr/2026-12-12-build-the-map-on-the-service-draw-it-with-graphcanvas-and-elk-and-serve-it-on-one-transport.md)). It
would inform any choice about cross-repository contracts, hybrid search as a default, or decision memory, none of
which is in the product.

Among the eight tools, **Gortex is Daodan's most direct competitor** for those who want to go from the map of the
code to the review of a change. Gortex follows the impact across services and helps to manage pull requests (PRs).
Daodan documents how a finding is reached, which evidence supports it and which parts remain to be verified. For
those who mainly want to find code, remember decisions or explain an app to a colleague, the comparison changes.

## Comparison at a glance

| Project | When to choose it | What you get |
| --- | --- | --- |
| [Daodan](#daodan) | To verify a possible defect in a project | A map with references to the lines, optional execution traces and a review report with the state of the findings |
| [Sourcegraph](#sourcegraph) | To find and update the uses of a library across the whole organization | Search across repositories and branches, navigation between symbols and coordinated PRs |
| [Trail-code](#trail-code) | To keep an agent from losing the decisions the team took | A call map and versioned notes the agent can recall and compare with the diff |
| [SocratiCode](#socraticode) | To search for a behaviour without knowing the name of the function | Search by meaning and by exact words, extended to linked projects, schemas and specifications |
| [Graphify](#graphify) | To reconstruct the link between a design choice, the documents and the code | A queryable graph that brings together sources, documents and media |
| [Floorplan](#floorplan) | To explain what happens behind a screen or to discuss an app to build | A navigable visual map, guided paths and a preliminary design from a specification |
| [FlexUML](#flexuml) | To design a service interaction with an agent before writing code | UML and C4 diagrams you can edit visually and version in Git as Markdown |
| [Gortex](#gortex) | To assess the effects of a change on the services that depend on an API | Contracts between repositories, a preview of the change and a review with comments on the lines |
| [Sourcebot](#sourcebot) | To give people and agents a single point of access to the company's repositories | Self-hosted search, navigation and shareable answers with citations |

## Daodan

Daodan combines two tools. **Codebase Map** reconstructs modules, entry points and calls and lets the agent go back
to the file and the line. **senior-review** uses the map to assign a change to specialized reviewers. An independent
verifier examines the findings admitted by the rigor level and the budget. The report distinguishes findings that are
verified, contested, still to verify, and the areas left uncovered.
[Codebase Map](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/plugins/codebase-map/README.md) · [Review method](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/plugins/senior-review/README.md)

| Strength | Practical limit |
| --- | --- |
| The descriptions are tied to a version of the sources. The agent can recognize an outdated description and go back to the code. | The review requires a complete mapping beforehand. This step weighs even when the diff to examine is small. |
| On request, Daodan runs tests or starts the app and records the calls and interactions observed. It is useful when the behaviour depends on the framework. | Coverage depends on the paths exercised. The Kiri engine runs the code on Windows with WSL 2 and on Linux with root privileges. On macOS and on Linux without root, Daodan reports a gap for the phases that require execution. |

[Daodan repository](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/README.md) · [Dynamic observation](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/docs/architecture/steps/07-run-and-observe.md)

## Sourcegraph

An enterprise platform to search, navigate and change code across several repositories and Git services. **Deep
Search** answers questions about the code and cites its sources. **Batch Changes** prepares coordinated changes,
shows their preview and follows the PRs until the merge. The reference here is the platform of the Sourcegraph
organization named in the original link.
[GitHub organization](https://github.com/sourcegraph) · [Product documentation](https://github.com/sourcegraph/docs/blob/d363491eea32e42f4019fa3af43df1a018968ae5/docs/index.mdx)

- **Pros against Daodan.** To replace a deprecated API in dozens of services, the team can find the uses, open the
  PRs and follow their progress from one place.
  [Batch Changes](https://github.com/sourcegraph/docs/blob/d363491eea32e42f4019fa3af43df1a018968ae5/docs/batch-changes/index.mdx)
- **Cons.** Batch Changes requires the Enterprise plan. Precise navigation with SCIP also requires generating and
  uploading indexes for the repositories concerned.
  [Requirements of Batch Changes](https://github.com/sourcegraph/docs/blob/d363491eea32e42f4019fa3af43df1a018968ae5/docs/batch-changes/index.mdx) · [Precise navigation](https://github.com/sourcegraph/docs/blob/d363491eea32e42f4019fa3af43df1a018968ae5/docs/code-navigation/precise-code-navigation.mdx)
- **Where Daodan prevails.** When the result asked for is a judgement on a single defect, Daodan keeps the premise,
  the evidence in the code, the outcome of the counter-check and the remaining gaps.
  [senior-review](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/plugins/senior-review/README.md)

## Trail-code

A local tool that gives continuity to the work of agents. It updates the map of functions and calls during local
changes too. The team can save in Git the technical decisions, the alternatives already discarded and the reasons for
the choice.
[Trail-code repository](https://github.com/trailhq/trail-code/blob/d8a59c17cf58abdbbaa2ba310c103b2fb38ca802/README.md)

- **Pros against Daodan.** If the team has already decided to limit the retries of a call, a later session can
  recover the reason. Before the PR, `trail check` reports whether the diff contradicts the decision and says who
  took it.
  [Decision memory](https://github.com/trailhq/trail-code/blob/d8a59c17cf58abdbbaa2ba310c103b2fb38ca802/README.md#part-2-learnings)
- **Cons.** The check depends on the decisions recorded and relevant to the changed code. During the work the agent
  saves a new note on request. Shared notes follow the commits of the repository.
  [Saving notes](https://github.com/trailhq/trail-code/blob/d8a59c17cf58abdbbaa2ba310c103b2fb38ca802/README.md#your-agent-does-the-saving)
- **Where Daodan prevails.** To discover a defect the team had not foreseen, it can select reviewers by class of
  risk and have the finding challenged by an independent agent.
  [senior-review](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/plugins/senior-review/README.md)

## SocratiCode

A search engine for agents that combines BM25 lexical matches and semantic similarity in Qdrant. It indexes the code
by function or class where the language allows it. It also exposes dependencies, callers, cycles and the impact of a
change.
[Features of SocratiCode](https://github.com/giancarloerra/socraticode/blob/09797716c86346ea2592900d508e170078823046/README.md#features)

- **Pros against Daodan.** Hybrid search is available in the standard configuration. A question can cross several
  linked projects. SQL schemas, API specifications and infrastructure manifests can have an index of their own to
  query. Daodan documents local embeddings as an option to turn on.
  [Linked projects and artifacts](https://github.com/giancarloerra/socraticode/blob/09797716c86346ea2592900d508e170078823046/README.md) · [Search in Daodan](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/plugins/codebase-map/README.md)
- **Cons.** The standard local configuration uses Docker, Qdrant and Ollama. The static call graph has declared
  limits on reflection, dynamic dispatch and dependency injection. The count of callers can therefore be incomplete.
  [Installation and limits of the graph](https://github.com/giancarloerra/socraticode/blob/09797716c86346ea2592900d508e170078823046/README.md)
- **Where Daodan prevails.** If a framework chooses at runtime which method to invoke, a test that crosses that path
  can add to the map the call actually observed.
  [Dynamic observation](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/docs/architecture/steps/07-run-and-observe.md)

## Graphify

A CLI and an MCP server that build a knowledge graph. They let you query a concept, identify subsystems and follow
the path between two elements. The architectural decisions cited in the code can become nodes linked to the
implementation.
[Features of Graphify](https://github.com/Graphify-Labs/graphify/blob/10e7522ede1b4ddd1421bdc6c710988dfe9bc35a/README.md#what-it-does)

- **Pros against Daodan.** It brings code, documents, PDFs, images and audio or video transcripts into one graph. It
  suits reconstructing the reason for a choice when the information is spread between the repository and the project
  material.
  [Formats and extraction](https://github.com/Graphify-Labs/graphify/blob/10e7522ede1b4ddd1421bdc6c710988dfe9bc35a/README.md)
- **Cons.** The code can be indexed entirely locally. To extract meaning from documents and media a model has to be
  configured, or the assistant's is used. The multi-repository graph updated continuously and the review over the
  whole development cycle belong to the hosted offer.
  [Data processing and hosted service](https://github.com/Graphify-Labs/graphify/blob/10e7522ede1b4ddd1421bdc6c710988dfe9bc35a/README.md)
- **Where Daodan prevails.** When a link has to support a review finding, Daodan can set the observation of the
  execution beside it and document the result of the independent verification.
  [Daodan repository](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/README.md)

## Floorplan

It generates an interactive map of the app with Claude Code or Codex. From a screen one can follow the web requests
to endpoints, data and external services, even when frontend and backend live in separate repositories.
[Features of Floorplan](https://github.com/haydenschmitty/floorplan/blob/94f81b463b7617e06d873ac71323ce71644c8399/README.md#features)

- **Pros against Daodan.** The view uses descriptions that those who do not read code understand too. The map can be
  shared as a single HTML file, or one can start from the requirements to draw screens, components and endpoints
  before writing them.
  [Blueprint and export](https://github.com/haydenschmitty/floorplan/blob/94f81b463b7617e06d873ac71323ce71644c8399/README.md#features)
- **Cons.** The scripts derive imports and routes, while the agent interprets the purpose of the components. The
  precision of the links depends on the frameworks recognized. The health check covers specific configurations and
  common problems.
  [How the map is built](https://github.com/haydenschmitty/floorplan/blob/94f81b463b7617e06d873ac71323ce71644c8399/docs/how-it-works.md)
- **Where Daodan prevails.** To establish which handler a control of the interface triggers, Daodan can start the app
  in the container and record the interaction on the supported paths.
  [Observation of interactions](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/docs/architecture/steps/07-run-and-observe.md)

## FlexUML

[FlexUML](https://github.com/DanielRossi1/FlexUML/blob/b209656c19f0fda5d8a28ce1b69d3890de3df2ae/README.md)
is a desktop diagram editor. It keeps the canvas and the Markdown file in sync. An agent can read, edit and
lay out the open diagram through the [local MCP server](https://github.com/DanielRossi1/FlexUML/blob/b209656c19f0fda5d8a28ce1b69d3890de3df2ae/docs/mcp.md).

- **Pros against Daodan.** A team can agree on how checkout should handle a declined payment before implementing
  it. FlexUML's [checkout example](https://github.com/DanielRossi1/FlexUML/blob/b209656c19f0fda5d8a28ce1b69d3890de3df2ae/examples/sample-sequence.md)
  shows both outcomes and a retry loop in one sequence diagram.
- **Cons.** The [CLI](https://github.com/DanielRossi1/FlexUML/blob/b209656c19f0fda5d8a28ce1b69d3890de3df2ae/README.md#cli)
  checks the diagram's rules and layout. A valid diagram can still show a retry that the application never makes.
- **Where Daodan prevails.** When a test exercises the failure path, Daodan can
  [record the calls](../architecture/steps/07-run-and-observe.md) that reached the payment handler.
  A successful checkout alone leaves the failure path unverified.

## Gortex

An engine for IDEs and agents, distributed as a binary with a CLI, a web interface and an MCP server. The persistent
graph links symbols and contracts between services. It includes impact analysis, a preview of the effects of an
edit, ordering of the PRs by risk and a review with comments on the lines.
[Gortex repository](https://github.com/zzet/gortex/blob/47bb90480c4541191a6b58d4b6b583fe3322b3d0/README.md) · [Review commands](https://github.com/zzet/gortex/blob/47bb90480c4541191a6b58d4b6b583fe3322b3d0/docs/cli.md)

- **Pros against Daodan.** It links who offers an API to who uses it across repositories too, for example for HTTP,
  gRPC, GraphQL and messaging. Before changing a contract one can identify the consumers concerned and simulate the
  change.
  [Contracts between services](https://github.com/zzet/gortex/blob/47bb90480c4541191a6b58d4b6b583fe3322b3d0/README.md#cross-repo-api-contracts)
- **Cons.** To link the contracts the repositories have to be gathered in the same workspace. A configuration that
  separates producer and consumer can make a contract appear without a counterpart.
  [Workspace boundaries](https://github.com/zzet/gortex/blob/47bb90480c4541191a6b58d4b6b583fe3322b3d0/docs/multi-repo.md)
- **Where Daodan prevails.** Both do review. Gortex offers a verdict on the diff and tools for the queue of PRs.
  Daodan lets one reconstruct how a specialist motivated a finding, how the counter-reviewer tested it and what
  remains uncovered.
  [Gortex review](https://github.com/zzet/gortex/blob/47bb90480c4541191a6b58d4b6b583fe3322b3d0/docs/cli.md) · [Daodan's method](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/plugins/senior-review/README.md)

## Sourcebot

A self-hosted platform to search company code from a web interface or from an agent. It indexes repositories and
branches of several Git services, exposes search and navigation over MCP and lets one share the answers of **Ask
Sourcebot** with diagrams and citations of the files.
[Sourcebot repository](https://github.com/sourcebot-dev/sourcebot/blob/44d84fe66672c25a45c48fb8bc5f29fd6ed26808/README.md)

- **Pros against Daodan.** A team can search the uses of an API on GitHub, GitLab, Bitbucket and Azure DevOps
  without cloning each service. The synchronization of permissions lets it respect the access assigned on the source
  systems.
  [Search and permissions](https://github.com/sourcebot-dev/sourcebot/blob/44d84fe66672c25a45c48fb8bc5f29fd6ed26808/README.md#code-context-for-agents)
- **Cons.** The team has to run the instance, configure the connections and index the repositories. The
  conversational feature also requires a model provider configured by the operator.
  [Installation](https://github.com/sourcebot-dev/sourcebot/blob/44d84fe66672c25a45c48fb8bc5f29fd6ed26808/README.md#get-started) · [Ask Sourcebot](https://github.com/sourcebot-dev/sourcebot/blob/44d84fe66672c25a45c48fb8bc5f29fd6ed26808/README.md#ask-sourcebot)
- **Where Daodan prevails.** After finding the code, Daodan can verify a hypothesis about the behaviour with selected
  tests and produce a report that separates the demonstrated defects from the doubts still open.
  [Daodan's map and review](https://github.com/acaprino/daodan/blob/2fd9b7aa78902698d0857ba23364afea77db7127/README.md)

## Basis of the comparison

The comparison concerns the features documented in the linked revisions. Pros and cons describe practical
consequences for the scenarios named. Performance, precision and costs are not measured on a common project.
