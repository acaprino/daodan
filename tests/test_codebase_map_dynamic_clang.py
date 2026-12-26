"""The C and C++ observer: its plan from the pre-map, the readers of Callgrind's outputs on a CMake project with a
shared library, the join of what they read, and its container run against the fake Docker-compatible command line
of `test_codebase_map_container.py`.

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_dynamic_clang.py

The observation is written by hand in the recorders' formats: the Callgrind outputs of CTest and of the test it
runs (cl-format.html), and the calls the container's reader makes of them. The fake container never runs a command.
"""
from __future__ import annotations

import json
import os
import posixpath
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pytest

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "daodan/core"
for path in (str(HERE),):
    if path not in sys.path:
        sys.path.insert(0, path)

from daodan.core import code_graph  # noqa: E402
from daodan.core import container  # noqa: E402
from daodan.core import egress  # noqa: E402
from daodan.core import dynamic  # noqa: E402
from daodan.core import preparation  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core.dynamic import callgrind, callgrind_sites  # noqa: E402
from daodan.core.dynamic import clang as observer  # noqa: E402
from daodan.core.indexers import clang as index  # noqa: E402
from daodan.core.premap import make as make_premap  # noqa: E402
from test_codebase_map_container import FAKE_CLI, tree_digest  # noqa: E402
from test_codebase_map_indexers_jvm import PLAY  # noqa: E402

HEADER = '''struct shape {
    int side;
    int (*area)(const struct shape *);
};

int square_area(const struct shape *s);
int total(const struct shape *shapes, int n);
'''
SOURCE = '''#include "shapes.h"

int square_area(const struct shape *s)
{
    return s->side * s->side;
}

static int twice(int x) { return x * 2; }

int total(const struct shape *shapes, int n)
{
    int sum = 0;
    for (int i = 0; i < n; i++)
        sum += shapes[i].area(&shapes[i]);
    return twice(sum);
}
'''
TEST = '''#include "shapes.h"
#include <stdio.h>

int main(void)
{
    struct shape one = {2, square_area};
    int got = total(&one, 1);
    printf("%d\\n", got);
    return got == 8 ? 0 : 1;
}
'''
LISTS = '''cmake_minimum_required(VERSION 3.20)
project(shapes C)
enable_testing()
add_library(shapes SHARED shapes.c)
add_executable(test_shapes test_shapes.c)
target_link_libraries(test_shapes shapes)
add_test(NAME shapes COMMAND test_shapes)
'''
FILES = {"CMakeLists.txt": LISTS, "shapes.h": HEADER, "shapes.c": SOURCE, "test_shapes.c": TEST}
LIB, MAIN = "shapes.c", "test_shapes.c"
BUILD = "/daodan/state/build/root"
EXE, SHARED, LIBC = f"{BUILD}/test_shapes", f"{BUILD}/libshapes.so", "/usr/lib/x86_64-linux-gnu/libc.so.6"
CTEST = "/daodan/state/tools/cmake/bin/ctest"

# CTest's own trace, then its test's: the test executable calls into its shared library and the C library.
CTEST_TRACE = f"""# callgrind format
version: 1
creator: callgrind-3.22.0
pid: 7
cmd:  {CTEST} --output-on-failure --timeout 1800
part: 1

positions: instr
events: Ir
summary: 902114

ob={CTEST}
fl=???
fn=main
0x52c000 12
cob={LIBC}
cfn=execve
calls=1 0x4a9e000
0x52c040 4

totals: 902114
"""
TEST_TRACE = f"""# callgrind format
version: 1
creator: callgrind-3.22.0
pid: 9
cmd:  {EXE}
part: 1

positions: instr
events: Ir
summary: 1904

ob={LIBC}
fl=???
fn=(below main)
0x48c2000 8
cob={EXE}
cfi=/work/{MAIN}
cfn=main
calls=1 0x1149
0x48c2010 600

ob={EXE}
fl=/work/{MAIN}
fn=main
0x1149 9
cob={SHARED}
cfi=/work/{LIB}
cfn=total
calls=1 0x1120
0x1180 41
cob={LIBC}
cfi=???
cfn=printf
calls=1 0x48f0100
0x1190 520

ob={SHARED}
fl=/work/{LIB}
fn=total
0x1120 14
cfn=square_area
calls=1 0x1100
0x1150 9
cfn=twice
calls=1 0x1110
0x1170 6

totals: 1904
"""
ROWS = {  # each object's line table, by offset: file, line, column from 1
    EXE: {0x1180: (MAIN, 7, 15), 0x1190: (MAIN, 8, 5), 0x1149: (MAIN, 5, 1)},
    SHARED: {0x1150: (LIB, 14, 16), 0x1170: (LIB, 15, 12), 0x1120: (LIB, 10, 5), 0x1100: (LIB, 3, 5),
             0x1110: (LIB, 8, 12)}}


def lines(path: str, addresses: list[int]) -> dict | None:
    return {at: (f"/work/{ROWS[path][at][0]}", *ROWS[path][at][1:]) for at in addresses if at in ROWS[path]} \
        if path in ROWS else None


CALLS = [
    [f"/work/{LIB}", 14, 16, f"/work/{LIB}", 3, 5, "square_area", SHARED, 1],
    [f"/work/{LIB}", 15, 12, f"/work/{LIB}", 8, 12, "twice", SHARED, 1],
    [f"/work/{MAIN}", 7, 15, f"/work/{LIB}", 10, 5, "total", SHARED, 1],
    [f"/work/{MAIN}", 8, 5, "???", 0, 0, "printf", LIBC, 1]]
UNREAD = {"made outside the project": 2}


def observation(folder: Path, calls=CALLS, unread=UNREAD) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "calls.json").write_text(json.dumps({"processes": 2, "calls": calls, "unread": unread}),
                                       encoding="utf-8")
    return folder


def write_project(folder: Path, files: dict = FILES) -> Path:
    for rel, text in files.items():
        (folder / rel).parent.mkdir(parents=True, exist_ok=True)
        (folder / rel).write_text(text, encoding="utf-8", newline="\n")
    return folder


def by_place(sites: list[dict]) -> dict:
    return {(site["file"], site["line"], site["column"], site["name"]): sorted(c["name"] for c in site["callees"])
            for site in sites}


# ------------------------------------------------------------------ the readers

def test_a_shared_librarys_calls_are_read_in_its_own_line_table():
    """Its addresses and the executable's overlap: Callgrind writes each as its own file has it."""
    found = callgrind_sites.document([callgrind_sites.counted([CTEST_TRACE, TEST_TRACE])], "/work", lines)
    assert found == {"processes": 2, "cut": 0, "calls": CALLS, "unread": UNREAD}  # CTest's and the C library's calls: outside


def through(stub: str, entries: int = 3) -> str:
    """The trace of a test that calls `total` through what `stub` holds, at 0x109280: a stub of GCC's `.plt.sec`, unless a
    case says otherwise. As Callgrind 3.22 writes it: the object it does not know is `???`, the function's name its
    address, and the cost of an instruction it skips (the section `.plt`) goes to the jump once more."""
    return f"""# callgrind format
version: 1
creator: callgrind-3.22.0

positions: instr
events: Ir

ob=(1) {EXE}
fl=(1) /work/{MAIN}
fn=(1) main
0x1149 9
cob=(2) ???
cfi=(2) ???
cfn=(2) 0x0000000000109280
calls={entries} 0x109280
0x1180 41
0x1190 1

ob=(2)
fl=(2)
fn=(2)
{stub}
ob=(3) {SHARED}
fl=(3) /work/{LIB}
fn=(3) total
0x1120 14

totals: 1904
"""


TOTAL = f"cob=(3) {SHARED}\ncfi=(3) /work/{LIB}\ncfn=(3) total\ncalls=%d 0x1120\n0x109284 30\n"
RESOLVED = "cob=(4) /usr/lib/x86_64-linux-gnu/ld-linux-x86-64.so.2\ncfi=(4) ./elf/../sysdeps/x86_64/dl-trampoline.h\n" \
           "cfn=(4) _dl_runtime_resolve_xsavec\ncalls=1 0x152f0\n0x109284 1015\n0x109284 5\n"
JUMP = "0x109280 3\n0x109284 3\n"
NAMELESS = RESOLVED.replace("_dl_runtime_resolve_xsavec", "0x00000000000152f0")  # without the linker's symbols
AGAIN = "cob=(3)\ncfi=(3)\ncfn=(%s\ncalls=1 0x1120\n0x109284 9\n"
TWICE = "cob=(3)\ncfi=(3)\ncfn=(5) twice\ncalls=1 0x1110\n0x109284 6\n"
REACHED = [f"/work/{MAIN}", 7, 15, f"/work/{LIB}", 10, 5, "total", SHARED, 3]
NOWHERE = [f"/work/{MAIN}", 7, 15, "???", 0, 0, "0x0000000000109280", "???", 3]


@pytest.mark.parametrize(("stub", "call", "outside"), [
    (JUMP + TOTAL % 3, REACHED, 0),
    (JUMP + TOTAL % 3 + RESOLVED, REACHED, 0),
    (JUMP + TOTAL % 2 + AGAIN % "5) total'2", REACHED, 0),
    (JUMP + (TOTAL % 2).replace("(3) total", "(5) total'2") + AGAIN % "3) total", REACHED, 0),
    ("0x4010 3\n0x4014 3\n" + (TOTAL % 3).replace("0x109284", "0x4014") + JUMP, REACHED, 0),
    (JUMP + (TOTAL % 3).replace("(3) total", "(5) apart").replace(f"(3) {SHARED}", "(2)").replace(f"(3) /work/{LIB}", "(2)"),
     [*NOWHERE[:6], "apart", "???", 3], 0),
    ("0x109280 3\n0x109283 30\n0x109286 30\n0x109288 30\n0x10928a 3\n" + (TOTAL % 3).replace("0x109284", "0x10928a"),
     NOWHERE, 1),
    (JUMP + TOTAL % 3 + "0x109289 3\n0x10928a 3\n", NOWHERE, 1),
    (JUMP + TOTAL % 3 + "\nfn=(6) 0x0000000000109300\n0x109300 3\n\nfn=(2)\n0x109289 3\n", NOWHERE, 1),
    (JUMP + TOTAL % 1 + (JUMP + TOTAL % 2).replace("0x10928", "0x1092a"), NOWHERE, 2),
    (JUMP + TOTAL % 2, NOWHERE, 1),
    (JUMP + TOTAL % 2 + TWICE, NOWHERE, 2),
    (JUMP, NOWHERE, 0),
    (JUMP + "cfn=(5) 0x0000000000209280\ncalls=3 0x209280\n0x109284 9\n", NOWHERE, 1),
    (JUMP + NAMELESS.replace("calls=1", "calls=3"), NOWHERE, 1),
], ids=["bound as the program starts", "bound at its first call", "to a function that calls itself",
        "to a function that calls itself more often", "through a stub of the program", "to a function in a section of its own",
        "a function that works and then jumps", "a function that calls and returns",
        "a function that calls and returns, in two places", "a function that calls from two places",
        "a function that calls at times", "a function that calls two", "a function that calls none",
        "to code with no object", "to a resolver with no name"])
def test_a_call_through_a_linkage_stub_is_the_one_to_its_function(stub, call, outside):
    """Only where the trace says that the code with no name jumps to one function and does nothing else; the dynamic
    linker's resolver, which the first call of a stub goes through, is never what was called."""
    found = callgrind_sites.document([callgrind_sites.counted([through(stub)])], "/work", lines)
    assert found["calls"] == [call]
    assert found["unread"] == ({"made outside the project": outside} if outside else {})


def test_a_stub_whose_end_was_not_written_keeps_its_call(tmp_path):
    """What it did after its jump can be in what is missing."""
    cut = through(JUMP + TOTAL % 3).split("\nob=(3) ")[0]
    found = callgrind_sites.document([callgrind_sites.counted([cut])], "/work", lines)
    assert (found["calls"], found["cut"]) == ([NOWHERE], 1)
    # and the gap has that cause among its own
    assert "cut short" in callgrind.gaps(tmp_path, {"sites.code": "0 1"}, {"processes": 1, "cut": 1, "nameless": 1})[1]["detail"]


def test_the_calls_to_code_with_no_name_are_counted_and_said(tmp_path):
    """Without the linker's symbols a call stays at the stub, or goes to the resolver: a call, but not to what it reaches."""
    project = write_project(tmp_path / "project")
    resolver = [*CALLS[3][:3], "???", 0, 0, "0x00000000000152f0", "/usr/lib/x86_64-linux-gnu/ld-linux-x86-64.so.2", 1]
    for calls, nameless in ([NOWHERE, CALLS[3]], 1), ([NOWHERE, resolver], 2), (CALLS, None):
        sites, facts = callgrind.read(observation(tmp_path / "observed", calls), project)
        assert facts.get("nameless") == nameless and len(sites) == len(calls)
        said = [gap["detail"] for gap in callgrind.gaps(tmp_path / "observed", {"sites.code": "0 1"}, facts)]
        assert [text for text in said if "no name" in text] == ([] if nameless is None else [said[0]])
        assert nameless is None or said[0].startswith(f"{nameless} calls of the project enter code with no name")


def test_a_function_with_a_name_and_no_object_keeps_its_call():
    """One in a section of its own, whose symbol Valgrind reads: it only jumps to `total`, and it was called all the same."""
    trace = through(JUMP + TOTAL % 3).replace("0x0000000000109280", "forward")
    [call] = callgrind_sites.document([callgrind_sites.counted([trace])], "/work", lines)["calls"]
    assert call == [*NOWHERE[:6], "forward", "???", 3]


def test_a_call_the_linkage_table_resolves_leaves_no_call_to_the_resolver():
    """A stub of the older section `.plt` Callgrind skips itself: the caller has a call to the function and, the first
    time, one to the resolver."""
    trace = through("").replace("cob=(2) ???\ncfi=(2) ???\ncfn=(2) 0x0000000000109280\ncalls=3 0x109280\n",
                                (TOTAL % 3 + RESOLVED).replace("0x109284", "0x1180"))
    assert "_dl_runtime_resolve" in trace and "0x109280" not in trace
    found = callgrind_sites.document([callgrind_sites.counted([trace])], "/work", lines)
    assert found["calls"] == [REACHED] and found["unread"] == {}


SHOP = {
    "CMakeLists.txt": "cmake_minimum_required(VERSION 3.16)\nproject(shop C)\nenable_testing()\n"
                      "add_library(price SHARED price.c)\nadd_library(till SHARED till.c)\n"
                      "add_library(kiosk SHARED kiosk.c)\ntarget_compile_options(kiosk PRIVATE -fcf-protection=none)\n"
                      "target_link_libraries(till PRIVATE price)\ntarget_link_libraries(kiosk PRIVATE price)\n"
                      "add_executable(test_shop test_shop.c)\ntarget_link_libraries(test_shop PRIVATE till kiosk price)\n"
                      "add_test(NAME shop COMMAND test_shop)\n"
                      "add_library(counter SHARED counter.c)\ntarget_link_libraries(counter PRIVATE price)\n"
                      "add_executable(test_fixed test_fixed.c)\ntarget_compile_options(test_fixed PRIVATE -fno-pie)\n"
                      "target_link_options(test_fixed PRIVATE -no-pie -Wl,-z,lazy)\n"
                      "target_link_libraries(test_fixed PRIVATE counter price)\n"
                      "add_test(NAME fixed COMMAND test_fixed)\n",
    "price.c": "int price_of(int item) { return item * 3; }\n"
               "int price_total(int items) {\n    int sum = 0;\n    while (items > 0)\n        sum += price_of(items--);\n"
               "    return sum;\n}\n",
    "till.c": "int price_total(int items);\nint receipt(int items) { return price_total(items) + 1; }\n"
              "__attribute__((section(\"apart\"))) int wrap(int item) { return item * 2; }\n",
    "kiosk.c": "int price_of(int item);\nint ticket(int item) { return price_of(item) - 1; }\n",
    "counter.c": "int price_of(int item);\nint (*rule_of(void))(int) { return price_of; }\n"
                 "int sale(int item) { return price_of(item) + 5; }\n",
    "test_fixed.c": "int price_of(int), sale(int);\n"
                    "int main(void) {\n    int (*rule)(int) = price_of;\n    return sale(2) + rule(1) != 14;\n}\n",
    "test_shop.c": "#include <stdio.h>\nint receipt(int), ticket(int), price_total(int), price_of(int), wrap(int);\n"
                   "__attribute__((section(\"apart\"), noinline)) static int gift(int item) { return price_of(item) + 2; }\n"
                   "int main(void) {\n    int sum = receipt(3);\n    sum += ticket(4);\n    sum += price_total(2);\n"
                   "    sum += gift(5);\n    sum += wrap(6);\n    printf(\"%d\\n\", sum);\n    return 0;\n}\n"}


@pytest.mark.skipif(not os.environ.get("DAODAN_LINKAGE_SMOKE"), reason="needs CMake, GCC and Valgrind in Kiri")
@pytest.mark.parametrize("packages", [[], ["valgrind"], ["gcc-multilib"]], ids=["image", "valgrind", "multilib"])
def test_the_calls_to_a_projects_shared_libraries_reach_their_functions(tmp_path, packages):
    """The calls of a program bound as it starts (GCC's own setting for one on Ubuntu) and of libraries bound at the first
    call, which for `receipt` is the only one; those of `kiosk`, built with no `.plt.sec`, Callgrind follows itself.
    `counter` takes the address of `price_of` too, which in `test_fixed` is the one of the program's own stub: its stub
    jumps to that one. A function in a section of its own has a name and no object: the call to `gift` stays where Callgrind
    has it, and is never one to `price_of`, which it calls; the one to `wrap`, of a library, goes from the stub to that name.

    A package of the project's CI can bring a later C library than the image's: `valgrind` with its symbols, `gcc-multilib`
    without. There the calls bound at the first call have no function (`late`), and a gap says so: no test runs again for
    that."""
    project = write_project(tmp_path / "project", SHOP)
    step = {"declared_in": "ci.yml#jobs.test.steps.1", "cwd": ".", "packages": packages}
    planned = {"runs": [{"root": ".", "runner": observer.RUNNER, "argv": observer.ARGV}], "toolchains": [], "gaps": []}
    with egress.analysis(str(project), allow_all_hosts=True), egress.asking(observer.NAME), egress.within(str(project)), \
            container.beside([], {}, [step] if packages else []) as said:
        result = observer.observe(project, planned, tmp_path / "out")
    found = {(site["file"], site["name"]): [(end["kind"], end.get("file") or end["module"], end["name"])
                                            for end in site["callees"]] for site in result["sites"]}
    print("LINKAGE", packages, json.dumps([said.ci_steps, result["gaps"], result["facts"], sorted(map(str, found.items()))]),
          flush=True)
    assert [(run["exit_code"], run["tests"]) for run in result["runs"]] == [(0, {"passed": 2, "failed": 0})]
    assert [found.pop(("test_shop.c", name)) for name in ("gift", "wrap")] == [
        [("external", "???", name)] for name in ("gift", "wrap")]
    late = {("till.c", "price_total"), ("price.c", "price_of"), ("kiosk.c", "price_of"), ("counter.c", "price_of"),
            ("test_fixed.c", "sale")}
    if packages == ["gcc-multilib"]:
        assert {place for place, ends in found.items() if any(end[2].startswith("0x") for end in ends)} == late
        assert [gap["kind"] for gap in result["gaps"]] == ["recorder_messages"] and result["facts"]["nameless"] == len(late)
        found = {place: ends for place, ends in found.items() if place not in late}
    else:
        assert result["gaps"] == [] and "nameless" not in result["facts"]
        late = set()
    assert found == {place: ends for place, ends in {
        ("price.c", "price_of"): [("project", "price.c", "price_of")],
        ("till.c", "price_total"): [("project", "price.c", "price_total")],
        ("kiosk.c", "price_of"): [("project", "price.c", "price_of")],
        ("test_shop.c", "receipt"): [("project", "till.c", "receipt")],
        ("test_shop.c", "ticket"): [("project", "kiosk.c", "ticket")],
        ("test_shop.c", "price_total"): [("project", "price.c", "price_total")],
        ("counter.c", "price_of"): [("project", "price.c", "price_of")],
        ("test_fixed.c", "sale"): [("project", "counter.c", "sale")],
        ("test_fixed.c", "rule"): [("project", "price.c", "price_of")],
        ("test_shop.c", "printf"): [("external", "libc.so.6", "printf")]}.items() if place not in late}


def test_a_call_through_a_function_pointer_is_a_site_at_its_field_with_the_function_it_reached(tmp_path):
    project = write_project(tmp_path / "project")
    sites, facts = callgrind.read(observation(tmp_path / "observed"), project)
    assert by_place(sites) == {(LIB, 13, 25, "area"): ["square_area"], (LIB, 14, 11, "twice"): ["twice"],
                               (MAIN, 6, 14, "total"): ["total"], (MAIN, 7, 4, "printf"): ["printf"]}
    [site] = [site for site in sites if site["name"] == "area"]
    assert site["callees"] == [{"kind": "project", "file": LIB, "line": 2, "column": 0, "name": "square_area",
                                "type": "function"}]
    [twice] = [site for site in sites if site["name"] == "twice"]
    assert twice["callees"][0]["line"] == 7  # where the definition starts: `static`, as the snapshot declares it
    [printf] = [site for site in sites if site["name"] == "printf"]
    assert observer.external(printf["callees"][0]) == {"manager": "system", "package": "libc.so.6", "version": None}
    assert facts == {"processes": 2, "calls": 4, "unplaced": UNREAD}


def test_the_sites_join_the_snapshots_references(tmp_path):
    project = write_project(tmp_path / "project")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    sites, _facts = callgrind.read(observation(tmp_path / "observed"), project)
    with code_graph.Snapshot(manifest) as snap:
        rows, facts = dynamic.join(snap, "c", sites, [], observer)
        names = {identity: (rel, span[0], parts[-1] if parts else "")
                 for identity, rel, _kind, _resolution, _target, span, parts, _reason in snap.references("c")}
        square, twice, total = (snap.function_at(LIB, 3, 0), snap.function_at(LIB, 8, 0), snap.function_at(LIB, 10, 0))
    assert None not in (square, twice, total)
    found: dict = {}
    for row in rows:
        found.setdefault(names[row["reference_id"]], set()).add((row["verdict"], row["target_id"]))
    assert found[(LIB, 14, "area")] == {("project-callable", square)}
    assert found[(LIB, 15, "twice")] == {("project-callable", twice)}
    assert found[(MAIN, 7, "total")] == {("project-callable", total)}
    assert {verdict for verdict, _target in found[(MAIN, 8, "printf")]} == {"external"}
    assert facts["joined"] == 4


# ------------------------------------------------------------------ the plan

def record(*roots: str, kind: str = "cmake-target", toolchains=()) -> dict:
    return {"units": [{"kind": kind, "root": root, "name": f"t{number}"} for number, root in enumerate(roots)],
            "workspace": [], "toolchains": list(toolchains)}


def reader(texts: dict):
    return lambda rel: texts.get(rel, "")


def test_a_cmake_root_that_declares_tests_is_a_run_of_ctest_after_its_build():
    planned = observer.plan(record("."), sorted(FILES), reader(FILES))
    assert planned["runs"] == [{"root": ".", "runner": "ctest", "argv": observer.ARGV}]
    assert planned["gaps"] == []


def test_a_root_where_ctest_registers_no_test_is_left_to_the_pre_map_s_gap():
    """The pre-map's `tests` entry carries CTest's own count (`ctest --show-only=json-v1`): zero runs nothing,
    and the pre-map's `no_tests` gap says why; a root with no count (its configure failed) runs, and CTest says."""
    files = {"a/CMakeLists.txt": "", "b/CMakeLists.txt": "", "c/CMakeLists.txt": ""}
    planned = observer.plan({**record("a", "b", "c"), "tests": [
        {"root": "a", "runner": "ctest", "declared_in": "a/CMakeLists.txt", "count": 0},
        {"root": "b", "runner": "ctest", "declared_in": "b/CMakeLists.txt", "count": 2}]}, sorted(files), reader(files))
    assert [run["root"] for run in planned["runs"]] == ["b", "c"] and planned["gaps"] == []


def test_tests_a_subfolder_adds_run_from_the_top_configure():
    files = {"CMakeLists.txt": "project(ringbuf CXX)\nif(PROJECT_IS_TOP_LEVEL)\n  enable_testing()\n"
                               "  add_subdirectory(tests)\nendif()\n",
             "tests/CMakeLists.txt": "add_executable(t t.cpp)\nadd_test(NAME ring COMMAND t)\n"}
    planned = observer.plan(record(".", "tests"), sorted(files), reader(files))
    assert [run["root"] for run in planned["runs"]] == ["."] and planned["gaps"] == []


def test_the_fixtures_tests_run_from_the_root_the_pre_map_names_by_the_empty_path():
    """sys-cpp-header-only: a header-only library at the root, named by the empty path, its test in tests/."""
    fixture = HERE.parent / "tests/fixtures/benchmarks/project-model/fixtures/sys-cpp-header-only"
    record = json.loads((fixture / "expected.json").read_text(encoding="utf-8"))
    assert [unit["root"] for unit in record["units"]] == ["", "tests"]
    files = sorted(path.relative_to(fixture).as_posix() for path in fixture.rglob("*") if path.is_file())
    planned = observer.plan({**record, "workspace": []}, files, lambda rel: (fixture / rel).read_text(encoding="utf-8"))
    assert [(run["root"], run["runner"]) for run in planned["runs"]] == [(".", "ctest")]
    assert planned["gaps"] == []


def test_a_unit_another_build_makes_is_a_gap_naming_it():
    planned = observer.plan(record("native", kind="meson-target"), ["native/meson.build"], reader({}))
    assert planned["runs"] == []
    [gap] = planned["gaps"]
    assert (gap["kind"], gap["path"]) == ("runner_not_observed", "native") and "meson" in gap["detail"]


def made(root=".", sources=("main.c",), configure=False, goals=("check",), tests=()) -> dict:
    """A pre-map with one `make-target` unit in `root` and the goals its makefile's listing holds."""
    makefile = posixpath.join(root, "Makefile.in" if configure else "Makefile").removeprefix("./")
    return {"units": [{"kind": "make-target", "root": root, "name": "app", "manifest": makefile,
                       "config": {"sources": list(sources), **({"configure": "configure"} if configure else {})}}],
            "workspace": [], "toolchains": [], "tests": list(tests),
            "command_files": [{"path": makefile, "partial": False, "nodes": [
                {"id": f"{makefile}:{goal}", "by": "tool", "file": makefile, "line": 10 + number, "name": goal,
                 "root": root, "call": ["make", goal], "needs": []} for number, goal in enumerate(goals)]}]}


def test_a_make_build_s_check_goal_runs_as_written_under_callgrind():
    """A `make-target` with a C source: its makefile's `check` goal (the GNU Coding Standards' name) before `test`,
    cited at its node; no `runner_not_observed` gap for the folder."""
    planned = observer.plan(made(goals=("test", "check")), ["Makefile"], reader({}))
    assert planned["runs"] == [{"root": ".", "runner": "make", "argv": ["make", "check"], "declared_in": "Makefile:11",
                                "script": True, "build": "make"}]
    assert planned["gaps"] == []


def test_a_make_build_s_declared_test_command_comes_before_its_goal_and_its_configure_runs_first():
    declared = {"root": "lib", "runner": "make", "argv": ["make", "unit"], "declared_in": "ci.yml#jobs.t.steps.1"}
    planned = observer.plan(made("lib", ("lib/a.cc",), configure=True, tests=[declared]), ["lib/Makefile.in"],
                            reader({}))
    assert [(run["argv"], run["declared_in"], run["configure"]) for run in planned["runs"]] == [
        (["make", "unit"], "ci.yml#jobs.t.steps.1", True)]


def test_a_make_build_inside_a_top_cmake_folder_is_its_configure_s_and_all_runs_before_the_tests():
    """A Make build's folder below a top CMake folder with a `CMakeLists.txt` of its own is that configure's
    (`add_subdirectory`): no run of its own; one without (a library kept with its Makefile) is Make's; one that
    declares `all` builds it first, apart from the tests."""
    inner = made("cmake/sub")
    inner["units"].append({"kind": "cmake-target", "root": "cmake", "name": "top", "config": {"sources": ["a.c"]}})
    planned = observer.plan(inner, ["cmake/CMakeLists.txt", "cmake/sub/CMakeLists.txt", "cmake/sub/Makefile"],
                            reader({}))
    assert [run["runner"] for run in planned["runs"]] == ["ctest"]
    planned = observer.plan(inner, ["cmake/CMakeLists.txt", "cmake/sub/Makefile"], reader({}))
    assert sorted(run["runner"] for run in planned["runs"]) == ["ctest", "make"]
    planned = observer.plan(made(goals=("all", "check")), ["Makefile"], reader({}))
    assert [(run["argv"], run.get("all")) for run in planned["runs"]] == [(["make", "check"], True)]


def test_a_make_build_without_a_test_goal_or_without_c_sources_is_no_run():
    planned = observer.plan(made(goals=("all",)), ["Makefile"], reader({}))
    assert planned["runs"] == [] and [gap["kind"] for gap in planned["gaps"]] == ["no_tests"]
    planned = observer.plan(made(sources=("gen.py",)), ["Makefile"], reader({}))
    assert planned["runs"] == [] and [gap["kind"] for gap in planned["gaps"]] == ["runner_not_observed"]


def test_a_make_run_traces_the_recipe_shell_and_its_exit_code_is_its_outcome():
    run = {"root": "lib", "runner": "make", "argv": ["make", "check"], "script": True, "build": "make",
           "configure": True, "all": True}
    _prepare, execute, _needs = observer.scripts({"runs": [run]}, {})
    assert f"--trace-children-skip=/usr/*,{preparation.T}/*" in execute and "/bin/*" not in execute
    assert "exec timeout -k 30 3600 env CFLAGS=-g CXXFLAGS=-g sh -c" in execute
    assert f"export PATH={observer.MADE}:$PATH" in execute  # a recursive $(MAKE) is not under /usr: traced
    assert (f"{{ {make_premap.CONFIGURE} ; }} || {{ echo {observer.UNSTARTED} configure; exit 3; }}; "
            f"make all || {{ echo {observer.UNSTARTED} all; exit 3; }}; exec {callgrind.VALGRIND_BIN}") in execute
    entry, gaps = observer._outcome(run, "2 12", "FAIL: t1\nmake: *** [check] Error 1\n", "ran")
    assert entry["state"] == "ran" and [(gap["kind"], gap["path"]) for gap in gaps] == [("tests_failed", "lib")]
    assert "FAIL: t1" in gaps[0]["detail"] and "tests" not in entry  # Make gives no count
    entry, gaps = observer._outcome(run, "0 12", "ok\n", "ran")
    assert (entry["state"], entry["exit_code"], gaps) == ("ran", 0, [])
    entry, gaps = observer._outcome(run, "3 4", f"cc: error\n{observer.UNSTARTED} all\n", "ran")
    assert entry["state"] == "not_started" and [gap["kind"] for gap in gaps] == ["tests_not_started"]
    assert gaps[0]["detail"].startswith("the all of lib failed")


def test_a_make_run_that_ends_well_with_no_call_in_its_folder_is_a_not_observed_gap():
    """`make check` exits with 0 but its recipes ran an interpreter, never a C program of the folder: no site in
    it is a `not_observed` gap; a site in it, or a failed run (its own gap), is none."""
    runs = [{"root": "lib", "runner": "make", "argv": ["make", "check"]},
            {"root": "app", "runner": "make", "argv": ["make", "test"]},
            {"root": "bad", "runner": "make", "argv": ["make", "check"]},
            {"root": ".", "runner": "ctest", "argv": ["ctest"]}]
    entries = [{"state": "ran", "exit_code": 0}, {"state": "ran", "exit_code": 0}, {"state": "ran", "exit_code": 2},
               {"state": "ran", "exit_code": 0}]
    sites = [{"file": "app/main.c", "line": 3}]
    assert [(gap["kind"], gap["path"]) for gap in observer._unobserved(runs, entries, sites)] == [
        ("not_observed", "lib")]


def test_without_a_native_unit_the_plan_says_so():
    planned = observer.plan({"units": [{"kind": "cargo-crate", "root": "."}]}, ["Cargo.toml"], reader({}))
    assert planned["runs"] == [] and planned["gaps"][0]["kind"] == "no_tests"


def test_a_cmake_above_the_pin_comes_from_the_pre_map():
    stated = [{"tool": "cmake", "version": "3.31.2", "declared_in": "CMakeLists.txt"}]
    planned = observer.plan(record(".", toolchains=stated), sorted(FILES), reader(FILES))
    assert planned["toolchains"] == stated


# ------------------------------------------------------------------ the container run

class ObserveTest(unittest.TestCase):
    def setUp(self):
        self.scratch = Path(tempfile.mkdtemp(prefix="daodan-dynamic-clang-test-"))
        self.addCleanup(shutil.rmtree, self.scratch, ignore_errors=True)
        self.state = self.scratch / "state"
        for name in ("containers", "images", "play"):
            (self.state / name).mkdir(parents=True)
        fake = self.scratch / "fake_docker.py"
        fake.write_text(PLAY.replace('["bash", "-c"]', '["sh", "-c"]') + FAKE_CLI, encoding="utf-8")
        self.engine = container.Engine("fake", (sys.executable, str(fake), str(self.state)))
        self.project = write_project(self.scratch / "project")
        self.out = self.scratch / "out"
        tool = self.scratch / "tool.bin"
        tool.write_bytes(b"a pinned download")
        for patcher in (mock.patch.object(preparation, "fetched", return_value=tool),
                        mock.patch.object(container, "free_memory", return_value=64 * 2**30),
                        mock.patch("time.sleep")):
            patcher.start()
            self.addCleanup(patcher.stop)

    def play(self, phase: str, files: dict | None = None, text: str = "", code: int = 0):
        folder = self.state / "play" / phase
        for rel, content in (files or {}).items():
            target = folder / "fs" / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "log").write_text(text, encoding="utf-8")
        (folder / "code").write_text(str(code))

    def play_run(self, log: str = f"Test project {BUILD}\n    Start 1: shapes\n1/1 Test #1: shapes ........   Passed"
                                  "   12.31 sec\n\n100% tests passed, 0 tests failed out of 1\n",
                 code: int = 0, **files: str | None):
        out = observer.OUT.lstrip("/")
        given = {"calls.json": json.dumps({"processes": 2, "calls": CALLS, "unread": UNREAD}), "recorder.code": "0\n",
                 "sites.code": "0\n", "tests-0.log": log, "tests-0.code": f"{code}\n", **files}
        self.play("execute", {f"{out}/{name}": text for name, text in given.items() if text is not None})

    def observe(self, record_: dict | None = None, **options) -> dict:
        files = sorted(path.relative_to(self.project).as_posix() for path in self.project.rglob("*") if path.is_file())

        def read(rel: str) -> str:
            return (self.project / rel).read_text(encoding="utf-8")

        planned = observer.plan(record_ or record("."), files, read)
        if "declared" in options:  # what dynamic.run adds to every plan: the hosts the project declares
            planned["declared"] = {"hosts": options.pop("declared"), "where": {}}
        return observer.observe(self.project, planned, self.out, options.pop("engine", self.engine), **options)

    def created(self) -> list[list[str]]:
        path = self.state / "calls.jsonl"
        calls = [json.loads(row) for row in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
        return [call for call in calls if call[0] == "create" and not any(word.endswith(":/dns") for word in call)]

    def script(self, phase: str) -> str:
        return (self.state / "scripts" / f"{phase}.sh").read_text(encoding="utf-8")

    def test_the_preparation_reaches_the_hosts_the_project_declares(self):
        egress.respond("conan.corp.example", str(self.project), "once")  # approved for this analysis: it opens only then
        self.play_run()
        self.observe(declared=("conan.corp.example",))
        self.assertIn("conan.corp.example", self.created()[0])

    def test_the_tests_run_under_the_recorder_and_their_calls_come_back_as_sites(self):
        self.play_run()
        result = self.observe()
        self.assertEqual(result["state"], "ran")
        self.assertIsNone(dynamic.malformed(result))
        self.assertEqual(by_place(result["sites"])[(LIB, 13, 25, "area")], ["square_area"])
        self.assertEqual(result["gaps"], [])
        [run] = result["runs"]
        self.assertEqual((run["root"], run["runner"], run["argv"], run["state"], run["exit_code"], run["tests"]),
                         (".", "ctest", observer.ARGV, "ran", 0, {"passed": 1, "failed": 0}))

    def test_what_the_copy_of_the_project_left_out_is_a_gap_of_the_run(self):
        """A link Git tracks to outside the project stays out of the copy (`container.copy_perimeter`)."""
        left = {"kind": "link_outside", "path": "x.h", "target": "../y.h", "detail": "x.h links outside"}
        copied = container.copy_perimeter
        self.play_run()
        with mock.patch.object(container, "copy_perimeter", lambda *given: {**copied(*given), "gaps": [left]}):
            self.assertIn(left, self.observe()["gaps"])

    def test_the_build_is_a_debug_build_and_ctest_runs_under_callgrind_behind_the_proxy(self):
        self.play_run()
        self.observe()
        _proxy, _prepare, execute = self.created()
        for phase in (_prepare, execute):
            self.assertIn("daodan-workers", phase)
            self.assertIn("CMAKE_BUILD_PARALLEL_LEVEL", " ".join(phase))
        self.assertTrue(execute[execute.index("--network") + 1].startswith("daodan-net-"))  # behind the proxy (T1.F.3)
        prepared, executed = self.script("prepare"), self.script("execute")
        self.assertIn("cmake-3.28.3-linux-x86_64", prepared)
        for name in ("valgrind.deb", *(name for *_, name in callgrind.ELFUTILS), callgrind.LOADER[2]):
            self.assertIn(f"dpkg-deb -x {preparation.IN}/{name} ", prepared)
        self.assertIn(f'"--extra-debuginfo-path={preparation.T}/loader"', executed)
        self.assertIn(f'.debug "{preparation.T}/loader$(dirname "$so")/"', prepared)
        self.assertNotIn("DAODAN-MISSING libc6-dbg", prepared)  # the tests run without it, and again would change nothing
        self.assertIn("-DCMAKE_BUILD_TYPE=Debug", executed)
        self.assertIn(f"{BUILD}", executed)
        self.assertIn("--tool=callgrind", executed)
        self.assertLess(executed.index("cmake --build"), executed.index("--dump-instr=yes"))
        self.assertLess(executed.index("recorder.code"), executed.index("-DCMAKE_BUILD_TYPE=Debug"))
        self.assertLess(executed.index("-DCMAKE_BUILD_TYPE=Debug"), executed.index("callgrind_sites.py"))

    def test_vcpkg_restores_in_the_preparation_and_the_configure_reads_its_toolchain(self):
        (self.project / "vcpkg.json").write_text('{"dependencies": ["fmt"]}', encoding="utf-8")
        egress.respond("github.com", str(self.project), "once")  # approved for this analysis: it opens only then
        self.play_run()
        self.observe()
        proxy, _prepare, _execute = self.created()
        self.assertIn("github.com", proxy)
        prepared, executed = self.script("prepare"), self.script("execute")
        self.assertIn("vcpkg install", prepared)
        self.assertIn("DAODAN-RESTORE-FAILED vcpkg", prepared)
        self.assertIn("/daodan/state/prep/root/init.cmake", executed)

    def test_the_restore_is_the_analyzers_own_where_a_preset_names_conan_beside_vcpkg(self):
        """The observer restores a root as the C and C++ analyzer does (`indexers.clang.restores`, the pre-map's
        choice): the manager a configure preset's CMAKE_TOOLCHAIN_FILE names, else vcpkg; the project Debug on
        Release dependencies (`premap.cmake.conan`)."""
        presets = {"version": 3, "configurePresets": [
            {"name": "conan", "cacheVariables": {"CMAKE_TOOLCHAIN_FILE": "build/conan_toolchain.cmake"}}]}
        for name, text in {"vcpkg.json": '{"dependencies": ["fmt"]}', "conanfile.txt": "[requires]\nfmt/10.2.1\n",
                           "CMakePresets.json": json.dumps(presets)}.items():
            (self.project / name).write_text(text, encoding="utf-8")
        self.play_run()
        self.observe()
        prepared = self.script("prepare")
        self.assertIn(index.restores(self.project, ["."], "Debug")["."]["line"], prepared)
        self.assertIn('-s "&:build_type=Debug"', prepared)
        self.assertNotIn("vcpkg install", prepared)
        proxy, _prepare, _execute = self.created()
        self.assertIn("center2.conan.io", proxy)

    def test_the_project_is_not_changed_and_the_recorder_is_carried(self):
        before = tree_digest(self.project)
        self.play_run()
        self.observe()
        self.assertEqual(tree_digest(self.project), before)
        _proxy, prepare, _execute = self.created()  # the copy goes in the preparation
        carried = self.state / "containers" / prepare[prepare.index("--name") + 1] / "fs"
        for name in ("callgrind_sites.py", "callgrind_run.py", "valgrind.deb", "elfutils.deb", "cmake.tar.gz"):
            self.assertTrue((carried / preparation.IN.lstrip("/") / name).is_file(), name)

    def test_a_configure_or_build_that_fails_is_a_gap_with_its_words(self):
        log = ("-- The C compiler identification is GNU 13.3.0\nCMake Error at CMakeLists.txt:4 (find_package):\n"
               "  Could not find a package configuration file provided by \"fmt\"\n-- Configuring incomplete\n")
        self.play_run(log, 1, **{"calls.json": json.dumps({"processes": 0, "calls": [], "unread": {}})})
        result = self.observe()
        [gap] = result["gaps"]
        self.assertEqual((gap["kind"], gap["path"], result["runs"][0]["state"]),
                         ("tests_not_started", ".", "not_started"))
        self.assertIn("Could not find a package", gap["detail"])

    def test_failing_tests_are_said_and_what_they_called_is_kept(self):
        log = (f"Test project {BUILD}\n1/2 Test #1: shapes ...   Passed\n2/2 Test #2: other ...***Failed\n\n"
               "50% tests passed, 1 tests failed out of 2\n\nThe following tests FAILED:\n\t  2 - other (Failed)\n")
        self.play_run(log, 8)
        result = self.observe()
        [gap] = result["gaps"]
        self.assertEqual((gap["kind"], gap["path"]), ("tests_failed", "."))
        self.assertEqual(result["runs"][0]["tests"], {"passed": 1, "failed": 1})
        self.assertTrue(result["sites"])

    def test_a_test_ctest_stops_for_time_runs_again_beside_the_recorded_run(self):
        """What `callgrind_run.py` leaves where each failure ran out of time and then passed, and where one did not."""
        log = (f"Test project {BUILD}\n1/2 Test #1: shapes ...   Passed\n2/2 Test #2: other ...***Timeout\n\n"
               "50% tests passed, 1 tests failed out of 2\n\nThe following tests FAILED:\n\t  2 - other (Timeout)\n")
        for state, left, code, kinds, said in (
                ("passed", 0, 0, ["recorder_timeouts"], "a killed program writes no trace): 2 other"),
                ("timeout", 0, 8, ["tests_failed"], "1 did not end"), ("timeout", 0, 0, ["tests_failed"], "1 did not end"),
                ("not_run", 0, 8, ["tests_failed"], "1 did not run"),
                # `--stop-on-failure`: what passed explains the failure, and not the tests that never started
                ("passed", 3, 8, ["tests_failed", "recorder_timeouts"], "1 passed. 3 more tests did not start")):
            again = {"program": "ctest", "at": 1010.9, "seconds": 90.5, "exit_code": 8, "failed": 1, "left": left,
                     "ending": 0.0, "again": [{"test": "2 other", "state": state, "seconds": 1.5}]}
            self.play_run(log, **{"tests-0.code": f"{code} 100 1000\n", "again-0.jsonl": json.dumps(again) + "\n"})
            result = self.observe()
            self.assertEqual([gap["kind"] for gap in result["gaps"]], kinds)
            self.assertIn(said, result["gaps"][0]["detail"])
            [run] = result["runs"]
            self.assertEqual((run["tests"], run["exit_code"], run["build_seconds"]), ({"passed": 1, "failed": 1}, code, 10))
            self.assertEqual(run["normal_speed"], [{key: value for key, value in again.items() if key != "at"}])
            self.assertTrue(result["sites"])
        executed = self.script("execute")
        self.assertIn(f'"{preparation.IN}/callgrind_run.py" "$ends" "ctest" "{observer.OUT}/again-0.jsonl"', executed)
        self.assertLess(executed.index(callgrind.ends(observer.LIMIT)), executed.index("-DCMAKE_BUILD_TYPE=Debug"))
        self.play_run(log, 8, **{"again-0.jsonl": ""})  # no receipt: whether time was the cause is not known, and the gap says so
        self.assertIn("no test ran again at normal speed", self.observe()["gaps"][0]["detail"])

    def test_each_run_has_its_own_receipts(self):
        log = (f"Test project {BUILD}\n1/1 Test #1: other ...***Timeout\n\n0% tests passed, 1 tests failed out of 1\n\n"
               "The following tests FAILED:\n\t  1 - other (Timeout)\n")
        again = {"program": "ctest", "at": 1010.2, "seconds": 90.5, "exit_code": 8, "failed": 1, "left": 0, "ending": 0.0,
                 "again": [{"test": "1 other", "state": "passed", "seconds": 1.5}]}
        planned = {"runs": [{"root": root, "runner": observer.RUNNER, "argv": observer.ARGV} for root in (".", "cart")],
                   "gaps": [], "toolchains": []}
        self.play_run(**{"tests-1.log": log, "tests-1.code": "0\n", "again-1.jsonl": json.dumps(again)})
        first, second = observer.observe(self.project, planned, self.out, self.engine)["runs"]
        self.assertNotIn("normal_speed", first)
        self.assertEqual(second["normal_speed"][0]["again"], again["again"])
        for number in (0, 1):
            self.assertIn(f"/again-{number}.jsonl", self.script("execute"))

    def test_a_build_that_declares_no_test_with_its_options_is_a_gap(self):
        self.play_run(f"Test project {BUILD}\nNo tests were found!!!\n\n100% tests passed, 0 tests failed out of 4\n", 0)
        self.assertEqual(self.observe()["runs"][0]["state"], "ran")  # a CTest that a test ran said it
        self.play_run(f"Test project {BUILD}\nNo tests were found!!!\n", 0)
        result = self.observe()
        [gap] = result["gaps"]
        self.assertEqual((gap["kind"], gap["path"], result["runs"][0]["state"]), ("no_tests", ".", "no_tests"))

    def test_a_run_that_outlasts_its_time_is_a_gap_and_keeps_what_it_recorded(self):
        self.play_run(f"Test project {BUILD}\n    Start 1: shapes\n", 124)
        result = self.observe()
        [gap] = result["gaps"]
        self.assertEqual((gap["kind"], result["runs"][0]["state"]), ("tests_timeout", "timeout"))
        self.assertTrue(result["sites"])

    def test_a_valgrind_that_does_not_run_here_is_a_gap_and_no_test_runs(self):
        self.play_run(**{"recorder.code": "1\n", "recorder.log": "valgrind: m_ume.c: can't load\n",
                         "tests-0.log": None, "tests-0.code": None, "calls.json": None})
        result = self.observe()
        self.assertEqual([gap["kind"] for gap in result["gaps"]], ["recorder_failed"])
        self.assertEqual((result["sites"], result["runs"]), ([], []))


def test_meson_autotools_and_bazel_plans_scripts_and_outcomes():
    from daodan.core.dynamic import runner as dynamic_runner

    meson_rec = {"units": [{"kind": "meson-target", "root": ".", "name": "lib", "config": {"sources": ["src/a.c"]}}]}
    mp = observer.plan(meson_rec, ["meson.build", "src/a.c"], reader({}))
    assert mp["gaps"] == [] and mp["runs"] == [{"root": ".", "runner": "meson test", "argv": observer.MESON_ARGV, "build": "meson"}]
    mprep, mexec, mneeds = observer.scripts(mp, {})
    assert "latest meson" in mprep and "latest ninja" in mprep and preparation.MISE in mneeds["files"]
    assert "meson setup --buildtype=debug --wrap-mode nodownload" in mexec and "--wrapper=" in mexec
    assert '-j "$DAODAN_CPUS"' in mexec
    me, mg = observer._outcome(mp["runs"][0], "0 5", "Ok:                 3\nFail:               0\nTimeout:            0\n", "ran")
    assert me["state"] == "ran" and me["tests"] == {"passed": 3, "failed": 0} and mg == []

    auto_rec = {"units": [{"kind": "autotools-project", "root": ".", "name": "libogg", "manifest": "configure.ac",
                           "config": {"sources": ["src/bitwise.c"]}}]}
    ap = observer.plan(auto_rec, ["configure.ac", "src/bitwise.c"], reader({}))
    assert ap["gaps"] == [] and ap["runs"][0]["build"] == "autotools"
    _, aexec, _ = observer.scripts(ap, {})
    assert "autoreconf -fi" in aexec and 'CFLAGS="-g -O0"' in aexec and "check" in aexec
    assert '-j "$DAODAN_CPUS"' in aexec
    ae, ag = observer._outcome(ap["runs"][0], "0 4", "PASS: test_bitwise\n", "ran")
    assert ae["state"] == "ran" and ag == []

    bz_rec = {"units": [{"kind": "bazel-target", "root": "test", "name": "//test:t", "config": {"rule": "cc_test", "sources": ["test/t.cc"]}}]}
    bp = observer.plan(bz_rec, ["MODULE.bazel", "test/BUILD", "test/t.cc"], reader({}))
    assert bp["gaps"] == [] and bp["runs"][0]["build"] == "bazel"
    bprep, bexec, bneeds = observer.scripts(bp, {})
    assert "latest bazel" in bprep and preparation.MISE in bneeds["files"]
    assert "bcr.bazel.build" in bneeds["hosts"]
    assert "USER=daodan bazel --output_user_root=" in bprep and "--batch fetch //..." in bprep
    assert "--compilation_mode=dbg" in bexec and "--nofetch" in bexec and "--test_env=VALGRIND_LIB" in bexec and "--run_under=" in bexec
    assert '--jobs="$DAODAN_CPUS"' in bexec
    be, bg = observer._outcome(bp["runs"][0], "0 8", "Executed 1 out of 1 test: 1 test passes.\n", "ran")
    assert be["state"] == "ran" and be["tests"] == {"passed": 1, "failed": 0} and bg == []

    # Dynamic app runner families for Meson, Autotools and Bazel
    assert dynamic_runner.family({"runner": "meson"}, {}) == "meson"
    assert dynamic_runner.family({"runner": "autotools"}, {}) == "autotools"
    assert dynamic_runner.family({"runner": "bazel"}, {}) == "bazel"
    assert callgrind_sites._inside("/daodan/state/build/meson-root/../../../../work/celt/laplace.c", "/work")
    assert not callgrind_sites._inside("/daodan/state/build/meson-root/../../../../usr/include/stdio.h", "/work")
    _, bz_run_exec = dynamic_runner.build_scripts({
        "apps": [{"root": ".", "family": "bazel", "runner": "bazel", "argv": ["bazel", "run", "//app:app"],
                  "build": {"root": ".", "runner": "bazel", "argv": ["bazel", "build", "//app:app"]}}]
    }, [])
    assert "export USER=daodan" in bz_run_exec and "--nofetch" in bz_run_exec
