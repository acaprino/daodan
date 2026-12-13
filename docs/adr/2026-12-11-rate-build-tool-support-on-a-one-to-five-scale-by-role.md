# Rate each build tool's support on a 1–5 scale, judging support tools by their role

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

The build-tool cards (`docs/reference/build-tools/`) describe 37 build tools, task runners and package managers that Daodan
integrates. A reader needs one measure of how far each tool goes through the pipeline. The pipeline facts a language
build tool gives are its model (step 4), the call index (step 6), and the restore with observed tests and a started
app (step 7). Some tools have no such role. A task runner has no index of its own, a C/C++ package manager starts
nothing, and a Kubernetes profile tool only renders manifests.

## Decision

Every card states one level, and the index of the cards counts them.

| Level | Meaning |
| --- | --- |
| 5 | End to end: model at step 4, index at step 6, and at step 7 the restore, observed tests and a started app. |
| 4 | Up to step 7, with an outside limit on the step-6 index (Ant and sbt through scip-java; `.zig` and `.clj` with no SCIP indexer). |
| 3 | Model, plus either the restore or the step-6 index. |
| 2 | The tool's own model in the container at step 4, or dedicated scripts only. |
| 1 | Static reading on the host only; the tool's CLI never runs. |

A tool whose role excludes some steps reaches 5 by a definition for that role:

- **Container orchestrator:** model, command box, and build and start in the pod.
- **Task runner:** native model at step 4, static fallback, nodes in the boxes, and real runs of targets or recipes
  at step 7.
- **C/C++ package manager:** manifest reading, `packages` and `package_graphs` at step 4, and an isolated restore
  carried to steps 4, 6 and 7 without breaking step 7's Debug build.
- **Kubernetes profile tool:** full offline rendering at step 4. Ports, workloads, images and artefacts are
  extracted and linked to the graph's modules up to step 8.

Tools known only from a manifest or from stack recognition are listed apart and get no level.

## Alternatives considered

None recorded.

## Consequences

- A 5 for a support tool means its role is fully covered, not that it has a step-6 index.
- No code holds the level. The cards and their index keep it, so a change of capability needs a change to the card.

## Evidence

- [Build tools supported by Daodan](../reference/build-tools/README.md), "Support scale"
- [Tool coverage benchmarks](../../benchmarks/tool-coverage/README.md)

## Related

- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
- [Read deployment profiles offline with their official tools](2026-11-28-read-deployment-profiles-offline-with-their-official-tools.md)
