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
hosted `windows-2025`, through the observer the product uses. An arm changes one thing.

| Arm | What changes |
| --- | --- |
| `plain` | No recorder: the program that would start Valgrind is `env` |
| `recorded` | Nothing: the product |
| `dependencies` | Cargo's documented `[profile.dev.package."*"] opt-level = 1`: only the packages outside the workspace are optimized |
| `incremental` | Cargo's documented `CARGO_INCREMENTAL=0`: no incremental state is written for a build made once |
| `fair` | Valgrind's `--fair-sched=try`: its threads take turns in order |
| `serial` | libtest's documented `RUST_TEST_THREADS=1`: Valgrind runs one thread at a time, so tests at once only share it |

- **Compiling** is the time Cargo prints in its `Finished` line, or what CTest's `Total Test time` leaves of the run.
- **Running** is the rest of the run, the build of the documentation tests included.
- **Reading** is `callgrind_sites.py`, timed by the container's clock.
- **Calls** are the pairs of a call site and a callee the observer returns.

```sh
gh workflow run windows-containers.yml --ref develop -f 'tests=tests/test_recording_time.py -k "lldap and plain"'
```

**Example.** The shop's `cargo test` takes 40 seconds to compile and 5 to run. Under Callgrind it still takes 40 to
compile, then 150 to run, and 30 more go into reading what was recorded. A faster compiler would not help much there. A
faster reader would.

## Decision rule

Written on 26 December 2026, before the first run. After the runs of `d5560c87` five
points were added, three of them before any run of the change. They are marked *(added)*, with what made them necessary.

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

*(added)* Before the second run, what the recorded program left running is ended. LLDAP's tests start a server and
do not stop it when they fail early. It still held the ports in the first run: `Address already in use`.

Anything else is not: an assertion that gave up waiting without one of these words, a wrong value, a crash, a test
stopped by the memory limit. The project's name, its test names and the time a test took say nothing.

**When an optimization enters.** All of these hold.

1. The sum of the observer's time over the Rust panel (or the C and C++ one) falls by at least 10%.
2. No project of the panel gets slower by more than 10% and 30 seconds together.
3. No test that passed under the recorder fails.
4. Every call of `recorded` is still there, but those that also differ between two runs of `recorded`.

*(added)* Two arms are compared only when they ran in the same job. The hosted machines are not alike: one test program of
LLDAP took 147 seconds on one and 289 on another. The first runs of `dependencies`, `incremental` and `fair` on LLDAP had a
job each, so they decide nothing and are repeated beside `recorded`. The time compared is the run and the reading: the
first arm of a job also pays for the engine and the images.

A faster reader has a stricter rule in place of the first two points: from the same traces it writes the same bytes.

*(added)* The reader built after the first runs asks Callgrind for another form of trace, so no trace is read by both.
Its rule is then the calls: every call `recorded` had before the change is still there, but those that differ between two
runs of one revision.

**What is refused from the start.** A longer limit for a run or a test, running at the same time test programs that Cargo
runs one after the other, and leaving child processes unrecorded
([measured](../module-runtime/README.md#what-recording-changes-in-cargo-tests): 389 calls lost on LLDAP).

## Result

The first runs are in progress.
