# Daodan

<p align="center">
  <img src="docs/assets/branding/daodan-logo-xenotron-glow.png" alt="Daodan logo" width="560">
</p>

<p align="center">
  <strong>Code Intelligence Platform</strong><br>
  Explore code and review changes with your coding agent.
</p>

Daodan builds a local map of your code so you and your coding agent can follow a change across files and services.
You can refresh the map after each edit.

**Where does an order go when a customer submits it?** In the [example shop](docs/overview/what-is-daodan.md),
Daodan connects the web request to the server function that handles it. You can open the source behind each
step. To check whether a particular order was saved, you still need a record of that write.

**[Start here · Guided tour](docs/README.md)** · [Make your first map](docs/overview/getting-started.md) ·
[Look up a tool](docs/README.md#l4--reference)

## What you get

- **[The map](docs/concepts/map-model.md)** shows how files, functions and modules connect. Each link carries
  evidence. A [gap](docs/concepts/gaps.md) explains what Daodan could not establish. Daodan checks
  [rules supplied by a model](docs/concepts/flows-and-links.md#link-rules) against the code. By default,
  it also records calls as tests and apps run in its container. Switch this off before starting for a static map.
  If an app reads a private `.env` file,
  see [Project settings in Kiri](docs/reference/configuration.md#project-settings-in-kiri).
- **[Queries over MCP](docs/reference/mcp-tools.md)** let a coding agent search, read source and check what a
  change could affect.
- **[Review](plugins/senior-review/README.md)** uses the map to check a change. The report cites files and lines,
  separates verified, contested and unverified findings, and lists coverage gaps.
- **[Dependency security](docs/architecture/services/security.md)** checks recorded versions against an offline
  catalog, even when observation is off. Findings and coverage are in `security.json` beside the snapshot.

### Example for a coding agent

Before editing the shop's order handler, an agent can use three tools.

1. Find `create_order` with `codebase_map_search` to get its file and line numbers.
2. Check `codebase_map_edit_impact` for the function's source, its callers and the functions it calls.
3. Read any extra lines with `codebase_map_read`. Daodan checks the source against the saved snapshot.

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
  `daodan security update --watch` maintains the offline catalog. `daodan security serve` distributes signed
  updates without collecting project inventories.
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

Daodan treats the analyzed project as untrusted. On the host it only reads the project's files; project code (builds,
install scripts, tests and the app) runs only in Daodan's disposable container, on a copy of the project
([ADR](docs/adr/2026-12-11-run-project-code-only-in-daodans-container.md)), and where there is no container those
steps end in a gap. The container reaches the network only through Daodan's egress proxy, tests and apps run only
when asked, and models are off until a person configures an engine. The guarantees, the threat model and the accepted
limits: [Safety model](docs/overview/safety-model.md).

## Documentation

The [documentation map](docs/README.md) leads from the example shop to the rules, implementation and file formats.
See the [glossary](docs/concepts/glossary.md) for terms and [AGENTS.md](AGENTS.md) for the repository's working
rules in Italian.

[Start the tour with the missing order →](docs/overview/what-is-daodan.md)

## License

[MIT](LICENSE)
