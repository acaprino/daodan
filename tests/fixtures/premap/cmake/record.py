"""Record CMake's answers for each case into `<case>.json`, in a container only. Locally, which costs nothing, in
`<image>`, one you build yourself with what tests/modal_pytest.py's `image` installs (Python 3.13 with its pip packages,
git, xz and Node 24.22.3: the repository keeps no local build of it), with the checkout mounted at `/repo` and, behind a
proxy, its variables and the host's network:

    docker run --rm -e HTTP_PROXY -e HTTPS_PROXY --network host -v "$PWD":/repo -w /repo <image> \
        python tests/fixtures/premap/cmake/record.py <case> [<case> ...]

or on Modal, whose `--fetch` takes the recordings to bring back as one comma-separated list:

    modal run tests/modal_pytest.py --command "python tests/fixtures/premap/cmake/record.py <case> [<case> ...]" \
        --fetch tests/fixtures/premap/cmake/<case>.json[,...]

A case is the folder beside this file (`<case>/`), else the benchmark fixture of its name
(`tests/fixtures/benchmarks/project-model/fixtures/`). What Daodan's container carries for the commands is set up as
its runner plans it (`container_runner.prepared`, run by `recording.py`): the tool's files
(`container_runner.TOOLS["cmake"]`: CMake at `premap.cmake`'s pin, Ninja) and those of each need the commands name
(`preparation.NEEDS`: a cross compiler, vcpkg, Conan), checked by their sha256, with the needs' recipes as root first
where they install outside the image, after the compilers and Make of Daodan's image (`container_runner.IMAGE`), from
Debian. The case is copied to `/work` and each command of `cmake.commands` runs in its folder there, those of the
preparation first, with Daodan's environment (`preparation.ENV`) and the network the
container has, where Daodan's preparation opens only the registries and the hosts of the needs: a case whose answer
rests on a host Daodan keeps closed (conan-profile) is recorded in Daodan's own container.
"""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))

from daodan.core import container_runner  # noqa: E402
from daodan.core.premap import cmake  # noqa: E402
from tests.fixtures.premap.recording import WORK, answered, require_container, run, unpack  # noqa: E402

CORPUS = HERE.parents[1] / "benchmarks/project-model/fixtures"
# what the tests image lacks of Daodan's that the cases configure with
PACKAGES = ("gcc", "g++", "make", "zlib1g-dev", "pkgconf", "libgtk-4-dev")
APT = 'apt-get -qq -o Acquire::http::Proxy="$HTTP_PROXY"'


def main(cases: list[str]) -> None:
    require_container("CMake's answers")
    subprocess.run(["sh", "-c", f"{APT} update && {APT} install -y --no-install-recommends {' '.join(PACKAGES)}"],
                   check=True)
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


def record(case: str) -> None:
    shutil.rmtree(WORK, ignore_errors=True)
    shutil.copytree(_source(case), WORK, ignore=shutil.ignore_patterns("expected.json"))
    commands = cmake.commands(_context(WORK))
    carried, ran, files, _, _, tools, _ = container_runner.prepared(WORK, commands)
    said = unpack(files, carried, tools)
    setup = run(ran[0])
    if setup["returncode"] or container_runner.setup_gaps(said, setup["stderr"]):  # a failing need says so
        sys.exit(f"{case}: the setup failed: {(said + setup['stderr'])[-4000:]}")
    runs = [{"command": command, "result": result} for command, result in zip(commands, answered(ran)[0])]
    answers = {"versions": {"cmake": cmake.VERSION}, "image": "tests/modal_pytest.py", "runs": runs}
    (HERE / f"{case}.json").write_text(json.dumps(answers, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
