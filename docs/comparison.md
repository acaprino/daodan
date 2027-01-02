# Daodan and other tools for understanding code

[← Docs index](README.md#find-a-topic) · [Pick a tool](#which-tool-fits-the-change) · [AI context](#repomix-and-daodan-for-ai-context) · [Review and security](#review-a-change-and-protect-data) · [UI and devices](#check-what-the-user-experiences) · [Try it](#try-it-on-your-project)

**A shopper sees “Added to cart” but the total stays wrong.** In the [Robot Shop example](../examples/robot-shop/robot-shop.daodan),
imagine changing one response from `res.json(cart)` to `res.json({ cart })`.
The [storefront](https://github.com/instana/robot-shop/blob/55292e2199f2fb00a165b1f7d3045fe7f8922038/web/static/js/controller.js#L200-L209)
still shows the success message. The [menu](https://github.com/instana/robot-shop/blob/55292e2199f2fb00a165b1f7d3045fe7f8922038/web/static/js/controller.js#L161-L166)
still reads the old field.

Daodan helps you find the reader of the stale field and inspect calls recorded in a run.
To verify the fix, [check the total after each click](#try-it-on-your-project).

This comparison covers documented capabilities. The GitHub links identify the revisions reviewed.
For CodeRabbit we used the vendor's documentation, including its cloud services.
We did not benchmark the tools against one another.

## Which tool fits the change?

| Start with | What you need to know about the cart | How the tool helps | Core technologies |
| --- | --- | --- | --- |
| **[Daodan][daodan]** | Did a test reach the code that updates the menu? | Follow the flow, inspect recorded calls and identify missing evidence. | Python, Tree-sitter, SCIP, SQLite, Kiri |
| **[Repomix][repomix]** | How much of the cart and storefront code can I fit in one prompt? | Pack selected files, count tokens and optionally compress code to its structure. | TypeScript, Node.js, Tree-sitter, Secretlint |
| **[CodeRabbit][coderabbit]** | Should this pull request merge with the new cart response? | Review the diff, discuss inline findings and optionally run [Verify][cr-verify] scenarios against the app. | [AI agents, static analyzers and cloud sandboxes][cr-architecture] |
| **[Gortex][gortex]** | Which consumers could this edit break across repositories? | Simulate edits against a code graph and inspect affected symbols, contracts and tests. | Go, Tree-sitter, LSP, SQLite |
| **[SocratiCode][socraticode]** | Where is the response shape described, even under a different name? | Search source, schemas and specs by meaning and exact terms. Follow symbol dependencies. | TypeScript, Qdrant, BM25, optional Ollama |
| **[Sourcebot][sourcebot]** | Which other teams still read the old response? | Search indexed repos and branches, follow references and open cited code with repository permissions. | MCP, Docker, [PostgreSQL and Redis][sourcebot-stack] |
| **[Floorplan][floorplan]** | Which screen changed and how does it talk to the server? | Explore screens and requests in plain language. See recent edits and common security mistakes. | Claude Code or Codex, Node.js, HTML |
| **[Graphify][graphify]** | What connects the implementation to the design notes and demo video? | Query a reusable graph built from code, documents and media. | Python, Tree-sitter, NetworkX |
| **[Archify][archify]** | How do I explain this change to a reviewer? | Share an interactive diagram or PR walkthrough. Inspect dependency cycles and layer violations. | Node.js, HTML, GitHub Actions |
| **[Show My Code][showmycode]** | How do I show someone who doesn't read code what the cart does? | Have your agent describe the main parts and journeys, then render a map, a short video and a one-page PDF. | Agent skill, Node.js, Playwright, GSAP, ffmpeg |
| **[FlexUML][flexuml]** | What should the cart send back to the storefront? | Draw the request and reply in a UML sequence diagram. Edit it on the canvas or in Markdown. | Rust, Tauri, MCP |
| **[JanuScope][januscope]** | What may the agent read or do while investigating? | Filter tools and returned data, inject schema context and record calls at the MCP boundary. | TypeScript, YAML, local MCP proxy |

### CodeRabbit and Daodan on the same change

Review the response change in CodeRabbit. In
[Verify][cr-verify], look for a scenario that adds a €67 item twice and expects €134. If the total stays
at €67, use [Daodan's map](../README.md#quick-start) to find where the menu reads the total.
Repeat the action in your own test run and inspect the calls Daodan recorded.

**Other pairings.** Use Sourcebot to find a consumer in another repository, then map that checkout with Daodan.
Use Floorplan to explain the screen to a product owner, then use Daodan to check the calls behind it.
In [FlexUML](research/context-code-intelligence-tools.md#flexuml), label the reply `{ cart }`. Use Daodan to
find where the menu still reads `currentUser.cart.total` and check which calls the test reached.
JanuScope can apply policy across MCP servers. These are suggested workflows, with no direct integration required.

## Capability guide

A dash (—) means the cited sources left that capability unclear. CodeRabbit Verify and Secure have
separate setup and access requirements.

### Understand and document a project

| Project | Structure | Agent context | Saved knowledge | Human exploration | Documentation output |
| --- | --- | --- | --- | --- | --- |
| **Daodan** | Modules and calls | [Budgeted context](reference/mcp-tools.md#before-and-after-an-edit) from the map | Revisions and cards | Graph and flows | Reports and cards |
| **Repomix** | File tree and optional code outlines | Selected files and [MCP search][repomix-mcp] | Saved source bundle | File tree with token counts | [XML, Markdown, JSON or text][repomix-cli] |
| **CodeRabbit** | Change grouped by area | Repository and review context | [Review feedback and guidelines][cr-architecture] | [Explain][cr-explain] | [PR walkthroughs][cr-walkthrough] |
| **Gortex** | Cross-repo graph | Graph queries | [Session notes][gortex-features] | Web graph | Notes |
| **SocratiCode** | Dependency graph | Hybrid retrieval | Search index | HTML explorer | Mermaid diagrams |
| **Sourcebot** | Symbols and references | Cross-repo search | Index and shared chats | Search and navigation | Cited answers and diagrams |
| **Floorplan** | Screens and services | Map questions | Updated maps | Guided tours | Shareable HTML |
| **Graphify** | Code and media graph | Graph queries | Saved graph | Interactive graph | Markdown reports |
| **Archify** | Architecture diagrams | Agent prompts | Editable diagrams | Interactive walkthroughs | HTML and slides |
| **Show My Code** | [4 to 12 parts and their connections][showmycode-schema] | — | Map description in JSON | Map with guided journeys | HTML, MP4, PDF, PNG and SVG |
| **FlexUML** | UML and C4 diagrams | [Read and edit the open diagram via MCP][flexuml-mcp] | Markdown with model and layout | Drag-and-drop canvas | Mermaid, PlantUML, SVG, PNG and PDF |
| **JanuScope** | — | Schema injection | Audit logs | — | — |

Show My Code meets the same need as Daodan's map: explaining an app to the person who built it. Its agent writes
the parts, connections and journeys, and its [validator][showmycode-validator] checks their format without comparing
them with the code. Daodan takes connections from the source and from recorded calls. It has no video or one-page PDF export.

A saved index helps with the next search. [Daodan's history](overview/surfaces.md#read-a-projects-history) keeps
manual corrections with project revisions. [Gortex][gortex-features] links session notes to the symbols they mention.

### Repomix and Daodan for AI context

**If you know the files**, use [Repomix][repomix-cli] to pack `cart/server.js` and `web/controller.js`.
Inspect the token count per file with `--token-count-tree`. Its experimental [MCP server][repomix-mcp]
also lets an agent search and read parts of the bundle.

**If you need to find the affected code**, start with [Daodan's map](reference/mcp-tools.md#flows-and-the-system-map).
Trace the flow, inspect callers and request [context for the edit](reference/mcp-tools.md#before-and-after-an-edit)
within a budget. In this example, keep the line that reads `currentUser.cart.total`. Repomix's optional
[compression][repomix-compress] can omit that line along with the function body.

Daodan aims to [save tokens across the whole task](product-brief.md#come-misurare-il-risparmio-di-token).
Compare token use only after both answers identify the stale field. Count follow-up reads too.

### Review a change and protect data

| Project | Change impact | Analysis evidence | Review support | Sensitive data | Dependency advisories |
| --- | --- | --- | --- | --- | --- |
| **Daodan** | Snapshot comparison | Source and recorded calls | [Verified, contested and unverified findings][review] | [Secret masking][masking] | [Offline version checks][advisories] |
| **Repomix** | — | Packed source, [Git diffs and history][repomix-cli] | Context for an external reviewer | [Secretlint excludes flagged files by default][repomix] | — |
| **CodeRabbit** | [Security impact of a PR][cr-secure] | Diff and analyzer findings | [Inline comments and fixes][coderabbit] | [Deep Scan secret detection][cr-secure] | [Advisories and reachability][cr-supply] |
| **Gortex** | Edit simulation | Static graph and compiler data | PR and change review | Secret rules and review redaction | — |
| **SocratiCode** | Symbol impact | Source and dependency graph | — | — | — |
| **Sourcebot** | Find references | Indexed source | — | Repository permissions | — |
| **Floorplan** | Recent edits | Source-derived map | Health checks | Exposed key warnings | — |
| **Graphify** | PR impact | Knowledge graph | PR triage | — | — |
| **Archify** | Diagram drift | Structural analysis | Architecture diagnosis | — | — |
| **Show My Code** | — | Agent-written map with file paths | — | [Secret and personal data checks before rendering][showmycode-privacy] | — |
| **FlexUML** | — | Diagram model and layout | [Diagram validation in CI][flexuml-cli] | — | — |
| **JanuScope** | — | MCP call records | — | Policy and redaction | — |

Repomix leaves flagged files out of the bundle. Daodan [masks recognized values in MCP responses](reference/mcp-tools.md#results-masking-and-errors)
and withholds a response if it cannot verify or safely redact it. [Some credentials can escape detection][masking].
Daodan's dependency check separately compares known package versions with advisories and reports missing coverage.

### Check what the user experiences

| Question | Daodan | Where the other tools fit |
| --- | --- | --- |
| **Which screen starts the flow?** | Inspect [controls, handlers and links](concepts/flows-and-links.md). | Floorplan maps screens, requests and external services in plain language. |
| **Which tests matter?** | Inspect [change impact](reference/mcp-tools.md#before-and-after-an-edit) and calls recorded during tests. | Gortex's [pre-commit review][gortex-mcp] lists affected tests. [CodeRabbit Verify][cr-verify] generates scenarios from the diff. |
| **Did the interaction run?** | [Explore supported interfaces][runtime] and inspect recorded calls behind a control. A complete checkout still needs assertions. | [CodeRabbit Verify][cr-verify] runs the app in a cloud sandbox and reports outcomes, blockers, screenshots and browser recordings. |
| **Does it work across devices?** | Run Playwright tests with [emulated mobile browsers](architecture/steps/07-run-and-observe.md#mobile-web-testing). [Native Android and iOS](technology-support.md#interfaces-and-devices) require separate tests. | [Verify][cr-verify] supports web apps and services. Native mobile apps are outside its scope. |
| **What runtime security evidence is available?** | [Passive ZAP analysis][zap] is experimental. Ordinary runs do not launch the scanner. | For selected Deep Scan findings, [CodeRabbit Secure][cr-runtime] offers isolated verification in beta on GitHub Cloud. |

Daodan's [Kiri container](architecture/services/container-and-egress.md#platforms-without-a-container) runs on Windows
through WSL 2 or on compatible Linux systems as root. UI exploration covers web apps, Electron, Tauri and supported
Linux desktop toolkits. A recorded interaction tells you what ran. Usability testing with people is a separate step.

## Try it on your project

1. Pick a change with a known outcome. In Robot Shop, add [Stan](https://github.com/instana/robot-shop/blob/55292e2199f2fb00a165b1f7d3045fe7f8922038/mongo/catalogue.js#L15)
   twice to an empty cart. Check for **€67.00** and then **€134.00**.
2. Ask each code analysis tool which part of the UI reads the response. Record the files and lines it cites.
3. Run the test in your test environment. Keep the result separate from the suggested test and the list of affected files.
4. If cost matters, repeat with the same model, task and commit. Record first indexing, follow-up time, tokens and actual cost.

[Open the saved map](../README.md#quick-start) · [Review a first release](../README.md#before-you-ship-a-vibe-coded-app)

[daodan]: ../README.md#what-you-get
[repomix]: https://github.com/yamadashy/repomix/blob/036d3a703c6288e9c4a4c7380fc3939267c2d486/README.md
[repomix-cli]: https://github.com/yamadashy/repomix/blob/036d3a703c6288e9c4a4c7380fc3939267c2d486/website/client/src/en/guide/command-line-options.md
[repomix-compress]: https://github.com/yamadashy/repomix/blob/036d3a703c6288e9c4a4c7380fc3939267c2d486/website/client/src/en/guide/code-compress.md
[repomix-mcp]: https://github.com/yamadashy/repomix/blob/036d3a703c6288e9c4a4c7380fc3939267c2d486/website/client/src/en/guide/mcp-server.md
[coderabbit]: https://docs.coderabbit.ai/overview/pull-request-review
[cr-architecture]: https://docs.coderabbit.ai/overview/architecture
[cr-explain]: https://docs.coderabbit.ai/explain
[cr-walkthrough]: https://docs.coderabbit.ai/pr-reviews/walkthroughs
[cr-verify]: https://docs.coderabbit.ai/verify
[cr-secure]: https://docs.coderabbit.ai/security
[cr-supply]: https://docs.coderabbit.ai/security/supply-chain-protection
[cr-runtime]: https://docs.coderabbit.ai/security/runtime-verification
[gortex]: https://github.com/zzet/gortex/blob/973efb380bce00b8707131dd485d7c24f3a6fc1c/README.md
[gortex-features]: https://github.com/zzet/gortex/blob/973efb380bce00b8707131dd485d7c24f3a6fc1c/docs/features.md
[gortex-mcp]: https://github.com/zzet/gortex/blob/973efb380bce00b8707131dd485d7c24f3a6fc1c/docs/mcp.md
[socraticode]: https://github.com/giancarloerra/socraticode/blob/5bca5be756459e3c19bfa7d454aa77ef2ee19a7e/README.md
[sourcebot]: https://github.com/sourcebot-dev/sourcebot/blob/15330842f3cb64fefd1b3d77a6dda3f1cee3f881/README.md
[sourcebot-stack]: https://github.com/sourcebot-dev/sourcebot/blob/15330842f3cb64fefd1b3d77a6dda3f1cee3f881/docker-compose.yml
[floorplan]: https://github.com/haydenschmitty/floorplan/blob/94f81b463b7617e06d873ac71323ce71644c8399/README.md
[graphify]: https://github.com/Graphify-Labs/graphify/blob/05849b4d4fca94a4cba8b70501346720246106ed/README.md
[archify]: https://github.com/tt-a1i/archify/blob/93151de4b91c4a46eb1f61d63f39b24f2df5b815/README.md
[showmycode]: https://github.com/felipesalinasr/show-my-code/blob/acfacc795f5fdcbb1cfb50f470ff9ec45ff7c4ea/README.md
[showmycode-schema]: https://github.com/felipesalinasr/show-my-code/blob/acfacc795f5fdcbb1cfb50f470ff9ec45ff7c4ea/skills/show-my-code/references/codemap-schema.md
[showmycode-validator]: https://github.com/felipesalinasr/show-my-code/blob/acfacc795f5fdcbb1cfb50f470ff9ec45ff7c4ea/skills/show-my-code/scripts/validate.mjs
[showmycode-privacy]: https://github.com/felipesalinasr/show-my-code/blob/acfacc795f5fdcbb1cfb50f470ff9ec45ff7c4ea/docs/privacy.md
[flexuml]: https://github.com/DanielRossi1/FlexUML/blob/b209656c19f0fda5d8a28ce1b69d3890de3df2ae/README.md
[flexuml-mcp]: https://github.com/DanielRossi1/FlexUML/blob/b209656c19f0fda5d8a28ce1b69d3890de3df2ae/docs/mcp.md
[flexuml-cli]: https://github.com/DanielRossi1/FlexUML/blob/b209656c19f0fda5d8a28ce1b69d3890de3df2ae/README.md#cli
[januscope]: https://github.com/giancarloerra/januscope/blob/cf88ec40d39506af66ddb3fb81fa5c7ced732a9c/README.md
[review]: ../plugins/senior-review/README.md
[masking]: architecture/services/secrets-and-masking.md#known-secret-holes
[advisories]: architecture/services/security.md
[runtime]: architecture/steps/07-run-and-observe.md#active-surfaces
[zap]: specs/proposed/zap-passive-scan.md#current-behaviour
