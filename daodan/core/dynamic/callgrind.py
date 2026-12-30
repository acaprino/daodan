"""Valgrind's Callgrind as the recorder of native code's tests: what the Rust and the C and C++ observers share.

Callgrind runs the compiled tests as they are, with no rebuild, and counts every call instruction the program
executes and the function it enters, whatever the call goes through (a function pointer, a trait object, a
virtual method): valgrind.org/docs/manual/cl-manual.html. It needs no ptrace, no perf event and no kernel
tracing (it runs the program in its own process), so an unprivileged container runs it; only Memcheck needs
the C library's symbols (`m_redir.c`), and Callgrind is not Memcheck. Valgrind is adopted as Ubuntu builds it
for the image's release (`VALGRIND`: the image is Ubuntu 24.04), pinned by version and sha256, GPL-2.0-or-later,
taken from the Ubuntu archive's pool, else from Launchpad's librarian (one file, one digest: `fetched`), unpacked
in the preparation and never installed in the system. Its cost: a run is tens of times slower, and its
threads run one at a time. It maps a program's main stack down to one page below its arguments
(initimg-linux.c, `setup_client_stack`) and grows it on a fault below only when the kernel reports SEGV_MAPERR,
as Linux does (m_signals.c, `extend_stack_if_appropriate`); no option changes either. The gVisor of a Modal
Sandbox reports SEGV_ACCERR there (`--trace-signals`, measured on 16 November 2026; gVisor's KVM platform does
so for any write, pkg/sentry/platform/kvm/machine_amd64.go), and --main-stacksize, --max-stackframe,
--aspace-minaddr or the stack's ulimit change nothing: a program dies at its start, in ld.so, once its main
stack outgrows those pages, and `recorder_failed` and `gaps` say why (`_cause`). Modal's Functions and its VM
Sandboxes (measured; the pipeline's driver gives the native observers those, `modal_pipeline.vm`) and Daodan's
Kiri (runc, Linux's semantics) report SEGV_MAPERR.

Where the observer can put a program before each command that starts tests (`recorded`: Cargo's runner, CTest),
`callgrind_run.py` runs that command under Callgrind and then, once and at normal speed, each test that ran out of
time there, in the same container after the program it is of. `receipts` reads what it says, `retold` puts it beside
the recorded run, whose totals and calls stay as they were, `explained` is the gap that names those tests, and `checked`
what the gap of a failure says of them.

Each traced process writes `callgrind.out.<pid>` (`OPTIONS`); after the tests `callgrind_sites.py`, in the
container, turns them into call sites with their columns, which Callgrind does not write, by the objects' DWARF
line tables, as many at once as the container has CPUs. elfutils reads these (`ELFUTILS`, GPL-3.0-or-later, from the
Ubuntu archive as Valgrind is): binutils' `addr2line` gives no column, and pyelftools, the reader until 26 December 2026,
took 19 s for the test program of Axum (benchmarks/recording-time). `read`, on the host, places each site on the project's
source as tree-sitter reads it, as the snapshot does: a site is the call expression a compiler's column names
(its start, its callee's name or its arguments: compilers differ), at its callee's last name; a callee of the
project is the function or closure whose header holds the line it was entered at (with none there, its name on
that line and no column), and any other is external, with the package its file is in. Valgrind runs with no
gdbserver (`--vgdb=no`: no FIFO, no polling). Not seen, and counted by cause: a call the compiler inlined (no call
instruction), a call written inside a macro's arguments or made by an operator or a destructor (no call
expression there: Rust's `assert_eq!(f(x), y)` is one), code without line tables. Not seen and not counted: the calls of
a traced program that becomes another one (`exec`), whose trace takes the place of its own, and those of a child made by
`fork` alone and killed, for which Callgrind has made no file yet.
"""
from __future__ import annotations

import collections
import json
import math
import posixpath
import re
from collections.abc import Sequence
from pathlib import Path

from daodan.core import confinement
from daodan.core import dynamic
from daodan.core import preparation, tool_progress

VALGRIND_VERSION = "3.22.0"
VALGRIND = (("https://archive.ubuntu.com/ubuntu/pool/main/v/valgrind/valgrind_3.22.0-0ubuntu3_amd64.deb",
             "https://launchpad.net/ubuntu/+archive/primary/+files/valgrind_3.22.0-0ubuntu3_amd64.deb"),
            "744e081e5cf3d5c598b499dbb7d2250ea3f2869dde4a4d7b231fe6114f347d7d", "valgrind.deb")  # Ubuntu noble's,
# its sources in order: the archive's pool, then Launchpad's librarian
# Ubuntu 26.04's: the image's own release has 0.190, and before 0.191 `eu-addr2line` finds nothing in an object with no
# `.debug_aranges` (its NEWS), which clang does not write. They need glibc 2.38, and the image has 2.39.
ELFUTILS_VERSION = "0.194"
ELFUTILS = tuple(((f"https://archive.ubuntu.com/ubuntu/pool/main/e/elfutils/{name}_0.194-4_amd64.deb",
                   f"https://launchpad.net/ubuntu/+archive/primary/+files/{name}_0.194-4_amd64.deb"), digest, f"{name}.deb")
                 for name, digest in (
                     ("elfutils", "6c0ee6543c4bcb2cd2225baabf433ab25a7f5bbb3d3b0f3c2a9497331ece8fa6"),
                     ("libdw1t64", "5b3812ee2a663fef35e71fc1b9d6e29379bf9c38ac67ec954390e117513234b7"),
                     ("libelf1t64", "c2feae172b14d2a8317348023c5e0b6572314c097a9f7b8225c62b0988cc8d92")))
# The symbols of the image's own dynamic linker, one file of the C library's debug package. Callgrind tells its resolver by
# its name, which the image's file does not have, and without it gives the resolver the first call of each function of a
# shared library (`callgrind_sites.py`). The version is the one of the image's libc6: another `IMAGE` needs its own. The
# archive's pool keeps the last version alone: Launchpad's librarian and Ubuntu's snapshots have it. A package of the
# project's CI can bring a later libc6. Where it is `valgrind`, APT brings that one's symbols too, and Valgrind finds them.
LOADER_VERSION = "2.39-0ubuntu8.9"
LOADER = ((f"https://launchpad.net/ubuntu/+archive/primary/+files/libc6-dbg_{LOADER_VERSION}_amd64.deb",
           f"https://snapshot.ubuntu.com/ubuntu/20261112T000000Z/pool/main/g/glibc/libc6-dbg_{LOADER_VERSION}_amd64.deb"),
          "c4b086cef3a6bbb6a90299969b3c0bf3867f40cb8e9bbbb0edfe5ae23f2c04f0", "libc6-dbg.deb")
READER, RUN = (Path(__file__).with_name(name) for name in ("callgrind_sites.py", "callgrind_run.py"))
IN, T, WORK = preparation.IN, preparation.T, "/work"
VALGRIND_BIN = f"{T}/valgrind/usr/bin/valgrind"
TRACES = "/tmp/daodan-callgrind"  # the traced processes' outputs: large, read in the container and left there
# Whole addresses and no source line: the reader then goes from call to call and skips the cost of each instruction, nine
# tenths of a trace. ripgrep's traces are a fifth larger so (1070 MB, 893 with a line and an address relative to the one
# before) and are read in a quarter of the time (benchmarks/recording-time).
OPTIONS = ["-q", "--tool=callgrind", "--vgdb=no", "--dump-instr=yes", "--dump-line=no", "--compress-pos=no",
           f"--extra-debuginfo-path={T}/loader",
           "--trace-children=yes", f"--trace-children-skip=/usr/*,/bin/*,/sbin/*,{T}/*",  # the system's, Daodan's
           f"--callgrind-out-file={TRACES}/callgrind.out.%p", f"--log-file={TRACES}/valgrind.%p.log"]
SETUP = (f"{{ mkdir -p {T}/valgrind && dpkg-deb -x {IN}/valgrind.deb {T}/valgrind ; }} >&2"
         f" || echo 'DAODAN-MISSING valgrind@{VALGRIND_VERSION}' >&2\n"
         f"{{ {' && '.join([f'mkdir -p {T}/elfutils', *(f'dpkg-deb -x {IN}/{name} {T}/elfutils' for *_, name in ELFUTILS)])}"
         f" ; }} >&2 || echo 'DAODAN-MISSING elfutils@{ELFUTILS_VERSION}' >&2\n"
         # where Valgrind looks for the debug file an object names (m_debuginfo/readelf.c): the object's own folder, below
         # `--extra-debuginfo-path`. The package names each by the object's build id, its first two digits a folder.
         "{ so=$(readlink -f /lib64/ld-linux-x86-64.so.2) && id=$(readelf -n \"$so\" | sed -n 's/.*Build ID: ..//p')"
         f" && dpkg-deb -x {IN}/{LOADER[2]} {T}/libc6-dbg && mkdir -p \"{T}/loader$(dirname \"$so\")\""
         f" && cp {T}/libc6-dbg/usr/lib/debug/.build-id/??/\"$id\".debug \"{T}/loader$(dirname \"$so\")/\" ; }} >&2"
         f" || echo 'libc6-dbg {LOADER_VERSION} has no symbols for the dynamic linker of this image' >&2")
SYMBOLIZE = 900  # the seconds the reading of the traces may take
LANGUAGE = {".rs": "rust", ".c": "c", **{suffix: "cpp" for suffix in (
    ".cc", ".cpp", ".cxx", ".c++", ".h", ".hh", ".hpp", ".hxx", ".h++", ".inl", ".ipp", ".tpp", ".cppm", ".ixx")}}
PROJECT_FILES = {technology: tuple(f"*{suffix}" for suffix, language in LANGUAGE.items() if language == name)
                 for technology, name in (("rust", "rust"), ("c", "c"), ("cplusplus", "cpp"))}
AGAIN = {"passed", "failed", "timeout", "not_run"}  # how a second run of a test ends (`callgrind_run.py`)
NAMES = 10  # the tests a gap names: its run has them all
CALLABLES = {"function_item": "", "function_definition": "", "closure_expression": "(closure)",
             "lambda_expression": "(lambda)"}
NAMED = {"scoped_identifier": "name", "field_expression": "field", "qualified_identifier": "name",
         "generic_function": "function", "template_function": "name", "template_method": "name"}
DECLARATORS = ("identifier", "field_identifier", "qualified_identifier", "destructor_name", "operator_name")
RUSTC = re.compile(r"^/rustc/[0-9a-f]+/library/([^/]+)/")
REGISTRY = re.compile(r"/registry/src/[^/]+/([^/]+)-(\d+\.\d+\.\d+[^/]*)/")
CHECKOUT = re.compile(r"/git/checkouts/([^/]+)-[0-9a-f]+/[^/]+/")
MALFORMED = "a record that is not what the reader writes"  # the project's processes write in the folder too
OUTSIDE, NOT_READ, NOT_AT_CALL, AMBIGUOUS = ("made outside the project", "a file tree-sitter does not read",
                                             "not at a call expression", "more than one call at the position")
ACCERR = "Bad permissions for mapped region"  # how Valgrind words a fatal SIGSEGV whose code is SEGV_ACCERR


def fetched(sources, digest: str, name: str) -> Path:
    """The file of `digest` from the first of `sources` that serves it (`preparation.fetched`: downloaded once into
    the shared directory under the file's own name, the same at every source, and checked): one source's outage
    costs no run. A Gap that names each source's failure where none serves it."""
    from daodan.core import container
    causes = []
    for url in sources:
        try:
            return preparation.fetched(url, digest, name)
        except container.Gap as gap:
            causes.append(gap.cause)
    raise container.Gap("; ".join(causes), "check the network")


def inputs() -> dict:
    """What the copy carries: the reader of the traces and the runner of the tests, Valgrind, elfutils and the dynamic
    linker's symbols, downloaded once and checked. Without the last the tests run all the same: `gaps` says what is lost."""
    from daodan.core import container
    found = {f"{IN}/{READER.name}": READER, f"{IN}/{RUN.name}": RUN,
             **{f"{IN}/{package[2]}": fetched(*package) for package in (VALGRIND, *ELFUTILS)}}
    try:
        found[f"{IN}/{LOADER[2]}"] = fetched(*LOADER)
    except container.Gap:
        pass
    return found


def recorder(out: str) -> list[str]:
    """The execution's lines before the tests: Valgrind from its unpacked folder, and a traced `true` that says
    whether it runs here (`recorder.code`, `recorder.log`)."""
    return [f"export VALGRIND_LIB=$(dirname \"$(find {T}/valgrind -name callgrind-amd64-linux | head -n 1)\")",
            f"mkdir -p {TRACES}", f"{{ uname -r; dmesg | head -n 1; }} > {out}/kernel 2>/dev/null",
            f"{VALGRIND_BIN} -q --tool=callgrind --vgdb=no --callgrind-out-file=/dev/null true"
            f" > {out}/recorder.log 2>&1",
            f"echo $? > {out}/recorder.code",
            f"printf 'DAODAN-CODE recorder.code %s\\n' \"$(cat {out}/recorder.code)\""]


def ends(limit: int) -> str:
    """The shell's line as a run starts, for the words of `recorded`: when `timeout` stops it, `limit` seconds from now."""
    return f"ends=$(( $(date +%s) + {limit} ))"


def recorded(runner: str, out: str, number: int) -> list[str]:
    """The words before a command of run `number` that starts tests: it runs under Callgrind, then `callgrind_run.py`
    runs again without it each test that `runner` says ran out of time, in the time the run has left, and leaves its
    receipts in `out`. They go between double quotes: `$ends` is the shell's (`ends`), and none holds a character it reads
    there or a space."""
    words = [VALGRIND_BIN, *OPTIONS]
    # the image's own Python: the project's can come before it on PATH
    return ["/usr/bin/python3", "-I", f"{IN}/{RUN.name}", "$ends", runner, f"{out}/again-{number}.jsonl", str(len(words)),
            *words]


def symbolize(out: str) -> list[str]:
    """The execution's lines after the tests: the traces read into `calls.json`, and what Valgrind said."""
    return [f"s=$(date +%s); timeout {SYMBOLIZE} /usr/bin/python3 -I {IN}/{READER.name} {T}/elfutils {TRACES} {WORK}"
            f" {out}/calls.json > {out}/sites.log 2>&1",
            f'echo "$? $(( $(date +%s) - s ))" > {out}/sites.code',
            f"printf 'DAODAN-CODE sites.code %s\\n' \"$(cat {out}/sites.code)\"",
            f"for f in {TRACES}/valgrind.*.log; do [ -s \"$f\" ] && head -n 5 \"$f\"; done"
            f" > {out}/valgrind.log 2>/dev/null"]


def gaps(back: Path, codes: dict[str, str] | None = None, facts: dict | None = None) -> list[dict]:
    """What the recorder's own files say went wrong: the reading of the traces, the programs it could not read, those
    gone and the traces cut short (`read`'s `facts`), Valgrind's messages."""
    out = []
    lines, facts = _text(back / "sites.log").strip().splitlines(), facts or {}
    said = " | ".join(line[-400:] for line in lines[-3:])
    if dynamic.read_code(back / "sites.code", codes).split()[:1] != ["0"]:
        out.append({"kind": "recorder_failed", "detail": f"the traces were not read, so no call is observed: {said}"})
    elif said:
        out.append({"kind": "recorder_messages",
                    "detail": f"the line tables of {len(lines)} programs or libraries were not read, so their calls are not "
                              f"observed: {said}"})
    if gone := facts.get("gone"):
        out.append({"kind": "recorder_messages",
                    "detail": f"{gone} programs were no longer there when the traces were read, so their calls are not observed: "
                              "rustdoc, for one, deletes the program of each documentation example as it ends"})
    if cut := facts.get("cut"):
        out.append({"kind": "recorder_messages",
                    "detail": f"{cut} of {facts['processes']} programs were killed, or became another program, before Callgrind "
                              "had written their whole trace: their other calls are not observed"})
    if nameless := facts.get("nameless"):
        out.append({"kind": "recorder_messages",
                    "detail": f"{nameless} calls of the project enter code with no name, so the function they reach is not known: "
                              "the table that links a shared library, where the symbols of the container's dynamic linker "
                              "(libc6-dbg) were not found or the trace was cut short, or code made as the program runs"})
    text = _text(back / "valgrind.log")
    said = [line.strip() for line in text.splitlines() if line.strip()]
    if said:
        out.append({"kind": "recorder_messages",
                    "detail": f"Valgrind wrote {len(said)} lines, a process it could not run among the causes: "
                              + _cause(back, text) + " | ".join(said[:6])[:600]})
    return out


def _cause(back: Path, said: str) -> str:
    """The sentence that names why Valgrind stopped a program at its start, where its words and the kernel say it
    (`uname -r` and the first line of dmesg, which gVisor fills): a fault below the main stack reported as
    SEGV_ACCERR under gVisor (the module's docstring)."""
    kernel = _text(back / "kernel")
    if ACCERR not in said or "gvisor" not in kernel.lower():
        return ""
    return (f"under gVisor ({kernel.split(chr(10), 1)[0].strip()}) a fault below a program's main stack comes as "
            "SEGV_ACCERR, where Linux says SEGV_MAPERR, so Valgrind cannot grow that stack and the program dies at "
            "its start; Daodan's Kiri (runc) runs it: ")


def recorder_failed(back: Path, state: str, codes: dict[str, str] | None = None) -> dict | None:
    """The gap of a Valgrind that does not run here, None where it does."""
    if dynamic.read_code(back / "recorder.code", codes).strip() == "0":
        return None
    text = _text(back / "recorder.log")
    lines = [line.strip() for line in text.strip().splitlines()]  # from Valgrind's verdict, its backtrace after
    start = next((n for n, line in enumerate(lines) if "Process terminating" in line), max(len(lines) - 8, 0))
    said = " | ".join(lines[start:start + 8])[-600:]
    return {"kind": "recorder_failed",
            "detail": f"Valgrind did not run here, so no test ran ({state}): {_cause(back, text)}{said}"}


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def timed(number: int, line: str, tool: str, argv: Sequence[str] = (), folder: str = "") -> list[str]:
    """Run `number`'s execution lines: `line`, its output in `tests-<number>.log` and, as it runs, how far `tool` says
    there that it is, of the total `argv` has in `folder` (`tool_progress`), then its exit code, its seconds and when it
    started in `tests-<number>.code`."""
    log = f"$OUT/tests-{number}.log"
    return [f"  {tool_progress.watch(number, tool, log, argv, folder)}",
            f"  s=$(date +%s); {line} > {log} 2>&1",
            f'  echo "$? $(( $(date +%s) - s )) $s" > $OUT/tests-{number}.code',
            f"  printf 'DAODAN-CODE tests-{number}.code %s\\n' \"$(cat $OUT/tests-{number}.code)\"",
            f"  {tool_progress.UNWATCH}"]


def stopped(entry: dict, given: str, limit: int, memory: int) -> dict | None:
    """Fill `entry`'s `exit_code` and `seconds` from its code file's text `given`; where the run was stopped, its
    `state` (`timeout` at the limit, `killed` before it: the memory limit, most often) and the gap that says so."""
    code, seconds, *_started = [*given.split(), "", ""]
    entry["exit_code"] = int(code) if code.isdigit() else None
    entry["seconds"] = int(seconds) if seconds.isdigit() else None
    command = f"{' '.join(entry['argv'])} in {entry['root']}"
    stop = dynamic.stopped(entry["exit_code"], entry["seconds"], limit)
    if stop == "timeout":
        entry["state"] = "timeout"
        detail = (f"{command} did not end in {limit} s and was killed with SIGKILL: a killed process writes no trace"
                  if entry["exit_code"] == 137 else
                  f"{command} did not end in {limit} s: what ran until then is observed")
        return {"kind": "tests_timeout", "path": entry["root"], "detail": detail}
    if stop == "killed":
        entry["state"] = "killed"
        return {"kind": "tests_killed", "path": entry["root"],
                "detail": f"{command} was killed after {entry['seconds']} s, as a process is when the container's "
                          f"memory limit ({memory / 2**30:g} GB) is reached: a killed process writes no trace"}
    return None


def receipts(path: Path) -> list[dict]:
    """The receipts `callgrind_run.py` left in `path`, one for each program it ran. The file is untrusted
    (`dynamic.recorded`): a line of another shape is left out, and a failure it would explain stays unexplained."""
    try:
        lines = dynamic.recorded(path).splitlines()
    except (OSError, ValueError):
        return []
    out = []
    for line in lines:
        try:
            row = dynamic.decoded(line)
        except ValueError:
            continue
        if (_shaped(row, program=str, at=(int, float), seconds=(int, float), exit_code=int)
                and ("printed" not in row or _shaped(row, printed=int))
                and ("again" not in row or _shaped(row, failed=int, left=int, ending=(int, float), again=list) and all(
                    _shaped(test, test=str, state=str, seconds=(int, float)) and test["state"] in AGAIN
                    for test in row["again"]))):
            out.append(row)
    return out


def _shaped(row, **kinds) -> bool:
    return isinstance(row, dict) and all(
        isinstance(row.get(key), kind) and not isinstance(row[key], bool)
        and (not isinstance(row[key], float) or math.isfinite(row[key]))  # JSON's reader takes 1e999 and NaN
        for key, kind in kinds.items())


def retold(entry: dict, given: str, rows: list[dict]) -> list[str]:
    """Fill in what `rows`, the receipts of `entry`'s run, say beside its recorded outcome: `build_seconds`, from the
    run's start (in its code file's text `given`) to its first program's, and `normal_speed`, the programs with a test
    that ran again, each with its recorded exit code (`entry`'s own is what the command ended with, 0 where the second
    runs explain every failure) and the outcome of each second run. The tests that then passed."""
    started = given.split()[2:3]
    if rows and started and started[0].isdigit():
        entry["build_seconds"] = max(0, int(min(row["at"] for row in rows)) - int(started[0]))  # whole, as `date +%s` says it
    again = [{key: row[key] for key in ("program", "exit_code", "seconds", "failed", "left", "ending", "again")}
             for row in rows if row.get("again")]
    if again:
        entry["normal_speed"] = again
    return [test["test"] for row in again for test in row["again"] if test["state"] == "passed"]


def unexplained(rows: list[dict]) -> bool:
    """Whether a program of `rows` failed for more than the recorder's slowness. One whose receipt has no `printed` is judged
    by the program that read its output: a doctest that should panic ends with a code of failure and passes."""
    return any(row["exit_code"] and "printed" in row and not (
        row.get("again") and not row["left"] and len(row["again"]) == row["failed"]
        and all(test["state"] == "passed" for test in row["again"])) for row in rows)


def explained(entry: dict, passed: list[str]) -> list[dict]:
    """The gap that names the tests of `entry`'s run that ran out of time only under the recorder, none where none did."""
    if not passed:
        return []
    more = f" and {len(passed) - NAMES} more" if len(passed) > NAMES else ""
    return [{"kind": "recorder_timeouts", "path": entry["root"],
             "detail": f"{' '.join(entry['argv'])} in {entry['root']}: {len(passed)} of its tests ran out of time under Callgrind, "
                       "which slows a program tens of times, and passed alone at normal speed. Not observed: what they "
                       "call after their deadline and, of a test that CTest stopped there, every call (a killed program "
                       f"writes no trace): {', '.join(passed[:NAMES])}{more}"}]


def checked(entry: dict) -> str:
    """What the gap of `entry`'s failures says of time, a sentence: how the tests that ran out of it did at normal speed,
    or that none was tried there."""
    rows = entry.get("normal_speed") or []
    how = collections.Counter(test["state"] for row in rows for test in row["again"])
    if not how:
        return "Callgrind slows a program, and no test ran again at normal speed: a timeout can be its own"
    words = {"passed": "passed", "failed": "failed", "timeout": "did not end", "not_run": "did not run"}
    left = sum(row["left"] for row in rows)
    return (f"{sum(how.values())} ran out of time under Callgrind and had a second run alone at normal speed: "
            + ", ".join(f"{how[state]} {word}" for state, word in words.items() if how[state])
            + (f". {left} more tests did not start, because the run stops at its first failure" if left else ""))


def short(name: str) -> str:
    """The last name of a demangled function, its generic or template arguments and parameters left out:
    `<shapes::Square as shapes::Shape>::area` is `area`, `ns::Box<int>::get(int) const` is `get`."""
    depth, kept = 0, []
    for char in name:
        if char in "<(":
            depth += 1
        elif char in ">)":
            depth = max(depth - 1, 0)
        elif not depth:
            kept.append(char)
    found = re.match(r"[A-Za-z_]\w*", "".join(kept).split("::")[-1].strip())
    return found.group(0) if found else ""


def package(file: str, obj: str) -> dict:
    """`{manager, package, version}` of a callee outside the project, by the file its code is in: Rust's
    library, a crate of Cargo's registry or of a git checkout, else the object it is in."""
    if found := RUSTC.match(file):
        return {"manager": "rust", "package": found.group(1), "version": None}
    if found := REGISTRY.search(file):
        return {"manager": "cargo", "package": found.group(1), "version": found.group(2)}
    if found := CHECKOUT.search(file):
        return {"manager": "cargo", "package": found.group(1), "version": None}
    return {"manager": "system", "package": posixpath.basename(obj) or posixpath.basename(file), "version": None}


def external(callee: dict) -> dict:
    return {key: callee.get(key) for key in ("manager", "package", "version")}


def _named(node):
    """The node of a callee's last name, None where the callee is computed."""
    while node is not None and node.type in NAMED:
        node = node.child_by_field_name(NAMED[node.type])
    return node if node is not None and node.type in ("identifier", "field_identifier") else None


class _Source:
    """One file as tree-sitter reads it: its call expressions by the lines they can be placed at, its callables."""

    def __init__(self, path: Path, language: str):
        from daodan.core.languages._treesitter import get_parser, nodes_of_types
        loaded = get_parser(language)
        if loaded is None:
            raise OSError(f"no tree-sitter grammar of {language}")
        data = path.read_bytes()
        if language in ("c", "cpp"):
            from daodan.core.languages import cfamily
            data = cfamily.prepare(data, language)[0]  # what the snapshot's reader parses: lengths kept
        self.data, self.calls, self.callables = data, collections.defaultdict(list), []
        for node in nodes_of_types(language, loaded[0].parse(data).root_node, (*CALLABLES, "call_expression")):
            if node.type in CALLABLES:
                self.callables.append(node)
            function = node.child_by_field_name("function") if node.type == "call_expression" else None
            if function is None:
                continue
            named, arguments = _named(function), node.child_by_field_name("arguments")
            anchors = {tuple(item.start_point) for item in (node, function, named, arguments) if item is not None}
            for row in {row for row, _column in anchors}:
                self.calls[row].append((anchors, named, function))

    def text(self, node) -> str:
        return self.data[node.start_byte:node.end_byte].decode("utf-8", "replace")

    def site(self, line: int, column: int, name: str) -> tuple[tuple | None, str | None]:
        """`(line, byte column, name)` from 0 of the call a compiler places at `line` and `column` (from 1; 0:
        none), the one calling `name` where several are, or why there is none."""
        row = line - 1
        found = [call for call in self.calls.get(row, ()) if not column or (row, column - 1) in call[0]]
        if len(found) > 1 and name:
            found = [call for call in found if call[1] is not None and self.text(call[1]) == name] or found
        if len({tuple((call[1] or call[2]).start_point) for call in found}) != 1:
            return None, AMBIGUOUS if found else NOT_AT_CALL
        _anchors, named, function = found[0]
        at = named or function
        return (at.start_point[0], at.start_point[1], self.text(named) if named is not None else ""), None

    def callable(self, line: int):
        """The innermost function or closure whose header, from its start to its body's, holds `line` (from 1)."""
        row, best = line - 1, None
        for node in self.callables:
            body = node.child_by_field_name("body")
            last = body.start_point[0] if body is not None else node.end_point[0]
            if node.start_point[0] <= row <= last and (best is None or node.start_byte > best.start_byte):
                best = node
        return best

    def declared(self, node) -> str:
        if CALLABLES[node.type]:
            return CALLABLES[node.type]
        name = node.child_by_field_name("name") or node.child_by_field_name("declarator")
        while name is not None and name.type not in DECLARATORS:
            name = name.child_by_field_name("declarator")
        if name is not None and name.type == "qualified_identifier":
            name = _named(name)
        return self.text(name) if name is not None else ""


def read(folder: Path, project: Path, root: str = WORK, codes: dict[str, str] | None = None) -> tuple[list[dict], dict]:
    """The sites of an observation, `calls.json` in `folder` as `callgrind_sites.py` wrote it, placed on the
    sources of `project`; and what it says of itself: the traced `processes`, the `calls` read, the calls with no
    site by cause (`unplaced`, the container's causes among them), the sites that enter code with neither a name nor an
    object, or the dynamic linker's with no name (`nameless`), the traces `cut` short, the programs `gone`, the seconds
    their reading took (`read_seconds`). The file is untrusted (`dynamic.recorded`): one that is no such table reads as
    none, a call of another shape is counted `MALFORMED`, and a file name that leaves `project`
    (`confinement.safe_subpath`) is `OUTSIDE`."""
    try:
        data = dynamic.decoded(dynamic.recorded(Path(folder) / "calls.json"))
    except (OSError, ValueError):
        return [], {}
    if not isinstance(data, dict) or not isinstance(data.get("calls"), list):
        return [], {}
    prefix, sources = root.rstrip("/") + "/", {}

    def source(file: str):
        rel = file[len(prefix):] if file.startswith(prefix) else None
        if rel is None:
            return None, OUTSIDE
        if rel not in sources:
            language = LANGUAGE.get(posixpath.splitext(rel)[1].lower())
            try:
                path = confinement.safe_subpath(Path(project), rel, check_links=False)  # a link inside stays
            except confinement.ConfinementError:
                return None, OUTSIDE
            try:
                sources[rel] = _Source(path, language) if language and path.is_file() else None
            except OSError:
                sources[rel] = None
        return (rel, sources[rel]) if sources[rel] is not None else (None, NOT_READ)

    unread, shape = data.get("unread"), (str, int, int, str, int, int, str, str, int)
    found, unplaced = collections.defaultdict(dict), collections.Counter(
        {why: count for why, count in unread.items() if type(count) is int} if isinstance(unread, dict) else {})
    for call in data["calls"]:
        if not (isinstance(call, list) and len(call) == len(shape)
                and all(type(value) is kind for value, kind in zip(call, shape))):
            unplaced[MALFORMED] += 1
            continue
        file, line, column, callee_file, callee_line, _callee_column, callee, obj, _count = call
        rel, held = source(file)
        if rel is None:
            unplaced[held] += 1
            continue
        if callee_file.startswith(prefix):  # the function whose header holds the line, else the one of its name there
            home, owner = source(callee_file)
            node = owner.callable(callee_line) if home is not None else None
            end = {"kind": "project", "file": callee_file[len(prefix):], "type": "function",
                   **({"line": node.start_point[0], "column": node.start_point[1], "name": owner.declared(node)}
                      if node is not None else {"line": callee_line - 1, "column": None, "name": short(callee)})}
        else:
            given = package(callee_file, obj)
            end = {"kind": "external", "module": given["package"], "name": callee, **given}
        place, why = held.site(line, column, end["name"] if end["kind"] == "project" else short(callee))
        if place is None:
            unplaced[why] += 1
            continue
        found[(rel, *place)][json.dumps(end, sort_keys=True)] = end
    sites = [{"file": rel, "line": row, "column": col, "name": name, "role": "call",
              "callees": [end for _key, end in sorted(ends.items())]}
             for (rel, row, col, name), ends in sorted(found.items())]
    nameless = sum(any(end["kind"] == "external" and end["name"].startswith("0x")
                       and end["module"].startswith(("???", "ld-linux")) for end in ends.values()) for ends in found.values())
    processes = data.get("processes", 0)
    taken = dynamic.read_code(Path(folder) / "sites.code", codes).split()[1:2]
    return sites, {"processes": processes if type(processes) is int else 0, "calls": len(data["calls"]),
                   "unplaced": dict(sorted(unplaced.items())),
                   **({"nameless": nameless} if nameless else {}),
                   **{key: data[key] for key in ("cut", "gone") if type(data.get(key)) is int and data[key]},
                   **({"read_seconds": int(taken[0])} if taken and taken[0].isdigit() else {})}
