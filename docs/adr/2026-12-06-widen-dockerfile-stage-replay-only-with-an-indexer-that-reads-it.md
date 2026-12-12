# Widen the Dockerfile stage replay only with an indexer that reads it

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

Some units are built only inside a Dockerfile: their CMake or Go build runs in a `RUN` of a stage, so the indexer
finds no build outside it. `docker_build.plan` reproduces that stage's steps in Daodan's preparation, on the base image
pinned by digest, up to the stage's last `RUN`, where the indexer runs the build, or its own tool in its place. Two
indexers call it: `indexers/clang.py` (CMake) and `indexers/go.py` (`go build` or `go install`). The question was
whether to widen the replay to other build tools.

## Decision

The replay is not widened ahead of need. `plan()` is already generic, since the caller passes the build it replaces,
and it is extended only together with the first indexer that needs it. An instruction the replay cannot reproduce is a
`not_reproduced` gap at the Dockerfile's line, and the stage does not run: `FROM scratch`, an `ARG` without a value, a
`USER` other than root, a heredoc, `COPY --from` or `ADD` of a remote source or an archive, a `RUN` mount other than a
cache or a tmpfs, and a last `RUN` that is not the indexer's build (the full list is in `docker_build`'s docstring).

## Alternatives considered

- Widen the replay to more build tools now: isolation is untouched, since it stays in the container, but without an
  indexer to read the result it gives no index.

## Consequences

- A unit that only a Dockerfile builds with another tool gets no call index from that Dockerfile.
- The replay's limits reach the person as `not_reproduced` gaps with the Dockerfile's line.

## Evidence

- [BuildKit (Dockerfile)](../reference/build-tools/buildkit.md), «Limits and known gaps» (`not_reproduced`)
- [`tests/test_codebase_map_docker_build.py`](../../tests/test_codebase_map_docker_build.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Resolve calls through one evidence model over SCIP indexes from the official compilers](2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md)
