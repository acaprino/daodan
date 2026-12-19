"""Record Gradle's answers for a case into `<case>.json` beside this file, in a container
only (Modal, or tests/modal_pytest.py's image locally):

    modal run tests/modal_pytest.py --command "python tests/fixtures/premap/versions/gradle/record.py <case>" \
        --fetch tests/fixtures/premap/versions/gradle/<case>.json

Use `--all` in place of the case to refresh all recorded cases with one tool installation. Fetch
`tests/fixtures/premap/versions/gradle-answers.json`, a map of filenames to the exact text of the new files.

The case is `tests/fixtures/premap/versions/<case>/`, else the corpus fixture `tests/fixtures/benchmarks/project-model/fixtures/<case>/`
or a real project cloned at the commit in `examples/<case>/source.json`. It is copied to `/work/<case>` and each command of
`gradle.commands` runs in its folder there, with the Gradle `premap.gradle` names (`DOWNLOAD`) on Temurin's JDK 17
(`preparation.TEMURIN`), each checked by its sha256.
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
import zipfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO))

from daodan.core import preparation  # noqa: E402
from daodan.core.premap import gradle  # noqa: E402

OPT = Path("/opt/daodan-record")
CORPUS = REPO / "tests/fixtures/benchmarks/project-model/fixtures"
EXAMPLES = REPO / "examples"


def fetch(url: str, sha256: str) -> bytes:
    data = urllib.request.urlopen(url).read()
    assert hashlib.sha256(data).hexdigest() == sha256, url
    return data


def project(case: str, work: Path) -> None:
    own = HERE.parent / case
    fixture = own if own.is_dir() else CORPUS / case
    if fixture.is_dir() and not (fixture / "source.json").is_file():
        shutil.copytree(fixture, work, ignore=shutil.ignore_patterns("expected.json"))
        return
    source = (fixture if fixture.is_dir() else EXAMPLES / case) / "source.json"
    origin = json.loads(source.read_text(encoding="utf-8"))
    subprocess.run(["git", "init", "-q", str(work)], check=True)
    subprocess.run(["git", "-C", str(work), "fetch", "-q", "--depth", "1", origin["repo"], origin["commit"]], check=True)
    subprocess.run(["git", "-C", str(work), "checkout", "-q", "FETCH_HEAD"], check=True)
    shutil.rmtree(work / ".git")


def tools() -> tuple[Path, Path]:
    shutil.rmtree(OPT, ignore_errors=True)
    tarfile.open(fileobj=io.BytesIO(fetch(*preparation.TEMURIN))).extractall(OPT / "jdk", filter="tar")
    zipfile.ZipFile(io.BytesIO(fetch(*gradle.DOWNLOAD[0]))).extractall(OPT / "gradle")
    [jdk] = (OPT / "jdk").glob("*/bin")
    [bin_dir] = (OPT / "gradle").glob("*/bin")
    for tool in [*bin_dir.iterdir(), *jdk.iterdir()]:
        tool.chmod(0o755)
    return jdk, bin_dir


def record_case(case: str, jdk: Path, bin_dir: Path) -> None:
    if not case or case == ".." or Path(case).name != case:
        raise SystemExit("Pass a fixture name without a path.")
    work = Path("/work") / case
    shutil.rmtree(work, ignore_errors=True)
    # `gradle.SCRIPT` skips a folder an earlier run listed there: each case starts with neither list
    for listed in ("/tmp/gradle-answered.txt", "/tmp/gradle-configured.txt"):
        Path(listed).unlink(missing_ok=True)
    project(case, work)

    class Inventory:
        files = sorted(p.relative_to(work).as_posix() for p in work.rglob("*") if p.is_file())

    class Context:
        inventory = Inventory()

    runs = []
    for command in gradle.commands(Context()):
        env = {**os.environ, **command["env"], "JAVA_HOME": str(jdk.parent),
               "PATH": f"{bin_dir}:{jdk}:{os.environ['PATH']}"}
        done = subprocess.run(command["argv"], cwd=work / command["cwd"], env=env, capture_output=True, text=True)
        print(case, command["cwd"], done.returncode, flush=True)
        runs.append({"command": command, "result": {"returncode": done.returncode, "stdout": done.stdout,
                                                    "stderr": done.stderr, "root": str(work)}})
    record = {"source": f"{case}: gradle {gradle.VERSION} on Temurin 17.0.21, Modal's image (tests/modal_pytest.py),"
                        " recorded by record.py", "runs": runs}
    (HERE / f"{case}.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if not os.environ.get("MODAL_TASK_ID"):
        raise SystemExit("Record Gradle builds in the Modal test container only.")
    if sys.argv[1] == "--all":
        paths = sorted(HERE.glob("*.json"))
        installed = tools()
        for path in paths:
            record_case(path.stem, *installed)
        answers = {path.name: path.read_text(encoding="utf-8") for path in paths}
        (HERE.parent / "gradle-answers.json").write_text(json.dumps(answers), encoding="utf-8")
    else:
        record_case(sys.argv[1], *tools())
