# Take Express, Hono, Django, FastAPI and Flask routes from Noir only

- **Status:** Accepted
- **Date:** 2026-12-09

## Context

For five backend frameworks Daodan held route readers that the step did not run: sources for Flask, FastAPI and Django
that loaded the application in the container with the framework's own loader, and a host reader of Express and Hono
syntax trees written from scratch after the method of GitNexus. Earlier measurements had switched them off: the Python
sources could not load the application in the conditions of `find_entry_points`, and where they did, Noir gave almost
the same routes. From 30 November 2026 a start command received resolved variables, services and CI steps, and Noir and a
framework row with the same schema already counted as one entry
([how entry points are found](2026-11-25-find-entry-points-with-framework-tools-first-and-noir-everywhere.md)),
so each reader was measured again as a complement of Noir, with a decision rule written before the run.

The rule: a Python source enters if it gives rows in at least half of its framework's real applications, adds routes
Noir does not bind worth at least 5% of Noir's, and a sample of 20 such routes has no wrong binding. The Express and
Hono reader enters if its sample has no wrong binding, its path is the served one in at least 18 of 20 differing
paths, and what it adds is at least 5% of Noir's routes.

## Decision

- Routes of Express, Hono, Django, FastAPI and Flask come from Noir only. Dedicated sources are only the frameworks'
  own tools.
- The Flask, FastAPI and Django sources are removed, by the rule: none passed its first two points.
- The Express and Hono reader is removed by the owner's decision: the rule kept it out of the step (Express: one wrong
  binding in 20; Hono: 0 of 20 served paths), without deciding its removal. With it the GitNexus method is retired.

## Alternatives considered

- Hono's own `inspectRoutes` (`hono/dev`): rejected on 2026-11-28; the application module did not load without
  `tsx`, and 0 of 70 handlers in Documenso could be bound.
- Keep the readers written and unwired: rejected; unused code is maintenance with no result.

## Consequences

- What stops the Python sources is the restore of the environment, the way a project declares dependencies and the
  environment files that do not arrive, not missing variables or services.
- The only reader that composed the `/api` mount prefix of `anything-llm` is gone: 312 of its routes keep Noir's path
  without the prefix
  ([Noir's defect waits for upstream](2026-12-09-leave-noirs-lost-express-mount-prefixes-to-an-upstream-release.md)).
- The Express and Hono reader returns to discussion only with a measurement where a prefix Noir loses prevents linking a
  route to the client call that uses the served path.

## Evidence

- The measurement's README, removed from the tree with its subject:
  [`benchmarks/route-sources/README.md`](https://github.com/acaprino/daodan/blob/eab957ce93c32c33df69c566f13a6e62c8b6e82d/benchmarks/route-sources/README.md)
  (Modal, 2026-12-09, Kiri 0.3.2, Noir 1.5.0).
- [`docs/upstream-gaps.md`](../upstream-gaps.md#noir), «Noir: the Express mount prefix».
