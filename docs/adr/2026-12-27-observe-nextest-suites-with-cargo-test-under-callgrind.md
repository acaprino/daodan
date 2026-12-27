# Observe nextest suites with cargo test under Callgrind

- **Status:** Accepted
- **Date:** 2026-12-27

## Context

Some Rust projects run their tests in the CI with [cargo-nextest](https://nexte.st), whose profiles are in
`.config/nextest.toml`. Daodan recorded no suite there. The packages, the services and the variables of that job reached
no test, and step 7 ran `cargo test` without them.

**Example.** The shop's CI installs `libasound2-dev` and runs `cargo nextest run --profile ci --workspace`. The person
must see that command as the shop's suite, and its tests must run with that package.

nextest is not part of Rust, and the container of the Rust observer has rustc, Cargo and Valgrind alone. nextest starts
the same test programs that `cargo test` builds, one process for each test, and writes its summary on the standard
error. The observer reads the `test result:` line of each program.

## Decision

**What the pre-map says.** A `cargo nextest run` command of a CI step, or of a task that Daodan expands there, is a
`tests` entry of its own. It has the runner `cargo nextest`, the words the project wrote, the profile and the file that
holds it. The steps, the packages, the services and the variables of its job stay bound to it. The file of the profiles
alone is no suite, and neither are `archive`, `list`, `show-config`, `self`, `--version` and `run --no-run`.

**What step 7 runs.** The Rust observer runs the `cargo test` command of the same test programs in place of the suite,
under Callgrind. `as_cargo_test` in [`test_runners.py`](../../daodan/core/test_runners.py) makes it, from the options
that both have: packages, features, targets, `--cargo-profile`, the names of the tests and `--run-ignored`. The run keeps
the place that declares the suite, so it gets what its job prepares. nextest is never started or installed.

**What is not the same is said.** A choice of tests that `cargo test` has not (`-E`, `--partition`, the profile's
`default-filter`, a toolchain) gives the gap `test_selection_widened`: more tests can run than in the CI. A suite that no
`cargo test` command runs, such as one from an archive, is a `runner_not_observed` gap.

**Example.** The shop's step runs `cargo nextest run --profile ci -p cart -E 'not test(slow)'`. The App shows that
command. Daodan runs `cargo test -p cart --tests --no-fail-fast`, and the gap says that the slow tests can run too.

## Alternatives considered

- **Install nextest in the container.** It is one more program to pin and follow. It would also start Valgrind once for
  each test, where `cargo test` starts it once for each program, and its results would need a reader of their own.
- **Write `cargo test` in the pre-map.** The person would read a command that the project does not have.
- **Leave the suite to the model.** The packages and variables of its job would stay without a suite.

## Consequences

The settings of a profile (retries, timeouts, threads, overrides) do not apply to the observed run. nextest runs each
test in a process of its own, and `cargo test` runs the tests of a program in one: a test that needs that isolation can
fail here and pass in the CI.

The suite takes the place of Cargo's convention at its folder. nextest runs no documentation example, so those run only
where the project asks for them.

**Example.** The shop's step runs `cargo nextest run --workspace` and then `cargo test --doc`. Both are suites, and both
run. Without the second line, the examples in the shop's documentation do not run.

Two suites that build and run the same programs, such as the same command with two profiles, run once. A gap says so.

## Evidence

- [Suites, profiles, commands and gaps](../../tests/test_cargo_nextest.py), on the shapes of Halloy, Neovide, Atuin and
  ratatui
- [Support by version](../upstream-gaps.md#toolchains-and-build-tools). No nextest suite has run in Kiri yet.

## Related

- [Take programmatic commands from four sources](2026-12-18-take-programmatic-commands-from-four-sources.md)
- [Verify only selected suites before an application starts](2026-12-21-verify-only-selected-suites-before-application-starts.md)
- [Run a test that timed out under Callgrind once more at normal speed](2026-12-26-run-a-test-that-timed-out-under-callgrind-once-at-normal-speed.md)
