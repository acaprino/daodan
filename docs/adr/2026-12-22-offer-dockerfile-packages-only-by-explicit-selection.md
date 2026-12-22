# Offer Dockerfile packages only by explicit selection

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

An executable or shared library can be declared solely in a Dockerfile.
BuildKit already reports the command and its source range. A package that
helps build a stage may be irrelevant to the suite running outside that stage.

## Decision

`daodan/core/premap/dockerfile.py` reads literal APT requests from BuildKit
`RUN` instructions in `_apt_offers`. Exec instructions supply the arguments
directly. Shell instructions use the existing Bash grammar for direct
commands. `preparation.system_packages.option` binds the offer to its
contents and build context and retains the file and line. Use the existing
optional installation list. Require a selection before installing anything.

## Alternatives considered

- Installing every stage's packages on the test image mixes incompatible environments.
- Reading raw Dockerfile text duplicates the official frontend and loses instruction boundaries.

## Consequences

The offer carries only literal names. It conveys no approval to run a stage,
add an archive, execute the shell script or infer use by a particular suite.
Computed, conditional and mixed pipeline requests can remain unresolved.

## Evidence

[BuildKit package declarations](../../benchmarks/minimum-product/w3.md#dockerfile-package-declarations)

## Related

[Build a named stage when CI uses it as a test](2026-12-06-build-the-dockerfile-stage-a-ci-names-as-a-test-read-with-buildx.md)
