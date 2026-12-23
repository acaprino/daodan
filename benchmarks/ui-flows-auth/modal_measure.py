"""The gate of `docs/specs/proposed/access-and-credentials.md`: the measure before the code of the `attiva` edges and of
the access detectors (`README.md`: the projects, the parameters and the decision rule).

Each project of `CASES` runs in a Modal VM Sandbox of its own, as root, through Daodan's own path: its pinned commit
fetched, `snapshot.read_project`, then the eight steps with `pipeline.run(..., run_commands="preselected")`, so the
observers' tests and the app's exploration (`explore.cjs`) run in Daodan's container on its Kiri
(`container.find_engine()` -> `kiri_linux.start()`). Nothing of a project runs outside that container. The sandbox
gives back one row per project: the counts of `observed-controls.json` (`presses`, `screens`), the gaps of
`run_and_observe` and the network questions asked; this side adds the expected causes and the decision (`decide`).

    modal run benchmarks/ui-flows-auth/modal_measure.py
    modal run benchmarks/ui-flows-auth/modal_measure.py --only astro-paper,healthchecks --parallel 2
    modal run benchmarks/ui-flows-auth/modal_measure.py --layout   # the trial of `layout.md`: its projects, twice

Each run costs a VM per project (4 CPU, 16 GiB, at most two hours). Standard library plus modal.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
import traceback
from pathlib import Path

try:
    import modal
except ImportError:  # inside the sandbox, and in the test of the counts
    modal = None

HERE = Path(__file__).resolve().parent
OUT = HERE / "measure.json"
MARKER = "DAODAN_UI_FLOWS_AUTH"  # set only by the entrypoint's exec in the sandbox
DRIVER = "/repo/benchmarks/ui-flows-auth/modal_measure.py"
WORK = Path("/work")

# The projects of README «Corpus», chosen before the measure. `ui`: counted for the UI graph; `expected`: the access
# gaps a correct Daodan emits for its started app (README «Corpus»), in the spec's vocabulary; `commit`: only where the
# corpus pin cannot be installed (README, sveltekit-realworld); `app`: the root of the app that is the project's, where
# it starts more than one (full-stack-fastapi also starts a mail preview, which had the most presses).
CASES = {
    "astro-paper": {"ui": True, "expected": []},
    "solid-hackernews": {"ui": True, "expected": []},
    "spring-petclinic": {"ui": True, "expected": []},
    "healthchecks": {"ui": True, "expected": []},
    "sveltekit-realworld": {"ui": True, "expected": ["login_not_passed"],
                            "commit": "ce36ca4f4c2484781514393de06d12502c4afd71"},
    # Added on 11 December 2026, before the fifth measure: the web apps whose every module was ready in the catalog's
    # start measure (benchmarks/module-runtime, run 48646612761) in under an hour, whatever their presses give.
    "qwik-city-movies": {"ui": True, "expected": []},
    "convertx": {"ui": True, "expected": []},
    "flower": {"ui": True, "expected": []},
    "saaskit-deno": {"ui": True, "expected": []},
    "streamlit-llm-examples": {"ui": True, "expected": []},
    "full-stack-fastapi": {"ui": False, "expected": ["login_not_passed"], "app": "frontend"},
    "umami": {"ui": False, "expected": ["secret_not_given"]},
    "auth0-go": {"ui": False, "expected": ["secret_not_given"]},
    # For the trial of `layout.md` alone, never in the measure of this file: the first eight that `layout_corpus.py`
    # gives, written on 23 December 2026 before any of them was run.
    "fastapi-forge": {"ui": False, "layout": True, "expected": []},
    "hexapod-simulator": {"ui": False, "layout": True, "expected": []},
    "streamlit-uber-pickups": {"ui": False, "layout": True, "expected": []},
    "leptos-start-axum": {"ui": False, "layout": True, "expected": []},
    "tilt-example-microservices": {"ui": False, "layout": True, "expected": []},
    "kotaemon": {"ui": False, "layout": True, "expected": []},
    "radix-themes": {"ui": False, "layout": True, "expected": []},
    "zustand": {"ui": False, "layout": True, "expected": []},
}

# README «Decision rule»: change both places together.
MIN_PRESSES = 10  # an app with fewer pressed controls is not explored enough to count
UI_EXPLORED = 4  # explored UI projects the decision needs (the spec's «almeno 4»)
UI_SHARE = 0.10  # share of the presses of one project that give an edge kind
UI_PROJECTS = 3  # projects that must reach UI_SHARE for that edge kind to enter, and at least half of the explored
EVIDENCE = 6000  # the characters of each log the run prints as evidence
LOGIN_SHARE = 1 / 3  # share of the reached pages that show a login
ACCESS_PROJECTS = 2  # projects a need must be measured on («più progetti», AGENTS.md)


def _walk(controls: list) -> list:
    """The controls of a page and those their presses revealed (`observed_entries._walk`, kept here so the counts
    import nothing of Daodan)."""
    found = []
    for control in controls or ():
        found.append(control)
        found.extend(_walk(control.get("revealed")))
    return found


def presses(observed: dict) -> dict:
    """The presses of `observed-controls.json` (`{"apps": [{"pages": [{"controls": [...]}]}]}`): `pressed`, those with
    `navigated`, those with `handler_id` (the handler placed on a declaration of the snapshot, `dynamic.app`), those
    with both, and those with neither (`neither`: they give no `attiva` edge)."""
    pressed = [control for app in observed.get("apps") or () for page in app.get("pages") or ()
               for control in _walk(page.get("controls")) if control.get("state") == "pressed"]
    navigated = {id(c) for c in pressed if c.get("navigated")}
    handled = {id(c) for c in pressed if c.get("handler_id")}
    return {"pressed": len(pressed), "navigated": len(navigated), "handler_id": len(handled),
            "both": len(navigated & handled), "neither": len(pressed) - len(navigated | handled)}


def screens(observed: dict) -> dict:
    """The pages the exploration reached as themselves (not sent elsewhere) and, of those, the ones that show a login
    (`login`, from `login_wall.cjs`): the screens reached before any session is reused."""
    pages = [page for app in observed.get("apps") or () for page in app.get("pages") or ()
             if not page.get("redirected") and not page.get("left_the_app")]
    return {"reached": len(pages), "with_login": sum(1 for page in pages if page.get("login"))}


def arrivals(app: dict) -> dict:
    """Keep the views after password forms separate from clean visits, presses and handler counts."""
    views = [c["arrival"] for page in app.get("pages") or () for c in _walk(page.get("controls"))
             if c.get("state") == "pressed" and c.get("arrival")]
    return {"observed": len(views), "with_login": sum(v["login"] for v in views),
            "controls": sum(len(v["controls"]) for v in views), "omitted": sum(v.get("omitted", 0) for v in views)}


def per_app(observed: dict, root: str | None = None) -> list[dict]:
    """The counts of each explored app. A project's own counts are the first's: the app at `root` when the project
    names one, else the one with the most presses, so a start declared twice or a side app is not summed into them."""
    rows = [{"root": app.get("root"), "declared_in": app.get("declared_in"), "presses": presses({"apps": [app]}),
             "screens": screens({"apps": [app]}), "arrivals": arrivals(app)} for app in observed.get("apps") or ()]
    return sorted(rows, key=lambda row: (row["root"] != root, -row["presses"]["pressed"]))


def decide(rows: dict) -> dict:
    """README «Decision rule» on the rows of `measure.json`."""
    explored = {name: row["presses"] for name, row in rows.items()
                if CASES.get(name, {}).get("ui") and (row.get("presses") or {}).get("pressed", 0) >= MIN_PRESSES}

    def enough(key: str) -> list[str]:
        return sorted(name for name, counted in explored.items() if counted[key] / counted["pressed"] >= UI_SHARE)

    valid = len(explored) >= UI_EXPLORED

    def enters(names: list[str]) -> bool:
        return len(names) >= UI_PROJECTS and 2 * len(names) >= len(explored)

    navigated, handled = enough("navigated"), enough("handler_id")
    access = {name: row for name, row in rows.items() if CASES.get(name, {}).get("expected") and "screens" in row}
    behind = sorted(name for name, row in access.items()
                    if row["screens"]["reached"] and row["screens"]["with_login"] / row["screens"]["reached"] >= LOGIN_SHARE)
    missed: dict[str, list[str]] = {}
    for name, row in access.items():
        for kind in row["missing"]:
            missed.setdefault(kind, []).append(name)
    return {
        "ui": {"explored": sorted(explored), "valid": valid,
               "navigated_edges": {"projects": navigated, "enters": valid and enters(navigated)},
               "handler_edges": {"projects": handled, "enters": valid and enters(handled)}},
        "access": {"behind_login": {"projects": behind, "session_reuse_enters": len(behind) >= ACCESS_PROJECTS},
                   # candidates only: whether the gap that stopped the app is that cause is read by hand (README, 5)
                   "causes_missed": {kind: sorted(names) for kind, names in sorted(missed.items())}},
    }


def _fetched(source: dict, commit: str) -> Path:
    project = WORK / "project"
    project.mkdir(parents=True, exist_ok=True)
    for words in (("init", "-q"), ("remote", "add", "origin", source["repo"]),
                  ("fetch", "-q", "--depth", "1", "origin", commit), ("checkout", "-q", "FETCH_HEAD")):
        subprocess.run(["git", *words], cwd=project, check=True, env={**os.environ, "GIT_LFS_SKIP_SMUDGE": "1"})
    return project


def evidence(folder: Path) -> dict:
    """What a start that failed left under `folder`, to read by hand: the end of each app's and build's whole log (a
    gap keeps eight lines of it), and each container phase with its flags (the user and capabilities it ran with)."""
    phases = [{"phase": row.get("phase"), "flags": row.get("flags"), "exit": row.get("exit_code")}
              for file in sorted(folder.rglob("container-runs.jsonl"))
              for line in file.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip()
              for row in [json.loads(line)]]
    logs = {file.relative_to(folder).as_posix(): file.read_text(encoding="utf-8", errors="replace")[-EVIDENCE:]
            for pattern in ("app-*.log", "build-*.log") for file in sorted(folder.rglob(pattern))}
    return {"phases": phases, "logs": logs}


def mapped(run: Path) -> dict:
    """What the exploration left in the map (`visual.build_envelope`): the screens, the `attiva` relations between
    two of them, the pairs of screens those join and the `triggers` relations; or why the envelope was not built."""
    from daodan.core import snapshot_store, visual
    try:
        (run / "state.json").write_text(json.dumps({"snapshot": {
            "format": "sqlite", "storage_version": snapshot_store.STORAGE_VERSION, "path": "snapshot/manifest.sqlite"}}),
            encoding="utf-8")
        envelope = visual.build_envelope(run, symbols=False)
    except Exception as error:  # noqa: BLE001 - the counts of the presses stand without the map's
        return {"error": f"{type(error).__name__}: {error}"[:400]}
    screens = {item["ref"] for item in envelope["entities"] if item["type"] == "schermata"}
    moves = [item for item in envelope["relations"]
             if item["kind"] == "attiva" and item["source"] in screens and item["target"] in screens]
    return {"screens": len(screens), "attiva": len(moves),
            "pairs": len({(item["source"], item["target"]) for item in moves}),
            "triggers": sum(1 for item in envelope["relations"] if item["kind"] == "triggers"),
            "names": sorted(item["name"] for item in envelope["entities"] if item["type"] == "schermata")[:60]}


def answer_waiting(project: str, asked: list) -> None:
    """Answers what the runs of the project ask now, as the App does (`egress.groups`: each analysis keeps its questions
    apart), and adds the decisions to `asked`. AGENTS.md, «Approvazioni di rete nei test Kiri»: each public host is allowed
    once, for this project's analysis only. The benchmark preapproves no host and opens no private network."""
    from daodan.core import egress
    for group in egress.groups([project]):
        for host in dict.fromkeys(row["host"] for row in group["requests"]):
            rows = [row for row in group["requests"] if row["host"] == host]
            decision = "no" if any(row["network"] for row in rows) else "once"
            egress.reply(project, [host], decision, analysis=group.get("analysis"))
            asked.extend({"host": host, "port": row["port"], "tool": group["tool"], "reply": decision} for row in rows)


def inside(case: str, layout: bool = False) -> dict:
    """One project, in the sandbox only: the pipeline with the app's exploration, then its counts. With `layout` the
    exploration carries the measure of `layout.md`, and its presses come back too."""
    if os.environ.get(MARKER) != "sandbox" or Path(__file__).resolve() != Path(DRIVER) or case not in CASES:
        raise SystemExit("the measure runs only inside the Modal VM Sandbox that modal_measure.py creates")
    from daodan.core import container, egress, observed_entries, pipeline, snapshot
    from daodan.core.dynamic import STEP
    if layout:
        import layout_driver
        import layout_rule
        layout_driver.use(WORK / "driver")

    started = time.monotonic()
    source = json.loads(Path(f"/repo/examples/{case}/source.json").read_text(encoding="utf-8"))
    commit = CASES[case].get("commit") or source["commit"]
    project = _fetched(source, commit)
    # the layout of a run of the app (`snapshot_store.resolve_run_snapshot`), so the envelope can be built on it
    manifest = WORK / "runs" / "measure" / "snapshot" / "manifest.sqlite"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    engine = container.find_engine().name
    snapshot.read_project(project, manifest)

    os.environ[egress.ANSWERS] = "app"  # the questions wait for this process's answers, as for the app's
    key, asked, stop = egress.project_of(manifest), [], threading.Event()

    def answer() -> None:
        while not stop.is_set():
            try:
                answer_waiting(key, asked)
            except (OSError, ValueError) as error:  # a request answered meanwhile: asked again at the next turn
                print("EGRESS", type(error).__name__, error, flush=True)
            stop.wait(0.3)

    thread = threading.Thread(target=answer, daemon=True)
    thread.start()
    events: list[dict] = []
    try:
        steps = pipeline.run(manifest, listeners=[events.append], run_commands="preselected")
    finally:
        stop.set()
        thread.join(timeout=2)

    file = manifest.with_name(observed_entries.FILE)
    observed = json.loads(file.read_text(encoding="utf-8")) if file.is_file() else {"apps": []}
    apps = per_app(observed, CASES[case].get("app"))
    graph = mapped(manifest.parent.parent)
    gaps = [{"analyzer": event.get("analyzer"), "kind": event["data"]["gap"].get("kind"),
             **{k: event["data"]["gap"][k] for k in ("kinds", "pages", "of") if k in event["data"]["gap"]},
             "detail": str(event["data"]["gap"].get("detail") or event.get("message") or "")[:300]}
            for event in events if event.get("kind") == "gap" and event.get("step") == STEP
            and isinstance((event.get("data") or {}).get("gap"), dict)]
    return {"repo": source["repo"], "commit": commit, "engine": engine,
            "app": (steps.get(STEP) or {}).get("app"), "apps": apps,
            "presses": apps[0]["presses"] if apps else presses({}), "screens": apps[0]["screens"] if apps else screens({}),
            "login_pages": [{"url": page["url"].split("?")[0], "login": page["login"]}  # read by hand: false positives
                            for one in observed.get("apps") or () for page in one.get("pages") or () if page.get("login")],
            "map": graph, "gaps": gaps, "asked": asked, "seconds": round(time.monotonic() - started, 1),
            **({"run": max((layout_rule.run_of(one) for one in observed.get("apps") or ()),
                           key=lambda run: len(run["presses"]), default={"watch_ms": 0, "presses": []})} if layout else {}),
            "evidence": evidence(manifest.parent)}


if modal is not None and __name__ != "__main__":
    from concurrent.futures import ThreadPoolExecutor, as_completed

    REPO = HERE.parents[1]
    image = (modal.Image.debian_slim(python_version="3.13")
             .apt_install("ca-certificates", "coreutils", "findutils", "iproute2", "nftables", "procps", "kmod",
                          "util-linux", "xz-utils", "git")
             .pip_install_from_pyproject(str(REPO / "pyproject.toml"))
             .add_local_dir(REPO / "daodan", "/repo/daodan", copy=True,
                            ignore=["**/__pycache__/**", "**/node_modules/**", "**/.pytest_cache/**"])
             .add_local_file(Path(__file__).resolve(), DRIVER, copy=True))
    for name in ("layout.cjs", "layout_driver.py", "layout_rule.py"):
        image = image.add_local_file(HERE / name, f"/repo/benchmarks/ui-flows-auth/{name}", copy=True)
    for name in CASES:
        image = image.add_local_file(REPO / "examples" / name / "source.json", f"/repo/examples/{name}/source.json",
                                     copy=True)
    app = modal.App("daodan-ui-flows-auth", image=image)

    def _measured(case: str, layout: bool = False) -> dict:
        """One project in a VM of its own: the driver's `RESULT`, or the `error` that stopped it."""
        boxes = modal.App.lookup("daodan-ui-flows-auth-boxes", create_if_missing=True)
        # `runtime` is named outright: on Python 3.14 reading the signature of `modal.Sandbox.create` raises (1.7.0).
        box = modal.Sandbox.create(image=image, app=boxes, cpu=4, memory=16384, timeout=7200, runtime="vm")
        result, pending, code, said = None, "", None, ""
        try:
            process = box.exec("env", "-u", "DAODAN_SHARED_DIR", "-u", "XDG_CACHE_HOME", "HOME=/root",
                               "PYTHONPATH=/repo", f"{MARKER}=sandbox", "python", "-B", DRIVER, "inside", case, *(["layout"] if layout else []),
                               workdir="/repo", timeout=7000)
            for chunk in process.stdout:
                *lines, pending = (pending + chunk).split("\n")
                for line in lines:
                    if line.startswith("RESULT "):
                        result = json.loads(line.removeprefix("RESULT "))
            if pending.startswith("RESULT "):
                result = json.loads(pending.removeprefix("RESULT "))
            code = process.wait()
            said = process.stderr.read()[-2000:]
        finally:
            box.terminate()
        if result is None:
            return {"error": f"exit {code}: {said[-600:]}", "sandbox": box.object_id}
        expected = CASES[case]["expected"]
        kinds = {gap["kind"] for gap in result["gaps"]}
        return {"sandbox": box.object_id, **result, "expected": expected,
                "missing": [kind for kind in expected if kind not in kinds]}

    def _layout(names: list[str], parallel: int, path: Path) -> None:
        """The trial of `layout.md`: each project twice, in two VMs. A project that holds one run gets the other. One that
        holds two gets two new ones, which take their place only when both are there."""
        import layout_rule
        held = json.loads(path.read_text(encoding="utf-8"))["projects"] if path.is_file() else {}
        path.parent.mkdir(parents=True, exist_ok=True)
        new = {name: layout_rule.begun(held, name) for name in names}
        daodan = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        with ThreadPoolExecutor(max(1, parallel)) as pool:
            waiting = {pool.submit(_measured, name, True): name for name in names
                       for _ in range(2 - len(new[name]["runs"]))}
            for done in as_completed(waiting):
                name = waiting[done]
                try:
                    row = done.result()
                except Exception as error:  # noqa: BLE001 - one run's failure leaves the others running
                    row = {"error": f"{type(error).__name__}: {error}"[:600]}
                print("EVIDENCE", name, json.dumps(row.pop("evidence", None), ensure_ascii=False), flush=True)
                run = row.pop("run", None)
                if run is not None:
                    new[name]["runs"].append(run)
                new[name]["notes"].append({"date": time.strftime("%Y-%m-%d"), "daodan": daodan, **{
                    key: row[key] for key in ("sandbox", "commit", "engine", "error", "presses", "gaps", "asked", "seconds") if key in row}})
                print(name, json.dumps(row.get("presses") or row.get("error")), flush=True)
                layout_rule.keep(held, name, new[name])
                try:
                    decision = layout_rule.decide(held)
                except (KeyError, TypeError, ValueError) as error:  # the runs are paid: they are written all the same
                    decision = {"error": f"{type(error).__name__}: {error}"}
                # one press a line: the file is read by hand and in a diff
                text = json.dumps({"decision": decision, "projects": held}, ensure_ascii=False)
                path.write_text(text.replace('{"id": ', '\n{"id": ') + "\n", encoding="utf-8")
        print("WROTE", path, flush=True)

    @app.local_entrypoint()
    def main(only: str = "", parallel: int = 4, out: str = "", layout: bool = False):
        names = [name for name in only.split(",") if name] or [
            name for name, case in CASES.items() if (case["ui"] or "layout" in case if layout else "layout" not in case)]
        if unknown := sorted(set(names) - set(CASES)):
            raise SystemExit(f"not in the benchmark's projects: {', '.join(unknown)}")
        path = Path(out) if out else HERE / "layout.json" if layout else OUT
        if layout:
            return _layout(names, parallel, path)
        path.parent.mkdir(parents=True, exist_ok=True)
        held = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
        rows = held.get("projects") or {}
        daodan = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        with ThreadPoolExecutor(max(1, parallel)) as pool:
            waiting = {pool.submit(_measured, name): name for name in names}
            for done in as_completed(waiting):
                name = waiting[done]
                try:
                    rows[name] = done.result()
                except Exception as error:  # noqa: BLE001 - one project's failure leaves the others running
                    rows[name] = {"error": f"{type(error).__name__}: {error}"[:600],
                                  "trace": traceback.format_exc()[-2000:]}
                # in the run's log only: `measure.json` keeps the counts
                print("EVIDENCE", name, json.dumps(rows[name].pop("evidence", None), ensure_ascii=False), flush=True)
                print(name, json.dumps(rows[name].get("presses") or rows[name].get("error")), flush=True)
                print(rows[name].get("trace") or "", flush=True)
                path.write_text(json.dumps({"daodan": daodan, "date": time.strftime("%Y-%m-%d"),
                                            "projects": dict(sorted(rows.items())),
                                            "decision": decide(rows)}, indent=1, ensure_ascii=False) + "\n",
                                encoding="utf-8")
        print("WROTE", path, flush=True)


if __name__ == "__main__" and sys.argv[1:2] == ["inside"]:
    print("RESULT " + json.dumps(inside(sys.argv[2], sys.argv[3:4] == ["layout"]), ensure_ascii=False), flush=True)
