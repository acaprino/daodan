# Build the pre-map from the build tools' own models

- **Status:** Accepted
- **Date:** 2026-11-14

## Context

The pre-map is the project's build model, written by `find_modules` before any analysis: units, workspaces,
toolchains, packages, test, start and build commands, services. It decides which analyses run and gives the first
division into modules, the units the build system itself declares. On 14 November 2026 Daodan built it with its own
code: about 30 manifest readers in `modules.py`, several of them regular expressions (Gradle, `setup.py`, `go.mod`,
Gemfile, CMake, sbt), six separate walks to find manifests, and fixed toolchain versions. A survey of existing tools
found none that gives the pre-map alone: file scanners (Trivy, Syft, component-detection, Renovate) give manifests,
lockfiles and packages but no source sets or units; the tools that do give units (BSP, the Gradle Tooling API, ORT,
Nx) run the build, which is project code.

## Decision

- The owner's rule: Daodan carries no recognition code of its own. Languages, build units, toolchains and frameworks
  come from existing, maintained tools; Daodan's code is a thin adapter over their output, one per source
  (`NAME`, `VERSION`, `RANK` in `daodan/core/premap/`), and only where no tool exists.
- A reader reads files and runs nothing (`run(context)`, on the host). A model source is the build system's own
  command, described as data (`commands(context)`), run only in Daodan's container by the runner the caller supplies
  (`container_runner`), and read back (`read(context, commands, results)`). Without a runner it is `not_run`, never a
  run on the host.
- The join keeps one entry per fact (`IDENTITY`, per facet) with every source that states it. Where sources disagree,
  the value of the higher rank stays (`premap.RANKS`: `model`, `reader`, `scanner`; between equals, the earlier in
  `SOURCES`), and the other is kept in the entry's `conflicts` with its source.
- Dependencies are not resolved by the pre-map: each analyzer's build tool resolves them in the container.
- Interactive callers (`MapService.create_run`, the editor hook) pass `fast_scan=True`: readers only, model sources
  `not_run`, so the map opens at once. The detached pass (`resolve_edges.py --pass`) and `snapshot.py write` run the
  model sources in the container and complete the pre-map.

## Alternatives considered

- Keep the hand-written manifest readers: rejected by the owner's rule.
- One multi-ecosystem tool as the whole pre-map (Trivy, Syft, component-detection, ORT, Nx, BSP): none gives it
  alone; the scanners lack units and source sets, and the others execute the build.

## Consequences

- Without a container every model command is `model_not_run`, and the pre-map holds what the readers state.
- A source's failure is that source's (`source_failed`), not the pre-map's; a fact of a facet outside `IDENTITY`
  fails its source.
- A declared departure remains: build-tool recognition has two owners. `daodan/data/build-tools.json` gates only the
  sources it names; every other source of `premap.SOURCES` looks for its own files on every project (CMake, Meson,
  Bazel, Make, autotools, sbt and .NET among them), against the single recognizer of [Recognize the stack only with the pinned stack-analyser fork, first, from the inventory alone](2026-11-27-recognize-the-stack-only-with-the-stack-analyser-fork-from-the-inventory-alone.md).
- Model commands reach the network only through the egress proxy; an unapproved host waits for approval in the App
  ([Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)).

## Evidence

- [Pre-map tools survey](../research/stack-project-model-tools.md)
- [Step 04 · `find_modules`](../architecture/steps/04-find-modules.md), «Contract departures»
- [Tool coverage benchmarks](../../benchmarks/tool-coverage/README.md)

## Related

- [Recognize the stack only with the pinned stack-analyser fork, first, from the inventory alone](2026-11-27-recognize-the-stack-only-with-the-stack-analyser-fork-from-the-inventory-alone.md)
- [Install the most specific version of each declared toolchain, with mise, in the container](2026-12-12-install-the-most-specific-declared-toolchain-version-with-mise.md)
- [Run the analysis as eight steps with one owner per fact](2026-12-12-run-the-analysis-as-eight-steps-with-one-owner-per-fact.md)
- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)
