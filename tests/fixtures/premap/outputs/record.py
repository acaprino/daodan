"""Record a tool's answers again in the recordings the tests replay, in a container only (Modal, or
tests/modal_pytest.py's image locally):

    modal run tests/modal_pytest.py --command "python tests/fixtures/premap/outputs/record.py cargo rust_bin" \
        --fetch tests/fixtures/premap/outputs/rust_bin.json

The tool is its name in `container_runner.TOOLS`, and its version what the program of that name, else the one its first
command runs, answers to `--version`: a tool whose program answers none (angular-workspace's script, go) is not recorded
here, nor Gradle, whose runner runs a command again on the JDK its build asks for (`TOOLS`' `asks`), nor one that runs
on the C compiler, GNU Make or autotools of `container_runner.IMAGE`, which tests/modal_pytest.py's image lacks (cmake,
meson, make, autotools-model). A case is a project of `projects.json`, whose recording is `<case>.json` beside this
file, or a fixture of the corpus or a real project of `examples/` (the commit its `source.json` names, fetched with
git), whose recording is its archive in `results/premap-runs/`, written again compressed: `--fetch` brings back text
alone (`modal_pytest.run`), so a corpus case is recorded where the checkout is mounted, in that image locally. The case
is copied to `/work`, and the tool's commands are those the pre-map asks of it there (`premap.write`, the other tools
answered as the tests replay the case: a case of `projects.json` from `recording.answers`, where a command asked before
the tool's that it holds no answer to stops the script; a corpus archive from its runs, where a command it does not
hold leaves its source `model_not_run`, as in tests/test_findings_premap.py). The run is the one Daodan's runner plans
for them (`container_runner.prepared`), set up as its
preparation does: the recipes of the needs the commands name (Poetry), the tool's files and those the commands carry in
`IN`, the setup in `/work` with, where the tool reads the project's Node packages (`TOOLS`' `restores`), the case's
restore, refused where the sources before it refused it, and their lifecycle scripts after the commands of the
preparation; each command runs in its folder in `/work` with the container's environment under its own. The network is
the container's, not Daodan's proxy, which opens only the registries, the tool's hosts and those of the restore: a
restore that reaches another host (a `git+https` dependency) installs here what it would not in Daodan's run, where it
is a gap. The project's toolchains are not installed. The tool's runs in the recording are replaced by these, where the
old ones were, the first with the gaps the runner gives it (`container_runner.prepared` with the toolchains the pre-map
states, `setup_gaps`), and its
`versions` entry says they were made here, not by Daodan's engine, whose run the other entries may describe.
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
from tests.fixtures.premap.recording import NotRecorded, answers, require_container  # noqa: E402

WORK = Path("/work")
CORPUS = ROOT / "tests/fixtures/benchmarks/project-model"


def _asked(tool: str, name: str, path: Path, record: dict) -> tuple[list[dict], tuple, tuple]:
    """The tool's commands as the pre-map asks them of the case in `WORK`, the `yarn.lock` entries the sources before
    it refused and the toolchains the readers state (`premap.derive`); the other tools answer as the tests replay the
    case (`recording.answers`, or the runs of its corpus archive)."""
    corpus = path.suffix == ".gz"
    held = ({json.dumps(run["command"], sort_keys=True): run["result"] for run in record["runs"]} if corpus
            else answers(name))
    asked, missing = [], []

    def run(commands: list[dict], toolchains=(), refused=()) -> list[dict]:
        if commands[0]["tool"] == tool:
            asked.append((commands, refused, toolchains))
            raise LookupError("recorded after the pre-map")  # the tool's source fails: what it reads is not needed here
        keys = [json.dumps(command, sort_keys=True) for command in commands]
        if all(key in held for key in keys):
            return [held[key] for key in keys]
        if not (asked or corpus):  # the sources run in order: only one before the tool's changes what it is asked
            missing.extend(f"{c['tool']} in {c['cwd']}" for c, key in zip(commands, keys) if key not in held)
        raise NotRecorded(f"{commands[0]['tool']}: not recorded")
    with tempfile.TemporaryDirectory() as out:
        manifest = Path(out) / "manifest.sqlite"
        snapshot.read_project(WORK, manifest)
        premap.write(manifest, runner=run)
    if missing:  # the tests' replay fails that source, and the tool would be asked under a pre-map they do not replay
        raise SystemExit(f"{name}: the recording holds no answer to {sorted(set(missing))}")
    [found] = asked
    return found


def _unpack(files: list, carried: dict, tools: dict | None) -> str:
    """The files the setup unpacks and those the commands carry in `IN`, the recipes of the needs as root before it
    (`container.tool_script`); what those printed, as the preparation's log holds it."""
    shutil.rmtree(container_runner.STATE, ignore_errors=True)
    Path(container_runner.IN).mkdir(parents=True)
    for url, sha256, name in files:
        shutil.copy(container_runner.fetched(url, sha256, name), Path(container_runner.IN) / name)
    for name, text in carried.items():
        (Path(container_runner.IN) / name).write_text(text, encoding="utf-8")
    if not (tools and tools["lines"]):
        return ""
    done = _run({"argv": ["sh", "-c", container.tool_script(tools)], "cwd": ".", "env": container_runner.ENV})
    if done["returncode"]:
        raise SystemExit(f"the needs' recipes failed: {done['stderr'][-4000:]}")
    return done["stdout"] + done["stderr"]


def _run(command: dict) -> dict:
    """`command` in its folder in `WORK`, with the container's environment under its own."""
    done = subprocess.run(command["argv"], cwd=WORK / command["cwd"], env={**os.environ, **command["env"]},
                          capture_output=True, text=True)
    return {"returncode": done.returncode, "stdout": done.stdout, "stderr": done.stderr, "root": str(WORK)}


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
    require_container("the tools' answers")
    # Gradle's runner runs a command again on the JDK its build asks for; the others run on what
    # `container_runner.IMAGE` carries (a C compiler, GNU Make, autotools), which tests/modal_pytest.py's image lacks
    if container_runner.TOOLS[tool].get("asks") or tool in ("cmake", "meson", "make", "autotools-model"):
        raise SystemExit(f"{tool} needs what this script does not set up: cmake/, meson/ and versions/gradle/ have "
                         "recorders of their own")
    for name in cases:
        path, record = _case(name)
        commands, refused, toolchains = _asked(tool, name, path, record)
        planned = container_runner.prepared(WORK, commands, toolchains, refused)[4]  # with the toolchains not installed
        carried, ran, files, _, _, tools, shared = container_runner.prepared(WORK, commands, refused=refused)
        said = _unpack(files, carried, tools)
        setup = _run(ran[0])
        if setup["returncode"]:
            raise SystemExit(f"{name}: the {tool} setup failed: {setup['stderr'][-4000:]}")
        env = {**os.environ, **ran[1]["env"]}
        program = tool if shutil.which(tool, path=env["PATH"]) else commands[0]["argv"][0]
        version = subprocess.run([program, "--version"], env=env, capture_output=True, text=True,
                                 check=True).stdout.strip()
        results = [None] * len(commands)
        for phase in ("prepare", "execute"):
            for number, command in enumerate(ran[1:]):
                if command["phase"] == phase:
                    results[number] = _run(command)
            if phase == "prepare" and shared.get("generate"):  # as `container.run_in_container` runs them
                done = _run({"argv": ["sh", "-c", shared["generate"]], "cwd": ".", "env": container_runner.ENV})
                said += done["stdout"] + done["stderr"]
        if stated := [*planned, *container_runner.setup_gaps(tools, said, setup["stderr"])]:
            results[0]["gaps"] = stated
        old = [n for n, run in enumerate(record["runs"]) if run["command"]["tool"] == tool]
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
