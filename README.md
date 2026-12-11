# Daodan

<p align="center">
  <img src="docs/assets/branding/daodan-logo-xenotron-glow.png" alt="Daodan logo" width="560">
</p>

<p align="center">
  <strong>Code Intelligence Platform</strong><br>
  A verifiable map of the code and a composed, evidence-bound review, for LLM coding agents.
</p>

Daodan builds a verifiable map of a codebase for the people and the LLM coding agents who work on it. An agent that
meets a repository learns it by searching and reading files, and keeps no record of how the parts connect or of what
it has not seen. Daodan analyzes the repository with established tools, such as tree-sitter parsers, the project's own
build tools and the compilers' indexers. It records the files, symbols, modules, entry points and calls, how they
connect, and what it could not establish. Each fact carries the file, and where known the line, that it comes from.
The map is local and can be refreshed after each edit. The source stays the authority: the map points to it. Terms
are defined in the [glossary](docs/concepts/glossary.md).

## What you get

- **The map.** Files, symbols, modules, entry points (routes, UI controls, scheduled work) and calls, the links between
  modules and from HTTP calls to routes, and a *gap* with its cause for each thing that could not be established. A
  model writes no edge directly: every edge comes from analysis, a declaration or an observed run, and says which
  ([ADR](docs/adr/2026-12-11-add-edges-only-from-analysis-or-observation-never-from-a-model.md); the two cases where
  model output decides an edge are in the [safety model](docs/overview/safety-model.md)). On request, Daodan
  also runs the project's tests and apps in its container and records the calls they make.
- **Queries over MCP.** A coding agent asks the map instead of reading the tree, through up to 28 `codebase_map_*`
  tools: search, outline, hash-verified reads, modules, flows, edit impact and more.
- **Review.** The `senior-review` plugin reviews files, a diff, a pull request, a plan or a document on a finished map
  of the project. Each finding cites a file and line, and each eligible finding faces one fresh adversarial verifier
  within a cost guard. The report separates verified, contested and unverified findings, and lists coverage gaps.

For example, asked to change how orders are created in a FastAPI service, an agent calls `codebase_map_search` for
`create_order` and gets the function's path and line span. `codebase_map_edit_impact` then returns, in one bounded
packet, its verified source and its callers and callees with the exact sites that reference them.
`codebase_map_read` returns only the blocks the agent asks for, checked against the snapshot's hashes.

[How Daodan works](docs/overview/how-daodan-works.md) follows one analysis of an example project from its folder to the
finished map.

## Surfaces

- **Desktop window (Windows).** `Daodan.exe`, from the release zip, shows the App in a window of its own. It carries
  its own Python runtime and the Mukade and Vago command-line tools, through which Daodan reaches models.
- **The App (`daodan app`).** A local page on `127.0.0.1`: give it a public GitHub repository and branch, and it
  clones, analyzes and shows the graph, the code and the flows. Network approvals are answered here, and a model
  engine can be configured here; the interface is in Italian.
- **MCP server and plugins.** `daodan mcp --project DIR` serves the map of a local folder to a coding agent over stdio.
  The Claude Code plugins `codebase-map` (the skill `/codebase-map:map`, the server, a refresh hook after edits) and
  `senior-review` use it; [Codebase Map](plugins/codebase-map/README.md) stands alone, and
  [senior-review](plugins/senior-review/README.md) needs it.
- **CLI.** `daodan snapshot write PROJECT --out OUT/manifest.sqlite` analyzes a local folder without a server.
  `daodan formats`, `daodan secrets` and `daodan ui` each run one standalone module, and `daodan delegate` one
  delegated task.

What each surface does, and who answers its approvals: [Surfaces](docs/overview/surfaces.md).

## Install

Daodan needs Python 3.12 or later and [uv](https://docs.astral.sh/uv/); the Windows zip needs neither. It downloads its
own pinned tools when first needed (Node, the stack analyser, the Kiri container engine), each checked against a
SHA-256 digest.

| Platform | Install | Container, where project code runs |
|---|---|---|
| Windows | Unzip `Daodan-<version>-windows-x64.zip` from [Releases](https://github.com/acaprino/daodan/releases) and run `Daodan.exe`; or `uv tool install git+https://github.com/acaprino/daodan` | WSL 2, enabled once as administrator: `wsl --install --no-distribution`, then restart Windows |
| Linux | `uv tool install git+https://github.com/acaprino/daodan` | Only when Daodan runs as root, with [these conditions](docs/architecture/services/container-and-egress.md#platforms-without-a-container) |
| macOS | `uv tool install git+https://github.com/acaprino/daodan` | None: the steps that run project code end in gaps |

`daodan app` prints the App's address, with its access token; open it in a browser. For Claude Code, add the plugins;
they start the `daodan` command that `uv tool install` puts on the `PATH`:

```text
claude plugin marketplace add acaprino/daodan
claude plugin install codebase-map@daodan
claude plugin install senior-review@daodan
```

From a clone, pass its folder to `uv tool install` and to `claude plugin marketplace add`. Each surface step by step,
and a first map: [Getting started](docs/overview/getting-started.md).

## Safety

Daodan treats the analyzed project as untrusted. On the host it only reads the project's files.
Project code runs only in Daodan's container
([ADR](docs/adr/2026-12-11-run-project-code-only-in-daodans-container.md)): builds, install scripts, tests and the app.
The container is a disposable Linux container on Daodan's own pinned Kiri, never the user's Docker, Podman or Kiri,
and it gets a copy of the project and no host folder. Where there is no container, those steps end in a gap and never
run on the host. Every phase that runs project code reaches the network only through Daodan's egress proxy. Package
registries and toolchain download hosts are open. Any other host needs a person's answer, given in the App; under MCP
and the CLI an unanswered host is refused. Tests and apps run only when asked. Models are off until a person
configures an engine. Secretlint masks secrets in the prompts the analysis and the App send to a model and in every
MCP tool result. The threat model and the accepted limits: [Safety model](docs/overview/safety-model.md).

## Documentation

The [documentation map](docs/README.md) lists every page by depth. Three reading paths:

- **Use Daodan.** [What is Daodan](docs/overview/what-is-daodan.md), [Getting started](docs/overview/getting-started.md),
  [Surfaces](docs/overview/surfaces.md), [How Daodan works](docs/overview/how-daodan-works.md),
  [Safety model](docs/overview/safety-model.md).
- **Work on the analysis.** The [glossary](docs/concepts/glossary.md), then the
  [architecture index](docs/architecture/README.md) (one page per step and per shared service), then the
  specifications and references the map lists. The working rules of this repository are in [AGENTS.md](AGENTS.md)
  (in Italian).
- **Review a decision.** The [decision records](docs/adr/README.md), each with the evidence it rests on.

## License

[MIT](LICENSE)
