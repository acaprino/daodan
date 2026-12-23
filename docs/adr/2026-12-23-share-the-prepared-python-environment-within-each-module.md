# Share the prepared Python environment within each module

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

A selected suite may require a dependency group or extra. Its CI setup may call
`python` by name, its app may start through `uv run`, and a frontend module's
Playwright verification suite (`webServer`) may launch a disposable backend in
the enclosing or sibling Python project with `uv run --no-sync`. Supplying a
path only to Python test commands left linked consumers without `uv` or pointing
at a different interpreter. At the same time, uv 0.11.28 rejects `UV_FROZEN=1`
together with `--locked`, and indexing needs dependency metadata without
executing project build backends.

## Decision

Use the Python specialist in `daodan/core/preparation/python.py` for both
the observer and module verification:

- `python_interpreter` resolves the executable, `suite_installs` prepares the
  selected dependencies and `activate` exports `VIRTUAL_ENV`, `PATH`,
  `UV_PROJECT_ENVIRONMENT` and (when `uv.lock` sits in the restored environment
  directory) `UV_FROZEN=1` for checks, linked CI commands and starts.
- Clear `UV_FROZEN` (`UV_LOCKED_SYNC`) only in the child processes Daodan runs
  for its own [locked syncs](../reference/build-tools/uv.md): the initial
  restore, the retry without an unavailable VCS requirement and the selected
  suite's groups and extras. Preserve `UV_FROZEN=1` for project commands and
  keep [uv's lock check](https://docs.astral.sh/uv/concepts/projects/sync/#checking-the-lockfile)
  in all three syncs.
- Scope the exports to the module or CI step. Beside direct Python modules and
  linked installers, a non-image module whose `verify` suites include Playwright
  (`_playwright_verify` in `daodan/core/preparation/python.py`) prepares and
  activates its enclosing Python environment (`python_environment`), or the
  repository's single unambiguous Python environment when none encloses its
  folder, without adding a Python `DAODAN-ENVIRONMENT` failure check to the
  non-Python module (`checks`).

Keep the indexer's wheel-only environment in `daodan/core/indexers/python_prep.py`.
It can report missing wheels independently of runtime success.

**Example.** Cedar runs the server with a frozen dependency set. Before starting
the server, Daodan checks that `uv.lock` still agrees with `pyproject.toml` by
clearing `UV_FROZEN` only on its own `uv sync --locked` call, then exports
`UV_FROZEN=1` to the server. A stale lock stops preparation instead of silently
running out of sync.

**Example.** Cedar's web UI lives in `src-ui` and its Playwright suite starts a
disposable Python server from the root repository with `uv run --project .. --no-sync`.
Daodan restores the locked root Python environment, prepares Playwright's
browser revision with `daodan/core/dynamic/playwright_prepare.cjs`, and exports
`UV_PROJECT_ENVIRONMENT` inside `src-ui`'s subshell without blocking `src-ui`'s
Node unit tests or dev server if Python fails.

## Alternatives considered

- Sourcing an activation script trusts project-controlled shell code.
- A shared repository-wide virtual environment conflates unrelated Python modules.
- Gating a Node module's `DAODAN-ENVIRONMENT` check on an auxiliary Python restore would block Node unit tests and dev starts when an optional Python dependency fails to build.
- Promoting runtime installs to the index allows build backends to run during indexing.

## Consequences

Selected dependencies may change the environment shared by members of a
declared workspace. A multi-Python monorepo with several sibling Python roots
outside a frontend folder leaves auxiliary Python unguessed unless one encloses
the frontend. A project that explicitly overrides its interpreter can still
bypass these defaults, and a missing dependency remains diagnostic evidence.

## Evidence

[Python environments](../../benchmarks/minimum-product/w3.md#python-environments)

[Inherited frozen setting in Kiri](../../benchmarks/module-runtime/README.md#checking-a-lock-with-an-inherited-frozen-setting)

[Running the selected Playwright command in Kiri](../../benchmarks/module-runtime/README.md#running-the-selected-playwright-command-in-kiri)

## Related

[Install Python environments with pinned uv](2026-11-28-install-python-environments-with-pinned-uv-and-never-run-pip.md)

[Verify only selected suites](2026-12-21-verify-only-selected-suites-before-application-starts.md)
