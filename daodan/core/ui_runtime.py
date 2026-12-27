"""Managed `llama-server` binary & SHA-256 verified GGUF runtime for `daodan.core`.

Integrates `daodan.ui.server` with Daodan's shared cache (`shared_engine_dir`, `shared_cache_dir`),
atomic directory publishing (`engine_tools.publish`), and symlink confinement (`confinement`).

Zero local compilation: runs only a prebuilt `llama-server` binary (either explicitly pointed via
`DAODAN_UI_LLAMA_BIN` or downloaded + SHA-256 verified into the shared engines directory) against a
verified GGUF model (`DAODAN_UI_GGUF_PATH` or `DAODAN_UI_GGUF_URL` + `DAODAN_UI_GGUF_SHA256`).
When no model is configured or pinned yet, returns `None` so `ui_context` stays in `stub` mode.
"""
from __future__ import annotations

import os
from pathlib import Path, PurePosixPath
import threading
import urllib.parse

from daodan import ui
from daodan.core import confinement
from daodan.core import engine_tools
from daodan.core.embedding_worker import shared_cache_dir
from daodan.ui import server as ui_server

# Pinned official ggml-org/llama.cpp prebuilt CPU release checksums per `engine_tools._platform()` key:
#   platform_key -> (download_url, sha256)
# Verified against GitHub release asset digests for ggml-org/llama.cpp b12924 (2026-12-02).
LLAMA_RELEASE: str | None = "b12924"
_LLAMA_BASE = f"https://github.com/ggml-org/llama.cpp/releases/download/{LLAMA_RELEASE}"
LLAMA_ASSETS: dict[str, tuple[str, str]] = {
    "win-x64": (
        f"{_LLAMA_BASE}/llama-{LLAMA_RELEASE}-bin-win-cpu-x64.zip",
        "d2e3a1375f8471c4e9e79b401f28149b1d9dc5982d681e598c240482c728b834",
    ),
    "win-arm64": (
        f"{_LLAMA_BASE}/llama-{LLAMA_RELEASE}-bin-win-cpu-arm64.zip",
        "efee696a0bd804b30a401252c74c571cd9307f0e0d07bf5150fcf527b176e6f0",
    ),
    "linux-x64": (
        f"{_LLAMA_BASE}/llama-{LLAMA_RELEASE}-bin-ubuntu-x64.tar.gz",
        "c5fa7720c4e5b4f4a4ebe7e8656866131926ff769f754c58e6c943d45194362f",
    ),
    "linux-arm64": (
        f"{_LLAMA_BASE}/llama-{LLAMA_RELEASE}-bin-ubuntu-arm64.tar.gz",
        "d3d11610ffef1da499b54c62cc653b3d68caf61fd0b9a160e5cc6f45cc50d82b",
    ),
    "osx-arm64": (
        f"{_LLAMA_BASE}/llama-{LLAMA_RELEASE}-bin-macos-arm64.tar.gz",
        "aae2ae96e488e5baedb171d5ded5a9412bb5079f1dd3035cb7db70353f300643",
    ),
    "osx-x64": (
        f"{_LLAMA_BASE}/llama-{LLAMA_RELEASE}-bin-macos-x64.tar.gz",
        "e9b31ebfdddc26d6d8feebd2f4595cc91d1c0c3fb1eb617fc29d20867d375c50",
    ),
}

# Optional default pinned GGUF asset: (filename, download_url, sha256).
# Populated once the external fine-tuned daodan-ui GGUF is published with a verified digest.
GGUF_ASSET: tuple[str, str, str] | None = None

_LOCK = threading.Lock()
_ACTIVE: ui_server.ManagedLlamaServer | None = None
_ACTIVE_KEY: tuple[Path, Path] | None = None


def _env(name: str) -> str:
    return os.environ.get(name, "").strip()


def _filename_from_url(url: str, fallback: str) -> str:
    path = urllib.parse.urlsplit(url).path
    candidate = PurePosixPath(path).name if path else ""
    if not candidate or candidate in (".", "..") or "/" in candidate or "\\" in candidate:
        return fallback
    return candidate


def configured() -> bool:
    """Return True if a local or downloadable GGUF model is configured or pinned."""
    return bool(_env(ui_server.ENV_GGUF_PATH) or _env(ui_server.ENV_GGUF_URL) or GGUF_ASSET)


def weights() -> list | None:
    """Which GGUF file `ensure_model` takes, without reading or downloading it: its path, size and time of change, or
    the digest its download is checked against."""
    explicit = _env(ui_server.ENV_GGUF_PATH)
    if explicit:
        gguf = Path(explicit).expanduser().resolve()
        stat = gguf.stat()
        return [str(gguf), stat.st_size, stat.st_mtime_ns]
    if _env(ui_server.ENV_GGUF_URL):
        return [_env(ui_server.ENV_GGUF_SHA256).lower()]
    return [GGUF_ASSET[2]] if GGUF_ASSET is not None else None


def _find_installed_binary(home: Path) -> Path | None:
    if not (home / ".installed").is_file():
        return None
    bin_marker = home / ".bin-path"
    if bin_marker.is_file():
        rel = bin_marker.read_text(encoding="utf-8").strip()
        if rel:
            candidate = (home / rel).resolve()
            try:
                candidate.relative_to(home.resolve())
            except ValueError:
                return None
            if candidate.is_file():
                return candidate
    exe = engine_tools.executable_name("llama-server")
    return next((p for p in home.rglob(exe) if p.is_file()), None)


def ensure_binary(*, fetch: bool = True) -> Path | None:
    """Locate or install the verified prebuilt `llama-server` binary outside any analyzed project.

    Resolution order:
    1. `DAODAN_UI_LLAMA_BIN` (optional `DAODAN_UI_LLAMA_SHA256` verification)
    2. `DAODAN_UI_LLAMA_URL` + mandatory `DAODAN_UI_LLAMA_SHA256`
    3. Pinned `LLAMA_ASSETS[engine_tools._platform()]`
    """
    explicit = _env(ui_server.ENV_LLAMA_BIN)
    if explicit:
        binary = Path(explicit).expanduser().resolve()
        confinement.reject_link_chain(binary)
        if not binary.is_file():
            raise FileNotFoundError(f"{ui_server.ENV_LLAMA_BIN} does not point to an existing file: {binary}")
        expected = _env(ui_server.ENV_LLAMA_SHA256)
        if expected and not ui_server.verify_sha256(binary, expected):
            raise ValueError(f"sha256 mismatch for {ui_server.ENV_LLAMA_BIN}: {binary}")
        return binary

    url = _env(ui_server.ENV_LLAMA_URL)
    digest_raw = _env(ui_server.ENV_LLAMA_SHA256)
    if url:
        if not digest_raw:
            raise ValueError(f"{ui_server.ENV_LLAMA_URL} requires {ui_server.ENV_LLAMA_SHA256} (unverified downloads are refused)")
        digest = ui_server.validate_sha256(digest_raw)
        tag = f"custom-{digest[:16]}"
    else:
        plat = engine_tools._platform()
        pinned = LLAMA_ASSETS.get(plat)
        if pinned is None:
            raise OSError(
                f"no prebuilt llama-server binary configured for {plat}; "
                f"set {ui_server.ENV_LLAMA_BIN} or {ui_server.ENV_LLAMA_URL}+{ui_server.ENV_LLAMA_SHA256}"
            )
        url, digest_raw = pinned
        digest = ui_server.validate_sha256(digest_raw)
        tag = f"{LLAMA_RELEASE or 'pinned'}-{plat}-{digest[:12]}"

    home = engine_tools.shared_engine_dir("llama-server") / tag
    existing = _find_installed_binary(home)
    if existing is not None or not fetch:
        return existing

    exe_name = engine_tools.executable_name("llama-server")
    asset_name = _filename_from_url(url, exe_name)
    is_archive = asset_name.lower().endswith((".zip", ".tar", ".tar.gz", ".tgz", ".tar.xz", ".tar.bz2"))

    def fill(partial: Path) -> None:
        downloaded = ui_server.download_verified(url, partial / asset_name, sha256=digest)
        if is_archive:
            ui_server.unpack_archive_safe(downloaded, partial)
            downloaded.unlink(missing_ok=True)
            found = next((p for p in sorted(partial.rglob(exe_name)) if p.is_file()), None)
            if found is None:
                raise ValueError(f"archive {asset_name!r} does not contain {exe_name!r}")
            if os.name != "nt":
                os.chmod(found, 0o755)
            rel = found.relative_to(partial).as_posix()
        else:
            target_bin = partial / exe_name
            if downloaded != target_bin:
                os.replace(downloaded, target_bin)
            if os.name != "nt":
                os.chmod(target_bin, 0o755)
            rel = exe_name
        (partial / ".bin-path").write_text(rel, encoding="utf-8")

    engine_tools.publish(home, fill, tag)
    installed = _find_installed_binary(home)
    if installed is None:
        raise OSError(f"llama-server installation in {home} did not yield {exe_name}")
    return installed


def ensure_model(*, fetch: bool = True) -> Path | None:
    """Locate or download the SHA-256 verified GGUF weights file into Daodan's shared cache.

    Resolution order:
    1. `DAODAN_UI_GGUF_PATH` (optional `DAODAN_UI_GGUF_SHA256` verification)
    2. `DAODAN_UI_GGUF_URL` + mandatory `DAODAN_UI_GGUF_SHA256`
    3. Pinned `GGUF_ASSET`
    """
    explicit = _env(ui_server.ENV_GGUF_PATH)
    if explicit:
        gguf = Path(explicit).expanduser().resolve()
        confinement.reject_link_chain(gguf)
        if not gguf.is_file():
            raise FileNotFoundError(f"{ui_server.ENV_GGUF_PATH} does not point to an existing file: {gguf}")
        expected = _env(ui_server.ENV_GGUF_SHA256)
        if expected and not ui_server.verify_sha256(gguf, expected):
            raise ValueError(f"sha256 mismatch for {ui_server.ENV_GGUF_PATH}: {gguf}")
        return gguf

    url = _env(ui_server.ENV_GGUF_URL)
    digest_raw = _env(ui_server.ENV_GGUF_SHA256)
    if url:
        if not digest_raw:
            raise ValueError(f"{ui_server.ENV_GGUF_URL} requires {ui_server.ENV_GGUF_SHA256} (unverified GGUF downloads are refused)")
        digest = ui_server.validate_sha256(digest_raw)
        filename = _filename_from_url(url, "daodan-ui.gguf")
    elif GGUF_ASSET is not None:
        filename, url, digest_raw = GGUF_ASSET
        digest = ui_server.validate_sha256(digest_raw)
    else:
        return None

    dest = shared_cache_dir() / "models" / "daodan-ui" / digest[:16] / filename
    confinement.reject_link_chain(dest)
    if dest.is_file() and ui_server.verify_sha256(dest, digest):
        return dest
    if not fetch:
        return None
    return ui_server.download_verified(url, dest, sha256=digest)


def model(*, start_timeout: float = 60.0) -> ui.RemoteModel | None:
    """Return a ready `RemoteModel` from env URL or the managed local `llama-server`, or None if unconfigured."""
    direct = ui.RemoteModel.from_env()
    if direct is not None:
        return direct
    if not configured():
        return None

    gguf = ensure_model(fetch=True)
    if gguf is None:
        return None
    binary = ensure_binary(fetch=True)
    if binary is None:
        return None
    key = (binary.resolve(), gguf.resolve())

    global _ACTIVE, _ACTIVE_KEY
    with _LOCK:
        if _ACTIVE is not None and _ACTIVE_KEY == key and _ACTIVE.is_running():
            client = _ACTIVE.client
            if client.health(timeout=1.0):
                return client
        if _ACTIVE is not None:
            _ACTIVE.stop()
            _ACTIVE = None
            _ACTIVE_KEY = None
        work_dir = shared_cache_dir() / "runtime" / "llama-server"
        server = ui_server.ManagedLlamaServer(
            binary=binary,
            model_path=gguf,
            work_dir=work_dir,
            start_timeout=start_timeout,
        )
        client = server.start()
        _ACTIVE = server
        _ACTIVE_KEY = key
        return client


def shutdown() -> None:
    """Stop the managed process-scoped `llama-server`, if running."""
    global _ACTIVE, _ACTIVE_KEY
    with _LOCK:
        active = _ACTIVE
        _ACTIVE = None
        _ACTIVE_KEY = None
    if active is not None:
        active.stop()
