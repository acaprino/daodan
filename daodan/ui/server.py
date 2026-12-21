"""Managed local `llama-server` process lifecycle and SHA-256 verified downloads (`daodan.ui`).

Standard library only: zero dependencies on `daodan.core`.
Launches a prebuilt `llama-server` binary strictly on `127.0.0.1:<ephemeral-port>` with `shell=False`,
a sanitized environment, and a working directory outside any analyzed repository.
"""
from __future__ import annotations

import atexit
from collections import deque
from collections.abc import Callable, Sequence
import hashlib
import os
from pathlib import Path, PurePosixPath
import shutil
import socket
import stat
import subprocess
import tarfile
import tempfile
import threading
import time
import urllib.parse
import urllib.request
import zipfile

from .remote_model import DEFAULT_MODEL_NAME, DEFAULT_TIMEOUT, RemoteModel

ENV_LLAMA_BIN = "DAODAN_UI_LLAMA_BIN"
ENV_LLAMA_URL = "DAODAN_UI_LLAMA_URL"
ENV_LLAMA_SHA256 = "DAODAN_UI_LLAMA_SHA256"
ENV_GGUF_PATH = "DAODAN_UI_GGUF_PATH"
ENV_GGUF_URL = "DAODAN_UI_GGUF_URL"
ENV_GGUF_SHA256 = "DAODAN_UI_GGUF_SHA256"
RUNTIME_ERROR_GAP_KIND = "ui_runtime_error"

USER_AGENT = "daodan-ui"
_CHUNK_BYTES = 1024 * 1024
_LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
_STRIP_ENV_PREFIXES = ("LD_", "DYLD_", "PYTHON")
_STRIP_ENV_EXACT = frozenset({"IFS", "BASH_ENV", "ENV", "CDPATH", "GLOBIGNORE"})


def validate_sha256(digest: str) -> str:
    """Validate and normalize a 64-character hexadecimal SHA-256 digest."""
    if not isinstance(digest, str):
        raise ValueError("sha256 must be a 64-character hex string")
    clean = digest.strip().lower()
    if len(clean) != 64 or any(ch not in "0123456789abcdef" for ch in clean):
        raise ValueError(f"invalid sha256 digest: {digest!r}")
    return clean


def file_sha256(path: Path) -> str:
    """Compute the lowercase hexadecimal SHA-256 digest of `path` using streaming reads."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(_CHUNK_BYTES), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_sha256(path: Path, expected: str) -> bool:
    """Return True iff `path` exists as a regular file and matches `expected` SHA-256."""
    target = Path(path)
    want = validate_sha256(expected)
    if not target.is_file():
        return False
    return file_sha256(target) == want


def _validate_download_url(url: str, *, allow_http_loopback: bool) -> str:
    if not isinstance(url, str) or not url.strip() or "\x00" in url:
        raise ValueError("download URL must be a non-empty string")
    cleaned = url.strip()
    parsed = urllib.parse.urlsplit(cleaned)
    if parsed.username or parsed.password:
        raise ValueError("download URL must not embed credentials")
    if not parsed.hostname:
        raise ValueError(f"download URL missing hostname: {url!r}")
    host = parsed.hostname.lower()
    if parsed.scheme == "https":
        return cleaned
    if parsed.scheme == "http" and allow_http_loopback and host in _LOOPBACK_HOSTS:
        return cleaned
    raise ValueError(
        f"download URL must use https (got {parsed.scheme!r} for host {host!r})"
    )


class _ValidatedRedirectHandler(urllib.request.HTTPRedirectHandler):
    def __init__(self, *, allow_http_loopback: bool) -> None:
        self._allow_http_loopback = allow_http_loopback

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        resolved = urllib.parse.urljoin(req.full_url, newurl)
        _validate_download_url(resolved, allow_http_loopback=self._allow_http_loopback)
        return super().redirect_request(req, fp, code, msg, headers, resolved)


def download_verified(
    url: str,
    dest: Path,
    *,
    sha256: str,
    timeout: float = 600.0,
    allow_http_loopback: bool = True,
) -> Path:
    """Download `url` to `dest` atomically, verifying its SHA-256 digest before publishing.

    If `dest` already exists with the expected SHA-256 digest, returns `dest` without network I/O.
    """
    clean_url = _validate_download_url(url, allow_http_loopback=allow_http_loopback)
    expected = validate_sha256(sha256)
    target = Path(dest)
    if target.is_file() and file_sha256(target) == expected:
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    descriptor, tmp_name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".partial", dir=target.parent)
    os.close(descriptor)
    partial = Path(tmp_name)
    try:
        digest = hashlib.sha256()
        parsed_initial = urllib.parse.urlparse(clean_url)
        initial_loopback = (parsed_initial.hostname or "").lower() in _LOOPBACK_HOSTS
        handlers: list[urllib.request.BaseHandler] = [
            _ValidatedRedirectHandler(allow_http_loopback=allow_http_loopback and initial_loopback),
        ]
        if initial_loopback:
            handlers.append(urllib.request.ProxyHandler({}))
        opener = urllib.request.build_opener(*handlers)
        request = urllib.request.Request(clean_url, headers={"User-Agent": USER_AGENT})
        with opener.open(request, timeout=timeout) as response, partial.open("wb") as handle:
            for chunk in iter(lambda: response.read(_CHUNK_BYTES), b""):
                digest.update(chunk)
                handle.write(chunk)
        actual = digest.hexdigest()
        if actual != expected:
            raise ValueError(
                f"sha256 mismatch for {target.name}: expected {expected}, got {actual}"
            )
        os.replace(partial, target)
        return target
    except BaseException:
        partial.unlink(missing_ok=True)
        raise


def _check_archive_member(name: str, dest_root: Path) -> Path:
    if not name or "\x00" in name:
        raise ValueError(f"invalid archive member path: {name!r}")
    norm = name.replace("\\", "/")
    pure = PurePosixPath(norm)
    if pure.is_absolute() or ".." in pure.parts:
        raise ValueError(f"archive member escapes destination: {name!r}")
    if len(norm) >= 2 and norm[0].isascii() and norm[0].isalpha() and norm[1] == ":":
        raise ValueError(f"archive member uses drive path: {name!r}")
    target = (dest_root / norm).resolve()
    try:
        target.relative_to(dest_root)
    except ValueError as error:
        raise ValueError(f"archive member escapes destination: {name!r}") from error
    return target


def unpack_archive_safe(archive: Path, destination: Path) -> None:
    """Safely extract `.zip` or `.tar*` archives into `destination`, rejecting path escapes and links."""
    src = Path(archive)
    dest_root = Path(destination).resolve()
    dest_root.mkdir(parents=True, exist_ok=True)
    lower = src.name.lower()
    if lower.endswith(".zip"):
        with zipfile.ZipFile(src) as bundle:
            for info in bundle.infolist():
                mode = (info.external_attr >> 16) & 0o170000
                if mode == stat.S_IFLNK:
                    raise ValueError(f"zip archive contains symlink: {info.filename!r}")
                target = _check_archive_member(info.filename, dest_root)
                if info.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with bundle.open(info, "r") as reader, target.open("wb") as writer:
                        shutil.copyfileobj(reader, writer, length=_CHUNK_BYTES)
                    perm = (info.external_attr >> 16) & 0o777
                    if perm and os.name != "nt":
                        os.chmod(target, perm & 0o755)
        return
    if lower.endswith((".tar", ".tar.gz", ".tgz", ".tar.xz", ".tar.bz2")):
        with tarfile.open(src, mode="r:*") as bundle:
            try:
                bundle.extractall(dest_root, filter="data")
            except (tarfile.TarError, OSError) as error:
                raise ValueError(f"tar archive contains unsafe entry: {error}") from error
        return
    raise ValueError(f"unsupported archive format: {src.name!r}")


def _free_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _sanitized_env(binary_dir: Path | None = None) -> dict[str, str]:
    env: dict[str, str] = {}
    for key, value in os.environ.items():
        upper = key.upper()
        if upper in _STRIP_ENV_EXACT or upper.startswith(_STRIP_ENV_PREFIXES):
            continue
        env[key] = value
    if binary_dir is not None:
        if os.name != "nt":
            lib_dir = str(binary_dir)
            if os.uname().sysname == "Darwin":
                env["DYLD_LIBRARY_PATH"] = lib_dir
            else:
                env["LD_LIBRARY_PATH"] = lib_dir
    return env


class ManagedLlamaServer:
    """Start, health-check, and cleanly terminate a local loopback `llama-server` subprocess. Its client sends a prompt
    only through `mask`, the secret check its caller gives (`RemoteModel.prompt`)."""

    def __init__(
        self,
        binary: Path,
        model_path: Path,
        *,
        model_name: str = DEFAULT_MODEL_NAME,
        ctx_size: int = 8192,
        gpu_layers: int = 0,
        threads: int | None = None,
        extra_args: Sequence[str] = (),
        work_dir: Path | None = None,
        start_timeout: float = 60.0,
        request_timeout: float = DEFAULT_TIMEOUT,
        poll_interval: float = 0.15,
        mask: Callable[..., str] | None = None,
    ) -> None:
        self.binary = Path(binary).resolve()
        self.model_path = Path(model_path).resolve()
        if not self.binary.is_file():
            raise FileNotFoundError(f"llama-server binary not found: {self.binary}")
        if not self.model_path.is_file():
            raise FileNotFoundError(f"GGUF model file not found: {self.model_path}")
        if ctx_size < 256:
            raise ValueError(f"ctx_size must be >= 256: {ctx_size!r}")
        if start_timeout <= 0:
            raise ValueError(f"start_timeout must be positive: {start_timeout!r}")
        self.model_name = model_name
        self.ctx_size = int(ctx_size)
        self.gpu_layers = int(gpu_layers)
        self.threads = None if threads is None else int(threads)
        self.extra_args = tuple(str(arg) for arg in extra_args)
        self.work_dir = Path(work_dir).resolve() if work_dir is not None else self.binary.parent
        self.start_timeout = float(start_timeout)
        self.request_timeout = float(request_timeout)
        self.poll_interval = max(0.02, float(poll_interval))
        self.mask = mask

        self._lock = threading.Lock()
        self._proc: subprocess.Popen[bytes] | None = None
        self._port: int | None = None
        self._client: RemoteModel | None = None
        self._logs: deque[str] = deque(maxlen=80)
        self._log_thread: threading.Thread | None = None
        self._atexit_registered = False

    @property
    def port(self) -> int | None:
        return self._port

    @property
    def endpoint(self) -> str | None:
        return None if self._port is None else f"http://127.0.0.1:{self._port}"

    @property
    def client(self) -> RemoteModel:
        if self._client is None:
            raise RuntimeError("llama-server is not running; call start() first")
        return self._client

    def recent_logs(self) -> str:
        return "\n".join(self._logs)

    def is_running(self) -> bool:
        with self._lock:
            return self._proc is not None and self._proc.poll() is None

    def _build_argv(self, port: int) -> list[str]:
        argv = [
            str(self.binary),
            "--model",
            str(self.model_path),
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--ctx-size",
            str(self.ctx_size),
            "--n-gpu-layers",
            str(self.gpu_layers),
        ]
        if self.threads is not None and self.threads > 0:
            argv.extend(["--threads", str(self.threads)])
        argv.extend(self.extra_args)
        return argv

    def _drain_output(self, stream) -> None:
        try:
            for raw in iter(stream.readline, b""):
                line = raw.decode("utf-8", errors="replace").rstrip()
                if line:
                    self._logs.append(line)
        except OSError:
            pass
        finally:
            try:
                stream.close()
            except OSError:
                pass

    def start(self) -> RemoteModel:
        """Spawn `llama-server` on a free loopback port and block until `/health` returns 200."""
        with self._lock:
            if self._proc is not None and self._proc.poll() is None and self._client is not None:
                return self._client
            self.work_dir.mkdir(parents=True, exist_ok=True)
            port = _free_loopback_port()
            argv = self._build_argv(port)
            self._logs.clear()
            proc = subprocess.Popen(
                argv,
                cwd=str(self.work_dir),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                env=_sanitized_env(self.binary.parent),
            )
            self._proc = proc
            self._port = port
            self._client = RemoteModel(
                endpoint=f"http://127.0.0.1:{port}",
                model_name=self.model_name,
                timeout=self.request_timeout,
                mask=self.mask,
            )
            if proc.stdout is not None:
                thread = threading.Thread(
                    target=self._drain_output,
                    args=(proc.stdout,),
                    name=f"daodan-llama-log-{port}",
                    daemon=True,
                )
                thread.start()
                self._log_thread = thread
            if not self._atexit_registered:
                atexit.register(self.stop)
                self._atexit_registered = True

        deadline = time.monotonic() + self.start_timeout
        client = self._client
        while time.monotonic() < deadline:
            exit_code = proc.poll()
            if exit_code is not None:
                if self._log_thread is not None:
                    self._log_thread.join(timeout=1.0)
                tail = self.recent_logs()
                self.stop()
                detail = f"llama-server exited early with code {exit_code}"
                if tail:
                    detail = f"{detail}: {tail[-400:]}"
                raise RuntimeError(detail)
            if client.health(timeout=min(1.0, max(0.1, deadline - time.monotonic()))):
                return client
            time.sleep(self.poll_interval)

        tail = self.recent_logs()
        self.stop()
        detail = f"llama-server did not become healthy within {self.start_timeout:.1f}s on 127.0.0.1:{port}"
        if tail:
            detail = f"{detail}: {tail[-400:]}"
        raise RuntimeError(detail)

    def stop(self, timeout: float = 5.0) -> None:
        """Terminate `llama-server` cleanly, falling back to `kill()` after `timeout` seconds."""
        with self._lock:
            proc = self._proc
            log_thread = self._log_thread
            self._proc = None
            self._port = None
            self._client = None
            self._log_thread = None
            if self._atexit_registered:
                atexit.unregister(self.stop)
                self._atexit_registered = False
        if proc is None:
            return
        try:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    try:
                        proc.wait(timeout=timeout)
                    except subprocess.TimeoutExpired:
                        pass
        except OSError:
            pass
        if log_thread is not None:
            log_thread.join(timeout=1.0)

    def __enter__(self) -> RemoteModel:
        return self.start()

    def __exit__(self, _exc_type, _exc, _tb) -> None:
        self.stop()
