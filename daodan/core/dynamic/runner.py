"""Reusable container process runner for Daodan dynamic runs (`builds`, `starts`, services, and pilots).

Handles the generic container lifecycle extracted from `daodan.core.dynamic.app`:
- runtime family resolution (`node`, `cargo`, `go`, `dotnet`, `python`, `gradle`, `maven`, `ant`, `cmake`, the task
  runners `make`, `mise`, `just`, `task`, `image`)
- toolchain and dependency restoration scripts (`prepare`)
- optional BuildKit rootless image builds and pod service specs (`container.build_image`, `container.beside`)
- process start, port/address readiness wait, and clean process-group shutdown via `app.cjs`
- structured log mark and outcome parsing (`build_failed`, `app_not_started`, `not_ready`,
  `port_not_declared`, `app_not_stopped`, `ready`).

Free of Playwright, Chromium, and UI surface classification logic so non-UI services and future
surface pilots reuse the exact same container execution engine.
"""
from __future__ import annotations

from collections.abc import Callable, Sequence
import contextlib
import json
import posixpath
import shlex
import shutil
from pathlib import Path

from daodan.core.analysis_services import StageResult

from daodan import secrets
from daodan.core import container
from daodan.core import preparation
from daodan.core.preparation import node_runtime, pkgconfig
from daodan.core.preparation.base import OUT, folder
from daodan.core.dynamic import module_runtime

DRIVER = Path(__file__).with_name("app.cjs").resolve()
WINDOW_PROBE = Path(__file__).with_name("window_probe.py").resolve()
WINDOW_READER = Path(__file__).with_name("window_reader.py").resolve()
WINDOW_TK = Path(__file__).with_name("window_tk.py").resolve()
IN, T = preparation.IN, preparation.T
PY_SITE = f"{T}/py-site"
READY = 90
SERVE = 1500  # seconds a served process app waits for its visit behind ZAP, which ends it sooner (`passive_run`)
CPUS_ENV = preparation.CPUS_ENV
BUILD = 900
TOOLCHAINS = preparation.NODE_TOOLCHAINS
NODE_PROGRAMS = preparation.NODE_PROGRAMS
COREPACK = preparation.COREPACK_MANAGERS
MISE = preparation.MISE_RUNNERS
JVM = preparation.JVM_PROGRAMS
TASK_RUNNERS = ("make", "mise", "just", "task", "tox")  # a start or build of a task runner's node: the family is the runner
FAMILIES = ("node", "cargo", "go", "dotnet", "python", "gradle", "maven", "ant", "sbt", "cmake", "meson", "autotools",
            "bazel", "zig", "clojure", *TASK_RUNNERS, "image")
TOOL_VERSIONS = preparation.TOOL_VERSIONS
MISE_ENV = preparation.MISE_ENV
NX_ENV = preparation.NX_ENV
TURBO_ENV = preparation.TURBO_ENV
COMPILE = preparation.JVM_COMPILE


def automatic() -> tuple[int, int]:
    """The default the plan shows before the user overrides this machine's memory budget."""
    return container.granted(container.WORKER)


def shape(project: Path) -> tuple[int, int]:
    """Same project budget for builds, tests and starts as for the observers."""
    return container.granted(container.WORKER, project)


def memory(project: Path) -> int:
    """The memory limit, in bytes, of a container that builds an image or runs a stage's tests of `project`
    (`shape`)."""
    return shape(project)[1]


def family(entry: dict, record: dict) -> str | None:
    """Resolve the restore family (`FAMILIES`) for a start or build entry, or None when unsupported."""
    if entry.get("image"):
        return "image"
    for name, technology in preparation.TECHNOLOGIES.items():
        if (found := preparation.base.family_of(name, technology, entry, record, FAMILIES)) is not None:
            return found
    for technology in preparation.TECHNOLOGIES.values():
        if (found := preparation.base.fallback_family(technology, entry, record)) is not None:
            return found
    return None


def by_window(one: dict) -> bool:
    """Whether `one` is ready when it shows a window, not when a port answers (`waitWindow` in `app.cjs`, with
    `WINDOW_PROBE`): an app on the desktop surface."""
    return one.get("surface") == "desktop"


def unprepared(entry: dict, toolchains: list[dict], kind: str | None) -> str | None:
    """Return why `entry`'s runner has no container preparation, or None when supported."""
    if kind not in FAMILIES:
        return "the exploration has no preparation for it"
    for technology in preparation.TECHNOLOGIES.values():
        if (why := preparation.base.unprepared_reason(technology, entry, toolchains)) is not None:
            return why
    return None


jvm_build = preparation.jvm_build
crates_root = preparation.crates_root


def stated_toolchains(record: dict, one: dict) -> list[dict]:
    """Toolchains declared in `record` for `one` across registered technology specialists."""
    found: list[dict] = []
    for technology in preparation.TECHNOLOGIES.values():
        for item in preparation.base.stated_toolchains(technology, record, one):
            if item not in found:
                found.append(item)
    required = _required_tools({"apps": [one]}) - {*TOOLCHAINS, "rust"}
    for name in tuple(required):
        required.update(getattr(preparation.TECHNOLOGIES.get(name), "PROJECT_MANAGERS", ()))
    root = posixpath.normpath(one.get("root") or ".")
    for item in preparation.base.nearest_toolchains(record.get("toolchains") or (), root, required):
        if item not in found:
            found.append(item)
    return found


def beside(
    record: dict,
    apps: list[dict],
    project: Path | str | None = None,
    choices: list[dict] | None = None,
) -> dict:
    """Resolve CI services, environment variables, and pre-steps running beside `apps`."""
    from daodan.core import commands, container, dynamic
    if not apps:
        return {"services": [], "env": {}, "steps": [], "paths": {}, "gaps": []}
    folders = {dynamic.slot(one)[0] for one in apps}
    try:
        tracked = container.tracked(Path(project)) if project is not None else {}
    except (container.Gap, OSError):
        tracked = {}
    all_user = commands.env_values(str(Path(project).resolve())) if project is not None else {}
    plans = dynamic.service_plans(record, folders)
    return _beside(record, apps, project, choices, plans, tracked, all_user)


def _beside(record, apps, project, choices, plans, tracked, all_user):
    """Share inventory reads across starts. Resolve each folder's setup before comparing contexts."""
    from daodan.core import commands, dynamic

    folders = {dynamic.slot(one)[0] for one in apps}
    restricted = [c for c in choices or () if dynamic.slot(c)[0] in folders and dynamic.private_choice(c)]
    private = [c for c in restricted if c.get("kind") == "starts"]
    checks = {(dynamic.slot(suite), suite["path"]) for one in apps for suite in one.get("verify") or ()}
    blocked = next((c for c in restricted if c.get("kind") == "tests" and c.get("source")
                    and (dynamic.slot(c), c.get("declared_in") or dynamic.slot(c)[0]) in checks), None)
    if len(apps) > 1 and (private or blocked or len(folders) > 1):
        # A shell subscope cannot isolate a file or revoke access from a background process.
        separate = [_beside(record, [one], project, choices, plans, tracked, all_user) for one in apps]
        gaps = [gap for config in separate for gap in config.pop("gaps")]
        if not (private or blocked) and all(config == separate[0] for config in separate[1:]):
            return {**separate[0], "gaps": gaps}
        return {"per_app": separate, "gaps": gaps}
    if blocked:
        return {"gaps": [], "unavailable": f"{blocked['root']}: pre-start verification cannot isolate private "
                f"settings for {blocked.get('declared_in') or blocked['runner']}",
                "remedy": "run the selected suite separately and start without shared verification"}
    ran = {item.get("tests") for item in record.get("ci_steps") or ()}
    declared = plans[dynamic.slot(apps[0])[0]]
    stepped = dynamic.ci_steps(
        record,
        [test for test in record.get("tests") or () if test.get("declared_in") in ran
         and posixpath.normpath(test.get("root") or ".") in folders],
    )
    if project is None and choices is None:
        return {
            "services": declared["services"],
            "env": declared["env"],
            "steps": stepped["steps"],
            "paths": declared["paths"],
            "gaps": [*declared["gaps"], *stepped["gaps"]],
        }
    env: dict[str, str] = {}
    dotenv_env: list[tuple[str, str]] = []
    file_env: dict[str, list[str]] = {}
    user_vars: list[tuple[str, str]] = []
    chosen_steps: list[dict] = []
    explicit_steps = False
    for one in apps:
        root = posixpath.normpath(one["root"] or ".")
        c = dynamic._slot_choice(choices, "starts", root)
        if private and (len(private) != 1 or c != private[0] or not dynamic._same(
                c, {**one, "root": root, "kind": "starts", "source": dynamic.source(one)})):
            return {"gaps": [], "unavailable": f"{root}: the start no longer matches the private environment selection"}
        uvals = all_user.get(commands.env_slot_key("starts", root)) or {}
        bundle = dynamic.variables_of(record, project, "starts", root, choice=c, user_values=uvals, tracked=tracked)
        stepped["gaps"].extend(gap for gap in bundle.get("gaps", ()) if gap not in stepped["gaps"])
        resolved = dynamic.resolve_env(bundle, record, uvals)
        env.update(resolved["env"])
        file_env.update(resolved.get("file_env", {}))
        for pair in resolved["dotenv_env"]:
            if pair not in dotenv_env:
                dotenv_env.append(pair)
        for var_name in sorted(resolved["secret_env"]):
            if (root, var_name) not in user_vars:
                user_vars.append((root, var_name))
        if c and "ci_steps" in c:
            explicit_steps = True
        elif one.get("verify") and choices:
            # A selected suite may require an extra installation before verification in the same container.
            paths = {suite["path"] for suite in one["verify"]}
            selected = {path for choice in choices if choice.get("kind") == "tests" and choice.get("source")
                        and choice.get("root") == root and choice.get("declared_in") in paths
                        for path in choice.get("ci_steps") or ()}
            roots = dynamic._test_roots(record)
            for step in record.get("ci_steps") or ():
                if step.get("optional") and dynamic.offers_step(step, root, roots) and step["declared_in"] in selected:
                    resolved["steps"].append(dynamic._runnable_step(step))
        for st in resolved["steps"]:
            if st not in chosen_steps:
                chosen_steps.append(st)
    out = {
        "services": declared["services"],
        "env": env,
        "steps": chosen_steps if explicit_steps else (chosen_steps or stepped["steps"]),
        "paths": declared["paths"],
        "gaps": [*declared["gaps"], *stepped["gaps"]],
        "dotenv_env": dotenv_env,
        **({"file_env": file_env} if file_env else {}),
    }
    if user_vars:
        out["user_vars"] = user_vars
    return out


def command_text(entry: dict) -> str:
    """Format `entry`'s command (`argv`) as a shell-escaped line, or an `image:` descriptor."""
    if entry.get("argv"):
        return shlex.join(entry["argv"])
    image = entry.get("image") or {}
    if image.get("compose_service"):
        return f"image:{image['compose_service']}"
    return f"image:{image.get('dockerfile') or entry.get('declared_in') or 'Dockerfile'}"


def _exec_command(entry: dict) -> str:
    """Format `entry`'s command for container execution, letting its specialist inject offline runtime flags."""
    if (argv := preparation.base.rewrite_argv(preparation.TECHNOLOGIES.values(), entry)) is not None:
        return shlex.join(argv)
    return command_text(entry)


def _required_tools(planned: dict) -> set[str]:
    """Only runtimes for commands in this run. Node and Bun normally resolve per directory."""
    apps = planned.get("apps") or ()
    required = {name for name, technology in preparation.TECHNOLOGIES.items()
                if name in preparation.MISE_HOSTS and any(technology.used(one) for one in apps)}
    if required & {"ant", "sbt", "clojure"}:
        required.add("java")
    if "meson" in required:
        required.add("ninja")
    for name in ("uv", "poetry"):
        if any(preparation.base.runs(one, name) for one in apps):
            required.add(name)
    if "node_toolchains" in planned:
        required.discard("node")
    else:
        required.update(name for name in ("bun", "npm") if any(preparation.base.runs(one, name) for one in apps))
    return required


def chains(planned: dict, project_tools=()) -> dict:
    return preparation.toolchains([
        item for item in planned.get("toolchains") or ()
        if ("node_toolchains" not in planned or item.get("tool") not in TOOLCHAINS
            or any(one.get("family") == "mise" for one in planned["apps"]))
    ], required=_required_tools(planned).union(project_tools), bundled={"go": preparation.NEEDS["go"]["version"]})


managers = preparation.corepack_managers
packaged = preparation.packaged


def restored(project: Path, planned: dict) -> dict:
    """Aggregate tool setups, dependency restores, hosts, paths, Daodan's own input files, and JVM build scripts across
    `TECHNOLOGIES`."""
    stated = preparation.mised_tools(planned.get("toolchains") or (), required=_required_tools(planned))
    needs: set[str] = set()
    project_tools: set[str] = set()
    extra_setup: list[str] = []
    extra_files: list[tuple] = []
    extra_inputs: dict[str, Path] = {}
    lines: list[str] = []
    extra_hosts: list[str] = []
    module_setup: dict[str, list[str]] = {}
    checks: dict[str, str] = {}
    interpreters: dict[str, str] = {}
    steps = (planned.get("beside") or {}).get("steps") or []
    gaps: list[dict] = []
    jvm_scripts: list[str] = []
    jvm_files: list[tuple] = []
    builds: list[tuple[str, str]] = []
    extra_env: dict[str, str] = {}
    keep_root = False
    for name, technology in preparation.TECHNOLOGIES.items():
        part = preparation.base.plan_technology(
            name, technology, project, planned, mised=stated, restore_fn=preparation.restore
        )
        needs.update(part.get("needs", ()))
        project_tools.update(part.get("project_tools", ()))
        extra_setup.extend(part.get("setup", ()))
        extra_files.extend(part.get("files", ()))
        extra_inputs.update(part.get("inputs") or {})
        lines.extend(part.get("lines", ()))
        extra_hosts.extend(part.get("hosts", ()))
        for root, script in part.get("module_setup", {}).items():
            module_setup.setdefault(root, []).append(script)
        checks.update(part.get("checks") or {})
        interpreters.update(part.get("interpreters") or {})
        if part and steps and (bind := getattr(technology, "install_steps", None)):
            steps = bind(steps, part.get("interpreters") or {})
        gaps.extend(part.get("gaps", ()))
        jvm_scripts.extend(part.get("jvm", ()))
        jvm_files.extend(part.get("jvm_files", ()))
        builds.extend(part.get("builds", ()))
        extra_env.update(part.get("env") or {})
        keep_root = keep_root or bool(part.get("keep_root", False))
    tools = preparation.setup(needs)
    return {
        "project_tools": sorted(project_tools),
        "setup": [*tools["lines"], *extra_setup],
        "files": [*tools["files"], *extra_files],
        "inputs": extra_inputs,
        "lines": lines,
        "hosts": (*tools["hosts"], *extra_hosts),
        "module_setup": module_setup,
        "checks": checks,
        "interpreters": interpreters,
        "steps": steps,
        "gaps": gaps,
        "jvm": jvm_scripts,
        "jvm_files": jvm_files,
        "builds": builds,
        **({"env": extra_env} if extra_env else {}),
        **({"keep_root": True} if keep_root else {}),
    }


jdk_major = preparation.build_jdk_major
jvm_prepared = preparation.jvm_prepared
jvm_started = preparation.jvm_started


def build_scripts(
    planned: dict,
    restores: list[str],
    own: dict | None = None,
    *,
    extra_prepare: Sequence[str] = (),
    extra_after_prepare: Sequence[str] = (),
    extra_execute: Sequence[str] = (),
    per_process: Callable[[int, int, dict, dict], dict] | None = None,
) -> tuple[str, str]:
    """Generate container `(prepare, execute)` shell scripts for `planned['apps']`.

    Defaults to `app.cjs` (`DRIVER`) with zero browser or UI assumptions. Callers can inject
    optional `extra_prepare`, `extra_after_prepare`, `extra_execute`, and `per_process(idx, number, one, own)`
    overrides (keys: `driver`, `more`, `pre_lines`, `app_env`, `extra_timeout`).
    """
    own = own or {"setup": [], "lines": [], "jvm": []}
    tc = chains(planned, own.get("project_tools", ()))
    runtime = own.get("node") or {}
    scopes = runtime.get("scopes") or {}
    mgrs, corepack = preparation.corepack_prepare(planned, scopes)
    after_prepare = [line for technology in preparation.TECHNOLOGIES.values()
                     for line in preparation.base.after_prepare_lines(technology, planned["apps"], own)]

    prepare = [
        "set -u", f'mkdir -p {T}/bin "$HOME"', pkgconfig.SETUP, "echo 'DAODAN-PREPARE toolchains'",
        *preparation.setup(["node"])["lines"], *own["setup"],
        *tc["lines"], *runtime.get("lines", ()), *extra_prepare, "cd /work || exit 70",
        *(["echo 'DAODAN-PREPARE dependencies'"] if restores or corepack or own["lines"] else []),
        *restores, *corepack, *own["lines"],
        *(["echo 'DAODAN-PREPARE jvm'"] if own["jvm"] else []), *own["jvm"], *after_prepare, *extra_after_prepare,
    ]
    technologies = [line for technology in preparation.TECHNOLOGIES.values()
                    for line in preparation.base.execute_lines(technology, planned["apps"])]
    execute = [
        "set -u", f"mkdir -p {OUT}", *([preparation.COREPACK] if mgrs else []),
        *extra_execute, *technologies,
        module_runtime.MEMORY_FUNCTION, module_runtime.memory_line(None, "begin"),
        module_runtime.CPUS_LINE,
    ]
    # A passive process app is served once more after the execution, by this same script in a phase of its own with
    # `DAODAN_SERVE=<n>` (`passive_run`): there it runs its module's lines, its build and its start alone.
    served_any = any(one.get("passive") and not one.get("image") for one in planned["apps"])
    for idx, one in enumerate(planned["apps"]):
        number = one.get("_index", idx)
        cwd = folder(one["root"])
        scope = scopes.get(posixpath.normpath(one["root"] or "."), {})
        node_env = node_runtime.prefix(scope) if _node_app(one) else ""
        serving = bool(one.get("passive") and not one.get("image"))
        if served_any:
            execute.append('if [ -z "${DAODAN_SERVE:-}" ]' + (f' || [ "$DAODAN_SERVE" = {number} ]' if serving else "")
                           + "; then")
        execute.append("(")  # module-specific overrides expire with the module, including Next's CI setting
        execute.extend(own.get("module_setup", {}).get(one["root"], ()))
        for technology in preparation.TECHNOLOGIES.values():
            execute.extend(preparation.base.module_lines(technology, one))
        execute.append("s=$(date +%s); c=0")
        verify = "verify" in one and planned.get("_phase") != "start"
        requirements = [
            item
            for name, technology in (preparation.TECHNOLOGIES.items() if verify else ())
            for item in preparation.base.verify_checks(technology, one, name, own)
            if item
        ]
        if requirements:
            check = " && ".join(requirements)
            execute += [
                f"if ! ( cd {cwd} && {check} ); then",
                f"  echo 'DAODAN-ENVIRONMENT {number} failed'; c=1",
                f"else echo 'DAODAN-ENVIRONMENT {number} passed'",
                "fi",
            ]
        if one.get("build") and not one.get("image") and planned.get("_phase") != "start":
            command = f"{node_env}timeout -k 30 {BUILD} {_exec_command(one['build'])}"
            if "jvm" in one and posixpath.basename(one["build"]["runner"]) in JVM:
                command = jvm_started(one["jvm"], f"cd {cwd} && {command}")
            execute += [
                'if [ "$c" = 0 ]; then',
                f"echo 'DAODAN-MODULE {number} build -'",
                f"( cd {cwd} && {command} ) > {OUT}/build-{number}.log 2>&1; c=$?",
                module_runtime.memory_line(number, "build"),
                f'echo "DAODAN-APP {number} build $c $(( $(date +%s) - s ))"',
                "fi",
            ]
        port = one.get("port") or "-"
        spec = per_process(idx, number, one, own) if per_process else {}
        driver = spec.get("driver", DRIVER)
        more = spec.get("more", "")
        app_env = spec.get("app_env", "")
        extra_timeout = int(spec.get("extra_timeout", 0))
        if planned.get("_phase") != "checks":
            execute.extend(spec.get("pre_lines") or ())
        ready = READY + (BUILD if one.get("pilot") == "tauri" else 0)
        cmd_word = "--pod" if one.get("image") else _exec_command(one)
        http_probe = "DAODAN_VERIFY_HTTP=1 " if "verify" in one and one.get("surface") == "web" else ""
        window_probe = "DAODAN_READY_WINDOW=1 " if by_window(one) else ""
        screen = preparation.base.command_prefix(preparation.TECHNOLOGIES.values(), one)
        line = (
            f"{node_env}{app_env}{http_probe}{window_probe}timeout -k 30 {extra_timeout + ready + 60}"
            f" {screen}{T}/node/bin/node"
            f" {IN}/{driver.name} {OUT} {number} {cwd} {port} {ready} {shlex.quote(cmd_word)}{more}"
            f" > {OUT}/driver-{number}.log 2>&1"
        )
        if one.get("passive"):  # its visit runs after the execution, behind ZAP, in a phase of its own (`passive_run`)
            line = f"echo 'DAODAN-PASSIVE {number}'"
        started = jvm_started(one["jvm"], line, number=number if verify else None) if "jvm" in one else line
        if serving:  # the start alone, by `app.cjs`, which prints `DAODAN-READY <port> <marks>` and waits for the visit
            served = (f"{node_env}{app_env}{http_probe}DAODAN_SERVE_SECONDS={SERVE}"
                      f" timeout -k 30 {SERVE + ready + 60} {screen}{T}/node/bin/node"
                      f" {IN}/{DRIVER.name} {OUT} {number} {cwd} {port} {ready} {shlex.quote(cmd_word)}"
                      f" 2> {OUT}/driver-{number}.log")
            if "jvm" in one:
                served = jvm_started(one["jvm"], served)
            started = f'if [ -n "${{DAODAN_SERVE:-}}" ]; then {served}; else {started}; fi'
        if verify:
            wrap = (lambda cmd: jvm_started(one["jvm"], cmd)) if "jvm" in one else None
            for technology in preparation.TECHNOLOGIES.values():
                execute.extend(preparation.base.version_lines(technology, one, number, own))
            execute += ['if [ "$c" = 0 ]' + (' && [ -z "${DAODAN_SERVE:-}" ]' if serving else "") + "; then",
                        *module_runtime.test_lines(one, number, scope, OUT, wrap=wrap), "  :",
                        "fi", f'if [ "$c" = 0 ]; then echo "DAODAN-MODULE {number} start -"; fi']
        if planned.get("_phase") == "checks":
            # One selected module per private run. Its exit status gates delivery in the next container.
            execute += ['exit "$c"', ")", "exit $?"]
            if served_any:
                execute.append("fi")
            continue
        execute += [
            'if [ "$c" = 0 ]; then',
            f"  {started}",
            f'  echo "DAODAN-APP {number} exit $? $(( $(date +%s) - s ))"',
            f"  {module_runtime.memory_line(number, 'start')}",
            "fi",
            ")",
            *(["fi"] if served_any else []),
        ]
    return "\n".join([*prepare, "exit 0"]) + "\n", "\n".join([*execute, "exit 0"]) + "\n"


_node_app = preparation.is_node_app


def memory_gap(one: dict, step: str, path: str, limit: int, log: str, cpus: tuple[int, int] | None = None) -> dict:
    """The gap of a step of `one` during which the kernel killed a process at the container's memory limit
    (`module_runtime.memory_kills`): the cause in place of the step's exit code, with what raises the limit. Where
    the machine shows more CPUs than the step was given (`module_runtime.cpus_seen`), both numbers: a tool that
    counts the machine's starts more workers than the limit holds."""
    root = one["root"] or "."
    more = (f"; the step had {cpus[0]} of the {cpus[1]} CPUs this machine shows, and a tool that counts the "
            "machine's starts more workers than this memory holds") if cpus and cpus[1] > cpus[0] else ""
    return {"kind": "memory_limit_reached", "path": path,
            "detail": f"{root}: the kernel killed a process of the {step} at the container's memory limit "
                      f"({limit / 2**30:g} GB); see {log}{more}",
            "remedy": "give the project's containers more memory, or free some on this machine, then run the "
                      "commands again"}


# The driver's record of one start (`app.cjs`), as `outcome` reads it. The project's processes share the output
# folder, so the file is checked before use: a wrong type is no record, never an exception of the whole step.
RECORD = {
    "type": "object", "required": ["state"],
    "properties": {
        "state": {"type": "string"}, "tail": {"type": "string"}, "detail": {"type": "string"},
        "address": {"type": ["string", "null"]}, "port": {"type": ["integer", "null"]},
        "port_source": {"type": "string"}, "exit": {"type": ["integer", "null"]}, "signal": {"type": ["string", "null"]},
        "seconds": {"type": "number"}, "stopped": {"type": "string"}, "window": {"type": "object"},
        "left": {"type": "array", "items": {"type": "string"}}, "between_error": {"type": "string"},
        "unverified_listener": {"type": "boolean"},
        "probe": {"type": "object", "required": ["status", "path"], "additionalProperties": False,
                  "properties": {"status": {"type": "integer", "minimum": 100, "maximum": 599},
                                 "path": {"type": "string", "const": "/"}}},
    },
    "if": {"properties": {"state": {"const": "port_in_use"}}},
    "then": {"required": ["port"], "properties": {"port": {"type": "integer"}}},
}


def checked_json(path: Path, schema: dict):
    """The JSON value of `path` when it meets `schema` (`jsonschema`, Draft 2020-12), else None. Too deep a value
    raises `RecursionError` in the parser or the validator: none either."""
    from jsonschema import Draft202012Validator
    try:
        found = json.loads(path.read_text(encoding="utf-8"))
        if schema is RECORD and isinstance(found, dict):
            # A short private value can match a digit in a port, duration, exit code or HTTP status.
            def hidden(value):
                return isinstance(value, str) and "[" in value and ":" in value and "]" in value

            for key in ("port", "seconds", "exit"):
                value = found.get(key)
                if hidden(value):
                    del found[key]
            if hidden(found.get("unverified_listener")):
                found["unverified_listener"] = True
            probe = found.get("probe")
            if isinstance(probe, dict) and probe.keys() == {"status", "path"} and any(map(hidden, probe.values())):
                del found["probe"]
                found["probe_withheld"] = True
        return found if Draft202012Validator(schema).is_valid(found) else None
    except (OSError, ValueError, RecursionError):
        return None


def module_voices(one: dict, number: int, environment: str | None, exec_marks: dict, checked: list[dict],
                  killed: set, entry: dict, gaps: list[dict]) -> list[dict]:
    """The report of a module voice by voice (`module_runtime.voices`), from what the execute script printed;
    `environment` is how its environment check ended, None for a module no technology checks: `not_run`."""
    planned = [{"voice": "environment", "state": environment or "not_run",
                "gap": "module_environment_failed" if environment == "failed" else None}]
    if one.get("build") and not one.get("image"):
        built = exec_marks.get((number, "build"))
        planned.append({"voice": "build", "state": "not_run" if built is None else "passed" if built == "0" else "failed",
                        "exit_code": int(built) if built and built.isdigit() else None,
                        "gap": None if built in (None, "0") else "memory_limit_reached"
                        if (number, "build", None) in killed else "build_failed"})
    for index, test in enumerate(checked):
        failed = test["state"] == "failed"
        planned.append({"voice": f"test:{index}", "path": test["path"], "state": test["state"],
                        "exit_code": test.get("exit"),
                        "gap": "no_tests" if test["state"] == "no_tests" else None if not failed
                        else "module_test_unresolved" if not one["verify"][index].get("argv")
                        else "memory_limit_reached" if (number, "test", index) in killed else "module_test_failed"})
    started = entry["state"] in module_runtime.STARTED
    own = next((gap["kind"] for gap in gaps if gap.get("path") == one["declared_in"]
                and gap["kind"] not in ("module_environment_failed", "build_failed")), None)
    planned.append({"voice": "start", "state": "passed" if started else "failed",
                    "exit_code": None if started else entry.get("exit"), "gap": None if started else own})
    return module_runtime.voices(planned)


def voice_log(voice: str, number: int) -> str | None:
    """Per-module logs only. The environment check shares execute.log across modules. A start without an
    app log still has its gap's detail. The app log can include CLI usage truncated from that detail."""
    kind, _, index = voice.partition(":")
    return {"build": f"build-{number}.log", "test": f"verify-{number}-{index}.log",
            "start": f"app-{number}.log"}.get(kind)


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def marks(log: str) -> dict[tuple[int, str], str]:
    """Parse `DAODAN-APP <index> build|exit <code> <seconds>` markers from `execute.log`."""
    found: dict[tuple[int, str], str] = {}
    for line in log.splitlines():
        parts = line.split()
        if (len(parts) == 5 and parts[0] == "DAODAN-APP" and parts[1].isdigit() and parts[2] in ("build", "exit")
                and parts[3].isdigit() and len(parts[3]) <= 3):
            found[(int(parts[1]), parts[2])] = parts[3]
    return found


def tail(text: str) -> str:
    return " | ".join(line.strip() for line in text.strip().splitlines()[-8:])[-600:]


def outcome(
    one: dict,
    number: int,
    built: str | None,
    ended: str,
    back: Path,
    *,
    driver_exit: str | None = None,
    extra_outcome: Callable[[dict, int, dict, Path], tuple[dict, list[dict]]] | None = None,
) -> tuple[dict, list[dict]]:
    """Build one process's outcome entry and gaps from its build mark and `app-<n>.json`."""
    entry = {key: one[key] for key in ("root", "mode", "declared_in")}
    command = f"{command_text(one)} in {one['root']}"

    def gap(kind: str, detail: str) -> list[dict]:
        return [{"kind": kind, "path": one["declared_in"], "detail": detail}]

    if built not in (None, "0"):
        return {**entry, "state": "not_started"}, gap(
            "build_failed",
            f"{command_text(one['build'])} in {one['root']} exited with code {built}: "
            f"{tail(read_text(back / f'build-{number}.log'))}",
        )
    found = checked_json(back / f"app-{number}.json", RECORD)
    if found is None:
        if driver_exit == "124":
            ended = "driver timeout, exit 124"
        elif driver_exit:
            ended = f"driver exit {driver_exit}"
        return {**entry, "state": "not_started"}, gap(
            "app_not_started",
            f"{command}: the driver wrote nothing ({ended}): {tail(read_text(back / f'driver-{number}.log'))}",
        )
    state, log_tail = found.get("state"), found.get("tail") or ""
    if found.get("probe") and not found.get("unverified_listener"):
        entry["probe"] = found["probe"]
    if len(log_tail) > 1000:
        log_tail = log_tail[:400] + " | " + log_tail[-600:]
    if state == "not_launched":
        detail = " | ".join(filter(None, (found.get("detail"), log_tail)))
        return {**entry, "state": "not_started"}, gap("app_not_started", f"{command} opened no window: {detail}")
    if state == "display_failed":
        return {**entry, "state": "not_started"}, gap("display_failed", f"{command}: {found.get('detail')}")
    if state == "port_in_use":
        return {**entry, "state": "not_started"}, gap("app_port_in_use", f"{command}: port {found['port']} already answers")
    left = found.get("left") or []
    gaps = gap("app_not_stopped", f"{command}: {len(left)} outlived the stop: {'; '.join(left)}") if left else []
    if found.get("probe_withheld"):
        gaps += gap("output_withheld", "The HTTP probe was withheld to protect private settings.")
    # An explicit UI, a pod or a listener must satisfy its own readiness check even after a clean exit.
    target = (one.get("requires_http") or one.get("port") or one.get("image") or found.get("port")
              or found.get("address") or one.get("surface") in ("desktop", "webview"))
    if not target:
        if state == "exited" and found.get("exit") == 0 and not found.get("signal"):
            entry.update(state="completed", exit=0)
        elif state == "no_address" and found.get("stopped") in ("term", "kill"):
            entry.update(state="running")
        if "state" in entry:
            entry.update(seconds=found.get("seconds"), stopped=found.get("stopped"))
            return entry, gaps
    if state == "exited":
        why = (
            f"exited with code {found.get('exit')}" if found.get("exit") is not None
            else f"was ended by {found.get('signal')}"
        )
        # The exit code goes to the start's voice too (`module_voices`), as a build's and a test's do.
        ended = {"exit": found["exit"]} if found.get("exit") is not None else {}
        return {**entry, "state": "not_started", **ended}, gap(
            "app_not_started", f"{command} {why} before readiness was confirmed: {log_tail}"
        )
    if state == "not_ready":
        port = found.get("port") or one.get("port")
        probe = {key: found[key] for key in ("address", "port_source") if found.get(key)}
        if found.get("unverified_listener"):
            return {**entry, "state": "not_started", "port": port}, gap(
                "not_ready", f"{command}: could not verify that port {port} belongs to a process of the start"
            )
        return {**entry, "state": "not_started", "port": port, **probe}, gap(
            "not_ready", f"{command}: readiness check failed on port {port} after {READY} s: {log_tail}"
        )
    if state == "no_address":
        return {**entry, "state": "not_started"}, gap(
            "port_not_declared",
            f"{command}: no local address could be established in {READY} s: {log_tail}",
        )
    if state != "ready":
        return {**entry, "state": "not_started"}, gap("app_not_started", f"{command}: unknown driver state {state!r}")
    entry.update(
        state="ready", address=found.get("address"), port=found.get("port"),
        seconds=found.get("seconds"), stopped=found.get("stopped"),
    )
    if found.get("port_source"):
        entry["port_source"] = found["port_source"]
    if found.get("window"):
        entry["window"] = found["window"]
    if extra_outcome is not None:
        extra_fields, extra_gaps = extra_outcome(one, number, found, back)
        entry.update(extra_fields)
        gaps += extra_gaps
    return entry, gaps


def examples(project: Path, apps: list[dict]) -> list[tuple[str, str]]:
    """Git-tracked example environment files (`secrets.is_env_example`) in the folders of `apps`, passed to
    `container.run_in_container`."""
    from daodan.core import secret_mask
    tracked = container.tracked(project)
    folders = {"" if one["root"] == "." else one["root"] for one in apps}
    return [
        ("*", path) for path in sorted(tracked)
        if posixpath.dirname(path) in folders and secret_mask.example_text(project, path) is not None
    ]


def bound_files(spec: dict) -> list[list[str]]:
    """The project's files a Compose service mounts, `[source, target]`: none of the host's."""
    binds = [(str(b), *str(b).split(":")[:2]) for b in spec.get("binds") or ()]
    return [
        [posixpath.normpath(src), dst] for _, src, dst in binds
        if src and not posixpath.isabs(src) and src.split("/")[0] != ".."
    ]


def stopped_whole(root: str, cause: str = "") -> str:
    """How the run of several starts says that the separate run of one of them stopped whole."""
    return f"{root}: {cause}"


def image_stopped(one: dict, cause: str) -> str:
    """How a run says that the container of an image start did not become ready."""
    return f"{command_text(one)} in {one['root']} did not start: {cause}"


def missing_value(root: str, name: str) -> str:
    """How a run says it stopped for a variable the person chose to supply and did not."""
    return f"{root}: missing selected value for {name}"


def image_service(
    number: int,
    one: dict,
    tag: str,
    port: int,
    beside_env: dict,
    sibling_names: list[str],
) -> dict:
    """Create a `container.beside` service spec for a BuildKit-built project image: it starts after its siblings
    with the conditions Compose's `depends_on` gives (`after`), else once each is healthy."""
    from daodan.core.dynamic import _healthcheck

    spec = one["image"]
    after = spec.get("after") or {name: "service_healthy" for name in sibling_names}
    ep = spec.get("entrypoint")
    ep_list = [str(w) for w in ep] if isinstance(ep, list) else [str(ep)] if ep else []
    cmd = spec.get("command")
    cmd_list = [str(w) for w in cmd] if isinstance(cmd, list) else shlex.split(str(cmd)) if cmd else []
    files = bound_files(spec)
    return {
        "name": f"daodan-app-{number}",
        **({"aliases": [spec["compose_service"]]} if spec.get("compose_service") else {}),
        "image": tag,
        "local_image": True,
        "proxied": True,
        "host": "localhost",
        "env": {**(spec.get("env") or {}), **beside_env},
        "args": [*_healthcheck(spec.get("healthcheck")), *(("--entrypoint", ep_list[0]) if ep_list else ())],
        "command": [*ep_list[1:], *cmd_list],
        "wait": "ports",
        "ports": [str(port)],
        "wait_seconds": READY,
        **({"after": after} if after else {}),
        **({"optional_after": spec["optional_after"]} if spec.get("optional_after") else {}),
        **({"files": files} if files else {}),
        **({"dotenv": dict(spec["dotenv"])} if spec.get("dotenv") else {}),
    }


def merge_services(base: list[dict], extra: list[dict]) -> list[dict]:
    """Merge pod service specs by name, accumulating aliases when a service name repeats."""
    merged = list(base)
    by_name = {svc["name"]: idx for idx, svc in enumerate(merged)}
    for svc in extra:
        if svc["name"] in by_name:
            idx = by_name[svc["name"]]
            existing = merged[idx]
            aliases = list(dict.fromkeys([*(existing.get("aliases") or ()), *(svc.get("aliases") or ()), svc["name"]]))
            merged[idx] = {**existing, "aliases": aliases}
        else:
            by_name[svc["name"]] = len(merged)
            merged.append(svc)
    return merged


def _build_images(
    project: Path,
    planned: dict,
    out_dir: Path,
    beside_cfg: dict,
    eng,
    built_images: list[tuple[str, str | None]],
) -> tuple[dict[int, tuple[dict, list[dict]]], list[dict], list[dict], dict[str, str], list[dict], dict | None]:
    from daodan.core.dynamic import services as plan_services
    # A Compose service selected for exploration may also be another app's dependency or a CI service.
    selected = {}
    pre_outcomes: dict[int, tuple[dict, list[dict]]] = {}
    build_gaps: list[dict] = []
    extra_services: list[dict] = list(beside_cfg.get("services") or ())
    extra_paths: dict[str, str] = {}
    runnable: list[dict] = []

    for number, one in enumerate(planned["apps"]):
        if not one.get("image"):
            runnable.append({**one, "_index": number})
            continue
        if one.get("verify"):  # the image runs no test of the module: it starts without them (`run_processes`)
            one = {**one, "verify": [], "_unverified": one["verify"]}
        img_spec = one["image"]
        df_rel = img_spec.get("dockerfile") or one.get("declared_in") or "Dockerfile"
        built = container.build_image(
            project, img_spec, out_dir=out_dir, engine=eng, timeout=BUILD,
            memory=memory(project), memory_exact=True, keep_engine=True, log_name=f"build-{number}.log",
        )
        build_gaps += list(built.get("gaps") or ())
        if built["state"] == "gap":
            return pre_outcomes, build_gaps, extra_services, extra_paths, runnable, built
        if img_spec.get("compose_service"):
            selected[img_spec["compose_file"], img_spec["compose_service"]] = (built.get("image"), None)
        entry_base = {key: one[key] for key in ("root", "mode", "declared_in")}
        if built["state"] != "built":
            if built.get("asked"):
                pre_outcomes[number] = ({**entry_base, "state": "not_started"}, [])
            else:
                line = built.get("line")
                where = f"{df_rel}:{line}" if line else df_rel
                cause = built.get("cause") or "image build failed"
                pre_outcomes[number] = ({**entry_base, "state": "not_started"}, [{
                    "kind": "image_build_failed", "path": df_rel,
                    **({"line": line} if line is not None else {}),
                    "detail": f"{where}: image build failed: {cause}",
                }])
            continue
        tag = built["image"]
        built_images.append((tag, built.get("registry_entry")))
        port = one.get("port") or (built["exposed_ports"][0] if built.get("exposed_ports") else None)
        if not port:
            pre_outcomes[number] = ({**entry_base, "state": "not_started"}, [{
                "kind": "image_port_missing", "path": one["declared_in"],
                "detail": (
                    f"{one['declared_in']} ({df_rel}) declares no port (no Compose ports, no Dockerfile "
                    "EXPOSE): set a port for it in the App or expose one to explore it"
                ),
            }])
            continue
        sibling_names: list[str] = []
        if img_spec.get("services"):
            sib = plan_services({"services": img_spec["services"]})
            build_gaps += list(sib["gaps"])
            for raw_sib in img_spec["services"]:
                extra_paths.setdefault(raw_sib["name"], raw_sib["declared_in"])
            extra_services = merge_services(extra_services, sib["services"])
            sibling_names = [s["name"] for s in sib["services"]]
        app_svc = image_service(number, one, tag, int(port), beside_cfg.get("env") or {}, sibling_names)
        if img_spec.get("compose_service"):
            selected[img_spec["compose_file"], img_spec["compose_service"]] = (tag, app_svc["name"])
        extra_services.append(app_svc)
        runnable.append({**one, "_index": number, "port": int(port), "_service": app_svc["name"]})

    services = []
    for service in extra_services:
        build = service.get("build") or {}
        key = (build.get("compose_file"), build.get("compose_service"))
        if key in selected:
            tag, primary = selected[key]
            if primary or not tag:
                continue  # already present under its Compose alias, or the build failed
            # A worker with no port can still satisfy depends_on.
            service = {**service, "image": tag, "local_image": True}
        services.append(service)
    return pre_outcomes, build_gaps, services, extra_paths, runnable, None


STAGE_RUNNER = "buildkit"  # the `tests` entries of a stage a CI step builds by name (`premap/dockerfile.py`)


def stage_entries(record: dict) -> list[dict]:
    return [test for test in record.get("tests") or () if test.get("runner") == STAGE_RUNNER and test.get("image")]
STAGE_LIMIT = 3600  # the seconds one stage may take: it runs tests, which have the observers' limit (`clang.LIMIT`)


def stage_tests(project: Path, record: dict, out_dir: Path, engine=None) -> StageResult:
    """Each `tests` entry of `record` whose runner is `STAGE_RUNNER`: the stage the CI builds by name, built as it does
    (`container.build_image`: BuildKit rootless, its Dockerfile, context, arguments and `--target`), the image then
    removed; its RUN instructions are the step's check, which no recorder enters. `{runs, gaps}`, a run `{root,
    runner, declared_in, dockerfile, target, state}`: `passed` where the build ended, `failed` with the instruction that
    failed (`line`, a `tests_failed` gap naming it), `not_started` where it did not start (an approval asked for)."""
    runs, gaps = [], []
    entries = stage_entries(record)
    if not entries:
        return {"runs": runs, "gaps": gaps}
    with container.lease(engine) as found:
        for number, test in enumerate(entries):
            spec = test["image"]
            run = {"root": test["root"], "runner": STAGE_RUNNER, "declared_in": test.get("declared_in"),
                   "dockerfile": spec["dockerfile"], "target": spec.get("target")}
            built = container.build_image(project, spec, out_dir=Path(out_dir) / f"stage-{number}", engine=found,
                                          timeout=STAGE_LIMIT, memory=memory(project), memory_exact=True,
                                          keep_engine=True)
            gaps += list(built.get("gaps") or ())
            if built["state"] == "built":
                container.remove_image(found, built["image"], built.get("registry_entry"))
                runs.append({**run, "state": "passed"})
                continue
            line = built.get("line")
            where = f"{spec['dockerfile']}:{line}" if line else spec["dockerfile"]
            if built["state"] == "gap" or built.get("asked"):
                runs.append({**run, "state": "not_started"})
                if built["state"] == "gap":
                    gaps.append({"kind": "tests_not_started", "path": where,
                                 "detail": f"{where} (stage {spec.get('target')}): {built.get('cause')}"})
                continue
            runs.append({**run, "state": "failed", **({"line": line} if line is not None else {})})
            gaps.append({"kind": "tests_failed", "path": where,
                         "detail": f"{where}: the stage {spec.get('target')} that {test.get('declared_in')} builds "
                                   f"failed: {built.get('cause') or 'image build failed'}"})
    return {"runs": runs, "gaps": gaps}


def run_processes(
    project: Path,
    planned: dict,
    out_dir: Path,
    engine=None,
    *,
    script_builder: Callable[[dict, list[str], dict], tuple[str, str]] | None = None,
    run_options: Callable[[dict], dict] | None = None,
    extra_outcome: Callable[[dict, int, dict, Path, dict], tuple[dict, list[dict]]] | None = None,
    service_label: str = "the app",
    report=None,
) -> dict:
    """Run processes together unless a private environment requires separate disposable copies."""
    from daodan.core import node_preparation
    from daodan.core.dynamic import APP, _service_gaps, _step_gaps

    project, out_dir = Path(project).resolve(), Path(out_dir)
    shutil.rmtree(out_dir / Path(OUT).name, ignore_errors=True)
    shutil.rmtree(out_dir / "checks", ignore_errors=True)
    for phase in ("prepare", "execute"):
        (out_dir / f"{phase}.log").unlink(missing_ok=True)
    for old in out_dir.glob("build-*.log"):
        old.unlink(missing_ok=True)
    for old in out_dir.glob("served-*"):  # a served app's folder an interrupted run left (`passive_run`)
        shutil.rmtree(old, ignore_errors=True)
    unrun = list(planned.get("gaps") or ())
    if not planned["apps"]:
        return {"state": "ran", "apps": [], "gaps": unrun}

    beside_cfg = planned.get("beside") or {}
    if separate := beside_cfg.get("per_app"):
        entries = []
        for number, (one, config) in enumerate(zip(planned["apps"], separate, strict=True)):
            part = {**planned, "apps": [one], "beside": config, "gaps": []}
            result = run_processes(project, part, out_dir / f"module-{number}", engine, script_builder=script_builder,
                                   run_options=run_options, extra_outcome=extra_outcome, service_label=service_label,
                                   report=report)
            unrun.extend(result["gaps"])
            if result["state"] == "ran":
                entries.extend(result["apps"])
            else:
                entries.append({key: one[key] for key in ("root", "mode", "declared_in")} | {"state": "not_started"})
                unrun.append({"kind": "app_not_started", "path": one["declared_in"],
                              "detail": stopped_whole(one["root"], result["cause"]), "remedy": result["remedy"]})
        return {"state": "ran", "apps": entries, "gaps": unrun}
    if beside_cfg.get("unavailable"):
        return {"state": "gap", "cause": beside_cfg["unavailable"],
                "remedy": beside_cfg.get("remedy", "select the command again"),
                "apps": [], "gaps": unrun}
    has_images = any(one.get("image") for one in planned["apps"])
    built_images: list[tuple[str, str | None]] = []
    pre_outcomes: dict[int, tuple[dict, list[dict]]] = {}
    build_gaps: list[dict] = []
    all_services: list[dict] = list(beside_cfg.get("services") or ())
    extra_paths: dict[str, str] = {}
    runnable_apps: list[dict] = []
    eng = engine

    with contextlib.ExitStack() as stack:
        if has_images:
            try:
                eng = stack.enter_context(container.lease(engine))
            except container.Gap as gap:
                return {"state": "gap", "cause": gap.cause, "remedy": gap.remedy, "apps": [], "gaps": unrun}

            def _cleanup_built() -> None:
                for tag, reg in built_images:
                    try:
                        container.remove_image(eng, tag, reg)
                    except (OSError, RuntimeError):
                        pass

            stack.callback(_cleanup_built)
            pre_outcomes, build_gaps, all_services, extra_paths, runnable_apps, gap_res = _build_images(
                project, planned, out_dir, beside_cfg, eng, built_images
            )
            if gap_res is not None:
                return {
                    "state": "gap", "cause": gap_res["cause"], "remedy": gap_res["remedy"],
                    "apps": [], "gaps": [*unrun, *build_gaps],
                }
        else:
            runnable_apps = list(planned["apps"])

        if not runnable_apps:
            ordered_apps, ordered_gaps = [], [*unrun, *build_gaps]
            for number in range(len(planned["apps"])):
                entry, own_gaps = pre_outcomes[number]
                ordered_apps.append(entry)
                ordered_gaps += own_gaps
            return {"state": "ran", "apps": ordered_apps, "gaps": ordered_gaps}

        run_plan = {**planned, "apps": runnable_apps} if has_images else planned
        if "dotenv_env" in beside_cfg:
            dotenv_env = [tuple(pair) for pair in beside_cfg["dotenv_env"]]
        elif beside_cfg.get("env"):
            dotenv_env = []
        else:
            dotenv_env = examples(project, runnable_apps)

        secret_env: dict[str, str] = {}
        if beside_cfg.get("user_vars"):
            from daodan.core import commands
            all_user = commands.env_values(str(project))
            for root, var_name in beside_cfg["user_vars"]:
                val = (all_user.get(commands.env_slot_key("starts", root)) or {}).get(var_name)
                if val is None:
                    return {"state": "gap", "cause": missing_value(root, var_name),
                            "remedy": "supply the value or change the selection", "apps": [], "gaps": unrun}
                secret_env[var_name] = val

        node_roots: dict[str, set[str]] = {}
        for one in runnable_apps:
            if _node_app(one):
                tools = node_roots.setdefault(posixpath.normpath(one["root"] or "."), set())
                tools.update(name for name in (*MISE, "npm") if preparation.base.runs(one, name))
        scoped = "node_toolchains" in run_plan and bool(node_roots)
        restored_node = preparation.node_prepared_roots(
            project,
            run_plan.get("roots") or (),
            run_plan.get("refused") or (),
            runtime_roots=node_roots if scoped else None,
            toolchains=run_plan.get("node_toolchains") or (),
        )
        restore_lines, shared = node_preparation.options(
            restored_node, () if scoped else run_plan.get("toolchains") or (), (), steps=beside_cfg.get("steps"))
        others = restored(project, run_plan)
        runtime = restored_node.get("runtime") or {}
        others["node"] = runtime
        others["steps"] = node_runtime.scoped_steps(others["steps"], runtime.get("scopes") or {})
        if report:
            for one in runnable_apps:
                root = posixpath.normpath(one["root"] or ".")
                scope = runtime.get("scopes", {}).get(root, {})
                jdk = (one.get("jvm") or {}).get("jdk")
                requirements = [
                    *scope.get("declared", ()),
                    *([{"tool": "pnpm", **scope["pnpm"]}] if scope.get("pnpm") else []),
                    *([jdk] if jdk else []),
                ]
                report("plan", root=root,  # the data alone: the interface has the words (`module_runtime.Progress`)
                       technologies=one.get("technologies") or [one.get("family", one["runner"])],
                       toolchains=requirements, services=[service["name"] for service in beside_cfg.get("services", ())],
                       dependency_manager=scope.get("manager"), tests=[test["path"] for test in one.get("verify", ())])
        make_scripts = script_builder or build_scripts
        file_env = beside_cfg.get("file_env")
        private = bool(file_env or secret_env or any(not secrets.is_env_example(p) for _, p in dotenv_env))
        before_start = None
        if private:
            run_plan = {**run_plan, "_private": True}
            if len(runnable_apps) != 1:
                return {"state": "gap", "cause": "private environment shared by multiple starts",
                        "remedy": "choose each start separately", "apps": [], "gaps": unrun}
            one = runnable_apps[0]
            if not one.get("image") and (one.get("build") or "verify" in one):
                _, checks = make_scripts({**run_plan, "_phase": "checks"}, restore_lines, others)
                before_start = ["sh", "-c", checks]
                run_plan = {**run_plan, "_phase": "start"}
        prepare, execute = make_scripts(run_plan, restore_lines, others)
        tc = chains(run_plan, others.get("project_tools", ()))
        opts = run_options(run_plan) if run_options else {}
        extra_inputs_fn = opts.get("inputs")
        extra_env = {**(others.get("env") or {}), **(opts.get("env") or {})}
        extra_registries = tuple(opts.get("registries") or ())
        extra_timeout = int(opts.get("extra_timeout", 0))
        keep_root = bool(opts.get("keep_root", False)) or bool(others.get("keep_root", False))

        def inputs() -> dict:
            base = {
                f"{IN}/{DRIVER.name}": DRIVER,
                **({f"{IN}/{file.name}": file for file in (WINDOW_PROBE, WINDOW_READER, WINDOW_TK)}
                   if any(by_window(one) for one in run_plan["apps"]) else {}),
                **(extra_inputs_fn() if callable(extra_inputs_fn) else (extra_inputs_fn or {})),
                **{f"{IN}/{name}": file for name, file in (others.get("inputs") or {}).items()},
                **{
                    path: file for root, tool in others["builds"]
                    for path, file in preparation.jvm_builders(project / root, tool).items()
                },
                **{
                    f"{IN}/{name}": preparation.fetched(url, digest, name)
                    for url, digest, name in dict.fromkeys((
                        preparation.NODE, *tc["files"], *others["files"], *others["jvm_files"], *runtime.get("files", ())
                    ))
                },
            }
            return base

        all_paths = {**(beside_cfg.get("paths") or {}), **extra_paths}
        progress = module_runtime.Progress(runnable_apps, report) if report else None
        cpus, limit = shape(project)
        experts = [expert for expert in preparation.TECHNOLOGIES.values()
                   if any(expert.used(one) for one in runnable_apps)]
        status = []

        def read_status(log: str) -> None:
            # Read only our bounded status markers before a private digit obscures a test or module index.
            status.extend(line for line in log.splitlines() if module_runtime.module_mark(line)
                          or module_runtime.environment_mark(line) or marks(line))

        said = None

        def start() -> dict:
            nonlocal said
            status.clear()
            with container.phase_reporting(progress, read_status=read_status), \
                    container.beside(all_services, beside_cfg.get("env") or {}, others["steps"]) as said:
                return container.run_in_container(
                    project, ["sh", "-c", execute], image=preparation.IMAGE, out_dir=out_dir,
                    prepare=["sh", "-c", prepare],
                    outputs=opts.get("outputs", [OUT]),
                    replay_execution=opts.get("replay_execution", True),
                    **({"after_execute": opts["after_execute"]} if opts.get("after_execute") else {}),
                    **({"in_pod": True} if opts.get("in_pod") else {}),
                    **preparation.resources(*experts, shape=(cpus, limit),
                                            env={**preparation.ENV, "TERM": "dumb", "CI": "true", **extra_env}),
                    timeout=(len(runnable_apps) * (BUILD + READY + extra_timeout + 300)
                             + sum(len(one.get("verify", ())) for one in runnable_apps) * (module_runtime.TEST_TIMEOUT + 30)),
                    prepare_timeout=3600,
                    engine=eng,
                    inputs=inputs,
                    keep_root=keep_root,
                    dotenv_env=dotenv_env,
                    **({"file_env": file_env} if file_env else {}),
                    **({"before_start": before_start} if before_start else {}),
                    **({"app_service": runnable_apps[0]["_service"]} if private and has_images else {}),
                    **({"keep_engine": True} if has_images else {}),
                    **({"secret_env": secret_env} if secret_env else {}),
                    **shared,
                    **({"pids": preparation.JVM_PIDS} if others["jvm"] else {}),
                    registries=tuple(dict.fromkeys([
                        *preparation.NODE_REGISTRIES,
                        *extra_registries,
                        *restored_node["hosts"],
                        *tc["hosts"],
                        *runtime.get("hosts", ()),
                        *(container.REGISTRIES if others["lines"] else ()),
                        *others["hosts"],
                        *(host for _, manager in managers(run_plan) for host in preparation.RESTORES[manager]["hosts"]),
                    ])),
                )

        def stopped() -> bool:
            if not opts.get("replay_execution", True):
                return False
            log = "\n".join(status) if status else read_text(out_dir / "execute.log")
            return any(code != "0" for (_, step), code in marks(log).items() if step == "build") or any(
                test["state"] == "failed" for idx, one in enumerate(runnable_apps)
                for test in module_runtime.results(log, one.get("_index", idx), one.get("verify", [])))

        result = start()
        package_gaps = pkgconfig.gaps(out_dir / Path(OUT).name) if result["state"] == "done" and stopped() else []
        if result["state"] == "gap":
            return {
                "state": "gap", "cause": result["cause"], "remedy": result["remedy"],
                "apps": [], "gaps": [*unrun, *build_gaps],
            }
        prepared_log = read_text(out_dir / "prepare.log")
        gaps = [
            *unrun, *build_gaps, *tc["gaps"], *others["gaps"], *runtime.get("gaps", ()), *restored_node["gaps"],
            *preparation.log_gaps(prepared_log), *(result.get("gaps") or ()), *package_gaps,
        ]
        if result.get("asked") and not any(gap.get("kind") == "approval_required" for gap in gaps):
            from daodan.core import egress
            gaps += egress.approval_gap(result["asked"], "ran")
        if result["state"] == "failed":
            return {
                "state": "failed",
                "cause": result.get("cause") or "the container run failed",
                "remedy": f"see prepare.log and execute.log in {out_dir}",
                "apps": [],
                "gaps": gaps,
            }
        app_svc_names = {one["_service"] for one in runnable_apps if one.get("_service")}
        non_app_planned = [svc for svc in all_services if svc["name"] not in app_svc_names]
        non_app_started = [row for row in said.services if row.get("name") not in app_svc_names]
        if non_app_planned:
            gaps += _service_gaps(non_app_started, non_app_planned, all_paths, APP, service_label)
        gaps += _step_gaps(said.ci_steps, service_label)
        execute_log = (read_text(out_dir / "checks/execute.log") if before_start else "") + read_text(out_dir / "execute.log")
        status_log = "\n".join(status) if status else execute_log
        checked_environments = module_runtime.environments(status_log)
        failed_environments = {number for number, state in checked_environments.items() if state == "failed"}
        exec_marks = marks(status_log)
        killed, cpus_seen = module_runtime.memory_kills(execute_log), module_runtime.cpus_seen(execute_log)
        back = out_dir / Path(OUT).name
        checks_back = out_dir / "checks" / Path(OUT).name if before_start else back
        app_svc_rows = {row["name"]: row for row in said.services if row.get("name") in app_svc_names}
        ready_siblings = sorted({row["name"] for row in non_app_started if row.get("outcome") == "ready" and row.get("name")})
        run_ctx = {**run_plan, "_ready_siblings": ready_siblings}
        run_outcomes: dict[int, tuple[dict, list[dict]]] = {}
        bound_extra = (
            (lambda one, num, found, out_p: extra_outcome(one, num, found, out_p, run_ctx))
            if extra_outcome is not None else None
        )
        for idx, one in enumerate(runnable_apps):
            number = one.get("_index", idx)
            svc_row = app_svc_rows.get(one.get("_service", ""))
            checked = module_runtime.results(status_log, number, one.get("verify", []),
                                             lambda index: read_text(checks_back / f"verify-{number}-{index}.log"))
            if number in failed_environments:
                entry = {key: one[key] for key in ("root", "mode", "declared_in")} | {"state": "not_started"}
                own_gaps = [{"kind": "module_environment_failed", "path": one["declared_in"],
                             "detail": f"{one['root']}: the required tools or dependencies were not prepared; "
                                       "see prepare.log and node-restore.log"}]
            elif svc_row and svc_row.get("outcome") != "ready":
                entry = {key: one[key] for key in ("root", "mode", "declared_in")} | {"state": "not_started"}
                own_gaps = [{
                    "kind": "app_not_started",
                    "path": one["declared_in"],
                    "detail": image_stopped(one, svc_row.get("cause") or "failed"),
                }]
            else:
                entry, own_gaps = outcome(
                    one, number, exec_marks.get((number, "build")), result["state"],
                    checks_back if exec_marks.get((number, "build")) not in (None, "0") else back,
                    driver_exit=exec_marks.get((number, "exit")), extra_outcome=bound_extra,
                )
                step = "build" if exec_marks.get((number, "build")) not in (None, "0") else "start"
                if entry["state"] == "not_started" and (number, step, None) in killed:
                    log = f"build-{number}.log" if step == "build" else f"driver-{number}.log"
                    own_gaps = [memory_gap(one, step, one["declared_in"], limit, log, cpus_seen)]
            failed_tests = []  # each failed test's gap, before the start's: a failed test stops no start
            for index, test in enumerate(checked):
                if test["state"] != "failed":
                    continue
                log = f"verify-{number}-{index}.log"
                if not one["verify"][index].get("argv"):
                    failed_tests.append({"kind": "module_test_unresolved", "path": test["path"],
                                         "detail": f"{one['root']}: Daodan could not resolve the declared test command"})
                elif (number, "test", index) in killed:
                    failed_tests.append(memory_gap(one, "test", test["path"], limit, log, cpus_seen))
                elif test["exit"] == module_runtime.TIMED_OUT:
                    failed_tests.append({"kind": "module_test_failed", "path": test["path"],
                                         "detail": f"{one['root']}: the test did not end within "
                                                   f"{module_runtime.TEST_TIMEOUT} s; see {log}",
                                         "remedy": "choose a test command that ends (not a watch mode)"})
                else:
                    failed_tests.append({"kind": "module_test_failed", "path": test["path"],
                                         "detail": f"{one['root']}: the test exited with code {test['exit']}; "
                                                   f"see {log}"})
            own_gaps = [*failed_tests, *own_gaps]
            if "verify" in one:
                entry["tests"] = checked
                own_gaps += [{"kind": "no_tests", "path": test["path"],
                              "detail": f"{one['root']}: the test ran no test (exit {test['exit']}), so it verifies "
                                        f"nothing; see verify-{number}-{index}.log"}
                             for index, test in enumerate(checked) if test["state"] == "no_tests"]
                if entry["state"] in module_runtime.STARTED and any(test["state"] != "passed" for test in checked):
                    entry["state"] = "not_verified"  # it started: a test that failed has its own gap above
                    if any(test["state"] == "not_run" for test in checked):
                        own_gaps.append({"kind": "module_verification_incomplete", "path": one["declared_in"],
                                         "detail": f"{one['root']}: the launch did not record every required test "
                                                   "result"})
            if one.get("_unverified"):  # an image's module: its tests have no runner, and the start is tried
                checked = entry["tests"] = [{"path": test["path"], "state": "not_run"} for test in one["_unverified"]]
                own_gaps.append({"kind": "module_tests_need_image_runner", "path": one["declared_in"],
                                 "detail": f"{one['root']}: the selected image cannot run the module's required "
                                           "tests: it is started without them"})
                if entry["state"] == "ready":
                    entry["state"] = "not_verified"
            if "verify" in one:  # a module's run, with its environment check and its required tests
                entry["voices"] = module_voices(one, number, checked_environments.get(number), exec_marks, checked,
                                                killed, entry, own_gaps)
            versions = module_runtime.versions(execute_log, number)
            if versions:
                entry["versions"] = versions
            if report:
                report("result", root=one["root"] or ".", state=entry["state"], versions=versions)
            run_outcomes[number] = (entry, own_gaps)
        apps_out: list[dict] = []
        for number in range(len(planned["apps"])):
            entry, own_gaps = pre_outcomes[number] if number in pre_outcomes else run_outcomes[number]
            apps_out.append(entry)
            gaps += own_gaps
        return {"state": "ran", "apps": apps_out, "gaps": gaps}
