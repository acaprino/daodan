# What recording costs, phase by phase

## Question

How much of a native project's test run goes into compiling, into the tests under Callgrind and into reading the
traces? Which failures does the recorder's slowness cause, and what makes the whole shorter with the same calls?

## Component

| Part | Code |
| --- | --- |
| The recorder | `daodan/core/dynamic/callgrind.py`, `callgrind_sites.py` |
| The second run | `daodan/core/dynamic/callgrind_run.py` |
| Its observers | `daodan/core/dynamic/rust.py`, `clang.py` |
| The proof | [`tests/test_recording_time.py`](../../tests/test_recording_time.py), started by [`windows-containers.yml`](../../.github/workflows/windows-containers.yml) |

## Method

Each project is taken at the commit of `examples/<case>/source.json` and its command runs in Daodan's own Kiri on a
hosted `windows-2025`, through the observer the product uses. An arm changes one thing. Every container gets 4 CPUs and
6 GB, by the setting a person has for it (`commands.set_memory_gb`), and the receipt says what it got.

| Arm | What changes |
| --- | --- |
| `plain` | No recorder: the program that would start Valgrind is `env` |
| `recorded` | Nothing: the product |
| `dependencies` | Cargo's documented `[profile.dev.package."*"] opt-level = 1`: only the packages outside the workspace are optimized |
| `incremental` | Cargo's documented `CARGO_INCREMENTAL=0`: no incremental state is written for a build made once |
| `fair` | Valgrind's `--fair-sched=try`: its threads take turns in order |
| `serial` | libtest's documented `RUST_TEST_THREADS=1`: Valgrind runs one thread at a time, so tests at once only share it |

The observer's time is the sum of these.

- **Preparing** is all that is neither the command nor the reading: the tools, the dependencies, the copies.
- **Compiling** goes from the command's start to its first test program's, by the receipts of `callgrind_run.py`.
- **Running** is the rest of the command, the build of the documentation tests included.
- **Again** is the part of it that goes into the second runs at normal speed, and before them into ending what the
  recorded programs left running.
- **Reading** is `callgrind_sites.py`, timed by the container's clock.

**Calls** are the pairs of a call site and a callee the observer returns.

```sh
gh workflow run windows-containers.yml --ref develop -f 'tests=tests/test_recording_time.py -k "lldap and plain"'
```

**Example.** The shop's `cargo test` takes 40 seconds to compile and 5 to run. Under Callgrind it still takes 40 to
compile, then 150 to run, and 30 more go into reading what was recorded. A faster compiler would not help much there. A
faster reader would.

## Decision rule

Written on 26 December 2026, before the first run. What was added later is marked *(added)*, with what made it necessary.

**The panel.** LLDAP (`cargo test --workspace --no-fail-fast`), where R-0012 was seen, has the servers its tests start.
Four more projects keep the choice from fitting it: ripgrep (a process per test), Bottom (a terminal program), Axum
(asynchronous code) and Indicatif (a small library). TinyXML2 and zlib do the same for C and C++ under CTest.

**When a failure is an identified timeout.** The tool says it, in one of these forms.

- CTest gives the test the status `***Timeout`.
- libtest has no such status. The failed test's own output, the part libtest prints under `---- <name> stdout ----`,
  holds the words of a timeout value: `timed out` or `TimedOut` (the standard library's `io::ErrorKind::TimedOut` and
  `mpsc::RecvTimeoutError`, the C library's `ETIMEDOUT`, reqwest), `deadline has elapsed` or `Elapsed(())` (Tokio).
- *(added)* A channel's error, as the standard library's `unwrap` prints it: `` `Err` value: Timeout ``. It came from
  writing the [small projects of the proof](../../tests/test_callgrind_run.py) while the runs of the change were going. No
  project of the panel prints it.
- *(added)* HTTP's own two statuses for it, as the `http` crate and reqwest print them: `408 Request Timeout` and
  `504 Gateway Timeout` ([RFC 9110](https://www.rfc-editor.org/rfc/rfc9110#section-15.5.9)). Two of LLDAP's five
  failures say `Status(408)`: the server gave up on the client, not the client on the server.

*(added)* The words count only in the error the test ended with: the message of its last panic, or the `Error: ` it
returned. A review of the first form of the rule, which read all that the failed test had printed, found real failures it
would have run again: a test that logs a retry after `timed out` and then fails for a wrong total, and an assertion that
wants a timeout and does not get one. An assertion that Rust words (`assertion ... failed`) never counts.

*(added)* A second review narrowed it twice more. `timed out` counts where a value prints it: alone, after a colon, or as
`operation timed out` and `connection timed out`. So an `assert!` with a message such as `the payment should have timed
out` is not read as a timeout. One whose message holds a value's own words still is: libtest prints nothing that tells
the two apart. And only the first line of the message counts, with the causes listed under it: Rust writes its closing
note once for each program, so below a later message is the test's own log.

*(added)* Before the second run, what the recorded program left running is ended. LLDAP's tests start a server and
do not stop it when they fail early. It still held the ports in the first run: `Address already in use`.

Anything else is not: an assertion that gave up waiting without one of these words, a wrong value, a crash, a test
stopped by the memory limit. The project's name, its test names and the time a test took say nothing.

**When an optimization enters.** All of these hold.

1. The sum of the observer's time over the Rust panel (or the C and C++ one) falls by at least 10%.
2. No project of the panel gets slower by more than 10% and 30 seconds together.
3. No test that passed under the recorder fails.
4. Every call of `recorded` is still there, but those that also differ between two runs of `recorded`.

*(added)* Two arms are compared only when they ran in the same job, in containers of the same shape. The hosted machines are
not alike: one test program of LLDAP took 147 seconds on one and 289 on another. And in one job the arm that came second
got less: a run's CPUs and memory follow what is free as it starts, and WSL gives back slowly what the arm before used. The
pairs measured before the shape was fixed decide nothing on time and were repeated. Their calls still count.

*(added)* The time compared is the command and the reading: the first arm of a job also pays for the engine and the images.

A faster reader has a stricter rule in place of the first two points: from the same traces it writes the same bytes.

*(added)* The reader built after the first runs asks Callgrind for another form of trace, so no trace is read by both.
Its rule is then the calls: every call `recorded` had before the change is still there, but those that differ between two
runs of one revision.

**What is refused from the start.** A longer limit for a run or a test, running at the same time test programs that Cargo
runs one after the other, and leaving child processes unrecorded
([measured](../module-runtime/README.md#what-recording-changes-in-cargo-tests): 389 calls lost on LLDAP).

## Result

The first runs are in progress.
