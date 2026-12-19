"""Record TypeScript's answers for cases of the pre-map's `projects.json` into `<case>.json` beside this file, in a
container only (Modal, or tests/modal_pytest.py's image locally):

    modal run tests/modal_pytest.py --command "python tests/fixtures/premap/tsc/record.py <case> [<case> ...]" \
        --fetch tests/fixtures/premap/tsc/<case>.json[,...]

TypeScript at `tsc.VERSION`, the registry's tarball checked by the sha512 of its `dist.integrity`, goes where Daodan's
container keeps it (`T/npm`, where `tsc.BASES` finds it) and runs on the image's Node; each case is written to `/work`
and each command of `tsc.commands` runs in its folder there. No restore runs first: an `extends` into a package stays
unresolved, as after a restore that brings none.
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
import tempfile
import urllib.request

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))

from daodan.core import preparation  # noqa: E402
from daodan.core.premap import tsc  # noqa: E402

DOWNLOAD = (f"https://registry.npmjs.org/typescript/-/typescript-{tsc.VERSION}.tgz",
            "cb64efbb14993c3c906a490544f6472859be28a56a222b1d83dfc26709bd7edbca5cb3fc3515a3dfcfce0e335baf8dd2b"
            "285ea36e022b047f519d0b1a9671d07")
TYPESCRIPT = Path(f"{preparation.T}/npm/lib/node_modules/typescript")
PROJECTS = json.loads((HERE.parent / "projects.json").read_text(encoding="utf-8"))
WORK = Path("/work")


def install() -> None:
    url, sha512 = DOWNLOAD
    data = urllib.request.urlopen(url).read()
    assert hashlib.sha512(data).hexdigest() == sha512, url
    shutil.rmtree(TYPESCRIPT, ignore_errors=True)
    TYPESCRIPT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as unpacked:
        tarfile.open(fileobj=io.BytesIO(data)).extractall(unpacked, filter="data")
        shutil.move(f"{unpacked}/package", TYPESCRIPT)
    for tool in (TYPESCRIPT / "bin").iterdir():
        tool.chmod(0o755)


def record(case: str, env: dict, node: str) -> None:
    shutil.rmtree(WORK, ignore_errors=True)
    for rel, text in PROJECTS[case].items():
        (WORK / rel).parent.mkdir(parents=True, exist_ok=True)
        (WORK / rel).write_text(text, encoding="utf-8", newline="\n")

    class Inventory:
        files = sorted(PROJECTS[case])

    class Context:
        inventory = Inventory()

    runs = []
    for command in tsc.commands(Context()):
        done = subprocess.run(command["argv"], cwd=WORK / command["cwd"], env={**env, **command["env"]},
                              capture_output=True, text=True)
        print(case, command["cwd"], done.returncode, flush=True)
        runs.append({"command": command, "result": {"returncode": done.returncode, "stdout": done.stdout,
                                                    "stderr": done.stderr, "root": str(WORK)}})
    stored = {"versions": {"typescript": tsc.VERSION, "node": node}, "image": "tests/modal_pytest.py", "runs": runs}
    (HERE / f"{case}.json").write_text(json.dumps(stored, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if not (os.environ.get("MODAL_TASK_ID") or Path("/.dockerenv").is_file()):
        raise SystemExit("Record TypeScript's answers in a container only (Modal, or tests/modal_pytest.py's image).")
    install()
    environment = {**os.environ, "PATH": f"{TYPESCRIPT}/bin:{os.environ['PATH']}"}
    version = subprocess.run(["node", "--version"], capture_output=True, text=True, check=True).stdout.strip()
    for name in sys.argv[1:]:
        record(name, environment, version.removeprefix("v"))
