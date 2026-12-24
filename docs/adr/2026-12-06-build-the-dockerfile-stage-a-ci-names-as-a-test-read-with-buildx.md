# Build the Dockerfile stage a CI names as a test, read with Buildx's own `build` command

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

Many projects run their tests inside a Dockerfile stage and build that stage by name. The rule written before the
measurement: code enters only if at least 6 of 10 sample repositories (the first public results of a code search for
`"AS test" filename:Dockerfile` whose stage runs tests) declare the stage as a build target in a file Daodan reads,
and never through a rule on a stage's name. Result: 7 of 10 (3 Compose `build.target`, 2 `docker/build-push-action`
`target:`, 2 `docker build --target` in a CI step). Step 7 already built a Compose `build.target` with the start. A
first reading proposed no code for a CI step's stage: reading a `docker build` command needs Buildx's flag set, a new
dependency, for a build that observes no call. The owner approved Buildx's own `build` command as the reader the same
day.

## Decision

- A `docker` command in a CI step is read by Buildx's own `build` command, with its flags and the aliases it declares
  (`github.com/docker/buildx`, pinned in `premap/dockerfile.py` `BUILDX`, built into Daodan's helper
  `premap/dockerfile_stages.go --cli`). A `docker/build-push-action` step counts as the `docker buildx build` it runs
  (`premap/renovate.py` `BUILD_ACTION`).
- A stage built with `--target` is a `tests` entry with runner `buildkit`. Step 7 builds it as the CI does
  (`runner.stage_tests`, `container.build_image`, in the rootless BuildKit daemon of [Run the rootless BuildKit daemon unconfined, as a documented exception](2026-11-30-run-the-rootless-buildkit-daemon-unconfined-as-a-documented-exception.md)) and removes the image:
  `passed` where the build ends, `failed` with a `tests_failed` gap at the failing `RUN`, `not_started` while an
  approval is pending (`tests_not_started` when it cannot start).
- Not read: a command with a word the shell or the CI computes (`$VAR`, `${{ }}`), global `docker` options before the
  command (`docker --context x build`), and a context that is not a folder of the copy (a URL, `-`).

## Alternatives considered

- No code for a CI step's stage: Step 7's product is observed calls, and the stage adds none; set aside once the owner
  approved Buildx as the reader.
- A rule on the stage's name, such as `test`: excluded by the rule written before the measurement.

## Consequences

- The stage's `RUN` runs the tests without a recorder: it gives an outcome, no observed call. Calls stay with the
  observer of the module's language.
- Measured on Modal on 2026-12-06, two stages failed. `oetiker/znapzend`'s `test` stage downloads from CPAN over
  HTTP on port 80, and the measure has it refused (`host_denied` `www.cpan.org`). A host at port 80 asks like any
  other ([Make the run's proxy the transparent gateway of its network](2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md)), and the stage was not measured with
  the host allowed. `baloise/gitopscli` mounts `.git` in a `RUN`, which Daodan's copy does not carry
  (`"/.git": not found`): that stays a gap.
- The base-image registries a stage asks for go through the normal network approval.

## Evidence

- [`benchmarks/tool-coverage/results/buildkit-test-stages.json`](../../benchmarks/tool-coverage/results/buildkit-test-stages.json):
  question, rule, rows and the owner's approval
- [`benchmarks/tool-coverage/results/buildkit-ci-stages.json`](../../benchmarks/tool-coverage/results/buildkit-ci-stages.json):
  `mrc-ide/covid-sim` and `BretFisher/docker-ci-automation`, stages built and passed
- [BuildKit (Dockerfile)](../reference/build-tools/buildkit.md), «Limits and known gaps» (`tests_failed`, `tests_not_started`)
- [`tests/test_codebase_map_premap_dockerfile.py`](../../tests/test_codebase_map_premap_dockerfile.py),
  [`tests/test_codebase_map_dynamic.py`](../../tests/test_codebase_map_dynamic.py)

## Related

- [Run the rootless BuildKit daemon unconfined, as a documented exception](2026-11-30-run-the-rootless-buildkit-daemon-unconfined-as-a-documented-exception.md)
- [Observe calls with exact recorders injected through the command's environment](2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)
