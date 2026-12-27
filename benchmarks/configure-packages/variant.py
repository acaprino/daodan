"""`configure_packages.py` with one kind of evidence less or more, for the second point of the decision rule.

    python3 -I variant.py <kind> <the project> <folder of the tables> <programs> <configure>

`without-package`, `without-module` and `without-program` take away the configuration files of CMake's packages,
pkg-config's modules or the programs. `with-library` and `with-scan` give back the two kinds the first measure took out
of the program: the libraries that `find_library` of either tool did not find (`system-libraries.tsv`), and the
dependencies that `meson introspect --scan-dependencies` lists before the first configure.
"""
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

FILE = Path(__file__).resolve().parents[2] / "daodan/core/preparation/configure_packages.py"
KINDS = {"without-package": (".cmake", ".cps"), "without-module": (".pc",), "without-program": ("",)}


def less(program, kind: str) -> None:
    shipped = program.Owners.of
    program.Owners.of = lambda self, name: (
        [] if (Path(name).suffix if Path(name).suffix in program.TABLES else "") in KINDS[kind] else shipped(self, name))


def libraries(program) -> None:
    program.TABLES[".so"] = "system-libraries.tsv"
    cmake, meson = program.cmake_lookups, program.meson_lookups

    def cmake_lookups(events):
        yield from cmake(events)
        lost = [event for event in events if event["kind"] == "find-v1" and not event.get("found")]
        yield from ([f"lib{name}.so" for name in event["names"]] for event in lost
                    if event["mode"] == "library" and event["backtrace"][-1:] == lost[-1]["backtrace"][-1:])

    def meson_lookups(said):
        yield from meson(said)
        yield from ([f"lib{name}.so"] for name in re.findall(r"^Library (\S+) found: NO", said, re.M))
    program.cmake_lookups, program.meson_lookups = cmake_lookups, meson_lookups


def scan(program) -> None:
    configure = program.configure

    def first(argv):
        program.configure = configure
        code, said, lookups = configure(argv)
        listed = subprocess.run(["setpriv", f"--reuid={program.USER}", f"--regid={program.USER}", "--clear-groups", "meson",
                                 "introspect", "--scan-dependencies", "meson.build"], capture_output=True, text=True).stdout
        found = json.loads(listed) if listed.startswith("[") else ()  # none for a project of CMake
        return code, said, [*lookups, *([f"{one['name']}.pc"] for one in found if one["required"] and not one["conditional"])]
    program.configure = first


if __name__ == "__main__":
    spec = importlib.util.spec_from_file_location("configure_packages", FILE)
    program = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(program)
    kind, project, tables, programs, *argv = sys.argv[1:]
    less(program, kind) if kind in KINDS else {"with-library": libraries, "with-scan": scan}[kind](program)
    print(program.MARK + json.dumps(program.main(project, tables, set(filter(None, programs.split("/"))), argv)))
