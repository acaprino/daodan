"""The JavaScript and TypeScript observer: the project's tests under the exact recorder (`javascript_record.js`).

The recorder is Daodan's: no existing one qualifies, that is records every call with its caller, its callee and
the call's place, by their own documentation. njsTrace (MIT, 3.0.0) rewrites through `Module._compile` the entry
and exit of each function: no call's place, no ES module, nothing a runner evaluates with `vm`. Jalangi2
(Apache-2.0, 0.2.6 of 2020) has the call's place and the callee, on ECMAScript 5.1 only; NodeProf needs GraalVM's
Node, not the project's. The Babel and SWC plugins for calls log (babel-plugin-trace) or count coverage
(babel-plugin-istanbul, swc-plugin-coverage-instrument): statements, branches, functions, no edge. V8's inspector
samples (Profiler: a function's callers without the call's line) or counts functions and blocks (precise
coverage); its Debugger would pause at every call. OpenTelemetry's auto-instrumentation patches libraries
(http, pg, express...): their boundaries only. So the recorder is a Babel plugin that passes every callee
through a function of its own, and asks the inspector where the function called is defined; it prints with
@babel/core (`BABEL`, MIT, from npm at that version). Bun's test runtime uses its JavaScriptCore inspector over
a private Unix socket (`javascript_record_bun.cjs`) and a Bun runtime loading hook. Files the recorder misses
are reported (`not_observed`); the step takes no profiler as a source.

`plan` reads the pre-map, and a Playwright script's configuration. The command is the one the project declares:
the `test` script of each package and, for a folder and runner it does not reach, the package's script that starts
that runner (its `tests` entries, from `premap/npm_tests.py`: Jest, Vitest, Mocha, `node --test`, Turborepo,
Playwright, Bun, any other), run by the package's manager in the folder the script belongs to. A project
where no package declares one is a `no_test_command` gap, never a command of ours. A Playwright script whose
configuration's webServer is `dotnet run` of an Aspire app host does not run: the host starts its services
as containers, the `tests_need_container_engine` gap of a C# test project that is one (`dynamic/dotnet.py`,
`web_server`). Any other webServer runs, and its process inherits the recorder. Where every script of a runner
watches (the pre-map's `tests_not_declared`), none runs; nor does a script whose suites other runs run (its
`tests_run_elsewhere`: a package's `test` script a Turborepo or Nx task with dependencies runs, a root script whose
only command is a Turborepo run of tasks that each run on their own, to which Turborepo gives no arguments), unless it
starts Playwright or Bun (`PREPARED`): the task that runs it gets none of the browsers, controls and Bun this observer
gives the script, so it runs beside the task. Their gaps come back with the runs', which explain a language's outcome.

`observe` is one container run (`container.run_in_container`, the TypeScript analyzer's image). The preparation,
with the registries: Daodan's Node, the Babel the recorder prints with (from npm without its install scripts),
the Node and the Bun the project states, at the most specific release it allows (mise, `preparation.toolchains`:
a script that runs `bun run` or `bunx` runs, and what Bun starts on Node is recorded), then the project's own restore
and its lifecycle scripts, as the analyzer's (`preparation.node_prepare`). The execution, behind the run's proxy: each
script under the recorder, preloaded through NODE_OPTIONS so it starts before any project code, in every process
and thread the script starts, which writes its sites as it runs and at its exit, so a process killed with SIGKILL
leaves those of its last write; stopped after `LIMIT` seconds by a signal the recorder writes its sites on, with
TURBO_ENV_MODE=loose (Turborepo's documented setting: its default, strict, passes a task NODE_OPTIONS and not the
recorder's own variables), on the CPUs and the memory of the runner GitHub hosts for a CI, or on fewer where the host has less memory free
(`container.shape`, as every container of a project's commands; each run says the shape it ran with). The
project is not changed. The recorder puts its Babel plugin where the code is
compiled:

- a source Node runs as written (Mocha, `node --test`, any script on Node's own loaders) is printed by
  Daodan's Babel, TypeScript Node strips itself (`node --test "test/*.test.ts"`) once stripped as Node does; an
  ES module through `module.registerHooks` (Node 22.15), else through the hooks `module.register` runs on a
  thread of their own (Node 18.19, 20.6);
- a @babel/core the run loads itself (Jest's babel-jest, @babel/register) gets the plugin in every transform;
- code another tool printed with its source map inline (ts-jest, Vitest's Vite in every pool, a TypeScript
  loader, the chunks Angular's unit-test builder bundles and no file holds), on its way to Node's loaders or to
  the `vm` functions the runners evaluate with, is printed again through that map: a call is a site only where
  the map leads to the same name in a project file as written, and a site of that file.

Back come the observation files, one per process and thread, and each run's log. What did not happen is a gap
with its cause: tests that did not start (the log's tail), that failed, that outlasted the limit, that reached
for a service or a host (the execution has only the proxy and the services the project's CI declares), that
found no test, a run
where the recorder saw no call (`nothing_recorded`, with the runner's reason: `UNREACHED`), the project files that
ran unrecorded (`not_observed`: printed with no inline map, or ES modules
under a Node with neither module hook), the processes that ended with no exit handler (`processes_killed`: what
each ran after its last write), the project callees the recorder could not place
(`callee_unplaced`: the map of their code leads to no function's head in the file as written), a failed restore.
"""
from __future__ import annotations

import collections
import json
import posixpath
import re
import shlex
import shutil
from pathlib import Path

from daodan.core.analysis_services import Observation, ObservationFailure, ObservationPlan

from daodan.core import container
from daodan.core import dynamic
from daodan.core import preparation, tool_progress
from daodan.core.dynamic import module_runtime
from daodan.core.indexers import typescript  # the image, the unit kinds and the restores of the analyzer of the same languages

# The observer this module is (`dynamic.observers`): its entry, its recorder's version, the languages it observes.
NAME, VERSION, LANGUAGES = "dynamic-record-javascript", "3", ("javascript", "typescript")
RECORDER = Path(__file__).with_name("javascript_record.js").resolve()
BUN_RECORDER = Path(__file__).with_name("javascript_record_bun.cjs")
BUN_LAUNCHER = Path(__file__).with_name("javascript_record_bun.sh")
PLAYWRIGHT_CONTROLS = Path(__file__).with_name("playwright_controls.cjs")
CONTROL_READER = Path(__file__).with_name("control_coverage.js")
PLAYWRIGHT_PREPARE = Path(__file__).with_name("playwright_prepare.cjs")
# The distro archives Playwright's install-deps uses, as the image's apt sources name them: plain HTTP, which the proxy
# passes for apt's signed indexes and packages only (`container.PROXY_SCRIPT`). Over HTTPS (CONNECT at 443) the
# archives, behind Cloudflare's CDN, at times answer the TLS handshake and then nothing: on 29 November 2026 apt failed
# so through the proxy, and from the VM itself, outside Docker, 1 request of 6 had an answer (`https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/egress`,
# `measure-ubuntu-https-direct`). With the browser archives of the project's own Playwright, which the project asks
# for, preparation only.
ARCHIVES = preparation.ARCHIVES
BROWSER_HOSTS = ("cdn.playwright.dev", "playwright.download.prss.microsoft.com", "storage.googleapis.com",
                 "playwright.azureedge.net", "playwright-akamai.azureedge.net", "playwright-verizon.azureedge.net",
                 *ARCHIVES)
from daodan.core.test_runners import JAVASCRIPT_RUNNERS as RUNNERS  # the pre-map's, run as their script
PREPARED = ("playwright", "bun")  # the runners whose script `scripts` prepares itself: browsers and controls, Bun
# Where `playwright test` reads its configuration (the folder it runs in), and a webServer command that runs a .NET
# project, whose path is relative to that configuration's folder.
PLAYWRIGHT_CONFIGS = tuple(f"playwright.config.{ext}" for ext in ("ts", "js", "mts", "mjs", "cts", "cjs"))
PROJECT_FILES = {"playwright": PLAYWRIGHT_CONFIGS, "npm": "package.json", "dotnet": "*.csproj"}
WEB_SERVER = re.compile(r"\bcommand\s*:\s*(['\"`])(?P<command>(?:(?!\1).)*?(?<![\w-])dotnet\s+run\b(?:(?!\1).)*?"
                        r"--project[\s=]+(?P<project>[^\s'\"`]+)(?:(?!\1).)*)\1")
BABEL = "7.29.7"  # @babel/core on npm: the recorder prints with it the code it records
MOCKS = ("jest-mock", "sinon", "tinyspy", "@vitest/spy")  # a function of theirs stands for another: no destination
LIMIT = 3600  # the seconds one run of the tests may take
OUT = "/daodan/out"
IN, T = preparation.IN, preparation.T
CORE = f"{T}/npm/lib/node_modules/@babel/core"
# What Node's errors say of a connection that went nowhere, and where; the last two are the run's gateway refusing a
# host (the TLS alert access_denied as OpenSSL words it, and Node's code for it), which name no address.
UNREACHABLE = re.compile(r"(?:ECONNREFUSED|ENOTFOUND|EAI_AGAIN|ENETUNREACH)(?:[ \t]+([^\s,;'\"()]+))?"
                         r"|tlsv1 alert access denied|ERR_SSL_TLSV1_ALERT_ACCESS_DENIED")
NO_TESTS = re.compile(r"^[ℹ#] tests 0$", re.M)  # Node's runner, spec or TAP reporter, that found no test file
# Why a runner's tests may run where the recorder's preload does not reach, beside the script's own NODE_OPTIONS.
UNREACHED = {"turbo": "Turborepo gives its tasks only the variables its env mode lets through, and strict, its "
                      "default, passes NODE_OPTIONS but not the recorder's own: the run sets TURBO_ENV_MODE=loose, "
                      "which turbo reads from 2.1.0; an older turbo, or a script that passes --env-mode=strict, "
                      "keeps them from the tests",
             "bun": "the run did not reach a Bun test process with the recording preload"}
BUN_UNOBSERVED = {"parallel": "the Bun test command enables parallel worker processes",
                  "debugger": "the Bun test command configures its own inspector",
                  "socket": "the Bun recorder could not create its private socket directory"}
BUN_INSPECTOR_GAPS = {"timeout": "the Bun inspector reached its time limit",
                      "failed": "the Bun inspector stopped with an error",
                      "interrupted": "the Bun process exited before inspection finished"}
ERROR = re.compile(r"^\s*(?:[\w.]*Error\b|npm (?:ERR!|error)\b)")  # the first line a thrown error or npm prints
MARK = re.compile(r"^DAODAN-DYNAMIC (\d+) (\S+) ?(.*)$", re.M)


def external(callee: dict) -> dict:
    """The package of a callee outside the project: an npm package is itself, at the version its `package.json`
    states (as the static graph names it); runtime modules and builtins belong to the runtime at the
    version that ran; code of neither is its file, with no version."""
    if callee["kind"] == "package":
        return {"manager": "npm", "package": callee.get("module") or "unknown", "version": callee.get("version")}
    package = (callee.get("package", "node") if callee["kind"] in ("runtime", "native")
               else callee.get("module") or "unknown")
    return {"manager": "node", "package": package, "version": callee.get("version")}


def playwright_config(root: str, files) -> str | None:
    """Conventional config in this package. The file is a candidate until Playwright resolves it."""
    folder = "" if root in (".", "") else root
    return next((rel for name in PLAYWRIGHT_CONFIGS if (rel := posixpath.join(folder, name)) in files), None)


def web_server(test: dict, files: list[str], read) -> dict | None:
    """The `tests_need_container_engine` gap of a Playwright entry whose configuration, in its package's folder, has
    a webServer that is `dotnet run --project` of an Aspire app host (`dotnet.ASPIRE`); None otherwise."""
    from . import dotnet
    listed = set(files)
    folder = "" if test["root"] in (".", "") else test["root"]
    config = playwright_config(folder, listed)
    text = (read(config) or "") if config and read else ""
    start = text.find("webServer")
    if start < 0:
        return None
    for found in WEB_SERVER.finditer(text[start:]):
        project = posixpath.normpath(posixpath.join(folder, found["project"]))
        if not project.lower().endswith(".csproj"):  # a folder: the one project in it
            held = [rel for rel in listed if posixpath.dirname(rel) == project and rel.lower().endswith(".csproj")]
            project = held[0] if len(held) == 1 else project
        what, pattern = dotnet.ASPIRE[0]
        if project in listed and pattern.search(read(project) or ""):
            line = text.count("\n", 0, start + found.start()) + 1
            return {"kind": "tests_need_container_engine", "path": test.get("declared_in"), "runner": "playwright",
                    "detail": f"{test.get('declared_in')} runs playwright, whose webServer ({config}:{line} "
                              f"`{found['command']}`) runs {project}, which {what}: it starts its services as "
                              "containers, and Aspire needs a container engine reachable from the tests, which "
                              "Daodan's execution does not give, as for a C# test project that is one "
                              "(`dynamic/dotnet.py`); its tests do not run"}
    return None


def plan(record: dict, files: list[str], read) -> ObservationPlan:
    """`{runs, gaps, roots, toolchains}` from the pre-map `record`: see the module's docstring. A run is
    `{root, runner, declared_in}`; `roots` are the package folders the restores run in and `toolchains` the Node
    and the Bun the project states (a script may run Bun, which starts its tests' runner on Node)."""
    from daodan.core import premap
    # the pre-map's: tests of scripts no declared command runs, or whose suites other runs run (Turborepo's and Nx's
    # tasks), said again where the tests' outcome is; a script of a runner it prepares still runs
    prepared = {test.get("declared_in") for test in record.get("tests", []) if test.get("runner") in PREPARED}
    unrun = [{key: value for key, value in gap.items() if key != "source"} for gap in record.get("gaps", [])
             if gap.get("kind") == "tests_not_declared"
             or gap.get("kind") == "tests_run_elsewhere" and gap.get("path") not in prepared]
    elsewhere = {gap["path"] for gap in unrun if gap["kind"] == "tests_run_elsewhere"}
    tests = sorted((test for test in record.get("tests", []) if test.get("runner") in RUNNERS
                    and test.get("declared_in") not in elsewhere), key=lambda test: test["root"])
    roots = premap.roots(record, typescript.UNIT_KINDS, typescript.WORKSPACES)
    scripted = dynamic.scripted(record, [root or "." for root in roots])
    if not tests and not scripted:
        return {"runs": [], "roots": [], "toolchains": [], "gaps": [{
            "kind": "no_test_command",
            "detail": "no package.json of the project declares a test script (`scripts.test`): nothing is "
                      "observed"}, *unrun]}
    # a runner a CI step starts itself, not through a package's script: user and assistant commands with argv run as scripts
    ci_argv = lambda test: bool(test.get("argv")) and dynamic.source(test) not in ("user", "assistant")
    gaps = [{"kind": "runner_not_observed", "path": test["declared_in"], "runner": test["runner"],
             "detail": f"{test['declared_in']} runs `{shlex.join(test['argv'])}` itself: Daodan runs a package's "
                       "test scripts, not a runner a CI step starts; its tests do not run"}
            for test in tests if ci_argv(test)]
    tests = [test for test in tests if not ci_argv(test)]
    served = [gap for test in tests if test["runner"] == "playwright" for gap in [web_server(test, files, read)] if gap]
    gaps += served
    hosted = {gap["path"] for gap in served if gap["kind"] == "tests_need_container_engine"}
    runs = [{"root": test["root"], "runner": test["runner"], "declared_in": test.get("declared_in"),
             **({"argv": test["argv"], "script": True} if test.get("argv") else {})}
             for test in tests if test.get("declared_in") not in hosted]
    roots.update("" if run["root"] == "." else run["root"] for run in runs if run["runner"] == "bun")
    for run in runs:
        if run["runner"] == "playwright" and (args := _browser_args(run, read)):
            run["browser_args"] = args
    return {"runs": [*runs, *scripted],
            "gaps": gaps, "unrun": unrun,
            "roots": sorted(roots),
            "refused": preparation.refusals(record),
            "toolchains": [item for item in record.get("toolchains", []) if item.get("tool") in ("node", "bun")]}


def _script(run: dict) -> str:
    """The package script a run starts: the one its `declared_in` names (`package.json#scripts.<name>`)."""
    return (run.get("declared_in") or "").rpartition("#scripts.")[2] or "test"


def _command(run: dict) -> str:
    if run.get("script"):
        return shlex.join(run["argv"])
    return shlex.join([module_runtime.package_manager(run.get("scope", {})), "run", _script(run)])


def _browser_args(run: dict, read) -> list[str]:
    """Only literal browser/config selections of the package's Playwright invocation, as CLI arguments."""
    if "#scripts." not in str(run.get("declared_in") or "") and isinstance(run.get("argv"), list):
        words = iter(str(word) for word in run["argv"])
    elif read:
        try:
            manifest = json.loads(read(posixpath.normpath(posixpath.join(run["root"], "package.json"))) or "{}")
            words = iter(shlex.split(manifest.get("scripts", {}).get(_script(run), "")))
        except (ValueError, OSError, AttributeError, TypeError):
            return []
    else:
        return []
    for word in words:
        if posixpath.basename(word) == "playwright" and next(words, None) == "test":
            break
    else:
        return []
    args = []
    for word in words:
        if word in ("&&", ";", "||", "|"):
            break
        flag, equals, value = word.partition("=")
        if flag == "--headed":
            args.append(flag)
            continue
        if flag in ("--browser", "--project", "--config", "-c"):
            value = value if equals else next(words, "")
            if value and not value.startswith("-") and not any(c in value for c in "$`;&|"):
                args.extend((flag, value))
    return args


def scripts(planned: dict, restores: list[str], *, open_inspector: bool = False,
            runtime: dict | None = None) -> tuple[str, str, dict]:
    """The preparation's script, the execution's, and the stated Node's install (`preparation.toolchains`):
    `restores` are the lines of the project's own restore."""
    runs = planned["runs"]
    bun_needed = any(run["runner"] == "bun" for run in runs)
    required = ("node", "bun") if bun_needed else ("node",)
    chains = runtime or preparation.toolchains(planned.get("toolchains") or [], required=required)
    prepare = ["set -u", f'mkdir -p {T}/bin "$HOME"', *preparation.setup(["node"])["lines"],
               # before a stated Node is first on the path: Daodan's npm installs it
               f"{{ npm install -g --prefix {T}/npm --ignore-scripts --no-audit --no-fund --loglevel=error"
               f" @babel/core@{BABEL} ; }} >&2",
               f"[ -e {CORE}/package.json ] || {{ echo 'DAODAN-MISSING @babel/core@{BABEL}' >&2; exit 70; }}",
               *chains["lines"],
                "cd /work || exit 70", *restores]
    # Only a run that is watched gets the reader, and only a Playwright run the extra argument (its DOM preload).
    preload = f"--require {IN}/{RECORDER.name}${{{tool_progress.VARIABLE}:+ --require {IN}/{tool_progress.NODE_NAME}}}"
    script_preload = preload
    browser_env = ""
    script_browser_env = ""
    browser_runs = [{"index": i, "root": run["root"], "args": run.get("browser_args", []),
                     "projects": [value for flag, value in zip(run.get("browser_args", []),
                                                              run.get("browser_args", [])[1:]) if flag == "--project"]}
                    for i, run in enumerate(runs) if run["runner"] == "playwright"]
    if browser_runs:
        # apt as the image's sources name it, plain HTTP: the proxy passes it to the archives (`ARCHIVES`)
        prepare.append(f"node {IN}/{PLAYWRIGHT_PREPARE.name} {shlex.quote(json.dumps(browser_runs))} >&2")
        preload += '${5:+ --require $5}'
        script_preload += '${4:+ --require $4}'
        browser_env = f'DYN_CONTROLS_OUT="${{5:+{OUT}/controls-$1}}" '
        script_browser_env = f'DYN_CONTROLS_OUT="${{4:+{OUT}/controls-$1}}" '
    # TURBO_ENV_MODE: Turborepo's strict env mode passes its tasks NODE_OPTIONS but not the DYN_ variables.
    # NX_*: disable Nx daemon, cloud, and replay cache so Nx/Lerna 6+ test runs execute live under the recorder.

    def function(name: str, env: str, command: str) -> list[str]:  # run number, folder, then command or manager and script
        return [f"{name}() {{", "  start=$(date +%s)",
                f'  ( cd "/work/$2" && {env} DYN_OUT={OUT}/observed-$1-%p.json'
                f' exec timeout -k 30 {LIMIT} {command} )'
                f" > {OUT}/tests-$1.log 2>&1",
                '  echo "DAODAN-DYNAMIC $1 exit $? $(( $(date +%s) - start ))"', "}"]

    def invoke(number: int, run: dict) -> str:
        at = f"{number} {shlex.quote(run['root'])}"
        manager = module_runtime.package_manager(run.get("scope", {}))
        controls = f" {IN}/{PLAYWRIGHT_CONTROLS.name}" if run["runner"] == "playwright" else ""
        if run["runner"] == "bun":
            argv = run["argv"] if run.get("script") else [manager, "run", _script(run)]
            return f"bun_run {at} {shlex.quote('exec ' + shlex.join(argv))}"
        if run.get("script"):
            prefix = "CI=true " if run["runner"] == "nx" else ""
            return f"script {at} {shlex.quote(prefix + 'exec ' + shlex.join(run['argv']))}{controls}"
        return f"run {at} {manager} {shlex.quote(_script(run))}{controls}"

    def watched(number: int, run: dict) -> list[str]:
        line = preparation.node.prefix(run.get("scope", {})) + invoke(number, run)
        return ([tool_progress.watch(number), line, tool_progress.UNWATCH] if run["runner"] in tool_progress.NODE_RUNNERS
                else [line])

    execute = ["set -u", module_runtime.CPUS_LINE, f"mkdir -p {OUT}", tool_progress.FUNCTIONS,
               f"export DYN_ROOT=/work DYN_BABEL={CORE} TURBO_ENV_MODE=loose TURBO_FORCE=true TURBO_TELEMETRY_DISABLED=1"
               f" NX_DAEMON=false NX_NO_CLOUD=true NX_SKIP_NX_CACHE=true DYN_TEST_INSPECTOR={int(open_inspector)}",
               *function("run", f'{browser_env}NODE_OPTIONS="{preload}"', '"$3" run "$4"'),
               # an arbitrary command, its words quoted as one line by Daodan
               *(function("script", f'{script_browser_env}NODE_OPTIONS="{script_preload}"', 'sh -c "$3"')
                  if any(run.get("script") and run["runner"] != "bun" for run in runs) else ()),
                *(function("bun_run", "", f'sh {IN}/{BUN_LAUNCHER.name} sh -c "$3"') if bun_needed else ()),
                *(line for number, run in enumerate(runs)
                  for line in ["(", *preparation.node.module_lines(run), *watched(number, run), ")"])]
    return "\n".join([*prepare, "exit 0"]) + "\n", "\n".join([*execute, "exit 0"]) + "\n", chains


def _observations(folder: Path, run: int | None = None) -> list[dict]:
    """The observation files in `folder` (one per process and thread, `observed-<run>-<pid>-<thread>.json`; of
    one run or of all), each as the recorder wrote it. The project's processes write in that folder too, so a file
    is untrusted (`dynamic.recorded`): what is not as the recorder writes it (a file, a site, a name) is left out."""
    found = []
    for path in sorted(Path(folder).glob(f"observed-{'*' if run is None else run}-*.json")):
        try:
            data = dynamic.decoded(dynamic.recorded(path))
        except (OSError, ValueError):
            continue  # a process killed while it wrote: its file is no observation
        if not isinstance(data, dict):
            continue
        sites, unobserved = data.get("sites"), data.get("unobserved")
        found.append({**data, **{runtime: data[runtime] if isinstance(data.get(runtime), str) else None
                                 for runtime in ("node", "bun")},
                      "sites": [site for site in sites if _formed(site)] if isinstance(sites, list) else [],
                      "unobserved": [rel for rel in unobserved if isinstance(rel, str)
                                     ] if isinstance(unobserved, list) else []})
    return found


def _formed(site) -> bool:
    """Whether a site of a recorder's file is the contract's (`dynamic.well_formed`) once read: the recorder
    writes no role, and a project callee it could not place has neither column nor type (`_callee`)."""
    return isinstance(site, dict) and isinstance(site.get("callees"), list) and dynamic.well_formed(
        {**site, "role": "call", "callees": [{"type": "function", **callee} if isinstance(callee, dict) else callee
                                              for callee in site["callees"]]})


def _callee(callee: dict, node: str | None, bun: str | None = None) -> dict:
    """A callee as the join reads it: a project one with its declaration's `column` (None where the recorder
    could not place it) and `type`, the runtime's at the version of the engine that ran, a mock marked."""
    if callee["kind"] == "project":
        return {"column": None, "type": "function", **callee}
    if callee["kind"] in ("runtime", "native"):
        if bun:
            return {**callee, "package": "bun", "version": bun}
        return {**callee, "version": node}
    return {**callee, "mock": True} if callee.get("module") in MOCKS else callee


CONTROL_FAMILY = "node"


def control_sites(control: dict) -> list[dict]:
    node = control.get("server_node")
    return [{**site, "role": "call", "callees": [_callee(callee, node) for callee in site["callees"]]}
            for site in control.get("server_sites") or () if _formed(site)]


def sites(folder: Path, run: int | None = None) -> list[dict]:
    """The sites of the observation files in `folder` (`_observations`), each site once with every callee a
    process saw there. Every site of the recorder is a call: a call or a `new`."""
    merged: dict = {}
    for data in _observations(folder, run):
        for site in data.get("sites") or ():
            key = (site["file"], site["line"], site["column"], site["name"])
            entry = merged.setdefault(key, {**site, "role": "call", "callees": {}})
            for callee in (_callee(callee, data["node"], data["bun"]) for callee in site["callees"]):
                entry["callees"][json.dumps(callee, sort_keys=True)] = callee
    return [{**entry, "callees": list(entry["callees"].values())} for _key, entry in sorted(merged.items())]


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


def controls(folder: Path, number: int) -> tuple[dict, list[dict]]:
    """Read only the DOM recorder's opaque, document-local observations. Pages and project processes are
    untrusted: no project-provided string other than two event types and an opaque identifier is returned."""
    documents, problems = {}, set()
    known = {"invalid_report", "page_unreadable", "context_unavailable", "reader_unavailable",
             "unfinished_document", "report_limit", "teardown_timeout"}
    for path in sorted(folder.glob(f"controls-{number}-*-*.json")):
        try:
            value = dynamic.decoded(dynamic.recorded(path))
        except (OSError, UnicodeError, ValueError):
            problems.add("invalid_report")
            continue
        if not isinstance(value, dict) or not isinstance(value.get("documents"), list):
            problems.add("invalid_report")
            continue
        reported = value.get("gaps", [])
        if isinstance(reported, list):
            problems.update(code if isinstance(code, str) and code in known else "invalid_report" for code in reported)
        else:
            problems.add("invalid_report")
        for item in value["documents"]:
            identity = item.get("document") if isinstance(item, dict) else None
            if (not isinstance(identity, str) or len(identity) != 32 or set(identity) - set("0123456789abcdef")
                    or identity in documents):
                problems.add("invalid_report")
                continue
            if not all(isinstance(item.get(key), list) for key in ("observed", "pending")):
                problems.add("invalid_report")
                continue
            doc = {"document": identity}
            for key in ("observed", "pending"):
                rows = []
                for row in item[key]:
                    if (isinstance(row, dict) and row.get("event") in ("click", "change") and
                            all(type(row.get(field)) is int and 0 < row[field] < 2**53 for field in ("control", "state"))):
                        rows.append({field: row[field] for field in ("control", "event", "state")})
                    else:
                        problems.add("invalid_report")
                doc[key] = rows
            documents[identity] = doc
    gaps = []
    if not documents:
        gaps.append({"kind": "ui_controls_unobserved", "detail": "the Playwright run yielded no observed browser document"})
    if problems:
        gaps.append({"kind": "ui_controls_partial", "detail": "incomplete browser control observations: " +
                     ", ".join(sorted(problems))})
    status = "unobserved" if not documents else "partial" if problems else "observed"
    return {"status": status, "documents": [documents[key] for key in sorted(documents)]}, gaps


def _outcome(run: dict, mark: str, log: str, observations: list[dict], processes: int, ended: str) \
        -> tuple[dict, list[dict]]:
    """One run's entry and its gaps, from the mark its script printed, its tests' log and what it recorded."""
    entry = {key: run[key] for key in ("root", "runner", "declared_in")}
    code, _, seconds = mark.partition(" ")
    entry.update(state="not_started", exit_code=int(code) if code.isdigit() else None,
                 seconds=int(seconds) if seconds.isdigit() else None, processes=processes)
    tail = " | ".join(line.strip() for line in log.strip().splitlines()[-8:])[-600:]
    error = next((line.strip() for line in log.splitlines() if ERROR.match(line)), None)
    if error and error not in tail:  # the cause, above a summary that fills the tail
        tail = f"{error[:300]} ... {tail}"
    recorded = sum(len(data.get("sites") or ()) for data in observations)

    def gap(kind: str, detail: str, **more) -> dict:
        return {"kind": kind, "path": run["root"], **more, "detail": detail}

    command = f"{_command(run)} in {run['root']}"
    if entry["exit_code"] is None:
        return entry, [gap("tests_not_started", f"{command}: the run ended before the tests' exit ({ended})")]
    prefix = "DAODAN-BUN-UNOBSERVED "
    warnings = ({line.removeprefix(prefix) for line in log.splitlines() if line.startswith(prefix)}
                if run["runner"] == "bun" else set())
    gaps = [gap("not_observed", f"{command}: {detail}; the Bun recorder was skipped")
            for reason, detail in BUN_UNOBSERVED.items() if reason in warnings]
    inspector = {reason for data in observations if isinstance(data.get("inspectorGaps"), list)
                 for reason in data["inspectorGaps"] if isinstance(reason, str)}
    inspector &= BUN_INSPECTOR_GAPS.keys()
    if inspector:
        entry["inspector_gaps"] = sorted(inspector)
        gaps.extend(gap("bun_inspection_incomplete", f"{command}: {detail}; some calls were not placed", reason=reason)
                    for reason, detail in BUN_INSPECTOR_GAPS.items() if reason in inspector)
    stop = dynamic.stopped(entry["exit_code"], entry["seconds"], LIMIT)
    if stop == "timeout":
        entry["state"] = "timeout"
        gaps.append(gap("tests_timeout", f"{command} did not end in {LIMIT} s: what ran until then is observed"))
    elif stop == "killed":
        entry["state"] = "killed"
        gaps.append(gap("tests_killed", f"{command} was killed after {entry['seconds']} s, as a process is when the "
                                        f"container's memory limit is reached: what ran until then is observed: "
                                        f"{tail}"))
    elif entry["exit_code"] == 0 or recorded:
        entry["state"] = "ran"
        if entry["exit_code"]:
            gaps.append(gap("tests_failed", f"{command} exited with code {code}: some tests failed, and a test "
                                            f"that fails may stop before its calls: {tail}"))
        elif not recorded and NO_TESTS.search(log):
            entry["state"] = "no_tests"
            gaps.append(gap("no_tests", f"{command} found no test to run: {tail}"))
        elif not recorded and not gaps:
            cause = UNREACHED.get(run["runner"], "the script sets NODE_OPTIONS itself, or starts another engine")
            gaps.append(gap("nothing_recorded",
                            f"{command} ({run['runner']}) ended and the recorder saw no call and no file of the "
                            f"project run: the tests ran in processes the recorder's preload does not reach ({cause})",
                            runner=run["runner"]))
    else:
        gaps.append(gap("tests_not_started", f"{command} exited with code {code} and recorded no call: {tail}"))
    killed = sum(data.get("final") is False for data in observations)  # its last write was one while it ran
    if killed:
        gaps.append(gap("processes_killed",
                        f"{command}: {killed} process{'es' if killed > 1 else ''} of the run ended with no exit "
                        "handler (a SIGKILL, as Playwright stops its webServer, or a crash): what each ran after "
                        "its last write is not recorded",
                        processes=killed))
    unobserved = sorted({rel for data in observations for rel in data.get("unobserved") or ()})
    if unobserved:
        gaps.append(gap("not_observed",
                        f"{command}: {len(unobserved)} files of the project ran unrecorded (printed by another "
                        f"tool with no source map inline, or loaded where the recorder has no hook): "
                        f"{', '.join(unobserved[:5])}", files=len(unobserved), examples=unobserved[:5]))
    refused = UNREACHABLE.findall(log)
    if refused:
        addresses = collections.Counter(address for address in refused if address)
        where = addresses.most_common(3)
        gaps.append(gap("services_unreachable",
                        f"{command}: {len(refused)} lines of its log report a refused connection or an unreachable "
                        "host" + (f" ({', '.join(f'{address} ×{count}' for address, count in where)})" if where else "")
                        + ": the tests run behind the run's proxy and with only the services the project's CI declares",
                        addresses=dict(addresses.most_common())))
    return entry, gaps


def observe(project: Path, planned: ObservationPlan, out_dir: Path, engine=None) -> Observation | ObservationFailure:
    """The planned runs in one container run over a copy of `project`, read back from `out_dir`:
    `{state, sites, runs, gaps}`, `state` `ran`, `gap` (no container: `cause`, `remedy`) or `failed` (the
    preparation or the engine failed: `cause`, `remedy`, and nothing of the run is kept)."""
    project, out_dir = Path(project).resolve(), Path(out_dir)
    shutil.rmtree(out_dir / Path(OUT).name, ignore_errors=True)  # a former run's outputs are not this one's
    for phase in ("prepare", "execute"):
        (out_dir / f"{phase}.log").unlink(missing_ok=True)
    free = container.free_memory()
    fits = container.allocation(project, free, container.WORKER)
    unrun = list(planned.get("unrun") or ())
    if free is not None and free < fits[1]:
        return {"state": "gap", "cause": f"{free / 2**30:.1f} GB of memory free; one process of the tests under the "
                                         f"recorder has a {fits[1] / 2**30:.1f} GB budget", "remedy": "close programs to "
                                         "free memory", "sites": [], "runs": [], "gaps": unrun}
    cpus, memory = fits
    from daodan.core import node_preparation
    roots: dict[str, set[str]] = {}
    for run in planned["runs"]:
        tools = roots.setdefault(posixpath.normpath(run["root"] or "."), set())
        if run["runner"] == "bun":
            tools.add("bun")
    restored = preparation.node.prepared_roots(project, planned.get("roots") or (), planned.get("refused") or (),
                                              runtime_roots=roots, toolchains=planned.get("toolchains") or ())
    scopes = restored.get("runtime", {}).get("scopes", {})
    runs = [{**run, "scope": scopes.get(posixpath.normpath(run["root"] or "."), {})} for run in planned["runs"]]
    _, corepack = preparation.corepack_prepare({"apps": runs}, scopes)
    restore_lines, shared = node_preparation.options(restored, (),
                                                  (planned.get("declared") or {}).get("hosts", ()))
    beside = container.BESIDE.get()
    # Service containers share the execution's loopback in a CI pod.
    prepare, execute, chains = scripts({**planned, "runs": runs}, [*restore_lines, *corepack],
                                       open_inspector=not (beside and beside[0]),
                                       runtime=restored.get("runtime"))

    def inputs() -> dict:
        return {f"{IN}/{RECORDER.name}": RECORDER, f"{IN}/{tool_progress.NODE_NAME}": tool_progress.NODE,
                **({f"{IN}/{path.name}": path for path in (BUN_RECORDER, BUN_LAUNCHER)}
                   if any(run["runner"] == "bun" for run in runs) else {}),
                **({f"{IN}/{path.name}": path for path in (PLAYWRIGHT_CONTROLS, CONTROL_READER, PLAYWRIGHT_PREPARE)}
                   if any(run["runner"] == "playwright" for run in runs) else {}),
                **{f"{IN}/{name}": preparation.fetched(url, digest, name)
                   for url, digest, name in (preparation.NODE, *chains["files"])}}

    status_lines: list[str] = []

    def read_status(log_text: str) -> None:
        status_lines.extend(line for line in log_text.splitlines()
                            if MARK.match(line) or line.startswith(module_runtime.CPUS_MARK + " "))

    browser_needed = any(run["runner"] == "playwright" for run in runs)
    with container.phase_reporting(container.phase_listener(), read_status=read_status):
        result = container.run_in_container(
            project, ["sh", "-c", execute], image=typescript.IMAGE, out_dir=out_dir, prepare=["sh", "-c", prepare],
            outputs=[OUT], **preparation.resources(preparation.node, shape=fits,
                                                   env={**preparation.ENV, "TERM": "dumb", "CI": "true"}),
            timeout=len(runs) * (LIMIT + 120), prepare_timeout=3600, engine=engine, inputs=inputs, **shared,
            keep_root=browser_needed,
            registries=tuple(dict.fromkeys([*preparation.NODE_REGISTRIES, *(BROWSER_HOSTS if browser_needed else ()),
                                            *restored["hosts"], *chains["hosts"],
                                            *(planned.get("declared") or {}).get("hosts", ())])))  # `dynamic.run`'s
    if result["state"] == "gap":
        return {"state": "gap", "cause": result["cause"], "remedy": result["remedy"], "sites": [], "runs": [],
                "gaps": unrun}
    prepared = _text(out_dir / "prepare.log")
    said = preparation.log_gaps(prepared)
    lifecycle = [gap for gap in restored["gaps"] if gap["kind"] == "lifecycle_scripts_not_run"]
    gaps = [*unrun, *chains["gaps"], *said, *lifecycle,
            *(result.get("gaps") or ())]  # and what the copy left out (`container.copy_perimeter`)
    if result["state"] == "failed":
        cause = result.get("cause") or "the container run failed"
        if any(gap.get("tool") == "@babel/core" for gap in said):
            cause = f"@babel/core {BABEL} could not be installed in the container (check the network): {cause}"
        return {"state": "failed", "cause": cause, "remedy": f"see prepare.log and execute.log in {out_dir}",
                "sites": [], "runs": [], "gaps": gaps}
    log = "\n".join(status_lines) if status_lines else _text(out_dir / "execute.log")
    if seen := module_runtime.cpus_seen(log):
        cpus = min(cpus, seen[0])
    marks = {int(number): rest.strip() for number, mark, rest in MARK.findall(log)
             if mark == "exit"}
    back, entries = out_dir / Path(OUT).name, []
    for number, run in enumerate(runs):
        entry, own = _outcome(run, marks.get(number, ""), _text(back / f"tests-{number}.log"),
                              _observations(back, number), len(list(back.glob(f"observed-{number}-*.json"))),
                              result["state"])
        if run["runner"] == "playwright":
            report, ui_gaps = controls(back, number)
            if f"DAODAN-BROWSER-UNAVAILABLE {number}" in prepared.splitlines():
                ui_gaps.append({"kind": "browser_unavailable", "detail": "Playwright could not prepare the "
                                "configured browsers in the container; see prepare.log"})
            # The tuples stay in the observer's output directory. Only counts go into the edge store,
            # which keeps the tests for each observed language, and into the runtime report.
            documents = report["documents"]
            entry["controls"] = {"status": report["status"], "documents": len(documents),
                                 "observed": sum(len(doc["observed"]) for doc in documents),
                                 "pending": sum(len(doc["pending"]) for doc in documents)}
            own.extend({**gap, "path": run.get("declared_in") or run["root"]} for gap in ui_gaps)
        entries.append({**entry, "cpus": cpus, "memory": memory})  # the shape it ran with (`shape`)
        gaps += own
    found = sites(back)
    unplaced = sum(1 for site in found for callee in site["callees"]
                   if callee["kind"] == "project" and callee["column"] is None)
    if unplaced:
        gaps.append({"kind": "callee_unplaced", "count": unplaced,
                     "detail": f"{unplaced} observed calls reach a project function the recorder could not place "
                               "in its source (the source map of the code that defines it leads to no function's "
                               "head in the file as written): the end is said without its declaration"})
    return {"state": "ran", "sites": found, "runs": entries, "gaps": gaps}
