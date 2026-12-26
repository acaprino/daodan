"""The tests that need a container engine (`DAODAN_<NAME>_SMOKE=1`), on Modal: pytest over the checkout in a VM
Sandbox running Daodan's own Kiri as root (`daodan.core.kiri_linux`, Phase B1). `tests/modal_pytest.py` has no VM
kernel/engine, and those tests skip there. Modal is no longer used: this launcher waits for its conversion (docs/backlog.md, section 8).
On GitHub Actions they start with `windows-containers.yml` (docs/development.md, «Real proofs»).

    modal run tests/modal_engine_pytest.py --smoke CONTAINER --args "tests/test_codebase_map_container.py -k RealEngineSmokeTest -q"
    modal run tests/modal_engine_pytest.py --smoke CLANG --args "tests/test_codebase_map_indexers_clang.py -k smoke -q"
    modal run tests/modal_engine_pytest.py --command "python benchmarks/box-context/native.py /tmp/corsa7 --out report.json" --fetch report.json
    modal run tests/modal_engine_pytest.py --command "python benchmarks/stack-review/discover.py atuin" \
        --fetch benchmarks/stack-review/inputs/atuin.json

Daodan's runs go through `container.find_engine()` -> `kiri_linux.start()` (no Docker or Podman is installed): the
preparation behind Daodan's proxy on its internal network, the execution with no network. The output is streamed and
the process exit code is preserved. A `--command` gets `examples/` and the folder of each benchmark it names (box-context
when it names none); `--fetch` takes paths separated by commas. `--keep-sandbox` leaves a successful benchmark's VM
available for replay until it is terminated.
"""
from __future__ import annotations

import json
import shlex
from pathlib import Path

import modal

REPO = Path(__file__).resolve().parents[1]
REMOTE = "/repo"

# What Kiri needs in the VM, before any file of the checkout (benchmarks/ui-vision/modal_kiri.py layers on it).
base = (modal.Image.debian_slim(python_version="3.13")
        .apt_install("ca-certificates", "coreutils", "findutils", "iproute2", "nftables",
                     "procps", "kmod", "util-linux", "xz-utils", "git")
        .pip_install("pytest", "jsonschema==4.26.0"))
image = base
if (REPO / "AGENTS.md").is_file():
    # The VM imports Daodan's preparation code before it starts Kiri. Keep its dependencies in sync.
    image = image.pip_install_from_requirements(str(REPO / "daodan/core/requirements.txt"))
    for folder in ("daodan", "tests"):
        image = image.add_local_dir(REPO / folder, f"{REMOTE}/{folder}", copy=True,
                                    ignore=["**/__pycache__/**", "**/node_modules/**", "**/.pytest_cache/**"])
app = modal.App("daodan-engine-tests", image=image)


@app.local_entrypoint()
def main(args: str = "", smoke: str = "", report: str = "", command: str = "", fetch: str = "",
         keep_sandbox: bool = False):
    if command and (args or smoke or report):
        raise SystemExit("--command runs independently of the pytest arguments")
    if not command and not smoke:
        raise SystemExit("use --smoke to run pytest, or --command for a benchmark")
    if keep_sandbox and not (command and fetch):
        raise SystemExit("--keep-sandbox needs a benchmark command and a result to fetch")
    mounted = image
    cases = {"MODULE_RUNTIME": ("solid-hackernews", "spring-petclinic"),
             "DOTENV": ("microblog", "full-stack-fastapi"),
             "CI_PACKAGES": ("normcap", "healthchecks"), "NORMCAP": ("normcap",), "NORMCAP_DBUS": ("normcap",)}
    for case in cases.get(smoke.upper(), ()):
        source = f"examples/{case}/source.json"
        mounted = mounted.add_local_file(REPO / source, f"{REMOTE}/{source}", copy=True)
    if command:
        # The benchmarks a command names: its words are paths, no grammar to parse (a word split, not a reader).
        named = sorted({"/".join(word.split("/")[:2]) for word in shlex.split(command)
                        if word.startswith("benchmarks/") and (REPO / "/".join(word.split("/")[:2])).is_dir()})
        folders = (("benchmarks/zap-proxy",) if "benchmarks/zap-proxy" in named
                   else (*(named or ["benchmarks/box-context"]), "examples"))
        for folder in folders:
            mounted = mounted.add_local_dir(REPO / folder, f"{REMOTE}/{folder}", copy=True,
                                            ignore=["**/__pycache__/**", "**/node_modules/**", "**/.pytest_cache/**"])
    boxes = modal.App.lookup("daodan-engine-tests-boxes", create_if_missing=True)
    box = modal.Sandbox.create(image=mounted, app=boxes, cpu=4, memory=16384, timeout=3600, runtime="vm")
    results = []
    retained = False
    try:
        argv = (shlex.split(command) if command
                else ["python", "-B", "-m", "pytest", "-p", "no:cacheprovider", "-s", *shlex.split(args)])
        flags = [f"DAODAN_{smoke.upper()}_SMOKE=1"] if smoke else []
        print("$", shlex.join(argv), flush=True)
        process = box.exec(
            "env", "-u", "DAODAN_SHARED_DIR", "-u", "XDG_CACHE_HOME", "HOME=/root",
            f"PYTHONPATH={REMOTE}", *flags, *argv, workdir=REMOTE, timeout=3300,
        )
        if command and fetch:
            print("KIRI_EXEC", box.object_id, process.object_id, flush=True)
        pending = ""
        for chunk in process.stdout:
            print(chunk, end="", flush=True)
            if report:
                *lines, pending = (pending + chunk).split("\n")
                for line in lines:
                    if line.startswith("BUILD_TOOL_RESULT "):
                        results.append(json.loads(line.removeprefix("BUILD_TOOL_RESULT ")))
        code = process.wait()
        err = process.stderr.read()[-3000:]
        if err:
            print(err, flush=True)
        for target in (Path(one) for one in fetch.split(",") if one):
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
