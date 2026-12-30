"""Compare one real inventory scan per pinned case with the same result minus directory evidence."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "benchmarks/step4-baseline"), str(ROOT / "tests")]

import baseline  # noqa: E402
from daodan.core import file_inventory, stack_recognition  # noqa: E402
from real_build_tools import checkout_source  # noqa: E402


def references(case: Path) -> set[str]:
    """Same independent identities as step4-baseline's project comparison."""
    graph = baseline.read(case / "graph.json")
    expected = baseline.read(case / "expected.json")
    named = {item["registry"] for item in graph["externals"] if item.get("registry")}
    for unit in graph["modules"]:
        named.update(baseline._tech_ids(unit["technologies"], unit["languages"])[0])
        named.update(baseline._built_with(unit))
    for field in ("frameworks", "services"):
        named.update(baseline._tech_ids(item["name"] for item in expected.get(field) or ())[0])
    return named


def compare(record: dict, named: set[str]) -> dict:
    """Count each technology once, even when several workspaces report the same directory."""
    matches = {}
    for entry in record["found"]:
        signs = entry["signs"]
        if not any(sign["sign"] == "folder" for sign in signs):
            continue
        previous = [s for s in signs if s["sign"] != "folder"]
        before = "declared" if any(s["strength"] == "declared" for s in previous) else "mentioned" if previous else "absent"
        matches[entry["id"]] = [before, entry["id"] in named]
    return matches


def measure(case: Path) -> dict:
    source = baseline.read(case / "source.json")
    with tempfile.TemporaryDirectory() as work:
        project = Path(work) / "project"
        manifest = Path(work) / "manifest.sqlite"
        checkout_source(project, source)
        file_inventory.write(project, manifest)
        record = stack_recognition.run(manifest)
        if not record["ran"]:
            return {"blocked": [gap["kind"] for gap in record["gaps"]]}
        return {"commit": source["commit"], "matches": compare(record, references(case))}


def main(cases: str, part: str, count: str) -> int:
    folder = {"sign": "folder", "strength": "mentioned"}
    declared = {"sign": "file", "strength": "declared"}
    mention = {"sign": "host", "strength": "mentioned"}
    assert compare({"found": [
        {"id": "a", "signs": [folder, folder]}, {"id": "b", "signs": [folder, declared]},
        {"id": "c", "signs": [mention, folder]}, {"id": "d", "signs": [declared]},
    ]}, {"a"}) == {"a": ["absent", True], "b": ["declared", False], "c": ["mentioned", False]}
    names = baseline.selected(None if cases == "all" else cases, f"{int(part) + 1}/{count}")
    failed = []
    for name in names:
        try:
            row = measure(ROOT / "examples" / name)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            row = {"blocked": [type(error).__name__]}
        if "blocked" in row:
            failed.append(name)
        print("FOLDER_RESULT", json.dumps({"case": name, **row}), flush=True)
    if failed:
        print("Retry with folders=" + ",".join(failed))
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:]))
