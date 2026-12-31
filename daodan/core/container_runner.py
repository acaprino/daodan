"""The runner of the commands of the steps (the pre-map's model sources, those of framework that `find_entry_points` will
take): each source's commands in one container run, in Daodan's container. The analyzers (`link_calls`) and the observers
(`run_and_observe`) take only `IMAGE` and `TOOLS` from it: their runs go through `container.run_in_container`, which with
`egress.preflight` is the service every step shares.

`runner(manifest)` returns the `runner(commands) -> results` that `premap.derive` and `entry_points.derive` call once per model
source.
It runs the commands with `container.run_commands` over a copy of the project (the same runner the JVM and clang
analyzers use): those whose `phase` is `prepare` in the preparation, the others in the execution, both behind
the proxy that opens only the package registries (`container.REGISTRIES`), the hosts a tool names in `TOOLS` (Bazel's)
and the hosts the user approved (`egress`). Before them, one setup command unpacks into `STATE/tools` the files the tool needs (`TOOLS`): each is
downloaded once on the host into Daodan's shared directory and checked by sha256, then carried into the container;
a setup that installs a package from a registry (TypeScript, Renovate) runs in the preparation. A tool
that reads what the project's packages hold (`restores`: tsc, whose tsconfigs extend installed and generated
files; next, whose command is one of them) has them restored by the setup, the project's own way
(`preparation.node_prepare`); a restore or a generation that fails, and a package folder no restore installs, is a
gap on the first answer, and the commands run. A configure of CMake or Meson that fails, or that leaves out a program of
the project's menu, runs again with the system packages its tool did not find (`configures`). The hosts the project
declares for its build (the repositories of Gradle's settings, where a `pluginManagement` plugin comes from) open only
once the user approved them (`egress`): a command that fails reaching one has the `approval_required` gap of the run. The hosts an answer names that its run did
not reach (`TOOLS`' `named`: the repositories a Gradle build declares, `gradle.retry`; a preset the project's Renovate
config extends, `renovate.asked`) are requests with a gap on the answer, its result standing, until the user decides
(`reach`); an approved one the proxy opens in the run itself. A host of the tool
that nobody decided stops the run before it starts (`egress.preflight`): the source is not run, with that gap; in the
app the run waits for the answer instead, as each of its connections does (`container.Asked`). A run
that does not happen (no engine, too little memory) or a setup that fails raises: the source states nothing and
its gap says why. Each run's record lands in `premap-runs/<tool>/` beside the manifest.
"""
from __future__ import annotations

from pathlib import Path
import tempfile

SCRIPT_DIR = Path(__file__).resolve().parent
SCRIPTS = SCRIPT_DIR / "entry_points"  # Daodan's own files a tool carries (no URL: the `.mjs` scripts), beside their sources
BUILD_SCRIPTS = SCRIPT_DIR / "premap"  # the same, beside the pre-map's sources (`dockerfile_stages.go`)

from daodan.core.analysis_services import CommandResult, CommandRunner, NativeCommand, quoted
from daodan.core import preparation  # noqa: E402
from daodan.core import node_preparation  # noqa: E402
from daodan.core.preparation import configure_packages, go_modules  # noqa: E402
from daodan.core.entry_points import noir  # noqa: E402
from daodan.core.premap import ant, clojure, cmake, compose, gradle, meson, nx, profiles, renovate, tsc  # noqa: E402

OWN_FILES = (SCRIPTS, BUILD_SCRIPTS, SCRIPT_DIR / "preparation", preparation.libraries.DATA)  # where those files are

IMAGE = "buildpack-deps:noble@sha256:890e8b5c0040e1deff5cc7dc7b4414e67069f79e3301afc4ec5bd49d64ef13e5"  # gcc, make,
# python3, git, xz: what the tools and their setup use (`indexers/clang.py` IMAGE)
SECONDS = 1800  # what the commands of one run have together, in its execution
STATE, IN, T = preparation.STATE, preparation.IN, preparation.T
PATH, ENV = preparation.PATH, preparation.ENV
NODE, GO = preparation.NODE, preparation.GO
JDK = (*preparation.TEMURIN, preparation.JDK_IN.rsplit("/", 1)[1])
UNPACK = {
    "node": preparation.NEEDS["node"]["setup"][0],
    "go": preparation.NEEDS["go"]["setup"][0],
}


def _npm(package: str) -> str:
    return f"npm install -g --prefix {T}/npm --ignore-scripts --no-audit --no-fund --loglevel=error {package}"


def _modules() -> Path:
    """The Go modules of Daodan's helper, by the lock beside its source, downloaded on the host (`go_modules`)."""
    return go_modules.archive(BUILD_SCRIPTS / "go.sum")


# Daodan's helper, built with no network: its modules are carried and Go checks each against `go.sum`
MODULES = f"{STATE}/dockerfile-modules"
DOCKERFILE = (f"mkdir -p {STATE}/dockerfile {MODULES} && tar -xf {IN}/{go_modules.NAME} -C {MODULES}"
              f" && rm -f {IN}/{go_modules.NAME} && cp {IN}/dockerfile_stages.go {STATE}/dockerfile/main.go"
              f" && cp {IN}/go.mod {IN}/go.sum {STATE}/dockerfile/ && cd {STATE}/dockerfile"
              f" && CGO_ENABLED=0 GOFLAGS=-mod=readonly GOTOOLCHAIN=local GOPROXY=file://{MODULES}"
              f" go build -o {T}/bin/daodan-dockerfile . && rm -rf {MODULES}")
# Prefer the project's own restored TypeScript binary (searching upward to /work) before falling back to Daodan's pin.
TSC_WRAPPER = (
    f"printf '%s\\n' '#!/bin/sh' 'd=\"$PWD\"' 'while [ \"$d\" != \"/\" ]; do'"
    f" '  [ -x \"$d/node_modules/.bin/tsc\" ] && exec \"$d/node_modules/.bin/tsc\" \"$@\"'"
    f" '  [ \"$d\" = \"/work\" ] && break' '  d=$(dirname \"$d\")' 'done'"
    f" 'exec {T}/npm/bin/tsc \"$@\"' > {T}/bin/tsc && chmod 755 {T}/bin/tsc"
)
TOOLS = {  # tool -> files (url, sha256, name; no url: Daodan's own; a function: what Daodan makes), the setup,
    # whether it needs the registries, extra hosts, memory GB
    "noir": {"files": [noir.DOWNLOAD], "setup": [f"install -m 755 {IN}/noir {T}/bin/noir"]},
    "go": {"files": [GO], "setup": [UNPACK["go"]], "runs_on": ("go",)},
    "zig": {"files": [], "setup": [],
            "runs_on": ("zig",), "memory": 4,
            "env": {"PATH": f"{T}/bin:{T}/zig:{PATH}", "NO_COLOR": "1", "ZIG_GLOBAL_CACHE_DIR": f"{STATE}/zig-cache"}},
    # `values`: the true values of the tracked .env files beside the copy (`container.run_commands`), which Daodan's
    # helper alone reads, for Compose: it builds Daodan's own Go and runs BuildKit's parser and Compose's `config`,
    # no code of the project (D-311)
    "daodan-dockerfile": {"files": [GO, *((None, None, name) for name in ("dockerfile_stages.go", "go.mod", "go.sum")),
                                    (_modules, None, go_modules.NAME),
                                    (*compose.DOWNLOAD, "docker-compose")],
                          "setup": [UNPACK["go"], DOCKERFILE, f"cp {IN}/docker-compose {T}/bin/docker-compose"
                                                              f" && chmod 755 {T}/bin/docker-compose"],
                          "values": True},
    "cargo": {"files": [], "setup": [],
              "runs_on": ("rust",)},
    "poetry": {"files": [], "setup": [], "registries": True},
    "tox": {"files": [], "setup": [], "registries": True},
    # uv resolves a unit's requirements files (`premap.uv_pip`): the registries, as pip would install them
    "uv-pip": {"files": [preparation.UV], "registries": True,
               "setup": [f"tar -xzf {IN}/uv.tar.gz -C {T} && cp {T}/uv-x86_64-unknown-linux-gnu/uv {T}/bin/"]},
    "uv": {"files": [], "setup": []},
    "npm": {"files": [NODE], "setup": [UNPACK["node"]], "runs_on": ("node",)},
    "npm-installed": {"files": [NODE, (None, None, "npm_installed.cjs")], "setup": [UNPACK["node"]],
                      "registries": True, "runs_on": ("node",), "restores": "node", "memory": 3},
    "nx": {"files": [NODE, (None, None, nx.SCRIPT)],
           "setup": [UNPACK["node"], f"cp {IN}/{nx.SCRIPT} {T}/{nx.SCRIPT}"],
           "registries": True, "runs_on": ("node",), "restores": "node", "memory": 3},
    "lerna": {"files": [NODE], "setup": [UNPACK["node"]],
              "registries": True, "runs_on": ("node",), "restores": "node", "memory": 3},
    "turbo": {"files": [NODE], "setup": [UNPACK["node"]],
              "env": {"PATH": f"{T}/bin:{T}/corepack/bin:{PATH}", "TURBO_TELEMETRY_DISABLED": "1"},
              "registries": True, "runs_on": ("node",), "restores": "node", "memory": 3},
    # a tsconfig extends files of the installed packages and files their install generates: `restores`, the
    # family of `preparation.RESTORES` whose packages the setup restores first, their lifecycle scripts after
    "tsc": {"files": [NODE], "setup": [UNPACK["node"], _npm(f"typescript@{tsc.VERSION}"), TSC_WRAPPER],
            "registries": True, "runs_on": ("node",), "restores": "node", "memory": 3},
    # the project's own `next` is in the packages the setup restores: no install of its own, but a preparation, where
    # an analysis' shared restore is taken (`node_preparation.clone`); Daodan's script (beside this module) calls the functions
    # `next build` lists the pages with, run as `daodan-next` (`entry_points/nextjs.py`)
    "next": {"files": [NODE, (None, None, "next_routes.mjs")],
             "setup": [UNPACK["node"], f"cp {IN}/next_routes.mjs {T}/next_routes.mjs"
                                       f" && printf '%s\\n' '#!/bin/sh' 'exec node {T}/next_routes.mjs \"$@\"' > {T}/bin/daodan-next"
                                       f" && chmod 755 {T}/bin/daodan-next"],
             "registries": True, "runs_on": ("node",), "restores": "node", "memory": 3},
    # the project's own `react-router` or `remix` command (`@react-router/dev`, `@remix-run/dev`) is in the packages the setup
    # restores: no install of its own, and a preparation, where an analysis' shared restore is taken (`entry_points/react_router.py`)
    "react-router": {"files": [NODE], "setup": [UNPACK["node"]], "registries": True, "runs_on": ("node",),
                     "restores": "node", "memory": 3},
    # the project's own `nuxt` is in the packages the setup restores (its `postinstall`, `nuxt prepare`, ran there too, on the
    # whole project): no install of its own, and a preparation, where an analysis' shared restore is taken; Daodan's script (beside
    # this module) calls `loadNuxt` of the project's `@nuxt/kit`, run as `daodan-nuxt` (`entry_points/nuxt.py`). measured: the peak
    # memory of either command on the two fixtures is 0.4 GB at most (`https://github.com/acaprino/daodan/blob/3e5513e9/benchmarks/nuxt-routes/README.md`); `memory` is Next.js's, not
    # measured on a project with many modules
    "nuxt": {"files": [NODE, (None, None, "nuxt_pages.mjs")],
             "setup": [UNPACK["node"], f"cp {IN}/nuxt_pages.mjs {T}/nuxt_pages.mjs"
                                       f" && printf '%s\\n' '#!/bin/sh' 'exec node {T}/nuxt_pages.mjs \"$@\"' > {T}/bin/daodan-nuxt"
                                       f" && chmod 755 {T}/bin/daodan-nuxt"],
             "registries": True, "runs_on": ("node",), "restores": "node", "memory": 3},
    # the project's own `svelte-kit` (`@sveltejs/kit`) is in the packages the setup restores (its `prepare` script, which is usually
    # `svelte-kit sync`, ran there too): no install of its own, and a preparation (`entry_points/sveltekit.py`)
    "sveltekit": {"files": [NODE], "setup": [UNPACK["node"]], "registries": True, "runs_on": ("node",),
                  "restores": "node", "memory": 3},
    # the project's own `@angular/compiler` is in the packages the setup restores: Daodan's script (beside this module)
    # calls its `parseTemplate`, run as `daodan-angular` (`entry_points/angular.py`)
    "angular": {"files": [NODE, (None, None, "angular_templates.mjs")],
                "setup": [UNPACK["node"], f"cp {IN}/angular_templates.mjs {T}/angular_templates.mjs"
                                          f" && printf '%s\\n' '#!/bin/sh' 'exec node {T}/angular_templates.mjs \"$@\"' > {T}/bin/daodan-angular"
                                          f" && chmod 755 {T}/bin/daodan-angular"],
                "registries": True, "runs_on": ("node",), "restores": "node", "memory": 3},
    # the project's own `@angular-devkit/core` (its `@angular/cli`'s) is in the packages the setup restores: Daodan's script
    # (beside the pre-map's sources) calls its `workspaces.readWorkspace`, run as `daodan-angular-workspace`
    # (`premap/angular_workspace.py`); `memory` is the other restores', not measured for this one
    "angular-workspace": {"files": [NODE, (None, None, "angular_workspace.mjs")],
                          "setup": [UNPACK["node"], f"cp {IN}/angular_workspace.mjs {T}/angular_workspace.mjs"
                                                    f" && printf '%s\\n' '#!/bin/sh' 'exec node {T}/angular_workspace.mjs \"$@\"'"
                                                    f" > {T}/bin/daodan-angular-workspace"
                                                    f" && chmod 755 {T}/bin/daodan-angular-workspace"],
                          "registries": True, "runs_on": ("node",), "restores": "node", "memory": 3},
    # the compiler the project's own `astro` depends on is in the packages the setup restores: Daodan's script calls its `parse`,
    # run as `daodan-astro` (`entry_points/astro.py`)
    "astro": {"files": [NODE, (None, None, "astro_templates.mjs")],
              "setup": [UNPACK["node"], f"cp {IN}/astro_templates.mjs {T}/astro_templates.mjs"
                                        f" && printf '%s\\n' '#!/bin/sh' 'exec node {T}/astro_templates.mjs \"$@\"' > {T}/bin/daodan-astro"
                                        f" && chmod 755 {T}/bin/daodan-astro"],
              "registries": True, "runs_on": ("node",), "restores": "node", "memory": 3},
    # `named`: the hosts an answer names that its run did not reach (`reach`): a preset the project's config extends
    "renovate": {"files": [NODE], "setup": [UNPACK["node"], _npm("renovate@44.239.1")], "registries": True,
                 "named": renovate.asked},
    "compose": {"files": [(*compose.DOWNLOAD, "docker-compose")],  # Compose's own binary: it reads, no engine runs
                "setup": [f"cp {IN}/docker-compose {T}/bin/docker-compose && chmod 755 {T}/bin/docker-compose"]},
    "profiles": {"files": [(*profiles.KUSTOMIZE, "kustomize.tar.gz"), (*profiles.SKAFFOLD, "skaffold"),
                           (*profiles.HELM, "helm.tar.gz")],
                 "setup": [f"tar -xzf {IN}/kustomize.tar.gz -C {T}/bin kustomize && chmod 755 {T}/bin/kustomize",
                           f"cp {IN}/skaffold {T}/bin/skaffold && chmod 755 {T}/bin/skaffold",
                           f"tar -xzf {IN}/helm.tar.gz -C {T} linux-amd64/helm"
                           f" && cp {T}/linux-amd64/helm {T}/bin/helm && chmod 755 {T}/bin/helm"]},
    # `configures`: the script of a configure, which stops at the first system package it lacks (`configure_packages`);
    # `presets`: the one that configures each preset
    "cmake": {"files": [], "setup": [], "configures": cmake.SCRIPT, "presets": cmake.LISTED},
    "meson": {"files": [], "setup": [], "configures": meson.SETUP},
    "make": {"files": [], "setup": []},  # the image's GNU Make
    "autotools-model": {"files": [], "setup": []},  # the image's autoconf, automake, libtool and GNU Make
    "just": {"files": [], "setup": []},
    "mise": {key: preparation.NEEDS["mise"][key] for key in ("files", "setup")},
    "task": {"files": [], "setup": []},
    # AntModel.java reads the verified Ant library. The project command uses the selected Ant release.
    "ant": {"files": [preparation.ANT, (None, None, ant.WRAPPER)],
            "setup": [preparation.UNPACK_ANT], "java": True},
    "clojure": {"files": [clojure.DOWNLOAD], "setup": [clojure.SETUP], "java": True},
    "maven": {"files": [], "setup": [], "java": True},
    "gradle": {"files": [], "setup": [], "java": True,
               "hosts": preparation.RESTORES["gradle"]["hosts"], "memory": 3, "asks": gradle.asked_jdk,
               "named": gradle.retry},
    "sbt": {"files": [], "setup": [], "java": True, "hosts": preparation.sbt.NEED["hosts"], "memory": 3},
    "dotnet": {"files": [], "setup": [],
               "env": {"DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1",
                       "DOTNET_SYSTEM_GLOBALIZATION_INVARIANT": "1"}, "runs_on": ("dotnet",)},
    "bazel": {"files": [], "setup": [],
              "env": {"USER": "daodan"},  # Bazel's GetUserName needs a label for the preparation's numeric UID.
              "hosts": ("bcr.bazel.build", "github.com", "objects.githubusercontent.com",
                        "release-assets.githubusercontent.com", "mirror.bazel.build", "codeload.github.com"),
              "memory": 3},
}


def fetched(url, sha256: str | None, name: str) -> Path:
    """`preparation.fetched`; a file with no URL is Daodan's own, beside the sources that use it (`OWN_FILES`)."""
    if callable(url):  # a file Daodan makes itself (`_modules`)
        return url()
    if url is None:
        return next((folder / name for folder in OWN_FILES if (folder / name).is_file()), SCRIPTS / name)
    return preparation.fetched(url, sha256, name)


def plan(tool: str, commands: list[dict], stated: list[dict] = (), restores=(), needs=()) -> tuple:
    """The setup command, the files it unpacks, the hosts beside the registries, the gaps known before it runs and the
    tools that install as root before it (`container.tool_phase`, `T3.A.6b`): the tool's own (`TOOLS`), the project's
    toolchains it runs on (`runs_on`, installed by mise, with the bundled Go for unpinned minimums it satisfies),
    what the commands name in `needs`
    (`preparation.NEEDS`), then the lines that restore the project's packages (`restores`). The setup runs as
    `container.NOBODY`; a need that installs into the image (`preparation.IMAGE_NEEDS`) keeps the preparation one, as
    root (tools None)."""
    spec = TOOLS[tool]
    bundled = {"go": preparation.NEEDS["go"]["version"]} if tool == "go" else None
    managers = {c.get("env", {}).get("DAODAN_WORKSPACE") for c in commands} if tool == "npm" else set()
    required = set(spec.get("runs_on", ()))
    if tool in preparation.MISE_HOSTS:
        required.add(tool)
    if tool in ("meson", "cmake"):
        required.add("ninja")
    if "bun" in managers:
        required.add("bun")
    asked = {*needs, *(n for c in commands for n in c.get("needs", ()))}
    required.update(asked & (preparation.cmake.PROJECT_MANAGERS | {"arm-none-eabi"}))
    jdk = preparation.jvm.wanted_jdk(preparation.jvm.for_tool(stated, tool)) if spec.get("java") else None
    requests = [*(item for item in stated if item.get("tool") in required), *([jdk] if jdk else ())]
    chains = preparation.toolchains(requests, required=required, bundled=bundled)
    supplied = preparation.mised_tools(requests, required=required)
    asked.difference_update(supplied)
    needs = preparation.setup(asked)
    phase = "prepare" if spec.get("registries") or needs["lines"] or chains["lines"] or restores or any(
        c.get("phase") == "prepare" for c in commands) else "execute"
    tools = None if asked & set(preparation.IMAGE_NEEDS) else {"lines": needs["lines"], "caps": needs["caps"]}
    # Keep Go's archive only when the project declared a minimum that the bundled Go satisfies.
    replaced = tool == "go" and "go" in supplied
    bundled_jdk = bool(spec.get("java")) and "java" not in supplied
    lines = [f"mkdir -p {T}/bin {ENV['HOME']}", *([] if replaced else spec["setup"]),
             *((preparation.UNPACK_JDK,) if bundled_jdk else ()), *chains["lines"],
             *(needs["lines"] if tools is None else ()), *restores]
    if managers & {"yarn", "pnpm"}:
        lines.append(preparation.COREPACK_INSTALL)
    registries = preparation.NODE_REGISTRIES if managers - {None} else ()
    # Tool archives carry upstream uid/gid values. Kiri needs only the files and modes in its state volume.
    mercury = any(c.get("env", {}).get("DAODAN_MERCURY") for c in commands)
    if mercury:
        from daodan.core.premap.mercury_readers import HOME
        lines.append(f"mkdir -p {HOME} && tar --no-same-owner -xzf {IN}/mercury.tgz -C {HOME} --strip-components=1")
    first = {"tool": tool, "argv": ["sh", "-c", " && ".join(f"( {line} )" for line in lines)], "cwd": ".",
             "env": {**ENV, "TAR_OPTIONS": "--no-same-owner"}, "phase": phase}
    files = [*([] if replaced else spec["files"]), *((JDK,) if bundled_jdk else ()), *chains["files"], *needs["files"]]
    if mercury:
        from daodan.core import stack_analyser
        files.append((stack_analyser.verified_archive, None, "mercury.tgz"))
    return (first, files,
            (*spec.get("hosts", ()), *chains["hosts"], *needs["hosts"], *registries), chains["gaps"], tools)


def _node(project: Path, refused=(), toolchains=()) -> dict:
    """The restore of the Node packages the copy of the project holds (`preparation.node_prepare`), from the
    manifests and lockfiles the snapshot perimeter walks; a folder the pre-map `refused` (`preparation.refusals`: a
    `yarn.lock` entry outside the copy) does not restore."""
    return preparation.node_prepare(preparation.perimeter_files(project),
                                    lambda rel: (project / rel).read_text(encoding="utf-8", errors="replace"), refused,
                                    runtime_roots=(), toolchains=toolchains)


def prepared(project: Path, commands: list[NativeCommand], toolchains=(), refused=()) -> tuple:
    """What one container run of a tool's `commands` over `project` is given before it starts (`runner`): the files
    the commands carry (`{name: text}`, at `IN/name` beside the tool's own: a list too long for an argument), the
    commands it runs (the setup of `plan`, with the restore of `_node` where the tool `restores` the Node packages,
    then each command in the container's environment, a JVM tool's on the selected JDK with the JVM's home at HOME), the
    files the setup unpacks, the hosts beside the registries, the gaps known before it runs (the toolchains, a package
    folder no restore installs), the tools that install as root first and the options of the restore
    (`node_preparation.options`)."""
    tool = commands[0]["tool"]
    if tool not in TOOLS or any(c["tool"] != tool for c in commands):
        raise ValueError(f"no container setup for the tool {tool}")
    spec = TOOLS[tool]
    carried = {name: text for c in commands for name, text in (c.get("inputs") or {}).items()}
    if any("/" in name or name in ("", ".", "..") for name in carried):
        raise ValueError(f"a file a command carries is a name, not a path: {sorted(carried)}")
    commands = [{k: v for k, v in c.items() if k != "inputs"} for c in commands]
    restored = _node(project, refused, toolchains) if spec.get("restores") == "node" else {"lines": [], "hosts": (), "gaps": []}
    restore_lines, shared = (node_preparation.options(restored, toolchains, install_runtime=True) if spec.get("restores") == "node"
                             else (restored["lines"], {}))
    first, files, hosts, gaps, tools = plan(tool, commands, toolchains, restore_lines, restored.get("needs", ()))
    runtime = restored.get("runtime", {})
    files = list(dict.fromkeys([*files, *runtime.get("files", ())]))
    hosts = (*hosts, *runtime.get("hosts", ()))
    gaps = [*gaps, *runtime.get("gaps", ())]
    ran = [first, *({**c, "env": {**ENV, **spec.get("env", {}), **(c.get("env") or {})},
                     **({"argv": ["sh", "-c", f'{preparation.JAVA_USER_HOME}; exec "$@"',
                                 c["tool"], *c["argv"]]}
                        if spec.get("java") else {})} for c in commands)]
    return carried, ran, files, (*hosts, *restored["hosts"]), [*gaps, *restored["gaps"]], tools, shared


def setup_gaps(said: str, stderr: str) -> list[dict]:
    """The gaps a run's setup states on its first answer (`preparation.log_gaps`): in the log of the preparation
    (`said`: the tools that install as root before it, and the packages' lifecycle scripts, `generate`) and in its
    `stderr`."""
    return preparation.log_gaps(f"{said}\n{stderr}")


def runner(manifest: Path, engine=None, toolchains: list[dict] = ()) -> CommandRunner:
    """`runner(commands, toolchains) -> results` for `premap.derive`: see the module's docstring. `toolchains`,
    entries of the pre-map's facet, are installed by mise first where the tool runs on them; `toolchains` given
    here is the default when the caller passes none (an analyzer, which holds the pre-map)."""
    from daodan.core import container
    from daodan.core.snapshot_store import open_snapshot
    manifest = Path(manifest).resolve()
    with open_snapshot(manifest) as store:
        project = Path(store["root"])

    default = toolchains

    def run(commands: list[NativeCommand], toolchains=(), refused=()) -> list[CommandResult]:
        toolchains = toolchains or default
        carried, ran, files, hosts, gaps, tools, shared = prepared(project, commands, toolchains, refused)
        tool = commands[0]["tool"]
        spec = TOOLS[tool]

        def reach(named, answers: list[dict]) -> list[dict]:
            """The hosts the answers name (`TOOLS`' `named`): the user's requests (`approval_required`, the result
            standing) or `host_denied` (`egress.collect`). A command no longer runs again for an approved one: every
            command is behind the proxy, which opens it in the run itself (`T1.F.3`)."""
            found = [host for answer in answers[1:] for host in named(answer)]
            declarations = [{"host": host, "port": "443"} for host in dict.fromkeys(found)]
            asked, denied = egress.collect(str(project.resolve()), declarations, proxy_refused=False)
            return [gap for gap in denied if gap not in gaps] + egress.approval_gap(asked, "ran")

        def contained(given: list[dict], allowed: tuple, out: str, carried=carried, files=files, tools=tools,
                      **more) -> dict:
            with tempfile.TemporaryDirectory(prefix="daodan-inputs-") as scratch:
                written = {}
                for name, text in carried.items():
                    (Path(scratch) / name).write_bytes(text.encode("utf-8"))
                    written[f"{IN}/{name}"] = Path(scratch) / name
                return container.run_commands(
                    project, given, image=spec.get("image", IMAGE), out_dir=manifest.parent / "premap-runs" / out,
                    values=spec.get("values", False), engine=engine, env=ENV,
                    inputs=lambda: {**{f"{IN}/{name}": fetched(url, sha, name) for url, sha, name in files}, **written},
                    registries=container.REGISTRIES + tuple(dict.fromkeys(allowed)),
                    memory=int(spec.get("memory", 2) * 2**30), timeout=SECONDS, tools=tools, **shared, **more)

        from daodan.core import egress
        waiting, said = egress.preflight(str(project.resolve()), hosts)  # a host of the tool nobody decided: no run
        if waiting:
            raise container.Gap(said[0]["detail"], "answer in the app, then analyze again", said)
        result = contained(ran, hosts, tool)
        if result["state"] == "gap":
            raise container.Gap(result["cause"], result["remedy"], result.get("gaps") or ())
        if result["state"] == "timeout":  # the execution's own limit: the phase writes no cause for it
            raise RuntimeError(f"the commands of the {tool} container run did not end in their {SECONDS} seconds")
        if result["state"] != "done":
            raise RuntimeError(f"the {tool} container run ended {result['state']}: {result.get('cause')}")
        answers = result.get("results") or []
        if not answers or answers[0]["returncode"] != 0:
            raise RuntimeError(f"the {tool} setup failed: "
                               f"{quoted(answers[0]['stderr'] if answers else '')[-400:] or 'no answer'}")
        # the preparation's gaps ride on the first answer, the tools' and the lifecycle scripts' (`generate`) on the log
        # of the preparation
        began = Path(result["record"]).parent / "prepare.log" if result.get("record") else None
        said = began.read_text(encoding="utf-8", errors="replace") if began and began.is_file() else ""
        gaps += setup_gaps(said, answers[0]["stderr"])
        gaps += result.get("gaps") or ()  # what the copy left out (`container.copy_perimeter`)
        runs = [result] * len(answers)  # the run each answer comes from: its copy's root and its memory limit
        if spec.get("named"):
            gaps += reach(spec["named"], answers)
        # A command whose build needs a newer JVM than the image's (`asks`) runs once more on the JDK it names:
        # mise installs it in the setup, and the command runs with it as JAVA_HOME.
        asked = [(n, spec["asks"](answers[n]["stderr"] + answers[n]["stdout"], toolchains))
                 for n, answer in enumerate(answers) if n and answer["returncode"] != 0] if spec.get("asks") else []
        asked = [(n, found) for n, found in asked if found]
        if asked:
            (jdk, said), chains = asked[0][1], preparation.toolchains([asked[0][1][0]])
            files.extend(item for item in chains["files"] if item not in files)
            home = (f'for j in {T}/mise/installs/java/*/bin/java; do [ -x "$j" ] && JAVA_HOME="${{j%/bin/java}}"; '
                    "done; export JAVA_HOME; ")
            setup = {**ran[0], "phase": "prepare", "argv": ["sh", "-c", " && ".join(
                [ran[0]["argv"][2], *(f"( {line} )" for line in chains["lines"])])]}
            again = contained([setup, *({**ran[n], "argv": [*ran[n]["argv"][:2], home + ran[n]["argv"][2],
                                                            *ran[n]["argv"][3:]]} for n, _ in asked)],
                              (*hosts, *chains["hosts"]), f"{tool}-jdk")
            gaps += chains["gaps"] + ([{**said, "path": ran[asked[0][0]]["cwd"]}] if said else [])
            if again["state"] != "done" or len(again.get("results") or []) != len(asked) + 1:
                gaps.append({"kind": "jdk_from_build_error", "detail": f"{tool}: the run again on JDK "
                             f"{jdk['version']}, which the build asks for, did not happen: {again.get('cause')}"})
            else:
                gaps += preparation.missing(again["results"][0]["stderr"])
                for (n, _), answer in zip(asked, again["results"][1:]):
                    answers[n], runs[n] = answer, again
        # A configure that failed (`configures`) runs again, its folder's commands with it, on an image where the
        # preparation installed what the build tool did not find (`configure_packages`). One whose restore, the command
        # before it, failed has its cause there: Ubuntu's packages do not take the place of the declared ones, nor where
        # it fails in the second run alone. One that passed runs again where no configure builds a program that its menu
        # entries open (`opens`): it can have left it out, for want of a window toolkit.
        made = [configure_packages.programs(answer["stdout"]) if answer["returncode"] == 0
                and {spec.get("configures"), spec.get("presets")} & {*command["argv"]} else set()
                for command, answer in zip(commands, answers[1:])]
        built = set().union(*made)
        lost = [(command, own) for before, command, restored, answer, own in zip(
                    [{}, *commands], commands, answers, answers[1:], made)
                if spec.get("configures") in command["argv"] and answer["returncode"] not in (137, None)
                and (answer["returncode"] != 0 or not built.issuperset(command.get("opens", ())))
                and not (before.get("phase") == "prepare" and restored["returncode"] != 0)]
        stopped = {command["cwd"] for command, _ in lost}
        if stopped:
            chosen = [n for n, command in enumerate(commands, start=1) if command["cwd"] in stopped]
            taken = [{**commands[n - 1], "needs": [*commands[n - 1].get("needs", ()), "configure-packages"]} for n in chosen]
            # each is told the menu's programs but those that another configure builds: a round never trades its own away
            rounds = [{**command, "phase": "prepare", "argv": [
                "python3", "-I", f"{IN}/configure_packages.py", container.WORKDIR, IN,
                "/".join(name for name in command.get("opens", ()) if name not in built - own), *command["argv"]]}
                for command, own in lost]
            carried, ran, files, hosts, more, tools, _ = prepared(project, [*taken, *rounds], toolchains, refused)
            again = contained(ran, hosts, f"{tool}-packages", carried, files, tools, keep_root=True)
            said = again.get("results") or []
            gaps += [gap for gap in [*more, *(again.get("gaps") or ())] if gap not in gaps]
            tried = said[len(taken) + 1:]
            restores = [answer for n, answer in zip(chosen, said[1:])
                        if commands[n - 1].get("phase") == "prepare" and answers[n]["returncode"] == 0]
            broken = next((answer for answer in (*said[:1], *restores, *tried) if answer["returncode"] != 0), None)
            if again["state"] != "done" or len(said) != len(ran) or broken:
                cause = again.get("cause") or (f"its commands did not end in their {SECONDS} seconds"
                                               if again["state"] == "timeout" else
                                               quoted(broken["stderr"] if broken else "")[-400:])
                gaps.append({"kind": "system_packages_failed", "detail": f"{tool}: the run that installs the system "
                             f"packages of {', '.join(sorted(stopped))} did not end: {cause}"})
            else:
                installed = []  # the execution has them all, and each folder is configured with those of the others too
                for command, answer in zip(rounds, tried):
                    one = configure_packages.answer(answer["stdout"])
                    installed += one["packages"]
                    gaps += [gap for gap in configure_packages.gaps(tool, command["cwd"], one) if gap not in gaps]
                for n, answer in zip(chosen, said[1:]):
                    if answers[n]["returncode"] != 0 or answer["returncode"] == 0:  # never a good answer for a worse one
                        if spec.get("presets") in commands[n - 1]["argv"]:
                            answer = {**answer, "stdout": cmake.kept(answers[n]["stdout"], answer["stdout"])}
                        answers[n], runs[n] = {**answer, "packages": installed}, again
        # the limit of its run on each answer: what the gap of a killed command says
        return [{**answer, "root": runs[n + 1]["root"],
                 **({"memory": runs[n + 1]["memory"]} if runs[n + 1].get("memory") else {}),
                 **({"gaps": gaps} if n == 0 and gaps else {})} for n, answer in enumerate(answers[1:])]

    def by_tool(commands: list[NativeCommand], toolchains=(), refused=()) -> list[CommandResult]:
        from daodan.core import egress
        with egress.asking(commands[0]["tool"] if commands else ""):  # the tool's hosts are asked about together
            return run(commands, toolchains, refused)

    by_tool.uses_default_container = engine in (None, "daodan")  # "daodan" is the default engine too
    return by_tool
