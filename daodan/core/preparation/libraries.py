"""The Ubuntu package of each shared library the loader finds by its name, and of each typelib GObject Introspection
finds by its namespace (`TABLE`), and the preparation lines that install the libraries a module's environment needs
and the image lacks.

The table comes from official sources, read again at every build. The first is the Contents index of the Ubuntu
archive (which package ships which file) for the release and architecture of `preparation.IMAGE`, with its three
pockets, each taken by the digest its `Release` file gives (`Acquire-By-Hash`). The second is the system search path of
that image's loader (`ld.so --help`). The table keeps the libraries a package puts in that path, and the typelibs a
package puts in the `girepository-1.0` folder of one of its folders (`TYPELIBS`). For each one it keeps
the packages of the first component, in Ubuntu's order, that ships it; more than one is a choice Daodan does not make. A
library package is named after its soname (Debian Policy 8.1), so the table holds on arm64 as well. A library that
reaches the path only through a link `update-alternatives` makes when the package installs (`libblas.so.3`,
`liblapack.so.3`) is in no index, so it is not in the table. `.github/workflows/libraries.yml` builds the table every
week and brings it to `develop`:

    python -m daodan.core.preparation.libraries --out daodan/data

In the container, after the restores, `ldd` lists what the shared objects of the project and of its environments need
and the loader does not find. It is glibc's command, the one Qt's Linux deployment page names. The table names the
packages of those libraries, and `apt-get` installs them. ldd runs once per file, so an object the loader cannot read
(a truncated one) loses only itself. A library the table does not hold, or for which it holds more than one package, is
a line of the log; the start then says whether the app needed it. ldd and apt-get take no shape, because they start no
workers. The preparation has no memory reading: an `apt-get` killed for memory is the `libraries@ubuntu` gap, and a
scan killed for memory installs less, so the start's error (`app_not_started`) names the library it lacked.

Evaluated and not used:
- `apt-file`: it reads the same index, but it would download it into every container (about 240 MB a run).
- `dpkg-shlibdeps`: it knows only the packages already installed.
- `auditwheel show`: it names what a wheel needs, not the package that ships it.
- PEP 725 `[external]`: a draft that PySide6 and wxPython do not declare.
- `apt_pkg` (python3-apt) and python-debian, for the dependencies in the Packages indexes: a package of the system and a
  dependency more, for three fields of one line each.
No ready reader of Contents exists in the standard library or in Daodan's dependencies (python-debian has none). Its
format is two fields per line (Debian's wiki, RepositoryFormat), split below. The `Release` file is RFC 822 text, which
`email` reads.

The same indexes give a second table (`PKGCONFIG`): each `.pc` file in pkg-config's search path (`pkg-config --variable
pc_path pkg-config` in the image), with the packages that ship it, the `-dev` package a build that asks pkg-config for
that module needs. A third one (`CMAKE`) holds the configuration file of each CMake package that `find_package` finds
under `/usr` («Config Mode Search Procedure», https://cmake.org/cmake/help/latest/command/find_package.html), but one
that it reaches only through a linked folder: LLVM's and Clang's are in `/usr/lib/llvm-18/lib/cmake`, and the index does
not say where the link `/usr/lib/llvm-18/cmake` goes. The same run of the same command writes the three, from one
reading of the indexes. In these two, where more than one package has a file, the archive's own dependencies tell which
one Ubuntu builds with (`preferred`): Qt 5's `Qt5Config.cmake` is in `qtbase5-dev`, on which 189 packages depend, and in
`qtbase5-gles-dev`, on which none does.
"""
from __future__ import annotations

import argparse
import email
import gzip
import hashlib
import io
import posixpath
import shlex
import subprocess
import sys
import urllib.request
from collections.abc import Iterable, Iterator, Sequence
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data"
TABLE = DATA / "system-libraries.tsv"
WHEELS = Path(__file__).with_name("desktop_wheels.py")
PKGCONFIG = DATA / "system-pkgconfig.tsv"
CMAKE = DATA / "system-cmake.tsv"
POCKETS = ("", "-updates", "-security")
COMPONENTS = ("main", "restricted", "universe", "multiverse")  # Ubuntu's components, from the one Canonical supports
# Where GObject Introspection looks for a typelib: «a `girepository-1.0` directory under the library directory used
# when compiling gobject-introspection» (GIRepository's reference, «Discovery of type libraries»:
# https://docs.gtk.org/girepository/class.Repository.html). Its files are named `<Namespace>-<Version>.typelib`: the
# reference does not say so, the index shows it (`Gtk-3.0.typelib` in `gir1.2-gtk-3.0`).
TYPELIBS = "girepository-1.0"
CONFIGS = ("Config.cmake", "-config.cmake")  # how a CMake package's configuration file ends
NEEDED, PACKAGES = '"${TMPDIR:-/tmp}/daodan-libraries"', '"${TMPDIR:-/tmp}/daodan-packages"'
# What the image says of itself: its architecture, its release, pkg-config's search path and its loader's search path.
FACTS = ('dpkg --print-architecture; . /etc/os-release; echo "$VERSION_CODENAME";'
         ' pkg-config --variable pc_path pkg-config; ld.so --help')


def library(name: str) -> bool:
    """Whether a file's name is a shared library's: `libfoo.so`, or `libfoo.so.N` with parts that start with a number
    (`libaio.so.1t64`, `libstemmer.so.0d`)."""
    stem, so, version = name.partition(".so")
    return bool(stem and so) and (not version or version[0] == "." and all(
        part[:1].isdigit() for part in version[1:].split(".")))


def pc(name: str) -> bool:
    """Whether a file's name is a pkg-config module's: `dbus-1.pc`."""
    return name.endswith(".pc") and len(name) > 3


def config(name: str) -> str | None:
    """The CMake package a configuration file's name is of, in lower case: `Qt6Config.cmake`, `sdl2-config.cmake`; None
    for another file."""
    if not name.endswith(CONFIGS):
        return None
    return next(name.removesuffix(end) for end in CONFIGS if name.endswith(end)).lower() or None


def configures(folder: str, name: str, search: Iterable[str]) -> bool:
    """Whether CMake finds the configuration file `name` in `folder`: under a folder of `search` in `/usr` or under
    `/usr/share`, in `cmake/<package>*`, `<package>*` or `<package>*/cmake`, the package in either case."""
    if not (package := config(name)):
        return False
    under = next((folder.removeprefix(f"{base}/").split("/") for base in (*search, "usr/share")
                  if base.startswith("usr/") and folder.startswith(f"{base}/")), [])
    if under[:1] == ["cmake"]:
        under = under[1:]
    elif under[1:] in (["cmake"], ["CMake"]):
        under = under[:1]
    return len(under) == 1 and under[0].lower().startswith(package)


def named(dependencies: str) -> Iterable[str]:
    """The package each dependency of a control field asks for first (Debian Policy 7.1: `A (>= 1) | B, C`)."""
    for one in dependencies.split(","):
        if words := one.partition("|")[0].replace("(", " ").replace("[", " ").split():
            yield words[0].partition(":")[0]


def dependents(control: Iterable[str]) -> dict[str, set[str]]:
    """The source packages whose binaries name each package, and each package's own source under `=<package>`, from the
    lines of `Packages` indexes (Debian Policy 5.1: a field a line, a paragraph a package)."""
    found: dict[str, set[str]] = {}
    package = source = ""
    for line in control:
        field, _, value = line.partition(": ")
        if field == "Package":
            package = source = value.strip()
        elif field == "Source":
            source = value.split()[0]
        elif field in ("Depends", "Recommends"):  # after Source, in the order apt-ftparchive writes them
            for name in named(value):
                found.setdefault(name, set()).add(source)
        elif not line.strip() and package:
            found[f"={package}"], package = {source}, ""
    return found


def preferred(packages: list[str], depended: dict[str, set[str]]) -> list[str]:
    """The one of `packages` that other sources of the archive depend on, where they depend on none of the others; else
    all of them, a choice Daodan does not make."""
    own = set().union(*(depended.get(f"={package}", ()) for package in packages))
    used = [package for package in packages if depended.get(package, set()) - own]
    return used if len(used) == 1 else packages


def fields(line: str) -> tuple[str, str, str]:
    """A Contents line's folder, file name and location: FILE, white space, LOCATION, with no space in LOCATION."""
    path, _, located = line.rstrip("\n").rpartition(" ")
    return (*posixpath.split(path.rstrip()), located)


def table(contents: Iterable[str], folders: Iterable[str], kept=library, depended=None) -> list[str]:
    """The table's rows, from the lines of Contents indexes: each file in `folders` (a search path, without the leading
    slash) whose name `kept` accepts, with the packages of the first component that ships it, or the `preferred` one of
    them where `depended` tells it."""
    folders = set(folders)
    owners: dict[str, set[tuple[int, str]]] = {}
    for line in contents:
        folder, name, located = fields(line)
        above, last = posixpath.split(folder)
        if not (folder in folders and kept(name) or
                kept is library and last == TYPELIBS and above in folders and name.endswith(".typelib")):
            continue
        for qualified in located.split(","):  # [[AREA/]SECTION/]NAME; Ubuntu writes no area for main
            *area, package = qualified.split("/")
            component = area[0] if len(area) == 2 else "main"
            rank = COMPONENTS.index(component) if component in COMPONENTS else len(COMPONENTS)
            owners.setdefault(name, set()).add((rank, package))
    rows = []
    for name in sorted(owners):
        first = min(rank for rank, _ in owners[name])
        packages = sorted(package for rank, package in owners[name] if rank == first)
        rows.append(f"{name}\t{' '.join(preferred(packages, depended) if depended else packages)}")
    return rows


def search_path(said: str) -> list[str]:
    """The folders `ld.so --help` lists as the system search path, without the leading slash."""
    return [line.split()[0].lstrip("/") for line in said.splitlines() if line.strip().endswith("(system search path)")]


def digest(release: str, name: str) -> str:
    """The SHA-256 the `Release` file gives for `name`."""
    rows = [row.split() for row in (email.message_from_string(release)["SHA256"] or "").splitlines()]
    found = [row[0] for row in rows if len(row) == 3 and row[2] == name]
    if len(found) != 1:
        raise ValueError(f"the Release file gives no SHA-256 for {name}")
    return found[0]


def fetched(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=600) as response:
        return response.read()


def indexed(archive: str, suite: str, name: str) -> Iterable[str]:
    """The lines of `suite`'s index `name`, taken by the digest its `Release` file gives: the archive republishes both
    files several times a day, and by its digest the index is always the one that `Release` names."""
    sha256 = digest(fetched(f"{archive}/dists/{suite}/Release").decode(), name)
    data = fetched(posixpath.join(archive, "dists", suite, posixpath.dirname(name), "by-hash/SHA256", sha256))
    if hashlib.sha256(data).hexdigest() != sha256:
        raise ValueError(f"{suite}/{name} does not match its Release file")
    with gzip.open(io.BytesIO(data), "rt", encoding="utf-8", errors="replace") as lines:
        yield from lines


def contents(archive: str, suite: str, arch: str) -> Iterable[str]:
    """The lines of `suite`'s Contents index for `arch`."""
    return indexed(archive, suite, f"Contents-{arch}.gz")


def control(archive: str, suite: str, arch: str) -> Iterable[str]:
    """The lines of `suite`'s Packages indexes for `arch`, a component after the other."""
    for component in COMPONENTS:
        yield from indexed(archive, suite, f"{component}/binary-{arch}/Packages.gz")


def build(image: str, said: str | None = None) -> dict[Path, list[str]]:
    """The three tables' files for `image` (`TABLE`, `PKGCONFIG`, `CMAKE`): each a header that says its sources, then its
    rows. `said` is what `FACTS` writes in the image, read with Docker when not given."""
    if said is None:
        from daodan.core.tree_scope import program

        docker = program("docker")
        if not docker:
            raise FileNotFoundError("docker executable not found on an absolute PATH entry")
        said = subprocess.run([docker, "run", "--rm", image, "sh", "-c", FACTS],
                              capture_output=True, text=True, check=True, timeout=600).stdout
    arch, release, pc_path, loader = said.split("\n", 3)
    folders = search_path(loader)
    modules = [folder.lstrip("/") for folder in pc_path.strip().split(":") if folder]
    if not folders or not modules:
        raise ValueError(f"{image} lists no system search path for its loader or for pkg-config")
    archive = "https://archive.ubuntu.com/ubuntu" if arch in ("amd64", "i386") else "https://ports.ubuntu.com/ubuntu-ports"
    suites = [f"{release}{pocket}" for pocket in POCKETS]
    every = set(folders) | set(modules) | {posixpath.join(folder, TYPELIBS) for folder in folders}
    found, configs = [], []  # the lines of the search paths alone: the indexes are large
    for line in (line for suite in suites for line in contents(archive, suite, arch)):
        folder, name, _ = fields(line)
        if folder in every:
            found.append(line)
        elif configures(folder, name, folders):
            configs.append(line)
    depended = dependents(control(archive, release, arch))  # the release as it came out: its updates rename no package
    sources = f"# Sources: Contents-{arch}.gz of {', '.join(suites)} ({archive});"
    made = "# Built by daodan/core/preparation/libraries.py; .github/workflows/libraries.yml builds it again every week."
    built = "# Where the archive's other packages depend on one of them alone (Packages indexes), only that one."
    first = f"of the first component of {', '.join(COMPONENTS)} that has it (more than one is a choice Daodan does not"
    return {
        TABLE: [
            "# Each shared library a package puts in the loader's search path, a tab, the Ubuntu packages that ship it: those",
            f"# {first}",
            "# make). A library that reaches the path only through update-alternatives is in no index, so not here.",
            f"# The same for each typelib a package puts in the {TYPELIBS} folder of one of those folders.",
            sources,
            f"# the system search path of the loader of {image.split('@')[0]}: {' '.join('/' + folder for folder in folders)}.",
            made,
            *table(found, folders),
        ],
        PKGCONFIG: [
            "# Each pkg-config module (a .pc file) a package puts in pkg-config's search path, a tab, the Ubuntu packages that",
            f"# ship it: those {first}",
            "# make).",
            sources,
            f"# the search path of pkg-config in {image.split('@')[0]}: {' '.join('/' + folder for folder in modules)}.",
            built,
            made,
            *table(found, modules, pc, depended),
        ],
        CMAKE: [
            "# Each configuration file of a CMake package that find_package finds under /usr, a tab, the Ubuntu packages that",
            f"# ship it: those {first}",
            "# make).",
            sources,
            built,
            made,
            *table(configs, {fields(line)[0] for line in configs}, config, depended),
        ],
    }


def packages(names: Iterable[str], at: Path = TABLE) -> dict[str, list[str]]:
    """The packages the table at `at` gives for each file name of `names` (a library, a typelib): none for a name
    it does not hold. Read on the host, for a name the plan already knows."""
    found: dict[str, list[str]] = {name: [] for name in names}
    for name, owners in _rows(at):
        if name in found:
            found[name] = owners
    return found


def typelibs(namespace: str, at: Path = TABLE) -> list[str]:
    """The typelibs of `namespace` in the table at `at`, one for each version (`Gdk-3.0.typelib`, `Gdk-4.0.typelib`)."""
    return [name for name, _ in _rows(at) if name.endswith(".typelib") and name.rpartition("-")[0] == namespace]


def _rows(at: Path) -> Iterator[tuple[str, list[str]]]:
    with at.open(encoding="utf-8") as rows:
        for row in rows:
            name, _, owners = row.rstrip("\n").partition("\t")
            yield name, owners.split()


def _read(asked: Sequence[str]) -> list[str]:
    """Each command of `asked` adds the names that it prints, one a line, to those to look up."""
    return [f"{command} >> {NEEDED} || echo 'DAODAN-LIBRARIES the names a program asks for were not read' >&2"
            for command in asked]


def _look_up(*tables: str) -> str:
    """The packages of the names to look up, from the `tables`; a name in none or in more than one is a line of the log."""
    # A typelib's name counts in any case: GirCore writes `Cairo-1.0`, and the file is `cairo-1.0.typelib`.
    return ("awk -F '\\t' 'function key(n) { return n ~ /\\.typelib$/ ? tolower(n) : n }"
            " FILENAME == ARGV[1] { need[key($1)]; next } (key($1) in need) { delete need[key($1)];"
            " if (split($2, p, \" \") == 1) print $2;"
            " else print \"DAODAN-LIBRARIES \" $1 \" is in more than one package: \" $2 > \"/dev/stderr\" }"
            " END { for (n in need) print \"DAODAN-LIBRARIES \" n \" is in no package that puts it in the search path\""
            " > \"/dev/stderr\" }'"
            f" {NEEDED} {shlex.join(tables)} > {PACKAGES}")


def compiled(asked: Sequence[str], install: str, at: str, modules: str) -> list[str]:
    """Preparation lines that install what a program is compiled with: each command of `asked` prints the libraries and
    the pkg-config modules that the image lacks (`native_libraries.py`), and the tables at `at` and `modules` give their
    `-dev` packages. One that APT refuses beside the others keeps none of them out, and none takes away a package."""
    return [
        f": > {NEEDED}", *_read(asked), _look_up(at, modules),
        f"[ ! -s {PACKAGES} ] || {{ echo \"DAODAN-LIBRARIES install $(tr '\\n' ' ' < {PACKAGES})\";"
        f" {install} --no-remove $(cat {PACKAGES}) || for one in $(cat {PACKAGES}); do {install} --no-remove \"$one\""
        " || echo \"DAODAN-MISSING libraries@ubuntu $one, which the program is compiled with, did not install"
        " (prepare.log)\"; done ; } >&2",
    ] if asked else []


def lines(folders: Sequence[str], install: str, at: str, interpreters: Sequence[str] = (),
          asked: Sequence[str] = ()) -> list[str]:
    """Preparation lines that install the libraries the shared objects under `folders` need and the loader does not
    find: `ldd` names them, the table at `at` gives their packages, `install` (an `apt-get install` command) installs
    them. Each command of `asked` prints more names of the table, one a line. A library in no package or in more than one
    is a `DAODAN-LIBRARIES` line of the log."""
    where = " ".join(shlex.quote(folder) for folder in folders)
    helper = posixpath.join(posixpath.dirname(at), WHEELS.name)
    wheels = []
    if interpreters:
        wheels.append(f"timeout -k 5 30 /usr/bin/python3 -I {shlex.join([helper, at, *interpreters])} >> {PACKAGES}"
                      " || echo 'DAODAN-MISSING libraries@ubuntu Python library lookup failed (prepare.log)' >&2")
    verify_dpkg = (
        f' && for pkg in $(cat {PACKAGES}); do'
        ' state=$(/usr/bin/dpkg-query -W -f=\'${db:Status-Status}\' -- "$pkg" 2>/dev/null)'
        ' && [ "$state" = installed ] || { echo "Package not installed: $pkg" >&2; exit 1; }; done'
        if "apt-get" in install else ""
    )
    return [
        # ldd writes "<tab>NAME => not found" for a library the loader does not find (text with no grammar: its fields).
        # Drop root privileges when running in a root preparation phase so project ELF interpreters never execute as root.
        f"find {where} -type f \\( -name '*.so' -o -name '*.so.*' -o -perm -u=x \\)"
        " -exec sh -c 'if [ \"$(id -u)\" = 0 ] && command -v setpriv >/dev/null 2>&1;"
        " then exec setpriv --reuid=65532 --regid=65532 --clear-groups --no-new-privs"
        " sh -c \"for f do ldd \\\"\\$f\\\"; done\" sh \"$@\"; fi;"
        " for f do ldd \"$f\"; done' sh {} + 2>/dev/null"
        f" | awk '$2 == \"=>\" && $3 == \"not\" {{ print $1 }}' | sort -u > {NEEDED}",
        *_read(asked),
        _look_up(at),
        *wheels,
        f"[ ! -s {PACKAGES} ] || {{ echo \"DAODAN-LIBRARIES install $(tr '\\n' ' ' < {PACKAGES})\""
        f" && {install} $(cat {PACKAGES}){verify_dpkg} ; }} >&2"
        " || echo 'DAODAN-MISSING libraries@ubuntu the system libraries the environment needs did not install"
        " (prepare.log)' >&2",
    ]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--out", type=Path, default=DATA, help="the folder the three tables are written in")
    args = parser.parse_args(argv)
    from daodan.core.preparation import IMAGE  # here: the package imports this module

    for path, rows in build(IMAGE).items():
        (args.out / path.name).write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
