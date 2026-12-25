# Resolve desktop wheel libraries from Ubuntu dependencies

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

A Python package can load a native library by name at runtime. There
may be no shared object to inspect with `ldd`. Imports of two unrelated
packages failed this way before either desktop window could open.

## Decision

Keep the binary inspection. For Python desktop starts with a prepared
virtual environment, also read the installed distributions' metadata
with the isolated system Python inside Kiri. Use Ubuntu's system
`python3-apt` to inspect the same release's authenticated package lists.
This runs once per preparation with a 30 second timeout. The reader
does not run wheel imports, site hooks or homepage requests.

Use binary names only to find candidates. Require equality of the
distribution and Ubuntu source names and of the upstream homepage
host and path. Accept HTTP to HTTPS changes and a trailing slash.
Skip ambiguous URLs, alternatives and already installed libraries.
Only direct `Depends` entries present as native library providers in
the existing Ubuntu index may join the install list. A selected
desktop command remains subject to the usual execution controls.

## Alternatives considered

- A table of bindings for individual Python projects: rejected; it is maintenance for each project.
- Importing the wheel, running its site hooks or fetching its homepage to find the library: rejected; the reader runs
  none of the project's code and asks no outside host.

## Consequences

This avoids maintaining bindings for individual Python projects.
Ubuntu may package a different version. Its dependency is runtime
support for the isolated environment, never proof of a project
dependency or vulnerable version. Leave unmatched distributions
unresolved. Log the inferred libraries and lookup failures in
preparation. Keep the normal startup check as the outcome.

## Evidence

- [Comparison and Kiri checks](../../benchmarks/minimum-product/w3.md#native-libraries-for-desktop-wheels)
- [`daodan/core/preparation/desktop_wheels.py`](../../daodan/core/preparation/desktop_wheels.py),
  [`daodan/core/preparation/libraries.py`](../../daodan/core/preparation/libraries.py)
- [`tests/test_preparation_libraries.py`](../../tests/test_preparation_libraries.py)
