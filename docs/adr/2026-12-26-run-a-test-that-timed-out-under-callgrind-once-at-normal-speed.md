# Run a test that timed out under Callgrind once more at normal speed, and keep both outcomes

- **Status:** Accepted
- **Date:** 2026-12-26

## Context

**Example.** Cedar's test starts the shop server and waits five seconds for an answer. Callgrind slows both tens of
times, so the answer comes late and the test fails with `operation timed out`. Read alone, this says that the project
has a broken test. At normal speed the same test passes in half a second.

A longer limit would only move the problem and would hide a server that really hangs. Reporting every failure under
Callgrind as doubtful would hide the real ones. Turning off child recording loses the calls of the server under test.

Two test helpers, in Bottom and in assert_cmd, also read Cargo's runner variable to start a second program. One treats
its contents as the name of an executable. The other splits the words but clears the environment that Valgrind needs.

## Decision

**When.** A failed test runs again only where its own tool says that it ran out of time. CTest has a status for it,
`Timeout`. libtest has none, so the words of a timeout value must be in what that failed test printed
(`TIMED_OUT` in [`callgrind_run.py`](../../daodan/core/dynamic/callgrind_run.py)). The words are those of the standard
library, the C library, Tokio and HTTP's statuses 408 and 504. A project's name, a test's name and the time it took
count for nothing.

**How.** Cargo and CTest start each program through `callgrind_run.py` (`callgrind.recorded`). It runs the program
under Callgrind, then ends what that program left running, then runs each of those tests alone, once, without
Callgrind, in the same container and environment. These second runs together may take as long as the recorded run took.
No limit becomes longer.

**What is kept.** The recorded run stays as it was: its exit code, its totals and its calls. The second outcomes stand
beside it, in the run's `normal_speed`. The gap `recorder_timeouts` names the tests that passed at normal speed and says
that their later calls were not seen. Any other failure, one that fails again included, stays `tests_failed`. When every
failure of a program is explained this way, the program ends with code 0, so that Cargo goes on to the next one.

**Cargo's variable.** The runner starts with `/usr/bin/env -u CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_RUNNER`. The test
process and its children do not inherit Daodan's setting. Callgrind still follows them (`--trace-children=yes`).

**Example.** Two of Cedar's tests fail under Callgrind. The first printed `operation timed out`, runs again and passes.
The second printed `left: 3, right: 4` and does not run again. The person reads one failed test, and one test that
Callgrind made late.

## Alternatives considered

- **Run the whole suite again without the recorder.** It costs the whole time once more and says nothing about which
  failure was a timeout.
- **Run every failed test again.** A test that fails at random would pass the second time, and a real defect would look
  like an effect of the recorder.
- **Optimize the dependencies** (Cargo's `[profile.dev.package."*"] opt-level = 1`). The timeouts of LLDAP go away, but
  the analysis takes half as long again. [Measured and refused](../../benchmarks/recording-time/README.md#result).
- **Retry in Bazel, Make and scripts.** Bazel has its own status and its own retry flag, and no case was measured. Make
  and scripts have no status. Meson has no limit under the recorder (`--timeout-multiplier=0`).

## Consequences

Project code can run twice, for those tests only and inside the same container. A test that changes a file or a database
finds what the recorded run left there. If it then fails, the failure stays in the report. A deadline that a test
reports in words of its own is not recognized: it stays `tests_failed`, as before.

A helper that examines Cargo's runner sees the environment of a direct run. A nested Cargo command also starts without
the variable, while the recorder still follows its processes.

## Evidence

- [Times, second runs and calls on seven projects](../../benchmarks/recording-time/README.md)
- [Runner controls in Kiri](../../benchmarks/module-runtime/README.md#what-recording-changes-in-cargo-tests)
- [The second run and its refusals](../../tests/test_callgrind_run.py)

## Related

- [Observe calls with exact recorders injected through the command's environment](2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)
- [Separate process outcomes from observation coverage](2026-12-22-separate-process-outcomes-from-observation-coverage.md)
