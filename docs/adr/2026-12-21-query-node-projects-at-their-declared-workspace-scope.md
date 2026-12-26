# Query Node projects at their declared workspace scope

- **Status:** Accepted
- **Date:** 2026-12-21

## Context

A monorepo can contain npm, pnpm, Yarn and Bun projects. One package manager can
read a manifest while missing the members another manager resolves. Package names
also repeat across paths. Treating a failed command as an empty workspace loses
the distinction between an unknown result and an explicit exclusion.

## Decision

Use the project's own manager to establish Node workspace membership. In
`daodan/core/premap/npm_start.py`, `scope` walks from the package towards the root.
At each folder it considers a local lock, a pnpm workspace declaration and the
declared manager. npm is the default when no manager is identified.

`node_workspaces.scopes` groups manifests by root and manager. `npm.commands` and
`node_workspaces.command` supply commands for Kiri. Use npm's query, pnpm's recursive
list for a pnpm workspace, Yarn's version-specific workspace output or Bun's workspace
lock data. A pnpm root without a `pnpm-workspace.yaml` uses the project's local list.
Require exactly that folder. Recursive discovery there can pick up unrelated projects
or fail on duplicate names.

`npm.read` keeps packages, workspace membership and dependency links separate.
`node_workspaces.read` retains distinct member paths even when names collide.
For pnpm, local links require the declaring request and a matching importer resolution.

## Alternatives considered

- Run npm for every project. Its model cannot establish another manager's membership.
- Infer membership from package names or folder globs. Both can match unrelated packages.
- Switch managers after a failure. The resulting graph would have a different source of truth.

## Consequences

The full scan may take longer. If a probe fails, keep the gap. A standalone package
can still have its own technical identity under the evidence rules of
`node_workspaces.independent`. Its own dependencies and source must belong to that
package. For a workspace request, require a recorded start and build as additional
evidence. If an exposed JavaScript or TypeScript source is present, at least one such
entry must parse. A file intended for generation may still be useful as input.
Preserve those files and any gaps. These declarations prove no membership or resolved link.
A replay with supplied paths can test link resolution only. Changes after a full
measurement still require a new map for end-to-end confirmation.

## Evidence

- [Local and recursive pnpm answers on eight pins](../../benchmarks/module-discovery/w2/README.md#local-and-recursive-pnpm-queries)
- [Workspace models and saved evidence](../../benchmarks/module-discovery/w2/README.md#workspace-models-d045)
- [Transfer and negative controls](../../benchmarks/module-discovery/w2/README.md#guard-against-overfitting)
- [Workspace reader](../../daodan/core/premap/node_workspaces.py)
- [Reader tests](../../tests/test_w2_modules.py)

## Related

- [Preserve technical module identity across nested builds](2026-12-21-preserve-technical-module-identity-across-nested-builds.md)
- [Let the lockfile format bound a pnpm the project does not declare](2026-12-26-let-the-lockfile-format-bound-an-undeclared-pnpm.md)
