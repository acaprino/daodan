"""The Rust observer: each crate's or workspace's `cargo test`, its test executables under Valgrind's Callgrind.

The recorder, compared on each candidate's own documentation for an exact record (every call, its caller and
callee, the call site's position) in an unprivileged container (no ptrace, perf event or eBPF granted):

- Callgrind (valgrind.org/docs/manual/cl-manual.html, manual-core.html): every executed call instruction with the
  function it enters, on the executables as built ("You don't need to recompile"), the call's address mapped
  to file, line and column by the executable's DWARF; it runs the program in its own process, no ptrace. Slow
  (tens of times) and one thread at a time. Adopted (`callgrind.py`).
- uftrace (doc/uftrace-record.md): entry and exit of functions built with `-pg` or `-finstrument-functions`,
  which rustc has only on nightly (`-Z instrument-mcount`), else patched at load time where its disassembler
  can, so not every function; the call site only through its `callsite` trigger. Not exact here.
- LLVM XRay (llvm.org/docs/XRay.html): entry and exit only, no call site, and by default only functions of 200
  instructions or a loop; rustc's `-Z instrument-xray` is nightly. Fails on the call site.
- rustc's stable options: `-C instrument-coverage` counts regions, not calls; `#[track_caller]` gives a callee
  its caller's place but would need a rewrite of every function and is refused on closures (nightly) and on
  `extern` functions. A recorder of Daodan's would see less than Callgrind.
- perf, the sampler the toolchain documents, needs `perf_event_open`, which the engine's default seccomp profile
  blocks (measured on Docker, not yet on Kiri), and misses short calls: no second source is needed beside an
  exact one.

`plan` reads the pre-map alone: `cargo test --workspace --no-fail-fast` at the root of each Cargo workspace,
and of each crate outside one, whose crates hold a test (a `#[test]`-like attribute, or a file in `tests/`).
Explicit member suites keep their working directory and arguments alongside the workspace run. A suite of cargo-nextest
runs with the `cargo test` command that builds and runs the same test programs (`_suites`), with the CI steps, services
and variables of its own job: the container has no nextest, and under it Callgrind would record a process for each test.
A gap says where `cargo test` cannot choose the same tests. It uses the
Rust a `rust-toolchain` file names, else Daodan's (`rust-version` is a minimum, never installed). `observe` is
one container run (`IMAGE`). The preparation, with the registries: Rust (preparation's rustc and cargo, and the
standard library they compile against, `RUST_STD`), Valgrind unpacked, `cargo fetch` in each root. The
execution, behind the run's proxy: Cargo runs each test executable under Callgrind (its runner,
`CARGO_TARGET_<triple>_RUNNER`, which `cargo test` applies to the executables it runs, never to build scripts),
with line tables in every build (`ENV`), each root stopped after `LIMIT` seconds; Valgrind writes its trace
when the process ends, a stopped one included. The runner removes its own Cargo setting before the test sees it.
Callgrind follows child processes itself, but not Daodan's own Cargo and what it starts: a test that runs `cargo` has
its own calls recorded, and not those of the program it builds. A test whose error holds the words of a timeout runs once
more, alone and without Callgrind (`callgrind_run.py`); one that then passes is a `recorder_timeouts` gap, not a failure
of the project, and every other failure stays `tests_failed`. The traces are read in the container (`callgrind.symbolize`).

`preparation.resources` uses Kiri's CPU grant for RUST_TEST_THREADS and caps CARGO_BUILD_JOBS overrides.
Cargo's default follows available parallelism. The build and tests share the container's memory limit.
`callgrind.stopped` reports a killed process as tests_killed with the run's memory allowance.

A crate's root is the folder the pre-map names, `.` or the empty path for the project's. Not observed, beside
what `callgrind.py` says: a doctest's calls (its code is in a doc comment, where no call expression is read, and
rustdoc deletes its program before the traces are read, with the line table of the library in it); a closure that the standard library calls (its call site is there: the closure is entered with no site); a closure
made a function pointer, which a shim of `core` enters (the site's callee is the shim, external).
"""
from __future__ import annotations

import collections
import posixpath
import re
import shlex
from collections.abc import Sequence
from pathlib import Path

from daodan.core.analysis_services import Observation, ObservationFailure, ObservationPlan

from daodan.core import dynamic
from daodan.core import preparation, tool_progress
from daodan.core.dynamic import callgrind
from daodan.core.container_runner import IMAGE  # Ubuntu 24.04: gcc for linking, dpkg, python3
from daodan.core.paths import folder_of, inside, nearest_first
from daodan.core.preparation import pkgconfig
from daodan.core.preparation.rust import toolchain_at as _toolchain
from daodan.formats import register

# The observer this module is (`dynamic.observers`): its entry, its recorder's version, the languages it observes.
NAME, VERSION, LANGUAGES = "dynamic-callgrind-rust", f"{callgrind.VALGRIND_VERSION}+9", ("rust",)
UNIT_KINDS = frozenset({"cargo-crate"})
PROJECT_FILES = {"rust": register.sources("rust")}
from daodan.core.test_runners import NEXTEST_RUNNER, RUST_RUNNER as RUNNER, cargo_target, starts_nextest
RUNNERS = (RUNNER, NEXTEST_RUNNER)  # the suites it takes: it runs both with `cargo test` (`_suites`)
ARGV = ["cargo", "test", "--workspace", "--no-fail-fast"]
ENV = {"CARGO_NET_OFFLINE": "true", "CARGO_TERM_COLOR": "never", "CARGO_PROFILE_DEV_DEBUG": "line-tables-only",
       "CARGO_PROFILE_TEST_DEBUG": "line-tables-only"}  # the execution's: Callgrind's columns need line tables
RUNNER_VARIABLE = "CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_RUNNER"


def _has_rust_test(text: str) -> bool:
    """Look for test-like attributes on functions, using the same Rust paths as the language adapter."""
    from daodan.core.languages._treesitter import get_parser, node_text, nodes_of_types
    from daodan.core.languages.semantic import rust_attributes
    loaded = get_parser("rust")
    if loaded is None:
        return False
    source = text.encode("utf-8", errors="replace")
    root = loaded[0].parse(source).root_node
    return any(path.endswith("test") for item in nodes_of_types("rust", root, ("function_item",))
               for path, _ in rust_attributes(item, lambda node: node_text(node, source)))
MEMORY = 6 * 2**30
LIMIT = 3600  # the seconds one root's build and tests under Callgrind may take
BUILD = 600  # the seconds the execution's own lines may take beside the runs
OUT, WORK = "/daodan/out/dynamic-rust", callgrind.WORK
RESULT = re.compile(r"^test result: (?:ok|FAILED)\. (\d+) passed; (\d+) failed;", re.M)
STARTED = "\nrunning "  # what a test executable prints first
external = callgrind.external


def _folder(root: str | None) -> str:
    """A folder as the pre-map names it, the project's root `.` or the empty path, as one name."""
    return posixpath.normpath(root or ".")


def _package(argv: Sequence[str], root: str) -> str:
    """The folder of the manifest a Cargo command names, else its own, from which Cargo looks up for one."""
    target = cargo_target(argv, root)
    return _folder(posixpath.dirname(target[2])) if target and target[2] else root


def _setup(record: dict, test: dict) -> tuple[dict, list[dict]]:
    """What a suite's CI job gives it: its variables and the steps before it, without where the workflow writes them."""
    ci = dynamic.ci_steps(record, [test])
    return ci["env"], [{key: value for key, value in step.items() if key not in ("declared_in", "name")}
                       for step in ci["steps"]]


def _suites(record: dict) -> tuple[list[tuple[dict, list[str], list[dict]]], list[dict]]:
    """Cargo's `tests` entries with a command, each with the words that run it and the gap of what they cannot do as the
    project's do: its own words, or for a suite of cargo-nextest the `cargo test` command that runs its tests in its
    place (`nextest.observed`), once per folder and setup of its job. Then the gaps of the suites that no command
    runs."""
    from daodan.core.premap import nextest
    suites, gaps, held = [], [], collections.defaultdict(list)
    for test in record.get("tests") or ():
        root, runner = dynamic.slot(test)
        argv = test.get("argv")
        if runner != RUNNER or not isinstance(argv, list):
            continue
        if test.get("runner") != NEXTEST_RUNNER and not starts_nextest(argv):
            suites.append((test, argv, []))
            continue
        command, lost = nextest.observed(record, test)
        place = test.get("declared_in") or root
        said = f"{place}: `{shlex.join(argv)}`"
        if command is None:
            gaps.append({"kind": "runner_not_observed", "path": place, "runner": test.get("runner"),
                         "detail": f"{said} does not run: Daodan runs the suites of cargo-nextest with `cargo test`, "
                                   f"and {', '.join(lost)}"})
            continue
        setup, same = _setup(record, test), held[root, tuple(command)]
        if first := next((at for at, given in same if given == setup), None):
            if first != place:
                gaps.append({"kind": "not_planned", "path": place, "root": root, "runner": RUNNER,
                             "detail": f"{said}: `{shlex.join(command)}` runs its tests once, for {first}"})
            continue
        same.append((place, setup))
        suites.append((test, command, [{
            "kind": "test_selection_widened", "path": place,
            "detail": f"{said} runs as `{shlex.join(command)}`, without {', '.join(lost)}: a test that the project's own "
                      "command leaves out, or prepares, can run and fail"}] if lost else []))
    return suites, gaps


def plan(record: dict, files: list[str], read) -> ObservationPlan:
    """`{runs, gaps, toolchains}` from the pre-map `record`, the snapshot's `files` and `read(rel)` their text: a
    run is `{root, runner, argv}`, the command a `tests` entry declares for the root (`_suites`, with its
    `declared_in`) else `ARGV`; a root whose crates hold no test a `no_tests` gap."""
    crates = sorted({_folder(unit["root"]) for unit in record.get("units", []) if unit["kind"] in UNIT_KINDS})
    if not crates:
        return {"runs": [], "toolchains": [], "gaps": [{
            "kind": "no_tests", "detail": "the pre-map names no Cargo package (a Cargo.toml): no `cargo test` to run"}]}
    homes = {_folder(member): _folder(item["root"]) for item in record.get("workspace") or []
             if item.get("tool") == "cargo" for member in item.get("members") or ()}
    roots = collections.defaultdict(list)
    for crate in crates:
        roots[homes.get(crate, crate)].append(crate)

    def tested(crate: str) -> bool:
        nested = [other for other in crates if other != crate and inside(other, crate)]
        own = [rel for rel in files if rel.endswith(".rs") and inside(rel, crate)
               and not any(inside(rel, other) for other in nested)]
        tests = posixpath.normpath(f"{crate}/tests")
        return any(inside(rel, tests) for rel in own) or any(_has_rust_test(read(rel) or "") for rel in own)

    runs, chains = [], []
    suites, gaps = _suites(record)
    # A suite of nextest is one of its folder's, with its own profile. It runs no doctest: `cargo test --doc` beside it
    # does. Of the suites of `cargo test`, the first by `dynamic.rank` stands for the folder.
    suites.sort(key=lambda suite: (dynamic.rank(suite[0]), not starts_nextest(suite[0]["argv"])))
    for root, members in sorted(roots.items()):
        if any(tested(crate) for crate in members):
            untargeted = [(test, command) for test, command, _ in suites if dynamic.slot(test)[0] == root
                          and cargo_target(test["argv"], root) is None]
            plain = next((test for test, _ in untargeted if not starts_nextest(test["argv"])), None)
            runs += [{"root": root, "runner": RUNNER, "argv": command, "declared_in": test["declared_in"]}
                     for test, command in untargeted if test is plain or starts_nextest(test["argv"])
                     ] or [{"root": root, "runner": RUNNER, "argv": ARGV}]
        else:
            gaps.append({"kind": "no_tests", "path": root, "detail": f"the crates of {root} hold no test (no "
                         "#[test] attribute, no file in tests/): no test runs their code"})
    # Cargo metadata supplies membership. A member or package-targeted CI suite can test a different feature set
    # from the workspace. Only an explicit invocation belongs here. The workspace already owns the convention.
    # A suite can stand outside its package's folder (`--manifest-path src-tauri/Cargo.toml`) or below it.
    member_roots = {crate for crate in crates if homes.get(crate, crate) != crate}
    nearest = nearest_first({*roots, *crates})
    held_runs = {(run["root"], run.get("declared_in"), tuple(run["argv"])) for run in runs}
    for test, command, _ in suites:
        root = dynamic.slot(test)[0]
        if not test.get("declared_in") or not command:
            continue
        package = _package(test["argv"], root)
        home = folder_of(nearest, package)
        missing = (f"the pre-map names no Cargo package that holds {package}" if home is None else
                   "" if root == "." or any(inside(rel, root) for rel in files) else f"the project has no folder {root}")
        if missing:
            gaps.append({"kind": "not_planned", "path": test["declared_in"], "root": root, "runner": RUNNER,
                         "detail": f"{test['declared_in']}: `{shlex.join(test['argv'])}` does not run: {missing}"})
        elif home in member_roots or home != root or cargo_target(test["argv"], root) is not None:
            key = (root, test["declared_in"], tuple(command))
            if key not in held_runs:
                held_runs.add(key)
                runs.append({"root": root, "runner": RUNNER, "argv": command, "declared_in": test["declared_in"]})
    planned = {(run.get("declared_in"), tuple(run["argv"])) for run in runs}
    gaps += [gap for test, command, widened in suites for gap in widened
             if (test.get("declared_in"), tuple(command)) in planned]
    runs.extend(dynamic.scripted(record, {*roots, *crates}))  # Cargo reads the runner's variable in any process
    for root in dict.fromkeys(run["root"] for run in runs):
        chains += [item for item in _toolchain(record.get("toolchains") or [], root) if item not in chains]
    return {"runs": runs, "gaps": gaps, "toolchains": chains}


def scripts(planned: dict) -> tuple[str, str, dict]:
    """The preparation's script, the execution's, and what the preparation needs beside them (`{files, hosts,
    gaps, tools}`: the downloads the copy carries, the hosts beside the registries, the toolchains no installer has,
    and an empty privileged tool phase. The project installs Rust during preparation as `container.NOBODY`)."""
    roots = list(dict.fromkeys(_package(run["argv"], run["root"]) for run in planned["runs"]))
    chains = preparation.toolchains(planned.get("toolchains") or [], required=("rust",))
    prepare = ["# dynamic-rust prepare", "set -u", f"mkdir -p {preparation.T}/bin {preparation.ENV['HOME']}",
               pkgconfig.SETUP, callgrind.SETUP, *chains["lines"], preparation.restore("cargo", roots)]
    execute = ["# dynamic-rust execute", "set -u", *(f"export {key}={value}" for key, value in ENV.items()),
               f"OUT={OUT}", "mkdir -p $OUT", tool_progress.FUNCTIONS,
               f'export DAODAN_PKG_CONFIG_MISSING="$OUT/{pkgconfig.RECORD}"',
               'rustc -V 2>/dev/null | awk \'NF>=2{print "rustc " $2}\' > $OUT/versions.txt || true',
               'cargo -V 2>/dev/null | awk \'NF>=2{print "cargo " $2}\' >> $OUT/versions.txt || true',
               *callgrind.recorder("$OUT"), 'if [ "$(cat $OUT/recorder.code)" = 0 ]; then']
    for number, run in enumerate(planned["runs"]):
        folder = shlex.quote(posixpath.normpath(f"{WORK}/{run['root']}"))
        # Test helpers also read Cargo's runner to start child binaries. A second Valgrind would change their command.
        runner = " ".join(["/usr/bin/env", "-u", RUNNER_VARIABLE, *callgrind.recorded("libtest", OUT, number)])
        execute.append(f'  {callgrind.ends(LIMIT)}; export {RUNNER_VARIABLE}="{runner}"')
        execute += callgrind.timed(number, f"( cd {folder} && exec timeout -k 30 {LIMIT} {shlex.join(run['argv'])} )",
                                   RUNNER, run["argv"], folder)
    execute += [f"  {line}" for line in callgrind.symbolize("$OUT")]
    return ("\n".join([*prepare, "exit 0"]) + "\n", "\n".join([*execute, "fi", "exit 0"]) + "\n",
            {**chains, "tools": {"lines": [], "caps": []}})


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def _outcome(run: dict, code: str, log: str, ended: str, memory: int = MEMORY,
             receipts: Sequence[dict] = ()) -> tuple[dict, list[dict]]:
    """One root's entry and its gaps, from its exit code, its log and the `receipts` of its programs: each test
    executable ends with a `test result:` line; none where the build failed. The entry's `tests` are the recorded run's."""
    results = RESULT.findall(log)
    tests = {"passed": sum(int(passed) for passed, _ in results), "failed": sum(int(failed) for _, failed in results)}
    entry = {"root": run["root"], "runner": run["runner"], "argv": run["argv"], "state": "not_started",
             "tests": tests}
    stop, passed = callgrind.stopped(entry, code, LIMIT, memory), callgrind.retold(entry, code, receipts)
    late = callgrind.explained(entry, passed)
    command = f"{' '.join(run['argv'])} in {run['root']}"
    tail = " | ".join(line.strip() for line in log.strip().splitlines()
                      if line.strip() and not line.startswith(("test ", "running ", "   Compiling")))[-600:]

    def gap(kind: str, detail: str) -> dict:
        return {"kind": kind, "path": run["root"], "detail": detail}

    if entry["exit_code"] is None:
        return entry, [gap("tests_not_started", f"{command}: the run ended before the tests' exit ({ended})")]
    if stop:
        if STARTED not in "\n" + log:  # stopped in the build: no test ran
            entry["state"] = "not_started"
        return entry, [stop, *late]
    if not results and not (run.get("script") and entry["exit_code"] == 0):  # a script's output is its own
        if entry["exit_code"]:
            return entry, [gap("tests_not_started", f"{command}: the tests did not start (exit code "
                                                    f"{entry['exit_code']}): {tail}")]
        entry["state"] = "no_tests"
        return entry, [gap("no_tests", f"{command} built no test executable to run")]
    entry["state"] = "ran"
    # A program's own lines can hold the failure of a run that one of its tests started: its receipt says whether it failed.
    # A failure in no receipt's lines is one that Cargo or rustdoc says, as for a doctest that does not compile.
    elsewhere = tests["failed"] - sum(row.get("printed", 0) for row in receipts)
    if entry["exit_code"] or callgrind.unexplained(receipts) or elsewhere > 0:
        return entry, [gap("tests_failed", f"{command}: recorded run exited {entry['exit_code']} "
                                           f"with {tests['failed']} reported test failures. {callgrind.checked(entry)}. "
                                           f"Calls before the failure are retained: {tail}"), *late]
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
    prepare, execute, needs = scripts(planned)

    def inputs() -> dict:
        return {**callgrind.inputs(),
                **{f"{preparation.IN}/{name}": preparation.fetched(url, digest, name)
                   for url, digest, name in needs["files"]}}

    codes: dict[str, str] = {}
    with container.phase_reporting(container.phase_listener(),
                                   read_status=lambda text: dynamic.capture_codes(codes, text)):
        result = container.run_in_container(
            project, ["sh", "-c", execute], image=IMAGE, out_dir=out_dir,
            prepare=["sh", "-c", prepare], outputs=[OUT],
            **preparation.resources(preparation.rust, project=project, least=MEMORY),
            timeout=BUILD + callgrind.SYMBOLIZE + len(runs) * (LIMIT + 60),
            engine=engine, inputs=inputs, tools=needs["tools"],
            registries=container.REGISTRIES + tuple(dict.fromkeys(  # with the hosts the project declares (`dynamic.run`)
                [*needs["hosts"], *(planned.get("declared") or {}).get("hosts", ())])))

    def stopped() -> bool:  # a run's command exited with an error
        return any(dynamic.read_code(back / f"tests-{number}.code", codes).split()[:1] not in ([], ["0"])
                   for number in range(len(runs)))

    package_gaps = pkgconfig.gaps(back) if result["state"] == "done" and stopped() else []
    if result["state"] == "gap":
        return {"state": "gap", "cause": result["cause"], "remedy": result["remedy"], "sites": [], "runs": [],
                "gaps": [], "facts": {}}
    prepared = _text(out_dir / "prepare.log")
    gaps = [*needs["gaps"], *preparation.log_gaps(prepared),
            *(result.get("gaps") or ()), *package_gaps]  # and what the copy left out (`container.copy_perimeter`)
    if result["state"] == "failed":
        return {"state": "failed", "cause": result.get("cause") or "the container run failed",
                "remedy": f"see prepare.log and execute.log in {out_dir}", "sites": [], "runs": [], "gaps": gaps,
                "facts": {}}
    failed = callgrind.recorder_failed(back, result["state"], codes)
    if failed:
        return {"state": "ran", "sites": [], "runs": [], "gaps": [*gaps, failed], "facts": {}}
    entries = []
    tool_versions = {
        words[0]: words[1]
        for line in _text(back / "versions.txt").splitlines()
        if len(words := line.split()) == 2 and words[0] in ("rustc", "cargo")
    }
    for number, run in enumerate(runs):
        entry, own = _outcome(run, dynamic.read_code(back / f"tests-{number}.code", codes),
                              _text(back / f"tests-{number}.log"), result["state"],
                              result.get("memory", MEMORY), callgrind.receipts(back / f"again-{number}.jsonl"))
        if tool_versions:
            entry["versions"] = dict(tool_versions)
        entries.append(entry)
        gaps += own
    sites, facts = callgrind.read(back, project, codes=codes)
    return {"state": "ran", "sites": sites, "runs": entries, "gaps": [*gaps, *callgrind.gaps(back, codes, facts)], "facts": facts}
