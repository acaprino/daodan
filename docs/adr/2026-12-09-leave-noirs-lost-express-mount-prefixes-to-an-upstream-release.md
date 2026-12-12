# Leave Noir's lost Express mount prefixes to an upstream release

- **Status:** Accepted
- **Date:** 2026-12-09

## Context

Noir 1.5.0, the route scanner Daodan runs in its container, loses the prefix of an Express router mounted with
`app.use("/api", apiRouter)` when the routes are registered by a function of another file that receives the router as
an argument. Measured on `anything-llm`: Noir finds the routes and Daodan binds them to the same functions its own
tree reader bound, but 312 paths lack `/api`. It was seen on one project only; on Hono (`documenso`) the same
measurement does not say which path is right. It is not measured whether the lost prefix prevents joining a route to a client call that
uses the served path. Upstream `main` has unreleased fixes near this case (PR #3587, PR #3612), not tested here.

## Decision

- Daodan uses Noir's path as Noir gives it: no local patch, no rule of its own, and no gap in the product.
- No patch, because Noir is a Crystal binary downloaded from its release, and a patch would mean building it for every
  user at an unmeasured cost, for a case seen on one project (no overfitting).
- No gap, because Noir 1.5.0's output does not distinguish a lost prefix from a path without one. If a release marks
  unresolved mount prefixes (as PR #3612 proposes), Daodan reads that mark.
- The row stays in the register of upstream defects (`docs/upstream-gaps.md`, «Noir: the Express mount prefix») and is checked at each Noir
  release, and at least monthly, by rerunning the `anything-llm` measurement and counting routes that start with `/api`.

## Alternatives considered

- A patched Noir: rejected for the build cost per user.
- Keep Daodan's Express reader, which composed the prefix: removed for a wrong binding in its sample
  ([decision of 2026-12-09](2026-12-09-take-express-hono-django-fastapi-and-flask-routes-from-noir-only.md)).

## Consequences

- Routes under a mount prefix registered this way carry the shorter path; a client call that uses the full path may
  find no route, and that shows only as an unjoined call.
- The row is removed when a Noir release gives the prefix on `anything-llm`; if it still does not, the issue is opened
  upstream.
- The decision predates the owner's rule of 2026-12-10 on defective official tools (a fork of the tool, or a declared
  gap): no fork of Noir was evaluated, and the register row is the only declaration of the defect.

## Evidence

- [`docs/upstream-gaps.md`](../upstream-gaps.md#noir), «Noir: the Express mount prefix»: Noir 1.5.0 in
  Daodan's container on Modal, `anything-llm` at commit `593c0943`.

## Related

- [Declare scip-clang's `extern "C"` gap instead of building a patched indexer](2026-11-16-declare-the-scip-clang-extern-c-gap-instead-of-building-a-patched-indexer.md)
- [Build scip-dotnet from the owner's fork at a pinned commit](2026-12-10-build-scip-dotnet-from-the-owners-fork-at-a-pinned-commit.md)
