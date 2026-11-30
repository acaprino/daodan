"""Sandbox driver for `T3.B.24` (`benchmarks/project-image/modal_image.py`).

Runs inside a Modal VM Sandbox with a real Docker daemon (no nested Docker, no `--privileged`).
Measures:
1. Security profile ladder for `moby/buildkit:v0.34.2-rootless` beside Daodan's container, starting from
   `container.UNPRIVILEGED` and relaxing one option at a time until single-UID and multi-UID builds pass.
2. Network isolation probe (`RUN` direct TCP/DNS bypass on `--internal` must fail; `RUN` through Daodan's proxy
   to a denied host must get 403; `RUN` through Daodan's proxy to a canonical registry must succeed).
3. Real image builds (`py-fastapi-compose`, `mix-infra-compose`, `real-bank-of-anthos` frontend,
   `jvm-spring-boot-managed` Compose config check, and `real-svc-voting-app` Compose `build:` services) with
   pinned `docker-compose` (`premap.compose.DOWNLOAD`) and `moby/buildkit:<premap.dockerfile.VERSION>-rootless`,
   recording built yes/no, seconds, peak cgroup memory, base-image weights, loaded image size, canonical hosts,
   asked/approved hosts, and refused hosts.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import uuid
from pathlib import Path

os.environ["PATH"] = "/opt/docker:" + os.environ.get("PATH", "")
sys.path.insert(0, "/daodan")

from daodan.core import container, egress  # noqa: E402
from daodan.core.premap import compose, dockerfile  # noqa: E402

BUILDKIT_IMAGE = f"moby/buildkit:{dockerfile.VERSION}-rootless"
COMPOSE_BIN = "/opt/bin/docker-compose"
DENIED_HOSTS = {"example.com", "icanhazip.com"}
PROXY_TELEMETRY_PATCHES = (
    (
        'return fetch(client, words[0], place.lower(), path, head)',
        'print("@@bench-allow " + json.dumps({"host": "http://" + place.lower(), "port": "80", "canonical": True}), flush=True); return fetch(client, words[0], place.lower(), path, head)',
    ),
    (
        'client.sendall(b"HTTP/1.1 200 Connection established\\r\\n\\r\\n")',
        'print("@@bench-allow " + json.dumps({"host": host.lower(), "port": "443", "canonical": host.lower() in allowed}), flush=True); client.sendall(b"HTTP/1.1 200 Connection established\\r\\n\\r\\n")',
    ),
)
ALLOW_PREFIX = "@@bench-allow "


def _docker(engine: container.Engine, *args: str, timeout: float = 300, stdin=None) -> subprocess.CompletedProcess:
    return container.cli(engine, *args, timeout=timeout, stdin=stdin)


def _proxy_script_with_telemetry() -> str:
    """Daodan's exact `container.PROXY_SCRIPT` with allow-only telemetry lines (zero change to allow/deny rules)."""
    script = container.PROXY_SCRIPT
    for target, replacement in PROXY_TELEMETRY_PATCHES:
        assert target in script, f"PROXY_SCRIPT anchor missing: {target}"
        script = script.replace(target, replacement, 1)
    return script


class BenchProxy:
    """Runs Daodan's proxy container on `network` + default bridge with `DAODAN_ASK`, recording every host."""

    def __init__(self, engine: container.Engine, network: str, denied: set[str] | None = None):
        self.engine = engine
        self.network = network
        self.denied = {h.lower() for h in (denied or DENIED_HOSTS)}
        self.box = f"daodan-bench-proxy-{uuid.uuid4().hex[:10]}"
        self.ip = ""
        self.asked: list[str] = []
        self.approved: list[str] = []
        self.denied_seen: list[str] = []
        self.canonical_used: set[str] = set()
        self.refused: list[dict] = []
        self.full = False
        self._answered: dict[str, str] = {}
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> str:
        script = _proxy_script_with_telemetry()
        source = base64.b64encode(script.encode("utf-8")).decode("ascii")
        container.checked(
            _docker(
                self.engine, "create", "--name", self.box, *container.UNPRIVILEGED,
                "--memory", str(128 * 2**20), "--pids-limit", str(container.PROXY_PIDS),
                "-e", f"DAODAN_ASK={container.ANSWER_DIR}",
                container.PROXY_IMAGE, "python", "-c",
                f"import base64;exec(base64.b64decode('{source}'))",
                str(container.PROXY_PORT), *container.REGISTRIES,
            ),
            "create bench proxy",
        )
        container.checked(
            _docker(self.engine, "network", "connect", "--alias", "proxy", self.network, self.box),
            "connect bench proxy to internal network",
        )
        container.checked(_docker(self.engine, "start", self.box), "start bench proxy")
        for _ in range(50):
            if b"ready" in _docker(self.engine, "logs", self.box, timeout=30).stdout:
                break
            time.sleep(0.2)
        else:
            raise RuntimeError("bench proxy did not start")
        ip_out = container.checked(
            _docker(self.engine, "inspect", "--format",
                    f"{{{{(index .NetworkSettings.Networks \"{self.network}\").IPAddress}}}}", self.box, timeout=30),
            "inspect bench proxy IP",
        )
        self.ip = ip_out.stdout.decode("utf-8", "replace").strip()
        if not self.ip:
            raise RuntimeError("bench proxy has no IP on internal network")
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        return self.ip

    def _answer(self, host: str, decision: str) -> bool:
        with tempfile.TemporaryFile() as handle:
            with tarfile.open(fileobj=handle, mode="w") as bundle:
                folder = tarfile.TarInfo(container.ANSWER_DIR.lstrip("/"))
                folder.type, folder.mode = tarfile.DIRTYPE, 0o755
                bundle.addfile(folder)
                data = decision.encode("ascii")
                entry = tarfile.TarInfo(f"{folder.name}/{hashlib.sha256(host.encode('utf-8')).hexdigest()}")
                entry.size, entry.mode = len(data), 0o644
                bundle.addfile(entry, io.BytesIO(data))
            handle.seek(0)
            return _docker(self.engine, "cp", "-", f"{self.box}:/", stdin=handle, timeout=30).returncode == 0

    def _poll_once(self) -> None:
        raw = _docker(self.engine, "logs", self.box, timeout=30).stdout.decode("utf-8", "replace")
        for row in egress.refused(raw, egress.ASKED):
            host = row["host"].lower()
            if host not in self.asked:
                self.asked.append(host)
            if host not in self._answered:
                decision = "deny" if host in self.denied else "allow"
                if self._answer(host, decision):
                    self._answered[host] = decision
                    if decision == "allow":
                        self.approved.append(host)
                    else:
                        self.denied_seen.append(host)
        for line in raw.splitlines():
            if line.startswith(ALLOW_PREFIX):
                try:
                    item = json.loads(line[len(ALLOW_PREFIX):])
                    if item.get("canonical"):
                        self.canonical_used.add(item["host"])
                except ValueError:
                    pass
            elif line.strip() == "@@daodan-full":
                self.full = True
        self.refused = egress.refused(raw)

    def _loop(self) -> None:
        while not self._stop.wait(0.25):
            try:
                self._poll_once()
            except (OSError, subprocess.SubprocessError):
                pass

    def stop(self) -> dict:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=10)
        try:
            self._poll_once()
        except (OSError, subprocess.SubprocessError):
            pass
        _docker(self.engine, "rm", "-f", self.box, timeout=30)
        return {
            "canonical_used": sorted(self.canonical_used),
            "asked": list(self.asked),
            "approved_non_canonical": list(self.approved),
            "denied": list(self.denied_seen),
            "refused": list(self.refused),
            "proxy_full": self.full,
        }


def _cgroup_memory_peak_mib(full_id: str) -> float | None:
    """Read kernel cgroup v2 `memory.peak` (or v1 `memory.max_usage_in_bytes`) for container `full_id`."""
    root = Path("/sys/fs/cgroup")
    if not full_id or not root.is_dir():
        return None
    for pattern in (f"*{full_id}*/memory.peak", f"*{full_id}*/memory.max_usage_in_bytes"):
        for hit in root.rglob(pattern):
            try:
                raw = hit.read_text(encoding="ascii").strip()
                if raw.isdigit():
                    return round(int(raw) / (1024 * 1024), 2)
            except OSError:
                pass
    return None


def _parse_mem_mib(text: str) -> float:
    """Parse docker stats memory token like '123.4MiB / 4GiB' -> MiB."""
    head = text.split("/", 1)[0].strip()
    found = re.fullmatch(r"([0-9.]+)\s*([KMGTP]?i?B)", head, re.I)
    if not found:
        return 0.0
    value, unit = float(found.group(1)), found.group(2).lower()
    scale = {
        "b": 1 / (1024 * 1024),
        "kb": 1000 / (1024 * 1024),
        "kib": 1 / 1024,
        "mb": (1000 * 1000) / (1024 * 1024),
        "mib": 1.0,
        "gb": (1000**3) / (1024 * 1024),
        "gib": 1024.0,
    }
    return round(value * scale.get(unit, 0.0), 2)


def _tar_folder(folder: Path, prefix: str = "work"):
    """Pack `folder` into a temporary tar file under `prefix/` with world-readable modes for `NOBODY`."""
    buf = tempfile.TemporaryFile()
    with tarfile.open(fileobj=buf, mode="w") as bundle:
        root_info = tarfile.TarInfo(prefix)
        root_info.type, root_info.mode = tarfile.DIRTYPE, 0o755
        bundle.addfile(root_info)
        for top, dirs, files in os.walk(folder):
            dirs[:] = sorted(d for d in dirs if d not in (".git", "node_modules", "__pycache__"))
            rel_top = Path(top).relative_to(folder).as_posix()
            for name in dirs:
                rel = f"{rel_top}/{name}" if rel_top != "." else name
                info = tarfile.TarInfo(f"{prefix}/{rel}")
                info.type, info.mode = tarfile.DIRTYPE, 0o755
                bundle.addfile(info)
            for name in sorted(files):
                if name == "expected.json":
                    continue
                path = Path(top) / name
                rel = f"{rel_top}/{name}" if rel_top != "." else name
                if path.is_symlink():
                    info = tarfile.TarInfo(f"{prefix}/{rel}")
                    info.type, info.linkname = tarfile.SYMTYPE, os.readlink(path)
                    bundle.addfile(info)
                elif path.is_file():
                    data = path.read_bytes()
                    info = tarfile.TarInfo(f"{prefix}/{rel}")
                    st_mode = path.stat().st_mode & 0o777
                    info.mode = st_mode | 0o444
                    info.size = len(data)
                    bundle.addfile(info, io.BytesIO(data))
    buf.seek(0)
    return buf


class BuildkitSidecar:
    """Runs `moby/buildkit:v0.34.2-rootless` in its own container on Daodan's `--internal` network."""

    def __init__(self, engine: container.Engine, network: str, proxy_ip: str, flags: list[str],
                 extra_env: dict[str, str] | None = None, daemon_args: list[str] | None = None,
                 memory: int = 4 * 2**30, pids: int = 1024):
        self.engine = engine
        self.network = network
        self.proxy_ip = proxy_ip
        self.flags = list(flags)
        self.extra_env = dict(extra_env or {})
        self.daemon_args = list(daemon_args or ["--oci-worker-no-process-sandbox"])
        self.memory = memory
        self.pids = pids
        self.box = f"daodan-bkd-{uuid.uuid4().hex[:10]}"
        self.ip = ""
        self.full_id = ""
        self.stats_peak_mib = 0.0
        self.cgroup_peak_mib: float | None = None
        self._stop_stats = threading.Event()
        self._stats_thread: threading.Thread | None = None

    def start(self) -> tuple[bool, str]:
        proxy_url = f"http://{self.proxy_ip}:{container.PROXY_PORT}"
        env = {
            "HTTP_PROXY": proxy_url,
            "HTTPS_PROXY": proxy_url,
            "http_proxy": proxy_url,
            "https_proxy": proxy_url,
            "NO_PROXY": "localhost,127.0.0.1",
            "no_proxy": "localhost,127.0.0.1",
            **self.extra_env,
        }
        cmd = [
            "create", "--name", self.box,
            *self.flags,
            "--network", self.network,
            "--memory", str(self.memory),
            "--memory-swap", str(self.memory),
            "--pids-limit", str(self.pids),
            *(word for k, v in env.items() for word in ("-e", f"{k}={v}")),
            BUILDKIT_IMAGE,
            "--addr", "tcp://0.0.0.0:1234",
            *self.daemon_args,
        ]
        created = _docker(self.engine, *cmd, timeout=60)
        if created.returncode != 0:
            err = (created.stderr + created.stdout).decode("utf-8", "replace").strip()
            return False, f"create failed: {err[-600:]}"
        self.full_id = created.stdout.decode("utf-8", "replace").strip()
        started = _docker(self.engine, "start", self.box, timeout=60)
        if started.returncode != 0:
            err = (started.stderr + started.stdout).decode("utf-8", "replace").strip()
            return False, f"start failed: {err[-600:]}"
        for _ in range(40):
            state = _docker(self.engine, "inspect", "--format", "{{.State.Status}}", self.box, timeout=20).stdout.decode().strip()
            logs = _docker(self.engine, "logs", self.box, timeout=20)
            combined = (logs.stdout + logs.stderr).decode("utf-8", "replace")
            if state != "running":
                return False, f"daemon exited ({state}): {combined.strip()[-800:]}"
            if "running server on" in combined or "listening on" in combined or "[::]:1234" in combined or "0.0.0.0:1234" in combined:
                break
            time.sleep(0.25)
        else:
            logs = _docker(self.engine, "logs", self.box, timeout=20)
            combined = (logs.stdout + logs.stderr).decode("utf-8", "replace")
            return False, f"daemon did not become ready: {combined.strip()[-800:]}"
        ip_out = _docker(
            self.engine, "inspect", "--format",
            f"{{{{(index .NetworkSettings.Networks \"{self.network}\").IPAddress}}}}",
            self.box, timeout=20,
        )
        self.ip = ip_out.stdout.decode("utf-8", "replace").strip()
        if not self.ip:
            return False, "buildkitd has no IP on internal network"
        self._stats_thread = threading.Thread(target=self._poll_stats, daemon=True)
        self._stats_thread.start()
        return True, ""

    def _poll_stats(self) -> None:
        while not self._stop_stats.wait(0.5):
            try:
                out = _docker(self.engine, "stats", "--no-stream", "--format", "{{.MemUsage}}", self.box, timeout=10)
                if out.returncode == 0:
                    mib = _parse_mem_mib(out.stdout.decode("utf-8", "replace").strip())
                    if mib > self.stats_peak_mib:
                        self.stats_peak_mib = mib
            except (OSError, subprocess.SubprocessError):
                pass

    def du_summary(self) -> dict:
        """Query `buildctl du --verbose` from an unprivileged client container on `self.network`."""
        res = _docker(
            self.engine, "run", "--rm", *container.UNPRIVILEGED,
            "--network", self.network, "--entrypoint", "/usr/bin/buildctl",
            "-e", "HTTP_PROXY=", "-e", "HTTPS_PROXY=", "-e", "http_proxy=", "-e", "https_proxy=",
            BUILDKIT_IMAGE, "--addr", f"tcp://{self.ip}:1234", "du", "--verbose",
            timeout=60,
        )
        text = res.stdout.decode("utf-8", "replace")
        total = ""
        records = []
        current: dict[str, str] = {}
        for line in text.splitlines():
            if line.startswith("Total:"):
                total = line.split(":", 1)[1].strip()
            elif line.startswith("ID:"):
                if current:
                    records.append(current)
                current = {"id": line.split(":", 1)[1].strip()}
            elif ":" in line and current:
                k, v = line.split(":", 1)
                current[k.strip().lower()] = v.strip()
        if current:
            records.append(current)
        pulled = [r for r in records if r.get("description", "").startswith("pulled from")]
        return {"total": total, "record_count": len(records), "pulled": pulled, "raw_tail": text[-1500:]}

    def stop(self) -> dict:
        self._stop_stats.set()
        if self._stats_thread is not None:
            self._stats_thread.join(timeout=10)
        self.cgroup_peak_mib = _cgroup_memory_peak_mib(self.full_id)
        logs = _docker(self.engine, "logs", "--tail", "40", self.box, timeout=20)
        tail = (logs.stdout + logs.stderr).decode("utf-8", "replace").strip()[-1000:]
        _docker(self.engine, "rm", "-f", self.box, timeout=30)
        return {
            "stats_peak_mib": self.stats_peak_mib,
            "cgroup_peak_mib": self.cgroup_peak_mib,
            "peak_mib": self.cgroup_peak_mib if self.cgroup_peak_mib is not None else self.stats_peak_mib,
            "daemon_log_tail": tail,
        }


def _parse_build_log(stderr_text: str) -> dict:
    """Extract pulled base images and compressed transfer bytes reported in BuildKit plain progress."""
    bases = sorted(set(re.findall(r"\[internal\] load metadata for (\S+)", stderr_text)))
    # BuildKit lines like: `#5 sha256:... 12.34MB / 12.34MB 0.5s done` or `1.23kB / 1.23kB`
    blobs: dict[str, float] = {}
    units = {"b": 1 / (1024 * 1024), "kb": 1000 / (1024 * 1024), "kib": 1 / 1024,
             "mb": (1000 * 1000) / (1024 * 1024), "mib": 1.0,
             "gb": (1000**3) / (1024 * 1024), "gib": 1024.0}
    for digest, num, unit in re.findall(r"(sha256:[0-9a-f]{12,64})\s+[0-9.]+\s*[KMG]?i?B\s*/\s*([0-9.]+)\s*([KMG]?i?B)\s+[0-9.]+s\s+done", stderr_text, re.I):
        blobs[digest] = max(blobs.get(digest, 0.0), float(num) * units.get(unit.lower(), 0.0))
    return {
        "base_references": bases,
        "downloaded_blobs": len(blobs),
        "downloaded_mib": round(sum(blobs.values()), 2),
    }


def _build_and_load(engine: container.Engine, bk: BuildkitSidecar, network: str, proxy_ip: str,
                    project_dir: Path, context_rel: str, dockerfile_rel: str, tag: str,
                    target: str = "", build_args: dict[str, str] | None = None,
                    timeout: float = 900) -> dict:
    """Run `buildctl` inside an `UNPRIVILEGED` container on `network`, piping Docker tar straight to `docker load`."""
    client = f"daodan-bctl-{uuid.uuid4().hex[:10]}"
    proxy_url = f"http://{proxy_ip}:{container.PROXY_PORT}"
    df_posix = dockerfile_rel.replace("\\", "/")
    df_dir = os.path.dirname(df_posix) or "."
    df_name = os.path.basename(df_posix)
    ctx_posix = context_rel.replace("\\", "/") or "."
    ctx_path = "/work" if ctx_posix in (".", "") else f"/work/{ctx_posix.strip('/')}"
    df_path = "/work" if df_dir in (".", "") else f"/work/{df_dir.strip('/')}"

    bctl_args = [
        "--addr", f"tcp://{bk.ip}:1234",
        "build",
        "--progress=plain",
        "--frontend", "dockerfile.v0",
        "--local", f"context={ctx_path}",
        "--local", f"dockerfile={df_path}",
        "--opt", f"filename={df_name}",
        "--opt", f"build-arg:HTTP_PROXY={proxy_url}",
        "--opt", f"build-arg:HTTPS_PROXY={proxy_url}",
        "--opt", f"build-arg:http_proxy={proxy_url}",
        "--opt", f"build-arg:https_proxy={proxy_url}",
        "--opt", "build-arg:NO_PROXY=localhost,127.0.0.1",
        "--opt", "build-arg:no_proxy=localhost,127.0.0.1",
    ]
    if target:
        bctl_args += ["--opt", f"target={target}"]
    for k, v in (build_args or {}).items():
        bctl_args += ["--opt", f"build-arg:{k}={v}"]
    bctl_args += ["--output", f"type=docker,name={tag}"]

    t0 = time.monotonic()
    stderr_chunks: list[bytes] = []
    load_out = b""
    load_err = b""
    build_code = -1
    load_code = -1
    try:
        container.checked(
            _docker(
                engine, "create", "--name", client, *container.UNPRIVILEGED,
                "--network", network, "--entrypoint", "/usr/bin/buildctl",
                "-e", "HOME=/tmp",
                "-e", f"HTTP_PROXY={proxy_url}", "-e", f"HTTPS_PROXY={proxy_url}",
                "-e", f"http_proxy={proxy_url}", "-e", f"https_proxy={proxy_url}",
                "-e", f"NO_PROXY=localhost,127.0.0.1,{bk.ip}",
                "-e", f"no_proxy=localhost,127.0.0.1,{bk.ip}",
                BUILDKIT_IMAGE, *bctl_args,
                timeout=60,
            ),
            "create buildctl client",
        )
        with _tar_folder(project_dir, prefix="work") as tar_buf:
            container.checked(_docker(engine, "cp", "-", f"{client}:/", stdin=tar_buf, timeout=120), "cp project into buildctl client")

        bctl_proc = subprocess.Popen(
            [*engine.argv, "start", "-a", client],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        load_proc = subprocess.Popen(
            [*engine.argv, "load"],
            stdin=bctl_proc.stdout, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        assert bctl_proc.stdout is not None
        bctl_proc.stdout.close()

        def _drain_stderr():
            assert bctl_proc.stderr is not None
            for chunk in iter(lambda: bctl_proc.stderr.read(65536), b""):
                stderr_chunks.append(chunk)

        t_err = threading.Thread(target=_drain_stderr, daemon=True)
        t_err.start()
        try:
            load_out, load_err = load_proc.communicate(timeout=timeout)
            build_code = bctl_proc.wait(timeout=60)
        except subprocess.TimeoutExpired:
            bctl_proc.kill()
            load_proc.kill()
            bctl_proc.wait()
            load_proc.wait()
            stderr_chunks.append(b"\n[timeout]\n")
        t_err.join(timeout=10)
        load_code = load_proc.returncode if load_proc.returncode is not None else -1
    finally:
        _docker(engine, "rm", "-f", client, timeout=30)

    duration = round(time.monotonic() - t0, 2)
    stderr_text = b"".join(stderr_chunks).decode("utf-8", "replace")
    loaded = {}
    if build_code == 0 and load_code == 0:
        insp = _docker(engine, "image", "inspect", tag, timeout=30)
        if insp.returncode == 0:
            info = json.loads(insp.stdout.decode("utf-8", "replace"))[0]
            loaded = {
                "id": info.get("Id", "")[:24],
                "size_mib": round((info.get("Size") or 0) / (1024 * 1024), 2),
                "exposed_ports": sorted((info.get("Config", {}).get("ExposedPorts") or {}).keys()),
                "cmd": info.get("Config", {}).get("Cmd"),
                "entrypoint": info.get("Config", {}).get("Entrypoint"),
                "user": info.get("Config", {}).get("User") or "",
            }
    log_stats = _parse_build_log(stderr_text)
    error_lines = [line for line in stderr_text.splitlines() if "ERROR:" in line or "error:" in line.lower()]
    return {
        "built": bool(build_code == 0 and load_code == 0 and loaded),
        "build_code": build_code,
        "load_code": load_code,
        "duration_seconds": duration,
        "loaded_image": loaded,
        "load_stdout": load_out.decode("utf-8", "replace").strip()[:300],
        "load_stderr": load_err.decode("utf-8", "replace").strip()[:300],
        "error_tail": "\n".join(error_lines[-6:]) if error_lines else stderr_text.strip()[-800:] if build_code != 0 else "",
        **log_stats,
    }


def _resolve_compose(project_dir: Path, compose_rel: str) -> dict:
    """Run pinned `docker-compose config --format json` (no network needed) and extract `build:` services."""
    res = subprocess.run(
        [COMPOSE_BIN, "-f", str(project_dir / compose_rel), "config", "--format", "json"],
        cwd=str(project_dir), capture_output=True, text=True, timeout=60,
        env={"PATH": "/usr/bin:/bin", "HOME": "/tmp"},
    )
    if res.returncode != 0:
        return {"ok": False, "error": (res.stderr or res.stdout).strip()[-600:], "services": [], "build_services": []}
    doc = json.loads(res.stdout)
    services = doc.get("services") or {}
    builds = []
    for name, svc in sorted(services.items()):
        b = svc.get("build")
        if not b:
            continue
        ctx = b.get("context") or str(project_dir)
        try:
            ctx_rel = Path(ctx).resolve().relative_to(project_dir.resolve()).as_posix()
        except ValueError:
            ctx_rel = "."
        df = b.get("dockerfile") or "Dockerfile"
        df_rel = df if ctx_rel in (".", "") else f"{ctx_rel}/{df}"
        builds.append({
            "service": name,
            "context": ctx_rel,
            "dockerfile": df_rel,
            "target": b.get("target") or "",
            "args": {k: str(v) for k, v in (b.get("args") or {}).items() if v is not None},
            "ports": svc.get("ports") or [],
        })
    return {"ok": True, "services": sorted(services.keys()), "build_services": builds}


def _make_probe_dirs(root: Path) -> dict[str, Path]:
    """Create tiny synthetic Dockerfiles for the security ladder and network isolation probe."""
    out = {}
    single = root / "probe-single-uid"
    single.mkdir(parents=True, exist_ok=True)
    (single / "Dockerfile").write_text("FROM alpine:3.21\nRUN echo ok > /probe.txt\nCMD [\"cat\", \"/probe.txt\"]\n", encoding="utf-8")
    out["single_uid"] = single

    multi = root / "probe-multi-uid"
    multi.mkdir(parents=True, exist_ok=True)
    (multi / "Dockerfile").write_text(
        "FROM debian:bookworm-slim\n"
        "RUN id && chown nobody:nogroup /tmp && su -s /bin/sh nobody -c 'id'\n"
        "USER nobody\n"
        "CMD [\"id\"]\n",
        encoding="utf-8",
    )
    out["multi_uid"] = multi

    egress_dir = root / "probe-egress"
    egress_dir.mkdir(parents=True, exist_ok=True)
    (egress_dir / "Dockerfile.direct-tcp").write_text(
        "FROM python:3.12-slim\n"
        "RUN env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy "
        "python3 -c \"import socket; s=socket.create_connection(('1.1.1.1', 443), 5); s.close()\"\n",
        encoding="utf-8",
    )
    (egress_dir / "Dockerfile.direct-dns").write_text(
        "FROM python:3.12-slim\n"
        "RUN env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy "
        "python3 -c \"import socket; print(socket.getaddrinfo('example.com', 443))\"\n",
        encoding="utf-8",
    )
    (egress_dir / "Dockerfile.proxy-denied").write_text(
        "FROM python:3.12-slim\n"
        "RUN python3 -c \"import urllib.request; urllib.request.urlopen('https://example.com', timeout=10)\"\n",
        encoding="utf-8",
    )
    (egress_dir / "Dockerfile.proxy-canonical").write_text(
        "FROM python:3.12-slim\n"
        "RUN python3 -c \"import urllib.request; r=urllib.request.urlopen('https://pypi.org/simple/', timeout=15); print(r.status); assert r.status==200\"\n",
        encoding="utf-8",
    )
    out["egress"] = egress_dir
    return out


def _run_security_ladder(engine: container.Engine, probes: dict[str, Path]) -> tuple[list[dict], dict | None]:
    """Test progressive security profiles from strict `container.UNPRIVILEGED` outward (never `--privileged`)."""
    profiles = [
        {
            "name": "unprivileged",
            "flags": list(container.UNPRIVILEGED),
            "extra_env": {"HOME": "/tmp/bk", "TMPDIR": "/tmp/bk", "XDG_RUNTIME_DIR": "/tmp/bk/run"},
            "daemon_args": ["--root", "/tmp/bk/state", "--oci-worker-no-process-sandbox"],
            "extra_over_unprivileged": ["--oci-worker-no-process-sandbox (argomento di buildkitd)"],
        },
        {
            "name": "user1000-nnp",
            "flags": ["--cap-drop", "ALL", "--user", "1000:1000", "--security-opt", "no-new-privileges"],
            "extra_env": {},
            "daemon_args": ["--oci-worker-no-process-sandbox"],
            "extra_over_unprivileged": ["--user 1000:1000 (al posto di 65532:65532)", "--oci-worker-no-process-sandbox"],
        },
        {
            "name": "user1000-nnp-seccomp",
            "flags": ["--cap-drop", "ALL", "--user", "1000:1000", "--security-opt", "no-new-privileges",
                      "--security-opt", "seccomp=unconfined"],
            "extra_env": {},
            "daemon_args": ["--oci-worker-no-process-sandbox"],
            "extra_over_unprivileged": ["--user 1000:1000", "--security-opt seccomp=unconfined", "--oci-worker-no-process-sandbox"],
        },
        {
            "name": "user1000-nnp-setuid-seccomp-apparmor",
            "flags": ["--cap-drop", "ALL", "--cap-add", "SETUID", "--cap-add", "SETGID",
                      "--user", "1000:1000", "--security-opt", "no-new-privileges",
                      "--security-opt", "seccomp=unconfined", "--security-opt", "apparmor=unconfined"],
            "extra_env": {},
            "daemon_args": ["--oci-worker-no-process-sandbox"],
            "extra_over_unprivileged": [
                "--user 1000:1000", "--cap-add SETUID --cap-add SETGID (nel bounding set per newuidmap/newgidmap)",
                "--security-opt seccomp=unconfined", "--security-opt apparmor=unconfined",
                "--oci-worker-no-process-sandbox",
            ],
        },
        {
            "name": "user1000-setuid-seccomp",
            "flags": ["--cap-drop", "ALL", "--cap-add", "SETUID", "--cap-add", "SETGID",
                      "--user", "1000:1000", "--security-opt", "seccomp=unconfined"],
            "extra_env": {},
            "daemon_args": ["--oci-worker-no-process-sandbox"],
            "extra_over_unprivileged": [
                "--user 1000:1000 (al posto di 65532:65532)",
                "--cap-add SETUID --cap-add SETGID (nel bounding set per le file-cap di newuidmap/newgidmap; CapEff=0)",
                "senza --security-opt no-new-privileges (per le file-cap di newuidmap/newgidmap)",
                "--security-opt seccomp=unconfined (per unshare(CLONE_NEWUSER) di rootlesskit)",
                "--oci-worker-no-process-sandbox",
            ],
        },
        {
            "name": "user1000-setuid-seccomp-apparmor",
            "flags": ["--cap-drop", "ALL", "--cap-add", "SETUID", "--cap-add", "SETGID",
                      "--user", "1000:1000", "--security-opt", "seccomp=unconfined",
                      "--security-opt", "apparmor=unconfined"],
            "extra_env": {},
            "daemon_args": ["--oci-worker-no-process-sandbox"],
            "extra_over_unprivileged": [
                "--user 1000:1000",
                "--cap-add SETUID --cap-add SETGID",
                "senza --security-opt no-new-privileges",
                "--security-opt seccomp=unconfined",
                "--security-opt apparmor=unconfined",
                "--oci-worker-no-process-sandbox",
            ],
        },
        {
            "name": "user1000-setuid-seccomp-apparmor-syspaths",
            "flags": ["--cap-drop", "ALL", "--cap-add", "SETUID", "--cap-add", "SETGID",
                      "--user", "1000:1000", "--security-opt", "seccomp=unconfined",
                      "--security-opt", "apparmor=unconfined", "--security-opt", "systempaths=unconfined"],
            "extra_env": {},
            "daemon_args": ["--oci-worker-no-process-sandbox"],
            "extra_over_unprivileged": [
                "--user 1000:1000",
                "--cap-add SETUID --cap-add SETGID",
                "senza --security-opt no-new-privileges",
                "--security-opt seccomp=unconfined",
                "--security-opt apparmor=unconfined",
                "--security-opt systempaths=unconfined",
                "--oci-worker-no-process-sandbox",
            ],
        },
    ]

    results = []
    chosen = None
    for spec in profiles:
        print(f"[ladder] testing {spec['name']} ...", flush=True)
        net = f"daodan-bk-ladder-{uuid.uuid4().hex[:8]}"
        net_gaps = container.internal_network(engine, net)
        proxy = BenchProxy(engine, net)
        row = {
            "name": spec["name"],
            "flags": spec["flags"],
            "daemon_args": spec["daemon_args"],
            "extra_over_unprivileged": spec["extra_over_unprivileged"],
            "network_gaps": net_gaps,
            "daemon_started": False,
            "daemon_error": "",
            "single_uid_built": False,
            "single_uid_error": "",
            "multi_uid_built": False,
            "multi_uid_error": "",
        }
        try:
            proxy_ip = proxy.start()
            bk = BuildkitSidecar(engine, net, proxy_ip, spec["flags"], spec["extra_env"], spec["daemon_args"])
            ok, err = bk.start()
            row["daemon_started"] = ok
            row["daemon_error"] = err
            try:
                if ok:
                    r1 = _build_and_load(engine, bk, net, proxy_ip, probes["single_uid"], ".", "Dockerfile",
                                         f"bench-ladder-single:{spec['name']}", timeout=240)
                    row["single_uid_built"] = r1["built"]
                    row["single_uid_error"] = r1["error_tail"]
                    r2 = _build_and_load(engine, bk, net, proxy_ip, probes["multi_uid"], ".", "Dockerfile",
                                         f"bench-ladder-multi:{spec['name']}", timeout=240)
                    row["multi_uid_built"] = r2["built"]
                    row["multi_uid_error"] = r2["error_tail"]
                    _docker(engine, "image", "rm", "-f", f"bench-ladder-single:{spec['name']}",
                            f"bench-ladder-multi:{spec['name']}", timeout=30)
            finally:
                bk.stop()
        finally:
            row["proxy"] = proxy.stop()
            _docker(engine, "network", "rm", net, timeout=30)
        print(f"[ladder] {spec['name']}: daemon={row['daemon_started']} single={row['single_uid_built']} multi={row['multi_uid_built']}", flush=True)
        results.append(row)
        if chosen is None and row["daemon_started"] and row["single_uid_built"] and row["multi_uid_built"]:
            chosen = spec
            break
    return results, chosen


def _run_egress_probe(engine: container.Engine, profile: dict, egress_dir: Path) -> dict:
    """Verify `RUN` traffic cannot escape `--internal` and obeys Daodan's proxy allow/deny rules."""
    net = f"daodan-bk-egress-{uuid.uuid4().hex[:8]}"
    container.internal_network(engine, net)
    proxy = BenchProxy(engine, net, denied=DENIED_HOSTS)
    checks = {}
    try:
        proxy_ip = proxy.start()
        bk = BuildkitSidecar(engine, net, proxy_ip, profile["flags"], profile["extra_env"], profile["daemon_args"])
        ok, err = bk.start()
        if not ok:
            return {"ok": False, "error": err}
        try:
            for key, df, expect_built in (
                ("direct_tcp_blocked", "Dockerfile.direct-tcp", False),
                ("direct_dns_blocked", "Dockerfile.direct-dns", False),
                ("proxy_denied_host_403", "Dockerfile.proxy-denied", False),
                ("proxy_canonical_allowed", "Dockerfile.proxy-canonical", True),
            ):
                tag = f"bench-egress:{key}"
                res = _build_and_load(engine, bk, net, proxy_ip, egress_dir, ".", df, tag, timeout=180)
                _docker(engine, "image", "rm", "-f", tag, timeout=30)
                checks[key] = {
                    "passed": res["built"] == expect_built,
                    "built": res["built"],
                    "expected_built": expect_built,
                    "duration_seconds": res["duration_seconds"],
                    "error_tail": res["error_tail"],
                }
        finally:
            bk.stop()
    finally:
        proxy_summary = proxy.stop()
        _docker(engine, "network", "rm", net, timeout=30)
    refused_hosts = {r.get("host", "").lower() for r in proxy_summary["refused"]}
    checks["proxy_denied_host_403"]["refused_recorded"] = "example.com" in refused_hosts
    checks["proxy_denied_host_403"]["passed"] = (
        checks["proxy_denied_host_403"]["passed"] and ("example.com" in refused_hosts)
    )
    return {
        "ok": all(item["passed"] for item in checks.values()),
        "checks": checks,
        "proxy": proxy_summary,
    }


def _run_isolated_build(engine: container.Engine, profile: dict, name: str, project_dir: Path,
                        context_rel: str, dockerfile_rel: str, tag: str, target: str = "",
                        build_args: dict[str, str] | None = None, timeout: float = 900) -> dict:
    """Run one target in a fresh `--internal` network + fresh proxy + fresh `buildkitd` container."""
    print(f"[build] {name} ({dockerfile_rel}, ctx={context_rel}, target={target or '-'}) ...", flush=True)
    net = f"daodan-bk-run-{uuid.uuid4().hex[:8]}"
    net_gaps = container.internal_network(engine, net)
    proxy = BenchProxy(engine, net)
    t_all = time.monotonic()
    try:
        proxy_ip = proxy.start()
        bk = BuildkitSidecar(engine, net, proxy_ip, profile["flags"], profile["extra_env"], profile["daemon_args"])
        ok, err = bk.start()
        if not ok:
            return {"name": name, "built": False, "daemon_error": err}
        try:
            result = _build_and_load(engine, bk, net, proxy_ip, project_dir, context_rel, dockerfile_rel,
                                     tag, target=target, build_args=build_args, timeout=timeout)
            du = bk.du_summary()
        finally:
            mem = bk.stop()
    finally:
        proxy_summary = proxy.stop()
        _docker(engine, "network", "rm", net, timeout=30)
        _docker(engine, "image", "rm", "-f", tag, timeout=30)
    row = {
        "name": name,
        "dockerfile": dockerfile_rel,
        "context": context_rel,
        "target": target,
        "profile": profile["name"],
        "network_gaps": net_gaps,
        "total_seconds": round(time.monotonic() - t_all, 2),
        **result,
        "memory": mem,
        "buildkit_du": du,
        "proxy": proxy_summary,
    }
    print(f"[build] {name}: built={row['built']} {row['duration_seconds']}s peak={mem['peak_mib']}MiB "
          f"img={row['loaded_image'].get('size_mib', 0)}MiB dl={row['downloaded_mib']}MiB "
          f"asked={proxy_summary['asked']} canonical={proxy_summary['canonical_used']}", flush=True)
    return row


def _clone_real(source_json: Path, dest: Path) -> dict:
    spec = json.loads(source_json.read_text(encoding="utf-8"))
    dest.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", str(dest)], check=True)
    subprocess.run(["git", "-C", str(dest), "remote", "add", "origin", spec["repo"]], check=True)
    subprocess.run(["git", "-C", str(dest), "fetch", "--depth", "1", "origin", spec["commit"]], check=True, timeout=300)
    subprocess.run(["git", "-C", str(dest), "checkout", "-q", "FETCH_HEAD"], check=True)
    return spec


def main() -> None:
    engine = container.find_engine()
    docker_version = _docker(engine, "version", "--format", "{{.Server.Version}} (API {{.Server.APIVersion}})", timeout=30).stdout.decode().strip()
    aa_path = Path("/sys/module/apparmor/parameters/enabled")
    apparmor_enabled = aa_path.is_file() and aa_path.read_text(encoding="ascii", errors="replace").strip().upper() == "Y"

    # Verify pinned docker-compose sha256
    compose_sha = hashlib.sha256(Path(COMPOSE_BIN).read_bytes()).hexdigest()
    assert compose_sha == compose.DOWNLOAD[1], f"compose sha mismatch: {compose_sha} != {compose.DOWNLOAD[1]}"
    compose_ver = subprocess.run([COMPOSE_BIN, "version"], capture_output=True, text=True, timeout=30).stdout.strip()

    # Pull BuildKit & proxy images once before timed builds
    t_pull = time.monotonic()
    container.checked(_docker(engine, "pull", BUILDKIT_IMAGE, timeout=300), "pull buildkit")
    container.checked(_docker(engine, "pull", container.PROXY_IMAGE, timeout=300), "pull proxy")
    bk_inspect = json.loads(_docker(engine, "image", "inspect", BUILDKIT_IMAGE, timeout=30).stdout.decode())[0]
    bk_meta = {
        "image": BUILDKIT_IMAGE,
        "repo_digests": bk_inspect.get("RepoDigests") or [],
        "size_mib": round((bk_inspect.get("Size") or 0) / (1024 * 1024), 2),
        "entrypoint": bk_inspect.get("Config", {}).get("Entrypoint"),
        "user": bk_inspect.get("Config", {}).get("User"),
        "pull_seconds": round(time.monotonic() - t_pull, 2),
    }
    print(f"[env] docker={docker_version} compose={compose_ver} buildkit={bk_meta['size_mib']}MiB {bk_meta['repo_digests']}", flush=True)

    # Clone real repos
    clones_root = Path("/tmp/clones")
    boa_dir = clones_root / "real-bank-of-anthos"
    boa_spec = _clone_real(Path("/work/fixtures/real-bank-of-anthos/source.json"), boa_dir)
    voting_dir = clones_root / "real-svc-voting-app"
    voting_spec = _clone_real(Path("/work/fixtures/real-svc-voting-app/source.json"), voting_dir)

    probes = _make_probe_dirs(Path("/tmp/probes"))
    ladder, chosen = _run_security_ladder(engine, probes)
    if chosen is None:
        result = {
            "docker": docker_version,
            "compose": {"version": compose_ver, "sha256": compose_sha},
            "buildkit": bk_meta,
            "security_ladder": ladder,
            "chosen_profile": None,
            "error": "no unprivileged/rootless profile passed both single-uid and multi-uid probes",
        }
        print("RESULT " + json.dumps(result), flush=True)
        return

    egress_probe = _run_egress_probe(engine, chosen, probes["egress"])
    print(f"[egress] ok={egress_probe['ok']} checks={ {k: v['passed'] for k, v in egress_probe['checks'].items()} }", flush=True)

    # Resolve Compose files with pinned docker-compose binary
    fixtures = Path("/work/fixtures")
    compose_checks = {
        "mix-infra-compose": _resolve_compose(fixtures / "mix-infra-compose", "docker-compose.yml"),
        "py-fastapi-compose": _resolve_compose(fixtures / "py-fastapi-compose", "docker-compose.yml"),
        "jvm-spring-boot-managed": _resolve_compose(fixtures / "jvm-spring-boot-managed", "compose.yaml"),
        "real-svc-voting-app": _resolve_compose(voting_dir, "docker-compose.yml"),
    }
    print("[compose] build services:", {k: [s["service"] for s in v["build_services"]] for k, v in compose_checks.items()}, flush=True)

    # Project builds (fresh buildkitd + proxy each)
    builds = []
    # 1. py-fastapi-compose (Dockerfile & Compose service `api`)
    builds.append(_run_isolated_build(
        engine, chosen, "py-fastapi-compose (Dockerfile / compose:api)",
        fixtures / "py-fastapi-compose", ".", "Dockerfile", "bench-py-fastapi:latest",
    ))

    # 2. mix-infra-compose (2-stage Dockerfile, target=runtime as declared by compose api/worker — untouched fixture)
    builds.append(_run_isolated_build(
        engine, chosen, "mix-infra-compose (2-stage Dockerfile, target=runtime, as-is)",
        fixtures / "mix-infra-compose", ".", "Dockerfile", "bench-mix-infra:latest", target="runtime",
    ))

    # 3. real-bank-of-anthos (src/frontend/Dockerfile)
    boa_df = (boa_dir / "src/frontend/Dockerfile").read_text(encoding="utf-8", errors="replace")
    builds.append({
        **_run_isolated_build(
            engine, chosen, "real-bank-of-anthos (src/frontend/Dockerfile)",
            boa_dir, "src/frontend", "src/frontend/Dockerfile", "bench-boa-frontend:latest",
        ),
        "source": boa_spec,
        "dockerfile_lines": len(boa_df.splitlines()),
    })

    # 4. real-svc-voting-app Compose `build:` services resolved by pinned docker-compose
    for svc in compose_checks["real-svc-voting-app"]["build_services"]:
        if svc["service"] in ("vote", "result", "worker"):
            builds.append(_run_isolated_build(
                engine, chosen,
                f"real-svc-voting-app (compose:{svc['service']}, target={svc['target'] or 'default'})",
                voting_dir, svc["context"], svc["dockerfile"],
                f"bench-voting-{svc['service']}:latest",
                target=svc["target"], build_args=svc["args"],
            ))

    result = {
        "docker": docker_version,
        "apparmor_enabled_in_sandbox": apparmor_enabled,
        "compose": {"version": compose_ver, "sha256": compose_sha},
        "buildkit": bk_meta,
        "security_ladder": ladder,
        "chosen_profile": {
            "name": chosen["name"],
            "flags": chosen["flags"],
            "daemon_args": chosen["daemon_args"],
            "extra_over_unprivileged": chosen["extra_over_unprivileged"],
        },
        "egress_probe": egress_probe,
        "compose_resolution": compose_checks,
        "builds": builds,
    }
    print("RESULT " + json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
