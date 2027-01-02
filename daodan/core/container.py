#!/usr/bin/env python3
"""Run one command in a container over a disposable copy of the snapshot perimeter.

`run_in_container` is the one operation the dynamic step, the indexers that must build a
project and the dynamic reviews share. Its guarantees:

1. The project's code runs only in the container, never on the host.
2. The container gets a copy of the files the snapshot perimeter walks and of those Git
   tracks, dot directories included, as a tar through `cp -`; what Git ignores stays out,
   and a link Git tracks is that link only when it leads inside the project
   (`copy_perimeter`). No file is left out for its name or its content (the owner's rule of
   10 December 2026: what is in the project is in the copy; a secret is masked where a text
   leaves for a model, `secret_mask`): a module named `secrets.rs`, a test's `*.pem`, an
   `.npmrc` are what the build reads. The values of its `.env` files are read only in a
   container of Daodan's (`dotenv_values`) and masked in what the run keeps (`masker`).
   The project is never mounted or written;
   declared outputs come back through `cp <container>:<path> -` into a folder outside it.
3. Every phase that runs the project's code (the preparation, the lifecycle scripts, the
   execution) is on the run's internal network, whose only way out is a proxy that reaches
   port 443 of the hosts `egress` allows, and an apt archive's files at port 80 (`PROXY_SCRIPT`,
   `start_proxy`): it answers every name with its own address (`name_resolver`), so no program is told about it; an
   optional preparation runs before the execution. The preparation hands execution only two named volumes, the copy at `/work`
   and the state at `/daodan/state` (`HOME` is there unless the caller gives one), made for
   the run and removed by name; execution starts from the same image, so anything else the
   preparation wrote is gone, and the engine keeps no image or layer of the run. Each volume
   name is on record in Daodan's cache before the volume exists, and so is the name of each
   container and network of the run (`hold`): the next run removes by name those a killed run
   left, its containers still running among them, never what a listing finds. Memory, swap, processes and time are
   limited, and no host variable reaches the container: only the `env` given, with no proxy
   variable among them.
4. Every phase appends a record (command, image, engine, limits, copy digest, duration,
   outcome) to `container-runs.jsonl` in the output folder.
5. Without an engine that can run, the operation returns a declared gap with cause and
   remedy, and never falls back to the host.

The services a run's tests reach (`beside`: the dynamic step's, for every observer) run beside
the execution in the shape of a Kubernetes pod: a pod container on the run's internal network holds one network
namespace, each service and the execution join it (`--network container:<pod>`), so the tests reach a
service at localhost, or at the name the pod's hosts give it, and outside only through the proxy. Before
preparation the engine pins registry images by digest and BuildKit builds local ones. The execution
starts once every service has an outcome (`start_services`). The steps a CI job
runs before its tests run at the end of the preparation, beside the services in the same pod.

The engine is reached only through a Docker-compatible command line (`create`, `cp`,
`start`, `rm`, `network`, `volume`). On every system it is always and only Daodan's own: Kiri at
a pinned version, never through Kiri's own app or installer, never the user's Docker, Podman or
Kiri, nor any other engine. Today it runs on Windows, in a WSL 2 distribution of its own under
the shared directory, and on Linux as root, in isolated namespaces of its own (`kiri_linux`,
with `pivot_root`, a `daemon` cgroup leaf and a copy of `/etc/resolv.conf`). Every WSL
distribution shares the VM's network namespace, where a Kiri builds and removes its nftables
table; Daodan's daemon runs in a namespace of its own, which pasta joins to the outside with
sockets, so it starts beside another Kiri and changes nothing of that shared namespace. On Linux
without root (`NO_KIRI_LINUX_USER`) and on macOS (`NO_KIRI_HERE`), every run is a gap until
Daodan's Kiri runs there, and `DAODAN_CONTAINER=off` leaves every run without an engine, a gap at
once (the test suites): `unavailable` says each.

Standard library only.
"""
from __future__ import annotations

import asyncio
import contextlib
import contextvars
import functools
from functools import lru_cache
import graphlib
import hashlib
import io
import ipaddress
import json
import lzma
import mmap
import os
import posixpath
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path, PureWindowsPath
from typing import Awaitable, BinaryIO, Callable, Collection, NamedTuple, Sequence
from urllib.parse import urlsplit

from daodan.core.analysis_services import Gap
from daodan import secrets  # noqa: E402
from daodan.core import compose_env, confinement  # noqa: E402
from daodan.core import egress  # noqa: E402
from daodan.core import egress_proxy  # noqa: E402
from daodan.core import run_store, tool_progress  # noqa: E402
from daodan.core.embedding_worker import shared_cache_dir  # noqa: E402
from daodan.core.engine_tools import engine_room  # noqa: E402
from daodan.core.paths import inside  # noqa: E402
from daodan.core.resolve_edges import _platform, download, free_memory, shared_engine_dir  # noqa: E402
from daodan.core.tree_scope import Perimeter, git_executable, program, run_git  # noqa: E402

RECORD_NAME = "container-runs.jsonl"
OFF_CAUSE = "container engine off (DAODAN_CONTAINER=off)"
WORKDIR = "/work"
STATE = "/daodan/state"  # with WORKDIR, what a preparation hands to execution
HOME = STATE + "/home"
# The names a run gives what it creates, `daodan-<kind>-<12 hex>` (a service's with `-<n>` after): the only names
# `sweep` removes of those a killed run left. A name is no source text: a regular expression reads it.
RUN_NAME = re.compile(r"daodan-(?:(?P<kind>[a-z]+)-)?[0-9a-f]{12}(?P<service>-[0-9]+)?")
IMAGE_NAME = re.compile(r"daodan-prepared-[0-9a-f]{12}")  # a preparation kept for its execution (`keep_root`)
VOLUMES = {"work", "state", "dns"}  # a run's volumes: the project, its state, the file that names its gateway
# The containers of a run (a phase's, the proxy, the pod and its services, the reader of the .env files, BuildKit's
# two) and its network.
CONTAINERS = {None, "proxy", "pod", "dotenv", "bkd", "bctl", "svc"}
NETWORKS = {"net"}
# A run's temporary folder (`run_scratch`): the copy of the project and the logs not checked yet. The only folders
# `sweep` removes, by this prefix as `tempfile` completes it: a name in the temporary folder, never a path, and as a
# name read by a regular expression.
SCRATCH = "daodan-copy-"
SCRATCH_NAME = re.compile(re.escape(SCRATCH) + "[a-z0-9_]+")


def run_name(name, kinds: set) -> bool:
    """Whether `name` is one a run gives to a thing of one of `kinds` (a service's number only on `svc`)."""
    found = RUN_NAME.fullmatch(name) if isinstance(name, str) else None
    return bool(found) and found["kind"] in kinds and (found["service"] is not None) == (found["kind"] == "svc")


def is_app_image(name: str) -> bool:
    """Whether `name` is a temporary project image built by `build_image` (`daodan-app-<12 hex>`)."""
    return (isinstance(name, str) and name.startswith("daodan-app-") and len(name) == 23
            and all(ch in "0123456789abcdef" for ch in name[11:]))
RESULTS = "/daodan/out/results"  # each command's code and streams, brought back by `run_commands`
PHASES = ("execute", "prepare")  # a command's phase (`run_commands`): the execution, the preparation
SCRIPT_ARG_CAP = 8 * 1024  # leave room for engine flags and quoting below Windows' command line and Linux's per-argument limits
# Preparation can write the state volume. Only execute the bytes held by this shell after checking the hash
# supplied in argv. The trusted image utilities stay off the project's tool path. Keep command stdin untouched.
SCRIPT_REFUSED = 125
SCRIPT_VERIFY = f"""unset _script _sum
if ! _script=$(PATH=/usr/bin:/bin cat "$1" && printf .) ||
   ! _sum=$(printf '%s' "${{_script%.}}" | PATH=/usr/bin:/bin sha256sum) ||
   [ "${{_sum%% *}}" != "$2" ]; then
    printf '%s\\n' 'Daodan could not verify the staged command script' >&2
    exit {SCRIPT_REFUSED}
fi
set --
eval "${{_script%.}}"
"""  # the final dot preserves trailing newlines through command substitution
OUTPUT_CAP = 2**30  # what the declared outputs of a run may hold together
OUTPUT_COPY_TIMEOUT = 300  # wall-clock seconds for one declared output, including the end of the stream
LOG_CAP = 2**26  # what one phase may print into its log, which is then read whole
WITHHELD = "output withheld"  # what stands for a text that could not be checked (`output_withheld` says why)
LOG_CUT = b"\n[daodan] the log is cut here: the container printed more than Daodan keeps of one phase\n"
BUILD_LOG_CAP = 2**21
BUILD_LOG_TAIL = 2**16
RUN_FILES = (RECORD_NAME, "prepare.log", "execute.log", "node-restore.log", "clone-node.log", "own.log")
STREAM_SLACK = 2**26  # what tar headers and padding may add to the files' bytes, and far more
HEADER_CAP = 2**13  # a pax or GNU long-name header: a 4096-byte path and the times fit
# A member name no system may receive as written: a Windows device, a character Windows refuses or a control.
UNSAFE_PART = re.compile(r'(?is)(con|prn|aux|nul|com[0-9]|lpt[0-9])(\..*)?|.*[\x00-\x1f\\:*?"<>|].*|.*[. ]')
# Daodan's canonical registries (`package-managers.json`), defined in `egress` and passed explicitly to `egress_proxy`
# (`egress_proxy` holds no default whitelist). An `http://<host>` entry is an apt archive (`egress_proxy`).
REGISTRIES = egress.REGISTRIES
PROXY_IMAGE = "python:3.13-alpine@sha256:9ef1a599f863231c3d91e941389bfdc4a2d6070557243d54df1a4e57015b960e"
PROXY_PORT = egress_proxy.TUNNEL_PORT  # where Daodan's own passive route, which has no network, asks for a tunnel
NOBODY = "65532:65532"  # the user and group a container of Daodan's own code runs as: no account of any image
CAPLESS = ("--cap-drop", "ALL")
UNPRIVILEGED = (*CAPLESS, "--user", NOBODY, "--security-opt", "no-new-privileges")  # Daodan's containers
# A preparation in three containers (`T3.A.6b`, capabilities measured by `https://github.com/acaprino/daodan/blob/3e5513e9/benchmarks/egress/modal_hardening.py`): the
# copy put in the volumes and given to `NOBODY` (`OWN`: Daodan's `chown` alone, no network); the tools of
# `preparation.NEEDS` installed into the state volume as root, without /work, with only the capabilities their
# recipes need (`tools`); the restore and the rest of the preparation as `NOBODY` with no capability (`RESTORE`).
OWN = ("--cap-drop", "ALL", "--cap-add", "CHOWN")
RESTORE = (*CAPLESS, "--user", NOBODY)
# A project's service runs as its image says, with no capability but those an entrypoint that makes its data folder
# and drops to the service's user needs, measured by `modal_hardening.py` (`T3.A.6c`): `gosu` and the folder's mode
# (DAC_OVERRIDE, SETGID, SETUID: postgres 17, mysql), its owner where the image does not make it (CHOWN, FOWNER:
# postgres 18). One that needs another fails, a service gap with its cause.
SERVICE = ("--cap-drop", "ALL", *(word for cap in ("CHOWN", "DAC_OVERRIDE", "FOWNER", "SETGID", "SETUID")
                                  for word in ("--cap-add", cap)))
# Unsplit preparation can install system packages in its own image. dpkg needs ownership, file modes and chroot.
ROOT_PREPARE = (*SERVICE, "--cap-add", "FSETID", "--cap-add", "SYS_CHROOT")
# BuildKit rootless sidecar (`T3.B.24`, owner decision 30 November 2026): `v0.34.2-rootless` pinned by digest,
# running as uid 1000:1000 with `SETUID`/`SETGID` in its bounding set (for `newuidmap`/`newgidmap` file capabilities;
# `CapEff=0`, no `--privileged`, no `no-new-privileges`) and unconfined seccomp/apparmor for rootlesskit's user
# namespace. `buildctl` runs with full `UNPRIVILEGED`; both stay on Daodan's `--internal` network behind `PROXY_SCRIPT`.
BUILDKIT_IMAGE = "docker.io/moby/buildkit@sha256:c8252268760e1baba80780d63d738ef9f260fb7c7c0973c78494cb9ddd99eda1"
BUILDKIT_FLAGS = ("--cap-drop", "ALL", "--cap-add", "SETUID", "--cap-add", "SETGID", "--user", "1000:1000",
                  "--security-opt", "seccomp=unconfined", "--security-opt", "apparmor=unconfined")
BUILDKIT_ARGS = ("--addr", "tcp://0.0.0.0:1234", "--oci-worker-no-process-sandbox")
# The run's network: no way out (`--internal`), no IPv6, and no address of the host on its bridge, an option Kiri has
# from 0.3.0 (read from its `Kiri` server component), so the network's gateway is no way to the host's
# listeners (`https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/egress`).
INTERNAL_NETWORK = ("--internal", "--ipv6=false")
NO_HOST_ON_BRIDGE = ("--opt", "com.docker.network.bridge.gateway_mode_ipv4=isolated")
KIRI_ISOLATED = (0, 3, 0)
SERVICE_WAIT = 600  # the seconds a service may stay `starting`: GitHub's runner waits as long as its health check
SERVICE_STATE = "{{.State.Status}} {{if .State.Health}}{{.State.Health.Status}}{{end}}"
BESIDE = contextvars.ContextVar("beside", default=None)  # `beside`'s services, variables, steps and `Said`
BESIDE_ENV = contextvars.ContextVar("beside_env", default=((), {}, {}))
HELD = contextvars.ContextVar("held", default=None)  # the run in course: its registry entry and what it names (`hold`)
# No program of a run is told about its proxy: every name it asks for resolves to the proxy's own address, which
# relays by that name (`egress_proxy`). Kiri's resolver answers no outside name on an internal network, with `--dns`
# too (0.4.0, its `internal_only_containers_refuse_external_udp_and_tcp_queries_even_with_custom_dns`), and refuses
# `--dns` to a container that joins another's network: the run's resolver is a file of its own volume, mounted
# read-only as each container's `/etc/resolv.conf` (`resolver`). The network, or `container:<pod>` on it -> the volume.
# Each key is one run's own network or pod, set and removed by that run alone, and nothing reads the table whole: runs
# in parallel never meet on a key.
RESOLVERS: dict[str, str] = {}
_RESOLVERS_LOCK = threading.Lock()
RESOLV_CONF = "resolv.conf"
PHASE_REPORT = contextvars.ContextVar("phase_report", default=None)
STAGE_TIME = contextvars.ContextVar("stage_time", default=None)  # the `StageTime` of the analyzer at work


class StageTime:
    """How long one analyzer may work in its containers, shared by all the phases of all its runs, and what each
    phase took (`phases`). Without it the limits of the phases add up with the units, the folders and a repeated run.
    The seconds a connection waits for the person are never the analyzer's (`attached`). What Daodan does outside a
    container (reading the index, the graph) is not in it: `engine_pass` measures that beside these phases.

    **Example.** The shop has two Python services. The first asks for a package from a host that never answers: its
    install is cut, its files are indexed with what was installed, and the second service keeps its own half of the
    time. The map says which install was cut."""

    KEPT = 500  # phases a report names

    def __init__(self, seconds: float):
        self.seconds = self.left = float(seconds)
        self.others = self.kept = self.waited = 0.0
        self.phases: list[dict] = []

    def unit(self, remaining: int) -> None:
        """The first of `remaining` units starts: an equal part of the time left is its own, the rest stays theirs."""
        self.others, self.kept = self.left * (remaining - 1) / remaining, 0.0

    def keep(self, seconds: float) -> None:
        """A preparation starts: what its execution may take (`seconds`) stays out of its reach, up to half of the
        unit's time. 0 once the execution starts."""
        self.kept = min(seconds, max(self.rest(), 0.0) / 2)

    def rest(self) -> float:
        """What the unit at work has left."""
        return self.left - self.others

    def allow(self, seconds: float) -> float:
        return min(seconds, self.rest() - self.kept)

    def add(self, phase: str, seconds: float, outcome: str, exit_code: int | None = None, waited: float = 0.0) -> None:
        """A phase ended: its time leaves the analyzer's, and a line of the engine log, which outlives a stage ended
        from outside, says it."""
        self.left -= seconds - waited
        row = {"phase": phase, "seconds": round(seconds, 1), "outcome": outcome,
               **({"exit_code": exit_code} if exit_code else {}), **({"waited": round(waited, 1)} if waited else {})}
        if len(self.phases) < self.KEPT:
            self.phases.append(row)
        print(f"engine stage: {phase} {outcome} after {seconds:.1f} s", file=sys.stderr, flush=True)


def phase_listener():
    """The public listener of the phases in course (`phase_reporting`), None without one: a reader of the status that
    opens its own scope passes it on."""
    return (PHASE_REPORT.get() or (None,))[0]


@contextlib.contextmanager
def phase_reporting(report, *, read_status=None, status_phases: tuple[str, ...] = ("execute",)):
    """Keep the internal status reader separate from the public progress listener."""
    token = PHASE_REPORT.set((report, read_status, status_phases))
    try:
        yield
    finally:
        PHASE_REPORT.reset(token)
IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")  # a variable a shell exports
# A CI step's shell as GitHub's runner runs it: none named, `bash -e` where the image has bash, else `sh -e`
STEP_SHELLS = {None: "$SH", "bash": "bash --noprofile --norc -eo pipefail", "sh": "sh -e"}
CONDITIONS = {"service_started": "to start", "service_healthy": "to be healthy",
              "service_completed_successfully": "to complete"}  # Compose's `depends_on` conditions, as said
REACH = ("import socket, sys\nfor port in sys.argv[1:]:\n"
         "    socket.create_connection(('127.0.0.1', int(port)), 2).close()")  # `reached`: each port answers
TEXTS = (".log", ".txt", ".code", ".tsv")  # the outputs that are a run's text, masked as its logs are (`masker`)
STREAMS = ("stdout", "stderr")  # what a command of `run_commands` printed
JSONS = (".json",)  # the outputs that are JSON, masked string by string so they stay JSON (`scrubbed`)
JSONLS = (".jsonl",)  # JSON lines outputs, masked line by line so each JSON record stays valid JSONL (`scrubbed`)
DOTENV_VALUES = STATE + "/dotenv-values.json"  # for Daodan's Dockerfile helper alone, never an output
PUBLIC_SECONDS = 60  # how long the reader of the .env files looks for their values in the project
MARKER = re.compile(r"\$\{([\w.\[\]-]+)\}")  # Daodan's marker for a key already read by Compose
RESOLVE = Path(compose_env.__file__).read_text(encoding="utf-8") + f"\nresolve({json.dumps(secrets.ENV_PATTERNS)})"
# python-dotenv's pure Python parser, read from the verified wheel only inside the isolated reader.
DOTENV_PARSER = (
    "https://files.pythonhosted.org/packages/0b/d7/1959b9648791274998a9c3526f6d0ec8fd2233e4d4acce81bbae76b44b2a/"
    "python_dotenv-1.2.2-py3-none-any.whl", "1d8214789a24de455a8b8bd8ae6fe3c6b69a5e3d64aa8a8e5d68e694bbcb285a")
# Docker Compose 5.6.1 release checksums for the other platforms. The Linux reader uses
# the same release as the pre-map, which embeds compose-go/v2 v2.16.1, the version in premap/go.mod.
COMPOSE_HOSTS = {
    "linux-arm64": ("linux-aarch64", "42cfa75f51ad0ccf290bad37899e0038a8c10a0069e85233ecc1d53e3ff1347d"),
    "osx-x64": ("darwin-x86_64", "245c191b11a6345dd3b32b8f6eadeed1e1dcd5147aa46dfa423462e95f587e93"),
    "osx-arm64": ("darwin-aarch64", "fcce41226abd2b7b2936094e688bbd61284673dddafea542e08cb9a3b4423a8b"),
    "win-x64": ("windows-x86_64.exe", "91b1492f0a923427651e2b955739d732ac36b8191193bf4799e62f3e3525c4cd"),
    "win-arm64": ("windows-aarch64.exe", "2a8ab89b27a7ba79c3ec5b3eb59e099b39990d2c7ea47fc38433fc24812ad266"),
}


def dotenv_program(platform: str | None = None) -> Path:
    """Get Daodan's own executable, never one from the project or PATH."""
    from daodan.core import engine_tools, preparation
    from daodan.core.premap import compose
    platform = platform or "linux-" + architecture()
    if platform == "linux-x64":
        url, digest = compose.DOWNLOAD
    elif platform in COMPOSE_HOSTS:
        asset, digest = COMPOSE_HOSTS[platform]
        url = f"https://github.com/docker/compose/releases/download/v{compose.VERSION}/docker-compose-{asset}"
    else:
        raise Gap(f"Docker Compose is unavailable for {platform}", "use a supported host to read .env examples")
    path = preparation.fetched(url, digest, "docker-compose")
    if engine_tools._sha256(path) != digest:
        raise Gap("Docker Compose failed its SHA-256 check", "remove the cached executable and retry")
    if os.name != "nt":
        path.chmod(0o755)
    return path


@lru_cache(maxsize=32)
def _published_example(text: str) -> dict[str, str]:
    binary = dotenv_program(_platform())
    try:
        return compose_env.read(binary, {"example": text.encode()})["example"]
    except compose_env.Rejected:
        if compose_env.working(binary):
            raise
    raise Gap("Docker Compose could not run on this machine",
              "check the cached Compose executable and temporary storage, then retry")


def parse_dotenv(text: str) -> dict[str, str]:
    """Public examples alone. The tracked private files go only to the isolated reader."""
    return dict(_published_example(text))


# Standalone egress proxy implementation (`daodan/core/egress_proxy.py`: zero Daodan imports, zero default whitelist).
PROXY_SCRIPT = egress_proxy.PROXY_SCRIPT
PROXY_PIDS = egress_proxy.MAX_CONNECTIONS
ANSWER_DIR = egress_proxy.ANSWER_DIR

KIRI_VERSION = "0.4.0"
# The full package of the release, for the docker CLI that `kiri-lite` leaves out: (asset, sha256 of SHA256SUMS).
KIRI_PACKAGES = {
    "x64": ("kiri-0.4.0-1.x86_64.rpm", "22e37b82eaa7c124e3b9c9633a1fd8ab1cb71cdc8f6343728b47dade75142f44"),
    "arm64": ("kiri-0.4.0-1.aarch64.rpm", "8d14866a7e8c1393ccc7009216ddc83e2960f4bae8f9cd03d06f46a37b16ec44"),
}
KIRI_URL = "https://github.com/libracoder/kiri/releases/download/v" + KIRI_VERSION + "/{asset}"
KIRI_FILES = {"usr/bin/kiri": "kiri", "usr/bin/kiri-init": "kiri-init", "usr/libexec/kiri/bin/docker": "docker"}
ALPINE = {
    "x64": ("https://dl-cdn.alpinelinux.org/alpine/v3.24/releases/x86_64/alpine-minirootfs-3.24.4-x86_64.tar.gz",
            "cdaa38cb8de3537967ee5b6c9b6cd00cc962da2b018e6eea48696bb274923012"),
    "arm64": ("https://dl-cdn.alpinelinux.org/alpine/v3.24/releases/aarch64/alpine-minirootfs-3.24.4-aarch64.tar.gz",
              "4b14c18f7e90a063b61462ea1462a5732c154bf6adad594974fe6487cd98a8de"),
}
# pasta (`DAEMON`), from Alpine's passt, installed at import by apk in the distribution: from the repositories the
# pinned base names, its signature checked against the keys the base carries, apk's own defaults. Its only network is
# its own sockets in the namespace every WSL distribution shares, closed when it exits; it keeps no cache.
INSTALL_PASTA = ("/sbin/apk", "add", "--no-cache", "passt")
PASTA_RECORD = "pasta-version"  # in the distribution's folder: the version apk installed, written once it has
DISTRO = "daodan-kiri"
SOCKET = "unix:///run/kiri/docker.sock"
DOCKER = "/usr/bin/docker"  # Kiri's command line, in the engine's own system
# No Windows drives and no Windows programs inside Daodan's distribution.
WSL_CONF = ("[boot]\nsystemd=false\n[automount]\nenabled=false\nmountFsTab=false\n"
            "[interop]\nenabled=false\nappendWindowsPath=false\n[user]\ndefault=root\n")
NETNS = "/run/daodan/net"  # Daodan's network namespace, bound on the distribution's /run: it ends when the distribution does
# The daemon in that namespace: Kiri builds and removes its nftables table, bridges and forwarding there, never in the
# namespace every WSL distribution shares. pasta gives it `eth0` with the VM's address and default route and carries its
# traffic as sockets of the shared namespace, adding no interface, route, table or setting there; it forwards no port
# and maps no address to the VM's loopback, and stays root (`--runas 0`) to join a namespace root made.
# The routers move off 80 and 443, which WSL would forward to the user's localhost; KIRI_WSL_DIR keeps Kiri 0.3.0's
# WSL socket integration off the shared /mnt/wsl/kiri tmpfs, which belongs to any Kiri the user runs.
# KIRI_NO_UPDATE_CHECK: from 0.3.4 the daemon on Linux asks download.runkiri.com for a newer release, and Daodan
# alone chooses its engine's version.
DAEMON = ("grep -qs ' /sys/fs/cgroup cgroup2 ' /proc/mounts || { echo 'daodan: no cgroup v2 at /sys/fs/cgroup'; exit 3; }; "
          f"mkdir -p /run/daodan && : > {NETNS} && unshare --net={NETNS} true && /usr/bin/pasta --config-net -q "
          f"-t none -u none -T none -U none --no-map-gw --runas 0 --netns {NETNS} "
          "|| { echo 'daodan: no network namespace of its own for the engine'; exit 4; }; "
          f"export HOME=/root KIRI_HTTP_PORT=47080 KIRI_HTTPS_PORT=47443 KIRI_WSL_DIR=/run/daodan/wsl "
          "KIRI_NO_UPDATE_CHECK=1; "
          f"exec nsenter --net={NETNS} /usr/bin/kiri daemon")
LXSS = r"Software\Microsoft\Windows\CurrentVersion\Lxss"
# Engine, Alpine base, the import's temporary rootfs and the distribution's disk before any image.
ENGINE_DISK_MIN = 2**30
WSL_ENABLE = "enable WSL 2 once, as administrator: wsl --install --no-distribution, then restart Windows"
# Where Daodan's Kiri does not run yet (`unavailable`): a gap, never another engine in its place.
NO_KIRI_HERE = ("Daodan's container engine, its own Kiri, runs only on Windows and on Linux as root today; no code of "
                "the project runs here, and Daodan never uses the user's Docker, Podman or Kiri",
                "run the analysis on Windows with WSL 2 or on Linux as root")
NO_KIRI_LINUX_USER = ("Daodan's container engine, its own Kiri, runs on Linux only as root today (rootless Linux is "
                      "not measured yet); no code of the project runs here, and Daodan never uses the user's Docker, "
                      "Podman or Kiri",
                      "run the analysis as root on Linux (without preserving a user's XDG_CACHE_HOME), "
                      "or on Windows with WSL 2")


class Engine(NamedTuple):
    """A Docker-compatible command line: its name in records, the argv prefix, what ends it, and an optional
    pre-entry check (PID identity on Linux Kiri)."""
    name: str
    argv: tuple[str, ...]
    stop: Callable[[], None] = lambda: None
    check: Callable[[], None] = lambda: None


# Runs `$@` with the standard input in the file `$0`, removed when it ends. Docker's command line cannot open
# `/dev/stdin` itself: a program that enters Kiri's namespaces on Linux has no `/proc/self` there.
GIVEN = 'umask 077; cat > "$0" && "$@"; code=$?; rm -f "$0"; exit $code'


def cli(engine: Engine, *args: str, stdin=None, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        timeout: float | None = 300, given: tuple[str, bytes] | None = None) -> subprocess.CompletedProcess:
    """Run the engine's command line. `given` is a file that `args` name, its path in the engine's system and its
    content: it goes in through the standard input and is there for this command alone (`GIVEN`)."""
    engine.check()
    argv = [*engine.argv, *args]
    if given is None:
        return subprocess.run(argv, stdin=stdin or subprocess.DEVNULL, stdout=stdout, stderr=stderr, timeout=timeout)
    if DOCKER in engine.argv:  # the engine of a test has no system of its own: it reads the content from its input
        at = argv.index(DOCKER)
        argv[at:at] = ["/bin/sh", "-c", GIVEN, given[0]]
    return subprocess.run(argv, input=given[1], stdout=stdout, stderr=stderr, timeout=timeout)


ENV_LINE = 64 * 1024 - 2  # bytes: `bufio.MaxScanTokenSize` of Go, with which Docker's command line reads the file


def environment_args(env: dict[str, str]) -> tuple[list[str], dict[str, tuple[str, bytes]]]:
    """The words that give a new container `env`, and the `given` of `cli` that goes with them. The private values of
    the run (`RUN_OUTPUT`) go in an environment file, in the memory of the engine's `/run`: the words of a process are
    read by every program of the computer. A value of several lines has no form in that file, nor has a line past the
    length Docker's reader takes (`ENV_LINE`): they stay words."""
    active = RUN_OUTPUT.get()
    private = {value for found in (active.values if active else {}).values() for value in found.values()}
    hidden = {key: value for key, value in env.items() if value in private and "\n" not in value and "\r" not in value
              and len(f"{key}={value}".encode("utf-8")) < ENV_LINE}
    words = [word for key, value in env.items() if key not in hidden for word in ("-e", f"{key}={value}")]
    if not hidden:
        return words, {}
    path, lines = f"/run/daodan-env-{uuid.uuid4().hex}", "".join(f"{key}={value}\n" for key, value in hidden.items())
    return [*words, "--env-file", path], {"given": (path, lines.encode("utf-8"))}


def checked(completed: subprocess.CompletedProcess, what: str) -> subprocess.CompletedProcess:
    if completed.returncode != 0:
        detail = (completed.stderr or b"").decode("utf-8", "replace").strip().splitlines()
        raise RuntimeError(f"{what} failed with code {completed.returncode}: {detail[-1] if detail else 'no message'}")
    return completed


def architecture() -> str:
    return _platform().split("-")[1]


def engine_home() -> Path:
    return shared_engine_dir("kiri") / KIRI_VERSION


def wsl_executable() -> str | None:
    found = program("wsl.exe")
    system = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "wsl.exe"
    return found or (str(system) if system.is_file() else None)


def wsl_program() -> str:
    """wsl.exe where `wsl_executable` finds it, a Gap without it: never the name alone, which Windows looks for in
    the working directory, the analyzed project, first."""
    found = wsl_executable()
    if not found:
        raise Gap("WSL is not installed", WSL_ENABLE)
    return found


def wsl(*args: str, timeout: float = 120) -> subprocess.CompletedProcess:
    """wsl.exe with UTF-8 output; the caller checks the outcome."""
    return subprocess.run([wsl_program(), *args], stdin=subprocess.DEVNULL, capture_output=True,
                          timeout=timeout, env={**os.environ, "WSL_UTF8": "1"})


def registered_distros() -> tuple[str | None, dict[str, str]]:
    """The default WSL distribution and every registered one with its folder, read from the registry."""
    import winreg
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, LXSS)
    except OSError:
        return None, {}
    names, folders = {}, {}
    with key:
        try:
            default = winreg.QueryValueEx(key, "DefaultDistribution")[0]
        except OSError:
            default = None
        index = 0
        while True:
            try:
                guid = winreg.EnumKey(key, index)
            except OSError:
                break
            index += 1
            with winreg.OpenKey(key, guid) as entry:
                try:
                    name = winreg.QueryValueEx(entry, "DistributionName")[0]
                    folder = winreg.QueryValueEx(entry, "BasePath")[0]
                except OSError:
                    continue
            names[guid], folders[name] = name, folder
    return names.get(default), folders


def same_folder(one: str | Path, other: str | Path) -> bool:
    """Two Windows folders in one form: WSL's `BasePath` and Daodan's own (in the shared folder) may each carry the
    `\\\\?\\` prefix of long paths or not."""
    def form(path: str | Path) -> str:
        return os.path.normcase(os.path.abspath(str(path).removeprefix("\\\\?\\")))
    return form(one) == form(other)


def unavailable() -> Gap | None:
    """Why no engine can be asked for here, said before anything is looked for or started: `DAODAN_CONTAINER=off`
    (the test suites, which start no container), Linux without root (B4, unmeasured), or a system where Daodan's
    Kiri does not run yet (macOS); None on Windows and on Linux as root."""
    if os.environ.get("DAODAN_CONTAINER") == "off":
        return Gap(OFF_CAUSE, "unset DAODAN_CONTAINER to run in a container")
    if os.name == "nt":
        return None
    if sys.platform == "linux":
        if getattr(os, "geteuid", lambda: -1)() == 0:
            return None
        return Gap(*NO_KIRI_LINUX_USER)
    return Gap(*NO_KIRI_HERE)


def find_engine() -> Engine:
    """Daodan's own engine, its Kiri, on every system, never one the user has; a Gap where none can be asked for
    (`unavailable`) or where it cannot run."""
    if gap := unavailable():
        raise gap
    from daodan.core import node_preparation
    return node_preparation.windows_engine(own_engine)


def kiri_files(home: Path) -> Path:
    """Kiri's engine and the docker CLI of its release, verified and unpacked once into `home/bin`."""
    binaries = home / "bin"
    if all((binaries / name).is_file() for name in KIRI_FILES.values()):
        return binaries
    asset, digest = KIRI_PACKAGES[architecture()]
    partial = home / ".bin.partial"
    shutil.rmtree(partial, ignore_errors=True)
    partial.mkdir(parents=True)
    print(f"installing Kiri {KIRI_VERSION} into {home} (first use)", flush=True)
    try:
        package = download(KIRI_URL.format(asset=asset), partial / asset, sha256=digest)
        rpm_extract(package, {source: partial / name for source, name in KIRI_FILES.items()})
        package.unlink()
    except (OSError, ValueError) as error:
        shutil.rmtree(partial, ignore_errors=True)
        raise Gap(f"Kiri {KIRI_VERSION} could not be downloaded: {error}",
                  "check the connection to github.com and retry") from error
    shutil.rmtree(binaries, ignore_errors=True)
    os.replace(partial, binaries)
    return binaries


def rpm_extract(package: Path, wanted: dict[str, Path]) -> None:
    """Copy named files out of an rpm whose payload is xz-compressed cpio, without installing it."""
    with package.open("rb") as raw:
        start = raw.read(1 << 20).find(b"\xfd7zXZ\x00")
        if start < 0:
            raise ValueError(f"{package.name} has no xz payload")
        raw.seek(start)
        with lzma.open(raw) as payload:
            remaining = dict(wanted)
            while remaining:
                header = payload.read(110)
                if header[:6] != b"070701":
                    raise ValueError(f"{package.name} payload is not cpio")
                size, name_size = int(header[54:62], 16), int(header[94:102], 16)
                name = payload.read(name_size)[:-1].decode("utf-8").removeprefix("./")
                payload.read(-(110 + name_size) % 4)
                if name == "TRAILER!!!":
                    break
                target = remaining.pop(name, None)
                with (target.open("wb") if target else open(os.devnull, "wb")) as out:
                    for left in range(size, 0, -(1 << 20)):
                        out.write(payload.read(min(left, 1 << 20)))
                payload.read(-size % 4)
    if remaining:
        raise ValueError(f"{package.name} lacks {', '.join(sorted(remaining))}")


def ensure_distro(home: Path) -> tuple[bool, str]:
    """Daodan's distribution imported from Alpine plus Kiri, with pasta installed by apk: whether it must go after
    use, and the version of pasta. One registered in another folder (the shared folder moved since, `DAODAN_SHARED_DIR`)
    is unregistered and imported again in `home`; nothing is moved."""
    arch = architecture()
    default, folders = registered_distros()
    # Named by what decides the result: one an older Daodan made another way is imported again.
    made_from = json.dumps([ALPINE[arch], INSTALL_PASTA, KIRI_PACKAGES[arch], WSL_CONF]).encode("utf-8")
    folder = home / f"distro-{hashlib.sha256(made_from).hexdigest()[:12]}"
    current, record = folders.get(DISTRO), folder / PASTA_RECORD
    if current and same_folder(current, folder) and record.is_file():
        return default in (None, DISTRO), record.read_text(encoding="utf-8")
    if current:
        remove_distro()
    url, digest = ALPINE[arch]
    base = home / Path(url).name
    try:
        if not base.is_file():
            download(url, base, sha256=digest)
    except (OSError, ValueError) as error:
        raise Gap(f"the Alpine base could not be downloaded: {error}",
                  "check the connection to dl-cdn.alpinelinux.org and retry") from error
    rootfs = home / "rootfs.tar"
    binaries = kiri_files(home)
    owned = {"mode": 0o755, "uid": 0, "gid": 0, "uname": "root", "gname": "root", "deep": False}
    try:
        with tarfile.open(base, "r:gz") as alpine, tarfile.open(rootfs, "w") as out:
            for member in alpine:
                out.addfile(member, alpine.extractfile(member) if member.isfile() else None)
            conf = tarfile.TarInfo("etc/wsl.conf")
            conf.size, conf.mode = len(WSL_CONF), 0o644
            out.addfile(conf, io.BytesIO(WSL_CONF.encode("ascii")))
            for name in KIRI_FILES.values():
                out.add(binaries / name, arcname=f"usr/bin/{name}", filter=lambda info: info.replace(**owned))
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)
        imported = wsl("--import", DISTRO, str(folder), str(rootfs), "--version", "2", timeout=300)
    finally:
        rootfs.unlink(missing_ok=True)
    if imported.returncode != 0:
        message = imported.stdout.decode("utf-8", "replace").strip() or imported.stderr.decode("utf-8", "replace").strip()
        raise Gap(f"WSL 2 could not import Daodan's distribution: {message}", WSL_ENABLE)
    return default is None, install_pasta(folder)


def install_pasta(folder: Path) -> str:
    """apk's install of pasta into the distribution just imported at `folder`, and the version apk says it installed,
    kept there (`PASTA_RECORD`); a Gap with apk's words otherwise, the distribution unregistered and its folder gone:
    never one without pasta."""
    try:
        answer = wsl("-d", DISTRO, "--cd", "/", "--exec", *INSTALL_PASTA, timeout=300)
    except subprocess.TimeoutExpired:
        answer = None
    said = " ".join((answer.stdout + answer.stderr).decode("utf-8", "replace").split()) if answer else ""
    installed = re.search(r"Installing passt \(([^)\s]+)\)", said) if answer and answer.returncode == 0 else None
    if installed:
        (folder / PASTA_RECORD).write_text(installed[1], encoding="utf-8")
        return installed[1]
    remove_distro()
    shutil.rmtree(folder, ignore_errors=True)
    if "UNTRUSTED" in said:
        remedy = "retry on another connection; Alpine's index must verify against the keys of Daodan's Alpine base"
    elif not answer or "fetching" in said:
        remedy = "check the connection to dl-cdn.alpinelinux.org and retry"
    else:
        remedy = "update Daodan: the repositories of its Alpine release did not give passt"
    raise Gap(f"apk did not install pasta into Daodan's distribution: {said or 'no answer within 300 s'}", remedy)


def remove_distro() -> None:
    wsl("--unregister", DISTRO)


def distro_argv() -> tuple[str, ...]:
    return (wsl_program(), "-d", DISTRO, "--cd", "/", "--exec")


def engine_locks(home: Path) -> list[Path]:
    """The lock files of `home` and of the homes of Kiri's other versions, in one order for every process. The
    distribution on Windows and the cgroup on Linux have one name in all of them, so a Daodan of another version at work
    is at work on the same engine. A Daodan on Kiri 0.3.2 or older asks only for the lock of its own home: it is not
    turned away where that home does not exist yet."""
    return sorted(other / "engine.lock" for other in home.parent.glob("*/"))


def engine_lock(home: Path):
    """The lock of the one operation the engine serves, None while another holds it (`engine_locks`). Closed, it is
    free again."""
    import msvcrt
    with contextlib.ExitStack() as held:
        for path in engine_locks(home):
            lock = held.enter_context(path.open("a+b"))
            try:
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                return None
        return held.pop_all()


def own_engine(kept: bool = False) -> Engine:
    """Daodan's Kiri, its daemon started for one operation in namespaces of its own (`DAEMON`): in its WSL 2
    distribution on Windows, or in isolated mount/PID/cgroup/UTS/IPC/network namespaces as root on Linux
    (`kiri_linux.start`); a Gap where it cannot run. `kept`, on Windows: a person turned the machine on by hand
    (`machine.start`). It stays on with its lock free, so the next operation takes it over as it takes what an ended
    run left, and `stop` ends nothing."""
    if os.name != "nt":
        if sys.platform == "linux":
            if getattr(os, "geteuid", lambda: -1)() != 0:
                raise Gap(*NO_KIRI_LINUX_USER)
            from daodan.core import kiri_linux
            return kiri_linux.start()
        raise Gap(*NO_KIRI_HERE)
    wsl_program()  # a Gap without WSL, before anything is downloaded
    home = engine_home()
    home.mkdir(parents=True, exist_ok=True)
    free = shutil.disk_usage(home).free
    if free < ENGINE_DISK_MIN:
        raise Gap(f"{free / 2**20:.0f} MB free on the disk of {home}; Daodan's engine needs {ENGINE_DISK_MIN / 2**30:.0f} GB",
                  f"free space on {home.anchor or home}")
    lock = engine_lock(home)
    if lock is None:
        raise Gap("Daodan's container engine is busy with another operation", "wait until it ends and retry")
    try:
        remove_after, pasta = ensure_distro(home)
        wsl("--terminate", DISTRO)  # what a run that ended without `stop` left: its daemon, pasta, the namespace
        log = (home / "daemon.log").open("wb")
        daemon = subprocess.Popen([*distro_argv(), "/bin/sh", "-c", DAEMON], stdin=subprocess.DEVNULL,
                                  stdout=log, stderr=subprocess.STDOUT, env={**os.environ, "WSL_UTF8": "1"})
    except BaseException:
        lock.close()
        raise

    stopped = False

    def stop() -> None:
        nonlocal stopped
        if stopped:
            return
        stopped = True
        wsl("--terminate", DISTRO)
        try:
            daemon.wait(timeout=30)
        except subprocess.TimeoutExpired:
            daemon.kill()
        log.close()
        if remove_after:
            remove_distro()
        lock.close()

    engine = Engine(f"daodan-kiri@{KIRI_VERSION}+pasta@{pasta}", (*distro_argv(), DOCKER, "-H", SOCKET),
                    stop)
    try:
        for _ in range(60):
            if daemon.poll() is not None:
                break
            try:
                answer = cli(engine, "version", "--format", "{{.Server.Os}}", timeout=30)
            except (OSError, subprocess.TimeoutExpired):
                answer = None
            if answer is not None and answer.returncode == 0 and answer.stdout.strip() == b"linux":
                if kept:
                    log.close()
                    lock.close()
                    return Engine(engine.name, engine.argv)
                return engine
            time.sleep(0.5)
    except BaseException:
        stop()
        raise
    stop()
    tail = (home / "daemon.log").read_text(encoding="utf-8", errors="replace").strip().splitlines()[-1:] or ["no output"]
    if "cgroup v2" in tail[0]:
        raise Gap("Kiri needs cgroup v2 and this WSL kernel mounts another tree", "update WSL: wsl --update")
    raise Gap(f"Daodan's Kiri did not start: {tail[0]}", f"see {home / 'daemon.log'}")


def work_tree_git(project: Path) -> str | None:
    """Git for `project` when a `.git` is at or above it, None outside every work tree; a Gap when Git is not
    there or does not answer for it: without Git the copy would carry what Git ignores."""
    marker = next((folder / ".git" for folder in (project, *project.parents) if (folder / ".git").exists()), None)
    if marker is None:
        return None
    remedy = "install Git, or let it read this repository (git config --global --add safe.directory)"
    git = git_executable()
    if git is None:
        raise Gap(f"{marker} is there and no Git is on PATH: the copy cannot leave out what Git ignores", remedy)
    try:
        answer = run_git(git, "-C", str(project), "rev-parse", "--is-inside-work-tree", stdin=subprocess.DEVNULL,
                         timeout=120)
    except (OSError, subprocess.SubprocessError) as error:
        raise Gap(f"Git did not answer for {project} ({error}): the copy cannot leave out what Git ignores",
                  remedy) from error
    if answer.returncode != 0:
        said = answer.stderr.decode("utf-8", "replace").strip()[-300:]
        raise Gap(f"Git refuses {project} ({said}): the copy cannot leave out what Git ignores", remedy)
    return git


LINK = 0o120000  # the mode Git records for a symbolic link


def tracked(project: Path) -> dict[str, tuple[int, str]]:
    """The files Git tracks under `project`, dot directories included, with the mode Git records (`LINK` for a
    link) and the id of their content; none outside a work tree. A Gap when Git does not answer inside one
    (`work_tree_git`)."""
    git = work_tree_git(project)
    if git is None:
        return {}
    try:
        listed = run_git(git, "-C", str(project), "ls-files", "-z", "--stage", stdin=subprocess.DEVNULL, timeout=120)
    except (OSError, subprocess.SubprocessError) as error:
        raise Gap(f"Git did not list {project} ({error})", "install Git") from error
    if listed.returncode != 0:
        raise Gap(f"Git did not list {project}: {listed.stderr.decode('utf-8', 'replace').strip()[-300:]}",
                  "install Git, or let it read this repository")
    modes = {}
    for entry in listed.stdout.split(b"\0"):
        info, _, name = entry.partition(b"\t")
        mode, sha = (info.split() + [b"", b""])[:2]
        if mode in (b"100644", b"100755", b"120000"):
            modes[name.decode("utf-8", "surrogateescape")] = ({b"100755": 0o755, b"120000": LINK}.get(mode, 0o644),
                                                              sha.decode("ascii"))
    return modes


def _link(path: Path, sha: str) -> str | None:
    """The target of a link Git tracks at `path`, as Git records it: the link's own, or the content of the small file
    Git checks out where it makes no links (`core.symlinks` false), which keeps the id Git records; None when the
    work tree holds another file there."""
    if path.is_symlink():
        return os.readlink(path).replace(os.sep, "/")
    content = path.read_bytes() if path.is_file() else b""
    digest = hashlib.new("sha1" if len(sha) == 40 else "sha256", b"blob %d\0" % len(content) + content)
    return content.decode("utf-8", "surrogateescape") if digest.hexdigest() == sha else None


def _within(relative: str, target: str) -> bool:
    """Whether a link at `relative` to `target` leads inside the project: no root, no drive, never above it."""
    resolved = posixpath.normpath(posixpath.join(posixpath.dirname(relative), target))
    return not PureWindowsPath(target).anchor and resolved != ".." and not resolved.startswith("../")


def secret(values: dict[str, dict[str, str]], public=(), protected=()) -> dict[str, dict[str, str]]:
    """The values of the tracked `.env` files (`dotenv_values`) that are secret: what the masks hide and an output
    must not hold. Those of an `example` file are aside (D-291), and so is a value in `public`, which the project's
    other tracked files hold (`RESOLVE`): the project publishes it (`VERTEX_LOCATION=global` beside
    a tracked file whose name holds `global`, D-311). A value an example shares with a true file stays, by the true file's
    variable. A file flagged by the secret check keeps its masks even for a value repeated elsewhere."""
    kept = {path: {name: value for name, value in found.items() if path in protected or value not in public}
            for path, found in values.items() if not secrets.is_env_example(posixpath.basename(path))}
    return {path: found for path, found in kept.items() if found}


# How a run says it cannot give a start its private settings. `dynamic/recipe.py` says the same before the build.
def no_variable(file: str, name: str) -> str:
    return f"{file}: cannot supply the selected variable {name}"


def no_selection(file: str) -> str:
    return f"{file}: unavailable or invalid .env selection"


def supplied_tar(files: dict[str, bytes]):
    """A tar of the files a person supplied to a start, each at its path in the container and readable by every user, as
    Kubernetes mounts a Secret."""
    out = tempfile.TemporaryFile()
    with tarfile.open(fileobj=out, mode="w", format=tarfile.PAX_FORMAT) as target:
        for path, data in sorted(files.items()):
            entry = tarfile.TarInfo(path.lstrip("/"))
            entry.size, entry.mode = len(data), 0o644
            target.addfile(entry, io.BytesIO(data))
    out.seek(0)
    return out


def _own_origin(text: str) -> bool:
    """Whether `text` is only the container's own host, or an origin on it: the pages Daodan visits have that address."""
    try:
        url = urlsplit(text if "//" in text else f"//{text}")
        url.port  # what follows the host is a port, or this raises: `localhost:6379,password=x`
    except ValueError:
        return False
    return "@" not in url.netloc and url.hostname in ("localhost", "127.0.0.1", "0.0.0.0", "::1") \
        and not (url.path.strip("/") or url.query or url.fragment)


def _address(value: str) -> tuple[str, str]:
    """The host and the password of an address, '' for what it does not have."""
    _, scheme, rest = value.partition("://")
    try:
        url = urlsplit(f"//{rest or value}")
        return (url.hostname or "" if scheme or url.port else ""), url.password or ""
    except ValueError:
        return "", ""


def file_pieces(files: dict[str, bytes], config: Collection[str] = ()) -> dict[str, str]:
    """What the masks hide of the files a person supplied, from 8 characters up, each with its name, `path` or
    `path:<line>`. Of a file that takes a Secret's place: the whole text, each line, what follows the first `:` or `=` of
    it and the values of a JSON object, with the host, the password and the settings in them, but for the container's own
    address. Of one of `config`, which takes a ConfigMap's: of these only the credentials (`secret_mask`), as of the
    variables a ConfigMap gives. A file that is not UTF-8 text has none."""
    from daodan.core import secret_mask
    found: dict[str, str] = {}  # piece -> the first place that has it

    def add(piece: str, name: str) -> None:
        if len(piece) >= 8 and not _own_origin(piece):
            found.setdefault(piece, name)

    for path, data in files.items():
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            continue
        named, private = set(), path not in config
        if not private:
            try:
                secret_mask.masked(text, path, secrets=named)
            except secret_mask.Gap:  # it could not be checked
                private = True

        def setting(key: str, value: str, name: str) -> None:
            if not private and not secret_mask.named_credential(key, value):
                return
            host, password = _address(value)
            add(value, name)
            add(value.partition(" #")[0].strip(" \t\"',;{}[]"), f"{name}:bare")  # a comment, or the end of an object
            add(password, f"{name}:password")
            if private:
                add(host, f"{name}:host")
            for number, (inner, held) in enumerate(secret_mask.SETTING.findall(value), 1):
                if private or secret_mask.named_credential(inner, held):
                    add(held, f"{name}:{number}")

        for number, piece in enumerate(sorted(named), 1):
            add(piece.strip(), f"{path}:secret:{number}")
        if private or secret_mask.named_credential(posixpath.basename(path), text.strip()):
            add(text.strip(), path)
        for number, line in enumerate(text.splitlines(), 1):
            key, value = parts if len(parts := re.split("[:=]", line, maxsplit=1)) == 2 else ("", line)
            if value.startswith("//"):  # the line is an address, not a setting
                key, value = "", line.strip(" \t\"',;-")
            if private:
                add(line.strip(), f"{path}:{number}")
            setting(key.strip(" \t\"',{"), value.strip(" \t\"',;"), f"{path}:{number}:value")
        pairs: list[tuple[str, object]] = []
        with contextlib.suppress(ValueError, RecursionError):  # not JSON; one of its lines can hold many settings
            json.loads(text, object_pairs_hook=pairs.extend)
        for number, (key, value) in enumerate(pairs, 1):
            if isinstance(value, str):
                setting(key, value, f"{path}:setting:{number}")
    return {name: piece for piece, name in found.items()}


def not_isolated(service: str) -> str:
    return f"{service}: cannot isolate the selected start inputs in this image"


def no_mount(service: str, file: str) -> str:
    return f"{service}: no bind mount for {file}"


def exported(dotenv_env, values: dict[str, dict[str, str]]) -> dict[str, str]:
    """The variables `dotenv_env` exports from the tracked .env files' `values`: `(name, file)` the one `name` of
    `file`, `("*", file)` every variable of it (an example file the project publishes: `example`)."""
    out = {}
    for name, file in dotenv_env:
        found = values.get(file, {})
        if name == "*" and secrets.is_env_example(file):
            out.update(found)
        elif name != "*" and name in found:
            out[name] = found[name]
        else:
            raise Gap(no_variable(file, name),
                      "select an available variable by name or remove the selection")
    return out


def carried(project: Path) -> tuple[set[str], list[tuple[str, Path, int | None]], list[tuple[str, Path, str]],
                                    list[dict]]:
    """What the copy of `project` carries (`copy_perimeter`), relative to it: the folders the snapshot perimeter
    walks (`.` the root), the files `(relative, path, mode)`, whatever their name, the links Git tracks inside it
    `(relative, path, target)`, and the gaps of what it leaves out: `link_outside`. A Gap when Git cannot say what it
    ignores (`Perimeter.unanswered`)."""
    modes, perimeter = tracked(project), Perimeter(project)
    if perimeter.unanswered:
        raise Gap(f"Git cannot say what it ignores in {project} ({perimeter.unanswered}): the copy cannot leave it out",
                  "if you trust this folder, run git status in it once: Git downloads what its partial clone lacks")
    folders, files = {"."}, dict.fromkeys(modes)
    for directory, names in perimeter.walk():
        relative = directory.relative_to(project).as_posix()
        folders.add(relative)
        files.update((name if relative == "." else f"{relative}/{name}", None) for name in names)
    kept, links, gaps = [], [], []
    for relative in sorted(files):
        path = project / relative
        mode, sha = modes.get(relative, (None, ""))
        # Reject symlinks/junctions on ancestor directories inside the project so tracked paths cannot escape.
        parent = Path(relative).parent
        parent_safe = True
        if parent != Path("."):
            try:
                confinement.reject_relative_link_chain(project, parent)
            except confinement.ConfinementError:
                parent_safe = False
        if not parent_safe:
            gaps.append({"kind": "link_outside", "path": relative, "target": str(parent),
                         "detail": f"{relative} traverses a symbolic link or junction inside the project: left out"})
            continue
        plain = path.is_file() and not path.is_symlink()
        if plain:
            try:
                confinement.reject_link(path)
            except confinement.ConfinementError:
                plain = False
        link = _link(path, sha) if mode == LINK else None
        if link is not None and _within(relative, link):
            links.append((relative, path, link))
        elif link is not None:
            gaps.append({"kind": "link_outside", "path": relative, "target": link,
                         "detail": f"{relative} is a link Git tracks to {link}, outside the project: the copy leaves "
                                   "it out, and what reads it there finds nothing"})
        elif plain:
            kept.append((relative, path, None if mode == LINK else mode))
    return folders, kept, links, gaps


def copy_perimeter(project: Path, target: Path, inputs: dict[str, Path] | None = None,
                   readable: bool = False) -> dict:
    """A tar of what a build may need: under `work/`, the files the snapshot perimeter walks and the files Git
    tracks (dot directories included), none left out for its name; `inputs` at their own paths.

    What Git ignores stays out. A tracked file keeps the executable bit Git records, also where the disk has none.
    A link Git tracks whose target lies inside the project is that link in the copy, never followed; one whose
    target lies outside stays out, a `link_outside` gap of the returned `gaps`, which the run's result carries.
    `dotenv` names the environment files the isolated reader gets. A withheld example keeps its path and
    has no assignments. `published` names only other files Git tracks, where values may stand (`dotenv_values`).
    """
    from daodan.core import secret_mask

    walked, files, tracked_links, gaps = carried(project)
    environment = dict(secrets.filter_env_paths(relative for relative, _, _ in files))
    dotenv_files, protected = [], []
    published = [relative for relative, _, mode in files if mode is not None and relative not in environment]
    folders = {"work", *(f"work/{folder}" for folder in walked if folder != ".")}
    kept = [(f"work/{relative}", path, mode) for relative, path, mode in files]
    links = [(f"work/{relative}", path, link) for relative, path, link in tracked_links]
    for destination, path in sorted((inputs or {}).items()):
        kept.append((destination.strip("/"), Path(path), 0o644))
    for name, _, _ in (*kept, *links):
        folders.update(parent.as_posix() for parent in Path(name).parents if parent != Path("."))
    with tarfile.open(target, "w", format=tarfile.PAX_FORMAT) as bundle:
        for folder in sorted(folders):
            entry = tarfile.TarInfo(folder)
            entry.type, entry.mode = tarfile.DIRTYPE, 0o755
            bundle.addfile(entry)
        for name, path, mode in kept:
            status = path.stat()
            entry = tarfile.TarInfo(name)
            entry.size, entry.mtime = status.st_size, int(status.st_mtime)
            entry.mode = (mode or 0o644) if os.name == "nt" else status.st_mode & 0o777
            if readable:
                entry.mode |= 0o444
            rel = name.removeprefix("work/")
            if name.startswith("work/") and rel in environment:
                try:
                    data, flagged = secret_mask.read_env(project, rel)
                except Gap as gap:
                    if not environment[rel]:
                        raise
                    data = b""
                    gaps.append({"kind": "manifest_unreadable", "path": rel, "cause": gap.cause,
                                 "detail": f"{gap.cause}. Example values withheld.", "remedy": gap.remedy})
                else:
                    dotenv_files.append(rel)
                    if flagged:
                        protected.append(rel)
                entry.size = len(data)
                bundle.addfile(entry, io.BytesIO(data))
                continue
            with path.open("rb") as handle:
                bundle.addfile(entry, handle)
        for name, path, link in links:  # last: no file of the copy is written through one
            entry = tarfile.TarInfo(name)
            entry.type, entry.linkname, entry.mode = tarfile.SYMTYPE, link, 0o777
            entry.mtime = int(path.lstat().st_mtime)
            bundle.addfile(entry)
    with target.open("rb") as handle:
        return {"files": len(kept) - len(inputs or {}), "inputs": len(inputs or {}), "links": len(links),
                "sha256": hashlib.file_digest(handle, "sha256").hexdigest(), "gaps": gaps,
                **({"dotenv": dotenv_files, "published": published} if dotenv_files else {}),
                **({"protected": protected} if protected else {})}


def in_project(copy: Path, word: str) -> bool:
    """Whether the project in the tar `copy` has `word`, in the name of a file or in what a file says."""
    needle = word.encode("utf-8")
    with tarfile.open(copy) as bundle, copy.open("rb") as handle, \
            mmap.mmap(handle.fileno(), 0, access=mmap.ACCESS_READ) as text:  # searched where it is: a project can be large
        return any(needle in item.name.removeprefix("work/").encode("utf-8")
                   or text.find(needle, item.offset_data, item.offset_data + item.size) >= 0
                   for item in bundle if item.name.startswith("work/"))


def dotenv_args(files) -> list[str]:
    """The isolated reader gets the private files first, followed by published examples."""
    private, examples = [], []
    for path in files:
        (examples if secrets.is_env_example(path) else private).append(path)
    return [str(len(private)), *private, *examples]


def dotenv_values(run: Callable, copy: Path, files: list[str], token: str,
                  tracked: list[str] = (), *, placeholders: dict[str, str | None] | None = None, blind: bool = False,
                  file_env: dict[str, list[str]] | None = None, selected: dict[str, str] | None = None,
                  scoped: bool = True
                  ) -> tuple[dict[str, dict[str, str]], set[str]]:
    """The variables of the tracked `.env` files of the copy (`files`, relative to the project), by file, and the
    values the project's other tracked files (`tracked`) hold, which it publishes (`secret`): read in a container
    of Daodan's, `RESOLVE` in the proxy's image with no network, over those files alone at their place under /work,
    within `PUBLIC_SECONDS`; `run` is the engine's command line. The values live in the run, for the services that
    name them (`filled`) and the masks (`masker`), never on record. When `placeholders` is given, it receives the
    placeholder text (`./daodan-dotenv-<file>-<name>`) for each tracked `.env` file (`_named_answer`). RuntimeError
    when the container does not answer. In blind mode the reader returns only the placeholders."""
    binary = dotenv_program()
    extra = ["-e", "DAODAN_SCOPED=1"] if scoped else []
    wheel = None
    if file_env:
        from daodan.core import engine_tools, preparation
        wheel = preparation.fetched(*DOTENV_PARSER, "python-dotenv")
        if engine_tools._sha256(wheel) != DOTENV_PARSER[1]:
            raise Gap("python-dotenv failed its SHA-256 check", "remove the cached wheel and retry")
        extra += ["-e", "DAODAN_FILES=" + json.dumps(file_env)]
    box = f"daodan-dotenv-{token}"
    hold("containers", box)
    try:
        checked(run("create", "--name", box, *UNPRIVILEGED, "--network", "none", "--memory", str(256 * 2**20),
                    "--pids-limit", "64", "-e", "DAODAN_BLIND=1" if blind else f"DAODAN_PUBLIC={PUBLIC_SECONDS}",
                    *extra, "-w", WORKDIR, PROXY_IMAGE, "python3", "-I", "-c", RESOLVE, "../docker-compose", *dotenv_args(files)),
                "create of the reader of the .env files")
        paths = files if blind else (*files, *tracked)
        with bound(copy, [[rel, f"{WORKDIR}/{rel}"] for rel in paths], readable=True, binary=binary, wheel=wheel) as handle:
            checked(run("cp", "-", f"{box}:/", stdin=handle), "cp of the .env files")
        said = run("start", "-a", box, timeout=PUBLIC_SECONDS + 120)
    finally:
        try:
            if run("rm", "-f", box).returncode == 0:
                forget_container(box)
        except (OSError, RuntimeError, subprocess.TimeoutExpired):
            pass  # the run still holds this container for cleanup
    text = said.stdout.decode("utf-8", "replace")
    if file_env and said.returncode == 4:
        raise Gap(f"{', '.join(file_env)}: a selected .env assignment is missing or cannot be isolated",
                  "check the names, syntax and explicitly selected interpolation dependencies")
    found = dotenv_answer(text, said.returncode)
    if file_env:
        delivered = _named_answer(text, "@@daodan-files ")
        if selected is None or delivered.keys() != file_env.keys() or not all(
                isinstance(value, str) and value for value in delivered.values()):
            raise Gap("the isolated .env reader did not return the selected files", "retry the run")
        selected.update(delivered)
    if placeholders is not None:
        placeholders.update(_named_answer(text))
    return found, published(text)


def dotenv_answer(stdout: str, code: int | None) -> dict[str, dict[str, str]]:
    """Decode only the reader's marked answer. Never repeat a diagnostic that may hold a value."""
    if code == 2:
        raise Gap(compose_env.ERROR, "check the tracked .env files for invalid syntax or missing required variables")
    if code == 3:
        raise Gap("the isolated .env reader could not run Docker Compose",
                  "check the Compose binary, memory and temporary storage, then retry")
    if code == 0:
        for line in stdout.splitlines():
            if line.startswith("@@daodan-dotenv "):
                try:
                    parsed = json.loads(line[len("@@daodan-dotenv "):])
                except ValueError:
                    break
                if isinstance(parsed, dict):
                    return parsed
                break
    raise RuntimeError(f"the reader of the tracked .env files answered with code {code} and no values: the run, which "
                       "could not mask them in what it keeps, does not start")


def _named_answer(stdout: str, marker: str = "@@daodan-named ") -> dict[str, str | None]:
    """`RESOLVE`'s placeholder texts for the tracked `.env` files, by relative path; empty without its line."""
    malformed = False
    for line in stdout.splitlines():
        if line.startswith(marker):
            try:
                parsed = json.loads(line[len(marker):])
            except ValueError:
                malformed = True
                break
            if isinstance(parsed, dict):
                return parsed
            malformed = True
            break
    if malformed:
        raise RuntimeError("the reader of the tracked .env files returned malformed placeholder JSON")
    return {}


def dotenv_copy(copy: Path, files: list[str], replacements: dict[str, str | None], *, gaps: list, blind: bool = False,
                real_env: bool = False, helper_values: dict | None = None) -> Path:
    """Pre-map tools see placeholders even for examples. Normal runs keep the examples as published."""
    for rel, text in replacements.items():
        if text is None:
            if not secrets.is_env_example(rel):
                raise Gap(compose_env.ERROR, "check the tracked .env files for invalid syntax or missing required variables")
            gaps.append({"kind": "manifest_unreadable", "path": rel, "cause": compose_env.ERROR,
                         "detail": f"{rel}: Compose rejected the example. Its variables are unavailable.",
                         "remedy": "Check the example's syntax and required variables."})
    masked = [rel for rel in files if blind or helper_values is not None
              or (not real_env and not secrets.is_env_example(rel))]
    if not masked:
        return copy
    return _named_copy(copy, copy.with_name("copy-named.tar"), masked,
                       {rel: text or "" for rel, text in replacements.items()}, helper_values)


# The prepared volume may now contain links. Only this offline helper has it mounted during replacement.
DELIVER = """
import json
from pathlib import Path
root = Path.cwd()
for rel, body in json.loads(Path("../selected.json").read_bytes()).items():
    path = root / rel
    if path.resolve(strict=True) != path or not path.is_relative_to(root) or not path.is_file():
        raise SystemExit(1)
    path.unlink()
    with path.open("xb") as target:
        target.write(body.encode())
"""


def deliver(engine: Engine, copy: Path, selected: dict[str, str], mounts: list[str], limits: dict, out_dir: Path,
            record: Path) -> Path | None:
    """Only the disposable execution copy receives original assignments, after all preparation and checks."""
    archive = copy.with_name("selected.tar")
    if not mounts:
        return _named_copy(copy, archive, list(selected), selected)
    with tarfile.open(archive, "w") as bundle:
        data = json.dumps(selected).encode()
        entry = tarfile.TarInfo("selected.json")
        entry.size, entry.mode = len(data), 0o400
        bundle.addfile(entry, io.BytesIO(data))
    row = phase(engine, "dotenv", image=PROXY_IMAGE, network="none", command=["python3", "-I", "-c", DELIVER],
                env={}, limits=limits, timeout=60, copy=archive, outputs=[], out_dir=out_dir, volumes=mounts[:1],
                flags=(*CAPLESS, "--cap-add", "DAC_OVERRIDE"))
    append_record(record, row)
    if row["outcome"] != "exited" or row["exit_code"] != 0:
        raise Gap("could not safely replace the selected .env files after preparation",
                  "check for moved files, links or changes to their folders")
    return None


def _named_copy(source: Path, target: Path, files: list[str], replacements: dict[str, str],
                helper_values: dict | None = None) -> Path:
    """Replace env files in the private run archive before any project command can run. Only the
    Dockerfile helper gets the resolved values beside the checkout. Its run executes no project code."""
    missing = [rel for rel in files if rel not in replacements]
    if missing:
        raise RuntimeError(f"cannot replace tracked .env files with placeholders before start: {', '.join(missing)}")
    by_member = {f"work/{rel}": replacements[rel].encode("utf-8") for rel in files}
    seen: set[str] = set()
    with tarfile.open(source, "r") as reader, tarfile.open(target, "w", format=tarfile.PAX_FORMAT) as writer:
        for member in reader:
            if helper_values is not None and member.name == DOTENV_VALUES.lstrip("/"):
                raise RuntimeError("the Dockerfile helper's .env input path is reserved")
            if member.isfile() and member.name in by_member:
                data = by_member[member.name]
                entry = tarfile.TarInfo(member.name)
                entry.size, entry.mtime, entry.mode = len(data), member.mtime, member.mode
                writer.addfile(entry, io.BytesIO(data))
                seen.add(member.name)
            else:
                writer.addfile(member, reader.extractfile(member) if member.isfile() else None)
        if helper_values is not None:
            data = json.dumps(helper_values).encode()
            entry = tarfile.TarInfo(DOTENV_VALUES.lstrip("/"))
            entry.size, entry.mode = len(data), 0o400
            writer.addfile(entry, io.BytesIO(data))
    if len(seen) != len(by_member):
        absent = sorted(name.removeprefix("work/") for name in by_member if name not in seen)
        raise RuntimeError(f"tracked .env files missing from copy archive: {', '.join(absent)}")
    return target


def published(stdout: str) -> set[str]:
    """The values `RESOLVE` found in the project's other files (`DAODAN_PUBLIC`), none without its line."""
    malformed = False
    for line in stdout.splitlines():
        if line.startswith("@@daodan-public "):
            try:
                parsed = json.loads(line[len("@@daodan-public "):])
            except ValueError:
                malformed = True
                break
            if isinstance(parsed, list):
                return set(parsed)
            malformed = True
            break
    if malformed:
        raise RuntimeError("the reader of the tracked .env files returned malformed published-values JSON")
    return set()


def _labels(values: dict[str, dict[str, str]]) -> dict[str, list[str]]:
    labels: dict[str, list[str]] = {}
    for path, found in values.items():
        for name, value in found.items():
            # also without the white space around it: a paste leaves a space nobody sees, and a reader that trims a
            # line (`app.cjs`, `tail`) then shows the value without it
            # nothing for a value that is not there: the run says its own gap for it (`missing selected value`)
            for form in dict.fromkeys((value, value.strip())) if value else ():
                if form:
                    labels.setdefault(form, []).append(f"{path}:{name}")
    return labels


def _prefix_tree(words: Collection[str], depth: int = 0) -> str:
    """The expression that matches the longest of `words` at a place, as a prefix tree (trie): a supplied file gives a word a
    line, and as plain alternatives each place of a text would try them all. `re` has no such optimization, and an
    Aho-Corasick library would be a native dependency for this one expression."""
    if depth == 40:  # words that each extend the one before: past here `re` nests too deep, and plain alternatives do
        return "|".join(map(re.escape, sorted(words, key=len, reverse=True)))
    starts: dict[str, list[str]] = {}
    for word in words:
        starts.setdefault(word[0], []).append(word)
    found = []
    for group in starts.values():
        shared = os.path.commonprefix(group)
        rest = [word[len(shared):] for word in group if word != shared]
        found.append(re.escape(shared) + (f"(?:{_prefix_tree(rest, depth + 1)}){'?' if len(rest) < len(group) else ''}" if rest else ""))
    return "|".join(found)


def _own_address(port: int, words: Collection[str]) -> str:
    """The expression of a start's own address in the forms its driver writes or reads (`PRINTED`, `app.cjs`), where no
    private word but the address itself (or with its last slash) goes past its end."""
    origins = {f"{scheme}{host}:{port}" for scheme in ("http://", "https://", "") for host in ("localhost", "127.0.0.1", "[::1]")}
    ends = tuple({origin[at:] for origin in origins for at in range(len(origin))})
    past = {word[len(end):] for word in words if word.startswith(ends) and word.removesuffix("/") not in origins
            for end in ends if len(word) > len(end) and word.startswith(end)}
    return f"(?:{'|'.join(map(re.escape, sorted(origins)))})" + rf"(?!\d{'|' + _prefix_tree(past) if past else ''})"


def masker(values: dict[str, dict[str, str]], ports: Collection[int] = ()) -> Callable[[str], str] | None:
    """Replace every non-empty private value, even a PIN inside a longer word. Never expand a reference. `ports` are
    those the person read in the plan before approving it: a start's own address (`http://localhost:<port>`) keeps
    its port when a private setting has the same number, and that number is replaced everywhere else."""
    labels = _labels(values)
    if not labels:
        return None
    own = "|".join(_own_address(port, labels) for port in sorted(set(ports)))
    # Literal alternatives in unstructured output, longest first, so replacements are never matched again.
    pattern = re.compile(f"({own or '(?!)'})|{_prefix_tree(labels)}")
    references = {value: f"[{','.join(sorted(names))}]" for value, names in labels.items()}
    return lambda text: pattern.sub(lambda match: match[1] or references[match[0]], text)


class ContactPhases:
    """Closed intervals from this run's drivers, on Kiri's clock. A phase never proves a caller."""

    def __init__(self, token: str):
        self.mark = f"DAODAN-CONTACT-{token} "
        self.windows: list[tuple[int, int, str]] = []
        self.overflow = False

    def read(self, text: str) -> None:
        # Keep only bounded numbers and known phases. Never copy log text into the proxy report.
        for line in text.splitlines():
            if not line.startswith(self.mark) or len(line) > 72:
                continue
            fields = line.split()
            if len(fields) != 4 or fields[1] not in ("install", "build", "test", "start", "explore"):
                continue
            if len(self.windows) >= egress_proxy.EVENTS:
                self.overflow = True
                return
            if all(len(x) <= 16 and _ascii_digits(x) for x in fields[2:]):
                start, end = map(int, fields[2:])
                if start < end:
                    self.windows.append((start, end, fields[1]))

    def __call__(self, ms: int | None) -> str | None:
        if ms is None or self.overflow:
            return None
        # The clock rounds to milliseconds. Equal endpoints and overlapping runs are ambiguous.
        found = None
        for begin, end, phase in self.windows:
            if begin <= ms <= end:
                if found is not None or ms in (begin, end):
                    return None
                found = phase
        return found


class RunOutput(NamedTuple):
    """What a run keeps of its text, set for every run. What it says is checked before it is kept or shown
    (`_checked_output`), as a token can come from elsewhere than a `.env` file: its rows (`mask_row`), its phases'
    logs, its result and gaps. A `private` run also holds values that `hide` replaces first: its log waits in
    `scratch` until the phase ends, a log cut at its limit is withheld whole, and the files it brings back are checked
    too (`scrubbed`). Another run brings them back as printed: they are what Daodan's readers parse (a CI's database
    URL its tests then get), and what the readers state leaves for a model through its own check."""
    scratch: Path
    values: dict[str, dict[str, str]]
    hide: Callable[[str], str] | None
    gaps: list[dict]
    private: bool = True
    scip_output: bool = False
    contact_phases: ContactPhases | None = None


RUN_OUTPUT = contextvars.ContextVar("run_output", default=None)
# What the person gives the exploration to pass a login (`explore.cjs`): private values of the run that the program
# started never receives.
LOGIN_USER, LOGIN_PASSWORD = "DAODAN_LOGIN_USER", "DAODAN_LOGIN_PASSWORD"


# The records of Daodan's own drivers that the host checks with a schema (`app.EXPLORATION`, `app.WINDOW_READING`).
# A file name has no grammar: an expression reads it.
_DRIVER_RECORD = re.compile(r"(explore|window)-\d+\.json")
# Fixed output paths Daodan's own drivers and observers write under `/daodan/out`: they hold only Daodan's own
# prefixes and numeric indices, never project text, so a short `.env` value like `0` or `1` never withholds them.
_DAODAN_OUTPUT_PATH = re.compile(
    r"^out(?:/(?:"
    r"(?:app|explore|window|startup|server|observed)-\d+(?:-\d+)?\.json"
    r"|(?:app|driver|build|tests)-\d+\.log"
    r"|verify-\d+-\d+\.log"
    r"|tests-\d+\.code"
    r"|(?:xvfb|recorder|sites|valgrind)\.log"
    r"|(?:recorder|sites)\.code"
    r"|calls\.json|kernel|table\.tsv|pkg-config-missing|test-tasks\.txt"
    r"|intervals-\d+(?:/(?:seq|ready-\d+(?:-\d+)?|interval-\d+-\d+(?:-\d+)?\.json))?"
    r"|calls(?:/\d+(?:-\d+)?(?:\.[a-z]+)?)?"
    r"))?$"
)


def _driver_names(name: str) -> frozenset[str] | None:
    """The key names that the schemas of the driver's record `name` state (`properties`, `required`), with the
    driver's other words (`app.EXPLORATION_WORDS`), None for any other file. They are Daodan's own words, which no program wrote: masked, a short private value (`en` inside
    `occurrence`) leaves no record. `jsonschema` checks a value against a schema and lists no name of one."""
    if not (kind := _DRIVER_RECORD.fullmatch(name)):
        return None
    from daodan.core.dynamic import app

    names: set[str] = set()
    pending = [app.EXPLORATION] if kind[1] == "explore" else [app.WINDOW_READING, app.WINDOW_FAILED]
    while pending:
        for word, part in pending.pop().items():
            if word == "required":
                names.update(part)
            elif word in ("properties", "$defs"):  # a name for each schema, where the others hold schemas
                names.update(part if word == "properties" else ())
                pending.extend(part.values())
            else:
                pending.extend(sub for sub in (part if isinstance(part, list) else [part]) if isinstance(sub, dict))
    return frozenset(names) | (app.EXPLORATION_WORDS if kind[1] == "explore" else frozenset())


def _redact(item, hide: Callable[[str], str], named: frozenset[str] | None = None):
    """`named` (`_driver_names`) says `item` is a record of Daodan's own driver: a key of those names stays, and so
    does what is no text: a counter, a boolean or a null of the driver, and the response code the browser read, which
    is a number of the program's. Every text is replaced as in any other output, and so is a key that a page or the
    program gave."""
    if isinstance(item, str):
        return hide(item)
    if isinstance(item, (list, tuple)):
        return [_redact(part, hide, named) for part in item]
    if isinstance(item, dict):
        result = {key if named and key in named else hide(key): _redact(part, hide, named) for key, part in item.items()}
        if len(result) != len(item):
            raise ValueError("ambiguous masked keys")
        return result
    if named is not None:
        return item
    raw = json.dumps(item)
    return said if (said := hide(raw)) != raw else item


def _checked_output(items: list, hide: Callable[[str], str] | None, gaps: list[dict],
                    records: dict[int, frozenset[str]] | None = None) -> list | None:
    """Scan only after substitution. A scanner diagnostic may itself quote the input. `records` gives, by its place
    in `items`, the names of each record of Daodan's own driver (`_redact`)."""
    from daodan.core import secret_mask

    gap = {"kind": "output_withheld", "detail": secret_mask.UNAVAILABLE}
    if gap in gaps:
        return None
    try:
        protected = [_redact(item, hide, (records or {}).get(place)) for place, item in enumerate(items)] if hide else items
        checked = secret_mask.tool_result({"output": protected})
        if "output" in checked:
            return checked["output"]
    except (ValueError, RecursionError):
        pass
    gaps.append(gap)
    return None


def public_requests(rows: list[dict]) -> list[dict]:
    """An approval names an actual destination. Never persist one containing a private value or approve a label."""
    active = RUN_OUTPUT.get()
    if not active or not active.private or not rows:  # a host and a port: only a private value can be one
        return rows
    checked = _checked_output(rows, active.hide, active.gaps)
    if checked is None:
        return []
    safe = [row for row, shown in zip(rows, checked) if row == shown]
    gap = {"kind": "output_withheld", "detail": "Network request withheld to protect private settings."}
    if len(safe) != len(rows) and gap not in active.gaps:
        active.gaps.append(gap)
    return safe


CONTACTS = contextvars.ContextVar("contacts", default=None)


def _record_contacts(result: dict, log: str, phase: str | ContactPhases | None) -> None:
    """Read inside RUN_OUTPUT, while the run still knows which values must stay private."""
    rows, gaps = egress.contacts(log, phase)
    safe = public_requests(rows)
    for target in (result, CONTACTS.get()):
        if target is None:
            continue
        if safe:
            target.setdefault("contacts", []).extend(safe)
        for gap in gaps:
            if gap not in target.setdefault("contact_gaps", []):
                target["contact_gaps"].append(gap)


def _partial_scip(data: bytes, labels: dict[str, list[str]]) -> bytes | None:
    """Derive a separate partial index from whole, unaffected protobuf records only.

    Never edit a symbol, a reference or a document in place. Dropping individual
    occurrences could turn an ambiguous lookup into an apparently certain answer.
    Bound the extra decode in private staging. Other or larger binaries stay withheld.
    """
    from google.protobuf.message import Error
    from daodan.core import scip_pb2

    if len(data) > 64 * 1024 * 1024:
        return None
    protected = tuple(value.encode() for value in labels)

    def safe(payload):
        return not any(value in payload for value in protected)

    try:
        source = scip_pb2.Index.FromString(data)
        if not source.metadata.tool_info.name or not safe(source.metadata.SerializeToString()):
            return None
        # A document can be split across records. Withhold all parts for the same file.
        omit = {doc.relative_path for doc in source.documents if not safe(doc.SerializeToString())}
        clean = scip_pb2.Index(metadata=source.metadata)
        for doc in source.documents:
            if doc.relative_path and doc.relative_path not in omit:
                clean.documents.add().CopyFrom(doc)
        if not any(o.symbol for doc in clean.documents for o in doc.occurrences):
            return None
        for symbol in source.external_symbols:
            if safe(symbol.SerializeToString()):
                clean.external_symbols.add().CopyFrom(symbol)
        # Length prefixes and adjacent fields can introduce a match on serialization.
        derived = clean.SerializeToString()
        return derived if safe(derived) else None
    except (Error, ValueError, RecursionError):
        return None


def scrubbed(paths: list[str], hide: Callable[[str], str] | None, values: dict[str, dict[str, str]],
             root, asked: bool = False, *, scip_output: bool = False) -> tuple[list[str], list[dict]]:
    """Check staged text, JSON and JSONL together. Never patch a binary that contains a private value. `asked` says
    the file is one Daodan requested by its exact name (`output_requests`): only then can it be a record of Daodan's
    own driver (`_driver_names`). In a folder brought back whole a file of that name is whatever a program wrote."""
    labels = _labels(values)
    gaps, pending, contents = [], [], []

    def flush() -> None:
        records = {place: names for place, (path, *_) in enumerate(pending)
                   if asked and (names := _driver_names(path.name)) is not None}
        checked = _checked_output(contents, hide, gaps, records)
        for index, (path, mode, editable, jsonl_flags) in enumerate(pending):
            if checked is None:
                path.unlink()
                continue
            value = checked[index]
            if not editable:
                if value != contents[index]:
                    path.unlink()
                    gaps.append({"kind": "output_withheld", "detail": "Cannot safely edit this output format."})
                continue
            if mode == "json":
                text = json.dumps(value, ensure_ascii=False) + "\n"
            elif mode == "jsonl":
                text = "\n".join(json.dumps(item, ensure_ascii=False) if is_json else str(item)
                                 for is_json, item in zip(jsonl_flags, value)) + ("\n" if value else "")
            else:
                text = value
            path.write_bytes(text.encode())
        pending.clear()
        contents.clear()

    size = 0
    for item in paths:
        path = Path(item)
        if not path.is_file():
            continue
        data = path.read_bytes()
        editable = path.name.endswith((*TEXTS, *JSONS, *JSONLS)) or path.name in STREAMS
        if not editable:
            names = sorted({label for value, said in labels.items() if value.encode() in data for label in said})
            if names:
                path.unlink()
                rel = path.relative_to(root).as_posix() if path.is_relative_to(root) else path.name
                derived = _partial_scip(data, labels) if scip_output and rel == "out/index.scip" else None
                if derived is None:
                    gaps.append({"kind": "output_withheld", "path": rel, "variables": names,
                                 "detail": f"{rel} holds the value of {', '.join(names)}, which Daodan keeps nowhere: "
                                           "the output is not kept"})
                    continue
                data = derived
                path.write_bytes(data)
                gaps.append({"kind": "scip_records_withheld", "path": rel,
                             "detail": "Protected SCIP records were withheld. Index coverage is partial."})
            if b"\0" in data:
                continue
        mode = "json" if path.name.endswith(JSONS) else "jsonl" if path.name.endswith(JSONLS) else "text"
        jsonl_flags: list[bool] = []
        try:
            if mode == "json":
                text = json.loads(data)
            elif mode == "jsonl":
                text = []
                for raw_line in data.decode("utf-8-sig", "replace").splitlines():
                    if not raw_line.strip():
                        continue
                    try:
                        text.append(json.loads(raw_line))
                        jsonl_flags.append(True)
                    except (ValueError, RecursionError):
                        text.append(raw_line)
                        jsonl_flags.append(False)
            else:
                text = data.decode("utf-8-sig", "replace" if editable else "strict")
        except (ValueError, RecursionError):
            if mode == "json":
                path.unlink()
                gaps.append({"kind": "output_withheld", "detail": "Cannot verify malformed JSON."})
            continue
        if pending and size + len(data) > LOG_CAP:
            flush()
            size = 0
        pending.append((path, mode, editable, jsonl_flags))
        contents.append(text)
        size += len(data)
    if pending:
        flush()
    return [path for path in paths if Path(path).is_file()], gaps


def mask_row(row: dict, hide: Callable[[str], str] | None, gaps: list[dict] | None = None) -> dict:
    """Protect diagnostic text in place, before recording it or giving it to observers: always checked, with private
    values replaced first when `hide` is given."""
    active = RUN_OUTPUT.get()
    if gaps is None:
        gaps = active.gaps if active else []
    keys = [k for k in ("cause", "commit_failed", "remedy", "command", "image", "pinned", "detail", "log_text")
            if row.get(k)]
    if keys:
        safe = _checked_output([row[k] for k in keys], hide, gaps)
        for index, key in enumerate(keys):
            row[key] = safe[index] if safe is not None else ([] if key == "command" else WITHHELD)
    return row


def filled(service: dict, values: dict[str, dict[str, str]]) -> dict:
    """A service whose `dotenv` names the tracked `.env` file of each variable it reads, with each value in place
    of its `${NAME}` (`MARKER`), as Compose interpolates it, in its variables, options and command: only in the run
    that starts it. An image it names so is pulled as `pull` (`image` stays as declared, for the record), and a bind
    mount's source so named is the project's file it gives, where that lies inside the project (else it stays: a
    source the copy does not hold, an empty folder, `bound`)."""
    names = service.get("dotenv") or {}
    if not names:
        return service
    resolved = exported(names.items(), values)

    def put(text: str) -> str:
        return MARKER.sub(lambda found: resolved.get(found.group(1), found.group()), str(text))

    def bind_source(source: str) -> str:
        given = posixpath.normpath(put(source))
        return source if posixpath.isabs(given) or given.split("/")[0] == ".." else given

    image = put(service.get("image") or "")
    return {**service, "env": {key: put(value) for key, value in (service.get("env") or {}).items()},
            "args": [put(arg) for arg in service.get("args") or ()],
            "command": [put(word) for word in service.get("command") or ()],
            **({"files": [[bind_source(source), target] for source, target in service["files"]]}
               if service.get("files") else {}),
            **({"pull": image} if image != (service.get("image") or "") else {})}


def append_record(record: Path, row: dict) -> None:
    with record.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(row, sort_keys=True) + "\n")


def kept(path: str) -> bool:
    """Whether a container path lies in the volumes a preparation hands to execution."""
    path = posixpath.normpath(path)
    return any(path == root or path.startswith(root + "/") for root in (WORKDIR, STATE))


def volume_registry() -> Path:
    """One file per run holding what the engine keeps for it: the engine, the process, the volume names and, where
    it has them, those of its kept images, its containers, its networks and its temporary folder."""
    return shared_cache_dir() / "container-volumes"


def record_volumes(entry: Path, engine: str, pid: int, names: list[str], images: list[str] = (),
                   containers: list[str] = (), networks: list[str] = (), folders: list[str] = (),
                   phases: dict[str, dict] | None = None) -> None:
    from daodan.core import engine_pass
    entry.parent.mkdir(parents=True, exist_ok=True)
    partial = entry.with_suffix(".partial")
    started = engine_pass._process_started(pid)
    partial.write_text(json.dumps({"engine": engine, "pid": pid, "volumes": names,
                                   **({"process_started": started} if started else {}),
                                   **({"images": list(images)} if images else {}),
                                   **({"containers": list(containers)} if containers else {}),
                                   **({"networks": list(networks)} if networks else {}),
                                   **({"folders": list(folders)} if folders else {}),
                                   **({"phases": phases} if phases else {})}), encoding="utf-8")
    os.replace(partial, entry)


def resolver(network: str) -> list[str]:
    """The words that give a new container on `network` the run's proxy as its resolver (`RESOLVERS`): none on a
    network that has no proxy, where Kiri's own resolver stays."""
    with _RESOLVERS_LOCK:
        volume = RESOLVERS.get(network)
    return ["--mount", f"type=volume,src={volume},dst=/etc/{RESOLV_CONF},volume-subpath={RESOLV_CONF},readonly"
            ] if volume else []


def hold(kind: str, name: str) -> None:
    """`name`, a container (`kind` `containers`), a network (`networks`), a volume (`names`) or a temporary folder
    (`folders`) of the run in course (`HELD`), put on its registry entry before the run uses it: the `finally` that
    removes it never runs in a process that is killed, and `sweep` then removes it by this name. Nothing outside a run."""
    held = HELD.get()
    if held is not None and name not in held[1][kind]:
        held[1][kind].append(name)
        record_volumes(held[0], **held[1])


def hold_phase(box: str, phase: str, private: bool) -> None:
    """`hold` of the container of `phase`, with what the machine's page says of it (`machine.read`): the phase, and
    whether its output is `private`, so not to be read before the phase ends and its check (`RunOutput`)."""
    held = HELD.get()
    if held is not None:
        held[1].setdefault("phases", {})[box] = {"phase": phase, "private": private}
    hold("containers", box)


def forget_container(name: str) -> None:
    """A container already removed, so the run need not ask the daemon to remove it again."""
    held = HELD.get()
    if held is not None and name in held[1]["containers"]:
        held[1]["containers"].remove(name)
        held[1].get("phases", {}).pop(name, None)


def running(engine: Engine, token: str) -> tuple[Path, dict]:
    """A run's registry entry (`HELD`): its file, named by the run's `token`, and what `record_volumes` writes
    there, nothing yet."""
    return (volume_registry() / f"{token}.json",
            {"engine": engine.name, "pid": os.getpid(), "names": [], "images": [], "containers": [], "networks": [],
             "folders": []})


@contextlib.contextmanager
def run_scratch():
    """A run's temporary folder (`SCRATCH`), on its registry entry (`hold`) while it is there."""
    with tempfile.TemporaryDirectory(prefix=SCRATCH) as folder:
        hold("folders", Path(folder).name)
        yield folder


def _scratch_removed(name: str) -> bool:
    """Whether the temporary folder `name` (`SCRATCH_NAME`) is gone, removed here where it was left."""
    folder = Path(tempfile.gettempdir()) / name
    shutil.rmtree(folder, ignore_errors=True)  # never through a link: `rmtree` refuses one
    return not os.path.lexists(folder)


def _removed(engine: Engine, kind: str, name: str) -> bool:
    """True only when removal succeeded or the engine explicitly says the resource is absent."""
    prefix = () if kind == "container" else (kind,)
    force = ("-f",) if kind in ("container", "image") else ()
    try:
        done = cli(engine, *prefix, "rm", *force, name, timeout=30)
    except (OSError, RuntimeError, subprocess.TimeoutExpired):
        return False
    if done.returncode == 0:
        return True
    message = ((done.stderr or b"") + (done.stdout or b"")).decode("utf-8", "replace").lower()
    return name.lower() in message and any(mark in message for mark in (
        f"no such {kind}", f"{kind} {name.lower()} not found", f'{kind} "{name.lower()}" not found'))


def remove_volumes(engine: Engine, entry: Path, pid: int, names: list[str], images: list[str] = (),
                   containers: list[str] = (), networks: list[str] = (), folders: list[str] = (), *,
                   keep_images: list[str] = (), keep_volumes: list[str] = ()) -> None:
    """Each container removed by name, running or not, then each network, volume and image, which a container
    would hold, and each temporary folder; the entry keeps only those still there, and goes when none is."""
    boxes = [name for name in containers if not _removed(engine, "container", name)]
    nets = [name for name in networks if not _removed(engine, "network", name)]
    left = [*keep_volumes, *(name for name in names if not _removed(engine, "volume", name))]
    kept = [*keep_images, *(name for name in images if not _removed(engine, "image", name))]
    scratch = [name for name in folders if not _scratch_removed(name)]
    if left or kept or boxes or nets or scratch:
        record_volumes(entry, engine.name, pid, left, kept, boxes, nets, scratch)
    else:
        entry.unlink(missing_ok=True)


def clean_run(engine: Engine, run: tuple[Path, dict], *, keep_images=(), keep_volumes=()) -> None:
    """Retry registered cleanup, keeping ownership only while a caller still uses an image or volume."""
    entry, held = run
    with _RESOLVERS_LOCK:
        for name in (*held["networks"], *(f"container:{box}" for box in held["containers"])):
            RESOLVERS.pop(name, None)
    try:
        remove_volumes(engine, entry, held["pid"] if keep_images or keep_volumes else 0,
                       [name for name in held["names"] if name not in keep_volumes],
                       [name for name in held["images"] if name not in keep_images],
                       held["containers"][::-1], held["networks"], held.get("folders", ()),
                       keep_images=keep_images, keep_volumes=keep_volumes)
    except OSError:
        pass  # a failed registry write leaves the previous receipt in place


def sweep(engine: Engine) -> None:
    """The containers, networks, volumes and kept images of this engine on record for a process that has ended,
    removed by name, and its temporary folder, with the copy and the logs it had not checked: the folder also where
    another engine, or another version of this one, started the run. An entry without
    containers, networks or folders, as a run wrote it before it recorded them, is read all the same."""
    folder = volume_registry()
    for entry in sorted(folder.glob("*.json")) if folder.is_dir() else []:
        try:
            held = json.loads(entry.read_text(encoding="utf-8"))
            if not isinstance(held, dict) or type(held.get("pid")) is not int or held["pid"] < 0:
                continue
            # A PID can already belong to another process after a reboot. Where
            # the OS or an older receipt lacks a start time, keep a live PID.
            started = held.get("process_started")
            if started is not None and (not isinstance(started, str) or not started):
                continue
            from daodan.core import engine_pass
            if engine_pass._pass_alive({"pid": held["pid"], "process_started": started}):
                continue
            folders = [name for name in held.get("folders") or () if isinstance(name, str) and SCRATCH_NAME.fullmatch(name)]
            if held["engine"] != engine.name:
                # A folder is the host's, whatever engine started the run, and the engine's name holds its versions:
                # after an update the log a killed run had not checked would stay for good. The rest waits for its engine.
                left = [name for name in folders if not _scratch_removed(name)]
                rest = {key: part for key, part in held.items() if key != "folders"}
                if left or any(held.get(kind) for kind in ("volumes", "images", "containers", "networks")):
                    partial = entry.with_suffix(".partial")
                    partial.write_text(json.dumps({**rest, **({"folders": left} if left else {})}), encoding="utf-8")
                    os.replace(partial, entry)
                else:
                    entry.unlink(missing_ok=True)
                continue
            names = [name for name in held["volumes"] if run_name(name, VOLUMES)]
            images = [name for name in held.get("images") or () if isinstance(name, str)
                      and (IMAGE_NAME.fullmatch(name) or is_app_image(name))]
            containers = [name for name in held.get("containers") or () if run_name(name, CONTAINERS)]
            networks = [name for name in held.get("networks") or () if run_name(name, NETWORKS)]
        except (OSError, ValueError, KeyError, TypeError, OverflowError):
            continue
        # A failed retry must not assign the receipt to the new holder of the PID.
        remove_volumes(engine, entry, 0 if started else held["pid"], names, images, containers, networks, folders)


Outputs = list[str] | tuple[str, ...] | dict[str, list[str]]


def output_requests(outputs: Outputs, out_dir: Path):
    """A list requests whole paths. A folder mapped to names requests only those individual files."""
    for path in outputs:
        if not isinstance(outputs, dict):
            yield path, out_dir, False
            continue
        name = posixpath.basename(path.rstrip("/"))
        if name in RUN_FILES or member_parts(name) != [name]:
            raise RuntimeError(f"output folder {path} refused")
        folder = out_dir / name
        folder.mkdir()
        for leaf in outputs[path]:
            if member_parts(leaf) != [leaf]:
                raise RuntimeError(f"output file {leaf} refused")
            yield posixpath.join(path, leaf), folder, True


def phase_log(folder: Path, name: str) -> Path:
    """Only the live readiness probe reads an unfinished log."""
    active = RUN_OUTPUT.get()
    return (active.scratch if active else folder) / f"{name}.log"


def _log_text(data: bytes, gaps: list[dict] | None) -> str:
    if gaps is not None and data.endswith(LOG_CUT):
        # A partial password at the cut cannot match its reference.
        gaps.append({"kind": "output_withheld", "detail": "The private log exceeded the capture limit."})
        return WITHHELD
    return data.decode("utf-8", "replace")


Interaction = Callable[[asyncio.subprocess.Process], Awaitable[None]]


async def interact(engine: Engine, box: str, timeout: float, exchange: Interaction) -> int:
    """Private, bounded stdin/stdout for a driver. No protocol frame goes to the execution log."""
    engine.check()
    argv = [*engine.argv, "start", "-ai", box]
    process = await asyncio.create_subprocess_exec(
        *argv, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
    try:
        async with asyncio.timeout(timeout):
            await exchange(process)
            process.stdin.close()
            return await process.wait()
    except TimeoutError:
        raise subprocess.TimeoutExpired(argv, timeout) from None
    except (EOFError, ValueError, OSError, RuntimeError):
        # A decoder error can include the complete frame. Keep it out of the run's public cause.
        raise RuntimeError("The private driver exchange failed") from None
    finally:
        if process.returncode is None:
            with contextlib.suppress(ProcessLookupError):
                process.kill()
            # A full, paused stdout prevents asyncio's wait from completing even after the child exits.
            await process.communicate()


def _memory_kill(engine: Engine, box: str) -> bool:
    """Read the engine's cgroup OOM report before removing a failed container. Exit 137 alone is ambiguous."""
    try:
        state = cli(engine, "inspect", "--format", "{{.State.OOMKilled}}", box, timeout=10)
        return state.returncode == 0 and state.stdout.strip() == b"true"
    except (OSError, RuntimeError, subprocess.TimeoutExpired):
        return False


# What Kiri writes to the output of its daemon when its agent ends, after it closed every running container with code 255
# (0.4.0, `Event::Lost` in crates/kiri/src/daemon/engine.rs). The code alone proves nothing: PHP ends a fatal error
# with 255 too, and Docker's command line shows no other sign of it.
AGENT_LOST = b"the host agent stopped unexpectedly"
REFUSED = "Error response from daemon: "  # how Docker's command line begins an answer of the engine


def _daemon_log_size() -> int:
    try:
        return (engine_home() / "daemon.log").stat().st_size
    except OSError:
        return 0


def _agent_lost(since: int) -> bool:
    """Whether the daemon's output says, past byte `since`, that Kiri lost its agent. The line comes a moment after
    the containers end, once Kiri has saved their state."""
    for _ in range(5):
        with contextlib.suppress(OSError), (engine_home() / "daemon.log").open("rb") as handle:
            handle.seek(since)
            if AGENT_LOST in handle.read():
                return True
        time.sleep(0.2)
    return False


def _engine_end(engine: Engine, box: str, code: int, log: Path, since: int) -> str | None:
    """Why `code`, which `start -a` of `box` ended with, is the engine's and not the program's; None when nothing says
    so, as when the state does not come. A container that ran has the same code in its state. Another one there means
    that the engine refused the start (a resource limit it cannot set, a program the image lacks) or stopped answering.
    With the same code, 255 is the engine's when Kiri lost its agent meanwhile."""
    lost = "it lost its agent, which ends every container with code 255"
    try:
        state = cli(engine, "inspect", "--format", "{{.State.ExitCode}}", box, timeout=10)
    except RuntimeError as error:  # on Linux its daemon has ended (`Engine.check`)
        return str(error)
    except (OSError, subprocess.TimeoutExpired):  # no state to compare with: the daemon's output can still tell
        return lost if code == 255 and _agent_lost(since) else None
    if state.returncode != 0:  # the phase has not removed its container yet, so an engine at work would know it
        said = state.stderr.decode("utf-8", "replace").strip().splitlines()
        return said[-1] if said else "it no longer answers"
    own = state.stdout.decode("utf-8", "replace").strip()
    if own == str(code):
        return lost if code == 255 and _agent_lost(since) else None
    if not _ascii_digits(own):
        return None
    with log.open("rb") as handle:
        handle.seek(max(log.stat().st_size - BUILD_LOG_TAIL, 0))
        said = [line for line in handle.read().decode("utf-8", "replace").splitlines() if line.startswith(REFUSED)]
    return said[-1].removeprefix(REFUSED) if said else f"its command line ended with code {code}, the container says {own}"


def phase(engine: Engine, name: str, *, image: str, command: list[str], network: str, env: dict[str, str],
          limits: dict, timeout: float, copy: Path | Callable[[], BinaryIO] | None, outputs: Outputs, out_dir: Path,
          volumes: list[str] = (), commit: str | None = None, flags: tuple[str, ...] = CAPLESS,
          log: str | None = None, paused: Callable[[], bool] | None = None,
          entrypoint: str | None = None, box: str | None = None, exchange: Interaction | None = None,
          step_token: str | None = None) -> dict:
    """One container from create to rm, with the `name:path` volumes mounted and `flags` (its user and
    capabilities) after its name: its record, with the outputs brought back; with `commit`, a container that exited
    with 0 is first committed as that image (`committed` in the record, or `commit_failed` with the engine's
    answer). Its log is `<name>.log`, or with `log` the end of `<log>.log`, which an earlier phase began. `paused`:
    while it holds, the time does not count against `timeout` (`attached`). `box` names the container, so that its
    caller can end it while it runs (`passive_run`). `copy` is a tar unpacked at the container's root: its path, or
    what opens it."""
    # Pin the parent of the whole phase, including CI pre-steps and package lifecycle scripts.
    # The original argv stays intact. Only the built-in project images opt in.
    if limits.get("workers") and (name in ("prepare", "execute", "steps", "generate", "node-restore", "node-generate")
                                  or name.startswith("served-")):  # a process app served again, as in the execution
        from daodan.core import preparation
        pin = preparation.parallelism(**limits["workers"])
        command = ["sh", "-c", pin + '\nexec "$@"', "daodan-workers", *command]
    clock = STAGE_TIME.get()
    timeout = clock.allow(timeout) if clock else timeout
    box = box or f"daodan-{uuid.uuid4().hex[:12]}"
    args = ["create", "--name", box, *flags, "--network", network, "--memory", str(limits["memory"]),
            "--memory-swap", str(limits["memory"]), "--pids-limit", str(limits["pids"]),
            "--security-opt", "no-new-privileges", "-w", WORKDIR]
    if exchange is not None:
        args.append("-i")
    if limits.get("cpus"):
        args += ["--cpus", str(limits["cpus"])]
    variables, private_input = environment_args(env)
    args += variables
    for mount in volumes:
        args += ["-v", mount]
    args += resolver(network)
    if entrypoint is not None:
        args += ["--entrypoint", entrypoint]
    row = {"phase": name, "engine": engine.name, "image": image, "command": list(command), "network": network,
           "limits": {**limits, "seconds": timeout}, "volumes": list(volumes),
           **({"flags": list(flags)} if flags else {}),
           "started_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "outputs": []}
    started = time.monotonic()
    waited = clock.waited if clock else 0.0
    cut = f"{name}: not started, the {clock.seconds:g} s of the analyzer are spent" if clock and timeout <= 0 else ""
    report, read_status, status_phases = PHASE_REPORT.get() or (None, None, ("execute",))
    active = RUN_OUTPUT.get()
    private = bool(active and active.private)  # its chunks wait for the check; any other run's go as they come
    if report:
        report(name, None)
    try:
        # An exchange is a private driver's; a run with no check of its output (`RUN_OUTPUT`) says nothing of it.
        hold_phase(box, name, private or active is None or exchange is not None)
        if cut:
            raise RuntimeError(cut)
        checked(cli(engine, *args, image, *command, **private_input), "create")
        if copy is not None:
            with (copy() if callable(copy) else copy.open("rb")) as handle:
                checked(cli(engine, "cp", "-", f"{box}:/", stdin=handle), "cp of the copy")
        path = out_dir / f"{log or name}.log"
        row["log"] = str(path)
        pending = phase_log(out_dir, name) if active else path
        since = _daemon_log_size()
        with pending.open("ab" if log and not active else "wb") as handle:
            try:
                if exchange is not None:
                    row["exit_code"] = asyncio.run(interact(engine, box, timeout, exchange))
                else:
                    row["exit_code"] = attached(engine, box, handle, timeout, paused,
                                                **({"output": lambda chunk: report(name, chunk)} if report and not private else {}))
                row["outcome"] = "exited"
            except subprocess.TimeoutExpired:
                with contextlib.suppress(OSError, subprocess.TimeoutExpired):
                    cli(engine, "kill", box, timeout=10)
                row["exit_code"], row["outcome"] = None, "timeout"
                if clock:  # in an observation the run's own limit says it (`tests_timeout`)
                    cut = row["cause"] = f"{name}: cut off at its time limit ({timeout:.0f} s)"
        if row.get("outcome") in ("exited", "timeout") and _memory_kill(engine, box):
            row["cause"] = (f"{name}: the kernel killed a process at the container's memory limit "
                            f"({limits['memory'] / 2**30:g} GiB)")
            if active:
                active.gaps.append({"kind": "memory_limit_reached", "path": f"{log or name}.log", "detail": row["cause"],
                                    "remedy": "raise the project's container memory limit or reduce the tool's workers"})
        elif row.get("exit_code") and (why := _engine_end(engine, box, row["exit_code"], pending, since)):
            del row["exit_code"]
            raise RuntimeError(f"{name}: Daodan's Kiri did not run the command to its end: {why}")
        budget = OUTPUT_CAP
        for path, folder, single_file in output_requests(outputs, out_dir):
            files, size = fetch(engine, box, path, folder, budget, single_file=single_file)
            row["outputs"] += files
            budget -= size
        if commit and row["outcome"] == "exited" and row["exit_code"] == 0:
            done = cli(engine, "commit", box, commit)
            if done.returncode == 0:
                row["committed"] = commit
            else:
                row["commit_failed"] = (done.stderr or done.stdout or b"").decode("utf-8", "replace").strip()
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        # A copy of the outputs that failed adds its cause to that of a container already cut or killed.
        row["outcome"], row["cause"] = "failed", "; ".join(filter(None, (row.get("cause"), str(error))))
    finally:
        if _removed(engine, "container", box):
            forget_container(box)
        row["duration_seconds"] = round(time.monotonic() - started, 3)
        if clock:
            clock.add(name, row["duration_seconds"], row.get("outcome", "interrupted"), row.get("exit_code"),
                      clock.waited - waited)
    if cut and active:
        # Whatever the adapter keeps of a phase that was cut, the language is partial (`engine_pass`).
        active.gaps.append({"kind": "time_limit_reached", "path": f"{log or name}.log", "detail": cut,
                            "remedy": f"see {log or name}.log for what was under way; a new analysis tries again"})
    if active:
        if row.get("log") and pending.is_file():
            row["log_text"] = tool_progress.unmarked(
                _log_text(pending.read_bytes(), active.gaps if private else None))
            if name == "execute":
                row["_passive_turns"] = sorted({
                    int(parts[1]) for parts in (line.split() for line in row["log_text"].splitlines())
                    if len(parts) == 2 and parts[0] == "DAODAN-PASSIVE" and _ascii_digits(parts[1])
                })
            if active.contact_phases and name in ("prepare", "execute"):
                active.contact_phases.read(row["log_text"])
            if step_token:
                row["_step_marks"] = _bounded_step_marks(row["log_text"], step_token)
            if read_status and (name in status_phases or ("served-" in status_phases and name.startswith("served-"))):
                read_status(row["log_text"])
        mask_row(row, active.hide)
        if "log_text" in row:
            data = row.pop("log_text").encode()
            with Path(row["log"]).open("ab" if log else "wb") as handle:
                handle.write(data)
            if report and private:
                with contextlib.suppress(Exception):
                    report(name, data)
    if row.get("commit_failed"):
        row["commit_failed"] = row["commit_failed"][-400:]
    return row


def logged(stream, handle, cap: int | None = None, tail: bytearray | None = None, *, output=None) -> None:
    """What a container prints (`stream`), into its log (`handle`) up to `LOG_CAP` bytes, then `LOG_CUT` once: the
    rest is read and dropped, so a project that prints without end fills no disk and never waits on a full pipe."""
    written, cut = 0, False
    cap = LOG_CAP if cap is None else cap
    with stream:
        for chunk in iter(lambda: stream.read1(2**16), b""):
            if output:
                # Status callbacks must not close the pipe of a running container.
                with contextlib.suppress(Exception):
                    output(chunk)
            if tail is not None:
                tail.extend(chunk)
                del tail[:-BUILD_LOG_TAIL]
            room = cap - written
            try:
                if room > 0:
                    handle.write(chunk[:room])
                    written += min(len(chunk), room)
                if len(chunk) > room and not cut:
                    handle.write(LOG_CUT)
                    cut = True
                handle.flush()
            except (OSError, ValueError):  # the log takes no more: the container is read to its end all the same
                written, cut = cap, True


def _stop_cli(process) -> None:
    if process.poll() is None:
        with contextlib.suppress(OSError, subprocess.TimeoutExpired):
            process.kill()
            process.wait(timeout=5)


def attached(engine: Engine, box: str, handle, timeout: float, paused: Callable[[], bool] | None = None, *,
             output=None) -> int:
    """`start -a` of the created `box`, what it prints into `handle` (`logged`), within `timeout` seconds: with
    `paused`, the seconds while it holds (a connection waits for the user's answer, `Asked.waiting`) do not count, so
    the person's time is never the command's. Its exit code; TimeoutExpired once the time is spent, the CLI's process
    ended."""
    engine.check()
    argv = [*engine.argv, "start", "-a", box]
    process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    reader = threading.Thread(target=logged, args=(process.stdout, handle),
                              kwargs={"output": output} if output else {}, daemon=True)
    reader.start()
    spent, last = 0.0, time.monotonic()
    try:
        while True:
            try:
                return process.wait(timeout=min(egress.POLL, max(timeout - spent, 0.01)))
            except subprocess.TimeoutExpired:
                now = time.monotonic()
                waiting = bool(paused and paused())
                if waiting and (clock := STAGE_TIME.get()):
                    clock.waited += now - last
                spent, last = spent + (0.0 if waiting else now - last), now
                if spent >= timeout:
                    raise subprocess.TimeoutExpired(argv, timeout) from None
    finally:
        _stop_cli(process)
        reader.join(30)  # the CLI ended: its end of the pipe is closed, and the log holds all it is to hold


class Header(tarfile.TarInfo):
    """A tar header read with the refusals CPython's reader lacks in some supported releases: a negative size,
    which before its fix of CVE-2025-8194 sends the reader back to the same header forever, and a pax header over
    `HEADER_CAP`, which before 3.12.6 it parses with backtracking (CVE-2024-6232). A GNU long name over the cap
    is refused too: no output needs one."""

    def _block(self, count):
        if count < 0:
            raise tarfile.ReadError("a header gives a negative size")
        return super()._block(count)

    def _proc_pax(self, archive):
        self.capped()
        return super()._proc_pax(archive)

    def _proc_gnulong(self, archive):
        self.capped()
        return super()._proc_gnulong(archive)

    def capped(self) -> None:
        if self.size > HEADER_CAP:
            raise tarfile.ReadError(f"a header of {self.size} bytes, over the {HEADER_CAP} a name and its times need")


def member_parts(name: str) -> list[str] | None:
    """The folders and file name of an archive member below its folder, or None for a name that could leave the
    folder or that some system cannot hold as written (the same rule everywhere)."""
    parts = [part for part in name.split("/") if part not in ("", ".")]
    if not parts or name.startswith("/") or any(part == ".." or UNSAFE_PART.fullmatch(part) for part in parts):
        return None
    return parts


def unpack(bundle: tarfile.TarFile, members: list[tarfile.TarInfo], folder: Path, path: str) -> None:
    """Every member written by Daodan into the empty `folder`, never by tarfile's extraction: names checked
    first, folders made, regular files copied from their content and created, never opened over a file."""
    placed = []
    for member in members:
        parts = member_parts(member.name)
        if parts is None:
            raise RuntimeError(f"output {path} refused: the member name {member.name!r} leaves its folder or is "
                               "not a file name on every system")
        placed.append((member, folder.joinpath(*parts)))
    for member, target in placed:
        if member.isdir():
            target.mkdir(parents=True, exist_ok=True)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        with bundle.extractfile(member) as source, target.open("xb") as handle:
            shutil.copyfileobj(source, handle, 2**20)


def fetch(engine: Engine, box: str, path: str, out_dir: Path, budget: int, *,
          single_file: bool = False) -> tuple[list[str], int]:
    """A declared output brought out as a plain tar, read only up to `budget` bytes of files with `Header`:
    regular files and folders only, their sizes summed before anything is written, then written by `unpack`
    into a fresh empty folder and moved into `out_dir`, never over a file already there. Nothing when it is
    missing."""
    with tempfile.TemporaryFile() as archive:
        deadline = time.monotonic() + OUTPUT_COPY_TIMEOUT
        engine.check()
        process = subprocess.Popen([*engine.argv, "cp", f"{box}:{path}", "-"], stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        errors: list[Exception] = []
        cancelled = threading.Event()
        diagnostic = io.BytesIO()

        def copy_output() -> None:
            size = 0
            try:
                with process.stdout as stream:
                    while not cancelled.is_set() and (chunk := stream.read1(2**20)):
                        if cancelled.is_set():
                            break
                        size += len(chunk)
                        if size > budget + STREAM_SLACK:
                            raise RuntimeError(f"output {path} is over the {budget} bytes the run may still bring back")
                        archive.write(chunk)
            except (OSError, RuntimeError, ValueError) as error:
                errors.append(error)

        reader = threading.Thread(target=copy_output, daemon=True)
        stderr = threading.Thread(target=logged, args=(process.stderr, diagnostic, HEADER_CAP), daemon=True)
        try:
            stderr.start()
            reader.start()
            reader.join(OUTPUT_COPY_TIMEOUT)
            if reader.is_alive():
                raise RuntimeError(f"copy of {path} timed out after {OUTPUT_COPY_TIMEOUT} s")
            if errors:
                raise errors[0]
            try:
                code = process.wait(timeout=max(0.0, deadline - time.monotonic()))
            except subprocess.TimeoutExpired:
                raise RuntimeError(f"copy of {path} timed out after {OUTPUT_COPY_TIMEOUT} s") from None
            stderr.join(max(0.0, deadline - time.monotonic()))
            if stderr.is_alive():
                raise RuntimeError(f"copy of {path} timed out after {OUTPUT_COPY_TIMEOUT} s")
        finally:
            cancelled.set()
            _stop_cli(process)
        if code != 0:
            message = diagnostic.getvalue().decode("utf-8", "replace").strip()
            lowered = message.lower()
            if path in message and ("could not find the file" in lowered or "no such file or directory" in lowered):
                return [], 0
            if active := RUN_OUTPUT.get():
                message, = _checked_output([message], active.hide, active.gaps) or [""]
            raise RuntimeError(f"copy of {path} failed with code {code}: {message[-400:] or 'no message'}")
        archive.seek(0)
        try:
            with tarfile.open(fileobj=archive, mode="r:", tarinfo=Header) as bundle:
                members = bundle.getmembers()
                if single_file and (len(members) != 1 or not members[0].isfile()
                                    or member_parts(members[0].name) != [posixpath.basename(path)]):
                    raise RuntimeError(f"output {path} refused: expected one regular file of that name")
                odd = [member.name for member in members if not (member.isfile() or member.isdir())]
                if odd:
                    raise RuntimeError(f"output {path} refused: {', '.join(odd[:3])} are not regular files or folders")
                total = sum(member.size for member in members if member.isfile())
                if total > budget:
                    raise RuntimeError(f"output {path} holds {total} bytes, over the {budget} the run may still "
                                       "bring back")
                active = RUN_OUTPUT.get()
                # A private run's files wait in its scratch until checked. Another run's are what Daodan's readers
                # parse (`RunOutput`): they come back as printed.
                private = bool(active and active.private)
                fresh = Path(tempfile.mkdtemp(prefix=".incoming-", dir=active.scratch if private else out_dir))
                try:
                    unpack(bundle, members, fresh, path)
                    if private:
                        names = [entry.name for entry in members]
                        # A single file has already matched the exact name Daodan requested; fixed Daodan output
                        # names carry no project text so a short `.env` value like `0` cannot withhold `/daodan/out`.
                        checked_names = [name for name in names if not _DAODAN_OUTPUT_PATH.fullmatch(name.rstrip("/"))]
                        if not single_file and checked_names and _checked_output(checked_names, active.hide, active.gaps) != checked_names:
                            active.gaps.append({"kind": "output_withheld", "detail": "Unsafe output path."})
                            return [], total
                        paths = [str(fresh / entry.name) for entry in members if entry.isfile()]
                        _, withheld = scrubbed(paths, active.hide, active.values, fresh, asked=single_file,
                                               scip_output=active.scip_output)
                        active.gaps.extend(withheld)
                        members = [entry for entry in members if (fresh / entry.name).is_file()]
                    for item in sorted(fresh.iterdir()):
                        if item.name in RUN_FILES or (out_dir / item.name).exists():
                            raise RuntimeError(f"output {path} refused: it would replace {out_dir / item.name}")
                    for item in sorted(fresh.iterdir()):
                        shutil.move(str(item), str(out_dir / item.name))
                finally:
                    shutil.rmtree(fresh, ignore_errors=True)
        except (tarfile.TarError, OSError) as error:
            raise RuntimeError(f"output {path} refused: {error}") from error
    return [str(out_dir / member.name) for member in members if member.isfile()], total


def internal_network(engine: Engine, network: str) -> None:
    """Create an isolated bridge, or report a gap before any project command can run on it: only Kiri 0.3.0 or
    later, Daodan's engine, keeps the host off the bridge (`KIRI_ISOLATED`)."""
    version = cli(engine, "version", "--format", "{{.Server.APIVersion}}", timeout=30)
    said = version.stdout.decode("utf-8", "replace").strip() if version.returncode == 0 else ""
    # Kiri puts its Cargo semver in the `Kiri` server component. Its API version is the one it offers Docker's clients.
    from daodan.core import versions
    isolated = False
    components = cli(engine, "version", "--format",
                     "{{range .Server.Components}}{{.Name}}={{.Version}}\n{{end}}", timeout=30)
    if components.returncode == 0:
        for line in components.stdout.decode("utf-8", "replace").splitlines():
            name, sep, version = line.partition("=")
            if not sep or name.strip() != "Kiri":
                continue
            if versions.semver_at_least(version, KIRI_ISOLATED):
                isolated = True
                break
    if not isolated:
        cause = f"{engine.name} (API {said or 'unknown'}) cannot isolate the host from the run's network"
        remedy = "update Daodan: its engine must be Kiri 0.3.0 or later"
        raise Gap(cause, remedy, [{"kind": "gateway_open", "engine": engine.name, "api": said or "unknown",
                                   "detail": cause, "remedy": remedy}])
    hold("networks", network)
    checked(cli(engine, "network", "create", *INTERNAL_NETWORK, *NO_HOST_ON_BRIDGE, network), "network create")


def start_proxy(engine: Engine, box: str, network: str, registries: tuple[str, ...], project: str,
                ask: bool = False) -> None:
    """The proxy of a run, the gateway of its `network`, open to the `registries` that `egress.decide` allows the
    project (`egress.name`): any other host is refused, and what it was asked is in the proxy's log (`PROXY_SCRIPT`),
    where the host reads it as a request or a `host_denied` gap. No container is told about it: each one on `network`
    asks it for every name (`name_resolver`) and reaches it at the address it answers. The hosts the user approved for the project, always or for this analysis,
    are open too: the run that asked for one, run again after the answer, reaches it. Every host the proxy gets is one
    `egress.decide` allows: a blocked host is never open, whatever list holds it. With `ask` (a person answers,
    `egress.answerable`), a host it does not open is held for the answer `Asked` copies in, not refused. It takes
    ports 53, 80 and 443 as user 65532 with no capability: Kiri lets a process of a container listen at any port, as
    Docker does (`net.ipv4.ip_unprivileged_port_start=0` in the container's own network namespace, its `hostopts.rs`).
    A proxy that could not take them never says `ready`, and the run fails with that cause."""
    state, answers = egress.load(project), egress.session(project)
    allowed = tuple(host for host in dict.fromkeys([*registries, *state["always"], *answers["allow"]])
                    if egress.decide(host, project, state, answers) == "allow")
    hold("containers", box)
    checked(cli(engine, "create", "--name", box, *UNPRIVILEGED, "--memory", str(128 * 2**20), "--pids-limit",
                str(PROXY_PIDS),
                *(("-e", f"{egress_proxy.ASK_ENV}={ANSWER_DIR}") if ask else ()),
                PROXY_IMAGE, *egress_proxy.container_exec_command(allowed)), "create of the proxy")
    checked(cli(engine, "network", "connect", "--alias", "proxy", network, box), "network connect of the proxy")
    checked(cli(engine, "start", box), "start of the proxy")
    for _ in range(50):
        if b"ready" in cli(engine, "logs", box).stdout:
            name_resolver(engine, box, network)
            return
        time.sleep(0.2)
    raise RuntimeError("the registry proxy did not start")


def name_resolver(engine: Engine, box: str, network: str) -> None:
    """The volume whose one file names the proxy `box` as the resolver of `network` (`RESOLVERS`), held on the run in
    course: the address the engine gave the proxy there, written by `cp` into a container that never starts.
    RuntimeError where the engine says no address: a run whose names nobody answers reaches nothing, and says why."""
    said = checked(cli(engine, "inspect", "--format",
                       f'{{{{(index .NetworkSettings.Networks "{network}").IPAddress}}}}', box, timeout=30),
                   "inspect of the proxy").stdout.decode("utf-8", "replace").strip()
    try:
        address = ipaddress.IPv4Address(said)
    except ValueError:
        raise RuntimeError(f"the engine gave the proxy no address on {network}") from None
    volume, writer = f"daodan-dns-{uuid.uuid4().hex[:12]}", f"daodan-{uuid.uuid4().hex[:12]}"
    hold("names", volume)
    checked(cli(engine, "volume", "create", volume), "volume create of the resolver")
    hold("containers", writer)
    try:
        checked(cli(engine, "create", "--name", writer, *UNPRIVILEGED, "--network", "none", "-v", f"{volume}:/dns",
                    PROXY_IMAGE, "true"), "create of the resolver's writer")
        with supplied_tar({f"/dns/{RESOLV_CONF}": f"nameserver {address}\n".encode("ascii")}) as files:
            checked(cli(engine, "cp", "-", f"{writer}:/", stdin=files), "cp of the resolver")
    finally:
        if _removed(engine, "container", writer):
            forget_container(writer)
    with _RESOLVERS_LOCK:
        RESOLVERS[network] = volume


class Asked:
    """The connections a run's proxy holds for the user's answer (`start_proxy` with `ask`), answered while the run
    goes, as a PC's firewall answers: a thread reads the proxy's log every `egress.POLL` seconds; a host it holds
    (`egress.ASKED`) is a request of the project's at once (`egress.collect`, `held`: the popup in the app), and once
    `egress.decide` no longer says "ask" for it (the user answered, `egress.reply`) the answer is copied into the proxy's
    container (`ANSWER_DIR`, with `cp`, the one way into a container every engine has), where the proxy reads it. The
    channel is the engine's own CLI: `logs` out, `cp` in. `waiting` holds while a client still waits (the phase's time
    limit is paused, `attached`); `settle`, once the run ended, waits for the answers its tool left behind when it gave
    up (`egress.GONE`) and says whether one of those was allowed: the run then goes once more (`run_in_container`)."""

    def __init__(self, engine: Engine, box: str, project: str):
        self.engine, self.box, self.project = engine, box, project
        self.rows: dict[str, dict] = {}  # host -> its request, as the proxy asked it
        self.said: dict[str, str] = {}  # host -> "allow" or "deny", copied into the proxy
        self.deadlines: dict[str, float] = {}  # host -> when its own wait ends (`egress.ANSWER_TIMEOUT`)
        self.asks: set[str] = set()  # the hosts the user had yet to decide at the last turn
        self.heard = float("-inf")  # when the user last decided one of them
        self.gone: set[str] = set()  # the hosts a client stopped waiting for
        self.lock, self.stop = threading.Lock(), threading.Event()
        # the context of the run: the tool its requests are asked under (`egress.asking`)
        self.thread = threading.Thread(target=contextvars.copy_context().run, args=(self.loop,), daemon=True)

    def loop(self) -> None:
        while not self.stop.wait(egress.POLL):
            try:
                self.turn()
            except (OSError, RuntimeError, ValueError):  # a shared file that cannot be read now: the next turn reads it again
                pass

    def turn(self) -> None:
        """One read of the proxy's log and of the user's answers."""
        try:
            log = cli(self.engine, "logs", self.box, timeout=60).stdout.decode("utf-8", "replace")
        except (OSError, RuntimeError, subprocess.TimeoutExpired):
            return
        pending = [row for row in egress.refused(log, egress.ASKED)
                   if row["host"] not in self.rows and row["host"] not in self.said]
        fresh = public_requests(pending)
        for row in pending:
            if row not in fresh:
                self.answer(row["host"], "deny")
        now, state, answers = time.monotonic(), egress.load(self.project), egress.session(self.project)
        asks = {host for host in self.rows if egress.decide(host, self.project, state, answers) == "ask"}
        if self.asks - asks:
            self.heard = now
        self.asks = asks | {row["host"] for row in fresh}
        # Each host has its own time. When one ran out of it and no answer came for as long, nobody is at the App: a host
        # asked then does not wait, or a project that asks for one new host after another would hold its run for ever.
        away = now - self.heard >= egress.ANSWER_TIMEOUT and any(now >= self.deadlines[host] for host in asks)
        with self.lock:
            self.deadlines.update((row["host"], now if away else now + egress.ANSWER_TIMEOUT) for row in fresh)
            self.rows.update((row["host"], row) for row in fresh)
            self.gone |= {row["host"] for row in egress.refused(log, egress.GONE)}
        if fresh:  # the requests, at once: the app shows them while the connection waits
            egress.collect(self.project, fresh, waits=True)
        state, answers = egress.load(self.project), egress.session(self.project)
        for host in [host for host in list(self.rows) if host not in self.said]:
            said = egress.decide(host, self.project, state, answers)
            if said != "ask":
                self.answer(host, said)
            elif now >= self.deadlines[host]:
                self.answer(host, "deny")  # this proxy only. Never write a decision for the person.

    def answer(self, host: str, now: str) -> None:
        """`now` ("allow" or "deny") for `host`, into the proxy's container: a tar with the one file, through `cp -`;
        said once the engine took it (a copy that fails is tried again at the next turn)."""
        with tempfile.TemporaryFile() as handle:
            egress_proxy.write_answer_tar(handle, host, now, ANSWER_DIR)
            handle.seek(0)
            try:
                copied = cli(self.engine, "cp", "-", f"{self.box}:/", stdin=handle, timeout=60).returncode == 0
            except (OSError, RuntimeError, subprocess.TimeoutExpired):
                copied = False
        if copied:
            with self.lock:
                self.said[host] = now

    def waiting(self) -> bool:
        with self.lock:
            now = time.monotonic()
            return any(host not in self.said and host not in self.gone and now < self.deadlines[host]
                       for host in self.rows)

    def start(self) -> None:
        self.thread.start()

    def end(self) -> None:
        """The thread ends, after one last read while the proxy is there."""
        self.stop.set()
        self.thread.join()
        try:
            self.turn()
        except (OSError, RuntimeError, ValueError):
            pass

    def settle(self) -> tuple[list[dict], bool]:
        """Once the run ended: wait what is left of each host's time (`egress.wait`), then report the hosts
        whose client did not get its answer (it gave up, or its run ended first) that the user refused, which the proxy
        never said it refused, and whether one of them was allowed."""
        left = [host for host in self.rows if host not in self.said]
        for host in left:
            egress.wait(self.project, [host], deadline=self.deadlines[host])
        state, answers = egress.load(self.project), egress.session(self.project)
        unanswered = [host for host in self.rows if host in self.gone or host in left]
        final = {host: self.said.get(host) or egress.decide(host, self.project, state, answers) for host in unanswered}
        return ([self.rows[host] for host in unanswered if final[host] != "allow"],
                any(now == "allow" for now in final.values()))


class Said(NamedTuple):
    """What the runs within `beside` say: each run's `services` and `ci_steps`, wherever its record lies, and the hosts
    it `asked` that the user has yet to answer (its result's, `run_in_container`)."""
    services: list
    ci_steps: list
    asked: list

    def unapproved(self, gaps: Collection[dict]) -> list[dict]:
        """The `approval_required` gap of the hosts asked, where `gaps` hold none: `run_in_container` gives it to a run
        that failed, and a run that went on past a refusal is one too, so its result is not complete."""
        if not self.asked or any(gap.get("kind") == "approval_required" for gap in gaps):
            return []
        return egress.approval_gap(list({(row["host"], row["port"]): row for row in self.asked}.values()), "ran")


@contextlib.contextmanager
def beside(services: list[dict], env: dict[str, str], steps: list[dict] = (),
           dotenv_env: list[tuple[str, str]] = (), secret_env: dict[str, str | None] | None = None,
           file_env: dict[str, list[str]] | None = None):
    """Within it every `run_in_container` starts `services` in the pod its execution joins, gives both phases
    `env` under its caller's variables and runs `steps` at the end of its preparation: the dynamic step's, so the
    tests of every observer get the services the project's CI declares, the variables its jobs give them and the
    steps its jobs run before them. Each service is `{name, image, host, env, args, command}` (`args` options of
    `create`, `command` the image's command replaced when not empty), with `aliases`, `wait`, `after` and `files`
    where it has them (`start_services`); the pod's hosts name 127.0.0.1 for a `host` or an alias other than
    localhost (the module's docstring). Each step is `{declared_in, cwd, run}`, with `name`, `env` and `shell`
    where it has them (`steps_script`). Optional `dotenv_env` and `secret_env` carry chosen `.env` references and
    user-written values to execution. `file_env` grants assignments in the execution's files independently.
    It yields a `Said` each run within extends with
    its result's `services`, `ci_steps` and `asked`."""
    said = Said([], [], [])
    token = BESIDE.set((list(services), dict(env), list(steps), said))
    env_token = BESIDE_ENV.set((list(dotenv_env), dict(secret_env or {}), file_env or {}))
    try:
        yield said
    finally:
        BESIDE.reset(token)
        BESIDE_ENV.reset(env_token)


GITHUB_FILES = ("ENV", "PATH", "OUTPUT")  # the command files a GitHub step writes for the steps after it


def steps_script(steps: list[dict], limit: float, token: str, workers: dict | None = None) -> str:
    """POSIX sh that runs its arguments (a preparation), then each of `steps` as GitHub's runner runs a `run:` step:
    in its folder under the copy, with `CI=true` and its variables, by its shell (`bash -e`, else `sh -e`, as GitHub
    picks one when the step names none), all of them within `limit` seconds (coreutils' or BusyBox's `timeout`,
    where the image has one); a step that fails does not stop the next. Each step's output lies between two lines of
    `token` that `stepped` reads: its code and its seconds. GitHub's command files (`GITHUB_ENV`, `GITHUB_PATH`,
    `GITHUB_OUTPUT`) are empty files of the step's own, made before it runs (GitHub's toolkit, `@actions/core`,
    refuses one that does not exist), so writing one does not fail it; one it leaves written is a
    line `stepped` reads too. What it sets is not carried to the next steps or the tests: GitHub's runner
    (actions/runner), which reads those files, does not run in Kiri, and Daodan does not imitate it. A GitHub step
    has `RUNNER_OS` too, as the Ubuntu runner whose conditions the pre-map evaluated (`workflow_linux.mjs`), whatever
    its `env` says: GitHub lets no workflow set it. A GitLab line gets none of them."""
    from daodan.core import preparation
    from daodan.core.premap import mercury_ci_files
    mark = f"@@daodan-step-{token}"
    files = f"/tmp/daodan-github-{token}"
    lines = ['( "$@" ) || exit $?', f"mkdir -p {files}",
             'if command -v timeout >/dev/null 2>&1; then b() { timeout -k 10 "$@"; }; else b() { shift; "$@"; }; fi',
             'if command -v bash >/dev/null 2>&1; then SH="bash -e"; else SH="sh -e"; fi',
             f"D=$(( $(date +%s) + {int(limit)} ))"]
    if workers:
        limits = preparation.worker_limits(workers["variables"], workers.get("overrides", ()))
        lines.append(f"daodan_workers() {{\n{limits}\n}}")
    for number, step in enumerate(steps):
        exports = "".join(f"export {key}={shlex.quote(str(value))}; "
                          for key, value in {"CI": "true", **(step.get("env") or {})}.items()
                          if IDENTIFIER.fullmatch(str(key)) and not (workers and key == preparation.CPUS_ENV))
        if workers and step.get("env"):
            # A step's own environment takes precedence over the job's, within the same CPU allocation.
            exports += "daodan_workers || exit 70; "
        shell = STEP_SHELLS[step.get("shell")]
        # The command files a workflow's step has. Forgejo's runner and Gitea's give them under their own name too
        # (`FORGEJO_ENV`, `GITEA_ENV`: `act/runner`). A GitLab line has none, as GitLab's runner gives it none.
        workflow = step["declared_in"].partition("#")[0]
        github = mercury_ci_files.is_workflow(workflow)
        forges = dict.fromkeys(("GITHUB", workflow.partition("/")[0].removeprefix(".").upper()))
        written = " ".join(f"{files}/{number}.{name}" for name in GITHUB_FILES) if github else ""
        exports += "export RUNNER_OS=Linux; " + "".join(
            f"export {forge}_{name}={files}/{number}.{name}; " for forge in forges for name in GITHUB_FILES) if github else ""
        lines += [f"s=$(date +%s); l=$((D - s)); "
                  + (f"for f in {written}; do true > \"$f\"; done 2>/dev/null; " if github else "")
                  + f"echo {mark} begin {number}",
                  f'if [ "$l" -gt 0 ]; then ( cd {shlex.quote(step.get("cwd") or ".")} || exit; {exports}'
                  f'b "$l" {shell} -c {shlex.quote(step["run"])} ) </dev/null; c=$?; e=$(( $(date +%s) - s )); '
                  'if [ "$c" -eq 124 ] || { [ "$c" -gt 128 ] && [ "$e" -ge "$l" ]; }; then c=timeout; fi; '
                  'else c=timeout; e=0; fi',
                  f"echo {mark} end {number} $c $e",
                  *([f'w=; for f in {written}; do if [ -s "$f" ]; then w="$w GITHUB_${{f##*.}}"; fi; done; '
                     f'if [ -n "$w" ]; then echo {mark} wrote {number}$w; fi'] if github else [])]
    return "\n".join(lines) + f"\nrm -rf {files}\nexit 0\n"


def _ascii_digits(text: str) -> bool:
    return bool(text) and text.isascii() and text.isdigit()


def _bounded_step_marks(text: str, token: str) -> list[str]:
    """Extract only Daodan's bounded CI-step and APT status lines before log masking (zero user/project text)."""
    step_mark, apt_mark = f"@@daodan-step-{token} ", f"@@daodan-apt-{token} "
    found: list[str] = []
    for line in text.splitlines():
        if line.startswith(step_mark):
            words = line[len(step_mark):].split()
            if (words[:1] == ["begin"] and len(words) == 2 and _ascii_digits(words[1])) or (
                words[:1] == ["end"] and len(words) == 4 and _ascii_digits(words[1])
                and (words[2] == "timeout" or _ascii_digits(words[2])) and _ascii_digits(words[3])
            ):
                found.append(line)
            elif words[:1] == ["wrote"] and len(words) > 2 and _ascii_digits(words[1]):
                safe = [word for word in words[2:] if word.removeprefix("GITHUB_") in GITHUB_FILES]
                if safe:
                    found.append(f"{step_mark}wrote {words[1]} {' '.join(safe)}")
        elif line.startswith(apt_mark):
            words = line[len(apt_mark):].split()
            if (words[:1] == ["failed"] and len(words) == 3
                    and (words[1] == "update" or _ascii_digits(words[1])) and _ascii_digits(words[2])):
                found.append(line)
    return found


def stepped(text: str, steps: list[dict], token: str, limit: float, *,
            marks: Sequence[str] | None = None) -> list[dict]:
    """The record rows of `steps` from a preparation's output `text` (`steps_script`): each `{phase, declared_in,
    name, outcome, exit_code, duration_seconds}`, `outcome` `exited`, `timeout` (it did not end in the `limit`
    seconds the steps have, or found none left) or `not_run` (the preparation ended before it), with `cause`
    where it is not a code 0 (its output's last lines) and `wrote`, the GitHub command files it left written."""
    mark, ended, output, current, wrote = f"@@daodan-step-{token} ", {}, {}, None, {}
    for line in text.splitlines():
        if line.startswith(mark):
            words = line[len(mark):].split()
            if words[:1] == ["wrote"] and len(words) > 2 and _ascii_digits(words[1]):
                wrote[int(words[1])] = [word for word in words[2:] if word.removeprefix("GITHUB_") in GITHUB_FILES]
            elif words[:1] == ["begin"] and len(words) == 2 and _ascii_digits(words[1]):
                current = int(words[1])
                output[current] = []
            elif (words[:1] == ["end"] and len(words) == 4 and _ascii_digits(words[1])
                  and (words[2] == "timeout" or _ascii_digits(words[2])) and _ascii_digits(words[3])):
                ended[int(words[1])], current = (words[2], int(words[3])), None
        elif current is not None:
            output[current].append(line.strip())
    for line in marks or ():
        if not line.startswith(mark):
            continue
        words = line[len(mark):].split()
        if words[:1] == ["wrote"] and len(words) > 2 and _ascii_digits(words[1]):
            wrote.setdefault(int(words[1]), [word for word in words[2:] if word.removeprefix("GITHUB_") in GITHUB_FILES])
        elif words[:1] == ["begin"] and len(words) == 2 and _ascii_digits(words[1]):
            output.setdefault(int(words[1]), [])
        elif (words[:1] == ["end"] and len(words) == 4 and _ascii_digits(words[1])
              and (words[2] == "timeout" or _ascii_digits(words[2])) and _ascii_digits(words[3])):
            ended.setdefault(int(words[1]), (words[2], int(words[3])))
    rows = []
    for number, step in enumerate(steps):
        row = {"phase": "ci_step", "declared_in": step["declared_in"], **({"name": step["name"]} if step.get("name")
                                                                          else {})}
        tail = " | ".join(line for line in output.get(number, ()) if line)[-400:]
        code, seconds = ended.get(number, (None, 0))
        if code is None:
            row.update(outcome="not_run", exit_code=None, duration_seconds=0,
                       cause="the preparation ended " + ("while it ran" if number in output else "before it ran"))
        elif code == "timeout":
            row.update(outcome="timeout", exit_code=None, duration_seconds=seconds,
                       cause=f"it did not end in the {int(limit)} s the steps have before the tests"
                             + (f": {tail}" if tail else ""))
        else:
            row.update(outcome="exited", exit_code=int(code), duration_seconds=seconds)
            if row["exit_code"] != 0:
                row["cause"] = f"it exited with code {code}" + (f": {tail}" if tail else "")
        if wrote.get(number):
            row["wrote"] = wrote[number]
        rows.append(row)
    return rows


def qualified(image: str) -> str:
    """`image` with the registry Docker reads into a short name (Docker Hub, `library/` for an official image), so
    the name pulled never rests on how the engine resolves a short one, which is not yet measured on Kiri."""
    first, slash, _rest = image.partition("/")
    if slash and ("." in first or ":" in first or first.lower() == "localhost"):
        return image
    return f"docker.io/{image}" if slash else f"docker.io/library/{image}"


def pin(run: Callable, image: str, timeout: float) -> str:
    """`image` pulled by the engine, with the engine's own network, and named by the digest its registry gave;
    `run(*args, timeout=...)` is the engine's command line (`cli`). RuntimeError with the engine's message when
    it cannot be pulled."""
    reference = qualified(image)
    checked(run("pull", reference, timeout=timeout), f"pull of {reference}")
    answer = checked(run("image", "inspect", "--format", "{{json .RepoDigests}}", reference, timeout=120),
                     f"image inspect of {reference}")
    digests = json.loads(answer.stdout or "null") or []
    if not digests:
        raise RuntimeError(f"{reference} has no digest of its registry after the pull")
    return digests[0]


def exposed(run: Callable, image: str) -> list[str]:
    """The TCP ports `image` exposes (`EXPOSE`), which GitLab's runner waits for."""
    answer = run("image", "inspect", "--format", "{{json .Config.ExposedPorts}}", image, timeout=120)
    ports = json.loads(answer.stdout or "null") if answer.returncode == 0 else None
    return sorted((key.split("/")[0] for key in ports or {} if key.endswith("/tcp")), key=int)


def reached(run: Callable, network: str, ports: list[str]) -> bool:
    """Whether each of `ports` accepts a connection at the localhost of `network`, asked from a container of the
    pod's own image in it, as GitLab's runner asks from a container beside the service."""
    try:
        return run("run", "--rm", *UNPRIVILEGED, "--network", network, "--memory", str(64 * 2**20), "--pids-limit",
                   "16", PROXY_IMAGE, "python3", "-c", REACH, *ports,
                   timeout=60).returncode == 0
    except subprocess.TimeoutExpired:
        return False


def bound(copy: Path, files: list[list[str]], readable: bool = False, *, binary: Path | None = None,
          wheel: Path | None = None, selected: dict[str, str] | None = None):
    """A tar of the project's files a service's bind mounts name (`files`, each `[source in the project, target]`),
    from the copy's `work/` (`copy_perimeter`), each at its target: an empty folder for a source the copy does not
    hold, as the engine makes one for a bind mount's missing source. `readable`: each readable by any user, for a
    container of Daodan's (`NOBODY`), where the engine's `cp` makes them root's."""
    out = tempfile.TemporaryFile()
    with tarfile.open(copy) as source, tarfile.open(fileobj=out, mode="w") as target:
        for name, tool in (("docker-compose", binary), ("python-dotenv.whl", wheel)):
            if tool is None:
                continue
            entry = tarfile.TarInfo(name)
            entry.mode, entry.size = 0o555, tool.stat().st_size
            with tool.open("rb") as program:
                target.addfile(entry, program)
        members = source.getmembers()
        by_name = {member.name: member for member in members}  # a file at once, a folder by its members
        for origin, destination in files:
            prefix, root = posixpath.normpath(posixpath.join("work", origin)), destination.strip("/")
            one = by_name.get(prefix)
            # not `paths.inside`, which holds every member in `.`: a source above the project (`./..`) is `.` here
            held = [one] if one is not None and not one.isdir() else [
                member for member in members if member.name == prefix or member.name.startswith(prefix + "/")]
            for member in held:
                mode = member.mode | (0o555 if member.isdir() else 0o444) if readable else member.mode
                entry = member.replace(name=root + member.name[len(prefix):], mode=mode, deep=False)
                rel = member.name.removeprefix("work/")
                if selected and rel in selected and member.isfile():
                    data = selected[rel].encode()
                    entry.size = len(data)
                    target.addfile(entry, io.BytesIO(data))
                else:
                    target.addfile(entry, source.extractfile(member) if member.isfile() else None)
            if not held:
                folder = tarfile.TarInfo(root)
                folder.type, folder.mode = tarfile.DIRTYPE, 0o755
                target.addfile(folder)
    out.seek(0)
    return out


LOG_READ = 200  # the last lines of a container's log that are checked, whatever part is kept: a key spans many
# A log line has no grammar. The usual form of a variable's name in it: capitals, with a low line at least.
NAMED = re.compile(r"\b[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+\b")
NAMES = 50  # the most names kept of one output
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")  # a terminal's colours: pytest's with --color=yes or FORCE_COLOR, a log's
# What `masker` puts in place of a private value, `[user:NAME]` or `[.env:NAME,user:OTHER]`: its names are Daodan's, of
# variables that have a value, or the path of a file and its line. shortcut: a program's own `[word:NAME]` without a
# space is taken for one and its name is not asked, and a `.env` in a folder with a space in its name is not
# recognised; give the placeholder a form no program prints if either is ever seen.
PLACED = re.compile(r"\[[^\s\[\],:]+:[^\s\[\],]+(?:,[^\s\[\],:]+:[^\s\[\],]+)*\]")


def clipped(text: str, last: int, first: int = 0) -> str:
    """The `first` and `last` characters of a longer `text`, cut at a white space where there is one: half a name, or
    half of what stands in place of a private value (`PLACED`), would be asked as a variable."""
    if len(text) <= first + last:
        return text
    end = re.sub(r"^\S*\s", "", text[-last:])
    return f"{re.sub(r'\s\S*$', '', text[:first])} | {end}" if first else end


def names_in(lines: list[str]) -> list[str]:
    """The words of `lines` with the form of a variable's name, once each, the last `NAMES`. A program that stops can
    name what it lacks above the lines kept of it (a stack trace): the chat asks by these (`start_dialogue.named`).
    The lines are read after the host's mask, never before: a part of a private value can have the form of a name.
    A colour code ends in a letter, which would join the name after it."""
    return list(dict.fromkeys(NAMED.findall(PLACED.sub(" ", ANSI.sub(" ", "\n".join(lines))))))[-NAMES:]


def log_end(run: Callable, box: str, lines: int) -> tuple[str, list[str]]:
    """The last `lines` lines `box` printed, on one line, checked as every output is (`_checked_output`), and the names
    all the lines read have (`names_in`), after the same check. Both streams come as one, in the order printed: one
    after the other, the end of the first would be lost and a key that began before the lines read would stand among
    the last. Nothing when the engine does not give them: they explain an outcome that stands without them."""
    try:
        logs = run("logs", "--tail", str(LOG_READ), box, timeout=60, stderr=subprocess.STDOUT)
    except (OSError, RuntimeError, subprocess.TimeoutExpired):
        return "", []
    if logs.returncode:  # the engine's own answer, not the program's
        return "", []
    text = logs.stdout.decode("utf-8", "replace")
    if active := RUN_OUTPUT.get():
        text, = _checked_output([text], active.hide, active.gaps) or [""]
    printed = [line.strip() for line in text.splitlines() if line.strip()]
    return " | ".join(printed[-lines:]), names_in(printed)


def _settle(run: Callable, item: dict, network: str) -> None:
    """`item`'s service awaited until its row has an outcome (`start_services`)."""
    row, box = item["row"], item["box"]

    def failed(cause: str) -> None:
        oom = False
        try:
            state = run("inspect", "--format", "{{.State.OOMKilled}}", box, timeout=15)
            oom = state.returncode == 0 and state.stdout.strip() == b"true"
        except (OSError, RuntimeError, subprocess.TimeoutExpired):
            oom = False
        active = RUN_OUTPUT.get()
        tail, names = log_end(run, box, 5)
        if oom:
            limit_gb = item.get("memory", 0) / 2**30
            oom_cause = (f"service {row['name']}: the kernel killed a process at the container's memory limit"
                         + (f" ({limit_gb:g} GiB)" if limit_gb else ""))
            cause = f"{oom_cause} ({cause})"
            if active:
                active.gaps.append({"kind": "memory_limit_reached", "path": row["name"], "detail": oom_cause,
                                    "remedy": "raise the project's container memory limit or reduce the tool's workers"})
        row.update(outcome="failed", cause=f"{cause}: {clipped(tail, 400)}" if tail else cause, **({"names": names} if names else {}))

    while "outcome" not in row:
        said = run("inspect", "--format", SERVICE_STATE, box, timeout=60).stdout.decode("utf-8", "replace")
        status, _, health = said.strip().partition(" ")
        limit = item.get("limit", SERVICE_WAIT)
        late = time.monotonic() - item["clock"] > limit
        if item["once"] and status == "exited":  # one another service waits for to complete
            code = run("inspect", "--format", "{{.State.ExitCode}}", box, timeout=60).stdout.decode().strip()
            if code == "0":
                row["outcome"] = "ready"
            else:
                failed(f"it exited with code {code}")
        elif item["once"] and status == "running":
            if late:
                failed(f"still running after {limit} s: it never completed")
            else:
                time.sleep(1)
        elif status == "running" and health in ("", "healthy"):
            if item["wait"] == "ports" and item["ports"] is None:
                item["ports"] = exposed(run, row["pinned"])
            if not item["ports"] or reached(run, network, item["ports"]):
                row["outcome"] = "ready"
                if item["ports"]:  # what Kiri checked, and the passive route admits (`passive_route.admitted`)
                    row["ports"] = item["ports"]
            elif late:
                failed(f"its ports {' '.join(item['ports'])} accepted no connection in {limit} s")
            else:
                time.sleep(1)
        elif status != "running" or health == "unhealthy":
            failed("its health check failed" if status == "running" else f"it {status or 'is gone'}")
        elif late:
            failed(f"still {health} after {limit} s: its health check never passed")
        else:
            time.sleep(1)
    row.setdefault("duration_seconds", round(time.monotonic() - item["clock"], 3))


def start_services(run: Callable, services: list[dict], network: str, limits: dict, token: str,
                   copy: Path | None = None, created: bool = False, *,
                   service_files: dict[str, dict[str, str]] | None = None) -> list[dict]:
    """The pinned `services` (`beside`'s, each with `pinned`) created in `network` and started, then
    awaited as GitHub's runner awaits a service container: ready once running, or once healthy where it has a
    health check, and with `wait` `ports` once the ports its image exposes accept a connection (GitLab's runner,
    `exposed`, `reached`); failed, with the cause, when it stops, turns unhealthy or is still waited for after
    `SERVICE_WAIT` seconds. As Compose's `up` starts them, each starts after those its `after` names have met the
    condition it gives (`CONDITIONS`): started, ready, or, for one another waits for to complete, exited with code
    0. A failed required dependency blocks startup. A service's `files` are put in it from the project's `copy`
    (`bound`) before it starts. The containers are `daodan-svc-<token>-<n>`, `n` the service's place in `services`;
    a record row each, in that order. `run(*args, timeout=..., stdin=...)` is the engine's command line. `created`:
    the containers are there from an earlier start (the benchmark driver's, beside the CI's steps), and start
    again as they were, a service another waited for to complete counted ready without running again."""
    index = {service["name"]: number for number, service in enumerate(services)}
    for number, service in enumerate(services):
        if service.get("local_image"):  # an explored app runs as daodan-app-<n> under its Compose name
            for alias in service.get("aliases") or ():
                index.setdefault(alias, number)
    once = {index[name] for service in services for name, condition in (service.get("after") or {}).items()
            if name in index and condition == "service_completed_successfully"}
    sorter = graphlib.TopologicalSorter({
        number: [index[name] for name in service.get("after") or () if name in index]
        for number, service in enumerate(services)})
    with contextlib.suppress(graphlib.CycleError):
        sorter.prepare()  # independent services can still run
    order = []
    while sorter.is_active():
        ready = sorter.get_ready()
        order.extend(ready)
        sorter.done(*ready)
    blocked = set(range(len(services))) - set(order)
    order.extend(sorted(blocked))
    items: dict[int, dict] = {}
    for number in order:
        service, box = services[number], f"daodan-svc-{token}-{number}"
        row = {"phase": "service", "name": service["name"], "image": service["image"], "network": network,
               # an image a tracked .env names: its digest alone on record (`filled`)
               "pinned": service["pinned"].rpartition("@")[2] if service.get("pull") else service["pinned"]}
        items[number] = item = {"row": row, "box": box, "wait": service.get("wait"),
                                "once": number in once, "memory": limits.get("memory", 0),
                                "ports": [str(p) for p in service["ports"]] if service.get("ports") else None,
                                "limit": service.get("wait_seconds", SERVICE_WAIT), "clock": time.monotonic()}
        if number in blocked:
            row.update(outcome="failed", cause="blocked by a Compose dependency cycle", duration_seconds=0)
            continue
        for name, condition in (service.get("after") or {}).items():
            other = items.get(index.get(name, -1))
            optional = name in service.get("optional_after", ())
            if other is None:
                if optional:
                    continue
                row.update(outcome="failed", cause=f"dependency {name} is unavailable", duration_seconds=0)
                break
            if condition != "service_started":
                _settle(run, other, network)
            if not optional and other["row"].get("outcome") == "failed":
                row.update(outcome="failed", cause=f"it waits for {name} {CONDITIONS.get(condition, 'to start')}, "
                                                   "which failed", duration_seconds=0)
                break
        row["started_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        if created and item["once"] and "outcome" not in row:
            row.update(outcome="ready", duration_seconds=0)  # it completed in the earlier start
        if "outcome" in row:
            continue
        item["clock"] = time.monotonic()
        env, private_input = environment_args(service.get("env") or {})
        args = list(service.get("args", ()))
        try:
            if not created:
                hold("containers", box)
                checked(run("create", "--name", box, *SERVICE, "--network", network,
                            # only the app Daodan starts as a service asks the outside: a project's service none
                            *(resolver(network) if service.get("proxied") else ()), "--memory",
                            str(limits["memory"]), "--memory-swap", str(limits["memory"]),
                            *(("--cpus", str(limits["cpus"])) if limits.get("cpus") else ()),
                            "--pids-limit", str(limits["pids"]), "--security-opt", "no-new-privileges",
                            *env, *args, service["pinned"], *service.get("command", ()), **private_input), "create")
            if service.get("files") and not created:
                if copy is None:
                    raise RuntimeError("its bind mounts name files of the project, and the run has no copy of it")
                with bound(copy, service["files"], selected=(service_files or {}).get(service["name"])) as files:
                    checked(run("cp", "-", f"{box}:/", stdin=files), "cp of its files")
            if service.get("supplied") and not created:
                with supplied_tar(service["supplied"]) as files:
                    checked(run("cp", "-", f"{box}:/", stdin=files), "cp of the supplied files")
            checked(run("start", box), "start")
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
            row.update(outcome="failed", cause=str(error))
    for number in order:
        _settle(run, items[number], network)
    return [items[number]["row"] for number in range(len(services))]


def start_pod(engine: Engine, services: list[dict], network: str, token: str, seconds: float
              ) -> tuple[str | None, str | None]:
    """The pod of `services`: a container that holds their network namespace on `network` (the run's internal one,
    whose way out is its proxy), with a host per name they are reached by, started and held on the run registry. The
    names of the services are in its hosts file, which every joiner reads before it asks the resolver.
    `(pod, None)`, or `(None, cause)`."""
    pod = f"daodan-pod-{token}"
    hosts = sorted({f"--add-host={name}:127.0.0.1" for s in services
                    for name in (s.get("host"), *s.get("aliases", ())) if name not in (None, "localhost")})
    try:
        hold("containers", pod)
        checked(cli(engine, "create", "--name", pod, *UNPRIVILEGED, "--network", network, *hosts, "--memory",
                    str(64 * 2**20), "--pids-limit", "16", PROXY_IMAGE,
                    "python3", "-I", "-c", "import signal; signal.pause()"),
                "create of the pod")
        checked(cli(engine, "start", pod), "start of the pod")
        with _RESOLVERS_LOCK:
            if network in RESOLVERS:  # a container that joins the pod mounts the resolver itself: its files are its own
                RESOLVERS[f"container:{pod}"] = RESOLVERS[network]
        return pod, None
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        return None, str(error)


def own(engine: Engine, image: str, copy: Path | None, mounts: list[str], limits: dict, timeout: float,
        out_dir: Path, state: bool = True) -> dict:
    """The phase that puts the `copy` in the volumes of `mounts` and gives /work to `NOBODY`, and the state volume
    with `state`: Daodan's `chown` alone, as root with no capability but `CHOWN`, with no network. Without `state`
    the tools write it next (`tool_phase`), as root without DAC_OVERRIDE, which writes no folder of another user;
    they give it to `NOBODY` themselves. Its record row."""
    return phase(engine, "own", image=image, command=["chown", "-R", NOBODY, WORKDIR, *([STATE] if state else [])],
                 network="none",
                 env={}, limits=limits, timeout=timeout, copy=copy, outputs=[], out_dir=out_dir, volumes=mounts,
                 flags=OWN)


def tool_script(tools: dict) -> str:
    """The script of `tool_phase`: the recipes (`tools`' `lines`) into the state volume, then the volume given to
    `NOBODY`. Another engine runs it as the first part of its preparation (`tests/fixtures/benchmarks/project-model/modal_pipeline.py`)."""
    return "\n".join(["set -u", f'mkdir -p "$HOME" {STATE}/tools/bin', *tools["lines"], f"chown -R {NOBODY} {STATE}"])


def tool_phase(engine: Engine, image: str, tools: dict, network: str, env: dict[str, str], state: str,
               limits: dict, timeout: float, out_dir: Path, log: str = "prepare",
               paused: Callable[[], bool] | None = None) -> dict:
    """The recipes of `preparation.NEEDS` (`tools`' `lines`) as root, with the state volume (`state`, `name:path`)
    and without /work, with no capability but those their recipes need (`tools`' `caps`) and `CHOWN`, which then
    gives the state volume back to `NOBODY`; on `network`, the proxy's (`paused`: `phase`'s). Its log begins
    `<log>.log`; its row."""
    caps = sorted({"CHOWN", *tools.get("caps", ())})
    return phase(engine, "tools", image=image, command=["sh", "-c", tool_script(tools)], network=network, env=env,
                 limits=limits, timeout=timeout, copy=None, outputs=[], out_dir=out_dir, volumes=[state],
                 flags=("--cap-drop", "ALL", *(word for cap in caps for word in ("--cap-add", cap))), log=log,
                 paused=paused)


# No container has a fixed memory: each takes what the host gives as it starts. A project's commands are written for the
# runner GitHub hosts for a CI (ubuntu-latest, public repositories: 4 CPUs, 16 GB), and a tool starts its workers by the
# CPUs it sees (Jest: all but one): a host with less memory free gets as many CPUs as it carries at WORKER each, what
# one process took under the JavaScript recorder (tududi's Jest: 4 processes, 9.9 GB).
CPUS, MEMORY, WORKER = 4, 16 * 2**30, 5 * 2**29
LEAST, BUILD_LEAST = 2 * 2**30, 4 * 2**30  # what a run and an image's build start with, where their tool says no more


def shape(free: int | None) -> tuple[int, int] | None:
    """`(cpus, memory)` of a container on a host with `free` bytes of memory free (None: it does not say), None when
    not even one process fits."""
    if free is None or free >= MEMORY:
        return CPUS, MEMORY
    cpus = min(CPUS, free // WORKER)
    return (cpus, cpus * WORKER) if cpus else None


def configured(project: Path | None) -> tuple[int, int] | None:
    """The machine-local setting takes precedence over automatic sizing for every project launcher."""
    if project is None:
        return None
    from daodan.core import commands
    kept = commands.memory_gb(str(project))
    return (CPUS, kept * 2**30) if kept else None


def granted(least: int, project: Path | None = None) -> tuple[int, int]:
    """The CPUs and memory of a container that starts now: what the host gives (`shape` of its free memory), and never
    under `least`, what its tool starts with. Where the host has not `least` free, the run is the gap that says the
    memory that is free (`run_once`)."""
    return allocation(project, free_memory(), least)


def allocation(project: Path | None, free: int | None, least: int) -> tuple[int, int]:
    """Use one free-memory reading for the worker budget and for the caller's low-memory diagnostic. On Windows a
    container gets no more than its engine's machine has (`engine_room`): over it WSL ends the process before the
    container's limit, and the cause would name a limit that was never reached."""
    if kept := configured(project):
        return kept
    fits, room = shape(free), engine_room()
    if fits and room is not None and room < fits[1]:
        room -= room % 2**29  # whole half GB: the rest stays to the machine
        fits = max(1, min(fits[0], room // WORKER)), room
    return (fits[0], max(int(least), fits[1])) if fits else (1, int(least))


def _sized(project: Path, options: dict, least: int) -> dict:
    """`options` with the memory and CPU grant (`granted`, over the tool's own least): `memory_exact` keeps the
    memory as passed, where the caller sized the run itself (the person's setting, a shape with its CPUs)."""
    options = dict(options)
    memory = options.get("memory", least)
    if options.pop("memory_exact", False):
        options["memory"] = int(memory)
    else:
        cpus, granted_memory = granted(memory, project)
        options["memory"] = granted_memory
        if options.get("cpus") is None:
            options["cpus"] = cpus
    return options


def enough_memory(memory: int) -> None:
    """Raises the gap that says the memory that is free, where the host has not `memory` for a container."""
    free = free_memory()
    if free is not None and free < memory:
        raise Gap(f"{free / 2**30:.1f} GB of memory free; the container's limit is {memory / 2**30:.1f} GB",
                  "close programs or lower the memory limit")


def goes_again(result: dict, memory: int, took: float = 0.0) -> bool:
    """Whether the run of `result` goes once more (`again`). A host without `memory` for the second run, or an analyzer
    with less time left than the first one `took` (`StageTime`), keeps the result of the first, with a gap that says so.

    **Example.** The till showed its window while a request for the shop's prices waited, and you allowed the host. By then
    another program has the PC's memory: Daodan keeps the window it saw."""
    if not result.pop("again", False):
        return False
    try:
        # shortcut: a second run that needs more time than the first is cut and its result is the one, keep the first
        # run's outputs and logs beside it when that is seen
        if (clock := STAGE_TIME.get()) and clock.rest() < took:
            raise Gap(f"{max(clock.rest(), 0):.0f} s of the analyzer's time left, and the first run took {took:.0f} s",
                      "analyze again")
        enough_memory(memory)
    except Gap as gap:
        result.setdefault("gaps", []).append({
            "kind": "execution_not_repeated",
            "detail": "Network access was approved after a request stopped waiting. "
                      f"There was no room for a second run ({gap.cause}), so the first result was kept.",
        })
        return False
    return True


def declared(record: Path, image: str, command: list[str], gap: Gap,
             hide: Callable[[str], str] | None = None) -> dict:
    """The result of a run that cannot happen, recorded."""
    gaps = []
    row = mask_row({"phase": "execute", "image": image, "command": list(command), "outcome": "gap",
                    "cause": gap.cause, "remedy": gap.remedy, "duration_seconds": 0,
                    "started_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}, hide, gaps)
    append_record(record, row)
    return {"state": "gap", "cause": row["cause"], "remedy": row["remedy"], "exit_code": None, "outputs": [],
            "record": str(record), **({"gaps": gaps} if gaps else {})}


def run_in_container(project: Path, command: list[str], **options) -> dict:
    """`run_once` (its arguments and its result), and once more when its tool gave up waiting for a host that the user
    then allowed (`Asked.settle`, the owner's decision of 28 November 2026): the second run opens it from the start,
    and its result is the one; the outputs of the first are removed first, as `fetch` never writes over a file.
    Within `beside`, the hosts the one result asked go to its `Said` (`asked`). `memory` is the least the tool starts
    with: the container gets what the host gives now over it (`granted`; `memory_exact` keeps it as passed), and the
    result's `memory` is the limit it ran with."""
    options = _sized(project, options, LEAST)
    caller_engine = options.get("engine")
    owns_passed = isinstance(caller_engine, Engine) and not options.get("keep_engine")
    first_options = {**options, "keep_engine": True} if owns_passed else options
    stopped = False
    clock = STAGE_TIME.get()
    before = clock.left if clock else 0.0
    try:
        result = run_once(project, command, **first_options)
        if goes_again(result, options["memory"], before - clock.left if clock else 0.0):
            out_dir = Path(options["out_dir"]).resolve()
            for folder in ([out_dir, out_dir / "checks"] if options.get("before_start") else [out_dir]):
                for path in options.get("outputs") or ():
                    target = folder / posixpath.basename(path.rstrip("/"))
                    if target.name in RUN_FILES or target == folder:  # never an output (`fetch`): the run's own
                        continue
                    if target.is_dir() and not target.is_symlink():
                        shutil.rmtree(target)
                    else:
                        target.unlink(missing_ok=True)
            stopped = True
            result = run_once(project, command, **options)
            result.pop("again", None)
    finally:
        if owns_passed and not stopped:
            caller_engine.stop()
    if (beside := BESIDE.get()) and result.get("asked"):
        beside[3].asked.extend(result["asked"])
    result["memory"] = options["memory"]  # the limit it ran with: what a gap of a killed process says
    return result


@contextlib.contextmanager
def lease(engine: Engine | str | None = None):
    """RAII lease over a container engine: acquires when not supplied, and always stops owned engines on exit."""
    owned = not isinstance(engine, Engine)
    found = engine if isinstance(engine, Engine) else find_engine()  # "daodan": the default, Daodan's Kiri
    try:
        yield found
    finally:
        if owned and hasattr(found, "stop"):
            found.stop()


def _check_out_dir(project: Path, out_dir: Path) -> None:
    if out_dir == project or (project in out_dir.parents and not run_store.within_own_store(project, out_dir)):
        raise ValueError("the output folder must be outside the project")


def staged(argv: list[str] | None, folder: Path, inputs: dict[str, Path]) -> list[str] | None:
    """`argv`, or, where its script is longer than a command line takes (`SCRIPT_ARG_CAP`), the same shell on that
    script as a file of the run's `inputs`, written in `folder`: it runs the file only with the hash in the command."""
    if not argv or len(argv) != 3 or argv[0] not in ("sh", "bash") or argv[1] != "-c":
        return argv
    script = argv[2].encode("utf-8")
    if len(script) <= SCRIPT_ARG_CAP:
        return argv
    digest = hashlib.sha256(script).hexdigest()
    file, path = folder / f"{digest}.sh", f"{STATE}/commands/{digest}.sh"
    file.write_bytes(script)
    file.chmod(0o644)
    inputs[path] = file
    return [argv[0], "-c", SCRIPT_VERIFY, argv[0], path, digest]


def run_once(project: Path, command: list[str], *, image: str, out_dir: Path, prepare: list[str] | None = None,
             scip_output: bool = False,
             outputs: Outputs = (), env: dict[str, str] | None = None, timeout: float = 600,
             prepare_timeout: float = 1800, memory: int = LEAST, pids: int = 1024,
             cpus: float | None = None, workers: dict | None = None, registries: tuple[str, ...] = REGISTRIES,
             engine: Engine | str | None = None,
             inputs: dict[str, Path] | Callable[[], dict[str, Path]] | None = None,
             keep_root: bool = False, dotenv_env: list[tuple[str, str]] = (), blind: bool = False,
             file_env: dict[str, list[str]] | None = None, prepare_dotenv: list[tuple[str, str]] = (),
             before_start: list[str] | None = None, app_service: str | None = None, contact_phases: bool = False,
             real_env: bool = False, helper_values: bool = False, node_restore: dict | None = None, tools: dict | None = None,
             generate: str | None = None, entrypoint: str | None = None,
             keep_engine: bool = False, secret_env: dict[str, str] | None = None,
             secret_files: dict[str, bytes] | None = None, config_files: Collection[str] = (),
             prepare_steps: Callable[[list[dict]], list[dict]] | None = None,
             replay_execution: bool = True, after_execute: Callable[[dict], dict] | None = None,
             in_pod: bool = False, exchange: Interaction | None = None, shown_ports: Collection[int] = (),
             unanswered: Callable[[], Collection[str]] | None = None, despite_cut: bool = False) -> dict:
    """Run `command` in a container over a copy of `project`; `prepare` first. Both, and every phase between them that
    runs the project's code, reach out only through the run's proxy, which opens the hosts `egress` allows. Where a
    person answers (`egress.answerable`), a connection to a host that asks waits for the answer (`Asked`), and that
    time does not count against `timeout` or `prepare_timeout`; elsewhere the proxy refuses it at once.

    With `exchange`, the host coroutine handles the execution's stdin/stdout within its wall-clock timeout.
    No frame is logged. The caller validates every reply. Checks and preparation never open this channel.
    Once execution starts it cannot be replayed, even if a network approval arrives late.

    `inputs` maps a container path to a host file the copy carries there, or is a function returning that map,
    called once an engine answers, which may raise Gap. With `prepare`, inputs lie under /work or /daodan/state
    and outputs outside them (the engine copies no file out of a volume): ValueError otherwise. A long script of
    `command`, `prepare` or `before_start` travels as one of them (`staged`). `engine` is an
    Engine, or None (or "daodan", the same) for Daodan's own (`find_engine`). Within `beside`, its services start
    in the pod the execution joins and its variables reach both phases under `env`. The result's `state` is
    `done` (the command exited, `exit_code` says how), `timeout`, `failed` (with `cause`) or `gap`
    (with `cause` and `remedy`); `refused`, when the run's proxy refused a host, lists each `{host, port}`
    asked of it, and `asked` those the user has yet to answer (`egress.collect`), with their `gaps`
    (`proxy_connections_full` too, where the proxy had no thread for a connection, `egress.full`):
    `host_denied`, and `approval_required` when the run failed (for `run_commands`, a command did); `outputs` lists the files brought back into `out_dir`; `services`, with
    services, each `{name, image, pinned, outcome}`, `outcome` `ready` or `failed` with `cause`: the execution
    runs without a service that failed. Within `beside` with steps, they run at the end of the preparation
    (`steps_script`), with the services beside them; `ci_steps` gives each one's `{declared_in, name, outcome, exit_code,
    duration_seconds, cause}` (`stepped`). `dotenv_env` and `secret_env` are process inputs, `file_env` names
    the assignments to preserve in their files, `secret_files` holds the files the person supplied, by their path in the
    container (with a preparation or an `app_service`), and `config_files` the paths of those that take a ConfigMap's
    place (`file_pieces`). They reach only execution (or the selected `app_service`),
    after the build and verification in `before_start`. A Dockerfile stage grants its ARG separately to the
    preparation with `prepare_dotenv`. With `keep_root`, execution starts from
    everything the preparation wrote
    (a Dockerfile's build stage installs into the image's own folders: `docker_build.py`): its container committed
    as `daodan-prepared-<token>`, on record before it exists and removed by name as the volumes are; an engine that
    does not commit it is a gap with its answer. Tracked non-example `.env` files carry `./daodan-dotenv-<file>-<name>`
    placeholders in the container's `/work` copy by default (`_named_copy`). Masking tests use `real_env=True`.
    `blind` replaces even examples before the first command. Without services or `dotenv_env`, the isolated
    reader sends back only placeholders. `helper_values` gives Daodan's Dockerfile helper a private copy
    of the resolved values outside the checkout.
    With `node_restore`, the analysis prepares the checkout in separate volumes and clones them read-only into
    this run's private work and state volumes before its own preparation. Each run still installs its adapter.
    With `tools` (`preparation.setup`'s `{lines, caps}`: the recipes of `preparation.NEEDS`) the preparation is a
    restore (`T3.A.6b`): the copy goes into the volumes, given to `NOBODY` (`own`); `tools` install as root into the
    state volume alone (`tool_phase`); the preparation runs as `NOBODY` with no capability (`RESTORE`), unless the
    CI's steps run in it. Without, one preparation as root, as a CI's job runs.
    With `generate` (`preparation.rebuild`'s lines: the lifecycle scripts of the packages the preparation restored
    without them), a phase behind the proxy runs it after the preparation, as its user, its output in `prepare.log`;
    the CI's steps then run in a phase of their own after it (`T3.A.6d`).
    With `after_execute`, once the execution exited and while the pod and its services still run, it is called with
    the run's `{engine, network, services, rows, boxes, egress, limits, out_dir, project, paused}` (the pod's
    services as started, Kiri's rows for them and their containers, the pod's own proxy), and what it returns joins
    the result: the passive visit behind ZAP (`dynamic.passive_run`). `project(name, env, out_dir, outputs, timeout,
    box)` is the one way it runs the project's code: a phase exactly like the execution (its image, copy, volumes,
    user, network, environment and CPU pin) with `env` added, in the container `box`, on the run's record, as the
    visit of a process app needs its app served once more (`DAODAN_SERVE`); `paused` says while a person's answer
    holds the run. `in_pod`: the execution runs in a pod even with no service, so that hook has one to join. When
    the pod did not start, the hook gets only `{out_dir, cause}`.
    `despite_cut`, for an indexer that reads the sources whatever was installed: a preparation cut at its time limit
    within an analyzer's `StageTime` does not stop the run, `command` works over what the volumes hold and the result
    keeps the gap of the phase (`time_limit_reached`). A preparation that fails stops it as ever.
    `shown_ports` are the ports of the plan the person approved (`masker`). `unanswered`, called once the execution
    and `after_execute` ended, names the services that started and did not answer: the result's `service_logs` holds the end of what each
    printed and `service_names` the names in it (`log_end`). What the others printed is not read, as it can hold what their visitors sent.
    """
    project, out_dir = Path(project).resolve(), Path(out_dir).resolve()
    # A reply can be lost after the driver has acted. No retry may repeat the interaction.
    if exchange is not None:
        replay_execution = False
    _check_out_dir(project, out_dir)
    if prepare and any(kept(path) for path in outputs):
        raise ValueError(f"with a preparation, outputs lie outside {WORKDIR} and {STATE}: the engine copies no "
                         "file out of a volume")
    if secret_files and not (prepare or app_service):
        raise ValueError("the supplied files need a preparation: the execution then receives them apart from the project")
    out_dir.mkdir(parents=True, exist_ok=True)
    record = out_dir / RECORD_NAME
    limits = {"memory": int(memory), "pids": int(pids), "cpus": cpus}
    if workers is not None:
        limits["workers"] = workers
    services, variables, steps, said = BESIDE.get() or ((), {}, (), Said([], [], []))
    if steps and prepare_steps:
        steps = prepare_steps(steps)
    beside_dotenv, beside_secret, beside_files = BESIDE_ENV.get()
    dotenv_env = [*beside_dotenv, *dotenv_env]
    file_env = {**beside_files, **(file_env or {})}
    merged_secrets = {**beside_secret, **(secret_env or {})}
    login = {key: merged_secrets[key] for key in (LOGIN_USER, LOGIN_PASSWORD) if key in merged_secrets}
    given_values = {"user": merged_secrets, "file": file_pieces(secret_files or {}, config_files)}
    hide = masker(given_values, shown_ports)
    env = {**variables, **(env or {})}
    try:
        for key, value in merged_secrets.items():
            if value is None:
                raise Gap(f"missing selected value for {key}", "supply the value or change the selection")
        enough_memory(memory)
        found = engine if isinstance(engine, Engine) else find_engine()
    except Gap as gap:
        return declared(record, image, command, gap, hide)
    token = uuid.uuid4().hex[:12]
    walled: list[str] = []  # the run's network, once `firewall` made it with its proxy
    asking: list[Asked] = []  # where a person answers, what answers its proxy's held connections
    interrupted = False  # an interruption does not wait for the person (`Asked.settle`)
    execution_started = False
    started: list[dict] = []  # the pod's services as Kiri started them, in their order (`start_services`)
    run = running(found, token)  # what the engine keeps for this run, on record before it exists (`hold`)
    mark = HELD.set(run)
    service_images = []
    kept_image: str | None = None  # `keep_root`'s image, on record with the volumes
    output_mark = None
    withheld = []
    result = {"state": "failed", "exit_code": None, "outputs": [], "record": str(record), "engine": found.name}
    logged: list[str] = []  # the proxy whose refusals are still to read, in `finally`

    windows = ContactPhases(token) if contact_phases else None
    if windows:
        # Scope the driver's log protocol to this run, like the CI step marks. Keep the tag out of child env.
        prefix = f"unset daodan_contact; daodan_contact={token}\n"
        command, prepare, before_start = (
            [*argv[:2], prefix + argv[2], *argv[3:]]
            if argv and len(argv) >= 3 and argv[:2] == ["sh", "-c"] else argv
            for argv in (command, prepare, before_start))

    def read_refusals() -> None:
        while logged:
            log = cli(found, "logs", logged.pop()).stdout.decode("utf-8", "replace")
            _record_contacts(result, log, windows)
            if turned := public_requests(egress.refused(log)):
                result["refused"] = turned
            if closed := egress.full(log, PROXY_PIDS):
                result["gaps"] = [*(result.get("gaps") or ()), *closed]

    try:
        sweep(found)

        def engine_cli(*args: str, timeout: float = 300, stdin=None, **streams) -> subprocess.CompletedProcess:
            return cli(found, *args, timeout=timeout, stdin=stdin, **streams)

        pinned, served = [], []
        with run_scratch() as scratch:
            copy = Path(scratch) / "copy.tar"
            given = dict((inputs() if callable(inputs) else inputs) or {})
            command, prepare, before_start = (
                staged(argv, Path(scratch), given) for argv in (command, prepare, before_start))
            if prepare and not all(kept(path) for path in given):
                raise ValueError(f"with a preparation, inputs lie under {WORKDIR} or {STATE}, which execution sees")
            digest = copy_perimeter(project, copy, given)
            if digest["gaps"] or digest.get("dotenv"):  # the reader can add gaps to the copy
                result["gaps"] = digest["gaps"]
            named_texts: dict[str, str | None] = {}
            selected: dict[str, str] = {}
            files = digest.get("dotenv") or []
            if file_env and (blind or real_env or helper_values):
                raise Gap("incompatible .env copy modes", "use only the selected .env assignments for this run")
            for path, keys in file_env.items():
                if path not in files or secrets.is_env_example(path) or not keys or "*" in keys:
                    raise Gap(no_selection(path), "select named keys of a private .env file")
            private = bool(file_env or merged_secrets or secret_files or prepare_dotenv or any(s.get("dotenv") for s in services)
                           or any(not secrets.is_env_example(p) for _, p in dotenv_env))
            values, public = dotenv_values(engine_cli, copy, files, token, digest["published"], placeholders=named_texts,
                                           blind=blind and not services and not dotenv_env and not prepare_dotenv,
                                           file_env=file_env,
                                           selected=selected, scoped=not (blind or helper_values)) if files else ({}, set())
            copy = dotenv_copy(copy, files, named_texts, gaps=digest["gaps"], blind=blind, real_env=real_env,
                               helper_values=values if helper_values else None)
            hidden_values = secret(values, () if private else public, digest.get("protected", ()))
            # what the person wrote or supplied may be a secret: masked in logs/outputs, never recorded
            hidden_values = {**hidden_values, **{kind: dict(found) for kind, found in given_values.items() if found}}
            hide = masker(hidden_values, shown_ports)
            if (user := login.get(LOGIN_USER, "").strip()) and in_project(copy, user):  # as masked: `_labels`
                # `admin` is a word of many projects: masked, it takes away the pages and the files the login is given for
                hide = masker({**hidden_values, "user": {**hidden_values["user"], LOGIN_USER: ""}}, shown_ports)
            output_mark = RUN_OUTPUT.set(RunOutput(Path(scratch), hidden_values, hide, withheld, bool(private or hide),
                                                   scip_output=scip_output, contact_phases=windows))
            exported_values = exported(dotenv_env, values)
            prepare_values = exported(prepare_dotenv, values)
            if app_service and (steps or sum(s["name"] == app_service for s in services) != 1):
                raise Gap(not_isolated(app_service),
                          "use a process start or a unique app service without earlier service steps")
            service_files = {}
            for number, item in enumerate(services):
                service = item
                try:
                    service = filled(item, values)  # the values only here, never on record
                    if app_service and service["name"] == app_service:
                        for path in selected:
                            if not any(inside(path, src) for src, _ in service.get("files", ())):
                                raise Gap(no_mount(app_service, path), "select a mounted .env file")
                        service_files[app_service] = selected
                        service = {**service, "env": {**exported_values, **service.get("env", {}),
                                               **{key: value for key, value in merged_secrets.items() if key not in login}},
                                   **({"supplied": secret_files} if secret_files else {})}
                    if service.get("local_image"):
                        tag = service["image"]
                    elif build := service.get("build"):
                        built = build_image(project, build, engine=found, keep_engine=True, memory=memory,
                                            memory_exact=True, out_dir=out_dir, log_name=f"service-build-{number}.log")
                        result["gaps"] = [*(result.get("gaps") or ()), *(built.get("gaps") or ())]
                        said.asked.extend(built.get("asked") or ())
                        if built["state"] != "built":
                            cause = built.get("cause") or "image build failed"
                            raise RuntimeError(f"{build['dockerfile']}: {cause}")
                        tag = built["image"]
                        service_images.append((tag, built.get("registry_entry")))
                    else:
                        tag = pin(engine_cli, service.get("pull") or service["image"], prepare_timeout)
                    pinned.append({**service, "pinned": tag})
                except (Gap, OSError, RuntimeError, subprocess.TimeoutExpired) as error:
                    served.append({"phase": "service", "name": service["name"], "image": service["image"],
                                   "outcome": "failed", "cause": str(error)})
            run_copy, mounts, env = copy, [], {"HOME": HOME, **(env or {})} if prepare else dict(env or {})
            joined, said_steps, steps = None, [], list(steps)
            network, proxy = f"daodan-net-{token}", f"daodan-proxy-{token}"
            prepare_env = {**prepare_values, **env}
            execution_env = {**env, **login} if app_service else {**exported_values, **env, **merged_secrets}

            def firewall() -> None:
                """The run's internal network and its proxy, its only way out and the resolver of every name, made
                once: every phase that runs the project's code is on it, and the proxy stays until the run ends."""
                if walled:
                    return
                walled.append(network)
                internal_network(found, network)
                start_proxy(found, proxy, network, tuple(registries), egress.name(project), egress.answerable())
                logged.append(proxy)
                if egress.answerable():  # a person answers: each connection waits for the answer (`Asked`)
                    asking.append(Asked(found, proxy, egress.name(project)))
                    asking[0].start()

            def paused() -> Callable[[], bool] | None:
                return asking[0].waiting if asking else None

            def unrun(cause: str) -> list[dict]:
                return [{"phase": "ci_step", "declared_in": step["declared_in"],
                         **({"name": step["name"]} if step.get("name") else {}), "outcome": "not_run",
                         "exit_code": None, "duration_seconds": 0, "cause": cause} for step in steps]

            def tell() -> None:  # the steps' rows, and what the dynamic step reads of them
                for item in said_steps:
                    append_record(record, {**mask_row(item, hide), "engine": found.name})
                if said_steps:
                    result["ci_steps"] = [{key: value for key, value in item.items() if key != "phase"}
                                          for item in said_steps]
                    said.ci_steps.extend(result["ci_steps"])

            def unstarted(cause: str) -> list[dict]:
                return [{"phase": "service", "name": s["name"], "image": s["image"], "pinned": s["pinned"],
                         "outcome": "failed", "cause": cause} for s in pinned]

            def report() -> None:  # the services' rows, and what the dynamic step reads of them
                for item in served:
                    append_record(record, {**mask_row(item, hide), "engine": found.name})
                if services:
                    result["services"] = [{key: item[key] for key in ("name", "image", "pinned", "outcome", "cause", "names", "ports")
                                           if key in item} for item in served]
                    said.services.extend(result["services"])

            if steps and not prepare:  # they run at the end of a preparation, which this run has not
                said_steps, steps = unrun("the run has no preparation, at whose end Daodan runs the CI's steps"), []
                tell()
            execute_flags = CAPLESS
            installs = [item for item in steps if item.get("packages")]
            failed, refused = f"@@daodan-apt-{token} failed", []  # the line of a step whose names APT refused
            if installs:
                from daodan.core import preparation
                from daodan.core.preparation import system_packages
                if image != preparation.IMAGE:
                    raise Gap("CI packages require the Ubuntu preparation image", "Choose a native Ubuntu run")
                # Install before the restore (native headers), commit the root for execution (programs and data).
                # The package list alone crosses this boundary. Shell steps retain their original phase.
                # One call a step: a name APT refuses fails its own step (`ci_step_failed`), whose cause is APT's
                # output before its line; the other steps' names are installed and the preparation goes on.
                apt = [system_packages.UPDATE + f' || echo "{failed} update $?" >&2']
                apt += [f'{system_packages.checked_install(item["packages"])} || echo "{failed} {number} $?" >&2'
                        for number, item in enumerate(steps) if item.get("packages")]
                prepare = ["sh", "-c", "(export DEBIAN_FRONTEND=noninteractive\n" + "\n".join(apt) + ')\nexec "$@"',
                           "sh", *prepare]
                registries = (*registries, *preparation.ARCHIVES)
                keep_root = True
                steps = [{"run": ":", **item} if item.get("packages") else item for item in steps]
            if prepare:
                if clock := STAGE_TIME.get():
                    clock.keep(timeout)
                names = [f"daodan-work-{token}", f"daodan-state-{token}"]
                kept_image = f"daodan-prepared-{token}" if keep_root else None
                # When generation separates setup from CI, both commits need a name until cleanup.
                # Register the final image first so recovery removes it before its parent.
                images = [kept_image] if kept_image else []
                prepared_image = kept_image
                if kept_image and generate and steps:
                    prepared_image = f"daodan-prepared-{uuid.uuid4().hex[:12]}"
                    images.append(prepared_image)
                run[1].update(names=names, images=images)
                record_volumes(run[0], **run[1])
                for name in names:
                    checked(cli(found, "volume", "create", name), "volume create")
                mounts = [f"{names[0]}:{WORKDIR}", f"{names[1]}:{STATE}"]
                prepare_copy = copy
                (out_dir / "prepare.log").unlink(missing_ok=True)  # the phases of this preparation write it in turn
                split = tools is not None
                if node_restore:
                    from daodan.core import node_preparation
                    visibility = ("blind" if blind else "values" if real_env else "named") if digest.get("dotenv") else "plain"
                    prepare_copy, restore_gaps = node_preparation.clone(
                        found, image, project, copy, node_restore, visibility, mounts, limits, prepare_timeout, out_dir)
                    if restore_gaps:
                        result["gaps"] = [*(result.get("gaps") or ()), *restore_gaps]
                if split:
                    owned = own(found, image, prepare_copy, mounts, limits, prepare_timeout, out_dir,
                                not tools.get("lines"))
                    append_record(record, owned)
                    if owned["outcome"] != "exited" or owned["exit_code"] != 0:
                        result["cause"] = owned.get("cause") or f"the copy was not given to {NOBODY}; see own.log"
                        report()
                        return result
                    prepare_copy = None
                firewall()
                if split and tools.get("lines"):
                    made = tool_phase(found, image, tools, network, prepare_env, mounts[1], limits, prepare_timeout,
                                      out_dir, paused=paused())
                    append_record(record, made)
                    if made["outcome"] != "exited" or made["exit_code"] != 0:
                        result["cause"] = made.get("cause") or f"the tools did not install; see {made['log']}"
                        report()
                        return result
                if steps and pinned:  # the services first, in a pod on the run's network, for the steps and the tests
                    pod, failure = start_pod(found, pinned, network, token, prepare_timeout + 2 * timeout)
                    if pod:
                        joined = f"container:{pod}"
                        started = start_services(engine_cli, pinned, joined, limits, token, copy)
                        served += started
                    else:
                        served, pinned = served + unstarted(failure), []
                user = RESTORE if split and not (steps or kept_image) else ROOT_PREPARE
                if split or node_restore:
                    # The copy and the state are 65532's (`own`, the Node clone) whoever ran the preparation. The
                    # execution keeps the image's identity (observers need its /daodan/out), so root writes them with
                    # DAC_OVERRIDE: without it a build or an app cannot write its own checkout or its HOME (EACCES).
                    execute_flags = (*CAPLESS, "--cap-add", "DAC_OVERRIDE")
                folded = steps and not generate  # with `generate`, the steps run after it, in a phase of their own
                step_marks: list[str] = []
                row = phase(found, "prepare", image=image, network=joined or network,
                            command=["sh", "-c", steps_script(steps, timeout, token, workers), "sh", *prepare] if folded
                            else prepare, env=prepare_env, limits=limits,
                            timeout=prepare_timeout + (timeout if folded else 0), copy=prepare_copy, outputs=[],
                            out_dir=out_dir, volumes=mounts, commit=prepared_image, flags=user, log="prepare",
                            paused=paused(), entrypoint=entrypoint,
                            step_token=token if (folded or installs) else None)
                step_marks.extend(row.pop("_step_marks", ()))
                append_record(record, {**row, "copy": digest})
                last = row  # the row of the container committed as `kept_image`
                if generate and row["outcome"] == "exited" and row["exit_code"] == 0 and (
                        not kept_image or "committed" in row):
                    for name, net, argv, seconds, given in (
                            ("generate", network, ["sh", "-c", generate], prepare_timeout, prepare_env),
                            *((("steps", joined or network, ["sh", "-c", steps_script(steps, timeout, token, workers), "sh",
                                                             "true"], timeout, prepare_env),) if steps else ())):
                        row = phase(found, name, image=prepared_image or image, network=net, command=argv, env=given,
                                    limits=limits, timeout=seconds, copy=None, outputs=[], out_dir=out_dir,
                                    volumes=mounts, commit=kept_image if name == "steps" else None, flags=user,
                                    log="prepare", paused=paused(), entrypoint=entrypoint,
                                    step_token=token if name == "steps" else None)
                        step_marks.extend(row.pop("_step_marks", ()))
                        append_record(record, row)
                        last = row if name == "steps" else last
                        if row["outcome"] != "exited" or row["exit_code"] != 0:
                            break
                if steps:
                    log = Path(row["log"]).read_bytes().decode("utf-8", "replace") if row.get("log") else ""
                    said_steps = stepped(log, steps, token, timeout, marks=step_marks)
                    start = 0  # APT's output for a step: what it printed after the line of the step before
                    apt_seen = set()
                    for line in log.splitlines(keepends=True) if installs else ():
                        words = line.removeprefix(failed).split() if line.startswith(failed + " ") else []
                        if len(words) == 2 and _ascii_digits(words[0]) and int(words[0]) < len(steps):
                            item, status = steps[int(words[0])], said_steps[int(words[0])]
                            if not item.get("packages"):
                                continue
                            at = log.index(line, start)
                            status.update(outcome="exited", exit_code=int(words[1]) if _ascii_digits(words[1]) else None,
                                          cause=f"APT could not install {' '.join(item['packages'])}: "
                                                f"{log[start:at].strip()[-500:]}")
                            refused += item["packages"]
                            apt_seen.add(int(words[0]))
                            start = at + len(line)
                    for line in step_marks if installs else ():
                        words = line.removeprefix(failed).split() if line.startswith(failed + " ") else []
                        if len(words) == 2 and _ascii_digits(words[0]) and int(words[0]) < len(steps):
                            index = int(words[0])
                            item, status = steps[index], said_steps[index]
                            if not item.get("packages") or index in apt_seen:
                                continue
                            status.update(outcome="exited", exit_code=int(words[1]) if _ascii_digits(words[1]) else None,
                                          cause=f"APT could not install {' '.join(item['packages'])}")
                            refused += item["packages"]
                tell()
                cut = despite_cut and STAGE_TIME.get() and row["outcome"] == "timeout"
                if not cut and (row["outcome"] != "exited" or row["exit_code"] != 0):
                    result["cause"] = (f"APT could not install {' '.join(refused)}, and then " if refused else "") + (
                        row.get("cause") or (f"preparation {row['outcome']}" + (
                            f" with code {row['exit_code']}" if row["exit_code"] is not None else "")
                                             + f"; see {row['log']}"))
                    report()
                    return result
                if kept_image and "committed" not in last:
                    raise Gap(f"{found.name} did not commit the preparation's container: {last.get('commit_failed')}",
                              "update Daodan: its Kiri must commit a container")
                run_copy, based, image = None, image, kept_image or image
            firewall()  # a run without a preparation is behind the proxy all the same
            unpodded = None
            if (pinned or in_pod) and joined is None:
                pod, failure = start_pod(found, pinned, network, token, timeout)
                if pod:
                    joined = f"container:{pod}"
                    started = start_services(engine_cli, pinned, joined, limits, token, copy, service_files=service_files)
                    served += started
                else:
                    served += unstarted(failure)
                    unpodded = failure
            report()
            # Beyond this boundary the command may have performed actions, even
            # when no output came back. A late approval can still retry preparation.
            execution_started = True
            if clock := STAGE_TIME.get():
                clock.keep(0)
            passive_turns: list[int] = []
            for checking in ([True, False] if before_start else [False]):
                folder = out_dir / "checks" if checking else out_dir
                if checking:
                    folder.mkdir(exist_ok=True)
                elif selected and not app_service:
                    run_copy = deliver(found, copy, selected, mounts, limits, out_dir, record)
                if secret_files and not checking and not app_service:  # beside the volumes that hold the project
                    run_copy = functools.partial(supplied_tar, secret_files)  # never at a path: a killed run would leave it
                row = phase(found, "execute", image=image, command=before_start if checking else command,
                            network=joined or network, env=prepare_env if checking else execution_env,
                            limits=limits, timeout=timeout, copy=run_copy, outputs=outputs, out_dir=folder,
                            volumes=mounts, flags=execute_flags, paused=paused(), entrypoint=entrypoint,
                            **({"exchange": exchange} if not checking and exchange is not None else {}))
                if row.get("exit_code") == SCRIPT_REFUSED and SCRIPT_VERIFY in (before_start if checking else command):
                    row.update(outcome="failed", cause="could not verify the staged execution script; see execute.log")
                turns = row.pop("_passive_turns", None)
                if not checking and turns is not None:
                    passive_turns = turns
                append_record(record, {**row, "copy": digest, **({"from": based} if kept_image else {})})
                result.update(exit_code=row.get("exit_code"), outputs=row["outputs"],
                              state={"exited": "done", "timeout": "timeout"}.get(row["outcome"], "failed"))
                if "cause" in row:
                    result["cause"] = row["cause"]
                if checking and (row["outcome"] != "exited" or row["exit_code"] != 0):
                    return result
            if after_execute and joined and row.get("outcome") == "exited":
                def project(name: str, more: dict, folder: Path, wanted: Outputs, seconds: float, box: str) -> dict:
                    served = phase(found, name, image=image, command=command, network=joined,
                                   env={**execution_env, **more}, limits=limits, timeout=seconds, copy=run_copy,
                                   outputs=wanted, out_dir=folder, volumes=mounts, flags=execute_flags,
                                   paused=paused(), entrypoint=entrypoint, box=box)
                    append_record(record, served)
                    return served

                result.update(after_execute({
                    "engine": found, "network": joined, "rows": started,
                    "services": [{key: item[key] for key in ("name", "host", "aliases") if key in item}
                                 for item in pinned],
                    "boxes": [f"daodan-svc-{token}-{number}" for number in range(len(started))],
                    "egress": f"http://proxy:{PROXY_PORT}", "limits": limits, "out_dir": out_dir, "project": project,
                    "paused": paused(), "passive_turns": passive_turns}))
            elif after_execute and unpodded and row.get("outcome") == "exited":  # no pod to join: the hook says why
                result.update(after_execute({"out_dir": out_dir, "cause": f"the run's pod did not start: {unpodded}"}))
            if unanswered and joined:  # after the hook, whose visit is what asks a passive start for an answer
                silent = set(unanswered())
                for number, service in enumerate(started):  # one that did not start has its lines in its cause (`_settle`)
                    if service["name"] in silent and service["outcome"] == "ready":
                        end, names = log_end(engine_cli, f"daodan-svc-{token}-{number}", 8)
                        result.setdefault("service_logs", {})[service["name"]] = end
                        if names:
                            result.setdefault("service_names", {})[service["name"]] = names
            return result
    except Gap as gap:
        gaps = [*(result.get("gaps") or ()), *gap.gaps]  # what the copy left out, and the gaps that say the gap
        failure = declared(record, image, command, gap, hide)
        gaps.extend(failure.pop("gaps", []))
        result.update(failure)
        if gaps:
            result["gaps"] = gaps
        return result
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        result["cause"] = str(error)
        return result
    except BaseException:  # an interruption, or an error no caller foresees: no wait for the person
        interrupted = True
        raise
    finally:
        try:
            try:  # a run stopped during its preparation still says what its proxy refused
                if asking:
                    asking[0].end()
                read_refusals()
            except (OSError, RuntimeError, subprocess.TimeoutExpired):
                pass
            finally:
                if output_mark is not None:
                    RUN_OUTPUT.reset(output_mark)
        finally:
            HELD.reset(mark)
            try:
                clean_run(found, run)
                for tag, entry in service_images:
                    with contextlib.suppress(OSError, RuntimeError, subprocess.TimeoutExpired):
                        remove_image(found, tag, entry)
            finally:
                if not keep_engine:
                    found.stop()
        if asking and not interrupted:  # the run stops here for the answers its tool did not wait for
            denied_late, result["again"] = asking[0].settle()
            if result["again"] and execution_started and not replay_execution:
                result["again"] = False
                result.setdefault("gaps", []).append({
                    "kind": "execution_not_repeated",
                    "detail": "Network access was approved after a request stopped waiting. "
                              "Execution had already begun, so the first result was kept.",
                })
            said_refused = result.get("refused") or []
            if late := [row for row in denied_late if row not in said_refused]:
                result["refused"] = [*said_refused, *late]
        if result.get("refused"):  # the requests to answer and the denials, in the gaps of every caller
            result["asked"], denied = egress.collect(egress.name(project), result["refused"])
            result["gaps"] = [*(result.get("gaps") or ()), *denied,
                              *(egress.approval_gap(result["asked"]) if result["state"] != "done" else ())]
        mask_row(result, hide, withheld)
        for gap in result.get("gaps") or ():
            mask_row(gap, hide, withheld)
        if withheld:
            result["gaps"] = [*(result.get("gaps") or ()), *withheld]


def command_lines(commands: list[tuple[int, dict]], into: str) -> str:
    """POSIX sh: each command in a subshell from its folder under the copy, its code and streams in `into/<n>/`."""
    lines = []
    for number, item in commands:
        folder = f"{into}/{number}"
        cwd = posixpath.normpath(posixpath.join(WORKDIR, item.get("cwd") or "."))
        words = ["env", *(f"{key}={value}" for key, value in (item.get("env") or {}).items()), *item["argv"]]
        lines.append(f"mkdir -p {folder}; (cd {shlex.quote(cwd)} && exec {shlex.join(map(str, words))}) "
                     f"> {folder}/{STREAMS[0]} 2> {folder}/{STREAMS[1]}; echo $? > {folder}/code")
    return "\n".join(lines) + "\nexit 0\n"


def run_commands(project: Path, commands: list[dict], *, image: str, out_dir: Path, values: bool = False,
                 **options) -> dict:
    """Commands as data, each `{tool, argv, cwd, env, phase}`, in one container run over a copy of `project`:
    those whose `phase` is "prepare" in the preparation, the others ("execute", the default) in execution; both
    phases reach out through the run's proxy alone (`run_in_container`). `cwd` is relative to the copy. The result of `run_in_container` (`options` are its own), with `root`, the
    copy's folder, and `results`: each command's `returncode` (None when it did not run), `stdout` and `stderr`,
    in the given order. The commands describe the project and see no value of its tracked `.env` files: those
    hold each value's name before they run (`dotenv_copy`), so the streams they print come back as printed (`blind`),
    for the readers that parse them; the run's logs, record and result are checked as every run's are (`RunOutput`),
    and a source's gaps where the pre-map keeps them (`premap._run`). With `values`, for Daodan's helper alone, which
    runs no code of the project (`daodan-dockerfile`), the true values lie beside the copy (`DOTENV_VALUES`), and a run
    that holds such values checks its streams too, as a private run does."""
    for item in commands:
        target = posixpath.normpath(posixpath.join(WORKDIR, item.get("cwd") or "."))
        if not item.get("argv") or posixpath.isabs(item.get("cwd") or ".") or not inside(target, WORKDIR) or (
                item.get("phase", "execute") not in PHASES):
            raise ValueError(f"a command needs an argv, a folder inside the copy and a phase in {PHASES}: {item}")
    early = [(n, item) for n, item in enumerate(commands) if item.get("phase") == "prepare"]
    late = [(n, item) for n, item in enumerate(commands) if item.get("phase", "execute") == "execute"]
    kept_results = f"{STATE}/results"
    carry = f"mkdir -p {RESULTS}\n" + (f"cp -R {kept_results}/. {RESULTS}/ 2>/dev/null\n" if early else "")
    scripts = {"execute": carry + command_lines(late, RESULTS)}
    if early:
        scripts["prepare"] = command_lines(early, kept_results)
    out_dir = Path(out_dir)
    shutil.rmtree(out_dir / Path(RESULTS).name, ignore_errors=True)
    result = run_in_container(project, ["sh", "-c", scripts["execute"]], image=image, out_dir=out_dir,
                              outputs=[RESULTS], blind=not values, helper_values=values,
                              prepare=["sh", "-c", scripts["prepare"]] if early else None, **options)
    folder, results = out_dir / Path(RESULTS).name, []
    for number in range(len(commands)):
        read = {name: (folder / str(number) / name).read_text(encoding="utf-8", errors="replace")
                if (folder / str(number) / name).is_file() else "" for name in ("code", *STREAMS)}
        code = read.pop("code").strip()
        results.append({"returncode": int(code) if _ascii_digits(code.removeprefix("-")) else None, **read})
    gaps = result.get("gaps") or []
    if result.get("asked") and any(item["returncode"] != 0 for item in results) and not any(
            gap["kind"] == "approval_required" for gap in gaps):  # a command failed where the run asked for a host
        gaps = [*gaps, *egress.approval_gap(result["asked"])]
    return {**result, "root": WORKDIR, "results": results, **({"gaps": gaps} if gaps else {})}


def remove_image(engine: Engine, tag: str, entry: Path | str | None = None) -> None:
    """Remove a temporary local image built by `build_image` and clear its volume-registry receipt."""
    if not tag or not is_app_image(tag):
        return
    if entry:
        entry = Path(entry)
        try:
            kept = json.loads(entry.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            kept = {}
        if not isinstance(kept, dict):
            kept = {}
        remove_volumes(engine, entry, 0, [], [tag],
                       [name for name in kept.get("containers", ()) if run_name(name, CONTAINERS)],
                       [name for name in kept.get("networks", ()) if run_name(name, NETWORKS)])
    else:
        cli(engine, "image", "rm", "-f", tag)


def _buildkit_step_num(text: str) -> tuple[str | None, str]:
    """For `#<digits> <rest>`, return `(<digits>, <rest>)`; else `(None, "")`."""
    if not text.startswith("#"):
        return None, ""
    head, sep, rest = text[1:].partition(" ")
    return (head, rest.lstrip()) if sep and _ascii_digits(head) else (None, "")


def _buildkit_failure(stderr_text: str, dockerfile: str, stages: list[dict] | None = None) -> tuple[int | None, str]:
    """Extract the failing Dockerfile line number (when BuildKit reports one, or from BuildKit's own parsed `stages`
    for a failing `#N [stage i/n] <instruction>` step) and concise error tail from `buildctl --progress=plain`."""
    line: int | None = None
    raw_lines = stderr_text.splitlines()
    name = posixpath.basename(dockerfile or "Dockerfile")
    for raw in raw_lines:
        left, sep, right = raw.partition("|")
        if sep and _ascii_digits(left.strip()) and right.lstrip().startswith(">>>"):
            line = int(left.strip())
            break
    if line is None:
        prefixes = tuple(dict.fromkeys((f"{dockerfile}:", f"{name}:")))
        for i in range(len(raw_lines) - 1):
            cur, nxt = raw_lines[i].strip(), raw_lines[i + 1].strip()
            if len(nxt) >= 4 and set(nxt) == {"-"}:
                for pref in prefixes:
                    if cur.startswith(pref) and _ascii_digits(cur[len(pref):]):
                        line = int(cur[len(pref):])
                        break
            if line is not None:
                break
    if line is None:
        lower = stderr_text.lower()
        marker = "dockerfile parse error on line "
        at = lower.find(marker)
        if at != -1:
            digits = ""
            for ch in lower[at + len(marker):]:
                if ch.isascii() and ch.isdigit():
                    digits += ch
                else:
                    break
            if digits:
                line = int(digits)
    lines = [ln.strip() for ln in raw_lines if ln.strip()]
    err_nums: list[str] = []
    for ln in lines:
        num, rest = _buildkit_step_num(ln)
        if num and rest.startswith("ERROR:"):
            err_nums.append(num)
    picked: list[str] = []
    for num in err_nums[-2:]:
        step = next((ln for ln in lines
                     if _buildkit_step_num(ln)[0] == num and _buildkit_step_num(ln)[1].startswith("[")), None)
        if step and step not in picked:
            picked.append(step)
    if line is None and stages:
        for step in reversed(picked):
            _, rest = _buildkit_step_num(step)
            if not rest.startswith("[") or "]" not in rest:
                continue
            bracket, _, instr_raw = rest[1:].partition("]")
            parts = bracket.split()
            if len(parts) < 2 or "/" not in parts[-1]:
                continue
            stage_key, instr = parts[0].lower(), " ".join(instr_raw.split())
            matched_stage = next((st for st in stages if str(st.get("name") or "").lower() == stage_key), None)
            if matched_stage is None and stage_key.startswith("stage-") and _ascii_digits(stage_key[6:]):
                idx = int(stage_key[6:])
                matched_stage = stages[idx] if 0 <= idx < len(stages) else None
            if matched_stage is None and len(stages) == 1:
                matched_stage = stages[0]
            for cmd in (matched_stage or {}).get("commands") or ():
                if " ".join(str(cmd.get("original") or "").split()) == instr and isinstance(cmd.get("line"), int):
                    line = cmd["line"]
                    break
            if line is not None:
                break
    for ln in lines:
        num, rest = _buildkit_step_num(ln)
        if (num and rest.startswith("ERROR:")) or ln.lower().startswith("error:"):
            if ln not in picked:
                picked.append(ln)
    tail = " | ".join(picked[-4:]) if picked else " | ".join(lines[-8:])
    return line, tail[-600:]


def remote_context(raw: str) -> bool:
    """Whether `raw` names a remote build context URL (`https://...`, `git://...`, `git@...`)."""
    text = str(raw or "").strip()
    return "://" in text or text.startswith("git@")


def outside(rel: str) -> bool:
    """Whether a normalized path or remote URL leaves the project: an image's build reads nothing there."""
    return remote_context(rel) or posixpath.isabs(rel) or rel == ".." or rel.startswith("../")


def _build_image_once(project: Path, spec: dict, *, out_dir: Path, engine: Engine | str | None = None,
                      timeout: float = 900, memory: int = BUILD_LEAST, pids: int = 1024,
                      cpus: float | None = None, registries: tuple[str, ...] = REGISTRIES,
                      keep_engine: bool = False, log_name: str = "image-build.log") -> dict:
    """Build one project image via BuildKit rootless (`BUILDKIT_IMAGE`, `BUILDKIT_FLAGS`) on Daodan's `--internal`
    network behind `PROXY_SCRIPT`, piping `buildctl --output type=docker` straight into `docker load` (`T3.B.25`)."""
    project, out_dir = Path(project).resolve(), Path(out_dir).resolve()
    _check_out_dir(project, out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    record = out_dir / RECORD_NAME
    df_raw = str(spec.get("dockerfile") or "Dockerfile")
    ctx_raw = str(spec.get("context") or ".")
    for label, raw in (("dockerfile", df_raw), ("context", ctx_raw)):
        if remote_context(raw):
            return {"state": "failed", "dockerfile": df_raw, "line": None,
                    "cause": f"{label} path escapes the project: {raw.strip()}", "gaps": []}
    df_posix = posixpath.normpath(df_raw.replace("\\", "/"))
    ctx_posix = posixpath.normpath(ctx_raw.replace("\\", "/"))
    build_row = {"phase": "image_build", "dockerfile": df_posix, "context": ctx_posix,
                 **{key: spec[key] for key in ("compose_file", "compose_service") if spec.get(key)}}
    for label, rel in (("dockerfile", df_posix), ("context", ctx_posix)):
        if outside(rel):
            return {"state": "failed", "dockerfile": df_posix, "line": None,
                    "cause": f"{label} path escapes the project: {rel}", "gaps": []}
    try:
        enough_memory(memory)
        found = engine if isinstance(engine, Engine) else find_engine()
    except Gap as gap:
        append_record(record, {**build_row, "outcome": "gap",
                               "cause": gap.cause, "remedy": gap.remedy, "duration_seconds": 0,
                               "started_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
        return {"state": "gap", "cause": gap.cause, "remedy": gap.remedy, "gaps": list(gap.gaps)}

    token = uuid.uuid4().hex[:12]
    tag = f"daodan-app-{token}"
    reg_entry = volume_registry() / f"{token}.json"
    network, proxy = f"daodan-net-{token}", f"daodan-proxy-{token}"
    bk_box, bctl_box = f"daodan-bkd-{token}", f"daodan-bctl-{token}"
    asking: list[Asked] = []
    proxies: list[str] = []
    interrupted = False
    loaded_ok = False
    run = running(found, token)  # `reg_entry`: the build's containers and network, then its image (`hold`)
    mark = HELD.set(run)
    hide: Callable[[str], str] | None = None
    output_mark = None
    withheld = []
    result: dict = {"state": "failed", "dockerfile": df_posix, "line": None, "engine": found.name,
                    "record": str(record), "gaps": []}
    started = time.monotonic()
    started_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    def read_refusals() -> None:
        while proxies:
            log = cli(found, "logs", proxies.pop()).stdout.decode("utf-8", "replace")
            _record_contacts(result, log, "build")
            if turned := public_requests(egress.refused(log)):
                result["refused"] = turned
            if closed := egress.full(log, PROXY_PIDS):
                result["gaps"] = [*result["gaps"], *closed]

    def engine_cli(*args: str, timeout: float = 300, stdin=None) -> subprocess.CompletedProcess:
        return cli(found, *args, timeout=timeout, stdin=stdin)

    try:
        sweep(found)
        if cli(found, "image", "inspect", BUILDKIT_IMAGE, timeout=30).returncode != 0:
            checked(cli(found, "pull", BUILDKIT_IMAGE, timeout=timeout), f"pull of {BUILDKIT_IMAGE}")
        with run_scratch() as scratch:
            copy = Path(scratch) / "copy.tar"
            digest = copy_perimeter(project, copy, readable=True)
            if digest["gaps"]:
                result["gaps"] = [*result["gaps"], *digest["gaps"]]
            named_texts: dict[str, str | None] = {}
            values, public = dotenv_values(engine_cli, copy, digest["dotenv"], token, digest["published"],
                                           placeholders=named_texts) if digest.get("dotenv") else ({}, set())
            copy = dotenv_copy(copy, digest.get("dotenv") or [], named_texts, gaps=result["gaps"])
            hidden_values = secret(values, () if spec.get("dotenv") else public, digest.get("protected", ()))
            hide = masker(hidden_values)
            output_mark = RUN_OUTPUT.set(
                RunOutput(Path(scratch), hidden_values, hide, withheld, bool(spec.get("dotenv") or hide))
            )

            dotenv_map = spec.get("dotenv") or {}

            def _put(text: str) -> str:
                if not dotenv_map:
                    return str(text)
                return MARKER.sub(lambda m: values.get(dotenv_map[m.group(1)], {}).get(m.group(1), m.group())
                                  if m.group(1) in dotenv_map else m.group(), str(text))

            resolved_args = {str(k): _put(v) for k, v in (spec.get("args") or {}).items() if v is not None}

            internal_network(found, network)
            start_proxy(found, proxy, network, tuple(registries), egress.name(project), egress.answerable())
            proxies.append(proxy)
            if egress.answerable():
                asking.append(Asked(found, proxy, egress.name(project)))
                asking[0].start()

            # BuildKit's daemon pulls the base images, and gives each `RUN` the resolver of its own resolv.conf
            # (its `executor/oci/resolvconf.go` keeps every nameserver that is not a loopback address): the run's.
            cpu_args = ("--cpus", str(cpus)) if cpus else ()
            hold("containers", bk_box)
            checked(cli(found, "create", "--name", bk_box, *BUILDKIT_FLAGS, "--network", network,
                        *resolver(network),
                        "--memory", str(int(memory)), "--memory-swap", str(int(memory)), *cpu_args,
                        "--pids-limit", str(int(pids)),
                        BUILDKIT_IMAGE, *BUILDKIT_ARGS, timeout=60), "create of buildkitd")
            checked(cli(found, "start", bk_box, timeout=60), "start of buildkitd")
            for _ in range(40):
                st = cli(found, "inspect", "--format", "{{.State.Status}}", bk_box, timeout=20).stdout.decode().strip()
                bk_logs = cli(found, "logs", bk_box, timeout=20)
                bk_text = (bk_logs.stdout + bk_logs.stderr).decode("utf-8", "replace")
                if st and st != "running":
                    raise RuntimeError(f"buildkitd exited ({st}): {bk_text.strip()[-600:]}")
                if any(marker in bk_text for marker in ("running server on", "listening on", ":1234")):
                    break
                time.sleep(0.25)
            else:
                bk_logs = cli(found, "logs", bk_box, timeout=20)
                bk_text = (bk_logs.stdout + bk_logs.stderr).decode("utf-8", "replace")
                raise RuntimeError(f"buildkitd did not become ready: {bk_text.strip()[-600:]}")

            bk_ip_out = cli(found, "inspect", "--format",
                            f'{{{{(index .NetworkSettings.Networks "{network}").IPAddress}}}}', bk_box, timeout=20)
            bk_host = bk_ip_out.stdout.decode("utf-8", "replace").strip() if bk_ip_out.returncode == 0 else ""
            if not bk_host:  # its name is one the run's resolver does not answer
                raise RuntimeError(f"the engine gave buildkitd no address on {network}")

            df_dir, df_name = posixpath.dirname(df_posix), posixpath.basename(df_posix)
            ctx_path = WORKDIR if ctx_posix in (".", "") else f"{WORKDIR}/{ctx_posix}"
            df_path = WORKDIR if df_dir in (".", "") else f"{WORKDIR}/{df_dir}"
            bctl_args = [
                "--addr", f"tcp://{bk_host}:1234", "build", "--progress=plain", "--frontend", "dockerfile.v0",
                "--local", f"context={ctx_path}", "--local", f"dockerfile={df_path}", "--opt", f"filename={df_name}",
            ]
            if target := spec.get("target"):
                bctl_args += ["--opt", f"target={target}"]
            for k, v in resolved_args.items():
                bctl_args += ["--opt", f"build-arg:{k}={v}"]
            bctl_args += ["--output", f"type=docker,name={tag}"]

            bctl_env = {"HOME": "/tmp"}
            run[1]["images"] = [tag]
            record_volumes(reg_entry, **run[1])
            hold("containers", bctl_box)
            checked(cli(found, "create", "--name", bctl_box, *UNPRIVILEGED, "--network", network,
                        *resolver(network), "--memory", str(int(memory)), "--memory-swap", str(int(memory)), *cpu_args,
                        "--pids-limit", str(int(pids)), "--entrypoint", "/usr/bin/buildctl",
                        *(word for k, v in bctl_env.items() for word in ("-e", f"{k}={v}")),
                        BUILDKIT_IMAGE, *bctl_args, timeout=60), "create of buildctl")
            with copy.open("rb") as handle:
                checked(cli(found, "cp", "-", f"{bctl_box}:/", stdin=handle, timeout=180), "cp of the copy")

            found.check()
            bctl_proc = subprocess.Popen([*found.argv, "start", "-a", bctl_box], stdin=subprocess.DEVNULL,
                                         stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                found.check()
                load_proc = subprocess.Popen([*found.argv, "load"], stdin=bctl_proc.stdout,
                                             stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            except BaseException:
                _stop_cli(bctl_proc)
                if bctl_proc.stderr is not None:
                    bctl_proc.stderr.close()
                raise
            finally:
                if bctl_proc.stdout is not None:
                    bctl_proc.stdout.close()
            build_log, load_log = io.BytesIO(), io.BytesIO()
            build_tail, load_tail = bytearray(), bytearray()
            threads = [
                threading.Thread(target=logged, args=(bctl_proc.stderr, build_log, BUILD_LOG_CAP, build_tail),
                                 daemon=True),
                threading.Thread(target=logged, args=(load_proc.stderr, load_log, BUILD_LOG_CAP, load_tail),
                                 daemon=True),
            ]

            paused = asking[0].waiting if asking else None
            timed_out = False
            spent, last = 0.0, time.monotonic()
            try:
                for th in threads:
                    th.start()
                while True:
                    try:
                        build_code = bctl_proc.wait(timeout=egress.POLL)
                        break
                    except subprocess.TimeoutExpired:
                        now = time.monotonic()
                        spent, last = spent + (0.0 if (paused and paused()) else now - last), now
                        if spent >= timeout:
                            timed_out = True
                            _stop_cli(bctl_proc)
                            _stop_cli(load_proc)
                            build_code = bctl_proc.returncode
                            break
                try:
                    load_code = load_proc.wait(timeout=120)
                except subprocess.TimeoutExpired:
                    _stop_cli(load_proc)
                    load_code = load_proc.returncode
            finally:
                for proc in (bctl_proc, load_proc):
                    _stop_cli(proc)
                for th in threads:
                    if th.ident is not None:
                        th.join(timeout=10)

            stderr_text = _log_text(build_log.getvalue(), result["gaps"] if hide else None)
            load_err_text = _log_text(load_log.getvalue(), result["gaps"] if hide else None).strip()
            if not hide and build_log.tell() > BUILD_LOG_CAP:
                stderr_text += build_tail.decode("utf-8", "replace")
            if not hide and load_log.tell() > BUILD_LOG_CAP:
                load_err_text += load_tail.decode("utf-8", "replace").strip()
            log_path = out_dir / log_name
            checked_logs = _checked_output([stderr_text, load_err_text], hide, result["gaps"])
            stderr_text, load_err_text = checked_logs or (WITHHELD, "")
            combined_log = stderr_text + (f"\n[docker load stderr]\n{load_err_text}\n" if load_err_text else "")
            log_path.write_text(combined_log, encoding="utf-8", errors="replace")
            result["log"] = str(log_path)

            oom_killed = _memory_kill(found, bk_box) or _memory_kill(found, bctl_box)
            if oom_killed:
                oom_detail = (f"image_build: the kernel killed a process at the container's memory limit "
                              f"({memory / 2**30:g} GiB)")
                result["gaps"].append({
                    "kind": "memory_limit_reached", "path": log_name, "detail": oom_detail,
                    "remedy": "raise the project's container memory limit or reduce the tool's workers",
                })
            duration = round(time.monotonic() - started, 3)
            if not timed_out and build_code == 0 and load_code == 0:
                ports = [int(p) for p in exposed(engine_cli, tag) if _ascii_digits(p)]
                loaded_ok = True
                append_record(record, {**build_row, "engine": found.name, "image": tag, "outcome": "built",
                                       "exposed_ports": ports, "duration_seconds": duration, "started_at": started_at,
                                       "copy": digest, "log": str(log_path)})
                result.update(state="built", image=tag, exposed_ports=ports, registry_entry=str(reg_entry))
            else:
                line, tail = _buildkit_failure(stderr_text, df_posix, spec.get("stages"))
                if oom_killed:
                    cause = oom_detail + (f": {tail}" if tail else "")
                elif timed_out:
                    cause = f"image build timed out after {int(timeout)} s" + (f": {tail}" if tail else "")
                else:
                    cause = tail or load_err_text[-400:] or f"buildctl exited with code {build_code} (load {load_code})"
                append_record(record, {**build_row, "engine": found.name, "outcome": "timeout" if timed_out else "failed",
                                       "line": line, "cause": cause, "duration_seconds": duration,
                                       "started_at": started_at, "copy": digest, "log": str(log_path)})
                result.update(state="failed", line=line, cause=cause)
            return result
    except Gap as gap:
        result.update(state="gap", cause=gap.cause, remedy=gap.remedy, gaps=[*result["gaps"], *gap.gaps])
        return result
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        result["cause"] = str(error)
        return result
    except BaseException:
        interrupted = True
        raise
    finally:
        try:
            try:
                if asking:
                    asking[0].end()
                read_refusals()
            except (OSError, RuntimeError, subprocess.TimeoutExpired):
                pass
            finally:
                if output_mark is not None:
                    RUN_OUTPUT.reset(output_mark)
        finally:
            HELD.reset(mark)
            try:
                clean_run(found, run, keep_images=[tag] if loaded_ok else ())
            finally:
                if not keep_engine:
                    found.stop()
        if asking and not interrupted:
            denied_late, result["again"] = asking[0].settle()
            said_refused = result.get("refused") or []
            if late := [row for row in denied_late if row not in said_refused]:
                result["refused"] = [*said_refused, *late]
        if result.get("refused"):
            result["asked"], denied = egress.collect(egress.name(project), result["refused"])
            result["gaps"] = [*result["gaps"], *denied,
                              *(egress.approval_gap(result["asked"]) if result["state"] != "built" else ())]
        mask_row(result, hide, withheld)
        for gap in result.get("gaps") or ():
            mask_row(gap, hide, withheld)
        if withheld:
            result["gaps"] = [*(result.get("gaps") or ()), *withheld]


def build_image(project: Path, spec: dict, **options) -> dict:
    """`_build_image_once` with the same one-retry-on-late-approval and engine-ownership contract as
    `run_in_container`, its memory included (`granted`, `memory_exact`)."""
    options = _sized(project, options, BUILD_LEAST)
    caller_engine = options.get("engine")
    owns_passed = isinstance(caller_engine, Engine) and not options.get("keep_engine")
    first_options = {**options, "keep_engine": True} if owns_passed else options
    stopped = False
    try:
        result = _build_image_once(project, spec, **first_options)
        if goes_again(result, options["memory"]):
            stopped = True
            result = _build_image_once(project, spec, **options)
            result.pop("again", None)
    finally:
        if owns_passed and not stopped:
            caller_engine.stop()
    return result
