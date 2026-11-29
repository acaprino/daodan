"""Runs INSIDE the VM Sandbox of `modal_any_command.py`, where a real Docker daemon answers: one observer of
`daodan/core/dynamic/` on one fixture, through its own `observe` and `container.run_in_container`, once with the
observer's own command (`direct`) and once for each way its recorder may enter a script that runs the tests from
the command's environment (`VARIANTS`). Each run prints `RESULT <json>`: the sites, the runs, the gaps, the minutes.

A variant is the observer's own execution with the one line that starts its runner replaced by the fixture's
`./scripts/check.sh`, in the run's folder and with the environment the observer gives that line; everything else,
the preparation included, is the observer's. The replacement is a text edit of the execution script the observer
writes (`scripts`), checked to find its line once: this benchmark measures a recorder, it is not Daodan's code.
The pre-map facts each observer plans from are the fixture's, as the observers' own tests give them (`RECORDS`).
"""
from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

sys.path[:0] = ["/daodan/map/core"]
os.environ["PATH"] = "/opt/docker:" + os.environ["PATH"]
os.environ.pop("DAODAN_CONTAINER", None)

import egress  # noqa: E402
from dynamic import callgrind, clang, dotnet, go, javascript, jvm, python, rust  # noqa: E402

SCRIPT = "./scripts/check.sh"
ROUNDS = 3  # the "once" answers given at most to hosts a run asked for, as a person does in the app
RECORDS = {
    "python": {"tests": [{"root": ".", "runner": "pytest", "declared_in": "pytest.ini", "args": []}]},
    "javascript": {"units": [{"name": "fx", "kind": "npm-package", "root": "."}],
                   "tests": [{"root": ".", "runner": "node:test", "declared_in": "package.json#scripts.test"}]},
    "go": {"units": [{"kind": "go-module", "root": ".", "name": "example.com/fx"}]},
    "rust": {"units": [{"kind": "cargo-crate", "root": ".", "name": "fx"}]},
    "clang": {"units": [{"kind": "cmake-target", "root": ".", "name": "calc"}]},
    "maven": {"units": [{"kind": "maven-module", "root": ".", "name": "fx:fx"}]},
    "gradle": {"units": [{"kind": "gradle-project", "root": ".", "name": ":"}]},
    "dotnet": {},
}
OBSERVERS = {"python": python, "javascript": javascript, "go": go, "rust": rust, "clang": clang, "maven": jvm,
             "gradle": jvm, "dotnet": dotnet}
VALGRIND = [callgrind.VALGRIND_BIN, *callgrind.OPTIONS]


def once(text: str, old: str, new: str) -> str:
    """`text` with `old`, found exactly once, replaced by `new`."""
    if text.count(old) != 1:
        raise SystemExit(f"the observer's execution holds {text.count(old)} times {old!r}")
    return text.replace(old, new)


def sub_once(text: str, pattern: str, new: str) -> str:
    found, count = re.subn(pattern, lambda _match: new, text)
    if count != 1:
        raise SystemExit(f"the observer's execution matches {count} times {pattern!r}")
    return found


# Each variant: how the observer's execution starts the script, from the line that starts its runner.
def python_script(text: str) -> str:
    # the run's environment first on the path, as an activated one: its `python` is the one the restore made
    return once(text, '"$py" "$@" )', f'env PATH="${{py%/*}}:$PATH" {SCRIPT} )')


def javascript_script(text: str) -> str:
    return once(text, 'npm run "$3" )', f"{SCRIPT} )")


def jvm_script(text: str) -> str:
    return sub_once(text, r"timeout -k 30 (\d+) [^>\n]+ > \$OUT/tests\.log", f"timeout -k 30 {jvm.LIMIT} {SCRIPT} > $OUT/tests.log")


def dotnet_script(runs: list[dict]):
    def edit(text: str) -> str:
        for run in runs:
            record = (f"DOTNET_STARTUP_HOOKS={dotnet.HOOK} DAODAN_RECORD={dotnet.OUT}/calls "
                      f"DAODAN_RECORD_TABLE={dotnet.OUT}/table.tsv")
            text = once(text, f"( cd {dotnet._folder(run)} && {record} timeout -k 30 {dotnet.LIMIT} "
                              f"{shlex.join(dotnet.executed(run))} )",
                        f'( cd "$WORK" && {record} timeout -k 30 {dotnet.LIMIT} {SCRIPT} )')
        return text
    return edit


def rust_children(text: str) -> str:
    # Valgrind on the script, tracing every process it starts; Cargo's runner variable unset
    return once(text, f"exec timeout -k 30 {rust.LIMIT} {SCRIPT} )",
                f"exec env -u {rust.RUNNER_VARIABLE} timeout -k 30 {rust.LIMIT} {shlex.join(VALGRIND)} {SCRIPT} )")


FLAGS = "CFLAGS=-g CXXFLAGS=-g"  # CMake's first configure reads them: the Debug build's flags of the direct run


STEPS = r"sh -c .+? \) > \$OUT/tests-"  # the direct run's configure, build and `valgrind ctest`, as one shell


def clang_children(text: str) -> str:
    return sub_once(text, STEPS, f"env {FLAGS} {shlex.join(VALGRIND)} {SCRIPT} ) > $OUT/tests-")


def clang_emulator(text: str) -> str:
    # CMake 3.28's variable: the default CMAKE_CROSSCOMPILING_EMULATOR of a new build tree, which CTest puts before
    # each test whose command is a target of the build
    return sub_once(text, STEPS, f"env {FLAGS} CMAKE_CROSSCOMPILING_EMULATOR={shlex.quote(';'.join(VALGRIND))} "
                                 f"{SCRIPT} ) > $OUT/tests-")


# case -> [(variant, how the run's argv changes, how the execution script changes)]
VARIANTS = {
    "python": [("script-sitecustomize", None, python_script)],
    "javascript": [("script-node-options", None, javascript_script)],
    "go": [("script-rewritten-sources", [SCRIPT], None)],
    "rust": [("script-cargo-runner-variable", [SCRIPT], None), ("script-valgrind-children", [SCRIPT], rust_children)],
    "clang": [("script-valgrind-children", None, clang_children), ("script-cmake-emulator", None, clang_emulator)],
    "maven": [("script-java-tool-options", None, jvm_script)],
    "gradle": [("script-java-tool-options", None, jvm_script)],
    "dotnet": [("script-startup-hooks", None, "dotnet")],
}


def checkout(case: str) -> Path:
    project = Path("/work") / case
    project.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["cp", "-r", f"/daodan/fixtures/{case}", str(project)], check=True)
    # a client on Windows uploads the script without its executable bit, which the copy into the container reads on disk
    for command in (["chmod", "+x", "scripts/check.sh"], ["git", "init", "-q"], ["git", "add", "-A"],
                    ["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "fixture"]):
        subprocess.run(command, cwd=project, check=True)
    return project


def files_of(project: Path) -> list[str]:
    listed = subprocess.run(["git", "ls-files"], cwd=project, check=True, capture_output=True, text=True).stdout
    return sorted(listed.split())


def tails(folder: Path) -> dict:
    """The end of each log the run left: the tests' own and the phases'."""
    found = {}
    for path in sorted(folder.rglob("*.log")):
        if path.name.startswith(("tests", "prepare", "execute", "recorder", "sites", "valgrind")):
            found[path.relative_to(folder).as_posix()] = path.read_text(encoding="utf-8", errors="replace")[-2500:]
    return found


def observe(case: str, project: Path, planned: dict, out: Path, edit) -> dict:
    module = OBSERVERS[case]
    own = module.scripts
    if edit is not None:
        def scripts(*args, **kwargs):
            made = own(*args, **kwargs)
            if isinstance(made, tuple) and len(made) >= 2:
                return (made[0], edit(made[1]), *made[2:])
            raise SystemExit("an observer's scripts gave no execution")
        module.scripts = scripts
    try:
        rounds, started = [], time.monotonic()
        result = module.observe(project, planned, out)
        while (asked := egress.pending(egress.name(project))) and len(rounds) < ROUNDS:
            rounds.append([row["host"] for row in asked])
            print("ASKED", case, rounds[-1], flush=True)
            egress.reply(egress.name(project), rounds[-1], "once")
            result = module.observe(project, planned, out)
        result["minutes"] = round((time.monotonic() - started) / 60, 2)
        result["asked"] = rounds
        return result
    finally:
        module.scripts = own


def main(case: str) -> None:
    project = checkout(case)
    files = files_of(project)

    def read(rel: str) -> str:
        try:
            return (project / rel).read_text(encoding="utf-8", errors="replace")
        except OSError:
            return ""

    planned = OBSERVERS[case].plan(RECORDS[case], files, read)
    print("PLAN", json.dumps({"runs": planned["runs"], "gaps": planned["gaps"]}), flush=True)
    for variant, argv, edit in [("direct", None, None), *VARIANTS[case]]:
        given = planned if argv is None else {**planned, "runs": [{**run, "argv": argv} for run in planned["runs"]]}
        if edit == "dotnet":
            edit = dotnet_script(given["runs"])
        out = Path("/runs") / case / variant
        out.mkdir(parents=True, exist_ok=True)
        result = observe(case, project, given, out, edit)
        told = {"case": case, "variant": variant, "state": result["state"], "cause": result.get("cause"),
                "minutes": result["minutes"], "asked": result["asked"], "runs": result.get("runs"),
                "gaps": result.get("gaps"), "facts": result.get("facts"), "sites": result.get("sites") or [],
                "logs": tails(out)}
        print("RESULT " + json.dumps(told, default=str), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
