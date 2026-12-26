"""What Valgrind's Callgrind saw, as call sites and the functions entered from them: run by Python in the container,
after the tests, over Callgrind's outputs and the objects they name, never on the host.

    python3 -I callgrind_sites.py <elfutils folder> <callgrind folder> <copy root> <out.json>

Callgrind (`--dump-instr=yes --dump-line=no --compress-pos=no`) writes each call it saw under the caller's object (`ob=`),
file and function, as a `calls=` line (the count, the address the callee was entered at) and the cost line after it (the
address of the call instruction): valgrind.org/docs/manual/cl-format.html. `cob=` and `cfi=` name the callee's object and
file where they differ from the caller's (callgrind/dump.c, `fprint_jcc`). The other cost lines, one for each instruction
that ran, are nine tenths of a trace and say nothing of a call: with whole addresses, none of them has to be read to know
the next. The addresses are where the process had the object mapped: the load address of an object is the page-aligned
one that makes the addresses entered in it its own function symbols (`eu-readelf`), and its DWARF line table then gives an
address its file, line and column (`eu-addr2line`: binutils' own gives no column). Callgrind's own lines carry none.

Callgrind makes the file as a program starts and fills it as it ends. One killed first, or that becomes another program,
leaves it empty, and one killed while it writes leaves it with no `totals:` at its end: its whole lines are read.

Written: `{"processes", "cut", "calls", "unread"}`, a call `[file, line, column, callee file, line, column, callee,
callee object, count]` per call site and callee, lines and columns from 1 as DWARF numbers them, 0 where none is given. A
call is kept when its site is in a file under the copy root; a callee there is placed by its object's line table at the
address it was entered, any other by Callgrind's file, with no line. `cut` counts the traces cut short, `unread` the calls
left out by cause.
"""
from __future__ import annotations

import collections
import json
import os
import re
import subprocess
import sys

PAGE = 4096
OUTSIDE, NO_LOAD, NO_LINE = "made outside the project", "no load address of the object", "no line in the object's DWARF"
# A call with its cost line, or a name that holds from here on: `<key>=(<number>) <name>`, the name only the first time.
# The line end before it, not `^`: `re` looks for a pattern's first character much faster than for the start of a line.
RECORD = re.compile(r"\n(?:calls=(\d+) (0x[0-9a-f]+).*\n(0x[0-9a-f]+)|(c?ob|f[lien]|cf[inl])=(?:\((\d+)\) ?)?(.*))")
POSITIONS = re.compile(r"^positions: (.*)$", re.M)
SHARED = {"ob": "ob", "cob": "ob", "fl": "fl", "fi": "fl", "fe": "fl", "cfi": "fl", "cfl": "fl", "fn": "fn",
          "cfn": "fn"}  # the name each specification compresses into
SYMBOL = re.compile(r"^ *\d+: ([0-9a-f]+) +\d+ FUNC ", re.M)  # `eu-readelf --symbols`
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
    return calls


def load_address(entered: set[int], values: set[int]) -> int | None:
    """The page-aligned load address that makes the most `entered` addresses function symbols of the object
    (`values`): 0 among equals (the object is where it was linked), None where no address or more than one does."""
    if not entered or not values:
        return None
    ordered = sorted(entered)
    step = max(1, len(ordered) // 16)
    anchors = ordered[::step][:16]
    candidates = {anchor - value for anchor in anchors for value in values
                  if anchor >= value and (anchor - value) % PAGE == 0}
    if not candidates:
        return None
    counted = {base: sum(1 for address in entered if address - base in values) for base in candidates}
    most = max(counted.values(), default=0)
    best = [base for base, count in counted.items() if count == most]
    return 0 if 0 in best else best[0] if len(best) == 1 else None


def _inside(path: str, root: str) -> bool:
    """Whether `path` can be a file under `root`: one Valgrind left relative is, until its DWARF says otherwise.
    Out-of-tree builds (Meson) pass `../../../../work/...` from the build dir, so normalize `..` before checking."""
    if path in ("", "???"):
        return False
    if not path.startswith("/"):
        return True
    norm = os.path.normpath(path)
    return norm == root or norm.startswith(root.rstrip("/") + "/")


def document(texts, root: str, objects) -> dict:
    """What `texts`, Callgrind's outputs, say of the copy under `root`; `objects(path)` gives an object's function
    symbol values and its line lookup (offsets -> {offset: (file, line, column)}), or None."""
    processes = cut = 0
    records, calls = collections.Counter(), collections.Counter()  # by call: the traces that have it, its count
    for text in texts:
        text, short = whole(text)
        processes, cut = processes + 1, cut + short
        found = parse(text)
        records.update(found.keys())
        calls.update(found)
    unread, kept, entered = collections.Counter(), [], collections.defaultdict(set)
    inside = {path: _inside(path, root) for call in calls for path in (call[1], call[4])}
    wanted = collections.defaultdict(set)
    for call in calls:
        obj, file, at, callee_obj, callee_file, _callee, address = call
        entered[callee_obj].add(address)
        if not inside[file]:
            unread[OUTSIDE] += records[call]
            continue
        kept.append(call)
        wanted[obj].add(at)
        if inside[callee_file]:
            wanted[callee_obj].add(address)
    places = {}
    for path, addresses in sorted(wanted.items()):
        opened = objects(path)
        base = load_address(entered.get(path, set()), opened[0]) if opened else None
        if base is not None:
            rows = opened[1](sorted(address - base for address in addresses))
            places.update({(path, address): rows.get(address - base) for address in addresses})
        else:
            places.update({(path, address): NO_LOAD for address in addresses})
    out = collections.Counter()
    for call in kept:
        obj, _file, at, callee_obj, callee_file, callee, address = call
        site = places[obj, at]
        end = places[callee_obj, address] if inside[callee_file] else (callee_file, 0, 0)
        if NO_LOAD in (site, end):
            unread[NO_LOAD] += records[call]
        elif site is None or end is None:
            unread[NO_LINE] += records[call]
        else:
            out[(*site, *end, callee, callee_obj)] += calls[call]
    return {"processes": processes, "cut": cut, "calls": [[*key, count] for key, count in sorted(out.items())],
            "unread": dict(sorted(unread.items()))}


def elf(tools: str):
    """The objects as elfutils, unpacked in `tools`, reads them: `objects` of `document`, None for a file that is no ELF
    object or is no longer there."""
    env = {**os.environ, "LD_LIBRARY_PATH": f"{tools}/usr/lib/x86_64-linux-gnu"}

    def said(tool: str, *words: str, given: str = "") -> str | None:
        done = subprocess.run([f"{tools}/usr/bin/{tool}", *words], input=given, capture_output=True, env=env,
                              encoding="utf-8", errors="replace")
        return done.stdout if done.returncode == 0 else None

    def objects(path: str):
        if not os.path.isfile(path) or (symbols := said("eu-readelf", "--symbols", path)) is None:
            return None

        def lines(offsets: list[int]) -> dict:
            found = {}
            # the object's own DWARF alone: with the C library's debug package, each first call would enter its resolver
            answers = said("eu-addr2line", "--debuginfo-path=", "-e", path,
                           given="".join(f"{offset:#x}\n" for offset in offsets)) or ""
            for offset, answer in zip(offsets, answers.splitlines()):
                place = PLACE.fullmatch(answer)
                if place and place[1] != "??":
                    found[offset] = (os.path.normpath(place[1]), int(place[2]), int(place[3] or 0))
            return found

        return {int(value, 16) for value in SYMBOL.findall(symbols)} - {0}, lines

    return objects


def main(argv: list[str]) -> int:
    tools, folder, root, out = argv

    def traces():
        for name in sorted(os.listdir(folder)):
            if name.startswith("callgrind.out."):
                with open(os.path.join(folder, name), encoding="utf-8", errors="replace") as stream:
                    yield stream.read()

    with open(out, "w", encoding="utf-8") as stream:
        json.dump(document(traces(), root, elf(tools)), stream)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
