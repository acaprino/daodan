# Configure Meson projects without downloading wraps

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

A `meson.build` is code. `meson setup` runs it and probes the compilers, so it runs only in Daodan's container
([A01]). A project's subprojects can come from `.wrap` files, which Meson downloads at setup from the hosts each wrap
names. `meson introspect meson.build` reads the build files without configuring.

## Decision

- Every `meson setup` that Daodan runs passes `--wrap-mode nodownload`:
  - the pre-map (`premap/meson.py` `SETUP`, `CROSS`);
  - the preparation (`preparation/meson.py`);
  - the index (`indexers/clang_run.py`);
  - the dynamic step (`dynamic/clang.py`).
- When the pre-map's configure fails, the pre-map falls back to `meson introspect meson.build`, with a
  `model_partial` gap (`premap/meson.py` `read`).
- Meson has no dependency restore: its preparation only configures the build folder
  (`preparation/meson.restores`).

## Alternatives considered

None recorded.

## Consequences

- A project that needs a wrap missing from the checkout configures without it. After the fallback, what the
  configure decides is unknown: dependencies and conditions. The index and the dynamic step may fail to configure
  that project.

## Evidence

- [Meson](../build-tools/meson.md)
- [Tool coverage report](../../benchmarks/tool-coverage/REPORT.md), section 2
- [`tests/test_codebase_map_premap_meson.py`](../../tests/test_codebase_map_premap_meson.py)

## Related

[A01], [A18]
