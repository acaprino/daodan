"""The recorder from the command's environment: a script that runs the tests, under each observer, on a real container.

    modal run benchmarks/any-command/modal_any_command.py                       # every case
    modal run benchmarks/any-command/modal_any_command.py --cases python,go     # some

Each case (`driver.RECORDS`) is a fixture of `fixtures/` whose `scripts/check.sh` runs its tests the project's own
way. In a Modal VM Sandbox with Docker's daemon (the model of `benchmarks/project-model/modal_engine.py`),
`driver.py` runs the observer's `observe` with its own command (`direct`) and with the script in its place
(`driver.VARIANTS`), all through `container.run_in_container`; the cases run at once, one sandbox each. A variant
gives the same rows when its sites are the direct run's, one for one (the join places sites on the snapshot's
references by position alone, `dynamic.join`). Writes `results/<case>.json` and prints one line per variant.
"""
from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DOCKER = "https://download.docker.com/linux/static/stable/x86_64/docker-29.10.0.tgz"
CASES = ("python", "javascript", "go", "rust", "clang", "maven", "gradle", "dotnet")

image = (modal.Image.debian_slim(python_version="3.13")
         .apt_install("ca-certificates", "curl", "iptables", "xz-utils", "procps", "git")
         .pip_install("tree-sitter==0.26.0", "tree-sitter-language-pack==1.13.5", "sqlglot>=30", "PyYAML>=6",
                      "jsonpointer==3.0.0", "pip-requirements-parser==32.0.1")
         .run_commands(f"curl -fsSL {DOCKER} -o /tmp/d.tgz && mkdir -p /opt/docker && "
                       "tar -xzf /tmp/d.tgz -C /opt/docker --strip-components=1")
         .add_local_dir(REPO / "daodan/core", "/daodan/map/core", copy=True, ignore=["**/__pycache__/**"])
         .add_local_dir(REPO / "daodan/data", "/daodan/map/data", copy=True)
         .add_local_dir(HERE / "fixtures", "/daodan/fixtures", copy=True)
         .add_local_file(HERE / "driver.py", "/daodan/driver.py", copy=True))
app = modal.App("daodan-any-command", image=image)


def key(site: dict) -> str:
    return json.dumps({**site, "callees": sorted(json.dumps(callee, sort_keys=True) for callee in site["callees"])},
                      sort_keys=True)


def judged(results: list[dict]) -> list[dict]:
    """Each variant against its case's direct run: the same sites, or which are missing and which are new."""
    direct = next((item for item in results if item["variant"] == "direct"), None)
    base = {key(site) for site in (direct or {}).get("sites", ())}
    for item in results:
        mine = {key(site) for site in item.get("sites", ())}
        tests = [{k: run.get(k) for k in ("state", "exit_code", "tests", "packages", "seconds")} for run in item["runs"] or ()]
        item["verdict"] = {"sites": len(mine), "same": bool(base) and mine == base,
                           "missing": sorted(base - mine)[:20], "new": sorted(mine - base)[:20], "tests": tests,
                           "gaps": sorted({gap.get("kind") for gap in item.get("gaps") or ()})}
    return results


def run_case(case: str) -> list[dict]:
    boxes = modal.App.lookup("daodan-any-command-boxes", create_if_missing=True)
    box = modal.Sandbox.create(image=image, app=boxes, cpu=4, memory=16384, timeout=7200,
                               experimental_options={"vm_runtime": True})  # as `modal_pipeline.VM`: client 1.5 and 1.6
    found, started = [], time.monotonic()
    try:
        box.exec("sh", "-c", "PATH=/opt/docker:$PATH nohup dockerd > /tmp/dockerd.log 2>&1 &")
        for _ in range(90):
            if box.exec("/opt/docker/docker", "info", timeout=30).wait() == 0:
                break
            time.sleep(1)
        process = box.exec("python", "/daodan/driver.py", case, timeout=7000)
        # the stream comes in chunks, not lines: two lines can share one, a long one span several
        for line in "".join(process.stdout).splitlines():
            if line.startswith("RESULT "):
                found.append(json.loads(line[len("RESULT "):]))
                print(case, "RESULT", found[-1]["variant"], found[-1]["state"], flush=True)
            else:
                print(case, line.rstrip()[:400], flush=True)
        code = process.wait()
        print(case, "driver exit", code, process.stderr.read()[-3000:], flush=True)
    finally:
        box.terminate()
    print(case, f"{(time.monotonic() - started) / 60:.1f} minutes in the sandbox", flush=True)
    return judged(found)


@app.local_entrypoint()
def main(cases: str = ""):
    wanted = [case for case in cases.split(",") if case] or list(CASES)
    unknown = sorted(set(wanted) - set(CASES))
    if unknown:
        raise SystemExit(f"no case {', '.join(unknown)}: one of {', '.join(CASES)}")
    with ThreadPoolExecutor(len(wanted)) as pool:
        done = dict(zip(wanted, pool.map(run_case, wanted)))
    (HERE / "results").mkdir(exist_ok=True)
    for case, results in done.items():
        (HERE / "results" / f"{case}.json").write_text(json.dumps(results, indent=1, default=str) + "\n",
                                                        encoding="utf-8")
        for item in results:
            verdict = item["verdict"]
            print(f"{case:10} {item['variant']:30} {item['state']:7} sites {verdict['sites']:3} "
                  f"same {str(verdict['same']):5} {item['minutes']:6} min tests {verdict['tests']} "
                  f"gaps {verdict['gaps']}")
