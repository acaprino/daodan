"""Live LLM test runner on Modal (Linux container) backed by the portable Mukade config (`.mukade/endpoints.json`).

    python tests/modal_pytest.py --live-llm                                # runs tests/test_llm_gateway.py -m live_llm
    python tests/modal_pytest.py --live-llm tests/test_llm_gateway.py -v   # custom pytest args
    modal run tests/modal_live_llm.py --args "tests/test_llm_gateway.py -m live_llm -v"

Requires Modal secret `daodan-llm` containing `DAODAN_API_KEY`. Kept in its own Modal app/image so regular
offline `tests/modal_pytest.py` runs never compile or download `mukade`.
"""
from __future__ import annotations

import json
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

# Pinned `acaprino/mukade` commit (`v0.1.1`: `--endpoint`, `--schema`, `--mcp`).
# Built inside Modal's Linux cloud container image (cached layer; never compiled on the owner's machine).
MUKADE_REPO = "https://github.com/acaprino/mukade.git"
MUKADE_COMMIT = "87bf862bc6d746d6f4c916e6752830bc42b4b4ac"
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
    .pip_install(
        "pytest",
        "mcp>=2.0.0,<3",
        "tree-sitter==0.26.0",
        "tree-sitter-language-pack==1.13.5",
        "sqlglot>=30",
        "keyring>=25",
        "PyYAML>=6",
        "protobuf==7.36.2",
        "pip-requirements-parser==32.0.1",
        "jsonpointer==3.0.0",
        "jsonschema==4.26.0",
    )
    .run_commands(FETCH_SECRETLINT, f"chmod +x {SECRETLINT[2]}")
)
if LOCAL:
    skipped = ["**/__pycache__/**", "**/node_modules/**", "**/.pytest_cache/**", "**/.cache/**"]
    for folder in ("daodan", "plugins", "tests"):
        image = image.add_local_dir(REPO / folder, f"{REMOTE}/{folder}", ignore=skipped)
    for file in ("AGENTS.md", "pyproject.toml", ".mukade/endpoints.json", ".mukade/.gitignore", ".mukade/README.md",
                 "examples/streamlit-uber-pickups/source.json", "examples/streamlit-uber-pickups/commands.json",
                 "examples/microblog/source.json", "examples/microblog/commands.json"):
        image = image.add_local_file(REPO / file, f"{REMOTE}/{file}")

app = modal.App("daodan-live-llm", image=image)


# Imported by the corpus harness. Its untrusted project VMs never receive the model secret.
@app.function(cpu=2, memory=4096, timeout=1800, max_containers=1,
              secrets=[modal.Secret.from_name("daodan-llm")])
def infer_commands(source: dict, given: dict, compare_call: int = 0) -> dict:
    from dataclasses import replace
    from time import monotonic

    sys.path.insert(0, REMOTE)
    sys.path.insert(0, f"{REMOTE}/tests")
    import llm_gateway
    from daodan.core import boxes, snapshot
    from daodan.core.boxes import commands
    from real_build_tools import checkout_source

    with tempfile.TemporaryDirectory() as folder:
        project = Path(folder) / "project"
        checkout_source(project, source)
        engine = llm_gateway.remote_engine(llm_gateway.BENCH_PROFILE, seconds=300, mukade_path="/opt/mukade/mukade",
                                           data_dir=Path(folder) / "mukade-config")
        manifest = Path(folder) / "snapshot" / "manifest.sqlite"
        snapshot.read_project(project, manifest)
        calls = []
        retries = 0

        def on_event(kind, **fields):
            nonlocal retries
            if kind == "retry":
                retries += 1
                print("KIRI_LLM_REQUEST " + json.dumps({"profile": llm_gateway.BENCH_PROFILE,
                      "project_commit": source["commit"], "call": len(calls) + 1, "event": "retry", **fields}), flush=True)

        def read_units(given, ask, project):
            def timed(system, schema, text):
                started = monotonic()
                request = {"profile": llm_gateway.BENCH_PROFILE, "project_commit": source["commit"],
                           "call": len(calls) + 1}
                print("KIRI_LLM_REQUEST " + json.dumps({**request, "event": "start"}), flush=True)
                before = retries
                answer = ask(system, schema, text)
                outcome = {"answered": answer is not None, "seconds": round(monotonic() - started, 2),
                           "attempts": 1 + retries - before}
                calls.append(outcome)
                print("KIRI_LLM_REQUEST " + json.dumps({**request, "event": "end", **outcome}), flush=True)
                return answer

            return commands.asked(given, timed, project, workers=1)

        with commands._read(manifest, {}) as (checked, _found, _marks, _why):
            if compare_call:
                from copy import copy

                measures = []
                index = 0

                class Compared(Exception):
                    pass

                class Compare:
                    DECODES = engine.DECODES
                    NAME = engine.NAME

                    def run(self, task, say, cancelled):
                        nonlocal index
                        index += 1
                        if index != compare_call:
                            return engine.run(task, say, cancelled)
                        for effort in ("", "low"):
                            candidate = copy(engine)
                            candidate.effort = effort
                            started = monotonic()
                            outcome = candidate.run(task, say, cancelled)
                            used = None
                            if outcome["state"] == "done":
                                try:
                                    used, _ = boxes.well_formed(boxes.answer_of(outcome["text"]), task["schema"])
                                except ValueError:
                                    pass
                            cause = (outcome.get("cause") or "").lower()
                            label = ("usable" if used is not None else "output_limit" if "output limit" in cause
                                     else "http_error" if "http" in cause else "unusable")
                            measures.append({"effort": effort or "default", "outcome": label,
                                             "seconds": round(monotonic() - started, 2)})
                        raise Compared

                try:
                    boxes.run(replace(commands.BOX, asked=read_units), given, Compare(), checked)
                except Compared:
                    pass
                return {"call": compare_call, "results": measures}
            result = boxes.run(replace(commands.BOX, asked=read_units), given, engine, checked, say=on_event)
        result["gateway"] = {"profile": llm_gateway.BENCH_PROFILE, "timeout_seconds": engine.seconds, "calls": calls}
        return result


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
