"""One recorded run of a test program and then, once and at normal speed, each of its tests that ran out of time: run by
Python in the container, where the command that starts Valgrind was, never on the host.

    python3 -I callgrind_run.py <runner> <receipts.jsonl> <n> <the n words that start the recorder> <the command...>

Under Callgrind a program is tens of times slower, so a deadline the project wrote can pass for that alone. What the runner
prints says which tests failed and which of them ran out of time (`RUNNERS`). Each of these runs again alone, once, without
the recorder, with the same words, folder and environment. Nothing else runs again: not a wrong value, not a crash, not an
assertion that gave up waiting without saying so. The second runs of one program share the time its recorded run took
(`LEAST` where that is shorter): no limit is longer for them, and a test they do not reach is `not_run`. What the recorded
program left running, a server whose test failed before it stopped it, is ended first (`clear`): it would hold its port,
and it is still slow.

A test ran out of time where its runner's own status says it (CTest's `Timeout`) or, for libtest, which has no such status,
where the words of a timeout value are in what the failed test printed (`TIMED_OUT`). Its name, its seconds and the runner's
exit code say nothing of it.

The recorded run stays as it was: what the second runs print goes beside the receipts (`.log`), and only the first is
recorded. A receipt is `{program, at, seconds, exit_code}` of the recorded run and, where a test of it ran out of time,
`failed`, how many tests failed, and `again`, `{test, state, seconds}` for each that ran again. This program's exit code is
the recorded one's, but 0 where every failure ran out of time and then passed: so Cargo goes on to the next program, as it
does without the recorder, and an exit code other than 0 means a failure that the recorder does not explain.

It counts no CPU and no memory: both runs have the container's, and the variables of `preparation.resources`. A program
killed for its memory ends this one with the same signal, so the runner says it as it would without it.
"""
from __future__ import annotations

import ctypes
import json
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

# Text no grammar reads: the words of a timeout value, as its library prints it for a person and for a developer. "timed out"
# and TimedOut: std's io::ErrorKind::TimedOut and mpsc::RecvTimeoutError, the C library's ETIMEDOUT, reqwest. The unwrap of
# such an error of a channel (std's, crossbeam's) ends with its variant alone, Timeout: read there only. "deadline has
# elapsed" and Elapsed(()): Tokio (tokio/src/time/error.rs). HTTP's own two, 408 Request Timeout and 504 Gateway Timeout
# (RFC 9110, 15.5.9 and 15.6.5): as the http crate prints a status, and in reqwest's Status(<code>).
TIMED_OUT = re.compile(r"\btimed out\b|\bTimedOut\b|`Err` value: Timeout\b|\bdeadline has elapsed\b|\bElapsed\(\(\)\)"
                       r"|\b408 Request Timeout\b|\b504 Gateway Timeout\b|\bStatus\((?:408|504)\b")
# The list CTest ends with, `<number> - <name> (<status>)` (Source/CTest/cmCTestTestHandler.cxx, LogFailedTests).
CTEST = re.compile(r"^\t *(\d+) - (.+) \(([^()]+)\)", re.M)


def libtest(said: str) -> tuple[int, list[str]]:
    """How many tests a libtest program says failed, and the names of those whose own output holds a timeout's words. It ends
    with `failures:`, the output of each failed test after `---- <name> stdout ----`, and a second `failures:` with their
    names (library/test/src/formatters/pretty.rs, write_results)."""
    outputs, found, names = said.rpartition("\nfailures:\n")
    failed = []
    for line in names.splitlines() if found else ():
        if not line.startswith("    "):
            break
        failed.append(line[4:])
    printed, test = {name: [] for name in failed}, None
    for line in outputs.splitlines():
        name = line[5:-12] if line.startswith("---- ") and line.endswith(" stdout ----") else None
        if name in printed:
            test = name
        elif test is not None:
            printed[test].append(line)
    return len(failed), [name for name in failed if TIMED_OUT.search("\n".join(printed[name]))]


def ctest(said: str) -> tuple[int, list[str]]:
    """How many tests CTest says failed, and the number and name of those whose status is `Timeout`."""
    _before, found, listed = said.rpartition("\nThe following tests FAILED:\n")
    failed = CTEST.findall(listed) if found else []
    return len(failed), [f"{number} {name}" for number, name, status in failed if status == "Timeout"]


# Each runner: its reader, the words that choose one test of it, and what it prints when that test ran and passed.
RUNNERS = {
    "libtest": (libtest, lambda test: ["--exact", test], re.compile(r"^test result: ok\. [1-9]\d* passed;", re.M)),
    "ctest": (ctest, lambda test: ["-I", "{0},{0}".format(test.split()[0])],
              re.compile(r"^100% tests passed, 0 tests failed out of [1-9]", re.M)),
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


def clear(sent: signal.Signals) -> None:
    """End what a program that ended left running, its orphans: this program is their parent (`main`). They get `sent`,
    on whose SIGTERM Valgrind still writes what it recorded, and after `ENDING` seconds SIGKILL."""
    end, told = time.monotonic() + ENDING, {}
    while pids := started():
        if time.monotonic() > end:
            sent = signal.SIGKILL
        for pid in pids:
            if told.get(pid) != sent:
                told[pid] = sent
                os.kill(pid, sent)
        try:
            while os.waitpid(-1, os.WNOHANG)[0]:
                pass
        except ChildProcessError:
            return
        time.sleep(0.05)


def once(command: list[str], passed: re.Pattern, seconds: float, log: str) -> dict:
    """`command` once for at most `seconds`: `passed`, `failed`, or `timeout` where it did not end in them."""
    clock = time.monotonic()
    with open(log, "a+b") as stream:
        start = stream.seek(0, os.SEEK_END)
        process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=stream, stderr=stream, env=environment())
        try:
            code = process.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            code = None
        finally:
            process.kill()
            process.wait()
            clear(signal.SIGKILL)
        stream.seek(start)
        ran = passed.search(stream.read(READ).decode("utf-8", "replace"))  # a command can end well and run no test
    return {"state": "timeout" if code is None else "passed" if code == 0 and ran else "failed",
            "seconds": round(time.monotonic() - clock, 1)}


def main(argv: list[str]) -> int:
    runner, receipts, count, *words = argv
    recorder, command = words[:int(count)], words[int(count):]
    read, chosen, passed = RUNNERS[runner]
    about = os.fstat(1)
    start = about.st_size if stat.S_ISREG(about.st_mode) else None
    receipt = {"program": os.path.basename(command[0]), "at": round(time.time(), 1)}
    ctypes.CDLL(None).prctl(PR_SET_CHILD_SUBREAPER, 1, 0, 0, 0)  # an orphan of what runs here gets this parent (`clear`)
    clock = time.monotonic()
    code = subprocess.run([*recorder, *command], close_fds=False, env=environment()).returncode
    receipt.update(seconds=round(time.monotonic() - clock, 1), exit_code=code)
    failed, late = read(printed(start)) if code > 0 else (0, [])
    if late:
        # `timeout` ends the run with SIGTERM: what a second run started is stopped too, in `once`
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(128 + signal.SIGTERM))
        clear(signal.SIGTERM)
        end, again = time.monotonic() + max(receipt["seconds"], LEAST), []
        for test in late:
            left = end - time.monotonic()
            again.append({"test": test, **(once([*command, *chosen(test)], passed, left, f"{receipts}.log") if left > 0
                                           else {"state": "not_run", "seconds": 0})})
        receipt.update(failed=failed, again=again)
        if len(late) == failed and all(test["state"] == "passed" for test in again):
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
