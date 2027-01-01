"""What scip-python ends, by the versions of the packages a project installs: Daodan's own Python indexer, in its own
container, over small programs and over whole published packages.

    gh workflow run windows-containers.yml --ref develop -f 'tests=benchmarks/scip-indexing/packages.py'

`test_program` says whether a version's types end and what the index names of it. `test_silence` measures how long
scip-python prints nothing while it goes on, which `python.STILL` has to exceed. A version that starts to end, or stops,
fails its case: then the rows here, the results in the README and `docs/upstream-gaps.md` change together.
"""
from __future__ import annotations

from collections import Counter
import os
from pathlib import Path
import re
import zipfile

import pytest

from daodan.core import code_graph, egress, preparation
from daodan.core.indexers import python

PROGRAMS = {
    "page": """import numpy as np
import pandas as pd


def best(rows, wanted):
    table = np.array([row["vector"] for row in rows], dtype=np.float32)
    wanted = np.asarray(wanted)
    near = table @ wanted / (np.linalg.norm(table, axis=1) * np.linalg.norm(wanted))
    first = np.argsort(near)[::-1][:5]
    print(near.shape, near.mean(), np.mean(near), np.max(near))
    return [rows[int(i)] for i in first]


def page(rows):
    orders = pd.DataFrame(rows)
    cheap = orders[orders["price"] < 4]
    return cheap.groupby("cup").sum().to_dict()
""",
    "mean": """import numpy as np

print(np.mean(np.array([1.0, 2.0])), np.max(np.array([1.0, 2.0])))
""",
    "roots": """import numpy as np

table = np.array([4.0, 1.0, 9.0])
print(np.sqrt(table), np.dot(table, table), table[np.argsort(table)][::-1][:2])
""",
    "window": """from scipy.signal import get_window

print(get_window("hann", 8))
""",
    "linkage": """from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform


def groups(distances):
    return fcluster(linkage(squareform(distances), "average"), t=0.5, criterion="distance")
"""}
SILENT, BROKE = f"with no end after {python.STILL} s", "ended with an error (code 1)"
# The program, its Python, what it installs, the package whose names are counted, and why the first run does not end.
CASES = [
    ("page", "3.12", "numpy==1.26.4 pandas==2.3.3", "numpy", None),
    ("page", "3.12", "numpy==2.0.2 pandas==3.1.2", "numpy", None),
    *(("page", "3.13", f"numpy=={version} pandas==3.1.2", "numpy", None)
      for version in ("2.1.3", "2.2.6", "2.3.5", "2.4.6", "2.5.5")),
    ("roots", "3.13", "numpy==2.6.0", "numpy", None),
    ("page", "3.13", "numpy==2.6.0 pandas==3.1.2", "numpy", SILENT),
    ("mean", "3.15", "numpy==2.6.0", "numpy", SILENT),
    *((program, "3.13", f"numpy=={version} scipy==1.18.1", "scipy", BROKE)
      for program in ("window", "linkage") for version in ("2.5.5", "2.6.0")),
]
FILES = "https://files.pythonhosted.org/packages/"
# A package, its wheel read as the project, and why its first run does not end. What it needs is installed beside it.
# The second run of sympy needs more memory than the first: with 5 GB in the container it has no index.
PACKAGES = [
    ("pandas", "74/7e/2bfa9e23353796bd3a2bae1056916de6bcf03eeef7f1dde9d01964d36f22/"
               "pandas-3.1.2-cp313-cp313-manylinux_2_24_x86_64.manylinux_2_28_x86_64.whl",
     "8b019b0f4875226840cd5ccaed037214f3498f11a28429b62e0d484686ca194f", None),
    ("sympy", "a2/09/77d55d46fd61b4a135c444fc97158ef34a095e5681d0a6c10b75bf356191/sympy-1.14.0-py3-none-any.whl",
     "e091cc3e99d2141a0ba2847328f5479b05d94a6635cb96148ccb3f34671bd8f5", BROKE),
    ("sqlalchemy", "1d/b2/f7d6a749946b0e032f322f2fa8088084717b5a1aa75432bd9496f2f58518/"
                   "sqlalchemy-2.1.10-py3-none-any.whl",
     "36e0fa81c6913ea27d3d7785a9ee93e3d136563cb70b24b87286de3cd37cf12c", None),
]
BESIDE = ("numpy==2.4.6\nscipy==1.18.1\nscikit-learn\nmatplotlib\npytest\npython-dateutil\nmpmath<1.4\n"
          "typing-extensions\ngreenlet\n")


def _index(project: Path, work: Path, version: str) -> tuple[dict, list[dict]]:
    """The indexer's contract of `project` on that Python, and its gaps. Each host it asks for is allowed once."""
    if not os.environ.get("DAODAN_INDEXER_SMOKE"):
        pytest.skip("use the Windows Kiri workflow")
    unit = {"root": "", "manifests": ["requirements.txt"],
            "python": {"version": version, "declared_in": "the benchmark"}}
    with egress.analysis(str(project), allow_all_hosts=True):
        try:
            result = python.index(project, work, units=[unit])
        finally:
            print("network_decisions", egress.answered(str(project)), flush=True)
    return result, result.get("gaps") or []


def _names(project: Path, result: dict) -> Counter:
    """How many times the index names each package."""
    index = code_graph.Index(project)
    for path, prefix in result["indexes"]:
        index.load(Path(path), prefix)
    return Counter("local" if "#local " in item.key else item.key.split(" ")[2]
                   for items in index.documents.values() for item in items)


def _why(gaps: list[dict]) -> list[str]:
    return [gap["detail"] for gap in gaps if gap["kind"] == "library_types_unread"]


@pytest.mark.timeout(1200)
@pytest.mark.parametrize("program, version, installed, package, why", CASES,
                         ids=[f"{row[0]}-{row[2].split()[0]}" for row in CASES])
def test_program(tmp_path, program, version, installed, package, why):
    project = tmp_path / "shop"
    project.mkdir()
    (project / "page.py").write_text(PROGRAMS[program], encoding="utf-8")
    (project / "requirements.txt").write_text(installed.replace(" ", "\n") + "\n", encoding="utf-8")
    result, gaps = _index(project, tmp_path / "work", version)
    assert "state" not in result, result
    [run], names = result["runs"], _names(project, result)
    print("PROGRAM", program, installed, "on Python", version, f"{run['seconds']:.0f}s", dict(names),
          result["indexer"].get("installed_packages"), _why(gaps), flush=True)
    assert not [gap for gap in gaps if gap["kind"] == "restore_failed"], gaps  # the versions asked were the ones read
    assert len(_why(gaps)) == (why is not None) and all(why in detail for detail in _why(gaps)), gaps
    assert names[package] >= 2, names


@pytest.mark.timeout(2400)
@pytest.mark.parametrize("name, wheel, digest, why", PACKAGES, ids=[row[0] for row in PACKAGES])
def test_silence(tmp_path, monkeypatch, name, wheel, digest, why):
    """Each line of scip-python with the second it came, and not the checker's pass, which takes minutes and has a limit
    of its own. The time between the two runs is not a silence of either."""
    said, checked = "|| printf '%s\\n' \"$line\"", f"timeout -k 30 {python.CHECK} "
    assert python.BOX.count(said) == python.BOX.count(checked) == 1
    monkeypatch.setattr(python, "BOX", python.BOX.replace(said, "|| printf '%(%s)T %s\\n' -1 \"$line\"").replace(
        checked, "timeout -k 30 1 "))
    project = tmp_path / "package"
    with zipfile.ZipFile(preparation.fetched(FILES + wheel, digest, f"{name}.whl")) as archive:
        archive.extractall(project, [item for item in archive.namelist() if item.startswith(f"{name}/")])
    (project / "requirements.txt").write_text(BESIDE, encoding="utf-8")
    result, gaps = _index(project, tmp_path / "work", "3.13")
    [run], index = result["runs"], code_graph.Index(project)
    for path, _prefix in result["indexes"]:
        index.load(Path(path))
    log = (tmp_path / "work/container-0/execute.log").read_text(encoding="utf-8", errors="replace")
    longest, before = (0, ""), None
    for line in log.splitlines():
        found = re.match(r"(\d{10}) (.*)", line)
        if found and before and int(found[1]) - before[0] > longest[0]:
            longest = int(found[1]) - before[0], before[1][:150]
        before = (int(found[1]), found[2]) if found else None
    print("PACKAGE", name, f"{run['seconds']:.0f}s", run["peak_mb"], "MB", len(list(project.rglob("*.py"))), "files",
          len(index.documents), "indexed, silent", longest, "code", run["returncode"], _why(gaps), flush=True)
    assert index.documents, result.get("reason")
    assert len(_why(gaps)) == (why is not None) and all(why in detail for detail in _why(gaps)), gaps
    assert 0 < longest[0] * 4 < python.STILL, longest
