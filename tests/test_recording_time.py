"""What the recorder of native code costs, by phase, on real projects in Daodan's own Kiri: the projects, the arms and the
rules are in benchmarks/recording-time/README.md. Only by hand, where a real engine is (docs/development.md, «Real
proofs»); each run leaves its receipt, its logs and its calls as `*.log` under pytest's folder.

    DAODAN_RECORDING_TIME_SMOKE=1 python -B -m pytest -q -s -p no:cacheprovider tests/test_recording_time.py -k "lldap and plain"
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from daodan.core import commands, container, egress  # noqa: E402
from daodan.core.dynamic import callgrind, clang, rust  # noqa: E402

smoke = pytest.mark.skipif(not os.environ.get("DAODAN_RECORDING_TIME_SMOKE"), reason="needs Daodan's own Kiri")
RUST_1_91 = [{"tool": "rust", "version": "1.91.0", "declared_in": "rust-toolchain.toml"}]  # LLDAP's own file
CARGO = {"lldap": (rust.ARGV, RUST_1_91), "ripgrep": (["cargo", "test", "--workspace"], []),
         "bottom": (["cargo", "test", "--test", "integration"], []),
         "axum": (["cargo", "test", "-p", "axum", "--all-features"], []), "indicatif": (["cargo", "test"], [])}
CTEST = ("tinyxml2", "zlib")
OPTIMIZED = '[profile.dev.package."*"]\\nopt-level = 1\\n'
ARMS = ("plain", "recorded", "dependencies", "incremental", "fair", "serial", "nameless")
SHAPE = 4, 6 * 2**30  # CPUs and memory of every arm's container: the observers' least, which every machine here has


def _arm(monkeypatch, arm: str) -> None:
    recorder, symbolize = callgrind.recorder, callgrind.symbolize

    def timed(out: str) -> list[str]:
        """The reading of the traces between two times, and what there was to read."""
        return [f"du -sm {callgrind.TRACES} >> {out}/phases.log",
                f"echo \"traces $(ls {callgrind.TRACES} | grep -c '^callgrind.out')\" >> {out}/phases.log",
                "r=$(date +%s)", *symbolize(out), f'echo "reading $(( $(date +%s) - r ))" >> {out}/phases.log']

    monkeypatch.setattr(callgrind, "symbolize", timed)
    if arm == "plain":  # the same words, but the program that starts the tests is `env`
        monkeypatch.setattr(callgrind, "VALGRIND_BIN", "/usr/bin/env")
        monkeypatch.setattr(callgrind, "OPTIONS", ["DAODAN_PLAIN=1"])
        monkeypatch.setattr(callgrind, "recorder", lambda out: [f"mkdir -p {callgrind.TRACES}",
                                                                f"echo 0 > {out}/recorder.code"])
    elif arm == "dependencies":
        monkeypatch.setattr(callgrind, "recorder", lambda out: [
            *recorder(out), f"printf '{OPTIMIZED}' >> \"$CARGO_HOME/config.toml\""])
    elif arm == "incremental":
        monkeypatch.setitem(rust.ENV, "CARGO_INCREMENTAL", "0")
    elif arm == "serial":
        monkeypatch.setitem(rust.ENV, "RUST_TEST_THREADS", "1")
    elif arm == "nameless":  # Valgrind finds no symbols of the dynamic linker
        monkeypatch.setattr(callgrind, "OPTIONS", [option for option in callgrind.OPTIONS
                                                   if not option.startswith("--extra-debuginfo-path=")])
    elif arm == "fair":
        monkeypatch.setattr(callgrind, "OPTIONS", [*callgrind.OPTIONS, "--fair-sched=try"])


def _calls(sites: list[dict]) -> list[list]:
    return sorted(([site["file"], site["line"], site["column"], end["kind"], end.get("file") or end.get("module"),
                    end.get("line"), end["name"]] for site in sites for end in site["callees"]), key=json.dumps)


def _phases(entry: dict, phases: str, observer: float) -> dict:
    """The observer's seconds, by phase: a phase nothing timed is None, never a guess. `preparing` is all that is neither the
    command nor the reading (the tools, the dependencies, the copies), `running` what the command did after its first test
    program started, less the second runs at normal speed and what was left running for them to clear (`again`)."""
    whole, read = entry.get("seconds"), dict(line.split()[:2] for line in phases.splitlines() if line[:1].isalpha())
    built, reading = entry.get("build_seconds"), int(read["reading"]) if "reading" in read else None
    again = sum(row["ending"] + sum(test["seconds"] for test in row["again"]) for row in entry.get("normal_speed") or ())
    return {"preparing": round(observer - whole - reading, 1) if None not in (whole, reading) else None, "whole": whole,
            "compiling": built, "running": round(whole - built - again, 1) if None not in (whole, built) else None,
            "again": round(again, 1), "reading": reading, "traces": read.get("traces"),
            "traces_mb": next((line.split()[0] for line in phases.splitlines() if line[:1].isdigit()), None)}


def _shape(record: str) -> tuple:
    """The CPUs the tests were pinned to and the memory of their container, from the runner's own record."""
    return next(((row["limits"]["workers"]["count"], row["limits"]["memory"]) for row in map(json.loads, record.splitlines())
                 if row["phase"] == "execute" and "limits" in row), ())


@smoke
@pytest.mark.timeout(8400)  # the build, one hour of tests and the reading: the workflow's own is for smaller tools
@pytest.mark.parametrize("arm", ARMS)
@pytest.mark.parametrize("case", [*CARGO, *CTEST])
def test_what_recording_costs(tmp_path, monkeypatch, case, arm):
    from real_build_tools import checkout_source

    if case in CTEST and arm in ("dependencies", "incremental", "serial"):
        pytest.skip("Cargo's or libtest's own setting")
    source = json.loads((HERE.parent / "examples" / case / "source.json").read_text(encoding="utf-8"))
    checkout_source(tmp_path / "project", source)
    observer = clang if case in CTEST else rust
    argv, toolchains = CARGO.get(case, (clang.ARGV, []))
    planned = {"runs": [{"root": ".", "runner": observer.RUNNER, "argv": argv}], "toolchains": toolchains, "gaps": []}
    _arm(monkeypatch, arm)
    # What a run gets follows the memory that is free as it starts: without this the second arm of a job had fewer CPUs.
    assert SHAPE[1] == observer.MEMORY and SHAPE[0] == container.CPUS
    commands.set_memory_gb(str(tmp_path / "project"), SHAPE[1] // 2**30)
    wait = time.monotonic() + 600  # WSL gives back the memory of the arm before little by little
    while (container.free_memory() or observer.MEMORY) < observer.MEMORY and time.monotonic() < wait:
        time.sleep(5)
    project, out, started = tmp_path / "project", tmp_path / "out", time.monotonic()
    with egress.analysis(str(project), allow_all_hosts=True), egress.asking(observer.NAME), egress.within(str(project)):
        result = observer.observe(project, planned, out)
    seconds, record = round(time.monotonic() - started, 1), out / container.RECORD_NAME
    receipt = {"case": case, "arm": arm, "commit": source["commit"], "observer": seconds,
               "shape": _shape(record.read_text(encoding="utf-8") if record.is_file() else ""),
               **{key: result.get(key) for key in ("state", "cause", "runs", "gaps", "facts")}}
    back = out / Path(observer.OUT).name
    if result.get("runs"):
        calls = _calls(result["sites"])
        phases = (back / "phases.log").read_text(encoding="utf-8")
        receipt.update(seconds=_phases(result["runs"][0], phases, seconds), calls=len(calls))
        (tmp_path / "calls.log").write_text("\n".join(json.dumps(call) for call in calls), encoding="utf-8")
    (tmp_path / "receipt.log").write_text(json.dumps(receipt, indent=1), encoding="utf-8")
    print("RECORDING_TIME", json.dumps(receipt), flush=True)
    assert result["state"] == "ran" and result["runs"][0]["state"] == "ran", receipt
    assert receipt["shape"] == SHAPE, receipt
    if arm != "plain":
        assert receipt["calls"], receipt


def test_a_phase_nothing_timed_is_none_and_the_others_add_up():
    said = "12\t/tmp/x\ntraces 4\nreading 9\n"
    second = {"ending": 1.5, "again": [{"test": "pays", "state": "passed", "seconds": 2.5}]}
    whole = {"preparing": 21.0, "whole": 100, "compiling": 65, "running": 31.0, "again": 4.0, "reading": 9}
    assert _phases({"seconds": 100, "build_seconds": 65, "normal_speed": [second]}, said, 130.0) == {
        **whole, "traces": "4", "traces_mb": "12"}
    assert sum(whole[key] for key in ("preparing", "compiling", "running", "again", "reading")) == 130
    silent = _phases({"seconds": 100}, "", 130.0)
    assert silent["again"] == 0 and {silent[key] for key in ("compiling", "running", "reading", "preparing")} == {None}


def test_the_shape_is_the_one_of_the_container_that_ran_the_tests():
    rows = [{"phase": "prepare", "limits": {"workers": {"count": 4}, "memory": 1}}, {"phase": "execute", "outcome": "gap"},
            {"phase": "execute", "limits": {"workers": {"count": 2}, "memory": 3, "cpus": None}}]
    assert _shape("\n".join(map(json.dumps, rows))) == (2, 3) and _shape("") == ()
