"""How far a tool in a container is, in one form for every tool
(docs/architecture/analysis-playbook.md#report-the-progress-of-a-tool).

A tool gives a program one of three things: how much of a whole is done (`tests 612 1840`), only how much is done
(`targets 142 -`), or nothing, and then the page keeps to whether the container works or stands still. The first two
leave the container as `DAODAN-PROGRESS <run> <unit> <done> <total|->`, which `mark` reads back on the host.

In the container a reader beside the tool, such as `pytest_progress.py`, adds `<unit> <done> <total|->` to the file that
`VARIABLE` names, or the tool leaves a file a shell command counts. The phase's script watches it (`watch`): it says the
latest value on the phase's standard output, which the tool's own redirection does not reach, when it changed and once
every `EVERY` seconds. So a reader needs no thread and no clock, and its failure stops nothing. `DAODAN-PROGRESS <run> -`
says that there is no count any more: the tool ended, or its reader says nothing.
"""
from __future__ import annotations

import shlex
from pathlib import Path

MARK, VARIABLE = "DAODAN-PROGRESS", "DAODAN_PROGRESS"
UNITS = ("tests", "files", "tasks", "steps", "modules", "targets", "packages", "bytes", "percent")
EVERY = 2  # seconds between two values: a suite of an hour leaves at most 1,800 events in the journal
FILE = "/tmp/daodan-progress"
READERS = "/daodan/progress"  # a folder for PYTHONPATH that holds the readers alone
PYTEST = Path(__file__).resolve().parent / "dynamic" / "pytest_progress.py"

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


def watch(run: int | str, read: str = f"tail -n 1 {FILE}") -> str:
    """The script's line that starts to say how far the run is, and names the readers' file in `VARIABLE`: `read` prints
    the latest `<unit> <done> <total|->`, by default the last line a reader wrote. The script keeps the exit code of the
    tool, then says `UNWATCH`."""
    return f"daodan_watch {run} {shlex.quote(read)}"


def ninja(log: str) -> str:
    """What prints how far a build of Ninja is, from the output in the file `log`: its status line starts with the steps
    ended and the total, `[%f/%t] ` unless NINJA_STATUS says otherwise (ninja-build.org/manual.html). Nothing once all
    have ended: what runs after the build writes in the same file. The answer is kept in `FILE`, and the log read again
    only when it is newer: megabytes read every `EVERY` seconds would make a test that stands still look at work."""
    program = r'/^\[[0-9]+\/[0-9]+\] / {d = $2; t = $3} END {if (d + 0 < t + 0) print "steps", d, t}'
    return f"[ {log} -ot {FILE} ] || awk -F '[][/]' {shlex.quote(program)} {log} > {FILE}; tail -n 1 {FILE}"


def pytest_plugin(source: str) -> str:
    """The script's line that installs `PYTEST`, which the copy carries as `source`, in `READERS`. pytest loads the
    plugins of the distributions on its path (docs.pytest.org, «Making your plugin installable by others»): where a
    command drops PYTHONPATH the plugin is not there and nothing breaks, as an import named in PYTEST_PLUGINS would.
    The module there runs the reader under a name no file has, which coverage.py never measures: a project that asks for
    its coverage without saying of what (`pytest --cov`) would have those lines among its own, and miss its threshold."""
    about, text = f"{READERS}/daodan_progress-1.dist-info", f"{READERS}/pytest_progress.txt"
    module = (f'names = {{"__name__": __name__}}\nwith open("{text}", "rb") as reader:\n'
              '    exec(compile(reader.read(), "<daodan-progress>", "exec"), names)\n'
              'pytest_configure = names["pytest_configure"]\n')
    return (f"( mkdir -p {about} && cp {source} {text} && printf %s {shlex.quote(module)} > {READERS}/daodan_progress.py"
            f" && printf 'Metadata-Version: 2.1\\nName: daodan-progress\\nVersion: 1\\n' > {about}/METADATA"
            f" && printf '[pytest11]\\ndaodan_progress = daodan_progress\\n' > {about}/entry_points.txt"
            f" && printf 'daodan_progress.py,,\\n' > {about}/RECORD ) 2>/dev/null || true")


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
