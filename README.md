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

## Analysis steps

| Step | What it does | Runs project code | State |
|---|---|---|---|
| 1. Static | Parsers and the lexical resolver record files, symbols, imports and calls | No | In use |
| 2. Inference | A language engine resolves calls with the project's libraries, which Daodan downloads | No | In use |
| 3. Dynamic | The project's tests run in an isolated container and the observed calls join the graph | Only inside the container | [Proposed](docs/specs/2026-11-12-passo-dinamico.md) |
| 4. Semantic | The model writes semantic cards and link rules; flows connect writers, readers and user actions | No | In use; flows on trial |

Until step 3 is in place nothing runs the project, and runtime behavior needs
the project's tests.

## How Daodan identifies the stack

The stack step matches each module's package declarations, available dependency evidence from its build tools,
container images and distinctive filenames against the shipped technology registry. It also reads Swift imports and
qualified ExUnit calls. Each match keeps its file and, when available, its line. A configured service is reported
separately from an SDK or a URL mention. For example, a Spring Boot starter in a Maven module identifies Spring Boot
in that module. A Telegram API URL in configuration is a mention.

Daodan maintains its extra rules in [registry-additions.json](daodan/data/registry-additions.json).
The [project-model benchmark](benchmarks/project-model/README.md) compares the shipped registry and upstream Specfy,
and includes an adapter that loads compatible Daodan rules into Specfy.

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
3. **Review.** The model reads the request and decides the rigor (`quick`,
   `standard`, `deep`); `review_roster.py` adds a floor from risk signals and fixes
   the verification level. The coordinator understands the object and chooses the
   reviewers by reading their mandates; `composition.py` binds the chosen reviewers
   into isolated jobs made of focused role files; each finding declares premise,
   provenance, trigger and evidence class; a verification panel scaled to the rigor
   tries to falsify it; the report lists findings, questions for the author and
   coverage gaps.

Roles cover one defect class each (authorization, transaction integrity,
temporal resilience, …) and are composed into larger reviewers in
`plugins/senior-review/plugin.toml`; the light review and the quick and standard
automatic rosters use the `code-auditor` composition. Light binding folds
the required specialists into its single job. See [senior-review](plugins/senior-review/README.md#review-leggera).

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

Both packaged interfaces use Imago for controls, layouts and styles. Their sources are in `viewer/app/`
and `viewer/src/`. To rebuild the offline pages packaged with Python, run `npm ci`
and `npm run build` in `viewer/`. Run `npm test` for the explorer model and
`npm run test:ui` for the packaged pages after installing Playwright Chromium. `npx imago-check`
checks the viewer against Imago's design rules; the Viewer workflow runs it with the tests and the build.

## Requirements

- Python ≥ 3.12. The installation carries `mcp`, `tree-sitter` and `sqlglot`;
  `scip`/`jedi` are optional, for higher-fidelity resolution.
- A host that can run shell commands and dispatch isolated agent contexts.
  Plugin content is host-generic; command and worker bindings come from the host.

## Documentation

- [Design: Codebase Map and semantic review](docs/specs/2026-11-03-semantic-review-foundation.md)
- [Codebase Map reference](docs/plugins/codebase-map.md)
- [Research: context building](docs/research/context-building-research.md) · [Research: prompt design and brevity](docs/research/prompt-engineering-and-brevity.md) · [Security classes in the reviewers](docs/research/2026-11-28-security-audit-skill.md)
- Flows, in three phases: [1, working run and review rules](docs/specs/2026-11-09-working-run-and-review-fixes.md) · [2, flows and units](docs/specs/2026-11-18-flussi-e-mappa-del-sistema.md) · [3, do they help review](docs/specs/2026-11-09-flows-in-review.md) · [literature](docs/research/2026-11-09-flow-reconstruction-literature.md)
- Dynamic step, tests in a container: [spec](docs/specs/2026-11-12-passo-dinamico.md) · [plan](docs/plans/2026-11-12-passo-dinamico.md) · [program execution](docs/specs/2026-11-19-esecuzione-del-programma.md) · [UI recognition and web execution](docs/specs/2026-11-19-interfacce-del-progetto.md)
- [Roadmap](docs/roadmap.md)
- [Working rules for agents in this repository](AGENTS.md)

## License

[MIT](LICENSE)
