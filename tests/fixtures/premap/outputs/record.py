"""Record npm's, cargo's or Renovate's answers again in the recordings the tests replay, in a container only (Modal,
or tests/modal_pytest.py's image locally):

    modal run tests/modal_pytest.py --command "python tests/fixtures/premap/outputs/record.py cargo rust_bin" \
        --fetch tests/fixtures/premap/outputs/rust_bin.json

The tool is its name in `container_runner.TOOLS`, and its version what the program of that name, else the one its first
command runs, answers to `--version`: a tool whose program answers none (angular-workspace's script, go) is not recorded
here. A case is a project of `projects.json`, whose recording is `<case>.json` beside this file, or a fixture
of the corpus or a real project of `examples/` (the commit its `source.json` names, fetched with git), whose recording
is its archive in `results/premap-runs/`, written again compressed: `--fetch` brings back text alone
(`modal_pytest.run`), so a corpus case is recorded where the checkout is mounted, in that image locally. The case is
copied to `/work`, and the tool's commands are those the pre-map asks of it there (`premap.write`, the other tools
answered as the recording holds them: the units and the refusals of the sources before it). The tool is set up as
`container_runner.plan` sets it up: the recipes of the needs the commands name (Poetry), its files, and where it reads
the project's Node packages (`TOOLS`' `restores`) the restore the runner gives it (`container_runner._node`) with their
lifecycle scripts; the files the commands carry go in `IN`, and each command runs in its folder in `/work` with the
container's environment, those of the preparation first. The project's toolchains are not installed. The tool's runs in
the recording are replaced by these, where the old ones were, and its `versions` entry says they were made here, not by
Daodan's engine, whose run the other entries may describe.
"""
from __future__ import annotations

import gzip
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))

from daodan.core import container, container_runner, premap, snapshot  # noqa: E402

WORK = Path("/work")
CORPUS = ROOT / "tests/fixtures/benchmarks/project-model"


def _asked(tool: str, record: dict) -> tuple[list[dict], tuple]:
    """The tool's commands as the pre-map asks them of the case in `WORK`, and the `yarn.lock` entries the sources
    before it refused (`premap.derive`); the other tools answer as `record` holds them."""
    held = {json.dumps(run["command"], sort_keys=True): run["result"] for run in record["runs"]}
    asked = []

    def run(commands: list[dict], refused=()) -> list[dict]:
        if commands[0]["tool"] != tool:
            return [held[json.dumps(command, sort_keys=True)] for command in commands]
        asked.append((commands, refused))
        raise LookupError("recorded after the pre-map")  # the tool's source fails: what it reads is not needed here
    with tempfile.TemporaryDirectory() as out:
        manifest = Path(out) / "manifest.sqlite"
        snapshot.read_project(WORK, manifest)
        premap.write(manifest, runner=run)
    [(commands, refused)] = asked
    return commands, refused


def _setup(tool: str, commands: list[dict], refused) -> dict:
    """The recipes of the needs the plan for `commands` names, as the run's tool phase does, then the tool unpacked in
    `T` from the checked files it names (Renovate's workflow reader carries its own) and the case's restore where the
    tool reads it, as the run's first command does; the files the commands carry in `IN`. Its environment, over the
    image's (its proxy and certificates)."""
    restored = (container_runner._node(WORK, refused) if container_runner.TOOLS[tool].get("restores") == "node"
                else {"lines": []})
    first, files, _, _, tools = container_runner.plan(tool, commands, restores=[*restored["lines"],
                                                                               *restored.get("generate", ())],
                                                      needs=restored.get("needs", ()))
    shutil.rmtree(container_runner.STATE, ignore_errors=True)
    Path(container_runner.IN).mkdir(parents=True)
    for url, sha256, name in files:
        shutil.copy(container_runner.fetched(url, sha256, name), Path(container_runner.IN) / name)
    for name, text in {name: text for c in commands for name, text in (c.get("inputs") or {}).items()}.items():
        (Path(container_runner.IN) / name).write_text(text, encoding="utf-8")
    if tools and tools["lines"]:
        subprocess.run(["sh", "-c", container.tool_script(tools)], env={**os.environ, **container_runner.ENV},
                       check=True)
    subprocess.run(first["argv"], cwd=WORK, env={**os.environ, **first["env"]}, check=True)
    return {**os.environ, **container_runner.ENV, **container_runner.TOOLS[tool].get("env", {})}


def _case(name: str) -> tuple[Path, dict]:
    """The case copied to `WORK`, and its recording's path and content."""
    shutil.rmtree(WORK, ignore_errors=True)
    projects = json.loads((HERE.parent / "projects.json").read_text(encoding="utf-8"))
    if name in projects:
        for rel, text in projects[name].items():
            (WORK / rel).parent.mkdir(parents=True, exist_ok=True)
            (WORK / rel).write_text(text, encoding="utf-8", newline="\n")
        path = HERE / f"{name}.json"
        return path, json.loads(path.read_text(encoding="utf-8"))
    if (CORPUS / "fixtures" / name).is_dir():
        shutil.copytree(CORPUS / "fixtures" / name, WORK, ignore=shutil.ignore_patterns("expected.json"))
    else:
        origin = json.loads((ROOT / "examples" / name / "source.json").read_text(encoding="utf-8"))
        subprocess.run(["git", "init", "-q", str(WORK)], check=True)
        subprocess.run(["git", "-C", str(WORK), "fetch", "-q", "--depth", "1", origin["repo"], origin["commit"]],
                       check=True)
        subprocess.run(["git", "-C", str(WORK), "checkout", "-q", "FETCH_HEAD"], check=True)
        shutil.rmtree(WORK / ".git")
    path = CORPUS / "results/premap-runs" / f"{name}.json.gz"
    return path, json.loads(gzip.decompress(path.read_bytes()))


def main(tool: str, *cases: str) -> None:
    if not (os.environ.get("MODAL_TASK_ID") or Path("/.dockerenv").is_file()):
        raise SystemExit("Record the tools' answers in a container only (Modal, or tests/modal_pytest.py's image).")
    for name in cases:
        path, record = _case(name)
        commands, refused = _asked(tool, record)
        env = _setup(tool, commands, refused)
        program = tool if shutil.which(tool, path=env["PATH"]) else commands[0]["argv"][0]
        version = subprocess.run([program, "--version"], env=env, capture_output=True, text=True,
                                 check=True).stdout.strip()
        results = [None] * len(commands)
        for phase in ("prepare", "execute"):
            for number, command in enumerate(commands):
                if command["phase"] == phase:
                    done = subprocess.run(command["argv"], cwd=WORK / command["cwd"], env={**env, **command["env"]},
                                          capture_output=True, text=True)
                    results[number] = {"returncode": done.returncode, "stdout": done.stdout, "stderr": done.stderr,
                                       "root": str(WORK)}
        old = [n for n, run in enumerate(record["runs"]) if run["command"]["tool"] == tool]
        # The product's runner gives the first answer the gaps of its plan for the project's toolchains
        # (`container_runner.plan`, `stated`: `toolchain_unavailable`), which this script does not plan: they stay as
        # they were recorded. The old answer's other gaps were its own run's (its copy, the hosts it asked for).
        planned = [gap for gap in record["runs"][old[0]]["result"].get("gaps") or ()
                   if gap["kind"] == "toolchain_unavailable"] if old else None
        if planned:
            results[0]["gaps"] = planned
        kept = [run for run in record["runs"] if run["command"]["tool"] != tool]
        at = old[0] if old else len(kept)
        kept[at:at] = [{"command": c, "result": r} for c, r in zip(commands, results)]
        record["runs"] = kept
        record["versions"][tool] = (f"{version}: tests/fixtures/premap/outputs/record.py, in tests/modal_pytest.py's"
                                    " image, not Daodan's engine")
        text = json.dumps(record, indent=1) + "\n"
        path.write_bytes(gzip.compress(text.encode("utf-8"), 9, mtime=0) if path.suffix == ".gz" else text.encode("utf-8"))
        print(f"{name}: {len(commands)} {tool} commands, {sum(r['returncode'] != 0 for r in results)} failed")


if __name__ == "__main__":
    main(*sys.argv[1:])
