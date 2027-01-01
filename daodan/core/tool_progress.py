"""How far a tool in a container is, in one form for every tool
(docs/architecture/analysis-playbook.md#report-the-progress-of-a-tool).

A tool gives a program one of three things: how much of a whole is done (`tests 612 1840`), only how much is done
(`tests 142 -`), or nothing, and then the page keeps to whether the container works or stands still. The first two
leave the container as `DAODAN-PROGRESS <run> <unit> <done> <total|->`, which `mark` reads back on the host.

In the container a reader beside the tool, such as `python_progress.py`, adds `<unit> <done> <total|->` to the file that
`VARIABLE` names, or the tool says it in its own output (`OUTPUT`). The phase's script watches it (`watch`): it says the
latest value on the phase's standard output, which the tool's own redirection does not reach, when it changed and once
every `EVERY` seconds. So a reader needs no thread and no clock, and its failure stops nothing. `DAODAN-PROGRESS <run> -`
says that there is no count any more: the tool ended, or its reader says nothing.
"""
from __future__ import annotations

import shlex
from collections.abc import Sequence
from pathlib import Path

MARK, VARIABLE = "DAODAN-PROGRESS", "DAODAN_PROGRESS"
UNITS = ("tests", "files", "tasks", "steps", "modules", "targets", "packages", "bytes", "percent")
EVERY = 2  # seconds between two values: a suite of an hour leaves at most 1,800 events in the journal
FILE = "/tmp/daodan-progress"
READERS = "/daodan/progress"  # a folder for PYTHONPATH that holds the readers alone
# The reader of pytest, unittest and Django's tests, and the module it is in the container (`python_module`).
PYTHON, PYTHON_MODULE = Path(__file__).resolve().parent / "dynamic" / "python_progress.py", "daodan_progress"
# The reader of the tools that Node runs, loaded with its `--require` for the runs of these alone: under a runner of the
# packages' tests (Turborepo, Nx, Lerna) more of them count at once.
NODE = Path(__file__).resolve().parent / "dynamic" / "javascript_progress.cjs"
NODE_RUNNERS = ("vitest", "jest", "playwright", "node:test")
# In the container's folder of the inputs, as a package's file is: Vitest loads such a reporter as it is, and gives any
# other to the project's Vite, which can refuse one outside the project (3.0.9 with Vite 6 did).
NODE_NAME = f"node_modules/{NODE.name}"

FUNCTIONS = f"""daodan_progress() {{
  said=
  while sleep {EVERY} > /dev/null 2>&1; do
    now=$(eval "$2" 2>/dev/null)
    [ "$now" = "$said" ] || {{ said=$now; echo "{MARK} $1 ${{now:--}}"; }}
  done
}}
daodan_watch() {{
  ( : > {FILE} ) 2>/dev/null
  export {VARIABLE}={FILE}
  DAODAN_WATCHED=$1
  daodan_progress "$@" &
  DAODAN_WATCHER=$!
}}
daodan_unwatch() {{
  unset {VARIABLE}
  kill "$DAODAN_WATCHER" 2>/dev/null
  wait "$DAODAN_WATCHER" 2>/dev/null
  echo "{MARK} $DAODAN_WATCHED -"
}}"""
UNWATCH = "daodan_unwatch"

PACKAGES = ' END {if (done || total + 0) print "packages", done + 0, (done > total + 0 ? "-" : total)}'
# The tools that say how far they are in their own output, in lines their manual shows: for each, by the name its runs
# have, the awk program that prints the latest `<unit> <done> <total|->` from it. `total` is `TOTAL`'s, empty for none.
OUTPUT = {
    # Ninja, which `meson compile` starts: its status line begins with the steps ended and the total, `[%f/%t] ` unless
    # NINJA_STATUS says otherwise (ninja-build.org/manual.html). Once all have ended, the tests: `meson test` writes in
    # the same file the number of each, how many there are and its seconds (mesonbuild.com/Unit-tests.html). With `-v`
    # the number is of its start, and the line of a failed one comes twice: so each is counted once.
    **dict.fromkeys(("meson", "meson test"),
                    r'BEGIN {FS = "[][/]"} /^\[[0-9]+\/[0-9]+\] / {done = $2; total = $3}'
                    r' /^ *[0-9]+\/[0-9]+ .* [0-9.]+s( |$)/ && !seen[$1 + 0]++ {ended++; tests = $2 + 0}'
                    ' END {if (done + 0 < total + 0) print "steps", done, total; else if (ended) print "tests", ended, tests}'),
    # A line as each test ends, with how many have and how many there are
    # (cmake.org/cmake/help/book/mastering-cmake, «Testing With CMake and CTest»).
    "ctest": r'/^ *[0-9]+\/[0-9]+ Test +#/ {split($1, n, "/")} END {if (n[2]) print "tests", n[1], n[2]}',
    # `--message-format=json`: a message as each unit of a package ends, or is found compiled
    # (doc.rust-lang.org/cargo/reference/external-tools.html). The build script of a package comes before the rest of it.
    "cargo check": r'/^[{]"reason":"compiler-artifact".*[}]$/ && !/"kind":[[]"custom-build"/'
                   r' && match($0, /"package_id":"[^"]*"/) && !seen[substr($0, RSTART, RLENGTH)]++ {done++}' + PACKAGES,
    # A line as each package begins, so the one named last has not ended, and another when all are built
    # (doc.rust-lang.org/book/ch11-01-writing-tests.html). Then "one line per test", in the format the harness has
    # unless told otherwise (doc.rust-lang.org/rustc/tests).
    **dict.fromkeys(("cargo", "cargo test"),
                    r'/^ *Compiling [^ ]+ v[0-9]/ && !seen[$2 $3]++ {named++} /^ *Finished / {built = 1}'
                    r' /^test .* \.\.\. (ok|FAILED|ignored)/ {tests++}'
                    ' END {if (tests) print "tests", tests, "-"; else if (named && !built)'
                    ' print "packages", named - 1, (named > total + 0 ? "-" : total)}'),
    # "After the package test finishes, go test prints a summary line showing the test status ('ok' or 'FAIL')"
    # (`go help test`). A package with no test has no such line.
    "go test": r'/^(ok  |FAIL)\t/ {done++}' + PACKAGES,
}
# Cargo's tree has the packages that a command of the same selection compiles, "pretty close"
# (doc.rust-lang.org/cargo/commands/cargo-tree.html): also those a package needs for a build script it does not have, so
# a count can end a little below. `--frozen`: the run after it finds the same lockfile, and no connection is opened.
TREE = "tree=$(cargo tree --frozen --prefix none {}) && printf '%s\\n' \"$tree\" | cut -d ' ' -f 1,2 | sort -u"
# A build says nothing of what it had compiled before: the tree is its total only while the target folder is not there.
UNBUILT = ("cargo metadata --no-deps --format-version 1 | python3 -Ic 'import json, os, sys;"
           " sys.exit(os.path.exists(json.load(sys.stdin)[\"target_directory\"]))' && ")
# How many there will be, where another command of the tool prints a line for each: for these very command lines, since
# other options and patterns can choose others. `go help list`: the packages of `./...` that have a test file.
TOTAL = {
    **dict.fromkeys([("go", "test", "./..."), ("go", "test", "-vet=off", "./...")],
                    "go list -e -f '{{if or .TestGoFiles .XTestGoFiles}}{{.ImportPath}}{{end}}' ./..."),
    ("cargo", "check", "--quiet", "--workspace", "--message-format=json", "--all-features", "--keep-going",
     "--all-targets"): TREE.format("--workspace --all-features"),
    **dict.fromkeys([("cargo", "build"), ("cargo", "build", "--release")], UNBUILT + TREE.format("--edges normal,build")),
    **dict.fromkeys([("cargo", "test"), ("cargo", "test", "--release")], UNBUILT + TREE.format("")),
    **dict.fromkeys([("cargo", "test", "--workspace"), ("cargo", "test", "--workspace", "--no-fail-fast")],
                    UNBUILT + TREE.format("--workspace")),
}


def watch(run: int | str, tool: str | None = None, log: str = "", argv: Sequence[str] = (), folder: str = "") -> str:
    """The script's line that starts to say how far the run is, and names the readers' file in `VARIABLE`: the last value
    a reader wrote there or, for a `tool` of `OUTPUT`, what its output in the file `log` says, with the `TOTAL` of `argv`
    in `folder`. The script keeps the exit code of the tool, then says `UNWATCH`."""
    read, total = f"tail -n 1 {FILE}", ""
    if tool in OUTPUT:
        # The log is read again only when it is newer than the last answer: megabytes read every `EVERY` seconds would
        # make a test that stands still look at work.
        read = f"[ {log} -ot {FILE} ] || awk -v total=${{3:-}} {shlex.quote(OUTPUT[tool])} {log} > {FILE}; {read}"
        if command := TOTAL.get(tuple(argv)):
            total = (f' "$( cd {folder} && timeout 60 sh -c {shlex.quote(command)} > {FILE} 2>/dev/null'
                     f' && grep -c . {FILE} )"')
    return f"daodan_watch {run} {shlex.quote(read)}{total}"


def python_module(source: str) -> str:
    """The script's line that installs `PYTHON`, which the copy carries as `source`, in `READERS`. pytest loads the
    plugins of the distributions on its path (docs.pytest.org, «Making your plugin installable by others»): where a
    command drops PYTHONPATH the plugin is not there and nothing breaks, as an import named in PYTEST_PLUGINS would. The
    commands of unittest and Django name the module (`dynamic.python.counted`).
    The module runs the reader under a name no file has, which coverage.py never measures: a project that asks for its
    coverage without saying of what (`pytest --cov`) would have those lines among its own, and miss its threshold."""
    about, text = f"{READERS}/{PYTHON_MODULE}-1.dist-info", f"{READERS}/{PYTHON.stem}.txt"
    module = (f'with open("{text}", "rb") as reader:\n    code = reader.read()\n'
              'exec(compile(code, "<daodan-progress>", "exec"))\n')
    return (f"( mkdir -p {about} && cp {source} {text} && printf %s {shlex.quote(module)} > {READERS}/{PYTHON_MODULE}.py"
            f" && printf 'Metadata-Version: 2.1\\nName: daodan-progress\\nVersion: 1\\n' > {about}/METADATA"
            f" && printf '[pytest11]\\n{PYTHON_MODULE} = {PYTHON_MODULE}\\n' > {about}/entry_points.txt"
            f" && printf '{PYTHON_MODULE}.py,,\\n' > {about}/RECORD ) 2>/dev/null || true")


def count(word: str, digits: int = 5) -> int | None:
    """The number a word of a status line states, None unless it is one to `digits` ASCII digits."""
    return int(word) if word.isascii() and word.isdigit() and len(word) <= digits else None


def unmarked(log: str) -> str:
    """A phase's log without the lines of the count: they are for who watches the phase, and hundreds of them would push
    the tool's last words, which say why it failed, out of the log's tail."""
    start = f"{MARK} "
    return "\n".join(line for line in log.split("\n") if not line.startswith(start)) if start in log else log


def mark(line: str) -> tuple[int, dict] | None:
    """`(run, {unit, done, total?})` of a line `DAODAN-PROGRESS <run> <unit> <done> <total|->`, `(run, {})` of
    `DAODAN-PROGRESS <run> -`, None for any other: the project's code can print the line too, so each word is bounded
    before it is believed."""
    words = line.split(" ")
    if len(words) == 3 and words[0] == MARK and words[2] == "-":
        return None if (run := count(words[1])) is None else (run, {})
    if len(words) != 5 or words[0] != MARK or words[2] not in UNITS:
        return None
    run, done, total = count(words[1]), count(words[3], 15), count(words[4], 15)
    if run is None or done is None:
        return None
    if words[4] == "-":
        return None if words[2] == "percent" else (run, {"unit": words[2], "done": done})
    if not total or done > total or (words[2] == "percent" and total != 100):
        return None
    return run, {"unit": words[2], "done": done, "total": total}
