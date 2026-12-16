"""The catalog's checkout, pre-map, app plan and Kiri launcher. No model secret in this VM."""
import json
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path
from unittest.mock import patch

ROOT = Path("/repo")
HERE = ROOT / "benchmarks/ui-probe"
sys.path.insert(0, str(ROOT / "benchmarks/module-runtime"))


def tell(kind, **row):
    print("PROBE " + json.dumps(dict(kind=kind, **row)), flush=True)


def exchange(engine, box, app):
    # The unmodified Kiri CLI attaches to a fixed benchmark socket inside the execution container.
    # No project files, variables or UI strings contribute to the command.
    command = [*engine.argv, "exec", "-i", box, "sh", "-c",
               "while ! test -S /tmp/ui-probe.sock; do sleep .2; done; "
               f"exec {app.T}/node/bin/node {app.IN}/relay.cjs attach"]
    engine.check()
    for attempt in range(12):
        time.sleep(0.5)
        proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        line = proc.stdout.readline(65536)
        if line:
            break
        why = proc.stderr.read(400).decode(errors="replace")
        proc.wait(timeout=5)
        if attempt == 11:
            raise RuntimeError(why)
    try:
        assert json.loads(line)["ready"]

        def request(action):
            proc.stdin.write((json.dumps(action) + "\n").encode())
            proc.stdin.flush()
            return json.loads(proc.stdout.readline(65536))

        times = []
        for n in range(200):
            before = time.monotonic()
            reply = request({"ping": n})
            if reply != {"ping": n}:
                raise RuntimeError(f"wrong echo at {n}")
            times.append((time.monotonic() - before) * 1000)
        tell("transport", echoes=len(times), median_ms=round(statistics.median(times), 3),
             p95_ms=round(sorted(times)[189], 3), maximum_ms=round(max(times), 3))
        while True:
            action = json.loads(input())
            if action.get("stop"):
                proc.stdin.write(b'{"stop":true}\n')
                proc.stdin.flush()
                break
            reply = request(action)
            tell("answer", reply=reply)
            if "fatal" in reply or reply.get("finished") is False:
                break
    finally:
        proc.stdin.close()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


def main(source):
    if Path(__file__).resolve().parent != HERE:
        raise SystemExit("use the Modal VM")
    from real_build_tools import checkout_source
    from daodan.core import (container, container_runner, egress, entries, entry_points, node_preparation,
                             premap, resolve_edges, secret_mask, snapshot, stack_recognition)
    from daodan.core.dynamic import app
    from daodan.core.script_discovery import launchers

    project = Path("/work/project")
    manifest = Path("/work/result/snapshot/manifest.sqlite")
    manifest.parent.mkdir(parents=True)
    checkout_source(project, source)
    snapshot.read_project(project, manifest)
    tell("snapshot", commit=source["commit"])
    with node_preparation.analysis(), egress.analysis(str(project), allow_all_hosts=True):
        try:
            stack_recognition.ensure(manifest)
            runner = container_runner.runner(manifest)
            record = premap.write(manifest, runner=runner)
            tell("premap", starts=len(record.get("starts", [])))
            rows = []
            if len(sys.argv) < 3:
                resolve_edges.run_pass(manifest, manifest.with_name(resolve_edges.REPORT_NAME))
                record = launchers.surfaces(manifest, record)
                entry_points.ensure(manifest, runner=runner)
                rows = entries.cached_syntax(manifest)
            goals = [{key: row[key] for key in ("label", "event", "site", "method", "path") if row.get(key)}
                     for row in rows if row.get("event") or row.get("path")]
            plan = app.plan(record, project=project, explore=True, verify=False)
            if not plan["apps"]:
                tell("unavailable", gaps=[row["kind"] for row in plan["gaps"]])
            tell("plan", goals=secret_mask.tool_result({"items": goals[:40]}).get("items", []),
                 starts=[(a["declared_in"], a.get("runner"), app._recorded(a)) for a in plan["apps"]])
            attached = container.attached

            def intercept(engine, box, handle, *args, **kwargs):
                if Path(handle.name).name != "execute.log":
                    return attached(engine, box, handle, *args, **kwargs)

                def serve():
                    try:
                        exchange(engine, box, app)
                    except Exception as error:
                        tell("transport_failure", error=str(error)[:250])

                thread = threading.Thread(target=serve, daemon=True)
                thread.start()
                try:
                    return attached(engine, box, handle, *args, **kwargs)
                finally:
                    thread.join(10)

            relay = HERE / "relay.cjs"
            # Expose two internal helpers in a staged copy of our own recorder, leaving product code intact.
            loader = Path("/work/loader.cjs")
            loader.write_bytes(app.javascript.BUN_RECORDER.read_bytes() +
                               b"\nmodule.exports = {watchProject, sharedRecorder};\n")
            drivers = (*app.DRIVERS, relay, HERE / "mcp.cjs", HERE / "shared.cjs", HERE / "bun.cjs",
                       loader, app.javascript.RECORDER)
            prepare = app._browser_prepare
            with (patch.object(app, "DRIVERS", drivers), patch.object(app, "EXPLORER", relay),
                  patch.object(app, "_browser_prepare", lambda kinds: prepare(kinds | {"javascript"})),
                  patch.object(app, "EXPLORE", 1850), patch.object(container, "attached", intercept),
                  egress.asking("app")):
                result = app.observe(project, plan, Path("/work/result/apps"))
            tell("outcome", state=result["state"], gaps=[g["kind"] for g in result["gaps"]],
                 apps=[a["state"] for a in result["apps"]])
        finally:
            tell("network", decisions=[(r["host"], r["port"], r["answer"]) for r in egress.answered(str(project))])


if __name__ == "__main__":
    main(json.loads(sys.argv[1]))
