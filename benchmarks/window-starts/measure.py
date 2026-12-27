"""The starts step 4 reads for real projects built with Cargo, CMake or Meson, and the window each one has.

    python benchmarks/window-starts/measure.py <folder> [<folder> ...]

In a container only: `README.md` beside this file says which. Each folder is a project; the commands of its build tool's
source (`premap.cargo`, `premap.cmake`, `premap.meson`) run as Daodan's container runs them
(`tests/fixtures/premap/recording.py`) and `premap.write` reads them. The project's desktop entries are not read, so
that only the build tool speaks. One JSON line for each project.
"""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from daodan.core import container_runner, premap, snapshot  # noqa: E402
from daodan.core.premap import cargo, cmake, meson  # noqa: E402
from tests.fixtures.premap.recording import WORK, answered, require_container, run, unpack  # noqa: E402

TOOLS = {"Cargo.toml": cargo, "CMakeLists.txt": cmake, "meson.build": meson}


def _runner(commands: list[dict]) -> list[dict]:
    carried, ran, files, _, _, tools, _ = container_runner.prepared(WORK, commands)
    said = unpack(files, carried, tools)
    setup = run(ran[0])
    if setup["returncode"] or container_runner.setup_gaps(said, setup["stderr"]):
        sys.exit(f"the setup failed: {(said + setup['stderr'])[-4000:]}")
    return answered(ran)[0]


def measure(project: Path) -> dict:
    tool = next(tool for name, tool in TOOLS.items() if (project / name).is_file())
    shutil.rmtree(WORK, ignore_errors=True)
    shutil.copytree(project, WORK, symlinks=True, ignore=shutil.ignore_patterns(".git"))
    with tempfile.TemporaryDirectory() as out:
        manifest = Path(out) / "manifest.sqlite"
        snapshot.read_project(WORK, manifest)
        record = premap.write(manifest, sources=(tool,), runner=_runner)
    starts = [{"program": start["argv"][-1].rpartition("/")[2], "declared_in": start["declared_in"],
               "window": (start.get("reaches") or {}).get("import")} for start in record.get("starts", ())]
    return {"project": project.name, "tool": tool.NAME, "windows": sum(one["window"] is not None for one in starts),
            "starts": starts, "gaps": sorted({f"{gap['kind']} {gap.get('path')}: {gap.get('detail')}"[:300]
                                              for gap in record["gaps"] if gap["kind"].startswith("model_")})}


if __name__ == "__main__":
    require_container("the starts of real projects")
    premap.desktop_entries.attach = lambda _record, _inventory: None
    for folder in sys.argv[1:]:
        print(json.dumps(measure(Path(folder))), flush=True)
