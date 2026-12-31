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
- perf, the sampler, needs `perf_event_open`, which the engine's default seccomp profile blocks (measured on Docker,
  not yet on Kiri): no second source.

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
seconds; a test whose status is CTest's `Timeout` runs once more, alone and without Callgrind (`callgrind_run.py`), and
one that then passes is a `recorder_timeouts` gap, not a failure; then the traces are read in the container
(`callgrind.symbolize`). Meson has no time limit under the recorder (`--timeout-multiplier=0`); of Bazel, of Make's
goals and of a script that starts CTest itself no test runs again: a timeout there is `tests_failed`.

Not observed, beside what `callgrind.py` says: a test CTest runs through a shell or an interpreter (Valgrind
skips the system's programs and what they start); a test CTest stops at its own `TIMEOUT` (killed, it writes no
trace); a dependency CMake fetches at configure from a host the proxy refuses (the configure fails, a gap).
"""
from __future__ import annotations

import posixpath
import re
import shlex
from collections.abc import Sequence
from pathlib import Path

from daodan.core.analysis_services import Observation, ObservationFailure, ObservationPlan

from daodan.core import dynamic
from daodan.core import preparation, tool_progress
from daodan.core.dynamic import callgrind
from daodan.core.paths import inside, outermost
from daodan.core.indexers import clang as index
from daodan.core.premap import bazel as premap_bazel
from daodan.core.premap import cmake as premap_cmake
from daodan.core.premap import command_nodes
from daodan.core.premap import make as premap_make
from daodan.core.premap import meson as premap_meson
from daodan.core.container_runner import IMAGE  # Ubuntu 24.04: gcc, g++, make, dpkg, python3

# The observer this module is (`dynamic.observers`): its entry, its recorder's version, the languages it observes.
NAME, VERSION, LANGUAGES = "dynamic-callgrind-clang", f"{callgrind.VALGRIND_VERSION}+7", ("c", "cpp")
# What an arbitrary command's own configure reads from its environment beside the emulator (CMake's environment
# variable, from CMake 3.28; a build tree keeps what its first configure read): a build with debug information.
EMULATED = ("CFLAGS=-g", "CXXFLAGS=-g")
from daodan.core.test_runners import BAZEL_RUNNER, CLANG_RUNNER as RUNNER, CLANG_RUNNERS as RUNNERS, MESON_RUNNER
PROJECT_FILES = {"cmake": premap_cmake.FILE, "meson": premap_meson.FILE, "bazel": premap_bazel.WORKSPACES}
ARGV = [RUNNER, "--output-on-failure", "--timeout", "1800"]  # a test's own TIMEOUT stays its own
MESON_ARGV = [MESON_RUNNER, "--print-errorlogs"]
BAZEL_ARGV = [BAZEL_RUNNER, "--test_output=errors", "//..."]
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


def _has_c_sources(unit: dict) -> bool:
    config = unit.get("config") or {}
    return any(callgrind.LANGUAGE.get(posixpath.splitext(rel)[1]) in LANGUAGES for rel in config.get("sources") or ())


def _made(record: dict) -> dict[str, bool]:
    """The folders of the `make-target` units with a C or C++ source (`premap.make`), each with whether its own
    configure writes its Makefile first (the unit's `configure`)."""
    found: dict[str, bool] = {}
    for unit in record.get("units") or ():
        config = unit.get("config") or {}
        if unit.get("kind") == "make-target" and _has_c_sources(unit):
            root = posixpath.normpath(unit.get("root") or ".")
            found[root] = found.get(root, False) or bool(config.get("configure"))
    return found


def _meson_tops(record: dict, files: list[str]) -> list[str]:
    """Top `meson.build` folders that own at least one C/C++ `meson-target` unit."""
    c_roots = {posixpath.normpath(u.get("root") or ".") for u in record.get("units") or ()
               if u.get("kind") == "meson-target" and _has_c_sources(u)}
    if not c_roots:
        return []
    builds = sorted({posixpath.dirname(rel) or "." for rel in files if posixpath.basename(rel) == premap_meson.FILE},
                    key=lambda f: (f.count("/"), f))
    return [top for top in outermost(builds) if any(inside(root, top) for root in c_roots)] or sorted(c_roots)


def _autotools_tops(record: dict) -> dict[str, str]:
    """Top `autotools-project` folders with C/C++ sources -> their manifest."""
    found: dict[str, str] = {}
    for unit in record.get("units") or ():
        if unit.get("kind") == "autotools-project" and _has_c_sources(unit):
            root = posixpath.normpath(unit.get("root") or ".")
            found.setdefault(root, unit.get("manifest") or posixpath.join(root, "configure.ac").removeprefix("./"))
    return found


def _bazel_tops(record: dict, files: list[str]) -> list[str]:
    """Top Bazel workspace folders that own at least one C/C++ `bazel-target` (`cc_*` or C/C++ sources)."""
    c_roots = {posixpath.normpath(u.get("root") or ".") for u in record.get("units") or ()
               if u.get("kind") == "bazel-target"
               and (_has_c_sources(u) or str((u.get("config") or {}).get("rule") or "").startswith("cc_"))}
    if not c_roots:
        return []
    marks = sorted({posixpath.dirname(rel) or "." for rel in files
                    if posixpath.basename(rel) in premap_bazel.WORKSPACES},
                   key=lambda f: (f.count("/"), f))
    return [top for top in outermost(marks) if any(inside(root, top) for root in c_roots)] or sorted(c_roots)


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


def plan(record: dict, files: list[str], read) -> ObservationPlan:
    """`{runs, gaps, toolchains}` from the pre-map `record`, the snapshot's `files` and `read(rel)` their text: a
    run is `{root, runner, argv}`, the command a `tests` entry declares for the root (`dynamic.declared`, with its
    `declared_in`) else `ARGV`; a root that declares no test a `no_tests` gap. Supports CMake, Make, Meson,
    Autotools and Bazel builds with C/C++ sources."""
    units, states = index.configure_roots(record.get("units"), record.get("workspace"))
    lists = sorted({posixpath.dirname(rel) or "." for rel in files if posixpath.basename(rel) == premap_cmake.FILE},
                   key=lambda folder: (folder.count("/"), folder))
    roots = [top for top in outermost(lists)
             if any(inside(unit, top) for unit in units)]  # a top configure reaches what it adds below it
    made = {root: configure for root, configure in _made(record).items()
            if not (root in lists and any(inside(root, top) for top in roots))}  # a folder CMake builds is CMake's
    meson_tops = _meson_tops(record, files)
    autotools_tops = _autotools_tops(record)
    bazel_tops = _bazel_tops(record, files)

    def _covered(state: dict) -> bool:
        root, cause = posixpath.normpath(state["root"]), state["cause"]
        if cause.startswith(f"built with {MAKE}:") and root in made:
            return True
        if cause.startswith("built with meson:") and any(inside(root, top) for top in meson_tops):
            return True
        if cause.startswith("built with autotools:") and any(inside(root, top) for top in autotools_tops):
            return True
        if cause.startswith("built with bazel:") and any(inside(root, top) for top in bazel_tops):
            return True
        return False

    gaps = [{"kind": "runner_not_observed", "path": state["root"],
             "detail": f"{state['root']}: {state['cause']}; its tests are not observed"} for state in states
            if not _covered(state)]
    made_runs, made_gaps = _make_runs(record, made)
    gaps += made_gaps

    extra_runs: list[dict] = []
    meson_counted = {posixpath.normpath(test["root"]): test["count"] for test in record.get("tests") or ()
                     if test.get("runner") == MESON_RUNNER and isinstance(test.get("count"), int)}
    for top in meson_tops:
        if meson_counted.get(posixpath.normpath(top)) == 0:
            continue
        chosen = dynamic.declared(record, MESON_RUNNER, top)
        argv = chosen["argv"] if chosen else MESON_ARGV
        extra_runs.append({"root": top, "runner": MESON_RUNNER, "argv": argv, "build": "meson",
                           **({"declared_in": chosen["declared_in"]} if chosen else {})})
    for top, manifest in sorted(autotools_tops.items()):
        extra_runs.append({"root": top, "runner": MAKE, "argv": [MAKE, "check"], "build": "autotools",
                           "declared_in": f"{manifest}#check"})
    bazel_counted = {posixpath.normpath(test["root"]): test["count"] for test in record.get("tests") or ()
                     if test.get("runner") == BAZEL_RUNNER and isinstance(test.get("count"), int)}
    for top in bazel_tops:
        if bazel_counted.get(posixpath.normpath(top)) == 0:
            continue
        chosen = dynamic.declared(record, BAZEL_RUNNER, top)
        argv = chosen["argv"] if chosen else BAZEL_ARGV
        extra_runs.append({"root": top, "runner": BAZEL_RUNNER, "argv": argv, "build": "bazel",
                           **({"declared_in": chosen["declared_in"]} if chosen else {})})

    tools = set(preparation.cmake.PROJECT_MANAGERS) if roots else set()
    if bazel_tops:
        tools.add("bazel")
    if meson_tops:
        tools.update(("meson", "ninja"))
    stated = [item for item in record.get("toolchains") or () if item.get("tool") in tools]
    if not roots:
        all_runs = [*made_runs, *extra_runs]
        return {"runs": all_runs, "toolchains": stated, "gaps": gaps if gaps or all_runs else [{
            "kind": "no_tests", "detail": "the pre-map names no C or C++ unit built with CMake, Make, Meson, "
                                          "Autotools or Bazel: no tests to run"}]}
    runs, counted = [], {posixpath.normpath(test["root"]): test["count"] for test in record.get("tests") or ()
                         if test.get("runner") == RUNNER and isinstance(test.get("count"), int)}
    for root in roots:
        if counted.get(posixpath.normpath(root)) == 0:  # the pre-map's gap says it, with the options left off
            continue
        chosen = dynamic.declared(record, RUNNER, root)
        runs.append({"root": root, "runner": RUNNER, "argv": chosen["argv"], "declared_in": chosen["declared_in"]}
                    if chosen else {"root": root, "runner": RUNNER, "argv": ARGV})
    runs += [*dynamic.scripted(record, roots), *made_runs, *extra_runs]
    wanted = index.wanted_cmake([item for item in record.get("toolchains") or [] if item.get("tool") == "cmake"])
    if wanted and runs:
        stated.append(wanted)
    return {"runs": runs, "gaps": gaps, "toolchains": stated}


def _bazel_targets(argv: list[str]) -> list[str]:
    """Extract Bazel target patterns from a `bazel test ...` argv, defaulting to `//...`."""
    tail = argv[2:] if argv[:2] == ["bazel", "test"] else argv[1:]
    targets = [word for word in tail if word and not word.startswith("-")]
    return targets or ["//..."]


def scripts(planned: dict, restored: dict) -> tuple[str, str, dict]:
    """The preparation's script, the execution's, and what the preparation needs beside them (`{files, hosts,
    gaps}`: the downloads the copy carries, the hosts beside the registries, the toolchains no installer has);
    `restored` is the analyzer's restore of each root (`indexers.clang.restores`)."""
    required = {run.get("build", "cmake") for run in planned["runs"]} & {"cmake", "bazel", "meson"}
    if "meson" in required:
        required.add("ninja")
    required.update(item["manager"] for item in restored.values())
    chains = preparation.toolchains([item for item in planned.get("toolchains") or () if item["tool"] in required],
                                    required=required)
    hosts = preparation.bazel.HOSTS if "bazel" in required else ()
    bazel_fetches = []
    for run in planned["runs"]:
        if run.get("build") == "bazel":
            folder = shlex.quote(posixpath.normpath(f"{WORK}/{run['root']}"))
            targets = shlex.join(_bazel_targets(run["argv"]))
            bazel_fetches.append(
                f"( cd {folder} && USER=daodan bazel {preparation.bazel.ROOT} --batch fetch {targets} )"
                f" > {preparation.LOG} 2>&1 || {{ printf 'DAODAN-RESTORE-FAILED bazel %s\\n'"
                f" {shlex.quote(run['root'])}; tail -n 30 {preparation.LOG}; echo DAODAN-RESTORE-END; }} >&2"
            )
    prepare = ["# dynamic-clang prepare", "set -u", f"mkdir -p {preparation.T}/bin {preparation.ENV['HOME']}",
               CMAKE_SETUP, callgrind.SETUP, *chains["lines"],
               *(item["line"] for item in restored.values()), *bazel_fetches]
    valgrind = shlex.join([callgrind.VALGRIND_BIN, *callgrind.OPTIONS])
    execute = ["# dynamic-clang execute", "set -u", f"OUT={OUT}", "mkdir -p $OUT", tool_progress.FUNCTIONS,
               *callgrind.recorder("$OUT"),
               'if [ "$(cat $OUT/recorder.code)" = 0 ]; then',
               f"  CTEST=$(ls -d {preparation.T}/mise/installs/cmake/*/bin/ctest 2>/dev/null | head -n 1)",
               f'  [ -n "$CTEST" ] || CTEST={preparation.T}/cmake/bin/ctest; export CTEST']
    for number, run in enumerate(planned["runs"]):
        key = premap_cmake._key(run["root"])
        folder = shlex.quote(posixpath.normpath(f"{WORK}/{run['root']}"))
        kind = run.get("build")
        if kind == MAKE:  # Callgrind before the command, the shell Make runs traced (`SHELL_OPTIONS`)
            before = [f'mkdir -p {MADE} && ln -sf "$(command -v {MAKE})" {MADE}/{MAKE} && export PATH={MADE}:$PATH',
                      *([f"{{ {premap_make.CONFIGURE} ; }} || {{ echo {UNSTARTED} configure; exit 3; }}"]
                        if run.get("configure") else []),  # the configure reads `EMULATED`
                      *([f"{MAKE} all || {{ echo {UNSTARTED} all; exit 3; }}"] if run.get("all") else [])]
            words = ["env", *EMULATED, "sh", "-c",
                     "; ".join([*before, f"exec {shlex.join([callgrind.VALGRIND_BIN, *SHELL_OPTIONS, *run['argv']])}"])]
        elif kind == "meson":
            extra = run["argv"][2:] if run["argv"][:2] == ["meson", "test"] else run["argv"][1:]
            mbuild = f"{BUILDS}/meson-{key}"
            msteps = (f"{{ meson setup --buildtype=debug --wrap-mode nodownload {mbuild} || {{ echo {UNSTARTED} setup; exit 3; }}; }}"
                      f" && {{ {preparation.meson.COMPILE} -C {mbuild} || {{ echo {UNSTARTED} compile; exit 3; }}; }}"
                      f" && exec meson test -C {mbuild} --no-rebuild --timeout-multiplier=0"
                      f" --wrapper={shlex.quote(valgrind)} {shlex.join(extra)}")
            words = ["sh", "-c", msteps]
        elif kind == "autotools":
            abuild = f"{BUILDS}/autotools-{key}"
            src = posixpath.normpath(f"{WORK}/{run['root']}")
            asteps = (f'mkdir -p {MADE} && ln -sf "$(command -v {MAKE})" {MADE}/{MAKE} && export PATH={MADE}:$PATH;'
                      f' {{ autoreconf -fi || {{ echo {UNSTARTED} autoreconf; exit 3; }}; }}'
                      f' && mkdir -p {abuild}'
                      f' && {{ ( cd {abuild} && {shlex.quote(src)}/configure CFLAGS="-g -O0" CXXFLAGS="-g -O0" )'
                      f' || {{ echo {UNSTARTED} configure; exit 3; }}; }}'
                      f' && {{ {preparation.autotools.BUILD} -C {abuild} all || {{ echo {UNSTARTED} all; exit 3; }}; }}'
                      f' && exec {shlex.join([callgrind.VALGRIND_BIN, *SHELL_OPTIONS, MAKE, "-C", abuild, "check"])}')
            words = ["sh", "-c", asteps]
        elif kind == "bazel":
            src = posixpath.normpath(f"{WORK}/{run['root']}")
            tail = run["argv"][2:] if run["argv"][:2] == ["bazel", "test"] else run["argv"][1:]
            bsteps = (f'export USER=daodan;'
                      f' execroot=$(bazel {preparation.bazel.ROOT} --batch info execution_root 2>/dev/null || echo /proc/self/cwd);'
                      f' exec bazel {preparation.bazel.ROOT} --batch test {preparation.bazel.JOBS} --compilation_mode=dbg'
                      f' --copt=-fdebug-prefix-map=/proc/self/cwd={shlex.quote(src)}'
                      f' --copt="-fdebug-prefix-map=$execroot={src}"'
                      f' --nofetch --strategy=TestRunner=local --test_env=VALGRIND_LIB'
                      f' --run_under={shlex.quote(valgrind)} {shlex.join(tail)}')
            words = ["sh", "-c", bsteps]
        elif run.get("script"):  # its own configure reads `EMULATED`, and CTest puts Valgrind before each test
            emulator = ";".join([callgrind.VALGRIND_BIN, *callgrind.OPTIONS])
            words = ["env", *EMULATED, f"CMAKE_CROSSCOMPILING_EMULATOR={emulator}", *run["argv"]]
        else:
            build = f"{BUILDS}/{key}"
            configure = preparation.cmake.debug_configure(build, restored.get(run["root"]))
            recorded = " ".join(f'"{word}"' for word in callgrind.recorded("ctest", OUT, number))
            steps = (f'{callgrind.ends(LIMIT)}; {configure} -DBUILD_TESTING=ON'
                     f' && cmake --build {shlex.quote(build)} && cd {shlex.quote(build)}'
                     f' && {recorded} "$CTEST" {shlex.join(run["argv"][1:])}')
            words = ["sh", "-c", steps]
        execute += callgrind.timed(number, f"( cd {folder} && exec timeout -k 30 {LIMIT} {shlex.join(words)} )",
                                   MESON_RUNNER if kind == "meson" else RUNNER)
    execute += [f"  {line}" for line in callgrind.symbolize("$OUT")]
    return ("\n".join([*prepare, "exit 0"]) + "\n", "\n".join([*execute, "fi", "exit 0"]) + "\n",
            {"files": [CMAKE, *chains["files"]], "hosts": (*hosts, *chains["hosts"]),
             "gaps": chains["gaps"]})


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def _outcome(run: dict, code: str, log: str, ended: str, memory: int = MEMORY,
             receipts: Sequence[dict] = ()) -> tuple[dict, list[dict]]:
    """One root's entry and its gaps, from its exit code, its log and CTest's `receipts`: CTest says `Test project` when
    it starts and ends with a summary line; before it, the configure's and the build's words. The entry's `tests` are the
    recorded run's."""
    found = SUMMARY.findall(log)
    failed, total = (int(found[-1][1]), int(found[-1][2])) if found else (0, 0)
    entry = {"root": run["root"], "runner": run["runner"], "argv": run["argv"], "state": "not_started",
             "tests": {"passed": total - failed, "failed": failed}}
    stop, passed = callgrind.stopped(entry, code, LIMIT, memory), callgrind.retold(entry, code, receipts)
    late = callgrind.explained(entry, passed)
    command = f"{' '.join(run['argv'])} in {run['root']}"
    tail = " | ".join(line.strip() for line in log.strip().splitlines()
                      if line.strip() and not line.startswith(NOISE))[-600:]

    def gap(kind: str, detail: str) -> dict:
        return {"kind": kind, "path": run["root"], "detail": detail}

    if entry["exit_code"] is None:
        return entry, [gap("tests_not_started", f"{command}: the run ended before the tests' exit ({ended})")]
    kind = run.get("build")
    if kind in (MAKE, "autotools"):  # Make/Autotools goal tests as its rules say: exit code is the outcome
        del entry["tests"]
        if UNSTARTED in log:  # the configure or `all` failed (`scripts`)
            return entry, [gap("tests_not_started", f"the {log.split(UNSTARTED)[-1].split()[0]} of {run['root']} "
                                                    f"failed, so no test ran: {tail}")]
        if stop:
            return entry, [stop]
        entry["state"] = "ran"
        return entry, [] if entry["exit_code"] == 0 else [gap("tests_failed", f"{command} exited with code "
                                                                              f"{entry['exit_code']}: {tail}")]
    if kind == "meson":
        if UNSTARTED in log:
            return entry, [gap("tests_not_started", f"the {log.split(UNSTARTED)[-1].split()[0]} of {run['root']} "
                                                    f"failed, so no test ran: {tail}")]
        if stop:
            return entry, [stop]
        if "No tests defined" in log:
            entry["state"] = "no_tests"
            return entry, [gap("no_tests", f"{command}: Meson defines no tests")]
        ok_m, fail_m, to_m = [], [], []
        for raw_line in log.splitlines():
            parts = raw_line.split()
            if len(parts) >= 2 and parts[1].isdigit():
                if parts[0] == "Ok:":
                    ok_m.append(int(parts[1]))
                elif parts[0] == "Fail:":
                    fail_m.append(int(parts[1]))
                elif parts[0] == "Timeout:":
                    to_m.append(int(parts[1]))
        passed = ok_m[-1] if ok_m else 0
        failed_m = (fail_m[-1] if fail_m else 0) + (to_m[-1] if to_m else 0)
        entry["tests"] = {"passed": passed, "failed": failed_m}
        if not ok_m and entry["exit_code"] != 0:
            return entry, [gap("tests_not_started", f"{command} failed before running tests: {tail}")]
        entry["state"] = "ran"
        if failed_m or entry["exit_code"]:
            return entry, [gap("tests_failed", f"{command}: {failed_m} tests failed: {tail}")]
        return entry, []
    if kind == "bazel":
        if stop:
            return entry, [stop]
        if entry["exit_code"] == 4:
            entry["state"] = "no_tests"
            return entry, [gap("no_tests", f"{command}: Bazel found no test targets")]
        bz = []
        for raw_line in log.splitlines():
            if "Executed " in raw_line and " out of " in raw_line and " pass" in raw_line:
                after = raw_line.partition(" out of ")[2]
                head, sep, rest = after.partition(":")
                total_tok = head.split()[0] if head.split() else ""
                pass_tok = rest.split()[0] if sep and rest.split() else ""
                if total_tok.isdigit() and pass_tok.isdigit():
                    bz.append((int(total_tok), int(pass_tok)))
        total_bz, passed_bz = bz[-1] if bz else (0, 0)
        failed_bz = max(0, total_bz - passed_bz)
        entry["tests"] = {"passed": passed_bz, "failed": failed_bz}
        if not bz and entry["exit_code"] not in (0, 3):
            return entry, [gap("tests_not_started", f"{command} failed to build/run (exit {entry['exit_code']}): {tail}")]
        entry["state"] = "ran"
        if failed_bz or entry["exit_code"]:
            return entry, [gap("tests_failed", f"{command}: {failed_bz} tests failed (exit {entry['exit_code']}): {tail}")]
        return entry, []
    if stop:
        if STARTED not in log:  # stopped in the configure or the build: no test ran
            entry["state"] = "not_started"
        return entry, [stop]  # CTest did not end, so `callgrind_run.py` left no receipt
    if STARTED not in log and not (run.get("script") and entry["exit_code"] == 0):  # a script's output is its own
        return entry, [gap("tests_not_started", f"the configure or the build of {run['root']} failed (exit code "
                                                f"{entry['exit_code']}), so no test ran: {tail}")]
    if NONE in log and not found:  # else a CTest that a test ran says so
        entry["state"] = "no_tests"
        return entry, [gap("no_tests", f"{command}: the build declares no test with the options given "
                                       "(BUILD_TESTING on, the project's defaults otherwise)")]
    entry["state"] = "ran"
    if entry["exit_code"] or failed > len(passed):
        return entry, [gap("tests_failed", f"{command}: {failed} tests failed. {callgrind.checked(entry)}. "
                                           f"A test that fails may stop before its calls: {tail}"), *late]
    return entry, late


def observe(project: Path, planned: ObservationPlan, out_dir: Path, engine=None) -> Observation | ObservationFailure:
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

    env = {**preparation.ENV, **({"USER": "daodan"} if any(r.get("build") == "bazel" for r in runs) else {})}
    codes: dict[str, str] = {}
    with container.phase_reporting(container.phase_listener(),
                                   read_status=lambda text: dynamic.capture_codes(codes, text)):
        result = container.run_in_container(
            project, ["sh", "-c", execute], image=IMAGE, out_dir=out_dir, prepare=["sh", "-c", prepare], outputs=[OUT],
            **preparation.resources(preparation.cmake, preparation.meson, project=project, least=MEMORY, env=env),
            timeout=BUILD + callgrind.SYMBOLIZE + len(runs) * (LIMIT + 60), engine=engine, inputs=inputs,
            registries=container.REGISTRIES + tuple(dict.fromkeys(  # with the hosts the project declares (`dynamic.run`)
                [*needs["hosts"], *(planned.get("declared") or {}).get("hosts", ())])))
    if result["state"] == "gap":
        return {"state": "gap", "cause": result["cause"], "remedy": result["remedy"], "sites": [], "runs": [],
                "gaps": [], "facts": {}}
    prepared = _text(out_dir / "prepare.log")
    gaps = [*needs["gaps"], *preparation.log_gaps(prepared),
            *(result.get("gaps") or ())]  # and what the copy left out (`container.copy_perimeter`)
    if result["state"] == "failed":
        return {"state": "failed", "cause": result.get("cause") or "the container run failed",
                "remedy": f"see prepare.log and execute.log in {out_dir}", "sites": [], "runs": [], "gaps": gaps,
                "facts": {}}
    failed = callgrind.recorder_failed(back, result["state"], codes)
    if failed:
        return {"state": "ran", "sites": [], "runs": [], "gaps": [*gaps, failed], "facts": {}}
    entries = []
    for number, run in enumerate(runs):
        entry, own = _outcome(run, dynamic.read_code(back / f"tests-{number}.code", codes),
                              _text(back / f"tests-{number}.log"), result["state"],
                              result.get("memory", MEMORY), callgrind.receipts(back / f"again-{number}.jsonl"))
        entries.append(entry)
        gaps += own
    sites, facts = callgrind.read(back, project, codes=codes)
    gaps += _unobserved(runs, entries, sites)
    return {"state": "ran", "sites": sites, "runs": entries, "gaps": [*gaps, *callgrind.gaps(back, codes, facts)], "facts": facts}


def _unobserved(runs: list[dict], entries: list[dict], sites: list[dict]) -> list[dict]:
    """A `not_observed` gap for each Make run that ended well with no site in its folder: its recipes ran the
    project's code under a program Callgrind does not trace (an interpreter in `/usr`, `SHELL_OPTIONS`), or built
    nothing of it."""
    return [{"kind": "not_observed", "path": run["root"],
             "detail": f"{' '.join(run['argv'])} in {run['root']} exited with 0 and recorded no call in its folder: "
                       "its recipes ran no C or C++ program of the project that Callgrind traces"}
            for run, entry in zip(runs, entries)
            if run["runner"] == MAKE and entry.get("state") == "ran" and entry.get("exit_code") == 0
            and not any(inside(posixpath.dirname(site["file"]) or ".", run["root"]) for site in sites)]
