# Explore programmatically first, and let a model act only on the gaps through a closed-schema channel

- **Status:** Proposed
- **Date:** 2026-12-09

## Context

The explorer fills every form with one generic value per HTML type, so multi-step wizards, forms with domain
constraints and two-step logins stay unreachable. A model could choose the next action, but costs tokens, is not
repeatable across runs and exists only when the person configures an engine. A crawler also produces noise that needs
judgement: theme toggles that redraw the page, parametric screens (`/orders/1`, `/orders/2`), ambiguous password
fields. Daodan already has a validation loop for flows (`llm_orchestrator.py` with `codebase_map_flows`).

## Decision

Proposed, not implemented:

- **Pass 1, programmatic, zero tokens:** `explore.cjs` and `webkit.cjs` explore within their limits and record exact
  evidence; their edges are `observed` ([Model UI navigation as `attiva` edges between existing species, inside `run_and_observe`](2026-12-09-model-ui-navigation-as-attiva-edges-between-existing-species.md)).
- **Pass 2, optional:** only when an engine is configured for the spider channel and pass 1 leaves a passable gap (a
  form rejected by domain validation, a multi-step flow, an unmarked two-step login). Never on CAPTCHA, SMS, hardware
  WebAuthn or a denied host.
- The channel (`ui_spider`, new) is closed-schema: input is the compact accessibility tree, the gaps of pass 1 and the
  current screen, masked by Secretlint fail-closed, never raw HTML; output is one action (`fill`, `select`, `press`,
  `back`, `done`, `give_up`) on a `ref` of the current tree, validated against a JSON Schema; anything else is dropped.
  No JavaScript, selector or off-origin navigation comes from the model.
- The action runs in the container under the same recorders as pass 1, so a resulting edge is `observed` because the
  runtime saw it: the model guides the hand, the evidence stays the runtime's.
- Hard budget: 8 turns per gap, 40 actions per app, 12,000 characters of accessibility tree; stop when two turns change
  neither URL nor tree.
- Every model call uses the one engine contract (`daodan/core/engines.py`, Mukade CLI, Secretlint fail-closed).
  Closed-schema channels exist only where a punctual answer is needed (`commands` for scripts, the spider); validating
  UI flows and ambiguous accesses goes through the existing `llm_orchestrator.py` and `codebase_map_flows`. The machine
  (`flows.py`, `system_map.py`) refuses any step citing an unknown `ref`, any arrow kind outside `ARROW_KINDS`, any
  promotion from `inferred` to `observed` and any access claim without a valid `path:line`.

## Alternatives considered

- A model spider from the start, without pass 1: rejected; tokens and latency on every control pass 1 reaches for
  free, non-repeatable results, and nothing without an engine.
- New delegated tasks (`ui_flows`, `auth_review`, `ui_analysis`) for offline validation: rejected; they duplicate the
  existing orchestration and its checks, and add records on disk.

## Consequences

- With no engine configured, exploration is pass 1 only, as today.
- Prompt injection from the page cannot become a command: the only output is a schema-valid action on a listed `ref`.

## Evidence

- [`docs/specs/proposed/access-and-credentials.md`](../specs/proposed/access-and-credentials.md), «Exploration passes»,
  «Alternatives considered», «Security requirements»
- [`docs/concepts/map-model.md`](../concepts/map-model.md#the-ten-step-verbs), «The ten step verbs»

## Related

- [Model UI navigation as `attiva` edges between existing species, inside `run_and_observe`](2026-12-09-model-ui-navigation-as-attiva-edges-between-existing-species.md)
- [Call every model through Mukade CLI and discover harnesses with Vago CLI](2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md)
- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
- [Leave no project file out for its name; mask secrets with Secretlint, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
