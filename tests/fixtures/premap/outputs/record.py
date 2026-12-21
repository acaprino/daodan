"""Record a tool's answers again in the recordings the tests replay, in a container only (Modal, or
tests/modal_pytest.py's image locally):

    modal run tests/modal_pytest.py --command "python tests/fixtures/premap/outputs/record.py cargo rust_bin" \
        --fetch tests/fixtures/premap/outputs/rust_bin.json

For npm and other Node managers in a synthetic fixture use Kiri, including its network policy.

    modal run tests/modal_engine_pytest.py --command "python tests/fixtures/premap/outputs/record.py --node local_deps" \\
        --fetch tests/fixtures/premap/outputs/local_deps.json

The tool is its name in `container_runner.TOOLS`, and its version what the program of that name, else the one its first
command runs (a path in the project, `./node_modules/.bin/turbo`, from that command's folder), answers to `--version`.
Not recorded here (`OWN`, with the recorder of its own where there is one): a tool whose program answers none
(angular-workspace's script and daodan-dockerfile, Daodan's own programs; go and zig, which answer `go version` and
`zig version`; maven, whose commands run `sh -c` and whose program is `mvn`; profiles, whose commands run `sh -c`,
kustomize and helm, which answer `version`), Gradle, whose runner runs a command again on the JDK its build asks for
(`TOOLS`' `asks`), and one that runs on the C compiler, GNU Make or autotools of `container_runner.IMAGE`, which
tests/modal_pytest.py's image lacks (cmake, meson, make, autotools-model). Nor are the tools of the entry points
(angular, astro, next, noir, nuxt, react-router, sveltekit), which `premap.write` never asks: the script stops where
the pre-map asks the tool nothing. A case is a
project of `projects.json`, whose recording is `<case>.json` beside this file, or a fixture of the corpus or a real
project of `examples/` (the commit its `source.json` names, fetched with git), whose recording is its archive in
`results/premap-runs/`, written again compressed: `--fetch` brings back text alone (`modal_pytest.run`), so a corpus
case is recorded where the checkout is mounted, in that image locally. The case is copied to `/work`, and the tool's
commands are those the pre-map asks of it there (`premap.write`, the other tools answered as the tests replay the case:
a case of `projects.json` from `recording.answers`, where a command asked before the tool's that it holds no answer to
stops the script; a corpus archive from its runs, where a command it does not hold leaves its source `model_not_run`, as
in tests/test_findings_premap.py). The run is the one Daodan's runner plans for them (`container_runner.prepared`, with
the toolchains the pre-map states), set up as its preparation does: the recipes of the needs the commands name (Poetry),
the tool's files and those the commands carry in `IN`, the setup in `/work`, which installs through mise the toolchains
the tool runs on (`TOOLS`' `runs_on`, on the libraries of `container_runner.IMAGE` they need, which the tests' image
carries: libatomic for Node 26), with, where the tool reads the project's Node packages (`TOOLS`' `restores`), the
case's restore, refused where the sources before it refused it, and their lifecycle scripts after the commands of the
preparation; each command runs in its folder in `/work` with the container's environment under its own. The network is
the container's, not Daodan's proxy, which opens only the registries, the tool's hosts and those of the restore: a
restore that reaches another host (a `git+https` dependency) installs here what it would not in Daodan's run, where it
is a gap. The copy is the case's files as they are, not `container.copy_perimeter`'s, so its gaps (a link outside) and
the placeholders of tracked .env files are not here. The tool's runs in the recording are replaced by these, where the
old ones were, the first with the gaps the runner gives it (the plan's and `setup_gaps`), and its `versions` entry says
they were made here, not by Daodan's engine, whose run the other entries may describe.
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

from daodan.core import container_runner, premap, snapshot  # noqa: E402
from tests.fixtures.premap.recording import (  # noqa: E402
    WORK, NotRecorded, answered, answers, require_container, run, unpack)

CORPUS = ROOT / "tests/fixtures/benchmarks/project-model"
# the tools this script does not record (the module's docstring), with the recorder that records each, where one does
OWN = {"angular-workspace": None, "daodan-dockerfile": None, "go": None, "zig": None, "maven": "maven/record.py",
       "profiles": None, "gradle": "versions/gradle/record.py", "cmake": "cmake/record.py", "meson": "meson/record.py",
       "make": None, "autotools-model": None}


def _asked(tool: str, name: str, path: Path, record: dict, *, project=None) -> tuple[list[dict], tuple, tuple]:
    """The tool's commands as the pre-map asks them of the case in `WORK`, the `yarn.lock` entries the sources before
    it refused and the toolchains the readers state (`premap.derive`); the other tools answer as the tests replay the
    case (`recording.answers`, or the runs of its corpus archive)."""
    corpus = path.suffix == ".gz"
    held = ({json.dumps(run["command"], sort_keys=True): run["result"] for run in record["runs"]} if corpus
            else answers(name, checked=False))
    asked, missing = [], []

    def runner(commands: list[dict], toolchains=(), refused=()) -> list[dict]:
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
        snapshot.read_project(project or WORK, manifest)
        premap.write(manifest, runner=runner)
    if missing:  # the tests' replay fails that source, and the tool would be asked under a pre-map they do not replay
        raise SystemExit(f"{name}: the recording holds no answer to {sorted(set(missing))}")
    if not asked:
        raise SystemExit(f"{name}: the pre-map asks {tool} nothing here: a framework tool of the entry points (their "
                         "commands do not come from premap.write), or a tool this case does not use")
    [found] = asked
    return found


def _case(name: str) -> tuple[Path, dict]:
    """The case copied to `WORK`, and its recording's path and content."""
    shutil.rmtree(WORK, ignore_errors=True)
    projects = json.loads((HERE.parent / "projects.json").read_text(encoding="utf-8"))
    if name in projects:
        _write_project(WORK, projects[name])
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


def record_node_project(name: str) -> None:
    """Refresh a synthetic project's npm and workspace commands with the production Kiri runner."""
    from daodan.core import egress
    projects = json.loads((HERE.parent / "projects.json").read_text(encoding="utf-8"))
    files = projects[name]
    with tempfile.TemporaryDirectory() as out:
        work = Path(out) / "project"
        _write_project(work, files)
        path = HERE / f"{name}.json"
        record = json.loads(path.read_bytes())
        commands, refused, toolchains = _asked("npm", name, path, record, project=work)
        manifest = Path(out) / "manifest.sqlite"
        snapshot.read_project(work, manifest)
        with egress.analysis(str(work), allow_all_hosts=True):
            results = container_runner.runner(manifest)(commands, toolchains, refused)
            print(json.dumps(egress.answered(str(work))))
        version = next((r["stdout"].strip() for c, r in zip(commands, results, strict=True)
                        if c["argv"] == ["npm", "--version"] and not r["returncode"]), "workspace managers")
        _store(path, record, "npm", commands, results, f"{version}: Kiri, outputs/record.py --node {name}")


def _write_project(work, files):
    for rel, text in files.items():
        if Path(rel).is_absolute() or ".." in Path(rel).parts:
            raise ValueError(f"invalid project file {rel!r}")
        (work / rel).parent.mkdir(parents=True, exist_ok=True)
        (work / rel).write_text(text, encoding="utf-8", newline="\n")


def _store(path, record, tool, commands, results, version):
    old = [n for n, run in enumerate(record["runs"]) if run["command"]["tool"] == tool]
    kept = [run for run in record["runs"] if run["command"]["tool"] != tool]
    at = old[0] if old else len(kept)
    kept[at:at] = [{"command": c, "result": r} for c, r in zip(commands, results, strict=True)]
    record["runs"] = kept
    record["versions"][tool] = version
    text = json.dumps(record, indent=1) + "\n"
    path.write_bytes(gzip.compress(text.encode("utf-8"), 9, mtime=0) if path.suffix == ".gz" else text.encode("utf-8"))
    print(f"{path.stem}: {len(commands)} {tool} commands, {sum(r['returncode'] != 0 for r in results)} failed")


def main(tool: str, *cases: str) -> None:
    if tool == "--node":
        for name in cases:
            record_node_project(name)
        return
    require_container("the tools' answers")
    if tool in OWN or container_runner.TOOLS[tool].get("asks"):
        raise SystemExit(f"{tool} needs what this script does not set up: "
                         + (f"{OWN[tool]} records it" if OWN.get(tool) else "no recorder records it"))
    for name in cases:
        path, record = _case(name)
        commands, refused, toolchains = _asked(tool, name, path, record)
        carried, ran, files, _, planned, tools, shared = container_runner.prepared(WORK, commands, toolchains, refused)
        said = unpack(files, carried, tools)
        setup = run(ran[0])
        if setup["returncode"]:
            raise SystemExit(f"{name}: the {tool} setup failed: {setup['stderr'][-4000:]}")
        env = {**os.environ, **ran[1]["env"]}
        program = tool if shutil.which(tool, path=env["PATH"]) else commands[0]["argv"][0]
        version = subprocess.run([program, "--version"], cwd=WORK / commands[0]["cwd"], env=env, capture_output=True,
                                 text=True, check=True).stdout.strip()
        results, printed = answered(ran, shared.get("generate", ""))
        said += printed
        if stated := [*planned, *container_runner.setup_gaps(said, setup["stderr"])]:
            results[0]["gaps"] = stated
        _store(path, record, tool, commands, results,
               f"{version}: tests/fixtures/premap/outputs/record.py, in tests/modal_pytest.py's image, not Daodan's engine")


if __name__ == "__main__":
    main(*sys.argv[1:])
