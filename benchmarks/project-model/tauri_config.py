"""What reading Tauri's configuration and mobile signs finds (`T3.B.16.3`, `T3.B.16.4`): for each Tauri project of the
benchmark (the 3 corpus ones plus the 2 real mobile ones in `explore-fixtures/`), the page its `build` names
(`beforeDevCommand`, `devUrl`) beside the start the reference (`results/daodan_premap_corpus.json`) already has in that
package's folder, and the official mobile signs of Tauri v2 (`tauri-utils/src/config/parse.rs`: `tauri.android.conf.json[5]`,
`Tauri.android.toml`, `tauri.ios.conf.json[5]`, `Tauri.ios.toml`; `tauri-cli/src/mobile/mod.rs`: `gen/android`, `gen/apple`).
The projects are cloned at their pinned commit; nothing of them runs.

    modal run tests/modal_pytest.py --command "python benchmarks/project-model/tauri_config.py" --fetch benchmarks/project-model/results/tauri_config.json
"""
import json
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECTS = (
    "fixtures/mix-poly-firebase",
    "fixtures/real-app-hoppscotch",
    "fixtures/sys-rust-tauri",
    "explore-fixtures/real-tauri-codex-monitor",
    "explore-fixtures/real-tauri-geolibre",
)
BASE_CONFIGS = ("tauri.conf.json", "tauri.conf.json5", "Tauri.toml")
MOBILE_CONFIGS = {
    "android": ("tauri.android.conf.json", "tauri.android.conf.json5", "Tauri.android.toml"),
    "ios": ("tauri.ios.conf.json", "tauri.ios.conf.json5", "Tauri.ios.toml"),
}
MOBILE_GENS = {"android": "android", "ios": "apple"}


def checkout(rel_path: str, into: Path) -> Path:
    folder = HERE / rel_path
    source = folder / "source.json"
    if not source.is_file():
        return folder
    said = json.loads(source.read_text(encoding="utf-8"))
    for command in (["git", "init", "-q", str(into)], ["git", "-C", str(into), "fetch", "-q", "--depth", "1", said["repo"], said["commit"]],
                    ["git", "-C", str(into), "checkout", "-q", "FETCH_HEAD"]):
        subprocess.run(command, check=True)
    return into


reference = json.loads((HERE / "results" / "daodan_premap_corpus.json").read_text(encoding="utf-8"))
rows, mobile = [], []
for rel_path in PROJECTS:
    name = Path(rel_path).name
    with tempfile.TemporaryDirectory() as folder:
        project = checkout(rel_path, Path(folder) / "c")
        starts = (reference.get(name) or {}).get("output", {}).get("starts", [])
        seen_dirs = set()
        for base in BASE_CONFIGS:
            for config in sorted(project.rglob(base)):
                if "node_modules" in config.parts or "target" in config.parts:
                    continue
                seen_dirs.add(config.parent)
                rel = config.relative_to(project).as_posix()
                package = config.parent.parent.relative_to(project).as_posix()
                build = json.loads(config.read_text(encoding="utf-8")).get("build") or {} if config.suffix == ".json" else {}
                rows.append({"project": name, "config": rel, "beforeDevCommand": build.get("beforeDevCommand"), "devUrl": build.get("devUrl"),
                             "starts": [item["argv"] for item in starts if item["root"] == package]})
        for tauri_dir in sorted(seen_dirs):
            package = tauri_dir.parent.relative_to(project).as_posix()
            for target, filenames in MOBILE_CONFIGS.items():
                for filename in filenames:
                    candidate = tauri_dir / filename
                    if candidate.is_file():
                        mobile.append({"project": name, "root": package, "target": target,
                                       "path": candidate.relative_to(project).as_posix(), "kind": "platform_config"})
                gen_dir = tauri_dir / "gen" / MOBILE_GENS[target]
                if gen_dir.is_dir():
                    mobile.append({"project": name, "root": package, "target": target,
                                   "path": gen_dir.relative_to(project).as_posix(), "kind": "gen_dir"})
new = [row for row in rows if row["beforeDevCommand"] and row["starts"] and not any(
    set(row["beforeDevCommand"].split()) <= set(argv) for argv in row["starts"])]
found = {"configurations": rows, "pages_the_premap_lacks": new, "mobile_signs": mobile}
(HERE / "results" / "tauri_config.json").write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
print(json.dumps({"configurations": len(rows), "pages_the_premap_lacks": new, "mobile_signs": mobile}))
