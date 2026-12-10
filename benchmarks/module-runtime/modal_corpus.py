"""Verify declared starts and tests at the commits pinned in examples, using Kiri in Modal VMs."""
from __future__ import annotations

import contextlib
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urlsplit

REPO = Path(__file__).resolve().parents[2]
DRIVER = "/repo/benchmarks/module-runtime/modal_corpus.py"
MARKER = "DAODAN_CATALOG_VM"
LIMIT = 1800
IMAGE_HOSTS = ("production.cloudfront.docker.com", "ghcr.io", "registry-1.docker.io", "auth.docker.io")


def cases(root: Path, only: str, shard: int, shards: int) -> list[tuple[str, dict]]:
    entries = {path.parent.name: json.loads(path.read_text(encoding="utf-8"))
               for path in sorted((root / "examples").glob("*/source.json"))}
    names = set(only.split(",")) if only else entries.keys()
    if unknown := set(names) - entries.keys():
        raise ValueError(f"unknown examples: {', '.join(sorted(unknown))}")
    if not 0 <= shard < shards:
        raise ValueError("shard must be between zero and shards - 1")
    return [(name, source) for index, (name, source) in enumerate(entries.items())
            if name in names and index % shards == shard]


def _checkout(project: Path, source: dict) -> None:
    repo, commit = source["repo"], source["commit"]
    url = urlsplit(repo)
    if url.scheme != "https" or url.netloc != "github.com" or not re.fullmatch(r"[a-f0-9]{40}", commit):
        raise ValueError("the catalog must name a GitHub repository and a full commit")
    project.mkdir()
    env = {**os.environ, "GIT_LFS_SKIP_SMUDGE": "1", "GIT_TERMINAL_PROMPT": "0"}
    for words in (("init", "-q"), ("fetch", "-q", "--depth=1", repo, commit),
                  ("-c", "core.hooksPath=/dev/null", "checkout", "-q", "--detach", "FETCH_HEAD")):
        subprocess.run(["git", *words], cwd=project, env=env, check=True, timeout=180, capture_output=True)


def _uncovered_tests(project: Path, record: dict, apps: list[dict], folder: Path) -> list[dict]:
    """Run the same declared/conventional suites as the observers for modules without an app verification."""
    from daodan.core import confinement, dynamic, egress, preparation

    covered = {row["path"] for app in apps for row in app.get("tests") or () if row["state"] != "not_run"}
    tested_roots = {app["root"] or "." for app in apps if app.get("tests")
                    and all(row["state"] != "not_run" for row in app["tests"])}
    files = preparation.perimeter_files(project)

    def read(rel: str) -> str | None:
        try:
            found = confinement.read_source(project, project / rel, 2**20)
            return found[1].decode("utf-8", errors="replace") if found else None
        except (OSError, ValueError):
            return None

    results = []
    for adapter in dynamic.observers():
        try:
            planned = adapter.plan(record, files, read)
            planned["runs"] = [run for run in planned["runs"] if run.get("declared_in") not in covered
                               and (run.get("root") or ".") not in tested_roots]
            if not planned["runs"]:
                continue
            with egress.asking(adapter.NAME):
                result = adapter.observe(project, planned, folder / adapter.NAME)
            results.append({key: value for key, value in result.items()
                            if key in ("state", "cause", "runs", "gaps")} | {"runner": adapter.NAME})
        except Exception as error:  # each adapter has its own outcome
            results.append({"runner": adapter.NAME, "state": "blocked", "cause": f"{type(error).__name__}: {error}"})
    return results


def _logs(folder: Path) -> dict:
    """Keep enough of a failed phase's run log to identify the failing tool and its reported reason."""
    paths = sorted(path for path in folder.rglob("*.log")
                   if path.name.startswith(("app-", "build-", "verify-", "prepare", "node-restore", "tests")))
    found = {}
    for path in paths[:24]:
        try:
            with path.open("rb") as stream:
                first = stream.read(1800)
                if path.stat().st_size > 1800:
                    stream.seek(max(1800, path.stat().st_size - 2400))
                    first += b"\n...\n" + stream.read(2400)
            found[path.relative_to(folder).as_posix()] = first.decode("utf-8", errors="replace")
        except OSError:
            continue
    return found


def measure(source: dict) -> dict:
    """Use Daodan's pre-map, app verification, and test observers in the same project sandbox."""
    from daodan.core import container_runner, egress, node_preparation, premap, snapshot
    from daodan.core.dynamic import app, runner

    project, output = Path("/work/project"), Path("/work/result")
    output.mkdir(parents=True)
    started = time.monotonic()
    phase = "checkout"
    try:
        _checkout(project, source)
        phase = "snapshot"
        manifest = output / "snapshot" / "manifest.sqlite"
        snapshot.read_project(project, manifest)
        with node_preparation.analysis(), egress.analysis(str(project)):
            for host in IMAGE_HOSTS:
                egress.respond(host, str(project), "once")
            phase = "premap"
            record = premap.write(manifest, runner=container_runner.runner(manifest))
            phase = "planning"
            planned = app.plan(record, project=project, verify=True)
            phase = "run"
            with egress.asking("app"):
                result = app.observe(project, planned, output / "apps")
            phase = "tests"
            suites = _uncovered_tests(project, record, result["apps"], output / "test-only")
            with egress.asking("dockerfile-stages"):
                stages = runner.stage_tests(project, record, output / "stages") if runner.stage_entries(record) else None
        return {
            "state": result["state"], "cause": result.get("cause"), "seconds": round(time.monotonic() - started, 1),
            "modules": [{"root": unit["root"], "kind": unit["kind"], "name": unit.get("name")} for unit in record["units"]],
            "starts": record.get("starts", []), "declared_tests": record.get("tests", []),
            "apps": result["apps"], "gaps": result["gaps"], "premap_gaps": record.get("gaps", []),
            "test_only": suites, **({"stages": stages} if stages else {}),
            **({"logs": _logs(output)} if result["gaps"] or result["state"] != "ran" else {}),
        }
    except Exception as error:  # a failed checkout or planner still owns a row
        cause = f"{type(error).__name__}: {error}"
        if isinstance(error, subprocess.CalledProcessError) and error.stderr:
            cause = error.stderr.decode("utf-8", errors="replace").strip()
        return {"state": "blocked", "phase": phase, "cause": cause[-1200:], "seconds": round(time.monotonic() - started, 1)}


def brief(row: dict) -> dict:
    apps, gaps = row.get("apps", ()), row.get("gaps", ())
    ready = sum(app["state"] == "ready" for app in apps)
    return {"commit": row["commit"], "state": row["state"], "phase": row.get("phase"),
            "cause": row.get("cause"), "modules": len(row.get("modules", ())), "starts": len(row.get("starts", ())),
            "attempted": len(apps), "ready": ready, "gaps": sorted({gap["kind"] for gap in gaps}),
            "seconds": row.get("seconds")}


if __name__ == "__main__":
    if os.environ.get(MARKER) != "1" or Path(__file__).resolve() != Path(DRIVER):
        raise SystemExit("use modal run benchmarks/module-runtime/modal_corpus.py")
    print("RESULT " + json.dumps(measure(json.loads(sys.argv[1])), ensure_ascii=False), flush=True)
else:
    import modal

    image = (modal.Image.debian_slim(python_version="3.13")
             .apt_install("ca-certificates", "coreutils", "findutils", "iproute2", "nftables", "procps",
                          "kmod", "util-linux", "xz-utils", "git")
             .pip_install_from_pyproject(str(REPO / "pyproject.toml"))
             .add_local_dir(REPO / "daodan", "/repo/daodan", copy=True, ignore=["**/__pycache__/**"])
             .add_local_file(Path(__file__), DRIVER, copy=True))
    app = modal.App("daodan-module-corpus", image=image)

    def _case(boxes, source: dict) -> dict:
        box = None
        started = time.monotonic()
        try:
            box = modal.Sandbox.create(app=boxes, image=image, runtime="vm", cpu=4, memory=16384, timeout=LIMIT + 60)
            process = box.exec("env", "PYTHONPATH=/repo", f"{MARKER}=1", "python", "-B", DRIVER,
                               json.dumps(source), workdir="/repo", timeout=LIMIT)
            output = process.stdout.read()
            code = process.wait()
            result = next((json.loads(line.removeprefix("RESULT ")) for line in reversed(output.splitlines())
                           if line.startswith("RESULT ")), None)
            if result is None:
                result = {"state": "blocked", "phase": "sandbox", "cause": f"exit {code}: {process.stderr.read()[-900:]}"}
            return {**result, "sandbox": box.object_id}
        except Exception as error:
            return {"state": "blocked", "phase": "sandbox", "cause": f"{type(error).__name__}: {error}"[:1000],
                    "seconds": round(time.monotonic() - started, 1)}
        finally:
            if box is not None:
                with contextlib.suppress(Exception):
                    box.terminate()

    @app.local_entrypoint()
    def main(out: str, only: str = "", shard: int = 0, shards: int = 1, parallel: int = 3):
        selected = cases(REPO, only, shard, shards)
        target = Path(out)
        target.parent.mkdir(parents=True, exist_ok=True)
        rows = {}
        build = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()

        def persist() -> None:
            data = {"daodan": build, "shard": shard, "shards": shards, "projects": rows}
            tmp = target.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
            tmp.replace(target)

        persist()
        if not selected:
            return
        boxes = modal.App.lookup("daodan-module-corpus-vms", create_if_missing=True)
        with ThreadPoolExecutor(max_workers=parallel) as pool:
            waiting = {pool.submit(_case, boxes, source): (name, source) for name, source in selected}
            for done in as_completed(waiting):
                name, source = waiting[done]
                rows[name] = {**done.result(), "commit": source["commit"], "repo": source["repo"]}
                persist()
                print("KIRI_CASE " + json.dumps({"project": name, **brief(rows[name])}, ensure_ascii=False), flush=True)
        if len(rows) != len(selected):
            raise SystemExit("the shard did not return every requested case")
