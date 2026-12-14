"""Live LLM test runner on Modal (Linux container) backed by the portable Mukade config (`.mukade/endpoints.json`).

    python tests/modal_pytest.py --live-llm                                # runs tests/test_llm_gateway.py -m live_llm
    python tests/modal_pytest.py --live-llm tests/test_llm_gateway.py -v   # custom pytest args
    modal run tests/modal_live_llm.py --args "tests/test_llm_gateway.py -m live_llm -v"

Requires Modal secret `daodan-llm` containing `DAODAN_API_KEY` (and `OPENROUTER_API_KEY` for the `openrouter-sonnet`
profile). Kept in its own Modal app/image so regular
offline `tests/modal_pytest.py` runs never compile or download `mukade`.
"""
from __future__ import annotations

import os
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
REMOTE = "/repo"
PROXIES = ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy", "ALL_PROXY", "all_proxy")

# Pinned `acaprino/mukade` commit: tag `v0.1.6`, `MUKADE_VERSION` of `daodan/core/engines.py` (`--endpoint`, `--schema`,
# `--mcp`, and `no_tools` in `mukade harnesses --json`).
# Built inside Modal's Linux cloud container image (cached layer; never compiled on the owner's machine).
MUKADE_REPO = "https://github.com/acaprino/mukade.git"
MUKADE_COMMIT = "24d26653725decbd12fb1388b17b84eb5ed5e816"
SECRETLINT = (
    "https://github.com/secretlint/secretlint/releases/download/v14.0.1/secretlint-14.0.1-linux-x64",
    "4fe869e7fe3d1bb3bf24003bea6b556d3a6d5343c393ca85301cae70c935fa98",
    "/opt/secretlint",
)
FETCH_SECRETLINT = (
    "python -c \"import hashlib, urllib.request; data = urllib.request.urlopen('%s').read(); "
    "assert hashlib.sha256(data).hexdigest() == '%s'; open('%s', 'wb').write(data)\"" % SECRETLINT
)

if __name__ == "__main__":
    environment = {key: value for key, value in os.environ.items() if key not in PROXIES}
    environment.update(PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    raw = shlex.join(sys.argv[1:])
    cmd = ["modal", "run", str(Path(__file__).resolve()), *(["--args", raw] if raw else [])]
    raise SystemExit(subprocess.run(cmd, env=environment, cwd=REPO).returncode)

import modal  # noqa: E402

LOCAL = (REPO / "AGENTS.md").is_file()
image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("git", "ca-certificates", "curl", "build-essential", "pkg-config", "libssl-dev")
    .run_commands(
        "curl -fsSL https://sh.rustup.rs | sh -s -- -y --profile minimal --default-toolchain stable",
        f"git clone {MUKADE_REPO} /tmp/mukade && cd /tmp/mukade && git checkout {MUKADE_COMMIT} && "
        "/root/.cargo/bin/cargo build --release --locked -p mukade --bin mukade && "
        "mkdir -p /opt/mukade && cp target/release/mukade /opt/mukade/mukade && chmod +x /opt/mukade/mukade && "
        "rm -rf /tmp/mukade /root/.cargo /root/.rustup",
    )
    .pip_install("pytest", "mcp>=2.0.0,<3", "keyring>=25", "jsonschema==4.26.0")
    .run_commands(FETCH_SECRETLINT, f"chmod +x {SECRETLINT[2]}")
)
if LOCAL:
    image = image.pip_install_from_requirements(str(REPO / "daodan/core/requirements.txt"))
    skipped = ["**/__pycache__/**", "**/node_modules/**", "**/.pytest_cache/**", "**/.cache/**"]
    for folder in ("daodan", "plugins", "tests"):
        image = image.add_local_dir(REPO / folder, f"{REMOTE}/{folder}", ignore=skipped)
    for file in ("AGENTS.md", "pyproject.toml", ".mukade/endpoints.json", ".mukade/.gitignore", ".mukade/README.md",
                 "benchmarks/service-hosts/cases.json", "benchmarks/service-hosts/corpus.py",
                 "benchmarks/service-hosts/review.py", "benchmarks/service-hosts/judgement.py",
                 "examples/streamlit-uber-pickups/source.json", "examples/streamlit-uber-pickups/commands.json",
                 "examples/microblog/source.json", "examples/microblog/commands.json"):
        image = image.add_local_file(REPO / file, f"{REMOTE}/{file}")

app = modal.App("daodan-live-llm", image=image)
READER_SECONDS = 30 * 60
# Leave the inference budget intact. The worker needs time to stop a child, check citations and return its results.
READER_HARD_LIMIT = READER_SECONDS + 120


# Imported by the corpus harness. Its untrusted project VMs never receive the model secret.
@app.function(cpu=2, memory=4096, timeout=READER_HARD_LIMIT, max_containers=1,
              secrets=[modal.Secret.from_name("daodan-llm")])
def infer_commands(source: dict, given: dict, endpoint: str = "janura-bench") -> dict:
    from time import monotonic

    deadline = monotonic() + READER_SECONDS
    sys.path.insert(0, REMOTE)
    sys.path.insert(0, f"{REMOTE}/tests")
    import corpus_reader
    import llm_gateway
    from daodan.core import snapshot
    from daodan.core.delegated_tasks import commands
    from real_build_tools import checkout_source

    with tempfile.TemporaryDirectory() as folder:
        project = Path(folder) / "project"
        checkout_source(project, source)
        engine = llm_gateway.remote_engine(endpoint, seconds=300, mukade_path="/opt/mukade/mukade",
                                           data_dir=Path(folder) / "mukade-config")
        manifest = Path(folder) / "snapshot" / "manifest.sqlite"
        snapshot.read_project(project, manifest)
        with commands._read(manifest, {}) as (checked, _found, _marks, _why):
            return corpus_reader.read(given, checked, engine, source["commit"], deadline=deadline)


@app.function(
    cpu=2,
    memory=4096,
    timeout=900,
    secrets=[modal.Secret.from_name("daodan-llm")],
    single_use_containers=True,
)
def run_live(arguments: list[str]) -> int:
    subprocess.run(["git", "init", "-q", REMOTE], check=False)
    # Mukade refuses a MUKADE_DATA_DIR inside a git repository: stage endpoints.json under /tmp.
    external_mukade = Path("/tmp/daodan-mukade-data")
    external_mukade.mkdir(parents=True, exist_ok=True)
    (external_mukade / "endpoints.json").write_bytes(Path(REMOTE, ".mukade/endpoints.json").read_bytes())
    command = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", *arguments]
    print("$", shlex.join(command), flush=True)
    environment = {
        **os.environ,
        "PYTHONUTF8": "1",
        "DAODAN_LIVE_LLM": "1",
        "DAODAN_MUKADE": "/opt/mukade/mukade",
        "DAODAN_SECRETLINT": SECRETLINT[2],
        "MUKADE_DATA_DIR": str(external_mukade),
    }
    return subprocess.run(command, cwd=REMOTE, env=environment).returncode


@app.local_entrypoint()
def main(args: str = "tests/test_llm_gateway.py -m live_llm -v"):
    code = run_live.remote(shlex.split(args))
    if code:
        raise SystemExit(code)
