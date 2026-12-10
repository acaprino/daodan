"""Verify declared starts and tests at the commits pinned in examples, using Kiri in Modal VMs."""
from __future__ import annotations

import contextlib
import json
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DRIVER = "/repo/benchmarks/module-runtime/modal_corpus.py"
MARKER = "DAODAN_CATALOG_VM"
LIMIT = 1800


def automatic_approvals() -> bool:
    return os.environ.get("KIRI_AUTO_APPROVE", "1") == "1"


def cases(root: Path, only: str, shard: int, shards: int) -> list[tuple[str, dict]]:
    entries = {path.parent.name: json.loads(path.read_text(encoding="utf-8"))
               for path in sorted((root / "examples").glob("*/source.json"))}
    names = set(only.split(",")) if only else entries.keys()
    if unknown := set(names) - entries.keys():
        raise ValueError(f"unknown examples: {', '.join(sorted(unknown))}")
    if not 0 <= shard < shards:
        raise ValueError("shard must be between zero and shards - 1")
    selected = [(name, source) for name, source in entries.items() if name in names]
    return selected[shard::shards]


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


def _reviewed_starts(native: dict, answer: dict, references: list[dict]):
    """Use the ordinary app selector. The pinned references stand in for a person's selection only
    when a missing start's folder and complete argv exactly match a command the model identified."""
    from daodan.core import dynamic
    from daodan.core.boxes import commands

    record = commands.merged(native, answer)
    offered = dynamic.offered(None, record)
    choices = dynamic.preselected(offered)
    occupied = {choice["root"] for choice in choices}
    expected = {(one["root"] or ".", tuple(one["argv"])) for one in references
                if one.get("kind") == "starts" and one.get("argv")}
    approved = []
    for option in offered:
        if option.get("proposed_by") != commands.PROPOSED_BY or option["root"] in occupied:
            continue
        if (option["root"], tuple(option["argv"] or ())) in expected:
            approved.append(option)
            occupied.add(option["root"])
    return record, choices + approved, approved


def measure(source: dict, mode: str = "native", review: dict | None = None) -> dict:
    """Use Daodan's pre-map, app verification, and test observers in the same project sandbox."""
    from real_build_tools import checkout_source
    from daodan.core import container_runner, egress, node_preparation, premap, snapshot
    from daodan.core.dynamic import app, runner

    project, output = Path("/work/project"), Path("/work/result")
    output.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    phase = "checkout"
    network = []

    def answer(request: dict) -> str:
        # Kiri's proxy checks the resolved address again before connecting.
        decision = "no" if request["network"] else "once"
        network.append({"phase": phase, "host": request["host"], "port": request["port"],
                        "tool": request.get("tool") or "", "decision": decision})
        return decision

    try:
        manifest = output / "snapshot" / "manifest.sqlite"
        if mode != "resume":
            checkout_source(project, source)
            phase = "snapshot"
            snapshot.read_project(project, manifest)
        with node_preparation.analysis(), egress.analysis(str(project), on_request=answer if automatic_approvals() else None):
            phase = "premap"
            record = premap.load_record(manifest) if mode == "resume" else premap.write(
                manifest, runner=container_runner.runner(manifest))
            if mode == "discovery":
                from daodan.core import modules
                from daodan.core.boxes import commands
                phase = "discovery_input"
                graph = modules.sync_with_premap(manifest, record)
                return {"state": "prepared", "network_decisions": network, "starts": record.get("starts", []), "premap_gaps": record.get("gaps", []),
                        "declared_toolchains": record.get("toolchains", []),
                        "given": commands.given(manifest, graph=graph, premap_record=record)}
            native = record
            picked, approved, model = None, [], {}
            if review:
                model = review["model"]
                record, picked, approved = _reviewed_starts(record, model, review["references"])
            phase = "planning"
            planned = app.plan(record, project=project, verify=True, picked=picked)
            phase = "run"
            with egress.asking("app"):
                result = app.observe(project, planned, output / "apps")
            phase = "tests"
            suites = _uncovered_tests(project, native, result["apps"], output / "test-only")
            with egress.asking("dockerfile-stages"):
                stages = runner.stage_tests(project, record, output / "stages") if runner.stage_entries(record) else None
        return {
            "state": result["state"], "cause": result.get("cause"), "seconds": round(time.monotonic() - started, 1),
            "network_decisions": network,
            "modules": [{"root": unit["root"], "kind": unit["kind"], "name": unit.get("name")} for unit in record["units"]],
            "starts": native.get("starts", []), "declared_toolchains": native.get("toolchains", []),
            **({"discovery": model, "selected_proposals": approved} if review else {}),
            "declared_tests": native.get("tests", []),
            "apps": result["apps"], "gaps": result["gaps"], "premap_gaps": record.get("gaps", []),
            "test_only": suites, **({"stages": stages} if stages else {}),
            **({"logs": _logs(output)} if result["gaps"] or result["state"] != "ran" else {}),
        }
    except Exception as error:  # a failed checkout or planner still owns a row
        cause = f"{type(error).__name__}: {error}"
        if isinstance(error, subprocess.CalledProcessError) and error.stderr:
            cause = error.stderr.decode("utf-8", errors="replace").strip()
        return {"state": "blocked", "phase": phase, "network_decisions": network, "cause": cause[-1200:], "seconds": round(time.monotonic() - started, 1)}


def brief(row: dict) -> dict:
    apps, gaps = row.get("apps", ()), row.get("gaps", ())
    ready = sum(app["state"] == "ready" for app in apps)
    return {"commit": row["commit"], "state": row["state"], "phase": row.get("phase"),
            "cause": row.get("cause"), "modules": len(row.get("modules", ())), "starts": len(row.get("starts", ())),
            "attempted": len(apps), "ready": ready, "gaps": sorted({gap["kind"] for gap in gaps}),
            "seconds": row.get("seconds"),
            **({"llm": row["discovery"]["state"], "llm_gaps": sorted({
                gap["kind"] for gap in row["discovery"].get("gaps", [])}), "llm_starts": sum(
                one["kind"] == "starts" for one in (row["discovery"].get("output") or {}).get("commands", [])),
                "selected_proposals": len(row["selected_proposals"])} if "discovery" in row else {})}


if __name__ == "__main__":
    if os.environ.get(MARKER) != "1" or Path(__file__).resolve() != Path(DRIVER):
        raise SystemExit("use modal run benchmarks/module-runtime/modal_corpus.py")
    mode = sys.argv[2] if len(sys.argv) > 2 else "native"
    review = json.load(sys.stdin) if mode == "resume" else None
    print("RESULT " + json.dumps(measure(json.loads(sys.argv[1]), mode, review), ensure_ascii=False), flush=True)
else:
    import modal

    image = (modal.Image.debian_slim(python_version="3.13")
             .apt_install("ca-certificates", "coreutils", "findutils", "iproute2", "nftables", "procps",
                          "kmod", "util-linux", "xz-utils", "git")
             .pip_install_from_pyproject(str(REPO / "pyproject.toml"))
             .add_local_dir(REPO / "daodan", "/repo/daodan", copy=True, ignore=["**/__pycache__/**"])
             .add_local_file(REPO / "tests" / "real_build_tools.py",
                             "/repo/benchmarks/module-runtime/real_build_tools.py", copy=True)
             .add_local_file(Path(__file__), DRIVER, copy=True))
    app = modal.App("daodan-corpus-effort-comparison" if os.environ.get("KIRI_COMPARE_EFFORT") == "1"
                    else "daodan-module-corpus", image=image)

    if os.environ.get("KIRI_CORPUS_LLM") == "1":
        sys.path.insert(0, str(REPO / "tests"))
        from modal_live_llm import app as command_reader, infer_commands
        app.include(command_reader)

    def _invoke(box, source: dict, mode: str, review: dict | None = None) -> dict:
        process = box.exec("env", "PYTHONPATH=/repo", f"{MARKER}=1",
                           f"KIRI_AUTO_APPROVE={int(automatic_approvals())}",
                           *(["DAODAN_ANSWERS=app"] if automatic_approvals() else []), "python", "-B", DRIVER,
                           json.dumps(source), mode, workdir="/repo", timeout=LIMIT)
        if review is not None:
            process.stdin.write((json.dumps(review) + "\n").encode())
            process.stdin.write_eof()
            process.stdin.drain()
        output = process.stdout.read()
        code = process.wait()
        for line in reversed(output.splitlines()):
            if line.startswith("RESULT "):
                return json.loads(line.removeprefix("RESULT "))
        return {"state": "blocked", "phase": mode, "cause": f"exit {code}: {process.stderr.read()[-900:]}"}

    def _case(boxes, source: dict, name: str, model_slot: threading.Lock, peers: int) -> dict:
        box = None
        started = time.monotonic()
        progress = {}
        phase = "sandbox"

        def entering(name_of_phase: str) -> str:
            print("KIRI_PHASE " + json.dumps({"project": name, "phase": name_of_phase,
                  "seconds": round(time.monotonic() - started, 1)}), flush=True)
            return name_of_phase

        try:
            combined = os.environ.get("KIRI_CORPUS_LLM") == "1"
            # Include time queued behind other readers. The workflow itself expires after 350 minutes.
            limit = min(345 * 60, (2 + peers) * LIMIT + 120) if combined else LIMIT + 60
            box = modal.Sandbox.create(app=boxes, image=image, runtime="vm", cpu=4, memory=16384, timeout=limit)
            phase = entering("discovery" if combined else "native")
            result = _invoke(box, source, phase)
            if combined and result.get("state") == "prepared":
                progress = {key: result[key] for key in ("starts", "premap_gaps", "declared_toolchains", "network_decisions")}
                phase = entering("waiting_for_model")
                with model_slot:
                    phase = entering("inference")
                    try:
                        task = infer_commands.spawn(source, result["given"])
                        try:
                            model = task.get(timeout=LIMIT + 30)
                        except TimeoutError:
                            task.cancel()
                            raise
                    except Exception as error:
                        model = {"state": "failed", "gaps": [{"kind": "inference_failed",
                                 "detail": f"{type(error).__name__}: {error}"[:400]}]}
                progress.update(discovery=model, selected_proposals=[])
                catalog = json.loads((REPO / "examples" / name / "commands.json").read_text())
                references = [{key: one.get(key) for key in ("kind", "root", "argv")}
                              for one in catalog["commands"] if one["kind"] == "starts"]
                phase = entering("resume")
                result = _invoke(box, source, phase, {"model": model, "references": references})
                result["network_decisions"] = progress["network_decisions"] + result.get("network_decisions", [])
            return {**progress, **result, "sandbox": box.object_id, "seconds": round(time.monotonic() - started, 1)}
        except Exception as error:
            return {**progress, "state": "blocked", "phase": phase, "cause": f"{type(error).__name__}: {error}"[:1000],
                    "seconds": round(time.monotonic() - started, 1)}
        finally:
            if box is not None:
                with contextlib.suppress(Exception):
                    box.terminate()

    def compare(only: str):
        boxes = modal.App.lookup("daodan-module-corpus-vms", create_if_missing=True)
        measurements = []
        for sample in only.split(","):
            name, marker, number = sample.rpartition(":")
            if not marker or not name or not number.isdigit() or int(number) < 1:
                raise ValueError("use project:call for each sample")
            [(_, source)] = cases(REPO, name, 0, 1)
            box = modal.Sandbox.create(app=boxes, image=image, runtime="vm", cpu=4, memory=16384, timeout=LIMIT + 60)
            try:
                prepared = _invoke(box, source, "discovery")
                if prepared.get("state") != "prepared":
                    raise RuntimeError(f"discovery failed for {name} at {prepared.get('phase')}")
            finally:
                box.terminate()
            measured = infer_commands.remote(source, prepared["given"], int(number))
            measurements.append({"project": name, **measured})
            print("KIRI_EFFORT_COMPARISON " + json.dumps(measurements[-1]), flush=True)
        return measurements

    @app.local_entrypoint()
    def main(out: str, only: str = "", shard: int = 0, shards: int = 1, parallel: int = 3):
        if os.environ.get("KIRI_COMPARE_EFFORT") == "1":
            Path(out).write_text(json.dumps(compare(only)))
            return
        selected = cases(REPO, only, shard, shards)
        target = Path(out)
        target.parent.mkdir(parents=True, exist_ok=True)
        rows = {}
        build = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()

        def persist() -> None:
            data = {"daodan": build, "shard": shard, "shards": shards,
                    "automatic_approvals": automatic_approvals(), "discovery": os.environ.get("KIRI_CORPUS_LLM") == "1",
                    "projects": rows}
            tmp = target.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
            tmp.replace(target)

        persist()
        if not selected:
            return
        boxes = modal.App.lookup("daodan-module-corpus-vms", create_if_missing=True)
        model_slot = threading.Lock()
        peers = min(parallel, len(selected))
        with ThreadPoolExecutor(max_workers=peers) as pool:
            waiting = {pool.submit(_case, boxes, source, name, model_slot, peers): (name, source) for name, source in selected}
            for done in as_completed(waiting):
                name, source = waiting[done]
                rows[name] = {**done.result(), "commit": source["commit"], "repo": source["repo"]}
                persist()
                print("KIRI_CASE " + json.dumps({"project": name, **brief(rows[name])}, ensure_ascii=False), flush=True)
        if len(rows) != len(selected):
            raise SystemExit("the shard did not return every requested case")
