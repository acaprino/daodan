# Codebase Map

Codebase Map is the Claude Code plugin that gives an agent a map of a repository: what the code does, where it does it
and which parts are connected, each statement with a reference to the source that can be checked.

## What it is, and what it is not

- It stands alone: its manifest declares no dependency on another plugin.
- It holds no code. The skill, the roles and the hook call the installed `daodan` command.
- It selects no reviewer and gives no verdict of correctness. A review is the work of
  [senior-review](../senior-review/README.md), which reads the map.
- The source stays the authority: the map gives leads, and a statement is checked on the current source before it is
  used.

## What it needs

The `daodan` command on the `PATH`, installed apart from the plugin
([getting started](../../docs/overview/getting-started.md)). `plugin.toml` and `.mcp.json` name it without a path:
the MCP server `codebase-map` is `daodan mcp --project ${CLAUDE_PROJECT_DIR}`, started in the folder Claude Code is
open in.

## Install and invoke

```
claude plugin marketplace add acaprino/daodan
claude plugin install codebase-map@daodan
```

The marketplace is named `daodan` and lists the plugin as `codebase-map`. The entry is the skill:

```
/codebase-map:map <request>
```

Loading the skill starts no analysis: it first reads the map evidence a project already has.

## What it contains

| Part | Where | What it is |
|---|---|---|
| Skill `map` | `skills/map/` | The method: `SKILL.md` and the units of `references/`, each loaded by who needs it |
| Entry modes | `references/entry-analyze.md`, `references/entry-team-analyze.md` | Analyze: one isolated analyst. Team: workers for each partition of a large repository |
| Roles | `roles/` | Seven: `map-analyst`, three partition workers, `partition-synthesizer`, `semantic-interconnect-mapper`, `system-mapper` |
| Contract | `contracts/context.toml` | The four records of bounded context that the plugin exports |
| Policy | `policies/write-confinement.toml` | A writer of the map creates files only in its run folder and in the card store |
| Hook | `hooks/hooks.json` | PostToolUse, after Edit, Write, NotebookEdit and Bash: `daodan mcp --hook` brings the working run to the current source |

## What you get

A run under `.daodan/map/` in the project: the snapshot of files and symbols, the derived stores beside it (calls,
modules, lexical index) and, after an analysis, the phase reports from `01-structure.md` to `07-final-report.md`.
The agent queries it through the tools of the MCP server (search, outline, graph, verified source, modules, flows,
impact of an edit): see the [MCP tools reference](../../docs/reference/mcp-tools.md).

## Limits

- Static analysis does not prove behaviour at run time. Only the calls that the dynamic step observes in Daodan's
  container are proven, and only those
  ([step 7](../../docs/architecture/steps/07-run-and-observe.md)).
- Local embeddings are optional and off: lexical search and the graph are the default path
  ([ADR](../../docs/adr/2026-10-27-search-lexically-by-default-and-keep-embeddings-and-the-static-packet-optional.md)).
- The confinement of writes is held by the prompts and the contracts of the roles, not by a hook
  ([ADR](../../docs/adr/2026-09-03-confine-map-writes-through-prompts-and-role-contracts-not-hooks.md)).

## Read next

- [Plugin reference](../../docs/reference/plugins/codebase-map.md): runs, entry modes, roles, phases, contracts.
- [Surfaces](../../docs/overview/surfaces.md): the plugin beside the App, the MCP server and the command line.
- [How Daodan works](../../docs/overview/how-daodan-works.md): the pipeline that builds the map.
