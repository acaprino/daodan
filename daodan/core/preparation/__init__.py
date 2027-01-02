"""What a container run needs before its commands: the tools, the project's toolchains, and its dependencies.

Each technology has a specialist module in this package registered in `TECHNOLOGIES`. This module provides the shared
container base (`IMAGE`, `PATH`, `ENV`), `NEEDS` tool setup, `mise` toolchain resolution (`toolchains`, `mised_tools`),
the unified `RESTORES` registry (`restores`, `restore`, `rebuild`), gap parsers (`log_gaps`, `restore_gaps`,
`generation_gaps`, `missing`, `unreached`), and sha256-verified artifact downloads (`fetched`).
"""
from __future__ import annotations

from pathlib import Path
import posixpath
import re
import shlex

from daodan.core import versions
from daodan.core.analysis_services import quoted
from daodan.core.paths import project_first
from daodan.core.versions import narrow_prefix as _fuzzy, release_order as _release

from . import (
    ant,
    autotools,
    base,
    bazel,
    clojure,
    cmake,
    configure_packages,
    display,
    dotnet,
    go,
    jvm,
    just,
    make,
    meson,
    mise,
    node,
    pkgconfig,
    python,
    rust,
    sbt,
    task,
    tox,
    zig,
)
from .base import (
    Technology,
    GITHUB,
    HOME,
    IN as IN,  # public container input directory for runners and indexers
    JAVA_USER_HOME,
    JDK_HOME,
    JDK_IN,
    LIMIT,
    LOG,
    OUT,
    STATE,
    T,
    TEMURIN,
    UNPACK_JDK,
    UNPACK_UV,
    UV,
    WITHOUT,
    escapes,
    perimeter_files,
    refusal,
    refused,
    restore_line,
    restores_for,
)
from .jvm import (
    ANDROID,
    ANDROID_HOME,
    APP_COMPILE as JVM_COMPILE,
    JDK_VENDORS,
    PIDS as JVM_PIDS,
    PROGRAMS_MAP as JVM_PROGRAMS,
    android,
    asked_vendor,
    build_jdk_major,
    builders as jvm_builders,
    jdk_major,
    jdk_named,
    jdk_vendor,
    jvm_build,
    jvm_prepared,
    jvm_started,
    mise_version,
    vendor_key,
    vendor_label,
)
from .node import (
    BUN,
    BUN_INSTALL,
    COREPACK,
    COREPACK_INSTALL,
    COREPACK_MANAGERS,
    MISE_RUNNERS,
    NODE,
    NODE_PROGRAMS,
    NODE_REGISTRIES,
    NX_ENV,
    TOOLCHAINS as NODE_TOOLCHAINS,
    TURBO_ENV,
    corepack_managers,
    corepack_prepare,
    is_node_app,
    lerna_major,
    lock_document,
    locked_direct,
    node_prepare,
    node_restores,
    pnpm_lock_version,
    prepared_roots as node_prepared_roots,
)
from .python import (
    POETRY_VERSION,
    UV_ENV,
    VENVS,
    packaged,
    python_environment,
    python_environments,
    python_interpreter,
    python_locks,
    python_vcs,
    without,
)

# Registered technology specialists in the order their preparation and execution hooks run.
TECHNOLOGIES: dict[str, Technology] = {
    "python": python,
    "rust": rust,
    "go": go,
    "dotnet": dotnet,
    "jvm": jvm,
    "node": node,
    "cmake": cmake,
    "autotools": autotools,
    "make": make,
    "ant": ant,
    "mise": mise,
    "just": just,
    "task": task,
    "meson": meson,
    "bazel": bazel,
    "sbt": sbt,
    "zig": zig,
    "clojure": clojure,
    "tox": tox,
    "display": display,
}
for _name, _expert in TECHNOLOGIES.items():
    if not isinstance(_expert, Technology) or not callable(_expert.used):
        raise TypeError(f"{_name}: missing technology selection predicate")

IMAGE = "buildpack-deps:noble@sha256:890e8b5c0040e1deff5cc7dc7b4414e67069f79e3301afc4ec5bd49d64ef13e5"
PATH = ":".join([
    f"{T}/bin", f"{T}/node/bin", f"{T}/npm/bin", f"{T}/go/bin", f"{T}/rust/bin", f"{T}/cmake/bin",
    f"{STATE}/jdk/bin",
    "/usr/local/sbin", "/usr/local/bin", "/usr/sbin", "/usr/bin", "/sbin", "/bin", f"{T}/bun/bin",
    # Where `go install`, `cargo install`, `pip install --user` and `dotnet tool install -g` put a program in the
    # state volume, which a CI step may install for the tests: after the system's, as the project writes them.
    f"{STATE}/go/bin", f"{STATE}/cargo/bin", f"{HOME}/.local/bin", f"{HOME}/.dotnet/tools",
    # Qt 6's own programs in Ubuntu: a project that looks for `qmake` or `moc` by that name finds Qt 5's alone in
    # /usr/bin, `qtchooser`'s, and only where Qt 5 is there.
    "/usr/lib/qt6/bin",
])
ENV = {
    "PATH": PATH,
    "HOME": HOME,
    "GOPATH": f"{STATE}/go",
    "GOCACHE": f"{STATE}/go-build",
    "GOTELEMETRY": "off",
    "CARGO_HOME": f"{STATE}/cargo",
    "UV_CACHE_DIR": f"{STATE}/uv",
    "npm_config_cache": f"{STATE}/npm-cache",
    "npm_config_update_notifier": "false",
    "VCPKG_ROOT": f"{T}/vcpkg",
    "VCPKG_DISABLE_METRICS": "1",
    "VCPKG_BINARY_SOURCES": "clear",
    "CONAN_HOME": f"{STATE}/conan-home",
    **cmake.POLICY,
    **dotnet.FORWARD,
}

CPUS_ENV = "DAODAN_CPUS"


def resources(*experts, project: Path | None = None, least: int = 0, env: dict | None = None,
              shape: tuple[int, int] | None = None, max_cpus: int | None = None) -> dict:
    """One budget per run. Each specialist supplies its own controls, including for shared CI steps."""
    from daodan.core import container
    cpus, memory = shape or container.granted(max(least, container.WORKER), project)
    if max_cpus is not None:
        cpus = min(cpus, max_cpus)
    # once each: two experts of one project can share a control (tox's are Python's)
    variables = tuple(dict.fromkeys(key for expert in experts for key in getattr(expert, "WORKERS", ())))
    overrides = tuple(dict.fromkeys(key for expert in experts for key in getattr(expert, "WORKER_OVERRIDES", ())))
    return {"env": {**(ENV if env is None else env), CPUS_ENV: str(cpus)}, "memory": memory, "memory_exact": True,
            "workers": {"count": cpus, "variables": variables, **({"overrides": overrides} if overrides else {})}}


def worker_limits(variables: tuple[str, ...], overrides: tuple[str, ...] = ()) -> str:
    """Keep smaller positive counts. Only cap existing overrides when the native default follows affinity.
    GNU nproc honours OpenMP settings, including when a project uses it for make -j."""
    lines = []
    for key in (*variables, *overrides, "OMP_NUM_THREADS", "OMP_THREAD_LIMIT"):
        guard = "" if key in variables else f'[ -z "${{{key}+x}}" ] || '
        lines.append(guard + f'{{ [ "${{{key}:-0}}" -gt 0 ] 2>/dev/null && [ "${key}" -le "$DAODAN_CPUS" ] 2>/dev/null; }}'
                     f' || export {key}="$DAODAN_CPUS"')
    return "\n".join(lines)


def parallelism(count: int, variables: tuple[str, ...], overrides: tuple[str, ...] = ()) -> str:
    """Pin this shell and its children before any restore, build or test. An expert names the native
    worker controls for tools that count the whole machine. Preserve a smaller positive request.
    taskset takes CPU ids, not a count: take the first allowed ids, including non-contiguous sets."""
    lines = [
        "cpus=$(taskset -cp $$ 2>/dev/null | sed 's/.*: //' | tr , '\\n'"
        " | awk -F- '{for (i = $1; i <= ($2 == \"\" ? $1 : $2); i++) print i}'"
        f" | head -n {count} | paste -sd, -)",
        '[ -n "$cpus" ] && taskset -cp "$cpus" $$ > /dev/null || '
        '{ echo "Daodan could not set CPU affinity with taskset" >&2; exit 70; }',
        # nproc also honours OpenMP settings: those control one library, not the whole build.
        'DAODAN_CPUS=$(env -u OMP_NUM_THREADS -u OMP_THREAD_LIMIT nproc) || exit 70',
        'export DAODAN_CPUS',
        worker_limits(variables, overrides),
    ]
    return "\n".join(lines)


CMAKE = cmake.CMAKE
GO = go.ARCHIVE
RUST = rust.ARCHIVES
crates_root = rust.crates_root
ANT_VERSION, ANT_HOME, ANT, UNPACK_ANT = ant.VERSION, ant.HOME, ant.ARCHIVE, ant.UNPACK
IMAGE_NEEDS = ("git", "configure-packages")
MISE, MISE_ENV, TOOL_VERSIONS = mise.BINARY, mise.ENV, mise.TOOL_VERSIONS
JUST = just.ARCHIVE
TASK = task.ARCHIVE
SCREEN, ARCHIVES = display.SCREEN, display.ARCHIVES

NEEDS = {
    "node": node.NEED,
    "go": go.NEED,
    "just": just.NEED,
    "task": task.NEED,
    "mise": mise.NEED,
    "cmake": cmake.NEED,
    "meson": meson.NEED,
    "bazel": bazel.NEED,
    "zig": zig.NEED,
    "ant": ant.NEED,
    "sbt": sbt.NEED,
    "clojure": clojure.NEED,
    "dotnet": dotnet.NEED,
    "rust": rust.NEED,
    "uv": python.UV_NEED,
    "git": {
        "files": [],
        "setup": [
            "export DEBIAN_FRONTEND=noninteractive && apt-get -qq -o Acquire::Languages=none update"
            " && apt-get -qq install -y --no-install-recommends git"
        ],
        "hosts": ("http://deb.debian.org",),
        "version": "debian",
    },
    # The rounds that install what a configure lacks, their tables, and the pkg-config that records what it does not find
    "configure-packages": {
        "files": [(None, None, Path(configure_packages.__file__).name),
                  *((None, None, name) for name in dict.fromkeys(configure_packages.TABLES.values()))],
        "setup": [pkgconfig.SETUP],
        "version": "ubuntu",
    },
    "poetry": python.POETRY_NEED,
    "tox": tox.NEED,
    "cmdline-tools": jvm.CMDLINE_TOOLS_NEED,
}
COMPILERS = {f"arm-none-eabi-{c}": "arm-none-eabi" for c in ("gcc", "g++", "cc", "c++")}
MISE_HOSTS = {
    "node": ("nodejs.org",),
    "go": ("go.dev", "dl.google.com"),
    "python": GITHUB,
    "java": ("mise-java.jdx.dev", "api.adoptium.net", *GITHUB),
    "ruby": GITHUB,
    "rust": ("static.rust-lang.org", "sh.rustup.rs"),
    "dotnet": ("dot.net", "builds.dotnet.microsoft.com", "dotnetcli.azureedge.net"),
    "swift": ("download.swift.org",),
    "zig": ("ziglang.org",),
    "bun": GITHUB,
    "deno": GITHUB,
    "cmake": GITHUB,
    "bazel": GITHUB,
    "uv": GITHUB,
    "maven": GITHUB,
    "gradle": ("services.gradle.org", *GITHUB),
    # These use the same egress policy as the other backends. New hosts prompt on first use.
    "ant": (), "clojure": (), "sbt": (), "just": (), "task": (), "meson": (), "tox": (),
    "poetry": (), "pnpm": (), "yarn": (), "npm": (), "helm": (), "ninja": (),
    "conan": ("center2.conan.io",),
}
NATIVE_HOSTS = {"vcpkg": GITHUB, "arm-none-eabi": ()}
PROJECT_HOSTS = {**MISE_HOSTS, **NATIVE_HOSTS}
MISE_OWN = ("mise-versions.jdx.dev", *GITHUB)
# The official resolver of a tool's ranges, run in the container: `(files, command)`, the command printing the newest
# release that satisfies every range (`node.newest`: npm's semver over mise's list; `python.newest`: uv's PEP 440).
RESOLVERS = {
    "node": node.newest, "bun": node.newest, "deno": node.newest,
    "npm": node.newest, "go": node.newest, "dotnet": node.newest,
    "python": python.newest,
}
MINIMUMS = {"go": go.MINIMUMS}
CHANNELS = {"go": go.CHANNELS, "node": node.NVM}  # the names that mise does not take, as its own

RESTORES = {
    **jvm.RESTORES,
    **node.RESTORES,
    **python.RESTORES,
    "go": go.RESTORE,
    "dotnet": dotnet.RESTORE,
    "cargo": rust.RESTORE,
}


def setup(names) -> dict:
    """`{files, lines, registries, hosts, caps}` for `names`, in `NEEDS` order."""
    wanted_names = set(names)
    chosen = [NEEDS[name] for name in NEEDS if name in wanted_names]
    return {
        "files": [f for spec in chosen for f in spec["files"]],
        "lines": [
            f"{{ {line} ; }} >&2 || echo 'DAODAN-MISSING {name}@{NEEDS[name]['version']}' >&2"
            for name in NEEDS
            if name in wanted_names
            for line in NEEDS[name]["setup"]
        ],
        "registries": any(spec.get("registries") for spec in chosen),
        "hosts": tuple(dict.fromkeys(h for spec in chosen for h in spec.get("hosts", ()))),
        "caps": sorted({cap for spec in chosen for cap in spec.get("caps", ())}),
    }


def mised_tools(stated: list[dict], *, required=()) -> set[str]:
    """Project tools installed by mise, including those required without a version."""
    wanted, ranges, _gaps, _hosts = _requests(stated or (), {"go": NEEDS["go"]["version"]}, required)
    return {*wanted, *ranges}


def _imaged(item: dict) -> bool:
    """Whether `item` is an image's tag (a Dockerfile, a Compose file, a dev container): a tag that holds no version
    names a variant (`alpine`, `lts-alpine`), not a release (`premap/mercury_manifests.py`, `_image_version`)."""
    return base.imaged(item)


def _compatible_pin(tool: str, held: str, cand: str) -> str | None:
    """Merged narrower version when two exact pins agree (preserving optional JDK vendor prefix), else None."""
    if held == cand:
        return held
    h_pref, h_sep, h_bare = held.rpartition("-") if tool == "java" else ("", "", held)
    c_pref, c_sep, c_bare = cand.rpartition("-") if tool == "java" else ("", "", cand)
    if h_sep and c_sep and h_pref != c_pref:
        return None
    if tool == "java":
        h_bare, c_bare = h_bare.removeprefix("1."), c_bare.removeprefix("1.")
    if (same := _fuzzy(h_bare, c_bare)) is None:
        return None
    pref = h_pref or c_pref
    return f"{pref}-{same}" if pref else same


def _minimum_only(item: dict) -> bool:
    """Whether the minimum leaves version selection to an explicit request or the stable default."""
    return cmake.oldest(item) or rust.oldest(item)


def requests(stated) -> list[dict]:
    """Exclude minimum-only declarations before looking up the nearest version request."""
    return [item for item in stated or () if not _minimum_only(item)]


def _requests(stated, bundled: dict[str, str] | None = None, required=()) -> tuple[dict, dict, list, list]:
    """`(wanted, ranges, gaps, hosts)`: per tool the version or name mise installs, and the ranges its resolver turns
    into one; the declarations nothing installs; the JDK vendors' hosts. A pin and range must agree. Of two pins that
    disagree the first is installed: an image's comes after the project's own (`nearest_toolchains`), whoever read it first,
    and the developer's container only says what no other file does (`paths.project_first`).
    Names are resolved by mise and checked against the selected runtime in Kiri."""
    wanted, names, ranges, least, second, clashes, gaps, hosts_of = {}, {}, {}, {}, [], [], [], []
    unversioned = set(required)
    constrained = set()
    for item in sorted(project_first(stated), key=_imaged):
        tool, version = item.get("tool"), str(item.get("version") or "").strip()
        if (not version or _minimum_only(item)) and tool in PROJECT_HOSTS:  # the newest release is one the project takes
            unversioned.add(tool)
            continue
        constrained.add(tool)
        vendor = item.get("vendor") if tool == "java" else None
        row = JDK_VENDORS.get(jdk_vendor(vendor) or "")
        minimum = posixpath.basename(str(item.get("declared_in") or "").split("#")[0]) in MINIMUMS.get(tool, ())
        if minimum and tool == "go":
            version = version.removeprefix("go")
        version = version if _imaged(item) else CHANNELS.get(tool, {}).get(version, version)
        # Native publishers use calendar tags or Arm release identifiers. Their installer checks
        # the complete identifier against the upstream format before using it in a URL.
        kind = "pin" if tool in NATIVE_HOSTS and version[:1].isdigit() else versions.tool_request(version)
        exact = kind == "pin"
        ranged = kind == "range" or (minimum and not exact)  # a minimum is a version (`go.mod`), never a name
        why = (
            "no installer for this tool" if tool not in PROJECT_HOSTS else
            "a CI expression that Daodan cannot evaluate" if "${{" in version else
            "an image's tag, which names no release" if not ranged and not exact and _imaged(item) else
            f"a range, and no resolver of {tool}'s ranges is wired" if ranged and tool not in RESOLVERS else
            f"mise has no JDK of the vendor {vendor}" if vendor and not (row and row["mise"]) else None
        )
        if why:
            gaps.append({
                "kind": "toolchain_unavailable",
                "tool": tool,
                "version": version,
                **({"vendor": vendor} if vendor else {}),
                "path": item.get("declared_in"),
                "detail": f"{tool} {version}: {why}",
            })
            continue
        if ranged:
            ranges.setdefault(tool, {}).setdefault(version, item)
            continue
        version = mise_version(item) if vendor else version
        if not exact:  # a name, mise's as written
            if names.setdefault(tool, version) != version:
                clashes.append((item, version))
            elif row:
                hosts_of += row["hosts"]
        elif minimum:
            least[tool] = max(least.get(tool, version), version, key=_release)
        elif (held := wanted.setdefault(tool, version.lstrip("v"))) != version.lstrip("v"):
            cand = version.lstrip("v")
            if (same := _compatible_pin(tool, held, cand)) is not None:
                wanted[tool] = same
                if row:
                    hosts_of += row["hosts"]
            else:
                second.append((item, version))
        elif row:
            hosts_of += row["hosts"]
    for tool, version in least.items():
        if tool not in wanted and tool in ranges:
            # A minimum (e.g. `go.mod` `go 1.23`) composes with a CI range (e.g. `1.24.x`) as `>=1.23`, not a 1.23.x pin.
            ranges[tool].setdefault(f">={version.lstrip('v')}", {})
            continue
        installed = (bundled or {}).get(tool)
        if tool not in wanted and installed and _release(installed) >= _release(version):
            continue
        if tool not in wanted or _release(wanted[tool]) < _release(version):
            wanted[tool] = version.lstrip("v")
    named = {tool: name for tool, name in names.items() if tool not in wanted}
    # A minimum (e.g. `go.mod`) may have raised `wanted[tool]` to a release that now satisfies an earlier second pin.
    second = [
        (item, version) for item, version in second
        if _compatible_pin(item["tool"], wanted[item["tool"]], version.lstrip("v")) is None
    ]
    second += [(item, version) for item, version in clashes if item["tool"] in named]
    wanted.update(named)
    gaps += [
        {
            "kind": "toolchain_unavailable",
            "tool": item["tool"],
            "version": version,
            "path": item.get("declared_in"),
            "detail": f"{item['tool']} {version}: {item['tool']} {wanted[item['tool']]} runs these commands:"
                      " one version per tool per run",
        }
        for item, version in second
    ]
    # A range alongside a pin is still a constraint. Delegate partial intersections to the native
    # resolver with both requests, so a fuzzy pin can never widen a narrower declaration.
    for tool in sorted((wanted.keys() & ranges.keys()) - named.keys()):
        pin = wanted[tool]
        decisions = {text: versions.constrain_tool(tool, pin, text) for text in ranges[tool]}
        conflict = next((text for text, decision in decisions.items() if decision == "conflict"), None)
        if conflict is not None:
            gaps.append({"kind": "toolchain_unavailable", "tool": tool, "version": pin,
                         "path": ranges[tool][conflict].get("declared_in"),
                         "detail": f"{tool} {pin} is incompatible with {conflict}"})
            del wanted[tool], ranges[tool]
        elif "resolve" in decisions.values():
            ranges[tool][wanted.pop(tool)] = {}
    # Keep an absent constraint distinct from a declaration we couldn't satisfy (and from an explicit channel).
    for tool in sorted(unversioned - constrained):
        if tool in PROJECT_HOSTS:
            wanted[tool] = None
        else:
            gaps.append({"kind": "toolchain_unavailable", "tool": tool, "version": "", "path": None,
                         "detail": f"{tool}: no installer for this tool"})
    return wanted, {tool: list(asked) for tool, asked in ranges.items() if tool not in wanted or tool in named}, gaps, hosts_of


def _install(tool: str, version: str | None, said: str, mise_cmd: str, bin_dir: str, resolve: str = "", *, required=False) -> str:
    """The line installing `tool` at `version` with mise and wrapping its programs in `bin_dir`; with `version` None,
    at the release `resolve` leaves in `$v`. A failure says `DAODAN-MISSING <said>`."""
    word, inner = (f"{tool}@{version}",) * 2 if version else (f'{tool}@"$v"', f"{tool}@'\"$v\"'")
    wrap = (
        f'dirs=$({mise_cmd} bin-paths {word}) && [ -n "$dirs" ] && written= && for d in $dirs; do'
        ' for b in "$d"/*; do [ -f "$b" ] && [ -x "$b" ] || continue; n=${b##*/};'
        ' case "$n" in *[!a-zA-Z0-9._+-]*) continue;; esac;'
        f" printf '#!/bin/sh\\nexec env {mise_cmd} x {inner} -- %s \"$@\"\\n' \"$n\" > {bin_dir}/.$n.tmp"
        f" && chmod 755 {bin_dir}/.$n.tmp && mv -f {bin_dir}/.$n.tmp {bin_dir}/$n || exit 70;"
        ' written=yes; done; done && [ "$written" = yes ]'
    )
    failure = f"echo {shlex.quote(f'DAODAN-MISSING {said}')} >&2"
    if required:
        failure = f"{{ {failure}; exit 1; }}"
    return f"{{ {resolve}{mise_cmd} install {word} >&2 && {wrap}; }} || {failure}"


def toolchains(stated: list[dict], *, required=(), bundled: dict[str, str] | None = None,
               bin_dir: str = f"{T}/bin", checked=()) -> dict:
    """Install each declared request and the newest stable release of any other required project tool. A tool in
    `checked` is one whose manager checks the range again (uv): where the resolver knows no release of it, the latest
    is installed for the manager to take or leave."""
    wanted, ranges, gaps, hosts_of = _requests(stated, bundled, required)
    supplied = {"bundled": [tool for tool in bundled if tool not in {*wanted, *ranges}]} if bundled else {}
    if not wanted and not ranges:
        return {"files": [], "lines": [], "hosts": (), "gaps": gaps, **supplied}
    mise_cmd = f"MISE_DATA_DIR={T}/mise MISE_YES=1 {T}/bin/mise"
    use_mise = bool(ranges or wanted.keys() - NATIVE_HOSTS.keys())
    files, lines = ([MISE], list(NEEDS["mise"]["setup"])) if use_mise else ([], [])
    if bin_dir != f"{T}/bin":
        lines.append(f"mkdir -p {bin_dir}")
    # the ranges first: their resolvers run on Daodan's own uv, before a stated `uv` is wrapped in `T/bin`
    for tool, asked in sorted(ranges.items()):
        said = f"{tool}@{','.join(''.join(text.split()) for text in asked)}"  # one word, as `MISSING` reads it
        name = wanted.pop(tool, None)
        if name:
            said += "," + name
        needed, newest = RESOLVERS[tool](tool, asked, said, mise_cmd, named=name)
        files += [file for file in needed if file not in files]
        if tool in checked and not name:
            newest = f"{{ {newest}; }} 2>/dev/null || {mise_cmd} latest {tool}"
        # Never fall back to the image's runtime when the selected channel violates the range.
        lines.append(_install(tool, None, said, mise_cmd, bin_dir, f"v=$({newest}) && ", required=bool(name)))
    if {"meson", "tox", "conan"} & wanted.keys():
        # mise's PyPI backend uses uv when available. It must precede project tool installation.
        if UV not in files:
            files.append(UV)
        lines.append(UNPACK_UV)
    for tool, version in sorted(wanted.items()):
        if tool in NATIVE_HOSTS:
            installer = Path(__file__).with_name("native_tools.py").read_text(encoding="utf-8")
            request = version or "latest"
            command = shlex.join(["python3", "-I", "-c", installer, tool, request, T, bin_dir])
            error = shlex.quote(f"DAODAN-MISSING {tool}@{request}")
            lines.append(f"{command} >&2 || {{ echo {error} >&2; exit 1; }}")
            continue
        backend = "pypi:tox" if tool == "tox" else tool
        if version is not None:
            lines.append(_install(backend, version, f"{tool}@{version}", mise_cmd, bin_dir))
            continue
        # Resolve once online. Only the concrete release reaches install, bin-paths and offline execution.
        # The supported backends return dotted numbers, optionally with a numeric JDK build (+N).
        resolve = (f"v=$({mise_cmd} latest {backend}) && "
                   'case "$v" in ""|[!0-9]*|*[!0-9.+]*|*..*|*.+*|*+*+*|*+*.*|*[.+]) false;; *) true;; esac && '
                   f'echo "DAODAN-RESOLVED {tool}@$v" >&2 && ')
        # the index has a CMake of its own for the projects that take it (`indexers.clang.wanted_cmake`)
        lines.append(_install(backend, None, f"{tool}@latest", mise_cmd, bin_dir, resolve,
                              required=tool != "cmake" or tool in required))
        if tool == "java":
            lines[-1] += (f'; home=$({mise_cmd} where "java@$v") && test -x "$home/bin/java"'
                          f' && ln -sfn "$home" {T}/mise/default-jdk || exit 70')
    chosen = sorted({*wanted, *ranges})
    hosts = tuple(dict.fromkeys([*(MISE_OWN if use_mise else ()),
                                *(h for tool in chosen for h in PROJECT_HOSTS[tool]), *hosts_of]))
    return {"files": files, "lines": lines, "hosts": hosts, "gaps": gaps, **supplied}


def restores(files) -> dict[str, list[str]]:
    """Per manager, the folders among `files` where its dependency restore runs."""
    return restores_for(RESTORES, python.requirements_only(files))


def restore(
    manager: str,
    folders: list[str],
    unlocked: bool = False,
    *,
    scoped: bool = False,
    project_python: bool = False,
) -> str:
    """Shell line restoring `manager`'s dependencies across `folders`."""
    return restore_line(RESTORES, manager, folders, unlocked, scoped=scoped, project_python=project_python)


def rebuild(manager: str, folders: list[str], *, scoped: bool = False) -> str:
    """Shell line running `manager`'s package lifecycle scripts (`rebuild`) across `folders` (`node._rebuild`)."""
    return node._rebuild(manager, folders, scoped=scoped)


def local_dependencies(files, read, family: str) -> list[dict]:
    """`local_dependency_refused` gaps for local paths outside the project copy in `node` or `python` manifests."""
    if family == "node":
        return node.local_dependencies(files, read)
    if family == "python":
        return python.local_dependencies(files, read)
    return []


def refusals(record: dict) -> list[dict]:
    """`local_dependency_refused` gaps from `yarn.lock` entries in `record`."""
    return [
        gap for gap in record.get("gaps") or ()
        if gap.get("kind") == "local_dependency_refused" and posixpath.basename(gap.get("file") or "") == "yarn.lock"
    ]


def declared(record: dict) -> dict:
    """`{hosts, where}` of package registries/feeds/VCS hosts declared on pre-map `units`."""
    from urllib.parse import urlsplit

    where: dict[str, set] = {}
    for unit in record.get("units") or ():
        for url in unit.get("registries") or ():
            try:
                host = urlsplit(url).hostname
            except ValueError:
                continue
            for name in GITHUB if host == "github.com" else (host,) if host else ():
                where.setdefault(name, set()).add(unit.get("manifest") or unit["root"])
    return {"hosts": tuple(sorted(where)), "where": {host: sorted(files) for host, files in sorted(where.items())}}


# The log block written by base.report_failure ends with the same phase that opened it.
# A tool's output can contain another phase's failure. Keep the inner start visible to findall.
FAILURE = re.compile(r"(?=DAODAN-(RESTORE|PARTIAL|VCS|GENERATE)-FAILED (\S+) (.+)\n((?:.*\n)*?)DAODAN-\1-END)")
# A regular expression over a restore's log, text with no grammar. The run's gateway refuses a host with the TLS alert
# access_denied, which each client words its own way (OpenSSL "tlsv1 alert access denied", its reason
# TLSV1_ALERT_ACCESS_DENIED, Java "fatal alert: access_denied", rustls "fatal alert: AccessDenied", Go "tls: access
# denied"), and plain HTTP with 403.
UNREACHED = re.compile(
    r"dns error|lookup address|no such host|name resolution|Name or service not known|"
    r"resolve host|UnknownHost|ENOTFOUND|"
    r"EAI_AGAIN|ECONNREFUSED|ECONNRESET|ETIMEDOUT|Connection refused|Connection reset|timed out|"
    r"Connect to |client error \(Connect\)|tunnel|proxy|403 Forbidden|status code 403|"
    r"alert[ _:]+access[ _]?denied|tls: access denied|"
    r"Unable to load the service index",
    re.I,
)
MISSING = re.compile(r"DAODAN-MISSING (\S+)@(\S+)(?: (.+))?")


def failure_gaps(stderr: str) -> tuple[list[dict], list[dict]]:
    """Return restore and generation failures separately, counting a failed install only once."""
    found = {"RESTORE": [], "PARTIAL": [], "VCS": [], "GENERATE": []}
    for phase, manager, folder, lines in FAILURE.findall(stderr or ""):
        detail = " | ".join(line.strip() for line in quoted(lines).splitlines() if line.strip())[:600]
        found[phase].append((manager, folder, detail))
    restore = [
        *({"kind": "restore_failed", "manager": manager, "path": folder, "detail": detail}
          for manager, folder, detail in [*found["RESTORE"], *found["PARTIAL"]]),
        *({"kind": "vcs_not_installed", "manager": manager, "path": folder,
           "detail": f"installed without the VCS requirements the project declares: {detail}"}
          for manager, folder, detail in found["VCS"]),
    ]
    failed = {(manager, folder) for manager, folder, _ in found["RESTORE"]}
    generation = [
        {"kind": "generation_failed", "manager": manager, "path": folder, "detail": detail}
        for manager, folder, detail in found["GENERATE"] if (manager, folder) not in failed
    ]
    return restore, generation


def restore_gaps(stderr: str) -> list[dict]:
    return failure_gaps(stderr)[0]


def generation_gaps(stderr: str) -> list[dict]:
    return failure_gaps(stderr)[1]


def unreached(gaps: list[dict], declared_hosts: dict) -> list[dict]:
    return [
        {
            "kind": "host_unreachable",
            "host": host,
            "declared_in": files,
            "path": gap["path"],
            "detail": f"the restore of {gap['path']} could not reach {host}, declared in {', '.join(files)}: "
                      f"{gap['detail'][:400]}",
        }
        for gap in gaps
        if gap["kind"] in ("restore_failed", "vcs_not_installed") and UNREACHED.search(gap["detail"])
        for host, files in declared_hosts["where"].items()
        if re.search(rf"(?<![\w.-]){re.escape(host)}(?![\w-])", gap["detail"])
    ]


def missing(stderr: str) -> list[dict]:
    said: dict[tuple[str, str], str] = {}
    for tool, version, why in MISSING.findall(stderr or ""):
        said.setdefault((tool, version), why.strip())
    return [
        {
            "kind": "toolchain_unavailable",
            "tool": tool,
            "version": version,
            "detail": f"{tool} {version}: "
                      + (quoted(why)[:600] or "the preparation could not install it (its output is in the run's log)"),
        }
        for (tool, version), why in said.items()
    ]


def log_gaps(log: str) -> list[dict]:
    """The gaps a preparation's log states: the toolchains it could not install (`missing`), the restores and the
    packages' lifecycle scripts that failed (`failure_gaps`)."""
    restore, generation = failure_gaps(log)
    return [*missing(log), *restore, *generation]


def fetched(url: str, sha256: str, name: str) -> Path:
    """Download `url` once into Daodan's shared preparation cache and verify its sha256."""
    from daodan.core import container
    from daodan.core.engine_tools import download, shared_engine_dir

    target = shared_engine_dir("preparation") / sha256[:16] / posixpath.basename(url)
    try:
        if not target.is_file():
            download(url, target, sha256=sha256)
    except (OSError, ValueError) as error:
        raise container.Gap(f"{url} could not be downloaded and verified: {error}", "check the network") from error
    return target
