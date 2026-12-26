"""The second run of a test that ran out of time under the recorder (daodan/core/dynamic/callgrind_run.py), with small
programs that print what libtest and CTest print. The recorder is `env RECORDED=1`: these programs are slow where it is set."""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from daodan.core.dynamic import callgrind_run

RECORDER = ["/usr/bin/env", "RECORDED=1"]
# A libtest program: what each test does under the recorder and, chosen alone, without it. It counts its own runs.
LIBTEST = """
import os, subprocess, sys, time
SERVER = "import os, signal, sys, time; signal.signal(signal.SIGTERM, lambda *_: (os.remove('lock'), sys.exit()));"
SERVER += "open('lock', 'w').close(); time.sleep(60)"
recorded, alone = "RECORDED" in os.environ, sys.argv[sys.argv.index("--exact") + 1:] if "--exact" in sys.argv else None
with open("runs", "a") as runs:
    runs.write(f"{'recorded' if recorded else 'normal'} {' '.join(sys.argv[1:])}\\n")
tests = {TESTS}
chosen = {name: said for name, said in tests.items() if alone is None or name in alone and said[1] != "gone"}
failed = {name: said[0 if recorded else 1] for name, said in chosen.items() if said[0 if recorded else 1] is not None}
print(f"\\nrunning {len(chosen)} tests", flush=True)
if "hang" in failed.values():
    os.system("sleep 60")
if "leaves" in tests:  # a server the recorded test does not stop, with its lock
    if recorded:
        server = subprocess.Popen([sys.executable, "-c", SERVER], start_new_session=True)
        while not os.path.exists("lock"):
            time.sleep(0.01)
    elif os.path.exists("lock"):
        failed = {name: "Address already in use" for name in chosen}
if failed:
    print("\\nfailures:\\n")
    for name, said in failed.items():
        print(f"---- {name} stdout ----\\n{said}\\n")
    print("\\nfailures:")
    for name in failed:
        print(f"    {name}")
print(f"\\ntest result: {'FAILED' if failed else 'ok'}. {len(chosen) - len(failed)} passed; {len(failed)} failed; 0 ignored")
if "aborts" in tests:
    sys.stdout.flush()
    os.abort()
sys.exit(101 if failed else 0)
"""
LATE = "thread 'main' panicked at src/lib.rs:9:5:\\ncalled `Result::unwrap()` on an `Err` value: Elapsed(())"
WRONG = "thread 'main' panicked at src/lib.rs:9:5:\\nassertion `left == right` failed\\n  left: 3\\n right: 4"


def run(tmp_path: Path, tests: dict, *args: str, least: float = 10, **options):
    """The recorded run of a libtest program with `tests` (`{name: (what fails recorded, what fails alone)}`, None: it
    passes): the exit code, the receipt, the runs the program counted, and what reached the log."""
    program = tmp_path / "shop-1a2b"
    program.write_text(LIBTEST.replace("{TESTS}", repr(tests).replace("\\\\n", "\\n")), encoding="utf-8")
    start = ("import sys; sys.path.insert(0, sys.argv.pop(1)); import callgrind_run as it; it.LEAST = float(sys.argv.pop(1));"
             "raise SystemExit(it.main(sys.argv[1:]))")
    words = [sys.executable, "-I", "-c", start, str(Path(callgrind_run.__file__).parent), str(least), "libtest",
             str(tmp_path / "again.jsonl"), str(len(RECORDER)), *RECORDER, sys.executable, str(program), *args]
    with open(tmp_path / "tests.log", "ab") as log:
        done = subprocess.run(words, cwd=tmp_path, **{"stdout": log, "stderr": log, **options})
    receipts = [json.loads(line) for line in (tmp_path / "again.jsonl").read_text(encoding="utf-8").splitlines()]
    return (done.returncode, receipts, (tmp_path / "runs").read_text(encoding="utf-8").splitlines(),
            (tmp_path / "tests.log").read_text(encoding="utf-8"))


def states(receipt: dict) -> dict:
    return {test["test"]: test["state"] for test in receipt["again"]}


def test_a_test_that_ran_out_of_time_runs_once_more_alone_and_the_recorded_run_stays_as_it_was(tmp_path):
    code, [receipt], runs, log = run(tmp_path, {"cart::pays": (LATE, None), "cart::adds": (None, None)}, "--test-threads=2")
    assert code == 0  # nothing failed that the recorder does not explain: Cargo goes on to the next program
    assert (receipt["exit_code"], receipt["failed"], states(receipt)) == (101, 1, {"cart::pays": "passed"})
    assert runs == ["recorded --test-threads=2", "normal --test-threads=2 --exact cart::pays"]
    assert "test result: FAILED. 1 passed; 1 failed" in log and "test result: ok" not in log
    assert "test result: ok. 1 passed" in (tmp_path / "again.jsonl.log").read_text(encoding="utf-8")


@pytest.mark.parametrize("tests, again", [
    # an error beside a timeout: only the timeout runs again, and the program still fails
    ({"pays": (LATE, None), "adds": (WRONG, None)}, {"pays": "passed"}),
    # out of time at normal speed too: the project's own failure
    ({"pays": (LATE, LATE)}, {"pays": "failed"}),
    # out of time under the recorder, wrong without it
    ({"pays": (LATE, WRONG)}, {"pays": "failed"}),
    # the second run ends well and has run no test
    ({"pays": (LATE, "gone")}, {"pays": "failed"}),
])
def test_a_failure_the_recorder_does_not_explain_keeps_the_exit_code(tmp_path, tests, again):
    code, [receipt], runs, _log = run(tmp_path, tests)
    assert (code, receipt["exit_code"], receipt["failed"], states(receipt)) == (101, 101, len(tests), again)
    assert len(runs) == 1 + len(again)


def test_a_crash_after_a_timeout_stays_a_crash(tmp_path):
    code, [receipt], runs, _log = run(tmp_path, {"pays": (LATE, None), "aborts": (None, None)})
    assert (code, receipt["exit_code"], len(runs)) == (-signal.SIGABRT, -signal.SIGABRT, 1) and "again" not in receipt


def test_an_error_with_no_timeout_runs_nothing_again(tmp_path):
    code, [receipt], runs, _log = run(tmp_path, {"times_out": (WRONG, None)})  # its name is no evidence
    assert code == 101 and runs == ["recorded "] and "again" not in receipt


def test_a_program_that_passes_leaves_its_time_alone(tmp_path):
    code, [receipt], runs, _log = run(tmp_path, {"adds": (None, WRONG)})
    assert code == 0 and runs == ["recorded "]
    assert set(receipt) == {"program", "at", "seconds", "exit_code"}


def test_the_second_runs_share_the_time_of_the_recorded_one(tmp_path):
    began = time.monotonic()
    code, [receipt], runs, _log = run(tmp_path, {"pays": (LATE, "hang"), "ships": (LATE, None)}, least=1)
    assert time.monotonic() - began < 30
    assert code == 101 and states(receipt) == {"pays": "timeout", "ships": "not_run"}
    assert [line.split()[0] for line in runs] == ["recorded", "normal"]


def test_what_the_recorded_program_left_running_is_ended_before_the_second_run(tmp_path):
    """A test that panics before its fixture is whole never stops the server it started, which keeps its port."""
    code, [receipt], _runs, _log = run(tmp_path, {"leaves": (LATE, None)})
    assert code == 0 and states(receipt) == {"leaves": "passed"}
    assert not (tmp_path / "lock").exists()  # it had the time to end by itself


def test_what_a_program_with_no_timeout_leaves_running_is_not_touched(tmp_path):
    code, _receipts, _runs, _log = run(tmp_path, {"leaves": (WRONG, None)})
    assert code == 101 and (tmp_path / "lock").exists()
    [server] = running(tmp_path)
    os.kill(server, signal.SIGTERM)


def test_an_output_that_is_no_file_says_nothing_and_runs_nothing_again(tmp_path):
    code, [receipt], runs, _log = run(tmp_path, {"pays": (LATE, None)}, stdout=subprocess.PIPE)
    assert code == 101 and "again" not in receipt and len(runs) == 1


def test_each_program_is_read_from_where_it_starts_in_the_log(tmp_path):
    run(tmp_path, {"pays": (LATE, None)})
    (tmp_path / "runs").unlink()
    code, receipts, runs, _log = run(tmp_path, {"adds": (None, None)})
    assert code == 0 and "again" not in receipts[1] and len(runs) == 1


def test_a_program_a_signal_ended_ends_this_one_the_same_way(tmp_path):
    for sent in (signal.SIGKILL, signal.SIGABRT):
        code = subprocess.run([sys.executable, "-I", callgrind_run.__file__, "libtest", str(tmp_path / "again.jsonl"), "0",
                               sys.executable, "-c", f"import os; os.kill(os.getpid(), {int(sent)})"]).returncode
        assert code == -sent
    assert [json.loads(line)["exit_code"] for line in open(tmp_path / "again.jsonl")] == [-9, -6]


def test_the_program_has_the_environment_and_the_folder_it_would_have(tmp_path):
    said = subprocess.run(["/usr/bin/env", "-i", "SHOP=è", sys.executable, "-I", callgrind_run.__file__, "libtest",
                           str(tmp_path / "again.jsonl"), "0", "/bin/sh", "-c", "tr '\\0' '\\n' < /proc/self/environ; pwd"],
                          cwd=tmp_path, capture_output=True, check=True).stdout.decode()
    # the shell itself adds nothing to what it was given, and Python's own LC_CTYPE is not there
    assert said.splitlines() == ["SHOP=è", str(tmp_path)]


def test_what_a_second_run_started_ends_where_the_whole_run_is_stopped(tmp_path):
    program = tmp_path / "shop-1a2b"
    program.write_text(LIBTEST.replace("{TESTS}", repr({"pays": (LATE, "hang")}).replace("\\\\n", "\\n")), encoding="utf-8")
    with open(tmp_path / "tests.log", "ab") as log:
        started = subprocess.Popen([sys.executable, "-I", callgrind_run.__file__, "libtest", str(tmp_path / "again.jsonl"),
                                    str(len(RECORDER)), *RECORDER, sys.executable, str(program)], cwd=tmp_path, stdout=log)
    until = time.monotonic() + 20
    while not (tmp_path / "again.jsonl.log").is_file() or b"running" not in (tmp_path / "again.jsonl.log").read_bytes():
        assert time.monotonic() < until
        time.sleep(0.05)
    started.terminate()
    assert started.wait(timeout=20) == 128 + signal.SIGTERM
    assert running(tmp_path) == []


def running(folder: Path) -> list[int]:
    """The processes whose working directory is `folder`: those of this test, and of no other that runs beside it."""
    found = []
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:
            if os.readlink(f"/proc/{pid}/cwd") == str(folder.resolve()):
                found.append(int(pid))
        except OSError:  # it has just ended, or it is not ours to read
            continue
    return found


@pytest.mark.parametrize("said, late", [
    ('Err value: Os { code: 110, kind: TimedOut, message: "Connection timed out" }', True),
    ("error sending request: operation timed out", True),
    ("timed out waiting on channel", True),
    ("deadline has elapsed", True),
    ("called `Result::unwrap()` on an `Err` value: Elapsed(())", True),
    ('Auth attempt failed: reqwest::Error { kind: Status(408), url: "http://localhost/login" }', True),
    ("HTTP status server error (504 Gateway Timeout) for url (http://localhost/)", True),
    ("assertion `left == right` failed\n  left: 408\n right: 200", False),  # a status that is compared
    ('reqwest::Error { kind: Status(400), url: "http://localhost/login" }', False),
    ("assertion `left == right` failed", False),
    ("the timeout was 30, expected 40", False),  # a value named so is not one that passed
    ("server not ready after 10 attempts", False),  # it gave up without a timeout's words
    ("Elapsed(5)", False),
    ("killed by signal 9", False),
    ("called `Result::unwrap()` on an `Err` value: Timeout", True),  # RecvTimeoutError
    ("assertion `left == right` failed\n  left: Ok(())\n right: Err(Timeout)", False),  # it wanted a timeout
    ("setting Timeout to 5", False),
])
def test_only_the_words_of_a_timeout_value_say_that_a_libtest_test_ran_out_of_time(said, late):
    text = (f"\nfailures:\n\n---- times_out stdout ----\n{said}\n\n---- other stdout ----\nboom\n\n\nfailures:\n"
            "    other\n    times_out\n\ntest result: FAILED. 0 passed; 2 failed\n")
    assert callgrind_run.libtest(text) == (2, ["times_out"] if late else [])


def test_the_words_of_a_timeout_outside_a_failed_tests_output_say_nothing():
    text = ("test waits ... ok\nWARN request timed out\n\nfailures:\n\n---- adds stdout ----\nboom\n\n\nfailures:\n    adds\n\n"
            "test result: FAILED. 1 passed; 1 failed\n\nerror: timed out\n")
    assert callgrind_run.libtest(text) == (1, [])
    assert callgrind_run.libtest("error: could not compile `shop`: timed out\n") == (0, [])


def test_ctest_says_itself_which_tests_ran_out_of_time():
    text = ("50% tests passed, 2 tests failed out of 4\n\nTotal Test time (real) =   3.01 sec\n\nThe following tests FAILED:\n"
            "\t  2 - cart (slow) (Timeout)                       net\n\t 13 - prices timed out (Failed)\n"
            "Errors while running CTest\n")
    assert callgrind_run.ctest(text) == (2, ["2 cart (slow)"])
    _read, chosen, passed = callgrind_run.RUNNERS["ctest"]
    assert chosen("2 cart (slow)") == ["-I", "2,2"]
    assert passed.search("\n100% tests passed, 0 tests failed out of 1\n")
    assert not passed.search("No tests were found!!!\n")


def test_the_host_loads_every_module_of_the_observers_where_there_is_no_unix_module():
    """Daodan runs on Windows, and `dynamic.observers` imports the programs of the container too."""
    missing = ("fcntl", "grp", "pty", "pwd", "resource", "syslog", "termios", "tty")
    loading = ("import subprocess, sys; sys.modules.update(dict.fromkeys(sys.argv[1:]))\n"  # None: it cannot be imported
               "from daodan.core import dynamic; assert dynamic.observers()")
    ended = subprocess.run([sys.executable, "-c", loading, *missing], cwd=Path(__file__).resolve().parents[1],
                           capture_output=True, text=True)
    assert ended.returncode == 0, ended.stderr
