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
`Timeout`. libtest has none, so the words of a timeout value must be in the error the test ended with: the message of
its last panic, or the `Error: ` it returned (`error` and `TIMED_OUT` in
[`callgrind_run.py`](../../daodan/core/dynamic/callgrind_run.py)). The words are those of the standard library, the C
library, Tokio, reqwest and HTTP's statuses 408 and 504. What the test had logged before, the values an assertion
compares, a project's name, a test's name and the time it took count for nothing.

**Example.** Cedar's test logs `connection timed out, trying again`, gets its answer at the second try and then fails:
the total is 3, not 4. The error it ended with is an assertion, so it does not run again and the person reads
`tests_failed`.

**How.** Cargo starts each program through `callgrind_run.py`, and Daodan starts CTest itself through it
(`callgrind.recorded`). It runs the program under Callgrind. Where one of its tests ran out of time, it ends what the
program left running, then runs each of those tests alone, once, without Callgrind, in the same container and
environment. A signal sent to the runner goes on to the program. CTest is given the test's name beside the command's own
words. The second runs of one program together may take as long as its recorded run took, or ten seconds where that was
shorter. They end at least 30 seconds before the limit of the whole run. A test they do not reach stays `tests_failed`.
No limit becomes longer.

**What is kept.** The recorded run's totals (`tests`) and calls stay as they were. The run's `normal_speed` holds, for
each program with a test that ran again, the exit code it had under Callgrind and the outcome of each second run. The
gap `recorder_timeouts` names the tests that passed at normal speed, the first ten where they are more, and says which
calls were not seen. Any other failure, one that fails again included, stays `tests_failed`, and its gap says how the
second runs ended. When every test of a program ran and every failure is explained this way, the runner ends with code 0
in place of the program's own, so that Cargo goes on to the next one. The run's own `exit_code` is the one the command
then ends with.

**Cargo's variable.** The runner starts with `/usr/bin/env -u CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_RUNNER`. The test
process and its children do not inherit Daodan's setting. Callgrind still follows them (`--trace-children=yes`).

**Example.** Two of Cedar's tests fail under Callgrind. The first printed `operation timed out`, runs again and passes.
The second printed `left: 3, right: 4` and does not run again. The person reads in `tests_failed` that the recorded run
had two failures, and that one of them ran out of time and passed alone at normal speed. `recorder_timeouts` names that
one. The other failure is the project's.

## Alternatives considered

- **Run the whole suite again without the recorder.** It costs the whole time once more and says nothing about which
  failure was a timeout.
- **Run every failed test again.** A test that fails at random would pass the second time, and a real defect would look
  like an effect of the recorder.
- **Optimize the dependencies** (Cargo's `[profile.dev.package."*"] opt-level = 1`). LLDAP's timeouts go away and its
  run takes a quarter less, but Axum's takes over half as long again, and some calls are lost or named under another
  package. [Measured and refused as a default](../../benchmarks/recording-time/README.md#result).
- **Retry in Bazel, in Make and in a C or C++ script that starts CTest itself.** Bazel has its own status and its own
  retry flag, and no case was measured. Make has no status. In such a script Valgrind goes before each test and not
  before CTest, so `callgrind_run.py` never reads CTest's list. A script that runs Cargo has the second runs, because
  Cargo reads the runner's variable in any process. Meson has no limit under the recorder (`--timeout-multiplier=0`).

## Consequences

Project code can run twice, for those tests only and inside the same container. Under CTest the fixtures that such a
test needs run again with it. A test that changes a file or a database finds what the recorded run left there. If it
then fails, the failure stays in the report. A deadline that a test reports in words of its own is not recognized: it
stays `tests_failed`, as before.

An `assert!` with a message of its own prints only that message, so its words are read as those of any other error.

**Example.** Cedar's `assert!(sent.is_err(), "no order: operation timed out")` fails for a real defect. The test runs
again. If it fails again, the person reads `tests_failed`. If the defect does not show the second time, the person reads
only `recorder_timeouts`, with the test's name.

A helper that examines Cargo's runner sees the environment of a direct run. A Cargo command that a test starts has no
runner either, and Callgrind does not follow Daodan's Cargo (`--trace-children-skip`). So the calls of the programs that
this Cargo starts are not recorded.

## Evidence

- [Times, second runs and calls on seven projects](../../benchmarks/recording-time/README.md)
- [Runner controls in Kiri](../../benchmarks/module-runtime/README.md#what-recording-changes-in-cargo-tests)
- [The second run and its refusals](../../tests/test_callgrind_run.py)

## Related

- [Observe calls with exact recorders injected through the command's environment](2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)
- [Separate process outcomes from observation coverage](2026-12-22-separate-process-outcomes-from-observation-coverage.md)
