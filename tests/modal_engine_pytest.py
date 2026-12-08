"""The tests that need a container engine (`DAODAN_<NAME>_SMOKE=1`), on Modal: pytest over the checkout in a VM
Sandbox. `tests/modal_pytest.py` has no engine, and those tests skip there.

Stopped: Daodan's engine is only its own Kiri, which runs only on Windows today, and on Linux
`container.find_engine()` gives the `NO_KIRI_HERE` gap. Until Kiri runs on Linux the harness stops before it starts
a sandbox, and the smokes run by hand on Windows. The Docker below is what it ran before and is not Daodan's engine.

    modal run tests/modal_engine_pytest.py --smoke CLANG --args "tests/test_codebase_map_indexers_clang.py -k smoke -q"
    modal run tests/modal_engine_pytest.py --command "python benchmarks/box-context/native.py /tmp/corsa7 --out report.json" --fetch report.json

Daodan's runs go through `container.find_engine()`: the preparation behind Daodan's proxy on its internal network,
the execution with no network. The output is streamed and the process exit code is preserved. `--keep-sandbox`
leaves a successful benchmark's VM available for replay until it is terminated.
"""
from __future__ import annotations

import inspect
import json
import shlex
import time
from pathlib import Path

import modal

REPO = Path(__file__).resolve().parents[1]
DOCKER = "https://download.docker.com/linux/static/stable/x86_64/docker-29.10.0.tgz"
REMOTE = "/repo"
# Daodan's engine is only its own Kiri, which does not run on Linux yet (docs/backlog.md, «Kiri di Daodan su ogni
# sistema operativo»): a Docker started here would not be Daodan's engine, so no sandbox starts until it does.
STOPPED = "Daodan's Kiri does not run on Linux yet, and Daodan never uses Docker: no sandbox is started"

image = (modal.Image.debian_slim(python_version="3.13")
         .apt_install("ca-certificates", "curl", "iptables", "xz-utils", "procps", "git")
         .pip_install("pytest", "tree-sitter==0.26.0", "tree-sitter-language-pack==1.13.5", "sqlglot>=30", "PyYAML>=6",
                      "protobuf==7.36.2", "pip-requirements-parser==32.0.1", "jsonpointer==3.0.0", "jsonschema==4.26.0")
         .run_commands(f"curl -fsSL {DOCKER} -o /tmp/d.tgz && mkdir -p /opt/docker && "
                       "tar -xzf /tmp/d.tgz -C /opt/docker --strip-components=1"))
if (REPO / "AGENTS.md").is_file():
    for folder in ("daodan", "tests"):
        image = image.add_local_dir(REPO / folder, f"{REMOTE}/{folder}", copy=True,
                                    ignore=["**/__pycache__/**", "**/node_modules/**", "**/.pytest_cache/**"])
app = modal.App("daodan-engine-tests", image=image)


@app.local_entrypoint()
def main(args: str = "", smoke: str = "", report: str = "", command: str = "", fetch: str = "",
         keep_sandbox: bool = False):
    raise SystemExit(STOPPED)
    if command and (args or smoke or report):
        raise SystemExit("--command runs independently of the pytest arguments")
    if not command and not smoke:
        raise SystemExit("use --smoke to run pytest, or --command for a benchmark")
    if keep_sandbox and not (command and fetch):
        raise SystemExit("--keep-sandbox needs a benchmark command and a result to fetch")
    mounted = image
    if command:
        for folder in ("benchmarks/box-context", "examples"):
            mounted = mounted.add_local_dir(REPO / folder, f"{REMOTE}/{folder}", copy=True,
                                            ignore=["**/__pycache__/**", "**/node_modules/**", "**/.pytest_cache/**"])
    boxes = modal.App.lookup("daodan-engine-tests-boxes", create_if_missing=True)
    vm = ({"runtime": "vm"} if "runtime" in inspect.signature(modal.Sandbox.create).parameters
          else {"experimental_options": {"vm_runtime": True}})
    box = modal.Sandbox.create(image=mounted, app=boxes, cpu=4, memory=16384, timeout=3600, **vm)
    results = []
    retained = False
    try:
        box.exec("sh", "-c", "PATH=/opt/docker:$PATH nohup dockerd > /tmp/dockerd.log 2>&1 &")
        for _ in range(90):
            if box.exec("/opt/docker/docker", "info", timeout=30).wait() == 0:
                break
            time.sleep(1)
        argv = (shlex.split(command) if command
                else ["python", "-B", "-m", "pytest", "-p", "no:cacheprovider", "-s", *shlex.split(args)])
        flags = [f"DAODAN_{smoke.upper()}_SMOKE=1"] if smoke else []
        print("$", shlex.join(argv), flush=True)
        process = box.exec("env", "PATH=/opt/docker:/usr/local/bin:/usr/bin:/bin", *flags,
                           *argv, workdir=REMOTE, timeout=3300)
        pending = ""
        for chunk in process.stdout:
            print(chunk, end="", flush=True)
            if report:
                *lines, pending = (pending + chunk).split("\n")
                for line in lines:
                    if line.startswith("BUILD_TOOL_RESULT "):
                        results.append(json.loads(line.removeprefix("BUILD_TOOL_RESULT ")))
        code = process.wait()
        print(process.stderr.read()[-3000:], flush=True)
        if fetch:
            target = Path(fetch)
            target.parent.mkdir(parents=True, exist_ok=True)
            box.filesystem.copy_to_local(f"{REMOTE}/{target.as_posix()}", str(target))
        if keep_sandbox and code == 0:
            retained = True
            print(f"Sandbox retained for replay: {box.object_id}", flush=True)
    finally:
        if not retained:
            box.terminate()
    if report:
        target = Path(report)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps({"args": args, "returncode": code, "results": results}, indent=2) + "\n",
                          encoding="utf-8")
    if code:
        raise SystemExit(code)
