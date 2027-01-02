"""scip-python for Python: how it runs, and what its index leaves to the reader.

`index` runs scip-python (npm, without install scripts, on Daodan's Node) exclusively inside Daodan's container
(`NEEDS_CONTAINER = True`, `container.lease`, `container.run_in_container`, `IMAGE`), never on the host: without a
container engine Python is `unavailable`, and nothing is downloaded.

For each Python project it is given (`units`; the whole checkout when none is), preparation runs behind Daodan's
egress proxy (after `egress.preflight` on any declared hosts): unpacks Daodan's pinned Node and uv
(`preparation.setup`), installs scip-python (`PACKAGE`) and `pyright` without install scripts, and builds an
inert wheel-only virtualenv inside the container (`python_prep.py`: `--only-binary :all:`, `.pth` import lines and
`sitecustomize` removed) from the manifests its unit states (`manifests`), on the Python the unit's folder states
first (`python`) when available. When a caller hands an explicit prebuilt `environment`, its site-packages are
carried into the container directly without running uv.

The container has the memory `preparation.resources` gives, and Node's heap four fifths of it (`node.heap_mb`,
through `NODE_OPTIONS`), as for the TypeScript and stylesheet indexers; no CPU count is passed. Past its heap Node
aborts (exit 134, in the run's cause); past the container's limit the kernel kills it (`memory_limit_reached`).

scip-python prints where it is between two files. Silent for `STILL` seconds, it is inside one file's types and is
stopped: the Pyright it carries can have no end for the generic classes of a package. After that, or after an error of
its own (scipy 1.18.1 with numpy 2.6.0), it runs once more in the same container without the type stubs (`.pyi`) of the
installed packages, and its index is partial (`library_types_unread`).

The container gets a `pyrightconfig.json` with the source roots the unit states (`source_roots`), else `src` where
it holds a package, unless the project declares a Pyright configuration. A file outside every project has no
document (`missing` says so). What a run lacks is a gap of the contract (`gaps`): an unreadable manifest, a package
without a wheel, a requested Python the container could not provide. The project's version is `_` in every run so
node ids stay the same across snapshots.

`hops` reads, from `code_graph.Index`, what scip-python leaves implicit; each hop carries its own tag:
- `import-binding`: an imported name (`from m import a`, `a as b`) is a `local` the index defines nowhere, with
  no tie to `m`; it leads to the module occurrence of the same one-line statement;
- `builtin`: a builtin function (`isinstance`, `len`) is such a `local` too, while a builtin class has its
  `builtins/` symbol; an unbound bare name the interpreter's `builtins` holds, neither an attribute nor a
  keyword argument's name, leads to that module's symbol, in the package the index gives `builtins`;
- `classmethod-cls`: the first parameter of a method decorated `classmethod` (the decorator lies in the
  method's enclosing range) leads to the method's class;
- `type-of-self`: a local assigned `type(<first parameter of a method>)` leads to the method's class.
- `initializer`: a name assigned a bare or dotted name alone (`f = area`, `f = shapes.area`, `self.f = area`,
  `f: T = area`), never a call's result, leads to what the last name refers to.
- `rebinding`: a function whose first `def` is a stub decorated `overload` (from `typing` or
  `typing_extensions`, by name, alias or attribute) is bound at run time by its last `def` without
  that decorator; the index defines the symbol at the first `def` only. A symbol with stubs alone keeps
  them.
- `source-root`: a module imported through a source root the run tells Pyright (`semver`, under `src`) is named
  by its import where it is imported and by its path (`src.semver`) where it is defined: it leads to that one.
- `deferred-annotation`: a bare name in an annotation that the module defines once at its top level, below it
  (`items: list[Item]` above `class Item`), is a `local` the index defines nowhere: Python 3.14 evaluates an
  annotation when it is read (PEP 649), and scip-python's Pyright predates 3.14. It leads to that definition.

`classify` reads what scip-python labels wrongly (0.6.8): a symbol of the project's package whose module is a
file of a distribution the run's environment lists (a name the package's `__init__` re-exports: `sa.UUID`,
`typer.Typer`, `pytest.fail`) is that distribution's; the namespace alone of a module, which it gives the
attributes the interpreter sets on every module (`__name__`, `__file__`, `__doc__`), is the interpreter's
(`python-stdlib`). After the index, the checker's pass (`python_unbound.py`: Pyright `PYRIGHT`'s language server
over the same environment, the files parsed by its interpreter) says of each member the project reads what the
checker gives it, beside the index (`<index>.unbound.jsonl`): a member where the index has no occurrence
(`unanswered`) or gives a local it defines nowhere (`classify`) carries that cause (`UNBOUND_CAUSES`). A type after
the first of a Python 3.14 `except A, B:`, which scip-python's parser does not read, carries that (`NEWER_SYNTAX`).
"""
from __future__ import annotations

import collections
import csv
import email.parser
import json
import os
import re
import shlex
import shutil
from pathlib import Path

from daodan.core.analysis_services import IndexResult

from daodan.core import code_graph
from daodan.core import engine_tools, preparation
from daodan.core.paths import inside
from daodan.formats import register

# scip-python's release 0.6.8 and one repair it lacks (sourcegraph/scip-python#260): the commit of the owner's fork, and
# the package its workflow built from it. npm gives what the package depends on. `docs/upstream-gaps.md` says when it goes.
COMMIT = "0b3effba027c5a5c52cad84c316ee79cfc0deb3f"
PACKAGE = ("https://github.com/acaprino/scip-python/releases/download/daodan-0.6.8-1/sourcegraph-scip-python-0.6.8.tgz",
           "337025ce7167b217714f20ca4829a1b7a43aa88eb26e66daa76e0f100643fed7", "scip-python.tgz")
VERSION = f"0.6.8+daodan.{COMMIT[:12]}"  # the version the index states
# A second Pyright beside the one inside scip-python, kept on purpose: it alone gives the cause of a hole (its
# language server's hover: `Any`, `Unknown`, `bound`, `UNBOUND_CAUSES`); scip-python embeds its Pyright and exposes
# no hover or type of a member, only the index.
PYRIGHT = "1.1.414"  # pyright on npm: the checker's pass (`python_unbound.py`)
UNBOUND = Path(__file__).with_name("python_unbound.py")
PREP = Path(__file__).with_name("python_prep.py")
# Why the index names nothing at a member, by what the checker says of it (`python_unbound.py`).
UNBOUND_CAUSES = {"Any": "a member the checker types Any (a dynamic attribute, `__getattr__`): only execution knows it",
                  "Unknown": "a member of a value the checker types Unknown: only execution knows it",
                  "bound": "the checker binds the {} and scip-python names nothing there"}
# `except A, B:` without parentheses (PEP 758, Python 3.14), which the snapshot reads with the Python the project
# states: scip-python's parser predates 3.14 and gives the types after the first no occurrence (fastapi's deps.py).
EXCEPT_TYPES = re.compile(r"\s*except\*?\s+[^\s(][^:#]*,")
NEWER_SYNTAX = (f"an `except A, B:` of Python 3.14 (PEP 758): scip-python {VERSION}'s parser predates it and gives "
                "the types after the first no occurrence")
# The analyzer this adapter is: the pass's entry, the languages it indexes, the unit kinds of the pre-map it takes
# its structure from, and whether its build runs only in a container (`indexers.analyzers`).
NAME, LANGUAGES, UNIT_KINDS, NEEDS_CONTAINER = "scip-python", ("python",), frozenset({"python-project"}), True
MODELS = ("uv", "uv-pip", "poetry")
CONFIG_FILES = ("pyrightconfig.json",)
# `_manifests` looks for the ones `engine_tools.python_manifests` keeps.
PROJECT_FILES = {**engine_tools.PROJECT_FILES,
                 "python": (*register.sources(*LANGUAGES), "pyproject.toml", *CONFIG_FILES)}
MIN_FREE = 1920 * 2**20  # 1,852 MB peak on a private case, 350 MB on python-semver (https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/inference-audit, 14 November 2026)
IMAGE = preparation.IMAGE
CONTAINER_MEMORY = 2 * 2**30
T, IN, STATE, OUT = preparation.T, preparation.IN, preparation.STATE, "/daodan/out"
PYTHON_REGISTRIES = ("pypi.org", "files.pythonhosted.org")
INSTALL = (
    f"{{ npm install -g --prefix {T}/npm --ignore-scripts --no-audit --no-fund --loglevel=error"
    f" {IN}/{PACKAGE[2]} pyright@{PYRIGHT} ; }} >&2\n"
    f"[ -e {T}/npm/bin/scip-python ] || {{ echo 'DAODAN-MISSING scip-python@{VERSION}' >&2; exit 70; }}"
)
# Seconds a project's run may take: its preparation, uv's work inside it (less, so that the environment is always
# described, `python_prep.py`), its execution, and the checker's pass inside that, which comes after the index.
PREPARE, INSTALLING, EXECUTE, CHECK = 1800, 240, 3000, 900
# Seconds scip-python may print nothing. It prints where it is whenever ten seconds went by, but only between two files
# (`Program.analyze`, its `openFilesTimeInMs`): a silence is one file's types. No option of it or of Pyright ends that.
# The longest silence of a run that ends was 35 s, on packages of 1,500 files (`benchmarks/scip-indexing`).
STILL = 180
# The container's execute script: $1 the project's name, $2 its version, $3 its folder.
# Uses the wheel-only venv built during preparation, else an explicitly carried `/daodan/env` on python3.
# What the preparation found is brought out first. The index gets its name in {OUT} only once scip-python ended with 0:
# a run cut after that, in the checker's pass, still gives it, and one cut before gives no half index.
# `index` is one run of scip-python, with 124 (GNU timeout's code) where it printed nothing for {STILL} s. After that, or
# an error of its own (not memory: a code from 128 is a signal), it runs once more with the packages' type stubs away:
# Pyright reads a package's own source instead (`useLibraryCodeForTypes`, which scip-python sets), so the types it could
# not evaluate are gone and every package is still there by name.
BOX = rf'''set -u
mkdir -p {OUT} {OUT}.part || exit 70
[ -e {T}/npm/bin/scip-python ] || {{ echo 'the preparation ended before scip-python was there' >&2; exit 70; }}
ENV_JSON={IN}/environment.json
if [ -f {STATE}/environment.json ]; then
  ENV_JSON={STATE}/environment.json
  cp {STATE}/environment.json {OUT}/environment.json || exit 70
fi
if [ -f {STATE}/env-meta.json ]; then
  cp {STATE}/env-meta.json {OUT}/env-meta.json || exit 70
fi
if [ ! -f "$ENV_JSON" ]; then
  ENV_JSON={OUT}.part/environment.json
  echo '[]' > "$ENV_JSON"
fi
if [ -x {STATE}/venv/bin/python ]; then
  PY={STATE}/venv/bin/python
  export VIRTUAL_ENV={STATE}/venv
  export PATH="{STATE}/venv/bin:$PATH"
else
  PY=$(command -v python3)
  if [ -d {STATE}/env ]; then
    site=$("$PY" -c 'import sysconfig; print(sysconfig.get_paths()["purelib"])') || exit 70
    echo "import site; site.addsitedir('{STATE}/env')" > "$site/daodan-env.pth" || exit 70
  fi
fi
echo "DAODAN_PYTHON $("$PY" -I -S -c 'import platform; print(platform.python_version())')"
cd "/work/$3" || exit 70
if [ -f {IN}/pyrightconfig.json ] && [ ! -e pyrightconfig.json ]; then
  cp {IN}/pyrightconfig.json . || exit 70
fi
index() {{
  exec 3< <(exec {T}/node/bin/node "$(readlink -f {T}/npm/bin/scip-python)" index . --project-name "$1" \
    --project-version "$2" --output {OUT}.part/index.scip --environment "$ENV_JSON" 2>&1)
  local pid=$! line read=0
  while [ $read -eq 0 ]; do
    IFS= read -r -t {STILL} line <&3; read=$?
    [ $read -ne 0 ] && [ -z "$line" ] || printf '%s\n' "$line"
  done
  [ $read -le 128 ] || kill -9 $pid
  wait $pid
  code=$?
  [ $read -le 128 ] || code=124
}}
index "$1" "$2"
if [ $code -ne 0 ] && [ $code -lt 128 ]; then
  stubs={OUT}.part/stubs
  find {STATE}/venv {STATE}/env -name '*.pyi' -type f > "$stubs" 2>/dev/null
  if [ -s "$stubs" ] && tar -cPf "$stubs.tar" --remove-files -T "$stubs"; then
    echo "DAODAN_STUBS_AWAY $(wc -l < "$stubs") $code"
    index "$1" "$2"
    tar -xPf "$stubs.tar"
  fi
  [ $code -ne 124 ] || echo 'scip-python printed nothing for {STILL} s: it does not end the types of one file'
fi
echo "DAODAN_PEAK $(cat /sys/fs/cgroup/memory.peak 2>/dev/null || echo -)"
[ $code -eq 0 ] && {{ mv {OUT}.part/index.scip {OUT}/index.scip || code=70; }}
if [ $code -eq 0 ] && [ -f {T}/npm/lib/node_modules/pyright/langserver.index.js ]; then
  timeout -k 30 {CHECK} "$PY" -I -S {IN}/python_unbound.py {T}/node/bin/node \
    {T}/npm/lib/node_modules/pyright/langserver.index.js . "$PY" \
    > {OUT}/unbound.jsonl || echo "DAODAN_UNBOUND $?"
fi
exit $code
'''
ASSIGNED_TYPE = re.compile(r"^\s*(\w+)\s*=\s*type\(\s*(\w+)\s*\)\s*(#.*)?$")
FROM_IMPORT = re.compile(r"^\s*from\s+\S+\s+import\s+[^()]+$")
METHOD = re.compile(r"#[^#/().]+\(\)\.$")
HOLDER = re.compile(rb"^\s*(?:(?:self|cls)\s*\.\s*)?$")  # what may precede an assigned name
DEF = re.compile(rb"^\s*(?:async\s+)?def\s+$")  # what precedes the name of a `def` statement
OVERLOAD = (" typing/overload().", " typing_extensions/overload().")
TYPING = (" typing/__init__:", " typing_extensions/__init__:")
INITIALIZER = re.compile(rb"\s*(?::[^=]*)?=\s*([A-Za-z_]\w*(?:\s*\.\s*[A-Za-z_]\w*)*)\s*(?:#.*)?$")


def _text(index, rel: str, occurrence) -> tuple[str, str]:
    """(the line an occurrence starts on, the source text of its range on that line)."""
    line = index.line(rel, occurrence.line) or ""
    begin = index.to_bytes(rel, occurrence.line, occurrence.start)
    stop = index.to_bytes(rel, occurrence.line, occurrence.end) if occurrence.end_line == occurrence.line else None
    data = line.encode("utf-8")
    return line, data[begin:stop].decode("utf-8", errors="replace") if begin is not None else ""


def static(index) -> set:
    """`(rel, line, byte column)` of member references Python binds without dispatch: `C.m` on a class symbol
    the index names right before the dot, and `super().m`. An override in a subclass never runs there."""
    out = set()
    for rel, occurrences in index.documents.items():
        ends = {(o.line, o.end): o.key for o in occurrences if not o.definition and o.end_line == o.line}
        for o in occurrences:
            if o.definition or o.start < 2:
                continue
            line = index.line(rel, o.line) or ""
            begin = index.to_bytes(rel, o.line, o.start)
            head = line.encode("utf-8")[:begin].decode("utf-8", errors="ignore") if begin is not None else ""
            if not head.endswith("."):
                continue
            receiver = ends.get((o.line, o.start - 1), "")
            before = head[:-1].rstrip()
            is_super = before.endswith("super()") and (len(before) == 7 or not (before[-8].isalnum() or before[-8] in "_."))
            if is_super or (receiver.endswith("#") and "#local " not in receiver):
                out.add((rel, o.line, begin))
    return out


def _initialized(index, rel: str, ordered: list, by_line: dict) -> list:
    """(the key the last name refers to, the definition) for each `name = a.b` statement: a defined name alone
    on the left (after `self.` or `cls.` at most, with an annotation or not), a bare or dotted name alone on
    the right."""
    out = []
    for o in ordered:
        if not o.definition or o.end_line != o.line:
            continue
        data = (index.line(rel, o.line) or "").encode("utf-8")
        begin, stop = index.to_bytes(rel, o.line, o.start), index.to_bytes(rel, o.line, o.end)
        if begin is None or stop is None or not HOLDER.match(data[:begin]):
            continue
        found = INITIALIZER.match(data, stop)
        if not found:
            continue
        last = [item for item in by_line[o.line] if not item.definition and item.key != o.key
                and index.to_bytes(rel, item.line, item.end) == found.end(1)]
        out += [(item.key, o) for item in last]
    return out


def _overload(index, rel: str, by_line: dict, line: int) -> bool:
    """Whether the decorator lines right above `line` hold `typing`'s `overload`."""
    number = line - 1
    while number >= 1 and (index.line(rel, number) or "").lstrip().startswith("@"):
        items = sorted(by_line.get(number, ()), key=lambda o: o.start)
        for position, item in enumerate(items):
            if item.key.endswith(OVERLOAD) or (item.key.endswith(TYPING) and position + 1 < len(items)
                                               and _text(index, rel, items[position + 1])[1] == "overload"):
                return True
        number -= 1
    return False


def _implementations(index, rel: str, ordered: list, by_line: dict) -> list:
    """(the definition, the implementation's name) for each function of the document whose first `def` is an
    `overload` stub and a later `def` of the same symbol is not."""
    statements = collections.defaultdict(list)
    for o in ordered:
        begin = index.to_bytes(rel, o.line, o.start) if o.key.endswith(").") else None
        if begin is not None and DEF.match((index.line(rel, o.line) or "").encode("utf-8")[:begin]):
            statements[o.key].append(o)
    out = []
    for found in statements.values():
        plain = [o for o in found[1:] if not o.definition and not _overload(index, rel, by_line, o.line)]
        if found[0].definition and plain and _overload(index, rel, by_line, found[0].line):
            out.append((found[0], plain[-1]))
    return out


def _sidecars(path: Path) -> dict[str, Path]:
    number = path.stem.rsplit("-", 1)[-1]
    return {"environment": path.with_name(f"scip-python-environment-{number}.json"),
            "config": path.with_name(f"pyrightconfig-{number}.json"), "unbound": path.with_suffix(".unbound.jsonl")}


def _beside(path: Path, what: str):
    """What a run left beside its index `scip-python-<n>.scip`: the environment scip-python was told
    (`environment`), the Pyright configuration it read (`config`), the checker's lines (`unbound`); None without."""
    side = _sidecars(path)[what]
    try:
        text = side.read_text(encoding="utf-8")
    except OSError:
        return None
    if what != "unbound":
        return json.loads(text)
    rows = []
    for line in text.splitlines():
        try:
            rows.append(json.loads(line))
        except ValueError:  # a line the pass cut short says nothing
            continue
    return rows


def _module(key: str) -> tuple[str, str, str] | None:
    """`(what precedes the module, the module, the descriptors after it)` of a global key."""
    parts = code_graph.split_symbol(key)
    if not parts:
        return None
    descriptors = parts[4]
    if descriptors.startswith("`"):
        module, _, rest = descriptors[1:].partition("`/")
    else:
        module, _, rest = descriptors.partition("/")
    return key[:len(key) - len(descriptors)], module, rest


def _own(index) -> set:
    """The packages of the project: those of the symbols the index defines."""
    return {tuple(parts[1:4]) for parts in map(code_graph.split_symbol, index.defs) if parts}


def _checked(index) -> dict:
    """`(rel, line, column)` -> the cause the checker's pass gives a member (`UNBOUND_CAUSES`)."""
    causes = {}
    for path, prefix in index.sources:
        for row in _beside(path, "unbound") or ():
            try:
                rel, line, column, kind, said = row
                causes[(f"{prefix}/{rel}" if prefix else rel, line, column)] = UNBOUND_CAUSES[kind].format(said)
            except (ValueError, KeyError, TypeError):
                continue
    return causes


def unanswered(index):
    """Why the index has no occurrence at a site: what the checker's pass said there, else, on a clause of Python
    3.14 scip-python's parser does not read (`EXCEPT_TYPES`), that."""
    causes = _checked(index)

    def cause(site):
        rel, line, _column = site
        return causes.get(site) or (NEWER_SYNTAX if EXCEPT_TYPES.match(index.line(rel, line) or "") else None)
    return cause


def classify(index):
    """What scip-python labels wrongly, by key (see the module's docstring), and the cause the checker gives a
    local it defines nowhere; None for the rest."""
    own, causes, modules, stdlib = _own(index), _checked(index), {}, None
    for path, _prefix in index.sources:
        for package in _beside(path, "environment") or ():
            for file in package.get("files") or ():
                stem, _, suffix = str(file).rpartition(".")
                if suffix in ("py", "pyi") and stem:
                    modules.setdefault(stem.replace("/", ".").removesuffix(".__init__"), package)
    for occurrences in index.documents.values():
        for o in occurrences:
            parts = None if "#local " in o.key else code_graph.split_symbol(o.key)
            if parts and parts[2] == "python-stdlib":
                stdlib = parts[3]
                break
        if stdlib:
            break

    def stated(key: str):
        if key in index.defs:
            return None
        if "#local " in key:
            rel = key.split("#local ", 1)[0]
            return next((causes[(rel, o.line, o.start)] for o in index.documents.get(rel, ())
                         if o.key == key and (rel, o.line, o.start) in causes), None)
        parts, split = code_graph.split_symbol(key), _module(key)
        if not parts or not split or tuple(parts[1:4]) not in own:
            return None
        if not split[2]:  # a module's namespace alone: an attribute the interpreter sets on it
            return {"manager": parts[1], "package": "python-stdlib", "version": stdlib}
        found = modules.get(split[1])
        return {"manager": parts[1], "package": found["name"], "version": found["version"]} if found else None
    return stated


def _rooted(index) -> dict:
    """`{key: defined key}` for a project module named by its import (`semver`) where it is defined under a source
    root the run told Pyright (`src.semver`)."""
    roots = [str(environment.get("root")).replace("/", ".") for path, _prefix in index.sources
             for environment in (_beside(path, "config") or {}).get("executionEnvironments", ())
             if environment.get("root") not in (None, ".")]
    own, out = _own(index), {}
    for occurrences in index.documents.values() if roots else ():
        for o in occurrences:
            if o.definition or o.key in index.defs or "#local " in o.key or o.key in out:
                continue
            parts, split = code_graph.split_symbol(o.key), _module(o.key)
            if not parts or not split or tuple(parts[1:4]) not in own:
                continue
            head, module, rest = split
            for root in roots:
                name = f"{root}.{module}"
                candidate = f"{head}`{name}`/{rest}"
                if candidate in index.defs:
                    out[o.key] = candidate
                    break
    return out


def _annotation(index, rel: str, occurrence) -> bool:
    """Whether an occurrence lies in an annotation: tree-sitter's `type`, a variable's, a parameter's, a return's."""
    node = index.node(rel, occurrence, "python")
    while node is not None and node.type != "type":
        node = node.parent
    return node is not None


def hops(index) -> dict:
    """Hops `{key: [(target key, tag)]}` for what scip-python leaves implicit; see the module's docstring."""
    import bisect
    import builtins
    out = collections.defaultdict(list)
    for key, defined in _rooted(index).items():
        out[key].append((defined, "source-root"))
    stdlib = next((key.split(" builtins/")[0] for occurrences in index.documents.values() for o in occurrences
                   for key in (o.key,) if " builtins/" in key), None)
    for rel, occurrences in index.documents.items():
        ordered = sorted(occurrences, key=lambda o: (o.line, o.start))
        decorators = [(d.line, d.start) for d in ordered
                      if d.key.endswith(" builtins/classmethod#") and not d.definition]
        methods = {}  # method key -> [its class, decorated classmethod, first parameter]
        for o in ordered:
            if o.definition and o.enclosing and METHOD.search(o.key):
                start, head = (o.line, o.start), (o.enclosing[0], o.enclosing[1])
                at = bisect.bisect_left(decorators, head)
                decorated = at < len(decorators) and decorators[at] < start
                methods[o.key] = [o.key[:o.key.rindex("#") + 1], decorated, None]
        for o in ordered:
            owner = o.key.rsplit("(", 1)[0] if o.key.endswith(")") else None
            if o.definition and owner in methods and methods[owner][2] is None:
                methods[owner][2] = o.key
        first = {parameter: (cls, decorated) for cls, decorated, parameter in methods.values() if parameter}
        for parameter, (cls, decorated) in first.items():
            if decorated:
                out[parameter].append((cls, "classmethod-cls"))
        by_line = collections.defaultdict(list)
        for o in ordered:
            by_line[o.line].append(o)
        for o, implementation in _implementations(index, rel, ordered, by_line):
            out[o.key].append(((rel, implementation.line, index.to_bytes(rel, implementation.line,
                                                                         implementation.start)), "rebinding"))
        for target, o in _initialized(index, rel, ordered, by_line):
            out[o.key].append((target, "initializer"))
        top = collections.defaultdict(set)  # a name -> the keys the module defines it with at its top level
        for o in ordered:
            split = _module(o.key) if o.definition and "#local " not in o.key else None
            named = code_graph.descriptors(split[2]) if split and split[2] else []
            if len(named) == 1 and named[0][1] in ("type", "method", "term"):
                top[named[0][0]].add(o.key)
        seen = set()
        for position, o in enumerate(ordered):
            if "#local " not in o.key:
                continue
            line, name = _text(index, rel, o)
            if o.definition:
                found, following = ASSIGNED_TYPE.match(line), ordered[position + 1:position + 3]
                if found and found.group(1) == name and len(following) == 2 \
                        and following[0].key.endswith(" builtins/type#") and following[1].key in first:
                    out[o.key].append((first[following[1].key][0], "type-of-self"))
                continue
            if o.key in index.defs or o.key in seen:
                continue
            seen.add(o.key)  # the first occurrence of an undefined local decides
            if FROM_IMPORT.match(line):
                module = [m.key for m in ordered[:position] if m.line == o.line and m.key.endswith("/__init__:")
                          and not m.definition]
                if module:
                    out[o.key].append((module[-1], "import-binding"))
                continue
            if len(top.get(name, ())) == 1 and _annotation(index, rel, o):
                out[o.key].append((next(iter(top[name])), "deferred-annotation"))
                continue
            begin = index.to_bytes(rel, o.line, o.start) or 0
            before = line.encode("utf-8")[:begin].decode("utf-8", errors="ignore").rstrip()[-1:]
            after = line.encode("utf-8")[begin + len(name.encode("utf-8")):].decode("utf-8", errors="ignore").lstrip()[:2]
            keyword = after[:1] == "=" and after != "=="  # `f(help=...)` names a parameter, not a value
            if stdlib and name.isidentifier() and not name.startswith("_") and before != "." and not keyword \
                    and hasattr(builtins, name):
                suffix = "#" if isinstance(getattr(builtins, name), type) else "()."
                out[o.key].append((f"{stdlib} builtins/{name}{suffix}", "builtin"))
    return {key: list(dict.fromkeys(items)) for key, items in out.items()}


def _manifests(project: Path) -> list[str]:
    """The project's files that may declare packages, for `python_environment` to choose from: for a run whose
    unit states none (no pre-map)."""
    from daodan.core.premap.requirements import is_requirements
    names = []
    for current, directories, found in os.walk(project):
        directories[:] = [name for name in directories if not name.startswith(".")
                          and name not in ("node_modules", "__pycache__")]
        here = Path(current).relative_to(project)
        names += [(here / name).as_posix() for name in found if name in ("pyproject.toml", "uv.lock", "poetry.lock", "setup.cfg", "setup.py")
                  or (name.endswith(".txt") and is_requirements((here / name).as_posix()))]
    return sorted(names)


def _sites(environment: Path | None) -> list[Path]:
    """The site-packages of `environment`, in a POSIX or a Windows layout."""
    if environment is None:
        return []
    return [*Path(environment).glob("lib/python*/site-packages"), *Path(environment).glob("Lib/site-packages")]


def _packages(environment: Path | None) -> list[dict]:
    """What `pip show -f` tells scip-python, read from the environment's own records: each installed
    distribution's name, version and the files its RECORD lists, relative to `site-packages`."""
    out = []
    for site in _sites(environment):
        for info in sorted(site.glob("*.dist-info")):
            try:
                metadata = email.parser.HeaderParser().parsestr((info / "METADATA").read_text(encoding="utf-8"))
                record = (info / "RECORD").read_text(encoding="utf-8") if (info / "RECORD").is_file() else ""
            except (OSError, UnicodeError):
                continue
            if not metadata["Name"]:
                continue
            out.append({"name": metadata["Name"], "version": metadata["Version"],
                        "files": [row[0] for row in csv.reader(record.splitlines()) if row]})
    return out


def _identity(project: Path, given: str | None = None) -> tuple[str, str]:
    """The project's name, `given` else declared else its directory's, and its version, always `_` (see the
    module's docstring; scip-python stops on an undefined one, `normalizeNameOrVersion`)."""
    import tomllib
    if given:
        return given, "_"
    name = project.name
    if (project / "pyproject.toml").is_file():
        try:
            name = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8")).get("project", {}).get(
                "name", name)
        except (OSError, ValueError):
            pass
    return name, "_"


def _pyright_config(root: Path, target: Path, source_roots=(), unit_roots=()) -> dict | None:
    """The source roots of the project at `root` declared to Pyright in `target`, unless the project configures
    Pyright: the ones its unit states (`source_roots`, from its folder), else `src` where it holds a package.
    Each is a root that also sees the others, and the project's folder sees them all."""
    if (root / "pyrightconfig.json").exists():
        return None
    pyproject = root / "pyproject.toml"
    if pyproject.is_file():
        import tomllib
        try:
            data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {}
        if isinstance(data.get("tool"), dict) and "pyright" in data["tool"]:
            return None
    roots = sorted(set(source_roots) - {"."}) if source_roots else \
        ["src"] if any((root / "src").glob("*/__init__.py")) else []
    units = sorted(set(unit_roots) - {".", *roots})
    if not roots and not units:
        return None
    # A project folded into this run (`unit_roots`) is the root of its own imports and sees the declared source
    # roots; the code outside it does not see it: a module found there by name would be a guess.
    config = {"executionEnvironments": [
        *[{"root": one, **({"extraPaths": others} if others else {})}
          for one in roots for others in [[other for other in roots if other != one]]],
        *[{"root": one, **({"extraPaths": roots} if roots else {})} for one in units],
        {"root": ".", **({"extraPaths": roots} if roots else {})}]}
    target.write_text(json.dumps(config, indent=1), encoding="utf-8")
    return config


def _unit_manifests(project_dir: Path, unit: dict) -> tuple[dict, list[dict]]:
    """The manifests and pip requirements for `python_prep.py`, plus `manifest_unread` gaps."""
    prefix = unit["root"]
    here = project_dir / prefix
    if "manifests" in unit:
        root, names = project_dir, list(unit["manifests"])
    else:
        root, names = here, _manifests(here)
    parsed = unit.get("wheel_requirements", {})
    # A file included by -r can have any name, even one the standalone scan would not recognise.
    read = sorted(set(engine_tools.python_manifests(root, names)) | (parsed.keys() & names))
    gaps = [
        {
            "kind": "manifest_unread",
            "path": name,
            "detail": "the environment reads pyproject.toml, uv.lock, poetry.lock, setup.cfg, setup.py and the "
                      "requirements files the pre-map names: the packages this file declares are not installed",
        }
        for name in names if name not in read
    ]
    if "manifests" in unit or not prefix:
        rel_read = list(read)
    else:
        rel_read = [(Path(prefix) / name).as_posix() for name in read]
    failed: list[tuple[str, str]] = []
    payload = engine_tools.python_inputs(project_dir, rel_read, parsed, unreadable=failed)
    gaps.extend(
        {
            "kind": "manifest_unreadable",
            "path": rel,
            "detail": f"the environment could not read {rel}: {detail}",
        }
        for rel, detail in failed
    )
    return payload, gaps


def _facts(
    environment: Path | None,
    packages: dict[str, str],
    requirements: list[str],
    config: dict | None,
    project: tuple[str, str],
    python_version: str | None,
    stated: dict | None = None,
) -> dict:
    """What one run read: its project's name and version, environment and Python, requirements, packages, and Pyright config."""
    return {
        "project": list(project),
        "environment": str(environment) if environment else None,
        "python": python_version,
        **({"python_request": stated} if stated else {}),
        "requirements": requirements,
        "packages": packages,
        "pyrightconfig": config,
    }


def structure(record: dict) -> dict:
    """What `index` takes from the pre-map: one run per outermost Python project, with its manifests, source
    roots and the Python its folder states first as uv reads it (`python`, `dynamic.python.stated_python`, of the
    statements at or above its folder and in its manifests)."""
    from daodan.core import premap
    from daodan.core.dynamic import python as observer  # it imports this module: imported here, once this one is loaded
    stated = [item for item in record.get("toolchains", []) if item.get("tool") == "python" and item.get("version")
              and item.get("declared_in")]
    units = []
    for unit in premap.python_runs(record):
        folder = unit["root"] or "."
        python = observer.stated_python([item for item in stated if observer._above(folder, item["declared_in"])
                                         or item["declared_in"].split("#", 1)[0] in unit["manifests"]], folder)
        units.append({**unit, **({"python": python} if python else {})})
    return {"units": units}


def tasks(configs) -> list[str]:
    """The folders of the Python projects the runs read (`configs` of the contract), for `missing`."""
    return list(configs or ())


def missing(index, rels: list[str], roots: list[str] | None = None) -> dict:
    """Why a Python file has no document: it lies outside every project the runs read (`roots`)."""
    if not roots:
        return {}
    return {rel: "outside every Python project the pre-map states" for rel in rels
            if not any(inside(rel, root) for root in roots)}


def _outcome(runs: list[dict], units: list[dict]) -> dict:
    """The runs' contract, with the gaps of their environments (`gaps`) and the folders they read (`configs`)."""
    from daodan.core.indexers import runtime
    gaps = [gap for run in runs for gap in run.pop("gaps")]
    outcome = runtime.outcome("scip-python", VERSION, runs, gaps=gaps)
    # Preserve the classifier inputs with the index when the work directory is removed.
    outcome["sidecars"] = [str(file) for path, _ in outcome["indexes"]
                           for file in _sidecars(Path(path)).values() if file.is_file()]
    installed = {run["prefix"] or ".": run["packages"] for run in runs if run.get("packages")}
    if installed:
        outcome["indexer"]["installed_packages"] = installed
    targets = {lock: target for run in runs for lock, target in run.pop("uv_targets", {}).items()}
    if targets:
        outcome["indexer"]["uv_targets"] = targets
    return {**outcome, "configs": [unit["root"] for unit in units],
            **({"gaps": gaps} if gaps else {})}


def index(project_dir: Path, work_dir: Path, files: list[str] | None = None, environment: Path | None = None,
          *, engine=None, units: list[dict] | None = None, declared: dict | None = None) -> IndexResult:
    """The scip-python index of each Python project of `units` (`root`: its folder from the checkout's root, ''
    for the root; `name`, else the one its `pyproject.toml` declares, else its folder's; `manifests` and
    `source_roots` as the pre-map states them), the whole checkout when none is given. Runs exclusively inside
    Daodan's container (`container.lease`, `egress.preflight`), never on the host."""
    import contextlib
    from daodan.core import container
    from daodan.core import egress
    from daodan.core.indexers import runtime
    project_dir, work_dir = Path(project_dir).resolve(), Path(work_dir).resolve()
    work_dir.mkdir(parents=True, exist_ok=True)
    units = units or [{"root": ""}]
    try:
        runtime.memory("scip-python", MIN_FREE)
    except runtime.Unavailable as error:
        return runtime.refused("scip-python", VERSION, error)
    declared_hosts = tuple(dict.fromkeys((declared or {}).get("hosts") or ()))
    runtime.clear(work_dir, "scip-python")
    with egress.asking(NAME), contextlib.ExitStack() as stack:
        if declared_hosts:
            asked, said = egress.preflight(egress.name(project_dir), declared_hosts)
            if asked:
                return {
                    "state": "unavailable",
                    "indexer": code_graph.indexer("scip-python", VERSION, []),
                    "reason": said[0]["detail"],
                    "gaps": said,
                    "indexes": [],
                    "runs": [],
                    "configs": [unit["root"] for unit in units],
                }
        try:
            leased = stack.enter_context(container.lease(engine))
        except container.Gap as gap:
            leased = gap
        runs, refusals = [], []
        for number, unit in enumerate(units):
            if clock := container.STAGE_TIME.get():
                clock.unit(len(units) - number)
            try:
                runs.append(_boxed(leased, project_dir, unit, number, work_dir, environment, declared_hosts))
            except runtime.Unavailable as error:  # this project's alone: the others' indexes stand
                refusals.append((unit["root"], error))
    if refusals and not runs:
        return runtime.refused("scip-python", VERSION, refusals[0][1])
    # The refused come first: `runtime.outcome` takes the reason of no index from the last run.
    return _outcome([*({"prefix": root, "index": None, "returncode": None, "seconds": 0, "peak_mb": None,
                        "stdout_tail": "", "stderr_tail": error.reason, "cause": f"{error.reason}: {error.install}",
                        "gaps": []} for root, error in refusals), *runs], units)


def _boxed(
    leased,
    project_dir: Path,
    unit: dict,
    number: int,
    work_dir: Path,
    environment: Path | None,
    declared_hosts: tuple[str, ...],
) -> dict:
    """One project's run inside `leased` (`IMAGE`, `prepare` + `BOX`), with zero host execution."""
    from daodan.core import container
    from daodan.core import versions
    from daodan.core.indexers import runtime
    prefix = unit["root"]
    here = project_dir / prefix
    name, version = _identity(here, unit.get("name"))
    stated = unit.get("python")
    stated_version = str(stated["version"]) if stated and stated.get("version") else ""
    read_manifests, unread_gaps = ({}, []) if environment is not None else _unit_manifests(project_dir, unit)
    held: dict = {"packages": {}, "requirements": [], "config": None}

    needs = preparation.setup(["node", "uv"] if environment is None else ["node"])
    # The analyzer runs with the supplied environment or uv's project request when present.
    chains = preparation.toolchains([], required=("python",) if environment is None and not stated_version else ())
    prepared = PREPARE
    if clock := container.STAGE_TIME.get():
        clock.keep(EXECUTE)
        prepared = clock.allow(PREPARE)
    # What installing the tools took leaves uv's time. shortcut: a wait for the person's answer about a host counts
    # here, not in the phase's own limit, give the script the run's clock if a long answer is seen to cost packages.
    prepare_lines = ["set -u", f"until=$(( $(date +%s) + {max(int(prepared) - INSTALLING, 60)} ))",
                     f'mkdir -p {T}/bin "$HOME" {STATE}', *needs["lines"], INSTALL, *chains["lines"]]
    if environment is None:
        prepare_lines.append(
            f"python3 {IN}/python_prep.py /work {shlex.quote(prefix)} {IN}/manifests.json"
            f" {T}/bin/uv {STATE}/venv {STATE}/environment.json {STATE}/env-meta.json {shlex.quote(stated_version)}"
            " $(( until - $(date +%s) ))"
        )
    prepare_lines.append("exit 0")
    prepare_script = "\n".join(prepare_lines)

    registries = tuple(dict.fromkeys([
        *preparation.NODE_REGISTRIES,
        *(PYTHON_REGISTRIES if environment is None else ()),
        *(preparation.GITHUB if environment is None and stated_version else ()),
        *needs["hosts"], *chains["hosts"],
        *declared_hosts,
    ]))

    def inputs() -> dict[str, Path]:
        try:
            carried: dict[str, Path] = {
                f"{IN}/{asset}": preparation.fetched(url, digest, asset)
                for url, digest, asset in (PACKAGE, *needs["files"], *chains["files"])
            }
        except (OSError, ValueError) as error:
            raise container.Gap(str(error), "check the network and free disk space") from error
        carried[f"{IN}/python_unbound.py"] = UNBOUND
        configured = work_dir / f"pyrightconfig-{number}.json"
        held["config"] = _pyright_config(
            here, configured, unit.get("source_roots") or (), unit.get("unit_roots") or ()
        )
        if held["config"]:
            carried[f"{IN}/pyrightconfig.json"] = configured
        if environment is None:
            # The standalone script validates PEP 508 declarations with Daodan's own pure Python package.
            import packaging
            package = Path(packaging.__file__).parent
            for source in package.rglob("*.py"):
                carried[f"{IN}/packaging/{source.relative_to(package).as_posix()}"] = source
            manifests_file = work_dir / f"manifests-{number}.json"
            manifests_file.write_text(json.dumps(read_manifests), encoding="utf-8")
            carried[f"{IN}/python_prep.py"] = PREP
            carried[f"{IN}/manifests.json"] = manifests_file
        else:
            env_path = Path(environment)
            pkg_list = _packages(env_path)
            held["packages"] = {pkg["name"]: pkg["version"] for pkg in pkg_list}
            listed = env_path / "daodan-requirements.txt"
            held["requirements"] = listed.read_text(encoding="utf-8").splitlines() if listed.is_file() else []
            described = work_dir / f"scip-python-environment-{number}.json"
            described.write_text(json.dumps(pkg_list), encoding="utf-8")
            carried[f"{IN}/environment.json"] = described
            for site in _sites(env_path):
                for path in site.rglob("*"):
                    if path.is_file() and "__pycache__" not in path.relative_to(site).parts:
                        carried[f"{STATE}/env/{path.relative_to(site).as_posix()}"] = path
        return carried

    out = work_dir / f"container-{number}"
    shutil.rmtree(out, ignore_errors=True)
    command = ["bash", "-c", BOX, "scip-python", name, version, prefix]
    budget = preparation.resources(preparation.python, preparation.node, project=project_dir, least=CONTAINER_MEMORY)
    # One Node process at a time holds the project's types: its heap follows the container, as scip-typescript's does.
    budget["env"]["NODE_OPTIONS"] = f"--max-old-space-size={preparation.node.heap_mb(budget['memory'])}"
    if isinstance(leased, container.Gap):
        result = {"state": "gap", "cause": leased.cause, "remedy": leased.remedy, "outputs": []}
    else:
        result = container.run_in_container(
            project_dir,
            command,
            image=IMAGE,
            out_dir=out,
            prepare=["bash", "-c", prepare_script],
            outputs=[OUT], scip_output=True,
            **budget,
            timeout=EXECUTE,
            prepare_timeout=PREPARE,
            despite_cut=True,
            registries=registries,
            inputs=inputs,
            engine=leased,
            keep_engine=True,
        )
    if result["state"] == "gap":
        cause = f"scip-python {VERSION} runs only in a container: {result['cause']}"
        raise runtime.Unavailable(cause, result["remedy"])

    prep_log = out / "prepare.log"
    prep_text = prep_log.read_text(encoding="utf-8", errors="replace") if prep_log.is_file() else ""
    if f"DAODAN-MISSING scip-python@{VERSION}" in prep_text:
        tail = " | ".join(line.strip() for line in prep_text.splitlines() if line.strip() and "DAODAN-MISSING" not in line)[-400:]
        raise runtime.Unavailable(
            f"scip-python {VERSION} could not be installed in the container{f': {tail}' if tail else ''}",
            "check the network: what scip-python depends on comes from the npm registry",
        )

    log = out / "execute.log"
    text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    record = out / container.RECORD_NAME
    rows = [json.loads(line) for line in record.read_text(encoding="utf-8").splitlines()
            if line.strip()] if record.is_file() else []
    peak = re.findall(r"DAODAN_PEAK (\d+)", text)
    errors = [line[line.find(" ERROR ") + 7:][:200] for line in text.splitlines() if " ERROR " in line]
    output = work_dir / f"scip-python-{number}.scip"
    if (out / "out/index.scip").is_file():
        os.replace(out / "out/index.scip", output)
    if (out / "out/unbound.jsonl").is_file():  # beside its index, where `unanswered` reads it
        os.replace(out / "out/unbound.jsonl", output.with_suffix(".unbound.jsonl"))

    gaps: list[dict] = list(unread_gaps)
    if (out / "out/environment.json").is_file():
        os.replace(out / "out/environment.json", work_dir / f"scip-python-environment-{number}.json")
    meta_file = out / "out/env-meta.json"
    meta: dict = {}
    if meta_file.is_file():
        try:
            loaded = json.loads(meta_file.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                meta = loaded
        except (OSError, ValueError):
            meta = {}
    if environment is None and meta:
        held["packages"] = meta.get("packages") or {}
        held["requirements"] = meta.get("requirements") or []
        for item in meta.get("failed") or ():
            gaps.append({
                "kind": "restore_failed",
                "manager": "uv",
                "path": prefix or ".",
                "package": item.get("requirement", ""),
                "detail": f"{item.get('requirement', '')} is not installed: {item.get('cause', '')}",
            })
        if meta.get("python_unavailable"):
            gaps.append({
                "kind": "python_unavailable",
                "path": (stated or {}).get("declared_in") or prefix or ".",
                "detail": str(meta["python_unavailable"]),
            })
    elif environment is None and (read_manifests["manifests"] or "Traceback" in prep_text or result.get("cause")):
        cause = result.get("cause") or " ".join(prep_text.splitlines()[-5:])[:300] or "no env-meta.json written"
        gaps.append({
            "kind": "restore_failed",
            "manager": "uv",
            "path": prefix or ".",
            "detail": f"Python environment preparation wrote no env-meta.json ({cause})",
        })

    # The index is there only once scip-python ended with 0 (`BOX`): a run cut after that was in the checker's pass.
    done = output.is_file() and (result["state"] == "timeout"
                                 or result["state"] == "done" and result.get("exit_code") == 0)
    away = re.findall(r"^DAODAN_STUBS_AWAY (\d+) (\d+)$", text, re.M)
    if done and away:
        stubs, code = away[0]
        ended = (f"was still at the types of one file, with no end after {STILL} s" if code == "124"
                 else f"ended with an error (code {code})")
        gaps.append({
            "kind": "library_types_unread",
            "path": prefix or ".",
            "detail": f"scip-python {VERSION} {ended}: the index was made without the {stubs} type stubs (.pyi) of the "
                      "installed packages, and a value whose type only a stub states has no name in it",
        })
    if done:
        gaps.extend(runtime.checker_gaps(f"Pyright {PYRIGHT}", text, result["state"], prefix or ".", CHECK))
    ran = (re.findall(r"DAODAN_PYTHON (\S+)", text) or [meta.get("python") or None])[-1]
    admitted = versions.admits("python", stated["version"], ran) if stated and ran else None
    if stated and admitted is False and not any(g.get("kind") == "python_unavailable" for g in gaps):
        gaps.append({
            "kind": "python_unavailable",
            "path": stated["declared_in"],
            "detail": f"the project states Python {stated['version']} ({stated['declared_in']}) and the "
                      f"container reads it on {ran}",
        })
    # One run can fold several units into the same environment. Never apply
    # the interpreter to a sibling lock or a fallback for an unavailable Python.
    targets = {}
    if (done and ran and environment is None and not meta.get("python_unavailable") and admitted is not False
            and (target := versions.python_environment(meta.get("marker_environment")))
            and target.get("python_full_version") == ran):
        targets = {rel: target for rel in read_manifests["manifests"] if Path(rel).name == "uv.lock"}
    combined_tail = "\n".join(part for part in (result.get("cause"), prep_text[-1200:] if not done else "", text[-2500:]) if part)
    run = {
        "prefix": prefix,
        **({"uv_targets": targets} if targets else {}),
        "command": command[:2] + ["BOX", *command[3:]],
        "returncode": result.get("exit_code"),
        "seconds": round(sum(r.get("duration_seconds", 0) for r in rows), 1) if rows else 0,
        "peak_mb": round(int(peak[-1]) / 2**20) if peak else None,
        "stdout_tail": "",
        "stderr_tail": combined_tail,
        "stderr_errors": len(errors),
        "stderr_error_examples": list(dict.fromkeys(errors))[:5],
        "image": IMAGE,
        "index": str(output) if done else None,
        **({"cause": result["cause"]} if result.get("cause") and not done else {}),
        "index_bytes": output.stat().st_size if output.is_file() else 0,
    }
    return {
        **run,
        **_facts(
            Path(environment) if environment else None,
            held["packages"],
            held["requirements"],
            held["config"],
            (name, version),
            ran,
            stated if (stated and admitted is not False) else None,
        ),
        "gaps": [*gaps, *(result.get("gaps") or ())],
    }
