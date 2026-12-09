# Daodan

<p align="center">
  <img src="docs/assets/branding/daodan-logo-xenotron-glow.png" alt="Daodan logo" width="560">
</p>

<p align="center">
  <strong>Code Intelligence Platform</strong><br>
  A verifiable map of the code and a composed, evidence-bound review, for LLM coding agents.
</p>

Daodan gives a coding agent two things it cannot get from a prompt: a local,
refreshable understanding of the repository, and a review whose findings cite
source and survive independent verification. Sources remain the authority.

## How the graph is built

Eight steps, always in this order: each starts from what the ones before it established, and none finds out
again what another already knows. Each uses the official tool of what it reads, behind an adapter, and writes
what it could not do as a gap.

[`pipeline.IDS`](daodan/core/pipeline/__init__.py) gives the eight IDs from the
[architecture](docs/specs/architettura.md). `snapshot.read_project` runs the first two, then `pipeline.run`
runs the six stages in `pipeline.STEPS`. `events.LEGACY` maps historical journal names to their current IDs.

```mermaid
flowchart LR
  list_files --> read_code --> recognize_stack --> find_modules --> find_entry_points --> link_calls --> run_and_observe --> assemble_graph --> G[(Complete graph)]
```

| Id | What it does | Runs project code | In the code today | Module spec |
|---|---|---|---|---|
| 1. `list_files` | Walks the perimeter, which leaves out what Git ignores, dot folders (except those the stack tool reads, such as `.github`), dependency and build folders, and links: path, size, hash, language | No | `file_inventory.write`, before the pipeline | [01 · File inventory](docs/architecture/steps/01-list-files.md) · [`daodan.formats`](daodan/formats/README.md) · [`daodan.secrets`](daodan/secrets/README.md) |
| 2. `read_code` | Reads each file: symbols, imports, references | No | `snapshot.read_project` (with `snapshot.write_reading`), before the pipeline | [02 · Code reader](docs/architecture/steps/02-read-code.md) |
| 3. `recognize_stack` | Names build tools, frameworks, libraries and services | No | Step `RecognizeStack` | [03 · Stack recognition](docs/architecture/steps/03-recognize-stack.md) |
| 4. `find_modules` | Asks the build tools for modules, build units, packages and test commands | Only inside the container | Step `FindModules` | [04 · Module discovery](docs/architecture/steps/04-find-modules.md) |
| 5. `find_entry_points` | Finds where a user or a request enters, each tied to its function | Only inside the container | Step `FindEntryPoints` (`entry_points.ensure` and `entry_points.bound`) | [05 · Entry points](docs/architecture/steps/05-find-entry-points.md) |
| 6. `link_calls` | Resolves calls to their targets | Only inside the container | Step `LinkCalls` (`resolve_edges.run_pass`) | [06 · Call resolution](docs/architecture/steps/06-link-calls.md) |
| 7. `run_and_observe` | Always, unless the person turns it off before the analysis starts (`run_commands=none`): runs the project's tests and apps (the person's choice, else each slot's preselection) and records calls and UI interactions | Only inside the container | Step `RunAndObserve` (`dynamic.run`) | [07 · Dynamic observation](docs/architecture/steps/07-run-and-observe.md) |
| 8. `assemble_graph` | Derives edges between modules, links HTTP calls to routes, and reports gaps | No | Step `AssembleGraph` (`modules.ensure_graph`, `flows.cached_links`) | [08 · Graph assembly](docs/architecture/steps/08-assemble-graph.md) |

The plan is not a step: it is the function `plan` of `pipeline.plan` (`daodan/core/pipeline/plan.py`), which, together with `CatalogRouter` (`daodan/core/router.py`), composes the downstream adapter subgraph dynamically from the languages, build tools, and frameworks discovered in steps 1–3 ([Pipeline orchestration](docs/architecture/services/pipeline-orchestration.md)).

For a progressive, step-by-step walkthrough with a concrete repository trace, read **[How Daodan Works](docs/how-daodan-works.md)** and the **[Architecture Technical Index](docs/architecture/README.md)**. After the pipeline the model writes semantic cards and link rules, and flows connect writers, readers and user actions. [The pipeline stages, tools and examples](docs/plugins/codebase-map.md#pipeline).

## How Daodan identifies the stack

Only [stack-analyzer-daodan](https://github.com/acaprino/stack-analyzer-daodan), a fork of Specfy's
stack-analyser, recognizes frameworks, libraries, tools and services, in the fast and the full scan alike. Daodan
runs a pinned release, checked by sha256, with its own Node: it reads files and executes nothing of the project.
It receives only the perimeter of what to skip. It reads a temporary copy that Daodan makes of the files the inventory
keeps, each checked against its inventory hash.

Each sign keeps its file, its line when known and its source; in `technologies.json` it also keeps the scan it comes
from, and a scan keeps the signs of the sources it did not run. A URL host in the sources is a mention. For example,
a Spring Boot starter in a Maven module identifies Spring Boot in that module.

The technology registry ([service-registry.json](daodan/data/service-registry.json)) only names: name, kind, category,
type, site, mark, surface, support and the sources an entry comes from (`from`), plus the hosts of a rule. It is generated
from the release's catalogue, the CNCF Landscape and the mark collections; [registry-additions.json](daodan/data/registry-additions.json)
adds names, kinds, types, sites, categories, surfaces and marks, never rules. [How a scan goes, step by step](docs/plugins/codebase-map.md#lo-step-recognize_stack).

## Package registries of the preparation

Project code runs only in Daodan's container. Its engine is Daodan's own Kiri, never the user's Docker or Podman: on
Windows in a WSL 2 distribution of its own, and on Linux as root in isolated namespaces of its own (`kiri_linux`); on
non-root Linux (`NO_KIRI_LINUX_USER`) and macOS (`NO_KIRI_HERE`) every step that runs the project's code ends in a gap
until Kiri runs there. Every phase, the preparation and the execution, reaches out only through
a proxy, which opens the package registries and the hosts the user approved, and asks for any other. The registries are listed in
[package-managers.json](daodan/data/package-managers.json).

The managers' names come from Wikipedia's
[List of software package management systems](https://en.wikipedia.org/w/index.php?title=List_of_software_package_management_systems&oldid=1379970373),
revision 1379970373 of 13 October 2026, read on 24 November 2026. Only the managers a Linux container restores
dependencies with are kept, plus Go modules; `toolchains` lists the downloads of the language toolchains that
Daodan's tools fetch. Wikipedia gives no hosts: they were written by hand.

Hosts that take uploads beyond a package publish, such as GitHub and container registries, stay out: like any other
host, they open only once the user approves them in the app, for the project or for one analysis.

## Plugins

| Plugin | Responsibility | Entry |
|---|---|---|
| [Codebase Map](plugins/codebase-map/README.md) | Inventory, symbols, relationships, semantic descriptions with provenance, build units and modules, served to the agent on demand | `skills/map`, MCP tools `codebase_map_*` |
| [senior-review](plugins/senior-review/README.md) | Review of a change, branch, PR, plan or document: measured roster, focused auditors composed per review, evidenced findings, adversarial verification, coverage gaps | `skills/review-method` |

senior-review depends on Codebase Map; Codebase Map stands alone.

## How it works

1. **Map.** `snapshot.py write` records files, symbols, imports, calls and
   manifests in a local SQLite snapshot and derives the module graph; semantic
   cards and the interconnect map are produced by the map method and bound to the
   snapshot digest, so a stale description is detectable.
2. **Ask.** The agent queries the map through the MCP tools (`codebase_map_search`,
   `_outline`, `_read`, `_edit_impact`, `_modules`, …) or `snapshot.py` instead of
   reading the tree; results carry `file:line` and status.
3. **Review.**
   - The model reads the request and decides the rigor (`quick`, `standard`,
     `deep`).
   - `review_roster.py` adds a floor from risk signals and fixes the verification
     level.
   - The coordinator understands the object and chooses the reviewers by reading
     their mandates.
   - `composition.py` binds the chosen reviewers into isolated jobs made of
     focused role files.
   - Each finding declares premise, provenance, trigger and evidence class.
   - One fresh adversarial verifier per finding challenges it (requiring a
     `file:line` counterexample to discard) within a dynamic cost guard (25% of
     discovery spend, excluding `Low` unless `--rigorous`, pausing before
     exceeding budget on `Critical`/`High`).
   - The report lists findings, questions for the author and coverage gaps.

Roles cover one defect class each (authorization, transaction integrity,
temporal resilience, …) and are composed into larger reviewers in
`daodan/review/catalog.toml`; the light review and the quick and standard
automatic rosters use the `code-auditor` composition. Light binding folds
the required specialists into its single job. See [senior-review](plugins/senior-review/README.md)
for the step-by-step tutorial, verification rules and dynamic cost guard.

## Install

Daodan is an application; the plugins are light skills that tell a harness how to
use it.

```text
uv tool install git+https://github.com/acaprino/daodan   # the application: `daodan app`, `daodan mcp`
claude plugin marketplace add acaprino/daodan            # optional: the skills for Claude Code
claude plugin install codebase-map@daodan
claude plugin install senior-review@daodan
```

`daodan app` starts the standalone app (a GitHub repository, an OpenAI-compatible
endpoint or a local command-line engine). From a checkout, `uv tool install <path>`
and `claude plugin marketplace add <path>` use the folder instead. The map entry is
the skill `/codebase-map:map <request>`; its `codebase-map` MCP server is
`daodan mcp`. `/reload-plugins` re-reads the plugin files but does not restart
that server.

Both packaged interfaces are made of the components of [Sigrid](https://github.com/acaprino/sigrid), with no class and
no stylesheet of their own. Their sources are in `viewer/app/` and `viewer/src/`.

To rebuild the offline pages packaged with Python, run `npm ci` and `npm run build` in `viewer/`. Run `npm test` for
the pages' models and `npm run test:ui` for the packaged pages after installing Playwright Chromium.

`npx --no sigrid-check src` and `npx --no sigrid-check app` check the viewer against Sigrid's design rules; the Verify
workflow runs them with the tests. The release builds the pages again, checks that they are the committed ones and runs
`npm run test:ui` before it builds the wheel.

## Requirements

- Python ≥ 3.12. The installation carries `mcp`, `tree-sitter` and `sqlglot`.
- No Node of your own: on first use Daodan downloads its pinned Node from nodejs.org and the stack-analyser
  release from github.com, into its shared folder. Offline, the stack step keeps its previous results and says why.
- A host that can run shell commands and dispatch isolated agent contexts.
  Plugin content is host-generic; command and worker bindings come from the host.

## Documentation

- **[How Daodan Works (progressive step-by-step guide)](docs/how-daodan-works.md)** · **[Architecture Technical Index](docs/architecture/README.md)** · [Pipeline orchestration](docs/architecture/services/pipeline-orchestration.md) · [Container & Egress](docs/architecture/services/container-and-egress.md) · [Secrets & Masking](docs/architecture/services/secrets-and-masking.md) · [AI touchpoints](docs/architecture/services/ai-touchpoints.md) · [`daodan.formats`](daodan/formats/README.md)
- [The architecture contract (the 8-step pipeline, tools, surfaces and plan)](docs/specs/architettura.md), [the active refactoring plan (T0–T3)](docs/plans/refactoring.md), and [the deferred backlog & retired approaches](docs/backlog.md); the specs and plans before them are in git's history, at commit `614c940`
- [Codebase Map reference](docs/plugins/codebase-map.md)
- [The black boxes of the analysis: a fixed input and output, any model behind it](daodan/core/boxes/README.md)
- [Research: context building](docs/research/context-retrieval-literature.md) · [Research: prompt design and brevity](docs/research/prompt-design-literature.md) · [Security classes in the reviewers](docs/research/review-security-classes.md)
- [Roadmap](docs/roadmap.md)
- [Working rules for agents in this repository](AGENTS.md)

## License

[MIT](LICENSE)
