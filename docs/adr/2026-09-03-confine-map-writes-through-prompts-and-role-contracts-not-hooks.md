# Confine map writes through prompts and role contracts, not hooks

- **Status:** Accepted
- **Date:** 2026-09-03

## Context

A Codebase Map writer may create files only in its own run directory (`.daodan/map/runs/${run}`) and in the card store
(`.daodan/map/cards.sqlite`). The downstream contract is the published mirror, `.daodan/map`.

The rule could be enforced by a hook, but the hosts offer no hook that works:

- A plugin-level hook (`hooks/hooks.json`, read by Claude Code and Codex) applies to the whole session. It fires for
  every tool call of every agent while the plugin is enabled. A confinement rule there would refuse every write
  outside `.daodan/map/` in every session, not just inside a map worker.
- Per-agent hooks exist in Claude agent frontmatter and in VS Code custom agents, but none was shown to work from an
  installed plugin:
  - a hook command that cannot find its script blocks every tool call of that worker, because a non-zero exit is a
    block;
  - the plugin-root variable is not reliably expanded in agent-frontmatter hook commands;
  - Copilot CLI does not run plugin hooks at all (`github/copilot-cli#2540`, open).

## Decision

- `plugins/codebase-map/policies/write-confinement.toml` declares the allowed roots, with
  `forbid_writes_outside_roots = true`.
- Enforcement is `level = "prompt"` with `mechanical_wired = false`. On every host, the worker prompts and the
  ownership contracts in the roles enforce the rule.
- On the service side, the code rejects linked artifacts and path escapes relative to the run. The retrieval and
  embedding helpers keep their output under the run's `snapshot/`.

## Alternatives considered

- A plugin-level hook: rejected. It applies to the whole session.
- A per-agent hook (Claude agent frontmatter, VS Code custom agents): not wired until a probe on a host shows one
  running from an installed plugin.

## Consequences

- Nothing stops a model-driven write outside the roots mechanically. The docs on secrets and AI touchpoints record
  this as a prompt-only guard.
- The policy names `copilot:xray-guard` as the mechanical implementation (`mechanical_implementation`); no such
  implementation is in the repository.
- The decision is reopened when a probe on a host shows a per-agent hook running from an installed plugin.
- senior-review ships a session-wide `PreToolUse` hook that gates itself: it acts only while a review guard is active
  or when the calling agent is its isolated worker (`daodan/core/review_guard.py`, `evaluate`). The policy does not
  weigh this pattern for map writers.

## Evidence

- [`plugins/codebase-map/policies/write-confinement.toml`](../../plugins/codebase-map/policies/write-confinement.toml)
- [`docs/architecture/services/ai-touchpoints.md`](../architecture/services/ai-touchpoints.md)
- [`docs/architecture/services/secrets-and-masking.md`](../architecture/services/secrets-and-masking.md)
