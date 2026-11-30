"""Runs INSIDE the VM Sandbox of `modal_engine.py`, where a real Docker daemon answers: the exploration through Daodan's
own `container.run_in_container` (not the Modal substitute), as `container.find_engine` finds the engine on Linux. The
pre-map is its readers', Renovate's and the build models' that give starts (Cargo, Go, MSBuild, Gradle, Maven), run in
the container as `find_modules` runs it (`container_runner.runner`): the toolchains the exploration's preparation installs are their facts. A run whose preparation the proxy
refused a host is the app's question (`egress`): the driver answers "once" for the hosts asked, as the person does in
the app, and runs again, at most `ROUNDS` times; `rounds` keeps each run's gaps with the hosts it asked. What the
project's CI gives the tests of the app's folder (the plan's `beside`: services, variables, steps) is printed with the
pre-map's facts it comes from, the variables by name only, and `said` keeps the rows of the container record that say
how each service and step of the last run went. argv[1] is `{"runner", "pilot",
"port", "command"}`: the starts of that runner, or that pilot, alone, and a port each is given, its words, or the command's, stated as the
person's command (`commands.merged`). A project with a `source.json`
(`/work/real`) is cloned at its commit."""
import json
import os
import shlex
import subprocess
import sys
import time
from pathlib import Path

sys.path[:0] = ["/daodan"]
os.environ["PATH"] = "/opt/docker:" + os.environ["PATH"]
os.environ.pop("DAODAN_CONTAINER", None)

from daodan.core import container  # noqa: E402
from daodan.core import container_runner  # noqa: E402
from daodan.core import egress  # noqa: E402
from daodan.core import premap  # noqa: E402
from daodan.core.premap import cargo, compose, dockerfile, dotnet, go, gradle, maven, renovate  # noqa: E402
from daodan.core import observed_entries  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core.dynamic import APP, app  # noqa: E402

started = time.monotonic()
ROUNDS = 4  # the answers a person gives at most before the run stands as it is
project, manifest, out = Path("/work/project"), Path("/runs/m/manifest.sqlite"), Path("/runs/out")
asks = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
real = Path("/work/real/source.json")
if real.is_file():
    source = json.loads(real.read_text(encoding="utf-8"))
    project.mkdir(parents=True)
    laid = (["git", "init", "-q"], ["git", "remote", "add", "origin", source["repo"]],
            ["git", "fetch", "-q", "--depth", "1", "origin", source["commit"]], ["git", "checkout", "-q", "FETCH_HEAD"])
else:
    laid = (["git", "init", "-q"], ["git", "add", "-A"],
            ["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "fixture"])
for command in laid:
    subprocess.run(command, cwd=project, check=True)
engine = container.find_engine()
print("ENGINE", engine.name, engine.argv, flush=True)
snapshot.read_project(project, manifest)


def mapped() -> dict:
    return premap.write(manifest, sources=[item for item in premap.SOURCES  # the build models give their families' starts
                                           if not hasattr(item, "commands") or item in (
                                               renovate, compose, dockerfile, cargo, go, dotnet, gradle, maven)],
                        runner=container_runner.runner(manifest, engine=engine))


record, premap_rounds = mapped(), []  # a model that asked for hosts: answered "once" as the person does, then run again
while (asked := egress.pending(egress.name(project))) and len(premap_rounds) < ROUNDS:
    premap_rounds.append([row["host"] for row in asked])
    print("PREMAP ASKED", json.dumps(premap_rounds[-1]), flush=True)
    egress.reply(egress.name(project), premap_rounds[-1], "once")
    record = mapped()
print("STARTS", json.dumps(record.get("starts", [])), flush=True)
if asks.get("runner"):
    record = {**record, "starts": [item for item in record.get("starts", []) if item["runner"] == asks["runner"]]}
if asks.get("pilot"):  # the apps that pilot launches alone
    record = {**record, "starts": [item for item in record.get("starts", []) if item.get("pilot") == asks["pilot"]]}
if asks.get("port"):  # the person's command: the start's own words or the ones given, with its port
    words = shlex.split(asks.get("command") or "")
    existing = record.get("starts", [])
    if existing:
        starts = [{**item, "port": asks["port"], "by": "user", "grade": "confermato", "surface": "web",
                   "declared_in": "project.daodan", **({"argv": words, "runner": words[0]} if words else {})}
                  for item in existing]
    elif words:
        starts = [{"root": ".", "mode": "start", "runner": words[0], "argv": words, "port": asks["port"],
                   "needs_build": False, "by": "user", "grade": "confermato", "surface": "web",
                   "declared_in": "project.daodan"}]
    else:
        starts = []
    record = {**record, "starts": starts}
planned = app.plan(record, explore=True, project=project)
beside = planned["beside"]
told = {"apps": [{key: one.get(key) for key in ("root", "runner", "argv", "surface", "declared_in")} for one in planned["apps"]],
        "toolchains": planned["toolchains"], "gaps": planned["gaps"],
        "beside": {"services": [[item["name"], item["image"]] for item in beside["services"]],
                   "env": sorted(beside["env"]), "steps": [[item["declared_in"], item["run"]] for item in beside["steps"]]},
        "premap": {"services": [item["declared_in"] for item in record.get("services", [])],
                   "tests": [[item.get("root"), item.get("runner"), item.get("declared_in")] for item in record.get("tests", [])],
                   "ci_steps": [[item["declared_in"], item.get("tests"), item.get("cause")] for item in record.get("ci_steps", [])]},
        "premap_gaps": record.get("gaps", []), "premap_rounds": premap_rounds}
print("PLAN", json.dumps(told), flush=True)
runs = out / container.RECORD_NAME


def installed() -> dict:
    """What the last run's preparation says it downloaded for a window: apt's own figures (the line after `Need to get` is
    what stays on the disk), and whether `electron/install.js` ran. No run, no log."""
    log = (out / "prepare.log").read_text(encoding="utf-8", errors="replace") if (out / "prepare.log").is_file() else ""
    return {"apt": [line for line in log.splitlines() if line.startswith(("Need to get", "After this operation"))],
            "xvfb": "Setting up xvfb" in log}


def observed() -> tuple[dict, list[dict]]:
    """One run of the exploration, and the services' and the steps' rows its container record gained (`said`)."""
    before = len(runs.read_text(encoding="utf-8").splitlines()) if runs.is_file() else 0
    with egress.asking(APP):
        result = app.observe(project, planned, out)  # engine=None: `container.find_engine()`, the real one
    rows = [json.loads(line) for line in runs.read_text(encoding="utf-8").splitlines()[before:]] if runs.is_file() else []
    return result, [{key: row.get(key) for key in ("phase", "name", "image", "dockerfile", "line", "exposed_ports",
                                                   "declared_in", "outcome", "exit_code", "cause")}
                    for row in rows if row.get("phase") in ("service", "ci_step", "image_build")]


seen, said = observed()
rounds = []  # each run that asked for hosts nobody approved: the app's question, answered "once" as the user does there
while (asked := egress.pending(egress.name(project))) and len(rounds) < ROUNDS:
    rounds.append({"asked": asked, "apps": seen["apps"], "gaps": seen["gaps"], "said": said,
                   "installed": installed()})
    print("ASKED", json.dumps([row["host"] for row in asked]), flush=True)
    egress.reply(egress.name(project), [row["host"] for row in asked], "once")
    seen, said = observed()  # analyze again, as the gap's remedy says
explored = {}
for path in sorted((out / "out").glob("explore-*.json")):
    explored[path.name] = json.loads(path.read_text(encoding="utf-8"))
# what the exploration adds to the graph: the entries of its controls (`observed_entries`), over the project's own files
files = set(subprocess.run(["git", "ls-files"], cwd=project, capture_output=True, text=True).stdout.splitlines())
joined_apps = []
for name, data in explored.items():
    one = planned["apps"][int(name[8:-5])]
    joined_pages = app._join_control_calls(manifest, data["pages"], one["declared_in"], one.get("family", "node"))
    joined_apps.append({"declared_in": one["declared_in"], "pages": joined_pages})
entries = observed_entries.candidates(joined_apps, [], files)
controls = [{"name": c["name"], "state": c.get("state"), "calls": [[x["source"], x["line"], x["name"]] for x in c.get("calls", [])],
             **({"server_sites": len(c["server_sites"])} if c.get("server_sites") else {}),
             **({"joined": len(c["joined"])} if c.get("joined") else {}),
             **({"login": c["login"]} if c.get("login") else {})}
            for data in joined_apps for page in data["pages"] for c in page["controls"]]
pages = [{"app": name, "url": page["url"], "controls": len(page.get("controls", [])),
          **{k: page[k] for k in ("login", "redirected", "left_the_app") if k in page}}
         for name, data in explored.items() for page in data.get("pages", [])]
print("RESULT", json.dumps({"engine": engine.name, "plan": told, "state": seen["state"], "apps": seen["apps"], "gaps": seen["gaps"],
                            "cause": seen.get("cause"), "remedy": seen.get("remedy"), "said": said,
                            # the hosts the proxy refused and the user answered "once", round by round, and those
                            # still unanswered after the last round (`egress`)
                            "rounds": rounds, "asked": egress.pending(egress.name(project)),
                            "totals": [data["totals"] for data in explored.values()], "pages": pages, "controls": controls,
                            "entries": entries, "installed": installed(),
                            "logs": {name: (out / name).read_text(encoding="utf-8", errors="replace")[-1500:]
                                     for name in ("prepare.log", "execute.log") if (out / name).is_file()}
                                    | {path.name: path.read_text(encoding="utf-8", errors="replace")[-1500:]
                                       for path in sorted((out / "out").glob("*.log"))},
                            "seconds": round(time.monotonic() - started, 1)}, default=str), flush=True)
