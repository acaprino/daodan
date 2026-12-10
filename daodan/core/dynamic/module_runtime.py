"""Requirements, test commands, and GUI events for a selected module in Kiri."""
from __future__ import annotations

import posixpath
import re
import shlex
from pathlib import Path

from daodan.core import confinement, preparation
from daodan.core.commands import GRADES
from daodan.core.preparation.base import folder
from daodan.core.preparation import node_runtime

TEST_TIMEOUT = 900
MARK = re.compile(rb"DAODAN-MODULE (\d{1,5}) (build|test|start) (\d{1,5}|-)(?: (\d{1,3}))?")
VERSION = re.compile(r"DAODAN-VERSION (\d{1,5}) (node|npm|bun|pnpm|yarn|java|python|pip) ([A-Za-z0-9._+\-]{1,60})")
ENV_FAILED = re.compile(r"^DAODAN-ENVIRONMENT (\d{1,5}) failed$", re.MULTILINE)
PREPARATION = {b"DAODAN-PREPARE toolchains": "toolchains", b"DAODAN-PREPARE dependencies": "dependencies",
               b"DAODAN-PREPARE jvm": "jvm"}  # a marker of the preparation -> the phase it opens
PHASES = ("node-restore", "node-generate", "prepare", "execute")  # the container's phases a run reports as they open
OUTCOMES = {None: "running", b"0": "passed"}  # a test's marker: no code while it runs, then its exit code
# The kernel counts the processes it kills in a container that reaches its memory limit (cgroup v2, `memory.events`,
# the line `oom_kill <n>`: docs.kernel.org/admin-guide/cgroup-v2.html). The script prints the count where it begins and
# after each build, test and start (`memory_line`): a step that ends with a higher count had a process killed for
# memory. `-` where the file is not there (cgroup v1): nothing is known, and nothing is said.
MEMORY_MARK = "DAODAN-MEMORY"
MEMORY_STEPS = ("begin", "build", "test", "start")
MEMORY_FUNCTION = ("daodan_memory() { echo \"" + MEMORY_MARK + " $1 $2 $3"
                   " $(sed -n 's/^oom_kill //p' /sys/fs/cgroup/memory.events 2>/dev/null | grep . || echo -)\"; }")


def tests(record: dict, one: dict, project: Path | str | None = None, choices=None) -> list[dict]:
    """The selected folder's declared suites. Keep the original cwd and argv where the pre-map has them."""
    from daodan.core import dynamic
    from daodan.core.dynamic import jvm

    root = posixpath.normpath(one["root"] or ".")
    jvm_tools = {program: tool for tool, programs in jvm.PROGRAMS.items() for program in programs}
    found = {}
    for test in record.get("tests") or ():
        if posixpath.normpath(test.get("root") or ".") != root:
            continue
        alternative = {**test, "kind": "tests", "root": root, "source": dynamic.source(test)}
        if test.get("grade") == GRADES["assistant"] and not any(
                dynamic._same(choice, alternative) for choice in choices or ()):
            continue
        path = test.get("declared_in") or ""
        if test.get("image"):
            continue  # Dockerfile test stages have their own runner before native apps
        argv = test.get("argv")
        # A project can publish the same test suite for two alternative JVM builds.
        program = posixpath.basename((argv or [test.get("runner") or ""])[0])
        if one.get("jvm") and program in jvm_tools and one["family"] != jvm_tools[program]:
            continue
        script = path.partition("package.json#scripts.")[2]
        if not argv and script:
            argv = ["npm", "run", script]
        row = {"root": root, "path": path, "runner": test.get("runner"), "argv": argv,
               **({"script": script} if script and not test.get("argv") else {})}
        found.setdefault(tuple(argv) if argv else (None, path), row)
    if project is not None:
        for run in _conventional_tests(record, one, Path(project)):
            path = run.get("declared_in") or run["root"] or "."
            for key, entry in tuple(found.items()):
                if (not entry["argv"] and entry["runner"] == run["runner"]
                        and entry["root"] == posixpath.normpath(run["root"] or ".")
                        and (not run.get("declared_in") or path == entry["path"])):
                    path = entry["path"]
                    del found[key]
            found.setdefault(tuple(run["argv"]), {"root": run["root"], "path": path, "argv": run["argv"]})
    return list(found.values())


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
             if any(preparation._inside(rel, root) for root in roots)]

    def read(rel: str) -> str | None:
        try:
            result = confinement.read_source(project, project / rel, 2**20)
        except (OSError, ValueError):
            return None
        return result[1].decode("utf-8", errors="replace") if result else None

    allowed = {**record, "tests": [test for test in record.get("tests") or ()
                                   if test.get("grade") != GRADES["assistant"]]}
    runs = [run for run in observer.plan(allowed, files, read)["runs"]
            if run.get("argv") and posixpath.normpath(run["root"] or ".") in roots
            and (not jvm_build or run.get("tool") == one["family"])]
    for run in runs:
        # The Python observer supplies its interpreter separately. Here argv must be a complete command.
        if observer is python and not run.get("script") and run["argv"][:1] == ["-m"]:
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


def test_lines(one: dict, number: int, scope: dict, out: str, *, wrap=None, path_prefix: str = "") -> list[str]:
    """Run each declared suite at the app's cwd. Exit status `c` gates that app's start."""
    lines = []
    for index, test in enumerate(one.get("verify") or ()):
        argv = test.get("argv")
        if test.get("script") and scope.get("manager") in ("pnpm", "yarn", "bun"):
            argv = [scope["manager"], "run", test["script"]]
        elif argv and (rewritten := preparation.base.rewrite_argv(
            preparation.TECHNOLOGIES.values(), {**test, "argv": argv}
        )) is not None:
            argv = rewritten
        command = shlex.join(argv) if argv else "exit 127"
        line = f"timeout -k 30 {TEST_TIMEOUT} sh -c {shlex.quote(command)}"
        cwd = folder(test.get("root") or one["root"])
        if wrap:
            line = wrap(f"cd {cwd} && {line}")
        lines += [
            f"echo 'DAODAN-MODULE {number} test {index}'",
            f"( cd {cwd} && {path_prefix}{node_runtime.prefix(scope)}{line} )"
            f" > {out}/verify-{number}-{index}.log 2>&1; t=$?",
            memory_line(number, "test", index),
            f'echo "DAODAN-MODULE {number} test {index} $t"',
            'if [ "$t" != 0 ]; then c=$t; fi',
        ]
    return lines


def results(log: str, number: int, verified: list[dict]) -> list[dict]:
    """One result for each required suite, including those a stopped container never reached."""
    codes = {}
    for line in log.encode().splitlines():
        match = MARK.fullmatch(line)
        if match and int(match[1]) == number and match[2] == b"test" and match[4] is not None:
            codes[int(match[3])] = int(match[4])
    return [
        {"path": test["path"], "state": ("passed" if codes.get(index) == 0 else
                                        "failed" if index in codes else "not_run"),
         **({"exit": codes[index]} if index in codes else {})}
        for index, test in enumerate(verified)
    ]


def versions(log: str, number: int) -> dict:
    return {match[2]: match[3] for line in log.splitlines() if (match := VERSION.fullmatch(line))
            and int(match[1]) == number}


class Progress:
    """Translate only Daodan's bounded status markers into `report(phase, **data)`: the phase and its data, no
    sentence (the words are the interface's, `viewer/app/notices.ts`). Raw container output stays in the run log."""

    def __init__(self, apps: list[dict], report):
        self.apps = {one.get("_index", index): one for index, one in enumerate(apps)}
        self.report = report
        self.pending = b""
        self.kills: int | None = None  # the kernel's count at the last memory mark (`memory_mark`)

    def __call__(self, phase: str, chunk: bytes | None) -> None:
        if chunk is None:
            self.pending = b""
            if phase in PHASES:
                self.report(phase)
            return
        if phase not in ("prepare", "execute"):
            return
        *lines, self.pending = (self.pending + chunk).split(b"\n")
        self.pending = self.pending[-256:]
        for line in lines:
            if phase == "prepare":
                if operation := PREPARATION.get(line):
                    self.report(operation)
                continue
            status = line.decode("ascii", errors="replace")
            if version := VERSION.fullmatch(status):
                if one := self.apps.get(int(version[1])):
                    root = one["root"] or "."
                    self.report("version", root=root, tool=version[2], version=version[3])
                continue
            if failed := ENV_FAILED.fullmatch(status):
                if one := self.apps.get(int(failed[1])):
                    root = one["root"] or "."
                    self.report("environment_failed", root=root)
                continue
            if mark := memory_mark(status):
                number, step, index, count = mark
                one = self.apps.get(number)
                if one and self.kills is not None and count > self.kills:
                    tests = one.get("verify") or ()
                    self.report("memory", root=one["root"] or ".", during=step,
                                **({"path": tests[index]["path"]} if index is not None and index < len(tests) else {}))
                self.kills = count
                continue
            match = MARK.fullmatch(line)
            one = self.apps.get(int(match[1])) if match else None
            if not one:
                continue
            root = one["root"] or "."
            if match[2] in (b"build", b"start"):
                self.report(match[2].decode("ascii"), root=root)
            elif match[3].isdigit() and (index := int(match[3])) < len(one.get("verify") or ()):
                path = one["verify"][index]["path"]
                self.report("test", root=root, path=path, outcome=OUTCOMES.get(match[4], "failed"))
