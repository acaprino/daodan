# Run the analysed project's code only in Daodan's container

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

Daodan analyses projects it does not trust. Building an index, reading a build model, running tests or starting an
app executes the project's code: build scripts, macros, code generators, plugins, configuration files that are code,
install scripts. On the host that code would reach the user's files, credentials and network. The rule was already in
force when the roadmap was last updated on 19 November 2026.

## Decision

The analysed project's code runs only in Daodan's container, never on the host: builds, build scripts, macros,
generators, plugins, configuration that is code, installs with scripts, tests and the app. The rule has no exception,
not even temporary, for a test or as a fallback, and it prevails over every other rule or request. Without a container
the step is a gap with its cause, never a run on the host.

- `container.run_in_container` (`daodan/core/container.py`) is the one execution boundary for steps 4 to 7. Without an
  engine, the `container.Gap` of `unavailable` or `find_engine` becomes a recorded gap result with cause and remedy
  (`declared`); `DAODAN_CONTAINER=off` is a gap at once.
- Every analyzer declares `NEEDS_CONTAINER = True` (`daodan/core/indexers/`).
- On the host Daodan only reads files and runs its own pinned tools. Host programs resolve only from absolute `PATH`
  entries (`tree_scope.program`), never from the project folder.
- Every tool Daodan starts on the host has a test that runs it against a project file which, if executed, would leave a
  mark.
- People follow the same rule: a reference card is written and checked by reading the tracked files at the pinned
  commit, never by running them, and the plugin's roles never run project code.

## Alternatives considered

- Running on the host as a fallback, for a test or temporarily: excluded by the rule itself.

## Consequences

- Where Daodan's container does not run ([Use only Daodan's own pinned Kiri as the container engine](2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)), every step that runs project code ends in a gap; static reading still
  works, and the facts only execution gives (build models, SCIP indexes, runtime observation) are missing.
- Daodan's own host helpers stay outside the project: `indexers/runtime.npm_install` installs only Daodan's pinned
  packages with `--ignore-scripts`, and a test proves it neither reads nor runs a project's `.npmrc`.
- Hardening inside the container is a separate, accepted trade-off ([Accept hardening gaps inside the container perimeter, never at the host boundary](2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md)); the host boundary itself is never relaxed.

## Evidence

- [`AGENTS.md`](../../AGENTS.md), «Regola invalicabile»
- [Container isolation and egress firewall](../architecture/services/container-and-egress.md)
- [`tests/test_codebase_map_host_programs.py`](../../tests/test_codebase_map_host_programs.py),
  [`tests/test_codebase_map_indexers_install.py`](../../tests/test_codebase_map_indexers_install.py),
  [`tests/test_codebase_map_file_formats.py`](../../tests/test_codebase_map_file_formats.py) (traps that leave a mark)

## Related

- [Use only Daodan's own pinned Kiri as the container engine](2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)
- [Start Kiri on Linux as root with `pivot_root` and a `daemon` cgroup leaf](2026-12-08-start-kiri-on-linux-as-root-with-pivot-root-and-a-cgroup-leaf.md)
- [Accept hardening gaps inside the container perimeter, never at the host boundary](2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md)
- [Leave no project file out for its name; mask secrets with Secretlint, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
- [Keep Git and host programs from running code the checkout names](2026-12-11-keep-git-and-host-programs-from-running-code-the-checkout-names.md)
