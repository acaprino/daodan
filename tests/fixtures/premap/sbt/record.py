"""Record sbt's answers for cases beside this file (`<case>/`) into `<case>.json`, in a container
only (Modal, or tests/modal_pytest.py's image locally):

    modal run tests/modal_pytest.py --command "python tests/fixtures/premap/sbt/record.py <case> [<case> ...]" \
        --fetch tests/fixtures/premap/sbt/<case>.json[,...]

The sbt launcher `premap.sbt` names (`DOWNLOAD`) runs on Temurin's JDK 17 (`preparation.TEMURIN`), each checked by its
sha256; each case is copied to `/work` and each command of `sbt.commands` runs in its folder there. For each command
node `sbt.read` names `{<folder>}<id>/<task>` (a project of another build), `show {<folder>}<id>/baseDirectory` runs
from the same folder, kept under `nodes`: sbt's own answer to that form, the folder of the project it resolves to.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import urllib.request

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))

from daodan.core import preparation  # noqa: E402
from daodan.core.premap import sbt  # noqa: E402

OPT = Path("/opt/daodan-record")
WORK = Path("/work")


def unpack(url: str, sha256: str, into: Path) -> None:
    data = urllib.request.urlopen(url).read()
    assert hashlib.sha256(data).hexdigest() == sha256, url
    tarfile.open(fileobj=io.BytesIO(data)).extractall(into, filter="tar")


def record(case: str, env: dict) -> None:
    shutil.rmtree(WORK, ignore_errors=True)
    shutil.copytree(HERE / case, WORK)

    class Inventory:
        files = sorted(p.relative_to(WORK).as_posix() for p in WORK.rglob("*") if p.is_file())
        headers = dict.fromkeys(files)  # `read` lists the command nodes of a build file the inventory holds

    class Context:
        inventory = Inventory()

    runs = []
    for command in sbt.commands(Context()):
        done = subprocess.run(command["argv"], cwd=WORK / command["cwd"], env={**env, **command["env"]},
                              capture_output=True, text=True)
        print(case, command["cwd"], done.returncode, flush=True)
        runs.append({"command": command, "result": {"returncode": done.returncode, "stdout": done.stdout,
                                                    "stderr": done.stderr, "root": str(WORK)}})
    read = sbt.read(Context(), [run["command"] for run in runs], [run["result"] for run in runs])
    shown = {(node["root"], *node["call"][:-1], node["call"][-1].rpartition("/")[0])
             for listing in read["facts"].get("command_files", ()) for node in listing["nodes"]
             if node["call"][-1].startswith("{")}
    nodes = []
    for cwd, *cli, prefix in sorted(shown):
        argv = [*cli, f"show {prefix}/baseDirectory"]
        done = subprocess.run(argv, cwd=WORK / cwd, env=env, capture_output=True, text=True)
        print(case, cwd, argv[-1], done.returncode, flush=True)
        nodes.append({"cwd": cwd, "argv": argv, "returncode": done.returncode, "stdout": done.stdout})
    stored = {"versions": {"sbt": sbt.VERSION}, "image": "tests/modal_pytest.py, Temurin 17.0.21", "runs": runs,
              "nodes": nodes}
    (HERE / f"{case}.json").write_text(json.dumps(stored, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if not os.environ.get("MODAL_TASK_ID"):
        raise SystemExit("Record sbt builds in the Modal test container only.")
    shutil.rmtree(OPT, ignore_errors=True)
    unpack(*preparation.TEMURIN, OPT / "jdk")
    unpack(*sbt.DOWNLOAD[0], OPT / "sbt")
    [jdk] = (OPT / "jdk").glob("*/bin")
    [launcher] = (OPT / "sbt").glob("*/bin")
    environment = {**os.environ, "JAVA_HOME": str(jdk.parent), "PATH": f"{launcher}:{jdk}:{os.environ['PATH']}"}
    for name in sys.argv[1:]:
        record(name, environment)
