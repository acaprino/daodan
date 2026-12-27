"""The programs with a window drawn at random from Ubuntu's source indexes, twelve for CMake and twelve for Meson.

    python benchmarks/configure-packages/sample.py [--seed N] [--without <source package> ...]

A program is in the pool when its source is in `main` or `universe` of Ubuntu 24.04, builds a package of its own name that
is no library, needs the development package of a window toolkit and weighs less than 20 MB. `--without` leaves out
programs already used. Each line is a package for `measure.py`, then its tool and its version after a `#`.
"""
from __future__ import annotations

import argparse
from collections.abc import Iterable, Iterator
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from daodan.core.preparation import libraries  # noqa: E402

ARCHIVE, SUITE = "https://archive.ubuntu.com/ubuntu", "noble"
TOOLKITS = {"qt6-base-dev", "qtbase5-dev", "libgtk-3-dev", "libgtk-4-dev", "libsdl2-dev", "libwxgtk3.2-dev"}
TOOLS = {"cmake": {"cmake", "extra-cmake-modules"}, "meson": {"meson"}}  # Meson where a source names both
SEEN = {"qpwgraph", "wxmaxima", "corsix-th", "qbittorrent", "keepassxc", "celluloid", "zathura", "openttd", "flameshot",
        "transmission", "notepadnext", "featherpad"}  # read while the program was written, or in window-starts
BYTES, EACH = 20_000_000, 12


def paragraphs(lines: Iterable[str]) -> Iterator[dict[str, str]]:
    """The fields of each paragraph of a control file (Debian Policy 5.1)."""
    found, field = {}, ""
    for line in lines:
        if not line.strip():
            if found:
                yield found
            found = {}
        elif line[0] in " \t":
            found[field] += line
        else:
            field, _, value = line.partition(":")
            found[field] = value.strip() + "\n"
    if found:
        yield found


def pool() -> dict[str, list[tuple[str, str]]]:
    found: dict[str, set[tuple[str, str]]] = {tool: set() for tool in TOOLS}
    for component in ("main", "universe"):
        for source in paragraphs(libraries.indexed(ARCHIVE, SUITE, f"{component}/source/Sources.gz")):
            package = source["Package"].strip()
            needs = {name for field, value in source.items() if field.startswith("Build-Depends")
                     for one in value.replace("|", ",").split(",") for name in libraries.named(one)}
            size = sum(int(line.split()[1]) for line in source["Files"].splitlines() if line.strip())
            if (not needs & TOOLKITS or package in SEEN or package.startswith("lib") or size > BYTES
                    or package not in {name.strip() for name in source["Binary"].split(",")}):
                continue
            tool = next((tool for tool in ("meson", "cmake") if needs & TOOLS[tool]), None)
            if tool:
                found[tool].add((package, source["Version"].strip()))
    return {tool: sorted(one) for tool, one in found.items()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--seed", type=int, default=20261227)
    parser.add_argument("--without", nargs="*", default=[])
    asked = parser.parse_args()
    draw = random.Random(asked.seed)
    for tool, programs in pool().items():
        programs = [one for one in programs if one[0] not in asked.without]
        print(f"# {tool}: {EACH} of {len(programs)}", file=sys.stderr)
        for package, version in sorted(draw.sample(programs, EACH)):
            print(package, f"# {tool} {version}")


if __name__ == "__main__":
    main()
