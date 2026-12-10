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

from daodan.core import preparation
from daodan.core.preparation.base import folder
from daodan.core.preparation import node_runtime
from daodan.core.dynamic import module_runtime
from daodan.core.dynamic import jvm as jvm_tests
from daodan.core.dynamic import rust
from daodan.core.indexers import clang as clang_index
from daodan.core.indexers import jvm
from daodan.core.indexers import typescript
from daodan.core.premap import command_nodes, jvm_files, make as premap_make

DRIVER = Path(__file__).with_name("app.cjs").resolve()
IN, T = preparation.IN, preparation.T
OUT = "/daodan/out"
PY_SITE = f"{T}/py-site"
READY = 90
BUILD = 900
MEMORY = 4 * 2**30
TOOLCHAINS = ("node", "bun")
NODE_PROGRAMS = ("node", "npm", "npx")
COREPACK = tuple(
    manager for manager, spec in preparation.RESTORES.items()
    if spec.get("before") == preparation.COREPACK
)
MISE = ("bun",)
JVM = {program: tool for tool, programs in jvm_tests.PROGRAMS.items() for program in programs}
TASK_RUNNERS = ("make", "mise", "just", "task", "tox")  # a start or build of a task runner's node: the family is the runner
FAMILIES = ("node", "cargo", "go", "dotnet", "python", "gradle", "maven", "ant", "sbt", "cmake", "meson", "autotools",
            "bazel", "zig", "clojure", *TASK_RUNNERS, "image")
# A `mise run <task>`'s execution: the toolchains the preparation installed (`toolchains()`, into `MISE_DATA_DIR`), the
# project's configuration trusted, and no install where the execution has no network (mise.jdx.dev/configuration).
TOOL_VERSIONS = ".tool-versions"  # asdf's file, which mise reads beside its own
MISE_ENV = (f"export MISE_DATA_DIR={T}/mise MISE_TRUSTED_CONFIG_PATHS=/work MISE_TASK_RUN_AUTO_INSTALL=false"
            " MISE_YES=1")
NX_ENV = "export NX_DAEMON=false NX_NO_CLOUD=true"
TURBO_ENV = "export TURBO_TELEMETRY_DISABLED=1"
SCREEN = {
    "packages": {
        "electron": ("libgtk-3-0t64", "libnss3", "libgbm1", "libasound2t64"),
        "tauri": (
            "libwebkit2gtk-4.1-dev", "build-essential", "curl", "wget", "file", "libxdo-dev",
            "libssl-dev", "libayatana-appindicator3-dev", "librsvg2-dev",
        ),
    },
    "display": ":99",
}
COMPILE = {"gradle": "gradle --no-daemon --console=plain classes", "maven": jvm_tests.COMPILE["maven"]}
OWN = ("cargo", "go", "dotnet")


def family(entry: dict, record: dict) -> str | None:
    """Resolve the restore family (`FAMILIES`) for a start or build entry, or None when unsupported."""
    if entry.get("image"):
        return "image"
    runner = entry["runner"]
    program = posixpath.basename(runner)
    if program in JVM:
        return JVM[program]
    if runner in ("ant", "sbt", "cmake", "meson", "autotools", "bazel", "zig", "clojure") or runner in TASK_RUNNERS:
        return runner
    if runner in NODE_PROGRAMS or runner in MISE:
        return "node"
    if runner in preparation.RESTORES:
        return preparation.RESTORES[runner].get("family", runner)
    from daodan.core import premap
    norm = posixpath.normpath(entry.get("root") or ".")
    held = {posixpath.normpath(root or ".") for root in premap.roots(record, ("python-project",))}
    return "python" if any(root == "." or norm == root or norm.startswith(root + "/") for root in held) else None


def unprepared(entry: dict, toolchains: list[dict], kind: str | None) -> str | None:
    """Return why `entry`'s runner has no container preparation, or None when supported."""
    runner = entry["runner"]
    if kind not in FAMILIES:
        return "the exploration has no preparation for it"
    if runner in MISE:
        if any(item.get("tool") == runner and preparation.EXACT.match(str(item.get("version") or ""))
               for item in toolchains):
            return None
        return (
            f"mise installs {runner} at the version the project states, and the pre-map states no exact {runner} "
            "version (a version file, `packageManager` or `engines`, as Renovate reads them)"
        )
    return None


def jvm_build(record: dict, root: str, tool: str) -> dict:
    """Resolve the enclosing Gradle or Maven build folder and declared JDK for a JVM start."""
    norm = posixpath.normpath(root or ".")
    build = next(
        (held for held, tools in jvm.build_tools(record).items() if tool in tools and jvm.inside(norm, held)),
        "" if norm == "." else norm,
    )
    stated = jvm.applying(jvm.for_tool(jvm.toolchains(record), tool), build)
    runtime_files = {posixpath.join(build, name)
                     for name in (".java-version", TOOL_VERSIONS, "mise.toml", ".mise.toml", jvm_files.DAEMON)}
    runtime_jdks = [item for item in stated if item["tool"] == "java"
                    and item["declared_in"].partition("#")[0] in runtime_files
                    and preparation.EXACT.fullmatch(str(item.get("version") or ""))]
    pinned = max(runtime_jdks, key=lambda item: (jvm.daemon_jdk(item), item["declared_in"].count("/")), default=None)
    return {"root": build, "jdk": pinned or jvm.build_jdk({"root": build, "tool": tool}, stated), "toolchains": stated}


def crates_root(one: dict) -> str | None:
    """Cargo package root for a Cargo start or Tauri app (`src-tauri`), else None."""
    root = posixpath.normpath(one["root"] or ".")
    if one.get("pilot") == "tauri":
        return posixpath.normpath(posixpath.join(root, "src-tauri"))
    return root if one.get("family") == "cargo" else None


def _mised(stated: list[dict], root: str) -> list[dict]:
    """What mise installs for a task in `root`: the tools its configurations and `.tool-versions` (Renovate's mise
    and asdf managers) state in `root` and the folders above it, each tool at the nearest folder's version, as mise
    merges them (mise.jdx.dev/configuration.html#configuration-hierarchy)."""
    def above(item):
        path = str(item.get("declared_in") or "").partition("#")[0]
        if command_nodes.named((*command_nodes.MISEFILES, TOOL_VERSIONS), path) is None:
            return None
        held = command_nodes.folder(path)
        if held == ".":
            return 0
        return held.count("/") + 1 if root == held or root.startswith(held + "/") else None
    found = [(depth, item) for item in stated if (depth := above(item)) is not None]
    nearest = {}
    for depth, item in found:
        nearest[item.get("tool")] = max(nearest.get(item.get("tool"), depth), depth)
    return [item for depth, item in found if depth == nearest[item.get("tool")]]


def stated_toolchains(record: dict, one: dict) -> list[dict]:
    """Toolchains declared in `record` for an `OWN`-family process (`cargo`, `go`, `dotnet`)."""
    stated = record.get("toolchains") or []
    if (crates := crates_root(one)) is not None:
        return rust._toolchain(stated, crates)
    if one["family"] == "mise":
        return _mised(stated, posixpath.normpath(one["root"] or "."))
    if one["family"] not in OWN:
        return []
    tool = preparation.RESTORES[one["family"]]["needs"][0]
    return [item for item in stated if item.get("tool") == tool]


def beside(
    record: dict,
    apps: list[dict],
    project: Path | str | None = None,
    choices: list[dict] | None = None,
) -> dict:
    """Resolve CI services, environment variables, and pre-steps running beside `apps`."""
    from daodan.core import commands, container, dynamic
    from daodan.core.dynamic import _service_paths, ci_steps, services
    if not apps:
        return {"services": [], "env": {}, "steps": [], "paths": {}, "gaps": []}
    folders = {posixpath.normpath(one["root"] or ".") for one in apps}
    ran = {item.get("tests") for item in record.get("ci_steps") or ()}
    declared = services(record)
    stepped = ci_steps(
        record,
        [test for test in record.get("tests") or () if test.get("declared_in") in ran
         and posixpath.normpath(test.get("root") or ".") in folders],
    )
    if project is None and choices is None:
        return {
            "services": declared["services"],
            "env": {**declared["env"], **stepped["env"]},
            "steps": stepped["steps"],
            "paths": _service_paths(record),
            "gaps": [*declared["gaps"], *stepped["gaps"]],
        }
    try:
        tracked = container.tracked(Path(project)) if project is not None else {}
    except (container.Gap, OSError):
        tracked = {}
    all_user = commands.env_values(str(Path(project).resolve())) if project is not None else {}
    env: dict[str, str] = {}
    dotenv_env: list[tuple[str, str]] = []
    user_vars: list[tuple[str, str]] = []
    chosen_steps: list[dict] = []
    explicit_steps = False
    for one in apps:
        root = posixpath.normpath(one["root"] or ".")
        c = dynamic._slot_choice(choices, "starts", root)
        uvals = all_user.get(commands.env_slot_key("starts", root)) or {}
        ex_files = dynamic._example_files(project, root, tracked=tracked)
        bundle = dynamic.variables_of(record, project, "starts", root, choice=c, user_values=uvals, tracked=tracked)
        resolved = dynamic.resolve_env(bundle, record, uvals, ex_files)
        env.update(resolved["env"])
        for pair in resolved["dotenv_env"]:
            if pair not in dotenv_env:
                dotenv_env.append(pair)
        for var_name in sorted(resolved["secret_env"]):
            if (root, var_name) not in user_vars:
                user_vars.append((root, var_name))
        if c and "ci_steps" in c:
            explicit_steps = True
        for st in resolved["steps"]:
            if st not in chosen_steps:
                chosen_steps.append(st)
    out = {
        "services": declared["services"],
        "env": env,
        "steps": chosen_steps if explicit_steps else (chosen_steps or stepped["steps"]),
        "paths": _service_paths(record),
        "gaps": [*declared["gaps"], *stepped["gaps"]],
        "dotenv_env": dotenv_env,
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
    """Format `entry`'s command for container execution, injecting Bazel's offline cache flags."""
    argv = entry.get("argv")
    if argv and argv[0] == "bazel" and len(argv) >= 2 and argv[1] in ("build", "run", "test"):
        return shlex.join(["bazel", preparation.bazel.ROOT, "--batch", argv[1], "--nofetch", *argv[2:]])
    return command_text(entry)


def chains(planned: dict) -> dict:
    return preparation.toolchains([
        item for item in planned.get("toolchains") or ()
        if ("node_toolchains" not in planned or item.get("tool") not in TOOLCHAINS
            or any(one.get("family") == "mise" for one in planned["apps"]))
        and (item.get("tool") == "go" or preparation.EXACT.match(str(item.get("version") or "")))
    ], bundled={"go": preparation.NEEDS["go"]["version"]})


def managers(planned: dict) -> list[tuple[str, str]]:
    """`(root, manager)` pairs for starts and builds managed by Corepack (`pnpm`, `yarn`)."""
    return list(dict.fromkeys(
        (one["root"], run["runner"])
        for one in planned["apps"]
        for run in (one, one.get("build"))
        if run and run["runner"] in COREPACK
    ))


def packaged(project: Path, rel_folder: str) -> bool:
    """Whether `rel_folder` declares a PEP 518 `[build-system]` or `setup.py`."""
    import tomllib
    if (project / rel_folder / "setup.py").is_file():
        return True
    try:
        return "build-system" in tomllib.loads((project / rel_folder / "pyproject.toml").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False


def restored(project: Path, planned: dict) -> dict:
    """Preparation setup, restores, hosts, paths, and JVM build scripts for non-Node runtimes."""
    stated = {
        item.get("tool") for item in planned.get("toolchains") or ()
        if item.get("tool") == "go" or preparation.EXACT.match(str(item.get("version") or ""))
    } - set(chains(planned)["bundled"])
    restores: dict[str, list[str]] = {}
    installs: list[str] = []
    paths: dict[str, str] = {}
    checks, interpreters, required = {}, {}, set()
    held = None
    builds = {(one["jvm"]["root"], one["family"]): one["jvm"] for one in planned["apps"] if "jvm" in one}
    maven_tests = {one["jvm"]["root"] for one in planned["apps"] if one.get("family") == "maven" and one.get("verify")}
    jvm_chains = [jvm.jdks(build["jdk"], build["toolchains"]) for build in builds.values()]
    for one in planned["apps"]:
        kind, root = one.get("family", "node"), posixpath.normpath(one["root"] or ".")
        if one.get("pilot") == "tauri":
            kind, root = "cargo", crates_root(one) or root
        if kind in OWN:
            if "verify" in one:
                required.add((kind, root))
                checks[one["root"]] = f"test ! -f {preparation.base.failure_marker(kind, root)}"
            restores.setdefault(kind, [])
            if root not in restores[kind]:
                restores[kind].append(root)
        elif kind == "python":
            if held is None:
                held = preparation.python_environments(preparation.perimeter_files(project))
            env = preparation.python_environment(held, root)
            if env is None:
                continue
            python = preparation.python_interpreter(env, held[env], "/work")
            if "verify" in one:
                required.add((held[env], env))
                marker = preparation.base.failure_marker(held[env], env)
                checks[one["root"]] = f"test ! -f {marker} && test -x {python}"
                interpreters[one["root"]] = python
            paths[one["root"]] = f'"$(dirname {python})"'
            folders = restores.setdefault(held[env], [])
            if env not in folders:
                folders.append(env)
                if packaged(project, env):
                    mark = (f"touch {preparation.base.failure_marker(held[env], env)}; "
                            if (held[env], env) in required else "")
                    installs.append(
                        f"uv pip install -q --python {python} --no-deps -e {folder(env)}"
                        f" > {preparation.LOG} 2>&1 || {{ {mark}printf 'DAODAN-RESTORE-FAILED uv %s\\n'"
                        f" {shlex.quote(env)}; tail -n 30 {preparation.LOG}; echo DAODAN-RESTORE-END; }} >&2"
                    )
    restore_lines = []
    for manager, folders in restores.items():
        if not any((manager, root) in required for root in folders):
            restore_lines.append(preparation.restore(manager, folders))
            continue
        for root in folders:
            scoped = (manager, root) in required
            recipe = preparation.restore(manager, [root], scoped=scoped, project_python=scoped)
            if scoped:
                marker = preparation.base.failure_marker(manager, root)
                recipe = f"DAODAN_RESTORE_FAILURE={marker} sh -c {shlex.quote(recipe)}"
            restore_lines.append(recipe)
    needs = {need for manager in restores for need in preparation.RESTORES[manager].get("needs", ())} - stated
    configured = {}  # a CMake build's top folder -> its configure, in the preparation: FetchContent reaches the registries
    tops = list(dict.fromkeys(posixpath.dirname(one["build"]["declared_in"]) or "." for one in planned["apps"]
                              if (one.get("build") or {}).get("runner") == "cmake"))
    managed = clang_index.restores(project, tops, "Debug") if tops else {}  # vcpkg's or Conan's, as Steps 4 and 6
    for one in planned["apps"]:
        build = one.get("build") or {}
        if build.get("runner") == "cmake":
            top = posixpath.dirname(build["declared_in"]) or "."
            init = f"-C {shlex.quote(managed[top]['init'])} " if top in managed else ""
            configured.setdefault(top, (
                f"( cd {folder(top)} && cmake {init}-S . -B {shlex.quote(build['argv'][-1])} -DCMAKE_BUILD_TYPE=Debug )"
                f" > {preparation.LOG} 2>&1 || {{ printf 'DAODAN-RESTORE-FAILED cmake %s\\n' {shlex.quote(top)};"
                f" tail -n 30 {preparation.LOG}; echo DAODAN-RESTORE-END; }} >&2"))
    if configured:
        needs.update(["cmake", *(item["manager"] for item in managed.values())])
        installs += [*(item["line"] for item in managed.values()), *configured.values()]
    autotools_configured = {}
    for one in planned["apps"]:
        build = one.get("build") or {}
        if build.get("runner") == "autotools":
            top = posixpath.dirname(build["declared_in"]) or "."
            bdir = build["argv"][2] if len(build.get("argv") or ()) > 2 and build["argv"][1] == "-C" else ""
            if bdir:
                src = posixpath.normpath(f"/work/{top}")
                autotools_configured.setdefault(top, (
                    f"( cd {folder(top)} && autoreconf -fi && mkdir -p {shlex.quote(bdir)}"
                    f" && ( cd {shlex.quote(bdir)} && {shlex.quote(src)}/configure CFLAGS='-g -O0' CXXFLAGS='-g -O0' ) )"
                    f" > {preparation.LOG} 2>&1 || {{ printf 'DAODAN-RESTORE-FAILED autotools %s\\n' {shlex.quote(top)};"
                    f" tail -n 30 {preparation.LOG}; echo DAODAN-RESTORE-END; }} >&2"))
    if autotools_configured:
        installs += list(autotools_configured.values())
    installs += [  # a folder whose makefile a configure of the project's own writes (`premap.make.own_configure`)
        f"( cd {folder(root)} && {premap_make.CONFIGURE} ) > {preparation.LOG} 2>&1 || {{ printf"
        f" 'DAODAN-RESTORE-FAILED make %s\\n' {shlex.quote(root)}; tail -n 30 {preparation.LOG};"
        " echo DAODAN-RESTORE-END; } >&2"
        for root in dict.fromkeys(posixpath.normpath(run["root"] or ".") for one in planned["apps"]
                                  for run in (one, one.get("build")) if run and run.get("runner") == "make"
                                  and premap_make.own_configure(
                                      lambda name, run=run: (project / (run["root"] or ".") / name).is_file()))]
    for tool in ("ant", "mise", "just", "task"):
        if any(preparation.base.runs(one, tool) for one in planned["apps"]):
            needs.add(tool)
    for name, technology in preparation.TECHNOLOGIES.items():
        if any(technology.used(one) for one in planned["apps"]):
            needs.add(name)
            installs += technology.restores(project, planned["apps"])
    tools = preparation.setup(needs)
    std = "rust" in needs
    venvs = any(preparation.RESTORES[manager].get("family") == "python" for manager in restores)
    return {
        "setup": [*tools["lines"], *([rust.STD_SETUP] if std else [])],
        "files": [*tools["files"], *([rust.RUST_STD] if std else [])],
        "lines": [
            *([f"mkdir -p {preparation.VENVS}"] if venvs else []),
            *restore_lines,
            *installs,
        ],
        "hosts": (
            *tools["hosts"],
            *(preparation.RESTORES["uv"]["hosts"] if any(m == "pip" for m, _ in required) else ()),
            *(host for manager in restores for host in preparation.RESTORES[manager]["hosts"]),
            *(
                host for (root, tool), chain in zip(builds, jvm_chains)
                for host in (*jvm.registries(Path(project) / root), *preparation.RESTORES[tool]["hosts"], *chain["hosts"])
            ),
        ),
        "paths": paths,
        "checks": checks,
        "interpreters": interpreters,
        "gaps": [gap for chain in jvm_chains for gap in chain["gaps"]],
        "jvm": [
            jvm_prepared(root, tool, build, chain, providers=tool == "maven" and root in maven_tests)
            for ((root, tool), build), chain in zip(builds.items(), jvm_chains)
        ],
        "jvm_files": [file for chain in jvm_chains for file in chain["files"]],
        "builds": list(builds),
    }


def jdk_major(build: dict) -> int:
    return preparation.jdk_major(build["jdk"]["version"]) if build["jdk"] else jvm.JDK


def jvm_prepared(root: str, tool: str, build: dict, chain: dict, *, providers: bool = False) -> str:
    """Build the preparation script for one Gradle/Maven project."""
    body = f"{preparation.restore(tool, ['.'])}\nstep compile {COMPILE[tool]}\n"
    if providers:
        body += "\n".join(jvm_tests.maven_providers(jvm_tests.MAVEN_TEST)) + "\n"
    script = jvm.script(
        "prepare", body, setup="".join(f"{line}\n" for line in chain["lines"]),
        jdk=jdk_major(build), root=root,
        java=preparation.mise_version(build["jdk"]) if build["jdk"] else "bundled",
    )
    return f"bash -c {shlex.quote(script)}"


def jvm_started(build: dict, line: str, *, number: int | None = None) -> str:
    """Wrap a JVM start command under `jvm.script` with proxy settings and Gradle daemon disabled."""
    version = "" if number is None else (
        f"""v=$(java -version 2>&1 | awk -F '"' '$1 ~ /version $/ && $2 {{print $2; exit}}')
printf 'DAODAN-VERSION {number} java %s\\n' "$v"
"""
    )
    body = (
        f"{jvm.ON_PATH}\n{preparation.JAVA_PROXY}\nexport JAVA_TOOL_OPTIONS"
        f' GRADLE_OPTS="${{GRADLE_OPTS:-}} -Dorg.gradle.daemon=false"\n{version}{line}\n'
    )
    script = jvm.script("execute", body, jdk=jdk_major(build), root=build["root"],
                        java=preparation.mise_version(build["jdk"]) if build["jdk"] else "bundled")
    return f"DAODAN_OUT={OUT} bash -c {shlex.quote(script)}"


def windowed_prepare(piloted: list[dict]) -> list[str]:
    """Preparation lines for Xvfb and desktop toolkit libraries required by piloted GUI processes."""
    if not piloted:
        return []
    apt = 'apt-get -o Acquire::http::Proxy="$HTTP_PROXY" -o Acquire::Languages=none'
    pkgs = " ".join(dict.fromkeys(["xvfb", *(name for one in piloted for name in SCREEN["packages"][one["pilot"]])]))
    lines = [
        f"{{ export DEBIAN_FRONTEND=noninteractive && {apt} -qq update && {apt} -q install -y --no-install-recommends"
        f" {pkgs} ; }} >&2"
        " || echo 'DAODAN-MISSING xvfb@ubuntu the X server or its libraries did not install (prepare.log)' >&2"
    ]
    find = "node -p \"require.resolve('electron/install.js', { paths: [process.cwd()] })\""
    return lines + [
        f"( cd {folder(one['root'])} && node \"$({find})\" ) >&2"
        " || echo 'DAODAN-MISSING electron@project its binary did not install (prepare.log)' >&2"
        for one in piloted if one["pilot"] == "electron"
    ]


def xvfb_execute(piloted: list[dict]) -> list[str]:
    """Execution preamble launching Xvfb when piloted GUI processes need an X display."""
    if not piloted:
        return []
    display = SCREEN["display"]
    return [
        f"Xvfb {display} -screen 0 1280x800x24 -nolisten tcp > {OUT}/xvfb.log 2>&1 &",
        f"export DISPLAY={display}",
        f"for i in $(seq 50); do [ -e /tmp/.X11-unix/X{display[1:]} ] && break; sleep 0.1; done",
    ]


def build_scripts(
    planned: dict,
    restores: list[str],
    own: dict | None = None,
    *,
    extra_prepare: Sequence[str] = (),
    extra_execute: Sequence[str] = (),
    per_process: Callable[[int, int, dict, dict, str], dict] | None = None,
) -> tuple[str, str]:
    """Generate container `(prepare, execute)` shell scripts for `planned['apps']`.

    Defaults to `app.cjs` (`DRIVER`) with zero browser or UI assumptions. Callers can inject
    optional `extra_prepare`, `extra_execute`, and `per_process(idx, number, one, own, path_prefix)`
    overrides (keys: `driver`, `more`, `pre_lines`, `app_env`, `extra_timeout`).
    """
    own = own or {"setup": [], "lines": [], "paths": {}, "jvm": []}
    tc = chains(planned)
    runtime = own.get("node") or {}
    scopes = runtime.get("scopes") or {}
    mgrs = list(dict.fromkeys([
        *managers(planned),
        *((root, scopes[root]["manager"]) for one in planned["apps"] if _node_app(one)
          for root in [posixpath.normpath(one["root"] or ".")]
          if root in scopes and scopes[root]["manager"] in COREPACK),
    ]))
    piloted = [one for one in planned["apps"] if one.get("pilot")]
    corepack = [
        f"{{ {preparation.COREPACK_INSTALL}; {preparation.COREPACK};"
        f" corepack enable --install-directory {T}/bin {' '.join(sorted({m for _, m in mgrs}))} ; }} >&2",
        *(f"( cd {folder(root)} && {node_runtime.prefix(scopes.get(posixpath.normpath(root or '.'), {}))}"
          f"{manager} --version ) >&2" for root, manager in mgrs),
    ] if mgrs else []

    prepare = [
        "set -u", f'mkdir -p {T}/bin "$HOME"', "echo 'DAODAN-PREPARE toolchains'",
        *preparation.setup(["node"])["lines"], *own["setup"],
        *tc["lines"], *runtime.get("lines", ()), *extra_prepare, "cd /work || exit 70",
        *(["echo 'DAODAN-PREPARE dependencies'"] if restores or corepack or own["lines"] else []),
        *restores, *corepack, *own["lines"],
        *(["echo 'DAODAN-PREPARE jvm'"] if own["jvm"] else []), *own["jvm"], *windowed_prepare(piloted),
    ]
    mised = any(run.get("runner") == "mise" for one in planned["apps"] for run in (one, one.get("build")) if run)
    nxed = any("nx" in (run.get("argv") or ()) for one in planned["apps"] for run in (one, one.get("build")) if run)
    turboed = any("turbo" in (run.get("argv") or ()) for one in planned["apps"] for run in (one, one.get("build")) if run)
    technologies = [technology.ENV for technology in preparation.TECHNOLOGIES.values()
                    if technology.ENV and any(technology.used(one) for one in planned["apps"])]
    execute = [
        "set -u", f"mkdir -p {OUT}", *([preparation.COREPACK] if mgrs else []), *([MISE_ENV] if mised else []),
        *([NX_ENV] if nxed else []), *([TURBO_ENV] if turboed else []), *technologies,
        *extra_execute, *xvfb_execute(piloted),
    ]
    for idx, one in enumerate(planned["apps"]):
        number = one.get("_index", idx)
        cwd = folder(one["root"])
        scope = scopes.get(posixpath.normpath(one["root"] or "."), {})
        node_env = node_runtime.prefix(scope) if _node_app(one) else ""
        if preparation.tox.ENV in technologies:
            execute.append(f"export TOX_WORK_DIR={preparation.tox.workdir(one['root'])}")
        execute.append("s=$(date +%s); c=0")
        verify = "verify" in one
        requirements = [own.get("checks", {}).get(one["root"])]
        if verify:
            requirements.extend(f"test ! -f {preparation.base.failure_marker('tox', root)}"
                                for root in dict.fromkeys(run["root"] for run in preparation.tox.runs(one)))
        if _node_app(one):
            requirements.append(node_runtime.verify(scope))
        if verify and any(requirements):
            check = " && ".join(item for item in requirements if item)
            execute += [
                f"if ! ( cd {cwd} && {check} ); then",
                f"  echo 'DAODAN-ENVIRONMENT {number} failed'; c=1",
                "fi",
            ]
        if one.get("build") and not one.get("image"):
            command = f"{node_env}timeout -k 30 {BUILD} {_exec_command(one['build'])}"
            if "jvm" in one and posixpath.basename(one["build"]["runner"]) in JVM:
                command = jvm_started(one["jvm"], f"cd {cwd} && {command}")
            execute += [
                'if [ "$c" = 0 ]; then',
                f"echo 'DAODAN-MODULE {number} build -'",
                f"( cd {cwd} && {command} ) > {OUT}/build-{number}.log 2>&1; c=$?",
                f'echo "DAODAN-APP {number} build $c $(( $(date +%s) - s ))"',
                "fi",
            ]
        port = one.get("port") or "-"
        path_prefix = f'PATH={own["paths"][one["root"]]}:"$PATH" ' if one["root"] in own["paths"] else ""
        spec = per_process(idx, number, one, own, path_prefix) if per_process else {}
        driver = spec.get("driver", DRIVER)
        more = spec.get("more", "")
        app_env = spec.get("app_env", "")
        extra_timeout = int(spec.get("extra_timeout", 0))
        execute.extend(spec.get("pre_lines") or ())
        ready = READY + (BUILD if one.get("pilot") == "tauri" else 0)
        cmd_word = "--pod" if one.get("image") else _exec_command(one)
        http_probe = "DAODAN_VERIFY_HTTP=1 " if verify and one.get("surface") == "web" else ""
        line = (
            f"{node_env}{path_prefix}{app_env}{http_probe}timeout -k 30 {extra_timeout + ready + 60} {T}/node/bin/node"
            f" {IN}/{driver.name} {OUT} {number} {cwd} {port} {ready} {shlex.quote(cmd_word)}{more}"
            f" > {OUT}/driver-{number}.log 2>&1"
        )
        if verify:
            wrap = (lambda cmd: jvm_started(one["jvm"], cmd)) if "jvm" in one else None
            tools = list(dict.fromkeys(
                (["node", "npm", *(item["tool"] for item in scope.get("declared", ()))]
                 if _node_app(one) else [])
                + ([scope["manager"]] if scope.get("manager") in (*COREPACK, *MISE) else [])
            ))
            if python := own.get("interpreters", {}).get(one["root"]):
                execute.append(f"""v=$({python} -I -c 'import platform; print(platform.python_version())')"""
                               f' && printf "DAODAN-VERSION {number} python %s\\n" "$v"')
                execute.append(f"""v=$({python} -I -c 'from importlib.metadata import version; print(version("pip"))' 2>/dev/null)"""
                               f' && printf "DAODAN-VERSION {number} pip %s\\n" "$v"')
            for tool in tools:
                execute.append(f'( cd {cwd} && v=$({node_env}{tool} --version 2>/dev/null)'
                               f' && printf "DAODAN-VERSION {number} {tool} %s\\n" "$v" )')
            execute += ['if [ "$c" = 0 ]; then',
                        *module_runtime.test_lines(one, number, scope, OUT, wrap=wrap, path_prefix=path_prefix), "  :",
                        "fi", f'if [ "$c" = 0 ]; then echo "DAODAN-MODULE {number} start -"; fi']
        execute += [
            'if [ "$c" = 0 ]; then',
            f"  {jvm_started(one['jvm'], line, number=number if verify else None) if 'jvm' in one else line}",
            f'  echo "DAODAN-APP {number} exit $? $(( $(date +%s) - s ))"',
            "fi",
        ]
    return "\n".join([*prepare, "exit 0"]) + "\n", "\n".join([*execute, "exit 0"]) + "\n"


def _node_app(one: dict) -> bool:
    return one.get("family", "node") == "node" or (
        (one.get("build") or {}).get("runner") in (*NODE_PROGRAMS, *COREPACK, *MISE)
    )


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
        if len(parts) == 5 and parts[0] == "DAODAN-APP" and parts[1].isdigit() and parts[2] in ("build", "exit"):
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
    try:
        found = json.loads((back / f"app-{number}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {**entry, "state": "not_started"}, gap(
            "app_not_started",
            f"{command}: the driver wrote nothing ({ended}): {tail(read_text(back / f'driver-{number}.log'))}",
        )
    state, log_tail = found.get("state"), found.get("tail") or ""
    if state == "not_launched":
        return {**entry, "state": "not_started"}, gap("app_not_started", f"{command} opened no window: {log_tail}")
    if state == "port_in_use":
        return {**entry, "state": "not_started"}, gap("app_port_in_use", f"{command}: port {found['port']} already answers")
    if state == "exited":
        why = (
            f"exited with code {found.get('exit')}" if found.get("exit") is not None
            else f"was ended by {found.get('signal')}"
        )
        return {**entry, "state": "not_started"}, gap(
            "app_not_started", f"{command} {why} before readiness was confirmed: {log_tail}"
        )
    if state == "not_ready":
        port = found.get("port") or one.get("port")
        probe = {key: found[key] for key in ("address", "port_source") if found.get(key)}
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
    gaps: list[dict] = []
    left = found.get("left") or []
    if left:
        gaps += gap("app_not_stopped", f"{command}: {len(left)} outlived the stop: {'; '.join(left)}")
    if extra_outcome is not None:
        extra_fields, extra_gaps = extra_outcome(one, number, found, back)
        entry.update(extra_fields)
        gaps += extra_gaps
    return entry, gaps


def examples(project: Path, apps: list[dict]) -> list[tuple[str, str]]:
    """Git-tracked example environment files (`secrets.is_env_example`) in the folders of `apps`, passed to
    `container.run_in_container`."""
    from daodan import secrets
    from daodan.core import container
    tracked = container.tracked(project)
    folders = {"" if one["root"] == "." else one["root"] for one in apps}
    return [
        ("*", path) for path in sorted(tracked)
        if secrets.is_env_example(posixpath.basename(path)) and posixpath.dirname(path) in folders
    ]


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
    spec = one["image"]
    declared = {name: how for name, how in (spec.get("after") or {}).items() if name in sibling_names}
    after = declared if spec.get("after") else {name: "service_healthy" for name in sibling_names}
    ep = spec.get("entrypoint")
    ep_list = [str(w) for w in ep] if isinstance(ep, list) else [str(ep)] if ep else []
    cmd = spec.get("command")
    cmd_list = [str(w) for w in cmd] if isinstance(cmd, list) else shlex.split(str(cmd)) if cmd else []
    binds = [(str(b), *str(b).split(":")[:2]) for b in spec.get("binds") or ()]
    files = [
        [posixpath.normpath(src), dst] for _, src, dst in binds
        if src and not posixpath.isabs(src) and src.split("/")[0] != ".."
    ]
    return {
        "name": f"daodan-app-{number}",
        "image": tag,
        "local_image": True,
        "proxied": True,
        "host": "localhost",
        "env": {**(spec.get("env") or {}), **beside_env},
        "args": ["--entrypoint", ep_list[0]] if ep_list else [],
        "command": [*ep_list[1:], *cmd_list],
        "wait": "ports",
        "ports": [str(port)],
        "wait_seconds": READY,
        **({"after": after} if after else {}),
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
) -> tuple[list[tuple[str, str | None]], dict[int, tuple[dict, list[dict]]], list[dict], list[dict], dict[str, str], list[dict], dict | None]:
    from daodan.core import container
    from daodan.core.dynamic import services as plan_services
    built_images: list[tuple[str, str | None]] = []
    pre_outcomes: dict[int, tuple[dict, list[dict]]] = {}
    build_gaps: list[dict] = []
    extra_services: list[dict] = []
    extra_paths: dict[str, str] = {}
    runnable: list[dict] = []

    for number, one in enumerate(planned["apps"]):
        if not one.get("image"):
            runnable.append({**one, "_index": number})
            continue
        if one.get("verify"):
            pre_outcomes[number] = (
                {key: one[key] for key in ("root", "mode", "declared_in")} | {"state": "not_started"},
                [{"kind": "module_tests_need_image_runner", "path": one["declared_in"],
                  "detail": f"{one['root']}: the selected image cannot run the module's required tests before startup"}],
            )
            continue
        img_spec = one["image"]
        df_rel = img_spec.get("dockerfile") or one.get("declared_in") or "Dockerfile"
        built = container.build_image(
            project, img_spec, out_dir=out_dir, engine=eng, timeout=BUILD,
            memory=MEMORY, keep_engine=True, log_name=f"build-{number}.log",
        )
        build_gaps += list(built.get("gaps") or ())
        if built["state"] == "gap":
            return built_images, pre_outcomes, build_gaps, extra_services, extra_paths, runnable, built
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
        extra_services = merge_services(extra_services, [app_svc])
        runnable.append({**one, "_index": number, "port": int(port), "_service": app_svc["name"]})

    return built_images, pre_outcomes, build_gaps, extra_services, extra_paths, runnable, None


STAGE_RUNNER = "buildkit"  # the `tests` entries of a stage a CI step builds by name (`premap/dockerfile.py`)


def stage_entries(record: dict) -> list[dict]:
    return [test for test in record.get("tests") or () if test.get("runner") == STAGE_RUNNER and test.get("image")]
STAGE_LIMIT = 3600  # the seconds one stage may take: it runs tests, which have the observers' limit (`clang.LIMIT`)


def stage_tests(project: Path, record: dict, out_dir: Path, engine=None) -> dict:
    """Each `tests` entry of `record` whose runner is `STAGE_RUNNER`: the stage the CI builds by name, built as it does
    (`container.build_image`: BuildKit rootless, its Dockerfile, context, arguments and `--target`), the image then
    removed; its RUN instructions are the step's check, which no recorder enters. `{runs, gaps}`, a run `{root,
    runner, declared_in, dockerfile, target, state}`: `passed` where the build ended, `failed` with the instruction that
    failed (`line`, a `tests_failed` gap naming it), `not_started` where it did not start (an approval asked for)."""
    from daodan.core import container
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
                                          timeout=STAGE_LIMIT, memory=MEMORY, keep_engine=True)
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
    """Run all planned container processes in one isolated container run and return `{state, apps, gaps}`."""
    from daodan.core import container
    from daodan.core import node_preparation
    from daodan.core.dynamic import APP, _service_gaps, _step_gaps

    project, out_dir = Path(project).resolve(), Path(out_dir)
    shutil.rmtree(out_dir / Path(OUT).name, ignore_errors=True)
    for phase in ("prepare", "execute"):
        (out_dir / f"{phase}.log").unlink(missing_ok=True)
    for old in out_dir.glob("build-*.log"):
        old.unlink(missing_ok=True)
    unrun = list(planned.get("gaps") or ())
    if not planned["apps"]:
        return {"state": "ran", "apps": [], "gaps": unrun}

    beside_cfg = planned.get("beside") or {}
    has_images = any(one.get("image") for one in planned["apps"])
    built_images: list[tuple[str, str | None]] = []
    pre_outcomes: dict[int, tuple[dict, list[dict]]] = {}
    build_gaps: list[dict] = []
    extra_services: list[dict] = []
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
            built_images, pre_outcomes, build_gaps, extra_services, extra_paths, runnable_apps, gap_res = _build_images(
                project, planned, out_dir, beside_cfg, eng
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
                if val is not None:
                    secret_env[var_name] = val

        node_roots = [one["root"] for one in runnable_apps if _node_app(one)]
        scoped = "node_toolchains" in run_plan and bool(node_roots)
        restored_node = typescript._prepared(project, run_plan.get("roots") or (), run_plan.get("refused") or (),
                                             runtime_roots=node_roots if scoped else None,
                                             toolchains=run_plan.get("node_toolchains") or ())
        restore_lines, shared = node_preparation.options(
            restored_node, () if scoped else run_plan.get("toolchains") or (), ())
        others = restored(project, run_plan)
        runtime = restored_node.get("runtime") or {}
        others["node"] = runtime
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
                summary = ", ".join(f"{item['tool']} {item.get('version', '?')} ({item['declared_in']})"
                                    for item in requirements)
                technologies = ", ".join(one.get("technologies") or [one.get("family", one["runner"])])
                services = [service["name"] for service in beside_cfg.get("services", ())]
                manager = scope.get("manager")
                report(f"{root} · Tecnologie: {technologies}"
                       + (f" · Toolchain: {summary}" if summary else "")
                       + (f" · Dipendenze tramite {manager}" if manager else "")
                       + (f" · Servizi: {', '.join(services)}" if services else ""),
                       phase="plan", root=root, technologies=one.get("technologies") or [], toolchains=requirements,
                       services=services, dependency_manager=manager,
                       tests=[test["path"] for test in one.get("verify", ())])
        make_scripts = script_builder or build_scripts
        prepare, execute = make_scripts(run_plan, restore_lines, others)
        tc = chains(run_plan)
        opts = run_options(run_plan) if run_options else {}
        extra_inputs_fn = opts.get("inputs")
        extra_env = opts.get("env") or {}
        extra_registries = tuple(opts.get("registries") or ())
        extra_timeout = int(opts.get("extra_timeout", 0))
        keep_root = bool(opts.get("keep_root", False))

        def inputs() -> dict:
            base = {
                f"{IN}/{DRIVER.name}": DRIVER,
                **(extra_inputs_fn() if callable(extra_inputs_fn) else (extra_inputs_fn or {})),
                **{
                    path: file for root, tool in others["builds"]
                    for path, file in jvm.builders(project / root, tool).items()
                },
                **{
                    f"{IN}/{name}": preparation.fetched(url, digest, name)
                    for url, digest, name in dict.fromkeys((
                        preparation.NODE, *tc["files"], *others["files"], *others["jvm_files"], *runtime.get("files", ())
                    ))
                },
            }
            return base

        all_services = merge_services(beside_cfg.get("services") or [], extra_services)
        all_paths = {**(beside_cfg.get("paths") or {}), **extra_paths}
        progress = module_runtime.Progress(runnable_apps, report) if report else None
        with container.phase_reporting(progress), \
                container.beside(all_services, beside_cfg.get("env") or {}, beside_cfg.get("steps") or []) as said:
            result = container.run_in_container(
                project, ["sh", "-c", execute], image=typescript.IMAGE, out_dir=out_dir, prepare=["sh", "-c", prepare],
                outputs=[OUT],
                env={**preparation.ENV, "TERM": "dumb", "CI": "true", **extra_env},
                timeout=(len(runnable_apps) * (BUILD + READY + extra_timeout + 300)
                         + sum(len(one.get("verify", ())) for one in runnable_apps) * (module_runtime.TEST_TIMEOUT + 30)),
                prepare_timeout=3600,
                memory=MEMORY,
                engine=eng,
                inputs=inputs,
                keep_root=keep_root,
                dotenv_env=dotenv_env,
                **({"keep_engine": True} if has_images else {}),
                **({"secret_env": secret_env} if secret_env else {}),
                **shared,
                **({"pids": jvm.PIDS} if others["jvm"] else {}),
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
        if result["state"] == "gap":
            return {
                "state": "gap", "cause": result["cause"], "remedy": result["remedy"],
                "apps": [], "gaps": [*unrun, *build_gaps],
            }
        prepared_log = read_text(out_dir / "prepare.log")
        gaps = [
            *unrun, *build_gaps, *tc["gaps"], *others["gaps"], *runtime.get("gaps", ()), *restored_node["gaps"],
            *preparation.missing(prepared_log), *preparation.restore_gaps(prepared_log),
            *preparation.generation_gaps(prepared_log), *(result.get("gaps") or ()),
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
        execute_log = read_text(out_dir / "execute.log")
        failed_environments = {int(number) for number in module_runtime.ENV_FAILED.findall(execute_log)}
        exec_marks = marks(execute_log)
        back = out_dir / Path(OUT).name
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
            checked = module_runtime.results(execute_log, number, one.get("verify", []))
            failed = [test for test in checked if test["state"] == "failed"]
            if number in failed_environments:
                entry = {key: one[key] for key in ("root", "mode", "declared_in")} | {"state": "not_started"}
                own_gaps = [{"kind": "module_environment_failed", "path": one["declared_in"],
                             "detail": f"{one['root']}: the required tools or dependencies were not prepared; "
                                       "see prepare.log and node-restore.log"}]
            elif failed:
                entry = {key: one[key] for key in ("root", "mode", "declared_in")} | {"state": "not_started"}
                own_gaps = [
                    {"kind": "module_test_unresolved", "path": test["path"],
                     "detail": f"{one['root']}: Daodan could not resolve the declared test command"}
                    if not one["verify"][index].get("argv") else
                    {"kind": "module_test_failed", "path": test["path"],
                     "detail": f"{one['root']}: the test exited with code {test['exit']}; "
                               f"see verify-{number}-{index}.log"}
                    for index, test in enumerate(checked) if test["state"] == "failed"
                ]
            elif svc_row and svc_row.get("outcome") != "ready":
                entry = {key: one[key] for key in ("root", "mode", "declared_in")} | {"state": "not_started"}
                own_gaps = [{
                    "kind": "app_not_started",
                    "path": one["declared_in"],
                    "detail": f"{command_text(one)} in {one['root']} did not start: {svc_row.get('cause') or 'failed'}",
                }]
            else:
                entry, own_gaps = outcome(
                    one, number, exec_marks.get((number, "build")), result["state"], back,
                    extra_outcome=bound_extra,
                )
            if "verify" in one:
                entry["tests"] = checked
                if entry["state"] == "ready" and any(test["state"] != "passed" for test in checked):
                    entry["state"] = "not_verified"
                    own_gaps.append({"kind": "module_verification_incomplete", "path": one["declared_in"],
                                     "detail": f"{one['root']}: the launch did not record every required test result"})
            versions = module_runtime.versions(execute_log, number)
            if versions:
                entry["versions"] = versions
            if report:
                root = one["root"] or "."
                label = "Modulo disponibile" if entry["state"] == "ready" else "Avvio non riuscito"
                summary = ", ".join(f"{name} {version}" for name, version in versions.items())
                report(f"{root} · {label}" + (f" · {summary}" if summary else ""),
                       phase="result", root=root, state=entry["state"], versions=versions)
            run_outcomes[number] = (entry, own_gaps)
        apps_out: list[dict] = []
        for number in range(len(planned["apps"])):
            entry, own_gaps = pre_outcomes[number] if number in pre_outcomes else run_outcomes[number]
            apps_out.append(entry)
            gaps += own_gaps
        return {"state": "ran", "apps": apps_out, "gaps": gaps}
