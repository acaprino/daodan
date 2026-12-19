"""Record CMake's answers for each case into `<case>.json`, in a container only. Locally, which costs nothing, in an
image built as tests/modal_pytest.py's `image` is (Python 3.13 with its pip packages, git, xz and Node 24.22.3), with
the checkout mounted at `/repo` and, behind a proxy, its variables and the host's network:

    docker run --rm -e HTTP_PROXY -e HTTPS_PROXY --network host -v "$PWD":/repo -w /repo <image> \
        python tests/fixtures/premap/cmake/record.py <case> [<case> ...]

or on Modal, whose `--fetch` takes the recordings to bring back as one comma-separated list:

    modal run tests/modal_pytest.py --command "python tests/fixtures/premap/cmake/record.py <case> [<case> ...]" \
        --fetch tests/fixtures/premap/cmake/<case>.json[,...]

A case is the folder beside this file (`<case>/`), else the benchmark fixture of its name
(`tests/fixtures/benchmarks/project-model/fixtures/`). What Daodan's container carries for the commands is set up as
there: the tool's files (`container_runner.TOOLS["cmake"]`: CMake at `premap.cmake`'s pin, Ninja) and those of each
need the commands name (`preparation.NEEDS`: a cross compiler, vcpkg, Conan), checked by their sha256, after the
compilers and Make of Daodan's image (`container_runner.IMAGE`), from Debian. The case is copied to `/work` and each
command of `cmake.commands` runs in its folder there, with Daodan's environment (`preparation.ENV`) and the network the
container has, where Daodan's preparation opens only the registries and the hosts of the needs: a case whose answer
rests on a host Daodan keeps closed (conan-profile) is recorded in Daodan's own container.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))

from daodan.core import container_runner, preparation  # noqa: E402
from daodan.core.premap import cmake  # noqa: E402

CORPUS = HERE.parents[1] / "benchmarks/project-model/fixtures"
WORK = Path("/work")
PACKAGES = ("gcc", "g++", "make", "zlib1g-dev")  # what the tests image lacks of Daodan's that the cases configure with
APT = 'apt-get -qq -o Acquire::http::Proxy="$HTTP_PROXY"'


def main(cases: list[str]) -> None:
    if not (os.environ.get("MODAL_TASK_ID") or Path("/.dockerenv").is_file()):
        raise SystemExit("Record CMake's answers in a container only (Modal, or tests/modal_pytest.py's image).")
    subprocess.run(["sh", "-c", f"{APT} update && {APT} install -y --no-install-recommends {' '.join(PACKAGES)}"],
                   check=True)
    asked = {need for case in cases for command in cmake.commands(_context(_source(case)))
             for need in command.get("needs", ())}
    spec, needs = container_runner.TOOLS["cmake"], preparation.setup(asked)
    Path(preparation.IN).mkdir(parents=True, exist_ok=True)
    for url, sha256, name in [*spec["files"], *needs["files"]]:
        shutil.copyfile(container_runner.fetched(url, sha256, name), Path(preparation.IN) / name)
    lines = [f"mkdir -p {preparation.T}/bin {preparation.ENV['HOME']}", *spec["setup"], *needs["lines"]]
    done = subprocess.run(["sh", "-c", " && ".join(f"( {line} )" for line in lines)], env=_env(), capture_output=True,
                          text=True)
    if done.returncode or preparation.missing(done.stderr):  # a need's setup that fails says so and goes on
        sys.exit(done.stderr[-4000:])
    for case in cases:
        record(case)


def _source(case: str) -> Path:
    return HERE / case if (HERE / case).is_dir() else CORPUS / case


def _context(folder: Path):
    listed = sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*")
                    if p.is_file() and p.name != "expected.json")

    class Inventory:
        files, headers = listed, set(listed)
        text = staticmethod(lambda rel: (folder / rel).read_text(encoding="utf-8"))

    class Context:
        inventory = Inventory()

    return Context()


def _env() -> dict:
    return {**os.environ, **preparation.ENV}


def record(case: str) -> None:
    shutil.rmtree(WORK, ignore_errors=True)
    shutil.rmtree(cmake.PREP, ignore_errors=True)  # a top's key names its restore in every case
    shutil.copytree(_source(case), WORK, ignore=shutil.ignore_patterns("expected.json"))
    runs = []
    for command in cmake.commands(_context(WORK)):
        done = subprocess.run(command["argv"], cwd=WORK / command["cwd"], env={**_env(), **command["env"]},
                              capture_output=True, text=True)
        runs.append({"command": command, "result": {"returncode": done.returncode, "stdout": done.stdout,
                                                    "stderr": done.stderr, "root": str(WORK)}})
    answers = {"versions": {"cmake": cmake.VERSION}, "image": "tests/modal_pytest.py", "runs": runs}
    (HERE / f"{case}.json").write_text(json.dumps(answers, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
