# Give the project's text only to a harness that runs with no tool

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

Every task Daodan gives a harness carries the analysed project's text, masked but not trusted: an instruction
written in the project can reach the model. A harness that keeps a tool can act on that instruction on the host.
[Call every model through Mukade CLI and discover harnesses with Vago](2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md)
adds `--no-tools` to a call without tools. Mukade 0.1.6 honours it for every harness, and says in
`mukade harnesses --json` (`no_tools`) what it takes away: every tool for Claude Code, OpenCode, Pi, Hermes Agent
and DeepSeek Harness; for Codex CLI, every tool feature, MCP server and the shell, while the tools its model catalog
gives (`apply_patch`, code mode's `exec`) remain, marked `partial`; for Antigravity CLI nothing, and the call is
refused.

## Decision

- Daodan gives a task to a harness only where Mukade says `--no-tools` takes every native tool away (`no_tools`:
  `supported` true and `partial` false). It reads that answer before the first task, once for each Mukade and
  harness (`engines.no_tools`), and never keeps a list of its own.
- A harness that keeps tools, or a Mukade that does not say, fails the task with the cause in Mukade's words. The
  rule holds with Daodan's MCP server too: its tools come in addition to the harness's own, never in their place.
- Daodan is built and tested with Mukade `MUKADE_VERSION` (0.1.6), pinned in the window's bundle
  (`.github/scripts/bundle-tools.mjs`), the test gateway (`tests/llm_gateway.py`) and the live-model image
  (`tests/modal_live_llm.py`, at the tag's commit).

## Alternatives considered

- Accept `partial` for Codex, inside its read-only sandbox: rejected by the owner. A tool that writes a patch or runs
  code is the reach this rule exists to remove.
- Keep Daodan's own list of harnesses that turn their tools off: rejected. Which switches a harness has is Mukade's
  knowledge, and it changes with each harness's release.

## Consequences

- Codex CLI and Antigravity CLI cannot run Daodan's tasks. They become usable when Mukade reports them with no tool
  left, with no change in Daodan.
- One `mukade harnesses <harness> --json` before the first task of each harness in a process.

## Evidence

- [`daodan/core/engines.py`](../../daodan/core/engines.py), `no_tools`, `MukadeHarness.run`
- [`tests/test_codebase_map_host_programs.py`](../../tests/test_codebase_map_host_programs.py),
  [`tests/test_codebase_map_app.py`](../../tests/test_codebase_map_app.py)
- Mukade 0.1.6, `CHANGELOG.md` and `mukade harnesses --json`

## Related

- [Call every model through Mukade CLI and discover harnesses with Vago](2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md)
- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
