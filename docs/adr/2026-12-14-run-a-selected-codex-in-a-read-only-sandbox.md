# Run a selected Codex in a read-only sandbox

- **Status:** Accepted
- **Date:** 2026-12-14

## Context

Project text can carry instructions even after masking. Mukade 0.1.6 reports `--no-tools` as supported
but partial for Codex. Its read-only sandbox denies writes, yet the model catalog can still expose
`apply_patch` and code mode's `exec`. The owner wants Daodan to honour the person's choice of Codex.

## Decision

- The engine stays off by default. A probe, setting or delegated task that selects `codex` accepts
  `supported: true, partial: true`. Other harnesses still require `partial: false`. Missing or invalid
  capabilities and unsupported isolation stop the call before inference.
- For probes and tasks without a tool list, `mukade ask codex --ephemeral --no-tools` applies the read-only
  sandbox and disables the shell and configured MCP servers. The working folder belongs to Daodan.
- For map questions, Codex runs read-only with `--ignore-user-config` and the shell, unified execution,
  subagents, plugins, apps and web search disabled. Daodan passes its own MCP server with the task's
  tool names in both `enabled_tools` and the server's `--allow-tools`.
- Daodan is built and tested with Mukade `MUKADE_VERSION` (0.1.6), pinned in the window's bundle
  (`.github/scripts/bundle-tools.mjs`), the test gateway (`tests/llm_gateway.py`) and the live-model image
  (`tests/modal_live_llm.py`, at the tag's commit).

## Alternatives considered

- Refuse every partial report. This prevents a person from using Codex even for a random-word probe.
- Allow every partial report. Another harness may retain different capabilities.

## Consequences

- A successful probe establishes connectivity. It does not exercise MCP or guarantee zero native tools.
- Mukade reports isolation once per binary and harness in a process. Antigravity still lacks support.

## Evidence

- [`daodan/core/engines.py`](../../daodan/core/engines.py), `no_tools`, `MukadeHarness.run`
- [`tests/test_codebase_map_host_programs.py`](../../tests/test_codebase_map_host_programs.py),
  [`tests/test_codebase_map_app.py`](../../tests/test_codebase_map_app.py)
- [Mukade 0.1.6 Codex adapter](https://github.com/acaprino/mukade/blob/v0.1.6/src/harnesses/codex.rs)
  and [Codex CLI options](https://learn.chatgpt.com/docs/developer-commands?surface=cli)

## Related

- [Call every model through Mukade CLI and discover harnesses with Vago](2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md)
- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
