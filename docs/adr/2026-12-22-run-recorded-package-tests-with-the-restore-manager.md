# Run recorded package tests with the manager that restored the package

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

A JavaScript test runner such as Vitest identifies what runs the tests. The package manager
provides the script's environment. A workspace member can rely on a manager declared at the root,
while another folder in the same repository has its own lockfile. A standalone recorder using
npm everywhere can lose the very command that a package script calls.

## Decision

Use the restore scope from `preparation/node.py` (`prepared_roots` and `plan_runtime`) for each
test folder. In `dynamic/module_runtime.py`, `package_manager` selects pnpm, Yarn or Bun from that
scope and defaults to npm. Both `test_lines` and the JavaScript recorder use it for package scripts.
`dynamic/javascript.py` prepares Corepack with the same `corepack_prepare` as app verification.
Keep explicitly selected command arguments intact.

## Alternatives considered

- Installing a global pnpm beside npm leaves the original script running under the wrong manager.
- Choosing from the test runner would give every Vitest project the same manager.

## Consequences

The standalone recorder uses the project's own linker. Version selection and workspace ownership
remain in Node preparation. A failed install, a missing package and a failed test still need separate
diagnoses. No new package type, privilege or network permission is required.

## Evidence

- [Standalone JavaScript suites](../../benchmarks/module-runtime/README.md#standalone-javascript-suites)
- [Mixed workspace and explicit command tests](../../tests/test_codebase_map_dynamic_javascript.py)

## Related

- [Query Node projects at their declared workspace scope](2026-12-21-query-node-projects-at-their-declared-workspace-scope.md)
- [Let the lockfile format bound a pnpm the project does not declare](2026-12-26-let-the-lockfile-format-bound-an-undeclared-pnpm.md)
