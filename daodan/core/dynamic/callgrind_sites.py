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

A call to a function of a shared library goes through a stub of the caller's object, which jumps to the function.
Callgrind skips the stubs of the section `.plt` (`--skip-plt`) and, up to its version of December 2026, knows no other
one (m_debuginfo/readelf.c). In GCC's `.plt.sec` a stub is for it a function with no object and no name, called by the
caller and calling the function: `_through` gives the caller's call to that function, as Callgrind does for `.plt`.
The resolver of the dynamic linker, which a stub's first call enters, is no call of the program: it is left out by
the name Callgrind itself knows it by (callgrind/fn.c). Without the linker's symbols it has none, and Callgrind takes it
for the caller of the function: the calls of that stub stay as they are.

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

NOWHERE, RESOLVER = "???", "_dl_runtime_resolve"  # what Callgrind calls an object it does not know; fn.c, `pop_on_jump`
LOADER = "/ld-linux"  # the file of glibc's dynamic linker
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
    into, out = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    blocks = collections.Counter()  # how many times the trace comes to each function
    obj = own = file = function = ""
    for count, entered, at, key, number, name in RECORD.findall(text):
        if count:
            # dump.c names the callee's object and file where they differ from the caller's
            call = (obj, file, int(at, 16), target.get("ob", obj), target.get("fl", file), target.get("fn", ""),
                    int(entered, 16))
            target = {}
            if not call[5].startswith(RESOLVER):
                calls[call] += int(count)
                if call[3] == NOWHERE:
                    into[call[5]][call] += int(count)
                if obj == NOWHERE:
                    out[function][call] += int(count)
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
            file, function = own, (number, name)
            blocks[number] += 1
        else:
            file = name
            if key == "fl":
                own = name
    if not calls and text.count("\ncalls=") > 1:  # one alone can be the line a trace was cut in
        raise ValueError("a trace whose addresses are relative to the ones before: `--compress-pos=no` was not asked")
    _through(text, calls, into, {function: left for function, left in out.items() if blocks[function[0]] == 1})
    return calls


def _through(text: str, calls: collections.Counter, into: dict, out: dict) -> None:
    """Gives, in `calls`, each call of a stub to the function the stub jumps to. `into` and `out` are the calls to and
    from the functions with no object, the first by the function's name, the second by its number and name, as `text`
    has them. A stub has an address for a name and is told by what it did: it was left as often as it was entered, from
    one instruction and to one function, it ran no more instructions than a stub has, and the one that follows the jump
    never ran, as it does when what a function calls comes back. Any other code with no object (made as the program runs,
    or in a section of its own) keeps the calls to it, and so does a function whose instructions `text` has in two places
    or not to the end: it is not in `out`, or no empty line closes it."""
    end = 0
    for (number, name), left in out.items():  # in the order of `text`, which is gone through once
        [(_obj, _file, at, *to), *others] = sorted(left, key=lambda call: call[5])  # `f` before `f'2`, `f` called by itself
        if not name.startswith("0x") or sum(left.values()) != sum(into[name].values()):
            continue
        # to code with neither a name nor an object, or to the resolver where its symbols were not found
        if to[2].startswith("0x") and (to[0] == NOWHERE or LOADER in to[0]):
            continue
        if any((call[2], call[3], call[6]) != (at, to[0], to[3]) for call in others):
            continue
        start = text.index(f"\nfn=({number})", end)
        end = text.find("\n\n", start)
        if end < 0:
            return
        ran = {int(line.split()[0], 16) for line in text[start:end].split("\n") if line.startswith("0x")}
        # A stub is `endbr64` and a jump, and it can jump to a stub of another object, at any address: four instructions.
        # x86-64's longest has 15 bytes.
        if len(ran) > 4 or any(at < address <= at + 15 for address in ran):
            continue
        for call, count in into[name].items():
            del calls[call]
            calls[(*call[:3], *to)] += count
        for call in left:
            del calls[call]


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
        obj, file, at, callee_obj, callee_file, callee, address = call
        site = place(obj, at)
        end = place(callee_obj, address) if inside[callee_file] else (callee_file, 0, 0)
        if end is None and not callee_file.startswith("/") and not _inside(callee_obj, root):
            end = callee_file, 0, 0  # the system's: Valgrind read its name in a debug package (`./malloc/malloc.c`)
        if site is None and not file.startswith("/") and not _inside(obj, root):
            unread[OUTSIDE] += records[call]  # the same, of a caller
        elif NO_OBJECT in (site, end):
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
        # the object's own DWARF alone: a debug package in the image would give the system's functions a line, and none has one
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
