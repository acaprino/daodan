"""A Node dependency restore belongs to one analysis. Each tool copies its result into private volumes."""
from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tarfile
import tempfile
import uuid

from daodan.core import confinement
from daodan.core import preparation

SESSION = ContextVar("daodan_node_preparation", default=None)
OWNED_ENGINE = ContextVar("daodan_node_engine", default=None)
CHILD_ENV = "DAODAN_NODE_PREPARATION"


def _session():
    current = SESSION.get()
    if current is None and os.environ.get(CHILD_ENV):
        current = Path(os.environ[CHILD_ENV])
    return current


def child_environment() -> dict:
    folder = SESSION.get()
    return {CHILD_ENV: str(folder)} if folder else {}


def engine_running() -> bool:
    """Whether this analysis has started its engine, here or in the process that started this one."""
    folder = _session()
    return folder is not None and (folder / "engine").is_file()


def windows_engine(discover):
    """Kiri's daemon belongs to the analysis. Only the parent releases its daemon and installation lock."""
    from daodan.core import container
    folder = _session()
    if folder is None:
        return discover()
    name_file = folder / "engine"
    linux_marker = folder / "engine.linux"
    owned = OWNED_ENGINE.get()
    if owned is not None:
        if not owned:
            owned.append(discover())
            name_file.write_text(owned[0].name, encoding="utf-8")
            if sys.platform == "linux":
                from daodan.core import kiri_linux
                if kiri_linux.is_linux_engine(owned[0]):
                    linux_marker.touch()
        return container.Engine(owned[0].name, owned[0].argv, check=owned[0].check)
    if name_file.is_file():
        name = name_file.read_text(encoding="utf-8")
        if linux_marker.is_file():
            from daodan.core import kiri_linux
            return kiri_linux.handoff_engine(name)
        # Reconstruct Daodan's fixed daemon command. No executable or arguments come from the handoff.
        return container.Engine(name, (*container.distro_argv(), container.DOCKER, "-H", container.SOCKET))
    return discover()


@contextmanager
def analysis():
    """Keep the two seed volumes alive across the analyzer subprocess, including on partial pipeline runs."""
    from daodan.core import container

    with tempfile.TemporaryDirectory(prefix="daodan-node-") as temp:
        folder = Path(temp)
        (folder / "owner").write_text(str(os.getpid()), encoding="ascii")
        token = SESSION.set(folder)
        owned = []
        engine_token = OWNED_ENGINE.set(owned)
        try:
            yield
        finally:
            SESSION.reset(token)
            OWNED_ENGINE.reset(engine_token)
            leases = list(folder.glob("*.lease"))
            engine = owned[0] if owned else None
            if leases and engine is None:
                try:
                    engine = container.find_engine()
                except (container.Gap, OSError, RuntimeError, subprocess.TimeoutExpired):
                    engine = None
            try:
                for lease in leases:
                    entry, names = _volumes(lease.stem)
                    if not entry.is_file():
                        continue
                    held = json.loads(entry.read_text(encoding="utf-8"))
                    # A cleanup failure remains discoverable by the ordinary engine sweeper.
                    for_cleanup = {"engine": held["engine"], "pid": 0, "names": names, "images": [],
                                   "containers": held.get("containers", []), "networks": held.get("networks", [])}
                    container.record_volumes(entry, **for_cleanup)
                    if engine and held["engine"] == engine.name:
                        try:
                            container.clean_run(engine, (entry, for_cleanup))
                        except (OSError, RuntimeError, subprocess.TimeoutExpired):
                            pass
            finally:
                if engine is not None:
                    engine.stop()


def options(restored: dict, toolchains=(), hosts=(), *, steps=(), env=None, services=(),
            keep_root: bool = False, install_runtime: bool = False) -> tuple[list[str], dict]:
    """The standalone restore, its packages' lifecycle scripts as `run_in_container`'s `generate` (behind the
    run's proxy, `preparation.rebuild`), or the instructions to build both once in the current analysis."""
    alone = {"generate": "\n".join(restored["generate"])} if restored.get("generate") else {}
    setup = restored.get("runtime", {}).get("lines", ()) if install_runtime else ()
    standalone = [*setup, *restored["lines"]]
    # Bun's fallback executable is installed by the restore. The seed clone carries only work and caches.
    if not restored["lines"] or _session() is None or restored.get("restores", {}).get("bun"):
        return standalone, alone
    from daodan.core import container
    beside = container.BESIDE.get()
    effective_services = services or (beside[0] if beside else ())
    effective_env = env or (beside[1] if beside else {})
    effective_steps = steps or (beside[2] if beside else ())
    if keep_root or any(step.get("packages") for step in effective_steps):
        return standalone, alone  # shared volumes do not carry the CI image's headers or root state
    if effective_env or (effective_services and effective_steps):
        # A lifecycle hook may require the CI's environment or a service already running beside the CI steps.
        return standalone, alone
    chains = restored.get("runtime") or preparation.toolchains(
        [t for t in toolchains if t.get("tool") == "node"], required=("node",))
    node = preparation.setup(["node"])  # as root, before the restore (`container.tool_phase`)
    script = "\n".join([f"mkdir -p {preparation.T}/bin \"$HOME\"", *chains["lines"],
                        "cd /work || exit 70",
                        *restored["lines"]])
    return [], {"node_restore": {"tools": {"lines": node["lines"], "caps": node["caps"]}, "script": script,
                                 "generate": "\n".join(["cd /work || exit 70", *restored.get("generate", ())]),
                                 "inputs": [f"{preparation.IN}/{name}" for _, _, name in
                                                              (preparation.NODE, *chains["files"])],
                                 "hosts": sorted({*preparation.NODE_REGISTRIES, *restored["hosts"], *chains["hosts"], *hosts})}}


def _volumes(token):
    from daodan.core import container
    if len(token) != 12 or any(c not in "0123456789abcdef" for c in token):
        raise ValueError("invalid Node seed volume token")
    return (container.volume_registry() / f"{token}.json",
            [f"daodan-work-{token}", f"daodan-state-{token}"])


def _split(copy, shared, extra, inputs):
    """Separate the captured checkout and its common inputs from the consumer's helper files."""
    common = {name.strip("/") for name in inputs}
    parents = {p.as_posix() for name in common for p in PurePosixPath(name).parents}
    with tarfile.open(copy, "r") as original, tarfile.open(shared, "w") as seed, tarfile.open(extra, "w") as tools:
        for member in original:
            checkout = member.name == "work" or member.name.startswith("work/")
            if checkout or member.name in common or member.name in parents:
                seed.addfile(member, original.extractfile(member) if member.isfile() else None)
            if not checkout:
                tools.addfile(member, original.extractfile(member) if member.isfile() else None)


def clone(engine, image, project, copy, request, visibility, mounts, limits, timeout, out_dir):
    """Restore into separate engine-managed volumes, then copy them read-only into this consumer's volumes, with
    its helper files: the copy its own preparation still has to take in, none."""
    from daodan.core import container
    from daodan.core import egress
    folder = _session()
    shared, extra = copy.with_name("node.tar"), copy.with_name("inputs.tar")
    _split(copy, shared, extra, request["inputs"])
    with shared.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    identity = json.dumps([str(project), digest, engine.name, engine.argv, image, request, visibility], sort_keys=True)
    key = hashlib.sha256(identity.encode("utf-8")).hexdigest()
    lock = folder / key
    lock.mkdir(exist_ok=True)
    owner = int((folder / "owner").read_text(encoding="ascii"))
    with confinement.project_lock(lock, timeout=timeout):
        names, gaps = _seed(engine, image, request, limits, timeout, out_dir, shared, lock, owner,
                            egress.name(project))
    # Copy work and package caches. Each consumer bootstraps its own adapter and tools at their pinned versions.
    # Its helper files go in with this phase: an engine fills a volume from what is copied in before the start
    # only while the volume is empty, so after the clone they would stay under the mount, unseen.
    copied = container.phase(engine, "clone-node", image=image, network="none",
                             command=["sh", "-ec", "cp -a /seed/work/. /work/; "
                                      "find /seed/state -mindepth 1 -maxdepth 1 ! -name tools ! -name in "
                                      "-exec cp -a -t /daodan/state -- {} +"],
                             env={}, limits=limits, timeout=timeout, copy=extra, outputs=[], out_dir=out_dir,
                              volumes=[*mounts, f"{names[0]}:/seed/work:ro", f"{names[1]}:/seed/state:ro"],
                              flags=(*container.OWN, "--cap-add", "DAC_OVERRIDE", "--cap-add", "FOWNER"))
    container.append_record(out_dir / container.RECORD_NAME, {**copied, "preparation": key})
    if copied.get("outcome") != "exited" or copied.get("exit_code") != 0:
        raise container.Gap(copied.get("cause") or "cannot clone prepared Node volumes", "see clone-node.log")
    return None, gaps  # nothing is left for the consumer's preparation to copy in


def _seed(engine, image, request, limits, timeout, out_dir, shared, lock, owner, project):
    from daodan.core import container
    from daodan.core import egress
    ready = lock / "ready"
    gaps = []
    if ready.exists():
        _, names = _volumes(ready.read_text(encoding="ascii"))
        if all(container.cli(engine, "volume", "inspect", name).returncode == 0 for name in names):
            return names, gaps
        ready.unlink()
    token = uuid.uuid4().hex[:12]
    run = container.running(engine, token)
    entry, names = _volumes(token)
    lease = lock.parent / f"{token}.lease"
    network, proxy = f"daodan-net-{token}", f"daodan-proxy-{token}"
    lease.touch()
    run[1].update(pid=owner, names=list(names))  # a list of its own: what the run creates later is not kept with these
    container.record_volumes(entry, **run[1])
    logged = []  # the proxy whose refusals are still to read

    closed: list[dict] = []  # the connections its proxy had no thread for (`egress.full`)

    def refusals():
        log = container.cli(engine, "logs", logged.pop()).stdout.decode("utf-8", "replace")
        closed.extend(egress.full(log, container.PROXY_PIDS))
        return container.public_requests(egress.refused(log))

    asking: list[container.Asked] = []
    mark = container.HELD.set(run)
    finished = False
    try:
        container.internal_network(engine, network)
        for name in names:
            container.checked(container.cli(engine, "volume", "create", name), "Node seed volume create")
        interactive = egress.answerable()
        container.start_proxy(engine, proxy, network, tuple(request["hosts"]), project,
                              **({"ask": True} if interactive else {}))
        logged.append(proxy)
        if interactive:
            asked = container.Asked(engine, proxy, project)
            asked.start()
            asking.append(asked)
        paused = asking[0].waiting if asking else None
        script = request["script"]  # dotenv_copy masked the checkout before the seed was split
        env = dict(preparation.ENV)
        mounts = [f"{names[0]}:{container.WORKDIR}", f"{names[1]}:{container.STATE}"]
        (out_dir / "node-restore.log").unlink(missing_ok=True)  # the tools, then the restore, write it
        # the copy given to `NOBODY`, Node installed as root without /work, the restore as `NOBODY` (`T3.A.6b`)
        for step in (lambda: container.own(engine, image, shared, mounts, limits, timeout, out_dir, False),
                     lambda: container.tool_phase(engine, image, request["tools"], network, env, mounts[1], limits,
                                                  timeout, out_dir, log="node-restore", paused=paused)):
            made = step()
            container.append_record(out_dir / container.RECORD_NAME, {**made, "preparation": lock.name})
            if made.get("outcome") != "exited" or made.get("exit_code") != 0:
                raise container.Gap(made.get("cause") or f"the {made['phase']} phase of the Node restore failed",
                                     f"see {Path(made['log']).name}" if "log" in made else "analyze again")
        row = container.phase(engine, "node-restore", image=image, network=network, command=["sh", "-ec", script],
                              env=env, limits=limits, timeout=timeout, copy=None, outputs=[], out_dir=out_dir,
                              volumes=mounts, flags=container.RESTORE, log="node-restore", paused=paused)
        container.append_record(out_dir / container.RECORD_NAME, {**row, "preparation": lock.name})
        began = row.get("log")
        if row.get("outcome") == "exited" and row.get("exit_code") == 0 and request.get("generate"):
            # the packages' lifecycle scripts, behind the same proxy (`preparation.rebuild`, `T3.A.6d`)
            row = container.phase(engine, "node-generate", image=image, network=network,
                                  command=["sh", "-c", request["generate"]], env=env, limits=limits,
                                  timeout=timeout, copy=None, outputs=[], out_dir=out_dir, volumes=mounts,
                                  flags=container.RESTORE, log="node-restore", paused=paused)
            container.append_record(out_dir / container.RECORD_NAME, {**row, "preparation": lock.name})
        denied_late: list[dict] = []
        allowed_late = False
        if asking:
            active_ask = asking.pop()
            active_ask.end()
            denied_late, allowed_late = active_ask.settle()
        found_refusals = refusals()
        if denied_late:
            found_refusals = [*found_refusals, *(r for r in denied_late if r not in found_refusals)]
        asked, denied = egress.collect(project, found_refusals)  # before the proxy goes
        # Cut at its limit within an analyzer's time, it leaves the packages it had installed: the phase's own gap says
        # so (`time_limit_reached`), and the analyzer reads the sources with them.
        cut = row.get("outcome") == "timeout" and container.STAGE_TIME.get() is not None
        if not cut and (row.get("outcome") != "exited" or row.get("exit_code") != 0):  # the run says its proxy's gaps
            raise container.Gap(row.get("cause") or "Node dependency preparation failed", "see node-restore.log",
                                 [*denied, *closed, *egress.approval_gap(asked)])
        log = Path(began).read_text(encoding="utf-8", errors="replace")  # the restore's, then the scripts'
        gaps = [*preparation.log_gaps(log), *denied, *closed]
        if allowed_late:
            gaps.append({"kind": "execution_not_repeated", "path": ".", "detail":
                         "a host was approved after the restore had stopped waiting for it; analyze again"})
        if asked and (beside := container.BESIDE.get()):
            beside[3].asked.extend(asked)
        # A partial install, one with unapproved hosts or one whose log cannot be read stays local to this consumer.
        unread = container.WITHHELD in log or container.LOG_CUT.decode() in log
        if not (gaps or asked or cut or unread):
            ready.write_text(token, encoding="ascii")
        finished = True
    finally:
        try:
            if asking:
                asking.pop().end()
            if logged:  # the restore stopped before they were read: its requests still wait for an answer
                try:
                    egress.collect(project, refusals())
                except (OSError, subprocess.TimeoutExpired):
                    pass
        finally:
            container.HELD.reset(mark)
            container.clean_run(engine, run, keep_volumes=names if finished else ())
    return names, gaps
