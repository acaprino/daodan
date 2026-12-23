"""Run Step 4 with its model sources on the cases of `cases.json` (or `--only`), `--repeat` times each, every run in a
Modal VM of its own (Kiri needs cgroup v2, which a cloud session lacks), and keep one result per run in `--out/full`
for `compare.py`. Every public host a model command asks for is allowed once for that run's analysis and recorded
(`discovery._answers`); no host is added to any preapproved list. Started from a cloud session or the owner's
computer, never from GitHub Actions, and only when the owner asks for it (AGENTS.md, «Modal si lancia da qui»):

    uv run --with 'modal[api-proxy-support]' modal run benchmarks/module-discovery/modal_discovery.py \\
        --out <folder> [--only a,b] [--repeat 3] [--parallel 15]
"""
from __future__ import annotations

import contextlib
import json
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DRIVER = "/repo/benchmarks/module-discovery/discovery.py"
LIMIT = 3600  # seconds for one run: snapshot, stack and every model source of the pre-map (`container_runner.SECONDS`
# bounds each source at 1800)

image = (modal.Image.debian_slim(python_version="3.13")
         .apt_install("ca-certificates", "coreutils", "findutils", "iproute2", "nftables", "procps", "kmod",
                      "util-linux", "xz-utils", "git")
         .pip_install_from_pyproject(str(REPO / "pyproject.toml"))
         .add_local_dir(REPO / "daodan", "/repo/daodan", copy=True, ignore=["**/__pycache__/**"])
         .add_local_file(REPO / "tests" / "real_build_tools.py", "/repo/tests/real_build_tools.py", copy=True)
         .add_local_file(HERE / "discovery.py", DRIVER, copy=True))
app = modal.App("daodan-module-discovery", image=image)


def _selected(only: str) -> list[dict]:
    listed = [one["case"] for one in json.loads((HERE / "cases.json").read_text(encoding="utf-8"))["cases"]]
    names = [name for name in only.split(",") if name] or listed
    unknown = [name for name in names if not (REPO / "examples" / name / "source.json").is_file()]
    if unknown:  # before any VM is paid
        raise SystemExit(f"unknown cases: {', '.join(unknown)}")
    return [{"case": name, **json.loads((REPO / "examples" / name / "source.json").read_text(encoding="utf-8"))}
            for name in names]


def _run(boxes, source: dict, *, vm_image=image, driver=DRIVER, limit=LIMIT) -> dict:
    """One run of a benchmark driver in a fresh VM; a VM that fails is the run's `blocked` state with its cause."""
    started, box = time.monotonic(), None
    try:
        box = modal.Sandbox.create(app=boxes, image=vm_image, runtime="vm", cpu=4, memory=16384,
                                   timeout=limit if driver == DRIVER else limit + 120)
        repo = {"repo": source["repo"], "commit": source["commit"]}
        process = box.exec("env", "PYTHONPATH=/repo", "python", "-B", driver, json.dumps(repo), "full",
                           workdir="/repo", timeout=limit)
        print("KIRI_EXEC", box.object_id, process.object_id, source["commit"], flush=True)
        # Drivers emit their result at exit. An idle stdout stream can be reset during a long build.
        # Check the same execution until Modal reports its exit or the exec timeout, then read it once.
        while (code := process.poll()) is None:
            time.sleep(5)
        output = process.stdout.read()
        for line in reversed(output.splitlines()):
            if line.startswith("RESULT "):
                return {**json.loads(line.removeprefix("RESULT ")), "vm_seconds": round(time.monotonic() - started)}
        seconds = round(time.monotonic() - started)
        stopped = f"stopped at the {limit} s limit, " if seconds >= limit else ""  # Modal's timeout leaves no output
        return {"state": "blocked", "cause": f"{stopped}exit {code}: {process.stderr.read()[-1500:]}",
                "vm_seconds": seconds}
    except Exception as error:
        return {"state": "blocked", "cause": f"{type(error).__name__}: {error}"[:1500],
                "vm_seconds": round(time.monotonic() - started)}
    finally:
        if box is not None:
            with contextlib.suppress(Exception):
                box.terminate()


@app.local_entrypoint()
def main(out: str, only: str = "", repeat: int = 3, parallel: int = 15):
    target = Path(out) / "full"
    target.mkdir(parents=True, exist_ok=True)
    revision = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
    if subprocess.check_output(["git", "-C", str(REPO), "status", "--porcelain", "--", "daodan"], text=True).strip():
        revision += "+dirty"  # the image carries the files on disk, not the commit
    runs = [(source, run) for source in _selected(only) for run in range(1, repeat + 1)
            if not (target / f"{source['case']}-{run}.json").is_file()]  # a lost run is redone alone
    boxes = modal.App.lookup("daodan-module-discovery-vms", create_if_missing=True)
    with ThreadPoolExecutor(max_workers=max(1, min(parallel, len(runs)))) as pool:
        waiting = {pool.submit(_run, boxes, source): (source, run) for source, run in runs}
        for done in as_completed(waiting):
            source, run = waiting[done]
            row = {"case": source["case"], "commit": source["commit"], "mode": "full", "run": run,
                   "daodan": revision, **done.result()}
            (target / f"{source['case']}-{run}.json").write_text(json.dumps(row, ensure_ascii=False),
                                                                 encoding="utf-8")
            print("RUN " + json.dumps({key: row.get(key) for key in ("case", "run", "state", "cause", "seconds",
                                                                     "vm_seconds")}), flush=True)
