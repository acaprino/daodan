# Configure Meson projects without downloading wraps

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

A `meson.build` is code. `meson setup` runs it and probes the compilers, so it runs only in Daodan's container
([Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)). A project's subprojects can come from `.wrap` files, which Meson downloads at setup from the hosts each wrap
names. `meson introspect meson.build` reads the build files without configuring.

## Decision

- Every `meson setup` that Daodan runs passes `--wrap-mode nodownload`:
  - the pre-map (`premap/meson.py` `SETUP`, `CROSS`);
  - the preparation (`preparation/meson.py`);
  - the index (`indexers/clang_run.py`);
  - the dynamic step (`dynamic/clang.py`).
- When the pre-map's configure fails, the pre-map falls back to `meson introspect meson.build`, with a
  `model_partial` gap (`premap/meson.py` `read`).
- Meson has no dependency restore: its preparation configures the build folder (`preparation/meson.restores`) and
  downloads no subproject. What the
  [installation of a program with a window](2026-12-27-install-a-program-with-a-window-before-it-starts.md) needs comes
  from Ubuntu.

## Alternatives considered

None recorded.

## Consequences

- A project that needs a wrap missing from the checkout configures without it. After the fallback, what the
  configure decides is unknown: dependencies and conditions. The index and the dynamic step may fail to configure
  that project.

## Evidence

- [Meson](../reference/build-tools/meson.md)
- [Compiled languages on real projects](../../benchmarks/tool-coverage/compiled-languages.md)
- [`tests/test_codebase_map_premap_meson.py`](../../tests/test_codebase_map_premap_meson.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
