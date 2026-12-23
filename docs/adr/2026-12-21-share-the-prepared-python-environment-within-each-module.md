# Share the prepared Python environment within each module

- **Status:** Accepted
- **Date:** 2026-12-21

## Context

A selected suite may require a dependency group or extra. Its CI setup may call
`python` by name and its app may start through `uv run`. Supplying a path only
to the test command left these consumers using different interpreters. Indexing
also needs dependency metadata, but executing a project's installation scripts
would violate its read-only contract.

## Decision

Use the Python specialist in `daodan/core/preparation/python.py` for both
the observer and the module. `python_interpreter` resolves the executable,
`suite_installs` prepares the selected dependencies and `activate` exports the
interpreter's environment for checks, linked CI commands and starts. Point uv
at that environment and freeze at a local lock. Scope the exports to the
module or CI step. Only an installer can fall back to a single unambiguous
environment when its folder has no match.

Keep the indexer's wheel-only environment in `daodan/core/indexers/python_prep.py`.
It can report missing wheels independently of runtime success.

**Example.** Cedar runs the server with a frozen dependency set. Before starting
the server, Daodan checks that the lock still agrees with its manifest. A stale
lock must stop preparation even when the server would have used it as written.

**Clarification on 23 December 2026.** uv 0.11.28 rejects `UV_FROZEN=1` together
with `--locked`. Remove that variable only from the child processes Daodan runs
for its [locked syncs](../reference/build-tools/uv.md). This covers the initial
restore, the retry without an unavailable VCS requirement and the selected
suite's groups and extras. Preserve project commands, activation and the
parent environment. Keep [uv's lock check](https://docs.astral.sh/uv/concepts/projects/sync/#checking-the-lockfile)
in all three cases.

## Alternatives considered

- Sourcing an activation script trusts project-controlled shell code.
- A shared repository-wide virtual environment conflates unrelated modules.
- Promoting runtime installs to the index allows build backends to run during indexing.

## Consequences

Selected dependencies may change the environment shared by members of a
declared workspace. A project that explicitly overrides its interpreter can
still bypass these defaults. A missing dependency remains diagnostic evidence.

## Evidence

[Python environments](../../benchmarks/minimum-product/w3.md#python-environments)

[Inherited frozen setting in Kiri](../../benchmarks/module-runtime/README.md#checking-a-lock-with-an-inherited-frozen-setting)

## Related

[Install Python environments with pinned uv](2026-11-28-install-python-environments-with-pinned-uv-and-never-run-pip.md)

[Verify only selected suites](2026-12-21-verify-only-selected-suites-before-application-starts.md)
