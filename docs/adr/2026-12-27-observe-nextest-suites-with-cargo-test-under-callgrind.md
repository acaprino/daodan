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
holds it. The steps, the packages, the services and the variables of its job stay bound to it. Two suites of a folder
with other features, targets, filters or profiles are two entries. The file of the profiles alone is no suite, and
neither are `archive`, `list`, `show-config`, `self`, `--version` and `run --no-run`. Those commands, and the one that
installs nextest, leave the steps of the job: the container would refuse them.

**Example.** A step of the shop's job runs `cargo nextest --version` and then `./scripts/prepare-db.sh`. Daodan runs the
script alone.

**What step 7 runs.** The Rust observer runs the `cargo test` command of the same test programs in place of the suite,
under Callgrind. `as_cargo_test` in [`test_runners.py`](../../daodan/core/test_runners.py) makes it, from the options
that both have: packages, features, targets, `--cargo-profile`, the names of the tests and `--run-ignored`. The run keeps
the place that declares the suite, so it gets what its job prepares, and the folder in which the CI runs it. nextest is
never started or installed. A suite that runs one test at a time (`-j 1`, `--no-capture`, `NEXTEST_TEST_THREADS`, the
profile's `test-threads`) still does, with `RUST_TEST_THREADS=1`: its tests share something. Any other number is the CI
machine's.

**What is not the same is said.** What `cargo test` has not (`-E`, `--partition`, a toolchain, and the `default-filter`,
`run-extra-args` and `scripts` of the profile) gives the gap `test_selection_widened`: a test can run that the CI leaves
out, or without what the CI prepares for it. A profile that Daodan cannot tell, as the shell chooses it, gives that gap
too. A suite that no `cargo test` command runs, such as one from an archive, is a `runner_not_observed` gap.

**Example.** The shop's step runs `cargo nextest run --profile ci -p cart -E 'not test(slow)'`. The App shows that
command. Daodan runs `cargo test -p cart --tests --no-fail-fast`, and the gap says that the slow tests can run too.

## Alternatives considered

- **Install nextest in the container.** It is one more program to pin and follow. It would also start Valgrind once for
  each test, where `cargo test` starts it once for each program, and its results would need a reader of their own.
- **Write `cargo test` in the pre-map.** The person would read a command that the project does not have.
- **Leave the suite to the model.** The packages and variables of its job would stay without a suite.

## Consequences

The other settings of a profile (retries, timeouts, more than one thread, overrides) do not apply to the observed run.
nextest runs each test in a process of its own, and `cargo test` runs the tests of a program in one: a test that needs
that isolation can fail here and pass in the CI.

The suite takes the place of Cargo's convention at its folder. nextest runs no documentation example, so those run only
where the project asks for them.

**Example.** The shop's step runs `cargo nextest run --workspace` and then `cargo test --doc`. Both are suites, and both
run. Without the second line, the examples in the shop's documentation do not run.

Two suites with different words can become the same `cargo test` command. They run once when their jobs give them the
same packages, steps and variables, and a gap says so. With another setup each runs, as tests can pass in one job alone.
The same words in two jobs of a folder are one suite, that of the first job, as for every other runner.

**Example.** The shop's `unit` job runs `cargo nextest run -E 'not test(db)'`. Its `db` job installs `libpq-dev`, sets
`DATABASE_URL` and runs `cargo nextest run -E 'test(db)'`. Both become `cargo test --tests`, and both run: the tests of
the database can fail in the first run, and have what they need in the second.

A suite whose folder is not its package's (`--manifest-path src-tauri/Cargo.toml` from the root) runs beside Cargo's
convention for that package, and its tests run twice.

## Evidence

- [Suites, profiles, commands and gaps](../../tests/test_cargo_nextest.py), on the steps of Halloy and
  Neovide and the shapes of Atuin, LLDAP and ratatui
- [Support by version](../upstream-gaps.md#toolchains-and-build-tools). On 27 December 2026 the suites of
  [an invented shop](https://github.com/acaprino/daodan/actions/runs/52087441568) and of
  [Neovide](https://github.com/acaprino/daodan/actions/runs/52087443932) ran in Kiri.

## Related

- [Take programmatic commands from four sources](2026-12-18-take-programmatic-commands-from-four-sources.md)
- [Verify only selected suites before an application starts](2026-12-21-verify-only-selected-suites-before-application-starts.md)
- [Run a test that timed out under Callgrind once more at normal speed](2026-12-26-run-a-test-that-timed-out-under-callgrind-once-at-normal-speed.md)
