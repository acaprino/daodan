"""What reading Tauri's configuration would add to the pre-map (`T3.B.16.3`): for each `tauri*.conf.json` of the corpus's
Tauri projects, the page its `build` names (`beforeDevCommand`, `devUrl`) beside the start the reference
(`results/daodan_premap_corpus.json`) already has in that package's folder, and the mobile signs of Tauri's own documents (a
configuration for `android` or `ios`, a `gen/android` or `gen/apple` folder). The projects are cloned at their pinned commit;
nothing of them runs.

    modal run tests/modal_pytest.py --command "python benchmarks/project-model/tauri_config.py" --fetch benchmarks/project-model/results/tauri_config.json
"""
import json
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECTS = ("mix-poly-firebase", "real-app-hoppscotch", "sys-rust-tauri")  # those whose modules name tauri


def checkout(name: str, into: Path) -> Path:
    source = HERE / "fixtures" / name / "source.json"
    if not source.is_file():
        return HERE / "fixtures" / name
    said = json.loads(source.read_text(encoding="utf-8"))
    for command in (["git", "init", "-q", str(into)], ["git", "-C", str(into), "fetch", "-q", "--depth", "1", said["repo"], said["commit"]],
                    ["git", "-C", str(into), "checkout", "-q", "FETCH_HEAD"]):
        subprocess.run(command, check=True)
    return into


reference = json.loads((HERE / "results" / "daodan_premap_corpus.json").read_text(encoding="utf-8"))
rows, mobile = [], []
for name in PROJECTS:
    with tempfile.TemporaryDirectory() as folder:
        project = checkout(name, Path(folder) / "c")
        starts = reference[name]["output"].get("starts", [])
        for config in sorted(project.rglob("tauri*.conf.json")):
            rel, package = config.relative_to(project).as_posix(), config.parent.parent.relative_to(project).as_posix()
            build = json.loads(config.read_text(encoding="utf-8")).get("build") or {}
            rows.append({"project": name, "config": rel, "beforeDevCommand": build.get("beforeDevCommand"), "devUrl": build.get("devUrl"),
                         "starts": [item["argv"] for item in starts if item["root"] == package]})
            mobile += [rel] if {"android", "ios"} & set(config.name.split(".")) else []
        mobile += [path.relative_to(project).as_posix() for path in project.rglob("src-tauri/gen/*") if path.name in ("android", "apple")]
new = [row for row in rows if row["beforeDevCommand"] and not any(
    set(row["beforeDevCommand"].split()) <= set(argv) for argv in row["starts"])]
found = {"configurations": rows, "pages_the_premap_lacks": new, "mobile_signs": mobile}
(HERE / "results" / "tauri_config.json").write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
print(json.dumps({"configurations": len(rows), "pages_the_premap_lacks": new, "mobile_signs": mobile}))
