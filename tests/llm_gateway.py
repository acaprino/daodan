"""Portable Mukade endpoint helper for Daodan tests, trials, and benchmarks.

Reads the committed Mukade profiles from `.mukade/endpoints.json` (`janura`, `janura-fast`, `janura-bench`),
downloads the verified `mukade` CLI on demand into `.mukade/bin/` (ignored by git) when needed on Windows,
and builds isolated environment dicts / `MukadeRemote` engines. API keys live only in `JANURA_LLM_API_KEY`
(or Modal secret `daodan-llm`), never in committed files.

    python tests/llm_gateway.py setup
    python tests/llm_gateway.py check
    python tests/llm_gateway.py models [--profile janura]
    python tests/llm_gateway.py ask "Reply with OK" [--profile janura-fast]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
import zipfile
from collections.abc import Mapping
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
MUKADE_DIR = REPO / ".mukade"
ENDPOINTS_FILE = MUKADE_DIR / "endpoints.json"
BIN_DIR = MUKADE_DIR / "bin"

DEFAULT_PROFILE = "janura"
FAST_PROFILE = "janura-fast"
BENCH_PROFILE = "janura-bench"
PROFILES = (DEFAULT_PROFILE, FAST_PROFILE, BENCH_PROFILE)

KEY_ENV = "JANURA_LLM_API_KEY"
LIVE_FLAG_ENV = "DAODAN_LIVE_LLM"
MODAL_SECRET_NAME = "daodan-llm"
MUKADE_REPO = "acaprino/mukade"
MUKADE_TAG = "v0.1.19"  # `MUKADE_VERSION` of `daodan/core/engines.py`

_MIN_CONTEXT_WINDOW = 1024
_MAX_CONTEXT_WINDOW = 100_000_000
_ALLOWED_PROTOCOLS = frozenset({"openai-chat", "openai-responses", "anthropic"})
_ALLOWED_OUTPUT_FIELDS = frozenset({"max_tokens", "max_completion_tokens"})
_ALLOWED_ENDPOINT_FIELDS = frozenset({
    "protocol", "base_url", "model", "key_env", "context_window", "max_output", "output_field",
})
# Identifiers with no grammar: mirror Mukade's `profile::valid_name` and `profile::valid_key_env`.
_VALID_NAME = re.compile(r"^[a-z0-9][a-z0-9_-]{0,31}$")
_VALID_KEY_ENV = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,127}$")
_LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})


def _validate_endpoint_entry(name: str, entry: Any) -> dict[str, Any]:
    if not isinstance(name, str) or name == "all" or not _VALID_NAME.fullmatch(name):
        raise ValueError(f"invalid Mukade endpoint name: {name!r}")
    if not isinstance(entry, dict):
        raise ValueError(f"endpoint {name!r} must be a JSON object")
    unknown = set(entry) - _ALLOWED_ENDPOINT_FIELDS
    if unknown:
        # a subset of the fields Mukade's profiles take (it refuses the rest): only what Daodan's profiles use
        raise ValueError(f"endpoint {name!r} has unknown fields (Mukade deny_unknown_fields): {sorted(unknown)}")

    protocol = entry.get("protocol")
    if protocol not in _ALLOWED_PROTOCOLS:
        raise ValueError(f"endpoint {name!r} has unsupported protocol: {protocol!r}")

    base_url = entry.get("base_url")
    if not isinstance(base_url, str) or not base_url.endswith("/"):
        raise ValueError(f"endpoint {name!r} base_url must be a URL string ending with '/'")
    parsed = urllib.parse.urlsplit(base_url)
    if parsed.scheme not in ("https", "http") or not parsed.hostname:
        raise ValueError(f"endpoint {name!r} base_url must be http(s) with a host: {base_url!r}")
    if parsed.username or parsed.password or parsed.fragment:
        raise ValueError(f"endpoint {name!r} base_url must not contain credentials or a fragment")

    model = entry.get("model")
    if not isinstance(model, str) or not model.strip() or len(model) > 256 or any(c.isspace() for c in model):
        raise ValueError(f"endpoint {name!r} has invalid model id: {model!r}")

    key_env = entry.get("key_env")
    if key_env is not None:
        if not isinstance(key_env, str) or not _VALID_KEY_ENV.fullmatch(key_env):
            raise ValueError(f"endpoint {name!r} key_env must be an env var name, never a key: {key_env!r}")
        if parsed.scheme == "http" and parsed.hostname.lower() not in _LOOPBACK_HOSTS:
            raise ValueError(f"endpoint {name!r} refuses plain http with key_env outside loopback")
    elif protocol == "anthropic":
        raise ValueError(f"endpoint {name!r} requires key_env for anthropic protocol")

    context_window = entry.get("context_window")
    max_output = entry.get("max_output")
    if isinstance(context_window, bool) or not isinstance(context_window, int) \
            or not (_MIN_CONTEXT_WINDOW <= context_window <= _MAX_CONTEXT_WINDOW):
        raise ValueError(f"endpoint {name!r} context_window out of range: {context_window!r}")
    if isinstance(max_output, bool) or not isinstance(max_output, int) \
            or not (1 <= max_output <= context_window // 2):
        raise ValueError(f"endpoint {name!r} max_output must be in 1..{context_window // 2}: {max_output!r}")

    output_field = entry.get("output_field")
    if output_field is not None:
        if protocol != "openai-chat" or output_field not in _ALLOWED_OUTPUT_FIELDS:
            raise ValueError(f"endpoint {name!r} has invalid output_field: {output_field!r}")
    return dict(entry)


def load_endpoints(path: Path = ENDPOINTS_FILE) -> dict[str, dict[str, Any]]:
    """Read and validate a Mukade `endpoints.json` file against Mukade's strict profile contract."""
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or set(raw) != {"endpoints"} or not isinstance(raw["endpoints"], dict):
        raise ValueError(f"{path}: expected top-level {{\"endpoints\": {{...}}}} object")
    return {name: _validate_endpoint_entry(name, entry) for name, entry in raw["endpoints"].items()}


def profile_config(profile: str = DEFAULT_PROFILE, path: Path = ENDPOINTS_FILE) -> dict[str, Any]:
    """Return one validated endpoint profile from `.mukade/endpoints.json`."""
    endpoints = load_endpoints(path)
    if profile not in endpoints:
        raise KeyError(f"endpoint profile {profile!r} not in {path} (available: {sorted(endpoints)})")
    return endpoints[profile]


def box_setting(profile: str = BENCH_PROFILE, *, model: str = "") -> dict[str, str]:
    """Build a `DAODAN_TASK_*` / `DAODAN_UI_ENGINE` JSON setting targeting a portable Mukade endpoint."""
    profile_config(profile)
    setting: dict[str, str] = {"engine": "remote", "endpoint": profile}
    if model:
        setting["model"] = model
    return setting


def find_mukade(environment: Mapping[str, str] | None = None) -> str | None:
    """Resolve `mukade`: standard Daodan lookup first (`DAODAN_MUKADE`, `DAODAN_TOOLS_DIR`, PATH),
    then the gitignored on-demand binary in `.mukade/bin/`."""
    from daodan.core import engines

    found = engines.mukade_executable(environment)
    if found:
        return found
    suffixes = (".exe", ".cmd", ".bat") if os.name == "nt" else ("",)
    for suffix in suffixes:
        candidate = BIN_DIR / f"mukade{suffix}"
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate.resolve())
    return None


def _github_headers(accept: str = "application/vnd.github+json") -> dict[str, str]:
    headers = {"Accept": accept, "User-Agent": "daodan-llm-gateway"}
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _fetch_bytes(url: str, *, accept: str, timeout: int) -> bytes:
    request = urllib.request.Request(url, headers=_github_headers(accept), method="GET")
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def _verify_mukade_binary(binary: Path, name: str = "mukade") -> str:
    """`--identity` of a `mukade`, or of the `mukade-chat` beside it, names the program `name`."""
    with tempfile.TemporaryDirectory(prefix="daodan-mukade-check-", ignore_cleanup_errors=True) as scratch:
        env = {
            **os.environ,
            "MUKADE_DATA_DIR": str(Path(scratch) / "data"),
            "MUKADE_INTENT_DIR": str(Path(scratch) / "intents"),
        }
        completed = subprocess.run(
            [str(binary), "--identity"],
            cwd=scratch,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            check=True,
        )
    identity = json.loads(completed.stdout)
    if identity.get("name") != name:
        raise RuntimeError(f"unexpected mukade --identity output: {identity!r}")
    return str(identity.get("version") or "")


def ensure_mukade(*, tag: str | None = None, dest_dir: Path = BIN_DIR, timeout: int = 120) -> Path:
    """Ensure a verified `mukade` CLI binary exists, with the `mukade-chat` beside it that runs `ask remote` and
    `models remote` for it, downloading the release asset on demand on Windows.

    Never compiles locally and never extracts `mukade-ui.exe`. A `mukade` already found is kept only at the pinned
    release (`MUKADE_TAG`): an older one refuses the `--system-file` every Daodan call sends.
    """
    found = None
    if tag is None:
        existing = find_mukade()
        try:
            found = _verify_mukade_binary(Path(existing)) if existing else None
        except (OSError, subprocess.SubprocessError, ValueError, RuntimeError):
            found = "unknown"
        if found == MUKADE_TAG.removeprefix("v"):
            return Path(existing)
    if sys.platform != "win32":
        raise RuntimeError(
            f"mukade {MUKADE_TAG.removeprefix('v')} is not installed on PATH/DAODAN_MUKADE"
            + (f" (found {found} at {existing})" if found else "")
            + "; acaprino/mukade releases publish Windows binaries only. On Linux use "
            "`python tests/modal_pytest.py --live-llm` or set DAODAN_MUKADE."
        )

    release_url = f"https://api.github.com/repos/{MUKADE_REPO}/releases/tags/{urllib.parse.quote(tag or MUKADE_TAG, safe='')}"
    release = json.loads(_fetch_bytes(release_url, accept="application/vnd.github+json", timeout=timeout))
    if release.get("prerelease") or release.get("draft"):
        raise RuntimeError(f"{MUKADE_REPO}: release {release.get('tag_name')} is prerelease/draft")

    asset = next(
        (item for item in release.get("assets") or () if str(item.get("name", "")).lower().endswith("-windows-x64.zip")),
        None,
    )
    if asset is None:
        raise RuntimeError(f"{MUKADE_REPO} {release.get('tag_name')}: missing *-windows-x64.zip release asset")

    download_url = asset.get("url") if (os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")) else None
    data = _fetch_bytes(
        download_url or asset["browser_download_url"],
        accept="application/octet-stream",
        timeout=timeout,
    )
    digest = asset.get("digest")
    if isinstance(digest, str) and digest.startswith("sha256:"):
        expected = digest.removeprefix("sha256:").lower()
        actual = hashlib.sha256(data).hexdigest()
        if actual != expected:
            raise RuntimeError(f"{asset['name']}: SHA-256 mismatch (got {actual}, expected {expected})")

    dest_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="daodan-mukade-dl-", ignore_cleanup_errors=True) as scratch:
        zip_path = Path(scratch) / str(asset["name"])
        zip_path.write_bytes(data)
        with zipfile.ZipFile(zip_path) as archive:
            # Mukade's own LICENSE is the shallowest: the release also carries its vendored libraries' licences
            lic_member = min((m for m in archive.namelist() if Path(m).name.lower() == "license"),
                             key=lambda m: m.count("/"), default=None)
            # `mukade-chat.exe` first: `mukade.exe` in place means the pair is complete.
            for name in ("mukade-chat.exe", "mukade.exe"):
                member = next((m for m in archive.namelist() if Path(m).name.lower() == name), None)
                if member is None:
                    raise RuntimeError(f"{asset['name']}: archive does not contain {name}")
                staged = dest_dir / f"{name}.tmp"
                staged.write_bytes(archive.read(member))
                _verify_mukade_binary(staged, name.removesuffix(".exe"))
                os.replace(staged, dest_dir / name)
            if lic_member is not None:
                (dest_dir / "Mukade-LICENSE.txt").write_bytes(archive.read(lic_member))
    return (dest_dir / "mukade.exe").resolve()


def mukade_capabilities(mukade_path: str | Path) -> dict[str, bool]:
    """Report remote flags supported by the CLI. Model and endpoint capabilities are separate."""
    with tempfile.TemporaryDirectory(prefix="daodan-mukade-caps-", ignore_cleanup_errors=True) as scratch:
        env = {
            **os.environ,
            "MUKADE_DATA_DIR": str(Path(scratch) / "data"),
            "MUKADE_INTENT_DIR": str(Path(scratch) / "intents"),
        }
        completed = subprocess.run(
            [str(mukade_path), "ask", "--help"],
            cwd=scratch,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
    help_text = completed.stdout + "\n" + completed.stderr
    return {
        "remote": "remote" in help_text,
        "endpoint": "--endpoint" in help_text,
        "schema": "--schema" in help_text,
        "mcp": "--mcp" in help_text,
        "vision": "--vision" in help_text,
        "max_vision_bytes": "--max-vision-bytes" in help_text,
    }


def default_external_data_dir() -> Path:
    """External directory outside the git checkout for `MUKADE_DATA_DIR` (Mukade refuses dirs inside a repo)."""
    return (Path(tempfile.gettempdir()) / "daodan-mukade-data").resolve()


def stage_data_dir(target_dir: Path | None = None, source: Path = ENDPOINTS_FILE) -> Path:
    """Atomically copy `.mukade/endpoints.json` into an external directory outside any git repo."""
    load_endpoints(source)
    target = default_external_data_dir() if target_dir is None else Path(target_dir).resolve()
    target.mkdir(parents=True, exist_ok=True)
    payload = Path(source).read_bytes()
    dest = target / "endpoints.json"
    if dest.is_file() and dest.read_bytes() == payload:
        return target
    fd, tmp_name = tempfile.mkstemp(prefix=".endpoints-", dir=target)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
        os.replace(tmp_name, dest)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise
    return target


def mukade_env(
    *,
    environment: Mapping[str, str] | None = None,
    mukade_path: str | Path | None = None,
    data_dir: Path | None = None,
) -> dict[str, str]:
    """Build an environment dictionary wired to an external `MUKADE_DATA_DIR` holding `.mukade/endpoints.json`."""
    env = dict(os.environ if environment is None else environment)
    resolved_data = stage_data_dir(data_dir)
    env["MUKADE_DATA_DIR"] = str(resolved_data)
    resolved_bin = str(Path(mukade_path).resolve()) if mukade_path is not None else find_mukade(env)
    if resolved_bin:
        env["DAODAN_MUKADE"] = resolved_bin
    return env


def live_enabled(environment: Mapping[str, str] | None = None, *, key_env: str = KEY_ENV) -> bool:
    """Require the live opt-in and the selected profile's key (Janura by default)."""
    env = os.environ if environment is None else environment
    return (env.get(LIVE_FLAG_ENV) or "").strip() == "1" and bool((env.get(key_env) or "").strip())


def remote_engine(
    profile: str = FAST_PROFILE,
    *,
    model: str = "",
    seconds: int = 120,
    environment: Mapping[str, str] | None = None,
    data_dir: Path | None = None,
    mukade_path: str | Path | None = None,
):
    """Build a `MukadeRemote` targeting a committed profile in `.mukade/endpoints.json`."""
    from daodan.core import engines

    profile_config(profile)
    env = mukade_env(environment=environment, mukade_path=mukade_path, data_dir=data_dir)
    return engines.MukadeRemote(endpoint=profile, model=model, seconds=seconds, environment=env)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Portable Mukade gateway helper for Daodan tests and benchmarks.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    setup_p = sub.add_parser("setup", help="Download and verify mukade CLI into .mukade/bin/ (Windows).")
    setup_p.add_argument("--tag", default=None, help=f"Optional GitHub release tag (default: {MUKADE_TAG}).")

    sub.add_parser("check", help="Validate .mukade/endpoints.json, mukade binary, and key env status.")

    models_p = sub.add_parser("models", help="List models exposed by a configured endpoint profile.")
    models_p.add_argument("--profile", default=DEFAULT_PROFILE)

    ask_p = sub.add_parser("ask", help="Send a prompt through the configured portable Mukade endpoint.")
    ask_p.add_argument("prompt")
    ask_p.add_argument("--profile", default=FAST_PROFILE)
    ask_p.add_argument("--model", default="")

    args = parser.parse_args(argv)
    if args.cmd == "setup":
        binary = ensure_mukade(tag=args.tag)
        caps = mukade_capabilities(binary)
        print(json.dumps({"mukade": str(binary), "capabilities": caps, "endpoints": str(ENDPOINTS_FILE)}, indent=2))
        return 0

    if args.cmd == "check":
        endpoints = load_endpoints()
        binary = find_mukade()
        caps = mukade_capabilities(binary) if binary else None
        print(json.dumps({
            "endpoints_file": str(ENDPOINTS_FILE),
            "profiles": {name: {"model": cfg["model"], "base_url": cfg["base_url"], "key_env": cfg.get("key_env")}
                         for name, cfg in endpoints.items()},
            "mukade": binary,
            "capabilities": caps,
            "api_key_env": KEY_ENV,
            "api_key_set": bool((os.environ.get(KEY_ENV) or "").strip()),
        }, indent=2))
        return 0

    from daodan.core import engines

    if args.cmd == "models":
        env = mukade_env()
        result = engines.list_models("remote", endpoint=args.profile, environment=env)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result.get("ok") else 1

    if args.cmd == "ask":
        engine = remote_engine(args.profile, model=args.model)
        outcome = engine.run({"prompt": args.prompt})
        print(json.dumps(outcome, indent=2, ensure_ascii=False))
        return 0 if outcome.get("state") == "done" else 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
