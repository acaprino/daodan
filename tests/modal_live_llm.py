"""Live LLM test runner on Modal (Linux container) backed by the portable Mukade config (`.mukade/endpoints.json`).
Modal is no longer used: this launcher waits for its conversion (docs/backlog.md, section 8).

    python tests/modal_pytest.py --live-llm                                # runs tests/test_llm_gateway.py -m live_llm
    python tests/modal_pytest.py --live-llm tests/test_llm_gateway.py -v   # custom pytest args
    modal run tests/modal_live_llm.py --args "tests/test_llm_gateway.py -m live_llm -v"

Requires Modal secret `daodan-llm` containing `JANURA_LLM_API_KEY` for Janura or `OPENROUTER_API_KEY` for OpenRouter.
Kept in its own Modal app/image so regular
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

# Pin the same release as `MUKADE_VERSION` in `daodan/core/engines.py` (tag `v0.1.22`).
# The default Linux build has the chat and the remote calls in `mukade` itself.
# Built inside Modal's Linux cloud container image (cached layer; never compiled on the owner's machine).
MUKADE_REPO = "https://github.com/acaprino/mukade.git"
MUKADE_REF = "v0.1.22"
if __name__ == "__main__":
    environment = {key: value for key, value in os.environ.items() if key not in PROXIES}
    environment.update(PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    raw = shlex.join(sys.argv[1:])
    cmd = ["modal", "run", str(Path(__file__).resolve()), *(["--args", raw] if raw else [])]
    raise SystemExit(subprocess.run(cmd, env=environment, cwd=REPO).returncode)

import modal  # noqa: E402

LOCAL = (REPO / "AGENTS.md").is_file()
# The build of the pinned Mukade at /opt/mukade/mukade, also layered by benchmarks/ui-vision/modal_kiri.py.
MUKADE_PACKAGES = ("git", "ca-certificates", "curl", "build-essential", "pkg-config", "libssl-dev")
MUKADE_BUILD = (
    "curl -fsSL https://sh.rustup.rs | sh -s -- -y --profile minimal --default-toolchain stable",
    f"git clone {MUKADE_REPO} /tmp/mukade && cd /tmp/mukade && git checkout {MUKADE_REF} && "
    "/root/.cargo/bin/cargo build --release --locked -p mukade --bin mukade && "
    "mkdir -p /opt/mukade && cp target/release/mukade /opt/mukade/mukade && chmod +x /opt/mukade/mukade && "
    "rm -rf /tmp/mukade /root/.cargo /root/.rustup",
)
image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install(*MUKADE_PACKAGES)
    .run_commands(*MUKADE_BUILD)
    # the secret check is Daodan's engine, in the process: its two libraries, as `pyproject.toml` pins them
    .pip_install("pytest", "mcp>=2.0.0,<3", "keyring>=25", "jsonschema==4.26.0", "google-re2==1.1.20261208",
                 "pyahocorasick==2.3.1")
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
    # The stack review's arms read only their frozen inputs and labels: whatever of them is there.
    review = REPO / "benchmarks/stack-review"
    for file in sorted([*review.glob("*.py"), *review.glob("cases.json"), *review.glob("inputs/*.json")]):
        image = image.add_local_file(file, f"{REMOTE}/{file.relative_to(REPO).as_posix()}")

app = modal.App("daodan-live-llm", image=image)
READER_SECONDS = 30 * 60
# Leave the inference budget intact. The worker needs time to stop a child, check citations and return its results.
READER_HARD_LIMIT = READER_SECONDS + 120


# Imported by the corpus harness. Its untrusted project VMs never receive the model secret. One container unless the
# launcher asks for more readers at once (`KIRI_READERS`, `modal_corpus.main`): the internal gateway has one model slot.
@app.function(cpu=2, memory=4096, timeout=READER_HARD_LIMIT, max_containers=int(os.environ.get("KIRI_READERS") or 1),
              secrets=[modal.Secret.from_name("daodan-llm")])
def infer_commands(source: dict, given: dict, endpoint: str = "janura-bench", *, compare_call: int = 0,
                   output_trial: dict | None = None,
                   runnable_given: dict | None = None, revision: dict | None = None) -> dict:
    """The command reader's record on `given`. With `revision` (`{record, reports}`: the planner's record and Kiri's
    report of each folder that failed), a correction round: only the units those reports name are asked
    (`module_commands.revised`), and the record comes back with their plans laid over it (`joined`), this round's
    calls as its `gateway` and how the round itself ended as `round`."""
    from time import monotonic

    deadline = monotonic() + READER_SECONDS
    sys.path.insert(0, REMOTE)
    sys.path.insert(0, f"{REMOTE}/tests")
    import corpus_reader
    import llm_gateway
    from daodan.core import snapshot
    from daodan.core.delegated_tasks import commands
    from real_build_tools import checkout_source

    per_module = isinstance(given.get("modules"), dict)
    with tempfile.TemporaryDirectory() as folder:
        project = Path(folder) / "project"
        checkout_source(project, source)
        engine = llm_gateway.remote_engine(endpoint, seconds=300, mukade_path="/opt/mukade/mukade",
                                           data_dir=Path(folder) / "mukade-config")
        manifest = Path(folder) / "snapshot" / "manifest.sqlite"
        snapshot.read_project(project, manifest)
        with commands._read(manifest, {}, include_source=per_module) as (checked, _found, _marks, _why):
            if output_trial is not None:
                return corpus_reader.compare_output(given, checked, engine, source["commit"], deadline=deadline,
                                                    reverse=output_trial["reverse"], inventory=output_trial["inventory"])
            if revision is not None:
                from daodan.core.delegated_tasks import module_commands
                record = revision["record"]
                asked = module_commands.revised(given, record, revision["reports"])
                if not asked["modules"]:  # no unit of the record planned those folders: nothing to ask
                    return {**record, "gateway": {"profile": endpoint, "calls": []}, "round": {"state": "ran", "units": []}}
                again = corpus_reader.read(asked, checked, engine, source["commit"], deadline=deadline)
                return {**module_commands.joined(record, again), "gateway": again["gateway"],
                        "round": {"state": again["state"], "gaps": again["gaps"], "units": sorted(asked["modules"])}}
            return corpus_reader.read(given, checked, engine, source["commit"], deadline=deadline,
                                      compare_call=compare_call, runnable_given=runnable_given)


@app.function(
    cpu=2,
    memory=4096,
    timeout=1800,  # a stack-review invocation: up to eight calls of about two minutes (benchmarks/stack-review/ask.py)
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
        "MUKADE_DATA_DIR": str(external_mukade),
    }
    return subprocess.run(command, cwd=REMOTE, env=environment).returncode


@app.local_entrypoint()
def main(args: str = "tests/test_llm_gateway.py -m live_llm -v"):
    code = run_live.remote(shlex.split(args))
    if code:
        raise SystemExit(code)
