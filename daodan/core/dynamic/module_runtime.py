"""Requirements, test commands, and GUI events for a selected module in Kiri."""
from __future__ import annotations

import posixpath
import shlex
import string
import time
from pathlib import Path

from daodan.core import confinement, preparation, test_runners, tool_progress
from daodan.core.commands import GRADES
from daodan.core.paths import inside
from daodan.core.preparation.base import folder
from daodan.core.preparation import node_runtime
from daodan.core.tool_progress import count as _count

TEST_TIMEOUT = 900
TIMED_OUT = 124  # the status `timeout` (coreutils) gives when the command did not end in time
# The script's own status lines, read word by word (`module_mark`, `version_mark`, `environment_failed`): a line of
# a log has no grammar to parse, and each word is bounded before it is believed.
MARK, VERSION_MARK, ENVIRONMENT_MARK = "DAODAN-MODULE", "DAODAN-VERSION", "DAODAN-ENVIRONMENT"
COUNT = tool_progress.MARK.encode() + b" "
STEPS = ("build", "test", "start")
# A command may finish or stay alive without serving HTTP. A required check can leave any start unverified.
STARTED = ("ready", "completed", "running", "not_verified")
VERSION_TOOLS = ("node", "npm", "bun", "pnpm", "yarn", "java", "python", "pip", "uv", "rustc", "cargo")
VERSION_LETTERS = frozenset(string.ascii_letters + string.digits + "._+-")
PREPARATION = {b"DAODAN-PREPARE toolchains": "toolchains", b"DAODAN-PREPARE dependencies": "dependencies",
               b"DAODAN-PREPARE jvm": "jvm"}  # a marker of the preparation -> the phase it opens
PHASES = ("node-restore", "node-generate", "prepare", "execute")  # the container's phases a run reports as they open
OUTCOMES = {None: "running", 0: "passed"}  # a test's marker: no code while it runs, then its exit code
QUIT_EMPTY = ("pytest", "unittest")  # the runners whose code 5 says they ran no test (`quits_empty`)
SUMMARISED = ("pytest", "tox")  # the runners whose log is pytest's alone, whose summaries say what ran (`summarised`)
# The kernel counts the processes it kills in a container that reaches its memory limit (cgroup v2, `memory.events`,
# the line `oom_kill <n>`: docs.kernel.org/admin-guide/cgroup-v2.html). The script prints the count where it begins and
# after each build, test and start (`memory_line`): a step that ends with a higher count had a process killed for
# memory. `-` where the file is not there (cgroup v1): nothing is known, and nothing is said.
MEMORY_MARK = "DAODAN-MEMORY"
MEMORY_STEPS = ("begin", "build", "test", "start")
MEMORY_FUNCTION = ("daodan_memory() { echo \"" + MEMORY_MARK + " $1 $2 $3"
                   " $(sed -n 's/^oom_kill //p' /sys/fs/cgroup/memory.events 2>/dev/null | grep . || echo -)\"; }")


# The CPUs the phase received after pinning and those the machine shows (`nproc --all`). A tool that
# counts the machine's, not its own (Node's `os.cpus()`: Next.js before 16.5.0, 19 workers for chakra-ui's site on a
# machine of twenty), starts more workers than the container's memory holds: the memory gap says both numbers.
CPUS_MARK = "DAODAN-CPUS"
CPUS_LINE = f'echo "{CPUS_MARK} $DAODAN_CPUS $(nproc --all)"'


def cpus_seen(log: str) -> tuple[int, int] | None:
    """`(given, machine)` of the first line `CPUS_LINE` printed in `log`, None where there is none."""
    for line in log.splitlines():
        words = line.split(" ")
        if len(words) == 3 and words[0] == CPUS_MARK and (given := _count(words[1])) and (machine := _count(words[2])):
            return given, machine
    return None


def _site(test):
    from daodan.core import dynamic

    return dynamic.slot(test), dynamic.source(test), test.get("declared_in")


def _declarations(record, selected):
    """Match the arguments too. Two Python wrappers can have the same interpreter invocation."""
    from daodan.core.dynamic import python
    from daodan.core.premap import nextest

    matched, unresolved = {}, []
    for test in record.get("tests") or ():
        site = _site(test)
        allowed = selected.get(site)
        if not allowed:
            continue
        argv = tuple(test.get("argv") or ())
        if argv and argv not in allowed and test.get("runner") in ("pytest", "unittest", test_runners.DJANGO_RUNNER):
            argv = tuple(python.invocation(test)["argv"])
        if argv and argv not in allowed and test_runners.starts_nextest(argv):
            argv = tuple(nextest.observed(record, test)[0] or argv)
        if argv and argv not in allowed:
            continue
        key = site, argv
        prior = matched.setdefault(key, test)
        if prior is not None and prior.get("argv") != test.get("argv"):
            matched[key] = None  # The observed arguments cannot say which wrapper the person approved.
            slot, _, path = site
            unresolved.append({"root": slot[0], "runner": slot[1], "path": path, "argv": None})
    return [test for test in matched.values() if test is not None], unresolved


def tests(record: dict, one: dict, project: Path | str | None = None, choices=None) -> list[dict]:
    """Verify only selected suites. Standalone pilots can explicitly request all checks with choices=None."""
    from daodan.core import dynamic
    from daodan.core.dynamic import javascript, jvm, python
    from daodan.core.premap import nextest

    root = posixpath.normpath(one["root"] or ".")
    jvm_tools = {program: tool for tool, programs in jvm.PROGRAMS.items() for program in programs}
    resolved_project = Path(project).resolve() if project is not None else None

    def read_project(rel: str) -> str | None:
        if resolved_project is None:
            return None
        try:
            result = confinement.read_source(resolved_project, resolved_project / rel, 2**20)
        except (OSError, ValueError):
            return None
        return result[1].decode("utf-8", errors="replace") if result else None

    selected = {}
    for choice in choices or ():
        if choice.get("kind") == "tests" and choice.get("source"):
            # A choice names the selected source. Its 'by' records who made the choice, not the declaration.
            site = dynamic.slot(choice), choice["source"], choice.get("declared_in")
            selected.setdefault(site, set()).add(tuple(choice.get("argv") or ()))
    if choices is not None and not selected:
        return []

    declarations, unresolved = record.get("tests") or [], []
    if choices is not None:
        declarations, unresolved = _declarations(record, selected)

    found = {}
    for test in declarations:
        if posixpath.normpath(test.get("root") or ".") != root:
            continue
        argv, runner = test.get("argv"), test.get("runner")
        if argv and (runner == test_runners.NEXTEST_RUNNER or test_runners.starts_nextest(argv)):
            argv, runner = nextest.observed(record, test)[0], test_runners.RUST_RUNNER
            if argv is None:
                continue  # no command of `cargo test` runs it, and the container has no nextest
        alternative = {**test, "kind": "tests", "root": root, "source": dynamic.source(test),
                       "runner": dynamic.slot(test)[1], "argv": argv}
        if test.get("grade") == GRADES["assistant"] and not any(
                dynamic._same(choice, alternative) for choice in choices or ()):
            continue
        path = test.get("declared_in") or ""
        if test.get("image"):
            continue  # Dockerfile test stages have their own runner before native apps
        if argv and test.get("runner") == test_runners.DJANGO_RUNNER:
            inv = python.invocation(test)
            if not inv.get("script"):
                argv = ["python3", *inv["argv"]]
        # A project can publish the same test suite for two alternative JVM builds.
        program = posixpath.basename((argv or [test.get("runner") or ""])[0])
        if one.get("jvm") and program in jvm_tools and one["family"] != jvm_tools[program]:
            continue
        script = path.partition("package.json#scripts.")[2]
        if not argv and script:
            argv = ["npm", "run", script]
        browser_args = (
            javascript._browser_args({"root": root, "declared_in": path, "argv": test.get("argv")}, read_project)
            if test.get("runner") == "playwright" else []
        )
        row = {"root": root, "path": path, "runner": runner, "argv": argv,
               **({"deps": test["deps"]} if test.get("deps") else {}),
               **({"script": script} if script and not test.get("argv") else {}),
               **({"browser_args": browser_args} if browser_args else {})}
        found.setdefault(tuple(argv) if argv else (None, path), row)
    roots = {root, posixpath.normpath((one.get("jvm") or {}).get("root") or root)}  # of `_conventional_tests`
    if project is not None and (choices is None or any(folder in roots for (folder, _), *_ in selected)):
        for run in _conventional_tests({**record, "tests": declarations}, one, Path(project)):
            if choices is not None and _site(run) not in selected:
                continue
            path = run.get("declared_in") or run["root"] or "."
            # The suites of cargo-nextest take the place of the row that Cargo's own answer leaves without a command.
            instead = not run.get("declared_in") or run.get("runner") == test_runners.RUST_RUNNER
            for key, entry in tuple(found.items()):
                if (not entry["argv"] and entry["runner"] == run["runner"]
                        and entry["root"] == posixpath.normpath(run["root"] or ".")
                        and (instead or path == entry["path"])):
                    path = entry["path"]
                    del found[key]
            found.setdefault(tuple(run["argv"]), {"root": run["root"], "path": path, "argv": run["argv"],
                                                  **({"deps": run["deps"]} if run.get("deps") else {}),
                                                  **({"runner": run["runner"]} if run.get("runner") else {})})
    return [*found.values(), *(test for test in unresolved if test["root"] == root)]


def _conventional_tests(record: dict, one: dict, project: Path) -> list[dict]:
    """Reuse the dynamic observers' command planning for suites whose runner supplies the invocation."""
    from daodan.core.dynamic import dotnet, go, jvm, python, rust
    observer = {"cargo": rust, "go": go, "dotnet": dotnet, "python": python, "tox": python,
                "gradle": jvm, "maven": jvm, "ant": jvm, "sbt": jvm}.get(one.get("family"))
    if observer is None:
        return []
    project = project.resolve()
    root = posixpath.normpath(one["root"] or ".")
    jvm_build = one.get("jvm") or {}
    roots = {root, posixpath.normpath(jvm_build.get("root") or root)}
    files = [rel for rel in preparation.perimeter_files(project)
             if any(inside(rel, root) for root in roots)]

    def read(rel: str) -> str | None:
        try:
            result = confinement.read_source(project, project / rel, 2**20)
        except (OSError, ValueError):
            return None
        return result[1].decode("utf-8", errors="replace") if result else None

    allowed = {**record, "tests": [test for test in record.get("tests") or ()
                                   if test.get("grade") != GRADES["assistant"]]}
    # The gate records nothing: the Python observer's refusals for its recorder do not apply (C09.1).
    planned = observer.plan(allowed, files, read, **({"recorder": False} if observer is python else {}))
    runs = [run for run in planned["runs"]
            if run.get("argv") and posixpath.normpath(run["root"] or ".") in roots
            and (not jvm_build or run.get("tool") == one["family"])]
    for run in runs:
        # The Python observer supplies its interpreter separately. Here argv must be a complete command.
        if observer is python and not run.get("script"):
            run["argv"] = ["python3", *run["argv"]]
        if run.get("declared_in"):
            continue
        if run.get("tool") == "gradle":
            run["argv"] = [*run["argv"], "test"]
        if run.get("tool") == "maven":
            # The observer harvests traces from failing tests. Here Maven's exit code decides whether we start.
            run["argv"] = [word for word in run["argv"] if word != "-Dmaven.test.failure.ignore=true"]
    return runs


def memory_line(number: int | None, step: str, index: int | None = None) -> str:
    """The script's line that prints the kernel's count after `step` of the module `number` (`MEMORY_FUNCTION`)."""
    return f"daodan_memory {'-' if number is None else number} {step} {'-' if index is None else index}"


def memory_mark(line: str) -> tuple[int | None, str, int | None, int] | None:
    """`(module, step, test index, count)` of a line `memory_line` printed, None for any other line and for one whose
    count the kernel did not give. Its own marker of five words: no grammar to parse."""
    parts = line.split()
    if len(parts) != 5 or parts[0] != MEMORY_MARK or parts[2] not in MEMORY_STEPS or not parts[4].isdigit():
        return None
    if not all(word == "-" or word.isdigit() for word in (parts[1], parts[3])):
        return None
    return (None if parts[1] == "-" else int(parts[1]), parts[2], None if parts[3] == "-" else int(parts[3]),
            int(parts[4]))


def memory_kills(log: str) -> set[tuple[int, str, int | None]]:
    """The steps `(module, step, test index)` of `log` during which the kernel killed a process at the container's
    memory limit: those whose count is above the one printed before them."""
    killed, before = set(), None
    for line in log.splitlines():
        mark = memory_mark(line)
        if mark is None:
            continue
        number, step, index, count = mark
        if before is not None and count > before and number is not None:
            killed.add((number, step, index))
        before = count
    return killed


def package_manager(scope: dict) -> str:
    """Run a package script with the manager of the restore that owns the folder."""
    manager = scope.get("manager")
    return manager if manager in ("pnpm", "yarn", "bun") else "npm"


# The clock probe starts no worker pool and needs no CPU or heap setting. The enclosing module's
# shape limits the process. A cgroup kill appears in runner.memory_gap through the existing counters.
# GNU date in the pinned preparation image and the gateway share the Kiri VM clock.
CONTACT_BEGIN = 'daodan_begin=$(/usr/bin/date +%s%3N)'


def contact_end(phase: str) -> str:
    return f'echo "DAODAN-CONTACT-${{daodan_contact:-}} {phase} $daodan_begin $(/usr/bin/date +%s%3N)"'


def test_lines(one: dict, number: int, scope: dict, out: str, *, wrap=None) -> list[str]:
    """Run each declared suite at the app's cwd. A suite prints its own exit code and stops nothing: the start is
    tried after a failed one too, and the module is then `not_verified` (`runner.run_processes`)."""
    from daodan.core.dynamic import python

    lines = []
    for index, test in enumerate(one.get("verify") or ()):
        argv = test.get("argv")
        if test.get("script"):
            argv = [package_manager(scope), "run", test["script"]]
        elif argv and (rewritten := preparation.base.rewrite_argv(
            preparation.TECHNOLOGIES.values(), {**test, "argv": argv}
        )) is not None:
            argv = rewritten
        command = shlex.join(python.counted(argv) or argv) if argv else "exit 127"
        screen = preparation.base.command_prefix(preparation.TECHNOLOGIES.values(), one)
        line = f"timeout -k 30 {TEST_TIMEOUT} {screen}sh -c {shlex.quote(command)}"
        cwd = folder(test.get("root") or one["root"])
        if wrap:
            line = wrap(f"cd {cwd} && {line}")
        log = f"{out}/verify-{number}-{index}.log"
        node = (f' NODE_OPTIONS="--require {preparation.IN}/{tool_progress.NODE_NAME}${{NODE_OPTIONS:+ $NODE_OPTIONS}}"'
                if test.get("runner") in tool_progress.NODE_RUNNERS else "")
        lines += [
            f"echo 'DAODAN-MODULE {number} test {index}'",
            tool_progress.watch(number, test.get("runner"), log, argv or (), cwd),
            CONTACT_BEGIN,
            f"( cd {cwd} && export"
            f' PYTHONPATH="{tool_progress.READERS}${{PYTHONPATH:+:$PYTHONPATH}}"{node}'
            f" && {preparation.dotnet.counted(argv or ())}{node_runtime.prefix(scope)}{line} )"
            f" > {log} 2>&1; t=$?",
            contact_end("test"),
            tool_progress.UNWATCH,
            memory_line(number, "test", index),
            f'echo "DAODAN-MODULE {number} test {index} $t"',
        ]
    return lines


def module_mark(line: str) -> tuple[int, str, int | None, int | None] | None:
    """`(module, step, test index, exit code)` of a line `DAODAN-MODULE <module> <step> <index|-> [<code>]`, None for
    any other line."""
    words = line.split(" ")
    if len(words) not in (4, 5) or words[0] != MARK or words[2] not in STEPS:
        return None
    number, index = _count(words[1]), _count(words[3])
    code = _count(words[4], 3) if len(words) == 5 else None
    if number is None or (index is None and words[3] != "-") or (len(words) == 5 and code is None):
        return None
    return number, words[2], index, code


def version_mark(line: str) -> tuple[int, str, str] | None:
    """`(module, tool, version)` of a line `DAODAN-VERSION <module> <tool> <version>`, None for any other line."""
    words = line.split(" ")
    if len(words) != 4 or words[0] != VERSION_MARK or words[2] not in VERSION_TOOLS:
        return None
    number = _count(words[1])
    if number is None or not 1 <= len(words[3]) <= 60 or not VERSION_LETTERS.issuperset(words[3]):
        return None
    return number, words[2], words[3]


def environment_mark(line: str) -> tuple[int, str] | None:
    """`(module, state)` of a line `DAODAN-ENVIRONMENT <module> passed|failed`, None for any other line."""
    words = line.split(" ")
    if len(words) != 3 or words[0] != ENVIRONMENT_MARK or words[2] not in ("passed", "failed"):
        return None
    number = _count(words[1])
    return None if number is None else (number, words[2])


def environment_failed(line: str) -> int | None:
    """The module of a line `DAODAN-ENVIRONMENT <module> failed`, None for any other line."""
    mark = environment_mark(line)
    return mark[0] if mark and mark[1] == "failed" else None


def environments(log: str) -> dict[int, str]:
    """How each module's environment check ended, by module: a module with no check has no entry."""
    return dict(mark for line in log.splitlines() if (mark := environment_mark(line)))


def failed_environments(log: str) -> set[int]:
    return {number for number, state in environments(log).items() if state == "failed"}


def _runners(test: dict) -> tuple[str | None, str | None]:
    """A required suite's runner and the runner its command starts (`premap.python_tests.runner`), so that a
    `python -m pytest` the person typed is the pre-map's `pytest`."""
    from daodan.core.premap import python_tests
    return test.get("runner"), python_tests.runner(test.get("argv") or [])[0]


def quits_empty(test: dict) -> bool:
    """Whether a required suite's code 5 says that it ran no test: pytest's, and unittest's from Python 3.12."""
    return any(name in QUIT_EMPTY for name in _runners(test))


def summarised(test: dict) -> bool:
    """Whether a required suite's log is pytest's alone (`SUMMARISED`), so that its summaries say whether a test ran:
    a script that runs pytest beside another runner has tests Daodan does not count."""
    label, command = _runners(test)
    return label in SUMMARISED or command == "pytest"


def results(log: str, number: int, verified: list[dict], read=None) -> list[dict]:
    """One result for each required suite, including those a stopped container never reached: `passed` (code 0),
    `failed`, `not_run`, or `no_tests` for a suite that ran no test: code 5 from a runner that says so with it
    (`quits_empty`), or code 0 with pytest's summaries only skipped or deselected (`read(index)` the suite's log) where
    the log is pytest's alone (`summarised`). Any other `passed` means code 0."""
    from daodan.core.dynamic import python
    codes = {}
    for line in log.splitlines():
        mark = module_mark(line)
        if mark and mark[0] == number and mark[1] == "test" and mark[2] is not None and mark[3] is not None:
            codes[mark[2]] = mark[3]

    def state(index: int, test: dict) -> str:
        code = codes.get(index)
        if code is None:
            return "not_run"
        if code == 5 and quits_empty(test) or (code == 0 and read is not None and summarised(test)
                                               and python.ran_none(read(index) or "")):
            return "no_tests"
        return "passed" if code == 0 else "failed"

    return [{"path": test["path"], "state": state(index, test), **({"exit": codes[index]} if index in codes else {})}
            for index, test in enumerate(verified)]


def voices(planned: list[dict]) -> list[dict]:
    """The report of a module, one row per voice in the order the execute script runs them (`environment`, `build`,
    `test:<index>`, `start`), each `{voice, state, exit_code?, gap?}` as it ended: `passed`, `failed`, `no_tests` or
    `not_run`. A voice after the first failed one it waits for (the script's `c`) is `not_run` with `after`, that
    voice: everything waits for the environment and the build. A test stops nothing, neither another test nor the
    start. The same rows for every plan, the base one included."""
    blocked, rows = None, []
    for row in planned:
        if blocked:
            row = {"voice": row["voice"], "state": "not_run", "after": blocked}
        rows.append({key: value for key, value in row.items() if value is not None})
        if row["state"] == "failed" and blocked is None and row["voice"].partition(":")[0] != "test":
            blocked = row["voice"]
    return rows


def versions(log: str, number: int) -> dict:
    return {mark[1]: mark[2] for line in log.splitlines() if (mark := version_mark(line)) and mark[0] == number}


class Progress:
    """Translate only Daodan's bounded status markers into `report(phase, **data)`: the phase and its data, no
    sentence (the words are the interface's, `viewer/app/notices.ts`). Raw container output stays in the run log.
    How far the tool of the phase is (`tool_progress.mark`) is the same phase again, with `unit`, `done` and, where the
    tool knows it, `total`: the last value of what came, at most once in `COUNTED` seconds, whoever printed it. When the
    count ends inside the phase, `unit` is None once."""

    COUNTED = 1  # the script says one every `tool_progress.EVERY` seconds: faster is a project that prints the line

    def __init__(self, apps: list[dict], report):
        self.apps = {one.get("_index", index): one for index, one in enumerate(apps)}
        self.report = report
        self.pending = b""
        self.kills: int | None = None  # the kernel's count at the last memory mark (`memory_mark`)
        self.opened: tuple[str, dict] = ("", {})  # the phase under way
        self.counted, self.counting = float("-inf"), False

    def _open(self, phase: str, **data) -> None:
        self.opened, self.counting = (phase, data), False
        self.report(phase, **data)

    def _far(self, run: int, how: dict) -> None:
        """The phase under way again, with how far the tool of `run` is, or that it says it no more."""
        now = time.monotonic()
        if (now - self.counted < self.COUNTED if how else not self.counting) or (self.apps and run not in self.apps):
            return
        self.counted, self.counting = now if how else self.counted, bool(how)
        phase, data = self.opened
        root = {"root": self.apps[run]["root"] or "."} if self.apps and how else {}  # the next suite may count nothing
        self.report(phase, **{**root, **data, **(how or {"unit": None})})

    def __call__(self, phase: str, chunk: bytes | None) -> None:
        if chunk is None:
            # The two phases that make a container are its preparation, said once: what the last one did is over.
            phase = "prepare" if phase in ("own", "tools") else phase
            said = self.opened == (phase, {}) and not self.counting
            self.pending, self.opened, self.counting = b"", (phase, {}), False
            if phase in PHASES and not said:
                self._open(phase)
            return
        if phase not in ("prepare", "execute"):
            return
        *lines, self.pending = (self.pending + chunk).split(b"\n")
        self.pending = self.pending[-256:]
        far = None
        for line in lines:
            if line.startswith(COUNT):
                far = tool_progress.mark(line.decode("ascii", errors="replace")) or far
                continue
            if phase == "prepare":
                if operation := PREPARATION.get(line):
                    self._open(operation)
                continue
            status = line.decode("ascii", errors="replace")
            if version := version_mark(status):
                if one := self.apps.get(version[0]):
                    root = one["root"] or "."
                    self._open("version", root=root, tool=version[1], version=version[2])
                continue
            if (failed := environment_failed(status)) is not None:
                if one := self.apps.get(failed):
                    root = one["root"] or "."
                    self._open("environment_failed", root=root)
                continue
            if mark := memory_mark(status):
                number, step, index, count = mark
                one = self.apps.get(number)
                if one and self.kills is not None and count > self.kills:
                    tests = one.get("verify") or ()
                    self._open("memory", root=one["root"] or ".", during=step,
                               **({"path": tests[index]["path"]} if index is not None and index < len(tests) else {}))
                self.kills = count
                continue
            module = module_mark(status)
            one = self.apps.get(module[0]) if module else None
            if not one:
                continue
            root, (_, step, index, code) = one["root"] or ".", module
            if step != "test":
                self._open(step, root=root)
            elif index is not None and index < len(one.get("verify") or ()):
                test = one["verify"][index]
                outcome = "no_tests" if code == 5 and quits_empty(test) else OUTCOMES.get(code, "failed")
                self._open("test", root=root, path=test["path"], outcome=outcome)
            far = None
        if far:
            self._far(*far)
