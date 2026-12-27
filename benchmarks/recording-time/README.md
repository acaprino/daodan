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
hosted `windows-2025`, through the observer the product uses. An arm changes one thing. Since `db3575d9` every container
gets 4 CPUs and 6 GB, by the setting a person has for it (`commands.set_memory_gb`), and the receipt says what it got.
The receipts of `db3575d9` itself have only the memory. The 4 CPUs of those rows are what that setting always gives, and
its jobs ended red for the missing number, after every arm had run.

| Arm | What changes |
| --- | --- |
| `plain` | No recorder: the program that would start Valgrind is `env` |
| `recorded` | Nothing: the product |
| `dependencies` | Cargo's documented `[profile.dev.package."*"] opt-level = 1`: only the packages outside the workspace are optimized |
| `incremental` | Cargo's documented `CARGO_INCREMENTAL=0`: no incremental state is written for a build made once |
| `fair` | Valgrind's `--fair-sched=try`: its threads take turns in order |
| `serial` | libtest's documented `RUST_TEST_THREADS=1`: Valgrind runs one thread at a time, so tests at once only share it |
| `nameless` | Callgrind without the symbols of the dynamic linker |

The observer's time is the sum of these.

- **Preparing** is all that is neither the command nor the reading: the tools, the dependencies, the copies.
- **Compiling** goes from the command's start to its first test program's, by the receipts of `callgrind_run.py`. The
  rows of `d5560c87` had no such receipts: there it is the time in Cargo's `Finished` line or, for CTest, the command
  less its `Total Test time`.
- **Running** is what the command did after that, the build of the documentation tests included, less the next phase.
- **Again** is what goes into the second runs at normal speed, and before them into ending what the recorded programs
  left running.
- **Reading** is `callgrind_sites.py`, timed by the container's clock.

**Calls** are the pairs of a call site and a callee the observer returns.

```sh
gh workflow run windows-containers.yml --ref develop -f 'tests=tests/test_recording_time.py -k "lldap and plain"'
```

**Example.** The shop's `cargo test` takes 10 seconds to compile and 5 to run. Under Callgrind it still takes 10 to
compile, then 150 to run, and 40 more go into reading what was recorded. A faster compiler would not help much there. A
faster reader would.

## Decision rule

Written on 26 December 2026, before the first run. What was added later is marked *(added)*, with what made it necessary.

**The panel.** LLDAP (`cargo test --workspace --no-fail-fast`), five of whose tests time out under Callgrind (R-0012 in
the [register](../../docs/plans/prodotto-minimo/ciclo/registro.json)), has the servers its tests start. Four more
projects keep the choice from fitting it: ripgrep (a process per test), Bottom (a terminal program), Axum (asynchronous
code) and Indicatif (a small library). TinyXML2 and zlib do the same for C and C++ under CTest.

**When a failure is an identified timeout.** The tool says it, in one of these forms.

- CTest gives the test the status `***Timeout`.
- libtest has no such status. The failed test's own output, the part libtest prints under `---- <name> stdout ----`,
  holds the words of a timeout value: `timed out` or `TimedOut` (the standard library's `io::ErrorKind::TimedOut` and
  `mpsc::RecvTimeoutError`, the C library's `ETIMEDOUT`, reqwest), `deadline has elapsed` or `Elapsed(())` (Tokio).
- *(added)* A channel's error, as the standard library's `unwrap` prints it: `` `Err` value: Timeout ``. It came from
  writing the [small projects of the proof](../../tests/test_callgrind_run.py) while the runs of the change were going. No
  project of the panel prints it.
- *(added)* HTTP's own two statuses for it, as the `http` crate and reqwest print them: `408 Request Timeout` and `504
  Gateway Timeout` ([RFC 9110](https://www.rfc-editor.org/rfc/rfc9110#section-15.5.9)). In the first run two of LLDAP's
  five failures said `Status(408)`: the server gave up on the client, not the client on the server. In the later runs
  all five say `TimedOut`.

*(added)* The words count only in the error the test ended with: the message of its last panic, or the `Error: ` it
returned. A review of the first form of the rule, which read all that the failed test had printed, found real failures it
would have run again: a test that logs a retry after `timed out` and then fails for a wrong total, and an assertion that
wants a timeout and does not get one. An assertion that Rust words (`assertion ... failed`) never counts.

*(added)* A second review narrowed it twice more. `timed out` counts where a value prints it: at the start of a line,
after a colon, or as `operation timed out` and `connection timed out`. So an `assert!` with a message such as `the
payment should have timed out` is not read as a timeout. One whose message holds a value's own words still is: libtest
prints nothing that tells the two apart. Where Rust closes the message with its note or a backtrace, all its lines
count. Elsewhere only the first line does, with the causes listed under it: Rust writes the note once for each program,
so below a later message is the test's own log.

*(added)* Before the second run, what the recorded program left running is ended. LLDAP's tests start a server and
do not stop it when they fail early. It still held the ports in the first run: `Address already in use`.

Anything else is not: an assertion that gave up waiting without one of these words, a wrong value, a crash, a test
stopped by the memory limit. The project's name, its test names and the time a test took say nothing.

**When an optimization enters.** All of these hold.

1. The sum of the observer's time over the Rust panel (or the C and C++ one) falls by at least 10%.
2. No project of the panel gets slower by more than 10% and 30 seconds together.
3. No test that passed under the recorder fails.
4. Every call of `recorded` is still there, but those that also differ between two runs of `recorded`.

*(added)* Two arms are compared only when they ran in the same job, in containers of the same shape. The hosted machines
are not alike: one test program of LLDAP took 147 seconds on one and 289 on another. And in one job the arm that came
second got less: a run's CPUs and memory follow what is free as it starts, and WSL gives back slowly what the arm before
used. The pairs measured before the shape was fixed decide nothing on time and were repeated. Their calls only show how
much two runs differ. Of these runs the results file has those of `d5560c87` alone.

*(added)* The time compared is the command and the reading: the first arm of a job also pays for the engine and the images.

A faster reader has a stricter rule: from the same traces it writes the same bytes. *(added)* It takes the place of the
first two points.

*(added)* The reader built after the first runs asks Callgrind for another form of trace, so no trace is read by both.
Its rule is then the calls: every call `recorded` had before the change is still there, but those that differ between two
runs of one revision.

**What is refused from the start.** A longer limit for a run or a test, running at the same time test programs that
Cargo runs one after the other, and leaving child processes unrecorded
([measured](../module-runtime/README.md#what-recording-changes-in-cargo-tests): 389 call sites lost on LLDAP's server
tests).

### Calls through a linkage table

Written on 26 December 2026, before the correction it judges and before any run of it.

A C or C++ program calls a function of a shared library through a small piece of code, a stub, that jumps to the
function. GCC on Ubuntu puts the stubs in a section of their own, `.plt.sec`. Callgrind knows the older `.plt` alone,
which it skips, so here it writes two calls: one to a stub with no object and no name, and one from the stub to the
function. Daodan read only the first.

**When a call goes on to the function.** The trace itself has to say all of this. In every other case the call stays as
it was, external and with an address for a name.

1. Callgrind gives what was called neither an object nor a name.
2. It was left as many times as it was entered, always from one instruction and to one function.
3. No instruction of it after that one ever ran: it jumped there and nothing came back to it. A function that calls
   another one and returns runs at least its own return.

The dynamic linker's resolver (`_dl_runtime_resolve`, the name Callgrind itself looks for) is never what was called.

*(added)* A review of the first form of the reader, while its first runs were going, made three points more exact.

- "After that one" is the instruction that follows in memory, the one a call comes back to. The first form wanted the jump
  to be the function's last instruction. So it left out a stub that jumps to another stub at a lower address, as happens
  with a program linked with `-no-pie`.
- The trace has to hold all the function did, in one place. Callgrind can write a function in two, and a trace can be cut.
- Without the symbols of the dynamic linker the resolver has no name. A call that would go to it stays as it was.

*(added)* A second review, after the runs of `d2b0237f` and before those of the form it led to, found two rare traces.

- Code made as the program runs can work and then jump to a function: a comparator that loops and ends in `memcmp` was
  taken for a stub. So one more thing is asked: it ran four instructions at most. A stub has two, and the stub of another
  object it can jump to has two more.
- A function of a library in a section of its own has a name and no object. The points above hold for a call that goes to
  one, and the reader left it at the stub. Now it goes on to the name.

**What enters.** All of these hold.

1. On TinyXML2 and zlib every call site and callee of the version before is still there, but the callees with no object.
2. No callee without an object is left there.
3. No test changes its outcome.
4. ripgrep and Indicatif keep the same calls, and Axum too but for those that differ between two runs of one revision.
5. The command and the reading of ripgrep, the panel's project with the most processes, take at most 5% longer than in
   the arm `nameless` of the same job.

The symbols of the dynamic linker, one more download, enter only if `nameless` loses calls that `recorded` has.

*(added)* The tests run without them too. A host may reach neither of the two sites that have them, and a package of the
project's CI may bring another version of the C library. The calls that then have no function are counted in a gap, and no
test runs again for that.

**What is refused from the start.**

- `LD_BIND_NOW=1` makes the dynamic linker find every function before the program starts, so its resolver never runs.
  It also changes what the program does: a plugin that needs a function nobody defines, and never calls it, loads
  without the variable and not with it. A recorder must not break a test.
- Callgrind's `--fn-skip=0x*` skips what has an address for a name. It cannot tell a stub from a function of a library
  without symbols, and the calls to those would be gone: 198 in ripgrep, 415 in LLDAP and 568 in Axum.
- Callgrind's `--separate-callers2=0x*` keeps apart the callers of each function without a name, the resolver included.
  On a Python 3 program that compresses a list the trace is 2.3 times as large and the run takes 17% longer.

## Result

**Example.** The shop's five slow tests fail because Callgrind makes its server late. Before, the person read five broken
tests. Now each has run once more at normal speed and passed: the person reads that Callgrind made them late, and still
has the calls seen until then.

Measured on 26 December 2026 with Rust 1.91.0 for LLDAP, its own, and 1.101.0 for the other four. Each line of
[`results/2026-12-26.jsonl`](results/2026-12-26.jsonl) is one arm, with the number of its run on GitHub Actions.

### Before and after

`d5560c87` is the product before this work, `4dbf0ff8` after it. The failures and the calls compare. The reading does
only roughly, since it runs on the machine of its job: one reader took 15 seconds on LLDAP in one job and 31 in another.
A fall to an eighth is far more than that. The time of a whole command does not compare: the first runs had no fixed
shape, and each job gets another machine. The same 142 tests of LLDAP, which no change here touches, took 243 seconds in
one job and 393 in another.

| Project | Tests before | Tests after | Calls before | Calls after | Reading before | Reading after |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| LLDAP | 175 run, 5 failed | 175 run, 5 failed and passed at normal speed | 4,928 | 5,290 | 38 s | 3 s |
| ripgrep | 1,389 run | 1,389 run | 12,972 | 12,972 | 110 s | 14 s |
| Bottom | 68 run | 68 run | 0 | 1,643 | 4 s | 2 s |
| Axum | 416 run, 1 failed | 591 run, 1 failed and passed at normal speed | 7,770 | 7,781 | 19 s | 3 s |
| Indicatif | 90 run | 90 run | 1,189 | 1,189 | 2 s | under 1 s |
| TinyXML2 | 1 run | 1 run | 2,115 | 2,115 | 1 s | under 1 s |
| zlib | 2 run | 2 run | 319 | 319 | under 1 s | under 1 s |

- **The five failures of LLDAP and the one of Axum were the recorder's.** Each passes at normal speed. Before, Axum's
  failure also stopped Cargo there: 175 of its 591 tests never ran.
- **Reading the traces takes an eighth of the time it took.** On the five Rust projects it falls from 173 seconds to 22.
  ripgrep, Indicatif, TinyXML2 and zlib keep every call. LLDAP lacks two calls it had and Axum three to six, all of
  tests that stop at their timeout. The new reader sees each of them where those tests do not run out of time: LLDAP's
  under `dependencies`, Axum's under `serial`.
- **LLDAP as a whole takes about 45 seconds more**, out of 13 minutes. The second runs, and ending what the first ones
  left, take 78 seconds. The faster reading gives 35 back. On the panel the reading saves 11% of the time, and the
  second runs add 6%: half of the saving.
- **The weights change with the project.** On the five Rust projects at `db3575d9` compiling takes 29% of the command
  and the reading, the tests under Callgrind 64%, the second runs 5% and the reading 1%. Compiling is 5% of ripgrep and
  78% of Bottom.
- **LLDAP has 362 calls more.** Its late tests fail before they can end their server. Daodan now ends it before the
  second runs, and Callgrind writes its trace first: 364 calls are new. Two are gone: only in the first run did two
  tests get as far as reading the status `408`.
- **Bottom had no calls.** Its tests kill the program they start, and the reader stopped at the first half-written
  trace. It now takes the whole lines of each. About half of Bottom's 73 programs end that way, and their other calls
  are still not seen.

### The four options

The seconds of the command and the reading, in containers of 4 CPUs and 6 GB, at `db3575d9`. LLDAP needed two jobs, so
its arms compare with the `recorded` beside them.

| Project | `plain` | `recorded` | `dependencies` | `incremental` | `fair` | `serial` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LLDAP, first job | 224 | 789 | 586 | 753 | | |
| LLDAP, second job | | 767 | | | 749 | 738 |
| ripgrep | 28 | 433 | 259 | 404 | 417 | 724 |
| Bottom | 185 | 225 | 159 | 200 | 197 | 302 |
| Axum | 88 | 129 | 202 | 125 | 131 | 184 |
| Indicatif | 15 | 19 | 42 | 17 | 19 | 22 |
| **The panel against `recorded`** | | | −22% | −6% | −4% | +25% |

TinyXML2 (7 seconds) and zlib (4) take the same time with `fair`, the one option they have.

None enters.

- **`dependencies`** passes the first point and fails the second and the fourth. Axum takes 73 seconds more (57%),
  because its compilation goes from 61 to 145. On LLDAP four calls to the standard library are gone, three of `try_into`
  and one of a `?`. In LLDAP, ripgrep, Axum and Bottom 85 calls name another package for the same function. It is also
  the only option under which LLDAP has no timeout, and there it sees 397 calls that `recorded` does not. What is
  missing is a way to know before the run how much the compilation grows and how much the tests save
  ([open](../module-runtime/priorities.md#open-after-later-runs)).
- **`incremental`** and **`fair`** fail the first point.
- **`serial`** fails the first two. The tests of ripgrep and Bottom each start a program, and these programs no longer run
  side by side.

### Calls to a project's own shared library

**Example.** The shop's test calls `price_total` in the shop's library. Before, the map had a call to an address outside
the project. Now it has a call to `price_total`, in `price.c`.

`067bfc3a` is the product with the [rule above](#calls-through-a-linkage-table), `4dbf0ff8` the one before it. `239c4794` and
`d2b0237f` in the results are its earlier forms, with the same calls in all these projects.

| Project | Calls before | Calls after | No object before | No object after | To the project's functions before | After |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| zlib | 319 | 296 | 195 | 0 | 124 | 231 |
| TinyXML2 | 2,115 | 2,115 | 92 | 0 | 2,023 | 2,023 |

It enters. Point by point:

1. Every call site of both projects is still there, 285 in zlib and 1,780 in TinyXML2. So is every callee that had an
   object. zlib has 23 calls fewer because its test program is built twice, as `example` and `example64`, and a stub can
   have another address in each: one call to one function was then counted twice.
2. No callee without an object is left. In zlib 107 calls more reach the project's functions and 65 reach the C library.
   All 92 of TinyXML2 reach the C library.
3. The tests pass as before.
4. ripgrep keeps its 12,972 calls, Indicatif its 1,189 and Axum its 7,781. LLDAP and Bottom were not measured again.
5. On ripgrep the command and the reading take 304 seconds against the 314 of `nameless`. On `239c4794` it was 526 against
   518, 1.5% more. Both are within the 5%.

The symbols of the dynamic linker enter too. Without them 90 calls of zlib, from 89 call sites, still have no function,
and the gap counts the 89 sites.

A small project of its own (`-k shared_libraries_reach`, in `tests/test_codebase_map_dynamic_clang.py`) has three cases
these two do not: a library that calls another one of the project, a program linked with `-no-pie`, and a library's
function in a section of its own. It runs in three containers.

| What the project's CI installs | What happens |
| --- | --- |
| Nothing | Every call through a stub reaches its function |
| `valgrind`, which brings a newer C library and its symbols | The same: Valgrind finds those symbols by itself |
| `gcc-multilib`, which brings the newer C library alone | Five calls have no function, those the resolver finds at the first call, and the gap counts them |

## Limits

- An `assert!` with a message that holds a timeout value's own words is read as a timeout. It runs again, and a real defect
  that does not show the second time is reported as the recorder's.
- The containers have the least memory the observers accept, 6 GB, and the most CPUs Daodan gives, 4. Without that
  setting a machine with less than 10 GB free gives fewer CPUs. Compiling then takes longer, and the weight of the
  phases changes.
- One run for each arm in a job. The four runs of `recorded` on LLDAP in this shape, each in a job of its own, took 765,
  767, 789 and 1,017 seconds.
- The calls of Bottom change from run to run, since its tests kill the program they start. Five of six runs of
  `recorded` differ by a few percent. The other one has 1,895 and shares only about 1,250 with each of them. So on
  Bottom the fourth point of the rule decides nothing. Axum's change by a few calls.
- The C library chooses some of its functions by the processor, `memcpy` and `strlen` among them. Their names are only in
  its own symbols, which Daodan does not give to Valgrind: the call says `libc.so.6` and an address. They are 19 of TinyXML2's
  calls and 29 of zlib's.
- Two arms that would cost calls or hide failures were never measured: dividing a test program into several processes,
  which breaks tests that share a state, and leaving out the project's `debug-assertions`, which changes what runs.
