<h1 align="center">
  <img src="docs/assets/branding/daodan-logo-xenotron-glow.png" alt="Daodan" width="340">
</h1>

<p align="center">
  <strong>Trace a click to code. See what to retest.</strong>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/robot-shop-dark.png">
    <img src="docs/images/robot-shop-light.png" alt="Daodan highlights the Add to cart flow in Robot Shop, from the cart service in server.js to the catalogue and its data source." width="800">
  </picture>
</p>

Daodan maps your code locally and connects it to calls recorded during tests and UI interactions.
Follow a feature across services, see what still needs testing and help your AI agent **save tokens**
by reusing the map.

## What you get

| Feature | What you can do |
| --- | --- |
| **Code map** | Explore files, functions, modules and dependencies in [one graph](docs/concepts/map-model.md). |
| **User flows** | Follow a [button click](docs/concepts/flows-and-links.md) to an API route, its handler and the data it touches. |
| **AI token savings** | Set a [context budget](docs/reference/mcp-tools.md#before-and-after-an-edit) and fetch the symbols, callers and lines relevant to the task through MCP. |
| **Documentation** | Read [project reports](docs/reference/plugins/codebase-map.md#phases) and save notes on cards that flag stale content. |
| **Project history** | Reopen a `.daodan` file to see [what changed and why](docs/overview/surfaces.md#read-a-projects-history). |
| **Change impact** | [Compare snapshots](docs/reference/mcp-tools.md#before-and-after-an-edit) to find callers to update and paths to retest. |
| **Static analysis** | Trace calls and match HTTP requests to routes [before launching the app](docs/overview/how-daodan-works.md). |
| **Command discovery** | Find build, test and start commands with the project's own tools. [Optional AI](docs/overview/what-is-daodan.md#what-daodan-does) can use those findings and the docs to suggest more. |
| **Runtime analysis** | Run tests and apps in a [Kiri container](#install) and see which functions ran. |
| **UI exploration** | Trace controls to code in [web, Electron, Tauri and supported Linux desktop apps](docs/technology-support.md#interfaces-and-devices). |
| **Mobile web testing** | Run Playwright tests with [phone and tablet emulation](docs/architecture/steps/07-run-and-observe.md#mobile-web-testing). Native Android and iOS apps still need separate tests. |
| **Evidence and gaps** | Distinguish source matches from observed steps and [see what to verify next](docs/concepts/gaps.md#what-can-i-conclude). |
| **Secret masking** | Keep recognized keys, passwords and [private `.env` values](#safety) out of MCP source reads. |
| **Dependency security** | Check npm, PyPI and crates.io versions against [local advisories](docs/architecture/services/security.md). Rescan saved inventories offline. |
| **Code review** | Investigate performance issues, race conditions and security flaws [by file and line](plugins/senior-review/README.md). |
| **Pre-release checks** | Turn gaps in critical flows into tests [before shipping a vibe-coded app](#before-you-ship-a-vibe-coded-app). |

A change can break a caller your tests never reach. [How Daodan compares with other tools →](docs/comparison.md)

<p align="center">
  <a href="#quick-start"><strong>Quick start</strong></a> ·
  <a href="docs/technology-support.md">Supported technologies</a> ·
  <a href="#before-you-ship-a-vibe-coded-app">Before you ship</a> ·
  <a href="#example-for-a-coding-agent">Try an agent prompt</a> ·
  <a href="docs/README.md">Docs index</a> ·
  <a href="https://github.com/acaprino/daodan/releases">Releases</a>
</p>

## “Added to cart” looks good. Did the total change?

Suppose your coding agent changes one line in [Robot Shop's cart service][cart].

```diff
- res.json(cart);
+ res.json({ cart });
```

Follow [Add to cart][button] through the [Robot Shop map](examples/robot-shop/robot-shop.daodan).
The [storefront][response] stores the response in `currentUser.cart` and shows a success message.
The [menu][watcher] still watches `currentUser.cart.total`. Your edit moved the value to `currentUser.cart.cart.total`.

**What to retest** · Start with an empty cart and add [Stan, a €67 robot][stan], twice.
The [menu total][total] should read **€67.00** after the first click and **€134.00** after the second.
A test that checks only the success message would miss the bug.

## Quick start

You'll need Git on your `PATH`, Python 3.12+ and [uv](https://docs.astral.sh/uv/).
On Windows you can also [use the desktop app](#install).

```sh
uv tool install git+https://github.com/acaprino/daodan
daodan app
```

Open the local URL printed in your terminal. Keep it private because it contains an access token.

1. Download [`robot-shop.daodan`](examples/robot-shop/robot-shop.daodan) with **Download raw file**.
2. In Daodan, choose **Apri un file .daodan** and open the file. The interface is in Italian.
3. Under **Panoramica → Flussi**, select **Product addition to the cart**. Click **Prova** on steps 6 and 7.
   You'll see [`cart/server.js:197`][cart] where the service saves the cart and [`controller.js:208`][response]
   where the storefront reads the response.

You can explore all seven steps without a model or a running shop. This [reference map](docs/reference/reference-corpus.md)
comes from reading the source. To verify the totals, run the test against the shop.

> [!IMPORTANT]
> A new analysis can run selected tests and apps in [Kiri](#install) by default. To skip both, turn off
> **Esegui i test e le app del progetto** before analysis. See the [CLI and MCP settings](docs/overview/safety-model.md#what-runs-by-default)
> for the same choice. Build tools may still run in Kiri.

## Before you ship a vibe-coded app

You can review a whole user flow before your first release, even without a previous version to compare.
Start with checkout. **If the order goes through but the confirmation never arrives, can a retry create a second order?**

1. **Trace the flow.** In [Robot Shop](examples/robot-shop/robot-shop.daodan), open **Order payment**.
   Follow **Pay Now** to the order queue and the customer's order history.
2. **Review your own app.** After [Codebase Map](plugins/codebase-map/README.md) maps the full project,
   ask [Senior Review](plugins/senior-review/README.md) what prevents duplicate orders. Look for file and
   line references and any assumptions about external services.
3. **Test the outcome.** In a test environment, simulate a lost response and retry. Check that the customer
   sees one order and the fulfillment system processes it once.

Turn any [gaps](docs/concepts/gaps.md) on critical paths into tests to run before release.

## Example for a coding agent

Try this prompt with [Codebase Map](plugins/codebase-map/README.md) in a [Robot Shop checkout][shop].

> I want to wrap the cart response in an object. Find the first place the UI reads the total.
> Show me the relevant lines, suggest one regression test and tell me what you couldn't verify.

The agent can locate the handler with `codebase_map_search`, inspect callers with `codebase_map_edit_impact`
and request specific lines with `codebase_map_read`. Daodan checks those lines against the snapshot.

<details>
<summary><strong>Connect Claude Code</strong></summary>

Install the Python package above and make sure `daodan` is on your `PATH`. The last line adds the optional review plugin.

```sh
claude plugin marketplace add acaprino/daodan
claude plugin install codebase-map@daodan
claude plugin install senior-review@daodan
```

Open Claude Code in your project and run `/codebase-map:map analyze this project`.
Codebase Map refreshes the map after edits. Once the full map is ready, try
`/senior-review:review-method main...HEAD` on a branch based on `main`. The report separates verified,
contested and unverified findings and lists gaps in coverage.

</details>

## Surfaces

| Work with | Start here |
| --- | --- |
| A GitHub repository or saved map | `daodan app` in a browser or `Daodan.exe` on Windows |
| An MCP client | Configure it to launch `daodan mcp --project .` over stdio from your project root |
| A local folder | Run `daodan snapshot write . --out ../daodan-map/manifest.sqlite --run-commands none` from your project root to skip tests and app launches |
| Dependency advisories | Run `daodan security update` before analysis. Check findings and coverage in `security.json` beside the snapshot. |

[Compare interfaces and approvals](docs/overview/surfaces.md) · [CLI reference](docs/reference/cli.md)

## Install

The [quick start](#quick-start) works on Windows, Linux and macOS. First use needs internet access to download
pinned tools. Daodan verifies their SHA-256 digests.

**Windows x64** · For the desktop app, unzip `Daodan-<version>-windows-x64.zip` from
[Releases](https://github.com/acaprino/daodan/releases) and launch `Daodan.exe`. Python is bundled. Keep Git on your `PATH`.

| Platform | Running project code in Kiri, Daodan's disposable container |
| --- | --- |
| Windows x64 | Enable WSL 2 as administrator with `wsl --install --no-distribution`, then restart Windows. Kiri runs Linux workloads. [Native Windows GUI automation](docs/technology-support.md#interfaces-and-devices) is pending. |
| Linux | Requires Daodan to run as root on a [compatible system](docs/architecture/services/container-and-egress.md#platforms-without-a-container). |
| macOS or unprivileged Linux | File analysis and saved maps work. Steps that require Kiri report gaps. |

## Safety

Daodan reads project files on the host. It [runs project code only on a copy inside Kiri](docs/adr/2026-12-11-run-project-code-only-in-daodans-container.md).
The [network proxy](docs/architecture/services/container-and-egress.md) controls outbound connections.
Daodan's own model engines are off until configured.

Daodan masks recognized secrets in MCP responses and withholds private `.env` values from source reads.
Some credentials can escape detection.
Read the [masking limits](docs/architecture/services/secrets-and-masking.md#known-secret-holes) and
[project settings](docs/reference/configuration.md#project-settings-in-kiri) before using private configuration.

## Documentation

[Guided tour](docs/overview/what-is-daodan.md) · [How it works](docs/overview/how-daodan-works.md) ·
[Safety model](docs/overview/safety-model.md) · [Glossary](docs/concepts/glossary.md) · [Find a topic](docs/README.md#find-a-topic) · [Search the docs](docs/README.md#search-the-docs)

[Roadmap](docs/roadmap.md) · [Changelog](CHANGELOG.md) · [Development](docs/development.md) · [Repository rules](AGENTS.md)

## License

[MIT](LICENSE) · Alfio Caprino

[shop]: https://github.com/instana/robot-shop/tree/55292e2199f2fb00a165b1f7d3045fe7f8922038
[stan]: https://github.com/instana/robot-shop/blob/55292e2199f2fb00a165b1f7d3045fe7f8922038/mongo/catalogue.js#L15
[button]: https://github.com/instana/robot-shop/blob/55292e2199f2fb00a165b1f7d3045fe7f8922038/web/static/product.html#L35
[cart]: https://github.com/instana/robot-shop/blob/55292e2199f2fb00a165b1f7d3045fe7f8922038/cart/server.js#L197-L199
[response]: https://github.com/instana/robot-shop/blob/55292e2199f2fb00a165b1f7d3045fe7f8922038/web/static/js/controller.js#L200-L209
[watcher]: https://github.com/instana/robot-shop/blob/55292e2199f2fb00a165b1f7d3045fe7f8922038/web/static/js/controller.js#L161-L166
[total]: https://github.com/instana/robot-shop/blob/55292e2199f2fb00a165b1f7d3045fe7f8922038/web/static/index.html#L33-L39
