"""The Python observer: the project's tests under the exact recorder (`python_record.py`, sys.monitoring).

`plan` reads the pre-map alone. The command is the one the project declares (its `tests` entries, from
`premap/python_tests.py` and CI): `python -m pytest`, `python -m unittest` or Django's `manage.py test` /
`django-admin test` with the arguments written, in the folder
stated, pytest with its own `KEEP_GOING` so a module that does not import stops no other; a project that
declares none is a `no_test_command` gap, never a command of ours. A pytest entry
inside the scope of another is reported without a separate run. Each run uses the
environment of the Python folder that holds it (`preparation.restores`: the folder with the manifest, restored
by uv, Poetry or pip as its lockfile says), else the project's only one (a manifest inside the test folders is
a fixture's, not the tests'), else an empty one. The recorder needs
sys.monitoring, Python 3.12 or later: a project that states an older Python (a version, or a range that ends
below 3.12) is a `python_too_old` gap and its tests do not run. The preparation installs the stated Python (mise,
`preparation.toolchains`): the newest release that is the version a file names and lies in every stated range. The
run says what it asks (`toolchains`), and runs that ask different Pythons go in containers of their own (`dynamic.run`).
Statements no release satisfies together are a `python_unavailable` gap. A suite whose Python was not installed
(`toolchain_unavailable`) does not start on the image's. In a folder uv restores, `uv sync` picks the interpreter, the
first on the path that what it reads admits (`_uv_reads`): the preparation installs a release of that alone, or the
latest where the pinned list has none, and uv passes over a Python it does not admit and downloads its own. A run whose
request excludes the image's Python says it (`python_request`) beside the version it ran on.

`observe` is one container run (`container.run_in_container`, `IMAGE`). The preparation, with the registries and
the hosts the project declares (the plan's `declared`, which `dynamic.run` adds): the toolchain, uv, where the
project declares VCS requirements git and the hosts their URLs name (`preparation.python_vcs`), the restore of
each environment (one whose install fails is installed again without
the VCS requirements, `vcs_not_installed`), the tests' dependencies their entry declares apart (`deps`, installed
by uv sync and uv pip, `_installs`; a line with a tox substitution or factor condition, or an install that fails,
is `test_dependencies_not_installed`), the project itself installed in it where the folder has a
build configuration (editable, without dependencies: the tests import it as installed), and pytest at Daodan's
pin (`PYTEST`) where the project declares it as its runner and its environment does not hold it, which is said
(`runner_brought`). The execution, behind the run's proxy: each run under the recorder, loaded through a
`sitecustomize.py` on PYTHONPATH so it starts before any project code and in subprocesses, stopped by an
interrupt after `LIMIT` seconds so the recorder still writes what it saw. Back come the observation files, one
per process, and each run's log. What did not happen is a gap with its cause: tests that did not start (the
log's tail), that failed, that found no test, test modules pytest could not import (`tests_not_collected`, each
with its error's first line), that outlasted the limit, that reached for a service or the
network (the execution has only the proxy and the services the project's CI declares, which the step starts beside
it: `dynamic.services`), a project that could not be installed.
"""
from __future__ import annotations

import json
import posixpath
import re
import shlex
import tomllib
from collections.abc import Sequence
from pathlib import Path

from daodan.core.analysis_services import Observation, ObservationFailure, ObservationPlan

from daodan.core import dynamic
from daodan.core import preparation, test_runners, tool_progress, versions
from daodan.core.container import ANSI
from daodan.core.versions import python_admits as admits
from daodan.core.dynamic import python_record
from daodan.core.indexers.python import IMAGE  # the image the Python analyzer runs in
from daodan.core.paths import inside, project_first

# The observer this module is (`dynamic.observers`): its entry, its recorder's version, the languages it observes.
NAME, VERSION, LANGUAGES = "dynamic-record-python", f"{python_record.VERSION}+2", ("python",)
RECORDER = Path(python_record.__file__).resolve()
from daodan.core.test_runners import PYTHON_RUNNERS as RUNNERS  # the runners of the pre-map's `tests` it starts, each as `python -m <runner>`
# pytest's own option: a module that does not import (an optional dependency, a service) stops no other one.
# unittest needs none: it loads each module apart, and a failed import is a test in error.
KEEP_GOING = "--continue-on-collection-errors"
PYTHON, PYTHON3 = (3, 12, 3), "/usr/bin/python3"  # CPython in the pinned Ubuntu Noble image
MONITORING = (3, 12)  # sys.monitoring, which the recorder is built on
VERIFIED = ((3, 12), (3, 13))  # the releases the recorder's placing of a `with` block's exit is verified on
PYTEST = "9.1.1"  # brought where the project declares pytest and its environment does not hold it
# CPUs: the tests count them as their Python does (`os.cpu_count()`, the machine's before 3.13); the run is pinned to
# the shape's CPUs with `taskset` and gets their number in DAODAN_CPUS and Python's caps (`preparation.resources`,
# `preparation.python.WORKERS`), which a tox run hands its commands (`preparation.tox.PASS_ENV`). Memory: the
# container's limit, what the host gives and at least `MEMORY`, or the person's setting (`container.granted`). A run
# the kernel kills for memory before `LIMIT` is `tests_killed`, with that limit in GB and its log's tail (`_outcome`).
MEMORY = 3 * 2**30
LIMIT = 3600  # the seconds one run of the tests may take: the recorder costs 6 to 10 times the suite's time
OUT, SITE = "/daodan/out", "/daodan/site"
IN, VENVS = preparation.IN, preparation.VENVS
# The last is the run's gateway refusing a host: the TLS alert access_denied, as Python's ssl names it.
UNREACHABLE = re.compile(r"ConnectionRefusedError|Connection refused|Network is unreachable|"
                         r"Temporary failure in name resolution|Name or service not known|"
                         r"TLSV1_ALERT_ACCESS_DENIED")
MARK = re.compile(r"^DAODAN-DYNAMIC (\d+) (\S+) ?(.*)$", re.M)
COLLECTING = re.compile(r"^_+ ERROR collecting (.+?) _+$", re.M)  # pytest's header of a module it could not collect
# The runners' text logs can contain arbitrary project output. Bound counts before converting to integers.
SUMMARY = re.compile(r"^=*[ \t]*((?:\d{1,10} \w+, )*\d{1,10} \w+) in [\d.]+s\b", re.M)  # pytest
# A wrapper can invoke unittest.TextTestRunner in a subprocess. Its TestResult object stays there.
# Use the runner's complete summary, including skips in the total, never the name of the script.
UNITTEST = re.compile(r"^Ran ([1-9]\d{0,9}) tests? in \d+\.\d+s\r?\n\r?\n"
                      r"(?:OK|FAILED)(?: \(([^()\r\n]+)\))?\r?$", re.M)
RAN = ("passed", "failed", "xfailed", "xpassed")
# what the preparation could not install for a run: the project, or its tests' dependencies; then the install's tail
NOT_INSTALLED = re.compile(r"DAODAN-DYNAMIC (\d+) (not-installed|deps-failed)\n((?:.*\n)*?)DAODAN-DYNAMIC-END")
VERSION_FILES = (".python-version", ".python-versions")  # what uv reads before a pyproject's requires-python
PROJECT_FILES = {"python": (*VERSION_FILES, "pyproject.toml"), "setuptools": "setup.py", "uv": "uv.lock"}
TOX_ONLY = preparation.python.TOX_ONLY


def _tox_env(argv: list[str]) -> str | None:
    """Extract the `-e <env>` argument from a tox invocation (`tox run -e py313` or `tox -e py313`), if any."""
    for idx, word in enumerate(argv):
        if word in ("-e", "--env") and idx + 1 < len(argv):
            return argv[idx + 1]
        if word.startswith("-e") and len(word) > 2:
            return word[2:]
    return None


def external(callee: dict) -> dict:
    """The package of a callee outside the project, named as the static graph names Python's: the standard
    library and the builtins are `python-stdlib` at the interpreter's version, a distribution is itself, and
    code of neither is its top module, with no version."""
    if callee["kind"] == "runtime":
        return {"manager": "python", "package": "python-stdlib", "version": callee.get("version")}
    package = callee.get("package") or str(callee.get("module") or "").split(".")[0]
    return {"manager": "python", "package": package.lower().replace("_", "-"), "version": callee.get("version")}


def _above(folder: str, declared_in: str) -> bool:
    """Whether a file declares for `folder`: it lies in it or in a folder above it."""
    return inside(folder, posixpath.dirname(declared_in.split("#", 1)[0]) or ".")


def _given(test: dict) -> list[str]:
    """The folders a pytest entry collects: the ones it is given, else the one it runs in."""
    return [posixpath.normpath(f"{test['root']}/{arg}") for arg in test.get("args", ())] or [test["root"]]


def _python(stated: list[dict]) -> tuple[dict | None, list[dict]]:
    """`(gap, statements)` of the Pythons a run's folders state: the gap that keeps the run from starting, else what
    the run's Python must satisfy, the version a file names in every range (one the image does not hold before one it
    does), then the ranges."""
    named, ranges = [], []
    for item in stated:
        version, where = str(item["version"]), item.get("declared_in")
        # A single PEP 440 equality such as ==3.13.* names a toolchain just like the version file's 3.13.
        bare = versions.python_series(version)
        admitted = admits(version, PYTHON)
        if bare:
            numbers = versions.numeric_release(bare)
            if numbers is None or numbers[:2] >= MONITORING[:len(numbers[:2])]:
                named.append({**item, "version": bare})
                continue
        elif admitted is None:
            continue
        if bare or versions.python_at_least(version, MONITORING) is False:
            return {"kind": "python_too_old", "path": where,
                    "detail": f"the project states Python {version} ({where}): the recorder needs sys.monitoring, "
                              "Python 3.12 or later, and the tests are not run on a Python the project does not "
                              "state"}, []
        ranges.append(item)
    fits = [one for one in named if _clash([one], ranges) is None]
    clash = _clash(ranges, ranges) or (None if fits else _clash(ranges, named))
    if clash:
        one, other = clash
        return {"kind": "python_unavailable", "path": one["declared_in"],
                "detail": f"the project states Python {one['version']} ({one['declared_in']}) and {other['version']} "
                          f"({other['declared_in']}): no Python satisfies both"}, []
    chosen = next((one for one in fits if not admits(one["version"], PYTHON)), fits[0] if fits else None)
    return None, [*([chosen] if chosen else []), *ranges]


def _clash(some: list[dict], others: list[dict]) -> tuple[dict, dict] | None:
    """The first two statements, one of each list, that no Python satisfies together."""
    return next(((one, other) for one in some for other in others
                 if versions.python_disjoint(str(one["version"]), str(other["version"]))), None)


def stated_python(stated: list[dict], env: str) -> dict | None:
    """The stated Python uv sync reads first in `env`, its folder: the nearest version file there or above, else
    the nearest requires-python. The Python analyzer reads the project on it too (`indexers.python`)."""
    def read(names, where=None):
        found = [item for item in stated if posixpath.basename(item["declared_in"].split("#", 1)[0]) in names
                 and (where is None or _above(where, item["declared_in"]))]
        return sorted(found, key=lambda item: -item["declared_in"].count("/"))
    item = next(iter(read(VERSION_FILES, env) or read(("pyproject.toml",))), None)
    return {"version": item["version"], "declared_in": item["declared_in"]} if item else None


def _uv_reads(stated: list[dict], env: str, read) -> list[dict]:
    """What `uv sync` reads to pick the Python of `env`, its project: the version file there, and the range uv wrote in
    the lock, the one every member of the workspace admits."""
    lock = posixpath.normpath(f"{env}/uv.lock")
    try:
        locked = tomllib.loads(read(lock) or "").get("requires-python")
    except tomllib.TOMLDecodeError:  # uv says so itself, in the restore
        locked = None
    return [*(item for item in stated if posixpath.basename(item["declared_in"]) in VERSION_FILES
              and (posixpath.dirname(item["declared_in"]) or ".") == env),
            *([{"tool": "python", "version": locked, "declared_in": lock}] if isinstance(locked, str) else [])]


def _runner_args(argv: list[str], runner: str) -> list[str] | None:
    """Arguments after `runner` when `argv` invokes `pytest` or `unittest` directly (or behind an environment's
    `run`, such as `uv run pytest -v`), else None (run `argv` as a script)."""
    if runner not in ("pytest", "unittest"):
        return None
    from daodan.core.premap import python_tests
    matched, rest = python_tests.runner(list(argv))
    return list(rest) if matched == runner else None


def invocation(test: dict) -> dict:
    """The observer's words for a Python suite, also used to match a selection to its declaration."""
    argv, runner = test.get("argv"), test["runner"]
    if argv and not test.get("script") and runner == test_runners.DJANGO_RUNNER:
        from daodan.core.premap import python_tests
        if unwrapped := python_tests.unwrap_coverage_django(argv):
            return {"argv": unwrapped}
    parsed = _runner_args(argv, runner) if argv and not test.get("script") else None
    if test.get("script") or (argv and parsed is None):
        return {"argv": list(argv), "script": True}
    args = parsed if parsed is not None else test.get("args", ())
    return {"argv": ["-m", *runner.split(), *args, *([KEEP_GOING] if runner == "pytest" else [])]}


def plan(record: dict, files: list[str], read, *, recorder: bool = True) -> ObservationPlan:
    """`{runs, gaps, vcs}` from the pre-map `record`, the snapshot's `files` and `read(rel)`, a file's
    text: see the module's docstring. Without the `recorder` (the module's test gate runs the command, records
    nothing) the recorder's refusals of a Python (`_python`) do not drop a run. A run is `{root, runner, declared_in, argv, env, manager, install}`:
    `argv` follows the environment's Python, `env` is the folder whose environment it uses (None: an empty
    one), `manager` what restores it, `install` whether the folder's project is installed in it; `deps` are the
    entry's, `toolchains` the Python the preparation installs for it, and `python_request` the statement uv reads
    where the image's Python is not one it admits."""
    from daodan.core import premap
    tests = sorted([*(test for test in record.get("tests", []) if test.get("runner") in RUNNERS),
                    *dynamic.scripted(record, [root or "." for root in premap.roots(record, ("python-project",))])],
                   key=lambda test: (test["root"], test["runner"]))
    # When a root already has a clean pytest/unittest entry (no unexpanded TOX_ONLY deps), keep it unless the user
    # explicitly selected tox; when pytest/unittest has TOX_ONLY deps and tox is present, let tox run instead.
    tox_roots = {t["root"] for t in tests if t.get("runner") == "tox"}
    clean_direct = {
        t["root"] for t in tests if t.get("runner") in ("pytest", "unittest", test_runners.DJANGO_RUNNER)
        and not any(TOX_ONLY.search(line) for line in (t.get("deps") or {}).get("requirements", ()))
    }
    tests = [
        t for t in tests
        if not (t.get("runner") == "tox" and t["root"] in clean_direct
                and t.get("by") != "user" and t.get("source") != "user")
        and not (t.get("runner") in ("pytest", "unittest", test_runners.DJANGO_RUNNER) and t["root"] in tox_roots
                 and t["root"] not in clean_direct)
    ]
    if not tests:
        return {"runs": [], "gaps": [{
            "kind": "no_test_command",
            "detail": "no file of the project declares how its Python tests run (a pytest configuration, a "
                      "conftest.py, pytest among the declared dependencies, a `python -m unittest` line in tox.ini "
                      "or a makefile): nothing is observed"}]}
    # A lockfile Git ignores is not in the snapshot: beside a manifest it still names the folder's manager.
    files = [*files, *preparation.python_locks(files, read)]
    held = preparation.python_environments(files)
    files, runs, gaps = set(files), [], []
    record_pythons = [item for item in record.get("toolchains", []) if item.get("tool") == "python"
                      and item.get("version") and item.get("declared_in")]
    uv_reads: dict[str, list[dict]] = {}  # one lock is read once for the suites of its environment
    for test in tests:
        root = test["root"]
        # A parent can collect a nested suite, but its testpaths and ignore rules may also exclude it.
        if test["runner"] == "pytest" and any(
                other is not test and other["runner"] == "pytest" and folder != root and inside(root, folder)
                for other in tests for folder in _given(other)):
            gaps.append({"kind": "not_planned", "root": root, "runner": "pytest", "path": test.get("declared_in"),
                         "detail": f"{root}: no separate pytest run inside another suite's scope. "
                                   "Collection by the parent has not been verified."})
            continue
        # Outside every Python folder: the project's only one, the manifests inside the test folders apart.
        apart = [folder for folder in held if test["runner"] != "pytest"
                 or not any(inside(folder, given) for given in _given(test))]
        env = preparation.python_environment(held, root)
        if env is None:
            env = apart[0] if len(apart) == 1 else None
        stated = project_first(item for item in record_pythons if _above(root, item["declared_in"])
                               or (env is not None and _above(env, item["declared_in"])))
        gap, asked = _python(stated)
        request = None
        if held.get(env) == "uv" and (gap is None or gap["kind"] != "python_too_old"):  # uv reads no other statement
            if env not in uv_reads:
                uv_reads[env] = _uv_reads(record_pythons, env, read)
            gap, asked = _python(uv_reads[env])
            request = {key: asked[0][key] for key in ("version", "declared_in")} if asked else None
        if gap and recorder:
            gaps.append(gap)
            continue
        manager = "tox" if test["runner"] == "tox" else held.get(env)
        if manager in preparation.python.PROJECT_MANAGERS or manager == "tox":
            asked.extend(preparation.base.nearest_toolchains(record.get("toolchains", ()), root, {manager}))
        wanted = {"toolchains": asked} if asked else {}
        said = request and admits(str(request["version"]), PYTHON) is False
        deps = test.get("deps")
        if test["runner"] == "tox":
            argv = list(test.get("argv") or ["tox", "run"])
            runs.append({"root": root, "runner": "tox", "declared_in": test.get("declared_in"),
                         "argv": argv, "tox_env": _tox_env(argv), "env": None, "manager": None, "install": False,
                         **({"deps": deps} if deps else {}), **wanted})
            continue
        unexpanded = [line for line in (deps or {}).get("requirements", ()) if TOX_ONLY.search(line)]
        if unexpanded:
            gaps.append({"kind": "test_dependencies_not_installed", "path": deps["declared_in"],
                         "detail": f"{deps['declared_in']} declares {', '.join(unexpanded)} for the tests: a tox "
                                   "substitution or factor condition Daodan does not evaluate, so it is not "
                                   "installed"})
        manifest = posixpath.normpath(f"{env}/pyproject.toml") if env is not None else None
        packaged = env is not None and (posixpath.normpath(f"{env}/setup.py") in files or (
            manifest in files and "[build-system]" in read(manifest)))
        runs.append({"root": root, "runner": test["runner"], "declared_in": test.get("declared_in"),
                     **invocation(test),
                     "env": env, "manager": held.get(env), "install": bool(packaged),
                     **({"deps": deps} if deps else {}), **({"python_request": request} if said else {}), **wanted})
    # an environment whose restore would install a local dependency outside the copy is not made: its runs do not run
    local = preparation.local_dependencies(sorted(files), read, "python")
    blocked = preparation.refused({run["env"] for run in runs if run["env"] is not None}, local)
    runs = [run for run in runs if run["env"] not in blocked]
    return {"runs": runs, "gaps": gaps + local,
            "vcs": preparation.python_vcs(sorted(files), read)}


def _interpreter(number: int, run: dict) -> str:
    """The shell word of a run's Python: its environment's, as the shared restore makes it."""
    if run["env"] is None:
        return f"{preparation.python.venv(f'.daodan-{number}')}/bin/python"
    return preparation.python_interpreter(run["env"], run["manager"], "/work")


def counted(argv: Sequence[str]) -> list[str]:
    """What starts `argv`, unittest's tests or Django's, with the reader that counts them (`python_progress.py`); none
    for another command. It is asked for its help first, without the recorder, and started as it is where that does not
    answer as it should: `python -E` does not see the reader, and a project can have a `test` of its own that has no
    `--testrunner`, or a TEST_RUNNER that does not run its tests as Django's."""
    from daodan.core.premap import python_tests
    runner, rest = python_tests.runner(list(argv))
    plain = list(argv[:len(argv) - len(rest)])
    if runner == "unittest":
        told, answer = [*plain[:-1], tool_progress.PYTHON_MODULE], runner
    elif runner == test_runners.DJANGO_RUNNER:
        answer = "--testrunner"
        told = [*plain, f"{answer}={tool_progress.PYTHON_MODULE}.Runner"]  # one of the project's after it prevails
    else:
        return []  # pytest finds its plugin by itself
    told, plain = shlex.join(told), shlex.join(plain)
    return ["sh", "-c", f'DYN_OUT= {told} --help "$@" 2> /dev/null | grep -q -e {answer} && exec {told} "$@"; '
                        f'exec {plain} "$@"', "sh", *rest]


def scripts(planned: dict) -> tuple[str, str, dict]:
    """The preparation's script, the execution's, and what the preparation needs beside them (`{files, hosts,
    gaps, tools}`: the downloads the copy carries, the hosts beside the registries, the toolchains no installer has,
    the recipes of `preparation.NEEDS` installed as root before the preparation, which then runs as
    `container.NOBODY`; None where git, which apt installs into the image, keeps the preparation one, as root)."""
    runs = planned["runs"]
    stated: list[dict] = []  # the runs of one container ask the same (`dynamic.run`)
    for run in runs:
        stated += [item for item in run.get("toolchains", ()) if item not in stated]
    restores: dict[str, list[str]] = {}
    for run in runs:
        if run["env"] is not None and run["env"] not in restores.setdefault(run["manager"], []):
            restores[run["manager"]].append(run["env"])
    vcs = planned.get("vcs") or {"names": [], "hosts": []}
    has_tox = any(run["runner"] == "tox" for run in runs)
    required = {"python", *(restores.keys() & preparation.python.PROJECT_MANAGERS)}
    if has_tox:
        required.add("tox")
    # a range of a uv.lock is uv's to check: a latest release out of it stays unused on the path
    locked = any(posixpath.basename(str(item.get("declared_in"))) == "uv.lock" for item in stated)
    chains = preparation.toolchains(stated, required=required, checked={"python"} if locked else ())
    apart = not vcs["names"] and not vcs["hosts"]  # no git (`preparation.IMAGE_NEEDS`)
    needs = preparation.setup(({"uv"} if apart else {"uv", "git"}) - required)
    prepare = ["set -u", f"mkdir -p {preparation.T}/bin {preparation.ENV['HOME']} {VENVS}", *chains["lines"],
               *([] if apart else needs["lines"]), preparation.UV_ENV, *([preparation.without(vcs["names"])] if vcs["names"] else []),
               *(preparation.restore(manager, folders) for manager, folders in restores.items())]

    environment = f"PYTHONPATH={SITE}:{tool_progress.READERS} DYN_ROOT=/work DYN_OUT={OUT}/observed-$n-%p.json"

    def function(name: str, command: str) -> list[str]:  # $1 the run, $2 its folder, $3 its Python, then the words
        return [f"{name}() {{", "  n=$1; folder=$2; py=$3; shift 3",
                '  [ -x "$py" ] || { echo "DAODAN-DYNAMIC $n no-python"; return; }',
                "  echo \"DAODAN-DYNAMIC $n python $(\"$py\" -c 'import sys; print(\"%d.%d.%d\" % "
                "sys.version_info[:3], int(hasattr(sys, \"monitoring\")))')\"",
                "  \"$py\" -c 'import sys; sys.exit(not hasattr(sys, \"monitoring\"))' || return",
                "  start=$(date +%s)", f"  {tool_progress.watch('$n')}",
                '  ( cd "/work/$folder" || exit 1',
                preparation.python.activate('"$py"', "."),
                f'    exec env {environment}'
                f' timeout -s INT -k 30 {LIMIT} {command} ) > {OUT}/tests-$n.log 2>&1',
                '  echo "DAODAN-DYNAMIC $n exit $? $(( $(date +%s) - start ))"', f"  {tool_progress.UNWATCH}", "}"]

    execute = ["set -u", f"mkdir -p {OUT}", f"{PYTHON3} {IN}/{RECORDER.name} site {SITE} || exit 70",
               tool_progress.FUNCTIONS, tool_progress.python_module(f"{IN}/{tool_progress.PYTHON.name}"),
               *function("run", '"$py" "$@"'),
               *function("script", '"$@"'),
               *(["toxrun() {", "  n=$1; folder=$2; work=$3; shift 3",
                  f'  vpy=$(ls "$work"/*/bin/python 2>/dev/null | head -n 1); vpy=${{vpy:-{PYTHON3}}}',
                  '  [ -x "$vpy" ] || { echo "DAODAN-DYNAMIC $n no-python"; return; }',
                  '  echo "DAODAN-DYNAMIC $n python $("$vpy" -c \'import sys; print("%d.%d.%d" % '
                  'sys.version_info[:3], int(hasattr(sys, "monitoring")))\')"',
                  '  "$vpy" -c \'import sys; sys.exit(not hasattr(sys, "monitoring"))\' || return',
                  "  start=$(date +%s)", f"  {tool_progress.watch('$n')}",
                  f'  ( cd "/work/$folder" && exec env {environment}'
                  f' timeout -s INT -k 30 {LIMIT} tox run --workdir "$work" --skip-pkg-install'
                  ' -x testenv.pass_env+=PYTHONPATH -x testenv.pass_env+=DYN_ROOT -x testenv.pass_env+=DYN_OUT'
                  f' -x testenv.pass_env+={tool_progress.VARIABLE}'
                  f' -x {preparation.tox.PASS_ENV} "$@" )'
                  f' > {OUT}/tests-$n.log 2>&1',
                  '  echo "DAODAN-DYNAMIC $n exit $? $(( $(date +%s) - start ))"', f"  {tool_progress.UNWATCH}", "}"]
                 if has_tox else ())]

    def started(number: int, run: dict, line: str) -> str:
        # uv finds or downloads a Python by itself: its environment is there, or the run says it is not
        return line if run["manager"] == "uv" or not run.get("toolchains") else (
            f"if [ -x {preparation.T}/bin/python3 ]; then {line}; else echo 'DAODAN-DYNAMIC {number} no-python'; fi")

    for number, run in enumerate(runs):
        if run["runner"] == "tox":
            work = f"{preparation.tox.WORK}-{number}"  # one per run: `--notest` in prepare, offline in execute
            env_flags = ["-e", run["tox_env"]] if run.get("tox_env") else []
            prepare.append(f"( cd {shlex.quote('/work/' + run['root'])} && tox run --workdir {shlex.quote(work)}"
                           f" {shlex.join([*env_flags, '--notest'])} ) > /tmp/daodan-tox-{number}.log 2>&1 || {{"
                           f" echo 'DAODAN-DYNAMIC {number} deps-failed'; tail -n 12 /tmp/daodan-tox-{number}.log;"
                           " echo DAODAN-DYNAMIC-END; } >&2")
            execute.append(started(number, run, f"toxrun {number} {shlex.quote(run['root'])} {shlex.quote(work)}"
                                   + (f" {shlex.join(env_flags)}" if env_flags else "")))
            continue
        python = _interpreter(number, run)
        if run["env"] is None:
            prepare.append(f"uv venv -q --python python3 {preparation.python.venv(f'.daodan-{number}')} >&2")
        setup = preparation.python.suite_installs(run["env"], run["manager"], run.get("deps") or {}, python)
        for folder, command in setup:
            prepare.append(f"( cd {shlex.quote('/work/' + folder)} && {command} ) > /tmp/daodan-deps.log 2>&1 || {{"
                           f" echo 'DAODAN-DYNAMIC {number} deps-failed'; tail -n 8 /tmp/daodan-deps.log;"
                           " echo DAODAN-DYNAMIC-END; } >&2")
        if run["install"]:  # project code (its build backend): the preparation's, with the registries only
            prepare.append(f"uv pip install -q --python {python} --no-deps -e {shlex.quote('/work/' + run['env'])}"
                           f" > /tmp/daodan-install.log 2>&1 || {{ echo 'DAODAN-DYNAMIC {number} not-installed';"
                           " tail -n 8 /tmp/daodan-install.log; echo DAODAN-DYNAMIC-END; } >&2")
        if run["runner"] == "pytest":
            prepare.append(f"{python} -c 'import pytest' 2>/dev/null || {{ uv pip install -q --python {python}"
                           f" pytest=={PYTEST} >&2 && echo 'DAODAN-DYNAMIC {number} brought pytest {PYTEST}' >&2; }}")
        told = counted(run["argv"] if run.get("script") else ["python", *run["argv"]])
        execute.append(started(number, run, f"{'script' if told or run.get('script') else 'run'} {number}"
                                            f" {shlex.quote(run['root'])} {python} {shlex.join(told or run['argv'])}"))
    declared = (planned.get("declared") or {}).get("hosts", ())
    return ("\n".join([*prepare, "exit 0"]) + "\n", "\n".join([*execute, "exit 0"]) + "\n",
            {"files": [*chains["files"], *needs["files"]], "gaps": chains["gaps"],
             "tools": {"lines": needs["lines"], "caps": needs["caps"]} if apart else None,
             "hosts": (*chains["hosts"], *needs["hosts"], *vcs["hosts"], *declared,
                       *(host for manager in restores for host in preparation.RESTORES[manager]["hosts"]))})


CONTROL_FAMILY = "python"


def control_sites(control: dict) -> list[dict]:
    return [site for site in control.get("server_sites") or () if dynamic.well_formed(site)]


def sites(folder: Path, run: int | None = None, pattern: str | None = None) -> list[dict]:
    """The sites of the observation files in `folder` (one per process, `observed-<run>-<pid>.json`; of one run
    or of all; or the files `pattern` names), each site once with every callee a process saw there. The project's
    processes write in that folder too, so a file is untrusted (`dynamic.recorded`): a file or a site that is not
    as the recorder writes it is left out."""
    found = []
    for path in sorted(Path(folder).glob(pattern or f"observed-{'*' if run is None else run}-*.json")):
        try:
            data = dynamic.decoded(dynamic.recorded(path))
        except (OSError, ValueError):
            continue  # a process killed while it wrote: its file is no observation
        listed = data.get("sites") if isinstance(data, dict) else None
        found += [site for site in listed if dynamic.well_formed(site)] if isinstance(listed, list) else []
    return merged(found)


def protocol_events(folder: Path, run: int | None = None, pattern: str | None = None) -> list[dict]:
    """Validated runtime protocol events (`sql`, `file`) across recorder output files in `folder`."""
    held: dict[str, dict] = {}
    for path in sorted(Path(folder).glob(pattern or f"observed-{'*' if run is None else run}-*.json")):
        try:
            data = dynamic.decoded(dynamic.recorded(path))
        except (OSError, ValueError):
            continue
        listed = data.get("protocol_events") if isinstance(data, dict) else None
        if not isinstance(listed, list):
            continue
        for item in listed:
            if dynamic.well_formed_protocol_event(item):
                held.setdefault(json.dumps(item, sort_keys=True), item)
    return [held[k] for k in sorted(held)]


def merged(found: list[dict]) -> list[dict]:
    """Each site of well-formed `found` once, with every callee seen there, in the order of their places."""
    held: dict = {}
    for site in found:
        key = (site["file"], site["line"], site["column"], site["name"], site["role"])
        entry = held.setdefault(key, {**site, "callees": {}})
        entry["callees"].update({json.dumps(callee, sort_keys=True): callee for callee in site["callees"]})
    return [{**entry, "callees": list(entry["callees"].values())} for _key, entry in sorted(held.items())]


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def _uncollected(log: str) -> list[dict]:
    """The test modules pytest could not collect, as it names them, each with its error's first line."""
    headers = list(COLLECTING.finditer(log))
    found = []
    for number, header in enumerate(headers):
        block = log[header.end():headers[number + 1].start() if number + 1 < len(headers) else len(log)]
        error = next((line[1:].strip() for line in block.splitlines() if line.startswith("E ")), "")
        found.append({"file": header.group(1), "error": error[:200]})
    return found


def _pytest_results(plain: str) -> tuple[dict[str, int], bool]:
    """Last pytest counts and whether any session ran tests, including earlier tox environments."""
    counts, ran = {}, False
    for summary in SUMMARY.finditer(plain):
        counts = {"error" if name == "errors" else name: int(count)
                  for count, name in re.findall(r"(\d+) (\w+)", summary[1])}
        ran = ran or any(counts.get(name) for name in RAN)
    return counts, ran


def ran_none(log: str) -> bool:
    """Whether pytest's summaries count outcomes and none of them a test that ran (`RAN`): all skipped or deselected.
    A log with several sessions (tox's environments, a script that runs pytest twice) ran none only if none of them
    did; without a summary line nothing is said."""
    counts, ran = _pytest_results(ANSI.sub("", log))
    return bool(counts) and not ran


def _unittest_ran(plain: str) -> bool:
    for match in UNITTEST.finditer(plain):
        skipped = re.search(r"(?:^|, )skipped=(\d+)", match[2] or "")
        if not skipped or (len(skipped[1]) <= 10 and int(match[1]) > int(skipped[1])):
            return True
    return False


def _outcome(run: dict, marks: dict, log: str, processes: int, ended: str, memory: int = MEMORY) -> tuple[dict, list[dict]]:
    """One run's entry and its gaps, from the marks its script printed and its tests' log. The runner's exit code
    says how the tests ended (pytest's: 1 some failed or a module could not be collected, 5 none found, any other
    the run did not start; `timeout`'s 124); a runner the environment does not hold never started them. The
    modules pytest could not collect are one gap; with no other test run, the tests did not start."""
    entry = {key: run[key] for key in ("root", "runner", "declared_in", "python_request") if key in run}
    version, _, monitored = marks.get("python", "").partition(" ")
    code, _, seconds = marks.get("exit", "").partition(" ")
    entry.update(state="not_started", exit_code=int(code) if code.isdigit() else None,
                 seconds=int(seconds) if seconds.isdigit() else None, python=version or None, processes=processes)
    tail = " | ".join(line.strip() for line in log.strip().splitlines()[-8:])[-600:]

    def gap(kind: str, detail: str) -> dict:
        return {"kind": kind, "path": run["root"], "detail": detail}

    command = f"{'' if run.get('script') or run['runner'] == 'tox' else 'python '}{' '.join(run['argv'])} in {run['root']}"
    if "no-python" in marks:
        return entry, [gap("tests_not_started", f"{command}: no Python environment to run it in (its restore "
                                                "failed, the manager made none, or the stated Python was not "
                                                "installed)")]
    if monitored == "0":
        return entry, [gap("python_too_old", f"{command}: its environment's Python is {version}, and the "
                                             "recorder needs sys.monitoring, Python 3.12 or later")]
    if entry["exit_code"] is None:
        return entry, [gap("tests_not_started", f"{command}: the run ended before the tests' exit ({ended})")]
    from daodan.core.dynamic import module_runtime
    from daodan.core.premap import python_tests
    # An arbitrary command's codes and log are its own, unless it is pytest's or unittest's own command.
    # Django's `manage.py test` exits 1 on `django.setup()` errors too, so non-zero requires a unittest summary.
    said = python_tests.runner(run["argv"])[0] if run.get("script") else run["runner"]
    wrapper = run.get("script") and said not in ("pytest", "unittest")
    plain = ANSI.sub("", log)
    counts, ran = _pytest_results(plain)
    empty = bool(counts) and not ran
    gaps = []
    stop = dynamic.stopped(entry["exit_code"], entry["seconds"], LIMIT)
    if stop == "timeout":
        entry["state"] = "timeout"
        gaps.append(gap("tests_timeout", f"{command} did not end in {LIMIT} s: what ran until then is observed"))
    elif stop == "killed":
        entry["state"] = "killed"
        gaps.append(gap("tests_killed", f"{command} was killed after {entry['seconds']} s, as a process is when the "
                                        f"container's memory limit ({memory / 2**30:g} GB) is reached: {tail}"))
    elif entry["exit_code"] == 5 and (not run.get("script") or said in module_runtime.QUIT_EMPTY):
        entry["state"] = "no_tests"
        gaps.append(gap("no_tests", f"{command} found no test to run: {tail}"))
    # A wrapper owns its exit codes. Require both a recorder and evidence of actual tests before keeping a red run.
    elif (entry["exit_code"] == 0
          or (entry["exit_code"] == 1 and not wrapper and f"No module named {run['runner']}" not in log)
          or (run.get("script") and processes and (ran or _unittest_ran(plain)))):
        entry["state"] = "ran"
        uncollected = _uncollected(log) if run["runner"] == "pytest" else []
        beyond = counts.get("failed") or counts.get("error", 0) > len(uncollected)  # more than the modules' errors
        if entry["exit_code"] and (not uncollected or beyond):
            reason = (f"the wrapper exited with code {code} after running tests" if run.get("script") and said is None
                      else "some tests failed, and a test that fails may stop before its calls")
            gaps.append(gap("tests_failed", f"{command}: {reason}: {tail}"))
        if entry["exit_code"] == 0 and not uncollected and said in module_runtime.SUMMARISED and empty:
            # Code 0 with no test run is not a pass: pytest's summary says what ran (`12 skipped`).
            entry["state"] = "no_tests"
            gaps.append(gap("no_tests", f"{command} ran no test: {tail}"))
        if uncollected:
            if empty:
                entry["state"] = "not_started"
            said = "; ".join(f"{item['file']} ({item['error']})" for item in uncollected[:5])
            gaps.append({**gap("tests_not_collected",
                               f"{command}: {len(uncollected)} test modules could not be imported, so their tests did "
                               f"not run{'' if entry['state'] == 'ran' else ', nor did any other'}: {said}"),
                         "count": len(uncollected), "modules": uncollected[:60]})
    else:
        gaps.append(gap("tests_not_started", f"{command} exited with code {code} without evidence that tests ran: {tail}"))
    refused = sum(1 for line in log.splitlines() if UNREACHABLE.search(line))
    if refused:
        gaps.append(gap("services_unreachable",
                        f"{command}: {refused} lines of its log report a refused connection or an unreachable "
                        "network: the tests run behind the run's proxy, beside only the services the project's CI "
                        "declares"))
    if version and (parts := versions.numeric_release(version)) and parts[:2] not in VERIFIED:
        gaps.append(gap("recorder_unverified",
                        f"{command} ran on Python {version}: the recorder is verified on CPython 3.12 and 3.13, and "
                        "may misplace a with block's exit on another"))
    return entry, gaps


def observe(project: Path, planned: ObservationPlan, out_dir: Path, engine=None) -> Observation | ObservationFailure:
    """The planned runs in one container run over a copy of `project`, read back from `out_dir`:
    `{state, sites, runs, gaps}`, `state` `ran`, `gap` (no container: `cause`, `remedy`) or `failed` (the
    preparation or the engine failed: `cause`, `remedy`, and nothing of the run is kept)."""
    import shutil
    from daodan.core import container
    out_dir = Path(out_dir)
    shutil.rmtree(out_dir / Path(OUT).name, ignore_errors=True)  # a former run's outputs are not this one's
    for phase in ("prepare", "execute"):
        (out_dir / f"{phase}.log").unlink(missing_ok=True)
    prepare, execute, needs = scripts(planned)
    runs = planned["runs"]
    interpreters = {run["root"]: _interpreter(i, run) for i, run in enumerate(runs) if run["runner"] != "tox"}

    def inputs() -> dict:
        return {f"{IN}/{RECORDER.name}": RECORDER, f"{IN}/{tool_progress.PYTHON.name}": tool_progress.PYTHON,
                **{f"{IN}/{name}": preparation.fetched(url, digest, name) for url, digest, name in needs["files"]}}

    status_lines: list[str] = []

    def read_status(log_text: str) -> None:
        status_lines.extend(line for line in log_text.splitlines() if MARK.match(line))

    with container.phase_reporting(container.phase_listener(), read_status=read_status,
                                   status_phases=("prepare", "execute")):
        result = container.run_in_container(
            project, ["sh", "-c", execute], image=IMAGE, out_dir=out_dir, prepare=["sh", "-c", prepare], outputs=[OUT],
            **preparation.resources(preparation.python, project=project, least=MEMORY, env={**preparation.ENV, "LANG": "C.UTF-8"}),
            timeout=len(runs) * (LIMIT + 120),
            registries=container.REGISTRIES + tuple(dict.fromkeys(needs["hosts"])), engine=engine, inputs=inputs,
            tools=needs["tools"], prepare_steps=lambda steps: preparation.python.install_steps(steps, interpreters))
    if result["state"] == "gap":
        return {"state": "gap", "cause": result["cause"], "remedy": result["remedy"], "sites": [], "runs": [],
                "gaps": []}
    prepared = _text(out_dir / "prepare.log")
    gaps = [*needs["gaps"], *preparation.log_gaps(prepared),
            *(result.get("gaps") or ())]  # and what the copy left out (`container.copy_perimeter`)
    if result["state"] == "failed":
        return {"state": "failed", "cause": result.get("cause") or "the container run failed",
                "remedy": f"see prepare.log and execute.log in {out_dir}", "sites": [], "runs": [], "gaps": gaps}
    for number, what, lines in NOT_INSTALLED.findall(prepared):
        said = " | ".join(line.strip() for line in lines.splitlines() if line.strip())[:600]
        run = runs[int(number)]
        if what == "deps-failed":
            deps = run.get("deps") or {"declared_in": run.get("declared_in") or run["root"]}
            named = [*deps.get("requirements", ()), *(f"group {name}" for name in deps.get("groups", ())),
                     *(f"extra {name}" for name in deps.get("extras", ()))]
            label = f" ({', '.join(named)})" if named else ""
            gaps.append({"kind": "test_dependencies_not_installed", "path": deps["declared_in"],
                         "detail": f"the tests' dependencies {deps['declared_in']} declares{label} "
                                   f"could not be installed: {said}"})
            continue
        gaps.append({"kind": "project_not_installed", "path": run["env"],
                     "detail": "the project could not be installed in its environment, so tests that import it as "
                               f"installed fail: {said}"})
    marks: dict[int, dict] = {}
    mark_source = "\n".join(status_lines) if status_lines else (prepared + "\n" + _text(out_dir / "execute.log"))
    for number, mark, rest in MARK.findall(mark_source):
        marks.setdefault(int(number), {})[mark] = rest.strip()
    back, entries = out_dir / Path(OUT).name, []
    for number, run in enumerate(runs):
        found = marks.get(number, {})
        if "brought" in found and "exit" in found:
            gaps.append({"kind": "runner_brought", "path": run["root"],
                         "detail": f"{run['declared_in']} declares pytest and the restored environment does not hold "
                                   f"it: Daodan's {found['brought']} ran the tests"})
        entry, own = _outcome(run, found, _text(back / f"tests-{number}.log"),
                              len(list(back.glob(f"observed-{number}-*.json"))), result["state"],
                              result.get("memory", MEMORY))
        entries.append(entry)
        gaps += own
    events = protocol_events(back)
    return {"state": "ran", "sites": sites(back), "runs": entries, "gaps": gaps,
            **({"protocol_events": events} if events else {})}
