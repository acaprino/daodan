"""Source: GNU Make's own database, `make -pn`, in each folder holding a makefile GNU Make reads.

`commands` describes, for the execution of Daodan's container, in each folder with a `GNUmakefile`,
`makefile` or `Makefile`: `make -pnk`, a dry run of the default goal (no recipe runs, except those GNU Make
always runs: `$(MAKE)` and `+` lines) that prints the database of rules it read and the implicit rules it
chose. `read` takes the last database of the output (a recursive make prints its own first) and turns each
target that GNU Make would write into a `make-target` unit: an explicit, non-phony target with a recipe that
names it (`$@`, or the target as a word) and at least one prerequisite; neither a goal the GNU Coding Standards
name (`all`, `install`, `clean`, `check`, ..., and `test`) nor an object file (`.o`, `.obj`, `.lo`), a step of
the unit that links it. A unit's sources are the project's files among its
prerequisites, followed through the steps that are not units; the units among them are its edges. Its manifest
is the makefile its recipe comes from. A folder with a `Makefile.in` and a `configure` of the project's own, no
Autotools' (zlib's), runs that configure first, with its defaults (`CONFIGURE`): the dry run reads the Makefile it
writes, the units' manifest is the Makefile.in and their `configure` the script. A makefile of another dialect
(nmake, Watcom, Borland, MMS) or one that only a configure script turns into a makefile (`Makefile.in`,
`Makefile.am`) is never read. Autotools reports orphan `Makefile.am` files. Other unconfigured templates and
unsupported dialects have a `not_executed` gap here; a file of such a name that a dry run read (an included fragment,
a `$(MAKE) -f` file: the database's `MAKEFILE_LIST`) has none.

The same database records command nodes for goals whose declaration or recipe lies in the inventory. The command
uses the original invocation folder even when Make found its recipe in an included file. In a folder whose configure
wrote the Makefile, the nodes are the Makefile.in's (the listing's path): each goal at its declaration there, by its
name, since the written Makefile is not in the snapshot; a goal the template does not declare leaves the listing
partial.
"""
from __future__ import annotations

from functools import cache
import posixpath
import re
from pathlib import Path, PurePosixPath

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core import graph_algorithms, manifest_syntax
from daodan.core.premap import shell
from daodan.core.paths import inside
from daodan.formats import register

NAME, VERSION, RANK = "make", "4.3", "model"  # GNU Make of the container's image (Ubuntu 24.04)
CACHE_KEYS = ("make-command-files-v6",)
COMMAND_NODES = True
MAKEFILES = ("GNUmakefile", "makefile", "Makefile")  # what GNU Make reads in a folder, in that order
# Only file names distinguish these dialects, among the files no dry run read. The pattern never reads a makefile.
OTHERS = re.compile(r"(?i)^(makefile\..+|.+\.(mak|mms)|descrip\.mms)$")  # makefiles GNU Make does not read
# With the fragments `include` takes, and the sources of GNU Make's own implicit rules (`.SUFFIXES` in its database),
# which a unit lists when they are among its prerequisites.
PROJECT_FILES = {"make": (*MAKEFILES, "makefile.*", "*.mak", "*.mms", "*.mk", "configure"),
                 "autotools": ("configure.ac", "configure.in"), "c": register.sources("c"),
                 "cplusplus": register.sources("cpp"), "objectivec": "*.m", None: ("*.s", "*.y", "*.l", "*.f")}
OBJECTS = (".o", ".obj", ".lo")
STANDARD = frozenset({  # the goals the GNU Coding Standards name (7.2.6), and `test`: actions, never a unit
    "all", "install", "install-html", "install-dvi", "install-pdf", "install-ps", "install-strip", "uninstall",
    "clean", "distclean", "mostlyclean", "maintainer-clean", "TAGS", "info", "dvi", "html", "pdf", "ps", "dist",
    "check", "installcheck", "installdirs", "test"})
START, END = "# Make data base, printed on", "# Finished Make data base on"
# GNU Make emits recipe locations as log lines with no structured field.
RECIPE = re.compile(r"^#  recipe to execute \(from '(.+)', line (\d+)\):$")
# The project's own configure, by its own interpreter when Git marks it executable, else by sh (as
# `indexers/clang_run.py` runs it).
CONFIGURE = "if [ -x ./configure ]; then ./configure; else sh ./configure; fi"
DRY_RUN = ["make", "-pnk", "--no-print-directory"]


def _folder(rel: str) -> str:
    return PurePosixPath(rel).parent.as_posix() if "/" in rel else "."


def own_configure(has) -> bool:
    """Whether a folder whose files `has(name)` tells writes its Makefile with a configure of the project's own: a
    `Makefile.in` and a `configure`, and no Autotools build's (`autotools.CONFIGURES`), whose configure
    `indexers/clang_run.py` writes and runs apart. The pre-map and the dynamic step ask it of the same folder."""
    from daodan.core.premap import autotools
    return has("Makefile.in") and has("configure") and not any(has(name) for name in autotools.CONFIGURES)


def configured(context) -> set[str]:
    """The folders of the snapshot whose Makefile a configure of the project's own writes (`own_configure`), each file
    looked for on disk as the preparation looks, none read."""
    from daodan.core.premap import autotools
    folders = {_folder(rel) for rel in context.inventory.files if PurePosixPath(rel).name == "Makefile.in"}

    def present(folder: str, name: str) -> bool:
        path = Path(context.root) / folder / name
        # A linked configure.ac/configure.in still marks an Autotools folder (never read on the host).
        return path.is_file() and (name in autotools.CONFIGURES or not path.is_symlink())

    return {folder for folder in folders if own_configure(lambda name, folder=folder: present(folder, name))}


def commands(context: FactContext) -> list[NativeCommand] | None:
    own = configured(context)
    folders = sorted({_folder(rel) for rel in context.inventory.files if PurePosixPath(rel).name in MAKEFILES} | own,
                     key=lambda f: (f.count("/"), f))
    configure = (f"{{ {CONFIGURE} ; }} > /tmp/daodan-configure.log 2>&1"
                 ' || { rc=$?; tail -n 20 /tmp/daodan-configure.log >&2; exit "$rc"; }; exec ' + " ".join(DRY_RUN))
    return [{"tool": "make", "argv": ["sh", "-c", configure] if folder in own else list(DRY_RUN), "cwd": folder,
             "env": {"LC_ALL": "C"}, "phase": "execute"} for folder in folders] or None


def database(stdout: str) -> dict[str, dict]:
    """The `# Files` section of the last database in `stdout`, with each recipe's origin."""
    text = stdout[stdout.rfind(START):]
    text = text[:text.find(END)] if END in text else text
    _, marker, files = text.partition("\n# Files\n")
    if not marker:
        return {}
    out: dict[str, dict] = {}
    for block in files.split("\n\n"):
        lines = block.split("\n")
        if any(line.startswith("# Not a target:") for line in lines):
            continue
        head = next((line for line in lines if line and not line.startswith(("#", "\t"))), None)
        if head is None or ":" not in head:
            continue
        name, _, rest = head.partition(":")
        prerequisites, _, order_only = rest.lstrip(":").partition("|")
        source = next((m for m in map(RECIPE.match, lines) if m), None)
        entry = out.setdefault(name.strip(), {"prerequisites": [], "order_only": [], "phony": False, "recipe": [],
                                              "from": None, "line": None})
        entry["prerequisites"] += prerequisites.split()
        entry["order_only"] += order_only.split()
        entry["phony"] |= any(line.startswith("#  Phony target") for line in lines)
        entry["recipe"] += [line[1:] for line in lines if line.startswith("\t")]
        if source and entry["from"] is None:
            entry["from"], entry["line"] = source[1], int(source[2])
    return out


def makefiles(stdout: str, root: str) -> set[str]:
    """The files of the copy at `root` that a database of `stdout` names in `MAKEFILE_LIST`: every makefile GNU Make
    read, included ones too (a recipe's origin among them), each database against its own folder (`CURDIR`)."""
    found = set()
    for text in stdout.split(START)[1:]:
        values: dict[str, str] = {}
        for line in text.splitlines():  # the variables come first, as `<name> := <value>` for a simple one
            name, said, value = line.partition(" := ")
            if said and name in ("CURDIR", "MAKEFILE_LIST"):
                values.setdefault(name, value)
        for name in values.get("MAKEFILE_LIST", "").split():
            path = PurePosixPath(posixpath.normpath(posixpath.join(values.get("CURDIR", root), name)))
            if path.is_relative_to(root):
                found.add(path.relative_to(root).as_posix())
    return found


def _command_file(context, entry: str, rules: dict[str, dict], result: dict, files: set[str],
                  written_from: tuple[str, str] | None = None) -> dict:
    """Persist citable targets from the native database, using source recipes only as written. `written_from`
    names a makefile the run wrote and the template it was written from (`Makefile`, `Makefile.in`): a rule of the
    written one is cited at its name's declaration in the template, whose lines the snapshot holds."""
    from daodan.core.container import WORKDIR
    from daodan.core.premap import command_nodes

    @cache
    def declared(file: str) -> tuple[int, dict[str, dict], dict[int, int]]:
        try:
            text = context.inventory.text(file)
        except (OSError, ValueError):
            return 0, {}, {}
        try:
            nodes, _, _ = command_nodes._make(file, text, "")
            computed = command_nodes.computed_rules(text)
        except (ImportError, LookupError, RecursionError, ValueError):
            nodes, computed = [], {}
        return len(text.splitlines()), {node["name"]: node for node in nodes}, computed

    root = PurePosixPath(result.get("root") or WORKDIR)
    stdout = result["stdout"]
    last = stdout[stdout.rfind(START):]
    partial = result["returncode"] != 0 or END not in last or "\n# Files\n" not in last
    nodes = []
    for name, rule in sorted(rules.items()):
        if not name or name.startswith((".", "-")) or "%" in name or "=" in name:
            continue
        if not (rule["from"] or rule["phony"] or rule["prerequisites"] or rule["order_only"]):
            continue
        file, line = entry, rule["line"]
        if rule["from"]:
            source = PurePosixPath(posixpath.normpath(posixpath.join(str(root), _folder(entry), rule["from"])))
            file = source.relative_to(root).as_posix() if source.is_relative_to(root) else ""
        generated = written_from is not None and file == written_from[0]
        if generated:
            file, line = written_from[1], None  # the template's line, found by the name below
        size, definitions, computed = declared(file) if file in files else (0, {}, {})
        written = definitions.get(name)
        if line is None and written:
            line = written["line"]
        elif line is None and rule["line"] in computed:
            # a configure substitutes in place (zlib's sed, Autoconf's @VAR@): the template's rule whose recipe is at
            # the written Makefile's line, and whose target a variable computes, is the one Make read
            line = computed[rule["line"]]
        if line is None or not 1 <= line <= size:
            partial = True
            continue
        if rule["from"] and written and not generated:
            # GNU Make picks one recipe. The static reader can include other conditional definitions.
            runs = written["runs"]
            matching = [said for _, said in runs] == [command_nodes._flat(said) for said in rule["recipe"]]
            if matching and (written["line"] == line or runs and runs[0][0] == line):
                line = written["line"]
            else:
                written = None
        nodes.append(command_nodes.tool_node(entry, file, line, name, ["make", name], declared=written,
                                             needs=[*rule["prerequisites"], *rule["order_only"]]))
    names = {node["name"] for node in nodes}
    for node in nodes:
        node["needs"] = [name for name in node["needs"] if name in names]
    return {"path": entry, "nodes": nodes, "partial": partial}


def _writes(name: str, entry: dict) -> bool:
    """GNU Make prints unexpanded recipes. Keep its target variable and mask the other Make
    expressions before asking the shell grammar for words and redirections, excluding comments."""
    from daodan.core.premap import command_nodes

    if not entry["recipe"]:
        return False
    recipe = "target:\n" + "".join(f"\t{line}\n" for line in entry["recipe"])
    root, said, picked = manifest_syntax.tree("make", recipe)
    target = dict.fromkeys(("$@", "$(@)", "${@}"), "$@")
    if "/" not in name:
        target.update(dict.fromkeys(("$(@F)", "${@F}"), "$@"))
    script = "\n".join(command_nodes._recipe_text(line, said, picked, target)
                       for line in picked(root, ["recipe_line"]))
    root, said, picked = manifest_syntax.tree("bash", script)
    source = script.encode("utf-8")

    def ends(word) -> bool:
        """Whether the word ends with the target variable, alone or after an option: `$@`, `-o$@`, `--output=$@`,
        `"$@"`; not inside text (`"Building $@"`) or before a suffix (`$@.d`)."""
        if word.type == "simple_expansion":
            return said(word) == "$@"
        if word.type == "string":
            return len(word.named_children) == 1 and ends(word.named_children[0])
        # a Make expression with no literal value may be empty, as `$(EXEEXT)` is on Linux: `-o $@$(EXEEXT)`
        parts = [part for part in word.children if said(part) != "${MAKE_EXPRESSION}"]
        return word.type == "concatenation" and bool(parts) and ends(parts[-1])
    for node in picked(root, ["command", "file_redirect"]):
        for field in ("argument", "destination"):
            for arg in node.children_by_field_name(field):
                if shell._word(arg, source) == name or ends(arg):
                    return True
    return False


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    from daodan.core.container import WORKDIR
    files, own = set(context.inventory.files), configured(context)
    units, command_files, gaps, read_files = [], [], [], set()
    for command, result in zip(commands, results):
        folder, stdout = command["cwd"], result["stdout"] or ""
        ran = "./configure, then make -pn" if folder in own else "make -pn"
        if START not in stdout:
            gaps.append({"kind": "model_failed", "path": folder,
                         "detail": f"{ran}: {quoted(result['stderr'])[-300:]}"})
            continue
        if result["returncode"] != 0:
            gaps.append({"kind": "model_partial", "path": folder,
                         "detail": f"{ran}: {quoted(result['stderr'])[-300:]}"})
        read_files |= makefiles(stdout, result.get("root") or WORKDIR)
        rules = database(stdout)
        chosen = set()
        for name, entry in rules.items():
            if (entry["phony"] or name in STANDARD or name.startswith(".") or "%" in name
                    or name.endswith(OBJECTS) or not entry["prerequisites"]):
                continue
            try:
                if _writes(name, entry):
                    chosen.add(name)
            except ValueError as error:
                gaps.append({"kind": "model_partial", "path": folder,
                             "detail": f"Could not identify the output of Make target {name}: {error}",
                             "remedy": "Check the recipe and the Make and Bash grammars, then rerun the model."})

        def path(name: str) -> str:
            return posixpath.normpath(posixpath.join(folder, name)).removeprefix("./")

        # a configure replaces the entry file: its rules are cited in the Makefile.in it wrote it from
        written_from = (path("Makefile"), path("Makefile.in")) if folder in own else None
        entry = written_from[1] if written_from else next((path(name) for name in MAKEFILES if path(name) in files),
                                                          None)
        if entry is not None:
            listing = _command_file(context, entry, rules, result, files, written_from)
            command_files.append(listing)
            if listing["partial"] and result["returncode"] == 0:
                gaps.append({"kind": "command_origin_missing", "path": entry,
                             "detail": "make's database or source locations are incomplete"
                             + (" (a target the configure added to Makefile.in's rules)" if written_from else "")})

        def through(item: str) -> list[str]:
            return [] if item in chosen else rules.get(item, {}).get("prerequisites", [])

        for name in sorted(chosen):
            # Everything the target needs, through the steps that are not units; a unit is an edge and ends its path.
            needed = graph_algorithms.reachable(rules[name]["prerequisites"], through)
            edges = needed & chosen
            sources = {path(item) for item in needed - chosen if path(item) in files}
            manifest = path(rules[name]["from"] or "Makefile")
            if folder in own and manifest == path("Makefile"):  # the Makefile the configure wrote from it
                manifest = path("Makefile.in")
            units.append({"name": name, "kind": "make-target", "root": folder, "manifest": manifest,
                          "source_roots": sorted({_folder(s) for s in sources}), "depends_on": sorted(edges),
                          "config": {"sources": sorted(sources),
                                     **({"configure": path("configure")} if folder in own else {})}})
    from daodan.core.premap import autotools
    built = autotools.configures(context)  # an Autotools build reads its folders' Makefile.am
    for rel in sorted(context.inventory.files):
        if PurePosixPath(rel).name == "Makefile.am":  # autotools.run also reports orphan templates
            continue
        if PurePosixPath(rel).name == "Makefile.in" and any(
                inside(_folder(rel), folder) for folder in built):
            continue
        if PurePosixPath(rel).name == "Makefile.in" and _folder(rel) in own:
            continue
        if OTHERS.match(PurePosixPath(rel).name) and rel not in read_files:
            gaps.append({"kind": "not_executed", "path": rel,
                         "detail": "a makefile GNU Make does not read (another make's dialect, or a template a "
                                   "configure script fills): its targets are unknown"})
    return {"facts": {key: value for key, value in (("units", units), ("command_files", command_files)) if value},
            "gaps": gaps}
