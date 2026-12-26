"""The second run of a test that ran out of time under the recorder (daodan/core/dynamic/callgrind_run.py), with small
programs that print what libtest and CTest print. The recorder is `env RECORDED=1`: these programs are slow where it is set."""
from __future__ import annotations

import json
import os
import shutil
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
print(f"\\nrunning {len(chosen)} test{'s' * (len(chosen) != 1)}", flush=True)
if "hang" in failed.values():
    os.system("sleep 60")
if "slow" in chosen:
    time.sleep(2 if recorded else 1)
if "environment" in chosen:
    with open("environment", "a") as kept:
        given = open("/proc/self/environ").read().split("\\0")  # Python adds LC_CTYPE to its own
        kept.write(f"{os.getcwd()} {sorted(set(given) - {'RECORDED=1'})}\\n")
if "daemon" in chosen:  # it waits for the end of a daemon that is no child of its own, as a test of a service does
    shell = subprocess.run("sleep 60 > /dev/null 2>&1 & echo $!", shell=True, capture_output=True, text=True)
    os.kill(int(shell.stdout), 9)
    end = time.monotonic() + 5
    while os.path.exists(f"/proc/{int(shell.stdout)}"):
        if time.monotonic() > end:
            failed = {"daemon": "the daemon never ended"}
            break
        time.sleep(0.01)
if "deaf" in tests and recorded:  # a server that does not end when it is asked to
    subprocess.Popen(["sh", "-c", "trap '' TERM; touch deaf; sleep 60"], start_new_session=True)
    while not os.path.exists("deaf"):
        time.sleep(0.01)
if "leaves" in tests:  # a server the recorded test does not stop, with its lock
    if not os.path.exists("lock") and (recorded or "leaves too" in tests):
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
print(f"\\ntest result: {'FAILED' if failed else 'ok'}. {len(chosen) - len(failed)} passed; {len(failed)} failed; "
      "0 ignored; 0 measured; 0 filtered out; finished in 0.01s")
if "aborts" in tests:
    sys.stdout.flush()
    os.abort()
sys.exit(101 if failed else 0)
"""
LATE = "thread 'main' panicked at src/lib.rs:9:5:\\ncalled `Result::unwrap()` on an `Err` value: Elapsed(())"
WRONG = "thread 'main' panicked at src/lib.rs:9:5:\\nassertion `left == right` failed\\n  left: 3\\n right: 4"


def run(tmp_path: Path, tests: dict, *args: str, least: float = 10, ending: float = 30, until: float = 3600, **options):
    """The recorded run of a libtest program with `tests` (`{name: (what fails recorded, what fails alone)}`, None: it
    passes), stopped `until` seconds from now: the exit code, the receipt, the runs the program counted, and what reached
    the log."""
    program = tmp_path / "shop-1a2b"
    program.write_text(LIBTEST.replace("{TESTS}", repr(tests).replace("\\\\n", "\\n")), encoding="utf-8")
    start = ("import sys; sys.path.insert(0, sys.argv.pop(1)); import callgrind_run as it; it.LEAST = float(sys.argv.pop(1));"
             "it.ENDING = float(sys.argv.pop(1)); raise SystemExit(it.main(sys.argv[1:]))")
    words = [sys.executable, "-I", "-c", start, str(Path(callgrind_run.__file__).parent), str(least), str(ending),
             str(time.time() + until), "libtest", str(tmp_path / "again.jsonl"), str(len(RECORDER)), *RECORDER,
             sys.executable, str(program), *args]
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
    ({"pays": (LATE, "gone")}, {"pays": "not_run"}),
    # the same, after a second run that passed: each is judged by its own words
    ({"pays": (LATE, None), "ships": (LATE, "gone")}, {"pays": "passed", "ships": "not_run"}),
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
    assert set(receipt) == {"program", "at", "seconds", "exit_code", "printed"}


def test_the_second_runs_share_the_time_of_the_recorded_one(tmp_path):
    began = time.monotonic()
    code, [receipt], runs, _log = run(tmp_path, {"pays": (LATE, "hang"), "ships": (LATE, None)}, least=1)
    assert time.monotonic() - began < 30
    assert code == 101 and states(receipt) == {"pays": "timeout", "ships": "not_run"}
    assert [line.split()[0] for line in runs] == ["recorded", "normal"]


def test_the_second_runs_have_the_time_the_recorded_one_took_and_not_a_fixed_one(tmp_path):
    code, [receipt], _runs, _log = run(tmp_path, {"slow": (LATE, None)}, least=0.2)
    assert code == 0 and receipt["seconds"] >= 2 and receipt["again"][0]["seconds"] >= 1


def test_the_second_runs_end_before_the_whole_run_is_stopped_and_the_receipt_is_written(tmp_path):
    """A test CTest stopped after half an hour of the run's hour and that hangs again: what is known of the run is kept."""
    code, [receipt], _runs, _log = run(tmp_path, {"pays": (LATE, "hang"), "ships": (LATE, None)}, ending=1, until=4)
    assert code == 101 and states(receipt) == {"pays": "timeout", "ships": "not_run"}
    assert receipt["again"][0]["seconds"] < 4
    (tmp_path / "again.jsonl").unlink()
    code, [receipt], _runs, _log = run(tmp_path, {"leaves": (LATE, None)}, until=20)  # less than the margin is left
    assert code == 101 and states(receipt) == {"leaves": "not_run"}
    [server] = running(tmp_path)  # nothing runs again, so nothing had to make room for it
    os.kill(server, signal.SIGTERM)


def test_what_a_second_run_leaves_running_has_the_time_to_end_before_the_next(tmp_path):
    """Killed at once, a server would leave its lock, and the next test would find it."""
    code, [receipt], _runs, _log = run(tmp_path, {"leaves": (LATE, None), "leaves too": (LATE, None)})
    assert code == 0 and set(states(receipt).values()) == {"passed"} and not (tmp_path / "lock").exists()


def test_a_second_run_has_the_environment_and_the_folder_of_the_first(tmp_path):
    code, _receipts, _runs, _log = run(tmp_path, {"environment": (LATE, None)}, env={"SHOP": "è", "PATH": os.environ["PATH"]})
    recorded, again = (tmp_path / "environment").read_text(encoding="utf-8").splitlines()
    assert code == 0 and recorded == again and "SHOP" in again and "LC_CTYPE" not in again


def test_the_end_of_an_orphan_is_seen_in_both_runs(tmp_path):
    """The program that waits for the test is the orphan's parent, in place of init: what it does not reap stays there."""
    assert run(tmp_path, {"daemon": (None, None)})[0] == 0
    code, receipts, _runs, _log = run(tmp_path, {"daemon": (LATE, None)})
    assert code == 0 and states(receipts[1]) == {"daemon": "passed"}


def test_what_does_not_end_when_it_is_asked_is_killed_and_its_time_is_in_the_receipt(tmp_path):
    code, [receipt], _runs, _log = run(tmp_path, {"deaf": (LATE, None)}, ending=1)
    assert code == 0 and states(receipt) == {"deaf": "passed"} and 1 <= receipt["ending"] < 20
    assert running(tmp_path) == []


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
    assert code == 101 and not {"again", "printed"} & set(receipt) and len(runs) == 1


def test_the_receipt_counts_the_failures_in_the_programs_own_lines(tmp_path):
    """Those of a run that a test started too: what the log says beyond them, no program with a receipt said."""
    inner = libtest(2, "    a\n    b\n", {})
    _code, [receipt], _runs, _log = run(tmp_path, {"adds": (f"{inner}\n{WRONG}", None)})
    assert (receipt["exit_code"], receipt["printed"]) == (101, 3)


@pytest.mark.parametrize("sent", [signal.SIGTERM, signal.SIGINT, signal.SIGHUP])
def test_a_signal_sent_to_the_program_reaches_it_and_its_end_is_not_a_failure(tmp_path, sent):
    """A script that starts a server with `cargo run &` and ends it by its number: the number is this program's."""
    said = libtest(1, "    pays\n", {"pays": PANIC})  # and what it says as it ends asks for no second run
    server = ("import signal, sys, time; signal.signal(int(sys.argv[1]), lambda *_: (print(sys.argv[2], flush=True), sys.exit(101)));"
              "print('ready', flush=True); time.sleep(60)")
    with open(tmp_path / "tests.log", "ab") as log:
        started = subprocess.Popen([sys.executable, "-I", callgrind_run.__file__, str(time.time() + 3600), "libtest",
                                    str(tmp_path / "again.jsonl"), str(len(RECORDER)), *RECORDER, sys.executable, "-c", server,
                                    str(int(sent)), said], cwd=tmp_path, stdout=log)
    until = time.monotonic() + 20
    while b"ready" not in (tmp_path / "tests.log").read_bytes():
        assert time.monotonic() < until
        time.sleep(0.02)
    started.send_signal(sent)
    assert started.wait(timeout=20) == 101 and running(tmp_path) == []
    assert (tmp_path / "tests.log").read_text(encoding="utf-8") == f"ready\n{said}\n"
    [receipt] = [json.loads(line) for line in (tmp_path / "again.jsonl").read_text(encoding="utf-8").splitlines()]
    assert receipt["exit_code"] == 101 and not {"again", "printed"} & set(receipt)


def test_each_program_is_read_from_where_it_starts_in_the_log(tmp_path):
    run(tmp_path, {"pays": (LATE, None)})
    (tmp_path / "runs").unlink()
    code, receipts, runs, _log = run(tmp_path, {"adds": (None, None)})
    assert code == 0 and "again" not in receipts[1] and len(runs) == 1


def test_a_program_a_signal_ended_ends_this_one_the_same_way(tmp_path):
    for sent in (signal.SIGKILL, signal.SIGABRT):
        code = subprocess.run([sys.executable, "-I", callgrind_run.__file__, "0", "libtest", str(tmp_path / "again.jsonl"), "0",
                               sys.executable, "-c", f"import os; os.kill(os.getpid(), {int(sent)})"]).returncode
        assert code == -sent
    assert [json.loads(line)["exit_code"] for line in open(tmp_path / "again.jsonl")] == [-9, -6]


def test_the_program_has_the_environment_and_the_folder_it_would_have(tmp_path):
    said = subprocess.run(["/usr/bin/env", "-i", "SHOP=è", sys.executable, "-I", callgrind_run.__file__, "0", "libtest",
                           str(tmp_path / "again.jsonl"), "0", "/bin/sh", "-c", "tr '\\0' '\\n' < /proc/self/environ; pwd"],
                          cwd=tmp_path, capture_output=True, check=True).stdout.decode()
    # the shell itself adds nothing to what it was given, and Python's own LC_CTYPE is not there
    assert said.splitlines() == ["SHOP=è", str(tmp_path)]


def test_what_a_second_run_started_ends_where_the_whole_run_is_stopped(tmp_path):
    program = tmp_path / "shop-1a2b"
    program.write_text(LIBTEST.replace("{TESTS}", repr({"pays": (LATE, "hang")}).replace("\\\\n", "\\n")), encoding="utf-8")
    with open(tmp_path / "tests.log", "ab") as log:
        started = subprocess.Popen([sys.executable, "-I", callgrind_run.__file__, str(time.time() + 3600), "libtest",
                                    str(tmp_path / "again.jsonl"), str(len(RECORDER)), *RECORDER, sys.executable,
                                    str(program)], cwd=tmp_path, stdout=log)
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
    ("408 Request Timeout", True),
    ('reqwest::Error { kind: Status(504), url: "http://localhost/orders" }', True),
    ("called `Result::unwrap()` on an `Err` value: TimedOut", True),
    ("called `Result::unwrap()` on an `Err` value: Client(TimedOut, 3)", True),
    ('called `Result::unwrap()` on an `Err` value: Io(Custom { kind: TimedOut, error: "no answer" })', True),
    ("no order came: timed out", True),
    ("the call should have timed out", False),  # an assertion's own words, which want a timeout
    ("the order is TimedOut", False),
    ("the first call has not timed out", False),
    # Rust says its note once for each program: below the message is the test's own log
    ("the order is lost\nWARN shop: operation timed out", False),
    ("the order is lost\n\nCaused by:\n    0: sending it\n    1: operation timed out\nINFO bye", True),
    ("the order is lost\n\nCaused by:\n    no such order\nWARN shop: operation timed out", False),
    ("server not ready after 10 attempts", False),  # it gave up without a timeout's words
    ("Elapsed(5)", False),
    ("killed by signal 9", False),
    ("called `Result::unwrap()` on an `Err` value: Timeout", True),  # RecvTimeoutError
    ("assertion `left == right` failed\n  left: Ok(())\n right: Err(Timeout)", False),  # it wanted a timeout
    ("setting Timeout to 5", False),
    ("assertion failed: matches!(sent, Err(Error::TimedOut))", False),  # it wanted a timeout: the words are its source
    ("assertion `left == right` failed\n  left: Ok(3)\n right: Err(Elapsed(()))", False),
    ("called `Result::unwrap()` on an `Err` value: Empty\nnote: run with `RUST_BACKTRACE=1`\nserver: timed out", False),
    ("called `Result::unwrap()` on an `Err` value: Empty\nstack backtrace:\n  3: shop::TimedOut::from", False),
])
def test_only_the_words_of_a_timeout_value_say_that_a_libtest_test_ran_out_of_time(said, late):
    assert ended_with(f"thread 'times_out' (41) panicked at src/lib.rs:9:5:\n{said}") is late


@pytest.mark.parametrize("said, late", [
    # an attempt that ran out of time, in the test's own log, and then a wrong value
    ("WARN attempt 1 timed out, retrying\nthread 'times_out' panicked at src/lib.rs:9:5:\nassertion `left == right` failed\n"
     "  left: 3\n right: 4", False),
    ("Error: request timed out, retrying\nthread 'times_out' panicked at src/lib.rs:9:5:\nno order 7", False),
    # a worker's timeout that the test caught, and then its own error
    ("thread 'worker' panicked at src/lib.rs:3:5:\noperation timed out\nthread 'times_out' panicked at src/lib.rs:9:5:\n"
     "the order is lost", False),
    ("operation timed out", False),  # no error of the test at all
    # a limit: `assert!(sent.is_err(), "no order: operation timed out")` prints its own words and nothing of itself
    ("thread 'times_out' panicked at src/lib.rs:9:5:\nno order: operation timed out", True),
    # what a test returned (std's Termination), and the causes anyhow writes below it
    ('Error: Custom { kind: TimedOut, error: "no answer" }', True),
    ("Error: the order was not sent\n\nCaused by:\n    operation timed out", True),
    ("connecting timed out\nError: ParseIntError { kind: Empty }", False),
    # Rust before 1.73
    ("thread 'times_out' panicked at 'never got a response: Elapsed(())', src/lib.rs:9:5", True),
    ("thread 'times_out' panicked at 'assertion failed: `(left == right)`\n  left: `Timeout`,\n right: `Err(TimedOut)`', "
     "src/lib.rs:9:5", False),
])
def test_a_libtest_test_ran_out_of_time_where_the_error_it_ended_with_says_so(said, late):
    assert ended_with(said) is late


PANIC = LATE.replace("\\n", "\n")  # as a program prints it
RESULT = "test result: {}. {} passed; {} failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s\n"


def libtest(failed: int, names: str, outputs: dict[str, str], passed: int = 0, running: int | None = None) -> str:
    """What a libtest program prints whose `failed` tests wrote `outputs`, with `names` as its last list."""
    said = "".join(f"---- {name} stdout ----\n{output}\n\n" for name, output in outputs.items())
    return (f"\nrunning {failed + passed if running is None else running} tests\n\nfailures:\n\n{said}\nfailures:\n{names}\n"
            + RESULT.format("FAILED", passed, failed))


def ended_with(said: str) -> bool:
    """Whether a failed test that printed `said` ran out of time, beside one that did not."""
    failed, late, left = callgrind_run.libtest(libtest(2, "    other\n    times_out\n", {"times_out": said, "other": "boom"}))
    assert failed == 2 and left == 0 and set(late) <= {"times_out"}
    return bool(late)


def test_the_words_of_a_timeout_outside_a_failed_tests_output_say_nothing():
    text = libtest(1, "    adds\n", {"adds": "boom"}, passed=1)
    text = text.replace("\n\nfailures", "\ntest waits ... ok\nWARN timed out\n\nfailures", 1)
    assert callgrind_run.libtest(f"{text}\nerror: timed out\n") == (1, [], 0)
    assert callgrind_run.libtest("error: could not compile `shop`: timed out\n") == (0, [], 0)


def test_a_failure_whose_name_a_running_program_wrote_into_is_counted_and_stays_a_failure():
    """libtest writes each name of its last list by itself, and what a test left running shares its output."""
    said = {"pays": PANIC, "adds": "boom"}
    assert callgrind_run.libtest(libtest(2, "    pays\n    aserver: stopped\ndds\n", said)) == (2, ["pays"], 0)
    assert callgrind_run.libtest(libtest(2, "server: stopped\n    adds\n    pays\n", said)) == (2, [], 0)


def test_what_libtest_did_not_start_is_counted():
    """`--fail-fast` (library/test/src/lib.rs, run_tests): it stops at the first failure and says nothing of the others."""
    assert callgrind_run.libtest(libtest(1, "    pays\n", {"pays": PANIC}, passed=2, running=5)) == (1, ["pays"], 2)


def test_what_a_run_that_a_test_started_says_is_not_what_the_program_says():
    inner = libtest(3, "    a\n    b\n    c\n", dict.fromkeys("abc", PANIC), running=9)
    said = f"{inner}\n{PANIC}".replace("Elapsed(())", "Empty")
    assert callgrind_run.libtest(libtest(1, "    adds\n", {"adds": said}, passed=1)) == (1, [], 0)


@pytest.mark.parametrize("said, code, state", [
    ("\nrunning 1 test\ntest pays ... ok\n\n" + RESULT.format("ok", 1, 0), 0, "passed"),
    ("\nrunning 1 test\ntest pays ... FAILED\n\n" + RESULT.format("FAILED", 0, 1), 101, "failed"),
    ("\nrunning 1 test\ntest pays ... ignored\n\n" + RESULT.format("ok", 0, 0), 0, "failed"),
    ("\nrunning 1 test\n", -signal.SIGABRT, "failed"),
    ("\nrunning 0 tests\n\n" + RESULT.format("ok", 0, 0), 0, "not_run"),
    # rustdoc's one program for the doctests of a crate (edition 2024) reads no argument: it ran them all
    ("\nrunning 3 tests\n\n" + RESULT.format("ok", 3, 0), 0, "not_run"),
    ("\nrunning 3 tests\n\n" + RESULT.format("FAILED", 1, 2), 101, "not_run"),
    ("error: Unrecognized option: 'exact'\n", 1, "not_run"),
])
def test_the_second_run_of_a_libtest_test_is_the_test_alone(said, code, state):
    assert callgrind_run.libtest_again(said, code, "pays") == state


CTEST = """Test project /shop
      Start  2: cart (slow)
 1/4 Test  #2: cart (slow) .......................***Timeout   1.01 sec
      Start 13: prices timed out
 2/4 Test #13: prices timed out ..................***Failed    0.01 sec
{REST}
50% tests passed, 2 tests failed out of 4

Total Test time (real) =   3.01 sec

The following tests FAILED:
\t  2 - cart (slow) (Timeout)                       net
\t 13 - prices timed out (Failed)
Errors while running CTest
"""


def test_ctest_says_itself_which_tests_ran_out_of_time_and_how_many_it_did_not_reach():
    rest = " 3/4 Test  #1: adds .............................   Passed    0.01 sec\n 4/4 Test  #3: pays ....***Skipped   0.00 sec"
    assert callgrind_run.ctest(CTEST.replace("{REST}", rest)) == (2, ["2 cart (slow)"], 0)
    stopped = CTEST.replace("{REST}", "").replace("50% tests passed, 2 tests failed out of 4",
                                                  "0% tests passed, 2 tests failed out of 2")
    assert callgrind_run.ctest(stopped) == (2, ["2 cart (slow)"], 2)  # `--stop-on-failure`: it counts those it ran


def test_the_lists_of_a_ctest_that_a_test_ran_are_not_those_of_the_run():
    """A build system's own suite runs CTest in its tests, and prints it where one fails."""
    inner = CTEST.replace("{REST}", "").replace("cart (slow)", "inner")
    outer = (" 1/3 Test  #1: runs ctest ..................***Failed    0.01 sec\n" + inner
             + " 2/3 Test  #2: adds .......................   Passed    0.01 sec\n"
             " 3/3 Test  #3: off ........................***Not Run (Disabled)   0.00 sec\n\n"
             "50% tests passed, 1 tests failed out of 2\n\nTotal Test time (real) =   0.02 sec\n\n"
             "The following tests did not run:\n\t  3 - off (Disabled)\n\n"
             "The following tests FAILED:\n\t  1 - runs ctest (Failed)\nErrors while running CTest\n")
    assert callgrind_run.ctest(outer) == (1, [], 0)
    assert callgrind_run.ctest(outer.replace("runs ctest (Failed)", "runs ctest (Timeout)")) == (1, ["1 runs ctest"], 0)
    stopped = outer[:outer.index(" 2/3")] + "\n0% tests passed, 1 tests failed out of 1" + outer[outer.index("\n\nTotal Test time (real) =   0.02"):]
    assert callgrind_run.ctest(stopped.replace("\t  3 - off (Disabled)\n", "")) == (1, [], 2)  # the last line is the inner one's


@pytest.mark.parametrize("line, code, state", [
    ("1/1 Test #2: cart (slow) ...   Passed    0.01 sec", 0, "passed"),
    ("1/3 Test #1: net ...   Passed    0.01 sec\n2/3 Test #2: cart (slow) ...   Passed    0.01 sec\n"
     "3/3 Test #9: net off ...***Failed    0.01 sec", 8, "failed"),  # the fixture that ends it
    ("1/1 Test #2: cart (slow) ...***Failed    0.01 sec", 8, "failed"),
    ("1/1 Test #2: cart (slow) ...***Timeout   1.01 sec", 8, "failed"),
    ("1/1 Test #2: cart (slow) ...***Skipped   0.01 sec", 0, "not_run"),
    ("1/2 Test #1: net ...***Failed    0.01 sec\n2/2 Test #2: cart (slow) ...***Not Run   0.00 sec", 8, "not_run"),
    ("1/1 Test #3: cart (slow) ...   Passed    0.01 sec", 0, "not_run"),  # another test of the same name
    ("No tests were found!!!", 0, "not_run"),
])
def test_the_second_run_of_a_ctest_test_is_what_its_own_line_says(line, code, state):
    assert callgrind_run.ctest_again(f"Test project /shop\n{line}\n", code, "2 cart (slow)") == state


# Each test appends its name to `runs`. `late` and `also late` are over their time only under the recorder.
LISTS = """
foreach(name one two)
  add_test(${name} sh -c "echo '${name}' >> runs")
  set_tests_properties(${name} PROPERTIES LABELS quick)
endforeach()
foreach(name late "also late (net)")
  add_test(${name} sh -c "echo '${name}' >> runs; test -z \\"\\$RECORDED\\" || exec sleep 20")
  set_tests_properties(${name} PROPERTIES TIMEOUT 1 LABELS slow)
endforeach()
add_test(wrong sh -c "echo wrong >> runs; exit 1")
"""


@pytest.mark.skipif(not shutil.which("ctest"), reason="ctest is not installed here")
@pytest.mark.parametrize("words, code, late", [
    ([], 8, {"3 late": "passed", "4 also late (net)": "passed"}),  # `wrong` is wrong
    (["-E", "wrong"], 0, {"3 late": "passed", "4 also late (net)": "passed"}),
    (["-L", "slow"], 0, {"3 late": "passed", "4 also late (net)": "passed"}),
    (["-LE", "quick", "-E", "wrong"], 0, {"3 late": "passed", "4 also late (net)": "passed"}),
    (["-R", "late", "-j", "2"], 0, {"3 late": "passed", "4 also late (net)": "passed"}),
    (["-I", "2,3"], 0, {"3 late": "passed"}),
    (["-E", "wrong", "--stop-on-failure"], 8, {"3 late": "passed"}),  # `also late` never ran
])
def test_ctest_runs_again_the_test_that_ran_out_of_time_whatever_its_command_chose(tmp_path, words, code, late):
    (tmp_path / "CTestTestfile.cmake").write_text(LISTS, encoding="utf-8")
    with open(tmp_path / "tests.log", "ab") as log:
        done = subprocess.run([sys.executable, "-I", callgrind_run.__file__, str(time.time() + 3600), "ctest",
                               str(tmp_path / "again.jsonl"), str(len(RECORDER)), *RECORDER, "ctest", *words],
                              cwd=tmp_path, stdout=log, stderr=log)
    [receipt] = [json.loads(line) for line in (tmp_path / "again.jsonl").read_text(encoding="utf-8").splitlines()]
    assert (done.returncode, receipt["exit_code"], states(receipt)) == (code, 8, late), (tmp_path / "tests.log").read_text()
    assert receipt["left"] == (1 if "--stop-on-failure" in words else 0)
    runs = (tmp_path / "runs").read_text(encoding="utf-8").splitlines()
    assert sorted(runs[-len(late):]) == sorted(name.partition(" ")[2] for name in late)  # these alone, after all the others


def test_the_host_loads_every_module_of_the_observers_where_there_is_no_unix_module():
    """Daodan runs on Windows, and `dynamic.observers` imports the programs of the container too. Windows has neither the
    modules named here nor most signals: its `signal` keeps the six its documentation lists."""
    missing = ("fcntl", "grp", "pty", "pwd", "resource", "syslog", "termios", "tty")
    loading = ("import signal, subprocess, sys; sys.modules.update(dict.fromkeys(sys.argv[1:]))\n"  # None: no import
               "kept = {'SIGABRT', 'SIGFPE', 'SIGILL', 'SIGINT', 'SIGSEGV', 'SIGTERM'}\n"
               "[delattr(signal, name) for name in dir(signal) if name.startswith('SIG') and name.isupper()\n"
               " and '_' not in name and name not in kept]\n"
               "from daodan.core import dynamic; assert dynamic.observers()")
    ended = subprocess.run([sys.executable, "-c", loading, *missing], cwd=Path(__file__).resolve().parents[1],
                           capture_output=True, text=True)
    assert ended.returncode == 0, ended.stderr
