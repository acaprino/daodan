"""What Valgrind's Callgrind saw, as call sites and the functions entered from them: run by Python in the container,
after the tests, over Callgrind's outputs and the objects they name, never on the host.

    python3 -I callgrind_sites.py <elfutils folder> <callgrind folder> <copy root> <out.json>

Callgrind (`--dump-instr=yes --dump-line=no --compress-pos=no`) writes each call it saw under the caller's object (`ob=`),
file and function, as a `calls=` line (the count, the address the callee was entered at) and the cost line after it (the
address of the call instruction): valgrind.org/docs/manual/cl-format.html. `cob=` and `cfi=` name the callee's object and
file where they differ from the caller's (callgrind/dump.c, `fprint_jcc`). The other cost lines, one for each instruction
that ran, are nine tenths of a trace and say nothing of a call: with whole addresses, none of them has to be read to know
the next. The addresses are the object's own, as its ELF file has them: Callgrind takes away where the process had it mapped
(callgrind/dump.c, `get_debug_pos`; fn.c, `obj->offset`). The object's DWARF line table gives an address its file, line and
column (`eu-addr2line`: binutils' own gives no column). Callgrind's own lines carry none.

Callgrind makes the file as a program starts and fills it as it ends. One killed first, or that becomes a program Callgrind
skips, leaves it empty, and one killed while it writes leaves it with no `totals:` at its end: its whole lines are read. Two
more leave nothing to count: a program that becomes another traced one, which writes over its trace, and a child made by
`fork` alone and killed, which has no file yet.

The traces are independent, and so are the objects: as many of each are read at the same time as this program has CPUs, the
container's (`sched_getaffinity`). What it holds in memory is one trace and its calls for each. Killed for its memory, it
writes nothing, and its exit code says that no call was read (`callgrind.gaps`).

Written: `{"processes", "cut", "gone", "calls", "unread"}`, a call `[file, line, column, callee file, line, column, callee,
callee object, count]` per call site and callee, lines and columns from 1 as DWARF numbers them, 0 where none is given. A
call is kept when its site is in a file under the copy root; a callee there is placed by its object's line table at the
address it was entered, any other by Callgrind's file, with no line. `cut` counts the traces cut short, `gone` the objects
that are no longer there (rustdoc deletes the program of a documentation example as it ends), `unread` the calls left out
by cause. An object that is there and that elfutils cannot read is named in what this program prints.
"""
from __future__ import annotations

import collections
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

OUTSIDE, NO_OBJECT, NO_LINE = "made outside the project", "an object that was not read", "no line in the object's DWARF"
# A call with its cost line, or a name that holds from here on: `<key>=(<number>) <name>`, the name only the first time.
# The line end before it, not `^`: `re` looks for a pattern's first character much faster than for the start of a line.
RECORD = re.compile(r"\n(?:calls=(\d+) (0x[0-9a-f]+).*\n(0x[0-9a-f]+)|(c?ob|f[lien]|cf[inl])=(?:\((\d+)\) ?)?(.*))")
POSITIONS = re.compile(r"^positions: (.*)$", re.M)
SHARED = {"ob": "ob", "cob": "ob", "fl": "fl", "fi": "fl", "fe": "fl", "cfi": "fl", "cfl": "fl", "fn": "fn",
          "cfn": "fn"}  # the name each specification compresses into
PLACE = re.compile(r"(.+?):(\d+)(?::(\d+))?")  # `eu-addr2line`: a file, a line and, where there is one, a column


def whole(text: str) -> tuple[str, bool]:
    """`text`, a Callgrind output, without the line it was cut in, and whether it was: the last it writes is `totals:`."""
    cut = "\ntotals: " not in text[-200:]
    return (text[:text.rfind("\n") + 1] if cut else text), cut


def parse(text: str) -> collections.Counter:
    """The calls of one Callgrind output, as `{(object, file, at, callee object, callee file, callee, entered): count}`,
    `at` and `entered` as numbers."""
    if (found := POSITIONS.search(text)) and found[1].strip() != "instr":
        raise ValueError(f"a trace whose positions are {found[1]}, not the addresses alone")
    names: dict = {"ob": {}, "fl": {}, "fn": {}}
    calls, target = collections.Counter(), {}
    obj = own = file = ""
    for count, entered, at, key, number, name in RECORD.findall(text):
        if count:
            # dump.c names the callee's object and file where they differ from the caller's
            calls[obj, file, int(at, 16), target.get("ob", obj), target.get("fl", file), target.get("fn", ""),
                  int(entered, 16)] += int(count)
            target = {}
            continue
        kind = SHARED[key]
        if number:
            if name:
                names[kind][number] = name
            else:
                name = names[kind].get(number, "")
        if key[0] == "c":
            target[kind] = name
        elif key == "ob":
            obj = name
        elif key == "fn":
            file = own
        else:
            file = name
            if key == "fl":
                own = name
    if not calls and text.count("\ncalls=") > 1:  # one alone can be the line a trace was cut in
        raise ValueError("a trace whose addresses are relative to the ones before: `--compress-pos=no` was not asked")
    return calls


def _inside(path: str, root: str) -> bool:
    """Whether `path` can be a file under `root`: one Valgrind left relative is, until its DWARF says otherwise.
    Out-of-tree builds (Meson) pass `../../../../work/...` from the build dir, so normalize `..` before checking."""
    if path in ("", "???"):
        return False
    if not path.startswith("/"):
        return True
    norm = os.path.normpath(path)
    return norm == root or norm.startswith(root.rstrip("/") + "/")


def counted(texts) -> tuple[int, int, collections.Counter, collections.Counter]:
    """`texts`, Callgrind's outputs, as how many they are, how many were cut short, and by call how many have it and its
    count."""
    processes = cut = 0
    records, calls = collections.Counter(), collections.Counter()
    for text in texts:
        text, short = whole(text)
        processes, cut = processes + 1, cut + short
        found = parse(text)
        records.update(found.keys())
        calls.update(found)
    return processes, cut, records, calls


def document(parts, root: str, lines, workers: int = 1) -> dict:
    """What Callgrind's outputs, counted in `parts` (`counted`), say of the copy under `root`. `lines(path, addresses)` is
    `{address: (file, line, column)}` of an object's line table, None for an object it cannot read."""
    processes = cut = 0
    records, calls = collections.Counter(), collections.Counter()
    for part in parts:
        processes, cut = processes + part[0], cut + part[1]
        records.update(part[2])
        calls.update(part[3])
    unread, kept = collections.Counter(), []
    inside = {path: _inside(path, root) for call in calls for path in (call[1], call[4])}
    wanted = collections.defaultdict(set)
    for call in calls:
        obj, file, at, callee_obj, callee_file, _callee, address = call
        if not inside[file]:
            unread[OUTSIDE] += records[call]
            continue
        kept.append(call)
        wanted[obj].add(at)
        if inside[callee_file]:
            wanted[callee_obj].add(address)
    with ThreadPoolExecutor(workers) as pool:  # each waits for a program of its own
        tables = dict(zip(wanted, pool.map(lambda path: lines(path, sorted(wanted[path])), wanted)))

    def place(path: str, address: int):
        return NO_OBJECT if tables[path] is None else tables[path].get(address)

    out = collections.Counter()
    for call in kept:
        obj, _file, at, callee_obj, callee_file, callee, address = call
        site = place(obj, at)
        end = place(callee_obj, address) if inside[callee_file] else (callee_file, 0, 0)
        if end is None and not callee_file.startswith("/") and not _inside(callee_obj, root):
            end = callee_file, 0, 0  # the system's: Valgrind read its name in a debug package (`./malloc/malloc.c`)
        if NO_OBJECT in (site, end):
            unread[NO_OBJECT] += records[call]
        elif site is None or end is None:
            unread[NO_LINE] += records[call]
        else:
            out[(*site, *end, callee, callee_obj)] += calls[call]
    return {"processes": processes, "cut": cut, "calls": [[*key, count] for key, count in sorted(out.items())],
            "unread": dict(sorted(unread.items()))}


def elf(tools: str, gone: list[str]):
    """The objects' line tables as elfutils, unpacked in `tools`, reads them: `lines` of `document`. The objects that are no
    longer there go into `gone`."""
    env = {**os.environ, "LD_LIBRARY_PATH": f"{tools}/usr/lib/x86_64-linux-gnu"}

    def lines(path: str, addresses: list[int]) -> dict | None:
        if not os.path.exists(path):
            gone.append(path)
            return None
        # the object's own DWARF alone: with the C library's debug package, each first call would enter its resolver
        done = subprocess.run([f"{tools}/usr/bin/eu-addr2line", "--debuginfo-path=", "-e", path], env=env,
                              input="".join(f"{address:#x}\n" for address in addresses), capture_output=True,
                              encoding="utf-8", errors="replace")
        if done.returncode:
            print(f"eu-addr2line ended with {done.returncode} on {path}: {' '.join(done.stderr.split())[-300:]}", file=sys.stderr)
            return None
        found = {}
        for address, answer in zip(addresses, done.stdout.splitlines()):
            place = PLACE.fullmatch(answer)
            if place and place[1] != "??":
                found[address] = (os.path.normpath(place[1]), int(place[2]), int(place[3] or 0))
        return found

    return lines


def _read(paths: list[str]) -> tuple:
    """`counted` of the files at `paths`, one after the other."""
    def texts():
        for path in paths:
            with open(path, encoding="utf-8", errors="replace") as stream:
                yield stream.read()

    return counted(texts())


def main(argv: list[str]) -> int:
    tools, folder, root, out = argv
    traces = [os.path.join(folder, name) for name in sorted(os.listdir(folder)) if name.startswith("callgrind.out.")]
    workers, gone = len(os.sched_getaffinity(0)), []
    with ProcessPoolExecutor(workers) as pool:
        found = document(pool.map(_read, [traces[n:n + 8] for n in range(0, len(traces), 8)]), root, elf(tools, gone), workers)
    with open(out, "w", encoding="utf-8") as stream:
        json.dump({**found, "gone": len(gone)}, stream)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
