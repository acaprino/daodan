"""The Ubuntu packages a configure of CMake or Meson lacks, found and installed until it passes. This file is a program:
the preparation runs it in the container as root, with the image's Python, and gives it the configure to repeat.

    python3 -I configure_packages.py <the copy of the project> <folder of the tables> <programs, a `/` between two>
                                     <configure, as an argument vector>

Each round runs the configure as `USER`, without root's rights, because it is the project's code. Where it fails, the
build tool itself says what it did not find:

- CMake, in its configure log (`cmake-configure-log(7)`), which its File API points to: the configuration files of each
  `find_package` that failed (`find_package-v1`), and the programs its last failed search asked for (`find-v1`). CMake
  writes both from 4.1: an older one, which a project may ask for, leaves only pkg-config's modules.
- Meson, in its output, where each program has a line with all the names it tried (`Program sassc sass found: NO`).
- Both, through pkg-config: `pkgconfig.WRAPPER` records each module it does not find.

The tables `libraries.py` builds from Ubuntu's indexes name the package of a configuration file or a pkg-config module.
Ubuntu's own `command-not-found` names the package of a program, and a package of the program's own name that
depends on that one is the whole program (`valac`, whose `valac-bin` has no bindings). A name in more than one package
is a choice Daodan does not make, and nothing is installed for it. Where a configure fails and asks for no package more,
the private headers of the libraries there go in (`private`): Ubuntu keeps those of Qt apart, and CMake says that they are
missing in its error alone. The last line of the output is `MARK` and a JSON
object: `configured`, `packages`, those installed, and what the last configure still lacked: `choices`, the names in more
than one package, and `refused`, the packages APT did not install.

A configure that passes can leave a program out: its toolkit is optional, and the image has none (`feature` options of
Meson at `auto`, a `find_package` that is not `REQUIRED`). The menu entries of the project name `programs` that open in a
window. While one of them is not among those the configure builds, the rounds go on for the names of the window toolkits
alone (`TOOLKITS`) that it looked for in vain, then for what the configure lacks with them. The configure that stays is the
first one that built the most of these programs: the packages that came after it go away.

Evaluated and not used: the error messages of CMake, whose text has no fixed form where the log has one; `apt-file`,
which downloads about 240 MB of indexes into each container; `apt-get build-dep`, which knows only the projects Ubuntu
packages. Meson has no log a program can read, so its lines are read as text. Two kinds of evidence found too little to
stay (benchmarks/configure-packages): the dependencies that `meson introspect --scan-dependencies` lists before a
configure, and the libraries that `find_library` of either tool asked for.

The configure may write beside its sources, also in a folder beside its own, so the copy is `USER`'s until the rounds end,
then root's again, as the preparation got it. It sees the image and what it asked for: the packages this program needs
itself go away before the first round, as steps 5 and 7 would not have them.

CPUs and memory: a configure and APT start no pool of workers. A configure killed for memory ends the rounds, and the
run that follows says so.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile

MARK = "DAODAN-CONFIGURE-PACKAGES "
USER = "65532"  # `container.NOBODY`
ROUNDS = 20  # each one but the last installs at least one package more
KILLED = 137
APT = ("/usr/bin/apt-get", "-o", "Acquire::Languages=none", "-qq")
COMMANDS = Path("/var/lib/command-not-found/commands.db")
PROGRAMS = "/usr/bin"  # `premap.meson.PROGRAMS`, which the container does not have
TABLES = {".pc": "system-pkgconfig.tsv", ".cmake": "system-cmake.tsv", ".cps": "system-cmake.tsv"}
# The libraries that a window comes from, as Ubuntu's packages (`premap.linked_windows.WINDOWS`; of Qt, the one that its
# Widgets and its Quick need).
TOOLKITS = {"libqt5gui5t64", "libqt6gui6t64", "libgtk-3-0t64", "libgtk-4-1", "libwxgtk3.2-1t64", "libsdl2-2.0-0", "libglfw3"}
MESON_PROGRAM = re.compile(r"^Program (.+?) found: NO", re.M)
MESON_COMPILER = re.compile(r"ERROR: Could not execute \w+ compiler: (\S+)")


def answer(said: str) -> dict:
    """What the program's last line says, for whoever ran it; nothing installed where it did not end."""
    last = said.rpartition(MARK)[2]
    try:
        return json.loads(last)
    except ValueError:
        return {"configured": False, "packages": [], "choices": {}, "refused": []}


def gaps(tool: str, top: str, found: dict) -> list[dict]:
    """A gap for each name in more than one package and one for the packages APT did not install, where the configure
    still fails."""
    refused = [{"kind": "system_packages_failed", "path": top,
                "detail": f"{tool} lacks {', '.join(found['refused'])}, which APT did not install"}] if found["refused"] else []
    return [{"kind": "system_package_unavailable", "path": top,
             "detail": f"{tool} did not find {name}: Ubuntu ships it in {' or '.join(packages)}, a choice Daodan does not make"}
            for name, packages in found["choices"].items()] + refused


def cmake_lookups(events: list[dict], passed: bool = False):
    """The file names of each search that failed, in the order CMake tries them. Of the programs, where the configure
    failed, only those of its last search, which can have stopped it."""
    for event in events:
        if event["kind"] == "find_package-v1" and not event.get("found"):
            yield [config["filename"] for config in event.get("configs") or ()]
    lost = [event for event in events if event["kind"] == "find-v1" and not event.get("found")]
    for event in lost:
        if event["mode"] == "program" and (passed or event["backtrace"][-1:] == lost[-1]["backtrace"][-1:]):
            yield list(event["names"])


def meson_lookups(said: str):
    for names in [*MESON_PROGRAM.findall(said), *MESON_COMPILER.findall(said)]:
        yield names.split()


def programs(answer: str) -> set[str]:
    """The files of the programs a configure that passed builds or installs, from its answer: the replies of CMake's File
    API, each after a line with its name (`premap.cmake.SCRIPT`), or Meson's introspection."""
    if answer.startswith("{"):
        said = json.loads(answer)
        built = [file for target in said["targets"] if target["type"] == "executable" for file in target["filename"]]
        return {Path(file).name for file in (*built, *(
            file for file in (said.get("installed") or {}).values() if str(Path(file).parent) == PROGRAMS))}
    replies = [(name, json.loads(text)) for name, _, text in (reply.partition("\n") for reply in answer.split("\x1e"))
               if name.startswith(("target-", "directory-"))]
    return {said["nameOnDisk"] for name, said in replies
            if name.startswith("target-") and said["type"] == "EXECUTABLE" and not said.get("imported")} | {
        Path(path if isinstance(path, str) else path["to"]).name for name, said in replies
        if name.startswith("directory-") for one in said["installers"]
        if one["type"] == "file" and Path(one["destination"]).name == Path(PROGRAMS).name for path in one["paths"]}


def events(folder: Path) -> list[dict]:
    """What the log of the configure under `folder` tells, in its order. The index of the File API, or its error index
    where the configure failed, names the file that says where the log is (`cmake-file-api(7)`)."""
    index = next((file for kind in ("error", "index") for file in folder.glob(f"**/.cmake/api/v1/reply/{kind}-*.json")), None)
    logs = [json.loads(index.with_name(one["jsonFile"]).read_text("utf-8"))["path"]
            for one in json.loads(index.read_text("utf-8")).get("objects") or () if one["kind"] == "configureLog"] if index else []
    if not logs:
        return []
    import yaml
    text = Path(logs[0]).read_text("utf-8", "replace")
    return [event for document in yaml.load_all(text, yaml.CSafeLoader) for event in (document or {}).get("events") or ()]


class Owners:
    """The packages that ship a name: from the tables, or from Ubuntu's index of commands for a program."""

    def __init__(self, tables: Path, commands: sqlite3.Connection):
        self.commands = commands
        self.rows: dict[str, list[str]] = {}
        for table in sorted(set(TABLES.values())):
            for line in (tables / table).read_text(encoding="utf-8").splitlines():
                name, _, packages = line.partition("\t")
                if packages and not line.startswith("#"):
                    self.rows[name] = packages.split()

    def of(self, name: str) -> list[str]:
        if Path(name).suffix in TABLES:
            return self.rows.get(name, [])
        owners = [package for package, in self.commands.execute(
            "select distinct packages.name from commands join packages using (pkgID) where command = ?"
            " order by packages.name", (name,))]
        return [name] if owners and needs(name) & set(owners) else owners


def needs(*packages: str) -> set[str]:
    """The packages that `packages` depend on, those that provide a virtual one with them."""
    said = run(["apt-cache", "depends", "--important", "--", *packages], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return {word for line in said.stdout.splitlines() if line.startswith(" ")
            for word in line.split()[-1:] if word[0] != "<"}


def toolkit(package: str) -> bool:
    """Whether `package` brings a window toolkit, or a library made with one: `libgtkmm-4.0-dev`, `qt6-svg-dev`, whose
    `libqt6svgwidgets6` needs `libqt6gui6t64`."""
    first = needs(package)
    return bool(TOOLKITS & (first | needs(*first)))


def run(argv, **options) -> subprocess.CompletedProcess:
    return subprocess.run(argv, stdin=subprocess.DEVNULL, text=True, errors="replace", **options)


def apt(*words: str) -> bool:
    return run([*APT, *words], stdout=sys.stderr, env={**os.environ, "DEBIAN_FRONTEND": "noninteractive"}).returncode == 0


def install(*packages: str) -> bool:
    return apt("install", "-y", "--no-install-recommends", "--no-remove", *packages)


def present(package: str) -> bool:
    """Whether the image or a round before has `package`, whose files did not help."""
    return run(["dpkg-query", "-W", "-f=${db:Status-Status}", "--", package], stdout=subprocess.PIPE,
               stderr=subprocess.DEVNULL).stdout == "installed"


def on_image() -> set[str]:
    """The names of the packages there now."""
    return set(run(["dpkg-query", "-W", "-f=${Package}\n"], stdout=subprocess.PIPE).stdout.split())


def private() -> list[str]:
    """The packages, not there yet, with the private headers of the libraries that are: `qt6-base-private-dev` of
    `qt6-base-dev`. A project that uses `Qt6::GuiPrivate` stops at the folder of those headers."""
    there = on_image()
    known = set(run(["apt-cache", "pkgnames"], stdout=subprocess.PIPE).stdout.split())
    return sorted({f"{name.removesuffix('-dev')}-private-dev" for name in there if name.endswith("-dev")} & known - there)


def prepare() -> sqlite3.Connection:
    """The parser of CMake's log, loaded, and Ubuntu's index of commands, which APT updates with its own."""
    before = on_image()
    if not (apt("update") and install("python3-yaml", "command-not-found") and apt("update") and COMMANDS.is_file()):
        raise SystemExit("APT did not install python3-yaml and command-not-found")
    import yaml  # noqa: F401  the image has none: `events` finds it loaded
    index = sqlite3.connect(":memory:")
    with sqlite3.connect(COMMANDS) as shipped:
        shipped.backup(index)
    if not apt("purge", "-y", *sorted(on_image() - before)):
        raise SystemExit("APT did not remove python3-yaml and command-not-found")
    return index


def configure(argv: list[str]) -> tuple[int, str, list[list[str]]]:
    """One configure as `USER`: its status, its answer and the names of each search that failed."""
    with tempfile.TemporaryDirectory(prefix="daodan-configure-") as folder:
        os.chmod(folder, 0o755)
        room = Path(folder, "tmp")
        room.mkdir()
        shutil.chown(room, int(USER), int(USER))
        modules = room / "modules"
        done = run(["setpriv", f"--reuid={USER}", f"--regid={USER}", "--clear-groups", "--no-new-privs", *argv],
                   stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                   env={**os.environ, "HOME": str(room), "TMPDIR": str(room), "DAODAN_PKG_CONFIG_MISSING": str(modules)})
        print(done.stderr, file=sys.stderr)
        asked = modules.read_text("utf-8", "replace").split() if modules.is_file() else []
        lookups = [[f"{name}.pc"] for name in dict.fromkeys(asked)]
        return done.returncode, done.stdout, [
            *lookups, *cmake_lookups(events(room), done.returncode == 0), *meson_lookups(done.stderr)]


def main(copy: str, tables: str, opened: set[str], argv: list[str]) -> dict:
    owners, installed, passed = Owners(Path(tables), prepare()), [], None
    run(["chown", "-Rh", f"{USER}:{USER}", copy])
    for _ in range(ROUNDS):
        choices, refused = {}, []
        code, answer, lookups = configure(argv)
        built = opened & programs(answer) if code == 0 else set()
        if code == 0 and (not passed or len(built) > len(passed["built"])):
            passed = {"built": built, "packages": list(installed), "image": on_image()}
        if code == KILLED or code == 0 and built == opened:
            break
        fresh = []
        for names in lookups:
            name, packages = next(((name, found) for name in names if (found := owners.of(name))), ("", []))
            if code == 0 and not (len(packages) == 1 and toolkit(*packages)):
                continue
            if len(packages) > 1:
                choices[name] = packages
            elif packages and packages[0] not in fresh and not present(*packages):
                fresh += packages
        if code != 0 and not fresh:
            fresh = private()
        if fresh and not install(*fresh):  # one that cannot be installed beside another keeps none of them out
            taken = [package for package in fresh if install(package)]
            refused, fresh = [package for package in fresh if package not in taken], taken
        if not fresh:
            break
        installed += fresh
    if passed:  # what came after it brought no program more
        if added := sorted(on_image() - passed["image"]):
            apt("purge", "-y", *added)
        code, installed, choices, refused = 0, passed["packages"], {}, []
    run(["chown", "-Rh", "0:0", copy])
    return {"configured": code == 0, "packages": installed, "choices": choices, "refused": refused}


if __name__ == "__main__":
    print(MARK + json.dumps(main(*sys.argv[1:3], set(filter(None, sys.argv[3].split("/"))), sys.argv[4:])))
