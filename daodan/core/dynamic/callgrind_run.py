"""One recorded run of a test program and then, once and at normal speed, each of its tests that ran out of time: run by
Python in the container, where the command that starts Valgrind was, never on the host.

    python3 -I callgrind_run.py <until> <runner> <receipts.jsonl> <n> <the n words that start the recorder> <the command...>

Under Callgrind a program is tens of times slower, so a deadline the project wrote can pass for that alone. What the runner
prints says which tests failed and which of them ran out of time (`RUNNERS`). Each of these runs again alone, once, without
the recorder, with the same words, folder and environment. Nothing else runs again: not a wrong value, not a crash, not an
assertion that gave up waiting without saying so. The second runs of one program share the time its recorded run took
(`LEAST` where that is shorter) and end `ENDING` seconds before `until`, when the whole run is stopped (seconds since the
epoch): no limit is longer for them, and a test they do not reach is `not_run`. What the recorded program left running, a
server whose test failed before it stopped it, is ended first (`clear`): it would hold its port, and it is still slow.

A test ran out of time where its runner's own status says it (CTest's `Timeout`) or, for libtest, which has no such status,
where the error it ended with holds the words of a timeout value (`error`, `TIMED_OUT`). Its name, its seconds, the runner's
exit code and what else it printed say nothing of it. Two limits: the words of an `assert!` that has a message of its own
are read as those of any panic, and libtest prints no error of its own for a test under `--nocapture`, nor for a doctest
that is a program by itself, so neither runs again.

The recorded run stays as it was: what the second runs print goes beside the receipts (`.log`), and only the first is
recorded. A receipt is `{program, at, seconds, exit_code, printed}` of the recorded run, `printed` being how many failed
tests libtest's own lines in its output add up to, those of a run that a test started among them. It is left out where
another judges the program: one that reads its output (rustdoc, where a doctest that should panic ends with 101), or one that
sent it the signal it ended with. Where a test ran out of time there are also `failed` and `left`, how many tests failed and
how many its runner did not start, `ending`, the seconds it took to end what the program had left running, and `again`,
`{test, state, seconds}` for each that ran again. This program's exit code is the recorded one's, but 0 where every test ran
and every failure ran out of time and then passed: so Cargo goes on to the next program, as it does without the recorder, and
an exit code other than 0 means a failure that the recorder does not explain.

While it waits it stands for the recorded program: a signal that asks it to end goes on to it, so a script that starts a
server and ends it still does, and it reaps what the tests leave running, as init would. A program that waits for init
itself to be its parent (`getppid() == 1`) does not see it, and SIGKILL, which no program can pass on, ends this one alone.
It counts no CPU and no memory: both runs have the container's, and the variables of `preparation.resources`. A program
killed for its memory ends this one with the same signal, so the runner says it as it would without it.
"""
from __future__ import annotations

import ctypes
import json
import math
import os
import re
import signal
import stat
import subprocess
import sys
import time

READ = 64 * 2**20  # the end of what a program printed: its failures are its last words
LEAST = 10  # seconds: a program that ended sooner under the recorder still leaves its tests the time to start
ENDING = 30  # seconds between the SIGTERM and the SIGKILL of what a program left, as for the whole run (`timeout -k 30`)
PR_SET_CHILD_SUBREAPER = 36  # prctl(2), linux/prctl.h

# Text no grammar reads: a timeout value as its library prints it, for a developer (Debug) and for a person (Display).
# TimedOut, where Debug writes a value (`kind: TimedOut`, `Err(TimedOut)`), and "timed out" alone: std's
# io::ErrorKind::TimedOut and mpsc::RecvTimeoutError. "operation timed out": reqwest. "Connection timed out": the C library's
# ETIMEDOUT. The unwrap of such an error of a channel (std's, crossbeam's) ends with its variant alone, Timeout: read there
# only. "deadline has elapsed" and Elapsed(()): Tokio (tokio/src/time/error.rs). HTTP's own two, 408 Request Timeout and 504
# Gateway Timeout (RFC 9110, 15.5.9 and 15.6.5): as the http crate prints a status, and in reqwest's Status(<code>).
TIMED_OUT = re.compile(r"(?:^ *|[:(\[,] ?)TimedOut\b|(?:^ *|: )timed out\b|\boperation timed out\b|\b[Cc]onnection timed out\b"
                       r"|`Err` value: Timeout\b|\bdeadline has elapsed\b|\bElapsed\(\(\)\)"
                       r"|\b408 Request Timeout\b|\b504 Gateway Timeout\b|\bStatus\((?:408|504)\b", re.M)
# What a libtest program begins and ends with (library/test/src/formatters/pretty.rs, write_run_start and write_run_finish).
RUNNING = re.compile(r"^running (\d+) tests?$", re.M)
RESULT = re.compile(r"^test result: \w+\. (\d+) passed; (\d+) failed; (\d+) ignored; (\d+) measured; ", re.M)
# The lists CTest ends with, `<number> - <name> (<status>)` (Source/CTest/cmCTestTestHandler.cxx, LogDisabledTests and
# LogFailedTests), and the line of each test that ended, `<how many ended>/<of> Test #<number>: <name> ...<status>`
# (cmCTestRunTest.cxx, EndTest).
CTEST = re.compile(r"^\t *(\d+) - (.+) \(([^()]+)\)", re.M)
CTEST_ENDED = re.compile(r"^ *(\d+)/(\d+) Test +#(\d+): .* \.{3,}(?:   |\*\*\*)(Passed|Skipped|Not Run|\w+)", re.M)


def error(said: str) -> str:
    """The error a failed test ended with, in what it printed: the message of its last panic (std/src/panicking.rs), or the
    error it returned (`Error: `, std/src/process.rs, Termination). It goes to std's own note, or to the backtrace. Std says
    the note once for each program: elsewhere it is one line, with the causes anyhow lists under it, since what follows can
    be a log. Empty for an assertion that Rust words, which holds the values it compared or its own source: one can want a
    timeout that did not come."""
    lines = said.splitlines()
    start = next((n for n in reversed(range(len(lines))) if " panicked at " in lines[n] or lines[n].startswith("Error: ")), None)
    if start is None:
        return ""
    _thread, panicked, place = lines[start].partition(" panicked at ")
    # `panicked at <place>:` and the message below it; before Rust 1.73 `panicked at '<message>', <place>`
    message = ([place[1:]] if place.startswith("'") else []) + lines[start + 1:] if panicked else lines[start:]
    if not message or message[0].startswith("assertion "):
        return ""
    end = next((n for n, line in enumerate(message)
                if line.startswith(("note: run with `RUST_BACKTRACE", "stack backtrace:"))), None)
    if end is None:
        end = 1
        if message[1:3] == ["", "Caused by:"]:
            end = next((n for n in range(3, len(message)) if not message[n].startswith("    ")), len(message))
    return "\n".join(message[:end])


def libtest(said: str) -> tuple[int, list[str], int]:
    """How many tests a libtest program says failed, the names of those that ended with a timeout's words, and how many it did
    not start (`--fail-fast`): nothing where it did not come to its end. It ends with `failures:`, the output of each failed
    test after `---- <name> stdout ----`, a second `failures:` with their names, and its counts. A name that a program still
    running wrote into is not among them, but it is counted."""
    counts, running = RESULT.findall(said), RUNNING.search(said)
    if not counts or not running:
        return 0, [], 0
    outputs, found, names = said.rpartition("\nfailures:\n")
    listed = []
    for line in names.splitlines() if found else ():
        if not line.startswith("    "):
            break
        listed.append(line[4:])
    printed, test = {name: [] for name in listed}, None
    for line in outputs.splitlines():
        name = line[5:-12] if line.startswith("---- ") and line.endswith(" stdout ----") else None
        if name in printed:
            test = name
        elif test is not None:
            printed[test].append(line)
    return (int(counts[-1][1]), [name for name in listed if TIMED_OUT.search(error("\n".join(printed[name])))],
            int(running[1]) - sum(map(int, counts[-1])))


def ctest(said: str) -> tuple[int, list[str], int]:
    """How many tests CTest says failed, the number and name of those whose status is `Timeout`, and how many it did not
    start (`--stop-on-failure`): nothing where it did not come to its end. Its own first line that says a test ended comes
    before the output of any test, and its own last words after it: a test can run a CTest too."""
    _before, found, end = said.rpartition(" tests failed out of ")
    first = CTEST_ENDED.search(said)
    if not found or not first:
        return 0, [], 0
    others, _found, listed = end.partition("\nThe following tests FAILED:\n")
    failed = CTEST.findall(listed)
    disabled = sum(status == "Disabled" for _number, _name, status in CTEST.findall(others))  # not among those it counts
    return (len(failed), [f"{number} {name}" for number, name, status in failed if status == "Timeout"],
            int(first[2]) - int(end.split(None, 1)[0]) - disabled)


def libtest_again(said: str, code: int, _test: str) -> str:
    """How the second run of a libtest test ended: a program can end well and run no test, and the one rustdoc makes of a
    crate's doctests (edition 2024) does not read which was asked and runs them all."""
    running = RUNNING.search(said)
    if not running or running[1] != "1":
        return "not_run"
    return "passed" if code == 0 and "\ntest result: ok. 1 passed;" in said else "failed"


def ctest_again(said: str, code: int, test: str) -> str:
    """How the second run of a CTest test ended, by its own line: the tests of its fixtures run with it."""
    status = {number: status for _count, _total, number, status in CTEST_ENDED.findall(said)}.get(test.split()[0], "Skipped")
    return "not_run" if status in ("Skipped", "Not Run") else "passed" if code == 0 and status == "Passed" else "failed"


# Each runner: its reader, the words that choose one test of it, and the reader of its second run. CTest's `-I` counts among
# the tests that the command's own `-L`, `-LE` and `-R` leave, so a test is chosen by its name: the last `-R` holds, and an
# empty `-I` takes the place of the command's.
RUNNERS = {
    "libtest": (libtest, lambda test: ["--exact", test], libtest_again),
    "ctest": (ctest, lambda test: ["-R", f"^{re.escape(test.partition(' ')[2])}$", "-I", ""], ctest_again),
}


def environment() -> dict[bytes, bytes]:
    """The variables this program was given: Python adds `LC_CTYPE` to its own in the C locale (PEP 538)."""
    with open("/proc/self/environ", "rb") as stream:
        return dict(pair.split(b"=", 1) for pair in stream.read().split(b"\0") if b"=" in pair)


def printed(start: int | None) -> str:
    """What reached this program's output after `start`, where that is a file: the observer's log of the run."""
    if start is None:
        return ""
    with open("/proc/self/fd/1", "rb") as stream:
        stream.seek(max(start, os.fstat(stream.fileno()).st_size - READ))
        return stream.read(READ).decode("utf-8", "replace")


def started() -> list[int]:
    """The processes whose parent this program is, by the fourth field of their `stat` (proc(5))."""
    found = []
    for name in filter(str.isdigit, os.listdir("/proc")):
        try:
            with open(f"/proc/{name}/stat", encoding="utf-8", errors="replace") as stream:
                parent = stream.read().rpartition(")")[2].split()[1]  # a program's name can hold spaces and brackets
        except OSError:  # it has just ended
            continue
        if int(parent) == os.getpid():
            found.append(int(name))
    return found


def ended(process: subprocess.Popen, seconds: float = math.inf, asked: list[int] | None = None) -> int | None:
    """The exit code of `process`, None where it did not end in `seconds`. The signals in `asked` go on to it as they come.
    An orphan that ends meanwhile is reaped too: a test that waits for the end of a daemon it started would wait for ever."""
    end, told = time.monotonic() + seconds, 0
    while True:
        pid, status = os.waitpid(-1, os.WNOHANG)
        if pid == process.pid:
            process.returncode = os.waitstatus_to_exitcode(status)
            return process.returncode
        if asked and told < len(asked):
            os.kill(process.pid, asked[told])  # not reaped yet, so the number is still its own
            told += 1
        elif not pid:
            if time.monotonic() > end:
                return None
            time.sleep(0.02)


def clear(seconds: float) -> None:
    """End what a program that ended left running, its orphans: this program is their parent (`main`). They get SIGTERM,
    on which Valgrind still writes what it recorded, and SIGKILL after `seconds`, at once where there are none."""
    end, told = time.monotonic() + seconds, {}
    while pids := started():
        sent = signal.SIGTERM if time.monotonic() < end else signal.SIGKILL
        for pid in pids:
            if told.get(pid) != sent:
                told[pid] = sent
                os.kill(pid, sent)
        try:
            while os.waitpid(-1, os.WNOHANG)[0]:
                pass
        except ChildProcessError:
            return
        time.sleep(0.02)


def once(command: list[str], read, test: str, seconds: float, log: str) -> dict:
    """`test` once, alone, by `command`, for at most `seconds`: how it ended (`read`), or `timeout` where it did not."""
    clock, code = time.monotonic(), None
    with open(log, "a+b") as stream:
        start = stream.seek(0, os.SEEK_END)
        try:
            code = ended(subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=stream, stderr=stream,
                                          env=environment()), seconds)
        finally:
            # what a test that ended left can end by itself, and take its socket or its lock away: the next one needs them
            clear(0 if code is None else max(0, min(ENDING, clock + seconds - time.monotonic())))
        stream.seek(start)
        said = stream.read(READ).decode("utf-8", "replace")
    return {"test": test, "state": "timeout" if code is None else read(said, code, test),
            "seconds": round(time.monotonic() - clock, 1)}


def main(argv: list[str]) -> int:
    until, runner, receipts, count, *words = argv
    recorder, command = words[:int(count)], words[int(count):]
    read, chosen, read_again = RUNNERS[runner]
    about = os.fstat(1)
    start = about.st_size if stat.S_ISREG(about.st_mode) else None
    receipt, asked = {"program": os.path.basename(command[0]), "at": round(time.time(), 1)}, []
    # Named here and not with the module: the host, Windows too, imports it (`dynamic._modules`), and Windows has no SIGHUP.
    stops = [number for number in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM)
             if signal.getsignal(number) is not signal.SIG_IGN]  # the program ignores these too
    for number in stops:
        signal.signal(number, lambda sent, _frame: asked.append(sent))
    ctypes.CDLL(None).prctl(PR_SET_CHILD_SUBREAPER, 1, 0, 0, 0)  # an orphan of what runs here gets this parent
    clock = time.monotonic()
    code = ended(subprocess.Popen([*recorder, *command], close_fds=False, env=environment()), asked=asked)
    now, said = time.monotonic(), printed(start)
    receipt.update(seconds=round(now - clock, 1), exit_code=code)
    if start is not None and not asked:
        receipt["printed"] = sum(int(failed) for _passed, failed, _ignored, _measured in RESULT.findall(said))
    failed, late, left = read(said) if code > 0 and not asked else (0, [], 0)
    if late:
        for number in stops:  # `timeout` ends the run with SIGTERM: what a second run started is stopped too, in `once`
            signal.signal(number, lambda sent, _frame: sys.exit(128 + sent))
        last = now + float(until) - time.time() - ENDING  # the time to write the receipt is kept
        if last > now:  # with no time for a second run, nothing has to make room for it
            clear(min(ENDING, last - now))
        began, again = time.monotonic(), []
        end = min(began + max(receipt["seconds"], LEAST), last)
        for test in late:
            rest = end - time.monotonic()
            again.append(once([*command, *chosen(test)], read_again, test, rest, f"{receipts}.log") if rest > 0
                         else {"test": test, "state": "not_run", "seconds": 0})
        receipt.update(failed=failed, left=left, ending=round(began - now, 1), again=again)
        if not left and len(late) == failed and all(test["state"] == "passed" for test in again):
            code = 0
    with open(receipts, "a", encoding="utf-8") as stream:
        stream.write(json.dumps(receipt) + "\n")
    if code < 0:
        import resource  # Unix only: the host, Windows too, imports every module of this package (`dynamic._modules`)
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))  # the recorded program left its own, if any
        if -code != signal.SIGKILL:
            signal.signal(-code, signal.SIG_DFL)
        os.kill(os.getpid(), -code)
    return code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
