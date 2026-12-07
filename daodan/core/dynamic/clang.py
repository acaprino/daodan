"""The C and C++ observer: the tests a CMake build declares, run by CTest under Valgrind's Callgrind.

The recorder, compared on each candidate's own documentation for an exact record (every call, its caller and
callee, the call site's position) in an unprivileged container (no ptrace, perf event or eBPF granted):

- Callgrind (valgrind.org/docs/manual/cl-manual.html, manual-core.html): every executed call instruction with the
  function it enters, function pointers and virtual calls included, on the binaries as the build makes them;
  the call's address is mapped to file, line and column by their DWARF. It runs the program in its own process:
  no ptrace. Slow (tens of times), one thread at a time. Adopted, the recorder of the Rust observer too
  (`callgrind.py`).
- uftrace (doc/uftrace-record.md): entry and exit of the functions the build instruments (`-pg`,
  `-finstrument-functions`) or that it patches at load time where its disassembler can; the call site only
  through its `callsite` trigger, named per function. Exact only with every compile flag of the project changed
  and a trigger on every function: Callgrind sees as much on the build as it is.
- LLVM XRay (llvm.org/docs/XRay.html): clang's `-fxray-instrument`, entry and exit only, no call site, and by
  default only functions of 200 instructions or a loop. Fails on the call site.
- `-finstrument-functions` alone (GCC's and clang's): `__cyg_profile_func_enter(this_fn, call_site)` gives both
  ends, but a recorder would be Daodan's to write, and one exists.
- perf, the sampler, needs `perf_event_open`, which Docker's default seccomp profile blocks: no second source.

`plan` reads the pre-map alone: each top CMake folder (a CMakeLists.txt no other one's folder holds, as
`premap.cmake` names a top) that holds a `cmake-target`, but one where CTest registers no test as the project's own
configure gives it (`ctest --show-only=json-v1`, the pre-map's `tests` entry with `count` 0, whose `no_tests` gap
names the options left off); with no count (the configure failed) CTest says it: its configure reaches what it
adds below it. A unit another build makes is a `runner_not_observed` gap, but a Make build's with a C or C++ source:
its folder runs the command its `tests` entries declare, else the `check` or `test` goal its makefile declares
(`GOALS`, the pre-map's command nodes), as written under Callgrind, the shell Make runs each recipe line with traced
(`SHELL_OPTIONS`), after its own configure where one writes its Makefile, both with `EMULATED` in their environment;
its exit code is its outcome. A makefile that sets `CFLAGS` itself keeps it: its programs may have no line table.
`observe` is one container run (`IMAGE`). The preparation, with the registries: CMake at the indexer's pin
(`indexers.clang.CMAKE`, or with mise the minimum the pre-map states above it), Valgrind unpacked, and each
root's dependencies restored as the C and C++ analyzer restores them (`indexers.clang.restores`: vcpkg or Conan,
the pre-map's choice). The
execution, behind the run's proxy: per root a Debug build (`-g -O0`, so calls stay calls and have lines) outside the
copy, then CTest under Callgrind, which traces each test it starts (`--trace-children`), stopped after `LIMIT`
seconds; then the traces are read in the container (`callgrind.symbolize`).

Not observed, beside what `callgrind.py` says: a test CTest runs through a shell or an interpreter (Valgrind
skips the system's programs and what they start); a test CTest stops at its own `TIMEOUT` (killed, it writes no
trace); a dependency CMake fetches at configure from a host the proxy refuses (the configure fails, a gap).
"""
from __future__ import annotations

import posixpath
import re
import shlex
from pathlib import Path

from daodan.core import dynamic
from daodan.core import preparation
from daodan.core.dynamic import callgrind
from daodan.core.indexers import clang as index
from daodan.core.premap import cmake as premap_cmake
from daodan.core.premap import command_nodes
from daodan.core.premap import make as premap_make
from daodan.core.container_runner import IMAGE  # Ubuntu 24.04: gcc, g++, make, dpkg, python3

# The observer this module is (`dynamic.observers`): its entry, its recorder's version, the languages it observes.
NAME, VERSION, LANGUAGES = "dynamic-callgrind-clang", f"{callgrind.VALGRIND_VERSION}+1", ("c", "cpp")
# What an arbitrary command's own configure reads from its environment beside the emulator (CMake's environment
# variable, from CMake 3.28; a build tree keeps what its first configure read): a build with debug information.
EMULATED = ("CFLAGS=-g", "CXXFLAGS=-g")
from daodan.core.test_runners import CLANG_RUNNER as RUNNER
ARGV = [RUNNER, "--output-on-failure", "--timeout", "1800"]  # a test's own TIMEOUT stays its own
CMAKE = (index.CMAKE[1], index.CMAKE[2], "cmake.tar.gz")
CMAKE_SETUP = (f"{{ tar -xzf {preparation.IN}/cmake.tar.gz -C {preparation.T} && mv {preparation.T}/cmake-"
               f"{index.CMAKE[0]}-linux-x86_64 {preparation.T}/cmake ; }} >&2"
               f" || echo 'DAODAN-MISSING cmake@{index.CMAKE[0]}' >&2")
BUILDS = f"{preparation.STATE}/build"  # each root's build folder, outside the copy
MEMORY = 6 * 2**30
LIMIT = 3600  # the seconds one root's configure, build and tests under Callgrind may take
BUILD = 600  # the seconds the execution's own lines may take beside the runs
OUT, WORK = "/daodan/out/dynamic-clang", callgrind.WORK
STARTED, NONE = "Test project ", "No tests were found"
SUMMARY = re.compile(r"(\d+)% tests passed, (\d+) tests? failed out of (\d+)")
NOISE = ("-- ", "[", "Scanning ", "Consolidate ", "gmake", "make[")  # CMake's and make's progress lines
external = callgrind.external
MAKE = premap_make.NAME
# The goal that runs a Make build's tests: the GNU Coding Standards' `check` (7.2.6), else `test`, the other of
# `premap.make.STANDARD`'s actions that runs them.
GOALS = ("check", "test")
# Under Make the tests start from the shell it runs each recipe line with (`/bin/sh`): that shell is traced, so what
# it starts is; the system's programs it finds on `PATH` (`/usr/bin`, the image's merged /usr) and Daodan's are not.
# Make itself is found first in `MADE`, outside them, so a recursive `$(MAKE)` stays traced with its recipes.
SHELL_OPTIONS = [f"--trace-children-skip=/usr/*,{preparation.T}/*" if option.startswith("--trace-children-skip=")
                 else option for option in callgrind.OPTIONS]
MADE = "/tmp/daodan-make"
# What a Make run prints when its configure or its build (the GNU Coding Standards' `all`) fails: no test started.
UNSTARTED = "DAODAN-NOT-STARTED"


def _inside(rel: str, folder: str) -> bool:
    return folder == "." or rel == folder or rel.startswith(folder + "/")


def _made(record: dict) -> dict[str, bool]:
    """The folders of the `make-target` units with a C or C++ source (`premap.make`), each with whether its own
    configure writes its Makefile first (the unit's `configure`)."""
    found: dict[str, bool] = {}
    for unit in record.get("units") or ():
        config = unit.get("config") or {}
        if unit.get("kind") == "make-target" and any(
                callgrind.LANGUAGE.get(posixpath.splitext(rel)[1]) in LANGUAGES for rel in config.get("sources") or ()):
            root = posixpath.normpath(unit.get("root") or ".")
            found[root] = found.get(root, False) or bool(config.get("configure"))
    return found


def _goals(record: dict, root: str) -> dict[str, dict]:
    """The nodes of the goals the pre-map's listing of `root`'s makefile holds, by name."""
    return {node["name"]: node for listing in record.get("command_files") or ()
            if posixpath.normpath(posixpath.dirname(listing["path"]) or ".") == root
            and posixpath.basename(listing["path"]) in (*premap_make.MAKEFILES, "Makefile.in")
            for node in listing.get("nodes") or () if node.get("call", [None])[0] == MAKE}


def _make_runs(record: dict, made: dict[str, bool]) -> tuple[list[dict], list[dict]]:
    """Per folder of `made`, the command its `tests` entries declare (`dynamic.scripted`: Make is no observer's
    runner, the same entry stays a script of the other observers of the folder), else the goal of `GOALS` its makefile
    declares (`_goals`): run as written under Callgrind (`SHELL_OPTIONS`), after the folder's configure where it has
    one and its `all` where it declares it (`premap.make.STANDARD`); a folder with neither is a `no_tests` gap."""
    runs, gaps = [], []
    for root, configure in sorted(made.items()):
        goals = _goals(record, root)
        found = dynamic.scripted(record, [root])
        if not found and (goal := next((goals[name] for name in GOALS if name in goals), None)):
            found = [{"root": root, "runner": MAKE, "argv": [MAKE, goal["name"]],
                      "declared_in": command_nodes.declaration(goal)}]
        if not found:
            gaps.append({"kind": "no_tests", "path": root, "detail": f"{root}: its makefile declares no goal of "
                         f"{', '.join(GOALS)} and the project no test command: no make run to observe"})
        runs += [{**run, "script": True, "build": MAKE, **({"configure": True} if configure else {}),
                  **({"all": True} if "all" in goals else {})} for run in found]
    return runs, gaps


def plan(record: dict, files: list[str], read) -> dict:
    """`{runs, gaps, toolchains}` from the pre-map `record`, the snapshot's `files` and `read(rel)` their text: a
    run is `{root, runner, argv}`, the command a `tests` entry declares for the root (`dynamic.declared`, with its
    `declared_in`) else `ARGV`; a root that declares no test a `no_tests` gap. A Make build's folder (`_made`) runs
    its tests as `_make_runs` gives them, but for one with a `CMakeLists.txt` under a top CMake folder: CMake's."""
    units, states = index.configure_roots(record.get("units"), record.get("workspace"))
    lists = sorted({posixpath.dirname(rel) or "." for rel in files if posixpath.basename(rel) == premap_cmake.FILE},
                   key=lambda folder: (folder.count("/"), folder))
    roots = [top for top in lists if not any(other != top and _inside(top, other) for other in lists)
             and any(_inside(unit, top) for unit in units)]  # a top configure reaches what it adds below it
    made = {root: configure for root, configure in _made(record).items()
            if not (root in lists and any(_inside(root, top) for top in roots))}  # a folder CMake builds is CMake's
    gaps = [{"kind": "runner_not_observed", "path": state["root"],
             "detail": f"{state['root']}: {state['cause']}; its tests are not observed"} for state in states
            if not (state["cause"].startswith(f"built with {MAKE}:") and posixpath.normpath(state["root"]) in made)]
    made_runs, made_gaps = _make_runs(record, made)
    gaps += made_gaps
    if not roots:
        return {"runs": made_runs, "toolchains": [], "gaps": gaps if gaps or made_runs else [{
            "kind": "no_tests", "detail": "the pre-map names no C or C++ unit built with CMake: no ctest to run"}]}
    runs, counted = [], {posixpath.normpath(test["root"]): test["count"] for test in record.get("tests") or ()
                         if test.get("runner") == RUNNER and isinstance(test.get("count"), int)}
    for root in roots:
        if counted.get(posixpath.normpath(root)) == 0:  # the pre-map's gap says it, with the options left off
            continue
        chosen = dynamic.declared(record, RUNNER, root)
        runs.append({"root": root, "runner": RUNNER, "argv": chosen["argv"], "declared_in": chosen["declared_in"]}
                    if chosen else {"root": root, "runner": RUNNER, "argv": ARGV})
    runs += [*dynamic.scripted(record, roots), *made_runs]
    wanted = index.wanted_cmake([item for item in record.get("toolchains") or [] if item.get("tool") == "cmake"])
    return {"runs": runs, "gaps": gaps, "toolchains": [wanted] if wanted and runs else []}


def scripts(planned: dict, restored: dict) -> tuple[str, str, dict]:
    """The preparation's script, the execution's, and what the preparation needs beside them (`{files, hosts,
    gaps}`: the downloads the copy carries, the hosts beside the registries, the toolchains no installer has);
    `restored` is the analyzer's restore of each root (`indexers.clang.restores`)."""
    chains = preparation.toolchains(planned.get("toolchains") or [])
    needs = preparation.setup(sorted({item["manager"] for item in restored.values()}))
    prepare = ["# dynamic-clang prepare", "set -u", f"mkdir -p {preparation.T}/bin {preparation.ENV['HOME']}",
               CMAKE_SETUP, *needs["lines"], callgrind.SETUP, *chains["lines"],
               *(item["line"] for item in restored.values())]
    valgrind = shlex.join([callgrind.VALGRIND_BIN, *callgrind.OPTIONS])
    execute = ["# dynamic-clang execute", "set -u", f"OUT={OUT}", "mkdir -p $OUT", *callgrind.recorder("$OUT"),
               'if [ "$(cat $OUT/recorder.code)" = 0 ]; then',
               f"  CTEST=$(ls -d {preparation.T}/mise/installs/cmake/*/bin/ctest 2>/dev/null | head -n 1)",
               f'  [ -n "$CTEST" ] || CTEST={preparation.T}/cmake/bin/ctest; export CTEST']
    for number, run in enumerate(planned["runs"]):
        key = premap_cmake._key(run["root"])
        build = f"{BUILDS}/{key}"
        steps = (f'i={premap_cmake.PREP}/{key}/init.cmake; if [ -f "$i" ]; then set -- -C "$i"; else set --; fi;'
                 f' cmake "$@" -S . -B {build} -DCMAKE_BUILD_TYPE=Debug -DBUILD_TESTING=ON'
                 f' && cmake --build {build} -j "$(nproc)" && cd {build}'
                 f' && {valgrind} "$CTEST" {shlex.join(run["argv"][1:])}')
        folder = shlex.quote(posixpath.normpath(f"{WORK}/{run['root']}"))
        words = ["sh", "-c", steps]
        if run.get("build") == MAKE:  # Callgrind before the command, the shell Make runs traced (`SHELL_OPTIONS`)
            before = [f'mkdir -p {MADE} && ln -sf "$(command -v {MAKE})" {MADE}/{MAKE} && export PATH={MADE}:$PATH',
                      *([f"{{ {premap_make.CONFIGURE} ; }} || {{ echo {UNSTARTED} configure; exit 3; }}"]
                        if run.get("configure") else []),  # the configure reads `EMULATED`
                      *([f"{MAKE} all || {{ echo {UNSTARTED} all; exit 3; }}"] if run.get("all") else [])]
            words = ["env", *EMULATED, "sh", "-c",
                     "; ".join([*before, f"exec {shlex.join([callgrind.VALGRIND_BIN, *SHELL_OPTIONS, *run['argv']])}"])]
        elif run.get("script"):  # its own configure reads `EMULATED`, and CTest puts Valgrind before each test
            emulator = ";".join([callgrind.VALGRIND_BIN, *callgrind.OPTIONS])
            words = ["env", *EMULATED, f"CMAKE_CROSSCOMPILING_EMULATOR={emulator}", *run["argv"]]
        execute += callgrind.timed(number, f"( cd {folder} && exec timeout -k 30 {LIMIT} {shlex.join(words)} )")
    execute += [f"  {line}" for line in callgrind.symbolize("$OUT")]
    return ("\n".join([*prepare, "exit 0"]) + "\n", "\n".join([*execute, "fi", "exit 0"]) + "\n",
            {"files": [CMAKE, *needs["files"], *chains["files"]], "hosts": (*needs["hosts"], *chains["hosts"]),
             "gaps": chains["gaps"]})


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def _outcome(run: dict, code: str, log: str, ended: str) -> tuple[dict, list[dict]]:
    """One root's entry and its gaps, from its exit code and its log: CTest says `Test project` when it starts
    and ends with a summary line; before it, the configure's and the build's words."""
    found = SUMMARY.findall(log)
    failed, total = (int(found[-1][1]), int(found[-1][2])) if found else (0, 0)
    entry = {"root": run["root"], "runner": run["runner"], "argv": run["argv"], "state": "not_started",
             "tests": {"passed": total - failed, "failed": failed}}
    stop = callgrind.stopped(entry, code, LIMIT, MEMORY)
    command = f"{' '.join(run['argv'])} in {run['root']}"
    tail = " | ".join(line.strip() for line in log.strip().splitlines()
                      if line.strip() and not line.startswith(NOISE))[-600:]

    def gap(kind: str, detail: str) -> dict:
        return {"kind": kind, "path": run["root"], "detail": detail}

    if entry["exit_code"] is None:
        return entry, [gap("tests_not_started", f"{command}: the run ended before the tests' exit ({ended})")]
    if run.get("build") == MAKE:  # Make's goal tests as its rules say: its exit code is the outcome, no count
        del entry["tests"]
        if UNSTARTED in log:  # the configure or `all` failed (`scripts`)
            return entry, [gap("tests_not_started", f"the {log.split(UNSTARTED)[-1].split()[0]} of {run['root']} "
                                                    f"failed, so no test ran: {tail}")]
        if stop:
            return entry, [stop]
        entry["state"] = "ran"
        return entry, [] if entry["exit_code"] == 0 else [gap("tests_failed", f"{command} exited with code "
                                                                              f"{entry['exit_code']}: {tail}")]
    if stop:
        if STARTED not in log:  # stopped in the configure or the build: no test ran
            entry["state"] = "not_started"
        return entry, [stop]
    if STARTED not in log and not (run.get("script") and entry["exit_code"] == 0):  # a script's output is its own
        return entry, [gap("tests_not_started", f"the configure or the build of {run['root']} failed (exit code "
                                                f"{entry['exit_code']}), so no test ran: {tail}")]
    if NONE in log:
        entry["state"] = "no_tests"
        return entry, [gap("no_tests", f"{command}: the build declares no test with the options given "
                                       "(BUILD_TESTING on, the project's defaults otherwise)")]
    entry["state"] = "ran"
    if failed or entry["exit_code"]:
        return entry, [gap("tests_failed", f"{command}: {failed} tests failed, and a test that fails may stop "
                                           f"before its calls: {tail}")]
    return entry, []


def observe(project: Path, planned: dict, out_dir: Path, engine=None) -> dict:
    """The planned runs in one container run over a copy of `project`, read back from `out_dir`:
    `{state, sites, runs, gaps, facts}`, `state` `ran`, `gap` (no container: `cause`, `remedy`) or `failed`
    (the preparation or the engine failed: `cause`, `remedy`, and nothing of the run is kept). `facts` is what
    the readers say of themselves (`callgrind.read`)."""
    import shutil
    from daodan.core import container
    out_dir, runs = Path(out_dir), planned["runs"]
    if not runs:
        return {"state": "ran", "sites": [], "runs": [], "gaps": [], "facts": {}}  # the plan's gaps say why
    back = out_dir / Path(OUT).name
    shutil.rmtree(back, ignore_errors=True)  # a former run's outputs are not this one's
    for phase in ("prepare", "execute"):
        (out_dir / f"{phase}.log").unlink(missing_ok=True)
    prepare, execute, needs = scripts(planned, index.restores(project, [run["root"] for run in runs], "Debug"))

    def inputs() -> dict:
        return {**callgrind.inputs(),
                **{f"{preparation.IN}/{name}": preparation.fetched(url, digest, name)
                   for url, digest, name in needs["files"]}}

    result = container.run_in_container(
        project, ["sh", "-c", execute], image=IMAGE, out_dir=out_dir, prepare=["sh", "-c", prepare], outputs=[OUT],
        env=preparation.ENV, timeout=BUILD + callgrind.SYMBOLIZE + len(runs) * (LIMIT + 60), memory=MEMORY,
        engine=engine, inputs=inputs,
        registries=container.REGISTRIES + tuple(dict.fromkeys(  # with the hosts the project declares (`dynamic.run`)
            [*needs["hosts"], *(planned.get("declared") or {}).get("hosts", ())])))
    if result["state"] == "gap":
        return {"state": "gap", "cause": result["cause"], "remedy": result["remedy"], "sites": [], "runs": [],
                "gaps": [], "facts": {}}
    prepared = _text(out_dir / "prepare.log")
    gaps = [*needs["gaps"], *preparation.missing(prepared), *preparation.restore_gaps(prepared),
            *(result.get("gaps") or ())]  # and what the copy left out (`container.copy_perimeter`)
    if result["state"] == "failed":
        return {"state": "failed", "cause": result.get("cause") or "the container run failed",
                "remedy": f"see prepare.log and execute.log in {out_dir}", "sites": [], "runs": [], "gaps": gaps,
                "facts": {}}
    failed = callgrind.recorder_failed(back, result["state"])
    if failed:
        return {"state": "ran", "sites": [], "runs": [], "gaps": [*gaps, failed], "facts": {}}
    entries = []
    for number, run in enumerate(runs):
        entry, own = _outcome(run, _text(back / f"tests-{number}.code"), _text(back / f"tests-{number}.log"),
                              result["state"])
        entries.append(entry)
        gaps += own
    sites, facts = callgrind.read(back, project)
    gaps += _unobserved(runs, entries, sites)
    return {"state": "ran", "sites": sites, "runs": entries, "gaps": [*gaps, *callgrind.gaps(back)], "facts": facts}


def _unobserved(runs: list[dict], entries: list[dict], sites: list[dict]) -> list[dict]:
    """A `not_observed` gap for each Make run that ended well with no site in its folder: its recipes ran the
    project's code under a program Callgrind does not trace (an interpreter in `/usr`, `SHELL_OPTIONS`), or built
    nothing of it."""
    return [{"kind": "not_observed", "path": run["root"],
             "detail": f"{' '.join(run['argv'])} in {run['root']} exited with 0 and recorded no call in its folder: "
                       "its recipes ran no C or C++ program of the project that Callgrind traces"}
            for run, entry in zip(runs, entries)
            if run["runner"] == MAKE and entry.get("state") == "ran" and entry.get("exit_code") == 0
            and not any(_inside(posixpath.dirname(site["file"]) or ".", run["root"]) for site in sites)]
